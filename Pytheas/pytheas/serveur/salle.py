# ETDEL © 2026 — direction de l'exercice (J6a) : préparation par le poste instructeur, lancement, arrêt, scénarios
"""Direction de l'exercice (J6a, poste instructeur ; protocole 1, `PROTOCOLE_RESEAU.md` § 5 et § 6).

Le serveur ne sert plus un scénario figé au lancement : le poste instructeur prépare l'exercice, le lance, le met en
pause, l'arrête, et les cabines (Phileas) conduisent les navires qui leur sont attribués. La `Salle` tient :
- la **préparation** (situation de départ) : nom et titre, zone, date et heure de début, environnement de départ
  (vent, courant, visibilité), navires (modèle de la bibliothèque, cabine attribuée, position, cap vrai, vitesse), sous
  la forme du champ `preparation` du message salle (unités SI, angles en radians) ;
- l'**exercice** construit à partir d'elle (`pytheas.serveur.scenario.exercice`) : un aperçu pendant la préparation
  (`charger_exercice(..., apercu=True)` : positions, caps et vitesses de départ, sans recherche du point
  d'autopropulsion, quelques centièmes de seconde ; il ne tourne jamais), l'exercice complet au lancement (plusieurs
  secondes pour l'E-Flexer : à appeler hors de la boucle asyncio) ;
- la **boucle physique** (`BouclePhysique`, lancée seulement quand l'exercice est en cours ; `BoucleArretee` pendant
  la préparation) et les **journaux de session** (un dossier de session par lancement, `pytheas.serveur.journaux`).

La préparation est écrite en scénario TOML (format de la bibliothèque, `scenario_toml`) dans un dossier temporaire
propre à la salle : l'exercice est chargé de ce fichier, que le dossier de session copie comme tout scénario. Le
rejeu (`pytheas.outils.rejouer`) reste donc celui de la 0.12.0, au bit près.

États : `preparation` (aucune physique ; l'état publié montre les navires à leur position de départ, en pause) et
`en_cours` (boucle physique lancée ; la pause est celle de la boucle). `lancer` : préparation → en cours ; `arreter` :
en cours → préparation, navires ramenés à leur position de départ.

Scénarios (0.13.2) : la préparation s'enregistre dans `<enregistrements>/scenarios/<nom>.toml`
(`bibliotheque.dossier_scenarios_enregistres`), jamais dans `bibliotheque/scenarios` (qu'une mise à jour du dossier de
Pytheas remplace) ; un nom de la bibliothèque est refusé (jamais écrasé). La liste de chargement réunit les deux
dossiers (`lister_scenarios` : un nom en double désigne le scénario de la bibliothèque).

Déplacement d'un navire par l'instructeur (demande d'ETDEL : « déséchouer un élève échoué ») : exercice en cours, en
pause ou non (§ 10.2), `deplacer` contrôle la position (emprise, ni à terre ni échoué, `exercice.controler_position`), libère le navire
s'il est figé (règles de la 0.13.2 : ordres remis à zéro) et dépose le déplacement dans le monde (`Monde.deplacer`),
appliqué au début du pas suivant, journalisé et rejoué au bit près ; en préparation, `preparation_deplacee` rend la
préparation où ce navire a sa nouvelle position, son cap et sa vitesse de départ (le serveur la fait appliquer comme
un message preparation).

PNJ et routes (0.18.0, J10) : un navire sans cabine est un PNJ ; la préparation porte sa livrée (`livree` : "" par
défaut, le nom d'une livrée du modèle, ou « hasard ») et sa route (`route`, forme canonique du protocole, plan de calcul ;
écrite dans le scénario en WGS84 : `exercice.section_route`). En préparation, `preparation_pnj` et
`preparation_route` rendent la préparation changée (message pnj ou route de l'instructeur, appliquée comme un message
preparation). En cours (pause ou non) : `preparer_pnj` (PNJ cinématique : quelques millisecondes ; appelée hors de
la boucle asyncio comme avant) puis `ajouter_pnj` déposent un PNJ à son cap et à sa vitesse (`Monde.ajouter_en_direct`,
journalisé) ; `retirer_pnj` le retire ;
`regler_route` dépose sa route (`Monde.regler_route`) ; `routes_en_vigueur` donne les routes de l'exercice
(salle.routes). 0.26.0 : statut de navigation au départ (`statut`, "" : par défaut ; statut d'un point de route : dans
la route) ; livrée changée en place (`preparation_livree` en préparation, `regler_livree` en cours).

Un lancement par `--scenario` (essais, sous-commande serveur) construit la salle déjà en cours sur le scénario donné :
le dossier de session copie alors ce fichier-là, comme en 0.12.0.

Fils d'exécution : les méthodes sont appelées une à la fois (le serveur réseau les sérialise) ; `construire_*` et
`lancer` peuvent prendre plusieurs secondes et sont appelées hors de la boucle asyncio (`asyncio.to_thread`).
"""

from __future__ import annotations

import json
import math
import re
import shutil
import sys
import tempfile
import threading
import tomllib
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Collection, Mapping, Sequence

from pytheas.commun import chemins
from pytheas.commun.bibliotheque import (
    CLES_MAREE_MONDE, DEBUT_DEFAUT, FICHIER_MONDE, NOEUD, PREFIXE_CABINE, REGIME_AUTOPROPULSION, ErreurBibliotheque, chemin_navire, chemin_scenario, chemin_zone,
    dossier_paquet, dossier_scenarios_enregistres, lire_scenario, lister_navires, lister_scenarios,
    lister_scenarios_bibliotheque, lister_zones, navire_joue,
)
from pytheas.commun.protocole import (
    DECIMALES_METEO, INSTRUMENTS, LIVREE_HASARD, ErreurProtocole, lire_route,
    COURANT_MAX, EXERCICE_EN_COURS, EXERCICE_PREPARATION, VENT_MAX, VISIBILITE_MAX, VISIBILITE_MIN,
    VITESSE_DEPLACEMENT_MAX, angle_0_2pi, message_reglages, message_zone_environnement, zones_retenues,
)
from pytheas.commun.soleil import lire_date
from pytheas.commun.types import (
    BORDURE_ZONE_DEFAUT, FACTEUR_RAFALE_NUL, NUAGES_DEFAUT, PLUIE_DEFAUT, ReglagesEnvironnement,
)
from pytheas.serveur.boucle import Statistiques
from pytheas.serveur.cabines import LONGUEUR_NOM_CABINE
from pytheas.serveur.monde import PAS_NOMINAL, Monde

GRAINE_DEFAUT = 20261028          # graine d'une préparation qui ne vient pas d'un scénario (§ 4.8)
ZONE_PREFEREE = "manche"          # zone de départ si elle est installée, sinon la première ; aucune : zone vierge
NOM_PREPARATION_DEFAUT = "preparation"
LONGUEUR_NOM_MAX = 40
# Nom d'un navire de la préparation (il entre dans les journaux et les messages) et d'un scénario enregistré.
MOTIF_NOM_NAVIRE = re.compile(r"[A-Za-z0-9_\-]{1,40}")
MOTIF_NOM_SCENARIO = re.compile(r"[a-z0-9_]{1,60}")
# Clés d'un navire de scénario que la préparation ne montre pas mais garde tant que le navire n'est pas changé
# (barre, régime ou pas imposés, drapeaux, propulseurs, mode) ; perdues si sa vitesse change (autopropulsion).
_CLES_GARDEES = ("barre_deg", "regime_tr_min", "regimes_tr_min", "pas", "drapeaux", "propulseurs", "mode")


class ErreurPreparation(ValueError):
    """Préparation refusée (navire inconnu, position hors de la zone, nom invalide…) : motif pour l'instructeur."""


class BoucleArretee:
    """Boucle physique d'un exercice en préparation : rien ne tourne ; pause et accélération sont gardées pour le
    lancement, les ordres refusés (le serveur réseau ne les dépose pas en préparation)."""

    def __init__(self, monde: Monde, acceleration: float = 1.0) -> None:
        self.monde = monde
        self.acceleration = float(acceleration)
        self.en_pause = True
        self.stats = Statistiques()

    def regler_acceleration(self, acceleration: float) -> None:
        self.acceleration = float(acceleration)

    def pause(self, en_pause: bool = True) -> None:
        """En préparation, la pause n'a pas de sens : l'exercice démarre hors pause au lancement."""

    def envoyer(self, navire: str, ordres: Mapping[str, float]) -> None:
        raise RuntimeError("exercice en préparation : aucun ordre n'est déposé")

    def is_alive(self) -> bool:
        return False

    def retard_actuel(self) -> float:
        return 0.0

    def acceleration_effective(self) -> float | None:
        return None

    def retard_abandonne(self) -> float:
        return 0.0

    def arreter(self, attente: float | None = None) -> None:
        pass


# --- Bibliothèque ------------------------------------------------------------------------------------------
def maquette_de_bassin(chemin: Path) -> bool:
    """Vrai pour un navire.toml lisible qui n'a pas les sections d'un navire joué (§ 8.1) : une
    maquette du banc d'essais, sans cabine, qui ne se conduit pas."""
    try:
        return not navire_joue(tomllib.loads(chemin.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return False


def bibliotheque_salle() -> dict[str, list[dict[str, Any]]]:
    """Zones, navires joués et scénarios de la bibliothèque, pour le poste instructeur (champ `bibliotheque` de
    salle)."""
    def titre(chemin: Path, *section: str) -> str:
        try:
            if chemin.name == FICHIER_MONDE:              # zone livrée par le monde : « nom » de monde.json
                return str(json.loads(chemin.read_text(encoding="utf-8"))["nom"])
            donnees = tomllib.loads(chemin.read_text(encoding="utf-8"))
            for cle in section:
                donnees = donnees[cle]
            return str(donnees)
        except (OSError, ValueError, KeyError, TypeError):
            return ""

    zones, navires = [], []
    for nom in lister_zones():
        chemin = chemin_zone(nom)
        zones.append({"nom": nom, "titre": titre(chemin, "identite", "nom") or nom})
        if _paquet_a_construire(chemin):     # 0.19.0 (J11) : zone réelle sans paquet
            zones[-1]["titre"] += " — paquet à construire"
    for nom in lister_navires():
        chemin = chemin_navire(nom)
        if maquette_de_bassin(chemin):
            continue
        navires.append({"modele": nom, "titre": titre(chemin, "identite", "nom") or nom,
                        "livrees": livrees_modele(chemin)})          # 0.18.0 : livrées nommées du modèle
    livres = set(lister_scenarios_bibliotheque())
    scenarios = []
    for nom in lister_scenarios():
        resume = resume_scenario(chemin_scenario(nom))
        scenarios.append({"nom": nom, **resume, "titre": resume["titre"] or nom, "livre": nom in livres})
    return {"zones": zones, "navires": navires, "scenarios": scenarios}


LONGUEUR_MAX_DESCRIPTION = 500     # caractères publiés : la liste part dans chaque message salle


def resume_scenario(chemin: Path) -> dict[str, Any]:
    """17/12/2026 (explorateur d'exercices) : titre, zone, description, navires joués (avec cabine), trafic (les
    autres) et cabines distinctes d'un scenario.toml, d'une seule lecture, sans validation ; vides s'il est illisible."""
    try:
        donnees = tomllib.loads(chemin.read_text(encoding="utf-8"))
        identite, navires = donnees.get("identite", {}), donnees.get("navires", [])
        joues = [navire for navire in navires if navire.get("joue") is True]
        cabines: list[str] = []
        for rang, navire in enumerate(joues, 1):            # cabine par défaut comme `lire_scenario`
            cabine = str(navire.get("cabine", f"{PREFIXE_CABINE} {rang}"))
            if cabine not in cabines:
                cabines.append(cabine)
        return {"titre": str(identite.get("nom", "")), "zone": str(donnees.get("simulation", {}).get("zone", "")),
                "description": str(identite.get("description", ""))[:LONGUEUR_MAX_DESCRIPTION],
                "navires_joues": len(joues), "trafic": len(navires) - len(joues), "cabines": cabines}
    except (OSError, ValueError, AttributeError, TypeError):
        return {"titre": "", "zone": "", "description": "", "navires_joues": 0, "trafic": 0, "cabines": []}


def livrees_modele(chemin: Path) -> list[str]:
    """0.18.0 : noms des livrées nommées d'un navire.toml ([apparence.livrees.<nom>]) ; [] s'il est illisible."""
    try:
        apparence = tomllib.loads(chemin.read_text(encoding="utf-8")).get("apparence", {})
    except (OSError, ValueError):
        return []
    livrees = apparence.get("livrees", {}) if isinstance(apparence, dict) else {}
    return [str(nom) for nom, table in livrees.items() if isinstance(table, dict)] if isinstance(livrees, dict) else []


# --- Préparation ↔ scénario --------------------------------------------------------------------------------
def _environnement_scenario(section: Mapping[str, float]) -> dict[str, Any]:
    """Section [environnement] lue par lire_scenario (nœuds, degrés) → réglages du protocole (SI, radians) ; J12 :
    facteur de rafale (défaut FACTEUR_RAFALE_DEFAUT)."""
    from pytheas.serveur.environnement.rafales import FACTEUR_RAFALE_DEFAUT

    reglages = ReglagesEnvironnement(
        section["vent_noeuds"] * NOEUD, math.radians(section["vent_direction_deg"]),
        section["courant_noeuds"] * NOEUD, math.radians(section["courant_direction_deg"]),
        section.get("visibilite_milles", 10.0) * 1852.0, section.get("nuages", NUAGES_DEFAUT),
        section.get("pluie", PLUIE_DEFAUT), float(section.get("rafales", FACTEUR_RAFALE_DEFAUT)))
    return message_reglages(reglages)


def _zones_scenario(section: Mapping[str, Any]) -> list[dict[str, Any]]:
    """J12 : [[environnement.zones]] lues par lire_scenario → zones du protocole (SI)."""
    from pytheas.serveur.scenario.exercice import zone_environnement

    return [message_zone_environnement(zone_environnement(zone)) for zone in section.get("zones", [])]


def zones_preparation(preparation: Mapping[str, Any]) -> tuple:
    """J12 : zones d'environnement (ZoneEnvironnement) d'une préparation (forme du protocole)."""
    return zones_retenues([{"nom": z["nom"], "points": z["points"], "vent": z.get("vent"), "courant": z.get("courant"),
                            "visibilite": z.get("visibilite"), "rafales": z.get("rafales"),
                            "bordure": z.get("bordure", BORDURE_ZONE_DEFAUT)}
                           for z in preparation.get("zones", [])])


def facteur_rafale_preparation(env: Mapping[str, Any]) -> float:
    """J12 : facteur de rafale d'un environnement de préparation (forme du protocole ; absent : aucune rafale)."""
    return float(env.get("rafales", FACTEUR_RAFALE_NUL))


def _meteo_preparation(reglages: Mapping[str, Any]) -> dict[str, float]:
    """0.15.1 : nuages et pluie d'un environnement reçu (forme canonique), bornés à [0, 1] et arrondis à
    DECIMALES_METEO décimales, seulement ceux qui diffèrent de leur défaut (comme `message_reglages`)."""
    meteo = {}
    for cle, defaut in (("nuages", NUAGES_DEFAUT), ("pluie", PLUIE_DEFAUT)):
        valeur = round(min(max(float(reglages.get(cle, defaut)), 0.0), 1.0), DECIMALES_METEO) + 0.0
        if valeur != defaut:
            meteo[cle] = valeur
    return meteo


def _paquet_a_construire(chemin: Path) -> bool:
    """0.19.0 (J11) : zone qui déclare un paquet ([paquet] de zone.toml) dont les éléments ne sont pas encore construits."""
    try:
        donnees = tomllib.loads(chemin.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    paquet = donnees.get("paquet")
    if not isinstance(paquet, dict) or not isinstance(paquet.get("elements"), str):
        return False
    return not (dossier_paquet(chemin) / paquet["elements"]).is_file()


def preparation_depuis_scenario(scenario: str | Path) -> dict[str, Any]:
    """Préparation (forme de salle.preparation) d'un scénario de la bibliothèque (nom) ou d'un fichier .toml ;
    ErreurBibliotheque s'il est illisible. Les clés de départ que la préparation ne montre pas (barre, régime ou pas
    imposés…) sont gardées à part (`_gardees`) pour être réécrites si le navire n'est pas changé."""
    from pytheas.commun.zone import charger_zone
    from pytheas.serveur.environnement.maree_monde import dossiers, reglages_en_instant
    from pytheas.serveur.scenario.exercice import route_scenario

    chemin = Path(scenario)
    nom = chemin.stem if chemin.suffix == ".toml" else str(scenario)
    donnees = lire_scenario(scenario)
    simulation = donnees["simulation"]
    zone = charger_zone(simulation["zone"])
    navires = []
    rang = 0
    for description in donnees["navires"]:
        lat, lon = float(description["lat"]), float(description["lon"])
        n, e = (float(valeur) for valeur in zone.plan.vers_plan(lat, lon))
        cabine = ""
        if description["joue"]:
            rang += 1
            cabine = str(description.get("cabine") or f"Cabine {rang}")
        route = route_scenario(description["route"], zone) if description.get("route") is not None else None
        # Chargé même fautif : le navire garde son motif (comme après un glissé) ; le lancement l'écarte (navires_valides).
        motif = " ; ".join(motifs_lieu(zone, simulation["zone"], n, e, None if cabine else route, description["nom"]))
        navires.append({
            "nom": description["nom"], "modele": description["modele"], "titre": description["modele"],
            "cabine": cabine, "lat": lat, "lon": lon, "n": n, "e": e,
            "cap": angle_0_2pi(math.radians(float(description["cap_vrai_deg"]))),
            "vitesse": float(description["vitesse_noeuds"]) * NOEUD,
            "instruments": list(description.get("instruments", INSTRUMENTS)),
            # 0.18.0 : livrée et route (plan de calcul) d'un navire non joué.
            "livree": str(description.get("livree", "")),
            "route": route, "motif": motif,
            "statut": str(description.get("statut", "")),                  # 0.26.0
            "nom_ais": str(description.get("nom_ais", "")),
            "_gardees": {cle: description[cle] for cle in _CLES_GARDEES if cle in description},
            "_vitesse_noeuds": float(description["vitesse_noeuds"]),
            "_cap_deg": float(description["cap_vrai_deg"]),
        })
    return {"nom": nom, "titre": donnees["identite"]["nom"], "zone": simulation["zone"],
            "debut": str(simulation.get("debut", DEBUT_DEFAUT)),
            "environnement": _environnement_scenario(donnees["environnement"]), "navires": navires,
            "zones": _zones_scenario(donnees["environnement"]),
            "_graine": int(simulation["graine"]), "_description": donnees["identite"].get("description", ""),
            "_remplacements": donnees.get("remplacements", []),           # navires retirés de la bibliothèque, pour le journal
            # 0.19.0 (J11) : marée fixe du scénario (None : celle de la zone), gardée tant que la zone ne change pas.
            "_maree": donnees["environnement"].get("maree_m"),
            # 0.29.0 : réglages de la marée d'un monde écrits au scénario (coefficient, port et heure de PM).
            # Instant de PM ; un scénario antérieur (maree_pm_h, ou rien) garde la même marée. Sans marée du monde : rien.
            "_maree_monde": {} if dossiers(zone) is None else reglages_en_instant({c: donnees["environnement"][c] for c in CLES_MAREE_MONDE
                                                 if c in donnees["environnement"]},
                                                lire_date(str(simulation.get("debut", DEBUT_DEFAUT)))),
            "_portes_forcees": list(donnees["environnement"].get("portes_forcees", ()))}       # 0.29.0


def zone_de_depart() -> str:
    """Zone d'un serveur lancé sans zone ni scénario ; "" si aucune n'est installée (livrable vide, 0.24.0)."""
    zones = lister_zones()
    return ZONE_PREFEREE if ZONE_PREFEREE in zones else (zones[0] if zones else "")


def zone_installee(nom: str) -> bool:
    """Le nom comme `charger_zone` le résout : le chemin d'un zone.toml, ou un nom de dossier."""
    if not nom:
        return False
    direct = Path(nom).suffix == ".toml" or Path(nom).name == FICHIER_MONDE
    return Path(nom).is_file() if direct else chemin_zone(nom).is_file()


def zones_de_depart() -> list[str]:
    """Zones installées, la zone préférée d'abord."""
    return sorted(lister_zones(), key=lambda nom: nom != ZONE_PREFEREE)


def preparation_vide(zone: str | None = None) -> dict[str, Any]:
    """Préparation de départ d'un serveur lancé sans scénario : calme, aucun navire."""
    zone = zone_de_depart() if zone is None else zone
    from pytheas.serveur.environnement.rafales import FACTEUR_RAFALE_DEFAUT

    return {"nom": NOM_PREPARATION_DEFAUT, "titre": "Exercice en préparation", "zone": zone, "debut": DEBUT_DEFAUT,
            "environnement": message_reglages(ReglagesEnvironnement(facteur_rafale=FACTEUR_RAFALE_DEFAUT)),
            "navires": [], "zones": [], "_graine": GRAINE_DEFAUT, "_description": "",
            "_maree_monde": {"maree_pm": DEBUT_DEFAUT}}       # PM du port de référence à l'heure de début


def preparation_publiee(preparation: Mapping[str, Any]) -> dict[str, Any]:
    """Préparation sans ses clés internes (préfixe « _ »), telle qu'elle part dans le message salle."""
    return {**{cle: valeur for cle, valeur in preparation.items() if not cle.startswith("_") and cle != "navires"},
            "navires": [{cle: valeur for cle, valeur in navire.items() if not cle.startswith("_")}
                        for navire in preparation["navires"]]}


def lire_preparation(recue: Mapping[str, Any], precedente: Mapping[str, Any] | None,
                     zones: Sequence[str], modeles: Mapping[str, str]) -> dict[str, Any]:
    """Préparation de l'instructeur (forme canonique du message preparation) vérifiée et complétée : position dans le
    plan de calcul et en WGS84 (l'une tirée de l'autre par le plan de la zone), noms et cabines contrôlés, clés gardées
    des navires inchangés de la préparation précédente. ErreurPreparation (motif) sinon."""
    from pytheas.commun.zone import charger_zone

    zone_nom = recue["zone"]
    if not zones:
        raise ErreurPreparation(f"aucune zone installée : ajouter un dossier dans {chemins.RACINE_ZONES}")
    if zone_nom not in zones:
        raise ErreurPreparation(f"zone inconnue : « {zone_nom} » (zones : {', '.join(zones)})")
    try:
        lire_date(recue["debut"])
    except ValueError as erreur:
        raise ErreurPreparation(f"début « {recue['debut']} » : date ISO 8601 avec fuseau attendue, "
                                f"ex. {DEBUT_DEFAUT} ({erreur})") from erreur
    if not recue["nom"] or not MOTIF_NOM_SCENARIO.fullmatch(recue["nom"]):
        raise ErreurPreparation(f"nom de préparation « {recue['nom']} » : lettres minuscules, chiffres et _ attendus")
    zone = charger_zone(zone_nom)
    anciens = {navire["nom"]: navire for navire in (precedente or {}).get("navires", ())}
    noms: set[str] = set()
    cabines: dict[str, str] = {}
    navires = []
    for navire in recue["navires"]:
        nom = navire["nom"]
        if not MOTIF_NOM_NAVIRE.fullmatch(nom):
            raise ErreurPreparation(f"nom de navire « {nom} » : de 1 à {LONGUEUR_NOM_MAX} lettres sans accent, "
                                    "chiffres, _ ou - attendus")
        if nom in noms:
            raise ErreurPreparation(f"navire « {nom} » donné deux fois")
        noms.add(nom)
        # 0.31.0 (§ 10.2) : un navire invalide ne bloque pas la préparation : gardé avec son motif, jamais construit.
        motifs: list[str] = []
        if navire["modele"] not in modeles:
            motifs.append(f"modèle inconnu « {navire['modele']} » (bibliothèque : {', '.join(modeles)})")
        cabine = navire["cabine"].strip()
        if len(cabine) > LONGUEUR_NOM_CABINE:
            motifs.append(f"nom de cabine de plus de {LONGUEUR_NOM_CABINE} caractères")
        elif cabine and cabine in cabines:
            motifs.append(f"cabine « {cabine} » déjà attribuée à {cabines[cabine]} : une cabine conduit un seul navire")
        if navire["n"] is not None and navire["e"] is not None:
            n, e = float(navire["n"]), float(navire["e"])
            lat, lon = (float(valeur) for valeur in zone.plan.vers_wgs84(n, e))
        else:
            lat, lon = float(navire["lat"]), float(navire["lon"])
            n, e = (float(valeur) for valeur in zone.plan.vers_plan(lat, lon))
        route = navire.get("route")
        motifs.extend(motifs_lieu(zone, zone_nom, n, e, None if cabine else route, nom))
        vitesse = float(navire["vitesse"])
        if not 0.0 <= vitesse <= 30.0 * NOEUD:
            motifs.append("vitesse de départ de 0 à 30 nœuds attendue")
        demandes = navire.get("instruments", INSTRUMENTS)
        instruments = [instrument for instrument in INSTRUMENTS if instrument in demandes]
        inconnus = sorted(set(demandes) - set(INSTRUMENTS))
        if inconnus:
            motifs.append(f"instrument(s) inconnu(s) {', '.join(inconnus)} ({', '.join(INSTRUMENTS)})")
        livree = str(navire.get("livree", "") or "")
        if livree and livree != LIVREE_HASARD and navire["modele"] in modeles and livree not in livrees_modele(
                chemin_navire(navire["modele"])):
            motifs.append(f"livrée inconnue « {livree} » du modèle {navire['modele']}")
        if route is not None and cabine:
            motifs.append("une route seulement pour un navire de trafic, sans cabine")
        if cabine and not motifs:
            cabines[cabine] = nom
        nouveau = {"nom": nom, "modele": navire["modele"], "titre": modeles.get(navire["modele"], navire["modele"]),
                   "cabine": cabine, "lat": lat, "lon": lon, "n": n, "e": e, "cap": angle_0_2pi(float(navire["cap"])),
                   "vitesse": vitesse, "instruments": instruments,
                   # 0.18.0 : livrée et route (PNJ).
                   "livree": livree, "route": None if route is None else dict(route),
                   "statut": str(navire.get("statut", "")), "nom_ais": str(navire.get("nom_ais", "") or "").strip(),
                   "motif": " ; ".join(motifs)}
        ancien = anciens.get(nom)
        if ancien is not None and ancien["modele"] == nouveau["modele"] and ancien["vitesse"] == vitesse:
            nouveau["_gardees"] = dict(ancien.get("_gardees", {}))
        navires.append(nouveau)
    reglages = recue["environnement"]
    return {"nom": recue["nom"], "titre": recue["titre"] or recue["nom"], "zone": zone_nom, "debut": recue["debut"],
            "environnement": {"vent": dict(reglages["vent"]), "courant": dict(reglages["courant"]),
                              "visibilite": float(reglages["visibilite"]), **_meteo_preparation(reglages),
                              **({} if float(reglages.get("rafales", FACTEUR_RAFALE_NUL)) == FACTEUR_RAFALE_NUL
                                 else {"rafales": float(reglages["rafales"])})},
            "navires": navires, "zones": [dict(z) for z in recue.get("zones", [])],
            "_graine": (precedente or {}).get("_graine", GRAINE_DEFAUT),
            "_description": (precedente or {}).get("_description", ""),
            "_maree": (precedente or {}).get("_maree") if (precedente or {}).get("zone") == zone_nom else None,
            "_maree_monde": (precedente or {}).get("_maree_monde", {}),
            "_portes_forcees": (precedente or {}).get("_portes_forcees", [])
            if (precedente or {}).get("zone") == zone_nom else []}       # portes d'une autre zone : levées


def navires_valides(preparation: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Navires de la préparation qui seront construits (sans motif d'invalidité)."""
    return [navire for navire in preparation["navires"] if not navire.get("motif")]


def controler_route(route: Mapping[str, Any], zone: Any, nom: str) -> None:
    """0.18.0 : route d'un PNJ (forme canonique) dont les points sont dans l'emprise de la zone et les vitesses de 0 à
    30 nœuds ; ErreurPreparation sinon. Un point tournant à terre (`zone.a_terre`) est refusé, sauf le dernier point
    de la route (accostage, statut « à quai ») ; un point sur un banc est admis (le PNJ s'y échouerait, comme un vrai
    navire mal conduit)."""
    vitesses = [float(route["vitesse"])] + [float(p["vitesse"]) for p in route["points"] if p["vitesse"] is not None]
    if any(not 0.0 <= vitesse <= VITESSE_DEPLACEMENT_MAX for vitesse in vitesses):
        raise ErreurPreparation(f"navire « {nom} » : vitesses de route de 0 à 30 nœuds attendues")
    for indice, point in enumerate(route["points"], start=1):
        if not zone.dans_emprise(float(point["n"]), float(point["e"])):
            raise ErreurPreparation(f"navire « {nom} » : point tournant n° {indice} hors de l'emprise de la zone "
                                    f"(n = {point['n']:.0f} m, e = {point['e']:.0f} m)")
        if indice < len(route["points"]) and zone.a_terre(float(point["n"]), float(point["e"])):
            raise ErreurPreparation(f"navire « {nom} » : point tournant n° {indice} à terre "
                                    f"(n = {point['n']:.0f} m, e = {point['e']:.0f} m)")


def motifs_lieu(zone: Any, zone_nom: str, n: float, e: float, route: Mapping[str, Any] | None, nom: str) -> list[str]:
    """Motifs d'invalidité de la position (emprise de la zone) et de la route (`controler_route`) d'un navire en
    préparation : commune à `lire_preparation` et `preparation_depuis_scenario` ; liste vide si tout est en règle."""
    motifs = []
    if not zone.dans_emprise(n, e):
        motifs.append(f"hors de l'emprise de la zone « {zone_nom} » (n = {n:.0f} m, e = {e:.0f} m)")
    if route is not None:
        try:
            controler_route(route, zone, nom)
        except ErreurPreparation as panne:
            motifs.append(str(panne))
    return motifs


def _degres(angle: float) -> float:
    """Angle (rad) en degrés dans [0, 360[, à 1e-6 ° près."""
    degres = round(math.degrees(angle_0_2pi(angle)), 6)
    return 0.0 if degres >= 360.0 else degres


def scenario_toml(preparation: Mapping[str, Any]) -> dict[str, Any]:
    """Préparation → contenu d'un scenario.toml (format 1 de `pytheas.commun.bibliotheque`), prêt pour tomli_w."""
    env = preparation["environnement"]
    environnement = {
        "vent_noeuds": round(min(env["vent"]["vitesse"], VENT_MAX) / NOEUD, 6),
        "vent_direction_deg": _degres(env["vent"]["direction"]),
        "courant_noeuds": round(min(env["courant"]["vitesse"], COURANT_MAX) / NOEUD, 6),
        "courant_direction_deg": _degres(env["courant"]["direction"]),
        "visibilite_milles": round(min(max(env["visibilite"], VISIBILITE_MIN), VISIBILITE_MAX) / 1852.0, 6),
    }
    environnement.update(_meteo_preparation(env))         # 0.15.1 : écrites seulement hors défaut
    environnement["vent_noeuds"] = min(environnement["vent_noeuds"], VENT_MAX / NOEUD)
    environnement["courant_noeuds"] = min(environnement["courant_noeuds"], COURANT_MAX / NOEUD)
    navires = []
    for navire in navires_valides(preparation):
        entree: dict[str, Any] = {"nom": navire["nom"], "modele": navire["modele"], "joue": bool(navire["cabine"])}
        if navire["cabine"]:
            entree["cabine"] = navire["cabine"]
        if list(navire.get("instruments", INSTRUMENTS)) != list(INSTRUMENTS):    # 0.16.0 : écrits hors défaut
            entree["instruments"] = list(navire["instruments"])
        entree["lat"] = round(float(navire["lat"]), 9)
        entree["lon"] = round(float(navire["lon"]), 9)
        # Cap et vitesse lus d'un scénario : réécrits tels quels (pas d'arrondi qui changerait l'exercice).
        entree["cap_vrai_deg"] = (navire["_cap_deg"] if "_cap_deg" in navire
                                  and math.isclose(math.radians(navire["_cap_deg"]) % (2 * math.pi), navire["cap"],
                                                   abs_tol=1e-12) else _degres(navire["cap"]))
        entree["vitesse_noeuds"] = (navire["_vitesse_noeuds"] if "_vitesse_noeuds" in navire
                                    and math.isclose(navire["_vitesse_noeuds"] * NOEUD, navire["vitesse"],
                                                     abs_tol=1e-12) else round(navire["vitesse"] / NOEUD, 6))
        gardees = dict(navire.get("_gardees", {}))
        if not any(cle in gardees for cle in ("regime_tr_min", "regimes_tr_min", "pas")):
            entree["regime"] = REGIME_AUTOPROPULSION
        entree.update(gardees)
        if navire.get("livree"):                      # 0.18.0 : livrée et route d'un PNJ
            entree["livree"] = str(navire["livree"])
        if navire.get("nom_ais"):
            entree["nom_ais"] = str(navire["nom_ais"])
        if navire.get("route") is not None and not navire["cabine"]:
            entree["route"] = section_route(navire["route"], zone_plan(preparation["zone"]))
        if navire.get("statut") and not navire["cabine"]:          # 0.26.0
            entree["statut"] = str(navire["statut"])
        navires.append(entree)
    identite = {"nom": preparation["titre"] or preparation["nom"], "format": 1}
    if preparation.get("_description"):
        identite["description"] = preparation["_description"]
    if preparation.get("_maree") is not None:               # 0.19.0 (J11) : marée fixe du scénario
        environnement["maree_m"] = float(preparation["_maree"])
    environnement.update(preparation.get("_maree_monde") or {})     # 0.29.0
    if preparation.get("_portes_forcees"):
        environnement["portes_forcees"] = list(preparation["_portes_forcees"])
    # J12 : facteur de rafale (écrit s'il diffère du défaut), zones d'environnement de l'instructeur.
    from pytheas.serveur.environnement.rafales import FACTEUR_RAFALE_DEFAUT
    from pytheas.serveur.scenario.exercice import table_zone_environnement

    facteur = facteur_rafale_preparation(env)
    if facteur != FACTEUR_RAFALE_DEFAUT:
        environnement["rafales"] = facteur
    zones = [table_zone_environnement(zone) for zone in zones_preparation(preparation)]
    if zones:
        environnement["zones"] = zones
    return {"identite": identite,
            "simulation": {"zone": preparation["zone"], "graine": int(preparation.get("_graine", GRAINE_DEFAUT)),
                           "acceleration": 1.0, "pause": False, "debut": preparation["debut"]},
            "environnement": environnement, "navires": navires}


def zone_plan(nom: str) -> Any:
    """0.18.0 : zone de la bibliothèque (plan de calcul des routes écrites en WGS84), gardée en mémoire."""
    from pytheas.commun.zone import charger_zone

    return charger_zone(nom)        # 0.24.0 : son cache suit les fichiers ; une zone remplacée change de plan


def section_route(route: Mapping[str, Any], zone: Any) -> dict[str, Any]:
    from pytheas.serveur.scenario.exercice import section_route as section

    return section(route, zone)


def ecrire_scenario(preparation: Mapping[str, Any], chemin: Path, entete: str = "") -> None:
    """Écrit la préparation en scenario.toml (tomli_w), précédé d'un en-tête de commentaires."""
    import tomli_w

    texte = tomli_w.dumps(scenario_toml(preparation))
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(entete + texte, encoding="utf-8", newline="\n")


# --- Exercices ---------------------------------------------------------------------------------------------
def exercice_vide(preparation: Mapping[str, Any]):
    """Exercice sans navire (préparation qui n'en a pas encore) : la zone et un monde vide, pour la carte."""
    from pytheas.commun.zone import charger_zone, zone_vierge
    from pytheas.serveur.scenario.exercice import Exercice, fournisseur_environnement, verifier_portes_forcees

    zone = charger_zone(preparation["zone"]) if preparation["zone"] else zone_vierge()
    if preparation.get("_maree") is not None:              # 0.19.0 (J11)
        zone = zone.avec_maree(float(preparation["_maree"]))
    env = preparation["environnement"]
    reglages = ReglagesEnvironnement(env["vent"]["vitesse"], env["vent"]["direction"], env["courant"]["vitesse"],
                                     env["courant"]["direction"], env["visibilite"],
                                     env.get("nuages", NUAGES_DEFAUT), env.get("pluie", PLUIE_DEFAUT),
                                     facteur_rafale_preparation(env))
    debut = lire_date(preparation["debut"])
    # J12 : environnement de la zone (marée, courants) pour les champs du poste instructeur, et zones préparées.
    monde = Monde(dt=PAS_NOMINAL, environnement=fournisseur_environnement(zone, debut, int(preparation.get("_graine", 0)),
                                                                          True, preparation.get("_maree_monde")),
                  reglages_environnement=reglages)
    monde.zones_environnement = zones_preparation(preparation)
    monde.portes_forcees = frozenset(preparation.get("_portes_forcees", ()))
    verifier_portes_forcees(monde)
    return Exercice(nom=preparation["nom"], titre=preparation["titre"], graine=int(preparation.get("_graine", 0)),
                    acceleration=1.0, pause=False, zone=zone, monde=monde, navires={}, navire_joue="",
                    debut=lire_date(preparation["debut"]))


@dataclass
class Salle:
    """Direction de l'exercice (voir l'en-tête du module)."""

    preparation: dict[str, Any]
    exercice: Any                                     # Exercice : aperçu en préparation, complet en cours
    boucle: Any                                       # BouclePhysique en cours, BoucleArretee en préparation
    etat: str = EXERCICE_PREPARATION
    # Journaux de session : dossier des enregistrements (None : aucun journal), ligne de commande et réglages notés.
    enregistrements: Path | None = None
    ligne_de_commande: Sequence[str] = ()
    reglages_session: Mapping[str, Any] = field(default_factory=dict)
    acceleration: float = 1.0
    session: Any = None                               # JournauxSession du lancement en cours
    scenario_source: Path | None = None               # fichier du scénario servi tel quel (--scenario)
    zone_option: str | None = None
    _apercu_en_secours: bool = False                  # 0.24.0 : aperçu sans navires, à relire au prochain changement
    # Rappels après chaque pas (serveur réseau) et messages (journal du serveur, sorties).
    # J20 : rappels et installations des radars ajoutés et retirés en direct par copie à l'écriture (une nouvelle liste
    # remplace l'ancienne, jamais modifiée en place) : le thread physique parcourt sans verrou la liste qu'il a lue.
    rappels_apres_pas: list[Callable[[Monde], None]] = field(default_factory=list)
    # Appelés avec (exercice, boucle) quand l'exercice servi change (serveur réseau : `ServeurReseau.installer` ; J20 :
    # `ServeurRadar.installer` de chaque radar en service).
    installations: list[Callable[[Any, Any], None]] = field(default_factory=list)
    journal: Callable[[str], None] = print
    sortie: Callable[[str], None] = print
    lire_instantane: Callable[[], Any] | None = None
    lancements: int = 0
    # 0.16.0 (J9a, déroulé en quatre temps) : temps de l'exercice déclenché. Faux en préparation et après un lancement
    # en pause (les cabines règlent instruments et commandes, qui prennent effet au déclenchement) ; vrai dès que le
    # temps a été déclenché (ensuite, pause et reprise pour débriefer, par le message simulation).
    declenche: bool = False
    # ETDEL, 16/12/2026 (§ 6.5) : cabine → appareils allumés au dernier arrêt, rallumés au lancement suivant ; vide au
    # démarrage du serveur.
    appareils_allumes: dict[str, set[str]] = field(default_factory=dict)
    _dossier: tempfile.TemporaryDirectory | None = None
    _verrou: threading.Lock = field(default_factory=threading.Lock)

    # --- Construction --------------------------------------------------------------------------------
    @classmethod
    def en_preparation(cls, preparation: Mapping[str, Any], repli: bool = False, **options: Any) -> Salle:
        """Salle en préparation, aperçu construit (ErreurBibliotheque, ErreurPreparation si la préparation est
        impossible). `repli` (0.24.0, zone non demandée) : une zone abîmée n'empêche pas le serveur de démarrer."""
        salle = cls(dict(preparation), None, None, **options)
        try:
            salle.exercice = salle.construire(apercu=True)
        except Exception as panne:
            if not repli:
                raise
            salle.exercice = salle._zone_de_repli(panne)
        salle.boucle = BoucleArretee(salle.exercice.monde, salle.acceleration)
        return salle

    @classmethod
    def depuis_exercice(cls, exercice: Any, boucle: Any, preparation: Mapping[str, Any] | None = None,
                        **options: Any) -> Salle:
        """Salle d'un exercice déjà construit et dont la boucle est fournie (--scenario, essais) : en cours."""
        if preparation is None:
            preparation = preparation_depuis_exercice(exercice)
        options.setdefault("declenche", True)
        return cls(dict(preparation), exercice, boucle, etat=EXERCICE_EN_COURS, **options)

    @property
    def dossier_temporaire(self) -> Path:
        if self._dossier is None:
            self._dossier = tempfile.TemporaryDirectory(prefix="pytheas_salle_")
        return Path(self._dossier.name)

    def ecrire_preparation(self) -> Path:
        """Préparation écrite en scénario dans le dossier temporaire de la salle ; rend le chemin du fichier."""
        chemin = self.dossier_temporaire / f"{self.preparation['nom']}.toml"
        ecrire_scenario(self.preparation, chemin,
                        "# ETDEL © 2026 — préparation du poste instructeur, écrite par le serveur (J6a)\n")
        return chemin

    def construire(self, apercu: bool) -> Any:
        """Exercice de la préparation (aperçu ou complet) ; ErreurBibliotheque si la bibliothèque le refuse."""
        from pytheas.serveur.scenario.exercice import charger_exercice

        if not navires_valides(self.preparation):
            return exercice_vide(self.preparation)
        if self.scenario_source is not None and not apercu:
            # 0.22.0 : date de la préparation (option --debut comprise) : marée, courants, soleil, Lune.
            return charger_exercice(self.scenario_source, zone=self.zone_option,
                                    debut=lire_date(self.preparation["debut"]))
        return charger_exercice(self.ecrire_preparation(), apercu=apercu)

    def _zone_de_repli(self, panne: object) -> Any:
        """0.24.0 : préparation SANS navire dont la zone manque : première zone lisible, sinon la zone vierge, qui ne lit
        aucun fichier. Réglages et zones dessinées gardés. Une préparation avec navires n'est jamais remplacée."""
        self.journal(f"zone de la préparation : {panne}")
        self.scenario_source = self.zone_option = None
        reste = {cle: valeur for cle, valeur in self.preparation.items() if cle != "_maree"}
        for zone in zones_de_depart():
            self.preparation = {**reste, "zone": zone}
            try:
                return exercice_vide(self.preparation)
            except Exception as autre:
                self.journal(f"zone « {zone} » illisible : {autre}")
        self.preparation = {**reste, "zone": ""}
        return exercice_vide(self.preparation)

    def _apercu_de_secours(self, panne: object) -> Any:
        """0.24.0 : aperçu impossible (zone ou modèle retiré, fichier abîmé) : la préparation reste telle quelle, le
        Lancer la refusera avec son motif ; à l'écran sa zone si elle se lit, sans navire, sinon la zone vierge."""
        self.journal(f"aperçu impossible ({panne}) : préparation gardée, navires absents de l'aperçu")
        self._apercu_en_secours = True
        sans_navire = {**self.preparation, "navires": []}
        try:
            return exercice_vide(sans_navire)
        except Exception:
            return exercice_vide({**sans_navire, "zone": "", "_maree": None})

    def suivre_dossiers(self, zones_modifiees: Collection[str] = ()) -> bool:
        """0.24.0 : dossiers changés, serveur ouvert, en préparation : préparation sans navire et sans zone → première
        zone lisible ; zone modifiée ou copie finie → aperçu relu. Une préparation avec navires dont la zone a disparu
        reste intacte : le poste le signale, et elle reprend au retour du dossier. True si l'aperçu a changé."""
        if self.etat != EXERCICE_PREPARATION or self.boucle is None:      # boucle : --scenario pas encore lancé
            return False
        zone = self.preparation["zone"]
        if not zone_installee(zone):
            if self.preparation["navires"] or not (zone or lister_zones()):
                return False
            exercice = self._zone_de_repli(f"« {zone} » absente" if zone else "aucune jusque-là")
        elif zone in zones_modifiees or self._apercu_en_secours:
            try:
                exercice = self.construire(apercu=True)
            except Exception as panne:
                self.journal(f"aperçu non relu : {panne}")
                return False
            self._apercu_en_secours = False
        else:
            return False
        self._garder_eclairage(exercice)
        self.exercice = exercice
        self.boucle = BoucleArretee(exercice.monde, self.boucle.acceleration)
        for installer in self.installations:
            installer(exercice, self.boucle)
        return True

    # --- Préparation ---------------------------------------------------------------------------------
    def preparer(self, preparation: Mapping[str, Any]) -> None:
        """Nouvelle préparation (déjà vérifiée par `lire_preparation`) : aperçu reconstruit. ErreurPreparation et
        ErreurBibliotheque (rien ne change) si elle est impossible ; RuntimeError pendant un exercice en cours."""
        if self.etat != EXERCICE_PREPARATION:
            raise RuntimeError("exercice en cours : l'arrêter avant de changer la préparation")
        ancienne, ancienne_source, ancienne_option = self.preparation, self.scenario_source, self.zone_option
        self.preparation, self.scenario_source, self.zone_option = dict(preparation), None, None
        try:
            try:
                exercice = self.construire(apercu=True)
            except Exception:
                exercice = self._marquer_fautifs()
        except Exception:
            self.preparation, self.scenario_source, self.zone_option = ancienne, ancienne_source, ancienne_option
            raise
        self._apercu_en_secours = False
        self._garder_eclairage(exercice)
        self.exercice = exercice
        self.boucle = BoucleArretee(exercice.monde, self.boucle.acceleration if self.boucle else self.acceleration)
        for installer in self.installations:
            installer(exercice, self.boucle)

    def _marquer_fautifs(self) -> Any:
        """Aperçu refusé : navires ajoutés un à un, ceux qui le font refuser marqués de leur motif (à terre, contact,
        modèle illisible…) ; rend l'aperçu des autres. L'exception remonte si même sans eux il est impossible (zone)."""
        complete, retenus = self.preparation, []
        for navire in navires_valides(complete):
            self.preparation = {**complete, "navires": [*retenus, navire]}
            try:
                self.construire(apercu=True)
                retenus.append(navire)
            except Exception as panne:
                navire["motif"] = str(panne)
        self.preparation = complete
        return self.construire(apercu=True)

    def _garder_eclairage(self, exercice: Any) -> None:
        """Heure d'éclairage réglée en préparation (§ 10.2 : à tout moment), redéposée dans le monde qui remplace
        l'aperçu : au chargement, elle est journalisée au pas 0 et rejouée."""
        ancien = self.exercice.monde
        if exercice.monde is not ancien and ancien.eclairage["changement"]:
            exercice.monde.regler_eclairage(ancien.eclairage["decalage"], ancien.eclairage["transition"])

    def _garder_appareils(self, monde: Any) -> None:
        """Arrêt : appareils allumés de chaque cabine de l'exercice gardés pour le lancement suivant (§ 6.5)."""
        allumes: dict[str, set[str]] = {}
        for navire in navires_valides(self.preparation):
            if navire["cabine"]:
                allumes.setdefault(navire["cabine"], set()).update(
                    monde.reglage_cabine(navire["nom"], "afficheurs_allumes", []))
        self.appareils_allumes.update(allumes)

    def _rallumer_appareils(self, monde: Any) -> None:
        """Lancement : ils sont rallumés sur le navire qu'a maintenant leur cabine ; journalisé au pas 0, donc rejoué."""
        for navire in navires_valides(self.preparation):
            allumes = self.appareils_allumes.get(navire["cabine"])
            if allumes:
                monde.poser_reglage(navire["nom"], "afficheurs_allumes", sorted(allumes))

    def charger(self, nom: str) -> None:
        """Scénario de la bibliothèque chargé dans la préparation (en préparation seulement)."""
        if self.etat != EXERCICE_PREPARATION:
            raise RuntimeError("exercice en cours : l'arrêter avant de charger un scénario")
        if nom not in lister_scenarios():
            raise ErreurPreparation(f"scénario inconnu : « {nom} »")
        preparation = preparation_depuis_scenario(nom)
        for texte in preparation["_remplacements"]:
            self.journal(f"scénario « {nom} », {texte}")
        self.preparer(preparation)

    def enregistrer(self, nom: str, titre: str, remplacer: bool) -> Path:
        """Préparation enregistrée dans <enregistrements>/scenarios/<nom>.toml (0.13.2 ; jamais dans la bibliothèque,
        dont un nom est refusé) ; rend le chemin."""
        if not MOTIF_NOM_SCENARIO.fullmatch(nom):
            raise ErreurPreparation(f"nom de scénario « {nom} » : lettres minuscules sans accent, chiffres et _")
        if not navires_valides(self.preparation):
            raise ErreurPreparation("préparation sans navire valide : rien à enregistrer")
        if nom in lister_scenarios_bibliotheque():
            raise ErreurPreparation(f"« {nom} » est un scénario de la bibliothèque, qui n'est jamais remplacé : "
                                    "choisir un autre nom")
        chemin = dossier_scenarios_enregistres() / f"{nom}.toml"
        if chemin.exists() and not remplacer:
            raise ErreurPreparation(f"le scénario « {nom} » existe déjà (cocher « remplacer » pour l'écraser)")
        # ETDEL, 14/11/2026 : un scénario enregistré porte le nom donné par l'instructeur, pas « Exercice en préparation ».
        preparation = {**self.preparation, "titre": titre or nom}
        temporaire = self.dossier_temporaire / f"enregistrement_{nom}.toml"
        ecrire_scenario(preparation, temporaire,
                        f"# ETDEL © 2026 — scénario « {nom} » enregistré depuis le poste instructeur (J6a)\n"
                        "# Format : pytheas/commun/bibliotheque.py (scenario.toml, version 1). Positions WGS84 en "
                        "degrés décimaux.\n\n")
        lire_scenario(temporaire)             # relu avant de remplacer quoi que ce soit (ErreurBibliotheque)
        chemin.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(temporaire, chemin)
        return chemin

    @staticmethod
    def supprimer(nom: str) -> Path:
        """Scénario supprimé, livré (bibliotheque/scenarios) comme enregistré (ETDEL, 17/12/2026 : aucun n'est imposé
        dans la liste) : le fichier servi sous ce nom (`chemin_scenario`) ; un enregistré du même nom, masqué par le livré,
        revient alors dans la liste. Rend le chemin supprimé ; ErreurPreparation sinon."""
        if nom not in lister_scenarios():           # noms tirés des fichiers présents : aucun chemin forgé
            raise ErreurPreparation(f"scénario inconnu : « {nom} »")
        chemin = chemin_scenario(nom)
        try:
            chemin.unlink()
        except OSError as panne:                    # lecture seule, fichier ouvert : refus rendu au poste
            raise ErreurPreparation(f"scénario « {nom} » non supprimé : {panne}") from panne
        return chemin

    # --- Lancement et arrêt ----------------------------------------------------------------------------
    def lancer(self, exercice_complet: Any | None = None, pause: bool = False) -> None:
        """Préparation → en cours : exercice complet construit (sauf s'il est donné), journaux de session ouverts,
        boucle physique démarrée hors pause. ErreurBibliotheque si l'exercice ne peut pas être construit.

        0.16.0 (J9a) : `pause` vrai (lancement par le poste instructeur) : exercice ouvert en pause, temps figé et pas
        encore déclenché (`declencher`) ; faux : temps déclenché aussitôt (scénario servi tel quel, essais)."""
        from pytheas.serveur.boucle import BouclePhysique
        from pytheas.serveur.publication import instantane_initial

        if self.etat == EXERCICE_EN_COURS:
            raise RuntimeError("exercice déjà en cours")
        if not navires_valides(self.preparation):
            raise ErreurPreparation("aucun navire valide dans la préparation : rien à lancer")
        acceleration = self.boucle.acceleration if self.boucle is not None else self.acceleration
        exercice = self.construire(apercu=False) if exercice_complet is None else exercice_complet
        self._garder_eclairage(exercice)
        self.exercice = exercice
        # 0.16.0 : lancé en pause (temps pas encore déclenché) : un réglage d'environnement du pas 0 est une condition
        # initiale, sans rampe.
        exercice.monde.sans_rampe_au_depart = bool(pause)
        self._rallumer_appareils(exercice.monde)
        self.session = self._ouvrir_session(exercice, acceleration, pause)
        boucle = BouclePhysique(exercice.monde, acceleration=acceleration, apres_pas=self._apres_pas)
        boucle.pause(pause)
        self.boucle = boucle
        for installer in self.installations:       # instantané initial publié avant le premier pas
            installer(exercice, boucle)
        if self.session is not None:
            self.session.etat_initial(instantane_initial(exercice.monde))
        self.etat = EXERCICE_EN_COURS
        self.declenche = not pause
        self.lancements += 1
        boucle.start()
        if self.session is not None and self.lire_instantane is not None:
            self.session.suivre(boucle, self.lire_instantane)
        self.journal(f"exercice lancé : « {exercice.nom} » ({exercice.titre}), "
                     f"{len(exercice.navires)} navire(s), accélération ×{acceleration:g}")

    def arreter(self, motif: str = "arrêt par l'instructeur", code: int = 0) -> None:
        """En cours → préparation : boucle arrêtée, journaux fermés, aperçu reconstruit (navires à leur départ)."""
        if self.etat != EXERCICE_EN_COURS:
            raise RuntimeError("aucun exercice en cours")
        self._garder_appareils(self.exercice.monde)
        self.terminer(motif, code)
        try:
            exercice = self.construire(apercu=True)
        except Exception as panne:             # 0.24.0 : la boucle est arrêtée : ne pas rester « en cours » sans elle
            exercice = self._apercu_de_secours(panne)
        self.exercice = exercice
        self.boucle = BoucleArretee(exercice.monde, self.acceleration)
        self.etat = EXERCICE_PREPARATION
        self.declenche = False
        for installer in self.installations:
            installer(exercice, self.boucle)
        self.journal(f"exercice arrêté ({motif}) : retour en préparation")

    def declencher(self) -> None:
        """0.16.0 (J9a) : déclenchement du temps d'un exercice lancé en pause : la boucle physique repart ; les
        commandes et réglages déposés par les cabines pendant la pause prennent effet au premier pas. Noté dans le
        journal des cabines du monde (genre « declenchement », sans effet sur la physique). RuntimeError hors d'un
        exercice en cours, ou si le temps est déjà déclenché."""
        if self.etat != EXERCICE_EN_COURS:
            raise RuntimeError("aucun exercice en cours : le lancer d'abord")
        if self.declenche:
            raise RuntimeError("temps déjà déclenché (pause et reprise : boutons de la simulation)")
        self.exercice.monde.noter_cabine({"genre": "declenchement"})
        self.declenche = True
        self.boucle.pause(False)
        self.journal("déclenchement du temps de l'exercice")

    def terminer(self, motif: str, code: int) -> None:
        """Boucle arrêtée et journaux fermés (arrêt de l'exercice ou du serveur) ; l'état ne change pas."""
        boucle = self.boucle
        if boucle is not None:
            if hasattr(boucle, "acceleration"):
                self.acceleration = float(boucle.acceleration)
            boucle.arreter()
        if self.session is not None:
            fermer_session(self.session, self.exercice.monde, boucle, motif, code)
            self.session = None

    def deplacer(self, nom: str, n: float, e: float, cap: float, vitesse: float = 0.0) -> bool:
        """Exercice en cours, en pause ou non (§ 10.2) : navire `nom` déplacé au début du pas suivant (journalisé) :
        milieu en (n, e), cap vrai `cap` (rad), vitesse fond `vitesse` (m/s, en avant) ; un navire figé est libéré
        d'abord (ordres remis à zéro). Rend vrai s'il a été libéré. ErreurPreparation (motif pour l'instructeur) si
        aucun exercice n'est en cours, si le navire est inconnu, si la vitesse sort de [0, 30 nœuds] ou si la position est hors de l'emprise,
        à terre ou échouée. 0.31.0 : un navire à quai (`discrets["quai"]`) est recollé par `exercice.accoster` (à moins
        d'une largeur d'une face, sinon refus avec motif, navire inchangé), à vitesse nulle ; le journal garde la
        position collée."""
        from pytheas.commun.bibliotheque import ErreurBibliotheque
        from pytheas.serveur.scenario.exercice import controler_position

        if self.etat != EXERCICE_EN_COURS:
            raise ErreurPreparation("aucun exercice en cours")
        exercice = self.exercice
        monde = exercice.monde
        if not monde.present(nom) or nom not in exercice.navires:
            raise ErreurPreparation(f"navire inconnu : « {nom} »")
        n, e, cap, vitesse = float(n), float(e), float(cap), float(vitesse)
        if not 0.0 <= vitesse <= VITESSE_DEPLACEMENT_MAX:
            raise ErreurPreparation(f"navire « {nom} » : vitesse de 0 à 30 nœuds attendue")
        zone = exercice.zone
        lat, lon = (float(valeur) for valeur in zone.plan.vers_wgs84(n, e))
        cap_grille = angle_0_2pi(cap - math.radians(float(zone.plan.convergence(lat, lon))))
        try:
            # J12 : hauteurs d'eau à la marée du moment (pas en attente).
            hauteurs_points = getattr(monde.environnement, "hauteurs_points", None)
            hauteurs_eau = (None if hauteurs_points is None
                            else (lambda pn, pe: hauteurs_points(monde.numero_pas, pn, pe)))
            if nom in monde.etats and "quai" in monde.etats[nom].discrets:      # 0.31.0 : navire à quai recollé (ou refusé), vitesse nulle
                from pytheas.serveur.scenario.exercice import accoster
                n, e, cap_grille = accoster(zone, getattr(monde.environnement, "obstacles", ()),
                                            exercice.navires[nom].donnees, n, e, cap_grille,
                                            f"navire « {nom} »", hauteurs_eau)
                lat, lon = (float(valeur) for valeur in zone.plan.vers_wgs84(n, e))
                cap = cap_grille + math.radians(float(zone.plan.convergence(lat, lon)))
                vitesse = 0.0
            else:
                controler_position(zone, exercice.navires[nom].donnees["dimensions"], n, e, cap_grille,
                                   f"navire « {nom} »", "après le déplacement", hauteurs_eau=hauteurs_eau)
        except ErreurBibliotheque as panne:
            raise ErreurPreparation(str(panne)) from panne
        libere = nom in monde.etats and "fige" in monde.etats[nom].discrets     # PNJ ajouté en pause : pas encore au monde
        if libere:
            monde.liberer(nom)
        monde.deplacer(nom, n, e, cap_grille, vitesse)
        self.journal(f"navire « {nom} » déplacé par l'instructeur en {lat:.6f}, {lon:.6f} (n = {n:.1f} m, "
                     f"e = {e:.1f} m), cap {math.degrees(angle_0_2pi(cap)):05.1f}°, {vitesse / NOEUD:.1f} nœuds"
                     + (" ; libéré (ordres remis à zéro)" if libere else ""))
        return libere

    def preparation_deplacee(self, nom: str, n: float, e: float, cap: float, vitesse: float = 0.0) -> dict[str, Any]:
        """0.15.2, en préparation : préparation publiée (forme du message preparation) où le navire `nom` part de (n, e),
        au cap vrai `cap` et à la vitesse `vitesse` ; à vérifier par `lire_preparation`. ErreurPreparation pour un
        navire inconnu."""
        if self.etat != EXERCICE_PREPARATION:
            raise RuntimeError("exercice en cours : déplacement par la préparation impossible")
        preparation = preparation_publiee(self.preparation)
        for navire in preparation["navires"]:
            if navire["nom"] == nom:
                navire.update({"n": float(n), "e": float(e), "lat": None, "lon": None, "cap": float(cap),
                               "vitesse": float(vitesse)})
                return preparation
        raise ErreurPreparation(f"navire inconnu : « {nom} »")

    # --- 0.18.0 (J10) : PNJ et routes ------------------------------------------------------------------
    def preparation_pnj(self, action: str, navire: Mapping[str, Any] | None, nom: str | None) -> dict[str, Any]:
        """En préparation : préparation publiée (forme du message preparation) où le PNJ `navire` est ajouté (sans
        cabine, position n, e) ou le navire `nom` retiré ; à vérifier par `lire_preparation`."""
        if self.etat != EXERCICE_PREPARATION:
            raise RuntimeError("exercice en cours : trafic par la préparation impossible")
        preparation = preparation_publiee(self.preparation)
        if action == "ajouter":
            assert navire is not None
            if any(autre["nom"] == navire["nom"] for autre in preparation["navires"]):
                raise ErreurPreparation(f"navire « {navire['nom']} » déjà dans la préparation")
            preparation["navires"].append({
                "nom": navire["nom"], "modele": navire["modele"], "titre": navire.get("titre") or navire["modele"],
                "cabine": "", "lat": None, "lon": None, "n": float(navire["n"]), "e": float(navire["e"]),
                "cap": float(navire["cap"]), "vitesse": float(navire["vitesse"]), "instruments": list(INSTRUMENTS),
                "livree": str(navire.get("livree", "")), "route": navire.get("route"),
                "statut": str(navire.get("statut", "")), "nom_ais": str(navire.get("nom_ais", ""))})
            return preparation
        avant = len(preparation["navires"])
        preparation["navires"] = [autre for autre in preparation["navires"] if autre["nom"] != nom]
        if len(preparation["navires"]) == avant:
            raise ErreurPreparation(f"navire inconnu : « {nom} »")
        return preparation

    def preparation_route(self, nom: str, route: Mapping[str, Any] | None) -> dict[str, Any]:
        """En préparation : préparation publiée où le navire `nom` a la route `route` (None : sans route)."""
        if self.etat != EXERCICE_PREPARATION:
            raise RuntimeError("exercice en cours : route par la préparation impossible")
        preparation = preparation_publiee(self.preparation)
        for navire in preparation["navires"]:
            if navire["nom"] == nom:
                if route is not None and navire["cabine"]:
                    raise ErreurPreparation(f"navire « {nom} » : une route seulement pour un navire sans cabine "
                                            f"(attribué à « {navire['cabine']} »)")
                if route is not None:          # même contrôle qu'en direct : la route précédente reste si refusée
                    from pytheas.commun.zone import charger_zone

                    controler_route(route, charger_zone(preparation["zone"]), nom)
                navire["route"] = None if route is None else dict(route)
                return preparation
        raise ErreurPreparation(f"navire inconnu : « {nom} »")

    def preparation_livree(self, nom: str, livree: str) -> dict[str, Any]:
        """0.26.0 : en préparation : préparation publiée où le navire `nom` a la livrée `livree` ; ErreurPreparation
        pour un navire ou une livrée inconnus (le navire n'est pas mis hors de la préparation)."""
        if self.etat != EXERCICE_PREPARATION:
            raise RuntimeError("exercice en cours : livrée par la préparation impossible")
        preparation = preparation_publiee(self.preparation)
        for navire in preparation["navires"]:
            if navire["nom"] == nom:
                if livree not in ("", LIVREE_HASARD) and livree not in livrees_modele(chemin_navire(navire["modele"])):
                    raise ErreurPreparation(f"navire « {nom} » : livrée inconnue « {livree} » du modèle "
                                            f"{navire['modele']}")
                navire["livree"] = str(livree)
                return preparation
        raise ErreurPreparation(f"navire inconnu : « {nom} »")

    def regler_livree(self, nom: str, livree: str) -> str:
        """0.26.0 (§ 9.4) : en cours : livrée du navire `nom` changée en place, sans le retirer ni le recréer (aucun
        effet sur le monde ; notée aux événements du journal de session) ; rend la livrée appliquée ;
        ErreurPreparation sinon."""
        from pytheas.commun.bibliotheque import ErreurBibliotheque
        from pytheas.serveur.scenario.exercice import changer_livree

        exercice = self._controler_pnj_direct()
        try:
            appliquee = changer_livree(exercice, nom, livree)
        except ErreurBibliotheque as panne:
            raise ErreurPreparation(str(panne)) from panne
        monde = exercice.monde
        monde.evenements.append({"pas": monde.numero_pas, "navire": nom, "genre": "route", "quoi": "livree",
                                 "livree": appliquee})
        self.journal(f"Trafic : livrée de « {nom} » : « {appliquee or 'par défaut'} »")
        return appliquee

    def _controler_pnj_direct(self) -> Any:
        if self.etat != EXERCICE_EN_COURS:
            raise ErreurPreparation("aucun exercice en cours")
        return self.exercice

    def preparer_pnj(self, navire: Mapping[str, Any]) -> tuple[Any, Any]:
        """En cours : PNJ préparé pour un ajout en direct (`exercice.preparer_pnj`, PNJ cinématique : quelques
        millisecondes) ; ErreurPreparation (motif pour l'instructeur) pour un nom pris, un modèle inconnu, une
        livrée inconnue, une route hors de l'emprise, une position hors de l'emprise, à terre ou échouée."""
        from pytheas.commun.bibliotheque import ErreurBibliotheque
        from pytheas.serveur.scenario.exercice import preparer_pnj

        exercice = self._controler_pnj_direct()
        nom = str(navire["nom"])
        if not MOTIF_NOM_NAVIRE.fullmatch(nom):
            raise ErreurPreparation(f"nom de navire « {nom} » : de 1 à {LONGUEUR_NOM_MAX} lettres sans accent, "
                                    "chiffres, _ ou - attendus")
        if nom in exercice.monde.modeles or nom in exercice.navires:
            raise ErreurPreparation(f"navire « {nom} » déjà présent")
        if navire["modele"] not in {element["modele"] for element in bibliotheque_salle()["navires"]}:
            raise ErreurPreparation(f"navire « {nom} » : modèle inconnu « {navire['modele']} »")
        livree = str(navire.get("livree", "") or "")
        if livree and livree != LIVREE_HASARD and livree not in livrees_modele(
                chemin_navire(navire["modele"])):
            raise ErreurPreparation(f"navire « {nom} » : livrée inconnue « {livree} » du modèle {navire['modele']}")
        if not 0.0 <= float(navire["vitesse"]) <= VITESSE_DEPLACEMENT_MAX:
            raise ErreurPreparation(f"navire « {nom} » : vitesse de 0 à 30 nœuds attendue")
        if navire.get("route") is not None:
            controler_route(navire["route"], exercice.zone, nom)
        if not exercice.zone.dans_emprise(float(navire["n"]), float(navire["e"])):
            raise ErreurPreparation(f"navire « {nom} » hors de l'emprise de la zone")
        try:
            return preparer_pnj(exercice, navire)
        except ErreurBibliotheque as panne:
            raise ErreurPreparation(str(panne)) from panne

    def ajouter_pnj(self, depot: Any, navire_exercice: Any) -> None:
        """En cours : PNJ préparé ajouté au début du pas suivant (journalisé) ; publié dès qu'il est au monde."""
        exercice = self._controler_pnj_direct()
        exercice.monde.ajouter_en_direct(depot)
        exercice.navires[depot.nom] = navire_exercice
        self.journal(f"Trafic : « {depot.nom} » ({navire_exercice.modele_bibliotheque}) ajouté par l'instructeur"
                     + (f", livrée « {navire_exercice.livree} »" if navire_exercice.livree else ""))

    def retirer_pnj(self, nom: str) -> None:
        """En cours : navire sans cabine retiré au début du pas suivant (journalisé) ; ErreurPreparation sinon."""
        exercice = self._controler_pnj_direct()
        navire = exercice.navires.get(nom)
        if navire is None or not exercice.monde.present(nom):
            raise ErreurPreparation(f"navire inconnu : « {nom} »")
        if navire.joue:
            raise ErreurPreparation(f"navire « {nom} » attribué à une cabine : seul un navire de trafic se retire en direct")
        exercice.monde.retirer_en_direct(nom)
        del exercice.navires[nom]
        self.journal(f"Trafic : « {nom} » retiré par l'instructeur")

    def regler_route(self, nom: str, route: Mapping[str, Any] | None) -> None:
        """En cours : route du PNJ `nom` (None : sans route, il garde cap et vitesse) au début du pas suivant
        (journalisée) ; ErreurPreparation sinon."""
        exercice = self._controler_pnj_direct()
        navire = exercice.navires.get(nom)
        if navire is None or not exercice.monde.present(nom):
            raise ErreurPreparation(f"navire inconnu : « {nom} »")
        if navire.joue:
            raise ErreurPreparation(f"navire « {nom} » attribué à une cabine : une route seulement pour un navire de trafic")
        from pytheas.serveur.scenario.exercice import controler_statuts

        if route is not None:
            controler_route(route, exercice.zone, nom)
        try:
            controler_statuts(navire, "", route)            # 0.26.0 : « peche » à un navire qui en a les feux
            exercice.monde.regler_route(nom, route)
        except (KeyError, ValueError) as panne:
            raise ErreurPreparation(f"route de « {nom} » refusée ({panne})") from panne
        self.journal(f"route de « {nom} » réglée par l'instructeur : "
                     + ("sans route" if route is None else f"{len(route['points'])} point(s), fin {route['fin']}"))

    def routes_en_vigueur(self) -> dict[str, Any]:
        """Routes de l'exercice en cours (salle.routes : nom → route, les dépôts en attente compris) ; {} en
        préparation."""
        if self.etat != EXERCICE_EN_COURS or self.exercice is None:
            return {}
        monde = self.exercice.monde
        routes = {}
        for nom, etat in list(monde.etats.items()):
            suivi = etat.discrets.get("route")
            if suivi is not None:
                routes[nom] = suivi["route"]
        with monde._verrou_environnement:
            for nom, route in monde._routes_en_attente:
                if route is None:
                    routes.pop(nom, None)
                else:
                    routes[nom] = route
        return routes

    def liberer(self, nom: str) -> None:
        """Navire figé libéré au début du pas suivant (journalisé) ; ErreurPreparation sinon."""
        if self.etat != EXERCICE_EN_COURS:
            raise ErreurPreparation("aucun exercice en cours")
        monde = self.exercice.monde
        if nom not in monde.etats:
            raise ErreurPreparation(f"navire inconnu : « {nom} »")
        if "fige" not in monde.etats[nom].discrets:
            raise ErreurPreparation(f"le navire « {nom} » n'est pas figé")
        monde.liberer(nom)
        self.journal(f"navire « {nom} » libéré par l'instructeur")

    # --- Interne ------------------------------------------------------------------------------------
    def _apres_pas(self, monde: Monde) -> None:
        for rappel in self.rappels_apres_pas:
            rappel(monde)
        session = self.session
        if session is not None:
            session.apres_pas(monde)

    def _ouvrir_session(self, exercice: Any, acceleration: float, pause: bool = False) -> Any:
        """Dossier de session du lancement (annoncé par la ligne SESSION) ; None sans enregistrements ou s'il ne
        peut pas être créé (message, et l'exercice continue sans journaux)."""
        from pytheas.serveur.journaux import LIGNE_SESSION, JournauxSession

        if self.enregistrements is None:
            return None
        scenario = self.scenario_source if self.scenario_source is not None else self.ecrire_preparation()
        try:
            session = JournauxSession.creer(self.enregistrements, exercice, scenario, self.zone_option,
                                            list(self.ligne_de_commande),
                                            {**self.reglages_session, "acceleration": acceleration, "pause": pause,
                                             "lancement": self.lancements + 1},
                                            signaler=lambda texte: print(texte, file=sys.stderr, flush=True))
        except OSError as panne:
            print(f"journaux de session impossibles dans {self.enregistrements} ({panne}) : l'exercice "
                  "continue sans journaux", file=sys.stderr, flush=True)
            return None
        self.sortie(f"{LIGNE_SESSION}{session.dossier}")
        return session

    def fermer(self) -> None:
        """Dossier temporaire supprimé (arrêt du serveur)."""
        if self._dossier is not None:
            self._dossier.cleanup()
            self._dossier = None


def preparation_depuis_exercice(exercice: Any) -> dict[str, Any]:
    """Préparation tirée d'un exercice construit (navires à leur état courant) : salle d'un exercice servi par
    --scenario sans fichier connu (essais)."""
    plan = exercice.zone.plan
    navires = []
    rang = 0
    for nom, navire in exercice.navires.items():
        etat = exercice.monde.etats[nom]
        n, e, psi_g = float(etat.eta[0]), float(etat.eta[1]), float(etat.eta[5])
        lat, lon = (float(valeur) for valeur in plan.vers_wgs84(n, e))
        cabine = ""
        if navire.joue:
            rang += 1
            cabine = getattr(navire, "cabine", "") or f"Cabine {rang}"
        navires.append({"nom": nom, "modele": navire.modele_bibliotheque,
                        "titre": navire.donnees["identite"]["nom"], "cabine": cabine, "lat": lat, "lon": lon,
                        "n": n, "e": e, "cap": angle_0_2pi(psi_g + math.radians(float(plan.convergence(lat, lon)))),
                        "vitesse": float(math.hypot(etat.nu[0], etat.nu[1])),
                        "instruments": list(getattr(navire, "instruments", INSTRUMENTS)),
                        "livree": str(getattr(navire, "livree", "")),
                        "nom_ais": str(getattr(navire, "nom_ais", "")),
                        "route": None if navire.joue or "route" not in etat.discrets
                        else etat.discrets["route"]["route"],
                        "statut": "" if navire.joue else str(etat.discrets.get("statut", ""))})
    from pytheas.serveur.environnement.maree_monde import PORT_DEFAUT

    reglages = exercice.monde.reglages_environnement
    maree = getattr(exercice.monde.environnement, "monde", None)
    return {"nom": exercice.nom, "titre": exercice.titre, "zone": exercice.zone.nom,
            "debut": exercice.debut.isoformat().replace("+00:00", "Z"), "environnement": message_reglages(reglages),
            "navires": navires, "_graine": exercice.graine, "_description": "",
            "_maree_monde": {} if maree is None else {
                "maree_coefficient": maree.coefficient, "maree_port": PORT_DEFAUT,
                "maree_pm": datetime.fromtimestamp(maree.origine, timezone.utc).isoformat().replace("+00:00", "Z")},
            "zones": [message_zone_environnement(zone) for zone in exercice.monde.zones_environnement]}


def fermer_session(session: Any, monde: Monde, boucle: Any, motif: str, code: int) -> None:
    """Ferme les journaux de session : derniers ordres et réglages relevés (boucle arrêtée), état final, « fin »."""
    from pytheas.serveur.journaux import DELAI_FERMETURE
    from pytheas.serveur.publication import prendre_instantane

    if session.ferme:
        return
    au_repos = boucle is None or not boucle.is_alive()
    if au_repos:
        session.relever(monde)
    final = prendre_instantane(monde) if au_repos else None
    if not session.fermer({"pas": monde.numero_pas, "heure": monde.heure, "motif": motif, "code": code}, final):
        print(f"journaux de session : écriture inachevée en {DELAI_FERMETURE:g} s (sortie bloquée ?), "
              f"abandonnée : {session.dossier}", file=sys.stderr, flush=True)

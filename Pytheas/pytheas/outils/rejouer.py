# ETDEL © 2026 — rejeu d'une session du serveur hors temps réel : comparaison au bit près, trace fine pour l'analyse
"""Rejeu d'une session enregistrée par le serveur (dossier de session, `pytheas.serveur.journaux`), hors temps réel.

    python -m pytheas.outils.rejouer <dossier de session> [--jusqu-au-pas N] [--chaque-pas] [--sortie FICHIER]
    python -m pytheas.outils.rejouer derniere           la session la plus récente
    python -m pytheas rejouer ...                       Pytheas.exe rejouer ...     (même chose)

La session se donne par son dossier, par son nom dans `<[chemins] enregistrements>/sessions/`, par son session.json,
ou par « derniere ».

Déroulement :
1. lecture de session.json, de la copie du scénario, de journal_ordres.jsonl et de trace_etats.csv ; une dernière
   ligne inachevée (serveur arrêté net) est écartée et signalée ;
2. contrôle de ce dont dépend le bit près (§ 4.8 : même machine, mêmes versions) : versions de Pytheas, de Python et
   de numpy, empreinte du code (`journaux.empreinte_code` : le code change en cours de jalon sans changer de
   version), empreintes des navire.toml et zone.toml de la session, édition de la zone et empreinte de son paquet
   (§ 10.3 : message si le monde a changé), copie du scénario intacte, journal complet
   (aucune perte), session terminée, et sans erreur (code de sortie, exception de la boucle physique). Un écart est
   signalé (ATTENTION) ; le rejeu a lieu quand même ;
3. exercice reconstruit à partir de la copie du scénario (avec la zone de l'option --zone de la session s'il y en
   avait une), puis monde avancé pas à pas, hors temps réel : chaque ordre et chaque réglage d'environnement du
   journal est redéposé juste avant le pas où il a été appliqué, et s'applique donc au début de ce pas, comme dans
   la session ; de même (J6a) chaque libération d'un navire figé ; les contacts et les figeages se recalculent. Une
   session antérieure à la 0.15.1 (version notée dans session.json) se rejoue sans la règle des propulseurs alimentés
   seulement dans le mode requis de la machine (`propulseurs_lateraux.ignorer_mode_requis`), absente alors ; ses
   ordres « propulseurs_en_service » (nombre en service, J6a) sont relus par le monde. Une session antérieure à la
   0.15.2 se rejoue sans la règle du service des propulseurs (aucun en service au départ, ni hors du mode requis :
   `Monde.lever_regle_service_propulseurs`). 0.15.2 : les déplacements par l'instructeur et les acquittements des
   alarmes (sans effet sur la physique) sont redéposés à leur pas. 0.18.0 : PNJ ajoutés ou retirés en direct (état de
   départ relu du journal) et routes des PNJ redéposés à leur pas ; une session antérieure à la 0.18.0 se rejoue avec
   ses navires non joués physiques (`charger_exercice(..., pnj_physiques=True)`), comme quand elle a été jouée.
   Gain et contre-barre de départ du pilote de chaque navire : ceux de session.json (réglages par défaut pour une
   session qui ne les note pas). Les
   ordres initiaux du scénario, que le journal contient aussi (pas 0), sont redéposés après ceux de
   l'exercice : redonner les mêmes valeurs ne change rien ;
4. à chaque ligne de trace_etats.csv (état de départ, chaque seconde, état final), l'état rejoué est mis en ligne de
   la même façon (`journaux.lignes_trace`) et comparé colonne à colonne, empreinte SHA-256 de l'état complet comprise,
   `retard_s` (mesure d'horloge) excepté : écart nul attendu. Sinon, le premier pas qui diffère est donné avec ses
   colonnes ; la trace n'ayant qu'une ligne par seconde, la divergence est apparue entre le dernier pas identique
   (exclu) et celui-là ;
5. session arrêtée par une exception de la boucle physique au pas N (anomalie « exception_physique ») : le pas N est
   rejoué (rejeu poussé jusqu'au pas N + 1, même avec --jusqu-au-pas N), ses ordres et réglages redéposés, pour
   reproduire l'exception ; le compte rendu la donne avec sa trace, à côté de celle que la session a enregistrée.
   L'état final de la session a été pris au milieu de ce pas (ordres du pas appliqués, navire pas encore avancé) :
   sa ligne de trace est comparée à l'état du rejeu après l'exception, pris de même, si elle diffère de l'état
   d'avant le pas. Une exception à un autre pas que celui de la session, ou une exception de la session que le rejeu
   ne reproduit pas, est un écart ;
6. trace fine pour l'analyse, `trace_fine.csv` dans le dossier de session (ou --sortie ; --sans-trace-fine : aucune) :
   une ligne par navire toutes les PERIODE_FINE s de simulation (--chaque-pas : à chaque pas) et au dernier pas
   rejoué : état complet à 6 DDL, position WGS84 et cap vrai, actionneurs (unités SI, nom de la variable du module),
   ordres en cours (une colonne « ordre_<commande> » par commande qui peut y figurer : regime_<nom> par ligne d'arbres
   et propulseur_<nom> compris, 0.5.0 ; barre_<nom>, pas_<nom> et drapeau_<nom>, 0.6.0 ; jamais un ordre sans suffixe
   qui se développe : `commandes.commandes_appliquees`) et vent et courant effectifs (rampe de 60 s vers la cible
   d'un réglage comprise, 0.6.0 ; la cible est dans le journal). Mêmes conventions que
   trace_etats.csv (virgule, point décimal, repr).

Codes de sortie : 0 rejeu identique au bit près ; 1 écart ; 2 session illisible (dossier, fichiers, scénario), trace
vide, ou erreur imprévue de l'outil (trace sur la sortie d'erreur) ; 3 rejeu identique jusqu'à l'exception de la
session, reproduite au même pas.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import multiprocessing
import sys
import time
import traceback
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any, Iterable, Sequence

import pytheas  # fixe OPENBLAS_NUM_THREADS avant l'import de numpy (§ 4.8)
from pytheas.commun.protocole import ErreurProtocole, lire_code_alarme, lire_zones, zones_retenues
from pytheas.serveur.pilote import CONTRE_BARRE_DEFAUT, GAIN_DEFAUT, LOI_0151
from pytheas.serveur.physique.propulseurs_lateraux import ignorer_mode_requis
from pytheas.serveur.journaux import (
    ANOMALIES, COLONNES_NON_REJOUEES, COLONNES_TRACE, DOSSIER_SESSIONS, ORDRES, SESSION, TRACE, empreinte_code,
    edition_zone, empreinte_fichier, empreinte_zone, lignes_trace,
)

PERIODE_FINE = 0.1                 # s de simulation entre deux lignes de la trace fine (sans --chaque-pas)
TRACE_FINE = "trace_fine.csv"
DERNIERE = "derniere"              # désigne la session la plus récente
COLONNES_AFFICHEES = 8             # colonnes en écart détaillées au plus dans le compte rendu
# Genres des lignes de journal_ordres.jsonl ; J7 : feux (redéposés), signal et vue (événements des cabines, lus sans
# effet sur le monde) ; 0.15.1 : marques de jour et réglages du pilote automatique (redéposés).
GENRES_CABINES = ("signal", "vue", "commande")
# 0.16.0 : déclenchement du temps (événement sans navire ni effet sur le monde) ; réglages des cabines (afficheurs, AIS)
# et heure d'éclairage (redéposés).
GENRES_SANS_EFFET = ("declenchement",)
# 0.15.2 : déplacements d'un navire par l'instructeur, acquittements des alarmes (redéposés).
GENRES_JOURNAL = ("ordres", "environnement", "liberation", "feux", *GENRES_CABINES, "marques", "pilote",
                  "deplacement", "acquittement", *GENRES_SANS_EFFET, "reglage", "eclairage",
                  # 0.18.0 : PNJ ajoutés ou retirés en direct, routes des PNJ (redéposés).
                  "pnj", "route",
                  # J12 (0.22.0) : zones d'environnement de l'instructeur (redéposées) ; marée d'un monde réglée par
                  # l'instructeur (reconstruite par la fabrique du chargement).
                  "zones", "maree",
                  # portes d'écluse forcées fermées par l'instructeur (redéposées).
                  "portes")
CHAMPS_DEPLACEMENT = ("n", "e", "cap_grille", "vitesse")

IDENTIQUE, ECART, ILLISIBLE, EXCEPTION_REPRODUITE = 0, 1, 2, 3
# 0.15.1 : première version où les propulseurs n'ont de puissance que dans le mode requis de la machine.
VERSION_MODE_REQUIS = (0, 15, 1)
# 0.15.2 : première version où un navire à mode requis part sans propulseur en service et ne peut en mettre (ni en
# garder) en service hors de ce mode (`Monde.regle_service_propulseurs`).
VERSION_SERVICE_PROPULSEURS = (0, 15, 2)
# 0.16.0 : loi du pilote automatique revue (pilote.LOI_0160) et environnement réglé au pas 0 sans rampe ; une session
# antérieure se rejoue avec la loi de la 0.15.x et la rampe.
VERSION_J9A = (0, 16, 0)
# 0.18.0 : navires non joués cinématiques (PNJ) ; une session antérieure se rejoue avec ses navires non joués physiques
# (point d'autopropulsion, RK4), comme quand elle a été jouée.
VERSION_PNJ_CINEMATIQUES = (0, 18, 0)
# J12 (0.22.0) : environnement de la zone (marée prédite, courants de marée, zones, rafales, berges) ; une session
# antérieure se rejoue avec l'environnement uniforme et la marée fixe, comme quand elle a été jouée.
VERSION_ENVIRONNEMENT_J12 = (0, 22, 0)


def version_avant(version: Any, reference: tuple[int, ...]) -> bool:
    """Vrai si `version` (« 0.15.0 », version de Pytheas notée dans session.json) précède `reference`. Une version
    absente ou illisible n'est pas réputée antérieure : le rejeu suit alors le code courant (et le signale déjà par
    ses avertissements de version)."""
    if not isinstance(version, str):
        return False
    try:
        numeros = tuple(int(partie) for partie in version.split("+")[0].split(".")[:3])
    except ValueError:
        return False
    return numeros < reference


class ErreurRejeu(Exception):
    """Session illisible : dossier, fichier ou scénario absent ou mal formé ; le message dit lequel."""


# --- Lecture d'une session ---------------------------------------------------------------------------
@dataclass
class Session:
    """Ce que le rejeu lit dans un dossier de session."""

    dossier: Path
    description: dict[str, Any]
    entrees: list[dict[str, Any]]                  # journal_ordres.jsonl, dans l'ordre
    trace: list[dict[str, str]]                    # trace_etats.csv, une ligne par navire et par pas tracé
    avertissements: list[str] = field(default_factory=list)
    anomalies: list[dict[str, Any]] = field(default_factory=list)   # anomalies.jsonl (lignes lisibles)

    @property
    def copie_scenario(self) -> Path:
        return self.dossier / self.description["scenario"]["copie"]

    @property
    def exception_physique(self) -> tuple[int, str] | None:
        """(pas, message) de l'exception qui a arrêté la boucle physique de la session, None s'il n'y en a pas."""
        for anomalie in self.anomalies:
            pas = anomalie.get("pas")
            if anomalie.get("genre") == "exception_physique" and isinstance(pas, int) and pas >= 0:
                return pas, str(anomalie.get("message", ""))
        return None


def trouver_session(designation: str, enregistrements: Path | None = None) -> Path:
    """Dossier de session désigné par un chemin (dossier ou son session.json), un nom de session ou « derniere »."""
    chemin = Path(designation)
    if chemin.is_file() and chemin.name == SESSION:
        return chemin.parent.resolve()
    if chemin.is_dir():
        return chemin.resolve()
    if enregistrements is None:
        from pytheas.commun.config import lire_config_locale

        try:
            enregistrements = lire_config_locale().enregistrements
        except ValueError as erreur:
            raise ErreurRejeu(f"configuration locale : {erreur}") from erreur
    sessions = Path(enregistrements) / DOSSIER_SESSIONS
    if designation == DERNIERE:
        candidates = sorted(d for d in sessions.glob("*") if (d / SESSION).is_file()) if sessions.is_dir() else []
        if not candidates:
            raise ErreurRejeu(f"aucune session dans {sessions}")
        return candidates[-1].resolve()
    if (sessions / designation).is_dir():
        return (sessions / designation).resolve()
    raise ErreurRejeu(f"session introuvable : {designation} (ni dossier, ni session de {sessions})")


def lire_session(dossier: Path) -> Session:
    """Session du dossier ; ErreurRejeu si un fichier indispensable manque ou est mal formé."""
    dossier = Path(dossier)
    try:
        description = json.loads((dossier / SESSION).read_text(encoding="utf-8"))
    except FileNotFoundError as erreur:
        raise ErreurRejeu(f"{dossier} : pas de {SESSION}, ce n'est pas un dossier de session") from erreur
    except (OSError, ValueError) as erreur:
        raise ErreurRejeu(f"{dossier / SESSION} illisible ({erreur})") from erreur
    for cle in ("scenario", "zone", "dt", "pytheas"):
        if cle not in description:
            raise ErreurRejeu(f"{dossier / SESSION} : champ « {cle} » absent")
    session = Session(dossier, description, [], [])
    session.entrees = _lire_journal(dossier / ORDRES, session.avertissements)
    session.trace = _lire_trace(dossier / TRACE, session.avertissements)
    session.anomalies = _lire_anomalies(dossier / ANOMALIES)
    if not session.copie_scenario.is_file():
        raise ErreurRejeu(f"copie du scénario absente : {session.copie_scenario}")
    return session


def _lire_anomalies(chemin: Path) -> list[dict[str, Any]]:
    """Anomalies de la session (objets JSON), lignes illisibles écartées ; [] sans fichier : elles ne servent qu'aux
    contrôles et à l'exception de la boucle physique, le rejeu n'en dépend pas autrement."""
    try:
        lignes = chemin.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []
    anomalies = []
    for ligne in lignes:
        try:
            anomalie = json.loads(ligne)
        except ValueError:
            continue
        if isinstance(anomalie, dict):
            anomalies.append(anomalie)
    return anomalies


def _lire_journal(chemin: Path, avertissements: list[str]) -> list[dict[str, Any]]:
    try:
        lignes = chemin.read_text(encoding="utf-8").split("\n")
    except OSError as erreur:
        raise ErreurRejeu(f"{chemin} illisible ({erreur})") from erreur
    if lignes and lignes[-1] == "":
        lignes.pop()
    entrees = []
    for numero, ligne in enumerate(lignes, start=1):
        try:
            entree = json.loads(ligne)
            pas = entree["pas"]
            if not (isinstance(pas, int) and pas >= 0) or entree["genre"] not in GENRES_JOURNAL:
                raise ValueError("pas ou genre invalide")
            if entree["genre"] == "ordres":
                corps = (entree["navire"], entree["ordres"])
            elif entree["genre"] == "liberation":          # J6a : libération d'un navire figé
                corps = (entree["navire"], {})
            elif entree["genre"] == "feux":                # J7 : feux de navigation, redéposés
                corps = (entree["navire"], entree["feux"])
            elif entree["genre"] in GENRES_CABINES:        # J7 : signal, vue : lus, sans effet sur le monde
                corps = (entree["navire"], {})
            elif entree["genre"] in GENRES_SANS_EFFET:     # 0.16.0 : déclenchement du temps
                corps = ("", {})
            elif entree["genre"] == "reglage":             # 0.16.0 : réglage d'une cabine (afficheurs, AIS), redéposé
                corps = (entree["navire"], {str(entree["cle"]): entree["valeur"]})
            elif entree["genre"] == "eclairage":           # 0.16.0 : heure d'éclairage, redéposée
                corps = ("", {"decalage": float(entree["decalage"]), "transition": float(entree["transition"]),
                              "horloge": bool(entree.get("horloge", False))})
            elif entree["genre"] == "marques":             # 0.15.1 : marques de jour, redéposées
                corps = (entree["navire"], {"marques": entree["marques"]})
                if not isinstance(entree["marques"], str):
                    raise ValueError("marques invalides")
            elif entree["genre"] == "pilote":              # 0.15.1 : réglages du pilote, redéposés
                corps = (entree["navire"], entree["reglage"])
            elif entree["genre"] == "deplacement":         # 0.15.2 : déplacement par l'instructeur, redéposé
                corps = (entree["navire"], {cle: entree[cle] for cle in CHAMPS_DEPLACEMENT})
                if not all(isinstance(valeur, (int, float)) and not isinstance(valeur, bool)
                           and math.isfinite(valeur) for valeur in corps[1].values()):
                    raise ValueError("déplacement invalide")
            elif entree["genre"] == "acquittement":        # 0.15.2 : acquittement d'une alarme, redéposé
                corps = (entree["navire"], {"alarme": lire_code_alarme(entree["alarme"])})
            elif entree["genre"] == "pnj":                 # 0.18.0 : PNJ ajouté ou retiré en direct, redéposé
                if entree["action"] not in ("ajouter", "retirer") or not isinstance(entree["description"], dict):
                    raise ValueError("navire de trafic invalide")
                corps = ("", entree["description"])
            elif entree["genre"] == "route":               # 0.18.0 : route d'un PNJ, redéposée
                corps = (entree["navire"], entree["route"] if entree["route"] is not None else {})
            elif entree["genre"] == "zones":               # J12 : zones d'environnement, redéposées
                corps = ("", {"zones": zones_retenues(lire_zones({"type": "zones", "zones": entree["zones"]}))})
            elif entree["genre"] == "portes":              # 0.29.0 : portes d'écluse forcées, redéposées
                if not (isinstance(entree["forcees"], list) and all(isinstance(i, str) for i in entree["forcees"])):
                    raise ValueError("portes forcées invalides")
                corps = ("", {})
            else:
                corps = ("", entree["reglages"])
            if not (isinstance(corps[0], str) and isinstance(corps[1], dict)):
                raise ValueError("navire, ordres ou réglages invalides")
        except (ValueError, KeyError, TypeError, ErreurProtocole) as erreur:
            if numero == len(lignes):
                avertissements.append(f"{chemin.name} : dernière ligne inachevée écartée (serveur arrêté net ?)")
                break
            raise ErreurRejeu(f"{chemin} ligne {numero} mal formée ({erreur})") from erreur
        entrees.append(entree)
    if any(b["pas"] < a["pas"] for a, b in zip(entrees, entrees[1:])):
        raise ErreurRejeu(f"{chemin} : numéros de pas non croissants")
    return entrees


def _lire_trace(chemin: Path, avertissements: list[str]) -> list[dict[str, str]]:
    try:
        texte = chemin.read_text(encoding="utf-8")
    except OSError as erreur:
        raise ErreurRejeu(f"{chemin} illisible ({erreur})") from erreur
    lignes = list(csv.reader(texte.splitlines()))
    if not lignes or tuple(lignes[0]) != COLONNES_TRACE:
        raise ErreurRejeu(f"{chemin} : en-tête inattendu (colonnes attendues : {', '.join(COLONNES_TRACE)})")
    trace = []
    for numero, ligne in enumerate(lignes[1:], start=2):
        if len(ligne) != len(COLONNES_TRACE) or not ligne[0].isdecimal():
            if numero == len(lignes):
                avertissements.append(f"{chemin.name} : dernière ligne inachevée écartée (serveur arrêté net ?)")
                break
            raise ErreurRejeu(f"{chemin} ligne {numero} mal formée")
        trace.append(dict(zip(COLONNES_TRACE, ligne)))
    return trace


def controler(session: Session) -> list[str]:
    """Avertissements sur ce qui empêcherait le bit près : versions, fichiers de bibliothèque, journal, fin."""
    import numpy as np

    d = session.description
    avertissements = list(session.avertissements)
    versions = (("Pytheas", d.get("pytheas"), pytheas.__version__), ("Python", d.get("python"), sys.version),
                ("numpy", d.get("numpy"), np.__version__))
    for nom, enregistree, courante in versions:
        if enregistree != courante:
            avertissements.append(f"{nom} {courante} ici, {enregistree} pour la session : le bit près n'est garanti "
                                  "qu'avec les mêmes versions (§ 4.8)")
    avertissements.extend(_controler_code(d.get("code")))
    if empreinte_fichier(session.copie_scenario) != d["scenario"].get("empreinte"):
        avertissements.append(f"la copie du scénario ({session.copie_scenario.name}) a changé depuis la session")
    fichiers = [("zone", d["zone"])] + [(f"navire « {n.get('nom')} »", n) for n in d.get("navires", [])]
    for quoi, fiche in fichiers:
        chemin = fiche.get("chemin")
        courante = (empreinte_zone if quoi == "zone" else empreinte_fichier)(Path(chemin)) if chemin else None
        if courante is None:
            avertissements.append(f"{quoi} : {chemin} introuvable ici")
        elif courante != fiche.get("empreinte"):
            avertissements.append(f"{quoi} : {chemin} a changé depuis la session (empreinte différente) : le rejeu "
                                  "ne peut pas être identique")
    if d["zone"].get("chemin") and "editions" in d["zone"]:
        ici = edition_zone(Path(d["zone"]["chemin"]))
        if ici["editions"] != d["zone"]["editions"] or ici["empreinte_paquet"] != d["zone"].get("empreinte_paquet"):
            avertissements.append(f"le monde a changé depuis la session : zone « {d['zone'].get('nom')} » en édition "
                                  f"{ici['editions'] or 'sans carte'} ici, {d['zone']['editions'] or 'sans carte'} "
                                  "pour la session (paquet différent) : le rejeu peut ne pas être identique")
    fin = d.get("fin")
    if fin is None:
        avertissements.append("session sans « fin » dans session.json (serveur arrêté net) : journal et trace peuvent "
                              "s'arrêter avant le dernier pas")
    else:
        pertes = fin.get("pertes") or {}
        if pertes.get(ORDRES) or pertes.get(TRACE):
            avertissements.append(f"journaux incomplets, dépôts perdus pendant la session : {pertes} ; un ordre perdu "
                                  "rend le rejeu différent")
        if (fin.get("erreurs_ecriture") or {}).get(ORDRES):
            avertissements.append(f"{ORDRES} coupé par une erreur d'écriture : {fin['erreurs_ecriture'][ORDRES]}")
        if fin.get("code") not in (0, None):
            avertissements.append(f"session arrêtée sur une erreur (code {fin.get('code')} : {fin.get('motif')})")
    exception = session.exception_physique
    if exception is not None:
        avertissements.append(f"exception de la boucle physique au pas {exception[0]} ({exception[1]}) : le rejeu "
                              "rejoue ce pas pour la reproduire")
    perdues = sum(1 for anomalie in session.anomalies if anomalie.get("genre") == "erreur_journaux")
    if perdues:        # en tête : c'est ce qui prévient que la suite peut diverger
        avertissements.insert(0, f"journal incomplet : {perdues} écritures perdues, le rejeu peut diverger")
    genres = {anomalie.get("genre") for anomalie in session.anomalies}
    if "journaux_pertes" in genres and not any("dépôts perdus" in a for a in avertissements):
        avertissements.append("anomalie « journaux_pertes » dans anomalies.jsonl : journal des ordres peut-être "
                              "incomplet")
    return avertissements


def _controler_code(code: Any) -> list[str]:
    """Avertissement si le code qui rejoue n'est pas celui de la session (`journaux.empreinte_code`) : un écart au
    rejeu en viendrait alors, sans défaut de déterminisme."""
    ici = empreinte_code()
    if not isinstance(code, dict) or not code.get("empreinte"):
        return ["empreinte du code absente de la session : le code n'a pas pu être comparé, un écart au rejeu peut "
                "venir d'une modification du code"]
    if code.get("methode") != ici["methode"]:
        return [f"code de la session ({code.get('methode')}) et du rejeu ({ici['methode']}) non comparables "
                "(exécutable figé d'un côté, sources de l'autre) : un écart au rejeu peut venir du code"]
    if code["empreinte"] != ici["empreinte"]:
        quoi = "des sources" if ici["methode"] == "sources" else "de l'exécutable"
        git = (f" ; git {code.get('git')} pour la session, {ici.get('git')} ici"
               if code.get("git") or ici.get("git") else "")
        return [f"le code de Pytheas a changé depuis la session (empreinte {quoi} différente{git}) : un écart au "
                "rejeu peut en venir, sans défaut de déterminisme (§ 4.8)"]
    return []


# --- Rejeu --------------------------------------------------------------------------------------------------
@dataclass
class Ecart:
    """Première ligne de trace qui diffère."""

    pas: int
    heure: float
    navire: str
    colonnes: list[tuple[str, str, str]]           # (colonne, enregistré, rejoué)
    dernier_identique: int | None                  # pas de la dernière ligne identique avant celle-ci


@dataclass
class ExceptionRejeu:
    """Exception levée par la physique pendant le rejeu (Monde.avancer)."""

    pas: int
    message: str                                   # repr de l'exception
    trace: str                                     # trace complète
    enregistree: str | None                        # message enregistré par la session à ce pas ; None : absente

    @property
    def reproduite(self) -> bool:
        """Même exception que la session, au même pas : l'anomalie de la session consigne repr de l'exception, la
        comparaison est exacte pour un bogue déterministe ; une autre exception au pas fatal n'est pas reproduite."""
        return self.enregistree is not None and self.message == self.enregistree


@dataclass
class Resultat:
    pas_final: int                                 # dernier pas atteint par le rejeu
    lignes_comparees: int = 0
    lignes_differentes: int = 0
    premier_ecart: Ecart | None = None
    lignes_fines: int = 0
    duree: float = 0.0
    exception: ExceptionRejeu | None = None
    exception_non_reproduite: tuple[int, str] | None = None   # (pas, message) de la session, passé sans erreur

    @property
    def identique(self) -> bool:
        """Toutes les lignes de trace comparées sont identiques au bit près."""
        return self.lignes_differentes == 0

    @property
    def code(self) -> int:
        """Code de sortie : ECART dès qu'une ligne diffère ou qu'une exception n'est pas celle de la session (absente
        de la session, autre exception au pas fatal, ou exception de la session non reproduite) ; EXCEPTION_REPRODUITE
        si l'exception de la session est reproduite au même pas, tout le reste identique ; IDENTIQUE sinon."""
        if (not self.identique or self.exception_non_reproduite is not None
                or (self.exception is not None and not self.exception.reproduite)):
            return ECART
        return EXCEPTION_REPRODUITE if self.exception is not None else IDENTIQUE


def _date_exercice(description: dict) -> Any:
    """0.22.0 : date de début de l'exercice notée dans session.json (option --debut), sinon None (celle du scénario)."""
    from pytheas.commun.soleil import lire_date

    date = description.get("date_exercice")
    if not isinstance(date, str):
        return None
    try:
        return lire_date(date)
    except ValueError:
        return None


def rejouer(session: Session, jusqu_au_pas: int | None = None, chaque_pas: bool = False,
            sortie_fine: Path | None = None) -> Resultat:
    """Rejoue la session (voir la docstring du module) ; ErreurRejeu si l'exercice ne peut pas être reconstruit."""
    from pytheas.commun.types import ReglagesEnvironnement
    from pytheas.serveur.publication import Instantane, instantane_initial, prendre_instantane
    from pytheas.serveur.commandes import noms_feux
    from pytheas.commun.maree import ErreurMaree
    from pytheas.serveur.environnement.maree_monde import fournisseur_regle
    from pytheas.serveur.scenario.exercice import charger_exercice, pnj_depuis_journal, regler_modules_desactives

    debut = time.perf_counter()
    d = session.description
    zone = d["zone"].get("option")          # option --zone de la session : un nom, ou un fichier (chemin absolu noté)
    if zone is not None and Path(zone).suffix == ".toml":
        zone = d["zone"]["chemin"]
    try:
        regler_modules_desactives(d.get("modules_desactives", ()))    # option --sans-module de la session
        exercice = charger_exercice(session.copie_scenario, zone=zone,
                                    pnj_physiques=version_avant(d.get("pytheas"), VERSION_PNJ_CINEMATIQUES),
                                    environnement_j12=not version_avant(d.get("pytheas"), VERSION_ENVIRONNEMENT_J12),
                                    debut=_date_exercice(d))
    except ValueError as erreur:            # ErreurBibliotheque
        raise ErreurRejeu(f"exercice impossible à reconstruire : {erreur}") from erreur
    monde = exercice.monde
    # 0.13.2 : les ordres remis à zéro à une libération sont dans le journal, redéposés comme les autres ; le monde ne
    # les remet pas à zéro de lui-même (une session de la 0.13.0 ou de la 0.13.1 n'en a pas, et se rejoue telle quelle).
    monde.remise_a_zero_liberation = False
    # 0.15.1 : propulseurs alimentés seulement dans le mode requis de la machine (E-Flexer : mode manœuvre) ; une
    # session enregistrée avant (version de Pytheas notée dans session.json) l'a été sans cette règle, et se rejoue
    # sans elle.
    if version_avant(d.get("pytheas"), VERSION_MODE_REQUIS):
        for navire in exercice.navires.values():
            ignorer_mode_requis(navire.modele)
    # 0.15.2 : propulseurs hors service au départ et hors du mode requis ; une session antérieure (0.15.1 comprise) se
    # rejoue sans cette règle.
    if version_avant(d.get("pytheas"), VERSION_SERVICE_PROPULSEURS):
        monde.lever_regle_service_propulseurs()
    # 0.16.0 : pilote automatique de la loi de la 0.15.x, environnement du pas 0 en rampe.
    if version_avant(d.get("pytheas"), VERSION_J9A):
        monde.loi_pilote = LOI_0151
    else:                   # 0.16.0 : exercice lancé en pause, environnement du pas 0 sans rampe (salle.lancer)
        monde.sans_rampe_au_depart = bool(d.get("pause", False))
    # Gain et contre-barre de départ du pilote notés dans session.json, pas ceux de la fiche d'aujourd'hui ; une
    # session qui ne les note pas a été jouée avec les réglages par défaut.
    departs = {navire.get("nom"): navire.get("pilote", {}) for navire in d.get("navires", ())}
    for nom, parametres in monde.parametres_pilote.items():
        depart = departs.get(nom, {})
        monde.parametres_pilote[nom] = replace(parametres, gain=float(depart.get("gain", GAIN_DEFAUT)),
                                               contre_barre=float(depart.get("contre_barre", CONTRE_BARRE_DEFAUT)))
    if monde.dt != float(d["dt"]):
        raise ErreurRejeu(f"pas de la session {d['dt']} s, pas de l'exercice reconstruit {monde.dt} s")

    attendues: dict[int, list[dict[str, str]]] = {}
    for ligne in session.trace:
        attendues.setdefault(int(ligne["pas"]), []).append(ligne)
    par_pas: dict[int, list[dict[str, Any]]] = {}
    for entree in session.entrees:
        par_pas.setdefault(entree["pas"], []).append(entree)
    fin_session = (d.get("fin") or {}).get("pas")
    dernier = max([*attendues, *par_pas, *([fin_session] if isinstance(fin_session, int) else [])], default=0)
    pas_final = dernier if jusqu_au_pas is None else jusqu_au_pas
    exception_session = session.exception_physique
    pas_fatal = None if exception_session is None else exception_session[0]
    if pas_fatal is not None and pas_final >= pas_fatal:
        pas_final = max(pas_final, pas_fatal + 1)          # le pas fatal est rejoué, pour reproduire l'exception
    resultat = Resultat(pas_final=pas_final)

    fine = _TraceFine(sortie_fine, exercice, 1 if chaque_pas else max(1, round(PERIODE_FINE / monde.dt)))
    dernier_identique: int | None = None

    def noter(pas: int, ecart: tuple[str, list[tuple[str, str, str]]] | None) -> None:
        nonlocal dernier_identique
        if ecart is None:
            if resultat.premier_ecart is None:
                dernier_identique = pas
            return
        resultat.lignes_differentes += 1
        if resultat.premier_ecart is None:
            navire, colonnes = ecart
            resultat.premier_ecart = Ecart(pas, pas * monde.dt, navire, colonnes, dernier_identique)

    try:
        instantane = instantane_initial(monde)
        while True:
            pas = monde.numero_pas
            # Ligne du pas fatal qui diffère de l'état d'avant le pas : c'est peut-être l'état final de la session, pris
            # au milieu du pas ; revue après la tentative de ce pas.
            differee = None
            if pas in attendues:
                ecart = _comparer(attendues[pas], lignes_trace(exercice, instantane))
                resultat.lignes_comparees += len(attendues[pas])
                if ecart is not None and pas == pas_fatal:
                    differee = ecart
                else:
                    noter(pas, ecart)
            fine.ecrire(instantane, dernier=pas >= pas_final or pas == pas_fatal)
            if pas >= pas_final:
                if differee is not None:
                    noter(pas, differee)
                break
            for entree in par_pas.get(pas, ()):
                if entree["genre"] == "ordres":
                    monde.recevoir(entree["navire"], entree["ordres"])
                elif entree["genre"] == "liberation":
                    monde.liberer(entree["navire"])
                elif entree["genre"] == "feux":
                    monde.regler_feux(entree["navire"], entree["feux"], noms_feux(exercice.navires[entree["navire"]]))
                elif entree["genre"] in GENRES_CABINES or entree["genre"] in GENRES_SANS_EFFET:
                    pass
                elif entree["genre"] == "reglage":
                    monde.poser_reglage(entree["navire"], entree["cle"], entree["valeur"])
                elif entree["genre"] == "eclairage":
                    monde.regler_eclairage(float(entree["decalage"]), float(entree["transition"]),
                                           bool(entree.get("horloge", False)))
                elif entree["genre"] == "marques":
                    monde.regler_marques(entree["navire"], entree["marques"])
                elif entree["genre"] == "pilote":
                    monde.regler_pilote(entree["navire"], entree["reglage"])
                elif entree["genre"] == "deplacement":
                    monde.deplacer(entree["navire"], *(float(entree[cle]) for cle in CHAMPS_DEPLACEMENT))
                elif entree["genre"] == "acquittement":
                    monde.acquitter(entree["navire"], entree["alarme"])
                elif entree["genre"] == "pnj":              # 0.18.0
                    if entree["action"] == "ajouter":
                        depot, navire = pnj_depuis_journal(exercice, entree["description"])
                        monde.ajouter_en_direct(depot)
                        exercice.navires[depot.nom] = navire
                    else:
                        nom = entree["description"]["nom"]
                        monde.retirer_en_direct(nom)
                        exercice.navires.pop(nom, None)
                elif entree["genre"] == "route":            # 0.18.0
                    monde.regler_route(entree["navire"], entree["route"])
                elif entree["genre"] == "zones":            # J12
                    monde.regler_zones(zones_retenues(lire_zones({"type": "zones", "zones": entree["zones"]})))
                elif entree["genre"] == "maree":            # marée d'un monde : même fabrique qu'en direct
                    try:
                        neuf = fournisseur_regle(monde.environnement, entree["reglages"])
                    except ErreurMaree as erreur:
                        raise ErreurRejeu(f"pas {pas} : marée réglée impossible à reconstruire : {erreur}") from erreur
                    monde.regler_maree(neuf, entree["reglages"])
                elif entree["genre"] == "portes":
                    monde.regler_portes(entree["forcees"])
                else:
                    monde.regler_environnement(ReglagesEnvironnement(**entree["reglages"]))
            try:
                monde.avancer()
            except Exception as panne:              # exception de la physique : reproduite, ou nouvelle
                resultat.exception = ExceptionRejeu(pas, repr(panne), traceback.format_exc(),
                                                    exception_session[1] if pas == pas_fatal else None)
                if differee is not None:
                    # État du monde après l'exception, comme l'état final de la session : ordres et réglages du pas
                    # appliqués, navires avancés jusqu'à celui qui a levé, numéro de pas inchangé.
                    differee = _comparer(attendues[pas], lignes_trace(exercice, prendre_instantane(monde)))
                    noter(pas, differee)
                break
            if differee is not None:
                # Pas fatal passé sans erreur : la ligne est revue sur l'état d'avant le pas, ordres et réglages du
                # pas appliqués (ce qu'aurait été l'état final de la session) ; l'écart est l'exception non reproduite.
                milieu = Instantane(pas, instantane.heure, instantane.etats, dict(monde.commandes),
                                    monde.environnement_effectif())
                noter(pas, _comparer(attendues[pas], lignes_trace(exercice, milieu)))
            instantane = prendre_instantane(monde)
    except (KeyError, TypeError) as erreur:     # navire inconnu, champ de réglage inconnu
        raise ErreurRejeu(f"journal incohérent avec l'exercice reconstruit : {erreur!r}") from erreur
    finally:
        resultat.lignes_fines = fine.fermer()
    resultat.pas_final = monde.numero_pas
    if pas_fatal is not None and resultat.exception is None and monde.numero_pas > pas_fatal:
        resultat.exception_non_reproduite = exception_session
    resultat.duree = time.perf_counter() - debut
    return resultat


def _comparer(attendues: Sequence[dict[str, str]],
              obtenues: Sequence[Sequence[str]]) -> tuple[str, list[tuple[str, str, str]]] | None:
    """(navire, colonnes en écart) de la première ligne qui diffère, None si toutes sont identiques."""
    rejouees = {ligne[COLONNES_TRACE.index("navire")]: dict(zip(COLONNES_TRACE, ligne)) for ligne in obtenues}
    for attendue in attendues:
        navire = attendue["navire"]
        rejouee = rejouees.get(navire)
        if rejouee is None:
            return navire, [("navire", navire, "absent du rejeu")]
        colonnes = [(colonne, attendue[colonne], rejouee[colonne]) for colonne in COLONNES_TRACE
                    if colonne not in COLONNES_NON_REJOUEES and attendue[colonne] != rejouee[colonne]]
        if colonnes:
            return navire, colonnes
    return None


class _TraceFine:
    """trace_fine.csv : une ligne par navire tous les `tous_les` pas ; rien si `chemin` est None."""

    def __init__(self, chemin: Path | None, exercice: Any, tous_les: int) -> None:
        self._exercice = exercice
        self._tous_les = tous_les
        self._lignes = 0
        self._flux = None
        if chemin is None:
            return
        from pytheas.serveur.commandes import commandes_appliquees

        self._variables = list(dict.fromkeys(v for n in exercice.navires.values() for v in n.modele.variables))
        # Commandes des ordres en cours (regime_<nom> et propulseur_<nom> compris, 0.5.0 ; barre_<nom>, pas_<nom> et
        # drapeau_<nom>, 0.6.0) : une colonne chacune.
        self._commandes = list(dict.fromkeys(c for n in exercice.navires.values() for c in commandes_appliquees(n)))
        try:
            self._flux = open(chemin, "w", encoding="utf-8", newline="")
        except OSError as erreur:
            raise ErreurRejeu(f"trace fine impossible à écrire : {chemin} ({erreur})") from erreur
        self._csv = csv.writer(self._flux, lineterminator="\n")
        self._csv.writerow(["pas", "heure_s", "navire", "n_m", "e_m", "d_m", "phi_deg", "theta_deg", "psi_g_deg",
                            "lat_deg", "lon_deg", "cap_vrai_deg", "u_m_s", "v_m_s", "w_m_s", "p_deg_s", "q_deg_s",
                            "r_deg_s", *self._variables, *(f"ordre_{c}" for c in self._commandes),
                            "vent_vitesse_m_s", "vent_direction_deg", "courant_vitesse_m_s", "courant_direction_deg"])

    def ecrire(self, instantane: Any, dernier: bool = False) -> None:
        """Lignes de l'instantané s'il tombe sur la période, ou s'il est le dernier rejoué."""
        if self._flux is None or (instantane.numero_pas % self._tous_les and not dernier):
            return
        plan = self._exercice.zone.plan
        reglages = instantane.environnement
        for nom, navire in self._exercice.navires.items():
            etat = instantane.etats[nom]
            eta, nu = [float(x) for x in etat.eta], [float(x) for x in etat.nu]
            lat, lon = (float(x) for x in plan.vers_wgs84(eta[0], eta[1]))
            gamma = math.radians(float(plan.convergence(lat, lon)))
            actionneurs = dict(zip(navire.modele.variables, (float(x) for x in etat.actionneurs)))
            ordres = instantane.commandes[nom].ordres
            self._csv.writerow([
                instantane.numero_pas, _nombre(instantane.heure), nom, *(_nombre(x) for x in eta[:3]),
                *(_nombre(math.degrees(x)) for x in eta[3:]), _nombre(lat), _nombre(lon),
                _nombre(math.degrees(eta[5] + gamma) % 360.0), *(_nombre(x) for x in nu[:3]),
                *(_nombre(math.degrees(x)) for x in nu[3:]),
                *(_nombre(actionneurs.get(v)) for v in self._variables),
                *(_nombre(ordres.get(c)) for c in self._commandes),
                _nombre(reglages.vent_vitesse), _nombre(math.degrees(reglages.vent_direction)),
                _nombre(reglages.courant_vitesse), _nombre(math.degrees(reglages.courant_direction)),
            ])
            self._lignes += 1

    def fermer(self) -> int:
        if self._flux is not None:
            self._flux.close()
            self._flux = None
        return self._lignes


def _nombre(valeur: float | None) -> str:
    """Comme trace_etats.csv : repr, champ vide pour une valeur absente ou non finie."""
    if valeur is None:
        return ""
    valeur = float(valeur)
    return repr(valeur) if math.isfinite(valeur) else ""


# --- Compte rendu -----------------------------------------------------------------------------------------
def compte_rendu(session: Session, avertissements: Iterable[str], resultat: Resultat, dt: float,
                 sortie_fine: Path | None) -> str:
    """Texte du compte rendu, en français."""
    d = session.description
    ordres = sum(1 for e in session.entrees if e["genre"] == "ordres")
    reglages = len(session.entrees) - ordres
    pas_traces = sorted({int(ligne["pas"]) for ligne in session.trace})
    lignes = [
        f"Rejeu de la session {session.dossier}",
        f"  scénario « {d['scenario'].get('nom')} » (copie {d['scenario'].get('copie')}), "
        f"zone « {d['zone'].get('nom')} », pas {float(d['dt']) * 1000:g} ms ; "
        f"enregistrée par Pytheas {d.get('pytheas')}"
        + (f" (git {d['code']['git']})" if isinstance(d.get("code"), dict) and d["code"].get("git") else "")
        + f" le {d.get('debut', '?')}",
        f"  journal : {ordres} ordre(s), {reglages} réglage(s) d'environnement ; trace : {len(session.trace)} ligne(s)"
        + (f", pas {pas_traces[0]} à {pas_traces[-1]}" if pas_traces else ""),
    ]
    for avertissement in avertissements:
        lignes.append(f"  ATTENTION : {avertissement}")
    lignes.append(f"Rejoué jusqu'au pas {resultat.pas_final} ({resultat.pas_final * dt:.2f} s de simulation) en "
                  f"{resultat.duree:.1f} s.")
    if resultat.lignes_comparees == 0:
        lignes.append("Aucune ligne de trace dans l'intervalle rejoué : rien à comparer.")
    elif resultat.identique:
        jusque = " jusqu'à l'exception" if resultat.exception is not None else ""
        lignes.append(f"IDENTIQUE au bit près{jusque} : {resultat.lignes_comparees} ligne(s) de trace comparée(s), "
                      "écart nul (empreintes des états comprises).")
    else:
        ecart = resultat.premier_ecart
        assert ecart is not None
        apres = ("dès l'état de départ" if ecart.dernier_identique is None
                 else f"après le pas {ecart.dernier_identique}, dernier identique")
        lignes.append(f"ÉCART : {resultat.lignes_differentes} pas tracé(s) différent(s) sur "
                      f"{len({p for p in pas_traces if p <= resultat.pas_final})}. "
                      f"Premier écart au pas {ecart.pas} ({ecart.heure:.2f} s), navire « {ecart.navire} », {apres} : "
                      f"la divergence est apparue entre ces deux pas.")
        for colonne, enregistre, rejoue in ecart.colonnes[:COLONNES_AFFICHEES]:
            difference = _difference(enregistre, rejoue)
            lignes.append(f"    {colonne} : enregistré {enregistre or '(vide)'}, rejoué {rejoue or '(vide)'}"
                          + (f" (écart {difference:.3g})" if difference is not None else ""))
        if len(ecart.colonnes) > COLONNES_AFFICHEES:
            lignes.append(f"    … et {len(ecart.colonnes) - COLONNES_AFFICHEES} autre(s) colonne(s)")
    exception = resultat.exception
    if exception is not None:
        quand = f"au pas {exception.pas} ({exception.pas * dt:.2f} s)"
        if exception.reproduite:
            lignes.append(f"EXCEPTION REPRODUITE {quand} : {exception.message}, comme la session. Trace du rejeu :")
        elif exception.enregistree is not None:
            lignes.append(f"ÉCART : exception différente {quand} : {exception.message} au lieu de "
                          f"{exception.enregistree}, enregistrée par la session. Trace du rejeu :")
        else:
            lignes.append(f"ÉCART : exception {quand} pendant le rejeu, absente de la session : {exception.message}. "
                          "Trace du rejeu :")
        lignes.extend(f"    {ligne}" for ligne in exception.trace.rstrip().splitlines())
    if resultat.exception_non_reproduite is not None:
        pas, message = resultat.exception_non_reproduite
        lignes.append(f"ÉCART : exception NON REPRODUITE : la session s'est arrêtée au pas {pas} sur {message} ; le "
                      "rejeu a passé ce pas sans erreur.")
    if sortie_fine is not None:
        lignes.append(f"Trace fine : {sortie_fine} ({resultat.lignes_fines} ligne(s)).")
    return "\n".join(lignes)


def _difference(enregistre: str, rejoue: str) -> float | None:
    try:
        return float(rejoue) - float(enregistre)
    except ValueError:
        return None


# --- Ligne de commande ------------------------------------------------------------------------------------
def _nom_programme() -> str:
    """« Pytheas.exe rejouer » une fois figé, « python -m pytheas.outils.rejouer » sinon."""
    if getattr(sys, "frozen", False):
        return f"{Path(sys.executable).name} rejouer"
    return "python -m pytheas.outils.rejouer"


def analyser(arguments: Sequence[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog=_nom_programme(),
        description="Rejoue une session du serveur hors temps réel, la compare au bit près à sa trace et écrit une "
                    "trace fine pour l'analyse.")
    p.add_argument("session", help=f"dossier de session, son session.json, son nom, ou « {DERNIERE} » (la plus "
                                   "récente de [chemins] enregistrements)")
    p.add_argument("--jusqu-au-pas", type=_pas, metavar="N", help="arrête le rejeu au pas N (défaut : dernier pas de "
                                                                   "la session)")
    p.add_argument("--chaque-pas", action="store_true",
                   help=f"trace fine à chaque pas (défaut : toutes les {PERIODE_FINE:g} s de simulation)")
    p.add_argument("--sortie", type=Path, metavar="FICHIER",
                   help=f"fichier de la trace fine (défaut : {TRACE_FINE} dans le dossier de session)")
    p.add_argument("--sans-trace-fine", action="store_true", help="compare seulement, sans trace fine")
    return p.parse_args(arguments)


def _pas(texte: str) -> int:
    valeur = int(texte)
    if valeur < 0:
        raise argparse.ArgumentTypeError(f"numéro de pas positif ou nul attendu : {texte}")
    return valeur


def principal(arguments: Sequence[str] | None = None) -> int:
    """Point d'entrée (python -m pytheas.outils.rejouer, python -m pytheas rejouer, Pytheas.exe rejouer)."""
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
    args = analyser(arguments)
    try:
        session = lire_session(trouver_session(args.session))
        if not session.trace:
            raise ErreurRejeu(f"{session.dossier / TRACE} : trace vide, rien à comparer")
        avertissements = controler(session)
        sortie_fine = None if args.sans_trace_fine else (args.sortie or session.dossier / TRACE_FINE)
        resultat = rejouer(session, args.jusqu_au_pas, args.chaque_pas, sortie_fine)
    except ErreurRejeu as erreur:
        print(f"rejeu impossible : {erreur}", file=sys.stderr)
        return ILLISIBLE
    except Exception as erreur:          # défaut imprévu de l'outil (une exception de la physique est rattrapée)
        print(f"rejeu impossible : erreur imprévue de l'outil de rejeu ({erreur!r}) ; trace :", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        return ILLISIBLE
    print(compte_rendu(session, avertissements, resultat, float(session.description["dt"]), sortie_fine))
    return resultat.code


if __name__ == "__main__":
    multiprocessing.freeze_support()
    sys.exit(principal())

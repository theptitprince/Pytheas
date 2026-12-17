# ETDEL © 2026 — écrans des cabines et configurateur du poste instructeur (J9b) : identité, places, vues, archives
"""Écrans des cabines et configurations dessinées (J9b, 0.17.0 ; protocole 1 : messages `ecran`, `affectation`,
`configurateur`, `cabines`, `PROTOCOLE_RESEAU.md` § 5 et § 6).

Principe (ETDEL, 30/10/2026) : on lance Phileas Vue ou Phileas Instruments sur chaque écran de la cabine. Chaque
fenêtre s'annonce comme un **écran** (nom du PC, identifiant d'appareil tiré au premier lancement et gardé par Phileas,
numéro d'écran de Windows, résolution, taille physique si le système la donne, application) ; le serveur lui donne son
**identifiant stable** (`identifiant`, jamais l'adresse IP, qui change) et un **grand numéro** (gardé d'une séance à
l'autre), qu'elle affiche en grand tant qu'elle est en mode configuration. Au poste instructeur, le **configurateur**
dispose les écrans de chaque cabine sur un plan vu de dessus (œil de l'officier, place, orientation et taille de
chaque écran), donne à chaque place un nom lisible et des rôles (vue extérieure, onglets d'instruments) ; le serveur en
déduit l'azimut et le champ de chaque écran de vue (`vue_place` : projection décentrée exacte, panoramique raccordé
d'office), puis, à la demande de l'instructeur, **bascule** les écrans en mode simulation (ou les y remet en
configuration). Un écran jamais vu est « non attribué » et attend en mode configuration ; un écran déjà placé qui se
présente reprend sa place et son mode. Le lancement de l'exercice n'est jamais bloqué : un écran absent reste à sa
place, grisé au configurateur ; la cabine sans écran de conduite présent est signalée (`conduite` faux).

Persistance (dossier `<enregistrements>/cabines`, aucun sans dossier : essais) : `etat.json` (écrans connus, numéros,
modes, dispositions en vigueur de chaque cabine), configurations enregistrées `<nom>.toml` (une cabine, un type de
navire, nommées par l'instructeur), archives `archives/*.zip` (export et import). Exemples de la bibliothèque
(`bibliotheque/cabines/exemple_*.toml`, places sans écran : un écran, deux écrans, poste de bureau, matériel d'ETDEL),
chargés comme une configuration enregistrée, jamais écrasés. Python calcule (géométrie, règles),
le poste instructeur et Phileas affichent.

Repère de la cabine (plan vu de dessus) : x vers tribord, y vers l'avant du navire, en m ; hauteurs au-dessus du
plancher. Orientation d'une place : direction du regard de l'officier qui fait face à l'écran (normale de l'écran),
relative à l'avant, rad, > 0 vers tribord.

Pose d'un écran (0.18.0, décision 3 d'ETDEL) : **debout** (contre un mur ou sur pied, image verticale ; défaut, et
pose de toute configuration antérieure) ou **à plat** sur le pupitre (tablette, écran tactile couché : image
horizontale à la hauteur `bas`, `hauteur` étant alors sa profondeur sur le pupitre, haut de l'image du côté opposé à
l'officier). **Un écran de vue n'est jamais à plat** : la vue extérieure se regarde devant soi, comme par les fenêtres
de la passerelle ; projetée sur un écran couché, elle montrerait l'horizon sous les yeux, en biais rasant, ce qu'on ne
voit jamais à bord. La disposition est donc refusée avec un motif clair (`motif_pose`), et le configurateur ne propose
pas la pose à plat à un écran de vue.
"""

from __future__ import annotations

import json
import math
import re
import tomllib
import unicodedata
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Any, Mapping

from pytheas.commun.protocole import (
    BAS_ECRAN_DEFAUT, ECRANS_JOINTS_MAX, FENETRE_CONNING, FENETRE_ECRAN, FENETRE_SIGNAUX, FENETRE_TOUT_EN_UN,
    FENETRE_VUE3D, FENETRE_VUE_CONNING, FENETRES, FENETRES_CONDUITE, FENETRES_MONDE, IMAGE_HAUTEUR_MIN,
    IMAGE_POSITIONS, INSTRUMENTS, MODE_CONFIGURATION,
    MODE_SIMULATION, MODES_ECRAN, NUMEROS_CAPTEUR, PLACES_MAX, POSE_DEBOUT, POSE_PLAT, POSES_ECRAN, ErreurProtocole,
    lire_instruments, motif_fenetre, remplacer_roles_retires, roles_fenetre,
)

FICHIER_ETAT = "etat.json"
DOSSIER_ARCHIVES = "archives"
MOTIF_NOM = re.compile(r"[a-z0-9_]{1,40}")
MOTIF_ARCHIVE = re.compile(r"[A-Za-z0-9_\-.]{1,80}\.zip")
MARGE_HORIZON = 0.1       # ESTIME : part de l'image utile gardée au-dessus et au-dessous de l'horizon
DISTANCE_MIN = 0.1        # m : l'œil doit être au moins à cette distance devant le plan d'un écran de vue
OEIL_DEFAUT = {"x": 0.0, "y": 0.0, "hauteur": 1.2}   # ESTIME : œil d'un officier assis devant un bureau (m)
LONGUEUR_NOM_POSTE = 40
LONGUEUR_NOM_PLACE = 40
LONGUEUR_NOM_CABINE = 40      # la même à la préparation (salle) et au configurateur : la cabine y retrouve son navire
CABINES_MAX = 8
# § 11.8 : son en service par défaut (aucune place choisie) pour ces rôles, dans cet ordre ; une seule sortie par cabine.
ROLES_SON = (FENETRE_VUE3D, FENETRE_VUE_CONNING, FENETRE_CONNING, FENETRE_SIGNAUX)


class ErreurCabines(ErreurProtocole):
    """Action du configurateur refusée (motif en clair, rendu au poste instructeur dans un message erreur)."""


def _texte_sur(texte: str, longueur: int) -> str:
    """Texte venu d'un client, sans caractère de commande, borné."""
    propre = "".join(c for c in str(texte) if unicodedata.category(c)[0] != "C")
    return propre.strip()[:longueur]


def identifiant_ecran(poste: str, ecran: int, largeur: int, hauteur: int) -> str:
    """Identifiant d'un écran : nom du PC, numéro d'écran de Windows et résolution (« GROS-PC#1@1920x1080 ») ; jamais
    l'adresse IP (DHCP, autre réseau)."""
    return f"{_texte_sur(poste, LONGUEUR_NOM_POSTE)}#{int(ecran)}@{int(largeur)}x{int(hauteur)}"


def vue_place(oeil: Mapping[str, float], place: Mapping[str, Any]) -> dict[str, float] | None:
    """Vue d'un écran depuis l'œil (projection décentrée exacte sur le plan de l'écran) : azimut de sa normale (rad,
    dans ]−π, π]) et bords gauche, droit, bas, haut à distance unité de l'œil le long de la normale (tangentes) ; None
    si l'œil n'est pas devant l'écran à DISTANCE_MIN au moins.

    Normale n = (sin θ, cos θ) (θ : orientation), axe horizontal de l'écran vu de face r = (cos θ, −sin θ) ;
    d = (C − E)·n, s = (C − E)·r ; gauche = (s − L/2)/d, droite = (s + L/2)/d ; bas = (z_bas − h_œil)/d,
    haut = (z_bas + H − h_œil)/d."""
    theta = float(place.get("orientation", 0.0))
    nx, ny = math.sin(theta), math.cos(theta)
    rx, ry = math.cos(theta), -math.sin(theta)
    dx, dy = float(place["x"]) - float(oeil["x"]), float(place["y"]) - float(oeil["y"])
    distance = dx * nx + dy * ny
    if not distance >= DISTANCE_MIN:
        return None
    decalage = dx * rx + dy * ry
    demi = 0.5 * float(place["largeur"])
    bas = float(place.get("bas", BAS_ECRAN_DEFAUT)) - float(oeil["hauteur"])
    azimut = math.atan2(math.sin(theta), math.cos(theta)) + 0.0
    return {"azimut": azimut, "gauche": (decalage - demi) / distance + 0.0, "droite": (decalage + demi) / distance + 0.0,
            "bas": bas / distance + 0.0, "haut": (bas + float(place["hauteur"])) / distance + 0.0}


def zone_image(oeil: Mapping[str, float], place: Mapping[str, Any]) -> tuple[float, float]:
    """Bords haut et bas de l'image utile d'un écran de vue, en part de sa hauteur depuis le haut (ETDEL, 16/12/2026).
    L'horizon (hauteur de l'œil) garde sa place vraie sur l'écran : l'image glisse du nécessaire pour le contenir, à
    MARGE_HORIZON de sa hauteur de ses bords, tant que l'écran le contient."""
    part = float(place.get("image_hauteur", 1.0))
    reste = 1.0 - part
    haut = {"haut": 0.0, "bas": reste}.get(str(place.get("image_position", IMAGE_POSITIONS[0])), 0.5 * reste)
    hauteur = float(place["hauteur"])
    horizon = (float(place["bas"]) + hauteur - float(oeil["hauteur"])) / hauteur
    marge = MARGE_HORIZON * part
    haut = min(max(min(max(haut, horizon - part + marge), horizon - marge), 0.0), reste)
    return haut, haut + part


def motif_pose(pose: str, roles: str) -> str:
    """Motif du refus de la pose d'une place, "" si elle est admise : pose parmi POSES_ECRAN ; un écran de vue (vue 3D,
    vue + conning) jamais à plat."""
    if pose not in POSES_ECRAN:
        return f"pose « {_texte_sur(pose, 30)} » inconnue ({', '.join(POSES_ECRAN)})"
    if pose == POSE_PLAT and role_de_vue(roles):
        return "un écran de vue ne se pose pas à plat (vue extérieure sur un écran debout seulement)"
    return ""


def role_de_vue(roles: str) -> bool:
    """Vrai si les rôles d'une place affichent la vue extérieure (vue 3D, vue + conning)."""
    return any(role in FENETRES_MONDE for role in roles_fenetre(roles)) if roles else False


def application_des_roles(roles: str) -> str:
    """Application de Phileas qui affiche ces rôles : « vue » (vue 3D), « radar », « ecdis » ou « instruments »."""
    if roles in ("radar", "ecdis"):
        return roles
    return "vue" if role_de_vue(roles) else "instruments"


def motif_roles(roles: str) -> str:
    """Motif du refus des rôles d'une place, "" s'ils sont admis : rôles connus (FENETRES), regroupement admis
    (`protocole.motif_fenetre`), ni la tout-en-un (outil d'essai, seule sur son navire) ni le rôle d'écran en
    configuration."""
    if not roles:
        return ""
    for role in roles_fenetre(roles):
        if role not in FENETRES:
            return motif_fenetre(role) or f"rôle « {_texte_sur(role, 30)} » inconnu"
        if role in (FENETRE_TOUT_EN_UN, FENETRE_ECRAN):
            return f"rôle « {role} » refusé dans une cabine"
    return motif_fenetre(roles)


def rang_son(places: list[Mapping[str, Any]]) -> int:
    """Rang de la place qui a la sortie son de la cabine : celle choisie, sinon la première dont un rôle est dans
    ROLES_SON (dans l'ordre de ROLES_SON) ; −1 : aucune."""
    for rang, place in enumerate(places):
        if place.get("son", False):
            return rang
    for role in ROLES_SON:
        for rang, place in enumerate(places):
            if role in roles_fenetre(str(place.get("roles", ""))):
                return rang
    return -1


def disposition_vide() -> dict[str, Any]:
    return {"oeil": dict(OEIL_DEFAUT), "places": [], "instruments": list(INSTRUMENTS), "type_navire": "", "nom": ""}


def type_navire_modele(modele: str, racine_bibliotheque: Path | None = None) -> str:
    """Type de navire d'un modèle de la bibliothèque, pour classer les configurations : premier mot de
    `[identite] type` de navire.toml, en minuscules sans accents (« ferry », « petrolier ») ; "" s'il est inconnu."""
    if not modele:
        return ""
    if racine_bibliotheque is None:
        from pytheas.commun.bibliotheque import chemin_navire
        chemin = chemin_navire(modele)
    else:
        chemin = Path(racine_bibliotheque) / "navires" / modele / "navire.toml"
    try:
        with open(chemin, "rb") as fichier:
            identite = tomllib.load(fichier).get("identite", {})
    except (OSError, tomllib.TOMLDecodeError):
        return ""
    texte = str(identite.get("type", "")).strip()
    premier = re.split(r"[\s,;:]+", texte)[0] if texte else ""
    sans_accents = "".join(c for c in unicodedata.normalize("NFD", premier) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9_]", "", sans_accents.lower())


class Cabines:
    """Écrans connus, dispositions des cabines et configurations enregistrées (une instance par serveur)."""

    def __init__(self, dossier: Path | None = None, exemples: Path | None = None) -> None:
        self.dossier = None if dossier is None else Path(dossier)
        if exemples is None:
            from pytheas.commun.chemins import RACINE_BIBLIOTHEQUE
            exemples = RACINE_BIBLIOTHEQUE / "cabines"
        self.exemples = Path(exemples)            # exemples de la bibliothèque (lecture seule)
        self.ecrans: dict[str, dict[str, Any]] = {}          # identifiant → écran connu
        self.dispositions: dict[str, dict[str, Any]] = {}    # cabine → disposition en vigueur
        self.derniere_archive = ""
        self._charger()

    # --- Persistance -----------------------------------------------------------------------------------
    def _charger(self) -> None:
        if self.dossier is None:
            return
        try:
            donnees = json.loads((self.dossier / FICHIER_ETAT).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return
        for ident, ecran in dict(donnees.get("ecrans", {})).items():
            if isinstance(ecran, dict) and isinstance(ident, str):
                ecran["mode"] = ecran.get("mode") if ecran.get("mode") in MODES_ECRAN else MODE_CONFIGURATION
                self.ecrans[ident] = ecran
        for cabine, disposition in dict(donnees.get("dispositions", {})).items():
            try:
                self.dispositions[str(cabine)] = self.normaliser(disposition)
            except (ErreurProtocole, KeyError, TypeError, ValueError):
                continue

    def sauver(self) -> None:
        if self.dossier is None:
            return
        self.dossier.mkdir(parents=True, exist_ok=True)
        # Une fenêtre libre jamais placée (essais, développement) n'est gardée que tant que le serveur tourne.
        ecrans = {ident: ecran for ident, ecran in self.ecrans.items()
                  if not ecran.get("libre_seulement") or self.place_de(ident) is not None}
        donnees = {"ecrans": ecrans, "dispositions": self.dispositions}
        temporaire = self.dossier / (FICHIER_ETAT + ".tmp")
        temporaire.write_text(json.dumps(donnees, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
        temporaire.replace(self.dossier / FICHIER_ETAT)

    # --- Écrans ----------------------------------------------------------------------------------------
    def annoncer(self, annonce: Mapping[str, Any], presents: set[str], actuel: str = "") -> str:
        """Écran annoncé (forme canonique du message ecran) → son identifiant, enregistré avec son grand numéro. Deux
        PC du même nom (identifiant d'appareil différent, l'autre présent) : l'identifiant prend le début de celui de
        l'appareil (« ~3f2a1c ») ; un appareil réinstallé (autre identifiant, l'ancien absent) reprend la place.
        `actuel` : écran déjà annoncé par la même fenêtre ; passée sur un autre écran du même PC, elle le garde, donc
        son grand numéro et sa place (ETDEL, 14/11/2026 : le numéro suit la fenêtre)."""
        appareil = _texte_sur(annonce.get("appareil", ""), 64)
        if actuel in self.ecrans and self.ecrans[actuel].get("poste") == _texte_sur(annonce["poste"],
                                                                                   LONGUEUR_NOM_POSTE):
            ident = actuel
        else:
            base, tourne = (identifiant_ecran(annonce["poste"], int(annonce["ecran"]), int(annonce[a]), int(annonce[b]))
                            for a, b in (("largeur", "hauteur"), ("hauteur", "largeur")))
            # Un téléphone lancé dans l'autre sens annonce sa résolution tournée : c'est le même écran.
            if (annonce.get("plateforme") == "android" and self.place_de(base) is None
                    and appareil and self.ecrans.get(tourne, {}).get("appareil") == appareil):
                base = tourne
            ident = base
            connu = self.ecrans.get(base)
            if connu is not None and appareil and connu.get("appareil") and connu["appareil"] != appareil:
                double = f"{base}~{re.sub(r'[^A-Za-z0-9]', '', appareil)[:6]}"
                if double in self.ecrans or base in presents:
                    ident = double
            # Deux fenêtres sur un même écran (essais, petit PC) : la seconde est l'écran « /2 », et ainsi de suite.
            racine, rang = ident, 2
            while ident in presents:
                ident, rang = f"{racine}/{rang}", rang + 1
            # Plusieurs fenêtres calées sur cet écran : celle qui s'ouvre reprend une place de son application.
            siens = [e for e in self.ecrans if (e == racine or e.startswith(racine + "/")) and e not in presents
                     and (lieu := self.place_de(e)) is not None
                     and application_des_roles(self.dispositions[lieu[0]]["places"][lieu[1]]["roles"])
                     == annonce.get("application")]
            if siens and ident not in siens:
                ident = siens[0]
        ecran = self.ecrans.get(ident)
        if ecran is None:
            numeros = {int(e.get("numero", 0)) for e in self.ecrans.values()}
            numero = next(k for k in range(1, len(numeros) + 2) if k not in numeros)
            ecran = {"numero": numero, "mode": MODE_CONFIGURATION}
            if annonce.get("libre", False):
                ecran["libre_seulement"] = True
            self.ecrans[ident] = ecran
        if not annonce.get("libre", False):
            ecran.pop("libre_seulement", None)
        ecran.update({"appareil": appareil or ecran.get("appareil", ""),
                      "poste": _texte_sur(annonce["poste"], LONGUEUR_NOM_POSTE), "ecran": int(annonce["ecran"]),
                      "largeur": int(annonce["largeur"]), "hauteur": int(annonce["hauteur"]),
                      "largeur_mm": float(annonce.get("largeur_mm", 0.0)),
                      "hauteur_mm": float(annonce.get("hauteur_mm", 0.0)),
                      "fenetre_largeur": int(annonce.get("fenetre_largeur", 0)),
                      "fenetre_hauteur": int(annonce.get("fenetre_hauteur", 0)),
                      "application": _texte_sur(annonce.get("application", ""), 20),
                      "plateforme": _texte_sur(annonce.get("plateforme", ""), 20)})
        if self.place_de(ident) is None:
            ecran["mode"] = MODE_CONFIGURATION          # écran non attribué : il attend en configuration
        self.sauver()
        return ident

    def place_de(self, ident: str) -> tuple[str, int] | None:
        """(cabine, rang de la place) occupée par l'écran, None s'il n'est pas attribué."""
        if not ident:
            return None
        for cabine, disposition in self.dispositions.items():
            for rang, place in enumerate(disposition["places"]):
                if place["ident"] == ident:
                    return cabine, rang
        return None

    def mode(self, ident: str) -> str:
        return str(self.ecrans.get(ident, {}).get("mode", MODE_CONFIGURATION))

    # --- Dispositions ----------------------------------------------------------------------------------
    def normaliser(self, recue: Mapping[str, Any]) -> dict[str, Any]:
        """Disposition reçue (forme canonique) → disposition vérifiée, vues des écrans calculées ; ErreurCabines sinon."""
        oeil = {"x": float(recue["oeil"].get("x", 0.0)), "y": float(recue["oeil"].get("y", 0.0)),
                "hauteur": float(recue["oeil"]["hauteur"])}
        places_recues = list(recue.get("places", []))
        if len(places_recues) > PLACES_MAX:
            raise ErreurCabines(f"au plus {PLACES_MAX} places par cabine")
        places: list[dict[str, Any]] = []
        idents: set[str] = set()
        for rang, place in enumerate(places_recues):
            nom = _texte_sur(place.get("nom", ""), LONGUEUR_NOM_PLACE) or f"place {rang + 1}"
            roles = remplacer_roles_retires(str(place.get("roles", "")))
            motif = motif_roles(roles)
            if motif:
                raise ErreurCabines(f"place « {nom} » : {motif}")
            pose = str(place.get("pose", POSE_DEBOUT))
            motif = motif_pose(pose, roles)
            if motif:
                raise ErreurCabines(f"place « {nom} » : {motif}")
            ident = str(place.get("ident", ""))
            if ident and ident in idents:
                raise ErreurCabines(f"place « {nom} » : écran déjà placé dans cette cabine")
            if ident:
                idents.add(ident)
            ecrans = self._ecrans_joints(nom, ident, place.get("ecrans", []))
            # 0.31.0 : GPS et gyro de la place (GPS 1 ou 2, GYRO 1 ou 2 ; défaut 1).
            capteurs = {sorte: place.get(sorte, 1) for sorte in ("gps", "gyro")}
            for sorte, numero in capteurs.items():
                if numero not in NUMEROS_CAPTEUR:
                    raise ErreurCabines(f"place « {nom} » : {sorte} {_texte_sur(numero, 10)} refusé (1 ou 2)")
            propre = {"nom": nom, "ident": ident, "roles": roles, "x": float(place["x"]), "y": float(place["y"]),
                      "orientation": math.atan2(math.sin(float(place.get("orientation", 0.0))),
                                                math.cos(float(place.get("orientation", 0.0)))) + 0.0,
                      "largeur": float(place["largeur"]), "hauteur": float(place["hauteur"]),
                      "bas": float(place.get("bas", BAS_ECRAN_DEFAUT)), "pose": pose, "vue": None,
                      "ecrans": ecrans, "son": bool(place.get("son", False)),
                      "portrait": bool(place.get("portrait", False)),
                      "gps": int(capteurs["gps"]), "gyro": int(capteurs["gyro"]),
                      "plein_ecran": bool(place.get("plein_ecran", False)),
                      "image_hauteur": float(place.get("image_hauteur", 1.0)),
                      "image_position": str(place.get("image_position", IMAGE_POSITIONS[0]))}
            if not IMAGE_HAUTEUR_MIN <= propre["image_hauteur"] <= 1.0 \
                    or propre["image_position"] not in IMAGE_POSITIONS:
                raise ErreurCabines(f"place « {nom} » : hauteur d'image utile de {IMAGE_HAUTEUR_MIN} à 1 attendue, "
                                    f"position parmi {', '.join(IMAGE_POSITIONS)}")
            if role_de_vue(roles):
                propre["vue"] = vue_place(oeil, propre)
                if propre["vue"] is None:
                    raise ErreurCabines(f"place « {nom} » : l'œil n'est pas devant cet écran de vue")
            places.append(propre)
        if sum(place["son"] for place in places) > 1:
            raise ErreurCabines("une seule sortie son par cabine")
        # (PC, écran de Windows) → place qui le couvre ; deux fenêtres d'un même écran (« /2 ») se calent toutes deux,
        # jamais avec une fenêtre étendue à plusieurs écrans.
        couverts: dict[tuple[str, int], dict[str, Any]] = {}
        for place in places:
            ecran = self.ecrans.get(place["ident"])
            if ecran is None:
                continue
            for numero in [int(ecran.get("ecran", 0)), *place["ecrans"]]:
                cle = (str(ecran.get("poste", "")), numero)
                if cle in couverts and (place["ecrans"] or couverts[cle]["ecrans"]):
                    raise ErreurCabines(f"place « {place['nom']} » : écran {numero + 1} de {cle[0]} déjà couvert par "
                                        f"« {couverts[cle]['nom']} »")
                couverts[cle] = place
        # 0.31.0 : anciens noms (gps, gyro) d'une configuration enregistrée : leurs deux capteurs.
        instruments = [nom for nom in lire_instruments(recue.get("instruments", INSTRUMENTS)) if nom in INSTRUMENTS]
        return {"oeil": oeil, "places": places, "instruments": instruments,
                "type_navire": _texte_sur(recue.get("type_navire", ""), 40), "nom": _texte_sur(recue.get("nom", ""), 40)}

    def _ecrans_joints(self, nom: str, ident: str, recus: Any) -> list[int]:
        """Écrans de Windows du même PC couverts en plus par la fenêtre de la place (triés, sans le sien)."""
        propre = self.ecrans.get(ident, {}).get("ecran")
        ecrans = sorted({int(n) for n in recus} - ({int(propre)} if propre is not None else set()))
        if len(ecrans) > ECRANS_JOINTS_MAX or any(n < 0 for n in ecrans):
            raise ErreurCabines(f"place « {nom} » : de 0 à {ECRANS_JOINTS_MAX} écrans joints, numéros positifs")
        if ecrans and not ident:
            raise ErreurCabines(f"place « {nom} » : écrans joints seulement à une place qui a son écran")
        return ecrans

    def disposer(self, cabine: str, recue: Mapping[str, Any]) -> set[str]:
        """Nouvelle disposition de la cabine ; un écran placé ici quitte sa place d'une autre cabine. Rend les
        identifiants des écrans dont l'affectation a pu changer."""
        cabine = _texte_sur(cabine, LONGUEUR_NOM_CABINE)
        if not cabine:
            raise ErreurCabines("configurateur : cabine attendue")
        if cabine not in self.dispositions and len(self.dispositions) >= CABINES_MAX:
            raise ErreurCabines(f"au plus {CABINES_MAX} cabines")
        disposition = self.normaliser(recue)
        touches = {p["ident"] for p in self.dispositions.get(cabine, disposition_vide())["places"] if p["ident"]}
        nouveaux = {p["ident"] for p in disposition["places"] if p["ident"]}
        for autre, autre_disposition in self.dispositions.items():
            if autre == cabine:
                continue
            for place in autre_disposition["places"]:
                if place["ident"] in nouveaux:
                    place["ident"] = ""                  # l'écran change de cabine
        self.dispositions[cabine] = disposition
        for ident in touches - nouveaux:
            if ident in self.ecrans and self.place_de(ident) is None:
                self.ecrans[ident]["mode"] = MODE_CONFIGURATION   # renvoyé dans les non attribués par l'instructeur
        self.sauver()
        return touches | nouveaux

    def renommer_cabine(self, cabine: str, nouveau: str) -> set[str]:
        """Cabine renommée (disposition gardée) ; rend les écrans de ses places (leur affectation nomme la cabine).
        Une cabine sans disposition (seulement nommée dans la préparation) n'a rien à renommer ici."""
        nouveau = _texte_sur(nouveau, LONGUEUR_NOM_CABINE)
        if not nouveau:
            raise ErreurCabines("renommer la cabine : nouveau nom attendu")
        if nouveau != cabine and nouveau in self.dispositions:
            raise ErreurCabines(f"cabine « {nouveau} » déjà existante")
        disposition = self.dispositions.pop(cabine, None)
        if disposition is None:
            return set()
        self.dispositions[nouveau] = disposition
        self.sauver()
        return {p["ident"] for p in disposition["places"] if p["ident"]}

    def supprimer_ecran(self, ident: str) -> None:
        """Écran oublié (ETDEL, 14/11/2026) ; jamais un écran placé. L'appelant refuse un écran présent ; une fenêtre
        qui revient sur lui est un écran jamais vu."""
        if ident not in self.ecrans:
            raise ErreurCabines(f"écran « {ident[:80]} » inconnu")
        if self.place_de(ident) is not None:
            raise ErreurCabines(f"écran {int(self.ecrans[ident]['numero'])} placé : le retirer d'abord de sa place")
        del self.ecrans[ident]
        self.sauver()

    def supprimer_cabine(self, cabine: str) -> set[str]:
        """Cabine supprimée : ses écrans redeviennent non attribués (mode configuration) ; rend leurs identifiants."""
        disposition = self.dispositions.pop(cabine, None)
        if disposition is None:
            return set()
        idents = {p["ident"] for p in disposition["places"] if p["ident"]}
        for ident in idents:
            if ident in self.ecrans and self.place_de(ident) is None:
                self.ecrans[ident]["mode"] = MODE_CONFIGURATION
        self.sauver()
        return idents

    def basculer(self, mode: str, cabine: str = "", ident: str = "") -> set[str]:
        """Mode configuration ou simulation d'un écran (`ident`), d'une cabine, ou de tous les écrans attribués ; un
        écran non attribué reste en configuration. Rend les identifiants basculés."""
        if mode not in MODES_ECRAN:
            raise ErreurCabines(f"basculer : mode « {_texte_sur(mode, 30)} » inconnu ({', '.join(MODES_ECRAN)})")
        if ident:
            if ident not in self.ecrans:
                raise ErreurCabines(f"écran « {_texte_sur(ident, 60)} » inconnu")
            cibles = {ident}
        elif cabine:
            if cabine not in self.dispositions:
                raise ErreurCabines(f"cabine « {_texte_sur(cabine, LONGUEUR_NOM_CABINE)} » sans disposition")
            cibles = {p["ident"] for p in self.dispositions[cabine]["places"] if p["ident"]}
        else:
            cibles = {p["ident"] for d in self.dispositions.values() for p in d["places"] if p["ident"]}
        basculees: set[str] = set()
        for cible in cibles:
            if cible not in self.ecrans:
                continue                               # écran placé mais jamais vu (configuration importée)
            nouveau = mode if self.place_de(cible) is not None else MODE_CONFIGURATION
            self.ecrans[cible]["mode"] = nouveau
            basculees.add(cible)
        self.sauver()
        return basculees

    # --- Affectation et état -----------------------------------------------------------------------------
    def affectation(self, ident: str, navires: Mapping[str, str], clignoter: bool = False) -> dict[str, Any]:
        """Message affectation de l'écran ; `navires` : cabine → navire attribué ("" : aucun)."""
        ecran = self.ecrans.get(ident, {})
        message = {"type": "affectation", "ident": ident, "numero": float(ecran.get("numero", 0)),
                   "mode": MODE_CONFIGURATION, "nom": "", "cabine": "", "navire": "", "roles": "", "vue": None,
                   "panorama": [], "clignoter": bool(clignoter), "ecrans": [], "son": True, "portrait": False,
                   "gps": 1.0, "gyro": 1.0, "plein_ecran": False, "image_haut": 0.0, "image_bas": 1.0}
        lieu = self.place_de(ident)
        if lieu is None:
            return message
        cabine, rang = lieu
        places = self.dispositions[cabine]["places"]
        place = places[rang]
        message.update({"mode": self.mode(ident), "nom": place["nom"], "cabine": cabine,
                        "navire": navires.get(cabine, ""), "roles": place["roles"], "vue": place["vue"],
                        "panorama": [p["vue"] for p in places if p["vue"] is not None],
                        "ecrans": [float(ecran.get("ecran", 0)), *map(float, place["ecrans"])] if place["ecrans"]
                        else [], "son": rang_son(places) == rang, "portrait": place["portrait"],
                        "gps": float(place["gps"]), "gyro": float(place["gyro"]),
                        "plein_ecran": place["plein_ecran"]})
        if place["vue"] is not None:
            message["image_haut"], message["image_bas"] = zone_image(self.dispositions[cabine]["oeil"], place)
        return message

    def etat(self, presents: Mapping[str, Mapping[str, Any]], navires: Mapping[str, str],
             modeles: Mapping[str, str], conduites: set[str] | frozenset[str] = frozenset()) -> dict[str, Any]:
        """Message cabines (poste instructeur). `presents` : identifiant → {adresse, fenetre_id, libre} des écrans
        connectés ; `navires` : cabine → navire attribué ; `modeles` : cabine → modèle de ce navire ; `conduites` :
        cabines dont une fenêtre de conduite connectée suit le navire (fenêtre libre comprise)."""
        ecrans = []
        for ident, ecran in sorted(self.ecrans.items(), key=lambda e: int(e[1].get("numero", 0))):
            lieu = self.place_de(ident)
            present = presents.get(ident)
            ecrans.append({
                "ident": ident, "numero": float(ecran.get("numero", 0)), "poste": str(ecran.get("poste", "")),
                "ecran": float(ecran.get("ecran", 0)), "largeur": float(ecran.get("largeur", 0)),
                "hauteur": float(ecran.get("hauteur", 0)), "largeur_mm": float(ecran.get("largeur_mm", 0.0)),
                "hauteur_mm": float(ecran.get("hauteur_mm", 0.0)), "application": str(ecran.get("application", "")),
                "fenetre_largeur": float(ecran.get("fenetre_largeur", 0)),
                "fenetre_hauteur": float(ecran.get("fenetre_hauteur", 0)),
                "plateforme": str(ecran.get("plateforme", "")), "present": present is not None,
                "libre": bool(present is not None and present.get("libre", False)),
                "adresse": "" if present is None else str(present.get("adresse", "")),
                "fenetre_id": "" if present is None else str(present.get("fenetre_id", "")),
                "cabine": "" if lieu is None else lieu[0],
                "place": "" if lieu is None else self.dispositions[lieu[0]]["places"][lieu[1]]["nom"],
                "mode": self.mode(ident)})
        cabines = []
        for cabine in sorted(set(self.dispositions) | set(navires)):
            disposition = self.dispositions.get(cabine, disposition_vide())
            absents = [p["nom"] for p in disposition["places"] if p["ident"] and p["ident"] not in presents]
            # Écran piloté présent dont l'application n'affiche pas les rôles de sa place (vide : projet ouvert dans
            # l'éditeur, qui admet tout) : il reste à son écran de configuration, à relancer. Une fenêtre libre
            # garde son propre rôle et fonctionne : elle n'est pas signalée.
            a_relancer = []
            for p in disposition["places"]:
                if not (p["ident"] in presents and p["roles"]) or presents[p["ident"]].get("libre", False):
                    continue
                application = str(self.ecrans.get(p["ident"], {}).get("application", ""))
                attendue = application_des_roles(p["roles"])
                if application and application != attendue:
                    a_relancer.append({"place": p["nom"], "application": application, "attendue": attendue})
            relancer = {r["place"] for r in a_relancer}
            conduite = cabine in conduites or any(p["ident"] in presents and p["nom"] not in relancer
                                                  and any(r in FENETRES_CONDUITE for r in roles_fenetre(p["roles"]))
                                                  for p in disposition["places"] if p["ident"] and p["roles"])
            cabines.append({"cabine": cabine, "navire": navires.get(cabine, ""),
                            "type_navire": type_navire_modele(modeles.get(cabine, "")),
                            "disposition": disposition, "absents": absents, "a_relancer": a_relancer,
                            "conduite": conduite})
        return {"type": "cabines", "ecrans": ecrans, "cabines": cabines, "enregistrees": self.enregistrees(),
                "archives": self.archives(), "archive": self.derniere_archive}

    # --- Configurations enregistrées -------------------------------------------------------------------
    def _dossier(self) -> Path:
        if self.dossier is None:
            raise ErreurCabines("aucun dossier des enregistrements : configurations non enregistrables")
        return self.dossier

    @staticmethod
    def _nom(nom: str) -> str:
        if not MOTIF_NOM.fullmatch(nom or ""):
            raise ErreurCabines(f"nom « {_texte_sur(nom, 40)} » refusé : lettres minuscules sans accent, chiffres et "
                                "« _ », 40 au plus")
        return nom

    def _chemin_lecture(self, nom: str) -> Path | None:
        """Configuration `nom` : celle des enregistrements, sinon un exemple de la bibliothèque ; None si aucune."""
        for dossier in ((self.dossier,) if self.dossier is not None else ()) + (self.exemples,):
            chemin = dossier / f"{nom}.toml"
            if chemin.is_file():
                return chemin
        return None

    def enregistrees(self) -> list[dict[str, Any]]:
        """Configurations enregistrées, puis exemples de la bibliothèque (`exemple` vrai) dont le nom n'est pas pris."""
        liste: list[dict[str, Any]] = []
        noms: set[str] = set()
        for dossier, exemple in ((self.dossier, False), (self.exemples, True)):
            if dossier is None or not dossier.is_dir():
                continue
            for chemin in sorted(dossier.glob("*.toml")):
                if chemin.stem in noms:
                    continue
                try:
                    cabine, disposition = lire_configuration(chemin.read_text(encoding="utf-8"))
                except (OSError, ValueError, KeyError, TypeError):
                    continue
                noms.add(chemin.stem)
                liste.append({"nom": chemin.stem, "cabine": cabine, "type_navire": disposition["type_navire"],
                              "places": float(len(disposition["places"])), "exemple": exemple})
        return liste

    def archives(self) -> list[str]:
        if self.dossier is None or not (self.dossier / DOSSIER_ARCHIVES).is_dir():
            return []
        return sorted(chemin.name for chemin in (self.dossier / DOSSIER_ARCHIVES).glob("*.zip"))

    def enregistrer(self, cabine: str, nom: str, remplacer: bool, type_navire: str = "") -> Path:
        """Disposition en vigueur de la cabine enregistrée sous `nom` (avec le type de navire de la cabine)."""
        nom = self._nom(nom)
        disposition = dict(self.dispositions.get(cabine) or disposition_vide())
        if not disposition["places"]:
            raise ErreurCabines(f"cabine « {_texte_sur(cabine, LONGUEUR_NOM_CABINE)} » sans place à enregistrer")
        disposition["nom"] = nom
        if type_navire:
            disposition["type_navire"] = type_navire
        chemin = self._dossier() / f"{nom}.toml"
        if (self.exemples / f"{nom}.toml").is_file():
            raise ErreurCabines(f"« {nom} » est un exemple de la bibliothèque : choisir un autre nom")
        if chemin.exists() and not remplacer:
            raise ErreurCabines(f"configuration « {nom} » déjà enregistrée (remplacer pour l'écraser)")
        chemin.parent.mkdir(parents=True, exist_ok=True)
        chemin.write_text(ecrire_configuration(cabine, disposition), encoding="utf-8", newline="\n")
        self.dispositions[cabine] = disposition
        self.sauver()
        return chemin

    def charger(self, cabine: str, nom: str) -> set[str]:
        nom = self._nom(nom)
        chemin = self._chemin_lecture(nom)
        if chemin is None:
            raise ErreurCabines(f"configuration « {nom} » introuvable")
        _, disposition = lire_configuration(chemin.read_text(encoding="utf-8"))
        disposition["nom"] = nom
        return self.disposer(cabine, disposition)

    def supprimer(self, nom: str) -> None:
        chemin = self._dossier() / f"{self._nom(nom)}.toml"
        if not chemin.is_file():
            raise ErreurCabines(f"configuration « {nom} » introuvable")
        chemin.unlink()

    def renommer(self, nom: str, nouveau: str) -> None:
        ancien = self._dossier() / f"{self._nom(nom)}.toml"
        cible = self._dossier() / f"{self._nom(nouveau)}.toml"
        if not ancien.is_file():
            raise ErreurCabines(f"configuration « {nom} » introuvable")
        if cible.exists():
            raise ErreurCabines(f"configuration « {nouveau} » déjà enregistrée")
        cabine, disposition = lire_configuration(ancien.read_text(encoding="utf-8"))
        disposition["nom"] = nouveau
        cible.write_text(ecrire_configuration(cabine, disposition), encoding="utf-8", newline="\n")
        ancien.unlink()
        for propre in self.dispositions.values():
            if propre.get("nom") == nom:
                propre["nom"] = nouveau
        self.sauver()

    def exporter(self, nom: str = "") -> str:
        """Archive zip d'une configuration (`nom`) ou de toutes ("") dans archives/ ; rend son nom."""
        dossier = self._dossier()
        fichiers = [dossier / f"{self._nom(nom)}.toml"] if nom else sorted(dossier.glob("*.toml"))
        fichiers = [f for f in fichiers if f.is_file()]
        if not fichiers:
            raise ErreurCabines("aucune configuration à exporter")
        horodatage = datetime.now().strftime("%Y%m%d_%H%M%S")
        archive = f"cabines_{nom or 'toutes'}_{horodatage}.zip"
        (dossier / DOSSIER_ARCHIVES).mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(dossier / DOSSIER_ARCHIVES / archive, "w", zipfile.ZIP_DEFLATED) as zip_:
            for fichier in fichiers:
                zip_.write(fichier, fichier.name)
        self.derniere_archive = archive
        return archive

    def importer(self, archive: str, remplacer: bool) -> list[str]:
        """Configurations d'une archive de archives/ ajoutées aux enregistrées ; rend leurs noms. Une configuration
        illisible ou un nom refusé font refuser toute l'archive ; un nom déjà enregistré aussi, sauf `remplacer`."""
        if not MOTIF_ARCHIVE.fullmatch(archive or ""):
            raise ErreurCabines(f"archive « {_texte_sur(archive, 80)} » : nom de fichier .zip attendu")
        chemin = self._dossier() / DOSSIER_ARCHIVES / archive
        if not chemin.is_file():
            raise ErreurCabines(f"archive « {archive} » introuvable dans {DOSSIER_ARCHIVES}")
        lues: dict[str, str] = {}
        try:
            with zipfile.ZipFile(chemin) as zip_:
                for info in zip_.infolist():
                    nom = Path(info.filename).name
                    if not nom.endswith(".toml") or info.file_size > 1_000_000:
                        continue
                    texte = zip_.read(info).decode("utf-8")
                    lire_configuration(texte)
                    lues[self._nom(nom[:-5])] = texte
        except (zipfile.BadZipFile, UnicodeDecodeError, ValueError, KeyError, TypeError) as panne:
            raise ErreurCabines(f"archive « {archive} » illisible : {panne}") from panne
        if not lues:
            raise ErreurCabines(f"archive « {archive} » sans configuration")
        existantes = [nom for nom in lues if (self._dossier() / f"{nom}.toml").exists()]
        if existantes and not remplacer:
            raise ErreurCabines(f"déjà enregistrée(s) : {', '.join(existantes)} (remplacer pour les écraser)")
        for nom, texte in lues.items():
            (self._dossier() / f"{nom}.toml").write_text(texte, encoding="utf-8", newline="\n")
        return sorted(lues)


# --- Fichiers TOML des configurations -------------------------------------------------------------------------
def ecrire_configuration(cabine: str, disposition: Mapping[str, Any]) -> str:
    """Configuration enregistrée (TOML lisible à la main ; angles en degrés)."""
    import tomli_w

    contenu = {
        "configuration": {"nom": disposition.get("nom", ""), "cabine": cabine,
                          "type_navire": disposition.get("type_navire", ""),
                          "instruments": list(disposition.get("instruments", INSTRUMENTS))},
        "oeil": {"x": disposition["oeil"]["x"], "y": disposition["oeil"]["y"],
                 "hauteur": disposition["oeil"]["hauteur"]},
        "places": [{"nom": p["nom"], "ident": p["ident"], "roles": p["roles"], "x": p["x"], "y": p["y"],
                    "orientation_deg": round(math.degrees(p["orientation"]), 6), "largeur": p["largeur"],
                    "hauteur": p["hauteur"], "bas": p["bas"], "pose": p.get("pose", POSE_DEBOUT),
                    "ecrans": list(p.get("ecrans", [])), "son": bool(p.get("son", False)),
                    "portrait": bool(p.get("portrait", False)), "gps": int(p.get("gps", 1)),
                    "gyro": int(p.get("gyro", 1)), "plein_ecran": bool(p.get("plein_ecran", False)),
                    "image_hauteur": float(p.get("image_hauteur", 1.0)),
                    "image_position": str(p.get("image_position", IMAGE_POSITIONS[0]))}
                   for p in disposition["places"]],
    }
    entete = ("# ETDEL © 2026 — configuration de cabine (configurateur du poste instructeur)\n"
              "# Repère de la cabine vue de dessus : x vers tribord, y vers l'avant, m ; hauteurs au-dessus du plancher ;\n"
              "# orientation_deg : direction du regard vers l'écran, relative à l'avant, > 0 vers tribord ;\n"
              "# ident : écran de la place (nom du PC, numéro d'écran de Windows, résolution) ; \"\" : place libre ;\n"
              "# pose : \"debout\" (défaut) ou \"plat\" (posé sur le pupitre : hauteur = profondeur de l'image, bas = "
              "hauteur du plan) ;\n"
              "# ecrans : écrans de Windows du même PC couverts en plus par la fenêtre ; son : sortie son de la cabine ;\n"
              "# portrait : écran tourné en portrait (faux : paysage) ; gps, gyro : GPS et gyro (1 ou 2) montrés "
              "par la place ;\n"
              "# plein_ecran : fenêtre de la place en plein écran (faux : en fenêtre) ;\n"
              "# image_hauteur : écran de vue, part de sa hauteur où l'image est montrée (0.3 à 1), le reste noir ;\n"
              "# image_position : \"centre\" (défaut), \"haut\" ou \"bas\".\n")
    return entete + tomli_w.dumps(contenu)


def lire_configuration(texte: str) -> tuple[str, dict[str, Any]]:
    """(cabine, disposition sous la forme du protocole) d'une configuration enregistrée ; ValueError sinon."""
    donnees = tomllib.loads(texte)
    section = donnees.get("configuration", {})
    oeil = donnees.get("oeil", OEIL_DEFAUT)
    places = []
    for place in donnees.get("places", []):
        places.append({"nom": str(place.get("nom", "")), "ident": str(place.get("ident", "")),
                       "roles": str(place.get("roles", "")), "x": float(place["x"]), "y": float(place["y"]),
                       "orientation": math.radians(float(place.get("orientation_deg", 0.0))),
                       "largeur": float(place["largeur"]), "hauteur": float(place["hauteur"]),
                       "bas": float(place.get("bas", BAS_ECRAN_DEFAUT)), "pose": str(place.get("pose", POSE_DEBOUT)),
                       "ecrans": [int(n) for n in place.get("ecrans", [])], "son": bool(place.get("son", False)),
                       "portrait": bool(place.get("portrait", False)), "gps": place.get("gps", 1),
                       "gyro": place.get("gyro", 1), "plein_ecran": bool(place.get("plein_ecran", False)),
                       "image_hauteur": float(place.get("image_hauteur", 1.0)),
                       "image_position": str(place.get("image_position", IMAGE_POSITIONS[0]))})
    disposition = {"oeil": {"x": float(oeil.get("x", 0.0)), "y": float(oeil.get("y", 0.0)),
                            "hauteur": float(oeil.get("hauteur", OEIL_DEFAUT["hauteur"]))},
                   "places": places, "instruments": list(section.get("instruments", INSTRUMENTS)),
                   "type_navire": str(section.get("type_navire", "")), "nom": str(section.get("nom", ""))}
    if disposition["oeil"]["hauteur"] <= 0.0:
        raise ValueError("hauteur de l'œil positive attendue")
    return str(section.get("cabine", "")), Cabines(None, Path()).normaliser(disposition)

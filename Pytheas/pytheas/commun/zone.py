# ETDEL © 2026 — zone de navigation : plan de calcul, emprise, terres, balises ; test « à terre » ; message zone
"""Zone de navigation chargée depuis son zone.toml (§ 7 ; format dans `pytheas.commun.bibliotheque`).

Le fichier donne les positions en WGS84 (degrés décimaux) ; la zone les projette une fois pour toutes dans le
plan de calcul, le Lambert Manche (`geo.PlanMonde`, § 4.7) : n vers le Nord grille, e vers l'Est (m). [emprise] y
est comptée depuis la projection de [centre] ; l'orientation des plateaux ([bathymetrie], cap vrai de l'axe) y
devient un cap grille (ψ_g = ψ − γ au plateau) ; largeurs, rayons et demi-axes sont lus en mètres du plan (facteur
d'échelle non appliqué). Le serveur calcule dans ce plan ; les clients reçoivent les deux (message « zone »).

Terres : polygones simples, fermés implicitement, de sens quelconque. Un point est à terre s'il est dans l'un
d'eux, selon la règle pair-impair (nombre de côtés coupés par une demi-droite issue du point vers l'Est), calculée
avec numpy sur tous les côtés d'un polygone à la fois après un tri par boîte englobante. Un point exactement sur
le contour peut être compté dedans ou dehors : sans conséquence pour une alerte. Profondeur : eau profonde partout,
valeur unique, ou (J5) bathymétrie paramétrique de la section [bathymetrie] (`pytheas.commun.bathymetrie`) : cotes au
zéro hydrographique, marée nulle (hauteur d'eau = cote) ; la marée viendra avec les zones réelles.

Décor (J12a, 0.11.0) : genre et altitude des terres (relief simple de la vue 3D), feux (des balises et à terre :
caractère, couleur, phases, portée nominale, secteurs), amers, bâtiments, ouvrages (défenses, quais) et alignements,
projetés dans le plan et publiés dans le message « zone » (`decor`) pour la vue 3D et la carte. Sans effet sur la
physique : seules les terres comptent pour le test « à terre » et le talus côtier de la bathymétrie.

Ouvrages physiques (J6a) : les [[ouvrages]] (défenses, quais, ducs-d'Albe) sont aussi gardés, projetés sans arrondi,
dans `Zone.ouvrages`, avec la fiche physique facultative des défenses (energie_kJ, ecrasement_m, frottement) : ce sont
les obstacles des contacts (`pytheas.serveur.physique.contact`, `pytheas.serveur.contacts`).

Zones réelles (J11, 0.19.0) : livrées par le projet Monde avec leur paquet (`paquet/`, hors git, § 7.16) : éléments
(terres à trous, balises, feux, amers, bâtiments, ouvrages) ajoutés aux tables de zone.toml par `lire_zone`, grille de
cotes au zéro hydrographique (`BathymetrieGrille`), marée fixe ([maree] hauteur_m, hauteur d'eau = cote + marée),
empreinte du paquet (`paquet/empreinte.toml`) et fichiers d'affichage publiés aux postes
(message « zone », champ « paquet ») : la carte complète des postes (`carte/zone_affichage.json`, le message « zone »
complet, trop long pour une ligne du protocole) et les cartes S-57 du poste instructeur (`carte/rendu_s57/*.json`).
Le message « zone » d'une telle zone est allégé (terres simplifiées sans trous, sans bâtiments ni ouvrages, grille au
pas du message) pour tenir dans une ligne : un poste qui n'a pas le paquet a quand même une carte. Les zones chargées
sont gardées en mémoire (une zone réelle met plusieurs secondes à se lire), tant que leurs fichiers ne changent pas.

Zone livrée par le projet Monde (0.28.0, contrat du § 7.12.1), repérée par son `monde.json`, à côté du format zone.toml
(`_charger_monde`) : plan de calcul = Lambert Manche (`geo.PlanMonde`, (n, e) = (y, x)) ; fonds
par la grille `bathy/` (altitudes au niveau moyen ramenées en cotes au ZH de `niveaux.zh`) ; 0.29.0, monde en pyramide
(index des tuiles au format 2) : fonds par les grilles des tuiles `z/x/y` (`BathymetrieNiveaux`), emprise = présence
d'une grille, eau profonde hors du monde ; marée fixe du scénario
comptée depuis ce ZH ; à terre : cote de la grille au-dessus de la PM du coefficient 95 (`niveaux.pm95`) ; balises
tirées de `balisage.json` ; obstacles de `obstacles.json` gardés tels quels (`obstacles_monde`) ; `monde.json`,
`balisage.json`, l'index des tuiles, le catalogue de la banque (`banque/catalogue.json`) et, quand le monde le livre,
`plans_eau.json` (rôle `plans_eau` : géométrie des portes d'écluse de la vue 3D) publiés aux postes, les
fichiers des tuiles, les modèles de la banque et ceux des remarquables (`remarquables/*.glb`) demandables (fichiers
secondaires).
Cellules S-57 livrées avec le monde (`ecdis/ENC_ROOT/`) : rendues pour la carte du poste instructeur (rôle
`carte_s57`, `pytheas.outils.rendu_s57.rendre_monde`, rendus dans `carte/rendu_s57/`, dérivés de Pytheas) ; leur bâti
et leurs amers remplissent `decor` pour le radar seul (message allégé : le bâti reste au serveur) ; leurs traits de
quai (SLCONS, CATSLC 6, 15, 16) sont les ouvrages de contact (`_quais_monde` : quais nus, défenses non livrées,
§ 7.12.5), absents du message « zone ». Terres vides : le test « à terre » reste celui de la grille. Monde en pyramide :
mer dérivée de ses fonds (`pytheas.commun.mer`, rôle `mer`, pièces secondaires sous `carte/mer/`) pour les postes.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import math
import tempfile
import tomllib
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from pytheas.commun.bathymetrie import Bathymetrie, BathymetrieGrille, BathymetrieNiveaux, Chenal, Plateau
from pytheas.commun.bibliotheque import (
    FICHIER_MONDE, FICHIER_OUVRAGES_SCENE, PROFONDEUR_BATHYMETRIE, PROFONDEUR_GRILLE, PROFONDEUR_INFINIE, ErreurBibliotheque, chemin_zone,
    dossier_paquet,
    empreinte_dossier,
    lire_json_monde,
    lire_zone,
)
from pytheas.commun.geo import NOM_LAMBERT_MANCHE, PROJ_LAMBERT_MANCHE, PlanMonde, monde_vers_geo
from pytheas.commun.mer import mer_monde
from pytheas.commun.protocole import (
    ALTITUDE_TERRE_DEFAUT, ROLE_FICHIER_BALISAGE, ROLE_FICHIER_BANQUE, ROLE_FICHIER_MER, ROLE_FICHIER_MONDE,
    ROLE_FICHIER_PLANS_EAU, ROLE_FICHIER_TUILES, ZONE, ErreurProtocole, angle_0_2pi, encoder_ligne,
)

# Positions n, e du message « zone » arrondies au centimètre : la donnée source (1e-7 degré) n'est pas plus fine,
# et le message tient dans une ligne TCP (TAILLE_MAX_LIGNE du protocole).
DECIMALES_MESSAGE = 2
# J11 : message « zone » allégé d'une zone à paquet : tolérances successives (m) de simplification des terres
# (Douglas-Peucker) jusqu'à ce que le message tienne dans une ligne du protocole, avec une marge pour le champ paquet.
TOLERANCES_ALLEGEMENT = (5.0, 10.0, 20.0, 40.0, 80.0, 160.0)
# J11c : polygones de terre de plus de SEUIL_BANDES côtés indexés par bandes de n (≈ COTES_PAR_BANDE côtés par bande).
SEUIL_BANDES = 4000
COTES_PAR_BANDE = 64
TAILLE_MESSAGE_ALLEGE = 60000          # octets visés (TAILLE_MAX_LIGNE du protocole valait 65 536)
ROLE_AFFICHAGE = "affichage"           # carte/zone_affichage.json : message « zone » complet
ROLE_CARTE_S57 = "carte_s57"           # carte/rendu_s57/<cellule>.json : carte S-57 du poste instructeur
ROLE_DECOR3D = "decor3d"               # J11c : decor3d/index.json : décor 3D en tuiles
ROLE_CARTE_TUILES = "carte_tuiles"     # J11c : carte/tuiles/index.json : carte des cabines en tuiles
ROLE_OBJETS3D = "objets3d"             # 0.25.0 : objets3d/index.json : constructions posées sur le terrain
ROLES_PUBLIES = (ROLE_AFFICHAGE, ROLE_CARTE_S57, ROLE_DECOR3D, ROLE_CARTE_TUILES, ROLE_OBJETS3D)
# 0.28.0 : fichiers d'une zone livrée par le projet Monde (§ 7.12.1) : monde.json, balisage.json, index des tuiles.
ROLE_MONDE, ROLE_BALISAGE, ROLE_TUILES = ROLE_FICHIER_MONDE, ROLE_FICHIER_BALISAGE, ROLE_FICHIER_TUILES
FICHIER_BANQUE = "banque/catalogue.json"   # 0.29.0 : catalogue des modèles de la banque livrés avec le monde (§ 7.9.4)
DOSSIER_CELLULES = "ecdis/ENC_ROOT"         # 0.28.0 : cellules S-57 livrées avec le monde (carte, bâti du radar)
# ESTIME : masse volumique usuelle de l'eau de mer (~35 g/kg, ~15 °C), comme la zone d'essai ; le monde ne la livre pas
# encore (§ 7.12.5).
MASSE_VOLUMIQUE_MONDE = 1025.0
# ESTIME (choix de conception) : grille de fonds du message « zone » d'une zone du monde : pas doublé jusqu'à ce nombre
# de cotes au plus (au décimètre, environ 30 Ko : la moitié d'une ligne du protocole).
COTES_MESSAGE_MAX = 4000
# J11c : fichiers du paquet qui se demandent sans être publiés (tuiles listées par les index) : chemins sous ces
# dossiers listés dans [[fichiers]] de l'empreinte (taille, SHA-256). 0.25.0 : modèles des constructions.
# 0.29.0 : pièces de la mer d'un monde (carte/mer/, `pytheas.commun.mer`).
PREFIXES_SECONDAIRES = ("decor3d/", "carte/tuiles/", "objets3d/", "tuiles/", "banque/", "remarquables/", "carte/mer/")


@dataclass(frozen=True, eq=False)
class Terre:
    """Polygone de terre dans le plan de calcul : points (k, 2), colonnes (n, e) en m, lecture seule."""

    nom: str
    points: np.ndarray
    genre: str = ""               # J12a : « cote », « ile », « jetee »…
    altitude: float = ALTITUDE_TERRE_DEFAUT   # J12a : m au-dessus du zéro hydrographique (relief de la vue 3D)
    trous: tuple[np.ndarray, ...] = field(default=(), repr=False)   # J11 : bassins enclos, (k, 2) en (n, e)
    _boite: tuple[float, float, float, float] = field(init=False, repr=False)   # n_min, n_max, e_min, e_max
    _cotes: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray] = field(init=False, repr=False)
    # J11c : index des côtés par bandes de n (grands traits de côte : des centaines de milliers de côtés) ; None pour
    # un petit polygone. Le test ne regarde que les côtés de la bande du point : mêmes côtés coupés, même résultat.
    _bandes: tuple | None = field(init=False, repr=False, default=None)

    def __post_init__(self) -> None:
        points = np.array(self.points, dtype=float)
        if points.ndim != 2 or points.shape[1] != 2 or points.shape[0] < 3:
            raise ValueError(f"terre « {self.nom} » : tableau (k ≥ 3, 2) de points (n, e) attendu")
        points.setflags(write=False)
        trous = []
        for trou in self.trous:
            anneau = np.array(trou, dtype=float)
            if anneau.ndim != 2 or anneau.shape[1] != 2 or anneau.shape[0] < 3:
                raise ValueError(f"terre « {self.nom} » : trou (k ≥ 3, 2) de points (n, e) attendu")
            anneau.setflags(write=False)
            trous.append(anneau)
        n1, e1 = points[:, 0], points[:, 1]
        n2, e2 = np.roll(n1, -1), np.roll(e1, -1)
        if trous:                 # côtés de tous les anneaux : règle pair-impair sur le contour et les trous
            n1 = np.concatenate([n1] + [a[:, 0] for a in trous])
            e1 = np.concatenate([e1] + [a[:, 1] for a in trous])
            n2 = np.concatenate([n2] + [np.roll(a[:, 0], -1) for a in trous])
            e2 = np.concatenate([e2] + [np.roll(a[:, 1], -1) for a in trous])
        object.__setattr__(self, "points", points)
        object.__setattr__(self, "trous", tuple(trous))
        object.__setattr__(self, "_boite", (float(points[:, 0].min()), float(points[:, 0].max()),
                                            float(points[:, 1].min()), float(points[:, 1].max())))
        object.__setattr__(self, "_cotes", (n1, e1, n2, e2))
        if len(n1) > SEUIL_BANDES:
            nombre = max(1, len(n1) // COTES_PAR_BANDE)
            n_bas, n_haut = float(points[:, 0].min()), float(points[:, 0].max())
            hauteur = max((n_haut - n_bas) / nombre, 1e-9)
            debut = np.clip(((np.minimum(n1, n2) - n_bas) / hauteur).astype(int), 0, nombre - 1)
            fin = np.clip(((np.maximum(n1, n2) - n_bas) / hauteur).astype(int), 0, nombre - 1)
            bandes = [[] for _ in range(nombre)]
            for k in np.nonzero(fin > debut)[0]:          # côtés sur plusieurs bandes (rares)
                for b in range(int(debut[k]) + 1, int(fin[k]) + 1):
                    bandes[b].append(int(k))
            ordre = np.argsort(debut, kind="stable")
            coupures = np.searchsorted(debut[ordre], np.arange(nombre + 1))
            index = tuple(np.sort(np.concatenate((ordre[coupures[b]:coupures[b + 1]],
                                                  np.array(bandes[b], dtype=int)))).astype(np.int64)
                          for b in range(nombre))
            object.__setattr__(self, "_bandes", (n_bas, hauteur, index))

    def contient(self, n: float, e: float) -> bool:
        """Point (n, e) dans le polygone, règle pair-impair."""
        n_min, n_max, e_min, e_max = self._boite
        if not (n_min <= n <= n_max and e_min <= e <= e_max):
            return False
        n1, e1, n2, e2 = self._cotes
        if self._bandes is not None:
            n_bas, hauteur, index = self._bandes
            k = index[min(max(int((n - n_bas) / hauteur), 0), len(index) - 1)]
            n1, e1, n2, e2 = n1[k], e1[k], n2[k], e2[k]
        coupes = (n1 > n) != (n2 > n)            # côtés qui traversent la droite de cote n (jamais horizontaux)
        if not coupes.any():
            return False
        n1, e1, n2, e2 = n1[coupes], e1[coupes], n2[coupes], e2[coupes]
        e_croisement = e1 + (n - n1) * (e2 - e1) / (n2 - n1)
        return bool(np.count_nonzero(e < e_croisement) % 2)


@dataclass(frozen=True)
class Balise:
    """Marque de balisage AISM (région A) : genre parmi protocole.GENRES_BALISES ; position plan et WGS84."""

    nom: str
    genre: str
    n: float
    e: float
    lat: float
    lon: float
    forme: str = ""               # J11 : forme de la marque selon la source (« charpente », « tourelle »…), ou ""
    couleurs: str = ""            # J11 : couleurs de haut en bas (« noir,jaune »), ou ""


def _message_feu(feu: dict, n: float, e: float, nom: str, balise: str = "", support: str = "") -> dict:
    """Feu du message « zone » (J12a) depuis une table de feu lue par lire_zone : angles en radians, portée en m."""
    return {
        "nom": nom, "n": round(n, DECIMALES_MESSAGE), "e": round(e, DECIMALES_MESSAGE),
        "hauteur": float(feu["hauteur"]), "caractere": feu["caractere"], "couleur": feu["couleur"],
        "phases": [float(x) for x in feu["phases"]], "portee": float(feu["portee_milles"]) * 1852.0,
        "secteurs": [{"debut": math.radians(float(s["debut_deg"])), "fin": math.radians(float(s["fin_deg"])),
                      "couleur": s["couleur"]} for s in feu["secteurs"]],
        "support": support, "balise": balise,
    }


@dataclass(frozen=True, eq=False)
class Ouvrage:
    """Ouvrage du port (J6a : défense, quai, duc-d'Albe), dans le plan de calcul : points (k, 2) en (n, e), non
    arrondis ; largeur (m) ; fiche physique d'une défense (énergie nominale en J, écrasement nominal en m, frottement),
    None quand zone.toml ne la donne pas (défauts ESTIME de `pytheas.serveur.physique.contact`)."""

    nom: str
    genre: str
    points: np.ndarray
    largeur: float
    base: float = 0.0
    hauteur: float = 0.0
    energie: float | None = None
    ecrasement: float | None = None
    frottement: float | None = None


@dataclass(frozen=True, eq=False)
class Zone:
    """Zone de navigation : plan de calcul, emprise, eau, terres, balises et mentions d'attribution."""

    nom: str                      # nom de dossier dans zones (« essai »)
    titre: str
    synthetique: bool
    plan: PlanMonde
    n_min: float                  # emprise : rectangle du plan de calcul couvert par la zone (m)
    n_max: float
    e_min: float
    e_max: float
    profondeur: float | None      # m ; None : eau profonde partout, ou bathymétrie (J5)
    masse_volumique_eau: float    # kg/m³
    terres: tuple[Terre, ...] = field(repr=False)      # hors de repr : des centaines de points
    balises: tuple[Balise, ...] = field(repr=False)
    attributions: tuple[str, ...]
    bathymetrie: Bathymetrie | None = field(default=None, repr=False)   # J5 : cotes au ZH, marée nulle
    # J12a : décor du message « zone » (feux, amers, bâtiments, ouvrages, alignements), positions (n, e) ; None : aucun.
    decor: dict | None = field(default=None, repr=False)
    # J6a : ouvrages physiques (défenses, quais, ducs-d'Albe) pour les contacts (`pytheas.serveur.contacts`).
    ouvrages: tuple[Ouvrage, ...] = field(default=(), repr=False)
    # 0.16.0 : section [magnetisme] de zone.toml (déclinaison magnétique, degrés, > 0 Est ; année de référence ;
    # variation annuelle, °/an), lue par `capteurs.declinaison_zone` ; vide : déclinaison nulle.
    magnetisme: dict = field(default_factory=dict, repr=False)
    # J11 : hauteur de la marée fixe (m au-dessus du zéro hydrographique : hauteur d'eau = cote + marée) ; référence
    # verticale (section [verticale] de zone.toml, documentaire) ; paquet de la zone (dossier, empreinte, fichiers
    # publiés aux postes) ou None ; données d'affichage complètes (message « zone » complet) quand le message est allégé.
    maree: float = 0.0
    verticale: dict = field(default_factory=dict, repr=False)
    paquet: dict | None = field(default=None, repr=False)
    # J12 (0.22.0) : section [maree] de zone.toml (modèle de la marée, ports, atlas) ; marée fixe imposée par le
    # scénario (`avec_maree`) ; masse volumique de l'eau par points ([[eau.masses_volumiques]]).
    maree_modele: dict = field(default_factory=dict, repr=False)
    maree_forcee: bool = False
    masses_volumiques: tuple = field(default=(), repr=False)
    # 0.28.0, zone livrée par le monde : cote (m, ZH, positive vers le bas) au-dessus de laquelle le fond de la grille
    # est la terre (PM du coefficient 95), None pour une zone à polygones de terre ; obstacles de obstacles.json
    # (épaves, roches, obstructions : id, classe, x, y, lat, lon, rayon, cote au niveau moyen, decouvrant, attributs).
    cote_terre: float | None = None
    obstacles_monde: tuple = field(default=(), repr=False)

    def avec_maree(self, hauteur: float) -> Zone:
        """J11 : la même zone avec une autre hauteur de marée fixe (scénario : [environnement] maree_m) ; J12 : marée
        fixe imposée (la marée prédite de la zone n'est pas employée)."""
        return dataclasses.replace(self, maree=float(hauteur), maree_forcee=True)

    @property
    def maree_variable(self) -> bool:
        """J12 : vrai si la marée de l'exercice suit le modèle de la zone (synthétique ou harmonique)."""
        return not self.maree_forcee and self.maree_modele.get("modele", "fixe") != "fixe"

    def __post_init__(self) -> None:
        object.__setattr__(self, "ouvrages", tuple(self.ouvrages))
        object.__setattr__(self, "terres", tuple(self.terres))
        object.__setattr__(self, "balises", tuple(self.balises))
        object.__setattr__(self, "attributions", tuple(self.attributions))

    def dans_emprise(self, n: float, e: float) -> bool:
        """Point (n, e) dans le rectangle de l'emprise, bords compris ; monde en pyramide (0.29.0) : dans une grille
        de fonds (`BathymetrieNiveaux.present`)."""
        if isinstance(self.bathymetrie, BathymetrieNiveaux):
            return self.bathymetrie.present(n, e)
        return self.n_min <= n <= self.n_max and self.e_min <= e <= self.e_max

    def a_terre(self, n: float, e: float) -> bool:
        """Point (n, e) dans l'un des polygones de terre ; zone du monde : fond de la grille au-dessus de la PM du
        coefficient 95."""
        if self.cote_terre is not None and self.bathymetrie.cote(n, e) < self.cote_terre:
            return True
        return any(terre.contient(n, e) for terre in self.terres)

    @property
    def eau_profonde(self) -> bool:
        """Vrai sans profondeur ni bathymétrie : hauteurs d'eau infinies partout (comportement d'avant J5)."""
        return self.bathymetrie is None and self.profondeur is None

    def hauteurs_eau(self, n, e) -> np.ndarray:
        """Hauteur d'eau (m) aux points (n, e) : cote de la bathymétrie (marée nulle, J5 ; au moins 0), sinon la
        profondeur unique de la zone, sinon l'infini (eau profonde)."""
        n = np.asarray(n, dtype=float)
        if self.bathymetrie is not None:
            if self.maree == 0.0:
                return np.maximum(self.bathymetrie.cotes(n, e), 0.0)
            return np.maximum(self.bathymetrie.cotes(n, e) + self.maree, 0.0)
        if self.profondeur is None:
            return np.full(n.shape, math.inf)
        return np.full(n.shape, self.profondeur + self.maree)

    def message_zone(self, complet: bool = False) -> dict:
        """Message « zone » du protocole (avec "type"), positions n, e arrondies au centimètre. J11 : une zone dont le
        paquet publie sa carte complète (rôle « affichage ») reçoit le message allégé, sauf `complet`."""
        if not complet and self.paquet is not None and self.paquet.get("allege"):
            return self._message_allege()
        message = self._message_complet()
        if self.paquet is not None and not complet:
            message["paquet"] = self.message_paquet()
        return message

    def message_paquet(self) -> dict:
        """Champ « paquet » du message (J11) : empreinte, dossier local du paquet (postes du même PC) et fichiers."""
        return {"empreinte": self.paquet.get("empreinte", ""), "chemin": str(self.paquet.get("dossier", "")),
                "fichiers": [dict(f) for f in self.paquet.get("fichiers", [])]}

    def _message_terre(self, terre: Terre, tolerance: float | None = None) -> dict:
        if tolerance is None:
            points = terre.points
        else:
            points = _simplifier_anneau(terre.points, tolerance)
        message = {"nom": terre.nom, "points": np.round(points, DECIMALES_MESSAGE).tolist(),
                   "genre": terre.genre, "altitude": terre.altitude}
        if terre.trous and tolerance is None:
            message["trous"] = [np.round(a, DECIMALES_MESSAGE).tolist() for a in terre.trous]
        return message

    def _message_balise(self, b: Balise) -> dict:
        message = {"nom": b.nom, "genre": b.genre, "n": round(b.n, DECIMALES_MESSAGE),
                   "e": round(b.e, DECIMALES_MESSAGE), "lat": b.lat, "lon": b.lon}
        if b.forme:
            message["forme"] = b.forme
        if b.couleurs:
            message["couleurs"] = b.couleurs
        return message

    def _message_allege(self) -> dict:
        """Message allégé (J11) : terres simplifiées sans trous, décor sans bâtiments ni ouvrages, grille au pas du
        message ; la tolérance de simplification croît jusqu'à ce qu'il tienne dans TAILLE_MESSAGE_ALLEGE octets."""
        decor = None
        if self.decor is not None:
            decor = {**self.decor, "batiments": [], "ouvrages": []}
        message = {}
        for tolerance in TOLERANCES_ALLEGEMENT:
            message = self._entete_message()
            message["terres"] = [m for m in (self._message_terre(t, tolerance) for t in self.terres)
                                 if len(m["points"]) >= 3]
            message["balises"] = [self._message_balise(b) for b in self.balises]
            message["attributions"] = list(self.attributions)
            if decor is not None:
                message["decor"] = decor
            message["paquet"] = self.message_paquet()
            if _taille_ligne(message) <= TAILLE_MESSAGE_ALLEGE:
                return message
        if decor is not None:                      # dernier recours : sans amers
            message["decor"] = {**decor, "amers": []}
            # J11c : grande zone : puis sans les feux à terre (ceux des balises restent), la carte complète et les
            # tuiles les donnent tous.
            if _taille_ligne(message) > TAILLE_MESSAGE_ALLEGE:
                message["decor"] = {**decor, "amers": [], "feux": [f for f in decor.get("feux", [])
                                                                    if f.get("support") == "balise"]}
            # 0.23.0 : balisage du SHOM dans les ports : plus de marques que le message n'en porte ; la carte complète
            # et les tuiles les donnent toutes, aussi le décor 3D (`carte/zone_affichage.json`).
            if _taille_ligne(message) > TAILLE_MESSAGE_ALLEGE:
                message["decor"] = {**decor, "amers": [], "feux": []}
            if _taille_ligne(message) > TAILLE_MESSAGE_ALLEGE:
                message["balises"] = []
        return message

    def _entete_message(self) -> dict:
        message = {
            "type": ZONE,
            "nom": self.nom,
            "titre": self.titre,
            "synthetique": self.synthetique,
            "centre": {"lat": float(self.plan.lat0), "lon": float(self.plan.lon0)},
            "emprise": {"n_min": self.n_min, "n_max": self.n_max, "e_min": self.e_min, "e_max": self.e_max},
            "profondeur": self.profondeur,
            **({} if self.bathymetrie is None else {"bathymetrie": self.bathymetrie.message()}),
            **self._message_plan(),
        }
        if self.maree != 0.0:
            message["maree"] = self.maree
        return message

    def _message_complet(self) -> dict:
        return {
            "type": ZONE,
            "nom": self.nom,
            "titre": self.titre,
            "synthetique": self.synthetique,
            "centre": {"lat": float(self.plan.lat0), "lon": float(self.plan.lon0)},
            "emprise": {"n_min": self.n_min, "n_max": self.n_max, "e_min": self.e_min, "e_max": self.e_max},
            "profondeur": self.profondeur,
            **({} if self.bathymetrie is None else {"bathymetrie": self.bathymetrie.message()}),
            "terres": [self._message_terre(terre) for terre in self.terres],
            "balises": [self._message_balise(b) for b in self.balises],
            "attributions": list(self.attributions),
            **({} if self.decor is None else {"decor": self.decor}),
            **({} if self.maree == 0.0 else {"maree": self.maree}),
            **self._message_plan(),
        }

    def _message_plan(self) -> dict:
        """Champ « plan » du message (0.28.0) : le Lambert Manche, toujours envoyé."""
        return {"plan": {"nom": NOM_LAMBERT_MANCHE, "proj": PROJ_LAMBERT_MANCHE}}


def _taille_ligne(message: dict) -> float:
    """Longueur codée d'un message (octets) ; l'infini s'il dépasse la ligne du protocole (J11c : grandes zones)."""
    try:
        return len(encoder_ligne(message))
    except ErreurProtocole:
        return math.inf


def _simplifier_anneau(points: np.ndarray, tolerance: float) -> np.ndarray:
    """Anneau (k, 2) simplifié par Douglas-Peucker (fermé implicitement : coupé en deux au point le plus lointain du
    premier) ; au moins le triangle du départ et des deux extrêmes."""
    if len(points) <= 4:
        return points
    loin = int(np.argmax(np.hypot(*(points - points[0]).T)))
    if loin == 0:
        return points[:3]
    premier = _douglas_peucker(points[:loin + 1], tolerance)
    second = _douglas_peucker(np.vstack((points[loin:], points[:1])), tolerance)
    return np.vstack((premier[:-1], second[:-1]))


def _douglas_peucker(points: np.ndarray, tolerance: float) -> np.ndarray:
    garder = np.zeros(len(points), dtype=bool)
    garder[0] = garder[-1] = True
    piles = [(0, len(points) - 1)]
    while piles:
        debut, fin = piles.pop()
        if fin - debut < 2:
            continue
        a, b = points[debut], points[fin]
        milieu = points[debut + 1:fin]
        ab = b - a
        longueur = math.hypot(*ab)
        if longueur == 0.0:
            ecarts = np.hypot(*(milieu - a).T)
        else:
            ecarts = np.abs(ab[0] * (milieu[:, 1] - a[1]) - ab[1] * (milieu[:, 0] - a[0])) / longueur
        k = int(np.argmax(ecarts))
        if ecarts[k] > tolerance:
            garder[debut + 1 + k] = True
            piles += [(debut, debut + 1 + k), (debut + 1 + k, fin)]
    return points[garder]


_CACHE_ZONES: dict[str, tuple[tuple, Zone]] = {}


def _signature(chemin: Path) -> tuple:
    """Dates et tailles de zone.toml et des fichiers du paquet : une zone gardée en mémoire est relue s'ils changent."""
    fichiers = [chemin]
    paquet = dossier_paquet(chemin)
    if paquet.is_dir():
        fichiers += [paquet / "empreinte.toml", paquet / "physique" / "elements.json",
                     paquet / "physique" / "bathymetrie.npz", paquet / FICHIER_OUVRAGES_SCENE]
    signature = []
    for fichier in fichiers:
        try:
            etat = fichier.stat()
            signature.append((str(fichier), etat.st_mtime_ns, etat.st_size))
        except OSError:
            signature.append((str(fichier), None, None))
    # 0.24.0 : une rubrique copiée après les autres (carte, décor) compte : ses fichiers publiés sont lus au chargement.
    return (*signature, empreinte_dossier(paquet))


# 0.24.0 : le simulateur est livré vide. Sans aucune zone installée, le serveur démarre sur cette étendue d'eau profonde,
# qui n'est pas une zone de la bibliothèque : ni terre, ni balise, le poste instructeur dit quoi faire.
_ZONE_VIERGE = """
[identite]
nom = "Aucune zone installée"
format = 1
synthetique = true
[centre]
lat = 0.0
lon = 0.0
[emprise]
n_min = -10000.0
n_max = 10000.0
e_min = -10000.0
e_max = 10000.0
[eau]
profondeur = "infinie"
masse_volumique = 1025.0
[attributions]
liste = []
"""
_zone_vierge: Zone | None = None


def zone_vierge() -> Zone:
    """Étendue d'eau d'un serveur sans zone installée (lue une fois d'un fichier temporaire, gardée en mémoire)."""
    global _zone_vierge
    if _zone_vierge is None:
        with tempfile.TemporaryDirectory() as dossier:
            chemin = Path(dossier) / "vierge" / "zone.toml"
            chemin.parent.mkdir()
            chemin.write_text(_ZONE_VIERGE, encoding="utf-8")
            _zone_vierge = _charger(chemin)
    return _zone_vierge


def charger_zone(nom_ou_chemin: str | Path) -> Zone:
    """Zone par son nom dans la bibliothèque ou par le chemin de son zone.toml ; ErreurBibliotheque sinon.

    Le nom de la zone est celui de son dossier. Le message « zone » est codé une fois au chargement : une zone
    trop détaillée pour une ligne du protocole est refusée ici plutôt qu'à la connexion d'un poste. J11 : la zone est
    gardée en mémoire tant que ses fichiers ne changent pas (objet immuable, partagé).
    """
    chemin = Path(nom_ou_chemin)
    if chemin.suffix != ".toml" and chemin.name != FICHIER_MONDE:
        chemin = chemin_zone(str(nom_ou_chemin))
    cle = str(chemin.absolute())
    signature = _signature(chemin)
    deja = _CACHE_ZONES.get(cle)
    if deja is not None and deja[0] == signature:
        return deja[1]
    zone = _charger_monde(chemin) if chemin.name == FICHIER_MONDE else _charger(chemin)
    _CACHE_ZONES[cle] = (signature, zone)
    return zone


def _charger(chemin: Path) -> Zone:
    donnees = lire_zone(chemin)
    plan = PlanMonde(float(donnees["centre"]["lat"]), float(donnees["centre"]["lon"]))
    # [emprise] est comptée depuis le centre : rectangle du plan centré sur sa projection.
    n_centre, e_centre = plan.vers_plan(plan.lat0, plan.lon0)
    emprise = {cle: float(donnees["emprise"][cle]) + (n_centre if cle[0] == "n" else e_centre)
               for cle in ("n_min", "n_max", "e_min", "e_max")}

    terres = []
    for terre in donnees["terres"]:
        latitudes, longitudes = np.array(terre["points"], dtype=float).T
        n, e = plan.vers_plan(latitudes, longitudes)
        trous = []
        for trou in terre.get("trous", []):
            lat_t, lon_t = np.array(trou, dtype=float).T
            nt, et = plan.vers_plan(lat_t, lon_t)
            trous.append(np.column_stack((nt, et)))
        terres.append(Terre(terre["nom"], np.column_stack((n, e)), terre["genre"], float(terre["altitude"]),
                            tuple(trous)))
    balises = []
    feux_balises = []
    for balise in donnees["balises"]:
        lat, lon = float(balise["lat"]), float(balise["lon"])
        n, e = plan.vers_plan(lat, lon)
        balises.append(Balise(balise["nom"], balise["genre"], n, e, lat, lon, balise.get("forme", ""),
                              balise.get("couleurs", "")))
        if "feu" in balise:
            feux_balises.append(_message_feu(balise["feu"], float(n), float(e), balise["nom"], balise=balise["nom"],
                                             support="balise"))
    decor = _decor(donnees, plan, feux_balises)

    eau = donnees["eau"]
    profondeur = (None if eau["profondeur"] in (PROFONDEUR_INFINIE, PROFONDEUR_BATHYMETRIE, PROFONDEUR_GRILLE)
                  else float(eau["profondeur"]))
    bathymetrie = None
    if eau["profondeur"] == PROFONDEUR_BATHYMETRIE:
        bathymetrie = _bathymetrie(donnees["bathymetrie"], plan, terres, emprise)
    elif eau["profondeur"] == PROFONDEUR_GRILLE:
        bathymetrie = _bathymetrie_grille(chemin, donnees["paquet"], emprise)
    zone = Zone(
        nom=chemin.absolute().parent.name,     # absolu : « zone.toml » relatif a pour dossier « . », sans nom
        titre=donnees["identite"]["nom"],
        synthetique=donnees["identite"]["synthetique"],
        plan=plan, **emprise,
        profondeur=profondeur,
        masse_volumique_eau=float(eau["masse_volumique"]),
        terres=tuple(terres),
        balises=tuple(balises),
        attributions=tuple(donnees["attributions"]["liste"]),
        bathymetrie=bathymetrie,
        decor=decor,
        ouvrages=tuple(_ouvrage(o, plan) for o in donnees["ouvrages"]),
        magnetisme=dict(donnees.get("magnetisme", {})),
        maree=float(donnees["maree"]["hauteur_m"]),
        verticale=dict(donnees.get("verticale", {})),
        maree_modele=dict(donnees["maree"]),
        masses_volumiques=tuple(dict(p) for p in eau.get("masses_volumiques", [])),
        paquet=_paquet(chemin, "paquet" in donnees),
    )
    return _message_controle(zone, chemin)


def _message_controle(zone: Zone, chemin: Path) -> Zone:
    """La zone, si son message « zone » tient dans une ligne du protocole ; ErreurBibliotheque sinon."""
    try:
        encoder_ligne(zone.message_zone())
    except ErreurProtocole as erreur:
        raise ErreurBibliotheque(f"{chemin} : zone trop détaillée pour le message « zone » du protocole ({erreur})"
                                 ) from erreur
    return zone


# --- Zone livrée par le projet Monde (contrat du § 7.12.1) --------------------------------------------------------
# Classe et attributs S-57 → genre de balise (OHI S-57 éd. 3.1, annexe A, catalogue des objets) : CATLAM 1 bâbord,
# 2 tribord, 3 chenal préféré à tribord (marque de bâbord modifiée en région A), 4 chenal préféré à bâbord (marque de
# tribord modifiée) ; CATCAM 1 à 4 : Nord, Est, Sud, Ouest ; BOY/BCN ISD, SAW, SPP : danger isolé, eaux saines, spéciale.
_GENRES_LATERALES = {1: "laterale_babord", 2: "laterale_tribord", 3: "laterale_babord", 4: "laterale_tribord"}
_GENRES_CARDINALES = {1: "cardinale_nord", 2: "cardinale_est", 3: "cardinale_sud", 4: "cardinale_ouest"}
_GENRES_CLASSES = {"ISD": "danger_isole", "SAW": "eaux_saines", "SPP": "speciale"}


def _genre_balise(objet: dict) -> str | None:
    """Genre (protocole.GENRES_BALISES) d'un objet de balisage.json ; None : ni bouée, ni balise, ni bateau-feu (feu,
    voyant : les postes les lisent dans balisage.json), ou catégorie sans genre."""
    classe, attributs = str(objet["classe"]), objet["attributs"]
    if classe in ("LITFLT", "LITVES"):
        return "bateau_feu"
    if classe[:3] not in ("BOY", "BCN"):
        return None
    if classe[3:] == "LAT":
        return _GENRES_LATERALES.get(attributs.get("CATLAM"))
    if classe[3:] == "CAR":
        return _GENRES_CARDINALES.get(attributs.get("CATCAM"))
    return _GENRES_CLASSES.get(classe[3:])


def _manifeste_monde(dossier: Path) -> dict:
    """{chemin: {taille, sha256}} du manifeste du monde, lu une fois par chargement, vide s'il n'en livre pas ou s'il
    est illisible ; chaque fichier qu'il liste doit être là, à sa taille (ErreurBibliotheque sinon : monde copié en
    partie ou en cours de copie)."""
    try:
        fichiers = dict(json.loads((dossier / "manifeste.json").read_text(encoding="utf-8"))["fichiers"])
    except (OSError, ValueError, KeyError, TypeError):
        return {}
    for chemin, connu in fichiers.items():
        try:
            taille = (dossier / chemin).stat().st_size
        except OSError:
            taille = None
        if taille != connu.get("taille"):
            raise ErreurBibliotheque(f"{dossier / chemin} : {'absent' if taille is None else f'{taille} octets'} au "
                                     f"lieu des {connu.get('taille')} du manifeste : la zone est à relivrer (projet Monde)")
    return fichiers


def _fichier_monde(dossier: Path, chemin: str, role: str = "", manifeste: dict | None = None) -> dict:
    """Chemin, taille et SHA-256 d'un fichier de la zone (avec son rôle s'il est publié aux postes) : ceux du
    manifeste du monde (`manifeste.json`, § 7.12.5, contrôlé par `_manifeste_monde`) quand il le porte, sinon calculés
    sur le fichier lu en entier (monde livré sans manifeste, et le manifeste lui-même)."""
    connu = (manifeste or {}).get(chemin)
    if connu is not None:
        return {"chemin": chemin, **({"role": role} if role else {}), "taille": int(connu["taille"]),
                "sha256": str(connu["sha256"])}
    try:
        octets = (dossier / chemin).read_bytes()
    except OSError as panne:
        raise ErreurBibliotheque(f"{dossier / chemin} : illisible ({panne}) : la zone est à relivrer (projet Monde)"
                                 ) from panne
    return {"chemin": chemin, **({"role": role} if role else {}), "taille": len(octets),
            "sha256": hashlib.sha256(octets).hexdigest()}


def _bathymetrie_monde(fichier: Path, zh: float, emprise: dict, pm95: float) -> BathymetrieGrille:
    """Grille de fonds d'une zone du monde : en-tête JSON `fichier` et son binaire, float32 petit-boutiste ; terre
    au-dessus de la PM du coefficient 95 (`cote_terre`)."""
    entete = lire_json_monde(fichier, {"fichier": (), "type": (), "boutisme": (), "colonnes": (), "lignes": (),
                                       "pas_m": (), "origine": ("x", "y"), "calage": (), "ordre_lignes": (),
                                       "reference": ()})
    for cle, attendu in (("type", "float32"), ("boutisme", "petit"), ("calage", "centre_de_maille"),
                         ("ordre_lignes", "sud_vers_nord"), ("reference", "niveau moyen")):
        if entete[cle] != attendu:
            raise ErreurBibliotheque(f"{fichier} : « {cle} » = {entete[cle]!r} : seul {attendu!r} est lu")
    try:
        lignes, colonnes, pas = int(entete["lignes"]), int(entete["colonnes"]), float(entete["pas_m"])
        altitudes = np.fromfile(fichier.with_name(str(entete["fichier"])), dtype="<f4")
        if altitudes.size != lignes * colonnes:
            raise ValueError(f"{altitudes.size} valeurs pour {lignes} lignes de {colonnes} colonnes")
        return BathymetrieGrille.depuis_monde(altitudes.reshape(lignes, colonnes), float(entete["origine"]["x"]),
                                              float(entete["origine"]["y"]), pas, zh, **emprise,
                                              pas_grille_message=_pas_message(pas, emprise), isobathes=(),
                                              cote_terre=zh - pm95)
    except (OSError, ValueError, TypeError) as panne:
        raise ErreurBibliotheque(f"{fichier} : grille de fonds illisible ({panne})") from panne


def _pas_message(pas: float, emprise: dict) -> float:
    """Pas de la grille du message « zone » : `pas` doublé jusqu'à COTES_MESSAGE_MAX cotes au plus sur l'emprise."""
    while ((math.ceil((emprise["n_max"] - emprise["n_min"]) / pas) + 1)
           * (math.ceil((emprise["e_max"] - emprise["e_min"]) / pas) + 1)) > COTES_MESSAGE_MAX:
        pas *= 2.0
    return pas


def _bathymetrie_pyramide(dossier: Path, entetes: list[str], zh: float, emprise: dict,
                          pm95: float) -> BathymetrieNiveaux:
    """0.29.0 : fonds d'un monde en pyramide (§ 7.12.1) : grilles des tuiles listées par l'index (`entetes`, chemins
    `tuiles/<z>/<x>/<y>/altitude.json` ou `fonds_25.json` relatifs à `dossier`), la plus fine présente répond ; terre
    au-dessus de la PM du coefficient 95 ; hors de toute grille (bord du monde, § 7.12.5) : eau profonde, jamais
    « à terre »."""
    try:
        fonds = BathymetrieNiveaux.depuis_tuiles([dossier / c for c in entetes], zh, 0.0, **emprise,
                                                 pas_grille_message=0.0, isobathes=(), cote_terre=zh - pm95)
        # ESTIME (méthode) : l'eau profonde hors du monde prend la cote la plus profonde du niveau le plus grossier
        # (9) lue dans ses grilles au chargement, faute de valeur fixée (docs/30_monde.md § 7.12.5, À faire 0.29.0).
        return dataclasses.replace(fonds, cote_hors_monde=float(np.nanmax(fonds.niveaux[-1].grille.blocs)),
                                   pas_grille_message=_pas_message(fonds.pas, emprise))
    except (OSError, ValueError, TypeError, KeyError) as panne:
        raise ErreurBibliotheque(f"{dossier} : grilles de fonds illisibles ({panne}) : la zone est à relivrer "
                                 "(projet Monde)") from panne


def _charger_monde(chemin: Path) -> Zone:
    """Zone livrée par le projet Monde, depuis son monde.json (formats : § 7.12.1 ; x, y en m Lambert Manche, cotes en
    m au-dessus du niveau moyen)."""
    dossier = chemin.absolute().parent
    monde = lire_json_monde(chemin, {"zone": (), "nom": (), "projection": ("nom", "proj"),
                                     "emprise": ("x_min", "x_max", "y_min", "y_max"), "niveaux": ("zh", "pm95"),
                                     "tuiles": ("index",)})
    try:
        emprise = {"n_min": float(monde["emprise"]["y_min"]), "n_max": float(monde["emprise"]["y_max"]),
                   "e_min": float(monde["emprise"]["x_min"]), "e_max": float(monde["emprise"]["x_max"])}
        zh, pm95 = float(monde["niveaux"]["zh"]), float(monde["niveaux"]["pm95"])
    except (TypeError, ValueError) as panne:
        raise ErreurBibliotheque(f"{chemin} : « emprise » et « niveaux » : nombres attendus ({panne})") from panne
    lat0, lon0 = monde_vers_geo(0.5 * (emprise["e_min"] + emprise["e_max"]),
                                0.5 * (emprise["n_min"] + emprise["n_max"]))
    index = str(monde["tuiles"]["index"])
    racine = index.rpartition("/")[0]
    # 0.29.0 : l'index au format 2 aiguille vers le monde en pyramide (tuiles z/x/y, fonds dans les tuiles, § 7.12.1) ;
    # au format 1 (ancien découpage, zones retirées le 07/12/2026), le chemin d'avant, inchangé.
    tuiles = lire_json_monde(dossier / index, {}, formats=(1, 2))
    pyramide = tuiles["format"] == 2
    cle = "tuiles" if pyramide else "niveaux"
    if cle not in tuiles:
        raise ErreurBibliotheque(f"{dossier / index} : clé « {cle} » absente : la zone est à relivrer (projet Monde)")
    try:
        if pyramide:
            chemins_tuiles = [f"{racine}/{t['z']}/{t['x']}/{t['y']}/{fichier}" for t in tuiles["tuiles"]
                              for fichier in t["fichiers"]]
        else:
            chemins_tuiles = [f"{racine}/{tuile['dossier']}/{fichier}" for niveau in sorted(tuiles["niveaux"])
                              for tuile in tuiles["niveaux"][niveau] for fichier in tuile["fichiers"]]
    except (KeyError, TypeError) as panne:
        raise ErreurBibliotheque(f"{dossier / index} : tuile sans « {'z, x, y' if pyramide else 'dossier'} » ou "
                                 f"« fichiers » ({panne})") from panne
    manifeste = _manifeste_monde(dossier)
    if pyramide:
        # 0.29.0 : grilles de l'index seulement (altitude.* et fonds_25.* des tuiles de 9), toutes dans l'empreinte.
        grilles = [c for c in chemins_tuiles if c.rpartition("/")[2] in ("altitude.json", "altitude.bin",
                                                                         "fonds_25.json", "fonds_25.bin")]
        bathymetrie = _bathymetrie_pyramide(dossier, [c for c in grilles if c.endswith(".json")], zh, emprise, pm95)
    else:
        # shortcut: une seule grille de fonds par zone à l'ancien découpage ; le monde en pyramide lit celles des tuiles.
        # Noms triés : jamais l'ordre d'un listage.
        entetes = sorted(fichier.name for fichier in (dossier / "bathy").glob("*.json"))
        if len(entetes) != 1:
            raise ErreurBibliotheque(f"{dossier / 'bathy'} : une grille de fonds et une seule attendue (lu : {entetes})")
        bathymetrie = _bathymetrie_monde(dossier / "bathy" / entetes[0], zh, emprise, pm95)
        grilles = [f"bathy/{entetes[0]}", f"bathy/{Path(entetes[0]).with_suffix('.bin').name}"]
    position = ("classe", "x", "y", "lat", "lon")
    balisage = lire_json_monde(dossier / "balisage.json", {"objets": ()}, (*position, "attributs"))["objets"]
    obstacles = lire_json_monde(dossier / "obstacles.json", {"objets": ()}, position)["objets"]
    # Nom d'une balise : son identifiant du monde, unique, clé de balisage.json où les postes lisent le reste (OBJNAM,
    # forme, couleurs, feu).
    balises = tuple(Balise(identifiant, genre, float(objet["y"]), float(objet["x"]), float(objet["lat"]),
                           float(objet["lon"]))
                    for identifiant, objet in sorted(balisage.items()) if (genre := _genre_balise(objet)) is not None)
    # 0.29.0 : modèles de la banque employés par balisage.json, chemins relatifs au dossier du catalogue.
    banque = lire_json_monde(dossier / FICHIER_BANQUE, {"modeles": ()})["modeles"]
    try:
        chemins_banque = [f"banque/{banque[modele]['chemin']}" for modele in sorted(banque)]
    except (KeyError, TypeError) as panne:
        raise ErreurBibliotheque(f"{dossier / FICHIER_BANQUE} : modèle sans « chemin » ({panne})") from panne
    # Tailles et SHA-256 : ceux du manifeste du monde quand il en livre un (§ 7.12.5), sinon calculés ici, chaque
    # fichier lu en entier à chaque chargement.
    publies = [_fichier_monde(dossier, FICHIER_MONDE, ROLE_MONDE, manifeste),
               _fichier_monde(dossier, "balisage.json", ROLE_BALISAGE, manifeste),
               _fichier_monde(dossier, index, ROLE_TUILES, manifeste),
               _fichier_monde(dossier, FICHIER_BANQUE, ROLE_FICHIER_BANQUE, manifeste)]
    # 0.29.0 : modèles des remarquables, posés par les placements de mobilier.json des tuiles (§ 7.12.1) ; tous ceux
    # que le monde livre, le dossier pouvant manquer.
    chemins_remarquables = sorted(f"remarquables/{f.name}" for f in (dossier / "remarquables").glob("*.glb"))
    secondaires = {c: _fichier_monde(dossier, c, manifeste=manifeste)
                   for c in (*chemins_tuiles, *chemins_banque, *chemins_remarquables)
                   if c.startswith(PREFIXES_SECONDAIRES) and ".." not in c.split("/")}
    # 0.29.0 : marée et plans d'eau du monde, lus par le serveur (environnement.maree_monde), dans l'empreinte (rejeu).
    maree = sorted(f"maree/{f.name}" for f in (dossier / "maree").glob("*") if f.is_file())
    employes = [_fichier_monde(dossier, c, manifeste=manifeste) for c in (
        "obstacles.json", *grilles, *maree, *(["plans_eau.json"] if (dossier / "plans_eau.json").is_file() else []))]
    plan = PlanMonde(lat0, lon0)
    decor = None
    ouvrages = ()
    if (dossier / DOSSIER_CELLULES).is_dir():   # 0.28.0 : carte S-57 et bâti du radar depuis les cellules livrées
        from pytheas.outils.rendu_s57 import rendre_monde   # lecture S-57, sans écran (§ 7.16)
        publies += rendre_monde(dossier, plan, dossier.name, emprise)
        decor = _decor_monde(dossier, plan, pm95 - zh)
        ouvrages = _quais_monde(dossier, plan)
    if pyramide:     # 0.29.0 : mer du monde (abri et teinte des postes), dans l'empreinte comme les rendus S-57
        index_mer, pieces_mer = mer_monde(dossier, bathymetrie, str(monde.get("version", "")))
        publies.append({**index_mer, "role": ROLE_FICHIER_MER})
        secondaires.update(pieces_mer)
    empreinte = hashlib.sha256(json.dumps([[f["chemin"], f["sha256"]] for f in
                                           (*publies, *employes, *secondaires.values())]).encode()).hexdigest()
    # 0.29.0 : plans_eau.json aussi publié aux postes (géométrie des portes de la vue 3D), après l'empreinte : il y est
    # déjà compté parmi les employés, elle reste celle des sessions journalisées.
    publies += [{**f, "role": ROLE_FICHIER_PLANS_EAU} for f in employes if f["chemin"] == "plans_eau.json"]
    zone = Zone(
        nom=dossier.name, titre=str(monde["nom"]),
        synthetique=False,                     # le contrat ne le dit pas : une zone du monde est tenue pour réelle
        plan=plan, **emprise, profondeur=None, masse_volumique_eau=MASSE_VOLUMIQUE_MONDE,
        terres=(), balises=balises, attributions=(), bathymetrie=bathymetrie, verticale=dict(monde["niveaux"]),
        decor=decor, ouvrages=ouvrages,
        # allégé : le bâti des cellules reste au serveur (radar), le message « zone » n'en porte pas
        paquet={"dossier": dossier, "empreinte": empreinte, "fichiers": publies, "allege": True,
                "secondaires": secondaires},
        cote_terre=zh - pm95, obstacles_monde=tuple({"id": identifiant, **objet}
                                                    for identifiant, objet in sorted(obstacles.items())))
    return _message_controle(zone, chemin)


def _decor_monde(dossier: Path, plan: PlanMonde, pm95_zh: float) -> dict | None:
    """Décor d'une zone du monde lu dans ses cellules les plus fines (plus petite CSCL : pas de doublon avec
    l'approche), pour le radar : bâtiments (BUISGL, SILTNK surfaciques, anneaux extérieurs) et amers (LNDMRK, BUISGL et
    SILTNK ponctuels). HEIGHT des cellules de Monde : cote du sommet au-dessus de la PM du coefficient 95, pas une
    hauteur au-dessus du sol (Monde, outils/monde_s57/exporteur.py, VDAT ; bati.py : HEIGHT = faîtage − pm95) ; d'où
    base 0 (ZH) et hauteur = HEIGHT + `pm95_zh` (cote de la PM95 au-dessus du ZH), sommet au-dessus du ZH. Le radar
    garde le plus haut du sol de la grille et de ce sommet (sommet parfois sous le sol : défaut connu chez Monde).
    Objet sans HEIGHT : ignoré, rien d'estimé. None sans aucun objet."""
    from pytheas.outils.lecteur_s57 import chercher_cellules, lire

    cellules = [lire(c) for c in chercher_cellules(dossier / DOSSIER_CELLULES)]
    fines = [c for c in cellules if c.echelle == min((c.echelle for c in cellules), default=0)]
    amers, batiments = [], []
    for objet in (o for c in fines for o in c.objets if o.classe in ("BUISGL", "SILTNK", "LNDMRK")):
        hauteur = objet.nombre("HEIGHT")
        if hauteur is None or hauteur + pm95_zh <= 0.0:
            continue
        hauteur += pm95_zh
        if objet.primitive == 1 and objet.points:
            n, e = plan.vers_plan(*objet.points[0][:2])
            amers.append({"nom": objet.attribut("OBJNAM"), "genre": objet.classe, "n": round(float(n), DECIMALES_MESSAGE),
                          "e": round(float(e), DECIMALES_MESSAGE), "base": 0.0, "hauteur": hauteur})
        elif objet.primitive == 3 and objet.classe != "LNDMRK":
            batiments += [{"nom": objet.attribut("OBJNAM"), "genre": objet.classe, "base": 0.0, "hauteur": hauteur,
                           "points": _points_plan(plan, [p[:2] for p in anneau])}
                          for anneau, usage in zip(objet.anneaux, objet.usages) if usage != 2 and len(anneau) >= 3]
    if not (amers or batiments):
        return None
    return {"feux": [], "amers": amers, "batiments": batiments, "ouvrages": [], "alignements": []}


# S-57 éd. 3.1, CATSLC de SLCONS : 6 quai, 15 quai à face pleine, 16 quai à face ajourée (les autres catégories, môles,
# appontements, brise-lames, enrochements, ne sont pas des ouvrages de contact : décision d'ETDEL à venir).
_CATSLC_QUAIS = (6.0, 15.0, 16.0)


def _quais_monde(dossier: Path, plan: PlanMonde) -> tuple[Ouvrage, ...]:
    """Faces de quai d'une zone du monde : traits SLCONS de quai (`_CATSLC_QUAIS`, lignes) de toutes ses cellules, en
    ouvrages « quai » nus (§ 5.10 : ni défense, ni hauteur, ni largeur livrées). Sans doublon : un objet (même LNAM) porté
    par plusieurs cellules est pris dans celle à la plus grande échelle ; un quai de la seule cellule d'approche est gardé.
    Côté terre choisi au chargement des obstacles (`physique.contact.obstacles_zone`)."""
    from pytheas.outils.lecteur_s57 import chercher_cellules, lire

    cellules = sorted((lire(c) for c in chercher_cellules(dossier / DOSSIER_CELLULES)), key=lambda c: (c.echelle, c.nom))
    vus, ouvrages = set(), []
    for cellule in cellules:
        for objet in cellule.objets:
            if (objet.classe != "SLCONS" or objet.primitive != 2 or objet.nombre("CATSLC") not in _CATSLC_QUAIS
                    or objet.identifiant in vus):
                continue
            vus.add(objet.identifiant)
            nom = objet.attribut("OBJNAM") or f"quai {objet.identifiant[1]}"
            for ligne in objet.lignes:
                if len(ligne) >= 2:
                    latitudes, longitudes = np.array(ligne, dtype=float)[:, :2].T
                    n, e = plan.vers_plan(latitudes, longitudes)
                    ouvrages.append(Ouvrage(nom, "quai", np.column_stack((n, e)), 0.0))
    return tuple(ouvrages)


def _paquet(chemin: Path, declare: bool) -> dict | None:
    """J11 : paquet de la zone (empreinte.toml) : dossier, empreinte et fichiers publiés aux
    postes (rôles « affichage » et « carte_s57 », avec taille et SHA-256) ; None sans empreinte pour une zone qui ne
    déclare pas de [paquet] (zone d'essai). Une zone qui déclare un [paquet] (zone réelle) a toujours le message
    « zone » allégé (« allege »), même sans carte complète publiée."""
    dossier = dossier_paquet(chemin)
    fichier = dossier / "empreinte.toml"
    if not fichier.is_file():
        return {"dossier": dossier, "empreinte": "", "fichiers": [], "allege": True} if declare else None
    try:
        empreinte = tomllib.loads(fichier.read_text(encoding="utf-8"))
    except (OSError, ValueError) as panne:
        raise ErreurBibliotheque(f"{fichier} : illisible ({panne})") from panne
    fichiers = []
    for publie in empreinte.get("publies", []):
        if not isinstance(publie, dict) or publie.get("role") not in ROLES_PUBLIES:
            continue
        if not (dossier / str(publie.get("chemin", ""))).is_file():
            continue
        fichiers.append({cle: publie[cle] for cle in ("chemin", "role", "taille", "sha256", "titre", "echelle")
                         if cle in publie})
    # J11c : fichiers secondaires (tuiles du décor 3D et de la carte), demandables par le message « fichier ».
    secondaires = {}
    for f in empreinte.get("fichiers", []):
        chemin = str(f.get("chemin", "")) if isinstance(f, dict) else ""
        if chemin.startswith(PREFIXES_SECONDAIRES) and ".." not in chemin.split("/"):
            secondaires[chemin] = {"chemin": chemin, "taille": int(f.get("taille", 0)), "sha256": str(f.get("sha256", ""))}
    return {"dossier": dossier, "empreinte": str(empreinte.get("empreinte", "")), "fichiers": fichiers,
            "allege": declare, "secondaires": secondaires}


def _bathymetrie_grille(chemin: Path, paquet: dict, emprise: dict) -> BathymetrieGrille:
    """J11 : grille de cotes du paquet (fichier .npz : cotes (lignes, colonnes), n0, e0, pas).

    shortcut: n0, e0 et pas sont lus dans le plan de calcul (Lambert Manche) ; aucune zone de ce format n'existe
    plus (les zones réelles viennent du monde, `_charger_monde`) ; à porter si une telle grille revient.
    """
    fichier = dossier_paquet(chemin) / paquet["bathymetrie"]
    try:
        with np.load(fichier) as tableaux:
            cotes = np.array(tableaux["cotes"])       # float32 du paquet, gardé tel quel (J11c, mémoire)
            n0, e0, pas = float(tableaux["n0"]), float(tableaux["e0"]), float(tableaux["pas"])
            # J11c : secteurs de zéro hydrographique (cotes au ZH local, écarts au ZH de référence de la zone).
            secteurs = np.array(tableaux["secteurs"]) if "secteurs" in tableaux.files else None
            ecarts = tuple(float(x) for x in tableaux["ecarts_zh"]) if "ecarts_zh" in tableaux.files else ()
    except FileNotFoundError:
        raise ErreurBibliotheque(f"grille de cotes absente ({fichier}) : le paquet de la zone est à relivrer "
                                 f"(projet Monde)") from None
    except (OSError, KeyError, ValueError, EOFError, zipfile.BadZipFile) as panne:   # 0.24.0 : fichier tronqué
        raise ErreurBibliotheque(f"{fichier} : grille de cotes illisible ({panne})") from panne
    return BathymetrieGrille(cotes, n0, e0, pas, float(emprise["n_min"]), float(emprise["n_max"]),
                             float(emprise["e_min"]), float(emprise["e_max"]), float(paquet["pas_grille_message"]),
                             tuple(paquet["isobathes"]), secteurs=secteurs, ecarts_zh=ecarts)


def _ouvrage(ouvrage: dict, plan: PlanMonde) -> Ouvrage:
    """Ouvrage physique (J6a) d'une table [[ouvrages]] lue par lire_zone : points projetés sans arrondi."""
    latitudes, longitudes = np.array(ouvrage["points"], dtype=float).T
    n, e = plan.vers_plan(latitudes, longitudes)
    energie = ouvrage.get("energie_kJ")
    return Ouvrage(ouvrage["nom"], ouvrage["genre"], np.column_stack((np.atleast_1d(n), np.atleast_1d(e))),
                   float(ouvrage["largeur"]), float(ouvrage["base"]), float(ouvrage["hauteur"]),
                   None if energie is None else float(energie) * 1000.0,
                   None if ouvrage.get("ecrasement_m") is None else float(ouvrage["ecrasement_m"]),
                   None if ouvrage.get("frottement") is None else float(ouvrage["frottement"]))


def _points_plan(plan: PlanMonde, points: list) -> list[list[float]]:
    latitudes, longitudes = np.array(points, dtype=float).T
    n, e = plan.vers_plan(latitudes, longitudes)
    return np.round(np.column_stack((n, e)), DECIMALES_MESSAGE).tolist()


def _decor(donnees: dict, plan: PlanMonde, feux_balises: list[dict]) -> dict | None:
    """Partie « decor » du message zone (J12a) ; None si la zone n'a ni feu, ni amer, ni bâtiment, ni ouvrage."""
    feux = list(feux_balises)
    positions: dict[str, tuple[float, float]] = {}
    for feu in donnees["feux"]:
        n, e = plan.vers_plan(float(feu["lat"]), float(feu["lon"]))
        positions[feu["nom"]] = (float(n), float(e))
        feux.append(_message_feu(feu, float(n), float(e), feu["nom"], support=feu["support"]))
    amers = []
    for amer in donnees["amers"]:
        n, e = plan.vers_plan(float(amer["lat"]), float(amer["lon"]))
        amers.append({"nom": amer["nom"], "genre": amer["genre"], "n": round(float(n), DECIMALES_MESSAGE),
                      "e": round(float(e), DECIMALES_MESSAGE), "base": float(amer["base"]),
                      "hauteur": float(amer["hauteur"])})
    batiments = [{"nom": b["nom"], "genre": b["genre"], "base": float(b["base"]), "hauteur": float(b["hauteur"]),
                  "points": _points_plan(plan, b["points"])} for b in donnees["batiments"]]
    ouvrages = [{"nom": o["nom"], "genre": o["genre"], "base": float(o["base"]), "hauteur": float(o["hauteur"]),
                 "largeur": float(o["largeur"]), "points": _points_plan(plan, o["points"])}
                for o in donnees["ouvrages"]]
    alignements = []
    for alignement in donnees["alignements"]:
        (n1, e1), (n2, e2) = positions[alignement["avant"]], positions[alignement["arriere"]]
        lat, lon = plan.vers_wgs84(n1, e1)
        gamma = math.radians(float(plan.convergence(lat, lon)))
        # Relèvement vrai de l'arrière depuis l'avant (= route dans l'alignement en allant vers les feux) :
        # relèvement grille + γ (ψ = ψ_g + γ, § 4.7).
        direction = angle_0_2pi(math.atan2(e2 - e1, n2 - n1) + gamma)
        alignements.append({"nom": alignement["nom"], "avant": alignement["avant"], "arriere": alignement["arriere"],
                            "direction": direction})
    if not (feux or amers or batiments or ouvrages):
        return None
    return {"feux": feux, "amers": amers, "batiments": batiments, "ouvrages": ouvrages, "alignements": alignements}


def _bathymetrie(section: dict, plan: PlanMonde, terres: list[Terre], emprise: dict) -> Bathymetrie:
    """Bathymétrie de la section [bathymetrie] lue par lire_zone : positions WGS84 projetées dans le plan."""
    plateaux = []
    for plateau in section["plateaux"]:
        lat, lon = float(plateau["lat"]), float(plateau["lon"])
        n, e = plan.vers_plan(lat, lon)
        orientation = float(plan.cap_grille(float(plateau["orientation_deg"]), lat, lon))   # cap vrai → grille
        plateaux.append(Plateau(plateau["nom"], float(n), float(e), float(plateau["demi_axe"]),
                                float(plateau["demi_largeur"]), math.radians(orientation),
                                float(plateau["cote"]), float(plateau["talus"])))
    chenaux = []
    for chenal in section["chenaux"]:
        n1, e1 = plan.vers_plan(*(float(x) for x in chenal["debut"]))
        n2, e2 = plan.vers_plan(*(float(x) for x in chenal["fin"]))
        chenaux.append(Chenal(chenal["nom"], float(n1), float(e1), float(n2), float(e2), float(chenal["largeur"]),
                              float(chenal["cote"]), float(chenal["pente_talus"])))
    return Bathymetrie(
        fond=float(section["fond"]), pente_cotiere=float(section["pente_cotiere"]), plateaux=tuple(plateaux),
        chenaux=tuple(chenaux), terres=tuple(terre.points for terre in terres),
        n_min=float(emprise["n_min"]), n_max=float(emprise["n_max"]),
        e_min=float(emprise["e_min"]), e_max=float(emprise["e_max"]),
        pas_grille_message=float(section["pas_grille_message"]), isobathes=tuple(section["isobathes"]))

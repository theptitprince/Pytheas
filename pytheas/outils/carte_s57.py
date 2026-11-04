# ETDEL © 2026 — carte vectorielle S-57 (ENC .000) d'une zone, tirée de son zone.toml, pour l'ECDIS provisoire OpenCPN
"""Cellule ENC au format OHI S-57 éd. 3.1 écrite depuis la description d'une zone (zone.toml), la même que lisent la
carte 2D et le décor 3D de Phileas (`pytheas.commun.zone`, `pytheas.commun.bathymetrie`).

    python -m pytheas.outils.carte_s57 --zone essai [--sortie DOSSIER] [--date AAAAMMJJ]

écrit `<sortie>/ENC_ROOT/<cellule>.000` ; par défaut <sortie> = bibliotheque/zones/<zone>/paquet/ecdis (paquet de la
zone, hors git, § 7.1). GDAL (pilote S57 en écriture) n'est pas installé et rien n'est téléchargé : l'encodage
ISO/IEC 8211 est celui de `pytheas.outils.iso8211`, la structure S-57 est écrite ici, en Python pur (numpy pour la
bathymétrie et les tests de points).

Structure (S-57 partie 3 ; spécification de produit ENC, appendice B.1) :
- enregistrement DSID/DSSI (identification, structure « chain-node », DSTR = 2) puis DSPM (WGS 84, COMF 10⁷, SOMF 10,
  sondes et hauteurs en mètres au zéro hydrographique) ;
- vecteurs : nœuds isolés (RCNM 110, SG2D ou SG3D pour les sondes), nœuds connectés (120), arêtes (130 : VRPT vers
  leurs nœuds de début et de fin, SG2D des points intermédiaires) ;
- objets (FRID, FOID, ATTF, FFPT, FSPT). Les objets « peau de la Terre » (groupe 1 : LNDARE, DEPARE, DRGARE) forment
  une partition de la couverture (M_COVR) : chaque arête de leur topologie sépare deux surfaces ; leur contour
  extérieur est décrit dans le sens des aiguilles d'une montre et les trous dans l'autre (surface à droite).

Partition de la couverture (« planarisation ») : les segments de l'emprise, des terres, des plafonds des chenaux
dragués et des isobathes sont coupés à leurs intersections, leurs extrémités voisines de moins de TOLERANCE
confondues, puis les faces du graphe planaire sont parcourues et étiquetées : terre (point intérieur dans une terre de
la zone), chenal dragué (dans un plafond), sinon tranche de profondeur, déduite de l'orientation des isobathes qui la
bordent (côté profond à droite), à défaut de la cote au point intérieur. Les arêtes entre deux faces de même étiquette
sont retirées. Isobathes : carré marchant sur la grille du fond naturel de la zone (sans les chenaux : un chenal ne
fait qu'approfondir, la carte reste du côté de la sécurité), pas `bathymetrie.PAS_GRILLE`, simplifiées par
Douglas-Peucker à SIMPLIFICATION près. Les positions des terres, des balises, des feux et des ouvrages sont celles de
zone.toml à 10⁻⁷ degré près (COMF).

Objets écrits : M_COVR, M_NPUB, M_NSYS, M_QUAL ; LNDARE, DEPARE, DRGARE (groupe 1) ; COALNE, DEPCNT, SOUNDG ;
balisage (BOYLAT, BOYCAR, BOYSAW, BOYSPP, BCNISD) avec TOPMAR et LIGHTS ; feux à terre (LIGHTS, support LNDMRK,
voyant DAYMAR des feux d'alignement) ; NAVLNE et RECTRC ; amers (LNDMRK, CRANES) ; bâtiments (BUISGL) ; ouvrages
(SLCONS quais, défenses et jetées ; MORFAC ducs-d'Albe). Les objets linéaires et surfaciques hors du groupe 1 ont leurs
propres arêtes, hors de la partition (chain-node : OpenCPN les lit ; un contrôle S-58 strict signalerait les arêtes
qui se croisent sans nœud).

Codes des classes (OBJL) et des attributs (ATTL), valeurs énumérées : catalogue d'objets S-57 éd. 3.1 (appendice A),
lus dans les tables qu'OpenCPN 5.14.2 en installe (s57data/s57objectclasses.csv, s57attributes.csv,
s57expectedinput.csv ; codes complets dans `pytheas.outils.catalogue_s57`). Lecteur minimal (`lire_cellule`) pour les
essais ; lecteur complet : `pytheas.outils.lecteur_s57`.

J11 (0.19.0), zones réelles construites par l'atelier de zones : terres à trous (bassins enclos), bathymétrie en grille
(`BathymetrieGrille` : isobathes sur la grille du paquet, terres masquées ; tranche découvrante DRVAL1 < 0 sous le zéro
quand la grille en a), sondes resserrées près des terres, balisage décrit par la source (forme, couleurs, tourelles et
pieux en BCN*), feux à plusieurs secteurs (un LIGHTS par secteur), valeurs ESTIME d'un feu non écrites (VALNMR, HEIGHT),
caractères VQ, UQ, IQ, IVQ, Mo, Al, objets de la carte seulement (`carte` du paquet : zones réglementées, chenaux,
câbles, postes à quai, ducs-d'Albe…), mention « ne pas utiliser pour la navigation » dans M_NPUB.

J11c (0.21.0), grandes zones : plusieurs cellules par zone (`cellules`, tables [[carte.cellules]] de zone.toml : nom,
usage, échelle de compilation, emprise WGS84, titre), comme les ENC officielles découpées en cellules d'approche et de
port. Chaque cellule ne prend que ce qui est dans son emprise (surfaces et lignes découpées au rectangle, points
gardés dedans) et est généralisée selon son échelle (`generalisation` : grille des isobathes plus lâche et prise du
côté de la sécurité, contours simplifiés, petits îlots omis, sondes plus espacées en approche) ; attribut SCAMIN des
objets de détail (`SCAMIN_FACTEURS`). Sans [[carte.cellules]], une seule cellule couvre la zone, comme avant
(`construire`).
"""

from __future__ import annotations

import argparse
import dataclasses
import datetime
import math
import re
import sys
import tomllib
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from pytheas.commun.bathymetrie import PAS_GRILLE, BathymetrieGrille
from pytheas.commun.bibliotheque import chemin_zone, lire_zone
from pytheas.commun.zone import Terre, Zone, charger_zone
from pytheas.outils.catalogue_s57 import ATTRIBUTS as ATTRIBUTS_CATALOGUE, CLASSES as CLASSES_CATALOGUE
from pytheas.outils.catalogue_s57 import CODES_ATTRIBUTS, CODES_CLASSES
from pytheas.outils.iso8211 import DefinitionChamp, ecrire_ddr, ecrire_dr, lire

# --- Paramètres de la cellule ------------------------------------------------------------------------------------
# Usage (« navigational purpose », DSID.INTU, S-57 partie 3 § 7.3.1.1) : 5 = Port ; échelle de compilation (DSPM.CSCL)
# 1:12 000, dans la plage usuelle des cellules « Port » (1:4 000 à 1:22 000 ; OHI S-65, indicatif). ESTIME, choix : la
# zone de 24 km se parcourt au 1:40 000 et le port s'accoste au 1:5 000 ; OpenCPN 5.14.2 signale « Zoom excessif » au
# 1:4 900 avec une compilation au 1:22 000 (essai du 30/10/2026), pas au 1:12 000 ; la grille de 50 m des isobathes
# fait 4 mm au 1:12 000, les positions des terres, balises et ouvrages sont au centimètre.
USAGE = 5
ECHELLE_COMPILATION = 12000
# Nom de cellule S-57 (CCPXXXXX : producteur, usage, 5 caractères) ; « XX » : producteur non enregistré (zone fictive).
PRODUCTEUR = "XX"
AGENCE = 0                        # FOID.AGEN et DSID.AGEN : aucune agence (donnée non officielle)
COMF = 10_000_000                 # facteur de multiplication des coordonnées (10⁻⁷ degré ≈ 1 cm)
SOMF = 10                         # facteur de multiplication des sondes (décimètre)
# Zéro des sondes et des hauteurs : zéro hydrographique de la zone (§ 4.7), noté VERDAT 23 (« plus basse mer
# astronomique », LAT) : le zéro hydrographique du SHOM est voisin des plus basses mers astronomiques ; zone d'essai
# fictive à marée nulle.
VERDAT_ZH = 23
TOLERANCE = 0.02                  # m : sommets confondus (2 cm, au-dessus de la résolution de 10⁻⁷ degré)
SIMPLIFICATION = 1.0              # m : Douglas-Peucker des isobathes (grille de 50 m)
AIRE_MINIMALE = 1.0               # m² : face plus petite fondue dans sa voisine (résidus de la planarisation)
PAS_SONDES = 600.0                # m : grille des sondes (13 mm à 1:45 000) ; ESTIME, choix de densité
PAS_SONDES_BASSINS = 150.0        # m : sondes dans les chenaux dragués de moins de 1 km² (bassins du port)
SONDES_PAR_OBJET = 100            # sondes par objet SOUNDG (nœud isolé à SG3D multiple)
LONGUEUR_ALIGNEMENT = 2.0 * 1852.0  # m : alignement tracé jusqu'à 2 milles du feu avant ; ESTIME, choix de tracé
# J11 : zones à grille de cotes. Sondes resserrées à moins de DISTANCE_SONDES_SERREES des terres (port et abords), au pas
# PAS_SONDES_SERREES ; isobathes simplifiées au quart du pas de la grille ; cote donnée aux terres pour le tracé des
# isobathes (au-dessus de tout niveau tracé : les isobathes ne courent jamais dans les terres). ESTIME, choix de densité.
DISTANCE_SONDES_SERREES = 1500.0
PAS_SONDES_SERREES = 150.0
COTE_TERRE_ISOBATHES = -50.0
MENTION_NAVIGATION = "Ne pas utiliser pour la navigation"

# --- J11c : plusieurs cellules, généralisation selon l'échelle de compilation ------------------------------------
# Usages (DSID.INTU) et noms de cellules : S-57 partie 3 § 7.3.1.1 et appendice B.1 (spécification de produit ENC,
# § 5.6 : « CCPXXXXX », producteur sur deux caractères, usage, cinq caractères A–Z, 0–9, _). Producteur « XX » pour
# nos cellules (non enregistré auprès de l'OHI, S-62) ; « FR » est le code du SHOM et n'est pas à employer ici.
USAGES = {1: "vue d'ensemble", 2: "générale", 3: "côtière", 4: "approche", 5: "port", 6: "accostage"}
NOM_CELLULE = re.compile(r"[A-Z0-9]{2}[1-6][A-Z0-9_]{5}")
# Généralisation (ESTIME, choix de cartographie, en mm de carte à l'échelle de compilation : 1 mm = CSCL/1000 m) :
# - trait de carte de 0,3 mm : tolérance de Douglas-Peucker des isobathes (au moins le quart du pas de la grille) ;
# - grille des isobathes au pas de la grille des fonds, ou à un multiple k du pas tant que k·pas ≤ 0,8 mm ; la cote
#   d'un nœud est alors la plus faible du bloc k × k qui l'entoure (côté de la sécurité : les hauts-fonds restent) ;
# - cellules d'approche et moins (usage ≤ 4) : contours des terres simplifiés à 0,2 mm, îlots et bassins de moins de
#   (0,5 mm)² omis ; cellules de port et d'accostage : contours tels quels ;
# - sondes tous les 10 mm (120 m au 1:12 000, 500 m au 1:50 000), deux fois plus serrées à moins de 30 mm des terres
#   et dans les bassins dragués.
TRAIT_CARTE_MM = 0.3
PAS_ISOBATHES_MM = 0.8
SIMPLIFICATION_TERRES_MM = 0.2
COTE_ILOT_MM = 0.5
PAS_SONDES_MM = 10.0
DISTANCE_SONDES_SERREES_MM = 30.0
USAGE_CONTOURS_DETAILLES = 5      # usage à partir duquel les contours des terres restent tels quels
# SCAMIN (S-57 attribut 133 ; présentation S-52 : l'objet n'est affiché que si le dénominateur de l'échelle
# d'affichage est au plus SCAMIN). ESTIME, méthode : multiple de l'échelle de compilation de la cellule selon la classe, dans
# l'esprit des recommandations de l'OHI sur SCAMIN (S-65, production des ENC) sans en reprendre les valeurs : détail
# portuaire et sondes jusqu'à 2 × CSCL, balisage, feux, voyants, amers et alignements jusqu'à 4 × CSCL ; feux de
# portée nominale d'au moins PORTEE_FEU_MAJEUR milles (et leur support) sans SCAMIN ; peau de la Terre, isobathes,
# trait de côte, métadonnées et objets réglementaires (zones, DST, chenaux) sans SCAMIN : toujours affichés.
SCAMIN_FACTEURS = {
    **{classe: 2 for classe in ("BUISGL", "SLCONS", "MORFAC", "PONTON", "BERTHS", "CRANES", "SILTNK", "HRBFAC",
                                "GATCON", "DRYDOC", "FLODOC", "CAUSWY", "SMCFAC", "SOUNDG")},
    **{classe: 4 for classe in ("BOYLAT", "BOYCAR", "BOYSAW", "BOYSPP", "BOYISD", "BCNLAT", "BCNCAR", "BCNSAW",
                                "BCNSPP", "BCNISD", "TOPMAR", "DAYMAR", "LIGHTS", "LNDMRK", "FOGSIG", "RTPBCN",
                                "NAVLNE", "RECTRC", "PILPNT")},
}
PORTEE_FEU_MAJEUR = 10.0
# Classes réservées aux cellules d'usage au moins égal à la valeur (détail portuaire : bâtiments un à un, grues,
# appontements, postes à quai, ducs-d'Albe…) ; ESTIME, choix de cartographie : une cellule côtière ou d'approche
# montre les jetées et le balisage, pas les bâtiments du port.
# ESTIME : l'identifiant d'enregistrement ISO 8211 d'une cellule tient sur 16 bits (65 535 enregistrements) ; une ville
# entière (Dunkerque : plus de 20 000 bâtiments, 3 enregistrements chacun) le dépasse. Les plus grands sont gardés.
MAX_BATIMENTS_CELLULE = 8000
USAGE_MIN_CLASSES = {
    **{classe: 5 for classe in ("BUISGL", "CRANES", "PONTON", "BERTHS", "MORFAC", "GATCON", "SILTNK", "PILPNT",
                                "SEAARE", "LNDRGN")},
    **{classe: 4 for classe in ("HRBFAC", "SISTAT", "RSCSTA", "RADSTA", "LOKBSN")},
}

# --- Catalogue S-57 éd. 3.1 (codes lus dans s57objectclasses.csv et s57attributes.csv d'OpenCPN 5.14.2) ----------
CLASSES = {
    "BCNISD": 6, "BOYCAR": 14, "BOYISD": 16, "BOYLAT": 17, "BOYSAW": 18, "BOYSPP": 19, "BUISGL": 12, "COALNE": 30,
    "CRANES": 35, "DAYMAR": 39, "DEPARE": 42, "DEPCNT": 43, "DRGARE": 46, "LIGHTS": 75, "LNDARE": 71, "LNDMRK": 74,
    "MORFAC": 84, "NAVLNE": 85, "RECTRC": 109, "SLCONS": 122, "SOUNDG": 129, "TOPMAR": 144,
    "M_COVR": 302, "M_NPUB": 305, "M_NSYS": 306, "M_QUAL": 308,
}
ATTRIBUTS = {
    "BCNSHP": 2, "BOYSHP": 4, "CATCAM": 13, "CATCOV": 18, "CATCRN": 19, "CATLAM": 36, "CATLIT": 37, "CATLMK": 35,
    "CATMOR": 40, "CATNAV": 41, "CATSLC": 60, "CATSPM": 66, "CATTRK": 54, "CATZOC": 72, "COLOUR": 75, "COLPAT": 76,
    "CONVIS": 83, "DRVAL1": 87, "DRVAL2": 88, "ELEVAT": 90, "FUNCTN": 94, "HEIGHT": 95, "INFORM": 102, "LITCHR": 107,
    "MARSYS": 109, "OBJNAM": 116, "ORIENT": 117, "SECTR1": 136, "SECTR2": 137, "SIGGRP": 141, "SIGPER": 142,
    "TOPSHP": 171, "TRAFIC": 172, "VALDCO": 174, "VALNMR": 178, "VERDAT": 185, "VERLEN": 186,
}
GROUPE_1 = ("DEPARE", "DRGARE", "LNDARE")          # peau de la Terre (spécification ENC, appendice B.1)
METAS = ("M_COVR", "M_NPUB", "M_NSYS", "M_QUAL")

# Valeurs énumérées (s57expectedinput.csv) : COLOUR 1 blanc, 2 noir, 3 rouge, 4 vert, 6 jaune ; COLPAT 1 bandes
# horizontales, 2 bandes verticales ; BOYSHP 1 conique, 2 cylindrique, 4 charpente (pillar) ; BCNSHP 3 tourelle ;
# CATLAM 1 bâbord, 2 tribord ; CATCAM 1 Nord, 2 Est, 3 Sud, 4 Ouest ; CATSPM 8 émissaire (outfall) ; TOPSHP 1 cône
# pointe en haut, 3 sphère, 4 deux sphères, 5 cylindre, 7 croix de Saint-André, 10 deux cônes pointe à pointe, 11 base
# à base, 13 pointes en haut, 14 pointes en bas, 21 rectangle vertical ; MARSYS 1 AISM A.
COULEURS = {"blanc": "1", "noir": "2", "rouge": "3", "vert": "4", "bleu": "5", "jaune": "6", "violet": "10"}
# Balisage AISM région A (AISM, « Système de balisage maritime », 2010) tel que le dessinent la carte 2D et la vue 3D
# de Phileas (carte_2d.gd, decor_zone.gd) : classe, attributs de la marque, attributs du voyant (TOPMAR).
# Couleurs des bandes horizontales de haut en bas (S-57, « Use of the Object Catalogue », § 12.1).
BALISAGE = {
    "laterale_babord": ("BOYLAT", {"CATLAM": "1", "BOYSHP": "2", "COLOUR": "3"}, {"TOPSHP": "5", "COLOUR": "3"}),
    "laterale_tribord": ("BOYLAT", {"CATLAM": "2", "BOYSHP": "1", "COLOUR": "4"}, {"TOPSHP": "1", "COLOUR": "4"}),
    "cardinale_nord": ("BOYCAR", {"CATCAM": "1", "BOYSHP": "4", "COLOUR": "2,6", "COLPAT": "1"},
                       {"TOPSHP": "13", "COLOUR": "2"}),
    "cardinale_est": ("BOYCAR", {"CATCAM": "2", "BOYSHP": "4", "COLOUR": "2,6,2", "COLPAT": "1"},
                      {"TOPSHP": "11", "COLOUR": "2"}),
    "cardinale_sud": ("BOYCAR", {"CATCAM": "3", "BOYSHP": "4", "COLOUR": "6,2", "COLPAT": "1"},
                      {"TOPSHP": "14", "COLOUR": "2"}),
    "cardinale_ouest": ("BOYCAR", {"CATCAM": "4", "BOYSHP": "4", "COLOUR": "6,2,6", "COLPAT": "1"},
                        {"TOPSHP": "10", "COLOUR": "2"}),
    # Danger isolé de la zone d'essai : tourelle bâtie sur la Roche du Sud (pytheas/outils/zone_essai.py).
    "danger_isole": ("BCNISD", {"BCNSHP": "3", "COLOUR": "2,3,2", "COLPAT": "1"}, {"TOPSHP": "4", "COLOUR": "2"}),
    "eaux_saines": ("BOYSAW", {"BOYSHP": "4", "COLOUR": "3,1", "COLPAT": "2"}, {"TOPSHP": "3", "COLOUR": "3"}),
    # Marque spéciale « Émissaire » : bout d'un émissaire en mer (zone_essai.py) → CATSPM 8.
    "speciale": ("BOYSPP", {"CATSPM": "8", "BOYSHP": "4", "COLOUR": "6"}, {"TOPSHP": "7", "COLOUR": "6"}),
}
# Caractère des feux (LITCHR) : F 1, Fl 2, LFl 3, Q 4, VQ 5, UQ 6, Iso 7, Oc 8, IQ 9, IVQ 10, Mo 12, Q+LFl 25,
# VQ+LFl 26, Al 28.
RYTHMES = {"F": "1", "FL": "2", "LFL": "3", "Q": "4", "VQ": "5", "UQ": "6", "ISO": "7", "OC": "8", "IQ": "9",
           "IVQ": "10", "MO": "12", "Q+LFL": "25", "VQ+LFL": "26", "AL": "28"}
# J11 : couleurs (COLOUR) par leur nom (s57expectedinput.csv, attribut 75).
CODES_COULEURS = {"blanc": "1", "noir": "2", "rouge": "3", "vert": "4", "bleu": "5", "jaune": "6", "gris": "7",
                  "brun": "8", "ambre": "9", "violet": "10", "orange": "11", "magenta": "12", "rose": "13"}
# J11 : formes des marques décrites par la source : BOYSHP (bouées) et BCNSHP (balises fixes).
FORMES_BOUEES = {"conique": "1", "cylindrique": "2", "spherique": "3", "charpente": "4", "espar": "5", "tonne": "6",
                 "super_bouee": "7", "bouee_glace": "8"}
FORMES_BALISES = {"perche": "1", "tourelle": "3", "treillis": "4", "pieu": "5", "cairn": "6"}
CLASSES_BALISES_FIXES = {"BOYLAT": "BCNLAT", "BOYCAR": "BCNCAR", "BOYSAW": "BCNSAW", "BOYSPP": "BCNSPP",
                         "BCNISD": "BCNISD"}
CATEGORIES_SPECIALES = {"odas": "9", "recording": "10"}             # CATSPM
SUPPORTS = {"phare": {"CATLMK": "17", "FUNCTN": "33"}, "tourelle": {"CATLMK": "17", "FUNCTN": "33"},
            "mat": {"CATLMK": "7", "FUNCTN": "33"}}               # 17 tour, 7 mât ; 33 support de feu
AMERS = {"chateau_eau": ("LNDMRK", {"CATLMK": "17"}), "clocher": ("LNDMRK", {"CATLMK": "17", "FUNCTN": "20"}),
         "cheminee": ("LNDMRK", {"CATLMK": "3"}), "grue": ("CRANES", {}),   # 20 église ; CATCRN inconnu
         "phare": ("LNDMRK", {"CATLMK": "17"}), "tour": ("LNDMRK", {"CATLMK": "17"}),
         "silo": ("SILTNK", {"CATSIL": "1"})}                               # J11 ; CATSIL 1 silo
FONCTIONS_BATIMENTS = {"bureau": "2", "hangar": "15", "industrie": "17"}   # capitainerie, hangar, centrale
# CATSLC 6 quai, 14 défense ; J11 : 4 jetée (pier), 2 épi, 1 brise-lames (digue) ; appontements flottants : PONTON.
CATEGORIES_OUVRAGES = {"quai": "6", "defense": "14", "jetee": "4", "epi": "2", "digue": "1"}
CATEGORIE_JETEE = "1"                                              # CATSLC 1 brise-lames (jetées du port)


class ErreurCarte(ValueError):
    """Zone impossible à écrire en S-57 par cet outil."""


# === Géométrie plane =============================================================================================
def _douglas_peucker(points: np.ndarray, tolerance: float) -> np.ndarray:
    """Polyligne (k, 2) simplifiée : extrémités gardées, écart au plus `tolerance`."""
    if len(points) < 3:
        return points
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


def isolignes(axe_x: np.ndarray, axe_y: np.ndarray, z: np.ndarray, niveau: float) -> list[np.ndarray]:
    """Isolignes de z (forme (len(axe_y), len(axe_x))) au niveau donné, par carré marchant : polylignes (k, 2) en
    (x, y), orientées avec les valeurs supérieures au niveau (côté profond) à droite ; une polyligne fermée répète son
    premier point. Point selle : décidé par la moyenne des quatre coins."""
    z = np.where(z == niveau, np.nextafter(niveau, math.inf), z)
    d = z > niveau
    ny, nx = z.shape
    with np.errstate(divide="ignore", invalid="ignore"):
        t_h = (niveau - z[:, :-1]) / (z[:, 1:] - z[:, :-1])
        t_v = (niveau - z[:-1, :]) / (z[1:, :] - z[:-1, :])
    x_h = axe_x[None, :-1] + t_h * np.diff(axe_x)[None, :]
    y_v = axe_y[:-1, None] + t_v * np.diff(axe_y)[:, None]
    decalage_v = ny * (nx - 1)

    def point(identifiant: int) -> tuple[float, float]:
        if identifiant < decalage_v:
            i, j = divmod(identifiant, nx - 1)
            return float(x_h[i, j]), float(axe_y[i])
        i, j = divmod(identifiant - decalage_v, nx)
        return float(axe_x[j]), float(y_v[i, j])

    cas = (d[:-1, :-1].astype(int) + 2 * d[:-1, 1:] + 4 * d[1:, 1:] + 8 * d[1:, :-1])
    suivant: dict[int, int] = {}
    for i, j in zip(*np.nonzero((cas != 0) & (cas != 15))):
        coins = (d[i, j], d[i, j + 1], d[i + 1, j + 1], d[i + 1, j])           # sens trigonométrique
        cotes = (i * (nx - 1) + j, decalage_v + i * nx + j + 1,                  # bas, droite,
                 (i + 1) * (nx - 1) + j, decalage_v + i * nx + j)                # haut, gauche
        croisements = []                                                         # (identifiant, entre en profond)
        for k in range(4):
            if coins[k] != coins[(k + 1) % 4]:
                croisements.append((cotes[k], bool(coins[(k + 1) % 4])))
        if len(croisements) == 2:
            (a, entre_a), (b, _) = croisements
            suivant[a if entre_a else b] = b if entre_a else a
            continue
        centre_profond = (z[i, j] + z[i, j + 1] + z[i + 1, j + 1] + z[i + 1, j]) / 4.0 > niveau
        for k in range(4):
            identifiant, entre = croisements[k]
            autre = croisements[(k + 1) % 4][0]
            if centre_profond and not entre:          # coin peu profond entre une sortie et l'entrée suivante
                suivant[autre] = identifiant
            elif not centre_profond and entre:        # coin profond entre une entrée et la sortie suivante
                suivant[identifiant] = autre
    lignes = []
    precedents = set(suivant.values())
    restants = dict(suivant)
    for depart in [a for a in suivant if a not in precedents] + list(suivant):
        if depart not in restants:
            continue
        chaine = [depart]
        courant = depart
        while courant in restants:
            courant = restants.pop(courant)
            chaine.append(courant)
            if courant == depart:
                break
        lignes.append(np.array([point(c) for c in chaine]))
    return lignes


def _dans_polygone(x: np.ndarray, y: np.ndarray, anneau: np.ndarray) -> np.ndarray:
    """Règle pair-impair, points (x, y) contre un anneau (k, 2) fermé implicitement."""
    x1, y1 = anneau[:, 0], anneau[:, 1]
    x2, y2 = np.roll(x1, -1), np.roll(y1, -1)
    x = np.asarray(x, dtype=float)[..., None]
    y = np.asarray(y, dtype=float)[..., None]
    coupe = (y1 > y) != (y2 > y)
    with np.errstate(divide="ignore", invalid="ignore"):
        xc = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
    return (np.count_nonzero(coupe & (x < xc), axis=-1) % 2).astype(bool)


def _aire(anneau: np.ndarray) -> float:
    x, y = anneau[:, 0], anneau[:, 1]
    return 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(np.roll(x, -1), y))


def _point_interieur(anneaux: list[np.ndarray]) -> tuple[float, float, float]:
    """(x, y, largeur) : milieu du plus large intervalle intérieur trouvé sur quelques horizontales (trous compris)."""
    y_min, y_max = float(anneaux[0][:, 1].min()), float(anneaux[0][:, 1].max())
    meilleur = (float(anneaux[0][0, 0]), float(anneaux[0][0, 1]), -1.0)
    for fraction in (0.5, 0.3819, 0.618, 0.2361, 0.7639, 0.1459, 0.8541, 0.09, 0.91, 0.03, 0.97):
        y0 = y_min + fraction * (y_max - y_min) + 1.234567e-7
        xs = []
        for anneau in anneaux:
            x1, y1 = anneau[:, 0], anneau[:, 1]
            x2, y2 = np.roll(x1, -1), np.roll(y1, -1)
            c = (y1 > y0) != (y2 > y0)
            xs.extend((x1[c] + (y0 - y1[c]) * (x2[c] - x1[c]) / (y2[c] - y1[c])).tolist())
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            if xs[k + 1] - xs[k] > meilleur[2]:
                meilleur = (0.5 * (xs[k] + xs[k + 1]), y0, xs[k + 1] - xs[k])
    return meilleur


@dataclass
class _Segment:
    p: tuple[float, float]
    q: tuple[float, float]
    etiquette: tuple                 # ("limite",), ("terre", i), ("drg", k), ("iso", niveau)
    priorite: int                    # 3 : sommet donné (zone.toml, emprise) ; 1 : sommet d'isobathe
    coupes: list = field(default_factory=list)      # (t, x, y)


def _couper_paire(s1: _Segment, s2: _Segment) -> None:
    """Points de coupe de deux segments : extrémité de l'un à moins de TOLERANCE de l'autre (jonction en T,
    recouvrement colinéaire), sinon croisement franc."""
    touche = False
    for a, b in ((s1, s2), (s2, s1)):
        px, py = a.p
        rx, ry = a.q[0] - px, a.q[1] - py
        l2 = rx * rx + ry * ry
        if l2 == 0.0:
            continue
        longueur = math.sqrt(l2)
        for ex, ey in (b.p, b.q):
            t = ((ex - px) * rx + (ey - py) * ry) / l2
            if t * longueur < -TOLERANCE or (1.0 - t) * longueur < -TOLERANCE:
                continue
            tc = min(max(t, 0.0), 1.0)
            if math.hypot(px + tc * rx - ex, py + tc * ry - ey) <= TOLERANCE:
                touche = True
                if TOLERANCE < t * longueur and TOLERANCE < (1.0 - t) * longueur:
                    a.coupes.append((t, px + t * rx, py + t * ry))
    if touche:
        return
    px, py = s1.p
    rx, ry = s1.q[0] - px, s1.q[1] - py
    qx, qy = s2.p
    sx, sy = s2.q[0] - qx, s2.q[1] - qy
    d1 = rx * (qy - py) - ry * (qx - px)
    d2 = rx * (qy + sy - py) - ry * (qx + sx - px)
    d3 = sx * (py - qy) - sy * (px - qx)
    d4 = sx * (py + ry - qy) - sy * (px + rx - qx)
    if d1 * d2 < 0.0 and d3 * d4 < 0.0:
        denominateur = rx * sy - ry * sx
        t = ((qx - px) * sy - (qy - py) * sx) / denominateur
        u = ((qx - px) * ry - (qy - py) * rx) / denominateur
        x, y = px + t * rx, py + t * ry
        s1.coupes.append((t, x, y))
        s2.coupes.append((u, x, y))


class Graphe:
    """Graphe planaire : sommets (x, y), arêtes non orientées (a < b) et leurs étiquettes d'origine."""

    def __init__(self) -> None:
        self.x: list[float] = []
        self.y: list[float] = []
        self.aretes: dict[tuple[int, int], set] = {}
        self.isobathes: dict[tuple[int, int], tuple[float, int, int]] = {}   # niveau, (a → b) : profond à droite

    @classmethod
    def planariser(cls, segments: list[_Segment]) -> Graphe:
        """Coupe des segments les uns par les autres, sommets confondus à TOLERANCE près."""
        cellule = 250.0
        grille: dict[tuple[int, int], list[int]] = defaultdict(list)
        for k, s in enumerate(segments):
            x0, x1 = sorted((s.p[0], s.q[0]))
            y0, y1 = sorted((s.p[1], s.q[1]))
            i0, i1 = int(math.floor((x0 - TOLERANCE) / cellule)), int(math.floor((x1 + TOLERANCE) / cellule))
            j0, j1 = int(math.floor((y0 - TOLERANCE) / cellule)), int(math.floor((y1 + TOLERANCE) / cellule))
            for i in range(i0, i1 + 1):
                for j in range(j0, j1 + 1):
                    grille[(i, j)].append(k)
        vues = set()
        for membres in grille.values():
            for u in range(len(membres)):
                for v in range(u + 1, len(membres)):
                    a, b = membres[u], membres[v]
                    if (a, b) in vues:
                        continue
                    vues.add((a, b))
                    _couper_paire(segments[a], segments[b])
        # Sommets : points de chaque segment, par priorité décroissante (le sommet donné représente son groupe).
        points = []                                    # (priorité, x, y, segment, rang)
        listes = []
        for k, s in enumerate(segments):
            liste = [(0.0, s.p[0], s.p[1], s.priorite)] + [(t, x, y, 0) for t, x, y in s.coupes] + \
                    [(1.0, s.q[0], s.q[1], s.priorite)]
            liste.sort(key=lambda c: c[0])
            listes.append(liste)
            for rang, (_, x, y, priorite) in enumerate(liste):
                points.append((priorite, x, y, k, rang))
        points.sort(key=lambda c: -c[0])
        graphe = cls()
        hachage: dict[tuple[int, int], list[int]] = defaultdict(list)
        indices: dict[tuple[int, int], int] = {}
        for _, x, y, k, rang in points:
            ci, cj = int(math.floor(x / TOLERANCE)), int(math.floor(y / TOLERANCE))
            trouve = None
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    for v in hachage.get((ci + di, cj + dj), ()):
                        if math.hypot(graphe.x[v] - x, graphe.y[v] - y) <= TOLERANCE:
                            trouve = v
                            break
                    if trouve is not None:
                        break
                if trouve is not None:
                    break
            if trouve is None:
                trouve = len(graphe.x)
                graphe.x.append(x)
                graphe.y.append(y)
                hachage[(ci, cj)].append(trouve)
            indices[(k, rang)] = trouve
        for k, s in enumerate(segments):
            sommets = [indices[(k, rang)] for rang in range(len(listes[k]))]
            for a, b in zip(sommets, sommets[1:]):
                if a == b:
                    continue
                cle = (min(a, b), max(a, b))
                graphe.aretes.setdefault(cle, set()).add(s.etiquette)
                if s.etiquette[0] == "iso":
                    graphe.isobathes[cle] = (s.etiquette[1], a, b)
        graphe.elaguer()
        return graphe

    def voisins(self) -> dict[int, list[int]]:
        voisins: dict[int, list[int]] = defaultdict(list)
        for a, b in self.aretes:
            voisins[a].append(b)
            voisins[b].append(a)
        return voisins

    def elaguer(self) -> None:
        """Retire les arêtes pendantes (sommet de degré 1), de proche en proche."""
        voisins = self.voisins()
        pile = [v for v, liste in voisins.items() if len(liste) == 1]
        while pile:
            v = pile.pop()
            if len(voisins[v]) != 1:
                continue
            w = voisins[v][0]
            self.aretes.pop((min(v, w), max(v, w)), None)
            voisins[v].remove(w)
            voisins[w].remove(v)
            if len(voisins[w]) == 1:
                pile.append(w)

    def cycles(self) -> list[list[tuple[int, int]]]:
        """Cycles de demi-arêtes, face à gauche : sens trigonométrique pour le bord extérieur d'une face bornée."""
        voisins = self.voisins()
        rang: dict[int, dict[int, int]] = {}
        for v, liste in voisins.items():
            liste.sort(key=lambda w: math.atan2(self.y[w] - self.y[v], self.x[w] - self.x[v]))
            rang[v] = {w: i for i, w in enumerate(liste)}
        vues = set()
        cycles = []
        for a, b in self.aretes:
            for depart in ((a, b), (b, a)):
                if depart in vues:
                    continue
                cycle = []
                u, v = depart
                while (u, v) not in vues:
                    vues.add((u, v))
                    cycle.append((u, v))
                    liste = voisins[v]
                    w = liste[rang[v][u] - 1]
                    u, v = v, w
                cycles.append(cycle)
        return cycles

    def anneau(self, cycle: list[tuple[int, int]]) -> np.ndarray:
        return np.array([(self.x[u], self.y[u]) for u, _ in cycle])


@dataclass
class _Face:
    cycles: list[list[tuple[int, int]]]   # bord extérieur (sens trigonométrique) puis trous
    anneaux: list[np.ndarray]
    aire: float
    point: tuple[float, float] = (0.0, 0.0)
    etiquette: tuple = ()


def _faces(graphe: Graphe) -> tuple[list[_Face], list[list[tuple[int, int]]]]:
    """Faces bornées (avec leurs trous) et cycles du bord de la face infinie."""
    faces: list[_Face] = []
    trous = []
    for cycle in graphe.cycles():
        anneau = graphe.anneau(cycle)
        aire = _aire(anneau)
        if aire > 0.0:
            faces.append(_Face([cycle], [anneau], aire))
        else:
            trous.append((cycle, anneau))
    boites = [(f.anneaux[0][:, 0].min(), f.anneaux[0][:, 0].max(), f.anneaux[0][:, 1].min(),
               f.anneaux[0][:, 1].max()) for f in faces]
    exterieur = []
    for cycle, anneau in trous:
        (u, v) = cycle[0]
        dx, dy = graphe.x[v] - graphe.x[u], graphe.y[v] - graphe.y[u]
        longueur = math.hypot(dx, dy)
        x = 0.5 * (graphe.x[u] + graphe.x[v]) - dy / longueur * 1e-3      # à gauche : côté de la face
        y = 0.5 * (graphe.y[u] + graphe.y[v]) + dx / longueur * 1e-3
        hote = None
        for k, (x0, x1, y0, y1) in enumerate(boites):
            if x0 <= x <= x1 and y0 <= y <= y1 and (hote is None or faces[k].aire < faces[hote].aire):
                if _dans_polygone(x, y, faces[k].anneaux[0]):
                    hote = k
        if hote is None:
            exterieur.append(cycle)
        else:
            faces[hote].cycles.append(cycle)
            faces[hote].anneaux.append(anneau)
    return faces, exterieur


# === Généralisation d'une cellule (J11c) =========================================================================
@dataclass(frozen=True)
class Generalisation:
    """Paramètres d'une cellule tirés de son usage et de son échelle de compilation (voir `generalisation`)."""

    usage: int
    echelle: int
    simplification_isobathes: float     # m : tolérance de Douglas-Peucker des isobathes
    facteur_isobathes: int              # grille des isobathes : un nœud sur k de la grille des fonds
    simplification_terres: float        # m : tolérance des contours des terres (0 : tels quels)
    aire_min: float                     # m² : îlots et bassins plus petits omis (0 : tous gardés)
    pas_sondes: float                   # m
    pas_sondes_serrees: float           # m : près des terres et dans les bassins dragués
    distance_sondes_serrees: float      # m


def generalisation(usage: int, echelle: int, pas_grille: float = PAS_GRILLE) -> Generalisation:
    """Généralisation d'une cellule d'usage `usage` compilée au 1:`echelle` sur une grille des fonds au pas
    `pas_grille` (m) ; règles et valeurs ESTIME en tête du module (TRAIT_CARTE_MM…)."""
    mm = echelle / 1000.0                             # m de terrain par mm de carte
    facteur = max(1, int(PAS_ISOBATHES_MM * mm // pas_grille))
    detaillee = usage >= USAGE_CONTOURS_DETAILLES
    pas_sondes = PAS_SONDES_MM * mm
    return Generalisation(usage, echelle,
                          simplification_isobathes=max(SIMPLIFICATION, 0.25 * pas_grille, TRAIT_CARTE_MM * mm),
                          facteur_isobathes=facteur,
                          simplification_terres=0.0 if detaillee else SIMPLIFICATION_TERRES_MM * mm,
                          aire_min=0.0 if detaillee else (COTE_ILOT_MM * mm) ** 2,
                          pas_sondes=pas_sondes, pas_sondes_serrees=0.5 * pas_sondes,
                          distance_sondes_serrees=DISTANCE_SONDES_SERREES_MM * mm)


def _grille_isobathes(zone: Zone, facteur: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """J11c : axes (n, e) et cotes de la grille des fonds (sans chenaux) qui couvre l'emprise de la zone, un nœud sur
    `facteur` ; un nœud gardé prend la cote la plus faible (la moins profonde) des nœuds à moins de facteur/2 pas de
    lui : les hauts-fonds restent du bon côté de l'isobathe."""
    b = zone.bathymetrie
    lignes, colonnes = b.grille.shape
    i0 = max(0, int(math.floor((zone.n_min - b.n0) / b.pas)) - 1)
    i1 = min(lignes - 1, int(math.ceil((zone.n_max - b.n0) / b.pas)) + 1)
    j0 = max(0, int(math.floor((zone.e_min - b.e0) / b.pas)) - 1)
    j1 = min(colonnes - 1, int(math.ceil((zone.e_max - b.e0) / b.pas)) + 1)
    fine = np.asarray(b.grille[i0:i1 + 1, j0:j1 + 1], dtype=float)
    rangs_i = np.arange(0, fine.shape[0], facteur)
    rangs_j = np.arange(0, fine.shape[1], facteur)
    if rangs_i[-1] != fine.shape[0] - 1:
        rangs_i = np.append(rangs_i, fine.shape[0] - 1)
    if rangs_j[-1] != fine.shape[1] - 1:
        rangs_j = np.append(rangs_j, fine.shape[1] - 1)
    z = fine[np.ix_(rangs_i, rangs_j)]
    demi = facteur // 2
    if demi > 0:
        bordee = np.pad(fine, demi, mode="edge")
        for di in range(-demi, demi + 1):
            for dj in range(-demi, demi + 1):
                z = np.minimum(z, bordee[np.ix_(rangs_i + demi + di, rangs_j + demi + dj)])
    return b.n0 + b.pas * (i0 + rangs_i), b.e0 + b.pas * (j0 + rangs_j), z


# === Partition de la couverture ==================================================================================
@dataclass
class Partition:
    """Graphe final et ses faces étiquetées : ("terre",), ("drg", k), ("dep", tranche) ; bord de la couverture."""

    graphe: Graphe
    faces: list[_Face]
    exterieur: list[list[tuple[int, int]]]
    gauche: dict[tuple[int, int], tuple]          # demi-arête → étiquette de la face à sa gauche
    niveaux: list[float]                           # bornes des tranches : 0, isobathes, fond


def _niveaux(zone: Zone, restreint: bool = False) -> list[float]:
    bathymetrie = zone.bathymetrie
    if bathymetrie is None:
        if zone.profondeur is None:
            raise ErreurCarte("zone en eau profonde sans cote : aucune zone de profondeur à écrire")
        return [0.0, float(zone.profondeur)]
    niveaux = [0.0] + [float(x) for x in bathymetrie.isobathes if x < bathymetrie.fond] + [float(bathymetrie.fond)]
    if isinstance(bathymetrie, BathymetrieGrille):
        cote_min = _cote_min_eau(zone, restreint)
        if cote_min < 0.0:
            niveaux = [math.floor(cote_min * SOMF) / SOMF] + niveaux       # J11 : estran découvrant
    return niveaux


def _cote_min_eau(zone: Zone, restreint: bool = False) -> float:
    """J11 : cote la plus haute (découvrante) de la grille hors des terres ; J11c (`restreint`) : nœuds de la grille dans
    l'emprise de la zone seulement (cellule)."""
    b = zone.bathymetrie
    axe_n = b.n0 + b.pas * np.arange(b.grille.shape[0])
    axe_e = b.e0 + b.pas * np.arange(b.grille.shape[1])
    grille = b.grille
    if restreint:
        lignes = (axe_n >= zone.n_min - b.pas) & (axe_n <= zone.n_max + b.pas)
        colonnes = (axe_e >= zone.e_min - b.pas) & (axe_e <= zone.e_max + b.pas)
        if not lignes.any() or not colonnes.any():
            return 0.0
        axe_n, axe_e, grille = axe_n[lignes], axe_e[colonnes], grille[np.ix_(lignes, colonnes)]
    eau = ~_masque_terres(zone, axe_n, axe_e)
    return float(grille[eau].min()) if eau.any() else 0.0


def _masque_terres(zone: Zone, axe_n: np.ndarray, axe_e: np.ndarray) -> np.ndarray:
    """J11 : cases (axe_n × axe_e) dans une terre (règle pair-impair, trous compris), par lignes."""
    masque = np.zeros((len(axe_n), len(axe_e)), dtype=bool)
    for terre in zone.terres:
        n1, e1, n2, e2 = terre._cotes
        n_min, n_max, e_min, e_max = terre._boite
        lignes = np.nonzero((axe_n >= n_min) & (axe_n <= n_max))[0]
        for i in lignes:
            n = axe_n[i]
            coupe = (n1 > n) != (n2 > n)
            if not coupe.any():
                continue
            xc = np.sort(e1[coupe] + (n - n1[coupe]) * (e2[coupe] - e1[coupe]) / (n2[coupe] - n1[coupe]))
            rang = np.searchsorted(xc, axe_e, side="right")
            masque[i] |= (rang % 2).astype(bool)
    return masque


def _rectangles_chenaux(zone: Zone) -> list[np.ndarray]:
    if zone.bathymetrie is None:
        return []
    return [np.array([(e, n) for n, e in chenal.contour()]) for chenal in zone.bathymetrie.chenaux]


def _fond_naturel(zone: Zone):
    return dataclasses.replace(zone.bathymetrie, chenaux=())


def partition(zone: Zone, generalisation: Generalisation | None = None) -> Partition:
    """Partition de l'emprise en terres, chenaux dragués et tranches de profondeur (voir l'en-tête) ; J11c : avec une
    généralisation (cellule d'une zone à plusieurs cellules), segments hors de l'emprise écartés d'emblée, grille des
    isobathes prise sur la grille des fonds (`_grille_isobathes`), tolérance de simplification de la cellule."""
    niveaux = _niveaux(zone, restreint=generalisation is not None)
    segments: list[_Segment] = []
    marge = 1.0
    bornes_x = (zone.e_min - marge, zone.e_max + marge)
    bornes_y = (zone.n_min - marge, zone.n_max + marge)

    def anneau(points: np.ndarray, etiquette: tuple, priorite: int, ferme: bool = True) -> None:
        bornes = len(points) if ferme else len(points) - 1
        for k in range(bornes):
            p, q = points[k], points[(k + 1) % len(points)]
            if (p[0], p[1]) != (q[0], q[1]):
                if generalisation is not None and (
                        max(p[0], q[0]) < bornes_x[0] or min(p[0], q[0]) > bornes_x[1]
                        or max(p[1], q[1]) < bornes_y[0] or min(p[1], q[1]) > bornes_y[1]):
                    continue                           # J11c : segment hors de la cellule
                segments.append(_Segment((float(p[0]), float(p[1])), (float(q[0]), float(q[1])), etiquette, priorite))

    emprise = np.array([(zone.e_min, zone.n_min), (zone.e_max, zone.n_min), (zone.e_max, zone.n_max),
                        (zone.e_min, zone.n_max)])
    anneau(emprise, ("limite",), 3)
    for i, terre in enumerate(zone.terres):
        anneau(terre.points[:, ::-1], ("terre", i), 3)
        for trou in terre.trous:                       # J11 : bassins enclos
            anneau(trou[:, ::-1], ("terre", i), 3)
    rectangles = _rectangles_chenaux(zone)
    for k, rectangle in enumerate(rectangles):
        anneau(rectangle, ("drg", k), 3)
    naturel = None
    if zone.bathymetrie is not None:
        naturel = _fond_naturel(zone)
        grille = isinstance(zone.bathymetrie, BathymetrieGrille)
        pas = zone.bathymetrie.pas if grille else PAS_GRILLE
        if grille and generalisation is not None:     # J11c : cellule, grille des fonds lue directement
            axe_n, axe_e, z = _grille_isobathes(zone, generalisation.facteur_isobathes)
        else:
            axe_n = zone.n_min + pas * np.arange(int(math.ceil((zone.n_max - zone.n_min) / pas)) + 1)
            axe_e = zone.e_min + pas * np.arange(int(math.ceil((zone.e_max - zone.e_min) / pas)) + 1)
            N, E = np.meshgrid(axe_n, axe_e, indexing="ij")
            z = naturel.cotes(N, E)
        simplification = SIMPLIFICATION
        if grille:                                     # J11 : isobathes hors des terres, simplifiées au quart du pas
            z = np.where(_masque_terres(zone, axe_n, axe_e), COTE_TERRE_ISOBATHES, z)
            simplification = max(SIMPLIFICATION, 0.25 * pas)
        if generalisation is not None:
            simplification = max(simplification, generalisation.simplification_isobathes)
        for niveau in niveaux[1:-1]:
            for ligne in isolignes(axe_e, axe_n, z, niveau):
                anneau(_douglas_peucker(ligne, simplification), ("iso", niveau), 1, ferme=False)
    graphe = Graphe.planariser(segments)

    def etiqueter(face: _Face) -> tuple:
        x, y, _ = _point_interieur(face.anneaux)
        face.point = (x, y)
        if not zone.dans_emprise(y, x):
            return ("dehors",)
        if zone.a_terre(y, x):
            return ("terre",)
        for k, rectangle in enumerate(rectangles):
            if _dans_polygone(x, y, rectangle):
                return ("drg", k)
        votes = defaultdict(int)
        for cycle in face.cycles:
            for u, v in cycle:
                info = graphe.isobathes.get((min(u, v), max(u, v)))
                if info is not None:
                    niveau, a, _ = info
                    m = niveaux.index(niveau)
                    votes[m - 1 if a == u else m] += 1      # face à gauche de (a → b) : côté peu profond
        if votes:
            return ("dep", max(votes, key=votes.get))
        cote = float(naturel.cote(y, x)) if naturel is not None else niveaux[-1]
        if cote < niveaux[0]:
            return ("dep", 0)
        tranche = int(np.searchsorted(niveaux, cote, side="right")) - 1
        return ("dep", min(max(tranche, 0), len(niveaux) - 2))

    faces, exterieur = _faces(graphe)
    gauche: dict[tuple[int, int], tuple] = {}
    for face in faces:
        face.etiquette = etiqueter(face)
    for cycle in exterieur:
        for demi in cycle:
            gauche[demi] = ("dehors",)
    # Faces résiduelles (sous AIRE_MINIMALE) : étiquette de la voisine la plus longuement contiguë.
    proprietaire = {}
    for k, face in enumerate(faces):
        for cycle in face.cycles:
            for demi in cycle:
                proprietaire[demi] = k
    for k, face in enumerate(faces):
        if face.etiquette[0] != "dehors" and abs(face.aire) - sum(abs(_aire(a)) for a in face.anneaux[1:]) \
                < AIRE_MINIMALE:
            contacts = defaultdict(float)
            for cycle in face.cycles:
                for u, v in cycle:
                    voisine = proprietaire.get((v, u))
                    etiquette = ("dehors",) if voisine is None else faces[voisine].etiquette
                    contacts[etiquette] += math.hypot(graphe.x[v] - graphe.x[u], graphe.y[v] - graphe.y[u])
            face.etiquette = max(contacts, key=contacts.get)
    for face in faces:
        for cycle in face.cycles:
            for demi in cycle:
                gauche[demi] = face.etiquette
    # Fusion : arêtes entre deux faces de même étiquette retirées.
    final = Graphe()
    final.x, final.y = graphe.x, graphe.y
    for (a, b), etiquettes in graphe.aretes.items():
        if gauche[(a, b)] != gauche[(b, a)]:
            final.aretes[(a, b)] = etiquettes
            if (a, b) in graphe.isobathes:
                final.isobathes[(a, b)] = graphe.isobathes[(a, b)]
    final.elaguer()
    faces, exterieur = _faces(final)
    for face in faces:
        face.etiquette = gauche[face.cycles[0][0]]
        face.point = _point_interieur(face.anneaux)[:2]
    faces = [face for face in faces if face.etiquette[0] != "dehors"]
    return Partition(final, faces, exterieur, gauche, niveaux)


# === Cellule S-57 (vecteurs et objets, indépendants de l'encodage) ==================================================
@dataclass
class Objet:
    classe: str
    primitive: int                           # 1 point, 2 ligne, 3 surface
    attributs: dict[str, str]
    noeud: int | None = None                 # nœud isolé d'un point
    aretes: list[tuple[int, int, int]] = field(default_factory=list)   # (arête, ORNT 1/2, USAG 1/2/255)
    esclaves: list[int] = field(default_factory=list)                 # indices des objets esclaves (FFPT)

    @property
    def groupe(self) -> int:
        return 1 if self.classe in GROUPE_1 else 2


@dataclass
class Cellule:
    nom: str
    titre: str
    date: str
    usage: int = USAGE                       # J11c : DSID.INTU
    echelle: int = ECHELLE_COMPILATION       # J11c : DSPM.CSCL
    noeuds_isoles: list[list[tuple[int, ...]]] = field(default_factory=list)   # [(lat, lon[, sonde])] × COMF
    noeuds_connectes: list[tuple[int, int]] = field(default_factory=list)
    aretes: list[tuple[int, int, list[tuple[int, int]]]] = field(default_factory=list)   # début, fin, intermédiaires
    objets: list[Objet] = field(default_factory=list)

    def compter(self) -> dict[str, int]:
        compte: dict[str, int] = defaultdict(int)
        for objet in self.objets:
            compte[objet.classe] += 1
        return dict(sorted(compte.items()))


# J11 : textes des attributs au niveau lexical 1 (ISO 8859-1) : caractères typographiques ramenés à leur équivalent.
_REMPLACEMENTS_LATIN1 = str.maketrans({"—": "-", "–": "-", "’": "'", "‘": "'", "“": '"',
                                       "”": '"', "œ": "oe", "Œ": "OE", "…": "...",
                                       " ": " ", " ": " "})


def _latin1(valeur) -> str:
    texte = str(valeur).translate(_REMPLACEMENTS_LATIN1)
    return texte.encode("latin-1", errors="replace").decode("latin-1")


def _reel(valeur: float) -> str:
    """Nombre en texte S-57 (ATVL) : au plus deux décimales, sans zéros inutiles."""
    texte = f"{valeur:.2f}".rstrip("0").rstrip(".")
    return "0" if texte in ("-0", "") else texte


def _entiers(lat: float, lon: float) -> tuple[int, int]:
    return int(round(lat * COMF)), int(round(lon * COMF))


def analyser_caractere(caractere: str) -> tuple[str, str | None, float | None]:
    """« Fl(2) R 6s » → (LITCHR, SIGGRP, période annoncée) ; SIGGRP « (1) » pour un éclat, une occultation ou un éclat
    long isolés (S-57, « Use of the Object Catalogue », attribut SIGGRP), None pour un feu fixe, isophase ou
    scintillant continu, qui n'a pas de groupe (OpenCPN affiche alors « Q » et non « Q() »)."""
    mots = caractere.replace("+", " + ").split()
    periode = None
    if mots and re.fullmatch(r"\d+(\.\d+)?s", mots[-1]):
        periode = float(mots[-1][:-1])
        mots = mots[:-1]
    rythme = "".join(m for m in mots if not re.fullmatch(r"(?:[RGWY]|Bu)+", m))
    groupes = re.findall(r"\(([^)]*)\)", rythme)
    nu = re.sub(r"\([^)]*\)", "", rythme).upper()
    if nu not in RYTHMES:
        raise ErreurCarte(f"caractère de feu non traité : {caractere!r}")
    if nu == "Q+LFL":
        groupe = "".join(f"({g})" for g in groupes) + ("(1)" if len(groupes) == 1 else "")
    elif groupes:
        groupe = f"({groupes[0]})"
    else:
        groupe = "(1)" if nu in ("FL", "LFL", "OC") else None
    return RYTHMES[nu], groupe, periode


class _Constructeur:
    """Assemble la cellule : vecteurs (coordonnées entières) et objets."""

    def __init__(self, zone: Zone, cellule: Cellule, decouper: bool = False) -> None:
        self.zone = zone
        self.cellule = cellule
        self.decouper = decouper                    # J11c : cellule d'une zone à plusieurs cellules
        self.noeuds_par_position: dict[tuple[int, int], int] = {}

    # --- Vecteurs ---
    def wgs84(self, x: np.ndarray, y: np.ndarray) -> list[tuple[int, int]]:
        lat, lon = self.zone.plan.vers_wgs84(np.asarray(y, dtype=float), np.asarray(x, dtype=float))
        return [_entiers(a, b) for a, b in zip(np.atleast_1d(lat), np.atleast_1d(lon))]

    def noeud_isole(self, positions: list[tuple[int, ...]]) -> int:
        self.cellule.noeuds_isoles.append(list(positions))
        return len(self.cellule.noeuds_isoles) - 1

    def noeud_point(self, lat: float, lon: float) -> int:
        """Nœud isolé d'un point (bouée, feu, voyant… partagent le même nœud)."""
        cle = _entiers(lat, lon)
        if cle not in self.noeuds_par_position:
            self.noeuds_par_position[cle] = self.noeud_isole([cle])
        return self.noeuds_par_position[cle]

    def noeud_connecte(self, position: tuple[int, int]) -> int:
        self.cellule.noeuds_connectes.append(position)
        return len(self.cellule.noeuds_connectes) - 1

    def arete(self, debut: int, fin: int, intermediaires: list[tuple[int, int]]) -> int:
        points = [self.cellule.noeuds_connectes[debut]] + intermediaires + [self.cellule.noeuds_connectes[fin]]
        propres = [points[0]] + [p for k, p in enumerate(points[1:], 1) if p != points[k - 1]]
        self.cellule.aretes.append((debut, fin, propres[1:-1] if propres[-1] == points[-1] else propres[1:]))
        return len(self.cellule.aretes) - 1

    def objet(self, classe: str, primitive: int, attributs: dict, **reste) -> int:
        propres = {cle: _latin1(valeur) for cle, valeur in attributs.items() if valeur not in (None, "")}
        self.cellule.objets.append(Objet(classe, primitive, propres, **reste))
        return len(self.cellule.objets) - 1

    def ligne_propre(self, points: list[tuple[int, int]]) -> list[tuple[int, int, int]]:
        """Ligne hors de la partition : deux nœuds connectés, une arête."""
        debut = self.noeud_connecte(points[0])
        fin = self.noeud_connecte(points[-1])
        return [(self.arete(debut, fin, points[1:-1]), 1, 255)]

    def surface_propre(self, points: list[tuple[int, int]]) -> list[tuple[int, int, int]]:
        """Surface hors de la partition : un anneau (une arête bouclée sur son nœud), sens horaire (surface à
        droite)."""
        if points[0] == points[-1]:
            points = points[:-1]
        anneau = np.array([(lon, lat) for lat, lon in points], dtype=float)
        if _aire(anneau) > 0.0:
            points = points[::-1]
        noeud = self.noeud_connecte(points[0])
        return [(self.arete(noeud, noeud, points[1:]), 1, 1)]

    # --- Partition (groupe 1, COALNE, DEPCNT, méta-objets) ---
    def partition(self, part: Partition) -> None:
        graphe = part.graphe
        voisins = graphe.voisins()
        sommets = sorted(voisins)
        positions = dict(zip(sommets, self.wgs84([graphe.x[v] for v in sommets], [graphe.y[v] for v in sommets])))
        noeuds: dict[int, int] = {}
        chaine_de: dict[tuple[int, int], tuple[int, int]] = {}      # demi-arête → (arête S-57, 1 ou 2)
        chaines: list[list[int]] = []

        def parcourir(depart: int, second: int) -> None:
            chaine = [depart, second]
            while len(voisins[chaine[-1]]) == 2 and chaine[-1] not in noeuds:
                a, b = voisins[chaine[-1]]
                chaine.append(b if a == chaine[-2] else a)
            for v in (chaine[0], chaine[-1]):
                if v not in noeuds:
                    noeuds[v] = self.noeud_connecte(positions[v])
            numero = self.arete(noeuds[chaine[0]], noeuds[chaine[-1]], [positions[v] for v in chaine[1:-1]])
            chaines.append(chaine)
            for u, v in zip(chaine, chaine[1:]):
                chaine_de[(u, v)] = (numero, 1)
                chaine_de[(v, u)] = (numero, 2)

        for v in sommets:
            if len(voisins[v]) != 2:
                noeuds[v] = self.noeud_connecte(positions[v])
        for v in sommets:
            if v in noeuds:
                for w in voisins[v]:
                    if (v, w) not in chaine_de:
                        parcourir(v, w)
        for v in sommets:                           # anneaux sans nœud (île isolée, isobathe fermée)
            for w in voisins[v]:
                if (v, w) not in chaine_de:
                    noeuds[v] = self.noeud_connecte(positions[v])
                    parcourir(v, w)

        def bord(cycle: list[tuple[int, int]], usage: int, surface_a_droite: bool) -> list[tuple[int, int, int]]:
            """Arêtes S-57 d'un cycle (face à gauche) ; surface à droite : ordre inversé, demi-arêtes jumelles."""
            sortie = []
            demis = [(v, u) for u, v in reversed(cycle)] if not surface_a_droite else list(cycle)
            for demi in demis:
                numero, sens = chaine_de[demi]
                if not sortie or sortie[-1][0] != numero:
                    sortie.append((numero, sens, usage))
            if len(sortie) > 1 and sortie[0][0] == sortie[-1][0]:
                sortie.pop()
            return sortie

        rectangles_noms = [c.nom for c in self.zone.bathymetrie.chenaux] if self.zone.bathymetrie else []
        complet = self.zone.bathymetrie
        for face in part.faces:
            aretes = bord(face.cycles[0], 1, False)
            for trou in face.cycles[1:]:
                aretes += bord(trou, 2, False)
            genre = face.etiquette
            x, y = face.point
            if genre[0] == "terre":
                nom = next((t.nom for t in self.zone.terres if t.contient(y, x)), "")
                self.objet("LNDARE", 3, {"OBJNAM": nom}, aretes=aretes)
            elif genre[0] == "drg":
                chenal = complet.chenaux[genre[1]]
                profondeur_max = _profondeur_max(self.zone, face) if complet is not None else None
                self.objet("DRGARE", 3, {"OBJNAM": rectangles_noms[genre[1]], "DRVAL1": _reel(chenal.cote),
                                         "DRVAL2": None if profondeur_max is None else _reel(profondeur_max),
                                         "VERDAT": str(VERDAT_ZH)}, aretes=aretes)
            else:
                tranche = genre[1]
                self.objet("DEPARE", 3, {"DRVAL1": _reel(part.niveaux[tranche]),
                                         "DRVAL2": _reel(part.niveaux[tranche + 1])}, aretes=aretes)
        # Lignes : trait de côte (terre à droite) et isobathes (côté profond à droite).
        for chaine in chaines:
            u, v = chaine[0], chaine[1]
            numero, _ = chaine_de[(u, v)]
            a_gauche, a_droite = part.gauche[(u, v)], part.gauche[(v, u)]
            if {a_gauche[0], a_droite[0]} in ({"terre", "drg"}, {"terre", "dep"}):
                self.objet("COALNE", 2, {}, aretes=[(numero, 2 if a_gauche[0] == "terre" else 1, 255)])
            elif a_gauche[0] == "dep" and a_droite[0] == "dep" and abs(a_gauche[1] - a_droite[1]) == 1:
                profond_a_droite = a_droite[1] > a_gauche[1]
                niveau = part.niveaux[max(a_gauche[1], a_droite[1])]
                self.objet("DEPCNT", 2, {"VALDCO": _reel(niveau)},
                           aretes=[(numero, 1 if profond_a_droite else 2, 255)])
        # Couverture : bord de la face infinie, parcouru face extérieure à gauche (couverture à droite).
        couverture = []
        for cycle in part.exterieur:
            couverture += bord(cycle, 1, True)
        informations = "; ".join(self.zone.attributions)
        if MENTION_NAVIGATION.lower() not in informations.lower():
            informations = f"{informations}; {MENTION_NAVIGATION}" if informations else MENTION_NAVIGATION
        self.objet("M_COVR", 3, {"CATCOV": "1"}, aretes=couverture)
        self.objet("M_NPUB", 3, {"INFORM": informations}, aretes=couverture)
        self.objet("M_NSYS", 3, {"MARSYS": "1"}, aretes=couverture)
        # CATZOC 6 : zone de confiance U, données non évaluées (zone synthétique).
        self.objet("M_QUAL", 3, {"CATZOC": "6"}, aretes=couverture)

    # --- Sondes ---
    def sondes(self, part: Partition, generalisation: Generalisation | None = None) -> None:
        zone = self.zone
        if zone.bathymetrie is None:
            return
        pas_sondes, pas_bassins = PAS_SONDES, PAS_SONDES_BASSINS
        pas_serrees, distance_serrees = PAS_SONDES_SERREES, DISTANCE_SONDES_SERREES
        if generalisation is not None:                 # J11c : densité de la cellule
            pas_sondes, pas_bassins = generalisation.pas_sondes, generalisation.pas_sondes_serrees
            pas_serrees, distance_serrees = generalisation.pas_sondes_serrees, generalisation.distance_sondes_serrees
        points = []
        axe_n = np.arange(zone.n_min + 0.5 * pas_sondes, zone.n_max, pas_sondes)
        axe_e = np.arange(zone.e_min + 0.5 * pas_sondes, zone.e_max, pas_sondes)
        N, E = np.meshgrid(axe_n, axe_e, indexing="ij")
        points += list(zip(N.ravel(), E.ravel()))
        for chenal, rectangle in zip(zone.bathymetrie.chenaux, _rectangles_chenaux(zone)):
            if chenal.longueur * chenal.largeur < 1.0e6:
                e0, e1 = rectangle[:, 0].min(), rectangle[:, 0].max()
                n0, n1 = rectangle[:, 1].min(), rectangle[:, 1].max()
                Nb, Eb = np.meshgrid(np.arange(n0 + 0.5 * pas_bassins, n1, pas_bassins),
                                     np.arange(e0 + 0.5 * pas_bassins, e1, pas_bassins), indexing="ij")
                dedans = _dans_polygone(Eb.ravel(), Nb.ravel(), rectangle)
                points += list(zip(Nb.ravel()[dedans], Eb.ravel()[dedans]))
        points += [(p.n, p.e) for p in zone.bathymetrie.plateaux]        # sommets des plateaux
        if isinstance(zone.bathymetrie, BathymetrieGrille) and zone.terres:   # J11 : abords des terres
            Ns, Es = np.meshgrid(np.arange(zone.n_min + 0.5 * pas_serrees, zone.n_max, pas_serrees),
                                 np.arange(zone.e_min + 0.5 * pas_serrees, zone.e_max, pas_serrees),
                                 indexing="ij")
            proches = _pres_des_terres(zone, Ns.ravel(), Es.ravel(), distance_serrees)
            points += list(zip(Ns.ravel()[proches], Es.ravel()[proches]))
        gardes = [(n, e) for n, e in points if zone.dans_emprise(n, e) and not zone.a_terre(n, e)]
        # 0.23.0 : pas de sondes tirées de la grille dans les plans d'eau de port à cote ESTIME : ce ne sont pas des levés.
        for anneau in getattr(self, "sans_sondes", []):
            latlon = np.asarray(anneau, dtype=float)
            nn, ee = zone.plan.vers_plan(latlon[:, 0], latlon[:, 1])
            polygone = np.column_stack((ee, nn))
            gardes = [q for q, dehors in zip(gardes, ~_dans_polygone(np.array([g[1] for g in gardes]),
                                                                    np.array([g[0] for g in gardes]), polygone)) if dehors] if gardes else gardes
        n = np.array([p[0] for p in gardes])
        e = np.array([p[1] for p in gardes])
        cotes = _cotes_zh(zone, n, e)
        decimetres = np.floor(cotes * SOMF + 1e-9).astype(int)       # arrondi par défaut au décimètre
        positions = self.wgs84(e, n)
        sondes = [(lat, lon, int(z)) for (lat, lon), z in zip(positions, decimetres) if z > 0]
        for debut in range(0, len(sondes), SONDES_PAR_OBJET):
            noeud = self.noeud_isole(sondes[debut:debut + SONDES_PAR_OBJET])
            self.objet("SOUNDG", 1, {"VERDAT": str(VERDAT_ZH)}, noeud=noeud)

    # --- Feux, balisage, amers, ouvrages ---
    def feu(self, feu: dict, nom: str, lat: float, lon: float) -> list[int]:
        """Objets LIGHTS d'un feu : un seul sans secteur, un par secteur sinon (J11) ; les valeurs ESTIME du feu
        (`estimees` : portée, hauteur) ne sont pas écrites."""
        # SIGPER : période écrite dans le caractère (texte du Livre des feux) ; aucune pour un feu continu (« Q »).
        litchr, siggrp, periode = analyser_caractere(feu["caractere"])
        estimees = set(feu.get("estimees", []))
        attributs = {"OBJNAM": nom, "COLOUR": COULEURS[feu["couleur"]], "LITCHR": litchr, "SIGGRP": siggrp,
                     "SIGPER": None if periode is None else _reel(periode),
                     "HEIGHT": None if "hauteur" in estimees else _reel(float(feu["hauteur"])),
                     "VALNMR": None if "portee_milles" in estimees else _reel(float(feu["portee_milles"])),
                     "MARSYS": "1"}
        if feu.get("reference"):
            attributs["INFORM"] = f"Livre des feux {feu['reference']}"
        secteurs = feu.get("secteurs", [])
        if not secteurs:
            return [self.objet("LIGHTS", 1, attributs, noeud=self.noeud_point(lat, lon))]
        objets = []
        for secteur in secteurs:
            objets.append(self.objet("LIGHTS", 1, {**attributs, "SECTR1": _reel(float(secteur["debut_deg"])),
                                                   "SECTR2": _reel(float(secteur["fin_deg"])),
                                                   "COLOUR": COULEURS[secteur["couleur"]]},
                                     noeud=self.noeud_point(lat, lon)))
        return objets

    def balisage(self, donnees: dict) -> None:
        for balise in donnees["balises"]:
            classe, marque, voyant = BALISAGE[balise["genre"]]
            marque = dict(marque)
            lat, lon = float(balise["lat"]), float(balise["lon"])
            noeud = self.noeud_point(lat, lon)
            # J11 : marque telle que la décrit la source (forme, couleurs) ; tourelles et pieux en balises fixes.
            forme = balise.get("forme", "")
            if forme in FORMES_BALISES:
                classe = CLASSES_BALISES_FIXES.get(classe, classe)
                marque.pop("BOYSHP", None)
                marque["BCNSHP"] = FORMES_BALISES[forme]
            elif forme in FORMES_BOUEES:
                marque.pop("BCNSHP", None)
                marque["BOYSHP"] = FORMES_BOUEES[forme]
            couleurs = [CODES_COULEURS[c] for c in balise.get("couleurs", "").split(",") if c in CODES_COULEURS]
            if couleurs:
                marque["COLOUR"] = ",".join(couleurs)
                if len(couleurs) == 1:
                    marque.pop("COLPAT", None)
            if balise["genre"] == "speciale" and "categorie" in balise:
                marque["CATSPM"] = CATEGORIES_SPECIALES.get(balise["categorie"])
            esclaves = [self.objet("TOPMAR", 1, dict(voyant), noeud=noeud)]
            if "feu" in balise:
                esclaves += self.feu(balise["feu"], balise["nom"], lat, lon)
            self.objet(classe, 1, {"OBJNAM": balise["nom"], **marque, "MARSYS": "1"}, noeud=noeud, esclaves=esclaves)

    def feux_a_terre(self, donnees: dict) -> None:
        alignes = {nom for a in donnees["alignements"] for nom in (a["avant"], a["arriere"])}
        for feu in donnees["feux"]:
            lat, lon = float(feu["lat"]), float(feu["lon"])
            esclaves = self.feu(feu, feu["nom"], lat, lon)
            if feu["nom"] in alignes:
                # Voyant d'alignement du décor 3D (decor_zone.gd) : panneau blanc à bande verticale rouge.
                esclaves.append(self.objet("DAYMAR", 1, {"TOPSHP": "21", "COLOUR": "1,3,1", "COLPAT": "2"},
                                           noeud=self.noeud_point(lat, lon)))
                catlit = "4,12" if any(a["avant"] == feu["nom"] for a in donnees["alignements"]) else "4,13"
                self.cellule.objets[esclaves[0]].attributs["CATLIT"] = catlit     # 4 alignement, 12 avant, 13 arrière
            self.objet("LNDMRK", 1, {"OBJNAM": feu["nom"], **SUPPORTS.get(feu.get("support", "mat"), {}),
                                     "CONVIS": "1"}, noeud=self.noeud_point(lat, lon), esclaves=esclaves)

    def alignements(self) -> None:
        zone = self.zone
        decor = zone.decor or {}
        feux = {f["nom"]: f for f in decor.get("feux", [])}
        for alignement in decor.get("alignements", []):
            avant, arriere = feux[alignement["avant"]], feux[alignement["arriere"]]
            dn, de = avant["n"] - arriere["n"], avant["e"] - arriere["e"]
            longueur = math.hypot(dn, de)
            un, ue = dn / longueur, de / longueur                     # de l'arrière vers l'avant, vers le large
            bout = (avant["n"] + un * LONGUEUR_ALIGNEMENT, avant["e"] + ue * LONGUEUR_ALIGNEMENT)
            if self.decouper:                          # J11c : cellule, alignement arrêté au bord de son emprise
                if not zone.dans_emprise(avant["n"], avant["e"]):
                    continue
                morceau = _borner_segment((avant["n"], avant["e"]), bout, zone.n_min, zone.n_max, zone.e_min,
                                          zone.e_max)
                if morceau is None or math.dist(morceau[0], morceau[1]) < 1.0:
                    continue
                bout = morceau[1]
            # Point d'entrée dans l'eau : premier point de la ligne, depuis le feu avant, hors des terres (pas de 5 m).
            pas = np.arange(0.0, LONGUEUR_ALIGNEMENT, 5.0)
            eau = next((s for s in pas if not zone.a_terre(avant["n"] + un * s, avant["e"] + ue * s)), 0.0)
            entree = (avant["n"] + un * eau, avant["e"] + ue * eau)
            p_avant, p_entree, p_bout = self.wgs84(np.array([avant["e"], entree[1], bout[1]]),
                                                   np.array([avant["n"], entree[0], bout[0]]))
            n_avant, n_entree, n_bout = (self.noeud_connecte(p) for p in (p_avant, p_entree, p_bout))
            terre = self.arete(n_avant, n_entree, [])
            mer = self.arete(n_entree, n_bout, [])
            orient = _reel(math.degrees(alignement["direction"]) % 360.0)
            # NAVLNE n'a pas d'OBJNAM dans le catalogue (OpenCPN l'écarte) ; le nom reste sur RECTRC.
            self.objet("NAVLNE", 2, {"CATNAV": "3", "ORIENT": orient},
                       aretes=[(terre, 1, 255), (mer, 1, 255)])
            # CATTRK 1 : route fondée sur des marques fixes ; TRAFIC 4 : dans les deux sens.
            self.objet("RECTRC", 2, {"OBJNAM": alignement["nom"], "CATTRK": "1", "ORIENT": orient, "TRAFIC": "4"},
                       aretes=[(mer, 1, 255)])

    def amers(self, donnees: dict) -> None:
        for amer in donnees["amers"]:
            classe, attributs = AMERS.get(amer["genre"], ("LNDMRK", {}))
            base, hauteur = float(amer["base"]), float(amer["hauteur"])
            self.objet(classe, 1, {"OBJNAM": amer["nom"], **attributs, "CONVIS": "1", "HEIGHT": _reel(base + hauteur),
                                   "VERLEN": _reel(hauteur)},
                       noeud=self.noeud_point(float(amer["lat"]), float(amer["lon"])))
        for batiment in donnees["batiments"]:
            points = [_entiers(float(a), float(b)) for a, b in batiment["points"]]
            self.objet("BUISGL", 3, {"OBJNAM": batiment["nom"], "FUNCTN": FONCTIONS_BATIMENTS.get(batiment["genre"]),
                                     "HEIGHT": _reel(float(batiment["base"]) + float(batiment["hauteur"]))},
                       aretes=self.surface_propre(points))

    def ouvrages(self, donnees: dict) -> None:
        for ouvrage in donnees["ouvrages"]:
            points = [_entiers(float(a), float(b)) for a, b in ouvrage["points"]]
            hauteur = _reel(float(ouvrage["base"]) + float(ouvrage["hauteur"]))
            if ouvrage["genre"] == "appontement":          # J11 : appontement flottant
                self.objet("PONTON", 2, {"OBJNAM": ouvrage["nom"]}, aretes=self.ligne_propre(points))
                continue
            if ouvrage["genre"] in ("duc_d_albe", "duc_albe"):
                # CATMOR 1 : duc-d'Albe.
                self.objet("MORFAC", 3, {"OBJNAM": ouvrage["nom"], "CATMOR": "1", "HEIGHT": hauteur},
                           aretes=self.surface_propre(points))
            else:
                self.objet("SLCONS", 2, {"OBJNAM": ouvrage["nom"],
                                         "CATSLC": CATEGORIES_OUVRAGES.get(ouvrage["genre"]), "HEIGHT": hauteur},
                           aretes=self.ligne_propre(points))
        for terre in donnees["terres"]:
            if terre.get("genre") == "jetee":
                points = [_entiers(float(a), float(b)) for a, b in terre["points"]]
                self.objet("SLCONS", 3, {"OBJNAM": terre["nom"], "CATSLC": CATEGORIE_JETEE,
                                         "HEIGHT": _reel(float(terre["altitude"]))}, aretes=self.surface_propre(points))

    def objets_carte(self, donnees: dict) -> None:
        """J11 : objets de la carte seulement (`carte` du paquet : points, lignes et surfaces, classe et attributs
        S-57 tirés de la source)."""
        carte = donnees.get("carte") or {}
        for point in carte.get("points", []):
            self.objet(point["classe"], 1, dict(point.get("attributs", {})),
                       noeud=self.noeud_point(float(point["lat"]), float(point["lon"])))
        for ligne in carte.get("lignes", []):
            points = [_entiers(float(a), float(b)) for a, b in ligne["points"]]
            if len(set(points)) >= 2:
                self.objet(ligne["classe"], 2, dict(ligne.get("attributs", {})), aretes=self.ligne_propre(points))
        for surface in carte.get("surfaces", []):
            anneau = [_entiers(float(a), float(b)) for a, b in surface["anneaux"][0]]
            if len(set(anneau)) >= 3:
                self.objet(surface["classe"], 3, dict(surface.get("attributs", {})),
                           aretes=self.surface_propre(anneau))


def _cotes_zh(zone: Zone, n, e) -> np.ndarray:
    """Cotes de la carte au zéro hydrographique (≥ 0), sans la marée de la zone (J11 : hauteur d'eau = cote + marée)."""
    return np.maximum(zone.bathymetrie.cotes_carte(n, e), 0.0) if zone.bathymetrie is not None else zone.hauteurs_eau(n, e)


def _pres_des_terres(zone: Zone, n: np.ndarray, e: np.ndarray, distance: float) -> np.ndarray:
    """J11 : points à moins de `distance` d'un sommet de terre (hors du bord de l'emprise)."""
    sommets = np.vstack([t.points for t in zone.terres] + [a for t in zone.terres for a in t.trous])
    loin_du_bord = np.minimum.reduce([sommets[:, 0] - zone.n_min, zone.n_max - sommets[:, 0],
                                      sommets[:, 1] - zone.e_min, zone.e_max - sommets[:, 1]]) > 1.0
    sommets = sommets[loin_du_bord]
    resultat = np.zeros(n.shape, dtype=bool)
    if len(sommets) == 0:
        return resultat
    cellule = distance
    grille: dict[tuple[int, int], list[int]] = defaultdict(list)
    for k, (a, b) in enumerate(sommets):
        grille[(int(a // cellule), int(b // cellule))].append(k)
    for k, (a, b) in enumerate(zip(n, e)):
        proches = [s for i in (-1, 0, 1) for j in (-1, 0, 1)
                   for s in grille.get((int(a // cellule) + i, int(b // cellule) + j), ())]
        if proches and float(np.min(np.hypot(sommets[proches, 0] - a, sommets[proches, 1] - b))) <= distance:
            resultat[k] = True
    return resultat


def _profondeur_max(zone: Zone, face: _Face) -> float | None:
    """Cote la plus profonde d'une face (chenaux compris), échantillonnée tous les 25 m."""
    anneau = face.anneaux[0]
    x0, x1 = anneau[:, 0].min(), anneau[:, 0].max()
    y0, y1 = anneau[:, 1].min(), anneau[:, 1].max()
    X, Y = np.meshgrid(np.arange(x0 + 12.5, x1, 25.0), np.arange(y0 + 12.5, y1, 25.0))
    x, y = X.ravel(), Y.ravel()
    dedans = _dans_polygone(x, y, anneau)
    for trou in face.anneaux[1:]:
        dedans &= ~_dans_polygone(x, y, trou)
    if not dedans.any():
        return None
    return math.ceil(float(_cotes_zh(zone, y[dedans], x[dedans]).max()) * SOMF - 1e-9) / SOMF


def nom_cellule(zone: Zone) -> str:
    """Nom de fichier S-57 (8 caractères) : producteur, usage, 5 caractères tirés du nom de la zone."""
    corps = re.sub(r"[^A-Z0-9]", "", zone.nom.upper())[:5].ljust(5, "0")
    return f"{PRODUCTEUR}{USAGE}{corps}"


def construire(zone: Zone, date: str, donnees: dict | None = None) -> Cellule:
    """Cellule complète de la zone (vecteurs et objets), prête à encoder ; `donnees` : zone.toml lu par lire_zone
    (défaut : celui de la zone de la bibliothèque du même nom)."""
    donnees = donnees if donnees is not None else lire_zone(chemin_zone(zone.nom))
    cellule = Cellule(nom_cellule(zone), zone.titre, date)
    constructeur = _Constructeur(zone, cellule)
    part = partition(zone)
    constructeur.partition(part)
    constructeur.sans_sondes = (donnees or {}).get("carte", {}).get("sans_sondes", [])
    constructeur.sondes(part)
    constructeur.balisage(donnees)
    constructeur.feux_a_terre(donnees)
    constructeur.alignements()
    constructeur.amers(donnees)
    constructeur.ouvrages(donnees)
    constructeur.objets_carte(donnees)
    return cellule


# === Plusieurs cellules (J11c) =====================================================================================
@dataclass(frozen=True)
class DefinitionCellule:
    """Une table [[carte.cellules]] de zone.toml, vérifiée ; emprise dans le plan de calcul : rectangle qui contient les
    quatre coins WGS84, borné à l'emprise de la zone."""

    nom: str
    usage: int
    echelle: int
    sud: float
    nord: float
    ouest: float
    est: float
    titre: str
    n_min: float
    n_max: float
    e_min: float
    e_max: float


CLES_DEFINITION = ("nom", "usage", "echelle", "sud", "nord", "ouest", "est", "titre")


def lire_definitions(zone: Zone, definitions: list[dict]) -> list[DefinitionCellule]:
    """Tables [[carte.cellules]] → définitions vérifiées (ErreurCarte sinon) : nom de 8 caractères « CCPXXXXX » dont le
    troisième est l'usage (1 à 6), échelle entière positive, sud < nord, ouest < est, emprise qui recoupe la zone ;
    noms tous différents. Le nom absent est tiré du producteur « XX », de l'usage et du nom de la zone."""
    lues: list[DefinitionCellule] = []
    for rang, brute in enumerate(definitions):
        lieu = f"[[carte.cellules]] n° {rang + 1}"
        if not isinstance(brute, dict):
            raise ErreurCarte(f"{lieu} : table attendue")
        inconnues = sorted(set(brute) - set(CLES_DEFINITION))
        if inconnues:
            raise ErreurCarte(f"{lieu} : clé(s) inconnue(s) {inconnues} (clés permises : {list(CLES_DEFINITION)})")
        try:
            usage = int(brute["usage"])
            echelle = int(brute["echelle"])
            sud, nord = float(brute["sud"]), float(brute["nord"])
            ouest, est = float(brute["ouest"]), float(brute["est"])
        except (KeyError, TypeError, ValueError) as panne:
            raise ErreurCarte(f"{lieu} : usage, echelle, sud, nord, ouest, est attendus ({panne})") from None
        if usage not in USAGES or echelle <= 0 or not (-90.0 <= sud < nord <= 90.0) or not ouest < est:
            raise ErreurCarte(f"{lieu} : usage de 1 à 6, échelle > 0, sud < nord et ouest < est attendus")
        corps = re.sub(r"[^A-Z0-9]", "", zone.nom.upper())[:4].ljust(4, "0")
        nom = str(brute.get("nom", f"{PRODUCTEUR}{usage}{corps}{rang % 10}"))
        if not NOM_CELLULE.fullmatch(nom) or nom[2] != str(usage):
            raise ErreurCarte(f"{lieu} : nom « {nom} » : 8 caractères « CCPXXXXX » (A–Z, 0–9, _), le troisième "
                              f"étant l'usage {usage}")
        if any(d.nom == nom for d in lues):
            raise ErreurCarte(f"{lieu} : nom « {nom} » déjà pris")
        lats = np.array([sud, sud, nord, nord])
        lons = np.array([ouest, est, ouest, est])
        n, e = zone.plan.vers_plan(lats, lons)
        n_min, n_max = max(float(np.min(n)), zone.n_min), min(float(np.max(n)), zone.n_max)
        e_min, e_max = max(float(np.min(e)), zone.e_min), min(float(np.max(e)), zone.e_max)
        if n_max - n_min < 1.0 or e_max - e_min < 1.0:
            raise ErreurCarte(f"{lieu} : « {nom} » hors de l'emprise de la zone")
        lues.append(DefinitionCellule(nom, usage, echelle, sud, nord, ouest, est,
                                      str(brute.get("titre", zone.titre)), n_min, n_max, e_min, e_max))
    return lues


def definitions_zone(chemin: Path) -> list[dict]:
    """Tables [[carte.cellules]] du zone.toml `chemin` (liste vide sans elles)."""
    brut = tomllib.loads(Path(chemin).read_text(encoding="utf-8"))
    carte = brut.get("carte", {})
    return list(carte.get("cellules", [])) if isinstance(carte, dict) else []


def _borner_segment(p: tuple[float, float], q: tuple[float, float], n_min: float, n_max: float, e_min: float,
                    e_max: float) -> tuple[tuple[float, float], tuple[float, float]] | None:
    """Segment (n, e) → (n, e) borné au rectangle (Liang-Barsky) ; None s'il est dehors."""
    t0, t1 = 0.0, 1.0
    dn, de = q[0] - p[0], q[1] - p[1]
    for pente, ecart in ((-dn, p[0] - n_min), (dn, n_max - p[0]), (-de, p[1] - e_min), (de, e_max - p[1])):
        if pente == 0.0:
            if ecart < 0.0:
                return None
            continue
        t = ecart / pente
        if pente < 0.0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
        if t0 > t1:
            return None
    debut = p if t0 == 0.0 else (p[0] + t0 * dn, p[1] + t0 * de)
    fin = q if t1 == 1.0 else (p[0] + t1 * dn, p[1] + t1 * de)
    return debut, fin


class _Decoupe:
    """Découpe au rectangle d'une cellule des objets décrits en WGS84 (points [lat, lon]) : sommets gardés à
    l'identique, sommets nouveaux (sur le bord) repassés en WGS84 depuis le plan de calcul."""

    def __init__(self, zone: Zone, d: DefinitionCellule) -> None:
        self.plan = zone.plan
        self.bornes = (d.n_min, d.n_max, d.e_min, d.e_max)

    def plan_de(self, points: list) -> np.ndarray:
        latlon = np.asarray(points, dtype=float).reshape(-1, 2)
        n, e = self.plan.vers_plan(latlon[:, 0], latlon[:, 1])
        return np.column_stack((np.atleast_1d(n), np.atleast_1d(e)))

    def dedans(self, lat: float, lon: float) -> bool:
        n, e = self.plan.vers_plan(float(lat), float(lon))
        n_min, n_max, e_min, e_max = self.bornes
        return n_min <= float(n) <= n_max and e_min <= float(e) <= e_max

    def _wgs84(self, n: float, e: float) -> list[float]:
        lat, lon = self.plan.vers_wgs84(n, e)
        return [round(float(lat), 9), round(float(lon), 9)]

    def polyligne(self, points: list) -> list[list]:
        """Morceaux de la polyligne dans le rectangle (au moins deux points chacun)."""
        plans = self.plan_de(points)
        morceaux: list[list] = []
        courant: list = []
        for k in range(len(points) - 1):
            p, q = (float(plans[k, 0]), float(plans[k, 1])), (float(plans[k + 1, 0]), float(plans[k + 1, 1]))
            borne = _borner_segment(p, q, *self.bornes)
            if borne is None:
                if len(courant) >= 2:
                    morceaux.append(courant)
                courant = []
                continue
            a, b = borne
            debut = list(points[k]) if a == p else self._wgs84(*a)
            fin = list(points[k + 1]) if b == q else self._wgs84(*b)
            if not courant:
                courant = [debut]
            elif a != p:                                # rentre dans le rectangle : nouveau morceau
                if len(courant) >= 2:
                    morceaux.append(courant)
                courant = [debut]
            courant.append(fin)
            if b != q:                                  # sort du rectangle
                morceaux.append(courant)
                courant = []
        if len(courant) >= 2:
            morceaux.append(courant)
        return morceaux

    def polygone(self, points: list) -> list | None:
        """Anneau découpé au rectangle (Sutherland-Hodgman) ; None s'il ne reste rien."""
        plans = self.plan_de(points)
        sommets = [(float(n), float(e), list(points[k])) for k, (n, e) in enumerate(plans)]
        if len(sommets) > 1 and sommets[0][:2] == sommets[-1][:2]:
            sommets = sommets[:-1]
        n_min, n_max, e_min, e_max = self.bornes
        for axe, borne, signe in ((0, n_min, 1.0), (0, n_max, -1.0), (1, e_min, 1.0), (1, e_max, -1.0)):
            if not sommets:
                return None
            sortie = []
            for k, courant in enumerate(sommets):
                precedent = sommets[k - 1]
                dedans_c = signe * (courant[axe] - borne) >= 0.0
                dedans_p = signe * (precedent[axe] - borne) >= 0.0
                if dedans_c != dedans_p:
                    t = (borne - precedent[axe]) / (courant[axe] - precedent[axe])
                    n = precedent[0] + t * (courant[0] - precedent[0])
                    e = precedent[1] + t * (courant[1] - precedent[1])
                    if axe == 0:
                        n = borne
                    else:
                        e = borne
                    sortie.append((n, e, None))
                if dedans_c:
                    sortie.append(courant)
            sommets = sortie
        if len(sommets) < 3:
            return None
        anneau = [s[2] if s[2] is not None else self._wgs84(s[0], s[1]) for s in sommets]
        if abs(_aire(np.array([(s[1], s[0]) for s in sommets]))) < 1e-3:
            return None
        return anneau


def _garder(classe: str, usage: int) -> bool:
    return usage >= USAGE_MIN_CLASSES.get(classe, 0)


def _donnees_cellule(donnees: dict, zone: Zone, d: DefinitionCellule) -> dict:
    """Éléments de zone.toml (et du paquet) gardés dans la cellule : points dans son emprise, lignes et surfaces
    découpées au rectangle, classes de détail selon l'usage (USAGE_MIN_CLASSES)."""
    coupe = _Decoupe(zone, d)
    sortie = dict(donnees)
    for section in ("balises", "feux"):
        sortie[section] = [x for x in donnees.get(section, []) if coupe.dedans(x["lat"], x["lon"])]
    sortie["amers"] = [x for x in donnees.get("amers", []) if coupe.dedans(x["lat"], x["lon"])
                       and _garder(AMERS.get(x["genre"], ("LNDMRK", {}))[0], d.usage)]
    sortie["batiments"] = []
    for batiment in donnees.get("batiments", []) if _garder("BUISGL", d.usage) else []:
        anneau = coupe.polygone(batiment["points"])
        if anneau is not None:
            sortie["batiments"].append({**batiment, "points": anneau})
    if len(sortie["batiments"]) > MAX_BATIMENTS_CELLULE:    # 0.23.0 : les plus grands (voir la constante)
        sortie["batiments"].sort(key=lambda b: -abs(_aire(np.array(b["points"], dtype=float))))
        del sortie["batiments"][MAX_BATIMENTS_CELLULE:]
    sortie["ouvrages"] = []
    for ouvrage in donnees.get("ouvrages", []):
        if ouvrage["genre"] in ("duc_d_albe", "duc_albe"):
            anneau = coupe.polygone(ouvrage["points"]) if _garder("MORFAC", d.usage) else None
            if anneau is not None:
                sortie["ouvrages"].append({**ouvrage, "points": anneau})
        elif ouvrage["genre"] != "appontement" or _garder("PONTON", d.usage):
            sortie["ouvrages"] += [{**ouvrage, "points": m} for m in coupe.polyligne(ouvrage["points"])]
    sortie["terres"] = []
    for terre in donnees.get("terres", []):
        if terre.get("genre") == "jetee":
            anneau = coupe.polygone(terre["points"])
            if anneau is not None:
                sortie["terres"].append({**terre, "points": anneau})
    carte = donnees.get("carte") or {}
    sortie["carte"] = {
        "points": [x for x in carte.get("points", []) if _garder(x["classe"], d.usage)
                   and coupe.dedans(x["lat"], x["lon"])],
        "lignes": [{**x, "points": m} for x in carte.get("lignes", []) if _garder(x["classe"], d.usage)
                   for m in coupe.polyligne(x["points"])],
        "surfaces": [{**x, "anneaux": [anneau]} for x in carte.get("surfaces", []) if _garder(x["classe"], d.usage)
                     for anneau in [coupe.polygone(x["anneaux"][0])] if anneau is not None],
        "sans_sondes": carte.get("sans_sondes", []),
    }
    return sortie


def _simplifier_anneau(points: np.ndarray, tolerance: float, aire_min: float) -> np.ndarray | None:
    """Anneau (k, 2) simplifié (Douglas-Peucker, fermé implicitement) ; None s'il reste moins de trois sommets ou une
    aire sous `aire_min`."""
    if tolerance > 0.0 and len(points) > 4:
        loin = int(np.argmax(np.hypot(*(points - points[0]).T)))
        if loin > 0:
            premier = _douglas_peucker(points[:loin + 1], tolerance)
            second = _douglas_peucker(np.vstack((points[loin:], points[:1])), tolerance)
            points = np.vstack((premier[:-1], second[:-1]))
    if len(points) < 3 or abs(_aire(points)) < max(aire_min, 1e-6):
        return None
    return points


def _zone_cellule(zone: Zone, d: DefinitionCellule, gen: Generalisation) -> Zone:
    """La zone ramenée à l'emprise de la cellule : terres qui la recoupent seulement, contours généralisés."""
    marge = 1.0
    terres = []
    for terre in zone.terres:
        n0, n1, e0, e1 = terre._boite
        if n1 < d.n_min - marge or n0 > d.n_max + marge or e1 < d.e_min - marge or e0 > d.e_max + marge:
            continue
        if gen.simplification_terres > 0.0 or gen.aire_min > 0.0:
            points = _simplifier_anneau(terre.points, gen.simplification_terres, gen.aire_min)
            if points is None:
                continue
            trous = tuple(a for a in (_simplifier_anneau(t, gen.simplification_terres, gen.aire_min)
                                      for t in terre.trous) if a is not None)
            terre = Terre(terre.nom, points, terre.genre, terre.altitude, trous)
        terres.append(terre)
    return dataclasses.replace(zone, n_min=d.n_min, n_max=d.n_max, e_min=d.e_min, e_max=d.e_max, terres=tuple(terres))


def appliquer_scamin(cellule: Cellule) -> None:
    """Attribut SCAMIN des objets de détail (SCAMIN_FACTEURS × échelle de compilation) ; un feu d'au moins
    PORTEE_FEU_MAJEUR milles, et la marque ou le support qui le porte avec ses autres équipements, n'en ont pas."""
    majeurs: set[int] = set()
    for k, objet in enumerate(cellule.objets):
        equipements = [k] + objet.esclaves
        for e in equipements:
            feu = cellule.objets[e]
            if feu.classe == "LIGHTS" and float(feu.attributs.get("VALNMR", "0") or 0.0) >= PORTEE_FEU_MAJEUR:
                majeurs.update(equipements)
                break
    for k, objet in enumerate(cellule.objets):
        facteur = SCAMIN_FACTEURS.get(objet.classe)
        if facteur is not None and k not in majeurs and "SCAMIN" not in objet.attributs:
            objet.attributs["SCAMIN"] = str(facteur * cellule.echelle)


def cellules(zone: Zone, date: str, donnees: dict | None = None, definitions: list[dict] | None = None
             ) -> list[Cellule]:
    """Cellules de la zone : une par table de `definitions` ([[carte.cellules]] de zone.toml : nom, usage, echelle,
    sud, nord, ouest, est en degrés WGS84, titre), chacune limitée à son emprise et généralisée selon son échelle,
    SCAMIN renseigné ; sans définition, la cellule unique de `construire` (comportement d'avant)."""
    donnees = donnees if donnees is not None else lire_zone(chemin_zone(zone.nom))
    if not definitions:
        return [construire(zone, date, donnees)]
    pas = zone.bathymetrie.pas if isinstance(zone.bathymetrie, BathymetrieGrille) else PAS_GRILLE
    sortie = []
    for d in lire_definitions(zone, definitions):
        gen = generalisation(d.usage, d.echelle, pas)
        sous_zone = _zone_cellule(zone, d, gen)
        cellule = Cellule(d.nom, d.titre, date, usage=d.usage, echelle=d.echelle)
        constructeur = _Constructeur(sous_zone, cellule, decouper=True)
        part = partition(sous_zone, gen)
        constructeur.partition(part)
        constructeur.sans_sondes = (donnees.get("carte") or {}).get("sans_sondes", [])
        constructeur.sondes(part, gen)
        propres = _donnees_cellule(donnees, zone, d)
        constructeur.balisage(propres)
        constructeur.feux_a_terre(propres)
        constructeur.alignements()
        constructeur.amers(propres)
        constructeur.ouvrages(propres)
        constructeur.objets_carte(propres)
        appliquer_scamin(cellule)
        sortie.append(cellule)
    return sortie


def ecrire_cellules(zone: Zone, sortie: Path, date: str | None = None, definitions: list[dict] | None = None,
                    donnees: dict | None = None) -> list[tuple[Path, Cellule]]:
    """Écrit <sortie>/ENC_ROOT/<cellule>.000 pour chaque cellule (`cellules`) ; les anciennes cellules .000 du dossier
    sont retirées (une cellule renommée ne reste pas dans OpenCPN)."""
    date = date or datetime.date.today().strftime("%Y%m%d")
    if not re.fullmatch(r"\d{8}", date):
        raise ErreurCarte(f"date AAAAMMJJ attendue : {date!r}")
    liste = cellules(zone, date, donnees, definitions)
    dossier = Path(sortie) / "ENC_ROOT"
    dossier.mkdir(parents=True, exist_ok=True)
    noms = {f"{c.nom}.000" for c in liste}
    for ancienne in dossier.glob("*.000"):
        if ancienne.name not in noms:
            ancienne.unlink()
    ecrits = []
    for cellule in liste:
        chemin = dossier / f"{cellule.nom}.000"
        chemin.write_bytes(encoder(cellule))
        ecrits.append((chemin, cellule))
    return ecrits


# === Encodage ISO 8211 ============================================================================================
def _definitions() -> list[DefinitionChamp]:
    """Champs S-57 éd. 3.1 utilisés (partie 3, § 7 et annexe A : DDR de référence)."""
    return [
        DefinitionChamp("0001", "ISO/IEC 8211 Record Identifier", (), "(b12)", structure="elementaire",
                        type_donnees="binaire"),
        DefinitionChamp("DSID", "Data set identification field",
                        tuple("RCNM RCID EXPP INTU DSNM EDTN UPDN UADT ISDT STED PRSP PSDN PRED PROF AGEN "
                              "COMT".split()),
                        "(b11,b14,2b11,3A,2A(8),R(4),b11,2A,b11,b12,A)"),
        DefinitionChamp("DSSI", "Data set structure information field",
                        tuple("DSTR AALL NALL NOMR NOCR NOGR NOLR NOIN NOCN NOED NOFA".split()), "(3b11,8b14)",
                        type_donnees="binaire"),
        DefinitionChamp("DSPM", "Data set parameter field",
                        tuple("RCNM RCID HDAT VDAT SDAT CSCL DUNI HUNI PUNI COUN COMF SOMF COMT".split()),
                        "(b11,b14,3b11,b14,4b11,2b14,A)"),
        DefinitionChamp("VRID", "Vector record identifier field", ("RCNM", "RCID", "RVER", "RUIN"),
                        "(b11,b14,b12,b11)", type_donnees="binaire"),
        DefinitionChamp("VRPT", "Vector record pointer field", ("NAME", "ORNT", "USAG", "TOPI", "MASK"),
                        "(B(40),4b11)", repetitif=True, structure="tableau", type_donnees="binaire"),
        DefinitionChamp("SG2D", "2-D coordinate field", ("YCOO", "XCOO"), "(2b24)", repetitif=True,
                        structure="tableau", type_donnees="binaire"),
        DefinitionChamp("SG3D", "3-D coordinate (sounding array) field", ("YCOO", "XCOO", "VE3D"), "(3b24)",
                        repetitif=True, structure="tableau", type_donnees="binaire"),
        DefinitionChamp("FRID", "Feature record identifier field",
                        ("RCNM", "RCID", "PRIM", "GRUP", "OBJL", "RVER", "RUIN"), "(b11,b14,2b11,2b12,b11)",
                        type_donnees="binaire"),
        DefinitionChamp("FOID", "Feature object identifier field", ("AGEN", "FIDN", "FIDS"), "(b12,b14,b12)",
                        type_donnees="binaire"),
        DefinitionChamp("ATTF", "Feature record attribute field", ("ATTL", "ATVL"), "(b12,A)", repetitif=True,
                        structure="tableau"),
        DefinitionChamp("FFPT", "Feature record to feature object pointer field", ("LNAM", "RIND", "COMT"),
                        "(B(64),b11,A)", repetitif=True, structure="tableau"),
        DefinitionChamp("FSPT", "Feature record to spatial record pointer field", ("NAME", "ORNT", "USAG", "MASK"),
                        "(B(40),3b11)", repetitif=True, structure="tableau", type_donnees="binaire"),
    ]


PAIRES = [("0001", "DSID"), ("DSID", "DSSI"), ("0001", "DSPM"), ("0001", "VRID"), ("VRID", "VRPT"),
          ("VRID", "SG2D"), ("VRID", "SG3D"), ("0001", "FRID"), ("FRID", "FOID"), ("FRID", "ATTF"),
          ("FRID", "FFPT"), ("FRID", "FSPT")]
RCNM_NOEUD_ISOLE, RCNM_NOEUD_CONNECTE, RCNM_ARETE, RCNM_OBJET = 110, 120, 130, 100


def _nom(rcnm: int, rcid: int) -> bytes:
    return bytes([rcnm]) + rcid.to_bytes(4, "little")


def _lnam(fidn: int) -> bytes:
    return AGENCE.to_bytes(2, "little") + fidn.to_bytes(4, "little") + (1).to_bytes(2, "little")


def encoder(cellule: Cellule) -> bytes:
    """Fichier .000 de la cellule (édition 1, mise à jour 0)."""
    definitions = _definitions()
    par_etiquette = {d.etiquette: d for d in definitions}
    sortie = bytearray(ecrire_ddr(definitions, PAIRES))
    numero = 0

    def dr(champs: list[tuple[str, object]]) -> None:
        nonlocal numero
        numero += 1
        sortie.extend(ecrire_dr(par_etiquette, [("0001", numero)] + champs))

    metas = sum(1 for o in cellule.objets if o.classe in METAS)
    dsid = (10, 1, 1, cellule.usage, f"{cellule.nom}.000", "1", "0", cellule.date, cellule.date, "03.1", 1,
            "ENC", "2.0", 1, AGENCE, cellule.titre)
    # DSTR 2 chain-node ; AALL 1 (ISO 8859-1) ; NALL 0 (aucun champ NATF).
    dssi = (2, 1, 0, metas, 0, len(cellule.objets) - metas, 0, len(cellule.noeuds_isoles),
            len(cellule.noeuds_connectes), len(cellule.aretes), 0)
    dr([("DSID", dsid), ("DSSI", dssi)])
    # HDAT 2 : WGS 84 ; DUNI, HUNI, PUNI 1 : mètres ; COUN 1 : latitude et longitude.
    dr([("DSPM", (20, 1, 2, VERDAT_ZH, VERDAT_ZH, cellule.echelle, 1, 1, 1, 1, COMF, SOMF, ""))])
    for k, positions in enumerate(cellule.noeuds_isoles, 1):
        champs: list[tuple[str, object]] = [("VRID", (RCNM_NOEUD_ISOLE, k, 1, 1))]
        if len(positions[0]) == 3:
            champs.append(("SG3D", [(lat, lon, sonde) for lat, lon, sonde in positions]))
        else:
            champs.append(("SG2D", [(lat, lon) for lat, lon in positions]))
        dr(champs)
    for k, (lat, lon) in enumerate(cellule.noeuds_connectes, 1):
        dr([("VRID", (RCNM_NOEUD_CONNECTE, k, 1, 1)), ("SG2D", [(lat, lon)])])
    for k, (debut, fin, intermediaires) in enumerate(cellule.aretes, 1):
        # VRPT : nœud de début (TOPI 1) puis de fin (TOPI 2) ; ORNT, USAG, MASK sans objet (255).
        champs = [("VRID", (RCNM_ARETE, k, 1, 1)),
                  ("VRPT", [(_nom(RCNM_NOEUD_CONNECTE, debut + 1), 255, 255, 1, 255),
                            (_nom(RCNM_NOEUD_CONNECTE, fin + 1), 255, 255, 2, 255)])]
        if intermediaires:
            champs.append(("SG2D", list(intermediaires)))
        dr(champs)
    for k, objet in enumerate(cellule.objets, 1):
        champs = [("FRID", (RCNM_OBJET, k, objet.primitive if objet.primitive in (1, 2, 3) else 255, objet.groupe,
                            CODES_CLASSES[objet.classe], 1, 1)),
                  ("FOID", (AGENCE, k, 1))]
        if objet.attributs:
            champs.append(("ATTF", [(CODES_ATTRIBUTS[cle], valeur) for cle, valeur in objet.attributs.items()]))
        if objet.esclaves:
            # RIND 2 : l'objet désigné est esclave (équipement porté par la marque ou le support).
            champs.append(("FFPT", [(_lnam(e + 1), 2, "") for e in objet.esclaves]))
        if objet.noeud is not None:
            champs.append(("FSPT", [(_nom(RCNM_NOEUD_ISOLE, objet.noeud + 1), 255, 255, 255)]))
        elif objet.aretes:
            champs.append(("FSPT", [(_nom(RCNM_ARETE, a + 1), sens, usage, 255) for a, sens, usage in objet.aretes]))
        dr(champs)
    return bytes(sortie)


def ecrire(zone: Zone, sortie: Path, date: str | None = None) -> tuple[Path, Cellule]:
    """Écrit <sortie>/ENC_ROOT/<cellule>.000 ; rend son chemin et la cellule."""
    date = date or datetime.date.today().strftime("%Y%m%d")
    if not re.fullmatch(r"\d{8}", date):
        raise ErreurCarte(f"date AAAAMMJJ attendue : {date!r}")
    cellule = construire(zone, date)
    dossier = Path(sortie) / "ENC_ROOT"
    dossier.mkdir(parents=True, exist_ok=True)
    chemin = dossier / f"{cellule.nom}.000"
    chemin.write_bytes(encoder(cellule))
    return chemin, cellule


def dossier_par_defaut(nom_zone: str) -> Path:
    """Paquet local de la zone (hors git, § 7.1) : bibliotheque/zones/<zone>/paquet/ecdis."""
    return chemin_zone(nom_zone).parent / "paquet" / "ecdis"


# === Lecture (essais) =============================================================================================
@dataclass
class ObjetLu:
    classe: str
    primitive: int
    groupe: int
    attributs: dict[str, str]
    fidn: int
    geometrie: list                   # point : [(lat, lon[, sonde])] ; ligne : [[(lat, lon), …]] ; surface : anneaux
    usages: list[int] = field(default_factory=list)
    esclaves: list[int] = field(default_factory=list)


def lire_cellule(octets: bytes) -> dict:
    """Fichier .000 → {"dsid", "dssi", "dspm", "objets": [ObjetLu]} ; coordonnées en degrés, sondes en m."""
    _, enregistrements = lire(octets)
    codes_classes = dict(CLASSES_CATALOGUE)
    codes_attributs = {code: acronyme for code, (acronyme, _) in ATTRIBUTS_CATALOGUE.items()}
    sortie: dict = {"objets": []}
    noeuds: dict[tuple[int, int], list] = {}
    aretes: dict[int, tuple] = {}
    bruts = []
    comf, somf = COMF, SOMF
    for enregistrement in enregistrements:
        if enregistrement.champ("DSID"):
            sortie["dsid"] = enregistrement.champ("DSID")[0]
            sortie["dssi"] = enregistrement.champ("DSSI")[0]
        elif enregistrement.champ("DSPM"):
            sortie["dspm"] = enregistrement.champ("DSPM")[0]
            comf, somf = sortie["dspm"]["COMF"], sortie["dspm"]["SOMF"]
        elif enregistrement.champ("VRID"):
            vrid = enregistrement.champ("VRID")[0]
            rcnm, rcid = vrid["RCNM"], vrid["RCID"]
            if rcnm == RCNM_ARETE:
                bouts = {p["TOPI"]: (p["NAME"][0], int.from_bytes(p["NAME"][1:], "little"))
                         for p in enregistrement.champ("VRPT")}
                points = [(p["YCOO"] / comf, p["XCOO"] / comf) for p in (enregistrement.champ("SG2D") or [])]
                aretes[rcid] = (bouts[1], bouts[2], points)
            else:
                if enregistrement.champ("SG3D"):
                    noeuds[(rcnm, rcid)] = [(p["YCOO"] / comf, p["XCOO"] / comf, p["VE3D"] / somf)
                                            for p in enregistrement.champ("SG3D")]
                else:
                    noeuds[(rcnm, rcid)] = [(p["YCOO"] / comf, p["XCOO"] / comf)
                                            for p in enregistrement.champ("SG2D")]
        elif enregistrement.champ("FRID"):
            bruts.append(enregistrement)
    lnam_vers_rang = {}
    for rang, enregistrement in enumerate(bruts):
        foid = enregistrement.champ("FOID")[0]
        lnam_vers_rang[(foid["AGEN"], foid["FIDN"], foid["FIDS"])] = rang

    def points_arete(rcid: int, sens: int) -> list[tuple[float, float]]:
        debut, fin, milieu = aretes[rcid]
        points = [noeuds[debut][0][:2]] + milieu + [noeuds[fin][0][:2]]
        return points if sens != 2 else points[::-1]

    for enregistrement in bruts:
        frid = enregistrement.champ("FRID")[0]
        attributs = {codes_attributs.get(a["ATTL"], str(a["ATTL"])): a["ATVL"]
                     for a in (enregistrement.champ("ATTF") or [])}
        fspt = enregistrement.champ("FSPT") or []
        geometrie, usages = [], []
        if frid["PRIM"] == 1 and fspt:
            nom = fspt[0]["NAME"]
            geometrie = noeuds[(nom[0], int.from_bytes(nom[1:], "little"))]
        elif frid["PRIM"] in (2, 3):
            courant: list = []
            for pointeur in fspt:
                points = points_arete(int.from_bytes(pointeur["NAME"][1:], "little"), pointeur["ORNT"])
                if courant and courant[-1] == points[0]:
                    courant += points[1:]
                else:
                    if courant:
                        geometrie.append(courant)
                    courant = list(points)
                    usages.append(pointeur["USAG"])
                if frid["PRIM"] == 3 and len(courant) > 1 and courant[0] == courant[-1]:
                    geometrie.append(courant)
                    courant = []
            if courant:
                geometrie.append(courant)
        esclaves = []
        for pointeur in enregistrement.champ("FFPT") or []:
            lnam = pointeur["LNAM"]
            esclaves.append(lnam_vers_rang[(int.from_bytes(lnam[0:2], "little"), int.from_bytes(lnam[2:6], "little"),
                                            int.from_bytes(lnam[6:8], "little"))])
        sortie["objets"].append(ObjetLu(codes_classes.get(frid["OBJL"], str(frid["OBJL"])), frid["PRIM"],
                                        frid["GRUP"], attributs, enregistrement.champ("FOID")[0]["FIDN"], geometrie,
                                        usages, esclaves))
    return sortie


# === Ligne de commande ============================================================================================
def main(arguments: list[str] | None = None) -> int:
    analyseur = argparse.ArgumentParser(prog="python -m pytheas.outils.carte_s57",
                                        description="Écrit la cellule ENC S-57 (.000) d'une zone pour OpenCPN.")
    analyseur.add_argument("--zone", default="essai", help="zone de la bibliothèque (défaut : essai)")
    analyseur.add_argument("--sortie", type=Path, default=None,
                           help="dossier où écrire ENC_ROOT/ (défaut : bibliotheque/zones/<zone>/paquet/ecdis)")
    analyseur.add_argument("--date", default=None, help="date d'édition AAAAMMJJ (défaut : aujourd'hui)")
    args = analyseur.parse_args(arguments)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # console Windows (cp1252)
    zone = charger_zone(args.zone)
    definitions = definitions_zone(chemin_zone(args.zone)) if Path(chemin_zone(args.zone)).is_file() else []
    if definitions:                                    # J11c : cellules de [[carte.cellules]]
        ecrits = ecrire_cellules(zone, args.sortie or dossier_par_defaut(zone.nom), args.date, definitions)
    else:
        ecrits = [ecrire(zone, args.sortie or dossier_par_defaut(zone.nom), args.date)]
    for chemin, cellule in ecrits:
        print(f"Cellule S-57 écrite : {chemin} ({chemin.stat().st_size} octets, usage {cellule.usage}, "
              f"1:{cellule.echelle})")
        print(f"  {len(cellule.noeuds_isoles)} nœuds isolés, {len(cellule.noeuds_connectes)} nœuds connectés, "
              f"{len(cellule.aretes)} arêtes, {len(cellule.objets)} objets")
        for classe, nombre in cellule.compter().items():
            print(f"  {classe:7s} {nombre}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

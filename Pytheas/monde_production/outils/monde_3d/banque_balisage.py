# ETDEL © 2026 — banque 3D, balisage AISM région A : table des modèles, production par Blender, catalogue, contrôle
"""Premiers éléments de la banque 3D (docs/30_monde.md, § 7.9.3, § 7.9.4, § 7.9.6) : le balisage AISM région A.

    python -m outils.monde_3d.banque_balisage

1. Table (ici) : chaque modèle est une forme de révolution, des troncs de cône empilés sur l'axe et peints en aplats,
   avec la classe et les attributs S-57 qu'il représente.
2. Construction (banque_balisage_blender.py, Blender en arrière-plan) : banque/balisage/<identifiant>.glb, puis la
   planche de contrôle build/apercus/banque/balisage.png.
3. Catalogue (§ 7.9.4) : banque/catalogue.json, une entrée par modèle ; les entrées des autres catégories sont gardées.
4. Contrôle (ici, bibliothèque standard) : les .glb sont relus et comparés au catalogue ; arrêt à la première anomalie.

Charte (§ 7.9.3) : 1 unité = 1 m ; bouée : origine à la flottaison, dans l'axe (elle suit le niveau d'eau, § 7.6.6) ;
perche, pieu et tourelle : origine au pied ; voyant : origine au pied de sa hampe. Aucune texture : six matériaux unis,
« balisage_<couleur> », les mêmes dans tous les fichiers. Une marque fixe à fût haut (perche, pieu, tourelle à
bandes ou grise) porte ses bandes en haut ; sa bande du bas se prolonge jusqu'au pied, qui s'enfonce dans le support,
ou dans l'eau, jusqu'à ce que le sommet soit à sa cote (donnees_moteur.py) : « visible », au catalogue, est la hauteur
laissée hors du support quand ni feu coté ni hauteur du maître ne la fixe. Dans chaque .glb : « corps », sa collision simplifiée
« collision-colonly » et, sur un support, deux nœuds vides dans l'axe : « voyant » au sommet, où se pose la hampe
du voyant, et « feu », où le poste pose la lumière. Un voyant n'a ni collision ni nœud.
Rien n'est retouché à la main : on corrige cette table, puis on relance. Ce module ne lit que la bibliothèque
standard : Blender l'importe pour y prendre la table.

Sources :
- [AISM] AISM, Système de balisage maritime, région A : formes, couleurs et voyants de chaque marque.
- [G1094] AISM, Guideline 1094, Daymarks for aids to navigation, éd. 2.0, juin 2016 : couleurs (§ 5.3, table 3),
  bandes (§ 8.1.4, § 8.1.5), proportions des voyants (§ 8.1.8.2, figure 30), exemples chiffrés (§ 8.5).
  https://www.iala.int/product/g1094/
- [ATLANTIC] Sealite, Purchase Specifications for a 2600mm diameter Ocean Buoy (ATLANTIC-2600), V2, 2012.
  https://www.sealite.com/wp-content/uploads/2018/04/ATLANTIC-2600_Purchase-Specifications_V2_2012.docx
- [TRIDENT] Sealite, Purchase Specifications for a 3000mm diameter Ocean Buoy with Polyethylene Tower Assembly
  (TRIDENT-3000), V1, 2012. https://www.sealite.com/wp-content/uploads/2017/12/ (même nom de fichier, .docx)
- [VPU500] Arctia, Coastal Buoy VPU500, fiche technique (bouée espar).
  https://www.arctia.fi/media/dokumentit/poijuesitteet/coastal-buoy_vpu500.pdf
- [CONQUET] Région Bretagne, Inventaire du patrimoine, dossier IA29133697, « Le chenal d'entrée du port du Conquet :
  tourelles de la Louve, des Renards et de la grande Vinotière », 2023.
  http://patrimoine.bzh/gertrude-diffusion/dossier/IA29133697
- [RAL] Wikipedia, List of RAL colours : approximation sRGB de chaque teinte RAL Classic.
  https://en.wikipedia.org/wiki/List_of_RAL_colours
Pages lues le 10/11/2026.
- [PUB114] NGA, Pub. 114, List of Lights, 2026 August Edition, n° 1128 (Greenwich), 8932 (Sandettie), 1224 (Varne) :
  « Red hull, light tower amidships ».
- [OSM] OpenStreetMap, nœud 1445191917 (Greenwich Lightvessel), seamark:light:height = 12 (extrait osm_overpass_manche du
  20/11/2026, ODbL 1.0).
- [LV21] National Historic Ships UK, registre n° 2330, Light Vessel 21 (Varne, Philip & Son, 1963, Trinity House) :
  « 133.00 feet (40.57m) » de long, « 26.50 feet (8.08m) » de large, « 12.50 feet (3.81m) » de creux.
  https://nationalhistoricships.org.uk/register/2330/light-vessel-21-varne (lue le 26/11/2026). Les pages de Trinity
  House des bateaux-feux de Greenwich et de Sandettie (trinityhouse.co.uk/lighthouses-and-lightvessels/
  greenwich-lightvessel et sandettie-lightvessel, lues le 26/11/2026) ne donnent aucune dimension.
"""

import json
import math
import struct
import subprocess
import tomllib
from pathlib import Path

from outils.chemins import BANQUE, BUILD, CONFIG, RACINE

DOSSIER = BANQUE / "balisage"
CATALOGUE = BANQUE / "catalogue.json"
PLANCHE = BUILD / "apercus" / "banque" / "balisage.png"
VUE_COQUE = BUILD / "apercus" / "banque" / "bateau_feu.png"   # vue à part du bateau-feu, trop grand pour la planche
# Blender à la version figée de la machine de référence (§ 7.11.2), dans _SIMU\outils\blender.
BLENDER = (next(p for p in RACINE.parents if (p / "outils" / "blender").is_dir()) / "outils" / "blender"
           / "blender-{}-windows-x64".format(tomllib.loads(
               (CONFIG / "machine_reference.toml").read_text(encoding="utf-8"))["outils"]["blender"]) / "blender.exe")

# Couleurs ordinaires des marques, [G1094] table 3 (recommandation AISM E-108) : RAL 9016, 9017, 3028, 6037, 1023.
# ESTIME : leur approximation sRGB, sur 255, relevée dans [RAL] ; une teinte RAL ne se définit pas en sRGB.
PALETTE = {"blanc": (241, 240, 234), "noir": (42, 41, 42), "rouge": (201, 43, 38), "vert": (0, 140, 39),
           "jaune": (247, 181, 0)}
# Gris (COLOUR 7) : maçonnerie ou béton nu d'une marque fixe, hors des couleurs de l'AISM. ESTIME, sans source : milieu
# du blanc et du noir de la palette.
PALETTE["gris"] = tuple((b + n) // 2 for b, n in zip(PALETTE["blanc"], PALETTE["noir"]))
COLOUR = {"blanc": 1, "noir": 2, "rouge": 3, "vert": 4, "jaune": 6, "gris": 7}   # attribut COLOUR, S-57 éd. 3.1

# ESTIME, à fixer avec les budgets de la banque (§ 7.9.3) : facettes d'un tour. Multiple de 4, pour que la boîte
# englobante soit le diamètre exact, et de 6, pour les bandes verticales de la marque d'eaux saines.
PANS = 24
PANS_COLLISION = 8   # ESTIME : la collision est le prisme droit inscrit dans le cylindre englobant du modèle

# --- Bouée de chenal, pour les latérales cylindrique et conique.
D_CHENAL = 2.6                 # m : « 2.6 meter float diameter » [ATLANTIC]
FRANC_BORD_CHENAL = 0.78       # m : « nominal freeboard of 780mm » [ATLANTIC]
TIRANT_CHENAL = 0.69           # m : « nominal draft of 690mm » [ATLANTIC]
SOMMET_CHENAL = 4.12 - 0.69    # m sur l'eau : « the Standard Model shall be 4120mm » [ATLANTIC] ; ESTIME : cette
                               # hauteur est comptée du dessous du flotteur, d'où le tirant d'eau retranché
D_MARQUE_LATERALE = 1.6        # m : diamètre de la marque de jour d'une latérale, [G1094] § 8.5.1 ; pour la conique,
                               # c'est le diamètre moyen du cône ([G1094] § 8.5.2), qui part du diamètre du flotteur
# --- Bouée-tonneau (BOYSHP 6, « barrel (tun) »), coffre d'amarrage (MORFAC CATMOR 7) : aucune dimension ni couleur au
# SHOM (FR000009934100003 : BOYSHP 6, CATMOR 7 seuls), rien de lisible sur la BD ORTHO 20 cm à 100 m autour du point.
# ESTIME : flotteur et franc-bord de la bouée de chenal [ATLANTIC], en tonneau debout (révolution, comme les autres
# bouées), fonds rétrécis à D_FOND_TONNEAU ; jaune, teinte de la marque spéciale, sans source (question ouverte).
D_FOND_TONNEAU = 2.0           # m. ESTIME, sans source : bouge du tonneau de 0,3 m au rayon
# --- Bouée charpente, pour les cardinales, le danger isolé, les eaux saines et la marque spéciale.
D_CHARPENTE = 3.0              # m : coque de 3 m, [G1094] § 8.5.4 (cardinale Sud vue à 1,5 M) et [TRIDENT]
FRANC_BORD_CHARPENTE = 1.24    # m : « nominal freeboard of 1240mm » [TRIDENT]
TIRANT_CHARPENTE = 1.945       # m : « nominal draft of 1945mm » [TRIDENT]
D_MARQUE_CHARPENTE = 1.2       # m : diamètre des bandes, [G1094] § 8.5.4
H_MARQUE_CHARPENTE = 4.8       # m : marque de jour de deux bandes de 2,4 m, [G1094] § 8.5.4 ; trois bandes s'y
                               # partagent la même hauteur, toutes de même taille ([G1094] § 8.1.4)
# --- Bouée espar.
D_ESPAR = 0.5                  # m : « Diameter 500 mm » [VPU500]
TIRANT_ESPAR = 4.8             # m : « Draft 4.8 m » [VPU500]
SOMMET_ESPAR = 7.4 - 4.8       # m sur l'eau : « Overall length 7.4 m » moins le tirant d'eau [VPU500]
# --- Marques fixes.
H_TOURELLE = 6.0               # m : tourelles de la Louve et des Renards, « 6 m de haut » [CONQUET]
D_TOURELLE = (3.0, 2.4)        # m, au pied et au sommet. ESTIME : le dossier ne donne pas de diamètre ; moitié de la
                               # hauteur au pied, fruit de 5 % (maçonnerie de moellon)
H_PERCHE, D_PERCHE = 8.0, 0.2  # m. ESTIME, sans source : tube d'acier, et hauteur qu'il laisse hors du sol
# --- Marques fixes à fût haut (perche, pieu, tourelle à bandes) : le sommet se cale à sa cote en enfonçant le pied.
H_FUT = 23.0                   # m. ESTIME : assez pour que le pied reste sous les plus basses mers même si la marque
                               # est dans l'eau, à côté de son support : au Havre, le plus haut foyer sur balise est
                               # à 18,04 m sur le niveau moyen (feux des musoirs, SHOM) et le zéro hydrographique à
                               # −4,79 m, soit 22,6 m sous la lanterne
D_PIEU = 0.6                   # m. ESTIME, sans source : pieu tubulaire d'acier, trois fois le tube de la perche
MARQUE_FUT = 3.0               # m : haut d'une perche ou d'un pieu peint en bandes, et hauteur laissée visible.
                               # ESTIME : VERLEN = 3 m des balises sur pieu LHV-BCNLAT-0006 et 0009 du maître du
                               # Havre (SHOM, Balisage maritime), seules petites balises dont la hauteur est donnée
FRUIT_TOURELLE = (D_TOURELLE[0] - D_TOURELLE[1]) / H_TOURELLE   # m de diamètre par mètre : le fruit de la tourelle
# --- Voyants, [G1094] § 8.1.8.2 et figure 30 : tout se compte en X, largeur du voyant.
X = 0.25 * D_CHARPENTE         # m : 25 % du diamètre de la coque, [G1094] § 8.5.4 ; une seule taille pour tous
LIBRE = 0.6 * X                # espace libre sous le voyant : c'est la hampe, et la place de la lanterne
H_CONE = 0.9 * X               # hauteur d'un cône de base X
H_CYLINDRE = 1.25 * X          # hauteur du cylindre de diamètre X (1,25 X à 1,5 X)
ECART = 0.5 * X                # entre les deux cônes d'une cardinale, entre les deux sphères du danger isolé
BRAS_CROIX = 0.15 * X          # largeur d'un bras de la croix de Saint-André, inscrite dans un carré de côté X
D_HAMPE = 0.06                 # m. ESTIME, sans source : tube qui porte le voyant
TOLE_CROIX = 0.02              # m. ESTIME, sans source : épaisseur des plaques croisées de la croix ([G1094] § 5.1.3)
FEU = 0.5 * LIBRE              # m au-dessus du sommet du support. ESTIME : plan focal de la lanterne à mi-hauteur de
                               # l'espace libre que le voyant laisse sous lui
# --- Bateau-feu (LITVES) : coque rouge, tour de feu au milieu [PUB114] ; modèle simple, coque en boîte.
LONGUEUR_COQUE, LARGEUR_COQUE = 40.57, 8.08   # m : longueur hors tout et largeur de [LV21], bateau-feu de Trinity
                               # House ; ESTIME : appliquées aux bateaux-feux de la Pub 114, dont Trinity House ne
                               # publie pas la coque
TIRANT_COQUE = 3.81            # m. [LV21] : 12,5 ft, tirant d'eau de LV 21 (registre National Historic Ships n° 2330, où il
                               # est libellé « Depth ») et de LV 18 (« Draught 12.5 ft ») ; certitude moyenne
FRANC_BORD_COQUE = 2.1         # m. ESTIME : creux moulé 5,94 m (19 ft 6 in, LV 22, même gabarit, transposé à la classe) −
                               # tirant d'eau 3,81 m (12,5 ft, registre National Historic Ships LV 21 n° 2330 ; LV 18 :
                               # Draught 12.5 ft) ; certitude moyenne (.claude/taches/journal/recherche_franc_bord_lv21.md)
FOYER_COQUE = 12.0             # m sur l'eau : hauteur du feu de Greenwich, lu sur [OSM] (seamark:light:height = 12)
H_LANTERNE, D_LANTERNE = 1.0, 1.0   # m. ESTIME, sans source : lanterne centrée sur le foyer
D_TOUR = 1.2                   # m. ESTIME, sans source : tour pleine, du pont au pied de la lanterne
# --- Feu flottant (LITFLT) de Calshot Spit : catamaran d'acier, superstructure d'aluminium de 6,5 m, rouge [OSM], modèle
# simple, coque en boîte (le catamaran n'est pas détaillé).
# [CALSHOT] Maritime Journal, « Calshot Spit Light Float receives a new lease of life » : « steel catamaran », superstructure
#   d'aluminium de 6,5 m de haut (Hydrosphere), feu Vega VLB-36 ; https://www.maritimejournal.com/news101/navaids/617645.article
#   (lue le 01/12/2026). Aucune source publique trouvée pour les dimensions de la coque.
# [OSM2] OpenStreetMap, nœud 672436720 (Calshot Spit) : seamark:light_float:colour = red, seamark:light:colour = white,
#   seamark:light:height = 12, voyant cylindrique rouge ; non retenus : la hauteur de 12 m (celle de Greenwich, ligne
#   identique, contredite par la superstructure de 6,5 m de [CALSHOT]) et le voyant (non modélisé).
LONGUEUR_FLOTTANT, LARGEUR_FLOTTANT = 10.0, 5.0   # m. ESTIME, sans source : ordre de grandeur d'un catamaran de baie
                               # portant une superstructure de 6,5 m ; à remplacer par une mesure de la coque
TIRANT_FLOTTANT, FRANC_BORD_FLOTTANT = 1.0, 1.0   # m. ESTIME, sans source : coque basse de catamaran, même méthode
H_SUPERSTRUCTURE = 6.5         # m, du pont au sommet de la lanterne. [CALSHOT]
FOYER_FLOTTANT = FRANC_BORD_FLOTTANT + H_SUPERSTRUCTURE - H_LANTERNE / 2   # m sur l'eau. ESTIME : plan focal au
                               # centre d'une lanterne qui coiffe la superstructure ([CALSHOT] ne donne pas la hauteur du feu)
D_MAT_FLOTTANT = 0.8           # m. ESTIME, sans source : superstructure en tour pleine, du pont au pied de la lanterne

SOURCES = {
    "chenal": "flotteur et hauteur : Sealite ATLANTIC-2600, Purchase Specifications V2 (2012) ; marque de jour : "
              "AISM G1094 éd. 2.0, § 8.5.1 et 8.5.2",
    "charpente": "coque et bandes : AISM G1094 éd. 2.0, § 8.1.4 et 8.5.4 ; franc-bord et tirant d'eau : Sealite "
                 "TRIDENT-3000, Purchase Specifications V1 (2012)",
    "espar": "Arctia, Coastal Buoy VPU500, fiche technique",
    "tonneau": "SHOM, Balisage maritime (20260617), FR000009934100003 : BOYSHP 6, CATMOR 7 ; ESTIME : flotteur, "
               "franc-bord et tirant d'eau de Sealite ATLANTIC-2600 (2012), fonds de 2,0 m, jaune sans source",
    "perche": "ESTIME, sans source : tube de 0,20 m, 8 m hors du sol, fût de 23 m à pied enfoncé ; bandes sur les "
              "3 m du haut",
    "pieu": "ESTIME : tube de 0,60 m, fût de 23 m à pied enfoncé ; bandes sur les 3 m du haut (VERLEN des balises "
            "sur pieu du maître du Havre, SHOM)",
    "tourelle": "hauteur : Région Bretagne, Inventaire du patrimoine, dossier IA29133697 (tourelles de la Louve et "
                "des Renards, 6 m) ; diamètres ESTIME ; à bandes ou grise : fût de 23 m au même fruit, pied enfoncé, "
                "bandes sur les 6 m du haut, ESTIME",
    "voyant": "AISM G1094 éd. 2.0, § 8.1.8.2 et figure 30, X = 0,75 m (§ 8.5.4)",
    "flottant": "Maritime Journal, Calshot Spit Light Float receives a new lease of life (catamaran d'acier, "
                "superstructure d'aluminium de 6,5 m) ; couleur : OpenStreetMap, nœud 672436720 ; dimensions de la "
                "coque, franc-bord, tirant d'eau, tour et lanterne ESTIME, sans source",
    "bateau": "NGA Pub. 114 (2026), « Red hull, light tower amidships » ; foyer à 12 m : OSM, Greenwich Lightvessel ; "
              "coque 40,57 × 8,08 m et creux 3,81 m : LV 21 de Trinity House, registre National Historic Ships n° 2330 "
              "(https://nationalhistoricships.org.uk/register/2330/light-vessel-21-varne) ; tirant d'eau 3,2 m, "
              "tour et lanterne ESTIME",
}


def tronc(diametre_bas: float, diametre_haut: float, z_bas: float, z_haut: float, couleur) -> tuple:
    """Tronc de cône dans l'axe : (rayon bas, rayon haut, cote basse, cote haute, couleur). La couleur est un nom de
    la palette, ou un couple de noms pour six bandes verticales alternées de 60° ([G1094] § 8.1.5)."""
    return (diametre_bas / 2, diametre_haut / 2, z_bas, z_haut, couleur)


def bandes(diametre: float, z_bas: float, z_haut: float, couleurs: tuple) -> list[tuple]:
    """Cylindre en bandes horizontales de même hauteur, couleurs données de haut en bas, comme dans COLOUR."""
    pas = (z_haut - z_bas) / len(couleurs)
    return [tronc(diametre, diametre, z_bas + k * pas, z_bas + (k + 1) * pas, c)
            for k, c in enumerate(reversed(couleurs))]


def charpente(couleurs: tuple) -> list[tuple]:
    """Coque, de la couleur de la bande du bas, et marque de jour cylindrique en bandes égales."""
    return [tronc(D_CHARPENTE, D_CHARPENTE, -TIRANT_CHARPENTE, FRANC_BORD_CHARPENTE, couleurs[-1]),
            *bandes(D_MARQUE_CHARPENTE, FRANC_BORD_CHARPENTE, FRANC_BORD_CHARPENTE + H_MARQUE_CHARPENTE, couleurs)]


def fut(d_sommet: float, fruit: float, hauteur: float, marque: float, couleurs: tuple) -> list[tuple]:
    """Fût d'une marque fixe, du pied au sommet, qui s'élargit de `fruit` par mètre vers le bas : les `marque` mètres
    du haut en bandes égales ([G1094] § 8.1.4), couleurs de haut en bas ; la bande du bas se prolonge jusqu'au pied."""
    cotes = [0.0, *(hauteur - marque * k / len(couleurs) for k in range(len(couleurs) - 1, -1, -1))]
    return [tronc(d_sommet + fruit * (hauteur - bas), d_sommet + fruit * (hauteur - haut), bas, haut, c)
            for bas, haut, c in zip(cotes, cotes[1:], reversed(couleurs))]


def hampe(z_bas: float, z_haut: float, c) -> tuple:
    return tronc(D_HAMPE, D_HAMPE, z_bas, z_haut, c)


def cone(z_bas: float, pointe_en_haut: bool, c) -> tuple:
    return tronc(X, 0.0, z_bas, z_bas + H_CONE, c) if pointe_en_haut else tronc(0.0, X, z_bas, z_bas + H_CONE, c)


def sphere(z_bas: float, c) -> list[tuple]:
    """Sphère de diamètre X en six tranches."""
    # arrondi : sin(π) doit rendre un rayon nul aux pôles, et sin(π/2) le rayon exact à l'équateur
    paralleles = [(X * round(math.sin(math.pi * k / 6), 9), z_bas + X / 2 * (1 - math.cos(math.pi * k / 6)))
                  for k in range(7)]
    return [tronc(d_bas, d_haut, z, z_haut, c) for (d_bas, z), (d_haut, z_haut) in zip(paralleles, paralleles[1:])]


def deux(bas: list[tuple], haut, c) -> list[tuple]:
    """Hampe, premier élément posé à LIBRE, hampe sur ECART, second élément construit par haut(cote)."""
    z = bas[-1][3] + ECART
    return [hampe(0.0, LIBRE, c), *bas, hampe(bas[-1][3], z, c), *haut(z)]


# Troncs de chaque forme, de bas en haut, pour des couleurs données de haut en bas.
FORMES = {
    "chenal_cylindrique": lambda c: [
        tronc(D_CHENAL, D_CHENAL, -TIRANT_CHENAL, FRANC_BORD_CHENAL, c[0]),
        tronc(D_MARQUE_LATERALE, D_MARQUE_LATERALE, FRANC_BORD_CHENAL, SOMMET_CHENAL, c[0])],
    "chenal_conique": lambda c: [
        tronc(D_CHENAL, D_CHENAL, -TIRANT_CHENAL, FRANC_BORD_CHENAL, c[0]),
        tronc(D_CHENAL, 2 * D_MARQUE_LATERALE - D_CHENAL, FRANC_BORD_CHENAL, SOMMET_CHENAL, c[0])],
    "espar": lambda c: [tronc(D_ESPAR, D_ESPAR, -TIRANT_ESPAR, SOMMET_ESPAR, c[0])],
    "tonneau": lambda c: [
        tronc(D_FOND_TONNEAU, D_CHENAL, -TIRANT_CHENAL, (FRANC_BORD_CHENAL - TIRANT_CHENAL) / 2, c[0]),
        tronc(D_CHENAL, D_FOND_TONNEAU, (FRANC_BORD_CHENAL - TIRANT_CHENAL) / 2, FRANC_BORD_CHENAL, c[0])],
    "charpente": charpente,
    "charpente_rayee": lambda c: charpente((c,)),   # bandes verticales, sur la coque comme sur la marque de jour
    "perche": lambda c: fut(D_PERCHE, 0.0, H_FUT, MARQUE_FUT, c),
    "pieu": lambda c: fut(D_PIEU, 0.0, H_FUT, MARQUE_FUT, c),
    "tourelle": lambda c: [tronc(*D_TOURELLE, 0.0, H_TOURELLE, c[0])],
    "tourelle_haute": lambda c: fut(D_TOURELLE[1], FRUIT_TOURELLE, H_FUT, H_TOURELLE, c),
    "voyant_cylindre": lambda c: [hampe(0.0, LIBRE, c[0]), tronc(X, X, LIBRE, LIBRE + H_CYLINDRE, c[0])],
    "voyant_cone": lambda c: [hampe(0.0, LIBRE, c[0]), cone(LIBRE, True, c[0])],
    "voyant_cones_nord": lambda c: deux([cone(LIBRE, True, c[0])], lambda z: [cone(z, True, c[0])], c[0]),
    "voyant_cones_est": lambda c: deux([cone(LIBRE, False, c[0])], lambda z: [cone(z, True, c[0])], c[0]),
    "voyant_cones_sud": lambda c: deux([cone(LIBRE, False, c[0])], lambda z: [cone(z, False, c[0])], c[0]),
    "voyant_cones_ouest": lambda c: deux([cone(LIBRE, True, c[0])], lambda z: [cone(z, False, c[0])], c[0]),
    "voyant_sphere": lambda c: [hampe(0.0, LIBRE, c[0]), *sphere(LIBRE, c[0])],
    "voyant_2_spheres": lambda c: deux(sphere(LIBRE, c[0]), lambda z: sphere(z, c[0]), c[0]),
    "voyant_croix": lambda c: [hampe(0.0, LIBRE + X / 2, c[0])],   # la hampe porte la croix par son centre
    # bateau-feu : la tour et sa lanterne (blanche, ESTIME : vitrage), sur le pont de la coque (COQUES)
    "bateau_feu": lambda c: [tronc(D_TOUR, D_TOUR, FRANC_BORD_COQUE, FOYER_COQUE - H_LANTERNE / 2, c[0]),
                             tronc(D_LANTERNE, D_LANTERNE, FOYER_COQUE - H_LANTERNE / 2, FOYER_COQUE + H_LANTERNE / 2,
                                   "blanc")],
    # feu flottant : la superstructure puis sa lanterne (blanche, ESTIME : vitrage), sur le pont de la coque (COQUES)
    "flottant_feu": lambda c: [tronc(D_MAT_FLOTTANT, D_MAT_FLOTTANT, FRANC_BORD_FLOTTANT, FOYER_FLOTTANT - H_LANTERNE / 2, c[0]),
                               tronc(D_LANTERNE, D_LANTERNE, FOYER_FLOTTANT - H_LANTERNE / 2,
                                     FOYER_FLOTTANT + H_LANTERNE / 2, "blanc")],
}
# Croix de Saint-André, seule pièce qui n'est pas de révolution : (cote basse, côté du carré, bras, tôle).
CROIX = {"voyant_croix": (LIBRE, X, BRAS_CROIX, TOLE_CROIX)}
# Coque en boîte, seconde pièce qui n'est pas de révolution : (longueur, largeur, tirant d'eau, franc-bord), longueur
# sur l'axe Z du .glb (« longueur » du catalogue), de la couleur de la marque.
COQUES = {"bateau_feu": (LONGUEUR_COQUE, LARGEUR_COQUE, TIRANT_COQUE, FRANC_BORD_COQUE),
          "flottant_feu": (LONGUEUR_FLOTTANT, LARGEUR_FLOTTANT, TIRANT_FLOTTANT, FRANC_BORD_FLOTTANT)}
FOYERS = {"bateau_feu": FOYER_COQUE, "flottant_feu": FOYER_FLOTTANT}   # nœud « feu » des modèles à coque
# Hauteur laissée hors du support par une marque à pied enfoncé ; les autres formes sont posées entières.
VISIBLE = {"perche": H_PERCHE, "pieu": MARQUE_FUT, "tourelle_haute": H_TOURELLE}

# Identifiant, forme, couleurs de haut en bas, voyant que l'AISM donne à la marque (pour la planche), classe S-57 et
# attributs S-57 représentés ; COLOUR, tiré des couleurs, s'y ajoute. BOYSHP : 1 conique, 2 cylindrique, 4 charpente,
# 5 espar ; BCNSHP : 1 perche, 3 tourelle, 5 pieu ; CATLAM : 1 bâbord, 2 tribord ; CATCAM : 1 N, 2 E, 3 S, 4 O ; COLPAT :
# 1 bandes horizontales, 2 verticales ; TOPSHP : 1 cône pointe en haut, 3 sphère, 4 deux sphères, 5 cylindre,
# 7 croix de Saint-André, 10 deux cônes opposés par la pointe, 11 par la base, 13 pointes en haut, 14 en bas.
TABLE = (
    ("bouee_laterale_babord_cylindrique", "chenal_cylindrique", ("rouge",), "voyant_lateral_babord",
     "BOYLAT", {"BOYSHP": 2, "CATLAM": 1}),
    ("bouee_laterale_tribord_conique", "chenal_conique", ("vert",), "voyant_lateral_tribord",
     "BOYLAT", {"BOYSHP": 1, "CATLAM": 2}),
    ("bouee_laterale_babord_espar", "espar", ("rouge",), "voyant_lateral_babord",
     "BOYLAT", {"BOYSHP": 5, "CATLAM": 1}),
    ("bouee_laterale_tribord_espar", "espar", ("vert",), "voyant_lateral_tribord",
     "BOYLAT", {"BOYSHP": 5, "CATLAM": 2}),
    ("bouee_laterale_babord_charpente", "charpente", ("rouge",), "voyant_lateral_babord",
     "BOYLAT", {"BOYSHP": 4, "CATLAM": 1}),
    ("bouee_laterale_tribord_charpente", "charpente", ("vert",), "voyant_lateral_tribord",
     "BOYLAT", {"BOYSHP": 4, "CATLAM": 2}),
    ("bouee_cardinale_nord", "charpente", ("noir", "jaune"), "voyant_cardinal_nord",
     "BOYCAR", {"BOYSHP": 4, "CATCAM": 1, "COLPAT": "1"}),
    ("bouee_cardinale_est", "charpente", ("noir", "jaune", "noir"), "voyant_cardinal_est",
     "BOYCAR", {"BOYSHP": 4, "CATCAM": 2, "COLPAT": "1"}),
    ("bouee_cardinale_sud", "charpente", ("jaune", "noir"), "voyant_cardinal_sud",
     "BOYCAR", {"BOYSHP": 4, "CATCAM": 3, "COLPAT": "1"}),
    ("bouee_cardinale_ouest", "charpente", ("jaune", "noir", "jaune"), "voyant_cardinal_ouest",
     "BOYCAR", {"BOYSHP": 4, "CATCAM": 4, "COLPAT": "1"}),
    ("bouee_danger_isole", "charpente", ("noir", "rouge", "noir"), "voyant_danger_isole",
     "BOYISD", {"BOYSHP": 4, "COLPAT": "1"}),
    ("bouee_eaux_saines", "charpente_rayee", ("rouge", "blanc"), "voyant_eaux_saines",
     "BOYSAW", {"BOYSHP": 4, "COLPAT": "2"}),
    ("bouee_marque_speciale", "charpente", ("jaune",), "voyant_marque_speciale", "BOYSPP", {"BOYSHP": 4}),
    ("bouee_marque_speciale_conique", "chenal_conique", ("jaune",), "voyant_marque_speciale",
     "BOYSPP", {"BOYSHP": 1}),
    ("perche_laterale_babord", "perche", ("rouge",), "voyant_lateral_babord", "BCNLAT", {"BCNSHP": 1, "CATLAM": 1}),
    ("perche_laterale_tribord", "perche", ("vert",), "voyant_lateral_tribord", "BCNLAT", {"BCNSHP": 1, "CATLAM": 2}),
    ("tourelle_laterale_babord", "tourelle", ("rouge",), "voyant_lateral_babord",
     "BCNLAT", {"BCNSHP": 3, "CATLAM": 1}),
    ("tourelle_laterale_tribord", "tourelle", ("vert",), "voyant_lateral_tribord",
     "BCNLAT", {"BCNSHP": 3, "CATLAM": 2}),
    # Marques fixes du maître du Havre (étape 6) : balise blanche à sommet rouge ou vert (bandes horizontales,
    # COLPAT 1), balises sur pieu, cardinale Ouest sur duc-d'Albe, tourelle grise d'une marque spéciale.
    ("perche_laterale_babord_bandes", "perche", ("rouge", "blanc"), "voyant_lateral_babord",
     "BCNLAT", {"BCNSHP": 1, "CATLAM": 1, "COLPAT": "1"}),
    ("perche_laterale_tribord_bandes", "perche", ("vert", "blanc"), "voyant_lateral_tribord",
     "BCNLAT", {"BCNSHP": 1, "CATLAM": 2, "COLPAT": "1"}),
    ("pieu_lateral_babord", "pieu", ("rouge",), "voyant_lateral_babord", "BCNLAT", {"BCNSHP": 5, "CATLAM": 1}),
    ("pieu_lateral_tribord", "pieu", ("vert",), "voyant_lateral_tribord", "BCNLAT", {"BCNSHP": 5, "CATLAM": 2}),
    ("pieu_lateral_babord_bandes", "pieu", ("rouge", "blanc"), "voyant_lateral_babord",
     "BCNLAT", {"BCNSHP": 5, "CATLAM": 1, "COLPAT": "1"}),
    ("pieu_lateral_tribord_bandes", "pieu", ("vert", "blanc"), "voyant_lateral_tribord",
     "BCNLAT", {"BCNSHP": 5, "CATLAM": 2, "COLPAT": "1"}),
    ("pieu_cardinal_ouest", "pieu", ("jaune", "noir", "jaune"), "voyant_cardinal_ouest",
     "BCNCAR", {"BCNSHP": 5, "CATCAM": 4, "COLPAT": "1"}),
    ("tourelle_laterale_babord_bandes", "tourelle_haute", ("rouge", "blanc"), "voyant_lateral_babord",
     "BCNLAT", {"BCNSHP": 3, "CATLAM": 1, "COLPAT": "1"}),
    ("tourelle_laterale_tribord_bandes", "tourelle_haute", ("vert", "blanc"), "voyant_lateral_tribord",
     "BCNLAT", {"BCNSHP": 3, "CATLAM": 2, "COLPAT": "1"}),
    ("tourelle_speciale", "tourelle_haute", ("gris",), "voyant_marque_speciale", "BCNSPP", {"BCNSHP": 3}),
    ("voyant_lateral_babord", "voyant_cylindre", ("rouge",), None, "TOPMAR", {"TOPSHP": 5}),
    ("voyant_lateral_tribord", "voyant_cone", ("vert",), None, "TOPMAR", {"TOPSHP": 1}),
    ("voyant_cardinal_nord", "voyant_cones_nord", ("noir",), None, "TOPMAR", {"TOPSHP": 13}),
    ("voyant_cardinal_est", "voyant_cones_est", ("noir",), None, "TOPMAR", {"TOPSHP": 11}),
    ("voyant_cardinal_sud", "voyant_cones_sud", ("noir",), None, "TOPMAR", {"TOPSHP": 14}),
    ("voyant_cardinal_ouest", "voyant_cones_ouest", ("noir",), None, "TOPMAR", {"TOPSHP": 10}),
    ("voyant_danger_isole", "voyant_2_spheres", ("noir",), None, "TOPMAR", {"TOPSHP": 4}),
    ("voyant_eaux_saines", "voyant_sphere", ("rouge",), None, "TOPMAR", {"TOPSHP": 3}),
    ("voyant_marque_speciale", "voyant_croix", ("jaune",), None, "TOPMAR", {"TOPSHP": 7}),
    # bateau-feu des bases (Greenwich, Sandettie, Varne : Pub. 114), sans voyant
    ("bateau_feu", "bateau_feu", ("rouge",), None, "LITVES", {}),
    # feu flottant de Calshot Spit (LITFLT, OSM 672436720), rouge
    ("flottant_feu", "flottant_feu", ("rouge",), None, "LITFLT", {}),
    # coffre d'amarrage en tonneau (question 79, RPJ-MORFAC-0029) ; COLOUR None : non représenté, le SHOM n'en donne pas
    ("bouee_tonneau", "tonneau", ("jaune",), None, "MORFAC", {"BOYSHP": 6, "CATMOR": 7, "COLOUR": None}),
)
# Règle de placement et classe radar (§ 7.9.4) par famille, premier mot de l'identifiant. Radar : une bouée porte
# un réflecteur ([ATLANTIC], [TRIDENT], [VPU500]) ; perche et pieu en acier ; tourelle maçonnée ([CONQUET]).
FAMILLES = {"bouee": ("niveau_eau", "metal"), "perche": ("sol_ou_dessus_du_support", "metal"),
            "pieu": ("sol_ou_dessus_du_support", "metal"),
            "tourelle": ("sol_ou_dessus_du_support", "beton"), "voyant": ("noeud_voyant_du_support", "metal"),
            "bateau": ("niveau_eau", "metal"),
            "flottant": ("niveau_eau", "metal")}


def modeles() -> dict[str, dict]:
    """{identifiant: modèle}, tiré de TABLE : ce que Blender construit (troncs, croix) et l'entrée du catalogue."""
    sortie = {}
    for identifiant, forme, couleurs, voyant, classe, attributs in TABLE:
        troncs, croix, coque = FORMES[forme](couleurs), CROIX.get(forme), COQUES.get(forme)
        sommet = max([t[3] for t in troncs] + ([croix[0] + croix[1]] if croix else []))
        largeur = max([2 * max(t[:2]) for t in troncs] + ([croix[1]] if croix else []))
        longueur, largeur, bas = (coque[0], coque[1], -coque[2]) if coque else (largeur, largeur, troncs[0][2])
        famille = identifiant.split("_")[0]
        support = famille != "voyant"
        sortie[identifiant] = {
            "troncs": troncs, "croix": croix, "coque": coque and (*coque, couleurs[0]), "voyant": voyant,
            "catalogue": {
                "famille": famille,
                "categorie": "balisage",
                "dimensions": {"largeur": round(largeur, 3), "longueur": round(longueur, 3),
                               "hauteur": round(sommet, 3), "enfoncement": round(0.0 - bas, 3),
                               "visible": round(VISIBLE.get(forme, sommet), 3)},
                "variantes": [],
                "collision": "collision-colonly" if support else None,
                "noeuds": {"feu": FOYERS[forme]} if coque else
                          {"voyant": round(sommet, 3), "feu": round(sommet + FEU, 3)} if support else {},
                "classe_radar": FAMILLES[famille][1],
                "s57": {"classe": classe,   # un attribut que TABLE met à None n'est pas représenté
                        "attributs": {a: v for a, v in {**attributs, "COLOUR": ",".join(
                            str(COLOUR[c]) for c in couleurs)}.items() if attributs.get(a, v) is not None}},
                "placement": FAMILLES[famille][0],
                "provenance": "modélisé de zéro par outils/monde_3d/banque_balisage.py",
                "source": ("" if coque else "AISM, Système de balisage maritime, région A ; ")
                          + SOURCES[forme.split("_")[0]],
                "licence": "production ETDEL, aucun élément tiers",
                "chemin": f"balisage/{identifiant}.glb",
            }}
    return sortie


def lire_glb(chemin: Path) -> tuple[dict, dict[str, dict]]:
    """Relit l'en-tête JSON d'un .glb : le document glTF et ses nœuds par nom. Un nœud à maillage reçoit « boite »
    (minimum puis maximum de ses sommets, en X, Y = haut, Z), « triangles » et « materiaux »."""
    octets = chemin.read_bytes()
    magie, _, longueur, taille_json = struct.unpack_from("<4sIII", octets)
    assert magie == b"glTF" and longueur == len(octets), f"{chemin} : pas un .glb entier"
    gltf, noeuds = json.loads(octets[20:20 + taille_json]), {}
    for noeud in gltf["nodes"]:
        if "mesh" in noeud:
            primitives = gltf["meshes"][noeud["mesh"]]["primitives"]
            sommets = [gltf["accessors"][p["attributes"]["POSITION"]] for p in primitives]
            noeud["boite"] = [borne(s[cle][k] for s in sommets) for cle, borne in (("min", min), ("max", max))
                              for k in range(3)]
            noeud["triangles"] = sum(gltf["accessors"][p["indices"]]["count"] for p in primitives) // 3
            noeud["materiaux"] = {gltf["materials"][p["material"]]["name"] for p in primitives if "material" in p}
        noeuds[noeud["name"]] = noeud
    return gltf, noeuds


def controler() -> None:
    """Relit chaque .glb du catalogue et arrête à la première anomalie."""
    from outils.monde_3d import banque_choisir   # ici seulement : Blender importe ce module sans le catalogue

    def proche(a, b) -> bool:
        return len(a) == len(b) and all(abs(x - y) < 1e-3 for x, y in zip(a, b))   # au millimètre

    catalogue = {i: e for i, e in json.loads(CATALOGUE.read_text(encoding="utf-8")).items()
                 if e["categorie"] == "balisage"}
    assert list(catalogue) == sorted(m for m in modeles()), "catalogue : il manque un modèle de la table, ou un de trop"
    assert sorted(p.stem for p in DOSSIER.iterdir()) == list(catalogue), f"{DOSSIER} : un fichier par entrée, pas plus"
    for identifiant, e in catalogue.items():
        def ok(condition, libelle: str) -> None:
            if not condition:
                raise AssertionError(f"{identifiant} : {libelle}")

        chemin, d, flottant = BANQUE / e["chemin"], e["dimensions"], e["placement"] == "niveau_eau"
        ok(chemin.is_file() and chemin.stem == identifiant, "fichier absent")
        ok(chemin.name.isascii() and chemin.name.replace("_", "").replace(".", "").isalnum(), "nom de fichier")
        gltf, noeuds = lire_glb(chemin)
        ok("images" not in gltf and "textures" not in gltf, "image ou texture embarquée")
        ok(not any({"rotation", "scale", "matrix"} & set(n) for n in noeuds.values()), "nœud tourné ou agrandi")
        corps = noeuds.get("corps")
        ok(corps and "translation" not in corps, "corps absent, ou déplacé de l'origine")
        boite = [-d["largeur"] / 2, -d["enfoncement"], -d["longueur"] / 2, d["largeur"] / 2, d["hauteur"],
                 d["longueur"] / 2]
        ok(proche(corps["boite"], boite), f"boîte englobante {corps['boite']}, dimensions du catalogue {boite}")
        # origine : dans l'axe par la boîte ci-dessus ; à la flottaison (de la matière dessus et dessous) ou au pied
        ok(d["hauteur"] > 0 and (d["enfoncement"] > 0 if flottant else d["enfoncement"] == 0),
           "origine ni à la flottaison d'une bouée, ni au pied d'une marque fixe ou d'un voyant")
        ok(corps["triangles"] == e["triangles"], f"{corps['triangles']} triangles, {e['triangles']} au catalogue")
        ok(corps["materiaux"] and corps["materiaux"] <= {"balisage_" + c for c in PALETTE}, "matériau hors palette")
        collision = noeuds.get("collision-colonly")
        if e["collision"]:
            ok(collision and "translation" not in collision and proche(collision.get("boite", []), boite),
               "collision absente, ou d'une autre boîte que le modèle")
        else:
            ok(collision is None, "collision inattendue")
        for nom in ("feu", "voyant"):
            if nom in e["noeuds"]:
                ok(nom in noeuds and "mesh" not in noeuds[nom]
                   and proche(noeuds[nom].get("translation", [0.0, 0.0, 0.0]), [0.0, e["noeuds"][nom], 0.0]),
                   f"nœud « {nom} » absent, ou ailleurs que dans l'axe à {e['noeuds'][nom]} m")
            else:
                ok(nom not in noeuds, f"nœud « {nom} » inattendu")
        ok(banque_choisir.choisir(e["s57"]["classe"], e["s57"]["attributs"]) == identifiant,
           "ses attributs S-57 ne le choisissent pas")
        print(f"  ok : {identifiant:34} {d['largeur']:5.2f} x {d['hauteur']:5.2f} m, enfoncement "
              f"{d['enfoncement']:5.3f} m, {corps['triangles']:4} triangles"
              + (f", feu à {e['noeuds']['feu']:.3f} m, collision" if e["noeuds"] else ""))
    print(f"  {len(catalogue)} modèles conformes au catalogue : fichier, boîte englobante, origine, matériaux de la "
          "palette sans texture, collision et nœuds des supports, triangles, choix par les attributs S-57")


def main() -> None:
    DOSSIER.mkdir(parents=True, exist_ok=True)
    PLANCHE.parent.mkdir(parents=True, exist_ok=True)
    for ancien in DOSSIER.glob("*.glb"):   # sorties de ce script : un modèle retiré de la table ne reste pas
        ancien.unlink()
    blender = subprocess.run(
        [str(BLENDER), "--background", "--factory-startup", "--python-exit-code", "1",
         "--python", str(Path(__file__).with_name("banque_balisage_blender.py"))],
        capture_output=True, text=True, encoding="utf-8")
    if blender.returncode:
        raise SystemExit(blender.stdout + blender.stderr + "\nBlender a échoué")
    triangles = dict(ligne[3:].split() for ligne in blender.stdout.splitlines() if ligne.startswith(">> "))
    catalogue = json.loads(CATALOGUE.read_text(encoding="utf-8")) if CATALOGUE.exists() else {}
    catalogue = {i: e for i, e in catalogue.items() if e["categorie"] != "balisage"}
    catalogue.update({i: {**m["catalogue"], "triangles": int(triangles[i])} for i, m in modeles().items()})
    CATALOGUE.write_text(json.dumps(dict(sorted(catalogue.items())), ensure_ascii=False, indent=1) + "\n",
                         encoding="utf-8")
    print(f"Banque, balisage : {len(triangles)} modèles dans {DOSSIER}, catalogue {CATALOGUE}")
    print(f"Planche de contrôle : {PLANCHE}")
    print("Contrôle des .glb relus :")
    controler()


if __name__ == "__main__":
    main()

# ETDEL © 2026 — banque 3D, remarquables neufs du Havre modélisés de zéro par script, à valider sur planche
"""Remarquables du Havre modélisés de zéro (docs/30_monde.md, § 7.9.1, § 7.9.3, § 7.9.4 ; demandes d'ETDEL du
17/11/2026 et du 18/11/2026), hors de la banque tant qu'ETDEL ne les a pas validés sur planche :

    python -m outils.monde_3d.banque_remarquables_neufs [noms]

écrit tous les modèles (MODELES) et ne fait les planches que des modèles nommés (tous sans nom), chacune dans le
dossier de captures de son modèle (monde_muma_ensm, monde_modeles_horizon).
- muma_le_havre : musée d'art moderne André Malraux, boulevard Clemenceau, à l'entrée du port ;
- ensm_le_havre : École nationale supérieure maritime, 10 quai Frissard ;
- ligne d'horizon (18/11/2026) : tour Horizon 360°, siège CMA CGM, siège d'Haropa Port, Docks Vauban, cathédrale
  Notre-Dame, Cloche des Dockers, terminal croisières, usine Siemens Gamesa (blocs, plus bas) ;
- bâtiments notables vus de l'eau (19/11/2026) : immeuble à gradins de la digue Nord ; CCI Seine Estuaire, Novotel,
  Docks Océane, hôtel Homberg, gare, tour Elithis, Bains des Docks, muséum (planches dans monde_modeles_notables).
  Lot 3 : tour Alta, campus EM Normandie, immeubles à gradins de la pointe Paul Vatine, hangars 21 et 26 ; reprises de
  la Cloche des Dockers (dôme), des façades de CMA CGM et de Siemens Gamesa, de la teinte du terminal croisières.

Chaque modèle est fait de volumes simples tirés des emprises de la BD TOPO (bâtiment, cleabs ci-dessous), montés aux
cotes écrites ici, chacune avec sa source : hauteurs du MNS du LiDAR HD, sol du MNT du LiDAR HD, ramenés au niveau moyen
comme la fiche le_havre ([niveaux].nm_ign69). Couleurs des toits mesurées à chaque passe sur la BD ORTHO (médiane, comme
outils/monde_3d/banque_bati.py) ; façades en images dessinées ici (aplats), jamais photographiées ; ce qui est dessiné
d'après l'aspect regardé (photos publiques, regardées seulement) est marqué ESTIME. Écriture du .glb par bati.glb.
Charte (§ 7.9.3) : 1 unité = 1 m ; origine au sol, au centre (centroïde) de l'emprise principale de la BD TOPO, qui sera
le point du maître ; grand axe sur X, façade principale vers −Z, cap à part (x3d_cap, relèvement vrai) ; murs de 0 au
toit, jupe « jupe_beton » de JUPE_M m sous le pied ; nœud « corps » et collision en boîte « collision-colonly ».
Seconde passe (17/11/2026, « oui, affine ») : MuMa en verrière sous le paralume ajouré, débordant au bout Nord-Ouest,
aile basse blanche, « Le Signal » en lentille évidée ; ENSM en résille sombre à fentes, socle vitré, biseau sur le quai.

Sorties : build/banque_neufs/<nom>.glb, <nom>.json (ce qu'il faudra au maître), catalogue_ajouts.json (entrées au format
de banque/catalogue.json, non fusionnées) ; planches (banque_remarquables_neufs_blender.py, Blender en arrière-plan)
dans _SIMU/captures/<dossier du modèle>/. Contrôles par assert : emprise (Hausdorff), sommet et hauteurs contre le MNS,
parts d'emprise ôtées au sol, nœuds, bornes, deux passes aux mêmes octets.
"""

import hashlib
import io
import json
import struct
import subprocess
import sys
import tomllib
from pathlib import Path

import numpy as np
import shapely
from PIL import Image, ImageDraw

from outils.chemins import BUILD, CONFIG, RACINE, SOURCES
from outils.monde_3d import bati, generer
from outils.monde_3d.banque_balisage import lire_glb
from outils.monde_3d.banque_remarquables import video
from outils.monde_s57 import squelette
from pytheas.commun import geo

SORTIE = BUILD / "banque_neufs"
PLANCHES = next(p for p in RACINE.parents if (p / "captures").is_dir()) / "captures" / "monde_muma_ensm"
TELE = SOURCES / "telechargements"
# IGN, BD TOPO, thème bâtiment, extrait du 03/11/2026 (ign_decor_baie_de_seine, Licence Ouverte 2.0) : dalle de 2 km
# qui porte chaque emprise (source.toml, boîtes).
BDTOPO = TELE / "ign_decor_baie_de_seine" / "bdtopo" / "batiment"
# IGN, LiDAR HD, MNS et MNT au pas de 1 m, extrait du port_2000 (Licence Ouverte 2.0) : seul extrait de zone qui couvre
# les deux bâtiments (celui de le_havre s'arrête à 0,1191° E, l'ENSM est à 0,1223° E) ; aucun téléchargement.
LIDAR = TELE / "ign_lidar_hd_port_2000"
ORTHO = TELE / "ign_decor_baie_de_seine"   # IGN, BD ORTHO, dalles de 2 km, maille d'environ 1 m (fiche le_havre)
PAS_MNS, PAS_ORTHO = 0.5, 1.0   # m : lecture du MNS (rééchantillonné, bilinéaire) et de la BD ORTHO (comme banque_bati)
MARGE = 1.0      # m : retrait dans une emprise pour une mesure (bords, recalage) ; ESTIME, comme banque_bati.MARGE
NIVEAUX = tomllib.loads((CONFIG / "zones" / "le_havre.toml").read_text(encoding="utf-8"))["niveaux"]
NM_IGN69, PM95 = NIVEAUX["nm_ign69"], NIVEAUX["pm95"]   # cote NM = altitude IGN69 − nm_ign69 (fiche le_havre)
JUPE_M = 8.0     # m : jupe sous le pied, comme 9 des 10 remarquables de la banque (catalogue, charte.jupe_m)
JUPE_COULEUR = [0.45, 0.44, 0.41, 1.0]   # facteur linéaire du matériau « jupe_beton » des modèles de la banque
GENERATEUR = "ETDEL, outils/monde_3d/banque_remarquables_neufs.py"
# Bornes de la tâche du 17/11/2026 (niveau de la vigie, § 7.9.3) et tolérances des contrôles.
TRIANGLES_MAX, OCTETS_MAX, PIXELS_MAX = 2000, 300_000, 512
HAUSDORFF_MAX, SOMMET_MAX, HAUTEUR_MAX = 2.0, 0.5, 1.0   # m
HORS_MAX = 2.0   # m : une part d'emprise ôtée (emprise_hors) a son MNS médian à moins de ceci du pied. ESTIME (sol, bordures)

# Façades dessinées (seconde passe, 17/11/2026), couleurs en sRGB sur 255. ESTIME : aspect regardé sur des photographies
# publiques (regardées seulement, rien d'enregistré ni décalqué), sans mesure : la BD ORTHO ne voit pas les façades et
# aucune source ouverte n'en donne la trame. Photographies regardées : Wikimedia Commons, « MuMA, Le Havre.jpg » (depuis
# l'esplanade) et « Le Musée André Malraux, un bâtiment emblématique de l'après-guerre.jpg » (depuis la jetée) ; AIA Life
# Designers, fiche « LE_HAVRE_ENSM.pdf » (photographies de Luc Boegly, 2014, et coupe longitudinale).
# - travee_m : largeur couverte par l'image ; etage_m : hauteur couverte (None : toute la hauteur du mur) ; etire : une
#   image sur toute la longueur des pans qui la portent (u de 0 à 1).
# MuMa (Wikipédia, « Musée d'art moderne André-Malraux » : « vitré sur cinq faces », verre opalin à l'Est, paralume de
# lames d'aluminium de Jean Prouvé au-dessus du toit) : verrière à montants sombres tous les 1,8 m (photos : 16 travées
# sur la longueur de la façade de l'esplanade), une traverse au tiers haut, rive noire en haut, soubassement blanc ;
# façade Nord-Est en verre opalin ; treillis d'acier sombre du paralume, ajouré (poutres tous les 5,2 m, photos : une
# dizaine sur la longueur) ; aile basse en béton blanc à couvertine sombre.
# ENSM (AIA : « résille de fils d'aluminium anodisé » aux « reflets sombres » ; photographies : presque noire, panneaux
# bronze épars, fentes vitrées verticales sans ordre ; rez-de-chaussée vitré ; sur le quai, vitrage en biseau qui
# s'ouvre de 17 % de la longueur jusqu'à toute la hauteur du RDC haut sous l'étrave ; accueil vitré sur les trois autres
# faces, « chiselled glazed aperture … on three façades » ; coupe : RDC bas et RDC haut de 4,40 m, étages de 3,88 m).
FACADES = {
    "muma_verre": {"pixels": (128, 256), "travee_m": 3.6, "etage_m": None},
    "muma_opalin": {"pixels": (128, 256), "travee_m": 3.6, "etage_m": None},
    "muma_treillis": {"pixels": (128, 64), "travee_m": 5.2, "etage_m": None, "ajoure": True},
    "muma_aile": {"pixels": (64, 64), "travee_m": 3.0, "etage_m": None},
    "ensm_peau": {"pixels": (512, 512), "travee_m": 24.0, "etage_m": 4 * 3.88},   # grande : la répétition se voit
    "ensm_accueil": {"pixels": (128, 128), "travee_m": 3.0, "etage_m": None},
    "ensm_quai_bas": {"pixels": (512, 64), "etire": True, "etage_m": None},
}
# Couleurs unies dessinées (ESTIME, photographies) ; les toits sont mesurés sur la BD ORTHO.
MUMA_RIVE = (236, 236, 232)       # rive blanche du paralume (photos : trait blanc au-dessus du treillis)
MUMA_DESSOUS = (150, 152, 150)    # sous-face du paralume, lames d'aluminium vues d'en bas
VERRE, VERRE_SOMBRE = (86, 104, 114), (46, 52, 58)       # vitrage clair (reflet du ciel), vitrage sombre (ENSM, RDC bas)
ACIER, BLANC = (40, 44, 48), (226, 226, 220)              # montants et treillis sombres ; béton et soubassement blancs
RESILLE, BRONZE, FENTE = (36, 33, 31), (90, 74, 52), (160, 168, 175)   # ENSM : résille, panneaux bronze, fentes


def emprises(cleabs: dict) -> dict:
    """{cleabs: emprise en Lambert Manche} lues dans la BD TOPO ; `cleabs` : {cleabs: dalle}."""
    lues = {}
    for dalle in sorted(set(cleabs.values())):
        for objet in json.loads((BDTOPO / f"{dalle}.json").read_text(encoding="utf-8"))["features"]:
            c = objet["properties"]["cleabs"]
            if c in cleabs:
                lues[c] = shapely.transform(shapely.geometry.shape(objet["geometry"]),
                                            lambda p: np.column_stack(geo.geo_vers_monde(p[:, 1], p[:, 0])))
    assert sorted(lues) == sorted(cleabs), f"BD TOPO : emprises introuvables {sorted(set(cleabs) - set(lues))}"
    return lues


def cote_vers(surface, releve: float) -> tuple[np.ndarray, np.ndarray, float]:
    """Côté d'une surface dont la normale sortante est la plus proche du relèvement grille `releve` : ses deux
    extrémités et le relèvement de cette normale."""
    anneau = shapely.get_coordinates(shapely.orient_polygons(surface).exterior)   # dehors à droite du parcours
    d = anneau[1:] - anneau[:-1]
    normales = np.degrees(np.arctan2(d[:, 1], -d[:, 0])) % 360.0   # normale (dy, −dx) : relèvement atan2(dy, −dx)
    k = int(np.argmin(np.abs((normales - releve + 180.0) % 360.0 - 180.0) - 1e-9 * np.hypot(*d.T)))
    return anneau[k], anneau[k + 1], float(normales[k])


def bande(a, b, largeur: float, longueur: float = 1000.0):
    """Rectangle de `largeur` du côté gauche de (a, b) (le dedans d'une surface orientée), long de `longueur`."""
    u = (b - a) / np.linalg.norm(b - a)
    g = np.array([-u[1], u[0]])
    m = (a + b) / 2
    return shapely.Polygon([m - u * longueur, m + u * longueur, m + u * longueur + g * largeur,
                            m - u * longueur + g * largeur])


def rectangle(centre, u, longueur: float, largeur: float):
    """Rectangle centré, grand côté le long du vecteur unitaire u."""
    g = np.array([-u[1], u[0]])
    c = np.asarray(centre, float)
    return shapely.Polygon([c + s * u * longueur / 2 + t * g * largeur / 2 for s, t in ((-1, -1), (1, -1), (1, 1),
                                                                                         (-1, 1))])


# ---------------------------------------------------------------------------------------------------------------------
# MuMa. BD TOPO : 239668593 (corps, 1 737 m², « Commercial et services », toit 20,3 à 20,7 m IGN69) et 239668594 (liseré
# de 24 m² au Nord-Ouest du corps, même toit) : l'emprise principale, que recouvre le musée d'OpenStreetMap
# (way/69981531, « Musée d'Art Moderne André Malraux », 1 662 m² en commun) ; 239663944 (aile basse à l'Ouest, 532 m²,
# accolée au corps) ; 239663953 (83 m², photogrammétrie, toit 14,4 m IGN69) : la sculpture « Le Signal »
# d'Henri-Georges Adam, devant le musée, que montre le MNS. Cotes : IGN LiDAR HD au pas de 0,5 m, m NM.
MUMA = {"BATIMENT0000000239668593": "8_14", "BATIMENT0000000239668594": "8_14",
        "BATIMENT0000000239663944": "8_14", "BATIMENT0000000239663953": "8_14"}
MUMA_PIED = 4.89          # MNT, médiane sous l'emprise principale
MUMA_TOIT = 19.42         # MNS, médiane sur le corps (emprise principale moins la bande Sud-Est), en retrait de MARGE
MUMA_BANDE = 4.25         # m : largeur de la bande basse le long du côté Sud-Est (MNS : 15,75 m jusqu'à 4,0 m du
                          # côté, 19,4 m au-delà de 4,5 m ; milieu de la transition)
MUMA_BANDE_TOIT = 15.75   # MNS, médiane sur la bande Sud-Est
MUMA_EDICULE = ((604030.5, 471543.0), 3.5, 2.5)   # MNS : seules mailles du toit au-dessus de 19,6 m, de 604 028,5 à
                          # 604 032,5 m Est et 471 541,5 à 471 544,5 m Nord : centre ; côtés ESTIME, orienté comme le corps
MUMA_EDICULE_TOIT = 19.87  # MNS, maximum sur l'emprise principale (sommet du musée)
MUMA_AILE_TOIT = 8.25     # MNS, médiane sur l'aile 239663944, en retrait de MARGE
MUMA_FACADE = 240.0       # relèvement grille vers lequel regarde la façade principale : le côté long tourné vers
                          # l'esplanade et l'entrée du port (le cap est celui de la normale de ce côté)
# Seconde passe. L'emprise principale de la BD TOPO (photogrammétrie, tracée sur les toits) et le dessus du MNS à 19,42 m
# sont ceux du paralume, qui couvre tout le corps sauf la bande Sud-Est. La verrière est au droit du paralume sur les
# longs côtés (le MNS voit le toit de la bande Sud-Est, à 15,75 m, sur toute la largeur du corps) ; le paralume la
# déborde au bout Nord-Ouest, côté mer (photographies depuis l'esplanade et depuis la jetée).
MUMA_DEBORD = 3.0         # m : porte-à-faux du paralume au bout Nord-Ouest. ESTIME : photo depuis la jetée, 35 px de
                          # débord pour 610 px de paralume sur 52 m de façade
MUMA_BOITE_TOIT = MUMA_BANDE_TOIT   # toit de la boîte vitrée : celui que le MNS voit sur la bande Sud-Est, hors du
                          # paralume (15,75 m). ESTIME : même toit sous le paralume (photos : rive noire continue)
MUMA_LAMES = 0.6          # m : épaisseur de la nappe de lames du paralume, sous son dessus (MNS). ESTIME, photos
MUMA_SOL_ESPLANADE = 6.68  # m NM : MNT, médiane de 1 à 6 m autour de la sculpture (esplanade), 1,79 m sur le pied
# « Le Signal » (Henri-Georges Adam) : lentille de béton creuse posée sur son socle « pour à peine un quart de sa
# longueur » (Wikipédia, « Musée d'art moderne André-Malraux » : 22 m de long, 7 m de haut ; BD TOPO 239663953 : 21,84 m
# sur son grand axe). Profil en long (t m sur le grand axe depuis le centre de l'enveloppe orientée de l'emprise, vers
# le Nord-Ouest ; cote m au-dessus du pied). Dessus : MNS, moindres carrés sur l'emprise en retrait de 0,5 m, cote par
# pas de 2 m sur l'axe plus SIGNAL_DEVERS × w (w m en travers, vers le Sud-Ouest ; écart type des résidus 0,51 m) ;
# bouts ESTIME (pointe mince, MNS seulement à 6,5 m à t = 9). Sommet au MNS : 14,48 m NM, 7,8 m sur l'esplanade.
SIGNAL_DESSUS = ((-10.9, 5.1), (-10.0, 5.51), (-8.0, 6.41), (-6.0, 7.06), (-4.0, 7.68), (-2.0, 7.83), (0.0, 8.23),
                 (2.0, 8.81), (4.0, 8.90), (6.0, 8.97), (8.0, 8.87), (10.9, 6.1))
SIGNAL_DEVERS = -0.332    # m/m : le dessus descend vers le Sud-Ouest (même ajustement)
SIGNAL_SOCLE = 21.84 / 4  # m : socle sous le quart Sud-Est de la longueur (Wikipédia, ci-dessus)
# Dessous de la lentille, de la pointe au socle, et évidement (« l'œil ») : ESTIME, photo depuis la jetée (lentille
# mince à la pointe, épaisse au-dessus du socle, ouverture sombre aux deux tiers depuis la pointe).
SIGNAL_DESSOUS = ((10.9, 5.6), (9.0, 5.8), (6.0, 5.4), (2.0, 4.4), (-2.0, 3.2))
SIGNAL_OEIL = ((-3.0, 5.2), 2.5, 1.0)   # centre (t, cote), demi-axes en t et en cote


def section(surface, centre, u, g, t: float) -> tuple[float, float]:
    """Étendue en w de la coupe d'une surface à l'abscisse t (repère centre, u, g), 0,5 m au moins."""
    t = float(np.clip(t, *(np.array([-1, 1]) * (np.ptp(shapely.get_coordinates(surface) @ u) / 2 - 0.1))))
    coupe = shapely.intersection(surface, shapely.LineString([centre + t * u - 50 * g, centre + t * u + 50 * g]))
    w = (shapely.get_coordinates(coupe) - centre) @ g
    milieu, demi = (w.min() + w.max()) / 2, max((w.max() - w.min()) / 2, 0.25)
    return milieu - demi, milieu + demi


def lentille(signal, pied: float) -> tuple:
    """Le Signal : profil en long (dessus mesuré, dessous et œil ESTIME), tiré en travers sur la largeur de l'emprise
    à chaque abscisse, dessus incliné de SIGNAL_DEVERS ; maillage à faces planes, cotes m NM ; et la fonction du dessus
    (x, y) → cote, pour le contrôle au MNS."""
    enveloppe = shapely.oriented_envelope(signal)
    c = shapely.get_coordinates(enveloppe)[:4]
    k = int(np.argmax([np.linalg.norm(c[1] - c[0]), np.linalg.norm(c[2] - c[1])]))
    u = (c[k + 1] - c[k]) / np.linalg.norm(c[k + 1] - c[k])
    u = -u if u[1] < 0 else u   # vers le Nord-Ouest, la pointe
    g = np.array([-u[1], u[0]])
    centre = np.array([enveloppe.centroid.x, enveloppe.centroid.y])
    sol = MUMA_SOL_ESPLANADE - pied
    t0, t1 = SIGNAL_DESSUS[0][0], SIGNAL_DESSUS[-1][0]
    socle = t0 + SIGNAL_SOCLE
    a = np.radians(np.arange(0.0, 360.0, 30.0))
    (ot, oz), dt, dz = SIGNAL_OEIL
    profil = shapely.orient_polygons(shapely.Polygon(
        [*SIGNAL_DESSUS, *SIGNAL_DESSOUS, (socle, sol), (socle, 0.0), (t0, 0.0)],
        [np.column_stack([ot + dt * np.cos(a), oz + dz * np.sin(a)])]))
    assert profil.is_valid, "Le Signal : profil invalide"

    def point(t, z, cote):   # le dessus et le dessous sont inclinés ; la base, enterrée, reste à plat
        w = section(signal, centre, u, g, t)[cote]
        return [*(centre + t * u + w * g), pied + z + (SIGNAL_DEVERS * w if z > 0 else 0.0)]

    # Sens des faces : un triangle direct dans le plan (t, cote) a sa normale vers −g (u × haut = −g) : tel quel du
    # côté w bas (0), retourné du côté w haut (1). Contour parcouru matière à gauche (orient_polygons : extérieur direct,
    # œil rétrograde) : le pan (p, q) tourné vers le dehors est A(p), B(p), B(q), A(q).
    tris = []
    for tri in shapely.get_parts(shapely.constrained_delaunay_triangles(profil)):
        tz = shapely.get_coordinates(tri)[:3]
        if not shapely.contains(profil, shapely.Polygon(tz).centroid):
            continue
        (ax, ay), (bx, by) = tz[1] - tz[0], tz[2] - tz[0]
        if ax * by - ay * bx < 0:
            tz = tz[::-1]
        tris += [[point(*p, 0) for p in tz], [point(*p, 1) for p in tz[::-1]]]
    for anneau in (profil.exterior, *profil.interiors):
        tz = shapely.get_coordinates(anneau)
        for p, q in zip(tz[:-1], tz[1:]):
            tris += [[point(*p, 0), point(*p, 1), point(*q, 1)], [point(*p, 0), point(*q, 1), point(*q, 0)]]
    tris = np.array(tris)
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    tris, n = tris[np.linalg.norm(n, axis=1) > 1e-9], n[np.linalg.norm(n, axis=1) > 1e-9]
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    maillage = (tris.reshape(-1, 3), np.repeat(n, 3, axis=0), np.zeros((3 * len(tris), 2)),
                np.arange(3 * len(tris)).reshape(-1, 3))
    dessus = np.array(SIGNAL_DESSUS)

    def haut(xy):
        r = xy - centre
        return pied + np.interp(r @ u, dessus[:, 0], dessus[:, 1]) + SIGNAL_DEVERS * (r @ g)

    base = shapely.Polygon([centre + t * u + w * g for t, w in
                            [(t0, section(signal, centre, u, g, t0)[0]), (socle, section(signal, centre, u, g, socle)[0]),
                             (socle, section(signal, centre, u, g, socle)[1]), (t0, section(signal, centre, u, g, t0)[1])]])
    plan = shapely.union_all([shapely.Polygon([centre + t * u + section(signal, centre, u, g, t)[0] * g,
                                               centre + s * u + section(signal, centre, u, g, s)[0] * g,
                                               centre + s * u + section(signal, centre, u, g, s)[1] * g,
                                               centre + t * u + section(signal, centre, u, g, t)[1] * g])
                              for t, s in zip(dessus[:-1, 0], dessus[1:, 0])])
    return maillage, haut, base, plan


def muma(bd: dict) -> dict:
    principale = shapely.union(bd["BATIMENT0000000239668593"], bd["BATIMENT0000000239668594"])
    corps = shapely.oriented_envelope(principale)   # rectangle : écart de Hausdorff à l'emprise de 0,94 m
    a, b, cap = cote_vers(corps, MUMA_FACADE)
    sa, sb, _ = cote_vers(corps, MUMA_FACADE - 90.0)   # côté Sud-Est
    basse = shapely.intersection(corps, bande(sa, sb, MUMA_BANDE))
    paralume = shapely.difference(corps, basse)
    boite = shapely.difference(corps, bande(*cote_vers(corps, MUMA_FACADE + 90.0)[:2], MUMA_DEBORD))   # bout Nord-Ouest
    boite = max(shapely.get_parts(boite), key=lambda p: p.area)   # sans les arêtes laissées par la découpe
    u = (b - a) / np.linalg.norm(b - a)
    aile_bd = shapely.difference(bd["BATIMENT0000000239663944"], corps)   # non simplifiée : elle joint la sculpture
    aile_bd = max(shapely.get_parts(aile_bd), key=lambda p: p.area)   # le reste du recouvrement, des éclats, est ôté
    aile = max(shapely.get_parts(shapely.difference(bd["BATIMENT0000000239663944"], boite)), key=lambda p: p.area)
    signal = bd["BATIMENT0000000239663953"]
    pied = MUMA_PIED
    maillage, haut_signal, socle, plan_signal = lentille(signal, pied)
    dessous = MUMA_TOIT - MUMA_LAMES

    def facade(releve):   # verre opalin au Nord-Est (Wikipédia : « façade est »), verrière ailleurs
        return "muma_opalin" if abs((releve - (MUMA_FACADE + 180.0) + 180.0) % 360.0 - 180.0) < 45.0 else "muma_verre"

    return {
        "titre": "Musée d'art moderne André Malraux (MuMa)", "origine": principale.centroid, "cap_grille": cap,
        "pied": pied, "remplaces": sorted(MUMA), "emprise_bdtopo": shapely.union_all(list(bd.values())),
        "principale": principale,
        "pieces": [
            {"emprise": boite, "haut": MUMA_BOITE_TOIT, "mur": facade, "toit": "muma_bande"},
            {"emprise": paralume, "bas": dessous, "haut": MUMA_TOIT, "mur": "muma_rive", "toit": "muma_toit",
             "dessous": "muma_dessous"},
            {"emprise": paralume, "bas": MUMA_BOITE_TOIT, "haut": dessous, "mur": "muma_treillis", "toit": None},
            {"emprise": rectangle(MUMA_EDICULE[0], u, *MUMA_EDICULE[1:]), "bas": MUMA_TOIT, "haut": MUMA_EDICULE_TOIT,
             "mur": "muma_toit", "toit": "muma_toit"},
            {"emprise": aile, "haut": MUMA_AILE_TOIT, "mur": "muma_aile", "toit": "muma_aile_toit"},
            {"emprise": plan_signal, "maillages": {"muma_signal": maillage}}],
        "sol": shapely.union_all([boite, aile, socle]),   # ce qui touche le sol : la jupe en fait le tour
        # hauteurs contrôlées au MNS : là où il voit le dessus de chaque volume
        "mesures": [
            {"nom": "paralume", "emprise": paralume, "haut": MUMA_TOIT},
            {"nom": "bande_sud_est", "emprise": basse, "haut": MUMA_BANDE_TOIT},
            {"nom": "edicule", "emprise": rectangle(MUMA_EDICULE[0], u, *MUMA_EDICULE[1:]), "haut": MUMA_EDICULE_TOIT,
             "retrait": 0.5},
            {"nom": "aile", "emprise": aile_bd, "haut": MUMA_AILE_TOIT},
            {"nom": "le_signal", "emprise": signal, "haut": haut_signal}],
        "porte_a_faux": "paralume (débord de 3 m sur la verrière au bout Nord-Ouest) ; Le Signal (lentille en "
                        "porte-à-faux sur son socle, évidée)",
        # couleurs des toits, mesurées sur la BD ORTHO : {matériau : surface de mesure}
        "couleurs": {"muma_toit": paralume, "muma_bande": basse, "muma_aile_toit": aile_bd, "muma_signal": signal},
        "unies": {"muma_rive": MUMA_RIVE, "muma_dessous": MUMA_DESSOUS},
    }


# ---------------------------------------------------------------------------------------------------------------------
# ENSM. BD TOPO : 2000407621 (1 926 m², photogrammétrie, en étrave au Nord-Nord-Est, côté Est le long du quai), que
# recouvre l'école d'OpenStreetMap (way/371796471, « university », 1 842 m² en commun). Le MNS montre un toit qui monte
# vers l'étrave, une terrasse basse au Sud, un volume haut à l'Ouest de la moitié Sud et des puits de jour au Nord
# (24,6 m, non modélisés : on ne les voit pas de l'eau). Abscisse s le long du côté du quai depuis son bout Sud,
# ordonnée q vers le dehors (Est) ; cotes : IGN LiDAR HD au pas de 0,5 m, m NM.
ENSM = {"BATIMENT0000002000407621": "8_15"}
ENSM_PIED = 4.40          # MNT, médiane sous l'emprise
ENSM_TOIT = (29.774, 0.02998)   # MNS : toit = a + b·s (moindres carrés sur s de 36 à 95 m, résidu médian 0,17 m)
ENSM_TERRASSE_S = 13.0    # m : la terrasse va jusqu'à s = 12 à 16 m selon q ; limite prise droite
ENSM_TERRASSE = 28.44     # MNS, médiane de la terrasse (s < 8 m)
ENSM_SUPER = ((8.0, 30.0), (-14.5, -8.5))   # MNS : volume haut de s = 8 à 30 m et q = −14,5 à −8,5 m
ENSM_SUPER_TOIT = 32.34   # MNS, médiane sur ce volume
ENSM_FACADE = 110.0       # relèvement grille de la façade principale : le côté long du quai, sur le bassin
ENSM_RDC = 2 * 4.40       # m : RDC bas et RDC haut, 4,40 m chacun (coupe longitudinale publiée par AIA, fiche
                          # « LE_HAVRE_ENSM.pdf », lue à l'écran) : socle vitré sous la résille


def ensm(bd: dict) -> dict:
    (g,) = shapely.get_parts(bd["BATIMENT0000002000407621"])
    a, b, cap = cote_vers(g, ENSM_FACADE)
    if (b - a)[1] < 0:   # s croît vers l'étrave (Nord)
        a, b = b, a
    u = (b - a) / np.linalg.norm(b - a)
    n = np.array([u[1], -u[0]])   # vers le dehors, côté du quai

    def s_q(rect):   # rectangle (s0, s1) × (q0, q1) en Lambert
        (s0, s1), (q0, q1) = rect
        return shapely.Polygon([a + s * u + q * n for s, q in ((s0, q0), (s1, q0), (s1, q1), (s0, q1))])

    ta, tb = ENSM_TOIT
    coque = shapely.intersection(g, s_q(((ENSM_TERRASSE_S, 500.0), (-500.0, 500.0))))
    terrasse = shapely.intersection(g, s_q(((-500.0, ENSM_TERRASSE_S), (-500.0, 500.0))))
    toit = lambda xy: ta + tb * ((xy - a) @ u)   # noqa: E731
    rdc = ENSM_PIED + ENSM_RDC

    def socle(releve):   # le vitrage en biseau sur le quai, l'accueil vitré sur les trois autres faces
        return "ensm_quai_bas" if abs((releve - cap + 180.0) % 360.0 - 180.0) < 20.0 else "ensm_accueil"

    return {
        "titre": "École nationale supérieure maritime (ENSM), site du Havre", "origine": g.centroid,
        "cap_grille": cap, "pied": ENSM_PIED, "remplaces": sorted(ENSM), "emprise_bdtopo": g, "principale": g,
        "pieces": [
            {"emprise": g, "haut": rdc, "mur": socle, "toit": None},
            {"emprise": coque, "bas": rdc, "haut": toit, "mur": "ensm_peau", "toit": "ensm_toit"},
            {"emprise": terrasse, "bas": rdc, "haut": ENSM_TERRASSE, "mur": "ensm_peau", "toit": "ensm_terrasse"},
            {"emprise": s_q(ENSM_SUPER), "bas": ENSM_TERRASSE, "haut": ENSM_SUPER_TOIT, "mur": "ensm_peau",
             "toit": "ensm_volume_haut"}],
        "sol": g,
        "mesures": [{"nom": "coque", "emprise": coque, "haut": toit},
                    {"nom": "terrasse", "emprise": terrasse, "haut": ENSM_TERRASSE},
                    {"nom": "volume_haut", "emprise": s_q(ENSM_SUPER), "haut": ENSM_SUPER_TOIT}],
        "porte_a_faux": "aucun : étrave verticale sur les photographies, emprise de la BD TOPO tenue telle quelle",
        "couleurs": {"ensm_toit": coque, "ensm_terrasse": terrasse, "ensm_volume_haut": s_q(ENSM_SUPER)},
        "unies": {},
    }


# ---------------------------------------------------------------------------------------------------------------------
# Ligne d'horizon du Havre (demande d'ETDEL du 18/11/2026, étude « front de mer », liste courte) : huit modèles à la
# même méthode. Chacun est fait de blocs pris dans le repère (s, q) du côté de sa façade principale (`repere`) : s le
# long de ce côté, q vers le dehors (q < 0 dedans) ; un bloc est un rectangle (s0, s1, q0, q1) coupé par l'emprise de la
# BD TOPO, à toit plat, ou en bâtière (deux pans, faîtage le long de s, au milieu de q0 et q1). Cotes : IGN LiDAR HD au
# pas de 0,5 m, m NM (comme au-dessus) ; toit plat = médiane du MNS sur le bloc en retrait de MARGE ; bâtière : égout et
# faîtage = médianes du MNS sur les bandes de 1 m le long des rives et du faîtage, en retrait de MARGE aux bouts ; pied =
# médiane du MNT sous l'emprise principale. Limites des blocs : lues sur la grille du MNS (pas de 2 m) dans ce repère,
# arrondies au mètre (ESTIME : là où le MNS change de palier). Façade principale : un long côté tourné vers l'eau
# navigable proche (MNT des maîtres sous ZH − 2 m, comme l'étude du front de mer) ; pour Haropa, l'eau est au Nord-Est
# (58 m) comme au Sud (108 m), et la façade est le long côté Sud, vers l'avant-port. Aspect des façades : ESTIME, d'après les
# sources publiques nommées à chaque modèle (descriptions lues, rien d'enregistré ni de décalqué), sans photoplacage.
HORIZON_PLANCHES = PLANCHES.parent / "monde_modeles_horizon"


def repere(surface, releve: float) -> tuple:
    """(a, u, n, cap, sq) : origine a au bout du côté de `surface` tourné vers le relèvement grille `releve`, u le long
    de ce côté (le dedans à gauche), n vers le dehors, cap grille de sa normale ; sq(s0, s1, q0, q1) : rectangle. Une
    surface en plusieurs parties est prise par sa plus grande."""
    a, b, cap = cote_vers(max(shapely.get_parts(surface), key=lambda p: p.area), releve)
    u = (b - a) / np.linalg.norm(b - a)
    n = np.array([u[1], -u[0]])

    def sq(s0, s1, q0, q1):
        return shapely.Polygon([a + s * u + q * n for s, q in ((s0, q0), (s1, q0), (s1, q1), (s0, q1))])
    return a, u, n, cap, sq


def batiere(rect, emprise, a, n, egout: float, faitage: float, q0: float, q1: float, mur, toit) -> tuple[list, callable]:
    """Bloc en bâtière : deux pièces (les deux pans, chacun plan) et la fonction du toit (x, y) → cote, faîtage le long
    de s au milieu de q0 et q1."""
    qm, demi = (q0 + q1) / 2, abs(q1 - q0) / 2

    def haut(xy):
        return egout + (faitage - egout) * (1.0 - np.minimum(np.abs((xy - a) @ n - qm) / demi, 1.0))
    pieces = []
    for moitie in ((min(q0, q1), qm), (qm, max(q0, q1))):
        coupe = shapely.intersection(shapely.intersection(rect, emprise), shapely.Polygon(
            [a + 1e4 * np.array([n[1], -n[0]]) * k + q * n for k, q in ((-1, moitie[0]), (1, moitie[0]), (1, moitie[1]),
                                                                       (-1, moitie[1]))]))
        if not coupe.is_empty and coupe.area > 1.0:
            pieces.append({"emprise": max(shapely.get_parts(coupe), key=lambda p: p.area), "haut": haut, "mur": mur,
                           "toit": toit})
    return pieces, haut


def cone(centre, rayon: float, bas: float, haut: float, cotes: int = 8) -> tuple:
    """Pyramide à `cotes` pans (flèche, toit de tour) : maillage à faces planes, cotes m NM, normales vers le dehors."""
    angles = np.radians(np.arange(cotes) * 360.0 / cotes + 180.0 / cotes)
    base = np.column_stack([centre[0] + rayon * np.cos(angles), centre[1] + rayon * np.sin(angles), np.full(cotes, bas)])
    pointe = np.array([centre[0], centre[1], haut])
    tris = np.array([[base[i], base[(i + 1) % cotes], pointe] for i in range(cotes)])
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    return (tris.reshape(-1, 3), np.repeat(n, 3, axis=0), np.zeros((3 * cotes, 2)),
            np.arange(3 * cotes).reshape(-1, 3))


def dome(centre, rayon: float, bas: float, haut: float, cotes: int = 8, anneaux: int = 4) -> tuple:
    """Dôme à `cotes` pans et `anneaux` rangs (quart d'ellipse : rayon au bas, pointe en haut) : maillage à faces
    planes, cotes m NM, normales vers le dehors."""
    angles = np.radians(np.arange(cotes) * 360.0 / cotes + 180.0 / cotes)
    t = np.radians(np.linspace(0.0, 90.0, anneaux + 1))
    rangs = [np.column_stack([centre[0] + rayon * np.cos(a) * np.cos(angles), centre[1] + rayon * np.cos(a)
                              * np.sin(angles), np.full(cotes, bas + (haut - bas) * np.sin(a))]) for a in t[:-1]]
    pointe = np.array([centre[0], centre[1], haut])
    tris = []
    for b, c in zip(rangs[:-1], rangs[1:]):
        for i in range(cotes):
            j = (i + 1) % cotes
            tris += [[b[i], b[j], c[j]], [b[i], c[j], c[i]]]
    tris += [[rangs[-1][i], rangs[-1][(i + 1) % cotes], pointe] for i in range(cotes)]
    tris = np.array(tris)
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    return (tris.reshape(-1, 3), np.repeat(n, 3, axis=0), np.zeros((3 * len(tris), 2)),
            np.arange(3 * len(tris)).reshape(-1, 3))


def peindre(spec: dict, w: int, h: int) -> Image.Image:
    """Façade dessinée d'après un motif (FACADES[nom]["motif"]) : fond, `rangs` étages par image, `baies` baies par
    rang (largeur, hauteur, haut : fractions de la cellule ; `arc` : cintrées), `bandes` (haut, bas en fraction du
    rang, couleur : nez de dalle, bandeau, soubassement), `montants` (nombre, couleur) sur toute la hauteur."""
    image = Image.new("RGB", (w, h), spec["fond"])
    trait = ImageDraw.Draw(image)
    rangs, k = spec.get("rangs", 1), spec.get("baies", 0)
    for r in range(rangs):
        y = h * r / rangs
        for i in range(k):
            fw, fh, ft = spec["baie"]
            x0, x1 = round(w * (i + (1 - fw) / 2) / k), round(w * (i + (1 + fw) / 2) / k) - 1
            y0, y1 = round(y + ft * h / rangs), round(y + (ft + fh) * h / rangs) - 1
            if spec.get("arc"):
                trait.ellipse((x0, y0, x1, y0 + (x1 - x0)), fill=spec["vitre"])
                y0 += (x1 - x0) // 2
            trait.rectangle((x0, y0, x1, y1), fill=spec["vitre"])
        for haut, bas, couleur in spec.get("bandes", ()):
            trait.rectangle((0, round(y + haut * h / rangs), w - 1, max(round(y + haut * h / rangs),
                                                                       round(y + bas * h / rangs) - 1)), fill=couleur)
    nombre, couleur = spec.get("montants", (0, None))
    for i in range(nombre):
        x = round(w * i / nombre)
        trait.rectangle((x, 0, x + 1, h - 1), fill=couleur)
    if "tete" in spec:   # bandeau en tête de l'image (fraction de la hauteur, couleur)
        trait.rectangle((0, 0, w - 1, round(spec["tete"][0] * h) - 1), fill=spec["tete"][1])
    return image


# Couleurs des façades dessinées (sRGB sur 255), ESTIME : teintes d'après les descriptions publiques nommées à chaque
# modèle, sans mesure (la BD ORTHO ne voit que les toits).
ALU_SOMBRE, ENDUIT, BETON = (62, 64, 68), (214, 210, 200), (176, 174, 168)
VITRE, VITRE_BLEUE, MONTANT_CLAIR = (70, 84, 94), (64, 90, 108), (196, 200, 202)
BRIQUE, BRIQUE_JOINT, PIERRE_CAEN, PIERRE_VERNON = (148, 82, 62), (186, 160, 140), (190, 172, 140), (214, 210, 198)
FACADES |= {
    # Horizon 360° : « habillage de panneaux d'aluminium sombre » sur une ossature de béton, 18 niveaux (CTBUH) ;
    # baies d'étage de 3 m ; socle d'enduit clair.
    "horizon_tour": {"pixels": (128, 128), "travee_m": 6.0, "etage_m": 6.0, "motif": {
        "fond": ALU_SOMBRE, "rangs": 2, "baies": 2, "baie": (0.62, 0.58, 0.18), "vitre": VITRE,
        "bandes": [(0.0, 0.06, (88, 90, 94))]}},
    "horizon_socle": {"pixels": (128, 128), "travee_m": 6.0, "etage_m": 6.0, "motif": {
        "fond": ENDUIT, "rangs": 2, "baies": 2, "baie": (0.55, 0.55, 0.2), "vitre": VITRE,
        "bandes": [(0.0, 0.05, BETON)]}},
    # CMA CGM, ancien siège de Delmas (OSM way/69986143 : 1998, 5 niveaux, toit plat). Passe Google Earth des bassins
    # (19/11/2026, regardé seulement) : façades blanches à fenêtres percées, bandeau sombre en tête, bout Ouest courbe en
    # verre sombre (pris droit). ESTIME : une image sur toute la hauteur du mur, cinq rangs de fenêtres.
    "cma_facade": {"pixels": (128, 128), "travee_m": 6.0, "etage_m": None, "motif": {
        "fond": (230, 230, 226), "rangs": 5, "baies": 3, "baie": (0.6, 0.45, 0.3), "vitre": VITRE,
        "tete": (0.07, (58, 60, 64))}},
    "cma_verre": {"pixels": (64, 128), "travee_m": 6.0, "etage_m": None, "motif": {
        "fond": (44, 52, 60), "montants": (2, (70, 76, 82)), "tete": (0.07, (58, 60, 64))}},
    # Haropa Port (OSM way/69985787, « Haropa Port | Le Havre », 38 m) : tour de bureaux et aile basse, ESTIME.
    "haropa_tour": {"pixels": (128, 128), "travee_m": 7.2, "etage_m": 7.2, "motif": {
        "fond": VITRE, "rangs": 2, "montants": (4, BETON), "bandes": [(0.0, 0.22, BETON)]}},
    "haropa_aile": {"pixels": (128, 128), "travee_m": 7.2, "etage_m": 7.2, "motif": {
        "fond": BETON, "rangs": 2, "baies": 3, "baie": (0.7, 0.55, 0.25), "vitre": VITRE}},
    # Docks Vauban (Wikipédia : « briques, ardoises et verre de couverture », 1846-1884) : brique, baies cintrées par
    # travée de 4 m, un étage de 5 m par image, cordon clair.
    "docks_brique": {"pixels": (128, 128), "travee_m": 8.0, "etage_m": 10.0, "motif": {
        "fond": BRIQUE, "rangs": 2, "baies": 2, "baie": (0.38, 0.6, 0.22), "vitre": (52, 50, 50), "arc": True,
        "bandes": [(0.0, 0.05, BRIQUE_JOINT)]}},
    # Cathédrale Notre-Dame (Wikipédia : façade en pierre de Caen « teinte brune », tour en pierre de Vernon « gris
    # clair et blanc », murs en pierre de Saint-Maximin, contreforts, baies hautes, toit d'ardoise à balustrade).
    "cathedrale_nef": {"pixels": (128, 128), "travee_m": 9.0, "etage_m": None, "motif": {
        "fond": PIERRE_CAEN, "baies": 1, "baie": (0.3, 0.5, 0.25), "vitre": (60, 62, 70), "arc": True,
        "montants": (1, (168, 152, 122)), "bandes": [(0.0, 0.06, (168, 152, 122))]}},
    "cathedrale_tour": {"pixels": (64, 128), "travee_m": None, "etage_m": None, "etire": True, "motif": {
        "fond": PIERRE_VERNON, "baies": 2, "baie": (0.25, 0.22, 0.12), "vitre": (60, 62, 70), "arc": True,
        "bandes": [(0.0, 0.04, (190, 188, 178)), (0.42, 0.45, (190, 188, 178))]}},
    # Hangars de la pointe de Floride, terminal croisières (OSM way/69735977 « warehouse », way/202013122 « Cruise
    # Terminal ») : bardage nervuré blanc (passe Google Earth du front de mer, 19/11/2026 : « façade et toit blancs »,
    # regardé seulement), ESTIME ; aussi les hangars 21 et 26 (lot 3, blancs à Google Earth).
    "hangar_bardage": {"pixels": (128, 64), "travee_m": 8.0, "etage_m": None, "motif": {
        "fond": (234, 235, 232), "montants": (16, (212, 214, 212)), "bandes": [(0.0, 0.05, (190, 192, 192)),
                                                                              (0.88, 1.0, (200, 202, 200))]}},
    # Usine Siemens Gamesa (OSM way/1189616297 « hangar ») : bardage nervuré gris ardoise bleuté, sombre sans être noir
    # (passe Google Earth du 19/11/2026, façade Sud vue du quai, regardée seulement ; captures\monde_defauts_panoramas\
    # google_earth\), ESTIME ; l'ancien fond (50, 52, 56), 3 % de réflectance, rendait la halle presque noire à
    # l'écran (panoramas du 19/11/2026) ; travée plus large (le hangar est haut).
    "siemens_bardage": {"pixels": (128, 64), "travee_m": 12.0, "etage_m": None, "motif": {
        "fond": (70, 78, 92), "montants": (16, (84, 92, 106)), "bandes": [(0.0, 0.05, (100, 106, 116)),
                                                                         (0.88, 1.0, (58, 64, 76))]}},
}
# Immeuble à gradins de la digue Nord : un étage de 3 m par rang (MNS : 21,7 m du pied au toit de 27 m pour 6 niveaux
# d'OSM et le rez-de-chaussée), bandeau blanc continu de garde-corps sur 40 % du rang, bande vitrée sombre. ESTIME :
# aspect regardé dans Google Earth, rien d'enregistré ni de décalqué.
FACADES["gradins_facade"] = {"pixels": (64, 64), "travee_m": 6.0, "etage_m": 6.0, "motif": {
    "fond": VITRE, "rangs": 2, "bandes": [(0.0, 0.4, (236, 236, 232))]}}


def blocs(bd: dict, releve: float, principale, definitions: list, emprise=None) -> tuple[list, list, tuple]:
    """Pièces et mesures d'une liste de blocs : (nom, (s0, s1, q0, q1), toit, mur, toit_materiau), toit = cote du
    toit plat, ou (égout, faîtage) d'une bâtière ; `bas` facultatif en 6e. Rectangles coupés par `emprise` (par défaut
    l'union des emprises de la BD TOPO), et chacun privé des blocs qui le précèdent dans la liste."""
    emprise = shapely.union_all(list(bd.values())) if emprise is None else emprise
    a, u, n, cap, sq = repere(principale, releve)
    pieces, mesures, pris = [], [], shapely.Polygon()
    for nom, cadre, toit, mur, materiau, *bas in definitions:   # cadre : (s0, s1, q0, q1), ou une surface
        cadre = sq(*cadre) if isinstance(cadre, tuple) else cadre
        q0, q1 = (cadre_q := (shapely.get_coordinates(cadre) - a) @ n).min(), cadre_q.max()
        rect = shapely.difference(cadre, pris)
        pris = shapely.union(pris, cadre)
        surface = shapely.intersection(rect, emprise)
        if surface.is_empty or surface.area < 1.0:
            raise AssertionError(f"bloc {nom} vide")
        if isinstance(toit, tuple):
            parts, haut = batiere(rect, emprise, a, n, *toit, q0, q1, mur, materiau)
        else:
            parts, haut = [{"emprise": surface, "haut": toit, "mur": mur, "toit": materiau}], toit
        for p in parts:   # sans les arêtes ni les points laissés par les découpes
            p["emprise"] = shapely.union_all([g for g in shapely.get_parts(shapely.make_valid(p["emprise"]))
                                              if g.geom_type == "Polygon" and g.area > 0.01])
            if bas:
                p["bas"] = bas[0]
        pieces += parts
        mesures.append({"nom": nom, "emprise": surface, "haut": haut})
    return pieces, mesures, (a, u, n, cap, sq)


# Tour Horizon 360° (Christophe Bidaud Architectes, 2023 ; CTBUH : 55 m, 18 niveaux, logements ; OSM way/1182065598
# « Horizon 360° »). BD TOPO 2336032831 (1 846 m², « Commercial et services ») : la tour à l'Est, un corps de 29 m à
# l'Ouest, une cour basse et un bloc de 16 m entre eux (MNS). Façade principale au Sud, sur le bassin (eau à 80 m au
# 164°).
HORIZON = {"BATIMENT0000002336032831": "8_15"}
HORIZON_PIED = 3.76       # MNT, médiane sous l'emprise
HORIZON_BLOCS = [         # (nom, (s0, s1, q0, q1) m, toit m NM, mur, matériau du toit) ; toits : MNS, médianes
    ("edicule", (37.0, 42.0, -15.0, -12.0), 58.96, "horizon_tour", "horizon_toit"),   # MNS, maximum (sommet)
    ("couronne", (31.0, 60.0, -18.0, -6.0), 57.30, "horizon_tour", "horizon_toit"),   # dernier niveau, au milieu
    ("tour_nord", (31.0, 60.0, -28.0, -18.0), 54.53, "horizon_tour", "horizon_toit"),
    ("bord_nord", (31.0, 60.0, -40.0, -28.0), 7.56, "horizon_socle", "horizon_socle_toit"),   # MNS 3,4 à 20,1 m
    ("tour_sud", (31.0, 60.0, -6.0, 5.0), 51.60, "horizon_tour", "horizon_toit"),
    ("bloc_16m", (19.0, 31.0, -16.0, 5.0), 16.08, "horizon_socle", "horizon_socle_toit"),
    ("cour", (9.0, 31.0, -40.0, -16.0), 9.15, "horizon_socle", "horizon_socle_toit"),   # terrasse du socle
    ("angle_bas", (-20.0, -3.0, -6.0, 5.0), 22.34, "horizon_socle", "horizon_socle_toit"),
    ("corps_ouest", (-20.0, 19.0, -40.0, 5.0), 29.14, "horizon_socle", "horizon_socle_toit"),
]


def horizon(bd: dict) -> dict:
    (g,) = shapely.get_parts(bd["BATIMENT0000002336032831"])
    pieces, mesures, (a, u, n, _, _) = blocs(bd, 180.0, g, HORIZON_BLOCS)
    return {"repere": (a, u, n), "blocs": True, "titre": "Tour Horizon 360°", "origine": g.centroid, "cap_grille": repere(g, 180.0)[3],
            "pied": HORIZON_PIED, "remplaces": sorted(HORIZON), "emprise_bdtopo": g, "principale": g,
            "pieces": pieces, "sol": g, "mesures": mesures, "porte_a_faux": "aucun",
            "couleurs": {"horizon_toit": mesures[1]["emprise"], "horizon_socle_toit": mesures[-1]["emprise"]},
            "unies": {}, "planches": HORIZON_PLANCHES,
            "aspect": "Horizon 360° : CTBUH, fiche « Horizon 360 » (55 m, 18 niveaux, béton) ; OSM way/1182065598"}


def modele_blocs(bd: dict, titre: str, releve: float, principale, definitions: list, couleurs: dict, aspect: str,
                 pied: float, **reste) -> dict:
    """Modèle fait de blocs (`blocs`) : dictionnaire de construire. `couleurs` : {matériau du toit : nom du bloc où le
    mesurer sur la BD ORTHO} ; `reste` : clés facultatives (origine, emprise_hors, sommet_hors, pieces en plus…)."""
    pieces, mesures, (a, u, n, cap, _) = blocs(bd, releve, principale, definitions)
    par_nom = {v["nom"]: v["emprise"] for v in mesures}
    emprise = shapely.union_all(list(bd.values()))
    return {"repere": (a, u, n), "blocs": True, "titre": titre, "origine": principale.centroid, "cap_grille": cap,
            "pied": pied, "remplaces": sorted(bd), "emprise_bdtopo": emprise, "principale": principale,
            "pieces": pieces + reste.pop("pieces", []), "mesures": mesures + reste.pop("mesures", []),
            "sol": shapely.difference(emprise, reste["emprise_hors"][0]) if "emprise_hors" in reste else emprise,
            "porte_a_faux": "aucun", "couleurs": {k: par_nom[v] for k, v in couleurs.items()}, "unies": {},
            "planches": HORIZON_PLANCHES, "aspect": aspect, **reste}


# Siège CMA CGM, 1 quai Colbert (OSM way/69986143 : ancien siège de Delmas, 1998, 5 niveaux, toit plat). BD TOPO
# 64079350 (1 810 m²). MNS : toit à 28 m, une cour couverte basse au milieu (14,6 m, trou de l'emprise), un bout Est
# et une rive Nord à 25 m, un édicule de toit. Façade principale au Sud, sur le bassin (eau à 83 m au 165°).
CMA = {"BATIMENT0000000064079350": "8_14"}
CMA_PIED = 4.57           # MNT, médiane sous l'emprise


def cma_mur(releve: float) -> str:
    """Bout Ouest en verre sombre (pans tournés à moins de 45° du 270 grille), façades blanches ailleurs (passe)."""
    return "cma_verre" if abs((releve - 270.0 + 180.0) % 360.0 - 180.0) < 45.0 else "cma_facade"


CMA_BLOCS = [             # toits : MNS, médianes ; la cour couverte (14,6 m) est un trou de l'emprise de la BD TOPO
    ("edicule", (-52.0, -49.0, -3.0, 0.0), 30.80, cma_mur, "cma_toit"),   # MNS, maximum (sommet)
    ("bout_est", (-3.0, 20.0, -20.0, 30.0), 24.61, cma_mur, "cma_toit"),
    ("rive_nord", (-80.0, -3.0, -20.0, -10.0), 24.75, cma_mur, "cma_toit"),
    ("corps", (-80.0, -3.0, -10.0, 30.0), 28.17, cma_mur, "cma_toit"),
]


def cma(bd: dict) -> dict:
    g = bd["BATIMENT0000000064079350"]
    return modele_blocs(bd, "Siège CMA CGM du Havre", 180.0, g, CMA_BLOCS, {"cma_toit": "corps"},
                        "OSM way/69986143 (ancien siège de Delmas, 1998, 5 niveaux, toit plat)", CMA_PIED)


# Siège d'Haropa Port au Havre (OSM way/69985787, « Haropa Port | Le Havre », 38 m) : tour-lame et aile basse. BD TOPO
# 241150334 (806 m²), 241150315 (65 m²) et 241150305 (42 m²) : la lame ; 241150333 (747 m²) : l'aile basse, au Nord,
# que recouvre aussi le bâtiment d'OSM (714 m² en commun). Façade principale : le long côté Sud de la lame, vers
# l'avant-port (eau à 108 m au 184°).
HAROPA = {"BATIMENT0000000241150334": "8_14", "BATIMENT0000000241150315": "8_14",
          "BATIMENT0000000241150305": "8_14", "BATIMENT0000000241150333": "8_14"}
HAROPA_PIED = 5.22        # MNT, médiane sous la lame
HAROPA_BLOCS = [          # toits : MNS, médianes
    ("edicule", (16.0, 20.0, -10.0, -6.0), 43.64, "haropa_tour", "haropa_toit"),   # MNS, maximum (sommet)
    ("lame", (-10.0, 66.0, -15.0, 2.0), 42.35, "haropa_tour", "haropa_toit"),   # bout Ouest compris (MNS 32 à 39 m,
                                                                                # échancrure au sol de 4 × 6 m, ESTIME)
    ("bout_est", (66.0, 80.0, -15.0, 2.0), 38.60, "haropa_tour", "haropa_toit"),
    ("aile", (-10.0, 80.0, -60.0, -15.0), 11.96, "haropa_aile", "haropa_aile_toit"),
]


def haropa(bd: dict) -> dict:
    lame = shapely.union_all([bd[c] for c in sorted(HAROPA) if c != "BATIMENT0000000241150333"])
    principale = max(shapely.get_parts(lame), key=lambda p: p.area)
    return modele_blocs(bd, "Siège d'Haropa Port au Havre", 159.0, principale, HAROPA_BLOCS,
                        {"haropa_toit": "lame", "haropa_aile_toit": "aile"},
                        "OSM way/69985787 (« Haropa Port | Le Havre », bureaux, 38 m)", HAROPA_PIED)


# Docks Vauban (Wikipédia, « Docks Vauban » : entrepôts de 1846 à 1884, « briques, ardoises et verre de couverture »,
# centre commercial depuis 2009 ; OSM way/100119897 « Docks Vauban », toit à deux pans). BD TOPO 241138347 (31 067 m²),
# le seul bâtiment nommé dans la liste courte ; les autres docks voisins restent au bâti collé. MNS : au Sud, trois
# pavillons à deux pans (faîtage le long du quai) séparés par deux passages ouverts ; derrière, une halle basse à deux
# pans, une nef à deux pans, puis une bande de toits en sheds (prise à plat). Façade principale : le long côté Sud-Sud-
# Est, sur le bassin (eau à 98 m au 151°).
VAUBAN = {"BATIMENT0000000241138347": "8_15"}
VAUBAN_PIED = 4.44        # MNT, médiane sous l'emprise
VAUBAN_BLOCS = [          # bâtières : (égout, faîtage) ; MNS, moyenne des deux bandes de rive et bande du faîtage
    ("pavillon_ouest", (-10.0, 56.0, -24.0, -1.0), (18.34, 22.67), "docks_brique", "docks_toit"),
    ("pavillon_centre", (68.0, 132.0, -24.0, -1.0), (18.36, 22.80), "docks_brique", "docks_toit"),
    ("pavillon_est", (144.0, 230.0, -24.0, -1.0), (18.52, 23.92), "docks_brique", "docks_toit"),
    ("halle", (-10.0, 230.0, -42.0, -24.0), (14.87, 17.48), "docks_brique", "docks_toit"),
    ("nef", (-10.0, 230.0, -63.0, -42.0), (15.86, 20.04), "docks_brique", "docks_toit"),
    ("sheds", (-10.0, 230.0, -102.0, -63.0), 15.83, "docks_brique", "docks_toit"),   # sheds pris à plat (médiane)
    ("aile_nord", (60.0, 380.0, -126.0, -102.0), (14.40, 19.45), "docks_brique", "docks_toit"),
    ("dock_nord", (60.0, 257.0, -160.0, -126.0), 13.20, "docks_brique", "docks_toit"),   # pris à plat (médiane ;
                                                                                        # deux passages au sol compris)
]
VAUBAN_COUR = (257.0, 400.0, -200.0, -126.0)   # au-delà du bout Est du dock Nord (s ≈ 256 m) : le MNS voit le sol
VAUBAN_PASSAGES = ((56.0, 68.0), (132.0, 144.0))   # s : passages ouverts entre les pavillons, où le MNS voit le sol


def vauban(bd: dict) -> dict:
    g = bd["BATIMENT0000000241138347"]
    sq = repere(g, 158.0)[4]
    hors = shapely.union_all([*(sq(s0, s1, -24.0, 5.0) for s0, s1 in VAUBAN_PASSAGES), sq(*VAUBAN_COUR)])
    return modele_blocs(bd, "Docks Vauban", 158.0, g, VAUBAN_BLOCS, {"docks_toit": "halle"},
                        "Wikipédia, « Docks Vauban » ; OSM way/100119897", VAUBAN_PIED,
                        emprise_hors=(hors, "passages ouverts entre les pavillons du quai, et pointe Est de l'emprise "
                                            "au-delà du bout du dock Nord : le MNS du LiDAR HD y voit le sol, la BD "
                                            "TOPO les compte dans le bâtiment"))


# Cathédrale Notre-Dame du Havre (Wikipédia, « Cathédrale Notre-Dame du Havre » : 62,90 m sur 27,30 m hors tout ; tour
# vers 1540, à deux contreforts par angle, couronnée d'une croupe polygonale ; façade en pierre de Caen « teinte
# brune », tour en pierre de Vernon « gris clair et blanc », murs en pierre de Saint-Maximin ; toit d'ardoise à
# balustrade ; OSM way/69981367, « cathedral », toit à deux pans). BD TOPO 239669061 (1 968 m², « Eglise ») : la nef,
# et 239669060 (134 m²) : la tour, au Sud-Ouest. MNS : collatéraux à 13,5 m, vaisseau central à deux pans, croisée,
# chevet bas ; tour terminée par une pyramide (sommet du MNS). Façade principale : le long côté Sud (eau au
# Sud-Est) ; origine à l'aplomb de la tour, l'amer (charte, question 13).
CATHEDRALE = {"BATIMENT0000000239669061": "8_14", "BATIMENT0000000239669060": "8_14"}
CATHEDRALE_PIED = 4.82        # MNT, médiane sous la nef
CATHEDRALE_TOUR_CORPS = 28.6  # MNS, bandes de 1 m le long des deux faces Nord et Sud de la tour (28,5 et 28,7) : haut
                              # des murs
CATHEDRALE_CROUPE = (4.5, 34.5)   # croupe polygonale : demi-largeur ESTIME (terrasse à balustrade autour, d'après
                              # Wikipédia) ; haut = MNS, bande de 1 m au milieu de la tour (34,5)
CATHEDRALE_FLECHE = (1.0, 39.55)  # lanterne et petite flèche : demi-largeur ESTIME ; pointe = MNS, maximum
CATHEDRALE_BLOCS = [          # vaisseau : (égout, faîtage), MNS, moyenne des deux bandes de rive et bande du faîtage
    ("vaisseau", (-37.0, 27.0, -21.0, -11.0), (19.23, 24.45), "cathedrale_nef", "cathedrale_toit"),
    ("croisee", (-1.0, 3.0, -31.0, 0.0), 17.34, "cathedrale_nef", "cathedrale_toit"),
    ("collateraux", (-37.0, 21.0, -31.0, 0.0), 13.48, "cathedrale_nef", "cathedrale_toit"),
    ("chevet", (21.0, 45.0, -35.0, 2.0), 9.05, "cathedrale_nef", "cathedrale_toit"),
]


def cathedrale(bd: dict) -> dict:
    emprise = shapely.union(bd["BATIMENT0000000239669061"], bd["BATIMENT0000000239669060"])
    # contours de la BD TOPO (décrochements des contreforts) simplifiés à 0,25 m pour les volumes ; le contrôle
    # d'emprise reste fait contre la BD TOPO telle quelle
    nef, tour = (shapely.simplify(bd[c], 0.25) for c in ("BATIMENT0000000239669061", "BATIMENT0000000239669060"))
    nef_seule = shapely.difference(nef, tour)
    centre = np.array([tour.centroid.x, tour.centroid.y])
    (r1, h1), (r2, h2) = CATHEDRALE_CROUPE, CATHEDRALE_FLECHE
    croupe, fleche = cone(centre, r1, CATHEDRALE_TOUR_CORPS, h1), cone(centre, r2, h1, h2)

    def haut_tour(xy):
        r = np.hypot(*(xy - centre).T)
        return np.maximum.reduce([np.full(len(r), CATHEDRALE_TOUR_CORPS),
                                  h1 - (h1 - CATHEDRALE_TOUR_CORPS) * r / r1, h2 - (h2 - h1) * r / r2])
    m = modele_blocs({"BATIMENT0000000239669061": nef_seule}, "Cathédrale Notre-Dame du Havre", 183.0, nef,
                     CATHEDRALE_BLOCS, {"cathedrale_toit": "collateraux"},
                     "Wikipédia, « Cathédrale Notre-Dame du Havre » ; OSM way/69981367", CATHEDRALE_PIED,
                     pieces=[{"emprise": tour, "haut": CATHEDRALE_TOUR_CORPS, "mur": "cathedrale_tour", "toit": None},
                             {"emprise": tour, "maillages": {"cathedrale_fleche": coller([croupe, fleche])}}],
                     mesures=[{"nom": "tour", "emprise": tour, "haut": haut_tour}],
                     origine=tour.centroid, origine_methode="centroïde de l'emprise de la tour (BD TOPO 239669060), "
                                                            "l'amer, au sol")
    m["couleurs"]["cathedrale_fleche"] = tour
    m |= {"remplaces": sorted(CATHEDRALE), "emprise_bdtopo": emprise, "sol": shapely.union(nef, tour)}
    return m


# Cloche des Dockers, pointe de l'Escaut, quai de la Meuse (OSM way/74741639, « Cloche Des Dockers »,
# building:shape=tower, 15 m, contour décalé de 4 m au Nord ; office de tourisme du Havre : « depuis 1911 »). BD TOPO
# 338716802 (33 m², « Tour, donjon », 21,3 m). MNS : un seul objet d'environ 7 m de large, à dessus bombé de 28 à 32 m
# NM ; BD ORTHO : dessus clair (195, 196, 190), pas de végétation. Volume : fût prismatique sur l'emprise couronné d'un
# dôme octogonal. Reprise du 19/11/2026 (passe Google Earth des bassins, et Google Earth regardé seulement par l'agent) :
# tour de pierre grise couronnée d'un dôme arrondi sombre ; la tour paraît environ quatre fois plus haute que les
# bâtiments de deux niveaux du quai, ce qui tient le MNS (32 m NM) contre les 15 m d'OSM (question 36). Couleurs unies,
# ESTIME (aspect regardé) ; la médiane de la BD ORTHO sur 33 m² au pied d'une tour de 27 m (image non redressée) ne fait
# pas foi pour le dôme. Façade principale au Nord-Nord-Est, côté bassin (eau à 36 m au 356°).
CLOCHE_MUR = (150, 148, 142)   # ESTIME : pierre grise
CLOCHE_DOME = (78, 86, 94)     # ESTIME : dôme gris sombre (zinc ou ardoise)
CLOCHE = {"BATIMENT0000000338716802": "8_15"}
CLOCHE_PIED = 4.83        # MNT, médiane sous l'emprise
CLOCHE_FUT = 27.58        # MNS, 10e centile sur l'emprise en retrait de 0,5 m : haut du fût. ESTIME (le MNS montre
                          # un dessus bombé de 28 à 32 m, sans rive nette)
CLOCHE_POINTE = 32.24     # MNS, maximum
CLOCHE_DOME_R = 0.75      # rayon du dôme / rayon du fût. ESTIME : MNS par anneaux de 0,5 m autour du centre, 31,1 m à
                          # 1,25 m, 28,7 m à 2,25 m, 26,1 m à 2,75 m (fût de 3,43 m de rayon équivalent)


def cloche(bd: dict) -> dict:
    (g,) = shapely.get_parts(bd["BATIMENT0000000338716802"])
    centre = np.array([g.centroid.x, g.centroid.y])
    rayon = float(np.sqrt(g.area / (2.0 * np.sqrt(2.0))))

    def haut(xy):   # dôme : quart d'ellipse de rayon CLOCHE_DOME_R × rayon et de hauteur CLOCHE_POINTE − CLOCHE_FUT
        r = np.minimum(np.hypot(*(xy - centre).T) / (CLOCHE_DOME_R * rayon), 1.0)
        return CLOCHE_FUT + (CLOCHE_POINTE - CLOCHE_FUT) * np.sqrt(1.0 - r * r)
    a, u, n, cap, _ = repere(g, 15.0)   # pan de 23,3° : le plus près du Nord dont le côté passe pour grand axe
    return {"repere": (a, u, n), "titre": "Cloche des Dockers", "origine": g.centroid, "cap_grille": cap,
            "pied": CLOCHE_PIED, "remplaces": sorted(CLOCHE), "emprise_bdtopo": g, "principale": g,
            "pieces": [{"emprise": g, "maillages": {"cloche_dome": dome(centre, CLOCHE_DOME_R * rayon, CLOCHE_FUT,
                                                                       CLOCHE_POINTE)}},
                       {"emprise": g, "haut": CLOCHE_FUT, "mur": "cloche_fut", "toit": "cloche_fut"}],
            "sol": g, "mesures": [{"nom": "tour", "emprise": g, "haut": haut, "retrait": 0.5}],
            "porte_a_faux": "aucun", "couleurs": {}, "unies": {"cloche_fut": CLOCHE_MUR, "cloche_dome": CLOCHE_DOME},
            "planches": HORIZON_PLANCHES,
            "aspect": "OSM way/74741639 (tour) ; Google Earth, regardé seulement (19/11/2026)"}


# Terminal croisières de la pointe de Floride (OSM way/202013122 « Cruise Terminal », node/2119981961 « Le Havre
# Verrazzano Terminal Croisières ») : deux hangars. BD TOPO 241150306 (11 170 m², « Industriel », OSM way/69735977
# « warehouse ») et 241150318 (5 030 m²). MNS : toits plats à 13 et 15 m ; le bout Est du grand hangar (s > 161 m)
# n'est plus qu'au sol (chantier voisin, OSM way/1415202473 « construction », et bâtiment neuf way/1450942545 de 2025,
# hors du modèle). Façade principale : le long côté Sud-Sud-Ouest du grand hangar, vers le poste à quai (eau à 59 m
# au 205°).
CROISIERES = {"BATIMENT0000000241150306": "8_14", "BATIMENT0000000241150318": "8_14"}
CROISIERES_PIED = 5.17    # MNT, médiane sous le grand hangar
CROISIERES_TOIT_B = 13.26  # MNS, médiane : grand hangar
CROISIERES_TOIT_A = 14.68  # MNS, médiane hors des lanterneaux : petit hangar
# Petit hangar : dix lanterneaux à deux pans en travers, tous les 12 m (MNS, profil le long du hangar dans le repère
# de son pignon Ouest, relèvement 263° : faîtes à q = −113,5 + 12 k m), larges de 5 m (montée de 14,7 à 15,8 m sur
# 2,5 m) ; faîtage = 90e centile du MNS sur la bande de 1 m du faîte (16,0 à 16,2 m ; la médiane, 15,7 à 15,8 m, est
# écrêtée par la pente dans la bande).
CROISIERES_LANTERNEAUX = (263.0, -113.5, 12.0, 10, 2.5, 16.16)   # repère, premier faîte, pas, nombre, demi-largeur,
                                                                   # faîtage
CROISIERES_MAT = ((604361.2, 471182.4), 2.0)   # MNS : objet de 1,5 m de large monté à 21,5 m sur le toit du petit
                          # hangar (13 mailles au-dessus de 16,5 m) : mât ou cheminée, omis par la charte
CROISIERES_DETRUIT = 161.0   # m : s au-delà duquel le MNS voit le sol dans le grand hangar (grille du MNS)


def croisieres(bd: dict) -> dict:
    b, a_ = bd["BATIMENT0000000241150306"], bd["BATIMENT0000000241150318"]
    sq = repere(b, 197.0)[4]
    hors = sq(CROISIERES_DETRUIT, 400.0, -200.0, 50.0)
    releve, q1, pas, nombre, demi, faitage = CROISIERES_LANTERNEAUX
    aa, _, na, _, sqa = repere(a_, releve)
    lanterneaux, mesures = [], []
    for k in range(nombre):
        c = q1 + k * pas
        rect = sqa(-50.0, 100.0, c - demi, c + demi)
        pieces, haut = batiere(rect, a_, aa, na, CROISIERES_TOIT_A, faitage, c - demi, c + demi, "hangar_bardage",
                               "croisieres_lanterneau")
        lanterneaux += [p | {"bas": CROISIERES_TOIT_A} for p in pieces]
        mesures.append({"nom": f"lanterneau_{k + 1}", "emprise": shapely.intersection(rect, a_), "haut": haut,
                        "retrait": 0.5})
    plat = shapely.difference(a_, shapely.union_all([sqa(-50.0, 100.0, q1 + k * pas - demi - 0.5,
                                                         q1 + k * pas + demi + 0.5) for k in range(nombre)]))
    return modele_blocs(bd, "Terminal croisières du Havre, pointe de Floride", 197.0, b,
                        [("hangar_a", a_, CROISIERES_TOIT_A, "hangar_bardage", "croisieres_toit"),
                         ("hangar_b", shapely.difference(b, hors), CROISIERES_TOIT_B, "hangar_bardage", "croisieres_toit")],
                        {"croisieres_toit": "hangar_b", "croisieres_lanterneau": "hangar_a"}, "OSM way/69735977 (« warehouse »), way/202013122", CROISIERES_PIED,
                        pieces=lanterneaux, mesures=[{"nom": "hangar_a_hors_lanterneaux", "emprise": plat,
                                                      "haut": CROISIERES_TOIT_A}] + mesures,
                        emprise_hors=(hors, "bout Est du grand hangar : le MNS du LiDAR HD y voit le sol (chantier "
                                            "voisin, OSM way/1415202473), la BD TOPO le compte encore"),
                        sommet_hors=(shapely.Point(CROISIERES_MAT[0]).buffer(CROISIERES_MAT[1]),
                                     "mât ou cheminée sur le toit du petit hangar (MNS 21,5 m, toit à 14,8 m) : omis "
                                     "par la charte, comme les antennes"))


# Usine Siemens Gamesa de pales et nacelles d'éoliennes en mer, quai Joannès Couvert (OSM way/1189616297, « Siemens
# Gamesa », hangar). BD TOPO 2275765093 (49 446 m²) et 2275765092 (11 833 m²), « Industriel ». MNS : grande halle à
# 23 m, haute halle de 33 m au bout Est, et la halle Ouest à 26 et 22 m. Façade principale : le long côté Sud, sur le
# quai (eau à 129 m au 188°).
SIEMENS = {"BATIMENT0000002275765093": "8_15", "BATIMENT0000002275765092": "8_15"}
SIEMENS_PIED = 5.76       # MNT, médiane sous la grande halle
SIEMENS_BLOCS = [         # toits : MNS, médianes
    ("halle_haute", (285.0, 420.0, -45.5, -4.0), 33.17, "siemens_bardage", "siemens_toit"),
    ("halle", (-120.0, 420.0, -130.0, 40.0), 23.35, "siemens_bardage", "siemens_toit"),
    ("ouest_haute", (-345.0, -225.0, -14.0, 40.0), 26.17, "siemens_bardage", "siemens_toit"),
    ("ouest", (-345.0, -225.0, -130.0, -14.0), 21.61, "siemens_bardage", "siemens_toit"),
]
SIEMENS_RIVE = ((285.0, 420.0, -44.25, -42.5), 34.20)   # rive Nord de la haute halle (acrotère ou chéneau) : MNS,
                          # médianes de 34,1 à 34,3 m par bandes de 0,5 m de q = −44 à −42,5 m, de s = 290 à 400 m ; la
                          # rive Sud n'en a pas (32,9 m)


def siemens(bd: dict) -> dict:
    principale = bd["BATIMENT0000002275765093"]
    rive = shapely.intersection(repere(principale, 189.0)[4](*SIEMENS_RIVE[0]), principale)
    return modele_blocs(bd, "Usine Siemens Gamesa du Havre", 189.0, principale, SIEMENS_BLOCS,
                        {"siemens_toit": "halle"}, "OSM way/1189616297 (« Siemens Gamesa », hangar)", SIEMENS_PIED,
                        pieces=[{"emprise": rive, "bas": SIEMENS_BLOCS[0][2], "haut": SIEMENS_RIVE[1],
                                 "mur": "siemens_bardage", "toit": "siemens_toit"}],
                        mesures=[{"nom": "rive_haute", "emprise": rive, "haut": SIEMENS_RIVE[1], "retrait": 0.25}])


# ---------------------------------------------------------------------------------------------------------------------
# Bâtiments notables vus de l'eau (décision d'ETDEL du 19/11/2026), relevés par la passe Google Earth de Sainte-Adresse
# (journal monde_passe_google_earth_sainte_adresse) : même méthode que la ligne d'horizon ; planches à part.
NOTABLES_PLANCHES = PLANCHES.parent / "monde_modeles_notables"
# IGN, LiDAR HD, extrait de la zone le_havre (Licence Ouverte 2.0) : celui de port_2000 s'arrête à 0,0996° E.
LIDAR_LE_HAVRE = TELE / "ign_lidar_hd_le_havre"


def arrondi(a, u, n, s0: float, s1: float, q0: float, q1: float, r: float):
    """Rectangle (s0, s1) × (q0, q1) du repère (a, u, n) à coin (s1, q1) arrondi de rayon r (quart de cercle, 4 pans)."""
    arc = [(s1 - r + r * np.sin(t), q1 - r + r * np.cos(t)) for t in np.radians(np.linspace(90.0, 0.0, 5))]
    return shapely.Polygon([a + s * u + q * n for s, q in [(s0, q0), (s1, q0), *arc, (s0, q1)]])


# Immeuble blanc à gradins au pied de la digue Nord, boulevard Clemenceau (LHV-BUISGL-8454 du maître le_havre). BD TOPO
# 2221718463 (2 528 m², « Résidentiel », planimétrie par image satellite à 10 m près, hauteur 10,3 m : tracé grossier,
# cour comprise) ; OSM way/1190177945 (« apartments », 6 niveaux, sans nom ni source) suit le MNS au mètre près. Aucune
# source lue ne le nomme. Aspect regardé dans Google Earth (19/11/2026, regardé seulement, rien d'enregistré ni de
# décalqué) : bandeaux blancs continus de garde-corps et bandes vitrées sombres à chaque étage, proue arrondie au
# Sud-Ouest, étages en retrait vers le Sud et vers la cour, terrasse basse végétalisée au Sud. MNS : aile Ouest et aile
# Sud à 27 m, en L autour d'une cour au sol à l'Est ; gradins de 24 et 19 m vers la cour, de 24 et 13 m vers le Sud,
# socle de 10 m au bout Sud ; attique en L de 1,7 à 2,1 m sur le toit. Repère : le côté Ouest de la BD TOPO (s du Nord au Sud,
# q vers l'Ouest) ; la façade réelle est 2 à 3 m à l'Ouest de ce côté (MNS, s de 18 à 52 m), non suivie : le plan reste
# dans l'emprise de la BD TOPO. Façade principale : l'Ouest, sur l'avant-port.
GRADINS = {"BATIMENT0000002221718463": "8_14"}
GRADINS_PIED = 5.56       # MNT, médiane sous l'emprise
GRADINS_PROUE = 8.0       # m : rayon de la proue arrondie de la masse de 27 m. ESTIME : MNS, rive Sud du toit à s = 56,5
                          # m au droit du côté Ouest, 58,5 m à 8 m en dedans, 60 m au-delà de 14 m
GRADINS_BLOCS = [         # toits : MNS, médianes ; limites lues sur le MNS au pas de 1 m dans le repère
    ("attique_ouest", (34.0, 50.0, -6.5, -3.5), 28.79, "gradins_facade", "gradins_toit"),
    ("attique_sud", (50.0, 54.5, -20.5, -3.5), 28.42, "gradins_facade", "gradins_toit"),
    ("corps", "proue", 26.72, "gradins_facade", "gradins_toit"),   # cadre : arrondi (gradins) ; aile Sud jointe
    ("gradin_24_nord", (7.0, 42.0, -18.0, -14.5), 23.96, "gradins_facade", "gradins_toit"),
    ("gradin_19_nord", (5.0, 22.0, -24.0, -18.0), 19.13, "gradins_facade", "gradins_toit"),
    ("gradin_24_sud", (42.0, 62.0, -32.0, -25.0), 23.86, "gradins_facade", "gradins_toit"),
    ("terrasse_13", (48.0, 67.0, -44.0, 0.0), 12.93, "gradins_facade", "gradins_terrasse"),
    ("socle_10", (67.0, 72.0, -22.0, 0.0), 10.39, "gradins_facade", "gradins_terrasse"),
]


def gradins(bd: dict) -> dict:
    g = bd["BATIMENT0000002221718463"]
    a, u, n, _, sq = repere(g, 285.0)
    corps = shapely.union(arrondi(a, u, n, 7.0, 60.0, -14.5, 0.0, GRADINS_PROUE), sq(42.0, 60.0, -25.0, -14.5))
    definitions = [(nom, corps if cadre == "proue" else cadre, *reste) for nom, cadre, *reste in GRADINS_BLOCS]
    pris = shapely.union_all([corps if c == "proue" else sq(*c) for _, c, *_ in GRADINS_BLOCS])
    return modele_blocs(bd, "Immeuble à gradins de la digue Nord (Le Havre)", 285.0, g, definitions,
                        {"gradins_toit": "corps", "gradins_terrasse": "terrasse_13"},
                        "Google Earth, regardé seulement (19/11/2026) ; OSM way/1190177945 (« apartments », 6 niveaux)",
                        GRADINS_PIED, lidar=LIDAR_LE_HAVRE, planches=NOTABLES_PLANCHES,
                        # élargie de 1 µm : sans les arêtes nulles que laisserait la différence dans l'emprise jugée
                        emprise_hors=(shapely.buffer(shapely.difference(g, pris), 1e-6),
                                      "cour à l'Est, bande Nord et bout Sud de l'emprise de la BD TOPO (tracé satellite à "
                                      "10 m près) : le MNS du LiDAR HD y voit le sol"))


# Lot 2 (19/11/2026) : bâtiments notables du tableau monde_batiments_notables (priorités 4 à 13), même méthode. Sautés :
# Porte Océane (PDM-BUISGL-1504, BD TOPO 239665504), entièrement sous le modèle perret_porte_oceane de la banque ;
# piscine du cours de la République (PDM-BUISGL-7332), sans LiDAR HD sur le disque à son droit. Aspect regardé dans
# Google Earth (19/11/2026, regardé seulement, rien d'enregistré ni de décalqué) : ESTIME, comme les façades dessinées.
FACADES |= {
    # CCI Seine Estuaire : mur-rideau bleu-gris sur toutes les faces, montants clairs.
    "cci_rideau": {"pixels": (128, 128), "travee_m": 6.0, "etage_m": 7.0, "motif": {
        "fond": VITRE_BLEUE, "rangs": 2, "montants": (4, MONTANT_CLAIR), "bandes": [(0.0, 0.08, MONTANT_CLAIR)]}},
    # Novotel : façades claires, fenêtres régulières, un étage de 3 m par rang.
    "novotel_facade": {"pixels": (128, 128), "travee_m": 6.0, "etage_m": 6.0, "motif": {
        "fond": ENDUIT, "rangs": 2, "baies": 3, "baie": (0.55, 0.5, 0.25), "vitre": VITRE}},
    # Docks Océane : ancien dock, murs gris clair, baies hautes.
    "docks_oceane_mur": {"pixels": (128, 128), "travee_m": 6.0, "etage_m": 12.0, "motif": {
        "fond": BETON, "rangs": 1, "baies": 1, "baie": (0.4, 0.25, 0.55), "vitre": (60, 64, 68),
        "bandes": [(0.0, 0.04, (150, 150, 146))]}},
    # Hôtel Homberg : brique, fenêtres hautes, cordons de pierre.
    "homberg_brique": {"pixels": (128, 128), "travee_m": 6.0, "etage_m": 7.0, "motif": {
        "fond": BRIQUE, "rangs": 2, "baies": 2, "baie": (0.35, 0.6, 0.2), "vitre": (52, 50, 50),
        "bandes": [(0.0, 0.05, PIERRE_CAEN)]}},
    # Gare du Havre : béton clair, grandes baies verticales.
    "gare_beton": {"pixels": (128, 128), "travee_m": 6.0, "etage_m": None, "motif": {
        "fond": (206, 198, 182), "baies": 2, "baie": (0.45, 0.62, 0.22), "vitre": VITRE,
        "bandes": [(0.0, 0.06, (184, 176, 162))]}},
    # Tour Elithis : panneaux blancs à facettes, bandes vitrées.
    "elithis_facade": {"pixels": (128, 128), "travee_m": 6.0, "etage_m": 6.0, "motif": {
        "fond": (232, 232, 228), "rangs": 2, "baies": 2, "baie": (0.7, 0.45, 0.3), "vitre": VITRE}},
    # Bains des Docks : boîte gris clair à rares baies carrées.
    "bains_facade": {"pixels": (128, 128), "travee_m": 12.0, "etage_m": None, "motif": {
        "fond": (190, 190, 186), "baies": 2, "baie": (0.12, 0.12, 0.35), "vitre": (60, 64, 68)}},
    # Muséum (ancien palais de justice) : pierre claire, hautes fenêtres.
    "museum_pierre": {"pixels": (128, 128), "travee_m": 4.0, "etage_m": 8.0, "motif": {
        "fond": PIERRE_VERNON, "rangs": 2, "baies": 1, "baie": (0.4, 0.6, 0.2), "vitre": (60, 62, 70),
        "bandes": [(0.0, 0.05, (190, 188, 178))]}},
}


def modele_simple(cle: str, titre: str, releve: float, definitions: list, couleurs: dict, aspect: str, pied: float,
                  **reste) -> callable:
    """Fonction de modèle pour MODELES : blocs sur l'emprise de la BD TOPO `cle`, planches du lot des notables."""
    def definir(bd: dict) -> dict:
        autres, blocs_ = dict(reste), definitions
        if "hors" in autres:   # parts de l'emprise au sol au MNS : rectangles (s0, s1, q0, q1) du repère, ôtés des blocs
            sq = repere(bd[cle], releve)[4]
            hors = shapely.union_all([sq(*r) for r in autres.pop("hors")])
            autres["emprise_hors"] = (hors, "cours dans l'emprise de la BD TOPO : le MNS du LiDAR HD y voit le sol")
            blocs_ = [(nom, shapely.difference(sq(*c) if isinstance(c, tuple) else c, hors), *r)
                      for nom, c, *r in definitions]
        return modele_blocs(bd, titre, releve, bd[cle], blocs_, couleurs, aspect, pied,
                            planches=NOTABLES_PLANCHES, **autres)
    return definir


# CCI Seine Estuaire, quai George V (OSM way/70405935, « office », 25 m). BD TOPO 241137391 (1 969 m², « Commercial et
# services »). MNS : barre haute le long de la rue, toit à trois paliers de 25, 31 et 28,5 m (31 m prolongé aux deux
# bouts), aile basse de 16 à 21 m vers le bassin (eau à 16 m au 239°). Repère : côté au 248°, vers le bassin.
CCI = {"BATIMENT0000000241137391": "8_15"}
CCI_BLOCS = [
    ("barre_haute", (-61.0, 26.0, -10.5, -6.0), 30.66, "cci_rideau", "cci_toit"),
    ("barre_ouest", (-61.0, 26.0, -17.0, -10.5), 24.98, "cci_rideau", "cci_toit"),
    ("barre_est", (-61.0, 26.0, -6.0, -1.5), 28.28, "cci_rideau", "cci_toit"),
    ("aile_bassin", (-61.0, 26.0, -1.5, 32.0), 18.15, "cci_rideau", "cci_toit"),
]
# Novotel Le Havre Centre Gare (OSM way/69985999, « hotel »). BD TOPO 241156839 (1 381 m²). MNS : corps à 26 m, édicule
# de 29 à 30 m, aile basse de 11 à 12 m au Nord-Ouest. Façade : le côté Sud (eau à 47 m au 182°).
NOVOTEL = {"BATIMENT0000000241156839": "8_15"}
NOVOTEL_BLOCS = [
    ("edicule", (9.5, 15.5, -13.0, -9.5), 30.16, "novotel_facade", "novotel_toit"),   # MNS, maximum (sommet)
    ("edicule_bas", (8.0, 26.0, -12.0, -8.0), 28.61, "novotel_facade", "novotel_toit"),
    ("corps", (-2.5, 46.0, -50.0, 2.0), 25.79, "novotel_facade", "novotel_toit"),
    ("aile_basse", (-23.0, -2.5, -50.0, 2.0), 11.31, "novotel_facade", "novotel_toit"),
]
# Docks Océane (OSM way/70406101, salle de sports ; Wikidata Q3033479), ancien dock du quai Frissard. BD TOPO 241136888
# (4 295 m²). MNS : quatre travées de sheds de 12 m en travers du grand côté (faîte au départ de chaque travée, qui
# descend vers la suivante), toits à plat à chaque bout. Façade : le grand côté au 338°, vers le bassin (eau à 60 m au
# 313°).
OCEANE = {"BATIMENT0000000241136888": "8_15"}
OCEANE_SHEDS = (13.0, 11.65, 4, 21.8, 17.9)   # s du premier faîte, pas, nombre, faîte, bas du pan. MNS, profil le long de s
# (médianes en travers par pas de 1 m) : faîtes à s = 13, 24,7, 36,3 et 48 m ; pan de 0,335 m/m depuis 21,7 m (21,8 m :
# 90e centile de la bande du faîte) ; bas prolongé au pied du faîte suivant (le MNS adoucit le saut sur 2 m)
OCEANE_BOUTS = (18.67, 18.66)                # toits plats des bouts Ouest (s < 13) et Est (après les sheds), MNS


def oceane(bd: dict) -> dict:
    g = bd["BATIMENT0000000241136888"]
    a, u, n, _, sq = repere(g, 337.5)
    s0, pas, nombre, faite, bas = OCEANE_SHEDS
    definitions = [("bout_ouest", (-2.0, s0, -64.0, 3.0), OCEANE_BOUTS[0], "docks_oceane_mur", "oceane_toit")]
    for k in range(nombre):   # pan plan : faîte à s = s0 + k pas, bas à la travée suivante
        debut = s0 + k * pas
        definitions.append((f"shed_{k + 1}", (debut, debut + pas, -64.0, 3.0),
                            lambda xy, d=debut: faite - (faite - bas) * ((xy - a) @ u - d) / pas,
                            "docks_oceane_mur", "oceane_toit"))
    definitions.append(("bout_est", (s0 + nombre * pas, 76.0, -64.0, 3.0), OCEANE_BOUTS[1], "docks_oceane_mur",
                        "oceane_toit"))
    return modele_blocs(bd, "Docks Océane", 337.5, g, definitions, {"oceane_toit": "bout_est"},
                        "OSM way/70406101 ; Wikidata Q3033479", 4.37, planches=NOTABLES_PLANCHES)


# Hôtel Homberg, ancienne infirmerie Saint-Louis (Mérimée PA00100712, monument historique inscrit ; Wikidata
# Q84211382). BD TOPO 239668668 (1 183 m², 260 sommets) : une seule barre de 9,5 m, droite sur 62 m puis courbe ; MNS :
# toit à deux pans, faîtage au milieu. Repère : le grand côté au 18° (eau à 25 m au 307°) ; faîtage relevé sur le MNS
# (pas de 2 m) en quatre segments, (s, q) du repère.
HOMBERG = {"BATIMENT0000000239668668": "8_14"}
HOMBERG_FAITAGE = ((-3.0, -4.0), (62.0, -4.0), (80.0, 4.5), (96.0, 18.0), (115.0, 40.5))
HOMBERG_LARGEUR = 9.5       # m : largeur de la barre (emprise de 1 183 m² sur 125 m de faîtage)
HOMBERG_TOIT = ((22.3, 25.4), (22.3, 25.4), (22.3, 26.2), (22.3, 26.2))   # égout et faîtage par segment : MNS,
                            # bandes de 1 m le long des rives (22,5 et 22,2) et du faîtage (25,3 ; 26,0 à 26,6 sur la courbe)


def homberg(bd: dict) -> dict:
    g = bd["BATIMENT0000000239668668"]
    volumes = shapely.simplify(g, 0.5)   # contour de 260 sommets simplifié à 0,5 m pour les volumes (contrôle sur la
    a, u, n, cap, _ = repere(g, 18.0)    # BD TOPO telle quelle)
    pieces, mesures, pris = [], [], shapely.Polygon()
    for k, (p, q) in enumerate(zip(HOMBERG_FAITAGE[:-1], HOMBERG_FAITAGE[1:])):
        p0, p1 = a + p[0] * u + p[1] * n, a + q[0] * u + q[1] * n
        ub = (p1 - p0) / np.linalg.norm(p1 - p0)
        nb = np.array([ub[1], -ub[0]])
        demi = HOMBERG_LARGEUR / 2
        bout = 0.0 if k == len(HOMBERG_FAITAGE) - 2 else demi   # recouvrement au coude, ôté du segment suivant
        rect = shapely.Polygon([p0 + s * ub + t * nb for s, t in ((0.0, -demi), (np.linalg.norm(p1 - p0) + bout, -demi),
                                                                 (np.linalg.norm(p1 - p0) + bout, demi), (0.0, demi))])
        rect = shapely.difference(rect, pris)
        pris = shapely.union(pris, rect)
        parts, haut = batiere(rect, volumes, p0, nb, *HOMBERG_TOIT[k], -demi, demi, "homberg_brique", "homberg_toit")
        pieces += parts
        mesures.append({"nom": f"segment_{k + 1}", "emprise": shapely.intersection(rect, volumes), "haut": haut})
    reste = shapely.difference(volumes, pris)   # bouts de l'emprise hors des bandes : toit à l'égout
    if reste.area > 1.0:
        pieces.append({"emprise": shapely.union_all([p for p in shapely.get_parts(shapely.make_valid(reste))
                                                     if p.geom_type == "Polygon" and p.area > 0.01]),
                       "haut": HOMBERG_TOIT[0][0], "mur": "homberg_brique", "toit": "homberg_toit"})
    return {"repere": (a, u, n), "blocs": True, "titre": "Hôtel Homberg, ancienne infirmerie Saint-Louis",
            "origine": g.centroid, "cap_grille": cap, "pied": 4.33, "remplaces": sorted(bd), "emprise_bdtopo": g,
            "principale": g, "pieces": pieces, "mesures": mesures, "sol": volumes, "porte_a_faux": "aucun",
            "couleurs": {"homberg_toit": g}, "unies": {}, "planches": NOTABLES_PLANCHES,
            "aspect": "Mérimée PA00100712 ; Wikidata Q84211382"}


# Gare du Havre (OSM way/70988024 « train_station » ; ACR, label Architecture contemporaine remarquable 2001). BD TOPO
# 241156866 (4 048 m²) : le bâtiment voyageurs, non la halle des quais (autre emprise). MNS : hall de 22 à 24 m, en
# losange dans l'emprise, ailes et galerie le long des voies à 13 m. Façade : le côté au 160° (eau à 147 m au 163°).
GARE = {"BATIMENT0000000241156866": "9_15"}
GARE_HALL = ((-50.0, 8.0), (-40.0, 28.0), (-2.0, 0.0), (-19.0, -19.0))   # (s, q) : contour du palier de 22-24 m, MNS
GARE_TOITS = (21.05, 12.61, 24.1)   # hall hors faîte, ailes, faîte du hall (palier de plus de 23,9 m : s de −39 à −12 m,
                            # q de −8,5 à 18,5 m) : MNS, médianes


def gare(bd: dict) -> dict:
    g = bd["BATIMENT0000000241156866"]
    a, u, n, _, sq = repere(g, 160.0)
    hall = shapely.Polygon([a + s * u + q * n for s, q in GARE_HALL])
    return modele_blocs(bd, "Gare du Havre", 160.0, g,
                        [("faite", shapely.intersection(hall, sq(-39.0, -12.0, -8.5, 18.5)), GARE_TOITS[2], "gare_beton",
                          "gare_toit"),
                         ("hall", hall, GARE_TOITS[0], "gare_beton", "gare_toit"),
                         ("ailes", shapely.buffer(g, 1.0), GARE_TOITS[1], "gare_beton", "gare_toit")],
                        {"gare_toit": "hall"}, "OSM way/70988024 ; ACR (label 2001)", 3.85, planches=NOTABLES_PLANCHES)


# Tour Elithis (OSM way/1198640966 : Coldefy & Associés, 15 niveaux, 2025). BD TOPO 2493739025 (425 m², « Processus IA
# métrique » à 5 m près). MNS : tour à 52 m, tête en terrasses découpées au Sud. Façade : le côté au 183° (eau à 427 m
# au 192°).
ELITHIS = {"BATIMENT0000002493739025": "8_15"}
ELITHIS_BLOCS = [
    ("edicule", (12.5, 16.5, -13.5, -10.0), 52.95, "elithis_facade", "elithis_toit"),   # MNS, maximum (sommet)
    ("tour", (-2.0, 20.0, -21.0, 2.0), 51.95, "elithis_facade", "elithis_toit"),
    ("tete_ouest", (20.0, 34.0, -21.0, -8.0), 51.93, "elithis_facade", "elithis_toit"),
    ("tete_est", (20.0, 34.0, -8.0, 2.0), 45.88, "elithis_facade", "elithis_toit"),
]
# Les Bains des Docks (Jean Nouvel, 2008 ; OSM way/129760326, 10,6 m ; Wikidata Q3230929), quai de la Réunion. BD TOPO
# 220005648 (3 795 m², photogrammétrie) : la boîte et le mur Ouest du bassin extérieur, bassin hors de l'emprise.
# MNS : boîte à 14-15 m, volume haut de 17 m, creux à 10-11 m. Façade : le grand côté au 338° (eau à 31 m au 2°).
BAINS = {"BATIMENT0000000220005648": "8_15"}
BAINS_BLOCS = [
    ("volume_haut", (53.0, 73.0, -29.0, -18.0), 17.3,   # MNS : 107 mailles de 17,0 à 17,7 m en bordure (acrotère,
                                                       # ESTIME), médiane 16,5 m
     "bains_facade", "bains_toit"),
    ("creux", (74.0, 86.0, -38.0, -22.0), 9.99, "bains_facade", "bains_toit"),
    ("boite", (-3.0, 92.0, -40.0, 2.0), 14.26, "bains_facade", "bains_toit"),
    ("mur_ouest", (22.0, 92.0, -67.0, -62.0), 14.53, "bains_facade", "bains_toit"),
    ("mur_sud", (86.0, 92.0, -67.0, -40.0), 14.23, "bains_facade", "bains_toit"),
    ("nord", (-3.0, 22.0, -67.0, -40.0), 14.22, "bains_facade", "bains_toit"),
]
# Muséum d'histoire naturelle, ancien palais de justice, place du Vieux Marché (Mérimée PA00100716, monument historique
# classé ; OSM way/630176315, 21 m). BD TOPO 239668943 (446 m²). MNS : corps à deux pans (faîtage le long du grand côté),
# avant-corps de la face Ouest compris dans le pan ; deux cours de l'emprise au sol. Façade : le grand côté au 75° (eau à 105 m au 52°).
MUSEUM = {"BATIMENT0000000239668943": "8_14"}
MUSEUM_BLOCS = [
    ("corps", (-2.0, 38.0, -14.2, 0.6), (17.4, 25.4), "museum_pierre", "museum_toit"),   # MNS : rive Est (17,4) et
]                         # faîtage (25,2 à 25,5, à q = −6,8 m), bandes de 1 m
MUSEUM_HORS = ((-2.0, 13.0, -15.0, -10.0), (24.0, 38.0, -15.0, -10.0))   # cours à l'Ouest, au sol au MNS (4,3 et 5,3 m)

LOT2 = {
    "cci_seine_estuaire_le_havre": (CCI, modele_simple(
        "BATIMENT0000000241137391", "Chambre de commerce et d'industrie Seine Estuaire", 248.0, CCI_BLOCS,
        {"cci_toit": "aile_bassin"}, "OSM way/70405935 (« office », 25 m)", 4.28)),
    "novotel_le_havre": (NOVOTEL, modele_simple(
        "BATIMENT0000000241156839", "Novotel Le Havre Centre Gare", 158.0, NOVOTEL_BLOCS, {"novotel_toit": "corps"},
        "OSM way/69985999 (« hotel »)", 4.43)),
    "docks_oceane": (OCEANE, oceane),
    "hotel_homberg_le_havre": (HOMBERG, homberg),
    "gare_le_havre": (GARE, gare),
    "tour_elithis_le_havre": (ELITHIS, modele_simple(
        "BATIMENT0000002493739025", "Tour Elithis", 192.0, ELITHIS_BLOCS, {"elithis_toit": "tour"},
        "OSM way/1198640966 (Coldefy & Associés, 15 niveaux)", 4.28)),
    "bains_des_docks_le_havre": (BAINS, modele_simple(
        "BATIMENT0000000220005648", "Les Bains des Docks", 337.8, BAINS_BLOCS,
        {"bains_toit": "boite"}, "OSM way/129760326 ; Wikidata Q3230929", 5.12)),
    "museum_le_havre": (MUSEUM, modele_simple(
        "BATIMENT0000000239668943", "Muséum d'histoire naturelle du Havre", 52.0, MUSEUM_BLOCS,
        {"museum_toit": "corps"}, "Mérimée PA00100716 ; OSM way/630176315", 4.24, hors=MUSEUM_HORS)),
}


# Lot 3 (19/11/2026) : modèles proposés par les passes Google Earth du front de mer et des bassins (journaux
# monde_passe_google_earth_front_de_mer et _bassins_port_2000), même méthode ; aspect regardé dans Google Earth
# (copies d'écran de comparaison, usage interne, dans captures\monde_modeles_notables\google_earth ; rien de décalqué ni
# de mesuré), ESTIME. Sautés : tours Perret du quai de Southampton (BD TOPO
# 239668865 et 239668833), couvertes à 100 et 98 % par le modèle perret_front_sud de la banque ; « gare maritime du
# terminal de Grande-Bretagne » (241150327 et 2501517261) : ce sont un bâtiment blanc (241150327, « Industriel » à la
# BD TOPO) et, à l'Est, la station de pilotage (2501517261, « Pilotage de la Seine » à Google Earth, bardage sombre),
# volumes simples laissés au bâti ; la gare maritime est 241150436 (OSM
# way/69879687, « Terminal de la Citadelle », Brittany Ferries, 10,5 m).
FACADES |= {
    # Tour Alta : bandeaux blancs de dalles et de garde-corps à chaque niveau (17 niveaux, OSM), bandes vitrées.
    "alta_facade": {"pixels": (64, 64), "travee_m": 6.0, "etage_m": 6.2, "motif": {
        "fond": VITRE, "rangs": 2, "bandes": [(0.0, 0.38, (236, 236, 232))]}},
    # Campus EM Normandie : boîtes en bardage métallique gris clair à rubans vitrés, bande vitrée sombre en retrait.
    "em_bardage": {"pixels": (128, 128), "travee_m": 6.0, "etage_m": 8.0, "motif": {
        "fond": (204, 206, 208), "rangs": 2, "montants": (8, (186, 188, 190)),
        "bandes": [(0.55, 0.8, VITRE), (0.0, 0.04, (168, 170, 172))]}},
    "em_bande": {"pixels": (64, 64), "travee_m": 6.0, "etage_m": None, "motif": {
        "fond": (44, 50, 56), "montants": (2, (88, 92, 96))}},
    # Immeubles à gradins de la pointe Paul Vatine : façades blanches, balcons, un étage de 3 m par rang.
    "vatine_facade": {"pixels": (128, 128), "travee_m": 6.0, "etage_m": 6.0, "motif": {
        "fond": (232, 232, 228), "rangs": 2, "baies": 3, "baie": (0.55, 0.5, 0.25), "vitre": VITRE,
        "bandes": [(0.85, 1.0, (210, 210, 206))]}},
}
EM_DESSOUS = (150, 152, 154)   # sous-face des boîtes en porte-à-faux, bardage vu d'en bas. ESTIME


def pans_profil(principale, releve: float, s0: float, s1: float, points: tuple, mur, toit) -> list:
    """Blocs d'un toit à profil en travers (`points` : (q, cote) de part et d'autre, une marche si deux points ont le
    même q) : un pan plan par paire de points, sur toute la longueur (s0, s1)."""
    a, _, n, _, _ = repere(principale, releve)
    return [(f"pan_{k + 1}", (s0, s1, min(qa, qb), max(qa, qb)),
             lambda xy, qa=qa, za=za, qb=qb, zb=zb: za + (zb - za) * ((xy - a) @ n - qa) / (qb - qa), mur, toit)
            for k, ((qa, za), (qb, zb)) in enumerate(zip(points[:-1], points[1:])) if abs(qb - qa) > 1e-6]


# Tour Alta, quai Videcoq (OSM way/1221170475 : 17 niveaux, 63 m). BD TOPO 2336032883 (1 406 m², « Résidentiel »,
# photogrammétrie, hauteur 8,3 m : emprise d'îlot à la hauteur du socle). MNS : tour de 57,5 m sur un socle de 12 m,
# ailes de 15 et 18 m, flancs et pied Sud en terrasses (Google Earth : la tour s'évase en gradins vers le Sud-Est),
# rive de 59 à 60 m sur le bord Ouest du toit. Repère : le côté au 60°, vers l'eau (33 m au 65°).
ALTA = {"BATIMENT0000002336032883": "8_14"}
ALTA_BLOCS = [            # toits : MNS, médianes ; limites lues sur le MNS au pas de 1 m dans le repère
    ("tour", (18.0, 36.5, -27.0, -7.5), 57.44, "alta_facade", "alta_toit"),
    ("terrasses_hautes", (36.5, 39.5, -27.0, -8.0), 29.27, "alta_facade", "alta_toit"),
    ("terrasses_basses", (39.5, 46.0, -27.0, -9.0), 17.0, "alta_facade", "alta_toit"),
    ("flanc_est_haut", (17.0, 34.0, -7.5, -4.5), 38.73, "alta_facade", "alta_toit"),
    ("flanc_est_bas", (17.0, 35.0, -4.5, 1.0), 14.45, "alta_facade", "alta_toit"),
    ("flanc_ouest_haut", (28.0, 36.5, -34.0, -27.0), 31.84, "alta_facade", "alta_toit"),
    ("flanc_ouest_bas", (17.0, 28.0, -34.0, -27.0), 13.68, "alta_facade", "alta_toit"),
    ("aile_18", (2.0, 17.0, -21.0, -11.0), 17.71, "alta_facade", "alta_toit"),
    ("aile_15", (2.0, 17.0, -11.0, -4.0), 14.8, "alta_facade", "alta_toit"),
    ("bord_9", (-1.0, 17.0, -4.0, 1.0), 9.31, "alta_facade", "alta_toit"),
    ("patio_10", (9.0, 17.0, -35.0, -24.0), 9.61, "alta_facade", "alta_toit"),
    ("socle", (-1.0, 50.0, -50.0, 1.0), 12.0, "alta_facade", "alta_toit"),
]
ALTA_EDICULE = ((26.0, 29.0, -26.5, -24.5), 59.88)   # ESTIME : sur le toit de la tour, au maximum du MNS (60,35 m, rive Ouest :
                          # mailles de 59 à 60,4 m de s = 26 à 36 m) ; cote : à 0,47 m sous le maximum (médiane 58,92 m en
                          # retrait de 0,5 m)


def alta(bd: dict) -> dict:
    g = bd["BATIMENT0000002336032883"]
    edicule = shapely.intersection(repere(g, 65.0)[4](*ALTA_EDICULE[0]), g)
    return modele_blocs(bd, "Tour Alta", 65.0, g, ALTA_BLOCS, {"alta_toit": "socle"},
                        "Google Earth, regardé seulement (19/11/2026) ; OSM way/1221170475 (17 niveaux, 63 m)", 4.26,
                        planches=NOTABLES_PLANCHES,
                        pieces=[{"emprise": edicule, "bas": ALTA_BLOCS[0][2], "haut": ALTA_EDICULE[1],
                                 "mur": "alta_facade", "toit": "alta_toit"}],
                        mesures=[{"nom": "edicule", "emprise": edicule, "haut": ALTA_EDICULE[1], "retrait": 0.5}])

# Campus du Havre d'EM Normandie (Google Earth : « EM Normandie Business School » ; sans nom à OSM, way/837412230,
# 32 m), pointe Ouest du bassin Paul Vatine. BD TOPO 2223757927 (1 900 m², photogrammétrie) : la boîte haute ; et
# 2223757928 (1 315 m²) : l'aile basse en L au Nord et à l'Est. MNS : boîte à 36 m, volume central à 39 m, patio de
# toit à 29 m ; aile à 14 m, terrasses à 29 m. Google Earth : boîtes empilées en bardage gris clair, la haute en
# porte-à-faux au-dessus d'une bande vitrée sombre en retrait, côtés Ouest (bassin) et Sud. Repère : le côté au 158°.
EM = {"BATIMENT0000002223757927": "8_15", "BATIMENT0000002223757928": "8_15"}
EM_SOCLE, EM_BANDE = 12.5, 17.0   # m NM : haut du socle et bas de la boîte haute. ESTIME, Google Earth : socle au quart
                          # de la hauteur, bande vitrée d'un niveau et demi
EM_RETRAIT = 3.0          # m : retrait de la bande vitrée sous la boîte haute, côtés Ouest et Sud. ESTIME, Google Earth
EM_BLOCS_HAUT = [         # boîte haute (bas : EM_BANDE), toits : MNS, médianes
    ("volume_39", (21.0, 34.0, -30.0, -15.0), 39.3, "em_bardage", "em_toit"),   # ESTIME : médiane 38,93 ; 39,3 : sommet à
                          # moins de SOMMET_MAX du maximum du MNS (39,68 m), sur ce volume
    ("patio_29", (9.0, 21.0, -30.0, -15.0), 29.0, "em_bardage", "em_toit"),
]
EM_BLOCS_BAS = [          # aile basse (2223757928), du pied
    ("terrasses_29", (6.0, 55.0, -50.0, 2.0), 28.61, "em_bardage", "em_toit"),
    ("aile_14", (5.0, 55.0, -70.0, -50.0), 14.13, "em_bardage", "em_toit"),
]


def em_normandie(bd: dict) -> dict:
    haute = bd["BATIMENT0000002223757927"]
    a, u, n, cap, sq = repere(haute, 158.0)
    defs = [(nom, shapely.intersection(sq(*c), haute), z, mur, toit, EM_BANDE) for nom, c, z, mur, toit in EM_BLOCS_HAUT]
    defs.append(("boite_36", haute, 36.06, "em_bardage", "em_toit", EM_BANDE))   # MNS, médiane
    bande_ = shapely.intersection(sq(EM_RETRAIT, 100.0, -100.0, -EM_RETRAIT), haute)   # retrait côtés Ouest et Sud
    return modele_blocs(bd, "Campus du Havre d'EM Normandie", 158.0, haute, defs + EM_BLOCS_BAS,
                        {"em_toit": "boite_36"}, "Google Earth, regardé seulement (19/11/2026) ; OSM way/837412230",
                        4.51, planches=NOTABLES_PLANCHES,
                        pieces=[{"emprise": haute, "haut": EM_SOCLE, "mur": "em_bardage", "toit": "em_toit"},   # toit : rebord sous
                                                                                                  # le porte-à-faux
                                {"emprise": bande_, "bas": EM_SOCLE, "haut": EM_BANDE, "mur": "em_bande", "toit": None},
                                {"emprise": shapely.difference(haute, bande_), "bas": EM_BANDE - 0.1, "haut": EM_BANDE,
                                 "mur": "em_bardage", "toit": None, "dessous": "em_dessous"}],
                        porte_a_faux=f"boîte haute en porte-à-faux de {EM_RETRAIT:.0f} m sur la bande vitrée en retrait "
                                     f"({EM_SOCLE} à {EM_BANDE} m NM), côtés Ouest et Sud (ESTIME, Google Earth)",
                        unies={"em_dessous": EM_DESSOUS})


# Immeubles de logements à gradins de la pointe Paul Vatine (OSM way/1189798206 à -212, 1163355643 : « apartments »,
# 7 à 14 niveaux, et 1189605303, -304, 1189798209 : 10 m). BD TOPO 2276294418 (3 270 m², image satellite à 10 m près :
# îlot, cour comprise). MNS : tour en gradins de 35, 40 et 46 m au Nord-Ouest ; barre au Sud en gradins de 35, 32, 30 et
# 26 m ; ailes basses de 9 à 10 m ; cour au sol. Repère : le côté au 159°, vers le bassin (eau à 18 m au 173°).
VATINE = {"BATIMENT0000002276294418": "8_15"}
VATINE_BLOCS = [
    ("sommet", (1.0, 5.0, -7.0, -3.0), 47.9, "vatine_facade", "vatine_toit"),   # MNS, maximum 48,25 (sommet)
    ("tour_46", (-3.0, 9.0, -19.0, 0.0), 45.56, "vatine_facade", "vatine_toit"),
    ("tour_40", (-11.0, -3.0, -19.0, 0.0), 40.03, "vatine_facade", "vatine_toit"),
    ("tour_35", (-19.0, -11.0, -19.0, 0.0), 34.61, "vatine_facade", "vatine_toit"),
    ("barre_35", (29.0, 47.0, -19.0, 2.0), 34.59, "vatine_facade", "vatine_toit"),
    ("barre_32", (29.0, 47.0, 2.0, 21.0), 31.77, "vatine_facade", "vatine_toit"),
    ("barre_30", (29.0, 47.0, 21.0, 37.0), 29.59, "vatine_facade", "vatine_toit"),
    ("barre_26", (29.0, 47.0, 37.0, 53.0), 26.03, "vatine_facade", "vatine_toit"),
    ("aile_ouest", (-19.0, -1.0, 0.0, 25.0), 9.5, "vatine_facade", "vatine_bas"),
    ("aile_tour", (9.0, 21.0, -19.0, 0.0), 9.5, "vatine_facade", "vatine_bas"),
    ("aile_est", (7.0, 29.0, 32.0, 49.0), 9.5, "vatine_facade", "vatine_bas"),
]
VATINE_HORS = ((-1.0, 29.0, 0.5, 32.0), (21.0, 29.0, -20.0, 0.5), (47.0, 55.0, -20.0, 53.0), (-19.0, 7.0, 25.0, 53.0),
               (7.0, 29.0, 49.0, 53.0))   # cour et bords de l'îlot au sol au MNS

# Hangars à toit bombé des quais (bardage blanc à Google Earth) : un pan plan par paire de points du profil en travers
# (q, cote), lu sur le MNS (médianes par bandes de 1 m le long du hangar, en retrait de 3 m des pignons).
# Hangar 21, quai de la Citadelle (OSM way/69986085, « Hangar 21 »). BD TOPO 241150448 (3 124 m², « Sportif »). MNS :
# nef à deux pans de 0,33 m/m (égouts 15,3 et 15,1 m, faîtage 18,6 m), bas-côtés à un pan de même pente (de 10 à 13 m).
# Repère : le long côté au 159°, sur le bassin de la Citadelle.
HANGAR_21 = {"BATIMENT0000000241150448": "8_14"}
HANGAR_21_PROFIL = ((1.0, 9.62), (-9.5, 13.12), (-9.5, 15.26), (-20.0, 18.6), (-30.5, 15.09), (-30.5, 13.06),
                    (-40.5, 9.73))
# Hangar 26, quai de l'Eure (OSM way/69879716, « Hangar 26 »). BD TOPO 241150417 (2 110 m²). MNS : toit en berceau de
# 11 à 15,7 m, faîte à 10 m du long côté Est. Repère : ce côté (108°), sur le bassin de l'Eure.
HANGAR_26 = {"BATIMENT0000000241150417": "8_15"}
HANGAR_26_PROFIL = ((1.0, 10.8), (-3.0, 12.55), (-6.0, 13.95), (-10.0, 15.7), (-12.7, 14.45), (-15.5, 13.25),
                    (-19.4, 11.6))


def hangar(cle: str, titre: str, releve: float, profil: tuple, aspect: str, pied: float) -> callable:
    """Fonction de modèle pour MODELES : hangar à profil en travers (pans_profil), bardage blanc."""
    def definir(bd: dict) -> dict:
        defs = pans_profil(bd[cle], releve, -10.0, 200.0, profil, "hangar_bardage", "hangar_toit")
        return modele_blocs(bd, titre, releve, bd[cle], defs, {"hangar_toit": "pan_1"}, aspect, pied,
                            planches=NOTABLES_PLANCHES)
    return definir


LOT3 = {
    "tour_alta_le_havre": (ALTA, alta),
    "em_normandie_le_havre": (EM, em_normandie),
    "immeubles_gradins_paul_vatine": (VATINE, modele_simple(
        "BATIMENT0000002276294418", "Immeubles à gradins de la pointe Paul Vatine", 173.0, VATINE_BLOCS,
        {"vatine_toit": "barre_32", "vatine_bas": "aile_est"},
        "Google Earth, regardé seulement (19/11/2026) ; OSM way/1189798210 (« apartments », 14 niveaux)", 4.29,
        hors=VATINE_HORS)),
    "hangar_21_le_havre": (HANGAR_21, hangar(
        "BATIMENT0000000241150448", "Hangar 21, quai de la Citadelle", 159.0, HANGAR_21_PROFIL,
        "Google Earth, regardé seulement (19/11/2026) ; OSM way/69986085", 4.75)),
    "hangar_26_le_havre": (HANGAR_26, hangar(
        "BATIMENT0000000241150417", "Hangar 26, quai de l'Eure", 108.0, HANGAR_26_PROFIL,
        "Google Earth, regardé seulement (19/11/2026) ; OSM way/69879716", 4.77)),
}


# Lot 3, partie D (19/11/2026) : bâtiments notables du tableau monde_batiments_notables, priorités 14 à 27, même méthode ;
# aspect regardé dans Google Earth (copies d'écran de comparaison, usage interne, dans
# captures\monde_modeles_notables\google_earth ; rien de décalqué ni de mesuré), ESTIME. Sautés : Sirius (PDM-BUISGL-15629,
# BD TOPO 2222911789), sans LiDAR HD sur le disque à son droit. Les immeubles monuments historiques des rues Dauphine et de
# Bretagne (huit notices Mérimée sur six emprises) : un modèle par emprise, séparées par des maisons qui ne sont pas
# protégées. Sautés aussi : 60 et 62 rue Dauphine (BD TOPO 239668755 et 239668758) et 82 rue de Bretagne (239668644) : la
# façade sur rue est 2 à 4,5 m en dedans du bord de la BD TOPO, et en biais (MNS), au-delà de HAUSDORFF_MAX ; tenus aux
# contrôles, leurs toits deviennent un pan de 17 m sur un mur de 3 à 7 m, contraire à Google Earth (façades pleines sous
# des combles). Îlot V40-V41 des ISAI : les deux tours voisines de la barre (BD TOPO 239670513 et 239670519) sont déjà
# dans perret_avenue_foch (98 et 99 %) ; le modèle ne fait que la barre (îlot déduit du point Mérimée, à 10,6 m d'elle).
FACADES |= {
    # Maisons anciennes du quartier Saint-François (rues Dauphine et de Bretagne, hôtels Dubocage de Bléville et de
    # Brocques) : pierre claire ou enduit crème, hautes fenêtres, cordon ; un étage de 3 m par rang.
    "saint_francois_pierre": {"pixels": (128, 128), "travee_m": 4.0, "etage_m": 6.0, "motif": {
        "fond": PIERRE_VERNON, "rangs": 2, "baies": 2, "baie": (0.38, 0.55, 0.25), "vitre": (60, 62, 70),
        "bandes": [(0.0, 0.04, (190, 186, 172))]}},
    # EHPAD Villa Saint-Nicolas : aile Ouest en brique, aile Est blanche à bandeaux de fenêtres gris.
    "ehpad_brique": {"pixels": (128, 128), "travee_m": 6.0, "etage_m": 6.0, "motif": {
        "fond": (160, 92, 72), "rangs": 2, "baies": 3, "baie": (0.5, 0.45, 0.3), "vitre": VITRE}},
    "ehpad_blanc": {"pixels": (128, 128), "travee_m": 6.0, "etage_m": 6.0, "motif": {
        "fond": (232, 232, 228), "rangs": 2, "bandes": [(0.3, 0.75, (96, 102, 108))]}},
    # Gymnase Lucien Nollent (ancien BCMO) : béton gris, bandeau de baies hautes.
    "nollent_beton": {"pixels": (128, 64), "travee_m": 8.0, "etage_m": None, "motif": {
        "fond": BETON, "montants": (4, (150, 148, 142)), "bandes": [(0.15, 0.4, VITRE), (0.0, 0.05, (140, 140, 136))]}},
    # SOGET, anciens abattoirs : pignons peints gris-bleu sombre, hautes baies.
    "soget_mur": {"pixels": (128, 128), "travee_m": 6.0, "etage_m": None, "motif": {
        "fond": (78, 86, 98), "baies": 2, "baie": (0.35, 0.6, 0.25), "vitre": (48, 54, 62),
        "bandes": [(0.0, 0.04, (100, 108, 118))]}},
    # Hangar 81 aux cotons : murs de béton clair, pilastres.
    "h81_beton": {"pixels": (128, 64), "travee_m": 19.0, "etage_m": None, "motif": {
        "fond": (200, 200, 194), "montants": (2, (176, 176, 170)), "bandes": [(0.0, 0.06, (180, 180, 174))]}},
    # Barre de l'îlot V40-V41 (ISAI) : béton beige, hautes fenêtres régulières.
    "isai_beton": {"pixels": (128, 128), "travee_m": 6.0, "etage_m": 6.0, "motif": {
        "fond": (200, 190, 170), "rangs": 2, "baies": 3, "baie": (0.42, 0.6, 0.22), "vitre": (64, 66, 72),
        "bandes": [(0.0, 0.05, (180, 170, 150))]}},
}


def pans_bande(principale, releve: float, cadre, axe: str, points: tuple, mur, toit, prefixe: str) -> list:
    """Blocs d'un toit à profil le long de `axe` ("q" : faîtages le long de s, comme pans_profil ; "s" : faîtages en
    travers) : (x, cote) de point en point, un pan plan par paire, coupé par `cadre` (rectangle (s0, s1, q0, q1))."""
    a, u, n, _, sq = repere(principale, releve)
    v = n if axe == "q" else u
    blocs_ = []
    for k, ((xa, za), (xb, zb)) in enumerate(zip(points[:-1], points[1:])):
        bande = sq(-1e4, 1e4, xa, xb) if axe == "q" else sq(xa, xb, -1e4, 1e4)
        blocs_.append((f"{prefixe}_{k + 1}", shapely.intersection(bande, sq(*cadre)),
                       lambda xy, xa=xa, za=za, xb=xb, zb=zb, v=v: za + (zb - za) * ((xy - a) @ v - xa) / (xb - xa),
                       mur, toit))
    return blocs_


def tronc_pyramides(a, u, n, s0: float, s1: float, q0: float, q1: float, cases: tuple, bas: float, haut: float,
                    rampe: float) -> tuple:
    """Toit de voûtes en troncs de pyramide, `cases` = (le long de s, le long de q) sur le rectangle (s0, s1, q0, q1) :
    rive de chaque case à `bas`, plateau à `haut` en retrait de `rampe` m. Maillage (faces planes, cotes m NM, normales
    vers le haut) et fonction du toit (x, y) → cote."""
    ds, dq = (s1 - s0) / cases[0], (q1 - q0) / cases[1]
    tris = []
    for i in range(cases[0]):
        for j in range(cases[1]):
            a0, a1, b0, b1 = s0 + i * ds, s0 + (i + 1) * ds, q0 + j * dq, q0 + (j + 1) * dq
            dehors = [(a0, b0, bas), (a1, b0, bas), (a1, b1, bas), (a0, b1, bas)]
            dedans = [(a0 + rampe, b0 + rampe, haut), (a1 - rampe, b0 + rampe, haut), (a1 - rampe, b1 - rampe, haut),
                      (a0 + rampe, b1 - rampe, haut)]
            for k in range(4):   # quatre pans en trapèze
                p, q, r, t = dehors[k], dehors[(k + 1) % 4], dedans[(k + 1) % 4], dedans[k]
                tris += [(p, q, r), (p, r, t)]
            tris += [(dedans[0], dedans[1], dedans[2]), (dedans[0], dedans[2], dedans[3])]
    sqz = np.array(tris)
    xyz = np.concatenate([a + sqz[..., :1] * u + sqz[..., 1:2] * n, sqz[..., 2:]], axis=-1)
    nor = np.cross(xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0])
    xyz[nor[:, 2] < 0] = xyz[nor[:, 2] < 0][:, ::-1]   # sens trigonométrique vu de dessus : normale vers le haut
    nor = np.cross(xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0])
    nor /= np.linalg.norm(nor, axis=1, keepdims=True)
    maillage = (xyz.reshape(-1, 3), np.repeat(nor, 3, axis=0), np.zeros((3 * len(xyz), 2)),
                np.arange(3 * len(xyz)).reshape(-1, 3))

    def toit(xy):
        s, q = (xy - a) @ u, (xy - a) @ n
        es = np.minimum((s - s0) % ds, ds - (s - s0) % ds)
        eq = np.minimum((q - q0) % dq, dq - (q - q0) % dq)
        return np.minimum(haut, bas + (haut - bas) * np.minimum(es, eq) / rampe)
    return maillage, toit


# EHPAD Villa Saint-Nicolas, 28 rue Pierre Guinard (OSM way/129760328 ; Wikidata Q112923455). BD TOPO 220005617 (1 495 m²,
# photogrammétrie). MNS : aile Ouest en triangle à 16 m, aile Est en biais à 18,7 m (un palier de 19,5 m au Nord, ESTIME :
# édicule), liaison basse de 7 à 10 m au Nord. Google Earth : aile Ouest en brique, aile Est blanche. Repère : le côté au
# 186° de l'encoche Sud (eau à 166 m au 182°) ; contours des ailes lus sur le MNS (mailles de 13 à 17,5 m et de plus de
# 17,5 m, simplifiés à 1,5 m), (s, q) du repère.
EHPAD = {"BATIMENT0000000220005617": "8_15"}
EHPAD_EST = ((-11.0, -11.0), (13.0, -10.0), (24.0, 21.0), (11.0, 24.0), (1.0, -4.0), (-11.0, -4.0))
EHPAD_OUEST = ((-49.0, -8.0), (-15.0, -8.0), (-16.0, 1.0), (-17.0, 17.0), (-25.0, 18.0), (-35.0, 1.0), (-43.0, 2.0),
               (-49.0, -5.0))
EHPAD_TOITS = (19.45, 18.67, 15.98, 7.83)   # édicule, aile Est, aile Ouest, liaison : MNS, médianes


def ehpad(bd: dict) -> dict:
    g = bd["BATIMENT0000000220005617"]
    a, u, n, _, sq = repere(g, 182.0)
    contour = lambda pts: shapely.Polygon([a + s * u + q * n for s, q in pts])   # noqa: E731
    return modele_blocs(bd, "EHPAD Villa Saint-Nicolas", 182.0, g,
                        [("edicule", (-6.5, -1.5, -8.0, -5.0), EHPAD_TOITS[0], "ehpad_blanc", "ehpad_toit"),
                         ("aile_est", contour(EHPAD_EST), EHPAD_TOITS[1], "ehpad_blanc", "ehpad_toit"),
                         ("aile_ouest", contour(EHPAD_OUEST), EHPAD_TOITS[2], "ehpad_brique", "ehpad_toit"),
                         ("liaison", (-60.0, 40.0, -20.0, 30.0), EHPAD_TOITS[3], "ehpad_blanc", "ehpad_toit")],
                        {"ehpad_toit": "aile_est"},
                        "Google Earth, regardé seulement (19/11/2026) ; OSM way/129760328", 3.43, planches=NOTABLES_PLANCHES)


# Gymnase Lucien Nollent (ACR, label 2001 : « Bureau d'embauche des dockers (BCMO), actuellement salle de sports » ; OSM
# way/74828314). BD TOPO
# 241156204 (2 597 m²). MNS : voûte de 30 m de portée (17,1 m au faîte) entre deux bas-côtés plats à 8,8 m, bout Ouest
# plat à 8,8 m. Google Earth : voûte à nervures en travers, béton gris. Repère : le long côté au 192° (eau à 257 m au
# 181°) ; profil en travers lu sur le MNS (médianes par bandes de 1 m sur s de −50 à −5 m).
NOLLENT = {"BATIMENT0000000241156204": "8_15"}
NOLLENT_PROFIL = ((-52.0, 8.8), (-42.0, 8.85), (-39.5, 11.7), (-36.5, 14.0), (-33.5, 15.7), (-30.5, 17.0), (-24.5, 17.1),
                  (-21.5, 15.7), (-18.5, 14.0), (-15.5, 11.6), (-12.5, 9.0), (2.0, 8.8))


def nollent(bd: dict) -> dict:
    g = bd["BATIMENT0000000241156204"]
    defs = [("bout_ouest", (-70.0, -53.5, -60.0, 5.0), 8.8, "nollent_beton", "nollent_toit")]   # MNS, médiane
    defs += pans_bande(g, 192.0, (-53.5, 20.0, -60.0, 5.0), "q", NOLLENT_PROFIL, "nollent_beton", "nollent_toit", "pan")
    return modele_blocs(bd, "Gymnase Lucien Nollent (ancien BCMO)", 192.0, g, defs, {"nollent_toit": "pan_6"},
                        "Google Earth, regardé seulement (19/11/2026) ; ACR (label 2001) ; OSM way/74828314", 4.91,
                        planches=NOTABLES_PLANCHES)


# Immeuble, 89 et 91 rue Dauphine (Mérimée PA00100708). BD TOPO 239668687 (90 m²). MNS : toit à un pan montant vers le
# mur mitoyen Est sur l'avant (20,3 à 23,0 m), plat à 21,4 m sur l'arrière ; le bout Nord de l'emprise est au sol (plan
# arrêté à s = 16 m). Repère : le mur mitoyen au 109° (eau à 83 m au 116°), s de la rue vers le fond.
DAUPHINE_89 = {"BATIMENT0000000239668687": "8_14"}
DAUPHINE_89_PENTE = ((-9.0, 20.3), (0.5, 23.0))   # (q, cote) : MNS, colonnes de 1 m (−7 : 20,5 ; −1 : 23)
DAUPHINE_89_ARRIERE = 21.4                         # MNS, médiane des bandes de s = 9 à 14 m


def dauphine_89(bd: dict) -> dict:
    g = bd["BATIMENT0000000239668687"]
    defs = pans_bande(g, 108.0, (-1.0, 8.5, -9.0, 0.5), "q", DAUPHINE_89_PENTE, "saint_francois_pierre", "maison_toit",
                      "avant")
    defs.append(("arriere", (8.5, 16.0, -9.0, 0.5), DAUPHINE_89_ARRIERE, "saint_francois_pierre", "maison_toit"))
    return modele_blocs(bd, "Immeuble, 89 et 91 rue Dauphine", 108.0, g, defs, {"maison_toit": "avant_1"},
                        "Google Earth, regardé seulement (19/11/2026) ; Mérimée PA00100708", 3.28,
                        planches=NOTABLES_PLANCHES)


# Barre de l'îlot V40-V41 (Mérimée PA76000104, « Ensemble immobilier ISAI, dénommé Ilot V40 et V41 »).
# BD TOPO 239670509 (626 m² ; OSM way/69942783, toit plat). MNS : barre à 20,6 m, galerie basse de 11 m au Sud. Repère :
# le long côté Sud (eau à 344 m au 127°).
ISAI = {"BATIMENT0000000239670509": "8_14"}
ISAI_BLOCS = [
    ("barre", (-2.0, 40.0, -18.0, -3.2), 20.58, "isai_beton", "isai_toit"),
    ("galerie", (-2.0, 40.0, -3.2, 1.0), 10.95, "isai_beton", "isai_toit"),
]


# Siège de la SOGET, anciens abattoirs (ACR, label 2001 ; OSM way/74818294, « Soget », brique, toit à deux pans). BD
# TOPO 241156147, 241156142 et 241156145 : les trois halles que couvre le bâtiment d'OSM. MNS : trois toits à deux pans,
# faîtages en travers de la rangée (16,3 m), noues à 13,0 m. Google Earth : tuile rouge, pignons peints gris-bleu.
# Repère : le long côté de la rangée au 195° (eau à 116 m au 225°) ; profil le long de la rangée lu sur le MNS.
SOGET = {"BATIMENT0000000241156147": "8_15", "BATIMENT0000000241156142": "8_15", "BATIMENT0000000241156145": "8_15"}
SOGET_PROFIL = ((-28.0, 12.95), (-20.8, 16.3), (-14.5, 13.05), (-7.6, 16.4), (-0.8, 13.05), (5.7, 16.25), (14.0, 12.1))


def soget(bd: dict) -> dict:
    g = shapely.union_all(list(bd.values()))
    return modele_blocs(bd, "Siège de la SOGET, anciens abattoirs", 198.0, g,
                        pans_bande(g, 198.0, (-30.0, 15.0, -30.0, 2.0), "s", SOGET_PROFIL, "soget_mur", "soget_toit",
                                   "pan"),
                        {"soget_toit": "pan_3"},
                        "Google Earth, regardé seulement (19/11/2026) ; ACR (label 2001) ; OSM way/74818294", 4.57,
                        planches=NOTABLES_PLANCHES)


# Hôtel Dubocage de Bléville (Mérimée PA00100714, monument historique inscrit ; musée). BD TOPO 239669143 (202 m²). MNS :
# toit à deux pans, faîtage le long du grand côté (égout 13,3 m, faîtage 17,3 m). Le coin Ouest de l'emprise prend le mur
# de l'immeuble voisin de 22 m (BD TOPO 239669144) : ôté de la recherche du sommet. Repère : le grand côté au 199°.
DUBOCAGE = {"BATIMENT0000000239669143": "8_14"}
DUBOCAGE_TOIT = (13.3, 17.4)   # MNS : bandes de rive (13 et 14 m) et de faîtage (17 à 17,5 m) ; 17,4 : sommet à
                               # moins de SOMMET_MAX du maximum du MNS (17,79 m)
DUBOCAGE_VOISIN = (-9.0, -4.0, -2.5, 0.5)   # (s0, s1, q0, q1) : mailles de 18,5 à 21,9 m au bord de l'emprise


def dubocage(bd: dict) -> dict:
    g = bd["BATIMENT0000000239669143"]
    return modele_blocs(bd, "Hôtel Dubocage de Bléville", 198.0, g,
                        [("corps", (-10.0, 15.0, -9.3, 0.3), DUBOCAGE_TOIT, "saint_francois_pierre", "dubocage_toit")],
                        {"dubocage_toit": "corps"},
                        "Google Earth, regardé seulement (19/11/2026) ; Mérimée PA00100714", 3.6,
                        planches=NOTABLES_PLANCHES,
                        sommet_hors=(repere(g, 198.0)[4](*DUBOCAGE_VOISIN),
                                     "mur de l'immeuble voisin de 22 m (BD TOPO 239669144) dans le coin Ouest de "
                                     "l'emprise (BD Parcellaire recalée, à 3 m près)"))


# Immeubles, 50 et 52 rue Dauphine (Mérimée PA00100703 et PA00100704) : une seule emprise, BD TOPO 239668748 (85 m²).
# MNS : faîtage le long de la rue à 3,5 m de la façade (20,9 m, 0,4 m sous le maximum du MNS), pan sur rue raide jusqu'à
# la façade, 1 m en retrait du bord de la BD TOPO (plan arrêté à q = −1 m) ; l'arrière (1,7 m) est trop étroit pour un
# pan à lui : bâtière symétrique (égout à 14,5 m, ESTIME : bande sur rue). Repère : le côté sur rue au 18° (eau à 109 m
# au 104°).
DAUPHINE_50 = {"BATIMENT0000000239668748": "8_14"}
DAUPHINE_50_BLOCS = [("corps", (-12.0, 6.0, -8.0, -1.0), (14.5, 20.9), "saint_francois_pierre", "maison_toit")]


# Hangar 81, dit hangar aux cotons (ACR, label 2001). BD TOPO 64090852 (17 451 m²). MNS : 8 × 6 voûtes en troncs de
# pyramide (Google Earth : coques de béton gris, lanterneau vitré au sommet), rives à 10,0 m, plateaux à 14,2 m, rampe
# de 7 m (profils le long des deux axes, médianes par bandes de 1 m). Le mât d'OSM (n/9861898970, 35 m) est hors de
# l'emprise : non fait. Repère : le long côté au 156°.
HANGAR_81 = {"BATIMENT0000000064090852": "8_16"}
HANGAR_81_VOUTES = ((0.0, 154.7, -112.5, 0.0), (8, 6), 10.0, 14.2, 7.0)   # rectangle, cases, rive, plateau, rampe


def hangar_81(bd: dict) -> dict:
    g = bd["BATIMENT0000000064090852"]
    a, u, n, _, sq = repere(g, 156.0)
    cadre, cases, rive, plateau, rampe = HANGAR_81_VOUTES
    maillage, toit = tronc_pyramides(a, u, n, *cadre, cases, rive, plateau, rampe)
    rect = sq(*cadre)
    m = modele_blocs(bd, "Hangar 81, dit hangar aux cotons", 156.0, g, [], {},
                     "Google Earth, regardé seulement (19/11/2026) ; ACR (label 2001)", 4.45, planches=NOTABLES_PLANCHES,
                     pieces=[{"emprise": rect, "haut": rive, "mur": "h81_beton", "toit": None},
                             {"emprise": rect, "maillages": {"h81_toit": maillage}}],
                     mesures=[{"nom": "voutes", "emprise": shapely.intersection(rect, g), "haut": toit}])
    m["couleurs"] = {"h81_toit": rect}
    return m


# Hôtel de Brocques (Mérimée PA00100698, monument historique classé). BD TOPO 239669121 (205 m²) : corps le long de la rue
# et deux ailes en retour. MNS : corps à 15,5 m ; ailes à deux pans, faîtages en travers (16,4 et 17,6 m). Le bord Nord-
# Ouest de l'emprise prend le mur de l'immeuble voisin de 20 m (BD TOPO 239669124) : ôté de la recherche du sommet.
# Repère : le grand côté au 287°.
BROCQUES = {"BATIMENT0000000239669121": "8_14"}
BROCQUES_SUD = ((-13.0, 13.5), (-8.5, 16.4), (-3.5, 14.5))   # (s, cote) : MNS, bandes de 1 m
BROCQUES_NORD = ((5.0, 12.5), (9.0, 17.6), (13.0, 14.0))
BROCQUES_VOISIN = (-10.0, -5.5, -1.8, 0.5)


def brocques(bd: dict) -> dict:
    g = bd["BATIMENT0000000239669121"]
    defs = [("corps", (-3.5, 5.0, -5.0, 1.0), 15.5, "saint_francois_pierre", "brocques_toit")]   # MNS, médiane
    defs += pans_bande(g, 287.0, (-14.0, -3.5, -12.0, 1.0), "s", BROCQUES_SUD, "saint_francois_pierre", "brocques_toit",
                       "aile_sud")
    defs += pans_bande(g, 287.0, (5.0, 14.0, -12.0, 1.0), "s", BROCQUES_NORD, "saint_francois_pierre", "brocques_toit",
                       "aile_nord")
    return modele_blocs(bd, "Hôtel de Brocques", 287.0, g, defs, {"brocques_toit": "corps"},
                        "Google Earth, regardé seulement (19/11/2026) ; Mérimée PA00100698", 3.68,
                        planches=NOTABLES_PLANCHES,
                        sommet_hors=(repere(g, 287.0)[4](*BROCQUES_VOISIN),
                                     "mur de l'immeuble voisin de 20 m (BD TOPO 239669124) au bord Nord-Ouest de "
                                     "l'emprise (BD Parcellaire recalée, à 3 m près)"))


# Immeuble, 86 rue de Bretagne (Mérimée PA00100701). BD TOPO 239668646 (46 m², 4 m de large). MNS : toit à deux pans,
# faîtage en travers (16,8 m) ; le bout de l'emprise au-delà de s = 2,5 m est au sol (plan arrêté là). Repère : le mur mitoyen
# au 108° (eau à 80 m au 125°).
BRETAGNE_86 = {"BATIMENT0000000239668646": "8_14"}
BRETAGNE_86_PROFIL = ((-10.5, 12.6), (-2.8, 16.8), (2.5, 13.0))   # (s, cote) : MNS, bandes de 1 m ; 13,0 au bout :
                          # ESTIME, haut de façade d'après la bande de s = 1 à 2 m (12,5 m), le MNS tombant à 6,9 m au-delà


def maison(cle: str, titre: str, releve: float, cadre: tuple, axe: str, profil: tuple, aspect: str, pied: float,
           **reste) -> callable:
    """Fonction de modèle pour MODELES : maison à toit de pans (pans_bande), pierre claire et ardoise."""
    def definir(bd: dict) -> dict:
        defs = pans_bande(bd[cle], releve, cadre, axe, profil, "saint_francois_pierre", "maison_toit", "pan")
        m = modele_simple(cle, titre, releve, defs, {}, aspect, pied, **reste)(bd)
        m["couleurs"] = {"maison_toit": bd[cle]}   # toit mesuré sur toute l'emprise : les pans sont trop étroits
        return m
    return definir


LOT4 = {
    "ehpad_villa_saint_nicolas": (EHPAD, ehpad),
    "gymnase_lucien_nollent": (NOLLENT, nollent),
    "immeuble_89_91_rue_dauphine": (DAUPHINE_89, dauphine_89),
    "ilot_v40_v41_le_havre": (ISAI, modele_simple(
        "BATIMENT0000000239670509", "Barre de l'îlot V40-V41 (ISAI)", 180.0, ISAI_BLOCS, {"isai_toit": "barre"},
        "Mérimée PA76000104 ; OSM way/69942783 (toit plat)", 5.56, lidar=LIDAR_LE_HAVRE)),
    "soget_le_havre": (SOGET, soget),
    "hotel_dubocage_de_bleville": (DUBOCAGE, dubocage),
    "immeuble_50_52_rue_dauphine": (DAUPHINE_50, modele_simple(
        "BATIMENT0000000239668748", "Immeubles, 50 et 52 rue Dauphine", 17.0, DAUPHINE_50_BLOCS,
        {"maison_toit": "corps"}, "Google Earth, regardé seulement (19/11/2026) ; Mérimée PA00100703 et PA00100704", 3.61)),
    "hangar_81_aux_cotons": (HANGAR_81, hangar_81),
    "hotel_de_brocques": (BROCQUES, brocques),
    "immeuble_86_rue_de_bretagne": (BRETAGNE_86, maison(
        "BATIMENT0000000239668646", "Immeuble, 86 rue de Bretagne", 108.0, (-12.0, 2.5, -6.0, 1.5), "s",
        BRETAGNE_86_PROFIL, "Google Earth, regardé seulement (19/11/2026) ; Mérimée PA00100701", 3.26)),
}


MODELES = {"muma_le_havre": (MUMA, muma), "ensm_le_havre": (ENSM, ensm), "horizon_360_le_havre": (HORIZON, horizon),
           "cma_cgm_le_havre": (CMA, cma), "haropa_le_havre": (HAROPA, haropa), "docks_vauban": (VAUBAN, vauban),
           "cathedrale_notre_dame_le_havre": (CATHEDRALE, cathedrale), "cloche_des_dockers": (CLOCHE, cloche),
           "terminal_croisieres_le_havre": (CROISIERES, croisieres), "siemens_gamesa_le_havre": (SIEMENS, siemens),
           "immeuble_gradins_digue_nord": (GRADINS, gradins), **LOT2, **LOT3, **LOT4}


def resille(trait, x0: int, y0: int, x1: int, y1: int, graine: int, bronze: float) -> None:
    """Résille de l'ENSM dans un cadre : bandes verticales de 8 px aux tons voisins, panneaux bronze épars (part
    `bronze` des bandes, un étage de haut, 64 px)."""
    hasard = np.random.default_rng(graine)   # tirage fixe : mêmes octets à chaque passe
    for x in range(x0, x1, 8):
        ton = int(hasard.integers(-5, 6))
        trait.rectangle((x, y0, min(x + 7, x1 - 1), y1 - 1), fill=tuple(c + ton for c in RESILLE))
        if hasard.random() < bronze:
            y = int(hasard.integers(y0, max(y0 + 1, y1 - 64)))
            trait.rectangle((x, y, min(x + 7, x1 - 1), min(y + 63, y1 - 1)), fill=BRONZE)


def vitrage(trait, x0: int, y0: int, x1: int, y1: int, pas: int, couleur, montant=ACIER) -> None:
    """Vitrage d'un cadre, montants de 3 px tous les `pas` px."""
    trait.rectangle((x0, y0, x1 - 1, y1 - 1), fill=couleur)
    for x in range(x0, x1, pas):
        trait.rectangle((x, y0, x + 2, y1 - 1), fill=montant)


def dessiner(nom: str) -> bytes:
    """Image PNG d'une façade (FACADES) : aplats, v = 0 en haut. Proportions ESTIME (en-tête de FACADES)."""
    w, h = FACADES[nom]["pixels"]
    image = Image.new("RGBA" if FACADES[nom].get("ajoure") else "RGB", (w, h), BLANC)
    trait = ImageDraw.Draw(image)
    if "motif" in FACADES[nom]:
        image = peindre(FACADES[nom]["motif"], w, h)
    elif nom in ("muma_verre", "muma_opalin"):   # rive noire 9 %, verrière, traverse au tiers, soubassement blanc 5 %
        rive, bas = round(0.09 * h), h - round(0.05 * h)
        trait.rectangle((0, 0, w - 1, rive - 1), fill=(28, 30, 32))
        opalin = nom == "muma_opalin"
        vitrage(trait, 0, rive, w, bas, w // 2, (205, 208, 204) if opalin else VERRE, (150, 152, 150) if opalin else ACIER)
        y = rive + round((bas - rive) / 3)
        trait.rectangle((0, y - 1, w - 1, y + 1), fill=(150, 152, 150) if opalin else ACIER)
    elif nom == "muma_treillis":   # membrures haute et basse, poteau : le reste ajouré (alpha nul)
        trait.rectangle((0, 0, w - 1, h - 1), fill=(0, 0, 0, 0))
        for boite in ((0, 0, w - 1, round(0.14 * h)), (0, h - round(0.12 * h), w - 1, h - 1), (0, 0, 7, h - 1)):
            trait.rectangle(boite, fill=(*ACIER, 255))
        trait.line((8, h - 8, w // 2, 8, w - 1, h - 8), fill=(*ACIER, 255), width=3)   # treillis en V
    elif nom == "muma_aile":   # béton blanc, couvertine sombre, joint de panneau
        trait.rectangle((0, 0, w - 1, round(0.07 * h)), fill=(110, 110, 108))
        trait.rectangle((0, 0, 0, h - 1), fill=(196, 196, 190))
    elif nom == "ensm_peau":   # résille sombre, fentes vitrées verticales sans ordre (tirage fixe) : une pour 30 m²
        resille(trait, 0, 0, w, h, 1, 0.05)   # environ, de 0,4 m sur 1,5 à 3 m (photo de l'étrave, ESTIME)
        hasard = np.random.default_rng(2)
        for _ in range(12):
            x, y = int(hasard.integers(0, w - 9)), int(hasard.integers(0, h - 100))
            trait.rectangle((x, y, x + 8, y + int(hasard.integers(50, 100))), fill=FENTE)
    elif nom == "ensm_accueil":   # RDC haut vitré clair au-dessus, RDC bas vitré sombre dessous, nez de dalle
        vitrage(trait, 0, 0, w, h // 2, w // 2, VERRE)
        vitrage(trait, 0, h // 2, w, h, w // 2, VERRE_SOMBRE)
        trait.rectangle((0, h // 2 - 2, w - 1, h // 2 + 1), fill=ACIER)
    elif nom == "ensm_quai_bas":   # quai : RDC bas sombre ; RDC haut sous la résille, vitrage en biseau vers l'étrave
        vitrage(trait, 0, h // 2, w, h, 16, VERRE_SOMBRE)
        resille(trait, 0, 0, w, h // 2, 3, 0.0)
        trait.polygon([(round(0.17 * w), h // 2), (w, 0), (w, h // 2)], fill=VERRE)
        for x in range(round(0.17 * w) + 16, w, 16):   # montants du biseau
            trait.line((x, h // 2, x, round(h // 2 * (1 - (x - 0.17 * w) / (0.83 * w)))), fill=ACIER, width=2)
        trait.rectangle((0, h // 2 - 1, w - 1, h // 2), fill=ACIER)
    octets = io.BytesIO()
    image.save(octets, "PNG", optimize=True)
    return octets.getvalue()


def releves(surface) -> list:
    """Relèvement grille de la normale sortante de chaque pan d'une surface, dans l'ordre de prisme."""
    sortie = []
    for p in shapely.get_parts(shapely.orient_polygons(surface)):
        for anneau in (p.exterior, *p.interiors):
            c = shapely.get_coordinates(anneau)
            d = c[1:] - c[:-1]
            d = d[np.hypot(*d.T) > 1e-3]
            sortie += list(np.degrees(np.arctan2(d[:, 1], -d[:, 0])) % 360.0)
    return sortie


def pans(surface, bas, haut, mur) -> dict:
    """Murs d'une surface, {matériau : maillage} ; `mur` : un matériau, ou fonction (relèvement grille de la normale du
    pan) → matériau. Travée et étage de l'image du matériau (FACADES), sinon une travée de 1 m sur toute la hauteur."""
    choix = [mur(r) if callable(mur) else mur for r in releves(surface)]
    sortie = {}
    for m in sorted(set(choix)):
        f = FACADES.get(m, {})
        garde = np.array([c == m for c in choix])
        sortie[m] = prisme(surface, bas, haut, None if f.get("etire") else f.get("travee_m", 1.0), f.get("etage_m"),
                           garde)
    return sortie


def prisme(surface, bas, haut, travee: float | None, etage: float | None, garde=None) -> tuple:
    """Murs d'une surface de `bas` à `haut` (cotes, ou fonction xy → cotes), quatre sommets par pan, normales vers le
    dehors : positions (Est, Nord, cote), normales, (u, v), triangles. u : longueur déroulée / travee (None : de 0 à 1
    sur la longueur des pans gardés) ; v : −cote / etage (étages comptés depuis le pied, image répétée), ou de 0 en bas
    à −1 en haut si etage est None (une image sur toute la hauteur). `garde` : masque des pans (ordre de releves)."""
    sortie, rang = [], 0
    for p in shapely.get_parts(shapely.orient_polygons(surface)):
        for anneau in (p.exterior, *p.interiors):
            c = shapely.get_coordinates(anneau)
            a, b = c[:-1], c[1:]
            garde_ = np.hypot(*(b - a).T) > 1e-3
            a, b = a[garde_], b[garde_]
            if garde is not None:
                a, b, rang = a[garde[rang:rang + len(a)]], b[garde[rang:rang + len(a)]], rang + len(a)
            if not len(a):
                continue
            if travee is None:
                travee = float(np.hypot(*(b - a).T).sum())
            d, l = b - a, np.hypot(*(b - a).T)
            debut = np.concatenate([[0.0], np.cumsum(l)[:-1]]) / travee
            za, zb = ((haut(a), haut(b)) if callable(haut) else (np.full(len(a), haut), np.full(len(a), haut)))
            ya, yb = ((bas(a), bas(b)) if callable(bas) else (np.full(len(a), bas), np.full(len(a), bas)))
            pos = np.stack([np.column_stack([a, ya]), np.column_stack([b, yb]), np.column_stack([b, zb]),
                            np.column_stack([a, za])], axis=1).reshape(-1, 3)
            nor = np.repeat(np.column_stack([d[:, 1] / l, -d[:, 0] / l, np.zeros(len(a))]), 4, axis=0)
            hauteur = (za - ya).max() if etage is None else etage
            v = (-(pos[:, 2] - (ya.min() if etage is None else 0.0)) / hauteur).reshape(-1, 4)
            u = np.stack([debut, debut + l / travee, debut + l / travee, debut], axis=1)
            uv = np.stack([u, v], axis=2).reshape(-1, 2)
            sortie.append((pos, nor, uv, (4 * np.arange(len(a))[:, None] + (0, 1, 2, 0, 2, 3)).reshape(-1, 3)))
    return coller(sortie)


def coller(morceaux: list) -> tuple:
    """Morceaux (positions, normales, uv, triangles) en un seul."""
    rangs = np.cumsum([0, *(len(m[0]) for m in morceaux)])
    return (np.concatenate([m[0] for m in morceaux]), np.concatenate([m[1] for m in morceaux]),
            np.concatenate([m[2] for m in morceaux]), np.concatenate([m[3] + r for m, r in zip(morceaux, rangs)]))


def mesurer(m: dict) -> dict:
    """MNS, MNT (m NM) et BD ORTHO autour du modèle : {mns, mnt, ortho : (image, x, y des centres de mailles)}."""
    x0, y0, x1, y1 = np.array(shapely.bounds(m["emprise_bdtopo"])) + (-10.0, -10.0, 10.0, 10.0)
    boite = (np.floor(x0), np.floor(y0), np.ceil(x1), np.ceil(y1))
    sortie = {}
    lidar = m.get("lidar", LIDAR)
    for genre, dossier, pas in (("mns", lidar, PAS_MNS), ("mnt", lidar, PAS_MNS), ("ortho", ORTHO, PAS_ORTHO)):
        image, t = squelette.mosaique(dossier, genre, boite, pas)
        lignes, colonnes = image.shape[-2:]
        x, y = np.meshgrid(t.c + pas * (np.arange(colonnes) + 0.5), t.f - pas * (np.arange(lignes) + 0.5))
        sortie[genre] = (image if genre == "ortho" else image - NM_IGN69, x, y)
    return sortie


def dans(lieu: tuple, surface, retrait: float) -> np.ndarray:
    """Masque des mailles de `lieu` à plus de `retrait` m en dedans de `surface`."""
    return shapely.contains_xy(shapely.buffer(surface, -retrait), lieu[1], lieu[2])


def ajouter_collision(octets: bytes, boite) -> bytes:
    """Ajoute au .glb de bati.glb la boîte de collision « collision-colonly » (douze triangles tournés vers le dehors,
    comme banque_remarquables.remettre) et donne au matériau de la jupe la couleur de celui des modèles de la banque."""
    taille = struct.unpack_from("<I", octets, 12)[0]
    gltf, tampon = json.loads(octets[20:20 + taille]), bytearray(octets[28 + taille:])
    mini, maxi = boite
    coins = np.array([[x, y, z] for x in (mini[0], maxi[0]) for y in (mini[1], maxi[1]) for z in (mini[2], maxi[2])],
                     "<f4")
    faces = np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6],
                      [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]], "<u4").reshape(-1, 1)
    for valeurs, cible in ((coins, 34962), (faces, 34963)):
        tampon.extend(b"\0" * (-len(tampon) % 4))
        gltf["bufferViews"].append({"buffer": 0, "byteOffset": len(tampon), "byteLength": valeurs.nbytes, "target": cible})
        tampon.extend(valeurs.tobytes())
        gltf["accessors"].append({"bufferView": len(gltf["bufferViews"]) - 1, "count": len(valeurs),
                                  "componentType": 5125 if cible == 34963 else 5126,
                                  "type": "SCALAR" if cible == 34963 else "VEC3",
                                  **({"min": coins.min(0).tolist(), "max": coins.max(0).tolist()} if cible == 34962
                                     else {})})
    n = len(gltf["accessors"])
    gltf["meshes"].append({"name": "collision", "primitives": [{"attributes": {"POSITION": n - 2}, "indices": n - 1}]})
    gltf["nodes"].append({"name": "collision-colonly", "mesh": 1})
    gltf["scenes"][0]["nodes"] = [0, 1]
    for materiau in gltf["materials"]:
        if materiau["name"] == generer.JUPE:
            materiau["pbrMetallicRoughness"] |= {"baseColorFactor": JUPE_COULEUR, "roughnessFactor": 0.9}
        if FACADES.get(materiau["name"], {}).get("ajoure"):   # treillis : ajouré (alpha de l'image), vu des deux côtés
            materiau |= {"alphaMode": "MASK", "alphaCutoff": 0.5, "doubleSided": True}
    tampon.extend(b"\0" * (-len(tampon) % 4))
    gltf["buffers"] = [{"byteLength": len(tampon)}]
    texte = json.dumps(gltf, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    texte += b" " * (-len(texte) % 4)
    return (struct.pack("<4sII", b"glTF", 2, 28 + len(texte) + len(tampon))
            + struct.pack("<I4s", len(texte), b"JSON") + texte + struct.pack("<I4s", len(tampon), b"BIN\0") + tampon)


def construire(nom: str) -> tuple[bytes, dict, dict, dict]:
    """Un modèle : octets du .glb, fiche pour le maître, entrée du catalogue, description pour la planche. Contrôles
    d'emprise, de sommet et de hauteurs par assert."""
    cleabs, definir = MODELES[nom]
    m = definir(emprises(cleabs))
    lieu = mesurer(m)
    o = np.array([m["origine"].x, m["origine"].y])
    c = np.radians(m["cap_grille"])
    # (E, N) grille → (X, façade), vecteurs en ligne : X = E cos c − N sin c (relèvement c + 90°), façade = E sin c +
    # N cos c (relèvement c)
    rotation = np.array([[np.cos(c), np.sin(c)], [-np.sin(c), np.cos(c)]])
    pied = m["pied"]
    principale = (shapely.get_coordinates(m["principale"]) - o) @ rotation
    assert np.ptp(principale[:, 0]) > np.ptp(principale[:, 1]), f"{nom} : grand axe de l'emprise principale hors de X"

    # Contrôle du pied : la cote écrite est celle du MNT sous l'emprise principale.
    mnt = float(np.nanmedian(lieu["mnt"][0][dans(lieu["mnt"], m["principale"], 0.0)]))
    assert abs(mnt - pied) <= 0.1, f"{nom} : pied {pied} m, MNT {mnt:.2f} m sous l'emprise"
    # Couleurs des toits : médiane des mailles de la BD ORTHO en retrait de MARGE (banque_bati.mesurer).
    couleurs = dict(m["unies"])
    for materiau, surface in m["couleurs"].items():
        masque = dans(lieu["ortho"], surface, MARGE) & lieu["ortho"][0].any(0)
        assert masque.sum() >= 4, f"{nom} : {materiau}, trop peu de mailles de la BD ORTHO ({masque.sum()})"
        couleurs[materiau] = [int(v) for v in np.median(lieu["ortho"][0][:, masque], axis=1)]

    # Pièces : murs de `bas` (le pied par défaut) à `haut`, toit, sous-face si dite ; ou maillages tout faits (m NM).
    morceaux = {}
    for v in m["pieces"]:
        for materiau, maillage in v.get("maillages", {}).items():
            p, n, uv, t = maillage
            morceaux.setdefault(materiau, []).append((p - (0.0, 0.0, pied), n, uv, t))
        if "haut" not in v:
            continue
        haut = v["haut"]
        local = (lambda xy, h=haut: h(xy) - pied) if callable(haut) else haut - pied
        bas = v.get("bas", pied) - pied
        for materiau, murs in pans(v["emprise"], bas, local, v["mur"]).items():
            morceaux.setdefault(materiau, []).append(murs)
        if v["toit"]:
            toit = bati.faces(v["emprise"], local)
            assert toit is not None, f"{nom} : toit mal triangulé"
            morceaux.setdefault(v["toit"], []).append(toit)
        if v.get("dessous"):   # sous-face d'un porte-à-faux : le toit retourné à la cote du bas
            p, n, uv, t = bati.faces(v["emprise"], bas)
            morceaux.setdefault(v["dessous"], []).append((p, -n, uv, t[:, ::-1]))
    # Hauteurs : MNS contre le dessus du modèle, maille par maille, en retrait de MARGE (de « retrait » s'il est dit).
    hauteurs = []
    for v in m["mesures"]:
        haut = v["haut"]
        masque = dans(lieu["mns"], v["emprise"], v.get("retrait", MARGE))
        xy = np.column_stack([lieu["mns"][1][masque], lieu["mns"][2][masque]])
        modele = haut(xy) if callable(haut) else np.full(len(xy), haut)
        ecart = float(np.nanmedian(lieu["mns"][0][masque] - modele))
        hauteurs.append({"volume": v["nom"], "toit_modele_nm": round(float(np.median(modele)), 2),
                         "mns_nm": round(float(np.nanmedian(lieu["mns"][0][masque])), 2), "ecart_m": round(ecart, 2),
                         "mailles": int(masque.sum())})
        assert masque.sum() >= 4 and abs(ecart) <= HAUTEUR_MAX, f"{nom} : {v['nom']}, écart médian au MNS {ecart:.2f} m"
    # Jupe : du pied à JUPE_M dessous, le long du contour de ce qui touche le sol.
    morceaux[generer.JUPE] = [prisme(m["sol"], -JUPE_M, 0.0, 1.0, None)]

    # Emprise : Hausdorff entre le plan du modèle (vu de dessus, porte-à-faux compris : la BD TOPO trace les toits) et
    # la BD TOPO qu'il remplace ; et, pour information, entre ce qui touche le sol et la BD TOPO.
    # `emprise_hors` (facultatif) : parts de l'emprise de la BD TOPO où le MNS voit le sol (BD TOPO en retard sur le
    # LiDAR HD) ; ôtées de l'emprise jugée, motif dans la fiche.
    plan = shapely.union_all([v["emprise"] for v in m["pieces"]])
    if m.get("blocs"):   # blocs coupés l'un par l'autre : sans les fentes de calcul (< 0,5 m²) laissées entre eux
        plan = shapely.union_all([shapely.Polygon(p.exterior, [r for r in p.interiors if shapely.Polygon(r).area >= 0.5])
                                  for p in shapely.get_parts(shapely.union_all([plan, *(shapely.buffer(v["emprise"], 1e-6)
                                                                                     for v in m["pieces"])]))])
    jugee = shapely.difference(m["emprise_bdtopo"], m["emprise_hors"][0]) if m.get("emprise_hors") else m["emprise_bdtopo"]
    hausdorff = float(shapely.hausdorff_distance(plan, jugee, densify=0.01))   # contours redécoupés
    assert hausdorff <= HAUSDORFF_MAX, f"{nom} : écart de Hausdorff {hausdorff:.2f} m à la BD TOPO"
    hausdorff_sol = float(shapely.hausdorff_distance(m["sol"], jugee, densify=0.01))
    if m.get("emprise_hors"):   # la part ôtée doit être au sol au MNS (médiane à moins de HORS_MAX du pied)
        ici = dans(lieu["mns"], shapely.intersection(m["emprise_hors"][0], m["emprise_bdtopo"]), 0.5)
        hors_mns = np.nanpercentile(lieu["mns"][0][ici], [50, 90])
        assert ici.sum() >= 4 and hors_mns[0] - pied <= HORS_MAX, \
            f"{nom} : emprise ôtée, MNS médian {hors_mns[0]:.2f} m pour un pied à {pied} m"

    parties, images = [], []
    for materiau, liste in sorted(morceaux.items()):
        p, n, uv, t = coller(liste)
        p = np.column_stack([(p[:, :2] - o) @ rotation, p[:, 2]])   # repère du modèle : X, façade (−Z du glTF), haut
        n = np.column_stack([n[:, :2] @ rotation, n[:, 2]])
        image = dessiner(materiau) if materiau in FACADES else None
        if image:
            images.append({"nom": f"{materiau}.png", "pixels": list(FACADES[materiau]["pixels"]),
                           "octets_video": video(FACADES[materiau]["pixels"])})
        couleur = None if image or materiau == generer.JUPE else couleurs[materiau]
        parties.append({"nom": materiau, "couleur": couleur, "image": image, "positions": p, "normales": n, "uv": uv,
                        "triangles": t})
    sommets = np.concatenate([q["positions"] for q in parties if q["nom"] != generer.JUPE])
    mini, maxi = sommets.min(0), sommets.max(0)   # (X, façade, haut)
    boite_gltf = ([mini[0], mini[2], -maxi[1]], [maxi[0], maxi[2], -mini[1]])   # glTF : X, Y haut, Z = −façade
    octets = ajouter_collision(bati.glb(parties, GENERATEUR), boite_gltf)

    # Sommet : le plus haut du modèle contre le plus haut du MNS sur les emprises remplacées.
    # `sommet_hors` (facultatif) : surface ôtée de la recherche du sommet (objet que la charte omet), motif dans la fiche.
    sommet_ici = dans(lieu["mns"], m["emprise_bdtopo"], 0.0)
    if m.get("sommet_hors"):
        sommet_ici &= ~dans(lieu["mns"], m["sommet_hors"][0], 0.0)
    sommet_mns = float(np.nanmax(lieu["mns"][0][sommet_ici]))
    sommet = pied + float(maxi[2])
    assert abs(sommet - sommet_mns) <= SOMMET_MAX, f"{nom} : sommet {sommet:.2f} m, MNS {sommet_mns:.2f} m"

    lat, lon = geo.monde_vers_geo(np.array([o[0]]), np.array([o[1]]))
    gamma = float(geo.convergence(o[0], o[1]))
    cap_vrai = round((m["cap_grille"] + gamma) % 360.0, 1)   # relèvement vrai = relèvement grille + γ (§ 4.7)
    sources = [
        f"IGN, BD TOPO, bâtiment (extrait ign_decor_baie_de_seine du 03/11/2026, Licence Ouverte 2.0) : emprises "
        f"{', '.join(m['remplaces'])}",
        f"IGN, LiDAR HD, MNS et MNT au pas de 1 m (extrait {m.get('lidar', LIDAR).name}, Licence Ouverte 2.0) : sol, toits, "
        "sommet, lus au pas de 0,5 m",
        "IGN, BD ORTHO, maille de 1 m (extrait ign_decor_baie_de_seine, Licence Ouverte 2.0) : couleurs des toits, "
        "mesurées (médiane), aucune image tirée",
        "SHOM, Références Altimétriques Maritimes 2025, site « Le Havre » (fiche le_havre, [niveaux]) : NM = IGN69 − "
        f"{NM_IGN69} m",
        f"façades : images dessinées, d'après {m['aspect']} (ESTIME)" if m.get("aspect") else
        "façades : images dessinées, d'après l'aspect regardé sur des photographies publiques (ESTIME)"]
    fiche = {
        "format": 1, "nom": nom, "objet": m["titre"],
        "origine": {"lambert_manche_m": [round(float(o[0]), 2), round(float(o[1]), 2)],
                    "wgs84_deg": [round(float(lat[0]), 7), round(float(lon[0]), 7)],
                    "methode": m.get("origine_methode", "centroïde de l'emprise principale de la BD TOPO, au sol")},
        "cap": {"x3d_cap_vrai_deg": cap_vrai, "grille_deg": round(m["cap_grille"], 2), "convergence_deg": round(gamma, 3),
                "methode": "normale sortante du côté de la façade principale"},
        "pied": {"nm_m": pied, "ign69_m": round(pied + NM_IGN69, 3), "source": "MNT du LiDAR HD, médiane sous l'emprise"},
        "sommet": {"nm_m": round(sommet, 2), "ign69_m": round(sommet + NM_IGN69, 2),
                   "height_s57_m": round(sommet - PM95, 1), "mns_nm_m": round(sommet_mns, 2),
                   "ecart_m": round(sommet - sommet_mns, 2), "note": "HEIGHT = sommet − PM du coefficient 95 "
                                                                     f"({PM95} m NM, § 7.3.4)"},
        "bdtopo_remplaces": m["remplaces"],
        "controles": {"hausdorff_m": round(hausdorff, 2), "hausdorff_sol_m": round(hausdorff_sol, 2),
                      "porte_a_faux": m["porte_a_faux"], "hauteurs": hauteurs,
                      **({"emprise_hors": {"aire_m2": round(shapely.intersection(m["emprise_hors"][0],
                                                                                  m["emprise_bdtopo"]).area),
                                           "motif": m["emprise_hors"][1],
                                           "mns_mediane_nm": round(float(hors_mns[0]), 2),
                                           "mns_90e_centile_nm": round(float(hors_mns[1]), 2),
                                           "hausdorff_bdtopo_entiere_m": round(float(shapely.hausdorff_distance(
                                               plan, m["emprise_bdtopo"], densify=0.01)), 2)}}
                         if m.get("emprise_hors") else {}),
                      **({"sommet_hors": {"aire_m2": round(m["sommet_hors"][0].area, 1), "motif": m["sommet_hors"][1]}}
                         if m.get("sommet_hors") else {})},
        "sources": sources}
    entree = {
        "famille": "bati", "categorie": "remarquables",
        "dimensions": {"largeur": round(float(maxi[0] - mini[0]), 3), "longueur": round(float(maxi[1] - mini[1]), 3),
                       "hauteur": round(float(maxi[2]), 3), "enfoncement": 0.0,
                       "boite": [round(float(v), 3) + 0.0 for v in (*boite_gltf[0], *boite_gltf[1])]},
        "variantes": [], "collision": "collision-colonly", "noeuds": {},
        "classe_radar": "bati",   # comme les autres bâtiments de la banque (banque_remarquables.RADAR, « bati »)
        "s57": {"classe": "LNDMRK", "attributs": {"OBJNAM": m["titre"]}},
        "placement": "au point du maître, façade au cap du maître (x3d_cap) ; origine au sol du monde en ce point, "
                     "la jupe comble la pente",
        "provenance": "modélisé de zéro par outils/monde_3d/banque_remarquables_neufs.py",
        "source": " | ".join(sources), "licence": "production ETDEL, aucun élément tiers ; mesures sur des données "
                                                  "de l'IGN et du SHOM",
        "chemin": f"remarquables/{nom}.glb", "triangles": int(sum(len(q["triangles"]) for q in parties)),
        "charte": {"cap_deg": cap_vrai, "jupe_m": JUPE_M, "origine_m": [0.0, 0.0],
                   "origine_ign69_m": round(pied + NM_IGN69, 3)},   # pied de la fiche : cote de l'origine, posée par generer.py
        "images": images}
    anneaux = [(shapely.get_coordinates(r) - o).round(3).tolist()
               for p in shapely.get_parts(m["emprise_bdtopo"]) for r in (p.exterior, *p.interiors)]
    planche = {"nom": nom, "titre": m["titre"], "cap_grille": m["cap_grille"], "pied": pied, "hauteur": float(maxi[2]),
               "emprise": anneaux, "sortie": str(m.get("planches", PLANCHES))}
    return octets, fiche, entree, planche


def produire() -> tuple[dict, dict, dict]:
    """{fichier: octets} des sorties, catalogue et description de la planche."""
    fichiers, catalogue, planches = {}, {}, []
    for nom in MODELES:
        octets, fiche, entree, planche = construire(nom)
        fichiers[f"{nom}.glb"] = octets
        fichiers[f"{nom}.json"] = (json.dumps(fiche, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
        catalogue[nom] = entree
        planches.append(planche)
    fichiers["catalogue_ajouts.json"] = (json.dumps(catalogue, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    return fichiers, catalogue, {"modeles": planches}


def controler(fichiers: dict, catalogue: dict) -> None:
    """Relit les .glb écrits : nœuds, boîte, bornes."""
    for nom, e in catalogue.items():
        chemin = SORTIE / f"{nom}.glb"
        gltf, noeuds = lire_glb(chemin)
        assert set(noeuds) == {"corps", "collision-colonly"} and not any(
            {"translation", "rotation", "scale", "matrix"} & set(n) for n in noeuds.values()), f"{nom} : nœuds"
        corps = noeuds["corps"]
        assert np.allclose(noeuds["collision-colonly"]["boite"], e["dimensions"]["boite"], atol=1e-3), f"{nom} : boîte"
        assert abs(corps["boite"][1] + JUPE_M) < 1e-4 and generer.JUPE in corps["materiaux"], f"{nom} : jupe"
        pixels = [i["pixels"] for i in e["images"]]
        octets = chemin.stat().st_size
        assert corps["triangles"] == e["triangles"] <= TRIANGLES_MAX and octets <= OCTETS_MAX, f"{nom} : bornes"
        assert all(max(p) <= PIXELS_MAX for p in pixels) and len(gltf.get("images", [])) == len(pixels), f"{nom} : images"
        assert nom.isascii() and nom.replace("_", "").isalnum(), f"{nom} : nom"
        print(f"  ok : {nom}, nœuds corps et collision-colonly, {corps['triangles']} triangles (+ 12 de collision), "
              f"{len(gltf['materials'])} matériaux, {len(pixels)} images {pixels}, {octets} octets ; boîte "
              f"{e['dimensions']['largeur']:.1f} × {e['dimensions']['longueur']:.1f} × {e['dimensions']['hauteur']:.1f} m")


def main() -> None:
    premiere, catalogue, planche = produire()
    seconde, _, _ = produire()
    empreintes = {f: hashlib.sha256(o).hexdigest() for f, o in premiere.items()}
    assert empreintes == {f: hashlib.sha256(o).hexdigest() for f, o in seconde.items()}, "deux passes, octets différents"
    SORTIE.mkdir(parents=True, exist_ok=True)
    for fichier, octets in premiere.items():
        (SORTIE / fichier).write_bytes(octets)
    print(f"Remarquables neufs, {SORTIE} :")
    for nom in catalogue:
        f = json.loads(premiere[f"{nom}.json"])
        print(f"  {nom} : origine {f['origine']['lambert_manche_m']} m Lambert Manche, {f['origine']['wgs84_deg']} WGS84 ; "
              f"x3d_cap {f['cap']['x3d_cap_vrai_deg']}° ; pied {f['pied']['nm_m']} m NM, sommet {f['sommet']['nm_m']} m NM "
              f"(MNS {f['sommet']['mns_nm_m']}, écart {f['sommet']['ecart_m']} m) ; Hausdorff du plan "
              f"{f['controles']['hausdorff_m']} m à la BD TOPO (de ce qui touche le sol : "
              f"{f['controles']['hausdorff_sol_m']} m) ; porte-à-faux et évidements hors contrôle d'emprise : "
              f"{f['controles']['porte_a_faux']}")
        for h in f["controles"]["hauteurs"]:
            print(f"    {h['volume']:14} toit {h['toit_modele_nm']:6.2f} m NM, MNS {h["mns_nm"]:6.2f}, écart médian "
                  f"{h['ecart_m']:+.2f} m sur {h['mailles']} mailles")
    print("Contrôle des .glb relus :")
    controler(premiere, catalogue)
    print("  deux passes : mêmes SHA-256 " + ", ".join(f"{f} {e[:12]}" for f, e in empreintes.items()))
    # Planches : Blender en arrière-plan, des seuls modèles nommés sur la ligne de commande (tous sans nom), chacun dans
    # son dossier de captures
    noms = sys.argv[1:] or list(MODELES)
    assert set(noms) <= set(MODELES), f"modèles inconnus : {sorted(set(noms) - set(MODELES))}"
    for sortie in sorted({p["sortie"] for p in planche["modeles"] if p["nom"] in noms}):
        dossier = Path(sortie)
        dossier.mkdir(parents=True, exist_ok=True)
        modeles = [p for p in planche["modeles"] if p["nom"] in noms and p["sortie"] == sortie]
        for ancienne in dossier.glob("*.png"):   # planches d'une passe précédente, remplacées
            if ancienne.stem.startswith(tuple(p["nom"] for p in modeles)):
                ancienne.unlink()
        description = SORTIE / "planche.json"
        description.write_text(json.dumps({"modeles": modeles, "dossier": str(SORTIE), "sortie": sortie},
                                          ensure_ascii=False, indent=1), encoding="utf-8")
        blender = subprocess.run(
            [str(generer.BLENDER), "--background", "--factory-startup", "--python-exit-code", "1", "--python",
             str(Path(__file__).with_name("banque_remarquables_neufs_blender.py")), "--", str(description)],
            capture_output=True, text=True, encoding="utf-8")
        if blender.returncode:
            raise SystemExit(blender.stdout + blender.stderr + "\nBlender a échoué")
        print("\n".join("  " + ligne[3:] for ligne in blender.stdout.splitlines() if ligne.startswith(">> ")))


if __name__ == "__main__":
    main()

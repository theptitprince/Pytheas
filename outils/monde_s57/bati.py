# ETDEL © 2026 — terre d'une zone réelle, seconde partie : le bâti et les réservoirs, emprise, hauteurs et style
"""Étape 7 de la recette d'une zone (docs/30_monde.md, § 7.8.1), seconde partie, appelée par terre.py : le bâti du
rectangle de la zone, et de l'emprise de l'urbanisme visible du navire quand la fiche en porte une, dans le maître
(BUISGL_A, réservoirs en SILTNK_A), ses contrôles et ses aperçus (build/apercus/<zone>/bati_<vue>.png : le bâti teinté
par style de murs sur la BD ORTHO).

Règle du bâti ([terre.bati] de la fiche) : il n'est pas admis un à un comme les amers. Tout bâtiment et tout réservoir
de la source dont le centre est dans le rectangle de la zone, ou dans l'emprise de l'urbanisme visible du navire
(`urbanisme`, surfaces tirées par outils/monde_s57/urbanisme.py ; § 7.5.2, « Port d'une ville »), entre au maître, dans
le patch et hors du patch, amers compris (la 3D ne construit pas ce que couvre un modèle) ; seul celui de la zone à
données est dans la cellule (exporteur.py).

Source : IGN, BD TOPO, thèmes bâtiment et réservoir ([sources].bati), pour l'emprise et pour les attributs. Sens de
ses attributs : IGN, BD TOPO Explorer, classe Bâtiment (bdtopoexplorer.ign.fr/batiment, édition de septembre 2026, lu
le 12/11/2026).
- Égout (x3d_hauteur, m au-dessus du NM), haut des murs : `altitude_minimale_toit`, altitude du toit à l'arête de son
  contour ; à défaut `altitude_minimale_sol` + `hauteur`, celle-ci étant mesurée « entre le sol et le point haut de la
  gouttière » et valant 0 quand elle n'est pas connue (constaté au Havre, là où les deux écritures existent : écart
  de −0,5 à +0,1 m, nul pour la médiane). Altitudes NGF-IGN69 ramenées au NM par la fiche (nm_ign69).
- Faîtage (HEIGHT, m au-dessus de la PM du coefficient 95) : `altitude_maximale_toit`, altitude du faîte ; sans
  faîtage, toit plat à l'égout.
- Faîtage de la BD TOPO faux (décision de l'orchestrateur du 19/11/2026 : le maître porte la mesure) : elle mesure
  ses altitudes par corrélation d'images, et dans l'ombre d'une tour une annexe basse reçoit les cotes de la tour
  (LHV-BUISGL-2358 : 6,5 m au-dessus du sol au MNS, faîtage 37,6 m NM à la BD TOPO). Sous le MNS du LiDAR HD
  ([sources].relief, [relief].boite et ses extensions, des maîtres de la zone fine de config/monde.toml dans l'ordre de
  sa liste, le même pour tous : un bâtiment de deux maîtres y est mesuré pareil ; la première boîte qui contient
  l'emprise), sur le cœur de l'emprise (mailles à DEDANS au moins de ses murs, MAILLES_MIN au moins) : quand le
  faîtage de la BD TOPO dépasse de plus de ECART_FAITE le centile CENTILE_FAITE du cœur, faîtage à ce centile ; égout
  au plus bas de celui de la BD TOPO et de la médiane du bord du cœur (mailles à moins de DEDANS + une maille des
  murs : sur un toit à pans, au-dessus de la gouttière ; la BD TOPO plus basse est gardée) ; l'un et l'autre au moins
  au sol (`altitude_minimale_sol`, la même pour tous les maîtres ; à défaut le terrain du MNT maître le long des
  murs, ci-dessous), l'égout au plus au faîtage. Le MNS qui ne voit pas VU au-dessus de ce sol, ou dont le centile
  CENTILE_FAITE ou la médiane de MNS − MNT du LiDAR HD sur le cœur est sous VU (bâtiment plus récent que le LiDAR, ou disparu,
  emprise fausse : ESTIME, le MNS ne mesure pas un bâtiment qu'il ne voit pas ; le sol de la BD TOPO peut être plus
  bas que le terrain, PDM-BUISGL-0024 ; décision d'ETDEL du 19/11/2026) ne corrige rien : le bâtiment est listé à
  relire, BD TOPO gardée.
  Toit vu à plat (trop haut seulement) : quand le centile CENTILE_PLAT du cœur reste dans le quart bas (QUART) de
  l'écart entre l'égout ainsi tiré et le centile CENTILE_FAITE (un toit à pans le met aux trois quarts), ce centile
  est pris sur un voisin qui déborde sur l'emprise (LHV-BUISGL-15733,
  garages au pied d'un immeuble ; journal monde_toits_bas, 20/11/2026) : égout et faîtage à la médiane du cœur
  (ESTIME). Dans l'autre sens (passe Google Earth du front de mer :
  LHV-BUISGL-8513, tour de 61 m NM sur un îlot que la BD TOPO cote au socle, 13 m) : quand la médiane du cœur dépasse
  de plus de ECART_FAITE le faîtage de la BD TOPO, faîtage au même centile CENTILE_FAITE ; égout au plus haut de
  celui de la BD TOPO et de la médiane du bord, au plus au faîtage. ESTIME : la médiane déclenche (plus de la moitié
  du toit au-dessus : une antenne, une grue ou un arbre qui surplombe n'y suffit pas) ; le centile donne la cote,
  comme dans l'autre sens, que la règle ne défait donc pas (la médiane laisserait 8513, tour sur 46 % de l'emprise,
  à 17,7 m NM). Il faut aussi que la médiane du cœur dépasse de plus de ECART_FAITE celle de ses abords (de DEDANS à
  BANDE hors des murs), en hauteur au-dessus du MNT du LiDAR HD (pente de Sainte-Adresse) : un bâtiment se dresse
  au-dessus de sa rue, une frondaison qui le couvre déborde sur ses abords (LHV-BUISGL-4329, -13859 et -8609, sous les
  arbres) ; ESTIME, au prix des îlots continus, dont le voisin est
  aussi haut (PDM-BUISGL-8081, -8084, -8463 : 4 à 5 m sous le MNS, non montés). Ce que ces tests laissent passer
  sous les arbres, la fiche le nomme (`non_montes` : identifiant de la source et motif ; relu sur les vignettes de
  tous les bâtiments montés). Un bâtiment qui porte un amer des maîtres de la zone fine (point dans son emprise) n'est pas monté : l'amer et son
  modèle portent le haut (PDM-BUISGL-11003 sous la cheminée Nord de la centrale, LHV-BUISGL-1172 sous Saint-Joseph).
  Réservoir à toit flottant (passe des panoramas du 19/11/2026, journal monde_cuves_toits) : la BD TOPO lui donne pour
  égout et faîtage le pont, qui suit le remplissage, non le haut de la robe, que le marin voit. Quand le centile
  CENTILE_ROBE des mailles du MNS du LiDAR HD à moins de JANTE du mur dépasse de plus de ECART_ROBE le faîtage de la BD
  TOPO, égout et faîtage passent à ce centile (cylindre plat à la robe ; ESTIME), motif de tête ROBE. Mailles dans
  l'emprise seulement (le dehors porte merlons, tuyauteries, voisins) ; « Réservoir industriel » de la BD TOPO d'au
  moins AIRE_ROBE (un réservoir d'eau au sol, sous les arbres de Sainte-Adresse, prendrait leur cime).
  Registre : `ecart` et `ecart_motif` (cotes d'avant et d'après, tête RELEVE ou RELEVE_HAUT selon le
  sens) ; SORIND dit les deux sources (règle 9, décision de l'orchestrateur du 19/11/2026) : la BD TOPO en tête, pour
  l'emprise, puis LIDAR pour la hauteur. Ni les hauteurs de la fiche ni celles prises au MNS à 2 m ne sont touchées,
  ni les réservoirs (bac à toit flottant : le cœur voit le liquide, la robe est au mur).
- Sans aucune hauteur à la BD TOPO : toit plat à la médiane du MNS de l'IGN (mns/ du même dossier) sur l'emprise,
  ESTIME, dit dans SORIND, si elle dépasse de VU le sol (`altitude_minimale_sol`, à défaut la médiane du MNT du même
  dossier) ; sinon le bâtiment n'entre pas, et il est listé.
- Bâtiment élancé (`elancement` de la fiche, facultatif ; décision d'ETDEL du 15/11/2026) : un bâtiment dont la
  hauteur ne vient que du MNS (grue, portique, mât, arbre ou immeuble voisin vus par le MNS) n'entre pas quand son
  élancement, hauteur au-dessus du sol sur la racine de l'aire de son îlot, dépasse le `seuil` ; îlot : son emprise
  et celles qui la touchent (à CONTIGU près) d'égout au moins aussi haut, à ETAGE près, celles que la fiche exclut
  comprises quand la BD TOPO leur donne un égout (elles restent debout, portées par un modèle : sans elles, les petites
  pièces d'un bâtiment remplacé par un modèle, hautes au MNS, tombaient ; hôtel Homberg, 19/11/2026). Il est listé. Ce
  que la fiche garde nommément (`gardes` : identifiant et motif) entre. Les styles sont tirés avant : il ne change pas ceux de ses
  voisins.
- Faîtage qui n'est pas au-dessus du terrain du MNT maître le long des murs (son plus bas, lu tous les PAS entre les
  coins des mailles, chacun à la moyenne de ses quatre mailles : le sol de la 3D) : le bâtiment entre quand même, ses
  cotes telles que ses sources les donnent, et il est listé ; la 3D le pose sur son sol avec sa hauteur propre
  (décision d'ETDEL du 19/11/2026 : « On crée les bâtiments et on les pose sur notre sol 3D » ; avant elle, il
  n'entrait pas, recette croisée du 13/11/2026). Hors du MNT
  maître (son rectangle), le terrain est celui que le monde y pose, la base de la zone fine (config/monde.toml), son MNT
  de 25 m en bilinéaire aux centres des mailles (outils/monde_3d/grilles.py).
- Style (x3d_gabarit) : « <murs>/<toit> », un mot par texture de la 3D (§ 7.9.3). Matériaux : `materiaux_des_murs` et
  `materiaux_de_la_toiture`, que la BD TOPO tient des fichiers fonciers ; codes : Cerema, fiche 16 « DMATGM / DMATTO »
  des fichiers fonciers (mai 2018), tables MURS et TOITS : deux chiffres, un par matériau, sans ordre entre eux,
  0 indéterminé, 9 autres ; seuls les locaux d'habitation sont renseignés. ESTIME : de deux matériaux, celui du plus
  petit chiffre. Ville reconstruite (`reconstruction` de la fiche : années de début et de fin) : murs où entre le
  béton et `date_d_apparition` dans ces années, style à lui.
- Sans matériau à la BD TOPO, le mot est ESTIME, et SORIND le dit. D'abord d'après le bâtiment lui-même (« défaut ») :
  construction légère, leger/bac ; nature ou usage industriel (INDUSTRIELS), bardage/bac ; édifice (EDIFICES), murs de
  pierre ; tout autre bâtiment dont `usage_1` n'est pas « Résidentiel » (tertiaire, équipements, annexes,
  indifférencié), murs de béton, ESTIME sans source (décision de l'orchestrateur du 19/11/2026, passe Google Earth des
  bassins : les fichiers fonciers ne renseignent que les logements, et 457 des 583 « brique » héritées à moins de 300 m
  de l'eau n'en étaient pas). Sinon, pour un logement, le matériau le plus fréquent des bâtiments renseignés à moins
  de VOISINS (« voisins » ; un béton hérité ou par défaut suit la date du bâtiment). Sans voisin renseigné
  (« défaut ») : murs du matériau le plus fréquent des logements renseignés de la zone, dans sa classe de hauteur
  (HAUT) ; toit en terrasse s'il est plat (faîtage à moins de PLAT de l'égout), sinon du matériau le plus fréquent de
  la zone.
- « brique » est le code 4 des fichiers fonciers, les gros murs (structure, non parement) ; la brique vue en façade a
  son mot, « brique_apparente », pris seulement là où une source nomme le bâtiment, à la place des murs ci-dessus :
  `parements` de la fiche (cleabs : `mot` et `source`), ou OSM `building:material=brick` ([habillage].osm, ODbL,
  matériau de façade), sur le bâtiment de la BD TOPO couvert à PAREMENT au moins par la voie d'OSM ; SORIND le cite.
- Réservoirs : SILTNK_A, CATSIL 2 (réservoir), 4 pour un château d'eau ; style reservoir/terrasse, cylindre uni.
- Ce que la fiche corrige, par identifiant de la source (cleabs ; une clé sans objet arrête l'outil) : `exclus`, le
  motif pour lequel l'objet n'entre pas (il est listé) ; `hauteurs`, `egout` et `faitage` en m au-dessus du NM et
  leur `source`, à la place des cotes de la BD TOPO : l'objet est marqué `ecart`, motif et SORIND le disent.
Codes S-57 : catalogue OHI S-57 éd. 3.1, table livrée avec GDAL (s57expectedinput.csv).
"""

import collections
import json
import tomllib
from pathlib import Path

import matplotlib
import numpy as np
import pyogrio
import rasterio
import shapely
import shapely.geometry

from outils.chemins import CONFIG, MAITRES, SOURCES
from outils.monde_s57 import gabarit, squelette
from outils.monde_s57.fonds import lire
from outils.monde_s57.maitre_essai import ok
from outils.monde_s57.navigation import lire_ids, nul

from pytheas.commun import geo

matplotlib.use("Agg")   # aucune fenêtre
import matplotlib.pyplot as plt   # noqa: E402
from matplotlib.patches import Patch   # noqa: E402

from outils.monde_s57.apercu import _surfaces   # noqa: E402

SOURCE = "IGN BD TOPO"   # tête de SORIND, suivie de l'identifiant de l'objet (cleabs)
MURS = {"1": "pierre", "2": "pierre", "3": "beton", "4": "brique", "5": "agglomere", "6": "bois"}   # 2 : meulière
TOITS = {"1": "tuile", "2": "ardoise", "3": "zinc", "4": "terrasse"}                                # 4 : béton
VOCABULAIRE = ({*MURS.values(), "reconstruction", "bardage", "leger", "reservoir", "brique_apparente"},
               {*TOITS.values(), "bac"})
RESIDENTIEL = "Résidentiel"   # usage_1 de la BD TOPO des logements, seuls renseignés par les fichiers fonciers
PAREMENT = 0.5    # ESTIME : part de l'emprise de la BD TOPO sous la voie d'OSM qui dit le matériau ; la moitié au moins
# Hauteur reprise au LiDAR HD, citée dans SORIND, sans millésime : le registre des sources (jeux ign_lidar_hd_*) et
# source.toml ne donnent que les dates de téléchargement, non celles des vols (consigne de l'orchestrateur du 19/11/2026).
LIDAR = "IGN LiDAR HD, MNS à 1 m"
INDUSTRIELS = ("Industriel, agricole ou commercial", "Serre", "Silo")   # natures de la BD TOPO ; usage : Industriel
EDIFICES = ("Arc de triomphe", "Chapelle", "Château", "Eglise", "Fort, blockhaus, casemate", "Monument", "Tour, donjon")
VOISINS = 100.0   # m : rayon où un bâtiment sans matériau prend celui de ses voisins (consigne de l'étape 7)
VU = 2.0          # m : ESTIME, moins qu'un rez-de-chaussée ; en dessous le MNS, à la maille de 2 m, ne voit rien
HAUT = 12.0       # m : ESTIME, quatre niveaux ; murs plus hauts : classe des immeubles
PLAT = 1.5        # m : ESTIME ; la BD TOPO donne ses altitudes à 1 m près par corrélation, 2,5 m par interpolation
PAS = 1.0         # m : rééchantillonnage du MNS et du MNT pour les lire sur une emprise (médiane des emprises : 38 m²)
ECLAT = 1.0       # m² : ESTIME ; deux emprises qui se recouvrent de plus que cela se doublent (constaté : 0,43 m²)
ENTERRE = 1.0     # m : ESTIME ; égout à moins de cela au-dessus du terrain du MNT maître : listé pour la 3D
DOUTE = 10.0      # m : ESTIME, trois niveaux ; égout de la BD TOPO plus loin que cela du MNS sur l'emprise : à relire
PROCHE = 150.0    # m : ESTIME, rayon où un bâtiment est situé par l'amer du maître le plus proche
CONTIGU = 0.5     # m : ESTIME ; emprises jointives de la BD TOPO, à la grille du maître près : un même îlot
ETAGE = 3.0       # m : ESTIME, un niveau ; voisin d'égout au moins aussi haut, à cela près : de l'îlot
# Faîtage de la BD TOPO confronté au MNS du LiDAR HD : mêmes choix que outils/monde_3d/bati_enrichi.py (toit mesuré).
DEDANS = 1.0       # m : ESTIME ; une maille de 1 m dont le centre est plus près d'un mur mêle toit et sol : hors du cœur
MAILLES_MIN = 12   # ESTIME : mailles du cœur au moins (un toit de 4 × 3 m) ; en deçà le centile n'est que le maximum
CENTILE_FAITE = 95   # ESTIME : garde le faîte d'un toit à pans (la pente met 5 % des mailles au-dessus de 0,95 h) et
                     # écarte les pics de moins de 5 % de l'aire (antenne, cheminée, maille mêlée au mur d'une tour)
ECART_FAITE = 3.0    # m : ESTIME ; la BD TOPO est de 0,5 à 1,4 m au-dessus du MNS sur les toits plats (prototype du bâti
                     # enrichi, journal monde_bati_enrichi_prototype) et sa précision altimétrique va jusqu'à 2,5 m (PLAT)
CENTILE_PLAT = 75  # ESTIME : un toit vu à plat sur les trois quarts du cœur (journal monde_toits_bas, 20/11/2026)
QUART = 0.25       # ESTIME : sous un toit à pans, les hauteurs du cœur couvrent la pente, le centile 75 aux trois quarts ;
                   # sous un toit plat que déborde un voisin, il reste dans le quart bas de l'écart égout-faîtage
BANDE = 3.0        # m : ESTIME ; abords d'un bâtiment, de DEDANS à cela hors de ses murs : trottoir, cour, voisin bas
RELEVE = "faîtage de la BD TOPO au-dessus du MNS"   # têtes du motif d'une hauteur reprise au LiDAR HD : trop haute,
RELEVE_HAUT = "faîtage de la BD TOPO sous le MNS"   # trop basse
ROBE = "faîtage de la BD TOPO sous la robe de la cuve"   # réservoir à toit flottant : tête du motif
JANTE = 1.5     # m : ESTIME ; mailles du MNS à moins de cela du mur d'une cuve, dedans ou dehors : la robe (une maille et demie)
CENTILE_ROBE = 98   # ESTIME : haut de la robe, garde-corps et échelles compris (journal monde_cuves_toits, 19/11/2026)
ECART_ROBE = 1.0    # m : ESTIME ; robe au-dessus du faîtage de la BD TOPO de plus que cela : toit flottant enfoncé
AIRE_ROBE = 314.0   # m² : ESTIME, 20 m de diamètre ; les toits flottants sont ceux des grands bacs d'hydrocarbures : en
#                     deçà (cuves de 5 à 14 m à Port 2000), le centile prend un voisin ou une tuyauterie
COULEURS = {"reconstruction": "red", "beton": "royalblue", "brique": "saddlebrown", "brique_apparente": "orangered",
            "pierre": "gold", "agglomere": "violet", "bois": "limegreen", "bardage": "cyan", "leger": "white",
            "reservoir": "black"}


def zone_du_bati(fiche: dict):
    """Où le bâti de la source entre au maître : le rectangle de la zone, et l'emprise de l'urbanisme visible du navire
    ([terre.bati].urbanisme : une surface par contour, sommets en mètres Lambert Manche) quand la fiche en porte une."""
    surfaces = fiche.get("terre", {}).get("bati", {}).get("urbanisme", ())
    return shapely.union_all([shapely.box(*(fiche["emprise"][c] for c in ("x_min", "y_min", "x_max", "y_max"))),
                              *(shapely.Polygon(s) for s in surfaces)])


def tete(o: dict) -> str:
    """Source d'un objet du maître : son SORIND avant ce que l'outil y dit d'estimé."""
    return o["SORIND"].split(" ; ")[0]


def lire_source(dossier: Path, theme: str, rectangle) -> list[dict]:
    """Objets d'un thème de la BD TOPO dont le centre est dans le rectangle, dans l'ordre de leur identifiant
    (cleabs) : leurs attributs, et « geometry », l'emprise en Lambert Manche à la grille du maître, avec son centre
    et son aire d'avant la grille. Dalles GeoJSON (longitude, latitude, altitude), dont source.toml donne la boîte ;
    un objet à cheval sur deux dalles figure dans les deux."""
    x0, y0, x1, y1 = rectangle.bounds
    lat, lon = geo.monde_vers_geo(np.array([x0, x0, x1, x1]), np.array([y0, y1, y0, y1]))
    lus = {}
    for dalle in tomllib.loads((dossier / "source.toml").read_text(encoding="utf-8"))["fichiers"]:
        sud, ouest, nord, est = dalle["boite"]
        if (dalle["nom"].startswith(f"bdtopo/{theme}/") and sud < lat.max() and nord > lat.min()
                and ouest < lon.max() and est > lon.min()):
            for o in json.loads((dossier / dalle["nom"]).read_bytes())["features"]:
                lus[o["properties"]["cleabs"]] = o
    objets = []
    for cleabs in sorted(lus):
        brute = shapely.transform(shapely.force_2d(shapely.geometry.shape(lus[cleabs]["geometry"])),
                                  lambda p: np.column_stack(geo.geo_vers_monde(p[:, 1], p[:, 0])))
        parties = shapely.get_parts(shapely.set_precision(brute, squelette.PRECISION))
        g = parties[0] if len(parties) == 1 else shapely.MultiPolygon(parties)   # la source ne donne que des multiples
        if rectangle.contains((g if len(parties) else brute).centroid):
            objets.append(lus[cleabs]["properties"] | {"geometry": g, "centre": brute.centroid, "aire": brute.area})
    return objets


def mediane(grille: np.ndarray, boite, g) -> float:
    """Médiane d'une grille au pas PAS (ligne 0 au Nord) sur une emprise : mailles dont le centre est dedans, à défaut
    celle de son point intérieur ; nan hors de la grille ou sans donnée."""
    x0, _, _, y1 = boite
    ouest, sud, est, nord = g.bounds
    lignes = slice(max(int((y1 - nord) // PAS), 0), int((y1 - sud) // PAS) + 1)
    colonnes = slice(max(int((ouest - x0) // PAS), 0), int((est - x0) // PAS) + 1)
    z = grille[lignes, colonnes]
    x, y = np.meshgrid(x0 + (colonnes.start + np.arange(z.shape[1]) + 0.5) * PAS,
                       y1 - (lignes.start + np.arange(z.shape[0]) + 0.5) * PAS)
    dedans = shapely.contains_xy(g, x, y)
    if not dedans.any():
        p = g.representative_point()
        dedans = (np.abs(x - p.x) <= PAS / 2) & (np.abs(y - p.y) <= PAS / 2)
    valeurs = z[dedans]
    return float(np.nanmedian(valeurs)) if np.isfinite(valeurs).any() else np.nan


def materiau(code: str | None, table: dict[str, str]) -> str | None:
    """Mot d'un code de matériaux des fichiers fonciers ; None : indéterminé, autre ou absent."""
    chiffres = sorted(c for c in code or "" if c in table)
    return table[chiffres[0]] if chiffres else None


def heriter(formes: np.ndarray, declares: list, propres: list, defaut) -> list[tuple[str, str]]:
    """(mot, origine) de chaque bâtiment, pour les murs ou pour le toit : le mot déclaré (« BD TOPO ») ; sinon celui
    que ses propres attributs donnent (« défaut ») ; sinon le plus fréquent des déclarés à moins de VOISINS, d'emprise
    à emprise (« voisins » ; à égalité, le premier dans l'ordre alphabétique) ; sinon defaut(rang) (« défaut »)."""
    connus = np.flatnonzero([d is not None for d in declares])
    manquants = np.flatnonzero([d is None and p is None for d, p in zip(declares, propres)])
    votes = collections.defaultdict(collections.Counter)
    i, j = shapely.STRtree(formes[connus]).query(formes[manquants], predicate="dwithin", distance=VOISINS)
    for a, b in zip(manquants[i].tolist(), connus[j].tolist()):
        votes[a][declares[b]] += 1
    return [(d, "BD TOPO") if d is not None else (p, "défaut") if p is not None
            else (min(votes[k], key=lambda mot: (-votes[k][mot], mot)), "voisins") if k in votes
            else (defaut(k), "défaut") for k, (d, p) in enumerate(zip(declares, propres))]


def parements(fiche: dict, batiments: list[dict]) -> dict[str, tuple[str, str]]:
    """{cleabs: (mot, source)} des bâtiments dont une source nomme le parement : `parements` de la fiche, puis OSM
    `building:material=brick` ([habillage].osm), voie qui couvre PAREMENT au moins de l'emprise de la BD TOPO."""
    donnes = {c: (p["mot"], p["source"]) for c, p in fiche["terre"]["bati"].get("parements", {}).items()}
    assert all(m in VOCABULAIRE[0] for m, _ in donnes.values()), "[terre.bati].parements : mot hors du vocabulaire"
    if "osm" not in fiche.get("habillage", {}):   # zone sans extrait OSM d'habillage : la fiche seule
        return donnes
    formes = np.array([o["geometry"] for o in batiments], dtype=object)
    lat, lon = geo.monde_vers_geo(*shapely.total_bounds(formes).reshape(2, 2).T)
    _, _, wkb, (relations, voies) = pyogrio.raw.read(
        SOURCES / fiche["habillage"]["osm"], layer="multipolygons", bbox=(lon[0], lat[0], lon[1], lat[1]),
        where="other_tags LIKE '%\"building:material\"=>\"brick\"%'", columns=["osm_id", "osm_way_id"])
    arbre = shapely.STRtree(formes)
    for relation, voie, g in zip(relations, voies, shapely.from_wkb(wkb)):
        g = shapely.transform(g, lambda q: np.column_stack(geo.geo_vers_monde(q[:, 1], q[:, 0])))
        for k in arbre.query(g, predicate="intersects"):
            if formes[k].intersection(g).area >= PAREMENT * formes[k].area:
                donnes.setdefault(batiments[k]["cleabs"], ("brique_apparente", "OSM " + (
                    f"way/{voie}" if voie else f"relation/{relation}") + " (building:material=brick, ODbL)"))
    return donnes


def styles(batiments: list[dict], periode: list[int] | None,
           parement: dict[str, tuple[str, str]] = {}) -> list[tuple[str, str]]:
    """Style « <murs>/<toit> » de chaque bâtiment (attributs de la BD TOPO, `egout`, `faitage`, `sol`) et ce qui en est
    estimé (« murs voisins, toit défaut » ; vide quand les deux mots viennent de la BD TOPO ou d'un parement) ;
    `periode` : années de début et de fin de la reconstruction de la ville, None s'il n'y en a pas ; `parement` :
    murs que nomme une source (parements())."""
    formes = np.array([o["geometry"] for o in batiments], dtype=object)
    annees = [int(o["date_d_apparition"][:4]) if o["date_d_apparition"] else None for o in batiments]

    def reconstruit(k: int) -> bool:
        return bool(periode and annees[k]) and periode[0] <= annees[k] <= periode[1]

    declares = [materiau(o["materiaux_des_murs"], MURS) for o in batiments]
    hauts = [o["sol"] is not None and o["egout"] - o["sol"] >= HAUT for o in batiments]
    logements = [o["usage_1"] == RESIDENTIEL for o in batiments]
    # shortcut: une zone sans logement renseigné dans une classe de hauteur arrête l'outil ; lui donner alors son
    # défaut à la fiche.
    frequents = {classe: collections.Counter(d for d, h, r in zip(declares, hauts, logements) if d and r and h == classe)
                 for classe in (False, True)}
    murs = heriter(
        formes, ["reconstruction" if d and "3" in o["materiaux_des_murs"] and reconstruit(k) else d
                 for k, (d, o) in enumerate(zip(declares, batiments))],
        ["leger" if o["construction_legere"]
         else "bardage" if o["nature"] in INDUSTRIELS or o["usage_1"] == "Industriel"
         else "pierre" if o["nature"] in EDIFICES else None if r else "beton"
         for o, r in zip(batiments, logements)],
        lambda k: frequents[hauts[k]].most_common(1)[0][0])
    # Un béton qui n'est pas déclaré suit la date du bâtiment, quand elle est connue.
    murs = [("reconstruction" if reconstruit(k) else "beton", origine)
            if origine != "BD TOPO" and mot in ("beton", "reconstruction") and annees[k] else (mot, origine)
            for k, (mot, origine) in enumerate(murs)]
    murs = [(parement[o["cleabs"]][0], "parement") if o["cleabs"] in parement else m for o, m in zip(batiments, murs)]
    declares = [materiau(o["materiaux_de_la_toiture"], TOITS) for o in batiments]
    frequent = collections.Counter(filter(None, declares)).most_common(1)[0][0]
    toits = heriter(formes, declares,
                    ["bac" if (mot, origine) in (("leger", "défaut"), ("bardage", "défaut")) else None
                     for mot, origine in murs],
                    lambda k: "terrasse" if batiments[k]["faitage"] - batiments[k]["egout"] < PLAT else frequent)
    return [(f"{m}/{t}", ", ".join(f"{partie} {origine}" for partie, origine in (("murs", om), ("toit", ot))
                                   if origine not in ("BD TOPO", "parement"))) for (m, om), (t, ot) in zip(murs, toits)]


def dessiner(fiche: dict, chemin: Path) -> tuple[dict[str, list[dict]], list[str], list[str], list[str]]:
    """Bâtiments et réservoirs par table, avec la table ids entière ; ceux de la source qui n'entrent pas, avec la
    raison, du plus grand au plus petit ; ceux à relire ; ceux dont le faîtage est sous le terrain du MNT maître. Un
    objet déjà au maître garde son id_monde (tête de son SORIND), un nouveau suit tous ceux de la table ids, où un
    identifiant retiré reste (§ 7.3.7)."""
    code, niveaux, regle = fiche["zone"]["code"], fiche["niveaux"], fiche["terre"]["bati"]
    exclus, corriges, nm = regle.get("exclus", {}), regle.get("hauteurs", {}), niveaux["nm_ign69"]
    non_montes = regle.get("non_montes", {})
    dossier = SOURCES / fiche["sources"]["bati"]
    date = tomllib.loads((dossier / "source.toml").read_text(encoding="utf-8"))["date_telechargement"].replace("-", "")
    zone = zone_du_bati(fiche)
    rectangle = tuple(fiche["emprise"][c] for c in ("x_min", "y_min", "x_max", "y_max"))
    # MNS et MNT du dossier, lus seulement s'il manque une hauteur : sur le rectangle pour un bâtiment dont le centre y
    # est, sur la boîte de la zone du bâti pour les autres (le rééchantillonnage dépend de la boîte, au cm près)
    reliefs = {}
    absents, relire, debout, sous_sol = [], [], [], []
    with rasterio.open(chemin.with_name("mnt_maitre.tif")) as fichier:   # terrain du monde, ligne 0 au Sud
        bord, (x0, y0), maille = np.pad(fichier.read(1)[::-1], 1, mode="edge"), fichier.bounds[:2], fichier.res[0]
    noeuds = (bord[:-1, :-1] + bord[1:, :-1] + bord[:-1, 1:] + bord[1:, 1:]) / 4   # coins des mailles
    base = None
    monde = tomllib.loads((CONFIG / "monde.toml").read_text(encoding="utf-8"))
    fine = next((z for z in monde["zones"] if chemin.parent.name in z["maitres"]), None)
    lidar = []   # [dossier, boîte, pas, MNS et MNT en m NGF-IGN69, lus à la première emprise qui en a besoin]
    for f in ([tomllib.loads((CONFIG / "zones" / f"{m}.toml").read_text(encoding="utf-8")) for m in fine["maitres"]]
              if fine else [fiche]):
        if "relief" in f and "relief" in f.get("sources", {}):
            lidar += [[SOURCES / f["sources"]["relief"], tuple(b), f["relief"]["pas_m"], None, None]
                      for b in (f["relief"]["boite"], *f["relief"].get("extensions", {}).values())]
        if "boite_large" in f.get("relief", {}):   # LiDAR HD à 1 m du rectangle ([sources].relief_large), après les autres (Antifer)
            lidar.append([SOURCES / f["sources"]["relief_large"], tuple(f["relief"]["boite_large"]), f["relief"]["pas_m"], None, None])
        # LiDAR HD à 1 m pour le bâti seul ([sources].relief_bati, [relief].bati : boîtes nommées), hors du MNT maître
        # (Seine, estuaire : Honfleur et la rive Sud, où [relief].boite ne va pas et où le MNT garde le RGE ALTI)
        lidar += [[SOURCES / f["sources"]["relief_bati"], tuple(b), f["relief"]["pas_m"], None, None]
                  for b in f.get("relief", {}).get("bati", {}).values()]
    # Amers des maîtres de la zone fine (un bâtiment de deux maîtres est jugé pareil) : le haut d'un bâtiment qui en porte
    # un. Le maître écrit garde ses amers d'abord (terre.py) ; celui d'un voisin est relu tel quel.
    porteurs = []
    for m in fine["maitres"] if fine else [chemin.parent.name]:
        voisin = chemin if m == chemin.parent.name else MAITRES / m / "maitre.gpkg"
        if voisin.exists():
            couches = set(pyogrio.list_layers(voisin)[:, 0])
            porteurs += [o["geometry"] for t in ("LNDMRK_P", "BUISGL_P", "SILTNK_P") if t in couches
                         for o in lire(voisin, t)]
    porteurs = shapely.union_all(porteurs)
    shapely.prepare(porteurs)
    if "urbanisme" in regle:   # hors du MNT maître, la base de la zone fine (mosaïque de ses fenêtres, dans l'ordre
        from outils.monde_3d import grilles   # de la fiche du monde) : le terrain que le monde y pose ; import à l'appel
        base = grilles.base_mosaique(fine["base"])   # ligne 0 au Sud, mailles de 25 m

    def terrain(g) -> float:
        """Plus bas du terrain le long des murs, en m au-dessus du NM (interpolation bilinéaire) : MNT maître ; pour un
        bâtiment dont le centre est hors de lui, la base là où il ne s'étend pas (celui du rectangle, inchangé, prend
        le bord du MNT maître)."""
        xy = shapely.get_coordinates(shapely.segmentize(g.boundary, PAS))
        c, l = ((xy - (x0, y0)) / maille).T
        k, m = np.clip(c.astype(int), 0, noeuds.shape[1] - 2), np.clip(l.astype(int), 0, noeuds.shape[0] - 2)
        u, v = c - k, l - m
        z = (noeuds[m, k] * (1 - u) * (1 - v) + noeuds[m, k + 1] * u * (1 - v)
             + noeuds[m + 1, k] * (1 - u) * v + noeuds[m + 1, k + 1] * u * v)
        dehors = (c < 0) | (c > noeuds.shape[1] - 1) | (l < 0) | (l > noeuds.shape[0] - 1)
        centre = (np.array(g.centroid.coords[0]) - (x0, y0)) / maille
        if base is not None and dehors.any() and not (0 <= centre[0] <= noeuds.shape[1] - 1
                                                       and 0 <= centre[1] <= noeuds.shape[0] - 1):
            zb, (bx0, by0), (dl, dc) = base
            cb, lb = ((xy[dehors] - (bx0, by0)) / 25 - 0.5).T
            k = np.clip(np.floor(cb).astype(int) + dc, 0, zb.shape[1] - 2)
            m = np.clip(np.floor(lb).astype(int) + dl, 0, zb.shape[0] - 2)
            u, v = np.clip(cb - (k - dc), 0, 1), np.clip(lb - (m - dl), 0, 1)
            z[dehors] = (zb[m, k] * (1 - u) * (1 - v) + zb[m, k + 1] * u * (1 - v) + zb[m + 1, k] * (1 - u) * v
                         + zb[m + 1, k + 1] * u * v)
        return float(z.min())

    def toit(g, relatif: bool = False) -> tuple[float, float, float, float, float] | None:
        """Centile CENTILE_FAITE du MNS du LiDAR HD sur le cœur de l'emprise, médiane du bord du cœur, médiane du cœur,
        médiane des abords et centile CENTILE_PLAT du cœur, en m NGF-IGN69 (au-dessus du MNT du LiDAR HD si `relatif`) ; None hors du LiDAR HD ou à
        moins de MAILLES_MIN mailles."""
        carte = next((c for c in lidar if shapely.box(*c[1]).contains(g)), None)
        if carte is None:
            return None
        for k, genre in ((3, "mns"), (4, "mnt"))[:1 + relatif]:
            if carte[k] is None:
                carte[k] = squelette.mosaique(carte[0], genre, carte[1], carte[2])[0]
        (bx0, _, _, by1), pas, z = carte[1:4]
        z = z - carte[4] if relatif else z
        x0, y0, x1, y1 = shapely.buffer(g, BANDE).bounds
        c0, c1 = max(int((x0 - bx0) // pas), 0), min(int((x1 - bx0) // pas) + 1, z.shape[1])
        r0, r1 = max(int((by1 - y1) // pas), 0), min(int((by1 - y0) // pas) + 1, z.shape[0])
        x, y = np.meshgrid(bx0 + (np.arange(c0, c1) + 0.5) * pas, by1 - (np.arange(r0, r1) + 0.5) * pas)
        z = z[r0:r1, c0:c1]
        dans = shapely.contains_xy(g, x, y)
        dehors, dans = ~dans & np.isfinite(z), dans & np.isfinite(z)
        d = shapely.distance(shapely.points(x[dans], y[dans]), g.boundary)
        coeur = z[dans][d >= DEDANS]
        if coeur.size < MAILLES_MIN:
            return None
        bord = z[dans][(d >= DEDANS) & (d < DEDANS + pas)]
        e = shapely.distance(shapely.points(x[dehors], y[dehors]), g)
        autour = z[dehors][(e >= DEDANS) & (e <= BANDE)]
        return (float(np.percentile(coeur, CENTILE_FAITE)), float(np.median(bord if bord.size else coeur)),
                float(np.median(coeur)), float(np.median(autour)) if autour.size else np.nan,
                float(np.percentile(coeur, CENTILE_PLAT)))

    def robe(g) -> float | None:
        """Centile CENTILE_ROBE du MNS du LiDAR HD (m NGF-IGN69) sur les mailles de l'emprise à moins de JANTE de son mur ;
        None hors du LiDAR HD ou à moins de MAILLES_MIN mailles."""
        anneau = g.buffer(JANTE)
        carte = next((c for c in lidar if shapely.box(*c[1]).contains(anneau)), None)
        if carte is None:
            return None
        if carte[3] is None:
            carte[3] = squelette.mosaique(carte[0], "mns", carte[1], carte[2])[0]
        (bx0, _, _, by1), pas, z = carte[1:4]
        x0, y0, x1, y1 = anneau.bounds
        c0, c1 = max(int((x0 - bx0) // pas), 0), min(int((x1 - bx0) // pas) + 1, z.shape[1])
        r0, r1 = max(int((by1 - y1) // pas), 0), min(int((by1 - y0) // pas) + 1, z.shape[0])
        x, y = np.meshgrid(bx0 + (np.arange(c0, c1) + 0.5) * pas, by1 - (np.arange(r0, r1) + 0.5) * pas)
        z = z[r0:r1, c0:c1]
        pres = (shapely.distance(shapely.points(x, y), g.boundary) < JANTE) & np.isfinite(z) & shapely.contains_xy(g, x, y)
        return float(np.percentile(z[pres], CENTILE_ROBE)) if pres.sum() >= MAILLES_MIN else None

    def cotes(o: dict) -> bool:
        """Pose `sol`, `egout`, `faitage` (m NGF-IGN69), `mns` (hauteur prise au MNS) et `fiche` (motif des cotes que
        la fiche met à la place de celles de la source) ; faux : l'objet n'entre pas (sans hauteur, exclu, ou faîtage
        qui n'est pas au-dessus du terrain du MNT maître)."""
        o["sol"], o["egout"], o["mns"] = o["altitude_minimale_sol"], o["altitude_minimale_toit"], False
        if not o["egout"] and o["sol"] is not None and o["hauteur"]:   # 0 : hauteur ou altitude inconnue
            o["egout"] = o["sol"] + o["hauteur"]
        donne, raison = corriges.get(o["cleabs"]), "emprise vide ou en plusieurs morceaux à la grille du maître"
        if o["cleabs"] in exclus:
            if o["egout"]:   # exclu du maître, mais debout (un modèle le porte) : îlot de ses voisins, pour l'élancement
                debout.append((o["geometry"], o["egout"]))
            o["egout"], donne, raison = None, None, f"exclu par la fiche, {exclus[o['cleabs']]}"
        elif o["geometry"].geom_type == "Polygon" and not o["egout"] and not donne:
            boite = rectangle if shapely.box(*rectangle).contains(o["geometry"].centroid) else zone.bounds
            for genre in ("mns", "mnt"):
                if (genre, boite) not in reliefs:
                    reliefs[genre, boite] = squelette.mosaique(dossier, genre, boite, PAS)[0]
            sommet = mediane(reliefs["mns", boite], boite, o["geometry"])
            sol = mediane(reliefs["mnt", boite], boite, o["geometry"]) if o["sol"] is None else o["sol"]
            if sommet - sol >= VU:   # faux aussi sans MNS ou sans sol (nan)
                o["egout"], o["mns"], o["dessus"] = round(sommet, 2), True, sommet - sol
            raison = "sans hauteur à la BD TOPO, " + ("sans MNS ou sans sol sur l'emprise" if np.isnan(sommet - sol)
                                                       else f"et le MNS n'est qu'à {sommet - sol:.2f} m du sol")
        nom = o["nom"] = f"{o['cleabs']} ({o['centre'].x:.0f} / {o['centre'].y:.0f}, {o['aire']:.0f} m²)"
        if o["geometry"].geom_type != "Polygon" or not (o["egout"] or donne):
            absents.append((o["aire"], f"{nom} : {raison}"))
            return False
        o["faitage"] = o["egout"] and max(o["altitude_maximale_toit"] or o["egout"], o["egout"])
        o["fiche"] = donne and (
            "hauteur de la BD TOPO (" + (f"égout {o['egout'] - nm:.2f}, faîtage {o['faitage'] - nm:.2f} m NM"
                                         if o["egout"] else "aucune") + ") remplacée par celle de la fiche : "
            + donne["source"])
        if donne:   # cotes de la fiche, en m au-dessus du NM
            o["egout"], o["faitage"], o["mns"] = donne["egout"] + nm, donne["faitage"] + nm, False
        sol, o["releve"] = terrain(o["geometry"]), None
        # Réservoirs écartés : le cœur d'un bac à toit flottant voit le toit au niveau du liquide, la robe reste au mur
        # (mesuré à Port 2000 : cœur 7 à 13 m NM, murs 18 à 26 m NM, au-dessus de la BD TOPO).
        mesure = None if donne or o["mns"] or not o["cleabs"].startswith("BATIMENT") else toit(o["geometry"])
        haut = (bool(mesure) and mesure[2] - o["faitage"] > ECART_FAITE   # plus de la moitié du cœur au-dessus,
                and not porteurs.intersects(o["geometry"])   # sinon l'amer (cheminée, clocher) porte le haut,
                and o["cleabs"] not in non_montes
                and (r := toit(o["geometry"], True)) is not None
                and r[2] - r[3] > ECART_FAITE)   # dressé au-dessus de ses abords
        if mesure and (o["faitage"] - mesure[0] > ECART_FAITE or haut):   # faîtage de la BD TOPO faux : LiDAR HD
            faite, bord, milieu, _, trois_quarts = mesure
            # m NGF-IGN69 ; le sol de la BD TOPO, le même pour tous les maîtres (le MNT maître diffère de l'un à l'autre)
            plancher = o["sol"] if o["sol"] is not None else sol + nm
            # Le MNS ne voit rien au-dessus du MNT du LiDAR HD sur le cœur (centile CENTILE_FAITE de MNS − MNT sous VU) :
            # il ne mesure pas le bâtiment, qui n'est pas abaissé (décision d'ETDEL du 19/11/2026, PDM-BUISGL-0024). De
            # même quand la médiane de MNS − MNT sur le cœur est sous VU : un arbre ou un mur voisin sur 5 % du cœur
            # remonte le centile, la moitié du cœur au sol dit que le MNS ne voit pas le bâtiment (ESTIME ; panoramas du
            # 19/11/2026 : LHV-BUISGL-8987, terminal croisières LHV-BUISGL-8584, plus récent que le LiDAR HD).
            vide = not haut and (r := toit(o["geometry"], True)) is not None and min(r[0], r[2]) < VU
            if not haut and (faite - plancher < VU or vide):
                relire.append(f"{nom} : faîtage {o['faitage'] - nm:.2f} m NM à la BD TOPO, MNS du LiDAR HD à "
                              f"{faite - plancher:.2f} m du sol de la BD TOPO ({faite - nm:.2f} m NM)"
                              + (f", centile {CENTILE_FAITE} et médiane du cœur à {r[0]:.2f} et {r[2]:.2f} m au-dessus du "
                                 "MNT du LiDAR HD" if vide else "") + " : BD TOPO gardée")
            else:
                avant = f"égout {o['egout'] - nm:.2f}, faîtage {o['faitage'] - nm:.2f}"
                o["egout"] = min(max(o["egout"], bord) if haut else max(min(o["egout"], bord), plancher), faite)
                o["faitage"] = faite
                # Toit plat vu sur les trois quarts du cœur : le centile CENTILE_FAITE est pris sur un voisin qui
                # déborde (LHV-BUISGL-15733, garages au pied d'un immeuble) ; toit plat à la médiane du cœur.
                plat = (not haut and faite - o["egout"] >= PLAT   # en deçà de PLAT, le toit est déjà plat (styles)
                        and trois_quarts - o["egout"] < QUART * (faite - o["egout"]))
                if plat:
                    o["egout"] = o["faitage"] = milieu
                o["releve"] = (f"{RELEVE_HAUT if haut else RELEVE} : {avant} m NM à la BD TOPO, centile "
                               f"{CENTILE_FAITE} du MNS du LiDAR HD sur le cœur de l'emprise {faite - nm:.2f}, médiane "
                               f"{milieu - nm:.2f}, médiane de son bord {bord - nm:.2f} m NM"
                               + (f", centile {CENTILE_PLAT} {trois_quarts - nm:.2f} m NM, dans le quart bas de "
                                  "l'écart égout-faîtage (voisin qui déborde) : toit plat à la médiane" if plat else "")
                               + f" ; égout {o['egout'] - nm:.2f}, faîtage {o['faitage'] - nm:.2f} m NM")
        jante = (robe(o["geometry"]) if not (donne or o["mns"]) and o["nature"] == "Réservoir industriel"
                 and o["aire"] >= AIRE_ROBE else None)
        if jante is not None and jante - o["faitage"] > ECART_ROBE:   # toit flottant enfoncé : la robe
            avant = f"égout {o['egout'] - nm:.2f}, faîtage {o['faitage'] - nm:.2f}"
            o["egout"] = o["faitage"] = jante
            o["releve"] = (f"{ROBE} : {avant} m NM à la BD TOPO (le pont) ; centile {CENTILE_ROBE} du MNS du LiDAR HD à "
                           f"moins de {JANTE:g} m du mur {jante - nm:.2f} m NM ; égout {jante - nm:.2f}, faîtage "
                           f"{jante - nm:.2f} m NM")
        faitage = round(o["faitage"] - nm, 2)
        if faitage <= sol:   # entre quand même : la 3D le pose sur son sol (décision d'ETDEL du 19/11/2026)
            sous_sol.append(f"{nom} : faîtage à {faitage:.2f} m NM, pas au-dessus du terrain du MNT maître le long de "
                            f"ses murs ({sol:.2f} m NM)")
        return True

    lus = {table: lire_source(dossier, theme, zone)
           for table, theme in zip(gabarit.BATI, ("batiment", "reservoir"))}
    elance = regle.get("elancement", {})
    inconnus = ((exclus.keys() | corriges.keys() | non_montes.keys() | elance.get("gardes", {}).keys())
                - {o["cleabs"] for objets in lus.values() for o in objets})
    assert not inconnus, f"[terre.bati], exclus, hauteurs, non_montes, gardes : aucun bâtiment de la source sous {sorted(inconnus)}"
    lus = {table: [o for o in objets if cotes(o)] for table, objets in lus.items()}
    parement = parements(fiche, lus["BUISGL_A"])
    inconnus = regle.get("parements", {}).keys() - {o["cleabs"] for o in lus["BUISGL_A"]}
    assert not inconnus, f"[terre.bati].parements : aucun bâtiment au maître sous {sorted(inconnus)}"
    estimes = dict(zip((o["cleabs"] for o in lus["BUISGL_A"]),
                       styles(lus["BUISGL_A"], fiche["terre"]["bati"].get("reconstruction"), parement)))
    if elance:
        tous = lus["BUISGL_A"] + lus["SILTNK_A"]
        formes = np.array([o["geometry"] for o in tous] + [g for g, _ in debout], dtype=object)
        egouts = [o["egout"] for o in tous] + [e for _, e in debout]   # m NGF-IGN69
        aires = shapely.area(formes)
        ilots = aires.copy()   # aire de l'îlot de chacun
        for a, b in zip(*shapely.STRtree(formes).query(formes, predicate="dwithin", distance=CONTIGU).tolist()):
            if a != b and egouts[b] >= egouts[a] - ETAGE:
                ilots[a] += aires[b]
        ecartes = set()
        for o, aire in zip(lus["BUISGL_A"], ilots):
            if o["mns"] and o["cleabs"] not in elance.get("gardes", {}) and o["dessus"] / aire ** 0.5 > elance["seuil"]:
                ecartes.add(o["cleabs"])
                absents.append((o["aire"], f"{o['nom']} : hauteur prise au MNS, {o['dessus']:.2f} m au-dessus du sol, "
                                           f"pour {aire:.0f} m² d'îlot : élancement {o['dessus'] / aire ** 0.5:.2f}, "
                                           f"au-delà du seuil de la fiche ({elance['seuil']:g}), pas croyable"))
        lus["BUISGL_A"] = [o for o in lus["BUISGL_A"] if o["cleabs"] not in ecartes]
    ids, presentes = lire_ids(chemin), set(pyogrio.list_layers(chemin)[:, 0])
    anciens = {tete(o): o["id_monde"] for table in gabarit.BATI if table in presentes for o in lire(chemin, table)}
    numeros, fidn = {}, max(ids.values(), default=0)
    for i in ids:
        numeros[i.split("-")[1]] = max(numeros.get(i.split("-")[1], 0), int(i.rsplit("-", 1)[1]))
    objets = {table: [] for table in gabarit.BATI} | {"ids": [{"id_monde": i, "fidn": f} for i, f in ids.items()]}
    for table, sources in lus.items():
        for o in sources:
            id_monde = anciens.get(f"{SOURCE} {o['cleabs']}")
            if id_monde is None:
                numeros[table[:6]] = numeros.get(table[:6], 0) + 1
                id_monde = f"{code}-{table[:6]}-{numeros[table[:6]]:04d}"
            if id_monde not in ids:
                fidn += 1
                objets["ids"].append({"id_monde": id_monde, "fidn": fidn})
            style, estime = estimes.get(o["cleabs"], ("reservoir/terrasse", ""))
            egout, faitage = (round(o[c] - nm, 2) for c in ("egout", "faitage"))   # m NM, au cm
            objets[table].append({
                "geometry": o["geometry"], "id_monde": id_monde, "SORDAT": date,
                "ecart": bool(o["fiche"] or o["releve"]), "ecart_motif": o["fiche"] or o["releve"],
                "SORIND": f"{SOURCE} {o['cleabs']}" + " ; hauteur ESTIME : MNS IGN" * o["mns"]
                          + (f" ; hauteur : {corriges[o['cleabs']]['source']}" if o["fiche"] else "")
                          + (f" ; hauteur : {LIDAR}" if o["releve"] else "")
                          + (f" ; murs : {parement[o['cleabs']][1]}" if o["cleabs"] in parement else "")
                          + (f" ; style ESTIME : {estime}" if estime else ""),
                "HEIGHT": round(faitage - niveaux["pm95"], 2), "x3d_hauteur": egout, "x3d_gabarit": style,
                **({"CATSIL": 4 if o["nature"] == "Château d'eau" else 2} if table == "SILTNK_A" else {})})
    return objets, [ligne for _, ligne in sorted(absents, reverse=True)], relire, sous_sol


def controler(fiche: dict, emprise, chemin: Path, maitre: dict[str, list[dict]]) -> None:
    """Contrôles du bâti d'un maître relu par controler_maitre, arrêt à la première anomalie ; puis les comptes et les
    listes de la relecture."""
    niveaux = fiche["niveaux"]
    rectangle = shapely.box(*(fiche["emprise"][c] for c in ("x_min", "y_min", "x_max", "y_max")))
    zone = zone_du_bati(fiche)
    batis = [o for table in gabarit.BATI for o in maitre[table]]
    formes = np.array([o["geometry"] for o in batis], dtype=object)

    # Le maître face à ce que la source et la règle donnent aujourd'hui.
    voulus, absents, relire, sous_sol = dessiner(fiche, chemin)
    attendus = {o["id_monde"]: o for table in gabarit.BATI for o in voulus[table]}
    ok({o["id_monde"]: tete(o) for o in batis} == {i: tete(o) for i, o in attendus.items()},
       f"{len(maitre['BUISGL_A'])} bâtiments et {len(maitre['SILTNK_A'])} réservoirs : ceux de la BD TOPO dont le "
       f"centre est dans le rectangle de la zone ou l'emprise de l'urbanisme, chacun sous son identifiant ; "
       f"{len(absents)} n'entrent pas, listés plus bas")
    ok(all(o[c] == attendus[o["id_monde"]][c] for o in batis if o["ecart"] == attendus[o["id_monde"]]["ecart"]
           for c in ("geometry", "HEIGHT", "x3d_hauteur", "x3d_gabarit", "SORIND", "ecart_motif")),
       "emprise, égout, faîtage et style de chacun : ceux que la source, la règle et la fiche donnent, hors écarts "
       "marqués à la main")
    a, b = shapely.STRtree(formes).query(formes, predicate="intersects")
    communs = shapely.area(shapely.intersection(formes[a[a < b]], formes[b[a < b]]))
    ok(shapely.is_valid(formes).all() and all(zone.contains(g.centroid) for g in formes)
       and len({tete(o) for o in batis}) == len(batis) and communs.max(initial=0.0) <= ECLAT,
       "aucune emprise invalide ni double : surfaces valides, centres dans le rectangle ou l'emprise de "
       "l'urbanisme, sources toutes distinctes ; "
       f"{(communs > 0.01).sum()} paires de voisins se recouvrent de plus de 0,01 m², de "
       f"{communs.max(initial=0.0):.2f} m² au plus")
    egouts, faitages = np.round([[o["x3d_hauteur"], o["HEIGHT"] + niveaux["pm95"]] for o in batis], 2).T   # m NM
    # shortcut: suppose un amer coté au maître (première partie de l'étape) ; sans lui, borner les hauteurs autrement.
    amers = [o for table in ("LNDMRK_P", "BUISGL_P", "SILTNK_P") for o in maitre[table] if not nul(o["HEIGHT"])]
    # Sans amer au-dessus du bâti (Seine aval : coteau à 51 m NM, silos de 54 m, vigie à 37,6 m), la borne mesurée de la
    # fiche ([terre.bati].plafond : HEIGHT au-dessus de la PM du coefficient 95, OBJNAM sa source).
    plafond = fiche["terre"]["bati"].get("plafond") or max(amers, key=lambda o: o["HEIGHT"])
    ok(np.isfinite(egouts).all() and (faitages >= egouts).all()
       and faitages.max() - niveaux["pm95"] <= plafond["HEIGHT"],
       f"hauteurs : égout et faîtage pour chacun, faîtage jamais sous l'égout, aucun bâtiment plus haut que le plus "
       f"haut amer du maître ({plafond['OBJNAM']}, {plafond['HEIGHT']:g} m)")
    mots = [o["x3d_gabarit"].split("/") for o in batis]
    ok(all(len(m) == 2 and m[0] in VOCABULAIRE[0] and m[1] in VOCABULAIRE[1] for m in mots),
       f"styles « <murs>/<toit> » dans le vocabulaire : {len({m[0] for m in mots})} murs sur "
       f"{len(VOCABULAIRE[0])}, {len({m[1] for m in mots})} toits sur {len(VOCABULAIRE[1])}")

    # Comptes et listes pour la relecture : rien n'arrête l'outil.
    def quantiles(valeurs) -> str:
        return ", ".join(f"{v:.1f}" for v in np.percentile(valeurs, (0, 5, 25, 50, 75, 95, 99, 100)))

    with rasterio.open(chemin.with_name("mnt_maitre.tif")) as fichier:   # terrain du monde sous chaque bâtiment
        z = fichier.read(1)
        points = [g.representative_point() for g in formes]
        dedans = [rectangle.contains(p) for p in points]
        terrain = np.array([z[fichier.index(p.x, p.y)] if d else np.nan for p, d in zip(points, dedans)])
    print("  hauteurs, quantiles 0, 5, 25, 50, 75, 95, 99 et 100 % : faîtage (HEIGHT, m au-dessus de la PM du "
          f"coefficient 95) {quantiles(faitages - niveaux['pm95'])} ; égout au-dessus du terrain du MNT maître "
          f"{quantiles((egouts - terrain)[np.isfinite(terrain)])} ; faîtage au-dessus de l'égout "
          f"{quantiles(faitages - egouts)} ; {sum('hauteur ESTIME' in o['SORIND'] for o in batis)} hauteurs prises au "
          f"MNS (ESTIME), {(faitages == egouts).sum()} toits plats")
    print("  les dix plus hauts :")
    for k in np.argsort(-faitages)[:10]:
        o, centre = batis[k], formes[k].centroid
        pres = min(amers, key=lambda a: a["geometry"].distance(formes[k]))
        ecart = pres["geometry"].distance(formes[k])
        print(f"    {o['id_monde']} {tete(o)} ({centre.x:.0f} / {centre.y:.0f}) HEIGHT {o['HEIGHT']:g}, égout "
              f"{o['x3d_hauteur']:g} m NM, {formes[k].area:.0f} m², {o['x3d_gabarit']}"
              + (f" ; à {ecart:.0f} m de l'amer {pres['OBJNAM'] or pres['id_monde']} (HEIGHT {pres['HEIGHT']:g})"
                 if ecart < PROCHE else ""))
    origines = {partie: collections.Counter() for partie in ("murs", "toit")}   # {partie: {(mot, origine): nombre}}
    for o, m in zip(batis, mots):
        estime = dict(e.split(" ") for e in o["SORIND"].partition("style ESTIME : ")[2].split(", ") if e)
        if " ; murs : " in o["SORIND"]:   # parement nommé par une source
            estime["murs"] = "parement"
        for partie, mot in zip(origines, m):
            origines[partie][mot, estime.get(partie, "BD TOPO")] += 1
    for partie, compte in origines.items():
        totaux = collections.Counter()
        for (mot, origine), n in compte.items():
            totaux[origine] += n
        print(f"  {partie} : " + ", ".join(f"{totaux[o]} {o}" for o in ("BD TOPO", "parement", "voisins", "défaut")) + " ; "
              + " ; ".join(f"{mot} {sum(n for (m, _), n in compte.items() if m == mot)} ("
                           + ", ".join(f"{n} {o}" for (m, o), n in sorted(compte.items()) if m == mot) + ")"
                           for mot in sorted({m for m, _ in compte})))
    print("  styles : " + ", ".join(f"{s} {n}" for s, n in collections.Counter(
        o["x3d_gabarit"] for o in batis).most_common()))
    dans_patch = [k for k, g in enumerate(formes) if emprise.covers(g)]
    solide = shapely.union_all([o["geometry"] for table in ("LNDARE_A", "SLCONS_A") for o in maitre[table]])

    def liste(titre: str, lignes: list[str], montrees: int | None = None) -> None:
        print(f"  {titre} : {len(lignes)}" + "".join(f"\n    {ligne}" for ligne in lignes[:montrees])
              + (f"\n    … et {len(lignes) - montrees} autres" if montrees and len(lignes) > montrees else ""))

    def nom(k: int) -> str:
        return (f"{batis[k]['id_monde']} {tete(batis[k])} ({formes[k].centroid.x:.0f} / {formes[k].centroid.y:.0f}, "
                f"{formes[k].area:.0f} m²)")

    print(f"  dans le patch : {len(dans_patch)} ; à cheval sur son contour, hors de la cellule : "
          f"{sum(emprise.intersects(g) for g in formes) - len(dans_patch)} ; débordent du rectangle de la zone : "
          f"{sum(not rectangle.covers(g) for g in formes)}, dont centre hors du rectangle (emprise de l'urbanisme) : "
          f"{sum(not rectangle.contains(g.centroid) for g in formes)}")
    liste("bâtiments du patch qui débordent des terres et ouvrages du maître",
          [f"{nom(k)} : {formes[k].difference(solide).area:.0f} m² dehors" for k in dans_patch
           if not solide.covers(formes[k])])
    bas = [k for k in np.argsort(egouts - terrain) if egouts[k] - terrain[k] < ENTERRE]
    liste(f"égout à moins de {ENTERRE:g} m au-dessus du terrain du MNT maître, du plus enterré au moins enterré", [
        f"{nom(k)} : égout {egouts[k]:.2f}, terrain {terrain[k]:.2f} m NM" for k in bas], 10)
    liste("faîtage sous la PM du coefficient 95", [f"{nom(k)} : HEIGHT {batis[k]['HEIGHT']:g}"
                                                   for k in np.flatnonzero(faitages < niveaux["pm95"])])
    marques = [k for k in range(len(batis)) if batis[k]["ecart"]]
    releves = [k for k in marques if batis[k]["ecart_motif"].startswith((RELEVE, RELEVE_HAUT, ROBE))]
    liste("écarts marqués par la fiche", [f"{nom(k)} : HEIGHT {batis[k]['HEIGHT']:g}, égout {egouts[k]:g} m NM ; "
                                          f"{batis[k]['ecart_motif']}" for k in marques if k not in releves])
    ecarts = {k: abs(float(batis[k]["ecart_motif"].split("faîtage ")[2].split(" ")[0]) - faitages[k])
              for k in releves}   # m : faîtage de la BD TOPO face à celui du maître
    for tete_, sens in ((RELEVE, "baissé"), (RELEVE_HAUT, "monté"), (ROBE, "relevé")):
        ks = [k for k in releves if batis[k]["ecart_motif"].startswith(tete_ + " :")]
        print(f"  faîtages {sens}s au LiDAR HD, par écart : " + ", ".join(
            f"{a:g} à {b:g} m : {sum(a < ecarts[k] <= b for k in ks)}" for a, b in ((3, 5), (5, 10), (10, 20),
                                                                                  (20, 100))))
        liste(f"faîtages {sens}s au LiDAR HD (registre : ecart_motif), du plus grand écart au plus petit",
              [f"{nom(k)} : {batis[k]['ecart_motif']}" for k in sorted(ks, key=lambda k: -ecarts[k])], 10)
    liste("faîtage de la BD TOPO au-dessus du MNS du LiDAR HD, que le MNS ne voit pas au-dessus du sol, à relire",
          relire)
    # Hauteurs de la BD TOPO confrontées au MNS du même dossier, et au MNS LiDAR HD à 1 m du relief de la zone, où il
    # existe : les faîtages faux sont repris au LiDAR HD (ci-dessus), les écarts des égouts sont à relire ; une
    # correction passe par la fiche (`hauteurs`).
    mns = squelette.mosaique(SOURCES / fiche["sources"]["bati"], "mns", zone.bounds, PAS)[0] - niveaux["nm_ign69"]
    boites = np.array([fiche["relief"]["boite"], *fiche["relief"].get("extensions", {}).values()])
    cadre = (*boites[:, :2].min(0), *boites[:, 2:].max(0))   # la boîte du relief et ses extensions
    lidar = squelette.mosaique(SOURCES / fiche["sources"]["relief"], "mns", cadre, PAS)[0] - niveaux["nm_ign69"]
    ecarts = np.array([np.nan if "hauteur ESTIME" in o["SORIND"] else e - mediane(mns, zone.bounds, g)
                       for o, e, g in zip(batis, egouts, formes)])

    def second(g) -> str:
        z = mediane(lidar, cadre, g)
        return "hors du LiDAR HD" if np.isnan(z) else f"LiDAR HD {z:.2f} m NM"

    liste(f"égout de la BD TOPO à plus de {DOUTE:g} m de la médiane du MNS sur l'emprise, à relire, du plus grand "
          "écart au plus petit", [f"{nom(k)} : égout {egouts[k]:.2f}, MNS {egouts[k] - ecarts[k]:.2f} m NM, "
                                  f"{second(formes[k])}" for k in np.argsort(-np.abs(ecarts))
                                  if abs(ecarts[k]) > DOUTE])
    liste("bâtiments et réservoirs de la source qui n'entrent pas", absents)
    liste("faîtage sous le terrain du MNT maître le long des murs : entrés, posés par la 3D sur son sol", sous_sol)


def apercus(dossier: Path, fiche: dict, emprise, maitre: dict[str, list[dict]]) -> None:
    """build/apercus/<zone>/bati_<vue>.png pour chaque vue de [terre.bati.vues] : le bâti du maître sur la BD ORTHO,
    teinté par style de murs, contour du patch en blanc."""
    batis = [o for table in gabarit.BATI for o in maitre[table]]
    compte = collections.Counter(o["x3d_gabarit"].split("/")[0] for o in batis)
    for nom, (x0, y0, x1, y1, pas) in fiche["terre"]["bati"]["vues"].items():
        fond, _ = squelette.mosaique(SOURCES / fiche["sources"]["ortho"], "ortho", (x0, y0, x1, y1), pas)
        figure = plt.figure(figsize=((x1 - x0) / pas / 150, (y1 - y0) / pas / 150), dpi=150)
        axe = figure.add_axes([0, 0, 1, 1])
        axe.imshow(fond.transpose(1, 2, 0), extent=(x0, x1, y0, y1))
        _surfaces(axe, [o["geometry"] for o in batis], [COULEURS[o["x3d_gabarit"].split("/")[0]] for o in batis],
                  edgecolors="black", linewidths=0.2)
        axe.plot(*np.array(emprise.exterior.coords).T, color="white", lw=0.8)
        axe.legend(handles=[Patch(fc=c, ec="black", label=f"{mot} ({compte[mot]})") for mot, c in COULEURS.items()],
                   title="murs", loc="lower left", fontsize=7, title_fontsize=7)
        axe.set(xlim=(x0, x1), ylim=(y0, y1))
        axe.axis("off")
        axe.text(0.5, 0.005, "Ne pas utiliser pour la navigation", transform=axe.transAxes, ha="center", fontsize=7,
                 color="white")
        figure.savefig(dossier / f"bati_{nom}.png")
        plt.close(figure)
    print(f"  aperçus : {dossier}/bati_*.png")

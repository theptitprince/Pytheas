# ETDEL © 2026 — maître d'essai fictif : produit maitres/essai/maitre.gpkg et mnt_maitre.tif, puis les contrôle
"""Maître de la zone d'essai fictive (docs/30_monde.md, § 7.6 ; À faire 0.27.0, point 10), au schéma du gabarit :

    python -m outils.monde_s57.maitre_essai

Il sert à écrire et roder le générateur 3D, les tuiles et l'import Godot avant le maître du Havre. Aucune donnée
réelle. Deux exécutions donnent les mêmes fichiers, à l'octet près ; on ne retouche pas les sorties (hors git), on
modifie ce script et on le relance.

Dessin : le Port de la Rade de la zone d'essai de Pytheas (pytheas/outils/zone_essai.py, lu le 10/11/2026 ; toutes ses
valeurs y sont ESTIME, choix de conception). Ses positions (n, e), en mètres depuis le centre 46°00' N 6°00' W, sont
posées telles quelles sur la grille du Lambert Manche : x = X0 + e, y = Y0 + n, (X0, Y0) étant le centre projeté. Le
Nord grille du Lambert Manche y est à 3,5° à l'Ouest du Nord vrai (pyproj) : le port est tourné d'autant par rapport
à la zone de Pytheas, sans conséquence pour une zone fictive. L'emprise de la fiche (config/zones/essai.toml) ne garde
que le port et ses abords ; le reste de la zone de Pytheas (passe, îles, rade) n'est pas repris.

Repris de Pytheas : Côte Est et son rivage, terre-plein, jetées Nord et Sud, bassin et bassin d'évitage dragués à
10 m, Poste 1, Quai du Fond, Poste 2 sur ducs-d'Albe, musoirs et feux d'alignement, bâtiments du port et du bourg,
clocher ; fond naturel en talus côtier de 3 %, talus de dragage de 1/4.
Changé pour la topologie du § 7.6.3 (limites communes à sommets partagés, terres sans recouvrement) : chaque objet
touché porte `ecart` et son motif.
Ajouté, ESTIME (choix de conception, pour roder la chaîne ; SORIND le dit) : quatre bouées latérales, une roche qui
découvre et sa cardinale Ouest, une épave immergée.
Non repris : grues, défenses une à une (le quai porte leur type), reliefs de l'arrière-pays.
Les valeurs de x3d_defense, x3d_gabarit et x3d_modele sont les genres et supports de Pytheas, en attendant les
identifiants du catalogue de la banque (§ 7.9.4).

Verticale (§ 7.3.4) : Pytheas compte tout depuis son ZH, sans marée. Ici cote NM = hauteur ZH + zh, et hauteur S-57
(HEIGHT, au-dessus de la PM du coefficient 95) = hauteur ZH + zh − pm95, avec les niveaux de la fiche.
Codes S-57 : catalogue OHI S-57 éd. 3.1, relus dans la table livrée avec GDAL (s57expectedinput.csv).
"""

import hashlib
import itertools
import math
import tomllib

import numpy as np
import pyogrio
import pyogrio.raw
import pyproj
import rasterio
import rasterio.transform
import shapely

from outils.chemins import CONFIG, MAITRES
from outils.monde_s57 import gabarit

FICHE = tomllib.loads((CONFIG / "zones" / "essai.toml").read_text(encoding="utf-8"))
CODE = FICHE["zone"]["code"]
ZH, PM95 = FICHE["niveaux"]["zh"], FICHE["niveaux"]["pm95"]
EMPRISE = shapely.box(*(FICHE["emprise"][cle] for cle in ("x_min", "y_min", "x_max", "y_max")))
DOSSIER = MAITRES / "essai"
PROJECTION = pyproj.Transformer.from_crs("EPSG:4326", gabarit.scr(), always_xy=True)
X0, Y0 = PROJECTION.transform(-6.0, 46.0)   # CENTRE_LON, CENTRE_LAT de zone_essai.py

PYTHEAS = "pytheas/outils/zone_essai.py"               # SORIND des objets repris
AJOUT = "ESTIME, outils/monde_s57/maitre_essai.py"     # SORIND des objets ajoutés
SORDAT = "20261110"                                    # lecture de zone_essai.py et décision d'ETDEL du 10/11/2026
DATE_FICHIER = "2026-11-10T00:00:00.000Z"              # date écrite dans le GeoPackage, fixe : mêmes octets

# Valeurs de zone_essai.py (toutes ESTIME là-bas), hauteurs et sondes comptées depuis son ZH.
ALTITUDE_COTE = 10.0    # m : ALTITUDE_TERRE, altitude de la Côte Est
FOND = 32.0             # m : « Fond de la Rade »
PENTE_COTIERE = 0.03    # m/m : PENTE_COTIERE, talus du fond naturel vers la terre
PENTE_TALUS = 0.25      # m/m : pente_talus des chenaux dragués
DRAGAGE = 10.0          # m : « Bassin du Port » et « Bassin d'évitage »
TETE_DUC = 6.0          # m : DUC_D_ALBE_HAUTEUR
DEFENSE = "defense"     # seule défense de la banque à ce jour (§ 7.9.6) ; identifiant à caler sur son catalogue
TOLERANCE_SUPPORT = 20.0   # m : accrochage d'une marque fixe à son support (§ 7.6.3)
TOLERANCE_LIMITE = 0.02    # m : un sommet né de la coupe par une limite de zone oblique tombe sur la grille du
                           # centimètre du maître (squelette.py), à côté de la limite


def cote(hauteur_zh: float) -> float:
    """Cote en m au-dessus du NM d'une hauteur comptée depuis le ZH."""
    return hauteur_zh + ZH


def hauteur(hauteur_zh: float) -> float:
    """HEIGHT S-57, en m au-dessus de la PM du coefficient 95, d'une hauteur comptée depuis le ZH."""
    return hauteur_zh + ZH - PM95


def xy(*points: tuple[float, float]) -> list[tuple[float, float]]:
    """Points (n, e) de zone_essai.py en (x, y) Lambert Manche."""
    return [(X0 + e, Y0 + n) for n, e in points]


def point(n: float, e: float) -> shapely.Point:
    return shapely.Point(xy((n, e)))


def rivage(n: float) -> float:
    """Abscisse e du rivage de la Côte Est : rivage_cote_est() de zone_essai.py."""
    anse = 900.0 * math.exp(-((n + 800.0) / 2200.0) ** 2)
    pointe = 1900.0 * math.exp(-((n - 6800.0) / 1700.0) ** 2)
    return 9400.0 + anse - pointe + 160.0 * math.sin(n / 700.0 + 0.4) + 90.0 * math.sin(n / 260.0 + 1.3)


def dessiner() -> dict[str, list[dict]]:
    """Objets du maître par table, pour gabarit.creer ; positions (n, e) de zone_essai.py."""
    objets: dict[str, list[dict]] = {"ids": []}

    def objet(couche: str, geometrie, source: str = PYTHEAS, **attributs) -> str:
        """Ajoute un objet et rend son id_monde ; numéros par classe, FIDN dans l'ordre de création."""
        numero = 1 + sum(len(lignes) for table, lignes in objets.items() if table[:6] == couche[:6])
        id_monde = f"{CODE}-{couche[:6]}-{numero:04d}"
        objets.setdefault(couche, []).append({"geometry": geometrie, "id_monde": id_monde, "SORIND": source,
                                              "SORDAT": SORDAT, "ecart": False, **attributs})
        objets["ids"].append({"id_monde": id_monde, "fidn": len(objets["ids"]) + 1})
        return id_monde

    # --- Terres : Côte Est rognée à l'emprise, terre-plein en U, jetées ; sommets communs écrits une seule fois.
    n_nord, n_sud, e_est = EMPRISE.bounds[3] - Y0, EMPRISE.bounds[1] - Y0, EMPRISE.bounds[2] - X0
    pas_rivage = [12000.0 - 250.0 * k for k in range(97)]   # échantillonnage de cote_est() de zone_essai.py
    cote_nord = [(n_nord, rivage(n_nord)), *((n, rivage(n)) for n in pas_rivage if 50.0 < n < n_nord),
                 (50.0, rivage(50.0))]
    cote_sud = [(-650.0, 10130.0), *((n, rivage(n)) for n in pas_rivage if n_sud < n < -650.0),
                (n_sud, rivage(n_sud))]
    motif_cote = "trait de côte accroché à l'angle du terre-plein (e = 10 130), 1,2 m à l'Ouest du rivage source"
    motif_jetee = "racine recalée sur la face Ouest du terre-plein (e = 10 130 au lieu de 10 150)"
    jetee_nord = shapely.Polygon(xy((-100.0, 9990.0), (-100.0, 10260.0), (-150.0, 10260.0), (-150.0, 9990.0)))
    jetee_sud = shapely.Polygon(xy((-600.0, 10130.0), (-650.0, 10130.0), (-440.0, 9985.0), (-400.0, 10015.0)))
    cotes = FICHE["terre_pleins"]
    objet("LNDARE_A", shapely.Polygon(xy(*cote_nord, (50.0, 10780.0), (-650.0, 10780.0), *cote_sud, (n_sud, e_est),
                                         (n_nord, e_est))), OBJNAM="Côte Est", ecart=True, ecart_motif=motif_cote)
    objet("LNDARE_A", shapely.Polygon(xy(
        (50.0, 10260.0), (50.0, rivage(50.0)), (50.0, 10780.0), (-650.0, 10780.0), (-650.0, 10130.0),
        (-600.0, 10130.0), (-600.0, 10650.0), (-150.0, 10650.0), (-150.0, 10260.0), (-100.0, 10260.0))),
        OBJNAM="Terre-plein du Port", x3d_hauteur=cotes["Terre-plein du Port"])
    objet("LNDARE_A", jetee_nord, OBJNAM="Jetée Nord", x3d_hauteur=cotes["Jetée Nord"])
    objet("LNDARE_A", jetee_sud, OBJNAM="Jetée Sud", x3d_hauteur=cotes["Jetée Sud"], ecart=True,
          ecart_motif=motif_jetee)

    # --- Contour terre : côte naturelle (COALNE) ou ouvrage (SLCONS), jamais les deux (§ 7.6.3).
    objet("COALNE_L", shapely.LineString(xy(*cote_nord)))
    objet("COALNE_L", shapely.LineString(xy(*cote_sud)), ecart=True, ecart_motif=motif_cote)
    # CATSLC : 1 digue, 6 quai. Les faces sans nom du terre-plein n'ont pas de catégorie dans la source.
    digue_nord = objet("SLCONS_A", jetee_nord, OBJNAM="Jetée Nord", CATSLC=1, x3d_hauteur=cotes["Jetée Nord"])
    digue_sud = objet("SLCONS_A", jetee_sud, OBJNAM="Jetée Sud", CATSLC=1, x3d_hauteur=cotes["Jetée Sud"],
                      ecart=True, ecart_motif=motif_jetee)
    quai = {"x3d_hauteur": cotes["Terre-plein du Port"]}   # COTE_QUAI : arête des quais à la cote du terre-plein
    objet("SLCONS_L", shapely.LineString(xy((-150.0, 10260.0), (-150.0, 10650.0))), OBJNAM="Poste 1", CATSLC=6,
          x3d_defense=DEFENSE, ecart=True, ecart_motif="prolongé de 10 m jusqu'à l'angle du terre-plein (e = 10 260)",
          **quai)
    objet("SLCONS_L", shapely.LineString(xy((-150.0, 10650.0), (-600.0, 10650.0))), OBJNAM="Quai du Fond", CATSLC=6,
          x3d_defense=DEFENSE, **quai)
    objet("SLCONS_L", shapely.LineString(xy((-600.0, 10650.0), (-600.0, 10130.0))), **quai)
    objet("SLCONS_L", shapely.LineString(xy((-100.0, 10260.0), (50.0, 10260.0), (50.0, rivage(50.0)))), **quai)

    # --- Fonds dragués : polygones calés sur les quais et les jetées, séparés par la ligne des musoirs.
    objet("DRGARE_A", shapely.Polygon(xy(
        (-125.0, 9400.0), (-125.0, 9900.0), (-150.0, 9900.0), (-150.0, 9990.0), (-400.0, 10015.0), (-440.0, 9985.0),
        (-440.0, 9900.0), (-625.0, 9900.0), (-625.0, 9400.0))), OBJNAM="Bassin d'évitage", DRVAL1=DRAGAGE, ecart=True,
        ecart_motif="carré source de 500 m prolongé jusqu'aux musoirs ; rien de dragué au Sud-Ouest de la Jetée Sud")
    objet("DRGARE_A", shapely.Polygon(xy(
        (-150.0, 9990.0), (-150.0, 10260.0), (-150.0, 10650.0), (-600.0, 10650.0), (-600.0, 10130.0),
        (-400.0, 10015.0))), OBJNAM="Bassin du Port", DRVAL1=DRAGAGE)

    # --- Postes : Poste 1 à quai, Poste 2 sur ducs-d'Albe (CATMOR 1), deux d'accostage avec défense, deux d'amarrage.
    objet("BERTHS_P", point(-150.0, 10455.0), OBJNAM="Poste 1")    # milieu du quai
    objet("BERTHS_P", point(-570.0, 10400.0), OBJNAM="Poste 2")    # milieu des ducs-d'Albe d'accostage
    for nom, n, e, defense in (("Poste 2, duc-d'Albe d'accostage Ouest", -570.0, 10380.0, DEFENSE),
                               ("Poste 2, duc-d'Albe d'accostage Est", -570.0, 10420.0, DEFENSE),
                               ("Poste 2, duc-d'Albe d'amarrage Ouest", -580.0, 10320.0, None),
                               ("Poste 2, duc-d'Albe d'amarrage Est", -580.0, 10480.0, None)):
        objet("MORFAC_P", point(n, e), OBJNAM=nom, CATMOR=1, x3d_hauteur=cote(TETE_DUC), x3d_defense=defense)

    # --- Musoirs : tourelle (BCNSHP 3) posée sur sa jetée, feu Fl(2) 6s porté par la tourelle ; rouge à bâbord en
    # entrant (CATLAM 1, COLOUR 3), vert à tribord (2, 4) ; foyer à 12 m, portée 6 M.
    for nom, n, e, digue, lateral, couleur in (("Musoir Nord", -125.0, 10000.0, digue_nord, 1, "3"),
                                               ("Musoir Sud", -420.0, 10000.0, digue_sud, 2, "4")):
        tourelle = objet("BCNLAT_P", point(n, e), OBJNAM=nom, BCNSHP=3, CATLAM=lateral, COLOUR=couleur,
                         id_support=digue)   # sans x3d_modele : le balisage se choisit par ses attributs S-57 (§ 7.9.1)
        objet("LIGHTS_P", point(n, e), LITCHR=2, SIGGRP="(2)", SIGPER=6.0, COLOUR=couleur, HEIGHT=hauteur(12.0),
              VALNMR=6.0, id_support=tourelle)

    # --- Alignement d'entrée au 090 grille : feux blancs visibles à ±6° de l'axe (SECTEUR_ALIGNEMENT), sur un mât
    # (CATLMK 7) et une tourelle (CATLMK 17), supports de feu (FUNCTN 33). SECTR1 et SECTR2 sont des relèvements
    # vrais pris du large (§ 7.8.5) : azimut géodésique du feu avant vers le feu arrière, ∓ 6°.
    avant, arriere = (-300.0, 10690.0), (-300.0, 11300.0)
    (lon_1, lon_2), (lat_1, lat_2) = PROJECTION.transform(*zip(*xy(avant, arriere)), direction="INVERSE")
    axe = pyproj.Geod(ellps="WGS84").inv(lon_1, lat_1, lon_2, lat_2)[0] % 360.0
    for nom, (n, e), amer, modele, rythme, foyer, portee, rang in (
            ("Alignement du Port, feu avant", avant, "7", "mat", 7, 14.0, 10.0, "4,12"),      # Iso 4s
            ("Alignement du Port, feu arrière", arriere, "17", "tourelle", 8, 32.0, 12.0, "4,13")):   # Oc 4s
        support = objet("LNDMRK_P", point(n, e), OBJNAM=nom, CATLMK=amer, FUNCTN="33", x3d_modele=modele)
        objet("LIGHTS_P", point(n, e), CATLIT=rang, LITCHR=rythme, SIGGRP="(1)", SIGPER=4.0, COLOUR="1",
              HEIGHT=hauteur(foyer), VALNMR=portee, SECTR1=round(axe - 6.0, 1), SECTR2=round(axe + 6.0, 1),
              id_support=support)

    # --- Amer : clocher (CATLMK 20, FUNCTN 20 église), remarquable (CONVIS 1), 45 m sur un sol à 10 m.
    objet("LNDMRK_P", point(-1500.0, 10900.0), OBJNAM="Clocher du Bourg", CATLMK="20", FUNCTN="20", CONVIS=1,
          HEIGHT=hauteur(10.0 + 45.0), x3d_modele="clocher")

    # --- Bâtiments : (nom, genre, base, hauteur, (n_min, n_max, e_min, e_max)) de zone_essai.py, puis FUNCTN
    # (2 capitainerie, 15 hangar) ; HEIGHT = sommet, x3d_gabarit = genre de Pytheas, à caler sur la banque.
    for nom, genre, base, haut, (n_min, n_max, e_min, e_max), fonction in (
            ("Gare maritime", "terminal", 5.0, 14.0, (-90.0, -30.0, 10300.0, 10400.0), None),
            ("Capitainerie", "bureau", 5.0, 16.0, (10.0, 40.0, 10280.0, 10310.0), "2"),
            ("Hangar Nord", "hangar", 5.0, 12.0, (-100.0, -20.0, 10450.0, 10600.0), "15"),
            ("Hangar Est", "hangar", 5.0, 12.0, (-560.0, -420.0, 10700.0, 10760.0), "15"),
            ("Halle du Bourg", "bourg", 10.0, 8.0, (-1460.0, -1420.0, 10840.0, 10900.0), None),
            ("Maisons du Bourg", "bourg", 10.0, 7.0, (-1580.0, -1540.0, 10860.0, 10950.0), None)):
        objet("BUISGL_A", shapely.Polygon(xy((n_min, e_min), (n_min, e_max), (n_max, e_max), (n_max, e_min))),
              OBJNAM=nom, HEIGHT=hauteur(base + haut), FUNCTN=fonction, x3d_gabarit=genre)

    # --- Ajouts, ESTIME (choix de conception). Feux des bouées : FEUX_BALISES de zone_essai.py.
    # Deux portes de 500 m, bords Nord et Sud du Bassin d'évitage (n = −125 et −625), à son entrée (e = 9 400) et
    # 500 m en amont ; numéros depuis le large, impairs à tribord, comme la passe de Pytheas. AISM région A :
    # tribord conique verte (BOYSHP 1, CATLAM 2, COLOUR 4), bâbord cylindrique rouge (2, 1, 3) ; Fl 4s, 3 M.
    for nom, n, e, forme, lateral, couleur in (("Port 1", -625.0, 8900.0, 1, 2, "4"),
                                               ("Port 2", -125.0, 8900.0, 2, 1, "3"),
                                               ("Port 3", -625.0, 9400.0, 1, 2, "4"),
                                               ("Port 4", -125.0, 9400.0, 2, 1, "3")):
        bouee = objet("BOYLAT_P", point(n, e), AJOUT, OBJNAM=nom, BOYSHP=forme, CATLAM=lateral, COLOUR=couleur)
        objet("LIGHTS_P", point(n, e), AJOUT, LITCHR=2, SIGGRP="(1)", SIGPER=4.0, COLOUR=couleur, VALNMR=3.0,
              id_support=bouee)
    # Roche qui découvre de 1,5 m (WATLEV 4, VALSOU négative), à 125 m du rivage au Nord du port, sur un fond
    # naturel à 0,3 m sous le ZH ; cardinale Ouest (CATCAM 4, charpente BOYSHP 4, jaune-noir-jaune en bandes
    # horizontales, voyant TOPSHP 10 noir, Q(9) 15s, 5 M) 200 m à l'Ouest de la roche.
    objet("UWTROC_P", point(400.0, 10080.0), AJOUT, OBJNAM="Roche du Nord", WATLEV=4, VALSOU=-1.5)
    cardinale = objet("BOYCAR_P", point(400.0, 9880.0), AJOUT, OBJNAM="Roche du Nord", BOYSHP=4, CATCAM=4,
                      COLOUR="6,2,6", COLPAT="1")
    objet("TOPMAR_P", point(400.0, 9880.0), AJOUT, TOPSHP=10, COLOUR="2", id_support=cardinale)
    objet("LIGHTS_P", point(400.0, 9880.0), AJOUT, LITCHR=4, SIGGRP="(9)", SIGPER=15.0, COLOUR="1", VALNMR=5.0,
          id_support=cardinale)
    # Épave dangereuse toujours immergée (CATWRK 2, WATLEV 3), 12 m d'eau au-dessus sous le ZH, sur un fond
    # naturel d'environ 21 m, à 800 m du rivage au Sud-Ouest du port.
    objet("WRECKS_P", point(-1100.0, 9300.0), AJOUT, CATWRK=2, WATLEV=3, VALSOU=12.0)
    return objets


def grille() -> tuple[np.ndarray, np.ndarray]:
    """Centres (X, Y) des mailles du MNT, ligne 0 au Nord."""
    e, pas = FICHE["emprise"], FICHE["mnt"]["pas_m"]
    return np.meshgrid(np.arange(e["x_min"] + pas / 2, e["x_max"], pas),
                       np.arange(e["y_max"] - pas / 2, e["y_min"], -pas))


def mnt(objets: dict[str, list[dict]]) -> np.ndarray:
    """MNT continu terre-mer en m au-dessus du NM (§ 7.6.4), tiré des terres et des fonds dragués du dessin."""
    X, Y = grille()
    mailles = shapely.points(X, Y)
    terre = shapely.union_all([o["geometry"] for o in objets["LNDARE_A"]])
    vers_terre = shapely.distance(mailles, terre)                      # nulle à terre
    vers_mer = shapely.distance(mailles, EMPRISE.difference(terre))    # nulle en mer
    # Naturel : le trait de côte à la PM du coefficient 95, même pente de part et d'autre, du fond de la rade à
    # l'altitude de la côte (ESTIME à terre : zone_essai.py n'a que des terres plates).
    z = np.clip(PM95 + PENTE_COTIERE * (vers_mer - vers_terre), cote(-FOND), cote(ALTITUDE_COTE))
    for o in objets["LNDARE_A"]:    # terre-pleins et jetées plats, à leur cote
        if o.get("x3d_hauteur") is not None:
            z[shapely.contains_xy(o["geometry"], X, Y)] = o["x3d_hauteur"]
    for o in objets["DRGARE_A"]:    # dragué à sa cote jusqu'au pied des quais, talus au-delà de ses bords en eau
        bords_en_eau = o["geometry"].boundary.difference(terre.boundary)
        hors = np.where(shapely.contains_xy(o["geometry"], X, Y), 0.0, shapely.distance(mailles, bords_en_eau))
        z = np.where(vers_terre > 0.0, np.minimum(z, ZH - o["DRVAL1"] + PENTE_TALUS * hors), z)
    return z.astype("float32")


def ok(condition, libelle: str) -> None:
    """Arrête à la première anomalie."""
    if not condition:
        raise AssertionError(libelle)
    print("  ok :", libelle)


def admis_hors_patch(fiche: dict) -> dict[str, str]:
    """Identifiants de source que la fiche d'une zone admet hors du contour de son patch, et leur motif : aides de
    l'étape 6 ([navigation.hors_patch]) et amers de l'étape 7 ([terre.hors_patch])."""
    return {i: motif for etape in ("navigation", "terre")
            for i, motif in fiche.get(etape, {}).get("hors_patch", {}).items()}


NOUVELLES = ("BOYISD_P", "BOYSAW_P", "RTPBCN_P", "LITFLT_P", "LITVES_P")   # gabarit.COUCHES, fin de liste


def controler_maitre(chemin, code: str, emprise, hors_patch=()) -> dict[str, list[dict]]:
    """Relit un maître et rend ses objets par table. Contrôles communs à tout maître, zone réelle comprise
    (squelette.py) : schéma du gabarit, identifiants, géométries, sommets partagés et contour terre (§ 7.6.3).
    `hors_patch` : identifiants de source que la fiche d'une zone admet hors de son contour (admis_hors_patch(fiche)) ;
    seuls les objets dont SORIND en cite un peuvent en sortir."""
    systeme = pyproj.CRS(gabarit.scr())
    # Les tables du relevé d'une carte (gabarit.RELEVE), qu'une zone réelle peut porter, s'y ajoutent.
    couches = dict(pyogrio.list_layers(chemin).tolist())
    # Les couches du balisage flottant de la base (base_balisage.py, 26/11/2026) peuvent manquer à un maître écrit
    # avant elles (zones fines gelées) : il garde ses octets ; elles y valent vides.
    absentes = {t for t in NOUVELLES if t not in couches}
    ok(couches == {t: g for t, (g, _) in (gabarit.SCHEMA | {t: gabarit.RELEVE[t] for t in gabarit.RELEVE
                                                           if t in couches}).items() if t not in absentes},
       "tables et primitives du gabarit" + (f" ({len(absentes)} couches du balisage de la base absentes, vides)"
                                            if absentes else ""))
    maitre, conforme = {t: [] for t in absentes}, True
    for table, (geometrie, champs) in gabarit.SCHEMA.items():
        if table in absentes:
            continue
        meta, _, wkb, valeurs = pyogrio.raw.read(chemin, layer=table)
        conforme &= list(meta["fields"]) == list(champs) and (not geometrie or pyproj.CRS(meta["crs"]) == systeme)
        geometries = shapely.from_wkb(wkb) if geometrie else itertools.repeat(None)
        maitre[table] = [dict(zip(champs, ligne), geometry=g) for *ligne, g in zip(*valeurs, geometries)]
    ok(conforme, "champs du gabarit et Lambert Manche dans chaque couche")

    lignes = [(table, o) for table in gabarit.SCHEMA if table != "ids" for o in maitre[table]]
    objets = {o["id_monde"]: o for _, o in lignes}
    ok(len(objets) == len(lignes) and all(o["id_monde"].startswith(f"{code}-{t[:6].upper().replace('_', '')}-") for t, o in lignes),
       f"{len(objets)} id_monde uniques, en {code}-<classe>-<numéro>")
    ids, fidn = [o["id_monde"] for o in maitre["ids"]], {o["fidn"] for o in maitre["ids"]}
    # Un identifiant dont l'objet a été retiré reste dans la table : il n'est jamais réattribué (§ 7.3.7).
    ok(set(objets) <= set(ids) and len(set(ids)) == len(ids) == len(fidn),
       f"table ids : chaque id_monde une fois, FIDN uniques ; {len(ids) - len(objets)} identifiants d'objets retirés, gardés")
    formes = [o["geometry"] for o in objets.values()]
    # Le bâti en surface n'est pas admis un à un : il couvre tout le rectangle de la zone (bati.py, qui le contrôle).
    dehors = [(t, o) for t, o in lignes if not o["geometry"].covered_by(emprise.buffer(TOLERANCE_LIMITE))]
    un_a_un = [o for t, o in dehors if t not in gabarit.BATI]
    ok(shapely.is_valid(formes).all() and all(any(i in str(o.get("SORIND")) for i in hors_patch) for o in un_a_un),
       "géométries valides, dans l'emprise" + (f", sauf {len(un_a_un)} que la fiche admet hors du patch : "
                                               + ", ".join(o["id_monde"] for o in un_a_un) if un_a_un else "")
       + (f", et {len(dehors) - len(un_a_un)} bâtiments et réservoirs hors du patch (règle du bâti)"
          if len(dehors) > len(un_a_un) else ""))

    def formes_de(*tables: str) -> list:
        return [o["geometry"] for table in tables for o in maitre[table]]

    def partage(a, b) -> bool:
        """Tout sommet de a posé sur b est un sommet de b."""
        sommets = shapely.get_coordinates(a)
        poses = sommets[shapely.distance(shapely.points(sommets), b) < 1e-6]
        return {tuple(s) for s in poses} <= {tuple(s) for s in shapely.get_coordinates(b)}

    terres = formes_de("LNDARE_A")
    ok(all(a.relate_pattern(b, "F********") for a, b in itertools.combinations(formes_de("LNDARE_A", "DRGARE_A"), 2)),
       "terres et fonds dragués sans recouvrement")
    limites = [g.boundary for g in formes_de("LNDARE_A", "DRGARE_A", "SLCONS_A")] + formes_de("SLCONS_L", "COALNE_L")
    ok(all(partage(a, b) for a, b in itertools.permutations(limites, 2)),
       "limites communes à sommets partagés : terres, ouvrages, trait de côte, fonds dragués")
    terre = shapely.union_all(terres) if terres else shapely.MultiPolygon()    # vide : bord vide, et non None
    # Contour terre : les segments du bord des terres qui ne longent pas la limite de la zone.
    bord = np.concatenate([shapely.linestrings(np.stack([c[:-1], c[1:]], axis=1))
                           for c in map(shapely.get_coordinates, shapely.get_parts(terre.boundary))]
                          or [np.empty(0, object)])    # maître sans terre (fenêtre du large) : aucun bord
    contour = shapely.union_all(bord[~shapely.dwithin(shapely.line_interpolate_point(bord, 0.5, normalized=True),
                                                      emprise.boundary, TOLERANCE_LIMITE)])
    naturel, quais = shapely.union_all(formes_de("COALNE_L")), shapely.union_all(formes_de("SLCONS_L"))
    ouvrages = quais.union(shapely.union_all([g.boundary for g in formes_de("SLCONS_A")]))
    # Un ouvrage en ligne hors du contour est en eau (brise-lames sur pieux), jamais dans les terres.
    ok(contour.difference(naturel.union(ouvrages)).length < 1e-6 and naturel.intersection(ouvrages).length < 1e-6
       and naturel.difference(terre.boundary).length < 1e-6
       and quais.difference(terre.boundary).intersection(terre).length < 1e-6,
       "contour terre entièrement COALNE ou SLCONS, jamais les deux")
    return maitre


def controler() -> None:
    """Relit les deux fichiers écrits et arrête à la première anomalie (contrôles du § 7.10.1 possibles ici)."""
    maitre, systeme = controler_maitre(DOSSIER / "maitre.gpkg", CODE, EMPRISE), pyproj.CRS(gabarit.scr())
    objets = {o["id_monde"]: o for table in gabarit.SCHEMA if table != "ids" for o in maitre[table]}

    def formes_de(*tables: str) -> list:
        return [o["geometry"] for table in tables for o in maitre[table]]

    terre = shapely.union_all(formes_de("LNDARE_A"))
    ok(all(terre.contains(g) for g in formes_de("BUISGL_A")), "chaque bâtiment à terre")
    portes = [o for o in objets.values() if o.get("id_support")]
    ok(portes and all(o["id_support"] in objets
                      and o["geometry"].distance(objets[o["id_support"]]["geometry"]) < TOLERANCE_SUPPORT
                      for o in portes), f"{len(portes)} objets portés, chacun à moins de 20 m de son support")

    e, pas = FICHE["emprise"], FICHE["mnt"]["pas_m"]
    with rasterio.open(DOSSIER / "mnt_maitre.tif") as fichier:
        z = fichier.read(1)
        ok(pyproj.CRS(fichier.crs.to_wkt()) == systeme and fichier.res == (pas, pas) and z.dtype == "float32"
           and tuple(fichier.bounds) == (e["x_min"], e["y_min"], e["x_max"], e["y_max"]) and np.isfinite(z).all(),
           f"MNT {z.shape[1]} x {z.shape[0]} en Lambert Manche, calé sur l'emprise, pas de {pas} m, float32, sans trou")

        def fond(p: shapely.Point) -> float:
            return z[fichier.index(p.x, p.y)]

        bouees = [o["geometry"] for table in gabarit.SCHEMA if table.startswith("BOY") for o in maitre[table]]
        solide = terre.union(shapely.union_all(formes_de("SLCONS_A")))
        ok(bouees and all(not solide.intersects(b) and fond(b) < ZH for b in bouees),
           f"{len(bouees)} bouées en eau, hors terre et ouvrages, sur un fond sous le ZH")
        ok(all(ZH - o["VALSOU"] > fond(o["geometry"]) for o in maitre["WRECKS_P"] + maitre["UWTROC_P"]),
           "épave et roche au-dessus du fond du MNT")
        X, Y = grille()
        ok(all(z[shapely.contains_xy(o["geometry"], X, Y)].max() <= ZH - o["DRVAL1"] for o in maitre["DRGARE_A"]),
           "fonds dragués : aucune maille au-dessus de leur cote, pied de quai compris")
        rivage_mnt = [fond(p) for g in formes_de("COALNE_L")    # à plus de 10 m des ouvrages aux deux bouts
                      for p in shapely.line_interpolate_point(g, np.arange(10.0, g.length - 10.0, pas))]
        ok(np.abs(np.array(rivage_mnt) - PM95).max() <= PENTE_COTIERE * pas,
           f"trait de côte naturel à la cote de la PM du coefficient 95, à {PENTE_COTIERE * pas:.2f} m près")
    print(f"  MNT : de {z.min():.2f} à {z.max():.2f} m NM")


def main() -> None:
    DOSSIER.mkdir(parents=True, exist_ok=True)
    pyogrio.set_gdal_config_options({"OGR_CURRENT_DATE": DATE_FICHIER})
    objets = dessiner()
    gabarit.creer(DOSSIER / "maitre.gpkg", objets)
    e, pas, z = FICHE["emprise"], FICHE["mnt"]["pas_m"], mnt(objets)
    with rasterio.open(DOSSIER / "mnt_maitre.tif", "w", driver="GTiff", height=z.shape[0], width=z.shape[1], count=1,
                       dtype="float32", crs=gabarit.scr(), compress="deflate",
                       transform=rasterio.transform.from_origin(e["x_min"], e["y_max"], pas, pas)) as fichier:
        fichier.write(z, 1)
    print(f"Maître d'essai écrit dans {DOSSIER}")
    print("  objets :", ", ".join(f"{table} {len(lignes)}" for table, lignes in objets.items()))
    controler()
    for nom in ("maitre.gpkg", "mnt_maitre.tif"):
        print(f"  {nom} : sha256 {hashlib.sha256((DOSSIER / nom).read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()

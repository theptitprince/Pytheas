# ETDEL © 2026 — téléchargement des sources de la fenêtre de la baie de Seine (docs/30_monde.md, § 7.8.1 étape 2)
"""Table des sources de la fenêtre de démarrage et du Havre, et leur téléchargement dans sources\\telechargements.

    python -m outils.monde_socle.telecharger              état de chaque jeu ; ne télécharge rien
    python -m outils.monde_socle.telecharger <jeu> ...    télécharge ce qui manque des jeux nommés

Ce qui est déjà là n'est jamais repris. Un téléchargement demande l'accord d'ETDEL (docs/90_organisation.md, § 14.6),
sauf le LiDAR HD de l'IGN sur les zones et les listes de feux de la NGA. Après un téléchargement : ajouter le jeu à
sources/registre.csv s'il n'y est pas, puis python -m outils.monde_socle.registre.

Trois genres de source :
- fichier : l'adresse est celle du fichier ; une archive .7z est extraite dans extrait\\, en entier ou selon le motif
  donné en requête ;
- wms : dalles de DALLE_PX pixels (ou de requete["px"]) en Lambert-93 (EPSG:2154), sur une grille fixe (une emprise agrandie ne reprend que
  les dalles nouvelles), nommées <x0>_<y0> d'après leur coin sud-ouest en mètres, chacune avec son géoréférencement
  (.hdr des altitudes en flottants 32 bits, .jgw des images) ;
- overpass : la requête est envoyée à l'API, {boite} y vaut sud,ouest,nord,est.
Les extraits de l'IGN et d'EOX faits avant la procédure (tuiles de 2 km rééchantillonnées en EPSG:4326, registre sans
script) ne se refont pas ici : les lignes wms les remplacent.
"""

import csv
import json
import shutil
import subprocess
import sys
import tempfile
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import pyproj
import shapely
from pytheas.commun import geo

from outils.chemins import CONFIG, REGISTRE, SOURCES

TELECHARGEMENTS = SOURCES / "telechargements"
SEPT_ZIP = shutil.which("7z") or r"C:\Program Files\7-Zip\7z.exe"
DALLE_PX = 2000  # comme l'extrait BD ORTHO de Calais (ign_ortho/calais/index.json) ; maximum du service : 5 010, relevé de son GetCapabilities par l'ancien outil de Pytheas
_f = tomllib.loads((CONFIG / "region_manche.toml").read_text(encoding="utf-8"))["fenetre_demarrage"]
FENETRE = (_f["ouest"], _f["sud"], _f["est"], _f["nord"])  # ouest, sud, est, nord en WGS84 (§ 7.5.1)
_z = tomllib.loads((CONFIG / "zones" / "le_havre.toml").read_text(encoding="utf-8"))["emprise"]  # rectangle Lambert Manche de la zone pilote
_lat, _lon = zip(*(geo.monde_vers_geo(x, y) for x in (_z["x_min"], _z["x_max"]) for y in (_z["y_min"], _z["y_max"])))
HAVRE = (min(_lon), min(_lat), max(_lon), max(_lat))  # boîte WGS84 qui contient ce rectangle
# Port 2000 : dalles de 400 m que sa fiche retient (terres du contour et 100 m autour), chacune par son centre en WGS84.
PORT_2000 = [pyproj.Transformer.from_crs(2154, 4326, always_xy=True).transform(x + 200, y + 200) * 2 for x, y in tomllib.loads((CONFIG / "zones" / "port_2000.toml").read_text(encoding="utf-8"))["sources"]["ortho_20cm_dalles"]]
# Base de Cherbourg à Dunkerque : dalles de 10 km du RGE ALTI que les fiches base_<lieu> retiennent (terre de la fenêtre, hors des 49 de la baie de Seine), une fois chacune, par son centre en WGS84.
COINS_BASE = sorted({tuple(c) for f in (CONFIG / "zones").glob("base_*.toml") for c in tomllib.loads(f.read_text(encoding="utf-8"))["sources"].get("relief_dalles", [])})
BASE = [pyproj.Transformer.from_crs(2154, 4326, always_xy=True).transform(x + 5000, y + 5000) * 2 for x, y in COINS_BASE]
ANTIFER = [pyproj.Transformer.from_crs(2154, 4326, always_xy=True).transform(x + 200, y + 200) * 2 for x, y in tomllib.loads((CONFIG / "zones" / "antifer.toml").read_text(encoding="utf-8"))["sources"]["ortho_20cm_dalles"]]  # Antifer, de même
SEINE_AVAL = [pyproj.Transformer.from_crs(2154, 4326, always_xy=True).transform(x + 200, y + 200) * 2 for x, y in tomllib.loads((CONFIG / "zones" / "seine_aval.toml").read_text(encoding="utf-8"))["sources"]["ortho_20cm_dalles"]]  # Seine aval, de même
SEINE_ESTUAIRE = [pyproj.Transformer.from_crs(2154, 4326, always_xy=True).transform(x + 200, y + 200) * 2 for x, y in tomllib.loads((CONFIG / "zones" / "seine_estuaire.toml").read_text(encoding="utf-8"))["sources"]["ortho_20cm_dalles"]]

L93 = pyproj.Transformer.from_crs(2154, 4326, always_xy=True)
_d = tomllib.loads((CONFIG / "dalles_rge_alti_manche.toml").read_text(encoding="utf-8"))
MANCHE_25M = [L93.transform(*(int(v) + 5000 for v in c.split("_"))) * 2 for c in _d["dalles_25m"]]  # dalles de 10 km du RGE ALTI à 25 m (400 px), accord d'ETDEL du 20/11/2026
SEINE_AVAL_5M = [L93.transform(*(int(v) + 5000 for v in c.split("_"))) * 2 for c in _d["dalles_5m_seine"]]  # fenêtre T3, 5 m (2000 px)
AXE_SEINE = TELECHARGEMENTS / "osm_overpass_seine_axe" / "seine_axe.json"  # axe OSM « La Seine », demandé à Overpass avant le couloir
COULOIR = (0.30, 0.567)  # 0°18' E à 0°34' E (accord d'ETDEL du 20/11/2026) ; le LiDAR HD de seine_estuaire s'arrête à 0,2985° E
COULOIR_LARGEUR = 1600.0  # m ; # ESTIME d'après le journal monde_seine (couloir de 1,6 km)


def couloir(pas: float, px: int, saut: Path | None = None) -> list[tuple[float, float]]:
    """Centres WGS84 des dalles de pas et px donnés qui touchent le couloir de la Seine aval (vide tant que l'axe n'est pas téléchargé) ; saut : dossier dont les dalles de même nom sont déjà prises."""
    if not AXE_SEINE.exists():
        return []
    vers_l93 = pyproj.Transformer.from_crs(4326, 2154, always_xy=True).transform
    el = json.loads(AXE_SEINE.read_text(encoding="utf-8"))["elements"]
    noeuds = {e["id"]: e for e in el if e["type"] == "node"}
    axes = [shapely.LineString([vers_l93(noeuds[n]["lon"], noeuds[n]["lat"]) for n in w["nodes"] if n in noeuds]) for w in el if w["type"] == "way"]
    coupe = shapely.Polygon([vers_l93(lon, lat) for lon, lat in ((COULOIR[0], 49.0), (COULOIR[1], 49.0), (COULOIR[1], 50.0), (COULOIR[0], 50.0))])
    zone = shapely.unary_union(axes).buffer(COULOIR_LARGEUR / 2).intersection(coupe)
    cote = round(px * pas)
    x0, y0, x1, y1 = zone.bounds
    return [L93.transform(x + cote / 2, y + cote / 2) * 2 for x in range(int(x0 // cote) * cote, int(x1) + 1, cote) for y in range(int(y0 // cote) * cote, int(y1) + 1, cote)
            if zone.intersects(shapely.box(x, y, x + cote, y + cote)) and not (saut and (saut / f"{x}_{y}.jpg").exists())]


SHOM = "https://services.data.shom.fr/INSPIRE/telechargement/prepackageGroup/{0}/prepackage/{1}/file/{1}.7z"
IGN = "https://data.geopf.fr/telechargement/download/{0}/{1}/{1}.7z"
WMS_IGN = "https://data.geopf.fr/wms-r/wms"
ALTITUDES = "image/x-bil;bits=32"  # flottants 32 bits petit-boutistes, altitudes IGN69, lignes du nord au sud
LITTO3D = [("shom_litto3d_nhdf", "fichier", SHOM.format("L3D_MAR_NHDF_2016_2018_PACK_DL", bloc), "*MNT5m*", None, f"shom_litto3d_nhdf/{bloc}.7z")
           for bloc in ("0500_6930", "0500_6935", "0505_6930", "0505_6935", "0510_6930", "0510_6935", "0515_6935",  # estuaire, présents
                        "0485_6935", "0490_6935", "0485_6940", "0490_6940",  # Le Havre
                        "0485_6925", "0460_6915", "0465_6915", "0470_6915", "0470_6920")]  # Touques et Deauville, Orne, avant-port et canal à Ouistreham, Dives (tâche monde_base_255_175 ; blocs tirés des bornes des surfaces gardées, 0460_6910 et au sud absents du service, 404) ; un bloc XXXX_YYYY va de XXXX à XXXX + 5 km et de YYYY − 5 à YYYY km

# jeu, genre, adresse, requête, emprise (None : produit entier), destination sous sources\telechargements
TABLE = [
    # Adresses gardées par les dossiers (source.toml, dl.log) : jeux présents.
    ("osm_geofabrik_basse_normandie", "fichier", "https://download.geofabrik.de/europe/france/basse-normandie-261102.osm.pbf", "", None, "osm_geofabrik/basse-normandie-261102.osm.pbf"),
    ("osm_geofabrik_haute_normandie", "fichier", "https://download.geofabrik.de/europe/france/haute-normandie-261102.osm.pbf", "", None, "osm_geofabrik/haute-normandie-261102.osm.pbf"),
    # Pas d'extrait Picardie du 02/11/2026 : le plus proche, du 01/11 (index de Geofabrik lu le 15/11/2026). Accord d'ETDEL du 15/11/2026.
    ("osm_geofabrik_picardie", "fichier", "https://download.geofabrik.de/europe/france/picardie-261101.osm.pbf", "", None, "osm_geofabrik/picardie-261101.osm.pbf"),
    ("shom_balisage", "fichier", SHOM.format("BALISAGE_PACK_DL", "BALISAGE"), "", None, "shom_balisage/BALISAGE.7z"),
    ("shom_epaves", "fichier", SHOM.format("EPAVES-PACK_DL", "EPAVES_PACK"), "", None, "shom_epaves/EPAVES_PACK.7z"),
    ("shom_homonim_atlantique", "fichier", SHOM.format("MNT_ATL100m_HOMONIM_PBMA_4326_PACK_DL", "MNT_FACADE_ATLANTIQUE_HOMONIM_PBMA"), "", None, "shom_homonim_atlantique/MNT_FACADE_ATLANTIQUE_HOMONIM_PBMA.7z"),
    # Même MNT rapporté au niveau moyen, le zéro du monde (§ 7.3.4) : fonds de la base, sans conversion. Adresse lue sur data.gouv.fr le 15/11/2026.
    ("shom_homonim_atlantique_nm", "fichier", SHOM.format("MNT_ATL100m_HOMONIM_PBMA_4326_PACK_DL", "MNT_FACADE_ATLANTIQUE_HOMONIM_NM"), "", None, "shom_homonim_atlantique/MNT_FACADE_ATLANTIQUE_HOMONIM_NM.7z"),
    *LITTO3D,
    ("shom_bathyelli", "fichier", SHOM.format("BATHYELLI_2_1_PACK_DL", "BATHYELLI_NM_ell_V2_1"), "", None, "shom_bathyelli/BATHYELLI_NM_ell_V2_1.7z"),
    ("shom_bathyelli", "fichier", SHOM.format("BATHYELLI_2_1_PACK_DL", "BATHYELLI_ZH_ell_V2_1"), "", None, "shom_bathyelli/BATHYELLI_ZH_ell_V2_1.7z"),
    ("shom_ram", "fichier", SHOM.format("RAM_PACK_DL", "RAM_PACK"), "", None, "shom_ram/RAM_PACK.7z"),
    ("shom_atlas_courants_2d_baie_de_seine", "fichier", SHOM.format("ATLASCOURANTS2D_NETCDF_BAIE_DE_SEINE_PACK_DL", "ATLASCOURANTS2D_NETCDF_BAIE_DE_SEINE"), "", None, "shom_atlas_courants_2d/ATLASCOURANTS2D_NETCDF_BAIE_DE_SEINE.7z"),
    ("shom_histolitt", "fichier", SHOM.format("TCH-PACK_DL", "TCH_FRA_V2"), "", None, "shom_histolitt/TCH_FRA_V2.7z"),
    ("shom_dst", "fichier", SHOM.format("DST_PACK_DL", "DST_PACK"), "", None, "shom_dst/DST_PACK.7z"),
    ("shom_cables", "fichier", SHOM.format("CABLES-PACK_DL", "CABLES_CONDUITES_PACK"), "", None, "shom_cables/CABLES_CONDUITES_PACK.7z"),
    ("shom_reglementation", "fichier", SHOM.format("REGLEMENTATION_NAVIGATION_PACK_DL", "REGLEMENTATION_NAVIGATION"), "", None, "shom_reglementation/REGLEMENTATION_NAVIGATION.7z"),
    ("shom_zonex", "fichier", SHOM.format("ZONEX_PACK_DL", "ZONEX_PACK"), "", None, "shom_zonex/ZONEX_PACK.7z"),
    ("shom_ltm", "fichier", SHOM.format("LIMITES_TRANSVERSALES_MER_PACK_DIFF_DL", "LTM"), "", None, "shom_ltm/LTM.7z"),
    ("shom_ports", "fichier", SHOM.format("INFORMATIONS_PORTUAIRES_PACK_DL", "PORTS"), "", None, "shom_ports/PORTS.7z"),
    ("msi_nga_pub114", "fichier", "https://web.archive.org/web/20260914135714id_/https://msi.nga.mil/api/publications/download?key=16694312%2FSFH00000%2FNIMA%2FLoL%2FNGA_LoL_Pub114.pdf&type=download", "", None, "msi_nga/NGA_LoL_Pub114.pdf"),
    ("msi_nga_pub191", "fichier", "https://web.archive.org/web/20241207142716id_/https://msi.nga.mil/api/publications/download?key=16694491/SFH00000/Pub191bk.pdf", "", None, "msi_nga/Pub191bk.pdf"),
    # Couches du WMS de la Géoplateforme : celles de l'ancien outil de Pytheas (telecharger_decor.py, retiré) et des
    # index des dossiers ign_lidar_hd_amers et ign_ortho/calais. Pas en mètres.
    ("ign_lidar_hd_dalles_le_havre", "wms", WMS_IGN, {"couche": "IGNF_LIDAR-HD_MNT_ELEVATION.ELEVATIONGRIDCOVERAGE.LAMB93", "format": ALTITUDES, "pas": 0.5}, HAVRE, "ign_lidar_hd/le_havre/mnt"),
    ("ign_lidar_hd_dalles_le_havre", "wms", WMS_IGN, {"couche": "IGNF_LIDAR-HD_MNS_ELEVATION.ELEVATIONGRIDCOVERAGE.LAMB93", "format": ALTITUDES, "pas": 0.5}, HAVRE, "ign_lidar_hd/le_havre/mns"),
    ("ign_bd_ortho_le_havre", "wms", WMS_IGN, {"couche": "ORTHOIMAGERY.ORTHOPHOTOS", "format": "image/jpeg", "pas": 0.2}, HAVRE, "ign_bd_ortho/le_havre"),
    *[("ign_bd_ortho_port_2000", "wms", WMS_IGN, {"couche": "ORTHOIMAGERY.ORTHOPHOTOS", "format": "image/jpeg", "pas": 0.2}, centre, "ign_bd_ortho/port_2000") for centre in PORT_2000],
    *[("ign_bd_ortho_antifer", "wms", WMS_IGN, {"couche": "ORTHOIMAGERY.ORTHOPHOTOS", "format": "image/jpeg", "pas": 0.2}, centre, "ign_bd_ortho/antifer") for centre in ANTIFER],
    *[("ign_bd_ortho_seine_aval_pj", "wms", WMS_IGN, {"couche": "ORTHOIMAGERY.ORTHOPHOTOS", "format": "image/jpeg", "pas": 0.2}, centre, "ign_bd_ortho/seine_aval") for centre in SEINE_AVAL],
    *[("ign_bd_ortho_seine_estuaire", "wms", WMS_IGN, {"couche": "ORTHOIMAGERY.ORTHOPHOTOS", "format": "image/jpeg", "pas": 0.2}, centre, "ign_bd_ortho/seine_estuaire") for centre in SEINE_ESTUAIRE],
    ("ign_rge_alti_baie_de_seine", "wms", WMS_IGN, {"couche": "ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES", "format": ALTITUDES, "pas": 5.0}, FENETRE, "ign_rge_alti/baie_de_seine"),  # −99999 en mer ; lire tout ce qui est sous −1000 comme sans donnée (bords rééchantillonnés par le service)
    *[("ign_rge_alti_base", "wms", WMS_IGN, {"couche": "ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES", "format": ALTITUDES, "pas": 5.0}, centre, "ign_rge_alti/base") for centre in BASE],  # accord d'ETDEL du 15/11/2026
    # Balisage au large : les extraits de Geofabrik s'arrêtent près de la côte. Forme des requêtes de osm_overpass\.
    ("osm_overpass_balisage_baie_de_seine", "overpass", "https://overpass-api.de/api/interpreter", '[out:json][timeout:300];nwr["seamark:type"]({boite});out body;>;out skel qt;', FENETRE, "osm_overpass_balisage/baie_de_seine.json"),
    # Adresses relevées aux catalogues du SHOM, de l'IGN, d'EMODnet, de Copernicus et de la NOAA le 10/11/2026 : jamais
    # essayées, à vérifier au premier téléchargement.
    ("shom_natures_de_fond", "fichier", SHOM.format("NDF-PACK_DL", "NDF_PACK"), "", None, "shom_natures_de_fond/NDF_PACK.7z"),
    ("shom_delimitations_maritimes", "fichier", SHOM.format("DELMAR-PACK_DL", "DELMAR"), "", None, "shom_delimitations_maritimes/DELMAR.7z"),
    ("shom_limite_terre_mer", "fichier", SHOM.format("LIMTM_PACK_DL", "Limite_terre_mer_France_metropolitaine"), "", None, "shom_limite_terre_mer/Limite_terre_mer_France_metropolitaine.7z"),
    *[("ign_bdtopo", "fichier", IGN.format("BDTOPO", f"BDTOPO_3-5_TOUSTHEMES_GPKG_LAMB93_D{d}_2026-09-15"), "", None, f"ign_bdtopo/BDTOPO_3-5_TOUSTHEMES_GPKG_LAMB93_D{d}_2026-09-15.7z") for d in ("076", "014", "027")],
    ("ign_ocsge", "fichier", IGN.format("OCSGE", "OCS-GE_2-0__GPKG_LAMB93_D076_2022-01-01"), "", None, "ign_ocsge/OCS-GE_2-0__GPKG_LAMB93_D076_2022-01-01.7z"),
    ("ign_ocsge", "fichier", IGN.format("OCSGE", "OCS-GE_2-0__GPKG_LAMB93_D014_2023-01-01"), "", None, "ign_ocsge/OCS-GE_2-0__GPKG_LAMB93_D014_2023-01-01.7z"),
    ("corine_land_cover_2018", "fichier", IGN.format("CORINELANDCOVER", "CLC_1-0__GPKG_WGS84G_FXX_2018-01-01"), "", None, "corine_land_cover/CLC_1-0__GPKG_WGS84G_FXX_2018-01-01.7z"),
    ("emodnet_bathymetrie_baie_de_seine", "fichier", "https://ows.emodnet-bathymetry.eu/wcs?service=WCS&version=2.0.1&request=GetCoverage&coverageId=emodnet__mean&subset=Lat({1},{3})&subset=Long({0},{2})&format=image/tiff".format(*FENETRE), "", FENETRE, "emodnet_bathymetrie/emodnet_baie_de_seine.tif"),
    *[("copernicus_dem", "fichier", f"https://copernicus-dem-30m.s3.amazonaws.com/{d}/{d}.tif", "", None, f"copernicus_dem/{d}.tif") for d in ("Copernicus_DSM_COG_10_N49_00_W001_00_DEM", "Copernicus_DSM_COG_10_N49_00_E000_00_DEM")],
    # Les quatre fichiers du jeu au registre (noaa_wmm2025/*), adresses du journal variation_wmm.md (références) ; les quatre répondent (200, tailles égales au disque) le 18/12/2026.
    ("noaa_wmm2025", "fichier", "https://www.ncei.noaa.gov/sites/default/files/2024-12/WMM2025COF.zip", "", None, "noaa_wmm2025/WMM2025COF.zip"),
    ("noaa_wmm2025", "fichier", "https://www.ncei.noaa.gov/sites/default/files/2025-02/WMM2025_TEST_VALUES.txt", "", None, "noaa_wmm2025/WMM2025_TEST_VALUES.txt"),
    ("noaa_wmm2025", "fichier", "https://www.ncei.noaa.gov/sites/default/files/2025-02/WMM2025testvalues.pdf", "", None, "noaa_wmm2025/WMM2025testvalues.pdf"),
    ("noaa_wmm2025", "fichier", "https://library.oarcloud.noaa.gov/noaa_documents.lib/NESDIS/NCEI/WWM_Report_2025.pdf", "", None, "noaa_wmm2025/WMM_Report_2025.pdf"),
]

# Accord d'ETDEL du 20/11/2026 : sources de la base de la Manche (niveaux 9 et 11) et de la Seine aval. Chaque jeu dans son dossier.
OVERPASS = "https://overpass-api.de/api/interpreter"
_OUEST = (-6.5, -5.0, -3.5, -2.0, -0.5, 1.0, 2.6)  # emprise de region_manche.toml en dix-huit requêtes (3 rangées, 6 colonnes) : taille raisonnable pour Overpass
_SUD = (48.3, 49.3, 50.3, 51.3)
TABLE += [
    ("osm_geofabrik_bretagne", "fichier", "https://download.geofabrik.de/europe/france/bretagne/bretagne-261119.osm.pbf", "", None, "osm_geofabrik_bretagne/bretagne-261119.osm.pbf"),
    *[("ign_rge_alti_manche_25m", "wms", WMS_IGN, {"couche": "ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES", "format": ALTITUDES, "pas": 25.0, "px": 400}, centre, "ign_rge_alti_manche_25m") for centre in MANCHE_25M],
    *[("ign_rge_alti_seine_aval_5m", "wms", WMS_IGN, {"couche": "ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES", "format": ALTITUDES, "pas": 5.0}, centre, "ign_rge_alti_seine_aval_5m") for centre in SEINE_AVAL_5M],
    ("os_terrain_50", "fichier", "https://api.os.uk/downloads/v1/products/Terrain50/downloads?area=GB&format=ASCII+Grid+and+GML+%28Grid%29&redirect", "", None, "os_terrain_50/terr50_gagg_gb.zip"),
    *[("copernicus_dem_glo30_manche", "fichier", f"https://copernicus-dem-30m.s3.amazonaws.com/{d}/{d}.tif", "", None, f"copernicus_dem_glo30_manche/{d}.tif")
      for d in (f"Copernicus_DSM_COG_10_{t}_DEM" for t in ("N48_00_W003_00", "N49_00_W003_00", "N49_00_W002_00", "N49_00_W007_00", "N51_00_E002_00"))],
    ("emodnet_bathymetrie_ouest", "fichier", "https://ows.emodnet-bathymetry.eu/wcs?service=WCS&version=2.0.1&request=GetCoverage&coverageId=emodnet__mean&subset=Lat(48.30,50.30)&subset=Long(-6.50,-5.99)&format=image/tiff", "", None, "emodnet_bathymetrie_ouest/emodnet_ouest_6o.tif"),
    *[("osm_overpass_manche", "overpass", OVERPASS, '[out:json][timeout:300];nwr["seamark:type"]({boite});out body;>;out skel qt;', (_OUEST[j], _SUD[i], _OUEST[j + 1], _SUD[i + 1]), f"osm_overpass_manche/seamark_{i}{j}.json")
      for i in range(3) for j in range(6)],
    ("osm_overpass_manche", "overpass", OVERPASS, '[out:json][timeout:300];(nwr["natural"="coastline"]({boite});nwr["man_made"="lighthouse"]({boite});nwr["seamark:type"]({boite}););out body;>;out skel qt;', (-6.5, 49.85, -6.1, 50.05), "osm_overpass_manche/scilly_cote.json"),
    ("osm_overpass_seine_axe", "overpass", OVERPASS, '[out:json][timeout:120];way["waterway"="river"]["name"="La Seine"]({boite});out body;>;out skel qt;', (0.25, 49.38, 0.62, 49.55), "osm_overpass_seine_axe/seine_axe.json"),
    *[("ign_lidar_hd_seine_aval", "wms", WMS_IGN, {"couche": f"IGNF_LIDAR-HD_{m.upper()}_ELEVATION.ELEVATIONGRIDCOVERAGE.LAMB93", "format": ALTITUDES, "pas": 1.0, "px": 500}, centre, f"ign_lidar_hd_seine_aval/{m}")
      for m in ("mnt", "mns") for centre in couloir(1.0, 500)],
    *[("ign_bd_ortho_seine_aval", "wms", WMS_IGN, {"couche": "ORTHOIMAGERY.ORTHOPHOTOS", "format": "image/jpeg", "pas": 0.2}, centre, "ign_bd_ortho_seine_aval")
      for centre in couloir(0.2, DALLE_PX, TELECHARGEMENTS / "ign_bd_ortho" / "seine_estuaire")],
    # Hub'Eau Hydrométrie : hauteur d'eau (H) au pas de 5 min, un mois au plus (le service refuse plus), 11 marégraphes de HAROPA, de l'embouchure du Havre à Duclair.
    *[("hubeau_maregraphes_haropa", "fichier", f"https://hubeau.eaufrance.fr/api/v2/hydrometrie/observations_tr?code_entite={c}&grandeur_hydro=H&date_debut_obs=2026-10-21T18:00:00&date_fin_obs=2026-11-20T18:00:00&size=20000&sort=asc", "", None, f"hubeau_maregraphes_haropa/{c}.json")
      for c in ("H704011001", "H722011001", "H700011001", "H514011001", "H512014001", "H512013001", "H512012001", "H512011001", "H510012001", "H510011001", "H505104001")],
    # Hub'Eau Hydrométrie : débit moyen journalier (QmnJ) de La Seine à Vernon, même période (débit du fleuve de maree_cours_eau.py).
    ("hubeau_debit_vernon", "fichier", "https://hubeau.eaufrance.fr/api/v2/hydrometrie/obs_elab?code_entite=H3200001&grandeur_hydro_elab=QmnJ&date_debut_obs_elab=2026-10-21&date_fin_obs_elab=2026-11-20&size=100", "", None, "hubeau_debit_vernon/H3200001_QmnJ.json"),
    # Environment Agency, API flood-monitoring : hauteurs d'eau (mAOD, 15 min, UTC) de six marégraphes de la côte anglaise de la Manche, d'ouest en est,
    # les jours des deux journées de calage de la Seine (VE 26/10/2026, ME 03/11/2026) et le lendemain (fenêtre de 24 h 50) : comparaison de maree_angleterre_controle.py.
    *[("ea_maregraphes_manche", "fichier", f"https://environment.data.gov.uk/flood-monitoring/id/stations/{c}/readings?startdate={j}&enddate={j}&_sorted&_limit=500", "", None, f"ea_maregraphes_manche/{n}_{j}.json")
      for n, c in (("plymouth", "E72139"), ("weymouth", "E72039"), ("bournemouth", "E71939"), ("portsmouth", "E71839"), ("newhaven", "E71739"), ("dover", "E71639"))
      for j in ("2026-10-26", "2026-10-27", "2026-11-03", "2026-11-04")],
    # Litto3D de la baie des Veys (voie sud, tâche monde_base_254_175, 22/11/2026) : la Vire de la pointe du Grouin à
    # 49,29° N et le canal de Carentan, rivières en eau de base_bessin ; blocs tirés des bornes des surfaces gardées
    # (0400_6920 absent du service, 404). Dossier à part : shom_litto3d_nhdf garde ses fichiers et son empreinte.
    *[("shom_litto3d_veys", "fichier", SHOM.format("L3D_MAR_NHDF_2016_2018_PACK_DL", bloc), "*MNT5m*", None, f"shom_litto3d_veys/{bloc}.7z")
      for bloc in ("0390_6925", "0395_6925", "0400_6925", "0395_6920")],
    # EMODnet au pied de Beachy Head (voie nord, raccord de 9/256/172, 24/11/2026 ; accord de l'orchestrateur général du
    # 24/11/2026, question 45) : fonds entre le dernier pixel du MNT de façade et la côte anglaise (base_beachy_head).
    ("emodnet_bathymetrie_beachy", "fichier", "https://ows.emodnet-bathymetry.eu/wcs?service=WCS&version=2.0.1&request=GetCoverage&coverageId=emodnet__mean&subset=Lat(50.28,50.75)&subset=Long(0.00,0.71)&format=image/tiff", "", None, "emodnet_bathymetrie_beachy/emodnet_beachy.tif"),
    # Voie de l'extrême nord, tuile 9/259/171 (Dunkerque et la côte belge, 22/11/2026 ; fiche base_flandre, question 57) :
    # les deux dalles de 10 km de terre française (département du Nord d'OSM, Hondschoote et Les Moëres) absentes du disque,
    # à 25 m comme leurs voisines 670000_7070000 et 670000_7080000 ; la dalle Copernicus GLO-30 de 50 à 51° N, 2 à 3° E
    # (terre belge au sud de 51° N ; celle du nord est dans copernicus_dem_glo30_manche) ; EMODnet sur la mer belge de la
    # tuile, où le MNT de façade du SHOM s'arrête (vers 2,79° E). Dossiers à part : les jeux voisins gardent leur empreinte.
    *[("ign_rge_alti_flandre_25m", "wms", WMS_IGN, {"couche": "ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES", "format": ALTITUDES, "pas": 25.0, "px": 400},
       L93.transform(x + 5000, y + 5000) * 2, "ign_rge_alti_flandre_25m") for x, y in ((670000, 7090000), (670000, 7100000))],
    ("copernicus_dem_glo30_flandre", "fichier", "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N50_00_E002_00_DEM/Copernicus_DSM_COG_10_N50_00_E002_00_DEM.tif", "", None,
     "copernicus_dem_glo30_flandre/Copernicus_DSM_COG_10_N50_00_E002_00_DEM.tif"),
    ("emodnet_bathymetrie_flandre", "fichier", "https://ows.emodnet-bathymetry.eu/wcs?service=WCS&version=2.0.1&request=GetCoverage&coverageId=emodnet__mean&subset=Lat(51.05,51.20)&subset=Long(2.50,2.85)&format=image/tiff", "", None,
     "emodnet_bathymetrie_flandre/emodnet_flandre.tif"),
    # Voie de la côte anglaise est, tuile 9/256/171 (Seaford à Hastings ; accord de l'orchestrateur général du 25/11/2026,
    # question 45) : surfaces d'eau et rivières du Sussex oriental (base_hastings ; le trait de côte reste celui de
    # l'extrait Overpass sussex_kent), EMODnet des trois tuiles de la voie (frange côtière sans MNT de façade), et le
    # Sussex occidental pour la tuile 9/255/171, plus tard. Dossiers à part : les jeux voisins gardent leur empreinte.
    ("osm_geofabrik_east_sussex", "fichier", "https://download.geofabrik.de/europe/united-kingdom/england/east-sussex-latest.osm.pbf", "", None,
     "osm_geofabrik_east_sussex/east-sussex.osm.pbf"),
    ("emodnet_bathymetrie_angleterre_est", "fichier", "https://ows.emodnet-bathymetry.eu/wcs?service=WCS&version=2.0.1&request=GetCoverage&coverageId=emodnet__mean&subset=Lat(50.73,51.18)&subset=Long(-0.71,1.41)&format=image/tiff", "", None,
     "emodnet_bathymetrie_angleterre_est/emodnet_angleterre_est.tif"),
    ("osm_geofabrik_west_sussex", "fichier", "https://download.geofabrik.de/europe/united-kingdom/england/west-sussex-latest.osm.pbf", "", None,
     "osm_geofabrik_west_sussex/west-sussex.osm.pbf"),
    # Tuile 9/254/172 (Wight, voie ouest de la côte anglaise) : frange de mer sans MNT de façade au pied de la côte.
    ("emodnet_bathymetrie_wight", "fichier", "https://ows.emodnet-bathymetry.eu/wcs?service=WCS&version=2.0.1&request=GetCoverage&coverageId=emodnet__mean&subset=Lat(50.28,50.75)&subset=Long(-1.41,-0.70)&format=image/tiff", "", None,
     "emodnet_bathymetrie_wight/emodnet_wight.tif"),
    # Tuile 9/254/172 : surfaces d'eau de la Medina ([sources].osm_eau de base_wight ; le trait de côte reste Overpass).
    ("osm_geofabrik_isle_of_wight", "fichier", "https://download.geofabrik.de/europe/united-kingdom/england/isle-of-wight-latest.osm.pbf", "", None,
     "osm_geofabrik_isle_of_wight/isle-of-wight.osm.pbf"),
    # Extrait EMODnet commun des tuiles 9/255/171 et 9/254/171 (voies de la côte anglaise est et ouest, 27/11/2026) :
    # une seule source pour la couture base_brighton / base_wight (les extraits par tuile ont des bords différents).
    ("emodnet_bathymetrie_angleterre", "fichier", "https://ows.emodnet-bathymetry.eu/wcs?service=WCS&version=2.0.1&request=GetCoverage&coverageId=emodnet__mean&subset=Lat(50.18,51.22)&subset=Long(-2.13,1.52)&format=image/tiff", "", None,
     "emodnet_bathymetrie_angleterre/emodnet_angleterre.tif"),
    # Tuile 9/254/171 (Solent, voie ouest de la côte anglaise) : surfaces d'eau du Hampshire (Itchen, Test, Hamble, docks, Portsmouth, Langstone).
    ("osm_geofabrik_hampshire", "fichier", "https://download.geofabrik.de/europe/united-kingdom/england/hampshire-latest.osm.pbf", "", None,
     "osm_geofabrik_hampshire/hampshire.osm.pbf"),
    # Tuile 9/254/171 : profondeur publiée au poste de Kendalls Wharf (Langstone), [[fonds.chenaux]] de base_solent.
    ("lhb_kendalls", "fichier", "https://www.langstoneharbour.org.uk/_files/ugd/3a32f8_93f7807d9b45411dad73032dd868bad9.pdf", "", None,
     "lhb_kendalls/LHB_PNM_01_2019_Kendalls_Wharf.pdf"),
    # Tuile 9/253/172 (Purbeck, Poole, ouest de Wight) : frange de mer sans MNT de façade (inventaire monde_sources_253_172).
    ("emodnet_bathymetrie_poole", "fichier", "https://ows.emodnet-bathymetry.eu/wcs?service=WCS&version=2.0.1&request=GetCoverage&coverageId=emodnet__mean&subset=Lat(50.28,50.75)&subset=Long(-2.12,-1.40)&format=image/tiff", "", None,
     "emodnet_bathymetrie_poole/emodnet_poole.tif"),
]

# Extension visée au Sud et à l'Ouest (docs/30_monde.md § 7.1 : jusqu'à Ouessant, Saint-Nazaire et Nantes, limite Sud
# provisoire 47°00′ N) : jeux communs absents au Sud de 48°18′ N (journal preparation_ports.md § 6), lot du 18/12/2026.
# Jeux et dossiers nouveaux : region_manche.toml et les jeux voisins ne changent pas. Bande : 47,0° N (§ 7.1) à 48,3° N
# (sud de [emprise] de region_manche.toml) ; Est 1°27′ O, bord Est de la boîte (c) du journal § 6, qui prend Nantes.
_OUEST_SUD = (-6.5, -5.0, -3.5, -2.0, -1.45)  # colonnes de _OUEST (Ouest de la région, § 7.3.1), dernière arrêtée à 1°27′ O
SUD_BRETAGNE = (-5.0, 47.0, -1.45, 48.3)  # Ouest à 5,0° O : mesuré le 18/12/2026, les deux colonnes de dalles les plus à l'Ouest sont toutes en mer
TABLE += [
    *[("osm_overpass_bretagne_sud", "overpass", OVERPASS, '[out:json][timeout:300];nwr["seamark:type"]({boite});out body;>;out skel qt;', (_OUEST_SUD[j], 47.0, _OUEST_SUD[j + 1], 48.3),
       f"osm_overpass_bretagne_sud/seamark_{j}.json") for j in range(4)],
    # Dalles de 10 km, même grille que ign_rge_alti_manche_25m ; celles de la rangée de 48,3° N et des trois au Sud de Brest y sont déjà.
    ("ign_rge_alti_bretagne_sud_25m", "wms", WMS_IGN, {"couche": "ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES", "format": ALTITUDES, "pas": 25.0, "px": 400}, SUD_BRETAGNE, "ign_rge_alti_bretagne_sud_25m"),
    # Dalles de 1° manquantes (journal § 6, point 4) : N48 W004 à W006 (Roscoff, Brest, Ouessant), N47 W005, W003, W002 (Penmarc'h, Quiberon, Loire).
    *[("copernicus_dem_glo30_bretagne", "fichier", f"https://copernicus-dem-30m.s3.amazonaws.com/{d}/{d}.tif", "", None, f"copernicus_dem_glo30_bretagne/{d}.tif")
      for d in (f"Copernicus_DSM_COG_10_{t}_DEM" for t in ("N48_00_W004_00", "N48_00_W005_00", "N48_00_W006_00", "N47_00_W005_00", "N47_00_W003_00", "N47_00_W002_00"))],
    # Côte française de 47,0 à 49,0° N, 5°15′ O à 1°24′ O : union des boîtes a, b et c du journal § 6 (Ouessant dans a).
    ("emodnet_bathymetrie_bretagne", "fichier", "https://ows.emodnet-bathymetry.eu/wcs?service=WCS&version=2.0.1&request=GetCoverage&coverageId=emodnet__mean&subset=Lat(47.00,49.00)&subset=Long(-5.25,-1.40)&format=image/tiff", "", None,
     "emodnet_bathymetrie_bretagne/emodnet_bretagne.tif"),
    # Atlas Finistère (Iroise et Brest), le seul des sept du SHOM (data.gouv.fr, lu le 18/12/2026) qui manque à l'Ouest ; XML seul extrait (boîtes), les .nc restent dans l'archive.
    ("shom_atlas_courants_2d_finistere", "fichier", SHOM.format("ATLASCOURANTS2D_NETCDF_FINISTERE_PACK_DL", "ATLASCOURANTS2D_NETCDF_FINISTERE"), "*.xml", None,
     "shom_atlas_courants_2d_finistere/ATLASCOURANTS2D_NETCDF_FINISTERE.7z"),
]


def dalles(emprise, pas: float, px: int = DALLE_PX) -> list[tuple[int, int]]:
    """Coins sud-ouest, en mètres Lambert-93, des dalles de la grille fixe qui couvrent l'emprise WGS84."""
    cote = round(px * pas)
    x, y = pyproj.Transformer.from_crs(4326, 2154, always_xy=True).transform([emprise[0], emprise[2]] * 2, [emprise[1]] * 2 + [emprise[3]] * 2)
    return [(x0, y0) for x0 in range(int(min(x) // cote) * cote, int(max(x)) + 1, cote) for y0 in range(int(min(y) // cote) * cote, int(max(y)) + 1, cote)]


def pieces(ligne) -> list[tuple[Path, str, bytes | None]]:
    """Fichiers d'une ligne de la table : destination, adresse complète, corps de la requête."""
    _, genre, adresse, requete, emprise, destination = ligne
    if genre == "fichier":
        return [(TELECHARGEMENTS / destination, adresse, None)]
    if genre == "overpass":
        boite = "{1},{0},{3},{2}".format(*emprise)
        return [(TELECHARGEMENTS / destination, adresse, urllib.parse.urlencode({"data": requete.format(boite=boite)}).encode())]
    px = requete.get("px", DALLE_PX)
    cote, extension = round(px * requete["pas"]), "jpg" if requete["format"] == "image/jpeg" else "bil"
    return [(TELECHARGEMENTS / destination / f"{x0}_{y0}.{extension}", adresse + "?" + urllib.parse.urlencode({
        "SERVICE": "WMS", "VERSION": "1.3.0", "REQUEST": "GetMap", "LAYERS": requete["couche"], "STYLES": "", "CRS": "EPSG:2154",
        "BBOX": f"{x0},{y0},{x0 + cote},{y0 + cote}", "WIDTH": px, "HEIGHT": px, "FORMAT": requete["format"]}), None)
        for x0, y0 in dalles(emprise, requete["pas"], px)]


def obtenir(adresse: str, destination: Path, corps: bytes | None = None, px: int = DALLE_PX) -> None:
    """Télécharge vers un fichier provisoire, renommé une fois complet : un téléchargement coupé ne passe pas pour présent."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    provisoire = destination.with_name(destination.name + ".partiel")
    with urllib.request.urlopen(urllib.request.Request(adresse, data=corps, headers={"User-Agent": "Monde-ETDEL"}), timeout=600) as reponse, provisoire.open("wb") as f:
        shutil.copyfileobj(reponse, f)
    # Une dalle refusée arrive en XML : une dalle d'altitudes a une taille fixe, une image commence par FF D8.
    if destination.suffix == ".bil":
        assert provisoire.stat().st_size == 4 * px**2, f"{destination.name} : {provisoire.read_bytes()[:300]!r}"
    if destination.suffix == ".jpg":
        assert provisoire.read_bytes()[:2] == b"\xff\xd8", f"{destination.name} : {provisoire.read_bytes()[:300]!r}"
    provisoire.replace(destination)


def georeferencer(dalle: Path, pas: float, px: int = DALLE_PX) -> None:
    """Écrit le .hdr (altitudes) ou le .jgw (image) qui rend la dalle lisible par GDAL, en Lambert-93."""
    x0, y0 = (int(v) for v in dalle.stem.split("_"))
    ouest, nord = x0 + pas / 2, y0 + px * pas - pas / 2  # centre du pixel nord-ouest
    if dalle.suffix == ".bil":
        dalle.with_suffix(".hdr").write_text(f"BYTEORDER I\nLAYOUT BIL\nNROWS {px}\nNCOLS {px}\nNBANDS 1\nNBITS 32\nPIXELTYPE FLOAT\n"
                                             f"ULXMAP {ouest}\nULYMAP {nord}\nXDIM {pas}\nYDIM {pas}\nNODATA -99999\n", encoding="ascii")
    else:
        dalle.with_suffix(".jgw").write_text(f"{pas}\n0\n0\n{-pas}\n{ouest}\n{nord}\n", encoding="ascii")


def main() -> None:
    demandes = sys.argv[1:]
    jeux = list(dict.fromkeys(ligne[0] for ligne in TABLE))
    assert set(demandes) <= set(jeux), f"jeux inconnus : {sorted(set(demandes) - set(jeux))}"
    for jeu in jeux:
        manquants = [(piece, ligne) for ligne in TABLE if ligne[0] == jeu for piece in pieces(ligne) if not piece[0].exists()]
        total = sum(len(pieces(ligne)) for ligne in TABLE if ligne[0] == jeu)
        if jeu in demandes:
            for (destination, adresse, corps), ligne in manquants:
                print(f"  {destination.relative_to(TELECHARGEMENTS).as_posix()}")
                px = ligne[3].get("px", DALLE_PX) if ligne[1] == "wms" else DALLE_PX
                for essai in range(6):  # les services publics (Overpass, WMS) répondent parfois (400 passager du WMS vu le 20/11/2026) 429, 502, 503 ou 504 : quelques reprises après une pause
                    try:
                        obtenir(adresse, destination, corps, px)
                        break
                    except urllib.error.HTTPError as e:
                        if e.code not in (400, 429, 502, 503, 504) or essai == 5:
                            raise
                        time.sleep(60 * (essai + 1))
                if ligne[1] == "overpass":
                    time.sleep(20)  # pause entre deux requêtes à l'API publique
                if ligne[1] == "wms":
                    georeferencer(destination, ligne[3]["pas"], px)
                if destination.suffix in (".7z", ".zip"):
                    subprocess.run([SEPT_ZIP, "x", "-y", f"-o{destination.parent / 'extrait'}", str(destination), *([ligne[3], "-r"] if ligne[3] else [])], check=True, stdout=subprocess.DEVNULL)
            manquants = []
        print(f"{jeu:38s} {'présent' if not manquants else 'à télécharger' if len(manquants) == total else 'incomplet'} ({total - len(manquants)}/{total})")

    # Contrôles : la table et le registre disent la même chose, et les deux fonctions de base font ce qu'elles annoncent.
    destinations = [piece[0] for ligne in TABLE for piece in pieces(ligne)]
    assert len(destinations) == len(set(destinations)), "deux lignes de la table vers le même fichier"
    with REGISTRE.open(encoding="utf-8", newline="") as f:
        registre = {l["jeu"]: l for l in csv.DictReader(f)}
    for jeu in jeux:
        presents = {piece[0] for ligne in TABLE if ligne[0] == jeu for piece in pieces(ligne) if piece[0].exists()}  # pieces une fois par ligne : des minutes sinon
        if jeu not in registre and presents:
            print(f"à inscrire au registre : {jeu}")
        if jeu in registre:
            assert presents == {p for p in TELECHARGEMENTS.glob(registre[jeu]["fichiers"]) if p.is_file()}, f"{jeu} : la table et le registre ne nomment pas les mêmes fichiers"
    assert all(jeu in jeux for jeu, l in registre.items() if l["script"] == "outils/monde_socle/telecharger.py"), "jeu du registre avec ce script mais absent de la table"
    coins = dalles(FENETRE, 5.0)  # 10 km de côté : la fenêtre va de 452,5 à 519,7 km et de 6 908,5 à 6 966,5 km en Lambert-93
    assert len(coins) == 49 and min(coins) == (450000, 6900000) and max(coins) == (510000, 6960000), coins
    assert len(COINS_BASE) == 167 and not set(COINS_BASE) & set(coins) and [p[0].stem for ligne in TABLE if ligne[0] == "ign_rge_alti_base" for p in pieces(ligne)] == [f"{x}_{y}" for x, y in COINS_BASE], "dalles de la base"
    with tempfile.TemporaryDirectory() as d:
        origine, copie = Path(d, "origine.txt"), Path(d, "sous", "copie.txt")
        origine.write_bytes(b"essai")
        obtenir(origine.as_uri(), copie)
        assert copie.read_bytes() == b"essai" and not copie.with_name("copie.txt.partiel").exists()
        georeferencer(Path(d, "490000_6935000.bil"), 0.5)
        assert "ULXMAP 490000.25\nULYMAP 6935999.75\nXDIM 0.5" in Path(d, "490000_6935000.hdr").read_text()
    print("contrôles passés")


if __name__ == "__main__":
    main()

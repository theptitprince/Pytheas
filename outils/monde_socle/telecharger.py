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
- wms : dalles de DALLE_PX pixels en Lambert-93 (EPSG:2154), sur une grille fixe (une emprise agrandie ne reprend que
  les dalles nouvelles), nommées <x0>_<y0> d'après leur coin sud-ouest en mètres, chacune avec son géoréférencement
  (.hdr des altitudes en flottants 32 bits, .jgw des images) ;
- overpass : la requête est envoyée à l'API, {boite} y vaut sud,ouest,nord,est.
Les extraits de l'IGN et d'EOX faits avant la procédure (tuiles de 2 km rééchantillonnées en EPSG:4326, registre sans
script) ne se refont pas ici : les lignes wms les remplacent.
"""

import csv
import shutil
import subprocess
import sys
import tempfile
import tomllib
import urllib.parse
import urllib.request
from pathlib import Path

import pyproj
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
SEINE_ESTUAIRE = [pyproj.Transformer.from_crs(2154, 4326, always_xy=True).transform(x + 200, y + 200) * 2 for x, y in tomllib.loads((CONFIG / "zones" / "seine_estuaire.toml").read_text(encoding="utf-8"))["sources"]["ortho_20cm_dalles"]]

SHOM = "https://services.data.shom.fr/INSPIRE/telechargement/prepackageGroup/{0}/prepackage/{1}/file/{1}.7z"
IGN = "https://data.geopf.fr/telechargement/download/{0}/{1}/{1}.7z"
WMS_IGN = "https://data.geopf.fr/wms-r/wms"
ALTITUDES = "image/x-bil;bits=32"  # flottants 32 bits petit-boutistes, altitudes IGN69, lignes du nord au sud
LITTO3D = [("shom_litto3d_nhdf", "fichier", SHOM.format("L3D_MAR_NHDF_2016_2018_PACK_DL", bloc), "*MNT5m*", None, f"shom_litto3d_nhdf/{bloc}.7z")
           for bloc in ("0500_6930", "0500_6935", "0505_6930", "0505_6935", "0510_6930", "0510_6935", "0515_6935",  # estuaire, présents
                        "0485_6935", "0490_6935", "0485_6940", "0490_6940")]  # Le Havre ; un bloc XXXX_YYYY va de XXXX à XXXX + 5 km et de YYYY − 5 à YYYY km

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
    ("noaa_wmm2025", "fichier", "https://www.ncei.noaa.gov/sites/default/files/2024-12/WMM2025COF.zip", "", None, "noaa_wmm/WMM2025COF.zip"),
]


def dalles(emprise, pas: float) -> list[tuple[int, int]]:
    """Coins sud-ouest, en mètres Lambert-93, des dalles de la grille fixe qui couvrent l'emprise WGS84."""
    cote = round(DALLE_PX * pas)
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
    cote, extension = round(DALLE_PX * requete["pas"]), "jpg" if requete["format"] == "image/jpeg" else "bil"
    return [(TELECHARGEMENTS / destination / f"{x0}_{y0}.{extension}", adresse + "?" + urllib.parse.urlencode({
        "SERVICE": "WMS", "VERSION": "1.3.0", "REQUEST": "GetMap", "LAYERS": requete["couche"], "STYLES": "", "CRS": "EPSG:2154",
        "BBOX": f"{x0},{y0},{x0 + cote},{y0 + cote}", "WIDTH": DALLE_PX, "HEIGHT": DALLE_PX, "FORMAT": requete["format"]}), None)
        for x0, y0 in dalles(emprise, requete["pas"])]


def obtenir(adresse: str, destination: Path, corps: bytes | None = None) -> None:
    """Télécharge vers un fichier provisoire, renommé une fois complet : un téléchargement coupé ne passe pas pour présent."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    provisoire = destination.with_name(destination.name + ".partiel")
    with urllib.request.urlopen(urllib.request.Request(adresse, data=corps, headers={"User-Agent": "Monde-ETDEL"}), timeout=600) as reponse, provisoire.open("wb") as f:
        shutil.copyfileobj(reponse, f)
    # Une dalle refusée arrive en XML : une dalle d'altitudes a une taille fixe, une image commence par FF D8.
    if destination.suffix == ".bil":
        assert provisoire.stat().st_size == 4 * DALLE_PX**2, f"{destination.name} : {provisoire.read_bytes()[:300]!r}"
    if destination.suffix == ".jpg":
        assert provisoire.read_bytes()[:2] == b"\xff\xd8", f"{destination.name} : {provisoire.read_bytes()[:300]!r}"
    provisoire.replace(destination)


def georeferencer(dalle: Path, pas: float) -> None:
    """Écrit le .hdr (altitudes) ou le .jgw (image) qui rend la dalle lisible par GDAL, en Lambert-93."""
    x0, y0 = (int(v) for v in dalle.stem.split("_"))
    ouest, nord = x0 + pas / 2, y0 + DALLE_PX * pas - pas / 2  # centre du pixel nord-ouest
    if dalle.suffix == ".bil":
        dalle.with_suffix(".hdr").write_text(f"BYTEORDER I\nLAYOUT BIL\nNROWS {DALLE_PX}\nNCOLS {DALLE_PX}\nNBANDS 1\nNBITS 32\nPIXELTYPE FLOAT\n"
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
                obtenir(adresse, destination, corps)
                if ligne[1] == "wms":
                    georeferencer(destination, ligne[3]["pas"])
                if destination.suffix == ".7z":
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

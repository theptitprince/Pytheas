# ETDEL © 2026 — relief source d'une zone : MNT et MNS du LiDAR HD de l'IGN, téléchargés une fois
"""Sources du relief d'une zone (docs/30_monde.md, § 7.8.1, étape 2), sur la boîte [relief] de sa fiche :

    python -m outils.monde_s57.telecharger_lidar le_havre
    python -m outils.monde_s57.telecharger_lidar port_2000 nord   # extension [relief].extensions.nord de la fiche

Accord permanent d'ETDEL pour le LiDAR HD de l'IGN sur les zones, sans compte ni connexion (docs/90_organisation.md,
§ 14.6). Service WMS raster de la Géoplateforme, Licence Ouverte 2.0. Les fichiers vont dans le dossier
[sources].relief de la fiche, sous sources/ (non versionné), avec leur source.toml au format des autres extraits IGN :
flottants 32 bits petit-boutistes, altitudes NGF-IGN69, −99999 sans donnée, lignes du Nord au Sud, boîte en WGS84.
Un extrait déjà là n'est pas retéléchargé : une boîte de plus ([relief].extensions.<nom>, terres ajoutées au contour)
vient dans le même dossier, ses dalles en tête de source.toml, si bien que celles d'origine l'emportent là où elles
couvrent (squelette.mosaique : la dernière dalle qui a une donnée fait foi) et que rien n'y change. L'inscription au
registre (§ 7.4.3) revient à l'outil du registre.
"""

import datetime
import hashlib
import sys
import tomllib
import urllib.parse
import urllib.request

import numpy as np

from outils.chemins import CONFIG, SOURCES
from pytheas.commun import geo

SERVICE = "https://data.geopf.fr/wms-r"   # IGN, services de diffusion de la Géoplateforme
COUCHES = {"mnt": "IGNF_LIDAR-HD_MNT_ELEVATION.ELEVATIONGRIDCOVERAGE.LAMB93",
           "mns": "IGNF_LIDAR-HD_MNS_ELEVATION.ELEVATIONGRIDCOVERAGE.LAMB93"}


def main() -> None:
    zone, extension = sys.argv[1], (sys.argv[2:] or [None])[0]
    fiche = tomllib.loads((CONFIG / "zones" / f"{zone}.toml").read_text(encoding="utf-8"))
    dossier, pas = SOURCES / fiche["sources"]["relief"], fiche["relief"]["pas_m"]
    x0, y0, x1, y1 = fiche["relief"]["extensions"][extension] if extension else fiche["relief"]["boite"]
    racine = f"{zone}_{extension}" if extension else zone
    if (dossier / "source.toml").exists() and (not extension or (dossier / "mnt" / f"{racine}.bil").exists()
                                               or (dossier / "mnt" / f"{racine}_1.bil").exists()):
        sys.exit(f"Déjà téléchargé : {dossier}" + (f" ({racine})" if extension else ""))
    n = -(-round((x1 - x0) / pas) // 5000)   # bandes Ouest-Est : le service rend 5 010 pixels au plus (MaxWidth)
    fichiers = []
    for k, genre, couche in ((k, *gc) for k in range(n) for gc in COUCHES.items()):
        xa, xb, nom = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n, racine if n == 1 else f"{racine}_{k + 1}"
        lat, lon = geo.monde_vers_geo(np.array([xa, xa, xb, xb]), np.array([y0, y1, y0, y1]))
        boite = [float(lat.min()), float(lon.min()), float(lat.max()), float(lon.max())]   # Sud, Ouest, Nord, Est
        largeur, hauteur = round((xb - xa) / pas), round((y1 - y0) / pas)
        requete = {"SERVICE": "WMS", "VERSION": "1.3.0", "REQUEST": "GetMap", "LAYERS": couche, "STYLES": "",
                   "CRS": "EPSG:4326", "BBOX": ",".join(map(repr, boite)), "WIDTH": largeur, "HEIGHT": hauteur,
                   "FORMAT": "image/x-bil;bits=32"}
        with urllib.request.urlopen(f"{SERVICE}?{urllib.parse.urlencode(requete)}", timeout=300) as reponse:
            octets = reponse.read()
        if len(octets) != 4 * largeur * hauteur:   # une erreur du service arrive en XML
            sys.exit(f"{couche} : réponse inattendue, {octets[:300]!r}")
        (dossier / genre).mkdir(parents=True, exist_ok=True)
        (dossier / genre / f"{nom}.bil").write_bytes(octets)
        fichiers.append(f'    {{ nom = "{genre}/{nom}.bil", taille = {len(octets)}, sha256 = '
                        f'"{hashlib.sha256(octets).hexdigest()}", boite = {boite}, crs = "EPSG:4326", '
                        f'genre = "altitude_ign69_f32", hauteur = {hauteur}, largeur = {largeur}, '
                        f'couche = "{couche}" }},')
        print(f"{genre}/{nom} : {len(octets)} octets")
    if extension:   # en tête de la liste : les dalles d'origine, après elles, l'emportent là où elles couvrent
        texte = (dossier / "source.toml").read_text(encoding="utf-8")
        assert texte.count("fichiers = [\n") == 1, "source.toml : liste des fichiers introuvable"
        (dossier / "source.toml").write_text(texte.replace("fichiers = [\n", "\n".join([
            "fichiers = [", f"    # extension « {extension} » ({[x0, y0, x1, y1]} en Lambert Manche), téléchargée le "
            f"{datetime.date.today().isoformat()}", *fichiers, ""]), 1), encoding="utf-8")
        return
    (dossier / "source.toml").write_text("\n".join([
        f"# ETDEL © 2026 — IGN — LiDAR HD, MNT et MNS, extrait figé des terres de la zone « {zone} »",
        'titre = "IGN — LiDAR HD, modèles numériques de terrain et de surface, extraits de la Géoplateforme"',
        'auteur = "Institut national de l\'information géographique et forestière (IGN)"',
        f'lien = "{SERVICE}"', 'licence = "Licence Ouverte 2.0 (Etalab)"',
        'attribution = "IGN — LiDAR HD (Licence Ouverte 2.0)"', f'zone = "{zone}"',
        f'date_telechargement = "{datetime.date.today().isoformat()}"',
        'script = "python -m outils.monde_s57.telecharger_lidar"',
        f"# Flottants 32 bits petit-boutistes, altitudes IGN69, lignes du nord au sud ; pas demandé {pas} m",
        "fichiers = [", *fichiers, "]", ""]), encoding="utf-8")


if __name__ == "__main__":
    main()

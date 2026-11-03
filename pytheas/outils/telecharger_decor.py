# ETDEL © 2026 — téléchargement unique des sources du décor 3D d'une zone (IGN, Environment Agency, Sentinel-2 cloudless)
"""Téléchargement des sources ouvertes du décor 3D (J11c), une fois par zone, hors de toute construction :

    python -m pytheas.outils.telecharger_decor --zone pas_de_calais [--donnees DOSSIER] [--parallele 4]

L'atelier de zones (`pytheas.outils.decor3d_zone`) ne télécharge jamais : il lit les fichiers rangés ici et vérifie
leur empreinte SHA-256 (extrait figé). Bibliothèque standard seulement (urllib) ; aucun compte, aucune clé, aucun
exécutable. Chaque source a son dossier `donnees/telechargements/<source>/` et son `source.toml` (titre, auteur, lien,
licence, date, taille, empreinte et emprise de chaque fichier) ; le catalogue en cours (`catalogue.json`) permet de
reprendre un téléchargement interrompu.

Sources (chacune vérifiée sans compte le 03/11/2026) :
- IGN, Géoplateforme (Licence Ouverte 2.0) : RGE ALTI (WMS-R, couche ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES, altitudes
  IGN69 en flottants de 32 bits petit-boutistes, −99999 en mer), BD ORTHO (WMS-R, ORTHOIMAGERY.ORTHOPHOTOS, JPEG),
  BD TOPO (WFS 2.0, GeoJSON : bâtiments, constructions ponctuelles, réservoirs, pylônes, tronçons de route et de voie
  ferrée hors sol, surfaces hydrographiques) ; images WMS de 5 010 pixels au plus (GetCapabilities, MaxWidth) ;
- Environment Agency (Open Government Licence v3.0) : LiDAR Composite DTM et DSM (premier retour) à 1 m, WCS 2.0.1,
  sous-échantillonnés par le serveur (SCALEFACTOR, extension « scaling » de WCS 2.0), altitudes ODN, OSGB36 (EPSG:27700) ;
- EOX IT Services, Sentinel-2 cloudless 2024 (CC BY-NC-SA 4.0 ; contient des données Copernicus Sentinel modifiées) :
  WMS, couleurs du côté anglais (aucune orthophoto ouverte sans compte trouvée pour l'Angleterre) et du lointain.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime
import hashlib
import http.client
import json
import math
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np

URL_WMS_IGN = "https://data.geopf.fr/wms-r/wms"
URL_WFS_IGN = "https://data.geopf.fr/wfs/ows"
URL_WCS_EA_DTM = "https://environment.data.gov.uk/spatialdata/lidar-composite-digital-terrain-model-dtm-1m/wcs"
URL_WCS_EA_DSM = ("https://environment.data.gov.uk/spatialdata/lidar-composite-digital-surface-model-first-return-"
                  "dsm-1m/wcs")
COUVERTURE_EA_DTM = "13787b9a-26a4-4775-8523-806d13af58fc__Lidar_Composite_Elevation_DTM_1m"
COUVERTURE_EA_DSM = "df4e3ec3-315e-48aa-aaaf-b5ae74d7b2bb__Lidar_Composite_Elevation_FZ_DSM_1m"
URL_WMS_EOX = "https://tiles.maps.eox.at/wms"
COUCHE_EOX = "s2cloudless-2024"
TAILLE_MAX_WMS = 5010            # pixels (GetCapabilities de la Géoplateforme, MaxWidth et MaxHeight)
PAGE_WFS = 5000                  # objets par page WFS
METRES_PAR_DEGRE = 111320.0      # longueur d'un degré de latitude, ordre de grandeur pour dimensionner les images
MARGE_TUILE = 40.0               # m : marge autour d'une tuile (bord du maillage, bâtiments à cheval)
NODATA_IGN = -99999.0
PAS_EA_GROSSIER = 50.0           # m : relief grossier du côté anglais (SCALEFACTOR 0,02 du DTM à 1 m)
# Couches de la BD TOPO téléchargées par tuile ; filtre CQL (GeoServer) : seuls les tronçons hors sol (ponts, viaducs).
COUCHES_BDTOPO = {
    "batiment": None,
    "construction_ponctuelle": None,
    "reservoir": None,
    "pylone": None,
    "troncon_de_route": "position_par_rapport_au_sol<>'0'",
    "troncon_de_voie_ferree": "position_par_rapport_au_sol<>'0'",
}

SOURCES = {
    "ign": {
        "titre": "IGN — RGE ALTI (MNT), BD ORTHO (orthophotographies) et BD TOPO (bâtiments, constructions, ouvrages), "
                 "extraits de la Géoplateforme pour le décor 3D",
        "auteur": "Institut national de l'information géographique et forestière (IGN)",
        "lien": "https://geoservices.ign.fr/services-geoplateforme-diffusion",
        "licence": "Licence Ouverte 2.0 (Etalab)",
        "attribution": "IGN — RGE ALTI, BD ORTHO, BD TOPO (Licence Ouverte 2.0)",
    },
    "ea": {
        "titre": "Environment Agency — LiDAR Composite DTM et DSM (premier retour) 1 m, WCS, sous-échantillonnés",
        "auteur": "Environment Agency (Angleterre)",
        "lien": "https://environment.data.gov.uk/dataset/13787b9a-26a4-4775-8523-806d13af58fc",
        "licence": "Open Government Licence v3.0",
        "attribution": "© Environment Agency copyright and/or database right 2026 (Open Government Licence v3.0)",
    },
    "eox": {
        "titre": "Sentinel-2 cloudless 2024 (mosaïque sans nuages, 10 m)",
        "auteur": "EOX IT Services GmbH ; contient des données Copernicus Sentinel modifiées (2024)",
        "lien": "https://s2maps.eu",
        "licence": "CC BY-NC-SA 4.0",
        "attribution": "Sentinel-2 cloudless — https://s2maps.eu by EOX IT Services GmbH (Contains modified Copernicus "
                       "Sentinel data 2024), CC BY-NC-SA 4.0",
    },
}


class ErreurTelechargement(RuntimeError):
    pass


def sha256_octets(octets: bytes) -> str:
    return hashlib.sha256(octets).hexdigest()


def _obtenir(url: str, essais: int = 4, delai: float = 180.0) -> bytes:
    """Contenu d'une URL (GET) ; nouvel essai après une panne réseau ou une erreur 5xx."""
    derniere = None
    for k in range(essais):
        try:
            requete = urllib.request.Request(url, headers={"User-Agent": "Pytheas-atelier-de-zones/0.21"})
            with urllib.request.urlopen(requete, timeout=delai) as reponse:
                octets = reponse.read()
                genre = reponse.headers.get("Content-Type", "")
            if "xml" in genre and b"Exception" in octets[:2000]:
                raise ErreurTelechargement(f"exception du service : {octets[:400]!r}")
            return octets
        except urllib.error.HTTPError as panne:
            derniere = panne
            if panne.code < 500 and panne.code != 429:
                raise ErreurTelechargement(f"{url} : HTTP {panne.code}") from panne
        except (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException) as panne:
            derniere = panne
        time.sleep(2.0 * (k + 1) ** 2)
    raise ErreurTelechargement(f"{url} : {derniere}")


# --- Emprises ---------------------------------------------------------------------------------------------------
def boite_wgs84(plan, n0: float, n1: float, e0: float, e1: float, marge: float = 0.0) -> tuple[float, float, float, float]:
    """(lat_min, lon_min, lat_max, lon_max) qui contient le rectangle du plan [n0, n1] × [e0, e1] élargi de `marge`."""
    n = np.array([n0 - marge, n0 - marge, n1 + marge, n1 + marge, n0 - marge, n1 + marge, 0.5 * (n0 + n1) - marge,
                  0.5 * (n0 + n1) + marge], dtype=float)
    e = np.array([e0 - marge, e1 + marge, e0 - marge, e1 + marge, 0.5 * (e0 + e1), 0.5 * (e0 + e1), e0 - marge,
                  e1 + marge], dtype=float)
    lat, lon = plan.vers_wgs84(n, e)
    return float(lat.min()), float(lon.min()), float(lat.max()), float(lon.max())


def dimensions_image(boite: tuple[float, float, float, float], pas_m: float) -> tuple[int, int]:
    """Largeur et hauteur (pixels) d'une image de la boîte au pas voulu (m), bornées par TAILLE_MAX_WMS."""
    lat0, lon0, lat1, lon1 = boite
    hauteur = (lat1 - lat0) * METRES_PAR_DEGRE / pas_m
    largeur = (lon1 - lon0) * METRES_PAR_DEGRE * math.cos(math.radians(0.5 * (lat0 + lat1))) / pas_m
    return max(2, min(TAILLE_MAX_WMS, int(math.ceil(largeur)))), max(2, min(TAILLE_MAX_WMS, int(math.ceil(hauteur))))


def url_wms_ign(couche: str, boite, largeur: int, hauteur: int, format_image: str) -> str:
    lat0, lon0, lat1, lon1 = boite
    parametres = {"SERVICE": "WMS", "VERSION": "1.3.0", "REQUEST": "GetMap", "LAYERS": couche, "STYLES": "",
                  "CRS": "EPSG:4326", "BBOX": f"{lat0:.7f},{lon0:.7f},{lat1:.7f},{lon1:.7f}", "WIDTH": str(largeur),
                  "HEIGHT": str(hauteur), "FORMAT": format_image}
    return URL_WMS_IGN + "?" + urllib.parse.urlencode(parametres, safe=",:;=/")


def url_wms_eox(boite, largeur: int, hauteur: int) -> str:
    lat0, lon0, lat1, lon1 = boite
    parametres = {"SERVICE": "WMS", "VERSION": "1.1.1", "REQUEST": "GetMap", "LAYERS": COUCHE_EOX, "STYLES": "",
                  "SRS": "EPSG:4326", "BBOX": f"{lon0:.7f},{lat0:.7f},{lon1:.7f},{lat1:.7f}", "WIDTH": str(largeur),
                  "HEIGHT": str(hauteur), "FORMAT": "image/jpeg"}
    return URL_WMS_EOX + "?" + urllib.parse.urlencode(parametres, safe=",:")


def url_wcs_ea(modele: str, e0: float, e1: float, n0: float, n1: float, facteur: float) -> str:
    base, couverture = (URL_WCS_EA_DTM, COUVERTURE_EA_DTM) if modele == "dtm" else (URL_WCS_EA_DSM, COUVERTURE_EA_DSM)
    return (f"{base}?service=WCS&version=2.0.1&request=GetCoverage&CoverageId={couverture}&format=image/tiff"
            f"&subset=E({e0:.0f},{e1:.0f})&subset=N({n0:.0f},{n1:.0f})&SCALEFACTOR={facteur:g}")


def wfs_ign(couche: str, boite, filtre: str | None) -> list[dict]:
    """Objets GeoJSON d'une couche de la BD TOPO dans une boîte (lat, lon), toutes pages réunies."""
    lat0, lon0, lat1, lon1 = boite
    objets: list[dict] = []
    debut = 0
    while True:
        parametres = {"SERVICE": "WFS", "VERSION": "2.0.0", "REQUEST": "GetFeature", "TYPENAMES": f"BDTOPO_V3:{couche}",
                      "OUTPUTFORMAT": "application/json", "COUNT": str(PAGE_WFS), "STARTINDEX": str(debut)}
        if filtre:
            parametres["CQL_FILTER"] = (f"{filtre} AND BBOX(geometrie,{lat0:.7f},{lon0:.7f},{lat1:.7f},{lon1:.7f},"
                                        f"'urn:ogc:def:crs:EPSG::4326')")
        else:
            parametres["BBOX"] = f"{lat0:.7f},{lon0:.7f},{lat1:.7f},{lon1:.7f},urn:ogc:def:crs:EPSG::4326"
        page = json.loads(_obtenir(URL_WFS_IGN + "?" + urllib.parse.urlencode(parametres, safe=",:'")).decode("utf-8"))
        recus = page.get("features", [])
        objets += recus
        if len(recus) < PAGE_WFS:
            return objets
        debut += PAGE_WFS


# --- Catalogue d'une source -----------------------------------------------------------------------------------------
class Catalogue:
    """Fichiers téléchargés d'une source (catalogue.json) : nom → {taille, sha256, métadonnées}."""

    def __init__(self, dossier: Path, genre: str):
        self.dossier = dossier
        self.genre = genre
        self.dossier.mkdir(parents=True, exist_ok=True)
        self.chemin = dossier / "catalogue.json"
        self.fichiers: dict[str, dict] = {}
        if self.chemin.is_file():
            self.fichiers = json.loads(self.chemin.read_text(encoding="utf-8"))
        self._verrou = threading.Lock()

    def a(self, nom: str) -> bool:
        entree = self.fichiers.get(nom)
        return entree is not None and (self.dossier / nom).is_file() and (self.dossier / nom).stat().st_size == \
            entree["taille"]

    def adopter(self, nom: str, valide, **meta) -> bool:
        """Reprise : fichier déjà sur le disque (téléchargement interrompu avant l'écriture du catalogue) gardé s'il est
        complet (`valide(octets)`), avec son empreinte ; rend vrai s'il est gardé."""
        chemin = self.dossier / nom
        if self.a(nom):
            return True
        if not chemin.is_file():
            return False
        octets = chemin.read_bytes()
        try:
            ok = bool(valide(octets))
        except (ValueError, UnicodeDecodeError):
            ok = False
        if not ok:
            return False
        with self._verrou:
            self.fichiers[nom] = {"taille": len(octets), "sha256": sha256_octets(octets), **meta}
        return True

    def ranger(self, nom: str, octets: bytes, **meta) -> None:
        chemin = self.dossier / nom
        chemin.parent.mkdir(parents=True, exist_ok=True)
        chemin.write_bytes(octets)
        with self._verrou:
            self.fichiers[nom] = {"taille": len(octets), "sha256": sha256_octets(octets), **meta}

    def enregistrer(self) -> None:
        with self._verrou:
            texte = json.dumps(self.fichiers, ensure_ascii=False, indent=0, sort_keys=True)
        self.chemin.write_text(texte, encoding="utf-8", newline="\n")

    def ecrire_source(self, zone: str, remarques: list[str]) -> None:
        source = SOURCES[self.genre]
        total = sum(f["taille"] for f in self.fichiers.values())
        nombre = sum(1 for f in self.fichiers.values() if f.get("taille"))
        lignes = [f"# ETDEL © 2026 — {source['titre']} ; zone « {zone} », extrait figé (python -m "
                  f"pytheas.outils.telecharger_decor --zone {zone})"]
        for cle in ("titre", "auteur", "lien", "licence", "attribution"):
            lignes.append(f"{cle} = {json.dumps(source[cle], ensure_ascii=False)}")
        lignes.append(f"zone = {json.dumps(zone)}")
        lignes.append(f'date_telechargement = "{datetime.date.today().isoformat()}"')
        lignes.append(f"taille = {total}")
        lignes.append(f"nombre_fichiers = {nombre}")
        for remarque in remarques:
            lignes.append(f"# {remarque}")
        lignes.append("fichiers = [")
        for nom in sorted(self.fichiers):
            f = self.fichiers[nom]
            if not f.get("taille"):
                continue
            morceaux = [f"nom = {json.dumps(nom)}", f"taille = {f['taille']}", f"sha256 = \"{f['sha256']}\""]
            for cle in sorted(k for k in f if k not in ("taille", "sha256")):
                valeur = f[cle]
                if isinstance(valeur, (list, tuple)):
                    morceaux.append(f"{cle} = [{', '.join(repr(float(v)) for v in valeur)}]")
                elif isinstance(valeur, bool):
                    morceaux.append(f"{cle} = {'true' if valeur else 'false'}")
                elif isinstance(valeur, (int, float)):
                    morceaux.append(f"{cle} = {valeur!r}")
                else:
                    morceaux.append(f"{cle} = {json.dumps(str(valeur), ensure_ascii=False)}")
            lignes.append("    { " + ", ".join(morceaux) + " },")
        lignes.append("]")
        (self.dossier / "source.toml").write_text("\n".join(lignes) + "\n", encoding="utf-8", newline="\n")


# --- Téléchargement d'une zone --------------------------------------------------------------------------------------
def telecharger(chemin_zone: Path, donnees: Path, journal=print, parallele: int = 4, limite_tuiles: int | None = None) -> dict:
    """Télécharge les sources du décor de la zone ; rend un résumé {source: (fichiers, octets)}."""
    import tomllib

    from pytheas.commun.geo import PlanCalcul
    from pytheas.outils import decor3d_zone as dz

    brut = tomllib.loads(Path(chemin_zone).read_text(encoding="utf-8"))
    zone = Path(chemin_zone).absolute().parent.name
    p = dz.parametres(brut, zone)
    plan = PlanCalcul(float(brut["centre"]["lat"]), float(brut["centre"]["lon"]))
    emprise = brut["emprise"]
    cat_ign = Catalogue(donnees / p["source_ign"], "ign")
    cat_eox = Catalogue(donnees / p["source_eox"], "eox")
    angleterre = dz.touche_angleterre(plan, emprise)
    cat_ea = Catalogue(donnees / p["source_ea"], "ea") if angleterre else None

    # 1. Relief grossier de toute l'emprise (choix des tuiles, lointain) et couleurs du lointain.
    boite = boite_wgs84(plan, emprise["n_min"], emprise["n_max"], emprise["e_min"], emprise["e_max"], 500.0)
    if not cat_ign.a("mnt/grossier.bil"):
        largeur, hauteur = dimensions_image(boite, p["pas_grossier"])
        journal(f"IGN : relief grossier {largeur} × {hauteur}")
        octets = _obtenir(url_wms_ign("ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES", boite, largeur, hauteur,
                                      "image/x-bil;bits=32"))
        cat_ign.ranger("mnt/grossier.bil", octets, boite=list(boite), largeur=largeur, hauteur=hauteur,
                       crs="EPSG:4326", genre="altitude_ign69_f32")
    if not cat_eox.a("grossier.jpg"):
        largeur, hauteur = dimensions_image(boite, p["pas_grossier"])
        journal(f"Sentinel-2 cloudless : couleurs du lointain {largeur} × {hauteur}")
        cat_eox.ranger("grossier.jpg", _obtenir(url_wms_eox(boite, largeur, hauteur)), boite=list(boite),
                       largeur=largeur, hauteur=hauteur, crs="EPSG:4326", genre="couleurs")
    if angleterre:
        _ea_grossier(cat_ea, plan, emprise, p, journal)
    cat_ign.enregistrer()
    cat_eox.enregistrer()
    # 2. Surfaces hydrographiques de l'emprise (estuaires, fleuves, bassins) : choix des tuiles et découpe du terrain.
    if not cat_ign.a("bdtopo/surface_hydrographique.json"):
        journal("IGN : surfaces hydrographiques de l'emprise (BD TOPO)")
        objets = []
        lat0, lon0, lat1, lon1 = boite
        for k in range(4):                       # quatre bandes de longitude (pages plus courtes)
            sous = (lat0, lon0 + k * (lon1 - lon0) / 4, lat1, lon0 + (k + 1) * (lon1 - lon0) / 4)
            objets += wfs_ign("surface_hydrographique", sous, None)
        uniques = {o.get("id"): o for o in objets}
        octets = json.dumps({"type": "FeatureCollection", "features": list(uniques.values())},
                            ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        cat_ign.ranger("bdtopo/surface_hydrographique.json", octets, boite=list(boite), crs="EPSG:4326",
                       genre="geojson", objets=len(uniques))
        cat_ign.enregistrer()
    # 3. Choix des tuiles (terres vues de la mer).
    grossier = dz.Grossier.lire(donnees, p, verifier=False)
    tuiles = dz.choisir_tuiles(brut, p, plan, grossier, journal)
    if limite_tuiles is not None:
        tuiles = tuiles[:limite_tuiles]
    journal(f"{len(tuiles)} tuiles à télécharger ({sum(1 for t in tuiles if t['pays'] == 'fr')} en France, "
            f"{sum(1 for t in tuiles if t['pays'] == 'gb')} en Angleterre)")
    taches = []
    for t in tuiles:
        n0 = emprise["n_min"] + t["i"] * p["taille_tuile"]
        e0 = emprise["e_min"] + t["j"] * p["taille_tuile"]
        b = boite_wgs84(plan, n0, n0 + p["taille_tuile"], e0, e0 + p["taille_tuile"], MARGE_TUILE)
        nom = f"{t['i']}_{t['j']}"
        if t["pays"] == "fr":
            taches.append((_tuile_ign, (cat_ign, nom, b, p)))
        else:
            taches.append((_tuile_ea, (cat_ea, cat_eox, nom, b, p)))
    fait = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=parallele) as pool:
        futurs = [pool.submit(f, *args) for f, args in taches]
        for futur in concurrent.futures.as_completed(futurs):
            try:
                futur.result()
            except Exception as panne:          # toute panne d'une tuile (réseau, réponse illisible) : tuile suivante
                journal(f"  échec : {type(panne).__name__} : {panne}")
            fait += 1
            if fait % 10 == 0 or fait == len(futurs):
                journal(f"  {fait}/{len(futurs)} tuiles")
                cat_ign.enregistrer()
                cat_eox.enregistrer()
                if cat_ea is not None:
                    cat_ea.enregistrer()
    (cat_ign.dossier / "tuiles.json").write_text(json.dumps({"emprise": emprise, "taille_tuile": p["taille_tuile"],
                                                            "tuiles": tuiles}, indent=0), encoding="utf-8",
                                                newline="\n")
    resume = {}
    remarques = {"ign": ["Altitudes IGN69 (RGE ALTI), −99999 en mer ; BD ORTHO en JPEG ; BD TOPO en GeoJSON (lon, lat, z)"],
                 "ea": ["Altitudes ODN, OSGB36 (EPSG:27700) ; SCALEFACTOR 0,5 (pas de 2 m) par tuile, 0,02 en grossier"],
                 "eox": ["Couleurs Sentinel-2 cloudless 2024 (10 m), JPEG, EPSG:4326"]}
    for cat in (cat_ign, cat_eox, cat_ea):
        if cat is None:
            continue
        cat.enregistrer()
        cat.ecrire_source(zone, remarques[cat.genre])
        resume[cat.dossier.name] = (len(cat.fichiers), sum(f["taille"] for f in cat.fichiers.values()))
    for nom, (nombre, octets) in resume.items():
        journal(f"{nom} : {nombre} fichiers, {octets / 1e6:.1f} Mo")
    return resume


def _ea_grossier(cat_ea: Catalogue, plan, emprise: dict, p: dict, journal) -> None:
    """Relief grossier du côté anglais (DTM de l'EA à 50 m) par carrés de 10 km de la grille britannique."""
    from pytheas.outils.decor3d_zone import osgb_depuis_wgs84
    boite = boite_wgs84(plan, emprise["n_min"], emprise["n_max"], emprise["e_min"], emprise["e_max"], 500.0)
    # Côte anglaise seulement (au nord de 50,9° N, à l'ouest de 1,8° E : Kent) ; ESTIME, choix de l'emprise.
    lat_min = max(boite[0], 50.9)
    lon_max = min(boite[3], 1.8)
    lat = np.array([lat_min, lat_min, boite[2], boite[2]])
    lon = np.array([boite[1], lon_max, boite[1], lon_max])
    est, nord = osgb_depuis_wgs84(lat, lon)
    pas_carre = 10000.0
    for e0 in np.arange(math.floor(est.min() / pas_carre) * pas_carre, est.max(), pas_carre):
        for n0 in np.arange(math.floor(nord.min() / pas_carre) * pas_carre, nord.max(), pas_carre):
            nom = f"grossier/{int(e0)}_{int(n0)}.tif"
            if cat_ea.a(nom) or nom in cat_ea.fichiers:
                continue
            try:
                octets = _obtenir(url_wcs_ea("dtm", e0, e0 + pas_carre, n0, n0 + pas_carre, 1.0 / PAS_EA_GROSSIER), essais=2)
            except ErreurTelechargement as panne:
                journal(f"EA : {nom} non obtenu ({panne}) : hors de la couverture")
                cat_ea.fichiers[nom] = {"taille": 0, "sha256": "", "vide": True}
                continue
            if octets[:2] not in (b"II", b"MM"):
                cat_ea.fichiers[nom] = {"taille": 0, "sha256": "", "vide": True}
                continue
            cat_ea.ranger(nom, octets, osgb=[float(e0), float(n0), float(e0 + pas_carre), float(n0 + pas_carre)],
                          crs="EPSG:27700", genre="altitude_odn_f32")
    journal(f"EA : relief grossier, {sum(1 for n in cat_ea.fichiers if n.startswith('grossier/'))} carrés de 10 km")
    cat_ea.enregistrer()


def _jpeg_complet(octets: bytes) -> bool:
    return octets[:2] == bytes([0xFF, 0xD8]) and octets.rstrip(bytes([0]))[-2:] == bytes([0xFF, 0xD9])


def _json_complet(octets: bytes) -> bool:
    return isinstance(json.loads(octets.decode("utf-8")).get("features"), list)


def _tiff_complet(octets: bytes) -> bool:
    return octets[:2] in (b"II", b"MM") and len(octets) > 1000


def _tuile_ign(cat: Catalogue, nom: str, boite, p: dict) -> None:
    largeur, hauteur = dimensions_image(boite, p["pas_mnt"])
    meta_mnt = {"boite": list(boite), "largeur": largeur, "hauteur": hauteur, "crs": "EPSG:4326"}
    taille_bil = 4 * largeur * hauteur
    cat.adopter(f"mnt/{nom}.bil", lambda o: len(o) == taille_bil, genre="altitude_ign69_f32", **meta_mnt)
    cat.adopter(f"mns/{nom}.bil", lambda o: len(o) == taille_bil, genre="altitude_surface_ign69_f32", **meta_mnt)
    lo, ho = dimensions_image(boite, p["pas_ortho"])
    cat.adopter(f"ortho/{nom}.jpg", _jpeg_complet, boite=list(boite), largeur=lo, hauteur=ho, crs="EPSG:4326",
                genre="orthophoto")
    for couche in COUCHES_BDTOPO:
        cat.adopter(f"bdtopo/{couche}/{nom}.json", _json_complet, boite=list(boite), crs="EPSG:4326",
                    genre="geojson")
    if not cat.a(f"mnt/{nom}.bil"):
        largeur, hauteur = dimensions_image(boite, p["pas_mnt"])
        octets = _obtenir(url_wms_ign("ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES", boite, largeur, hauteur,
                                      "image/x-bil;bits=32"))
        if len(octets) != 4 * largeur * hauteur:
            raise ErreurTelechargement(f"MNT {nom} : {len(octets)} octets au lieu de {4 * largeur * hauteur}")
        cat.ranger(f"mnt/{nom}.bil", octets, boite=list(boite), largeur=largeur, hauteur=hauteur, crs="EPSG:4326",
                   genre="altitude_ign69_f32")
    if not cat.a(f"mns/{nom}.bil"):            # modèle numérique de surface (recalage des scènes MSFS)
        largeur, hauteur = dimensions_image(boite, p["pas_mnt"])
        octets = _obtenir(url_wms_ign("ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES.MNS", boite, largeur, hauteur,
                                      "image/x-bil;bits=32"))
        if len(octets) == 4 * largeur * hauteur:
            cat.ranger(f"mns/{nom}.bil", octets, boite=list(boite), largeur=largeur, hauteur=hauteur,
                       crs="EPSG:4326", genre="altitude_surface_ign69_f32")
    if not cat.a(f"ortho/{nom}.jpg"):
        largeur, hauteur = dimensions_image(boite, p["pas_ortho"])
        octets = _obtenir(url_wms_ign("ORTHOIMAGERY.ORTHOPHOTOS", boite, largeur, hauteur, "image/jpeg"))
        if octets[:2] != b"\xff\xd8":
            raise ErreurTelechargement(f"orthophoto {nom} : réponse inattendue")
        cat.ranger(f"ortho/{nom}.jpg", octets, boite=list(boite), largeur=largeur, hauteur=hauteur, crs="EPSG:4326",
                   genre="orthophoto")
    for couche, filtre in COUCHES_BDTOPO.items():
        fichier = f"bdtopo/{couche}/{nom}.json"
        if cat.a(fichier):
            continue
        try:
            objets = wfs_ign(couche, boite, filtre)
        except json.JSONDecodeError as panne:
            raise ErreurTelechargement(f"BD TOPO {couche} {nom} : réponse illisible ({panne})") from panne
        octets = json.dumps({"type": "FeatureCollection", "features": objets}, ensure_ascii=False,
                            separators=(",", ":")).encode("utf-8")
        cat.ranger(fichier, octets, boite=list(boite), crs="EPSG:4326", genre="geojson", objets=len(objets))


def _tuile_ea(cat_ea: Catalogue, cat_eox: Catalogue, nom: str, boite, p: dict) -> None:
    from pytheas.outils.decor3d_zone import osgb_depuis_wgs84
    lat = np.array([boite[0], boite[0], boite[2], boite[2]])
    lon = np.array([boite[1], boite[3], boite[1], boite[3]])
    est, nord = osgb_depuis_wgs84(lat, lon)
    pas = p["pas_ea"]
    e0, e1 = math.floor(est.min() / pas) * pas, math.ceil(est.max() / pas) * pas
    n0, n1 = math.floor(nord.min() / pas) * pas, math.ceil(nord.max() / pas) * pas
    for modele in ("dtm", "dsm"):
        cat_ea.adopter(f"{modele}/{nom}.tif", _tiff_complet, osgb=[float(e0), float(n0), float(e1), float(n1)],
                       crs="EPSG:27700", genre=f"altitude_odn_f32_{modele}")
    le, he = dimensions_image(boite, p["pas_eox"])
    cat_eox.adopter(f"{nom}.jpg", _jpeg_complet, boite=list(boite), largeur=le, hauteur=he, crs="EPSG:4326",
                    genre="couleurs")
    for modele in ("dtm", "dsm"):
        fichier = f"{modele}/{nom}.tif"
        if cat_ea.a(fichier):
            continue
        octets = _obtenir(url_wcs_ea(modele, e0, e1, n0, n1, 1.0 / pas))
        if octets[:2] not in (b"II", b"MM"):
            raise ErreurTelechargement(f"EA {modele} {nom} : réponse inattendue {octets[:120]!r}")
        cat_ea.ranger(fichier, octets, osgb=[float(e0), float(n0), float(e1), float(n1)], crs="EPSG:27700",
                      genre=f"altitude_odn_f32_{modele}")
    if not cat_eox.a(f"{nom}.jpg"):
        largeur, hauteur = dimensions_image(boite, p["pas_eox"])
        cat_eox.ranger(f"{nom}.jpg", _obtenir(url_wms_eox(boite, largeur, hauteur)), boite=list(boite),
                       largeur=largeur, hauteur=hauteur, crs="EPSG:4326", genre="couleurs")


def main(arguments: list[str] | None = None) -> int:
    from pytheas.commun.bibliotheque import chemin_zone
    from pytheas.commun.chemins import DOSSIER_TELECHARGEMENTS

    analyseur = argparse.ArgumentParser(prog="python -m pytheas.outils.telecharger_decor",
                                        description="Télécharge une fois les sources ouvertes du décor 3D d'une zone.")
    analyseur.add_argument("--zone", required=True, help="zone de la bibliothèque ou chemin de son zone.toml")
    analyseur.add_argument("--donnees", type=Path, default=DOSSIER_TELECHARGEMENTS)
    analyseur.add_argument("--parallele", type=int, default=4, help="requêtes simultanées (défaut 4)")
    analyseur.add_argument("--limite", type=int, default=None, help="nombre de tuiles au plus (essais)")
    args = analyseur.parse_args(arguments)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    chemin = Path(args.zone)
    if chemin.suffix != ".toml":
        chemin = chemin_zone(args.zone)
    try:
        telecharger(chemin, args.donnees, print, args.parallele, args.limite)
    except ErreurTelechargement as panne:
        print(f"Téléchargement du décor : {panne}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

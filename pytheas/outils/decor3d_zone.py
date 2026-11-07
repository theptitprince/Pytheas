# ETDEL © 2026 — atelier de zones, partie « decor » (J11c) : décor 3D réel en tuiles glTF (terrain, bâtiments, amers)
"""Partie « decor » du paquet d'une zone (spécification J11c § 2) :

    construire(brut, chemin_zone, paquet, donnees, journal) -> list[dict]

écrit `paquet/decor3d/` (index.json, lointain.glb, t/<i>_<j>_<niveau>.glb) depuis les sources figées téléchargées une
fois par `python -m pytheas.outils.telecharger_decor --zone <zone>` (jamais pendant une construction : chaque fichier
employé est vérifié par son SHA-256 dans le source.toml de sa source).

Tuiles carrées de `taille_tuile` m du plan de calcul (2 km), seulement sur les terres vues de la mer : bande de
`bande_m` m autour de l'eau (mer, estuaire, fleuve ; toute la Seine de l'emprise par ses surfaces hydrographiques).
Repère des .glb : X = e − e_c, Y = hauteur au-dessus du ZH de la zone, Z = −(n − n_c) (docs/00 § 4.7), relatif au
centre de la tuile ; le poste place la tuile en (e_c, −marée, −n_c). Aucune surface d'eau : le terrain s'arrête au bord
de l'eau par un mur vertical jusqu'à `fond` m sous le ZH (bord de la mer du MNT, quais, bassins), la mer du poste fait
le reste.

Niveaux de détail : niveau 0 (maillage au pas de `pas_niveau0`, orthophoto de `texture_niveau0` px, bâtiments complets,
amers), niveau 1 (pas de `pas_niveau1`, texture de `texture_niveau1` px, grands bâtiments simplifiés, amers), lointain
(toute l'emprise au pas de `pas_lointain`, couleurs par sommet, bâtiments hauts et amers, sans texture).

Références verticales (docs/00 § 4.7, spécification § 1) : hauteur au-dessus du ZH = altitude IGN69 − zh_ign69 ; côté
anglais, altitude ODN + `ecart_odn_ign69` − zh_ign69, avec ecart_odn_ign69 = H_IGN69 − H_ODN ≈ +0,39 m (ESTIME : écart
moyen déduit de deux décalages EPSG vers EVRF2019, non publié directement ; recoupé par le niveau moyen de la mer,
≈ +0,1 m ODN à Douvres et 4,03 − 3,459 = +0,57 m IGN69 à Calais, soit ≈ +0,47 m ; question à ETDEL).
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from pytheas.outils.decor3d_raster import GrilleGeo, dilater, lire_bil, lire_tiff_flottant, remplir

# Paramètres par défaut de la section [decor] de zone.toml (proposés à l'agent principal) ; tous ESTIME, choix de
# conception, sauf mention.
DEFAUTS = {
    "taille_tuile": 2000.0,          # m : 2 km, ~12 tuiles fines autour du navire (rayon de 4 km)
    "bande_m": 3000.0,               # m : terres gardées à moins de 3 km de l'eau (au-delà : le lointain)
    "pas_niveau0": 8.0,              # m : maillage fin (falaises, quais), ~63 000 sommets par tuile
    "pas_niveau1": 40.0,             # m
    "pas_lointain": 250.0,           # m
    "distance_niveau0": 4000.0,      # m : distance horizontale navire – centre de tuile jusqu'où le niveau 0 sert
    "distance_niveau1": 15000.0,     # m : au-delà, seul le lointain
    "texture_niveau0": 2048,         # px : orthophoto à ~1 m
    "texture_niveau1": 256,          # px : ~8 m
    "qualite_jpeg0": 85,
    "qualite_jpeg1": 80,
    "pas_mnt": 2.0,                  # m : MNT téléchargé (RGE ALTI, rééchantillonné par le service)
    "pas_ortho": 1.0,                # m : orthophoto téléchargée
    "pas_ea": 2.0,                   # m : DTM et DSM de l'EA (SCALEFACTOR 0,5)
    "pas_eox": 4.0,                  # m : image Sentinel-2 demandée (donnée à 10 m)
    "pas_grossier": 100.0,           # m : relief et couleurs de toute l'emprise
    "fond": -3.0,                    # m sous le ZH : pied des murs du bord de l'eau (sous les plus basses mers)
    "hauteur_batiment": 6.0,         # m : bâtiment sans hauteur publiée (deux niveaux)
    "hauteur_etage": 3.0,            # m : hauteur d'un étage (nombre d'étages publié sans hauteur)
    "ecart_odn_ign69": 0.39,         # m : H_IGN69 − H_ODN (voir l'en-tête)
    "aire_eau_choix_m2": 200000.0,   # surface hydrographique comptée comme eau pour le choix des tuiles
    "aire_eau_decoupe_m2": 2000.0,   # surface hydrographique découpée dans le terrain (bassins, darses)
    "marge_eau_m": 2.0,              # eau « de marée » : altitude sous PHMA + marge
    "seuil_estran": 1.0,             # m au ZH : hors des terres de la carte, terrain plus bas compté comme eau
    "phma_defaut": 8.0,              # m au-dessus du ZH si [verticale] phma manque
    "batiment_niveau1_aire_m2": 150.0,
    "batiment_niveau1_hauteur_m": 12.0,
    "batiment_lointain_hauteur_m": 25.0,
    "couleur_falaise": [0.80, 0.79, 0.74],   # craie (cap Blanc-Nez, Douvres, pays de Caux) : choix de rendu
}

ZONE_ANGLETERRE = (50.5, 1.8)        # lat min, lon max : l'emprise peut toucher l'Angleterre (Kent) — ESTIME


def parametres(brut: dict, zone: str) -> dict:
    p = dict(DEFAUTS)
    p.update(brut.get("decor", {}))
    p.setdefault("source_ign", f"ign_decor_{zone}")
    p.setdefault("source_ea", f"ea_lidar_{zone}")
    p.setdefault("source_eox", f"eox_s2cloudless_{zone}")
    verticale = brut.get("verticale", {})
    p["zh_ign69"] = float(verticale.get("zh_ign69", 0.0))
    p["phma"] = float(verticale.get("phma", p["phma_defaut"]))
    p["zone"] = zone
    return p


def touche_angleterre(plan, emprise: dict) -> bool:
    from pytheas.outils.telecharger_decor import boite_wgs84
    lat0, lon0, lat1, lon1 = boite_wgs84(plan, emprise["n_min"], emprise["n_max"], emprise["e_min"], emprise["e_max"])
    return lat1 > ZONE_ANGLETERRE[0] and lon0 < ZONE_ANGLETERRE[1]


_TRANSFO_OSGB = {}


def osgb_depuis_wgs84(lat, lon) -> tuple[np.ndarray, np.ndarray]:
    """(est, nord) OSGB36 / British National Grid (EPSG:27700) par pyproj ; WGS84 assimilé à ETRS89 (0,9 m en 2026) ;
    sans la grille OSTN15, PROJ applique une transformation de Helmert (quelques mètres d'écart, ESTIME)."""
    if "aller" not in _TRANSFO_OSGB:
        from pyproj import Transformer
        _TRANSFO_OSGB["aller"] = Transformer.from_crs("EPSG:4326", "EPSG:27700", always_xy=True)
    est, nord = _TRANSFO_OSGB["aller"].transform(np.asarray(lon, dtype=float), np.asarray(lat, dtype=float))
    return np.asarray(est), np.asarray(nord)


# --- Sources figées -------------------------------------------------------------------------------------------------
class Source:
    """Source téléchargée : catalogue (source.toml, sinon catalogue.json en cours) et lecture vérifiée des fichiers."""

    def __init__(self, dossier: Path, verifier: bool = True):
        import tomllib
        self.dossier = Path(dossier)
        self.verifier = verifier
        self.fichiers: dict[str, dict] = {}
        self.entete: dict = {}
        toml = self.dossier / "source.toml"
        if toml.is_file():
            self.entete = tomllib.loads(toml.read_text(encoding="utf-8"))
            self.fichiers = {f["nom"]: f for f in self.entete.get("fichiers", [])}
        elif (self.dossier / "catalogue.json").is_file():           # téléchargement en cours ou interrompu
            self.fichiers = json.loads((self.dossier / "catalogue.json").read_text(encoding="utf-8"))
        self.employes: set[str] = set()

    @property
    def existe(self) -> bool:
        return bool(self.fichiers)

    def a(self, nom: str) -> bool:
        f = self.fichiers.get(nom)
        return f is not None and f.get("taille", 0) > 0

    def meta(self, nom: str) -> dict:
        return self.fichiers[nom]

    def lire(self, nom: str) -> bytes:
        import hashlib
        f = self.fichiers.get(nom)
        if f is None:
            raise ErreurDecor(f"{self.dossier.name} : {nom} absent du catalogue")
        octets = (self.dossier / nom).read_bytes()
        if self.verifier and hashlib.sha256(octets).hexdigest() != f["sha256"]:
            raise ErreurDecor(f"{self.dossier.name} : {nom} modifié depuis son téléchargement (empreinte SHA-256) : "
                              f"l'extrait est figé")
        self.employes.add(nom)
        return octets


class ErreurDecor(ValueError):
    pass


class Grossier:
    """Relief grossier de toute l'emprise : IGN (France), EA (Angleterre), en hauteur au-dessus du ZH ; surfaces
    hydrographiques de la BD TOPO."""

    def __init__(self):
        self.ign: GrilleGeo | None = None
        self.ea: GrilleGeo | None = None      # en (est, nord) OSGB, altitudes ODN
        self.hydro: list[dict] = []
        self.couleurs: GrilleGeo | None = None

    @staticmethod
    def lire(donnees: Path, p: dict, verifier: bool = True) -> "Grossier":
        g = Grossier()
        ign = Source(Path(donnees) / p["source_ign"], verifier)
        if ign.a("mnt/grossier.bil"):
            m = ign.meta("mnt/grossier.bil")
            lat0, lon0, lat1, lon1 = m["boite"]
            g.ign = GrilleGeo.depuis_boite(lire_bil(ign.lire("mnt/grossier.bil"), m["largeur"], m["hauteur"]),
                                           lon0, lat0, lon1, lat1)
        if ign.a("bdtopo/surface_hydrographique.json"):
            g.hydro = json.loads(ign.lire("bdtopo/surface_hydrographique.json").decode("utf-8"))["features"]
        ea = Source(Path(donnees) / p["source_ea"], verifier)
        carres = [n for n in ea.fichiers if n.startswith("grossier/") and ea.a(n)]
        if carres:
            boites = np.array([ea.meta(n)["osgb"] for n in carres])
            e0, n0 = boites[:, 0].min(), boites[:, 1].min()
            e1, n1 = boites[:, 2].max(), boites[:, 3].max()
            pas = 50.0
            mosaique = np.full((int(round((n1 - n0) / pas)), int(round((e1 - e0) / pas))), np.nan, dtype=np.float32)
            for nom, b in zip(carres, boites):
                a = lire_tiff_flottant(ea.lire(nom))
                i0 = int(round((n1 - b[3]) / pas))
                j0 = int(round((b[0] - e0) / pas))
                mosaique[i0:i0 + a.shape[0], j0:j0 + a.shape[1]] = a[:mosaique.shape[0] - i0, :mosaique.shape[1] - j0]
            g.ea = GrilleGeo(mosaique, float(e0), float(n1), pas, pas)
        eox = Source(Path(donnees) / p["source_eox"], verifier)
        if eox.a("grossier.jpg"):
            from pytheas.outils.decor3d_raster import lire_jpeg
            m = eox.meta("grossier.jpg")
            lat0, lon0, lat1, lon1 = m["boite"]
            g.couleurs = GrilleGeo.depuis_boite(lire_jpeg(eox.lire("grossier.jpg")), lon0, lat0, lon1, lat1)
        return g

    def hauteur(self, lat: np.ndarray, lon: np.ndarray, p: dict) -> tuple[np.ndarray, np.ndarray]:
        """Hauteur au-dessus du ZH (NaN : eau ou hors données) et pays (0 : France, 1 : Angleterre)."""
        h = np.full(np.shape(lat), np.nan)
        pays = np.zeros(np.shape(lat), dtype=np.int8)
        if self.ign is not None:
            h = self.ign.echantillonner(lon, lat) - p["zh_ign69"]
        if self.ea is not None:
            est, nord = osgb_depuis_wgs84(lat, lon)
            h_ea = self.ea.echantillonner(est, nord) + p["ecart_odn_ign69"] - p["zh_ign69"]
            prendre = ~np.isfinite(h) & np.isfinite(h_ea)
            h = np.where(prendre, h_ea, h)
            pays = np.where(prendre, 1, pays).astype(np.int8)
        return h, pays


def anneaux_geojson(geometrie: dict) -> list[list[np.ndarray]]:
    """Polygones d'une géométrie GeoJSON : liste de [anneau extérieur, trous…], chaque anneau (k, 2) en (lon, lat)."""
    genre = geometrie.get("type")
    coords = geometrie.get("coordinates") or []
    if genre == "Polygon":
        coords = [coords]
    elif genre != "MultiPolygon":
        return []
    polygones = []
    for poly in coords:
        anneaux = []
        for anneau in poly:
            a = np.asarray([pt[:2] for pt in anneau], dtype=np.float64)
            if len(a) > 1 and np.allclose(a[0], a[-1]):
                a = a[:-1]
            if len(a) >= 3:
                anneaux.append(a)
        if anneaux:
            polygones.append(anneaux)
    return polygones


def eaux_de_maree(hydro: list[dict], plan, p: dict, aire_min: float, hauteur_de) -> list[list[np.ndarray]]:
    """Surfaces hydrographiques d'au moins `aire_min` m² dont l'altitude (médiane des sommets, `hauteur_de(lat, lon)`
    en m au-dessus du ZH) est sous PHMA + marge : eau de marée (estuaire, fleuve, bassins) ; anneaux dans le plan (e, n)."""
    resultat = []
    limite = p["phma"] + p["marge_eau_m"]
    for objet in hydro:
        for poly in anneaux_geojson(objet.get("geometry") or {}):
            ext = poly[0]
            n, e = plan.vers_plan(ext[:, 1], ext[:, 0])
            plan_ext = np.column_stack([e, n])
            from pytheas.outils.decor3d_raster import aire_signee
            if abs(aire_signee(plan_ext)) < aire_min:
                continue
            h = hauteur_de(ext[:, 1], ext[:, 0])
            h = h[np.isfinite(h)]
            if len(h) and float(np.median(h)) > limite:
                continue
            anneaux = [plan_ext]
            for trou in poly[1:]:
                tn, te = plan.vers_plan(trou[:, 1], trou[:, 0])
                anneaux.append(np.column_stack([te, tn]))
            resultat.append(anneaux)
    return resultat


def choisir_tuiles(brut: dict, p: dict, plan, grossier: Grossier, journal=print) -> list[dict]:
    """Tuiles des terres vues de la mer : une case du plan au pas grossier est « terre » si le relief y est connu,
    « eau » sinon ou dans une surface hydrographique de marée d'au moins aire_eau_choix_m2 ; une tuile est gardée si
    une case de terre y est à moins de bande_m d'une case d'eau. Rend [{i, j, pays}] (pays : fr, gb)."""
    emprise = brut["emprise"]
    pas = float(p["pas_grossier"])
    T = float(p["taille_tuile"])
    ni = int(math.ceil((emprise["n_max"] - emprise["n_min"]) / T))
    nj = int(math.ceil((emprise["e_max"] - emprise["e_min"]) / T))
    par_tuile = int(round(T / pas))
    n = emprise["n_min"] + (np.arange(ni * par_tuile) + 0.5) * pas
    e = emprise["e_min"] + (np.arange(nj * par_tuile) + 0.5) * pas
    ee, nn = np.meshgrid(e, n)
    lat, lon = plan.vers_wgs84(nn.ravel(), ee.ravel())
    h, pays = grossier.hauteur(lat, lon, p)
    h = h.reshape(nn.shape)
    pays = pays.reshape(nn.shape)
    terre = np.isfinite(h)
    eau = ~terre
    eaux = eaux_de_maree(grossier.hydro, plan, p, p["aire_eau_choix_m2"],
                         lambda la, lo: grossier.hauteur(la, lo, p)[0])
    if eaux:
        anneaux_px = []
        for poly in eaux:
            for a in poly:
                anneaux_px.append(np.column_stack([(a[:, 0] - emprise["e_min"]) / pas,
                                                   (a[:, 1] - emprise["n_min"]) / pas]))
        eau |= remplir(anneaux_px, nn.shape[0], nn.shape[1])
    # Eau reliée à la mer seulement (un canal ou un étang des polders n'appelle pas de tuiles) : remplissage depuis les
    # cases de mer, dans le masque de l'eau.
    mer = ~terre
    if eaux:
        relie = mer.copy()
        while True:
            suivant = dilater(relie, 1) & eau
            if suivant.sum() == relie.sum():
                break
            relie = suivant
        eau = relie
    pres = dilater(eau, int(round(p["bande_m"] / pas)))
    utiles = terre & pres & ~eau
    tuiles = []
    for i in range(ni):
        for j in range(nj):
            bloc = utiles[i * par_tuile:(i + 1) * par_tuile, j * par_tuile:(j + 1) * par_tuile]
            if bloc.any():
                gb = pays[i * par_tuile:(i + 1) * par_tuile, j * par_tuile:(j + 1) * par_tuile][bloc]
                tuiles.append({"i": i, "j": j, "pays": "gb" if gb.mean() > 0.5 else "fr"})
    journal(f"Choix des tuiles : {len(tuiles)} sur {ni * nj} (terres à moins de {p['bande_m']:g} m de l'eau, "
            f"{len(eaux)} surface(s) hydrographique(s) de marée)")
    return tuiles


# --- Construction ---------------------------------------------------------------------------------------------------
FORMAT_INDEX = 1


def _srgb_vers_lineaire(c: np.ndarray) -> np.ndarray:
    c = np.asarray(c, dtype=np.float64) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _jpeg(image: np.ndarray, taille: int, qualite: int) -> bytes:
    import io

    from PIL import Image
    im = Image.fromarray(image)
    if im.size != (taille, taille):
        im = im.resize((taille, taille), Image.LANCZOS)
    tampon = io.BytesIO()
    im.save(tampon, format="JPEG", quality=int(qualite), optimize=True)
    return tampon.getvalue()


def _sha256(chemin: Path) -> str:
    import hashlib
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def lire_elements(paquet: Path, plan) -> tuple[list, list]:
    """Terres de la zone (carte : `physique/elements.json`, construit avant le décor) : (anneaux (e, n), altitude) des
    terres, et anneaux des jetées pleines (gardées par le décor simple, retirées du terrain)."""
    chemin = Path(paquet) / "physique" / "elements.json"
    if not chemin.is_file():
        return [], []
    elements = json.loads(chemin.read_text(encoding="utf-8"))
    terres, jetees = [], []
    for t in elements.get("terres", []):
        anneaux = []
        for anneau in [t["points"]] + list(t.get("trous", [])):
            a = np.asarray(anneau, dtype=float)
            n, e = plan.vers_plan(a[:, 0], a[:, 1])
            anneaux.append(np.column_stack([e, n]))
        if t.get("genre") in ("jetee", "terre_plein"):
            jetees.append(anneaux)
        else:
            terres.append((anneaux, float(t.get("altitude", 5.0))))
    return terres, jetees


def lire_osm(brut: dict, donnees: Path, journal) -> tuple[list, list]:
    """Bâtiments (chemins fermés building=*) et constructions ponctuelles (man_made, power=tower) de l'extrait OSM figé
    de la zone ([atelier] osm, osm_fichier), pour le côté anglais. Rend ([(latlon, tags)], [(lat, lon, tags)])."""
    atelier = brut.get("atelier", {})
    if "osm" not in atelier or "osm_fichier" not in atelier:
        return [], []
    chemin = Path(donnees) / atelier["osm"] / atelier["osm_fichier"]
    if not chemin.is_file():
        journal(f"Décor 3D : extrait OSM {chemin} absent")
        return [], []
    from pytheas.outils.osm_extrait import lire_overpass
    extrait = lire_overpass(chemin)
    batiments, points = [], []
    sortes = ("lighthouse", "tower", "chimney", "mast", "crane")
    for ids, tags in extrait.chemins.values():
        if "building" in tags and len(ids) >= 4 and ids[0] == ids[-1]:
            latlon = np.array([extrait.noeuds[i] for i in ids[:-1] if i in extrait.noeuds])
            if len(latlon) >= 3:
                batiments.append((latlon, tags))
        if tags.get("man_made") in sortes and ids:
            latlon = np.array([extrait.noeuds[i] for i in ids if i in extrait.noeuds])
            if len(latlon):
                points.append((float(latlon[:, 0].mean()), float(latlon[:, 1].mean()), tags))
    for i, tags in extrait.etiquettes_noeuds.items():
        if tags.get("man_made") in sortes or tags.get("power") == "tower":
            lat, lon = extrait.noeuds[i]
            points.append((lat, lon, tags))
    journal(f"Décor 3D : extrait OSM, {len(batiments)} bâtiments, {len(points)} constructions ponctuelles")
    return batiments, points


class ContexteZone:
    """Ce qui sert à toutes les tuiles d'une zone."""

    def __init__(self, brut: dict, p: dict, plan, donnees: Path, paquet: Path, journal):
        self.brut, self.p, self.plan, self.journal = brut, p, plan, journal
        self.emprise = brut["emprise"]
        self.ign = Source(Path(donnees) / p["source_ign"])
        self.ea = Source(Path(donnees) / p["source_ea"])
        self.eox = Source(Path(donnees) / p["source_eox"])
        self.grossier = Grossier.lire(donnees, p)
        self.terres_zone, self.jetees = lire_elements(paquet, plan)
        self.eaux = eaux_de_maree(self.grossier.hydro, plan, p, p["aire_eau_decoupe_m2"],
                                  lambda la, lo: self.grossier.hauteur(la, lo, p)[0])
        self.osm_batiments, self.osm_points = lire_osm(brut, donnees, journal)
        self.masques: list[np.ndarray] = []
        self.couverture_msfs = None
        self.emprises_msfs: list[np.ndarray] = []
        self.lointain_batiments: list = []
        self.lointain_amers = None
        self.comptes: dict[str, int] = {}
        self.estimes: dict[str, int] = {}
        self._cache_mns: dict[str, object] = {}

    def compter(self, cle: str, n: int = 1) -> None:
        if n:
            self.comptes[cle] = self.comptes.get(cle, 0) + n

    def estimer(self, cle: str, n: int = 1) -> None:
        if n:
            self.estimes[cle] = self.estimes.get(cle, 0) + n

    def centre_tuile(self, i: int, j: int) -> tuple[float, float]:
        T = self.p["taille_tuile"]
        return self.emprise["n_min"] + (i + 0.5) * T, self.emprise["e_min"] + (j + 0.5) * T

    def mns(self, n: np.ndarray, e: np.ndarray) -> np.ndarray:
        """Altitude de surface (m au-dessus du ZH) : MNS de l'IGN ou DSM de l'EA des tuiles téléchargées ; NaN ailleurs."""
        n = np.asarray(n, dtype=float)
        e = np.asarray(e, dtype=float)
        T = self.p["taille_tuile"]
        i = np.floor((n - self.emprise["n_min"]) / T).astype(int)
        j = np.floor((e - self.emprise["e_min"]) / T).astype(int)
        resultat = np.full(n.shape, np.nan)
        lat, lon = self.plan.vers_wgs84(n.ravel(), e.ravel())
        lat = np.asarray(lat).reshape(n.shape)
        lon = np.asarray(lon).reshape(n.shape)
        for cle in set(zip(i.ravel().tolist(), j.ravel().tolist())):
            nom = f"{cle[0]}_{cle[1]}"
            if nom not in self._cache_mns:
                self._cache_mns[nom] = self._grille_mns(nom)
            g = self._cache_mns[nom]
            if g is None:
                continue
            m = (i == cle[0]) & (j == cle[1])
            if g[1] == "ign":
                resultat[m] = g[0].echantillonner(lon[m], lat[m]) - self.p["zh_ign69"]
            else:
                est, nord = osgb_depuis_wgs84(lat[m], lon[m])
                resultat[m] = g[0].echantillonner(est, nord) + self.p["ecart_odn_ign69"] - self.p["zh_ign69"]
        return resultat

    def _grille_mns(self, nom: str):
        if self.ign.a(f"mns/{nom}.bil"):
            m = self.ign.meta(f"mns/{nom}.bil")
            lat0, lon0, lat1, lon1 = m["boite"]
            return GrilleGeo.depuis_boite(lire_bil(self.ign.lire(f"mns/{nom}.bil"), m["largeur"], m["hauteur"]),
                                          lon0, lat0, lon1, lat1), "ign"
        if self.ea.a(f"dsm/{nom}.tif"):
            e0, n0, e1, n1 = self.ea.meta(f"dsm/{nom}.tif")["osgb"]
            return GrilleGeo.depuis_boite(lire_tiff_flottant(self.ea.lire(f"dsm/{nom}.tif")), e0, n0, e1, n1), "ea"
        return None


SOURCES_ATTRIBUTION = {
    "ign": "IGN — RGE ALTI, BD ORTHO, BD TOPO (Licence Ouverte 2.0)",
    "ea": "© Environment Agency copyright and/or database right 2026 — LiDAR Composite DTM/DSM (Open Government "
          "Licence v3.0)",
    "eox": "Sentinel-2 cloudless — https://s2maps.eu by EOX IT Services GmbH (contains modified Copernicus Sentinel data "
           "2024), CC BY-NC-SA 4.0",
}


def construire(brut: dict, chemin_zone: Path, paquet: Path, donnees: Path, journal=print) -> list[dict]:
    """Partie « decor » du paquet (voir l'en-tête) ; rend les fichiers publiés aux postes."""
    import shutil
    import time

    from pytheas.commun.geo import PlanCalcul
    from pytheas.outils.decor3d_tuile import construire_lointain, construire_tuile, preparer_ponts
    debut = time.perf_counter()
    zone = Path(chemin_zone).absolute().parent.name
    p = parametres(brut, zone)
    plan = PlanCalcul(float(brut["centre"]["lat"]), float(brut["centre"]["lon"]))
    sortie = Path(paquet) / "decor3d"
    if sortie.is_dir():
        shutil.rmtree(sortie)
    (sortie / "t").mkdir(parents=True, exist_ok=True)
    ctx = ContexteZone(brut, p, plan, donnees, paquet, journal)
    if not ctx.ign.existe and not ctx.ea.existe:
        journal(f"Décor 3D : aucune source téléchargée dans {donnees} (python -m pytheas.outils.telecharger_decor "
                f"--zone {zone}) : partie decor vide")
        shutil.rmtree(sortie)
        return []
    if (ctx.ign.dossier / "tuiles.json").is_file():
        # Tuiles choisies au téléchargement : les fichiers par tuile sont nommés <i>_<j> dans la grille de l'emprise
        # d'alors ; une autre emprise ou une autre taille de tuile demande un nouveau téléchargement.
        choix = json.loads((ctx.ign.dossier / "tuiles.json").read_text(encoding="utf-8"))
        cles = ("n_min", "n_max", "e_min", "e_max")
        if (any(abs(float(choix["emprise"][k]) - float(ctx.emprise[k])) > 0.5 for k in cles)
                or abs(float(choix["taille_tuile"]) - float(p["taille_tuile"])) > 0.5):
            raise ErreurDecor(f"décor 3D : les sources de {ctx.ign.dossier} ont été téléchargées pour une autre emprise "
                              f"ou une autre taille de tuile : python -m pytheas.outils.telecharger_decor --zone {zone}")
        tuiles = choix["tuiles"]
    else:
        tuiles = choisir_tuiles(brut, p, plan, ctx.grossier, journal)
    # Scènes MSFS (agent dédié) : tuiles ajoutées à l'index, bâtiments générés retirés dans leurs masques.
    msfs = _scenes_msfs(ctx, sortie)
    ctx.masques = [np.asarray(m, dtype=float) for m in msfs.get("masques", [])]
    ctx.couverture_msfs = msfs.get("couverture")
    ctx.emprises_msfs = [np.asarray(m, dtype=float) for m in msfs.get("emprises", [])]
    _ouvrages_scene(ctx, chemin_zone, sortie, msfs)
    preparer_ponts(ctx, tuiles)
    index_tuiles = []
    for k, t in enumerate(tuiles):
        entree = construire_tuile(ctx, int(t["i"]), int(t["j"]), t.get("pays", "fr"), sortie)
        if entree is not None:
            index_tuiles.append(entree)
        if (k + 1) % 20 == 0 or k + 1 == len(tuiles):
            journal(f"Décor 3D : {k + 1}/{len(tuiles)} tuiles ({time.perf_counter() - debut:.0f} s)")
    for t in msfs.get("tuiles", []):
        n_c, e_c = ctx.centre_tuile(int(t["i"]), int(t["j"]))
        index_tuiles.append({"i": int(t["i"]), "j": int(t["j"]), "n_c": n_c, "e_c": e_c,
                             "source": t.get("source", "msfs"), "niveaux": t["niveaux"]})
    lointain = construire_lointain(ctx, sortie)
    attributions = [SOURCES_ATTRIBUTION["ign"]]
    if ctx.ea.existe:
        attributions.append(SOURCES_ATTRIBUTION["ea"])
    if ctx.eox.existe:
        attributions.append(SOURCES_ATTRIBUTION["eox"])
    if ctx.osm_batiments:
        attributions.append("© contributeurs OpenStreetMap (ODbL)")
    for s in msfs.get("scenes", []):
        attributions.append(f"Scène « {s.get('nom', '')} » — {s.get('auteur', '')} ({s.get('licence', '')})")
    site = brut.get("verticale", {}).get("site", zone)
    index = {"format": FORMAT_INDEX, "zone": zone, "taille_tuile": float(p["taille_tuile"]),
             "n_min": float(ctx.emprise["n_min"]), "e_min": float(ctx.emprise["e_min"]),
             "reference_verticale": f"ZH de {site} ({p['zh_ign69']:.3f} m IGN69)".replace("-", "−").replace(".", ","),
             "remplace": ["terres", "batiments"],
             "emprises_scene": [a["emprise"] for a in msfs.get("assemblees", [])],
             "lointain": lointain,
             "tuiles": index_tuiles,
             "attributions": attributions}
    (sortie / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    taille = sum(f.stat().st_size for f in sortie.rglob("*") if f.is_file())
    _rapport(ctx, sortie, msfs, len(index_tuiles), taille, time.perf_counter() - debut)
    return [{"chemin": "decor3d/index.json", "role": "decor3d", "titre": f"Décor 3D — {zone}", "echelle": 0}]


def _ouvrages_scene(ctx: ContexteZone, chemin_zone: Path, sortie: Path, msfs: dict) -> None:
    """Ouvrages de la zone face à la scène assemblée d'un port : dans son emprise, la scène seule se voit (`emprises_scene` de
    l'index, vue3d/decor_zone.gd) et un ouvrage sans matière de la scène sur le quart de sa ligne n'existe pas : il est
    écrit dans decor3d/ouvrages_scene.json et `lire_zone` le retire de la zone (contacts, cartes). Les autres restent
    obstacles : la scène les dresse. Seuil : niveau moyen de la zone (ce qui reste dessous relève des fonds)."""
    from pytheas.commun.bibliotheque import FICHIER_OUVRAGES_SCENE, cle_ouvrage, lire_zone
    from pytheas.outils import decor_msfs

    assemblees = msfs.get("assemblees", [])
    if not assemblees:
        return
    seuil = float(ctx.p.get("niveau_moyen", 4.03))
    reliefs = [(a["emprise"], decor_msfs.relief_scene(a["dossier"], a["grille"], seuil)) for a in assemblees]
    absents, gardes = [], []
    for ouvrage in lire_zone(chemin_zone)["ouvrages"]:
        lat, lon = np.asarray(ouvrage["points"], dtype=float).T
        n, e = ctx.plan.vers_plan(lat, lon)
        points = np.column_stack((np.atleast_1d(n), np.atleast_1d(e)))
        for rectangle, relief in reliefs:
            (n0, e0), (n1, e1) = rectangle[0], rectangle[2]
            if not np.any((points[:, 0] >= n0) & (points[:, 0] <= n1) & (points[:, 1] >= e0) & (points[:, 1] <= e1)):
                continue
            part = decor_msfs.part_sur_relief(points, relief)
            fiche = {"cle": cle_ouvrage(ouvrage), "nom": ouvrage["nom"], "genre": ouvrage["genre"],
                     "n": round(float(points[:, 0].mean())), "e": round(float(points[:, 1].mean())),
                     "longueur": round(float(np.hypot(*np.diff(points, axis=0).T).sum())), "part": round(part, 2)}
            (gardes if part >= decor_msfs.PART_OUVRAGE_REEL else absents).append(fiche)
            break
    (sortie.parent / FICHIER_OUVRAGES_SCENE).write_text(
        json.dumps({"seuil_m": seuil, "absents": absents, "gardes": gardes}, ensure_ascii=False, indent=0),
        encoding="utf-8", newline="\n")
    msfs["rapport"].append(f"ouvrages de la zone dans une scène assemblée : {len(gardes)} gardés comme obstacles, "
                           f"{len(absents)} retirés (zone, contacts, cartes ; partie carte à refaire s'ils changent)")


def _eau_carte(ctx: ContexteZone, bornes: tuple[float, float, float, float], pas: float = 10.0):
    """Eau de la carte sur `bornes`, en grille de `pas` m : la scène importée n'y laisse aucune mer à elle."""
    from pytheas.commun.zone import charger_zone

    zone = charger_zone(ctx.p["zone"])
    n0, n1, e0, e1 = bornes
    ns = np.arange(n0, n1 + pas, pas)
    es = np.arange(e0, e1 + pas, pas)
    grille = np.array([[not zone.a_terre(float(a), float(b)) for b in es] for a in ns])

    def eau(n: np.ndarray, est: np.ndarray) -> np.ndarray:
        i = ((np.asarray(n) - n0) / pas + 0.5).astype(int).clip(0, len(ns) - 1)
        j = ((np.asarray(est) - e0) / pas + 0.5).astype(int).clip(0, len(es) - 1)
        return grille[i, j]

    return eau


def _visibilite(ctx: ContexteZone, bornes: tuple[float, float, float, float]):
    """Ce qui se voit de la mer sur `bornes` : relief grossier de la zone, observateurs sur l'eau de l'emprise."""
    from pytheas.commun.zone import charger_zone
    from pytheas.outils.visibilite import HAUTEUR_OEIL, carte_visibilite, choisir_observateurs, portee_horizon

    zone = charger_zone(ctx.p["zone"])
    plan, p, e = ctx.plan, ctx.p, ctx.emprise

    def sol(n: np.ndarray, est: np.ndarray) -> np.ndarray:
        lat, lon = plan.vers_wgs84(n, est)
        return ctx.grossier.hauteur(np.asarray(lat), np.asarray(lon), p)[0]

    def est_eau(n: np.ndarray, est: np.ndarray) -> np.ndarray:
        return np.array([not zone.a_terre(float(a), float(b)) for a, b in zip(n, est)])

    portee = portee_horizon(HAUTEUR_OEIL, 300.0)
    vue = (max(bornes[0] - portee, float(e["n_min"])), min(bornes[1] + portee, float(e["n_max"])),
           max(bornes[2] - portee, float(e["e_min"])), min(bornes[3] + portee, float(e["e_max"])))
    return carte_visibilite(sol, choisir_observateurs(est_eau, vue), bornes, niveau_mer=float(p.get("niveau_moyen", 4.03)),
                            portee=portee)


def _scenes_msfs(ctx: ContexteZone, sortie: Path) -> dict:
    vide = {"tuiles": [], "masques": [], "scenes": [], "rapport": ["aucune scène MSFS déposée"]}
    # [decor] scenes_msfs : liste des scènes à importer (0.25.0) ; absente ou vide : rien d'importé.
    choisies = ctx.p.get("scenes_msfs") or []
    if not choisies:
        return {**vide, "rapport": ["scènes MSFS non importées ([decor] scenes_msfs vide)"]}
    try:
        from pytheas.commun.chemins import RACINE
        from pytheas.outils import decor_msfs
    except ImportError:
        return {**vide, "rapport": ["module des scènes MSFS absent"]}
    try:
        return decor_msfs.construire_scenes_msfs(RACINE / "modeles_tiers" / "decor_msfs", ctx.plan, ctx.emprise,
                                                 float(ctx.p["taille_tuile"]), float(ctx.emprise["n_min"]),
                                                 float(ctx.emprise["e_min"]), ctx.p["zh_ign69"], sortie, ctx.journal,
                                                 mns=ctx.mns, scenes=list(choisies),
                                                 fabrique_visibilite=lambda bornes: _visibilite(ctx, bornes),
                                                 fabrique_eau=lambda bornes: _eau_carte(ctx, bornes))
    except Exception as panne:            # module d'un autre agent : le décor ouvert se construit sans lui
        ctx.journal(f"Décor 3D : scènes MSFS non construites ({type(panne).__name__} : {panne})")
        return {**vide, "rapport": [f"scènes MSFS non construites : {panne}"]}


def _rapport(ctx: ContexteZone, sortie: Path, msfs: dict, tuiles: int, taille: int, duree: float) -> None:
    lignes = [f"Décor 3D de la zone « {ctx.p['zone']} » — {tuiles} tuiles, {taille / 1e6:.1f} Mo, {duree:.0f} s", "",
              "Éléments construits :"]
    lignes += [f"  {k} : {v}" for k, v in sorted(ctx.comptes.items())]
    lignes += ["", "Valeurs ESTIME employées :"]
    lignes += [f"  {k} : {v}" for k, v in sorted(ctx.estimes.items())] or ["  aucune"]
    lignes += ["", "Scènes MSFS :"] + [f"  {ligne}" for ligne in msfs.get("rapport", [])]
    (sortie / "rapport_decor.txt").write_text("\n".join(lignes) + "\n", encoding="utf-8", newline="\n")
    for ligne in lignes:
        ctx.journal(ligne)

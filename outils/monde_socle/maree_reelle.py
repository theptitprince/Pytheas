# ETDEL © 2026 — contrôle des scénarios de marée réels contre les sources du SHOM, tenue du plein au Havre, liste des ports de marée
"""Scénarios VE et ME ajustés sur les journées Copernicus Marine → écarts aux sources (docs/30_monde.md, § 7.7.3, étape 4).

    python -m outils.monde_socle.maree_reelle

Après python -m outils.monde_socle.maree_ajuster. Lit maree/ (VE, ME, ZH, PM95) et, en lecture seule, les sources de
sources\\telechargements\\ : copernicus_maree (les deux journées), shom_ram (niveaux des ports), shom_refmar et
bodc_douvres (marégraphes, année 2024), shom_atlas_courants_2d (courants aux coefficients 45 et 95).
Écrit maree/ports.json (liste des ports de marée, § 7.12.1), les figures build/rapports/maree_reelle_*.png et, sur la
sortie standard, les tableaux du rapport build/rapports/maree_reelle.md.

Les marégraphes ne couvrent pas les journées des scénarios (juin 2026) : on en tire des marées types, celles de 2024
dont le marnage à Brest vaut celui des Références Altimétriques Maritimes pour le coefficient voulu.
"""

import csv
import json
import tomllib
import warnings

import matplotlib

matplotlib.use("Agg")  # aucune fenêtre
import matplotlib.pyplot as plt
import numpy as np
import rasterio
from numpy.lib.stride_tricks import sliding_window_view
from pytheas.commun import geo

from maree import evaluation
from outils.chemins import BUILD, CONFIG, RACINE, SOURCES
from outils.monde_socle import maree_ajuster as aj
from outils.monde_socle.maree_telecharger import DOSSIER, FICHE, PERIODE

TEL = SOURCES / "telechargements"
RAPPORTS = BUILD / "rapports"
TAU = np.arange(0.0, PERIODE, 10.0)  # un cycle au pas de 10 s
COEFFICIENTS = {"ME": 45.0, "VE": 95.0}
DISTANCE_MAX = 3000.0     # m. ESTIME : deux mailles du produit ; au-delà, le port n'est pas dans la mer du modèle
TOLERANCE_MARNAGE = 0.15  # m. ESTIME : ±2,4 points de coefficient, le marnage de Brest prenant 3,10 m de 45 à 95 (RAM)
# Marégraphes : dossier → site des Références Altimétriques Maritimes (position, niveau moyen au-dessus du ZH).
MAREGRAPHES = {"brest": "Brest", "cherbourg": "Cherbourg", "le_havre": "Le Havre", "balise_a": "PK 364,775 : Balise A",
               "ouistreham": "Ouistreham", "boulogne_sur_mer": "Boulogne-sur-Mer", "calais": "Calais", "dunkerque": "Dunkerque"}
# Douvres n'est pas dans les RAM : position du port prise dans OpenStreetMap (nœud 14116553610, « Dover Marina Office »,
# sources\telechargements\osm_overpass\pas_de_calais_overpass.json) ; niveau moyen = moyenne de ses observations de 2024.
DOUVRES = (51.1195557, 1.3130658)
# Ports anglais de l'emprise : (nom, latitude, longitude, source de la position). Positions : objets OpenStreetMap (ODbL) des
# extraits de sources\telechargements\osm_overpass*, point du nœud ou centre des nœuds de la voie ; Douvres : DOUVRES ci-dessus.
# ESTIME : l'objet portuaire (marina, port, station de sauvetage) tient lieu de position du port, sans autorité portuaire ni UKHO.
# Southampton et Portsmouth n'ont pas de nœud « port » dans les extraits : marinas d'Ocean Village et de Gunwharf Quays.
# Les marégraphes nm_odn des fiches de zone s'ajoutent (lire_nm_odn), position et niveau des fiches ; Brighton Marina et
# Lymington y sont déjà et ne sont pas redoublés.
PORTS_ANGLAIS = [
    ("Douvres (Dover)", *DOUVRES, "OSM node/14116553610 « Dover Marina Office »"),
    ("Folkestone", 51.079578, 1.187355, "OSM way/526299822 « Folkestone Harbour », centre des nœuds"),
    ("Rye Harbour", 50.938475, 0.763967, "OSM way/244184371 « Rye Harbour Lifeboat Station », centre des nœuds"),
    ("Newhaven", 50.78639, 0.05352, "OSM way/449586007 « Newhaven Marina », centre des nœuds"),
    ("Shoreham", 50.8303, -0.24903, "OSM way/353420641 « Shoreham Harbour Lifeboat Station », centre des nœuds"),
    ("Littlehampton", 50.8103664, -0.5554331, "OSM node/270666333 « Littlehampton Marina »"),
    ("Portsmouth", 50.79478, -1.10806, "OSM way/521545915 « Gunwharf Quays Marina », centre des nœuds"),
    ("Southampton", 50.89524, -1.39068, "OSM way/262376853 « Ocean Village Marina », centre des nœuds"),
    ("Cowes", 50.7614678, -1.2966036, "OSM node/1443483796 « Cowes Yacht Haven »"),
    ("Poole", 50.7082049, -1.9874705, "OSM node/7846074542 « Port of Poole Marina »"),
]
PORTS_DU_TABLEAU = ["Brest", "Le Conquet", "Roscoff", "Saint-Malo", "Granville", "Cherbourg", "Barfleur", "Ouistreham",
                    "Le Havre", "Fécamp", "Dieppe", "Boulogne-sur-Mer", "Calais", "Dunkerque"]
ESTUAIRE = ["Le Havre-Antifer (Terminal pétrolier)", "Le Havre", "PK 364,775 : Balise A", "Trouville-Deauville", "PK 355,850 : Honfleur"]
ATLAS = TEL / "shom_atlas_courants_2d" / "extrait"
# Atlas → site RAM de son port de référence, et points de contrôle (latitude, longitude). ESTIME : points choisis en
# eau libre sur la carte du produit, pour couvrir le large, les abords des ports et l'estuaire ; aucun n'est un repère.
ATLAS_POINTS = {
    "ATLASCOURANTS2D_NETCDF_BAIE_DE_SEINE/ATLASDYN-SURF_TELEMAC3D-SURF_R1122000_BAIE-DE-SEINE-561-500M-5min.nc": ("Cherbourg", {
        "devant Barfleur": (49.75, -1.1667), "centre de la baie de Seine": (49.6667, -0.5),
        "devant Antifer": (49.75, 0.0833), "devant Le Havre": (49.5, -0.0833), "embouchure de la Seine": (49.45, 0.0333)}),
    "ATLASCOURANTS2D_NETCDF_BAIE_DE_SEINE/ATLASDYN-SURF_TELEMAC3D-SURF_R1122100_LE-HAVRE-561-250M-5min.nc": ("Le Havre", {
        "chenal du Havre, devant les digues": (49.4833, 0.05), "estuaire, vers la Balise A": (49.4333, 0.1167)}),
    "ATLASCOURANTS2D_NETCDF_PAS_DE_CALAIS/ATLASDYN-SURF_TELEMAC3D-SURF_R1121000_PAS-DE-CALAIS-557-500M-5min.nc": ("Calais", {
        "large de la Somme": (50.1667, 1.1667), "devant Boulogne": (50.75, 1.4167),
        "milieu du détroit": (51.0, 1.5833), "devant Dunkerque": (51.1333, 2.25)}),
}


def lire_nm_odn() -> dict:
    """Marégraphes nm_odn des fiches de zone : site → niveau moyen (m ODN) ; une fiche qui en diffère arrête."""
    sites = {}
    for f in sorted((CONFIG / "zones").glob("base_*.toml")):
        for m in tomllib.loads(f.read_text(encoding="utf-8")).get("sources", {}).get("nm_odn", []):
            assert sites.setdefault(m["site"], (m["lat"], m["lon"], m["nm"])) == (m["lat"], m["lon"], m["nm"]), (f.name, m["site"])
    return sites


def ports_anglais() -> list:
    """PORTS_ANGLAIS puis les marégraphes nm_odn (position des fiches) qui n'y sont pas ; niveaux nm_odn : lire_nm_odn."""
    return PORTS_ANGLAIS + [(s, lat, lon, "fiches de zone, [sources].nm_odn : marégraphe, position PSMSL" + (" (ESTIME, jetée OSM way/877685629)" if s == "Swanage Pier" else ""))
                            for s, (lat, lon, _) in lire_nm_odn().items()]


def nombre(texte: str) -> float:
    return float(texte) if texte.strip() else np.nan


def lire_ram() -> dict:
    """Sites des RAM : nom → latitude, longitude et niveaux en m au-dessus du zéro hydrographique."""
    with open(TEL / "shom_ram" / "extrait" / "RAM_PACK" / "CSV" / "RAM.csv", encoding="utf-8-sig", newline="") as f:
        return {l["SITE"]: {c.lower(): nombre(l[c]) for c in ("LATITUDE", "LONGITUDE", "PMVE", "PMME", "NM", "BMME", "BMVE", "PBMA")}
                for l in csv.DictReader(f, delimiter="\t")}


def courbes(sc: dict, lat, lon, coefficient: float, tau=TAU) -> np.ndarray:
    """Hauteur (m, niveau moyen), courant vers l'Est vrai et vers le Nord vrai (m/s) : [3, instants, points]."""
    x, y = geo.geo_vers_monde(np.atleast_1d(lat).astype(float), np.atleast_1d(lon).astype(float))
    v = np.einsum("gkp,kt->gtp", evaluation.amplitudes(sc, x, y, coefficient), np.exp(1j * aj.OMEGA * np.outer(aj.K, tau))).real
    gamma = np.radians(geo.convergence(x, y))  # retour des axes de la grille au Nord vrai (inverse de maree_ajuster.vers_grille)
    return np.stack([v[0], v[1] * np.cos(gamma) + v[2] * np.sin(gamma), v[2] * np.cos(gamma) - v[1] * np.sin(gamma)])


def decalage(secondes):
    """Ramène un écart de temps dans [−période/2, période/2[."""
    return (np.asarray(secondes) + PERIODE / 2) % PERIODE - PERIODE / 2


def resume(h: np.ndarray, pas_s: float) -> dict:
    """PM, BM, instant de la PM (indice) et tenue du plein (min à moins de 10 et de 20 cm de la PM) d'une courbe d'un cycle."""
    return {"pm": h.max(), "bm": h.min(), "i_pm": int(h.argmax()),
            "t10": np.count_nonzero(h > h.max() - 0.10) * pas_s / 60, "t20": np.count_nonzero(h > h.max() - 0.20) * pas_s / 60}


def moindres_carres(t: np.ndarray, serie: np.ndarray, harmoniques: int = len(aj.K)):
    """Même forme que maree_ajuster.ajuster, tous les termes rendus : constante, pente, onde diurne, harmoniques (cos puis sin)."""
    phase = aj.OMEGA * np.outer(t, np.arange(1, harmoniques + 1))
    m = np.column_stack([np.ones_like(t), t / 86400.0, np.cos(aj.OMEGA * t / 2), np.sin(aj.OMEGA * t / 2), np.cos(phase), np.sin(phase)])
    return m, np.linalg.pinv(m) @ serie.reshape(len(t), -1)


def maregraphe(dossier: str) -> np.ndarray:
    """Hauteurs de 2024 au pas de 10 min (m au-dessus du zéro du marégraphe), NaN aux lacunes."""
    h, debut = np.full(366 * 144, np.nan), np.datetime64("2024-01-01T00:00:00")
    if dossier == "douvres":  # BODC, 15 min, premier bulleur ; ramené à 10 min par interpolation, lacunes gardées
        t, v = [], []
        for f in sorted((TEL / "bodc_douvres" / "douvres").glob("2024-*.csv")):
            for ligne in f.read_text(encoding="utf-8").splitlines()[2:]:
                c = ligne.split(",")
                if c[1] not in ("", "NaN"):
                    t.append((np.datetime64(c[0][:19]) - debut) / np.timedelta64(600, "s"))
                    v.append(float(c[1]))
        t, v, i = np.array(t), np.array(v), np.arange(len(h))
        k = np.clip(np.searchsorted(t, i), 1, len(t) - 1)
        proche = (t[k] - t[k - 1] <= 1.5) & (i >= t[0]) & (i <= t[-1])
        h[proche] = np.interp(i[proche], t, v)
        return h - np.nanmean(h)  # compté depuis sa moyenne de 2024
    for f in sorted((TEL / "shom_refmar" / dossier).glob("src3_2024-*.json")):
        for d in json.loads(f.read_text(encoding="utf-8"))["data"]:
            i = (np.datetime64(d["timestamp"].replace("/", "-").replace(" ", "T")) - debut) / np.timedelta64(600, "s")
            if i == int(i) and 0 <= i < len(h):
                h[int(i)] = d["value"]
    return h


def pleines_mers(h: np.ndarray):
    """Indices des PM d'un marégraphe et marnage de chacune (PM moins la moyenne des deux BM voisines)."""
    w = sliding_window_view(np.convolve(h, np.ones(3) / 3, mode="same"), 91)  # lissage 30 min ; fenêtre de ±7 h 30
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        pm = np.nonzero((w[:, 27:64].max(axis=1) == w[:, 45]) & np.isfinite(w).all(axis=1))[0]  # maximum sur ±3 h
    return pm + 45, w[pm, 45] - (w[pm, :45].min(axis=1) + w[pm, 46:].min(axis=1)) / 2


def maree_type(h: np.ndarray, pm_brest: np.ndarray) -> dict:
    """Marée type d'un marégraphe sur les PM de Brest retenues : médianes de PM, BM, décalage sur Brest (min), tenues."""
    ok = pm_brest[(pm_brest > 120) & (pm_brest < len(h) - 120)]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        moyenne = np.nanmean([h[i - 75:i + 76] for i in ok], axis=0)
    centre = int(np.argmax(moyenne[38:113])) - 37  # PM du port la plus proche de celle de Brest, en pas de 10 min
    cycles = np.array([h[i + centre - 37:i + centre + 38] for i in ok])
    cycles = cycles[np.isfinite(cycles).all(axis=1)]
    r = [resume(np.interp(np.arange(0.0, 740.5), 10.0 * np.arange(75), c), 60.0) for c in cycles]
    return {"n": len(cycles), "cycles": cycles, "centre_min": centre * 10,
            **{c: float(np.median([x[c] for x in r])) for c in ("pm", "bm", "t10", "t20")},
            "decalage_min": float(np.median([x["i_pm"] for x in r])) - 370 + centre * 10}


def lire_atlas(chemin):
    """Atlas 2D du SHOM : latitudes (du Nord au Sud), longitudes, U et V [coefficient 45 puis 95, 145 instants, ny, nx], BM ou PM."""
    champs = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # grille sans géoréférencement GDAL : les bornes sont dans les attributs
        for variable in ("U", "V"):
            with rasterio.open(f'NETCDF:"{chemin}":{variable}') as ds:
                g, a = ds.tags(), ds.read().astype(float)
                assert ds.count == 290 and ds.tags(1)["NETCDF_DIM_coeff"] == "45" and ds.tags(146)["NETCDF_DIM_coeff"] == "95"
                champs.append(np.where(a < -9000, np.nan, a).reshape(2, 145, ds.height, ds.width))
    # Les bornes sont les centres des mailles extrêmes : (Est − Ouest) / (nx − 1) fait bien le pas annoncé (500 ou 250 m).
    lat = np.linspace(float(g["NC_GLOBAL#northBoundLatitude"]), float(g["NC_GLOBAL#southBoundLatitude"]), champs[0].shape[2])
    lon = np.linspace(float(g["NC_GLOBAL#westBoundLongitude"]), float(g["NC_GLOBAL#eastBoundLongitude"]), champs[0].shape[3])
    return lat, lon, champs[0], champs[1], g["NC_GLOBAL#isBM"] == "1"


def tableau(titres: list, lignes: list) -> None:
    print("| " + " | ".join(titres) + " |\n|" + "---|" * len(titres))
    for l in lignes:
        print("| " + " | ".join(str(c) for c in l) + " |")
    print()


def main() -> None:
    RAPPORTS.mkdir(parents=True, exist_ok=True)
    dossier = RACINE / "maree"
    sc, ram = evaluation.charger(dossier), lire_ram()
    entete = json.loads((dossier / "VE.json").read_text(encoding="utf-8"))
    g = {c: entete[c] for c in ("x0", "y0", "pas", "nx", "ny")}
    zh, pm95 = (np.fromfile(dossier / f"{n}.f32", dtype="<f4").reshape(g["ny"], g["nx"]) for n in ("ZH", "PM95"))
    emprise = tomllib.loads((CONFIG / "region_manche.toml").read_text(encoding="utf-8"))["emprise"]
    fiche = tomllib.loads(FICHE.read_text(encoding="utf-8"))

    def surface(s, lat, lon):
        x, y = geo.geo_vers_monde(np.float64(lat), np.float64(lon))
        return float(evaluation.bilineaire(s, (x - g["x0"]) / g["pas"], (y - g["y0"]) / g["pas"]))

    def modele(lat, lon, coefficient):
        """PM, BM, tenues et décalage de la PM sur Brest (min) du scénario en un point."""
        r = resume(courbes(sc, lat, lon, coefficient)[0, :, 0], 10.0)
        return {**r, "decalage_min": float(decalage(TAU[r["i_pm"]])) / 60}

    # ---- 1. Calme des journées : ce que l'ajustement écarte (pente, onde diurne) et ce qu'il n'explique pas (résidu).
    print("## 1. Calme des journées\n")
    figure, axes = plt.subplots(2, 2, figsize=(13, 7.5), constrained_layout=True)
    lignes, brut = [], {}
    for rang, regime in enumerate(("VE", "ME")):
        t, zos, tr = aj.lire(DOSSIER / f"{regime}_hauteur.nc", "zos")
        m, c = moindres_carres(t, zos)
        forme = zos.shape[1:]
        pente, diurne = c[1].reshape(forme), np.hypot(c[2], c[3]).reshape(forme)
        residu = (zos.reshape(len(t), -1) - m @ c).std(axis=0).reshape(forme)
        # Sans pente ni onde diurne : ce que ces termes changent à la fondamentale (ce que coûterait de les ignorer).
        m0 = np.delete(m, [1, 2, 3], axis=1)
        c0 = np.linalg.pinv(m0) @ zos.reshape(len(t), -1)
        effet = np.abs((c[4] - 1j * c[4 + len(aj.K)]) - (c0[1] - 1j * c0[1 + len(aj.K)])).reshape(forme)
        mer = np.isfinite(zos[0])
        jj, ii = np.nonzero(mer)
        lat_mer, lon_mer = (tr * (ii + 0.5, jj + 0.5))[1], (tr * (ii + 0.5, jj + 0.5))[0]
        brut[regime] = (t, zos, tr, jj, ii, lat_mer, lon_mer)
        etendue = (tr.c, tr.c + tr.a * forme[1], tr.f + tr.e * forme[0], tr.f)
        for ax, champ, nom, vmax in ((axes[rang, 0], pente, "pente (m/jour)", 0.5), (axes[rang, 1], residu, "résidu (m)", 0.15)):
            image = ax.imshow(champ, extent=etendue, aspect=1.5, cmap="RdBu_r" if vmax == 0.5 else "viridis", vmin=-vmax if vmax == 0.5 else 0, vmax=vmax)
            ax.set_title(f"{regime}, {fiche[regime]['debut']:%d/%m/%Y} : hauteur, {nom}")
            figure.colorbar(image, ax=ax, shrink=0.8)
        for site in ("Brest", "Roscoff", "Saint-Malo", "Cherbourg", "Le Havre", "Dieppe", "Boulogne-sur-Mer", "Dunkerque"):
            k = np.argmin((lat_mer - ram[site]["latitude"]) ** 2 + ((lon_mer - ram[site]["longitude"]) * 0.65) ** 2)
            lignes.append([regime, site, f"{pente[jj[k], ii[k]]:+.2f}", f"{diurne[jj[k], ii[k]]:.2f}", f"{residu[jj[k], ii[k]]:.3f}", f"{effet[jj[k], ii[k]]:.3f}"])
        lignes.append([regime, "**toute la mer, médiane (95e centile)**", f"{np.nanmedian(pente):+.2f} ({np.nanpercentile(np.abs(pente), 95):.2f})",
                       f"{np.nanmedian(diurne):.2f} ({np.nanpercentile(diurne, 95):.2f})", f"{np.nanmedian(residu):.3f} ({np.nanpercentile(residu, 95):.3f})",
                       f"{np.nanmedian(effet):.3f} ({np.nanpercentile(effet, 95):.3f})"])
    figure.savefig(RAPPORTS / "maree_reelle_calme.png", dpi=110)
    plt.close(figure)
    tableau(["journée", "point de mer le plus proche de", "pente (m/jour)", "onde diurne (m)", "résidu (m)", "effet sur la fondamentale (m)"], lignes)

    # ---- 2. Niveaux aux ports contre les Références Altimétriques Maritimes.
    print("## 2. Niveaux aux ports (RAM du SHOM, édition 2025)\n")
    t, zos, tr, jj, ii, lat_mer, lon_mer = brut["VE"]
    x_mer, y_mer = geo.geo_vers_monde(lat_mer, lon_mer)
    def lieu(lat, lon):
        """Position Lambert, distance à la mer du modèle, PM et BM aux coefficients 95 et 45, ZH et PM95 du monde en un point."""
        x, y = geo.geo_vers_monde(np.float64(lat), np.float64(lon))
        return {"x": float(x), "y": float(y), "distance": float(np.hypot(x_mer - x, y_mer - y).min()),
                "ve": modele(lat, lon, 95.0), "me": modele(lat, lon, 45.0), "zh": surface(zh, lat, lon), "pm95": surface(pm95, lat, lon)}

    ports, ecarts = {}, []
    for site, r in ram.items():
        if not (emprise["sud"] <= r["latitude"] <= emprise["nord"] and emprise["ouest"] <= r["longitude"] <= emprise["est"]):
            continue
        ports[site] = {**r, **lieu(r["latitude"], r["longitude"])}
        distance, ve, me = ports[site]["distance"], ports[site]["ve"], ports[site]["me"]
        if distance <= DISTANCE_MAX and np.isfinite([r[c] for c in ("pmve", "pmme", "nm", "bmme", "bmve", "pbma")]).all():
            ecarts.append([ve["pm"] - (r["pmve"] - r["nm"]), ve["bm"] - (r["bmve"] - r["nm"]), me["pm"] - (r["pmme"] - r["nm"]),
                           me["bm"] - (r["bmme"] - r["nm"]), ports[site]["zh"] + r["nm"], ports[site]["zh"] - (r["pbma"] - r["nm"])])

    def ligne_ram(site):
        p = ports[site]
        return [site, f"{p['distance'] / 1000:.1f}",
                *(f"{v:+.2f} ({v - (p[c] - p['nm']):+.2f})" for v, c in ((p["ve"]["pm"], "pmve"), (p["ve"]["bm"], "bmve"), (p["me"]["pm"], "pmme"), (p["me"]["bm"], "bmme"))),
                f"{p['ve']['pm'] - p['ve']['bm']:.2f} ({p['ve']['pm'] - p['ve']['bm'] - p['pmve'] + p['bmve']:+.2f})",
                f"{p['me']['pm'] - p['me']['bm']:.2f} ({p['me']['pm'] - p['me']['bm'] - p['pmme'] + p['bmme']:+.2f})",
                f"{p['zh']:+.2f} ({p['zh'] + p['nm']:+.2f} ; {p['zh'] - p['pbma'] + p['nm']:+.2f})", f"{p['pm95']:+.2f}"]

    titres = ["port", "mer du modèle (km)", "PM 95", "BM 95", "PM 45", "BM 45", "marnage 95", "marnage 45", "ZH du monde (écart au ZH du SHOM ; à sa PBMA)", "PM95 du monde"]
    print("Cotes en m par rapport au niveau moyen ; entre parenthèses, écart modèle − SHOM.\n")
    tableau(titres, [ligne_ram(s) for s in PORTS_DU_TABLEAU])
    e = np.array(ecarts)
    tableau(["sur les %d sites RAM de l'emprise à moins de %g km de la mer du modèle" % (len(e), DISTANCE_MAX / 1000), "PM 95", "BM 95", "PM 45", "BM 45", "ZH − ZH SHOM", "ZH − PBMA SHOM"],
            [["écart moyen (m)", *(f"{v:+.2f}" for v in e.mean(axis=0))], ["écart quadratique moyen (m)", *(f"{v:.2f}" for v in np.sqrt((e**2).mean(axis=0)))],
             ["écart absolu maximal (m)", *(f"{v:.2f}" for v in np.abs(e).max(axis=0))]])
    print("### Estuaire de la Seine\n")
    tableau(titres, [ligne_ram(s) for s in ESTUAIRE])

    # ---- 3. Marées types des marégraphes (2024) : décalage de la PM sur Brest, PM, BM, tenue du plein.
    print("## 3. Marégraphes : marées types de 2024\n")
    hauteurs = {d: maregraphe(d) for d in [*MAREGRAPHES, "douvres"]}
    pm_brest, marnage = pleines_mers(hauteurs["brest"])
    types, lignes = {}, []
    for regime, coefficient in COEFFICIENTS.items():
        suffixe = regime.lower()
        cible = ram["Brest"]["pm" + suffixe] - ram["Brest"]["bm" + suffixe]
        retenues = pm_brest[np.abs(marnage - cible) <= TOLERANCE_MARNAGE]
        for d, h in hauteurs.items():
            site = MAREGRAPHES.get(d)
            lat, lon, nm = (ram[site]["latitude"], ram[site]["longitude"], ram[site]["nm"]) if site else (*DOUVRES, 0.0)
            o, mo = maree_type(h, retenues), modele(lat, lon, coefficient)
            types[regime, d] = (o, nm, lat, lon)
            ecart_dec = float(decalage((mo["decalage_min"] - o["decalage_min"]) * 60)) / 60
            lignes.append([regime, site or "Douvres (BODC)", o["n"], f"{o['decalage_min']:+.0f}", f"{mo['decalage_min']:+.0f} ({ecart_dec:+.0f})",
                           f"{o['pm'] - nm:+.2f}", f"{mo['pm']:+.2f} ({mo['pm'] - o['pm'] + nm:+.2f})", f"{o['bm'] - nm:+.2f}", f"{mo['bm']:+.2f} ({mo['bm'] - o['bm'] + nm:+.2f})",
                           f"{o['t10']:.0f} / {o['t20']:.0f}", f"{mo['t10']:.0f} / {mo['t20']:.0f}"])
    print(f"Marées de 2024 dont le marnage à Brest vaut celui des RAM à ±{TOLERANCE_MARNAGE:g} m ; médianes ; entre parenthèses, écart modèle − observé.\n")
    tableau(["régime", "marégraphe", "marées", "PM − PM Brest observé (min)", "modèle (min)", "PM observée (m/NM)", "modèle", "BM observée (m/NM)", "modèle",
             "tenue observée à 10 / 20 cm (min)", "modèle"], lignes)

    # ---- 4. Tenue du plein au Havre en vives-eaux.
    print("## 4. Tenue du plein au Havre, coefficient 95\n")
    o, nm, lat, lon = types["VE", "le_havre"]
    h_modele = courbes(sc, lat, lon, 95.0)[0, :, 0]
    i_pm = int(h_modele.argmax())
    heures = decalage(TAU - TAU[i_pm]) / 3600  # heures autour de la PM du Havre du modèle
    ordre = np.argsort(heures)
    # Journée du produit au point de mer le plus proche, non tidal retiré, repliée sur le cycle, avec les termes du scénario ; et la même avec 3 termes, l'ancien format.
    k = np.argmin(np.hypot(x_mer - ports["Le Havre"]["x"], y_mer - ports["Le Havre"]["y"]))
    serie = zos[:, jj[k], ii[k]]
    t_pm_brest = (np.datetime64(entete["source"]["VE"]["pm_reference"][:19]) - np.datetime64(entete["source"]["VE"]["debut"][:19])) / np.timedelta64(1, "s")
    lignes = [[f"scénario VE ({len(aj.K)} termes), coefficient 95", f"{h_modele.max():+.2f}", f"{h_modele.min():+.2f}", *(f"{resume(h_modele, 10.0)[c]:.0f}" for c in ("t10", "t20"))]]
    courbes_produit = {}
    for n in (3, len(aj.K)):
        m, c = moindres_carres(t, serie, n)
        if n == len(aj.K):
            detide = serie - m[:, :4] @ c[:4, 0]  # le produit, moins constante, pente et onde diurne
        k_n = np.arange(1, n + 1)
        h_n = (np.exp(1j * aj.OMEGA * np.outer(TAU + t_pm_brest, k_n)) @ (c[4:4 + n, 0] - 1j * c[4 + n:, 0])).real
        courbes_produit[n] = h_n
        r = resume(h_n, 10.0)
        lignes.append([f"journée du produit ({fiche['VE']['coefficient']:g}), point de mer à {ports['Le Havre']['distance'] / 1000:.1f} km, {n} termes",
                       f"{r['pm']:+.2f}", f"{r['bm']:+.2f}", f"{r['t10']:.0f}", f"{r['t20']:.0f}"])
        lignes[-1].append(f"{np.std(serie - m @ c[:, 0]):.3f}")
    lignes[0].append("")
    lignes.append([f"marégraphe du Havre (REFMAR), {o['n']} marées de 2024, médiane", f"{o['pm'] - nm:+.2f}", f"{o['bm'] - nm:+.2f}", f"{o['t10']:.0f}", f"{o['t20']:.0f}", ""])
    lignes.append(["RAM du SHOM, coefficient 95", f"{ram['Le Havre']['pmve'] - nm:+.2f}", f"{ram['Le Havre']['bmve'] - nm:+.2f}", "", "", ""])
    tableau(["courbe au Havre", "PM (m/NM)", "BM (m/NM)", "à moins de 10 cm de la PM (min)", "à moins de 20 cm (min)", "résidu de l'ajustement (m)"], lignes)
    # Durée du montant et du perdant (de BM à PM, de PM à BM).
    montant = float(decalage(TAU[i_pm] - TAU[int(h_modele.argmin())])) % PERIODE / 60
    mediane = np.median(o["cycles"], axis=0)
    print(f"Montant du modèle : {montant:.0f} min, perdant : {PERIODE / 60 - montant:.0f} min. Marégraphe (courbe médiane, PM au milieu du plein à 10 cm) : voir la figure.\n")
    figure, axes = plt.subplots(1, 2, figsize=(14, 5.5), constrained_layout=True)
    # Les marées observées sont calées sur leur propre PM de Brest ; le modèle l'est par son décalage Brest → Le Havre.
    # Écart ramené dans le cycle : la PM du Havre observée précède celle de Brest (−360 min), celle du modèle est comptée après.
    h_obs = decalage((10.0 * np.arange(75) - 370 + o["centre_min"] - modele(lat, lon, 95.0)["decalage_min"]) * 60) / 3600
    ordre_obs = np.argsort(h_obs)
    for ax, limites in zip(axes, ((-6.3, 6.3), (-3.0, 3.0))):
        for c in o["cycles"]:
            ax.plot(h_obs[ordre_obs], c[ordre_obs] - nm, color="0.8", lw=0.5)
        ax.plot(h_obs[ordre_obs], mediane[ordre_obs] - nm, color="k", lw=2, label=f"marégraphe du Havre, {o['n']} marées de 2024 de vives-eaux (médiane ; chaque marée en gris)")
        ax.plot(heures[ordre], h_modele[ordre], color="C3", lw=2, label=f"scénario VE, coefficient 95 ({len(aj.K)} termes)")
        ax.plot(heures[ordre], courbes_produit[3][ordre], color="C0", lw=1.2, ls="--", label="journée du produit, 3 termes (ancien format)")
        ax.plot(decalage(t - t_pm_brest - TAU[i_pm]) / 3600, detide, ".", color="C0", ms=4, label="journée du produit, valeurs au quart d'heure, non tidal retiré")
        ax.set_xlim(*limites)
        ax.set_xlabel("heures autour de la PM du Havre du scénario (les observations calées par la PM de Brest)")
        ax.set_ylabel("hauteur (m au-dessus du niveau moyen)")
        ax.grid(alpha=0.3)
    axes[1].set_ylim(1.5, 3.6)
    axes[0].legend(fontsize=8, loc="lower center")
    axes[0].set_title("Le Havre, vives-eaux : un cycle")
    axes[1].set_title("Le plein")
    figure.savefig(RAPPORTS / "maree_reelle_le_havre.png", dpi=110)
    plt.close(figure)

    # ---- 5. Courants contre l'atlas 2D du SHOM, aux mêmes heures-marée.
    print("## 5. Courants (atlas 2D du SHOM)\n")
    lignes, ensemble = [], []
    figure, axes = plt.subplots(3, 4, figsize=(16, 10), constrained_layout=True)
    cases = iter(axes.flat)
    for fichier, (site, points) in ATLAS_POINTS.items():
        lat_a, lon_a, u_a, v_a, sur_bm = lire_atlas(ATLAS / fichier)
        nom_atlas = fichier.split("_R")[-1].split("-5min")[0]
        for rang, (regime, coefficient) in enumerate(COEFFICIENTS.items()):
            h_ref = courbes(sc, ram[site]["latitude"], ram[site]["longitude"], coefficient)[0, :, 0]
            tau = TAU[h_ref.argmin() if sur_bm else h_ref.argmax()] + 300.0 * np.arange(145) - 6 * 3600  # −6 h à +6 h autour de la référence
            # Ensemble de l'atlas : une maille sur 6, là où l'atlas a de l'eau.
            la, lo = np.meshgrid(lat_a[::6], lon_a[::6], indexing="ij")
            ua, va = u_a[rang][:, ::6, ::6], v_a[rang][:, ::6, ::6]
            eau = np.isfinite(ua).all(axis=0)
            _, um, vm = courbes(sc, la[eau], lo[eau], coefficient, tau)
            eqm = np.sqrt(((um - ua[:, eau]) ** 2 + (vm - va[:, eau]) ** 2).mean(axis=0))
            vmax_a, vmax_m = np.hypot(ua[:, eau], va[:, eau]).max(axis=0), np.hypot(um, vm).max(axis=0)
            ensemble.append([nom_atlas, f"{coefficient:g}", int(eau.sum()), f"{np.median(vmax_a):.2f}", f"{np.median(vmax_m):.2f}", f"{np.median(vmax_m / vmax_a):.2f}",
                             f"{np.median(eqm):.2f}", f"{np.percentile(eqm, 90):.2f}"])
            for nom, (lat, lon) in points.items():
                # Maille d'eau de l'atlas la plus proche du point.
                jj_a, ii_a = np.nonzero(np.isfinite(u_a[rang]).all(axis=0))
                k = np.argmin((lat_a[jj_a] - lat) ** 2 + ((lon_a[ii_a] - lon) * 0.65) ** 2)
                ua1, va1 = u_a[rang][:, jj_a[k], ii_a[k]], v_a[rang][:, jj_a[k], ii_a[k]]
                _, um1, vm1 = courbes(sc, lat_a[jj_a[k]], lon_a[ii_a[k]], coefficient, tau)[:, :, 0]
                na, nm_ = np.hypot(ua1, va1), np.hypot(um1, vm1)
                ia, im = int(na.argmax()), int(nm_.argmax())
                lignes.append([nom, f"{lat_a[jj_a[k]]:.3f} N {lon_a[ii_a[k]]:+.3f} E", f"{coefficient:g}",
                               f"{na[ia]:.2f} au {np.degrees(np.arctan2(ua1[ia], va1[ia])) % 360:03.0f} à {(ia - 72) * 5:+d} min",
                               f"{nm_[im]:.2f} au {np.degrees(np.arctan2(um1[im], vm1[im])) % 360:03.0f} à {(im - 72) * 5:+d} min",
                               f"{np.sqrt(((um1 - ua1) ** 2 + (vm1 - va1) ** 2).mean()):.2f}"])
                if regime == "VE":
                    ax = next(cases)
                    heures_a = (np.arange(145) - 72) / 12
                    ax.plot(heures_a, na, "k", label="atlas SHOM, vitesse")
                    ax.plot(heures_a, nm_, "C3", label="scénario VE, vitesse")
                    ax.plot(heures_a, ua1, "k:", heures_a, um1, "C3:", lw=1)
                    ax.plot(heures_a, va1, "k--", heures_a, vm1, "C3--", lw=1)
                    ax.set_title(f"{nom}\n(heures autour de la {'BM' if sur_bm else 'PM'} de {site})", fontsize=9)
                    ax.grid(alpha=0.3)
    axes.flat[0].legend(fontsize=7, title="pointillé : vers l'Est ; tirets : vers le Nord", title_fontsize=7)
    for ax in cases:
        ax.set_axis_off()
    figure.suptitle("Courant de surface, coefficient 95 (m/s) : atlas 2D du SHOM et scénario VE")
    figure.savefig(RAPPORTS / "maree_reelle_courants.png", dpi=110)
    plt.close(figure)
    print("Vitesse maximale (m/s), direction vers laquelle porte le courant (vraie) et instant par rapport à la référence de l'atlas ; écart quadratique moyen du vecteur sur les 145 instants.\n")
    tableau(["point", "maille de l'atlas", "coefficient", "atlas SHOM", "scénario", "écart quadratique moyen (m/s)"], lignes)
    tableau(["atlas", "coefficient", "mailles comparées", "vitesse maximale médiane, atlas (m/s)", "scénario (m/s)", "rapport médian scénario / atlas",
             "écart quadratique moyen médian (m/s)", "9e décile (m/s)"], ensemble)

    # ---- 6. Niveaux du Havre pour la fiche de zone, et liste des ports de marée.
    p = ports["Le Havre"]
    print("## 6. Niveaux du Havre pour la fiche de zone\n")
    print(f"zh = {p['zh']:+.2f} m et pm95 = {p['pm95']:+.2f} m par rapport au niveau moyen, au site RAM « Le Havre » ({p['latitude']} N, {p['longitude']} E) ;"
          f" SHOM : zh = {-p['nm']:+.2f}, PBMA = {p['pbma'] - p['nm']:+.2f}, pm95 = {p['pmve'] - p['nm']:+.2f}.\n")
    # Ports anglais : niveaux lus sur le modèle (aucune RAM du SHOM à comparer), au point de mer le plus proche.
    anglais = {nom: {"latitude": lat, "longitude": lon, "source_position": src, **lieu(lat, lon)} for nom, lat, lon, src in ports_anglais()}
    nm_odn = lire_nm_odn()
    for nom, p in anglais.items():
        if nom in nm_odn:
            p["nm_odn_m"] = nm_odn[nom][2]
    tous = {**{s: {**p, "source_niveaux": "RAM"} for s, p in ports.items()}, **{s: {**p, "source_niveaux": "modèle"} for s, p in anglais.items()}}
    liste = [{"nom": site, "latitude": p["latitude"], "longitude": p["longitude"], "x": round(p["x"], 1), "y": round(p["y"], 1),
              "decalage_pm_me_s": round(p["me"]["decalage_min"] * 60), "decalage_pm_ve_s": round(p["ve"]["decalage_min"] * 60),
              "distance_mer_modele_m": round(p["distance"]), "source_niveaux": p["source_niveaux"],
              **({"source_position": p["source_position"]} if "source_position" in p else {}),
              **({"nm_odn_m": p["nm_odn_m"]} if "nm_odn_m" in p else {})}
             for site, p in sorted(tous.items(), key=lambda sp: sp[1]["x"]) if p["distance"] <= DISTANCE_MAX]
    assert abs(ports["Brest"]["ve"]["decalage_min"]) < 0.5 and abs(ports["Brest"]["me"]["decalage_min"]) < 0.5  # Brest est l'origine
    (dossier / "ports.json").write_text(json.dumps({
        "format": "maree_ports", "version": 1, "reference": "Brest", "periode_s": PERIODE,
        "decalage": "heure de la PM du port moins heure de la PM de Brest, en secondes, dans [-periode_s/2, periode_s/2[, aux coefficients 45 (me) et 95 (ve), d'après les scénarios ME et VE",
        "positions": "latitude et longitude WGS84 en degrés ; x, y en mètres Lambert Manche",
        "source": {"ports": "SHOM, Références Altimétriques Maritimes, édition 2025 (sites de l'emprise à moins de %g m de la mer du modèle) ; ports anglais : position citée par port (source_position), source_niveaux = « modèle » (niveaux lus sur maree/VE, ME, ZH, PM95, sans comparaison aux RAM) ; nm_odn_m : niveau moyen en m ODN du marégraphe, d'après les fiches de zone, à part du NM du modèle" % DISTANCE_MAX,
                   "decalages": "scénarios maree/ME et maree/VE"},
        "ports": liste}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    ecartes = [s for s, p in tous.items() if p["distance"] > DISTANCE_MAX]
    print(f"maree/ports.json : {len(liste)} ports ({len(anglais)} anglais proposés) ; {len(ecartes)} sites écartés (à plus de {DISTANCE_MAX / 1000:g} km de la mer du modèle) : "
          + ", ".join(ecartes))


if __name__ == "__main__":
    main()

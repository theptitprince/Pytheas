# ETDEL © 2026 — marée du fleuve : PM du coefficient 95 de la Seine aval d'après les marégraphes de HAROPA (Hub'Eau)
"""Surfaces de marée dans la Seine (docs/30_monde.md, § 7.7.4 ; tâche monde_seine_eau_maree), après maree_ajuster, qui
l'appelle en fin de course :

    python -m outils.monde_socle.maree_fleuve

Le produit Copernicus n'a plus de mer à l'est de Honfleur : ZH et PM95 y sont prolongés de proche en proche
(maree_ajuster.prolonger : ZH à −4,99 m NM, PM95 de Honfleur à plat). L'outil refait la PM95 du fleuve d'après les
hauteurs Hub'Eau (sources/telechargements/hubeau_maregraphes_haropa, un mois au pas de 5 min) et garde le ZH.

- Zéro des hauteurs Hub'Eau : le référentiel des stations ne le donne pas (champs altimétriques vides, requête du
  20/11/2026 ; `code_systeme_alti_serie` = 31 non documenté). Recoupé : c'est le ZH de Honfleur des RAM 2025 (cote
  marine du Havre, −4,379 m IGN69), à ± 0,2 m. Moyenne du mois à Honfleur 5,21 m ; REFMAR Honfleur (ZH du port) 5,30 m
  à la même saison 2025, 5,02 à 5,20 m par mois de juin 2025 à février 2026 ; RAM NM 5,03 m. Le Havre embouchure 5,21 m,
  Balise A (REFMAR) 5,00 m à la même saison 2024. Fatouville − Honfleur : +0,046 m dans REFMAR (ZH de chaque port, 11
  mois), +0,050 m dans Hub'Eau : même zéro aux deux.
- PM95 : pour chaque marée, PM de la station moins PM de Honfleur de la même marée (dans les 5 h qui suivent) ; écart
  régressé linéairement sur le marnage du Havre embouchure (substitut du coefficient, absent de Hub'Eau), évalué au
  marnage du coefficient 95 du Havre (MARNAGE_95) ; ESTIME. L'écart s'ajoute à la PM95 de la surface à la station de
  Honfleur : raccord continu, sans dépendre du zéro ni de la surcote du mois, communs aux stations.
- ZH : le zéro des cartes du fleuve, la cote marine du Havre, plat. Sûr à Honfleur (RAM) et à Fatouville (REFMAR,
  ci-dessus) ; en amont, aucune source du disque (BathyElli s'arrête à 0,27° E, la carte 7419 n'est pas lue) : ESTIME.
  La surface vaut −4,99 m NM dans le fleuve, à 4 cm de la cote marine ramenée au NM de Honfleur (−4,379 − 0,651) :
  gardée telle quelle, au bit. Toutes les basses mers du mois sont au-dessus (1,35 m à Honfleur, 3,23 m à Caudebec).
- Entre stations : interpolation linéaire en abscisse le long de l'axe OSM « La Seine » (osm_overpass_seine_axe), en
  mètres depuis Honfleur vers l'amont ; en amont de la dernière station, sa valeur.
- Nœuds refaits : les quatre coins de la maille de 1 500 m de chaque point de l'eau du fleuve (config/region_manche.toml,
  [seine]) en amont de la station de Honfleur et à l'ouest du bord Est de la tuile 9/256/174, moins ceux qu'une maille
  de mer du produit Copernicus touche (valeurs ajustées, jamais retouchées). Tout autre nœud ne change pas au bit.
Deux exécutions donnent les mêmes octets ; la PM95 de base est recalculée depuis VE et ME comme dans maree_ajuster.
"""

import json
import tomllib

import numpy as np
import pyogrio.raw
import shapely

from maree import evaluation
from outils.chemins import CONFIG, RACINE, SOURCES
from outils.monde_socle import maree_ajuster as aj
from outils.monde_socle.maree_telecharger import DOSSIER
from pytheas.commun import geo

HUBEAU = SOURCES / "telechargements" / "hubeau_maregraphes_haropa"
AXE = SOURCES / "telechargements" / "osm_overpass_seine_axe" / "seine_axe.json"
REFERENCE = "H722011001"   # Le Havre embouchure : marnage de chaque marée
# Stations d'aval en amont, jusqu'à la première au-delà du bord Est de la tuile (Caudebec, 0,714° E) ; codes Hub'Eau.
STATIONS = {"Honfleur": "H704011001", "Fatouville-Grestain": "H700011001", "Tancarville": "H514011001",
            "Petiville Saint-Léonard": "H512014001", "Aizier": "H512013001", "Vatteville-la-Rue": "H512012001",
            "Caudebec-en-Caux": "H512011001"}
MARNAGE_95 = 8.00 - 1.25   # m : RAM 2025, Le Havre, PMVE − BMVE, soit le marnage du coefficient 95
BORD_EST = 0.703125        # ° E : bord Est de la tuile 9/256/174 (outils/monde_3d/pyramide.bornes(9, 256, 174))
PAS_EAU = 100.0            # m : ESTIME, un quinzième de la maille ; semis de l'eau du fleuve pour choisir les nœuds
JOURS = 29.53              # j : un mois lunaire, pour la moyenne du niveau


def serie(code: str):
    """Instants (s), hauteurs (m au-dessus du zéro Hub'Eau), latitude et longitude d'une station."""
    donnees = json.loads((HUBEAU / f"{code}.json").read_text(encoding="utf-8"))["data"]
    t = np.array([np.datetime64(d["date_obs"][:-1], "s").astype("int64") for d in donnees], float)
    return t, np.array([d["resultat_obs"] for d in donnees]) / 1000.0, donnees[0]["latitude"], donnees[0]["longitude"]


def pleines_mers(t, h) -> list[tuple[float, float]]:
    """PM : maximum à ± 3 h, une par marée (8 h d'écart au moins ; la tenue du plein n'en fait qu'une)."""
    pm = []
    for k in range(len(h)):
        if h[k] >= h[np.abs(t - t[k]) < 3 * 3600].max() and (not pm or t[k] - pm[-1][0] > 8 * 3600):
            pm.append((t[k], h[k]))
    return pm


def extreme(t, h, debut: float, fin: float, fonction):
    """(instant, hauteur) de l'extrême de [debut, fin] ; None si la série y a un trou (moins de 80 % des pas de 5 min)
    ou si l'extrême tombe au bord (il est hors de la fenêtre)."""
    k = np.flatnonzero((t >= debut) & (t <= fin))
    if len(k) < 0.8 * (fin - debut) / 300:
        return None
    i = k[fonction(h[k])]
    return None if i in (k[0], k[-1]) else (t[i], h[i])


def axe() -> shapely.LineString:
    """Axe OSM « La Seine » en Lambert Manche, orienté de Honfleur vers l'amont."""
    elements = json.loads(AXE.read_text(encoding="utf-8"))["elements"]
    noeuds = {e["id"]: (e["lon"], e["lat"]) for e in elements if e["type"] == "node"}
    ligne = shapely.line_merge(shapely.union_all([shapely.LineString([noeuds[n] for n in e["nodes"]])
                                                  for e in elements if e["type"] == "way"]))
    assert ligne.geom_type == "LineString", "axe de la Seine en plusieurs morceaux"
    lon, lat = np.array(ligne.coords).T
    if lon[0] > lon[-1]:
        lon, lat = lon[::-1], lat[::-1]
    return shapely.LineString(np.column_stack(geo.geo_vers_monde(lat, lon)))


def moyenne(t, h, grille) -> float:
    return float(np.interp(grille, t, h).mean())


def niveaux() -> dict[str, dict]:
    """Par station : abscisse (m), écart de PM95 à Honfleur et son résidu, nombre de marées, écart de niveau moyen à
    Honfleur sur le mois, moyenne du mois et plus basse mer (m au-dessus du zéro Hub'Eau)."""
    ligne = axe()
    t_r, h_r, *_ = serie(REFERENCE)
    marnage = {}
    for tp, hp in pleines_mers(t_r, h_r):
        bm = extreme(t_r, h_r, tp + 2 * 3600, tp + 9 * 3600, np.argmin)
        if bm:
            marnage[tp] = hp - bm[1]
    t_h, h_h, *_ = serie(STATIONS["Honfleur"])
    marees = [(th, hh, marnage[tp]) for th, hh in pleines_mers(t_h, h_h) for tp in marnage if th - 2 * 3600 <= tp <= th + 3600]
    sortie = {}
    for nom, code in STATIONS.items():
        t, h, lat, lon = serie(code)
        x, y = geo.geo_vers_monde(np.array([lat]), np.array([lon]))
        ecarts = []
        for th, hh, m in marees:
            pm = extreme(t, h, th - 1800, th + 5 * 3600, np.argmax)
            if pm:
                ecarts.append((m, pm[1] - hh))
        m, e = np.array(ecarts).T
        pente, origine = np.polyfit(m, e, 1)
        commun = np.arange(max(t[0], t_h[0]), min(t[-1], t_h[-1]), 300.0)
        mois = np.arange(t[0], min(t[0] + JOURS * 86400, t[-1]), 300.0)
        sortie[nom] = {"abscisse": ligne.project(shapely.Point(x[0], y[0])), "pm95": origine + pente * MARNAGE_95,
                       "residu": float(np.std(e - (origine + pente * m))), "marees": len(e),
                       "moyenne": moyenne(t, h, commun) - moyenne(t_h, h_h, commun), "moyenne_mois": moyenne(t, h, mois),
                       "bm_min": float(h.min()), "pm_max": float(h.max()), "latitude": lat, "longitude": lon}
    return sortie


def eau_seine(boite=None) -> dict[str, shapely.Geometry]:
    """{relation/… : eau du fleuve en Lambert Manche} : surfaces OSM de [seine] (config/region_manche.toml), bornées à `boite` (ouest,
    sud, est, nord en degrés) si elle est donnée."""
    seine = tomllib.loads((CONFIG / "region_manche.toml").read_text(encoding="utf-8"))["seine"]
    meta, _, wkb, valeurs = pyogrio.raw.read(SOURCES / seine["osm"], layer="multipolygons", where="natural = 'water'",
                                             bbox=boite or tuple(seine["boite"]))
    champs = [dict(zip(meta["fields"], ligne)) for ligne in zip(*valeurs)]
    cles = [f"relation/{c['osm_id']}" if c["osm_id"] else f"way/{c['osm_way_id']}" for c in champs]
    morceaux = {k: g for k, g in zip(cles, shapely.from_wkb(wkb)) if k in seine["eau"]}
    assert boite or sorted(morceaux) == sorted(seine["eau"]), f"surfaces de [seine].eau absentes de l'extrait : {morceaux}"
    return {k: shapely.transform(g, lambda p: np.column_stack(geo.geo_vers_monde(p[:, 1], p[:, 0])).round(2))
            for k, g in sorted(morceaux.items())}


def noeuds_du_fleuve(g: dict, ligne, depuis: float) -> np.ndarray:
    """Masque [ny, nx] des nœuds à refaire (voir l'en-tête)."""
    eau = shapely.union_all(list(eau_seine().values()))
    x0, y0, x1, y1 = eau.bounds
    px, py = (v.ravel() for v in np.meshgrid(np.arange(x0, x1, PAS_EAU) + PAS_EAU / 2, np.arange(y0, y1, PAS_EAU) + PAS_EAU / 2))
    dedans = shapely.contains_xy(eau, px, py)
    px, py = px[dedans], py[dedans]
    _, lon = geo.monde_vers_geo(px, py)
    garde = (shapely.line_locate_point(ligne, shapely.points(px, py)) > depuis) & (lon <= BORD_EST)
    i = np.floor((px[garde] - g["x0"]) / g["pas"]).astype(int)
    j = np.floor((py[garde] - g["y0"]) / g["pas"]).astype(int)
    masque = np.zeros((g["ny"], g["nx"]), bool)
    for di in (0, 1):
        for dj in (0, 1):
            masque[j + dj, i + di] = True
    _, zos, transformation = aj.lire(DOSSIER / "VE_hauteur.nc", "zos")
    x, y = aj.noeuds(g)
    lat, lon = geo.monde_vers_geo(x, y)
    colonne, rang = ~transformation * (lon, lat)
    mer = evaluation.bilineaire(np.isfinite(zos[0]).astype(float), colonne - 0.5, rang - 0.5) > 0   # comme vers_grille
    return masque & ~mer


def main() -> None:
    dossier = RACINE / "maree"
    sc = evaluation.charger(dossier)
    g = {k: sc[k] for k in ("x0", "y0", "pas", "nx", "ny")}
    x, y = aj.noeuds(g)
    base = aj.extremes(evaluation.amplitudes(sc, x, y, 95.0)[0])[1].astype("<f4")   # celle de maree_ajuster.produire
    zh = aj.extremes(evaluation.amplitudes(sc, x, y, 120.0)[0])[0].astype("<f4")
    ok = np.array_equal(zh, np.fromfile(dossier / "ZH.f32", "<f4").reshape(zh.shape))
    print(f"  {'ok' if ok else 'ÉCART'} : ZH.f32 égal au bit à celui de maree_ajuster (gardé dans le fleuve)")
    assert ok
    stations, ligne = niveaux(), axe()
    print("Stations Hub'Eau (m ; écarts à Honfleur ; PM95 : marnage du Havre de "
          f"{MARNAGE_95:.2f} m ; moyenne et extrêmes du mois au-dessus du zéro Hub'Eau, la cote marine du Havre) :")
    for nom, s in stations.items():
        print(f"  {nom:24s} {s['abscisse'] / 1000:6.2f} km : PM95 {s['pm95']:+.3f} (résidu {s['residu']:.3f}, "
              f"{s['marees']} marées) ; niveau moyen {s['moyenne']:+.3f} ; moyenne du mois {s['moyenne_mois']:.2f}, "
              f"PM la plus haute {s['pm_max']:.2f}, BM la plus basse {s['bm_min']:.2f}")
    honfleur = stations["Honfleur"]
    hx, hy = geo.geo_vers_monde(np.array([honfleur["latitude"]]), np.array([honfleur["longitude"]]))
    reference = float(evaluation.bilineaire(base, (hx - g["x0"]) / g["pas"], (hy - g["y0"]) / g["pas"])[0])
    masque = noeuds_du_fleuve(g, ligne, honfleur["abscisse"])
    abscisses = shapely.line_locate_point(ligne, shapely.points(x[masque], y[masque]))
    pm95 = base.copy()
    pm95[masque] = reference + np.interp(abscisses, [s["abscisse"] for s in stations.values()],
                                         [s["pm95"] for s in stations.values()])
    ok = np.array_equal(pm95[~masque], base[~masque])
    print(f"  {'ok' if ok else 'ÉCART'} : {masque.sum()} nœuds du fleuve refaits, de {reference:+.3f} m NM (surface à la "
          f"station de Honfleur) à {pm95[masque].min():+.3f} ; les {(~masque).sum()} autres égaux au bit")
    assert ok
    for nom in ("ZH", "PM95"):
        entete = json.loads((dossier / f"{nom}.json").read_text(encoding="utf-8"))
        entete = {k: v for k, v in entete.items() if k not in ("donnees", "type", "forme", "fleuve")}
        entete["fleuve"] = ("Seine en amont de Honfleur : PM95 d'après les marégraphes Hub'Eau de HAROPA (écart de PM à "
                            "Honfleur au coefficient 95, interpolé le long de l'axe OSM), ZH gardé (cote marine du Havre) ; "
                            "outils/monde_socle/maree_fleuve.py") if nom == "PM95" else (
            "Seine en amont de Honfleur : gardé, cote marine du Havre (zéro des cartes du fleuve), à 4 cm près ; "
            "outils/monde_socle/maree_fleuve.py")
        aj.ecrire(dossier, nom, pm95 if nom == "PM95" else zh, entete)
    print(f"écrit dans {dossier} : PM95 (fleuve), ZH (inchangé) et leurs en-têtes")


if __name__ == "__main__":
    main()

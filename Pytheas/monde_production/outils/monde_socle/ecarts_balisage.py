# ETDEL © 2026 — écarts de balisage sur la fenêtre de la baie de Seine : OpenSeaMap ↔ SHOM, feux fixes ↔ ouvrages OSM
"""Mesure du socle (docs/30_monde.md, § 7.13.1, étape 6), qui confirme ou annule le choix des positions SHOM (§ 7.4.1).

    python -m outils.monde_socle.ecarts_balisage

Sur la fenêtre de démarrage (config/region_manche.toml) :
- chaque marque du SHOM (bouées BOY*, balises BCN*, feux fixes) est appariée à son pendant d'OpenSeaMap : même classe
  S-57, plus proches voisins réciproques à moins de RAYON_M ; écart = OSM − SHOM en Lambert Manche (dE vers l'Est,
  dN vers le Nord grille) ;
- chaque feu fixe, du SHOM et d'OpenSeaMap, est mesuré à l'ouvrage OSM le plus proche (jetée, digue, épi, quai, phare,
  tour, trait de côte ; lignes et surfaces seulement, un feu dans une surface est à 0 m).
Un feu fixe est un feu qui n'est pas sur une bouée ; une balise lumineuse compte comme balise et comme feu fixe.
Sorties dans build/ecarts_balisage/ : marques.csv (une ligne par paire ou par marque sans pendant), feux_ouvrages.csv,
statistiques.txt. OpenSeaMap est lu dans les extraits régionaux de Geofabrik, découpés près de la côte : une marque du
SHOM au large y est sans pendant sans manquer pour autant à OpenSeaMap.
"""

import csv
import re
import tomllib

import numpy as np
import pyogrio.raw
import pyproj
import shapely
from pytheas.commun import geo

from outils.chemins import BUILD, CONFIG, SOURCES

TELECHARGEMENTS = SOURCES / "telechargements"
SHOM = TELECHARGEMENTS / "shom_balisage/extrait/BALISAGE/GPKG/balisage.gpkg"
PBF = [TELECHARGEMENTS / "osm_geofabrik" / f"{region}-261102.osm.pbf" for region in ("basse-normandie", "haute-normandie")]
SORTIE = BUILD / "ecarts_balisage"

RAYON_M = 200.0        # ESTIME : au-dessus de l'arrondi d'une position de livre des feux à 0,1' (93 m en latitude, 60 m en longitude, 110 m au plus), sous l'espacement médian des bouées latérales du SHOM dans la fenêtre (304 m)
ACCROCHAGE_M = 20.0    # tolérance d'accrochage d'une marque fixe à son support (§ 7.6.3)
QUELQUES_METRES = 5.0  # ESTIME : « quelques mètres » de l'étape 6, pris à la précision d'un pointé sur orthophoto
PREFIXES = {"buoy": "BOY", "beacon": "BCN"}  # seamark:type d'OpenSeaMap → classe du catalogue S-57 : buoy_lateral → BOYLAT…
SUFFIXES = {"lateral": "LAT", "cardinal": "CAR", "isolated_danger": "ISD", "safe_water": "SAW", "special_purpose": "SPP"}
OUVRAGES = ("pier", "breakwater", "groyne", "quay", "dyke", "lighthouse", "tower")  # valeurs de man_made (wiki OSM)
# Lecture des PBF par le pilote OSM de GDAL : man_made et natural en colonnes, étiquette source gardée (le réglage par
# défaut l'ignore), voies fermées man_made lues comme surfaces.
OSMCONF = """closed_ways_are_polygons=man_made
attribute_name_laundering=yes
[points]
osm_id=yes
attributes=name
other_tags=yes
[lines]
osm_id=yes
attributes=name,man_made,natural
other_tags=no
[multilinestrings]
osm_id=yes
attributes=name
other_tags=no
[multipolygons]
osm_id=yes
osm_way_id=yes
attributes=name,man_made
other_tags=yes
[other_relations]
osm_id=yes
attributes=name
other_tags=no
"""
HSTORE = re.compile(r'"((?:[^"\\]|\\.)*)"=>"((?:[^"\\]|\\.)*)"')


def vers_monde(marques) -> np.ndarray:
    """Marques (ou tableau (n, 2) de lon, lat WGS84) → (x, y) Lambert Manche, en mètres."""
    lonlat = np.array([(m["lon"], m["lat"]) for m in marques] if isinstance(marques, list) else marques).reshape(-1, 2)
    return np.column_stack(geo.geo_vers_monde(lonlat[:, 1], lonlat[:, 0])) if len(lonlat) else lonlat


def distances(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return np.hypot(a[:, None, 0] - b[None, :, 0], a[:, None, 1] - b[None, :, 1])


def lire_shom(couche: str, fenetre) -> list[dict]:
    meta, _, geom, champs = pyogrio.raw.read(SHOM, layer=couche, bbox=fenetre)
    c = dict(zip(meta["fields"], champs))
    return [{"classe": couche.upper(), "detail": couche.upper(), "id": c["inspireid"][i], "nom": (c["objnam"][i] if "objnam" in c else None) or "",
             "source": "", "lon": p.x, "lat": p.y} for i, p in enumerate(shapely.from_wkb(geom))]


def lire_osm(fenetre, conf: str):
    """Marques seamark:* (nœuds, et surfaces ramenées à leur centre) et ouvrages (lignes et surfaces) de la fenêtre."""
    marques, ouvrages = {}, {}
    for pbf in PBF:
        for couche, prefixe in (("points", "n"), ("multipolygons", "a")):
            meta, _, geom, champs = pyogrio.raw.read(pbf, layer=couche, bbox=fenetre, where="other_tags LIKE '%seamark:type%'", CONFIG_FILE=conf)
            c = dict(zip(meta["fields"], champs))
            for i, g in enumerate(shapely.centroid(shapely.from_wkb(geom))):
                e = dict(HSTORE.findall(c["other_tags"][i]))
                ident = prefixe + str(c["osm_id"][i] or c["osm_way_id"][i])
                genre, _, categorie = e["seamark:type"].split(";")[0].partition("_")
                classe = PREFIXES[genre] + SUFFIXES[categorie] if genre in PREFIXES and categorie in SUFFIXES else ""
                marques[ident] = {
                    "classe": classe, "detail": classe, "id": ident, "nom": e.get("seamark:name") or c["name"][i] or "",
                    "source": e.get("source") or e.get("seamark:source") or "", "lon": g.x, "lat": g.y,
                    "feu_fixe": any(k.startswith("seamark:light") for k in e) and genre != "buoy" and e["seamark:type"] not in ("light_vessel", "light_float")}
        for couche, filtre in (("lines", f"man_made IN {OUVRAGES} OR \"natural\" = 'coastline'"), ("multipolygons", f"man_made IN {OUVRAGES}")):
            meta, _, geom, champs = pyogrio.raw.read(pbf, layer=couche, bbox=fenetre, where=filtre, CONFIG_FILE=conf)
            c = dict(zip(meta["fields"], champs))
            for i, g in enumerate(shapely.from_wkb(geom)):
                ident = couche[0] + str(c["osm_id"][i] or c["osm_way_id"][i])
                ouvrages[ident] = (c["man_made"][i] or "coastline", shapely.transform(g, vers_monde))
    return list(marques.values()), ouvrages


def apparier(a: np.ndarray, b: np.ndarray, rayon: float) -> list[tuple[int, int]]:
    """Paires (i, j) de plus proches voisins réciproques à moins de `rayon` ; a et b : (n, 2) en mètres."""
    if not len(a) or not len(b):
        return []
    d = distances(a, b)
    return [(i, j) for i, j in enumerate(d.argmin(axis=1)) if d[:, j].argmin() == i and d[i, j] <= rayon]


def resume(ecarts: np.ndarray) -> str:
    """Décalage moyen en vecteur (± son erreur type), dispersion autour de lui, distances ; `ecarts` : (n, 2), OSM − SHOM en mètres."""
    d, moyen = np.hypot(*ecarts.T), ecarts.mean(axis=0)
    dispersion = np.sqrt(((ecarts - moyen) ** 2).sum(axis=1).mean())
    return (f"{len(d):3d} paires | décalage moyen dE {moyen[0]:+6.1f} m, dN {moyen[1]:+6.1f} m (norme {np.hypot(*moyen):5.1f} ± {dispersion / np.sqrt(len(d)):4.1f} m) | "
            f"dispersion {dispersion:5.1f} m | distance médiane {np.median(d):5.1f} m, 90 % sous {np.percentile(d, 90):5.1f} m, max {d.max():5.1f} m | "
            f"≤ {QUELQUES_METRES:.0f} m : {np.mean(d <= QUELQUES_METRES):4.0%}, ≤ {ACCROCHAGE_M:.0f} m : {np.mean(d <= ACCROCHAGE_M):4.0%}")


def famille(source: str) -> str:
    return "OSM, source NGA Pub. 114" if "NGA" in source else "OSM, source SHOM" if "shom" in source.lower() else "OSM, autre source" if source else "OSM, source non notée"


def main() -> None:
    f = tomllib.loads((CONFIG / "region_manche.toml").read_text(encoding="utf-8"))["fenetre_demarrage"]
    fenetre = (f["ouest"], f["sud"], f["est"], f["nord"])
    SORTIE.mkdir(parents=True, exist_ok=True)
    (SORTIE / "osmconf.ini").write_text(OSMCONF, encoding="ascii")
    lignes = []

    def dire(texte: str) -> None:
        print(texte)
        lignes.append(texte)

    # SHOM : bouées, balises, puis feux fixes. Un feu à secteurs a une ligne par secteur : une position par feu. Le SHOM
    # donne au feu la position exacte de son support : un feu à moins de 1 m d'une bouée est un feu de bouée.
    shom = {"bouées": [m for c in ("boylat", "boycar", "boyisd", "boysaw", "boyspp") for m in lire_shom(c, fenetre)],
            "balises": [m for c in ("bcnlat", "bcncar", "bcnisd", "bcnspp") for m in lire_shom(c, fenetre)]}
    feux = list({(round(m["lon"], 7), round(m["lat"], 7)): m for m in lire_shom("lights", fenetre)}.values())
    au_plus_pres = {p: distances(vers_monde(feux), vers_monde(shom[p])).min(axis=1) for p in shom}
    shom["feux fixes"] = [m | {"classe": "FEU", "detail": "feu sur balise" if balise < 1.0 else "autre feu fixe"}
                          for m, bouee, balise in zip(feux, au_plus_pres["bouées"], au_plus_pres["balises"]) if bouee >= 1.0]

    marques_osm, ouvrages = lire_osm(fenetre, str(SORTIE / "osmconf.ini"))
    osm = {"bouées": [m for m in marques_osm if m["classe"].startswith("BOY")],
           "balises": [m for m in marques_osm if m["classe"].startswith("BCN")],
           "feux fixes": [m | {"classe": "FEU", "detail": "feu sur balise" if m["classe"].startswith("BCN") else "autre feu fixe"} for m in marques_osm if m["feu_fixe"]]}

    dire(f"Fenêtre {fenetre} ; rayon d'appariement {RAYON_M:.0f} m ; écart = OSM − SHOM en Lambert Manche ; ± : erreur type du décalage moyen")
    dire(f"SHOM Balisage maritime : {SHOM.relative_to(TELECHARGEMENTS).as_posix()} ; OpenSeaMap : {', '.join(p.name for p in PBF)}")
    table, geodesie, vide = [], pyproj.Geod(ellps="WGS84"), {"id": "", "nom": "", "source": "", "lat": "", "lon": ""}
    for population in shom:
        a, b = shom[population], osm[population]
        xa, xb = vers_monde(a), vers_monde(b)
        paires = []
        for classe in sorted({m["classe"] for m in a + b}):
            ia, ib = ([i for i, m in enumerate(l) if m["classe"] == classe] for l in (a, b))
            paires += [(ia[i], ib[j]) for i, j in apparier(xa[ia], xb[ib], RAYON_M)]
        ecarts = np.array([xb[j] - xa[i] for i, j in paires])
        seuls_shom, seuls_osm = sorted(set(range(len(a))) - {i for i, _ in paires}), sorted(set(range(len(b))) - {j for _, j in paires})
        dire(f"\n{population.upper()} : {len(a)} au SHOM, {len(b)} dans OpenSeaMap ; sans pendant : {len(seuls_shom)} du SHOM, {len(seuls_osm)} d'OpenSeaMap")
        dire(f"  {'ensemble':25s}{resume(ecarts)}")
        for groupes in ([a[i]["detail"] for i, _ in paires], [famille(b[j]["source"]) for _, j in paires]):
            for g in sorted(set(groupes)):
                dire(f"  {g:25s}{resume(ecarts[[k for k, v in enumerate(groupes) if v == g]])}")
        for (i, j), e in zip(paires, ecarts):
            table.append((population, a[i], b[j], e))
            # Contrôle : la distance du plan vaut la distance géodésique à l'altération près (0,03 %, § 7.3.1).
            assert abs(np.hypot(*e) - geodesie.inv(a[i]["lon"], a[i]["lat"], b[j]["lon"], b[j]["lat"])[2]) < 5e-4 * RAYON_M
        table += [(population, a[i], vide, None) for i in seuls_shom] + [(population, vide, b[j], None) for j in seuls_osm]
        assert len(paires) == len({i for i, _ in paires}) == len({j for _, j in paires}), "marque appariée deux fois"
        assert np.hypot(*ecarts.T).max() <= RAYON_M
        assert len(paires) + len(seuls_shom) == len(a) and len(paires) + len(seuls_osm) == len(b)

    with (SORTIE / "marques.csv").open("w", encoding="utf-8", newline="") as fichier:
        e = csv.writer(fichier, lineterminator="\n")
        e.writerow(["population", "classe", "shom_id", "shom_nom", "shom_lat", "shom_lon", "osm_id", "osm_nom", "osm_source", "osm_lat", "osm_lon", "de_m", "dn_m", "distance_m"])
        for population, s, o, ecart in table:
            e.writerow([population, (s if s["id"] else o)["detail"], s["id"], s["nom"], s["lat"], s["lon"], o["id"], o["nom"], o["source"], o["lat"], o["lon"],
                        *(("", "", "") if ecart is None else (f"{ecart[0]:.1f}", f"{ecart[1]:.1f}", f"{np.hypot(*ecart):.1f}"))])

    # Feux fixes ↔ ouvrage OSM le plus proche.
    identifiants, arbre = list(ouvrages), shapely.STRtree([g for _, g in ouvrages.values()])
    dire(f"\nFEUX FIXES ↔ OUVRAGE OSM LE PLUS PROCHE ({len(ouvrages)} ouvrages : {', '.join(OUVRAGES)}, trait de côte)")
    with (SORTIE / "feux_ouvrages.csv").open("w", encoding="utf-8", newline="") as fichier:
        e = csv.writer(fichier, lineterminator="\n")
        e.writerow(["origine", "classe", "id", "nom", "lat", "lon", "distance_m", "ouvrage", "ouvrage_osm_id"])
        for origine, feux_fixes in (("SHOM", shom["feux fixes"]), ("OpenSeaMap", osm["feux fixes"])):
            (_, k), d = arbre.query_nearest(shapely.points(vers_monde(feux_fixes)), return_distance=True, all_matches=False)
            assert len(d) == len(feux_fixes)
            for m, i, distance in zip(feux_fixes, k, d):
                e.writerow([origine, m["detail"], m["id"], m["nom"], m["lat"], m["lon"], f"{distance:.1f}", ouvrages[identifiants[i]][0], identifiants[i]])
            for detail in ("feu sur balise", "autre feu fixe"):
                dd = d[[m["detail"] == detail for m in feux_fixes]]
                dire(f"  {origine:10s} {detail:14s} {len(dd):3d} | distance médiane {np.median(dd):5.1f} m, 90 % sous {np.percentile(dd, 90):6.1f} m, max {dd.max():6.1f} m | "
                     f"dans une surface (0 m) : {np.mean(dd == 0):4.0%}, ≤ {QUELQUES_METRES:.0f} m : {np.mean(dd <= QUELQUES_METRES):4.0%}, ≤ {ACCROCHAGE_M:.0f} m : {np.mean(dd <= ACCROCHAGE_M):4.0%}")
    (SORTIE / "statistiques.txt").write_text("\n".join(lignes) + "\n", encoding="utf-8")

    # Contrôle de la méthode sur un cas connu : un semis décalé de (+3, −4) m rend ce vecteur sans dispersion, et la
    # marque sans pendant reste seule.
    semis = np.random.default_rng(0).uniform(0, 5000, (40, 2))
    paires = apparier(semis, semis[:-1] + (3.0, -4.0), RAYON_M)
    ecarts = np.array([semis[j] + (3.0, -4.0) - semis[i] for i, j in paires])
    assert len(paires) == 39 and all(i == j for i, j in paires) and np.allclose(ecarts, (3.0, -4.0))
    assert "dE   +3.0 m, dN   -4.0 m (norme   5.0 ±  0.0 m) | dispersion   0.0 m" in resume(ecarts), resume(ecarts)
    print(f"\ncontrôles passés ; détail dans {SORTIE}")


if __name__ == "__main__":
    main()

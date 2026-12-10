# ETDEL © 2026 — base, terre et mer : maître terre/mer d'une fenêtre de la base depuis le trait de côte OSM
"""Base d'une fenêtre (docs/30_monde.md, § 7.5.1), étape terre/mer, d'après config/zones/<zone>.toml :

    python -m outils.monde_socle.base_terre [--zone <zone>]      (défaut : base, la baie de Seine)

Écrit maitres/<zone>/maitre.gpkg au gabarit (outils/monde_s57/gabarit.py), puis les aperçus build/apercus/<zone>/, puis
contrôle le maître. On ne retouche pas le maître : on corrige la fiche ou cet outil et on relance. Deux exécutions
donnent les mêmes octets (date du GeoPackage fixée à celle des données, empreinte SHA-256 affichée).

La base ignore les ports (§ 7.5.1) : tout vient du trait de côte OSM (natural=coastline), pris tel quel, sans
simplification, aux coordonnées de la grille du maître (squelette.PRECISION, 0,01 m).
- limite : la fenêtre [fenetre] de la fiche, à défaut [fenetre_demarrage] de config/region_manche.toml, que la fiche
  porte ([emprise].contour) pour les outils de patch qui la lisent ; l'outil la recalcule et s'arrête si la fiche en
  diffère, en donnant le tableau ;
- mer : à droite du trait de côte (convention OSM : terre à gauche), par squelette.terre_mer, à qui ne sont passées que
  les voies du trait de côte : aucun plan d'eau rouvert, aucune digue. Une voie fermée, que le pilote OSM de GDAL rend
  en surface, est une île : son anneau est orienté terre à gauche ;
- fleuve : si la fiche porte [eau].seine, l'eau de la Seine ([seine] de config/region_manche.toml, surfaces OSM) est de
  l'eau, passée à squelette.terre_mer avec le trait de côte, qui la garde si elle communique avec la mer ; une fenêtre
  sans trait de côte ([fenetre].toute_terre) est la terre moins cette eau. Berges et îles restent des terres ;
- rivières à marée : si la fiche porte [eau].rivieres (surfaces d'eau OSM), chacune est de l'eau comme le fleuve, là
  où elle est plus large que [eau].largeur_rivieres (la maille du niveau 11) et d'un seul tenant avec la mer ou le
  fleuve (rivieres_de) ; en amont, plus étroite, elle reste à terre et attend le détail des ports ;
- biefs : si la fiche porte [eau].biefs (plan d'eau à niveau tenu derrière une écluse), chacun est de l'eau là où il est
  plus large que [eau].largeur_rivieres, sans condition de communication avec la mer (biefs_de) ; un bief tenu par le
  plan d'eau d'un maître ([eau].biefs.<clé>.plan) est pris entier, avec ses écluses (ecluses_de) ;
- terres (LNDARE_A) : la fenêtre moins la mer ; une terre de moins de squelette.AIRE_MIN (100 m²) est rendue à la mer
  (règle de terre_mer, gardée telle quelle) ; numérotées de la plus grande à la plus petite ;
- côte (COALNE_L) : le bord des terres hors des côtés de la fenêtre, sommets partagés avec les terres (§ 7.6.3), un
  objet par voie OSM et par morceau continu ; numérotées par voie, puis par premier sommet.
SORIND : « OSM natural=coastline » pour une terre, « OSM way/<voie> » pour une côte, « OSM relation/<relation> » pour
une berge du fleuve ; SORDAT : date des extraits.
Dernière étape, sur toute fenêtre : le balisage flottant (outils/monde_s57/base_balisage.py), écrit avec le reste.
"""

import argparse
import hashlib
import json
import tomllib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pyogrio
import pyogrio.raw
import shapely

from outils.chemins import BUILD, CONFIG, MAITRES, SOURCES
from outils.monde_s57 import base_balisage, gabarit, squelette
from outils.monde_s57.maitre_essai import TOLERANCE_LIMITE, controler_maitre, ok
from outils.monde_socle import maree_fleuve
from pytheas.commun import geo

PAS_PARALLELE = 1 / 120   # degré (0,5') : pas de longitude des parallèles du contour, flèche contrôlée sous FLECHE
FLECHE = 0.01             # m : écart maximal entre un parallèle et le contour (tâche monde_base_terre_mer)
SONDE = 0.05              # m : ESTIME, sous la largeur de toute terre d'OSM ; contrôle de la mer à droite du trait
FERMETURE = 1.0           # m : ESTIME, écart admis entre un segment du trait de côte qui ferme une rivière et sa surface
#                           OSM (0,17 m mesurés à l'embouchure de l'Orne) ; contrôle seulement
MARGE_RECTANGLE = 100.0   # m : au moins quatre mailles de 25 m entre la fenêtre et le bord du rectangle (plan validé par
#                           ETDEL le 15/11/2026, rapport monde_base_extension_preparation) ; redonne le rectangle de base
# Aperçus : (ouest, sud, est, nord) en degrés WGS84, pas du graticule en minutes. Fenêtre entière, puis agrandissements
# pour la relecture, cadrages ESTIME (choix, tâche monde_base_terre_mer). Ceux de la baie de Seine ; une autre fenêtre
# donne les siens dans [relecture] de sa fiche, ou n'en a pas (relecture).
APERCUS = {"estuaire": ((0.05, 49.36, 0.50, 49.50), 5), "le_havre_antifer": ((0.05, 49.44, 0.26, 49.70), 5),
           "ouistreham_orne": ((-0.32, 49.25, -0.18, 49.31), 2)}
COULEURS = {"mer": "#cfe3f1", "terre": "#efe6cc", "cote": "#1f3b73", "graticule": "#9a9a9a"}   # ESTIME, lisibilité


def relecture(fiche: dict, cle: str, baie_de_seine):
    """Table [relecture].<cle> de la fiche ; à défaut celle de la baie de Seine écrite dans l'outil pour la zone base,
    aucune pour une autre fenêtre."""
    return fiche.get("relecture", {}).get(cle, baie_de_seine if fiche["zone"]["code"] == "BASE" else {})


def fenetre_de(fiche: dict) -> dict:
    """Fenêtre de la zone en degrés WGS84 : [fenetre] de la fiche, à défaut celle de démarrage (§ 7.5.1)."""
    return fiche.get("fenetre") or tomllib.loads((CONFIG / "region_manche.toml").read_text(encoding="utf-8"))[
        "fenetre_demarrage"]


def fenetre_lambert(f: dict) -> tuple[list[list[float]], float]:
    """Contour de la fenêtre en Lambert Manche, sens horaire depuis le Nord-Ouest, sommets à 0,01 m (parallèle Nord
    d'Ouest en Est, méridien Est, parallèle Sud d'Est en Ouest, le méridien Ouest le ferme), et sa flèche en m : plus
    grand écart, au milieu de chaque côté, entre le méridien ou le parallèle et le côté droit. Sommets des parallèles
    sur les multiples de PAS_PARALLELE et aux deux bouts : une fenêtre bornée hors de ces multiples (bord de tuile, 0,703125°)
    garde les sommets de sa voisine sur le bord commun."""
    par_degre = round(1 / PAS_PARALLELE)
    k = np.arange(np.floor(f["ouest"] * par_degre + 1e-6) + 1, np.ceil(f["est"] * par_degre - 1e-6))
    lon = np.r_[f["ouest"], k / par_degre, f["est"]]
    n = len(lon) - 1
    lat, lon = np.r_[np.full(n + 1, f["nord"]), np.full(n + 1, f["sud"])], np.r_[lon, lon[::-1]]
    sommets, suivant = np.column_stack(geo.geo_vers_monde(lat, lon)), np.r_[1:len(lat), 0]
    milieux = np.column_stack(geo.geo_vers_monde((lat + lat[suivant]) / 2, (lon + lon[suivant]) / 2))
    cotes = shapely.linestrings(np.stack([sommets, sommets[suivant]], axis=1))
    return sommets.round(2).tolist(), float(shapely.distance(shapely.points(milieux), cotes).max())


def emprise_de(fiche: dict) -> shapely.Polygon:
    """Limite de la base, contrôlée sur la fenêtre de la zone, et rectangle de la fiche."""
    region = tomllib.loads((CONFIG / "region_manche.toml").read_text(encoding="utf-8"))
    contour, fleche = fenetre_lambert(fenetre_de(fiche))
    e, pas, m = fiche["emprise"], region["tuiles"]["pas_m"], MARGE_RECTANGLE
    if e["contour"] != contour:
        print("[emprise].contour, à reporter dans la fiche :\ncontour = [\n" + "\n".join(
            "    " + ", ".join(f"[{x:.2f}, {y:.2f}]" for x, y in contour[k:k + 4]) + ","
            for k in range(0, len(contour), 4)) + "\n]")
    ok(e["contour"] == contour and fleche < FLECHE,
       f"limite de la fiche : la fenêtre de la zone, {len(contour)} sommets, flèche {fleche * 1000:.1f} mm")
    x0, y0, x1, y1 = shapely.Polygon(contour).bounds
    rectangle = [np.floor((x0 - m) / pas) * pas, np.floor((y0 - m) / pas) * pas, np.ceil((x1 + m) / pas) * pas,
                 np.ceil((y1 + m) / pas) * pas]
    ok([e["x_min"], e["y_min"], e["x_max"], e["y_max"]] == rectangle,
       f"rectangle de la fiche calé sur la grille de {pas} m autour de la fenêtre, {m:.0f} m de marge au moins : "
       f"x {rectangle[0]:.0f} à {rectangle[2]:.0f}, y {rectangle[1]:.0f} à {rectangle[3]:.0f}")
    return shapely.Polygon(contour)


def lire(fiche: dict, emprise, couche: str, filtre: str, cle: str = "osm"):
    """[(champs, géométrie WGS84)] d'une couche des extraits OSM de la fiche ([sources].<cle>), pour ce qui touche
    l'emprise élargie du voisinage de la fiche (terre_mer y cherche la mer)."""
    x0, y0, x1, y1 = emprise.buffer(voisinage(fiche)).bounds
    lat, lon = geo.monde_vers_geo(np.array([x0, x0, x1, x1]), np.array([y0, y1, y0, y1]))
    lus = []
    for nom in fiche["sources"][cle]:
        if nom.endswith(".json"):   # extrait Overpass : côte anglaise, hors des extraits Geofabrik du disque
            lus += lire_overpass(SOURCES / nom, couche, filtre, (lon.min(), lat.min(), lon.max(), lat.max()))
            continue
        meta, _, wkb, valeurs = pyogrio.raw.read(SOURCES / nom, layer=couche, where=filtre,
                                                 bbox=(lon.min(), lat.min(), lon.max(), lat.max()))
        lus += [(dict(zip(meta["fields"], ligne)), g) for *ligne, g in zip(*valeurs, shapely.from_wkb(wkb))]
    return lus


def voisinage(fiche: dict) -> float:
    """Distance au-delà de la fenêtre où l'eau cherche la mer : [squelette].voisinage de la fiche (comme un patch), à
    défaut squelette.VOISINAGE. base_wight : la Medina rejoint le trait de côte à 2,9 km au nord de la fenêtre."""
    return fiche.get("squelette", {}).get("voisinage", squelette.VOISINAGE)


COTE_LIGNES = "other_tags LIKE '%\"natural\"=>\"coastline\"%'"


def lire_overpass(chemin, couche: str, filtre: str, boite: tuple) -> list:
    """Comme lire, pour un extrait Overpass en JSON (osm_overpass_etendue : trait de côte, balisage, ouvrages), que GDAL
    ne lit pas. Rendu comme le pilote OSM de GDAL : une voie natural=coastline ouverte dans « lines » (osm_id), fermée
    dans « multipolygons » (osm_way_id ; natural est dans closed_ways_are_polygons de osmconf.ini), gardée si elle
    touche la boîte. L'extrait ne porte aucun lieu (« points » : rien) ; toute autre requête arrête l'outil."""
    if couche == "points":
        return []
    ferme = {("lines", COTE_LIGNES): False, ("multipolygons", "natural = 'coastline'"): True}[(couche, filtre)]
    elements = json.loads(chemin.read_text(encoding="utf-8"))["elements"]
    noeuds = {e["id"]: (e["lon"], e["lat"]) for e in elements if e["type"] == "node"}
    lus, cadre = [], shapely.box(*boite)
    for e in elements:
        if e["type"] != "way" or e.get("tags", {}).get("natural") != "coastline" or (e["nodes"][0] == e["nodes"][-1]) != ferme:
            continue
        points = [noeuds[n] for n in e["nodes"]]
        g = shapely.Polygon(points) if ferme else shapely.LineString(points)
        if g.intersects(cadre):
            lus.append(({"osm_way_id" if ferme else "osm_id": str(e["id"])}, g))
    return lus


def en_lambert(g):
    return shapely.transform(g, lambda p: np.column_stack(geo.geo_vers_monde(p[:, 1], p[:, 0])).round(2))


def lire_cote(fiche: dict, emprise) -> dict[int, shapely.Geometry]:
    """{voie OSM: trait de côte en Lambert Manche, terre à gauche}. Une voie présente dans les deux extraits n'est
    gardée qu'une fois."""
    voies = {int(champs["osm_id"]): en_lambert(g) for champs, g in lire(fiche, emprise, "lines", COTE_LIGNES)}
    for champs, g in lire(fiche, emprise, "multipolygons", "natural = 'coastline'"):   # voie fermée : une île
        (ile,) = shapely.get_parts(g)   # un multipolygone de relation (sans osm_way_id) arrêterait l'outil ici
        voies[int(champs["osm_way_id"])] = en_lambert(shapely.orient_polygons(ile).exterior)
    return voies


def eau_de(fiche: dict, emprise) -> dict:
    """{relation/<n> ou way/<n> : surface} de l'eau de la Seine qui touche l'emprise élargie de squelette.VOISINAGE, si
    la fiche porte [eau].seine, des rivières à marée de [eau].rivieres et des biefs de [eau].biefs ; sinon rien."""
    eaux = {}
    if fiche.get("eau", {}).get("seine"):
        x0, y0, x1, y1 = emprise.buffer(squelette.VOISINAGE).bounds
        lat, lon = geo.monde_vers_geo(np.array([x0, x0, x1, x1]), np.array([y0, y1, y0, y1]))
        eaux = maree_fleuve.eau_seine((lon.min(), lat.min(), lon.max(), lat.max()))
    return eaux | rivieres_de(fiche, emprise, eaux) | biefs_de(fiche, emprise)


def surfaces(fiche: dict, emprise, cles) -> dict:
    """{clé : surface d'eau OSM en Lambert Manche} des clés relation/<n> ou way/<n> qui touchent l'emprise élargie ; un
    bief tenu par un plan y prend ses écluses (ecluses_de). Lues dans [sources].osm_eau si la fiche le porte (extrait
    Geofabrik d'une côte dont le trait de côte vient d'un extrait Overpass : base_hastings), sinon dans [sources].osm."""
    filtre = " OR ".join(f"osm_{'id' if c.startswith('relation/') else 'way_id'} = '{c.split('/')[1]}'" for c in cles)
    lues = {f"relation/{c['osm_id']}" if c["osm_id"] else f"way/{c['osm_way_id']}": en_lambert(g)
            for c, g in lire(fiche, emprise, "multipolygons", f"natural = 'water' AND ({filtre})",
                             "osm_eau" if "osm_eau" in fiche["sources"] else "osm")}
    biefs = fiche.get("eau", {}).get("biefs", {})
    return {k: shapely.union_all([g, ecluses_de(g, biefs[k]["plan"])]) if "plan" in biefs.get(k, {}) else g
            for k, g in lues.items()}


def ecluses_de(surface, plan: str):
    """Écluses d'un bief tenu par le plan d'eau d'un maître ([eau].biefs.<clé>.plan) : le `prolongement` de ce plan
    (config/zones/*.toml, [[plans_eau]]) hors de la surface OSM du bief et de ses îles (anneau extérieur), soit les
    chambres et les portes jusqu'aux segments des portes « mer » (canal de Tancarville : question 70). Elles sont en eau
    entières, plus étroites que la maille (biefs_de ne leur applique pas l'ouverture)."""
    for chemin in sorted((CONFIG / "zones").glob("*.toml")):
        for p in tomllib.loads(chemin.read_text(encoding="utf-8")).get("plans_eau", []):
            if p["id"] == plan:
                pleine = shapely.union_all([shapely.Polygon(a.exterior) for a in shapely.get_parts(surface)])
                reste = shapely.difference(shapely.Polygon(p["prolongement"]), pleine, grid_size=squelette.PRECISION)
                return shapely.union_all([m for m in shapely.get_parts(reste) if m.area >= 1.0])   # sans les éclats d'arrondi
    raise KeyError(f"plan d'eau {plan} absent des fiches")


def ouverture(surface, rayon: float) -> list:
    """Morceaux de la surface plus larges que 2 × rayon (érosion puis dilatation, recoupée par la surface)."""
    return squelette.morceaux(shapely.set_precision(shapely.intersection(
        surface, surface.buffer(-rayon).buffer(2 * rayon)), squelette.PRECISION), 2)


def biefs_de(fiche: dict, emprise) -> dict:
    """{way/<n> : surface} des biefs de la fiche ([eau].biefs : plans d'eau à niveau tenu derrière une écluse, canal de
    Caen à la mer), plus larges que [eau].largeur_rivieres comme les rivières, sans condition de communication avec la
    mer : l'écluse les en sépare. Ils restent de l'eau même isolés (terres_de les retire des terres)."""
    cles = list(fiche.get("eau", {}).get("biefs", {}))
    if not cles:
        return {}
    # Un bief tenu par le plan d'un maître (clé plan) est pris entier, écluses comprises, comme la Seine : l'ouverture
    # coupait le canal de Tancarville de son écluse Nord (bras de moins de 50 m, 0,02 ha ; question 70).
    rayon, biefs = fiche["eau"]["largeur_rivieres"] / 2, fiche["eau"]["biefs"]
    return {c: g if "plan" in biefs[c] else shapely.union_all(ouverture(g, rayon))
            for c, g in sorted(surfaces(fiche, emprise, cles).items())}


def rivieres_de(fiche: dict, emprise, fleuve: dict) -> dict:
    """{relation/<n> ou way/<n> : surface} des rivières à marée de la fiche ([eau].rivieres, surfaces d'eau OSM), gardées
    là où elles sont plus larges que [eau].largeur_rivieres : la surface à moins d'une demi-largeur de son ouverture
    (érosion puis dilatation d'une demi-largeur), donc coupée 25 m au plus en amont de la première section plus étroite.
    Seuls restent les morceaux d'un seul tenant avec le trait de côte ou le fleuve, de proche en proche : un élargissement
    isolé en amont reste à terre (terre_mer ne garde que l'eau qui communique avec la mer). Les surfaces et le trait de
    côte se lisent sur l'emprise agrandie de proche en proche aux surfaces lues : une fenêtre loin de la côte (plaine de
    Caen, l'Orne vers Caen) trouve ainsi la chaîne qui mène sa rivière à la mer, la même que sa voisine côtière."""
    cles = fiche.get("eau", {}).get("rivieres", [])
    if not cles:
        return {}
    rayon, zone = fiche["eau"]["largeur_rivieres"] / 2, emprise
    while True:
        lues = surfaces(fiche, zone, cles)
        plus = shapely.box(*shapely.union_all([zone, *lues.values()]).bounds)
        if shapely.covers(zone, plus):
            break
        zone = shapely.union_all([zone, plus])
    reste = [(c, m) for c in sorted(lues) for m in ouverture(lues[c], rayon)]
    reperes, gardes = [*lire_cote(fiche, zone).values(), *fleuve.values()], {}
    while pris := [k for k, (_, m) in enumerate(reste) if shapely.dwithin(m, reperes, SONDE).any()]:
        for k in pris:
            gardes.setdefault(reste[k][0], []).append(reste[k][1])
            reperes.append(reste[k][1])
        reste = [r for k, r in enumerate(reste) if k not in pris]
    return {c: shapely.union_all(gardes[c]) for c in sorted(gardes)}


def terres_de(voies: dict, emprise, toute_terre: bool = False, eaux: dict | None = None, biefs=(),
              voisin: float = squelette.VOISINAGE) -> list:
    """Terres de squelette.terre_mer, l'eau du fleuve passée avec le trait de côte. Sans trait de côte à VOISINAGE de
    l'emprise (terre_mer ne le prend pas) : aucune, fenêtre toute en mer (fenêtres du large, mesuré : rapport
    monde_base_extension_preparation), ou toute l'emprise moins l'eau du fleuve si la fiche le dit
    ([fenetre].toute_terre : Seine aval, le trait de côte OSM fermant le fleuve en aval). Les biefs (clés de eaux) sont
    retirés des terres après coup : terre_mer ne garderait pas un plan d'eau que l'écluse sépare de la mer."""
    terres = _terres(voies, emprise, toute_terre, eaux, voisin)
    retires = [g for k, g in (eaux or {}).items() if k in biefs]
    if not retires:
        return terres
    reste = shapely.difference(shapely.union_all(terres), shapely.union_all(retires), grid_size=squelette.PRECISION)
    return [g for g in squelette.morceaux(reste, 2) if g.area >= squelette.AIRE_MIN]


def _terres(voies: dict, emprise, toute_terre: bool = False, eaux: dict | None = None,
            voisin: float = squelette.VOISINAGE) -> list:
    eaux = list((eaux or {}).values())
    if not shapely.intersects(list(voies.values()), emprise.buffer(voisin)).any():
        if not (toute_terre and eaux):
            return [emprise] if toute_terre else []
        terre = shapely.transform(shapely.difference(emprise, shapely.union_all(eaux)), lambda p: au_dehors(p, emprise))
        return [g for g in squelette.morceaux(shapely.make_valid(terre), 2) if g.area >= squelette.AIRE_MIN]
    return squelette.terre_mer({v: ({"natural": "coastline"}, g) for v, g in voies.items()}, eaux, emprise, voisin)[0]


def au_dehors(sommets: np.ndarray, emprise) -> np.ndarray:
    """Sommets sur la grille du maître (squelette.PRECISION). Ceux de la fenêtre et du fleuve y sont déjà ; un sommet né
    de la coupe du fleuve par la limite y va au plus proche des quatre points de grille qui l'entourent hors de la
    fenêtre (au plus 1,4 cm, sous TOLERANCE_LIMITE) : arrondi au plus près, le côté de la fenêtre s'enfonçait de
    quelques millimètres dans la terre, et la maille de 25 m dont le centre y tombait (0°30' E, 49,651° N) passait à
    l'eau. Exception : un point dehors à deux unités de coordonnée S-57 (1e-7°, § 7.3.5) ou plus de la fenêtre en
    latitude ou en longitude (sommet de coupe au milieu d'un côté parallèle, où la corde est déjà au-dessus de l'arc :
    canal de Caen à 49°15' N, base_caen, refusé par l'exporteur sur M_COVR) : le point de grille le plus proche, au plus
    à 7 mm, la terre n'y laissant au bord qu'un filet d'eau plus mince que la tolérance de position."""
    pas, sortie = squelette.PRECISION, sommets.copy()
    lat, lon = geo.monde_vers_geo(*np.array(emprise.exterior.coords).T)
    bornes = (round(lat.min(), 7), round(lat.max(), 7), round(lon.min(), 7), round(lon.max(), 7))

    def ecart(c) -> int:   # unités de 1e-7° hors de la fenêtre, après arrondi S-57
        la, lo = (float(v[0]) for v in geo.monde_vers_geo(np.array([c[0]]), np.array([c[1]])))
        la, lo = round(la * 1e7), round(lo * 1e7)
        s, n, o, e = (round(v * 1e7) for v in bornes)
        return max(s - la, la - n, o - lo, lo - e, 0)

    for k, (x, y) in enumerate(sommets):
        if abs(x / pas - round(x / pas)) < 1e-6 and abs(y / pas - round(y / pas)) < 1e-6:
            sortie[k] = (round(x / pas) * pas, round(y / pas) * pas)
            continue
        coins = [(np.floor(x / pas + a) * pas, np.floor(y / pas + b) * pas) for a in (0, 1) for b in (0, 1)]
        dehors = [c for c in coins if not emprise.contains(shapely.Point(c))]
        choix = min(dehors or coins, key=lambda c: (c[0] - x) ** 2 + (c[1] - y) ** 2)
        if ecart(choix) >= 2:
            choix = min(coins, key=lambda c: (c[0] - x) ** 2 + (c[1] - y) ** 2)
        sortie[k] = choix
    return sortie


def ordre(voie) -> tuple:
    """Rang de tri d'une voie du trait de côte (entier), puis d'une surface du fleuve (« relation/<n> »)."""
    return (0, voie, "") if isinstance(voie, int) else (1, 0, voie)


def dessiner(fiche: dict, emprise, voies: dict) -> dict[str, list[dict]]:
    """Objets du maître par table, pour gabarit.creer."""
    code, date = fiche["zone"]["code"], fiche["sources"]["date_osm"]
    eaux = eau_de(fiche, emprise)
    terres = sorted(terres_de(voies, emprise, fenetre_de(fiche).get("toute_terre", False), eaux,
                              fiche.get("eau", {}).get("biefs", {}), voisinage(fiche)), key=lambda g: -g.area)
    bord = squelette.segments(shapely.get_rings(terres)) if terres else np.empty(0, object)
    milieux = shapely.line_interpolate_point(bord, 0.5, normalized=True)
    cote = ~shapely.dwithin(milieux, emprise.boundary, TOLERANCE_LIMITE)
    lignes = voies | {k: g.boundary for k, g in eaux.items()}   # berge du fleuve : le bord de sa surface OSM
    cles = np.array(list(lignes), dtype=object)
    # Fenêtre toute à terre sans fleuve (pays d'Auge) : aucune côte, aucune ligne où la chercher.
    bord, voie = bord[cote], (cles[shapely.STRtree(list(lignes.values())).nearest(milieux[cote])] if cote.any() else cles[:0])
    cotes = sorted(((v, g) for v in sorted(set(voie), key=ordre)
                    for g in squelette.morceaux(shapely.line_merge(shapely.multilinestrings(bord[voie == v])), 1)),
                   key=lambda c: (ordre(c[0]), *shapely.get_coordinates(c[1])[0]))
    objets: dict[str, list[dict]] = {"ids": [], "LNDARE_A": [], "COALNE_L": []}

    def objet(couche: str, geometrie, source: str) -> None:
        id_monde = f"{code}-{couche[:6]}-{len(objets.get(couche, [])) + 1:04d}"
        objets.setdefault(couche, []).append({"geometry": geometrie, "id_monde": id_monde, "SORIND": source,
                                              "SORDAT": date, "ecart": False})
        objets["ids"].append({"id_monde": id_monde, "fidn": len(objets["ids"]) + 1})

    for g in terres:
        objet("LNDARE_A", g, "OSM natural=coastline")
    for v, g in cotes:
        objet("COALNE_L", g, f"OSM way/{v}" if isinstance(v, int) else f"OSM {v}")
    return objets


def dm(valeur: float, positif: str, negatif: str) -> str:
    minutes = round(abs(valeur) * 60)
    return f"{minutes // 60}°{minutes % 60:02d}' {positif if valeur >= 0 else negatif}"


def apercus(dossier, fiche: dict, emprise, objets: dict) -> None:
    """Terre, mer et côte de la fenêtre entière (terre_mer.png) et des agrandissements (terre_mer_<vue>.png), Nord
    grille en haut, graticule en degrés et minutes, villes d'OSM (place=city ou town)."""
    dossier.mkdir(parents=True, exist_ok=True)
    lieux = {champs["name"]: shapely.Point(geo.geo_vers_monde(g.y, g.x)) for champs, g in lire(
        fiche, emprise, "points", "place IN ('city', 'town') AND name IS NOT NULL")}
    lat, lon = geo.monde_vers_geo(*np.array(emprise.exterior.coords).T)
    vues = {"terre_mer": ((lon.min(), lat.min(), lon.max(), lat.max()), 10)} | {
        f"terre_mer_{nom}": vue for nom, vue in relecture(fiche, "apercus", APERCUS).items()}
    for nom, ((ouest, sud, est, nord), minutes) in vues.items():
        figure, axe = plt.subplots(figsize=(12, 10))
        axe.fill(*emprise.exterior.xy, color=COULEURS["mer"], lw=0)
        for o in objets["LNDARE_A"]:
            axe.fill(*o["geometry"].exterior.xy, color=COULEURS["terre"], lw=0)
            for anneau in o["geometry"].interiors:
                axe.fill(*anneau.xy, color=COULEURS["mer"], lw=0)
        for o in objets["COALNE_L"]:
            axe.plot(*o["geometry"].xy, color=COULEURS["cote"], lw=0.7)
        axe.plot(*emprise.exterior.xy, color="black", lw=0.8, ls="--")
        x, y = geo.geo_vers_monde(np.array([sud, sud, nord, nord]), np.array([ouest, est, ouest, est]))
        axe.set_xlim(x.min(), x.max())
        axe.set_ylim(y.min(), y.max())
        pas = minutes / 60
        for valeur in np.arange(np.ceil(ouest / pas), np.floor(est / pas) + 1) * pas:   # méridiens, droits
            mx, my = geo.geo_vers_monde(np.array([sud - 1, nord + 1]), np.array([valeur, valeur]))
            axe.plot(mx, my, color=COULEURS["graticule"], lw=0.5)
            bx, _ = geo.geo_vers_monde(np.array([sud]), np.array([valeur]))
            axe.text(bx[0], y.min(), dm(valeur, "E", "O"), fontsize=7, ha="center", va="bottom")
        for valeur in np.arange(np.ceil(sud / pas), np.floor(nord / pas) + 1) * pas:   # parallèles, des arcs
            px, py = geo.geo_vers_monde(np.full(200, valeur), np.linspace(ouest - 1, est + 1, 200))
            axe.plot(px, py, color=COULEURS["graticule"], lw=0.5)
            _, by = geo.geo_vers_monde(np.array([valeur]), np.array([ouest]))
            axe.text(x.min(), by[0], dm(valeur, "N", "S"), fontsize=7, ha="left", va="center")
        for lieu, p in lieux.items():
            if x.min() < p.x < x.max() and y.min() < p.y < y.max():
                axe.plot(p.x, p.y, "k.", ms=3)
                axe.text(p.x, p.y, f" {lieu}", fontsize=7)
        axe.set_aspect("equal")
        axe.set_axis_off()
        axe.set_title(f"{fiche['zone']['nom']} : terre et mer ({nom}) — Ne pas utiliser pour la navigation", fontsize=9)
        figure.savefig(dossier / f"{nom}.png", dpi=150, bbox_inches="tight")
        plt.close(figure)
    print(f"  aperçus : {dossier}")


def controler(chemin, fiche: dict, emprise, voies: dict) -> None:
    """Contrôles communs à tout maître (controler_maitre), puis couverture, fleuve et côté de la mer."""
    maitre = controler_maitre(chemin, fiche["zone"]["code"], emprise)
    terres = [o["geometry"] for o in maitre["LNDARE_A"]]
    terre = shapely.union_all(terres)
    # Mer : la fenêtre moins les terres. Un sommet né de la coupe par la limite est sur la grille du maître, à quelques
    # millimètres de la limite (TOLERANCE_LIMITE, contrôlé par controler_maitre) : la terre déborde de la fenêtre d'un
    # liseré (5 mm sur 55 km de méridien font 130 m²), mesuré à part et exclu du trou.
    mer = shapely.difference(emprise, terre)
    trou = shapely.difference(emprise, shapely.union_all([terre, mer])).area
    recouvrement, lisere = shapely.intersection(terre, mer).area, shapely.difference(terre, emprise).area
    ok(trou < 1e-3 and recouvrement < 1e-3,
       f"{len(terres)} terres et la mer ({len(squelette.morceaux(mer, 2))} morceau) couvrent la fenêtre sans trou ni "
       f"chevauchement ({trou:.1e} et {recouvrement:.1e} m² ; liseré de terre hors de la fenêtre : {lisere:.0f} m²)")
    eaux = eau_de(fiche, emprise)
    fleuve = shapely.intersection(shapely.union_all(list(eaux.values())), emprise) if eaux else shapely.Polygon()
    # Le fleuve est de l'eau, d'un seul tenant avec la mer ou le bord de la fenêtre (raccord au trait de côte ou à la
    # fenêtre voisine) : aucune eau isolée.
    # Un bief ([eau].biefs) peut être isolé : ses écluses, à terre dans la base, le séparent de la mer (canal de Tancarville).
    eaux_fenetre = squelette.morceaux(mer, 2)
    biefs = shapely.union_all([g for k, g in eaux.items() if k in fiche.get("eau", {}).get("biefs", {})])
    # À TOLERANCE_LIMITE près, comme la côte (dessiner) : une eau bordée par une terre coupée à la limite longe le bord
    # sans le toucher en flottant (base_southampton : deux eaux à moins de 1 µm du bord, 232 m et 54 m de long).
    isoles = [p for p in eaux_fenetre if not shapely.dwithin(p, emprise.exterior, TOLERANCE_LIMITE)]
    ok(shapely.intersection(fleuve, terre).area < 1.0 and all(shapely.difference(p, biefs).area < 1.0 for p in isoles),
       f"fleuve en eau : {fleuve.area / 1e6:.2f} km² ({', '.join(eaux) or 'aucun'}), moins de 1 m² sous une terre ; "
       f"chaque eau ({len(eaux_fenetre)}) rejoint le bord de la fenêtre, hors {len(isoles)} bief(s) isolé(s) "
       f"({sum(p.area for p in isoles) / 1e4:.2f} ha)")
    # Sondes à SONDE m de part et d'autre du milieu de chaque segment du trait de côte, loin des côtés de la fenêtre :
    # terre à gauche, mer à droite (convention OSM).
    a, b = (np.concatenate([np.empty((0, 2)), *(shapely.get_coordinates(g)[t] for g in voies.values())])
            for t in (slice(None, -1), slice(1, None)))
    milieu, normale = (a + b) / 2, (b - a)[:, ::-1] * (-1.0, 1.0) / np.hypot(*(b - a).T)[:, None]
    loin = shapely.contains_xy(emprise.buffer(-1.0), *milieu.T)
    # Un segment qui ferme le fleuve (voies 67487192 et 307569543, 0,361 à 0,364° E) a son eau à gauche : écarté du contrôle.
    # La surface OSM d'une rivière peut s'arrêter à quelques décimètres du trait de côte qui la ferme (embouchure de l'Orne,
    # voies 158761851 et 794381972 : 0,17 m) : sonde de gauche en eau à FERMETURE au plus de la rivière, écartée aussi.
    gauche_eau = ~shapely.contains_xy(terre, *(milieu + SONDE * normale).T)
    fermeture = loin & gauche_eau & shapely.dwithin(shapely.points(milieu + SONDE * normale), fleuve, FERMETURE)
    loin &= ~fermeture
    gauche, droite = (shapely.contains_xy(terre, *(milieu + s * SONDE * normale).T) for s in (1, -1))
    faux = loin & (~gauche | droite)
    # Écartés aussi, mesurés dans la Hague (tâche monde_base_253_174) : les segments d'un îlot d'OSM plus petit
    # qu'AIRE_MIN, rendu à l'eau par terre_mer (mer des deux côtés), et ceux d'un repli du trait plus étroit que la sonde
    # (le trait revient sur lui-même de quelques mètres : la sonde de SONDE m traverse un autre segment du trait).
    ilot = np.concatenate([np.empty(0, bool), *(np.full(len(shapely.get_coordinates(g)) - 1, bool(
        shapely.is_closed(g) and shapely.area(shapely.Polygon(shapely.get_coordinates(g))) < squelette.AIRE_MIN))
        for g in voies.values())])
    trait, k = shapely.union_all(list(voies.values())), np.flatnonzero(faux & ~ilot)
    s = np.where(gauche[k], -1.0, 1.0)[:, None] * normale[k]   # côté de la sonde fautive
    repli = np.zeros(len(milieu), bool)
    if k.size:
        sondes = shapely.linestrings(np.stack([milieu[k] + 1e-4 * s, milieu[k] + SONDE * s], 1))
        repli[k] = shapely.intersects(sondes, trait)
    ecartes = faux & (ilot | repli)
    loin &= ~ecartes
    ok(gauche[loin].all() and not droite[loin].any(),
       f"{loin.sum()} segments du trait de côte dans la fenêtre : terre à gauche, mer à droite ({fermeture.sum()} "
       f"segments fermant le fleuve, de l'eau des deux côtés, écartés ; {(ecartes & ilot).sum()} d'îlots de moins de "
       f"{squelette.AIRE_MIN:.0f} m² rendus à l'eau et {(ecartes & repli).sum()} de replis plus étroits que la sonde, "
       "écartés)")


def main() -> None:
    arguments = argparse.ArgumentParser(description="Base, terre et mer d'une fenêtre (§ 7.5.1)")
    arguments.add_argument("--zone", default="base", help="fiche config/zones/<zone>.toml (défaut : base)")
    zone = arguments.parse_args().zone
    fiche = tomllib.loads((CONFIG / "zones" / f"{zone}.toml").read_text(encoding="utf-8"))
    emprise = emprise_de(fiche)
    voies = lire_cote(fiche, emprise)
    chemin = MAITRES / zone / "maitre.gpkg"
    chemin.parent.mkdir(parents=True, exist_ok=True)
    date = fiche["sources"]["date_osm"]
    pyogrio.set_gdal_config_options({"OGR_CURRENT_DATE": f"{date[:4]}-{date[4:6]}-{date[6:]}T00:00:00.000Z"})
    objets = dessiner(fiche, emprise, voies)
    # Dernière étape, sur toute fenêtre : le balisage flottant (outils/monde_s57/base_balisage.py), écrit avec le reste.
    objets = base_balisage.ajouter(zone, fiche, emprise, objets)
    gabarit.creer(chemin, objets)
    terres, cotes = ([o["geometry"] for o in objets[t]] for t in ("LNDARE_A", "COALNE_L"))
    print(f"Maître écrit : {chemin}\n  {len(voies)} voies OSM du trait de côte lues ; {len(terres)} terres "
          f"({shapely.get_num_coordinates(terres).sum()} sommets, {shapely.area(terres).sum() / 1e6:.2f} km²), "
          f"{len(cotes)} côtes ({shapely.get_num_coordinates(cotes).sum()} sommets, "
          f"{shapely.length(cotes).sum() / 1000:.3f} km)")
    apercus(BUILD / "apercus" / zone, fiche, emprise, objets)   # avant les contrôles : on voit ce qui cloche
    controler(chemin, fiche, emprise, voies)
    print(f"  maitre.gpkg : sha256 {hashlib.sha256(chemin.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()

# ETDEL © 2026 — squelette terre/mer d'une zone réelle : premier jet du maître depuis OSM, contrôles, aperçus
"""Étape 3 de la recette d'une zone (docs/30_monde.md, § 7.8.1) : trait de côte, quais et digues, terre-pleins et leur
cote, au schéma du gabarit, d'après la fiche config/zones/<zone>.toml :

    python -m outils.monde_s57.squelette le_havre [--ecraser]

Le maître d'une vraie zone se corrige ensuite à la main dans QGIS : sans --ecraser, un maître déjà là est gardé, et
l'outil ne fait que le contrôler et refaire les aperçus (build/apercus/<zone>/).

Méthode, tout depuis OSM, source principale du thème (§ 7.4.1) :
- mer : à droite du trait de côte OSM (natural=coastline), dans la limite du patch ; eau : la mer et les plans d'eau
  OSM (natural=water) qui communiquent avec elle ; OSM ferme l'entrée d'un port par le trait de côte, le port est
  donc rouvert par ses plans d'eau ;
- digues : voies man_made=breakwater ou groyne, en surface (contour fermé, ou ouvert à bouts voisins) ou en ligne ;
- terre : le reste ; une terre de moins d'AIRE_MIN est rendue à l'eau (la terre entière : un morceau coupé par la limite
  du patch reste si sa terre fait au moins AIRE_MIN au-delà) ;
- le tout est simplifié comme une seule couverture, limites communes comprises (§ 7.6.3 : angles francs, sommets
  minimaux, sommets partagés) ;
- contour terre hors digues : côte naturelle (COALNE) là où il suit le trait de côte OSM, ouvrage (SLCONS) là où il
  suit un plan d'eau du port, jamais les deux ; un ouvrage est coupé en tronçons de cote homogène ;
- cotes (x3d_hauteur, m au-dessus du niveau moyen) : relief source de la fiche (telecharger_lidar.py), ramené au
  niveau moyen par nm_ign69. Quai : médiane du MNT en retrait de l'arête ; digue : quantile QUANTILE_DIGUE du MNT
  dans son emprise (sommet du couronnement : la médiane tombe sur le tablier, le talus ou l'eau dès que l'emprise
  déborde), du MNS là où le sol nu ne porte pas la digue (ce quantile du MNT sous la PM du coefficient 95) ;
- terre-plein : ruban de BANDE mètres derrière les quais cotés, partagé entre les tronçons, chacun à sa cote : chaque
  point au tronçon le plus proche (limite sur la bissectrice entre deux tronçons qui se suivent) ; le reste des terres n'a pas de cote, son relief viendra du MNT maître (étape 4).
CATSLC n'est donné que là où OSM le dit : digues, et quai (CATSLC 6, avec son nom) pour un tronçon d'ouvrage qui suit
une voie man_made=quay ; noms, catégories des autres quais et perrés se saisissent à la main.
Une cale se saisit à la main, ou par [[squelette.ouvrages]] (contour sans terre), en surface SLCONS_A de CATSLC 12
ou 13, en eau, accolée au contour terre par sa tête.
Appontements sur pieux et pontons (man_made=pier) ne sont pas du squelette terre/mer : ils viennent avec les postes.
Corrections du premier jet par la fiche ([[squelette.corrections]], détail en tête de la table dans la fiche de
port_2000), dans une zone chacune : contour terre donné par une ligne (quai redressé, pied d'un talus d'enrochement
relevé là où OSM s'en écarte, terre à gauche ; ses sommets bornent les tronçons de cote), ou par la courbe de la PM du
coefficient 95 du MNT (côte naturelle seulement : une digue ou une rive en talus d'enrochement a son trait au pied de
l'enrochement, § 7.6.3) ; classe, CATSLC et nom du contour de la zone ; cote donnée (ouvrage ni mesuré ni coupé) ;
objets marqués `ecart` avec le motif. Avec `digue = true`, la terre de la zone, après les corrections, est une digue
(SLCONS_A et sa terre, cotées comme une digue d'OSM ; CATSLC et nom de la correction) : digue qu'OSM ne porte que dans
le trait de côte (Antifer). Une correction qui désigne par `voie` une digue en ligne, sans `trait`, en donne
une pièce : sa `ligne` (tracé relevé ; les pièces d'une voie la remplacent) ou celle d'OSM, CATSLC, nom, `watlev`, et
une cote donnée (`cote`, avec `source`), aucune (`sans_cote` : son motif), ou mesurée : quantile QUANTILE_DIGUE du MNT
à DEMI_DIGUE m de l'axe, en tronçons de cote homogène comme les quais (le MNS d'une digue qui couvre voit l'eau).
Plans d'eau à régime propre de la fiche ([[plans_eau]] : nom, voie OSM ou zone, régime, niveau ; § 7.6.6) : couche
plans_eau, l'eau du squelette dans le plan d'eau OSM, ou dans la zone (contour) que la fiche lui donne.
Ouvrages qu'OSM ne donne pas et que la fiche ajoute ([[squelette.ouvrages]] : passerelles d'un terminal) : écrits au
maître sous l'identifiant que la fiche leur donne, où elle fait foi (ajouter).
Les aperçus sont faits avant les contrôles : une anomalie se voit sur l'image avant d'arrêter l'outil.
"""

import argparse
import json
import tomllib
import warnings
from pathlib import Path

import numpy as np
import pyogrio.raw
import rasterio
import rasterio.errors
import rasterio.features
import rasterio.transform
import rasterio.warp
import shapely

from outils.chemins import BUILD, CONFIG, MAITRES, SOURCES
from outils.monde_s57 import gabarit
from outils.monde_s57.maitre_essai import admis_hors_patch, controler_maitre, ok
from pytheas.commun import geo

PRECISION = 0.01       # m : grille des coordonnées du maître ; deux sommets communs y sont égaux au bit près
TOLERANCE = 3.0        # m : ESTIME, 0,25 mm à l'échelle de compilation du port, 1:12 000 (§ 7.3.5) ; la simplification
                       # retire les sommets dont le triangle fait moins de TOLERANCE² (Visvalingam-Whyatt)
AIRE_MIN = 100.0       # m² : ESTIME, 0,8 mm de côté à 1:12 000 ; terre plus petite rendue à l'eau, miette de
                       # terre-plein jointe à sa voisine
BOUTS = 10.0           # m : ESTIME ; contour de digue ouvert refermé si ses bouts sont plus proches (Charles Olsen)
PRES_COTE = 5.0        # m : ESTIME, TOLERANCE et marge ; contour terre à moins de cela du trait de côte OSM : COALNE
BANDE = 15.0           # m : bande de quai des maquettes d'ETDEL (LeHavre_Antifer_maquettes3D v3.1, LISEZMOI § 4)
RETRAIT = (4.0, 12.0)  # m : ESTIME ; cote d'un quai relevée entre ces retraits de l'arête (la maquette la prend à 6 m)
ECART = 0.3            # m : ESTIME ; un tronçon de quai est coupé quand la cote s'écarte de plus de cela…
LONGUEUR_MIN = 20.0    # m : … sur un segment d'au moins cette longueur
PAS_RELIEF = 1.0       # m : rééchantillonnage du relief source pour les mesures
QUANTILE_DIGUE = 0.9   # cote d'une digue : ce quantile du relief sur son emprise. Audit des cotes du Havre du 11/11/2026
                       # (audit_cotes.py), validé par ETDEL : 4,54 à la digue Augustin Normand, sommet de ses bordures
DEMI_DIGUE = 8.0       # m : ESTIME ; digue en ligne cotée sur le MNT à cette distance de son axe au plus (blocs de 10 à 15 m)
PAS_DIGUE = 100.0      # m : ESTIME ; une digue en ligne cotée peut être coupée à des sommets espacés de cela au plus
CATSLC = {"breakwater": 1, "groyne": 2}   # man_made OSM → CATSLC (catalogue S-57 livré avec GDAL : 1 digue, 2 épi)
SEMIS_BOUT = 0.25      # m : ESTIME, bien sous le pas du semis (1 m) ; partage des bandes, voir terre-pleins
PENTES = (12, 13)      # CATSLC d'une cale (12 rampe, 13 cale de halage) : surface en eau, x3d_hauteur = cote de sa tête
VOISINAGE = 1500.0     # m : ESTIME ; l'eau du patch communique avec la mer jusqu'à cette distance au-delà de sa limite
                       # (Port 2000 : le bassin Théophile Ducrocq s'ouvre sur l'avant-port du pilote, qui touche la mer à 1,2 km)
QUAI = 6               # CATSLC d'un tronçon d'ouvrage qui suit une voie man_made=quay (catalogue S-57 : 6 quai)
VUE = ((0, 255, 0), (255, 255, 0), (255, 0, 0), (255, 0, 255))   # aperçus : LNDARE, COALNE_L, SLCONS_L, SLCONS_A


def lire_osm(chemin: Path) -> tuple[dict[int, tuple[dict, shapely.LineString]], list, set[int], str]:
    """Extrait OSM : {identifiant de voie: (étiquettes, ligne en Lambert Manche)}, surfaces natural=water, voies qui
    bordent ces surfaces, date des données."""
    donnees = json.loads(chemin.read_bytes())
    noeuds = [e for e in donnees["elements"] if e["type"] == "node"]
    rang = {e["id"]: k for k, e in enumerate(noeuds)}
    xy = np.column_stack(geo.geo_vers_monde([e["lat"] for e in noeuds], [e["lon"] for e in noeuds])).round(2)
    voies = {e["id"]: (e.get("tags", {}), shapely.LineString(xy[[rang[n] for n in e["nodes"]]]))
             for e in donnees["elements"]   # une voie coupée au bord de l'extrait n'a pas tous ses nœuds : laissée
             if e["type"] == "way" and len(e["nodes"]) > 1 and all(n in rang for n in e["nodes"])}

    def surface(lignes) -> shapely.Geometry:
        return shapely.union_all(shapely.get_parts(shapely.polygonize(list(lignes))))

    rives = {voie for voie, (etiquettes, ligne) in voies.items()
             if etiquettes.get("natural") == "water" and ligne.is_closed}
    eaux = [surface([voies[voie][1]]) for voie in rives]
    for e in donnees["elements"]:   # multipolygones dont toutes les voies sont dans l'extrait
        if e["type"] == "relation" and e.get("tags", {}).get("natural") == "water":
            membres = [(m["role"], m["ref"]) for m in e["members"] if m["type"] == "way"]
            if all(voie in voies for _, voie in membres):
                rives.update(voie for _, voie in membres)
                eaux.append(surface(voies[v][1] for role, v in membres if role != "inner").difference(
                    surface(voies[v][1] for role, v in membres if role == "inner")))
    return voies, eaux, rives, donnees["osm3s"]["timestamp_osm_base"][:10].replace("-", "")


def mosaique(dossier: Path, genre: str, boite, pas: float) -> tuple[np.ndarray, rasterio.Affine]:
    """Dalles IGN d'un genre (« mnt », « mns », « ortho »), décrites par le source.toml de leur dossier (boîte en
    WGS84), rééchantillonnées en Lambert Manche sur la boîte (x_min, y_min, x_max, y_max). Altitudes en m NGF-IGN69,
    nan sans donnée ; orthophoto en trois canaux, noire sans donnée."""
    x0, y0, x1, y1 = boite
    transformation = rasterio.transform.from_origin(x0, y1, pas, pas)
    relief = genre != "ortho"
    image = (np.full if relief else np.zeros)((1 if relief else 3, round((y1 - y0) / pas), round((x1 - x0) / pas)),
                                              *((np.nan, "float32") if relief else ("uint8",)))
    lat, lon = geo.monde_vers_geo(np.array([x0, x0, x1, x1]), np.array([y0, y1, y0, y1]))
    for dalle in tomllib.loads((dossier / "source.toml").read_text(encoding="utf-8"))["fichiers"]:
        nom, (sud, ouest, nord, est) = dalle["nom"], dalle["boite"]
        if not nom.startswith(genre + "/") or (nord < lat.min() or sud > lat.max() or est < lon.min()
                                               or ouest > lon.max()):
            continue
        if relief:   # float32 brut, −99999 sans donnée
            source = np.fromfile(dossier / nom, "<f4").reshape(1, dalle["hauteur"], dalle["largeur"])
            source[source < -1000.0] = np.nan
        else:
            with warnings.catch_warnings():   # les dalles n'ont pas de géoréférence : leur boîte est dans source.toml
                warnings.simplefilter("ignore", rasterio.errors.NotGeoreferencedWarning)
                with rasterio.open(dossier / nom) as fichier:
                    source = fichier.read()
        partie = np.full_like(image, np.nan) if relief else np.zeros_like(image)
        rasterio.warp.reproject(
            source, partie, src_crs="EPSG:4326", dst_crs=gabarit.scr(), dst_transform=transformation,
            src_transform=rasterio.transform.from_bounds(ouest, sud, est, nord, dalle["largeur"], dalle["hauteur"]),
            src_nodata=np.nan if relief else None, dst_nodata=np.nan if relief else None,
            resampling=rasterio.warp.Resampling.bilinear)
        image = np.where(np.isnan(partie) if relief else ~partie.any(0), image, partie)
    return (image[0] if relief else image), transformation


def segments(lignes) -> np.ndarray:
    """Segments à deux sommets de lignes ou d'anneaux."""
    return np.concatenate([shapely.linestrings(np.stack([c[:-1], c[1:]], axis=1))
                           for c in map(shapely.get_coordinates, lignes)])


def nouer(lignes) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Limites nouées ensemble, une seule fois, sur la grille : arêtes (segments) et leurs milieux, faces et un point
    dans chacune. Surfaces refaites de ces faces et lignes refaites de ces arêtes partagent leurs sommets (§ 7.6.3)."""
    noeuds = shapely.get_parts(shapely.union_all(list(lignes), grid_size=PRECISION))
    aretes, faces = segments(noeuds), shapely.get_parts(shapely.polygonize(noeuds))
    return aretes, shapely.line_interpolate_point(aretes, 0.5, normalized=True), faces, shapely.point_on_surface(faces)


def morceaux(geometrie, dimension: int) -> list:
    """Parties simples d'une géométrie, de la dimension voulue (1 ligne, 2 surface)."""
    return [g for g in shapely.get_parts(geometrie) if shapely.get_dimensions(g) == dimension and not g.is_empty]


def terre_mer(voies: dict, eaux: list, emprise, voisinage: float = VOISINAGE,
              fleuve: list | None = None) -> tuple[list, list, list, list]:
    """Terres hors digues, digues en surface [(voie, surface)], digues en ligne [(voie, ligne)], trait de côte OSM.
    La communication avec la mer se cherche jusqu'à `voisinage` au-delà de la limite du patch ([squelette].voisinage
    de la fiche, VOISINAGE par défaut : bassins à flot du Havre, à plus de 3 km de la mer par l'eau d'OSM).
    Avec `fleuve` (surfaces d'eau OSM du fleuve, [squelette].fleuve de la fiche), la mer est ce fleuve et sa rive tient
    lieu de trait de côte : Seine aval, où OSM n'a aucun natural=coastline."""
    large = emprise.buffer(voisinage)
    cote = [ligne for etiquettes, ligne in voies.values()
            if etiquettes.get("natural") == "coastline" and ligne.intersects(large)]
    if fleuve is None:
        faces = [f for f in shapely.get_parts(shapely.polygonize(shapely.get_parts(
            shapely.union_all([large.boundary, *cote])))) if large.contains(f.representative_point())]
        # OSM : terre à gauche du trait de côte, mer à droite ; sondes à 1 m du milieu de chaque segment.
        a, b = (np.concatenate([shapely.get_coordinates(ligne)[tranche] for ligne in cote])
                for tranche in (slice(None, -1), slice(1, None)))
        ecart = (b - a)[:, ::-1] * (-1.0, 1.0) / np.hypot(*(b - a).T)[:, None]   # normale unitaire, à gauche
        mer = shapely.union_all([f for f in faces if shapely.contains_xy(f, *((a + b) / 2 - ecart).T).sum()
                                 > shapely.contains_xy(f, *((a + b) / 2 + ecart).T).sum()])
    else:
        mer = shapely.union_all(fleuve)
        cote = morceaux(shapely.boundary(mer), 1)
    eau = shapely.union_all([mer, *(e for e in eaux if e.intersects(large))]).intersection(large)
    communique = shapely.union_all([g for g in morceaux(eau, 2) if g.intersects(mer)])   # ce qui communique avec la mer
    eau = shapely.union_all(morceaux(shapely.intersection(communique, emprise, grid_size=PRECISION), 2))

    ouvrages = {voie: ligne for voie, (etiquettes, ligne) in voies.items()
                if etiquettes.get("man_made") in CATSLC and ligne.intersects(emprise)}
    ouverts = shapely.line_merge(shapely.union_all([o for o in ouvrages.values() if not o.is_closed]))
    digues, jetees = [], []
    for ligne in [o for o in ouvrages.values() if o.is_closed] + morceaux(ouverts, 1):
        voie = max(ouvrages, key=lambda v: ligne.intersection(ouvrages[v]).length)
        if ligne.is_closed or shapely.distance(*shapely.points(ligne.coords[::len(ligne.coords) - 1])) < BOUTS:
            digues += [(voie, g) for g in morceaux(shapely.intersection(
                shapely.Polygon(ligne.coords), emprise, grid_size=PRECISION), 2)]
        else:
            jetees.append((voie, ligne))
    solide = shapely.union_all([g for _, g in digues])
    terres = morceaux(shapely.difference(emprise, eau.union(solide), grid_size=PRECISION), 2)
    # AIRE_MIN porte sur la terre entière, pas sur le morceau que la limite du patch en coupe : un morceau plus petit
    # qui touche la limite reste s'il appartient à une terre d'au moins AIRE_MIN sur l'emprise élargie (sinon le maître
    # voisin garde l'autre côté et la couture perd un bout de côte : base_poole / base_southampton, voie OSM 680981913)
    coupe = lambda g: shapely.dwithin(g, emprise.exterior, 2 * PRECISION)
    entieres = shapely.union_all([t for t in morceaux(shapely.difference(
        large, communique.union(solide), grid_size=PRECISION), 2) if t.area >= AIRE_MIN]) if any(
        g.area < AIRE_MIN and coupe(g) for g in terres) else None   # calculée seulement s'il y a un morceau coupé
    terres = [g for g in terres if g.area >= AIRE_MIN
              or (coupe(g) and shapely.intersection(g, entieres).area > 0)]
    return terres, digues, jetees, cote


def mesurer(ligne, terre, mnt: np.ndarray, transformation, bornes=RETRAIT) -> list[np.ndarray]:
    """Altitudes du MNT relevées côté terre en retrait de chaque segment de la ligne (m NGF-IGN69)."""
    sommets, mesures = shapely.get_coordinates(ligne), []
    for a, b in zip(sommets[:-1], sommets[1:]):
        longueur = np.hypot(*(b - a))
        le_long = a + np.arange(1.0, max(longueur, 2.0), 2.0)[:, None] * (b - a) / longueur
        normale = np.array([a[1] - b[1], b[0] - a[0]]) / longueur
        points = np.concatenate([le_long + retrait * normale for cote in (-1.0, 1.0)
                                 for retrait in cote * np.arange(bornes[0], bornes[1] + 1.0, 2.0)])
        points = points[shapely.contains_xy(terre, *points.T)]
        z = mnt[rasterio.transform.rowcol(transformation, *points.T)] if len(points) else np.empty(0)
        mesures.append(z[np.isfinite(z)])
    return mesures


def zone_de(correction: dict, voies: dict) -> shapely.Geometry:
    """Zone d'une correction de la fiche : son contour (`zone`), ou sa ligne, ou la voie OSM (surface si elle est
    fermée), élargie de `largeur`."""
    if "zone" in correction:
        return shapely.Polygon(correction["zone"])
    if "voie" in correction:
        ligne = voies[correction["voie"]][1]
        return (shapely.Polygon(ligne.coords) if ligne.is_closed else ligne).buffer(correction["largeur"])
    return shapely.LineString(correction["ligne"]).buffer(correction["largeur"], cap_style="flat")


def corriger(fiche: dict, zones: list, terres: list, digues: list, emprise) -> tuple[list, list]:
    """Corrections de la fiche ([[squelette.corrections]]), dans l'ordre, chacune dans sa zone : le contour terre y est
    la ligne de la fiche (trait = "ligne", terre à sa gauche : quai redressé, pied d'un talus d'enrochement relevé), ou la
    courbe de la PM du coefficient 95 du MNT (trait = "pm95" : côte naturelle seulement, § 7.6.3). Les digues gardent
    leur emprise OSM. L'eau qui ne communique plus avec celle d'OSM est rendue à la terre."""
    corrections = fiche["squelette"]["corrections"]
    niveaux, (x0, y0, x1, y1) = fiche["niveaux"], shapely.union_all(zones).bounds
    mnt, transformation = mosaique(SOURCES / fiche["sources"]["relief"], "mnt",
                                   (np.floor(x0), np.floor(y0), np.ceil(x1), np.ceil(y1)), PAS_RELIEF)
    connu, dessus = (shapely.union_all([shapely.geometry.shape(g) for g, v in rasterio.features.shapes(
        masque.astype("uint8"), transform=transformation) if v]) for masque in (
        np.isfinite(mnt), mnt - niveaux["nm_ign69"] >= niveaux["pm95"]))
    terre, avant = shapely.union_all(terres), shapely.difference(emprise, shapely.union_all([*terres, *(
        g for _, g in digues)]))
    for correction, zone in zip(corrections, zones):
        if correction.get("trait") == "ligne":
            ligne = shapely.LineString(correction["ligne"])
            terre = terre.difference(zone).union(ligne.buffer(correction["largeur"], single_sided=True))
        elif correction.get("trait") == "pm95":   # sans trait : attributs seuls (nom d'une digue)
            zone = zone.intersection(connu)
            terre = terre.difference(zone).union(dessus.intersection(zone).difference(shapely.union_all(
                [g for _, g in digues])))
    surface = lambda g: shapely.union_all(morceaux(g, 2))   # sans les restes en ligne ou en point des opérations
    digues = [(voie, p) for voie, g in digues for p in morceaux(shapely.intersection(
        surface(g), emprise, grid_size=PRECISION), 2) if p.area >= AIRE_MIN]
    solide, terre = shapely.union_all([g for _, g in digues]), surface(terre)
    eau = [g for g in morceaux(shapely.difference(emprise, terre.union(solide), grid_size=PRECISION), 2)
           if g.intersects(avant)]
    return [g for g in morceaux(shapely.difference(emprise, shapely.union_all([*eau, solide]), grid_size=PRECISION), 2)
            if g.area >= AIRE_MIN], digues


def fleuve_de(fiche: dict, emprise) -> list | None:
    """Surfaces d'eau OSM du fleuve ([squelette].fleuve de la fiche) qui touchent l'emprise élargie, entières ; sans la
    clé, None (terre_mer cherche alors la mer par le trait de côte). Lues par dessiner et par fonds.Milieux."""
    if "fleuve" not in fiche.get("squelette", {}):
        return None
    from outils.monde_socle import base_terre   # import tardif : base_terre importe ce module
    return list(base_terre.surfaces({"sources": {"osm": [fiche["sources"]["osm_complet"]]}}, emprise,
                                    fiche["squelette"]["fleuve"]).values())


def dessiner(fiche: dict, emprise) -> dict[str, list[dict]]:
    """Objets du squelette par table, pour gabarit.creer."""
    code, nm_ign69, pm95 = fiche["zone"]["code"], fiche["niveaux"]["nm_ign69"], fiche["niveaux"]["pm95"]
    voies, eaux, rives, date = lire_osm(SOURCES / fiche["sources"]["osm"])
    terres, digues, jetees, cote = terre_mer(voies, eaux, emprise, fiche.get("squelette", {}).get("voisinage", VOISINAGE),
                                             fleuve_de(fiche, emprise))
    corrections = fiche.get("squelette", {}).get("corrections", [])
    zones = [zone_de(c, voies) for c in corrections]
    if corrections:
        terres, digues = corriger(fiche, zones, terres, digues, emprise)
    for k, zone in enumerate(zones):   # digue que la fiche déclare dans la terre d'OSM (rang -1 - k au lieu d'une voie)
        if corrections[k].get("digue"):
            terre = shapely.union_all(terres)
            digues += [(-1 - k, g) for g in morceaux(shapely.intersection(terre, zone, grid_size=PRECISION), 2)]
            terres = [g for g in morceaux(shapely.difference(terre, zone, grid_size=PRECISION), 2) if g.area >= AIRE_MIN]

    # --- Simplification d'une seule couverture : terres, digues et eau, la limite du patch gardée telle quelle.
    eau = morceaux(shapely.difference(emprise, shapely.union_all([*terres, *(g for _, g in digues)]),
                                      grid_size=PRECISION), 2)
    couverture = [*terres, *(g for _, g in digues), *eau]
    _, _, faces, dedans = nouer(shapely.boundary(couverture))
    couverture = shapely.coverage_simplify([shapely.coverage_union_all(faces[shapely.contains(g, dedans)])
                                            for g in couverture], TOLERANCE, simplify_boundary=False)
    terres, formes_digues = list(couverture[:len(terres)]), list(couverture[len(terres):len(terres) + len(digues)])
    solide, sec = shapely.coverage_union_all(formes_digues), shapely.coverage_union_all(couverture[:-len(eau)])

    # --- Contour terre hors digues, segment par segment : côte naturelle près du trait de côte OSM, ouvrage sinon.
    bord = segments(shapely.get_rings(shapely.get_parts(sec)))
    milieux = shapely.line_interpolate_point(bord, 0.5, normalized=True)
    rivage = ~(shapely.dwithin(milieux, emprise.boundary, PRECISION)
               | shapely.dwithin(milieux, solide.boundary, PRECISION))
    bord, naturel = bord[rivage], shapely.dwithin(milieux[rivage], shapely.union_all(cote), PRES_COTE)
    rang = np.full(len(bord), -1)   # correction de la fiche qui fait foi pour le segment (la dernière dont il est dans la zone)
    for k, (correction, zone) in enumerate(zip(corrections, zones)):
        dans = shapely.contains(zone, milieux[rivage])
        rang[dans], naturel[dans] = k, correction.get("classe") == "COALNE"
    cotes_naturelles, ouvrages = ([(r, g) for r in np.unique(rang) for g in morceaux(shapely.line_merge(
        shapely.multilinestrings(bord[(naturel == classe) & (rang == r)])), 1)] for classe in (True, False))
    # Les sommets d'une ligne de la fiche, que la simplification ôte quand ils sont alignés, sont remis : ce sont les
    # limites possibles des tronçons de cote homogène d'un ouvrage droit.
    ouvrages = [(r, shapely.snap(g, shapely.multipoints(corrections[r]["ligne"]), PRECISION)
                 if r >= 0 and corrections[r].get("trait") == "ligne" else g) for r, g in ouvrages]

    # --- Cotes : quais coupés en tronçons de cote homogène, digues.
    x0, y0, x1, y1 = sec.bounds
    boite = (np.floor(x0) - 20.0, np.floor(y0) - 20.0, np.ceil(x1) + 20.0, np.ceil(y1) + 20.0)
    relief = Path(fiche["sources"]["relief"])
    (mnt, transformation), (mns, _) = (mosaique(SOURCES / relief, genre, boite, PAS_RELIEF) for genre in ("mnt", "mns"))
    shapely.prepare(sec)

    def cote_nm(altitudes, quantile: float = 0.5) -> float | None:
        """Cote au-dessus du niveau moyen, arrondie à 5 cm, de la médiane (ou d'un autre quantile) d'altitudes
        NGF-IGN69 ; None sans mesure."""
        return (round(round((np.quantile(altitudes, quantile) - nm_ign69) / 0.05) * 0.05, 2)
                if len(altitudes) >= 5 else None)

    def crete(forme) -> tuple[float | None, str]:
        """Cote d'une digue et relief qui la donne : le MNT s'il la porte, sinon le MNS."""
        dans = rasterio.features.rasterize([forme], mnt.shape, transform=transformation).astype(bool)
        sol = cote_nm(mnt[dans & np.isfinite(mnt)], QUANTILE_DIGUE)
        if sol is not None and sol >= pm95:
            return sol, "mnt"
        return cote_nm(mns[dans & np.isfinite(mns)], QUANTILE_DIGUE), "mns"

    quais = []   # (ligne, cote, correction)
    for correction, ouvrage in ouvrages:
        sommets = shapely.get_coordinates(ouvrage)   # talus : `retrait` de la fiche, le terre-plein derrière la crête
        donnee = corrections[correction].get("cote") if correction >= 0 else None   # cote de la fiche : un tronçon, non mesuré
        mesures = mesurer(ouvrage, sec, mnt, transformation, corrections[correction].get("retrait", RETRAIT)
                          if correction >= 0 else RETRAIT) if donnee is None else [np.empty(0)] * (len(sommets) - 1)
        longueurs = np.hypot(*(sommets[1:] - sommets[:-1]).T)
        debut, courant = 0, []
        for k, mesure in enumerate([*mesures, None]):
            fin = mesure is None
            if not fin and len(mesure) and any(len(m) for m in courant):   # jamais de tronçon court
                long = min(longueurs[k], longueurs[debut:k].sum()) >= LONGUEUR_MIN
                fin = long and abs(np.median(mesure) - np.median(np.concatenate(courant))) > ECART
            if fin:
                quais.append((shapely.LineString(sommets[debut:k + 1]),
                              cote_nm(np.concatenate(courant)) if donnee is None else donnee, correction))
                debut, courant = k, []
            courant.append(mesure)
    cretes = [crete(g) for g in formes_digues]
    pieces = []   # digues en ligne (voie, ligne, cote, correction) : pièces de la fiche, ou la voie OSM (correction -1)
    for voie, ligne in jetees:
        for k in [k for k, c in enumerate(corrections) if c.get("voie") == voie] or [-1]:
            c = corrections[k] if k >= 0 else {}
            axe = shapely.LineString(c["ligne"]) if "ligne" in c else ligne
            if k < 0 or "cote" in c or "sans_cote" in c:
                pieces.append((voie, axe, c.get("cote"), k))
                continue
            axe = shapely.segmentize(axe, PAS_DIGUE)
            x0, y0, x1, y1 = axe.buffer(DEMI_DIGUE + 2.0).bounds
            mnt_d, t_d = mosaique(SOURCES / relief, "mnt", (np.floor(x0), np.floor(y0), np.ceil(x1), np.ceil(y1)), PAS_RELIEF)
            sommets = shapely.get_coordinates(axe)
            mesures = mesurer(axe, axe.buffer(DEMI_DIGUE + 1.0), mnt_d, t_d, (0.0, DEMI_DIGUE))
            longueurs, q = np.hypot(*(sommets[1:] - sommets[:-1]).T), lambda z: np.quantile(z, QUANTILE_DIGUE)
            debut, courant = 0, []
            for j, mesure in enumerate([*mesures, None]):   # coupe des quais, sur le quantile de la digue
                fin = mesure is None
                if not fin and len(mesure) and any(len(m) for m in courant):
                    fin = (min(longueurs[j], longueurs[debut:j].sum()) >= LONGUEUR_MIN
                           and abs(q(mesure) - q(np.concatenate(courant))) > ECART)
                if fin:
                    pieces.append((voie, shapely.LineString(sommets[debut:j + 1]).simplify(PRECISION),
                                   cote_nm(np.concatenate(courant), QUANTILE_DIGUE), k))
                    debut, courant = j, []
                courant.append(mesure)
    jetees = [(voie, ligne) for voie, ligne, _, _ in pieces]

    # --- Terre-pleins : ruban de BANDE m derrière les quais cotés, chaque point au tronçon coté le plus proche. Partage :
    # cellules de Voronoï de points semés sur tout le contour terre, tronçon par tronçon (le reste du contour : rang -1),
    # au pas d'un mètre au plus et à SEMIS_BOUT de chaque bout, si bien que la limite entre deux morceaux voisins part
    # de leur sommet commun, sur la bissectrice. Terres, digues, ruban, limites entre cellules de rangs différents (dans
    # les terres et le ruban) et digues en ligne sont noués ensemble ; tout objet est refait de ces faces et arêtes. Une
    # face va au tronçon de sa cellule, ou, dans celle du reste du contour, au tronçon coté le plus proche.
    cotes = [ligne if hauteur is not None else shapely.LineString() for ligne, hauteur, _ in quais]
    ruban = shapely.union_all(cotes).buffer(BANDE, cap_style="square", join_style="mitre", mitre_limit=2.0)
    reste = morceaux(shapely.line_merge(shapely.difference(shapely.difference(sec.boundary, emprise.boundary,
                                                                              grid_size=PRECISION),
                                                           shapely.union_all(cotes), grid_size=PRECISION)), 1)
    graines, rangs = [], []
    for k, ligne in [*enumerate(cotes), *((-1, g) for g in reste)]:
        if not ligne.is_empty:
            n = int(np.ceil(max(ligne.length - 2 * SEMIS_BOUT, 0.0))) + 1
            graines += list(shapely.line_interpolate_point(ligne, np.linspace(
                SEMIS_BOUT, ligne.length - SEMIS_BOUT, n) if ligne.length > 2 * SEMIS_BOUT else [ligne.length / 2]))
            rangs += [k] * n
    rangs = np.array(rangs)
    cellules = shapely.get_parts(shapely.voronoi_polygons(shapely.multipoints(graines), extend_to=ruban.envelope,
                                                          ordered=True))
    domaine = shapely.intersection(shapely.union_all(terres), ruban)
    limites = [shapely.intersection(shapely.boundary(shapely.coverage_union_all(cellules[rangs == k])), domaine)
               for k in np.unique(rangs)]
    bouts = shapely.multipoints(np.concatenate([np.empty((0, 2)), *(shapely.get_coordinates(shapely.boundary(c))
                                                                     for c in cotes)]))   # garde : aucun ouvrage coté
    aretes, milieux, faces, dedans = nouer([*shapely.boundary([*terres, *formes_digues, ruban]),
                                            *shapely.snap(limites, bouts, 2 * PRECISION),
                                            *(ligne for _, ligne in jetees)])
    libre = shapely.contains(shapely.union_all(terres), dedans)
    proche = rangs[shapely.STRtree(graines).nearest(dedans)]
    sans = proche < 0
    if any(not c.is_empty for c in cotes):   # garde : sans ouvrage coté, pas de bande
        proche[sans] = np.nanargmin([shapely.distance(ligne, dedans[sans]) for ligne in cotes], axis=0)
    en_bande = libre & shapely.contains(ruban, dedans)
    parties = [(rang, g) for rang in np.unique(proche[en_bande])
               for g in morceaux(shapely.coverage_union_all(faces[en_bande & (proche == rang)]), 2)]
    parties += [(None, g) for g in morceaux(shapely.coverage_union_all(faces[libre & ~en_bande]), 2)]
    surfaces = []   # [tronçon ou None, surface] : une bande par tronçon, la plus grande ; le reste est terre sans cote
    for rang, g in sorted(parties, key=lambda partie: -partie[1].area):
        if g.area < AIRE_MIN and (rang is None or rang in [r for r, _ in surfaces]):   # miette : jointe à la surface
            # qui la borde le plus ; pas la seule bande d'un tronçon (demi-éperon de Port 2000, 66 m²)
            voisine = max(surfaces, key=lambda surface: g.boundary.intersection(surface[1].boundary).length)
            voisine[1] = shapely.coverage_union_all([voisine[1], g])
        else:
            surfaces.append([None if rang in [r for r, _ in surfaces] else rang, g])
    bandes, restes = {r: g for r, g in surfaces if r is not None}, [g for r, g in surfaces if r is None]
    formes_digues = [shapely.coverage_union_all(faces[shapely.contains(g, dedans)]) for g in formes_digues]

    def aretes_de(ligne, garde=True) -> list:
        """La ligne refaite des arêtes nouées."""
        return morceaux(shapely.line_merge(shapely.multilinestrings(
            aretes[shapely.dwithin(milieux, ligne, 2 * PRECISION) & garde])), 1)

    # --- Objets : provenance OSM de chacun (voie la plus proche de son milieu), numéros par classe.
    sources = {voie: ligne for voie, (etiquettes, ligne) in voies.items() if ligne.intersects(emprise) and (
        etiquettes.get("natural") == "coastline" or etiquettes.get("man_made") in CATSLC or voie in rives)}
    arbre, cles = shapely.STRtree(list(sources.values())), list(sources)
    objets: dict[str, list[dict]] = {"ids": []}

    def objet(couche: str, geometrie, source: str, **attributs) -> None:
        numero = 1 + sum(len(lignes) for table, lignes in objets.items() if table[:6] == couche[:6])
        id_monde = f"{code}-{couche[:6].upper().replace('_', '')}-{numero:04d}"   # plans_eau : PLANS
        objets.setdefault(couche, []).append({"geometry": geometrie, "id_monde": id_monde, "SORIND": source,
                                              "SORDAT": date, "ecart": False, **attributs})
        objets["ids"].append({"id_monde": id_monde, "fidn": len(objets["ids"]) + 1})

    def voie_de(ligne) -> str:
        return f"OSM way/{cles[arbre.nearest(shapely.line_interpolate_point(ligne, 0.5, normalized=True))]}"

    quais_osm = {voie: ligne for voie, (etiquettes, ligne) in voies.items()
                 if etiquettes.get("man_made") == "quay" and ligne.intersects(emprise)}
    def corrige(rang: int) -> tuple[str, dict]:
        """Source et attributs que donne une correction de la fiche (rang -1 : aucune)."""
        if rang < 0:
            return "", {}
        c = corrections[rang]
        return c["source"], {"ecart": True, "ecart_motif": c["motif"]} | {
            champ: c[cle] for champ, cle in (("OBJNAM", "objnam"), ("CATSLC", "catslc"), ("WATLEV", "watlev")) if cle in c}

    for reste in restes:
        objet("LNDARE_A", reste, "OSM natural=coastline et natural=water")
    for rang, (ligne, hauteur, correction) in enumerate(quais):
        milieu = shapely.line_interpolate_point(ligne, 0.5, normalized=True)
        quai = next((voie for voie, l in quais_osm.items() if shapely.dwithin(l, milieu, PRES_COTE)), None)
        nom = {} if quai is None else {"OBJNAM": voies[quai][0].get("name"), "CATSLC": QUAI}
        trace, champs = corrige(correction)
        source = (trace or voie_de(ligne) if quai is None or trace else f"OSM way/{quai}") + (
            f" ; cote {relief.name}/mnt" if hauteur is not None else "")
        for partie in aretes_de(ligne):
            objet("SLCONS_L", partie, source, x3d_hauteur=hauteur, **(nom | champs))
        if rang in bandes:
            objet("LNDARE_A", bandes[rang], f"{source} ; bande de quai de {BANDE:.0f} m", x3d_hauteur=hauteur,
                  **{c: v for c, v in (nom | champs).items() if c != "CATSLC"})
    for (voie, _), forme, (hauteur, genre) in zip(digues, formes_digues, cretes):
        etiquettes = voies[voie][0] if voie > 0 else {"man_made": "breakwater"}   # digue de la fiche : CATSLC à elle
        trace, champs = corrige(-1 - voie if voie < 0 else max(
            (k for k, c in enumerate(corrections) if c.get("voie") == voie), default=-1))
        commun = {"OBJNAM": etiquettes.get("name"), "x3d_hauteur": hauteur} | champs
        source = (f"OSM way/{voie}" + (f" ; emprise {trace}" if trace else "") if voie > 0 else trace) + (
            f" ; cote {relief.name}/{genre}" if hauteur is not None else "")
        objet("LNDARE_A", forme, source, **{c: v for c, v in commun.items() if c != "CATSLC"})
        objet("SLCONS_A", forme, source, **({"CATSLC": CATSLC[etiquettes["man_made"]]} | commun))
    for correction, ligne in cotes_naturelles:
        trace, champs = corrige(correction)
        for partie in aretes_de(ligne):
            objet("COALNE_L", partie, trace or voie_de(ligne), **{c: v for c, v in champs.items() if c[:3] == "eca"})
    # shortcut: une digue en ligne qui sortirait du contour n'y est pas coupée ; le contrôle « dans l'emprise »
    # arrêterait alors l'outil : la couper à la limite du patch ce jour-là.
    for voie, ligne, hauteur, k in pieces:   # digue en ligne : sa partie en eau
        etiquettes = voies[voie][0]
        trace, champs = corrige(k)
        mesure = k >= 0 and hauteur is not None and "cote" not in corrections[k]
        for partie in aretes_de(ligne, ~shapely.dwithin(milieux, sec, 2 * PRECISION)):
            objet("SLCONS_L", partie, (trace or f"OSM way/{voie}") + (f" ; cote {relief.name}/mnt" if mesure else ""),
                  **({"OBJNAM": etiquettes.get("name"), "CATSLC": CATSLC[etiquettes["man_made"]]}
                     | ({"x3d_hauteur": hauteur} if k >= 0 else {}) | champs))
    for p in fiche.get("plans_eau", []):   # plan d'eau à régime propre : l'eau du squelette dans sa zone ou le plan d'eau OSM
        osm = shapely.Polygon(p["zone"] if "zone" in p else voies[p["voie"]][1].coords)
        for g in morceaux(shapely.union_all([shapely.intersection(e, osm, grid_size=PRECISION)
                                             for e in couverture[-len(eau):]]), 2):
            if g.area < AIRE_MIN:   # liseré d'eau le long de la limite du patch, laissé par les arrondis de la grille
                continue
            objet("plans_eau", g, p["source"], nom=p["nom"], regime=p["regime"], niveau=p.get("niveau", np.nan))
    return objets


def controler(chemin: Path, fiche: dict, emprise) -> None:
    """Contrôles du maître d'essai qui valent à cet étage, puis ceux des cotes."""
    maitre = controler_maitre(chemin, fiche["zone"]["code"], emprise, admis_hors_patch(fiche))
    print("  objets :", ", ".join(f"{table} {len(lignes)}" for table, lignes in maitre.items() if lignes))
    terres = {o["id_monde"]: o for o in maitre["LNDARE_A"]}
    digues = [o for o in maitre["SLCONS_A"] if o["CATSLC"] not in PENTES]
    ok(all(np.isfinite(o["x3d_hauteur"]) and any(o["geometry"].equals(t["geometry"])
                                                  and o["x3d_hauteur"] == t["x3d_hauteur"] for t in terres.values())
           for o in digues), f"{len(digues)} digues : chacune sa cote et sa terre de même emprise")
    cales, terre = [o for o in maitre["SLCONS_A"] if o["CATSLC"] in PENTES], shapely.union_all(
        [t["geometry"] for t in terres.values()])
    ok(all(np.isfinite(o["x3d_hauteur"]) and o["geometry"].relate_pattern(terre, "F***1****") for o in cales),
       f"{len(cales)} cales : chacune sa cote de tête, hors des terres et accolée au contour terre")
    sans_cote = [o["id_monde"] for o in maitre["SLCONS_L"] if not np.isfinite(o["x3d_hauteur"])]
    print(f"  {len(maitre['SLCONS_L']) - len(sans_cote)} ouvrages en ligne cotés ; sans cote : {sans_cote or 'aucun'}")
    designees = [c for c in fiche.get("squelette", {}).get("corrections", []) if "voie" in c and "trait" not in c]
    muettes = [o["id_monde"] for o in maitre["SLCONS_L"] if not np.isfinite(o["x3d_hauteur"]) and any(
        c["motif"] == o["ecart_motif"] and "sans_cote" not in c for c in designees)]
    ok(not muettes, f"digues en ligne de la fiche : chacune sa cote ou son motif d'absence (sans_cote) ; "
                    f"sans l'un ni l'autre : {muettes or 'aucune'}")
    formes = [o["geometry"] for o in digues]
    bandes = [t for t in terres.values() if np.isfinite(t["x3d_hauteur"]) and not any(t["geometry"].equals(f) for f in formes)]
    faux = []   # bande qui borde sur plus de LONGUEUR_MIN un ouvrage coté dont la cote s'écarte de la sienne de plus de 5 cm
    for t in bandes:
        bord = t["geometry"].buffer(2 * PRECISION)
        faux += [f"{t['id_monde']} {t['x3d_hauteur']:.2f} ({o['id_monde']} {o['x3d_hauteur']:.2f} sur {long:.0f} m)"
                 for o in maitre["SLCONS_L"] if np.isfinite(o["x3d_hauteur"]) and abs(o["x3d_hauteur"] - t["x3d_hauteur"])
                 > 0.05 + 1e-9 and (long := o["geometry"].intersection(bord).length) > LONGUEUR_MIN]
    print(f"  {len(bandes)} bandes de quai : aucune ne borde sur plus de {LONGUEUR_MIN:.0f} m un ouvrage coté à plus de 5 cm "
          f"de sa cote ; écarts, à vérifier : {'; '.join(faux) or 'aucun'}")
    pm95 = fiche["niveaux"]["pm95"]
    bas = [o["id_monde"] for o in maitre["SLCONS_L"] + digues if o["x3d_hauteur"] < pm95]
    print(f"  ouvrages cotés sous la PM du coefficient 95 ({pm95:+.2f} m), à vérifier : {bas or 'aucun'}")
    cotes = {i: float(o["x3d_hauteur"]) for i, o in terres.items() if np.isfinite(o["x3d_hauteur"])}
    if cotes != fiche["terre_pleins"]:
        print("  [terre_pleins] du maître, à reporter dans la fiche :")
        print("\n".join(f'"{i}" = {cotes[i]:.2f}' + (f"   # {terres[i]['OBJNAM']}" if terres[i]["OBJNAM"] else "")
                        for i in sorted(cotes)))
    ok(cotes == fiche["terre_pleins"],
       f"{len(cotes)} terre-pleins et digues : cotes du maître et de la fiche concordantes, de "
       f"{min(cotes.values(), default=np.nan):.2f} à {max(cotes.values(), default=np.nan):.2f} m NM")


def ajouter(chemin: Path, fiche: dict) -> None:
    """Ouvrages que la fiche ajoute au squelette ([[squelette.ouvrages]]), écrits au maître sous leur identifiant à la
    place de ce qu'il y portait : une ligne (SLCONS_L : `ligne`, `cote`), ou une surface (SLCONS_A : `contour`) et sa
    terre de même emprise (LNDARE_A : `terre`), toutes deux à la cote de [terre_pleins], ou une cale (surface sans
    `terre`, en eau, à la `cote` de sa tête) ; `watlev` et `objnam` facultatifs. Rien n'est écrit quand le maître les
    porte déjà tels quels."""
    from outils.monde_s57.fonds import lire   # imports tardifs : fonds et navigation importent ce module
    from outils.monde_s57.navigation import ecrire, lire_ids, refaire_a_neuf
    voulus = {"SLCONS_L": [], "SLCONS_A": [], "LNDARE_A": []}
    for o in fiche.get("squelette", {}).get("ouvrages", []):
        surface = "contour" in o
        commun = {"geometry": shapely.Polygon(o["contour"]) if surface else shapely.LineString(o["ligne"]),
                  "x3d_hauteur": fiche["terre_pleins"][o["terre"]] if "terre" in o else o["cote"], "SORIND": o["source"],
                  "SORDAT": o["date"], "ecart": True, "ecart_motif": o["motif"]}
        voulus["SLCONS_A" if surface else "SLCONS_L"].append(
            commun | {"id_monde": o["id"], "CATSLC": o["catslc"], "INFORM": o["quoi"]}
            | ({"WATLEV": o["watlev"]} if "watlev" in o else {}) | ({"OBJNAM": o["objnam"]} if "objnam" in o else {}))
        if "terre" in o:
            voulus["LNDARE_A"].append(commun | {"id_monde": o["terre"]})
    au_maitre = {table: {o["id_monde"]: o for o in lire(chemin, table)} for table in voulus}
    if all(o["id_monde"] in au_maitre[table] and all(
            au_maitre[table][o["id_monde"]][c].equals_exact(v, 0) if c == "geometry" else
            (x := au_maitre[table][o["id_monde"]][c]) == v or x != x and v != v   # nan : sans cote
            for c, v in o.items()) for table in voulus for o in voulus[table]):
        return
    ids = lire_ids(chemin)
    for table, lignes in voulus.items():
        for o in lignes:
            ids.setdefault(o["id_monde"], 1 + max(ids.values()))
            au_maitre[table][o["id_monde"]] = o   # un identifiant déjà là garde son rang, un nouveau va au bout
    ecrire(chemin, {table: list(objets.values()) for table, objets in au_maitre.items()}
           | {"ids": [{"id_monde": i, "fidn": f} for i, f in ids.items()]})
    refaire_a_neuf(chemin)   # octets indépendants du fichier de départ
    print(f"  ouvrages de la fiche écrits au maître : {', '.join(o['id_monde'] for t in voulus for o in voulus[t])}")


def apercus(dossier: Path, fiche: dict, emprise, chemin: Path) -> None:
    """Squelette superposé à la BD ORTHO, une image géoréférencée par vue de la fiche, et limite du patch pour QGIS."""
    dossier.mkdir(parents=True, exist_ok=True)
    terres, cotes, quais, digues = (shapely.from_wkb(pyogrio.raw.read(chemin, layer=table, columns=[])[2])
                                    for table in ("LNDARE_A", "COALNE_L", "SLCONS_L", "SLCONS_A"))
    blanc, bouts = (255, 255, 255), shapely.boundary(np.concatenate([cotes, quais]))
    for nom, (*boite, pas) in fiche["apercus"].items():
        image, transformation = mosaique(SOURCES / fiche["sources"]["ortho"], "ortho", boite, pas)
        # terres en trait fin, limite du patch et bouts de tronçons en blanc, lignes par-dessus
        for formes, couleur, demi in ((shapely.boundary(terres), VUE[0], 0.4), ([emprise.boundary], blanc, 0.6),
                                      (shapely.boundary(digues), VUE[3], 0.9), (cotes, VUE[1], 0.9),
                                      (quais, VUE[2], 0.9), (bouts, blanc, 1.8)):
            masque = rasterio.features.rasterize([f.buffer(demi * pas) for f in formes if not f.is_empty],
                                                 image.shape[1:], transform=transformation).astype(bool)
            image[:, masque] = np.array(couleur, "uint8")[:, None]
        with rasterio.open(dossier / f"{nom}.jpg", "w", driver="JPEG", count=3, dtype="uint8", QUALITY=90,
                           height=image.shape[1], width=image.shape[2], crs=gabarit.scr(),
                           transform=transformation) as fichier:
            fichier.write(image)
    with gabarit.date_fixe():
        pyogrio.raw.write(dossier / "emprise.gpkg", shapely.to_wkb(np.array([emprise], dtype=object)),
                          [np.array([fiche["zone"]["nom"]], dtype=object)], ["nom"], layer="emprise", driver="GPKG",
                          geometry_type="Polygon", crs=gabarit.scr())
    print(f"  aperçus : {dossier}")


def main() -> None:
    analyse = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    analyse.add_argument("zone", help="nom de la fiche config/zones/<zone>.toml et du dossier maitres/<zone>")
    analyse.add_argument("--ecraser", action="store_true",
                         help="refait le maître depuis les sources : les corrections faites à la main sont perdues")
    arguments = analyse.parse_args()
    fiche = tomllib.loads((CONFIG / "zones" / f"{arguments.zone}.toml").read_text(encoding="utf-8"))
    emprise, chemin = shapely.Polygon(fiche["emprise"]["contour"]), MAITRES / arguments.zone / "maitre.gpkg"
    if chemin.exists() and not arguments.ecraser:
        print(f"Maître gardé tel quel : {chemin} (--ecraser pour le refaire depuis les sources)")
    else:
        chemin.parent.mkdir(parents=True, exist_ok=True)
        gabarit.creer(chemin, dessiner(fiche, emprise))
        print(f"Squelette écrit : {chemin}")
    ajouter(chemin, fiche)
    apercus(BUILD / "apercus" / arguments.zone, fiche, emprise, chemin)   # avant les contrôles : on voit ce qui cloche
    controler(chemin, fiche, emprise)


if __name__ == "__main__":
    main()

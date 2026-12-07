# ETDEL © 2026 — relevé de la carte marine du SHOM recalée : tranches de profondeur, isobathes, étendues draguées et sondes au maître
"""Relevé de la carte marine recalée d'une zone, qui prime sous l'eau et sur l'estran (docs/30_monde.md, § 7.4.2), pour
toute l'eau du patch, d'après la fiche config/zones/<zone>.toml ([fonds.carte]) :

    python -m outils.monde_s57.releve_carte le_havre             # relevé : tables carte_* du maître, contrôles
    python -m outils.monde_s57.releve_carte le_havre --cellule   # cellule exportée posée sur la carte : écarts, aperçus

Entrée : sources/<[fonds.carte].source>/carte.tif (outils/monde_s57/carte_shom.py), image de capture au pas le plus
fin ; là où elle manque, celle de `secours`. Textes, sondes, symboles et tirets couvrent les teintes. Sortie : quatre
tables du maître, hors des classes S-57 (gabarit.RELEVE), profondeurs sous le zéro hydrographique de la carte, dans
l'eau du maître que la carte couvre, et sous les ouvrages portés au-dessus d'elle ([[squelette.ouvrages]] à `terre`).
Rien n'en sort du dépôt Monde.
- carte_chenaux : étendues draguées, à limites en longs tirets noirs, chacune avec sa mention. La fiche donne le
  contour lu à l'œil ; chaque côté est ramené à la droite ajustée sur les pixels noirs de ses tirets (à moins de
  COULOIR du côté lu, hors de ses bouts ; pixels à plus de 2 m de la droite écartés, puis droite refaite), chaque
  sommet au croisement des droites de ses côtés : deux étendues voisines, aux mêmes sommets lus, gardent des sommets
  communs. Un côté sans tirets (quai, limite du patch, côté court) reste tel que lu, un sommet posé sur un sommet des
  terres du maître ne bouge pas. L'étendue est la part en eau de ce contour ; là où elle touche une terre, elle ne
  la quitte qu'à un sommet du maître (ACCROCHE). Une étendue `tranche` n'a pas de tirets sur la carte : c'est, dans son contour, la tranche de sa
  profondeur, en retrait de son talus (PENTE), pour un plan d'eau sans lecture coté par estime.
- carte_tranches : estran, 0–2, 2–5, 5–10 et plus de 10 m. Chaque pixel prend la teinte de référence la plus proche, à
  TOLERANCE près, sinon reste inconnu (texte, symbole, trait), comme à moins de BORD d'une terre du maître (trait de
  quai) et dans les cercles de danger de la fiche (épave, obstruction : objets du maître, pas des tranches) ; une
  tache de teinte de moins de SYMBOLE pixels est un symbole (boucle d'enrochement, œil d'un chiffre), inconnue aussi.
  Un pixel inconnu prend la teinte médiane des pixels connus de sa fenêtre, de proche en proche. L'isobathe 2 m, sans
  teinte propre, est un trait bleu : il coupe les fonds de 0 à 5 m en morceaux (traits élargis de JOINT, de quoi
  fermer l'interruption d'un trait noir qui le croise, lui-même compté sur 2 pixels ; cotes écrites dans le
  trait élargies de COTE). Un morceau
  est du côté que disent ses sondes (une sonde de 2,0 m ne dit rien) ; un morceau qu'un trait seul sépare d'un
  morceau dit est de l'autre côté ; sinon, celui qui borde l'estran est de 0 à 2 m, celui qui borde les fonds de plus de
  5 m de 2 à 5 m ; les autres suivent leurs voisins. Le trait s'arrête au symbole d'enrochement d'une digue : à moins
  d'ENROCHE d'elle, l'encre noire (les boucles du symbole) borne les morceaux. Là où un texte ou un symbole cache le trait, une retouche de la fiche
  ([[fonds.carte.retouches]] : contour tracé sur la carte et une profondeur de la tranche qu'elle y montre) sépare
  les morceaux et l'emporte. Une surface de la fiche ([[fonds.carte.surfaces]] : contour et une profondeur de sa
  tranche), hors des étendues draguées, est posée telle quelle sur les tranches lissées : là où la carte ne peut pas
  dire la tranche (symbole d'enrochement d'une digue, sur ordre), sans rien changer ailleurs. Une étendue draguée est
  dans la tranche de sa mention. Contours lissés (ouverture puis fermeture de rayon LISSAGE, simplification à FINESSE),
  taches et lacunes de moins de MIETTE écartées.
- carte_isobathes : limites entre tranches (0, 2, 5 et 10 m), hors des limites des étendues draguées.
- carte_sondes : sondes lues à l'œil, recopiées de la fiche.
Relevé donné par la fiche (carte trop grossière pour ses teintes) : `bornes` (défaut BORNES) ; `isobathes` (valeur et
ligne, sur l'axe du trait) et `etiquettes` (x, y, profondeur) : les tranches sont les faces de l'eau entre ces lignes et
le bord, chacune de la tranche de ses étiquettes et sondes, sans lecture des teintes (tranches_donnees, contrôles
bloquants) ; `teintes` (r, v, b, de, à) : teinte de la carte face aux tranches, listée ; `sorind` : source écrite ;
`cadre` : image portée à ce cadre, pour un contour qui sort de celle de `source` et que `secours` couvre.

--cellule, après l'export : distance des isobathes de la cellule à celles du relevé, dans les deux sens, à plus
d'ECART_BORD des terres et des bords ; estran du plan (teinte verte), du relevé et de la cellule par secteur
([fonds.carte.secteurs]) ; aperçus de [fonds.carte.vues] : build/apercus/<zone>/plan_shom_cellule_<vue>.png (isobathes
et fonds dragués de la cellule sur la carte) et cellule_plan_<vue>.png (cellule seule).
"""

import argparse
import sqlite3
import tomllib

import matplotlib
import numpy as np
import pyogrio.raw
import rasterio
import rasterio.features
import rasterio.plot
import rasterio.transform
import rasterio.warp
import rasterio.windows
import shapely
import shapely.geometry

from outils.chemins import BUILD, CONFIG, MAITRES, SOURCES
from outils.monde_s57 import apercu, gabarit, squelette
from outils.monde_s57.exporteur import BANDE, PRODUCTEUR
from outils.monde_s57.fonds import Grille, Milieux, ajouter, lire, meme_trace
from outils.monde_s57.maitre_essai import ok

matplotlib.use("Agg")   # aucune fenêtre
import matplotlib.pyplot as plt   # noqa: E402

# Teintes de la carte, mesurées sur l'image (aplats sans bruit) : estran, 0 à 5 m, 5 à 10 m, plus de 10 m.
TEINTES = ((198, 221, 192), (199, 221, 242), (241, 245, 254), (255, 255, 255))
BORNES = (0.0, 2.0, 5.0, 10.0)   # m sous le ZH de la carte : isobathes relevées, bornes des tranches
TOLERANCE = 6      # écart admis par canal : moins de la moitié de celui du blanc à la teinte de 5 à 10 m (14)
SOMBRE = 110       # canal le plus clair d'un pixel noir (tirets, textes), mesuré : moins de 100 au cœur d'un trait
FENETRE = 2        # pixels : demi-côté de la fenêtre de la médiane ; ESTIME, plus large qu'un trait d'isobathe (3 pixels)
JOINT = 4          # pixels : ESTIME, demi-largeur d'un trait noir et de son halo, qui interrompt un trait d'isobathe
TRAIT = 400        # pixels : ESTIME, plus que les deux chiffres d'une cote d'isobathe (150 pixels chacun au plus)
BRUIT = 12         # pixels : ESTIME, moins que le plus petit chiffre d'une cote d'isobathe (30 pixels)
COTE = 10          # pixels : ESTIME, vide laissé de part et d'autre de la cote écrite dans un trait d'isobathe (8 mesurés)
SYMBOLE = 150      # pixels : ESTIME, plus que l'intérieur d'une boucle du symbole d'enrochement (80 pixels mesurés)
LISSAGE = 2.0      # m : ESTIME, deux pixels de la carte ; efface les marches du pixel
FINESSE = 0.5      # m : ESTIME, un demi-pixel
MIETTE = 250.0     # m² : ESTIME, carré de 16 m ; tache ou morceau plus petit : bruit, reste d'un symbole
VU = 40.0          # m : ESTIME ; un trait sans effet à moins de cela d'un point de [fonds.carte].traits_vus est admis
MUET = 60.0        # m² : ESTIME, vingt mètres d'un trait de trois pixels
SANS_SONDE = 8000.0   # m² : ESTIME ; un morceau de fond de 0 à 5 m plus grand ne suit pas ses voisins sans être dit
ENROCHE = 35.0     # m : ESTIME ; à moins de cela d'une digue du maître, l'encre noire est le symbole d'enrochement
#                    (boucles jusqu'à 17 m du trait de la digue, lui-même jusqu'à 8 m de celui du maître : mesuré au
#                    musoir Sud du Havre)
BORD = 3.0         # m : ESTIME, trait de quai de la carte (trois pixels) et écart de recalage
CONTACT = 30.0     # m² : ESTIME ; recouvrement d'un morceau élargi et d'une teinte voisine qui vaut contact
ACCROCHE = 5.0     # m : ESTIME, écart admis entre le bout d'une limite sur une terre et le sommet du maître où il est ramené
COULOIR = 6.0      # m : ESTIME, écart admis entre un côté lu à l'œil et ses tirets
BOUT = 8.0         # m : ESTIME, bout d'un côté laissé hors de l'ajustement (tirets du côté voisin)
PLEIN = 0.5        # pixels noirs par mètre de côté, au moins, pour ajuster (tirets de 3 pixels sur 60 % : 1,8)
REGUL = 0.01       # poids du sommet lu dans le croisement des droites : deux côtés presque alignés ne l'emportent pas
PENTE = 1 / 3      # ESTIME : talus au bord d'un plan d'eau coté sans tirets, entre le 3/2 d'un enrochement et le 1/5
#                    des vases ; sa limite est d'autant en retrait de l'isobathe qui le borde
ECART_BORD = 20.0  # m : ESTIME, quatre mailles du MNT
PAS_MESURE = 5.0   # m : un point de mesure par maille le long d'une isobathe
PEND = 2.0         # m : ESTIME ; bout d'une isobathe de la fiche ramené sur le bord ou une autre ligne, au-delà elle pend
CONTREDIT = 0.05   # ESTIME : part des pixels d'une face dont la teinte contredit sa tranche, au-delà listée


def lire_carte(carte: dict) -> tuple[np.ndarray, object]:
    """Image de la carte (trois canaux et validité) : celle de `source`, à son pas, et celle de `secours` (un dossier,
    ou une liste, prise dans l'ordre) là où la première manque ; avec `cadre` (x_min, y_min, x_max, y_max, sur la grille de la source), l'image est portée à ce
    cadre, la source recopiée pixel pour pixel, et le secours y couvre ce que la source n'a pas."""
    with rasterio.open(SOURCES / carte["source"] / "carte.tif") as f:
        image, transformation, scr = f.read(), f.transform, f.crs
    if "cadre" in carte:
        x0, y0, x1, y1 = carte["cadre"]
        cible = rasterio.transform.from_origin(x0, y1, transformation.a, -transformation.e)
        col, lig = (round(v) for v in ~cible * (transformation.c, transformation.f))
        assert cible * (col, lig) == (transformation.c, transformation.f), "cadre hors de la grille de la source"
        grande = np.zeros((image.shape[0], round((y1 - y0) / -transformation.e), round((x1 - x0) / transformation.a)),
                          image.dtype)
        grande[:, lig:lig + image.shape[1], col:col + image.shape[2]] = image
        image, transformation = grande, cible
    for dossier in [carte["secours"]] if isinstance(carte["secours"], str) else carte["secours"]:   # dans l'ordre
        with rasterio.open(SOURCES / dossier / "carte.tif") as f:
            secours = np.zeros_like(image)
            rasterio.warp.reproject(f.read(), secours, src_transform=f.transform, src_crs=f.crs,
                                    dst_transform=transformation, dst_crs=scr, resampling=rasterio.warp.Resampling.nearest)
        image = np.where(image[3] == 255, image, secours)
    return image.astype(np.int16), transformation


def compter(masque: np.ndarray, n: int) -> np.ndarray:
    """Nombre de pixels vrais dans la fenêtre de demi-côté n autour de chaque pixel."""
    s = np.pad(masque.astype(np.int32), ((n + 1, n), (n + 1, n))).cumsum(0).cumsum(1)
    k = 2 * n + 1
    return s[k:, k:] - s[:-k, k:] - s[k:, :-k] + s[:-k, :-k]


def mediane(classes: np.ndarray, nombre: int) -> np.ndarray:
    """Classe médiane des pixels connus (moins de 255) de la fenêtre de chaque pixel ; 255 : aucun connu."""
    cumul = np.stack([compter(classes == k, FENETRE) for k in range(nombre)]).cumsum(0)
    return np.where(cumul[-1] > 0, (cumul * 2 < cumul[-1]).sum(0), 255).astype(np.uint8)


def boucher(classes: np.ndarray, utile: np.ndarray, nombre: int) -> np.ndarray:
    """Pixels inconnus de `utile` remplis de proche en proche par la médiane de leurs voisins connus ; hors de `utile`
    rien n'est rempli : une teinte ne traverse ni une digue ni une autre tranche."""
    while (classes[utile] == 255).any():
        gagne = utile & (classes == 255) & ((voisins := mediane(classes, nombre)) != 255)
        if not gagne.any():
            break
        classes = np.where(gagne, voisins, classes)
    return classes


def surface(masque: np.ndarray, transformation):
    """Surface des pixels vrais, au bord des pixels."""
    return shapely.union_all([shapely.geometry.shape(g) for g, _ in rasterio.features.shapes(
        masque.astype("uint8"), mask=masque, transform=transformation)])


def lisser(forme):
    """Contour sans les marches du pixel, sans tache ni trou de moins de MIETTE."""
    forme = forme.buffer(-LISSAGE).buffer(2 * LISSAGE).buffer(-LISSAGE).simplify(FINESSE)
    return shapely.union_all([shapely.Polygon(g.exterior, [t for t in g.interiors if shapely.Polygon(t).area >= MIETTE])
                              for g in squelette.morceaux(forme, 2) if g.area >= MIETTE])


def ajuster(noir: np.ndarray, transformation, a, b):
    """Droite des tirets du côté a-b (un point, sa direction unitaire, écart type en m), ou None sans tirets."""
    a, b = np.array(a, float), np.array(b, float)
    longueur = float(np.hypot(*(b - a)))
    if longueur < 2 * BOUT + 20.0:   # ESTIME : moins de 20 m utiles ne portent pas une direction
        return None
    lignes, colonnes = (slice(max(int(v) - 8, 0), int(w) + 8) for v, w in (
        sorted((transformation.f - a[1], transformation.f - b[1])), sorted((a[0] - transformation.c, b[0] - transformation.c))))
    i, j = np.nonzero(noir[lignes, colonnes])
    p = np.stack([transformation.c + colonnes.start + j + 0.5, transformation.f - lignes.start - i - 0.5], axis=1)
    u = (b - a) / longueur
    le_long, travers = (p - a) @ u, (p - a) @ np.array([-u[1], u[0]])
    p = p[(le_long > BOUT) & (le_long < longueur - BOUT) & (np.abs(travers) <= COULOIR)]
    for ecart in (3.0, 2.0, np.inf):   # m : pixels d'un texte ou d'un autre trait écartés, droite refaite
        if len(p) < PLEIN * longueur:
            return None
        centre = p.mean(0)
        u = np.linalg.svd(p - centre, full_matrices=False)[2][0]
        travers = (p - centre) @ np.array([-u[1], u[0]])
        p = p[np.abs(travers) <= ecart]
    return centre, u, float(travers.std())


def draguees(chenaux: list[dict], noir: np.ndarray, transformation, fixes: set) -> None:
    """Contour de chaque étendue ramené à ses tirets (voir l'en-tête) : `geometry`, hors de toute découpe. Un sommet
    de `fixes` (sommets des terres du maître) ne bouge pas."""
    cotes = {}   # côté (ses deux sommets lus, triés) : droite ajustée ou None
    for c in chenaux:
        s = [tuple(p) for p in c["contour"]]
        for a, b in zip(s, s[1:] + s[:1]):
            a, b = sorted((a, b))
            if (a, b) not in cotes:
                cotes[a, b] = ajuster(noir, transformation, a, b)
    sommets = {}
    for s in {p for cote in cotes for p in cote}:
        m, v = (1.0 if s in fixes else REGUL) * np.eye(2), (1.0 if s in fixes else REGUL) * np.array(s)
        for (a, b), droite in cotes.items():
            if s in (a, b) and s not in fixes:   # droite du côté : celle de ses tirets, sinon celle du côté lu
                point, u = droite[:2] if droite else (np.array(a), (np.array(b) - a) / np.hypot(*np.subtract(b, a)))
                n = np.outer(*[np.array([-u[1], u[0]])] * 2)
                m, v = m + n, v + n @ point
        sommets[s] = np.linalg.solve(m, v)
    for c in chenaux:
        s = [tuple(p) for p in c["contour"]]
        c["geometry"] = shapely.Polygon([sommets[p] for p in s])
        droites = [cotes[tuple(sorted((a, b)))] for a, b in zip(s, s[1:] + s[:1])]
        print(f"  « {c['nom']} » : {sum(d is not None for d in droites)} côtés sur {len(s)} ajustés sur leurs tirets "
              f"(écart type {max((d[2] for d in droites if d), default=0.0):.1f} m au plus), sommets déplacés de "
              f"{max(np.hypot(*(sommets[p] - p)) for p in s):.1f} m au plus")


def accrocher(forme, terre, neufs: list):
    """Une limite ne quitte une terre qu'à un sommet du maître (§ 7.6.3) : un sommet né sur le bord des terres, au
    milieu d'un côté, est ramené au sommet du maître le plus proche, à ACCROCHE au plus. Plus loin (limite de souille
    qui tombe au milieu d'un long quai droit), il reste où il est et s'ajoute à `neufs` : sommet aligné à poser sur
    le quai du maître (poser_sommets)."""
    du_maitre = shapely.get_coordinates(terre)
    bord = terre.boundary

    def anneau(ligne) -> np.ndarray:
        c = shapely.get_coordinates(ligne)
        for k in np.flatnonzero(shapely.distance(shapely.points(c), bord) < 2 * squelette.PRECISION):
            d = np.hypot(*(du_maitre - c[k]).T)
            if d.min() > ACCROCHE:
                neufs.append(tuple(c[k]))
                continue
            c[k] = du_maitre[d.argmin()]
        return c[np.append(True, (np.diff(c, axis=0) != 0.0).any(axis=1))]   # sans les doublons qui se suivent

    return shapely.Polygon(anneau(forme.exterior), [anneau(i) for i in forme.interiors])


def poser_sommets(chemin, points: list) -> None:
    """Sommets alignés ajoutés aux limites des terres et des ouvrages du maître, là où aboutit une limite d'étendue
    draguée loin de tout sommet (§ 7.6.3) : tracé inchangé à la précision du maître, ce que le contrôle des gels
    admet (fonds.meme_trace). `squelette --ecraser` les perd : le relevé se rejoue après lui."""
    cible = shapely.MultiPoint(points)
    for table in ("LNDARE_A", "SLCONS_A", "SLCONS_L", "COALNE_L"):
        objets = lire(chemin, table)
        formes = [shapely.snap(o["geometry"], cible, 2 * squelette.PRECISION) for o in objets]
        changes = [o["id_monde"] for o, g in zip(objets, formes) if not g.equals_exact(o["geometry"], 0.0)]
        ok(all(g.is_valid and meme_trace(g.wkb, o["geometry"].wkb) for o, g in zip(objets, formes)),
           f"{table} : {len(changes)} objets à sommets alignés ajoutés, tracé inchangé : {', '.join(changes)}")
        if changes:
            with sqlite3.connect(chemin) as base:
                base.execute(f"DELETE FROM {table}")
            base.close()
            ajouter(chemin, table, [o | {"geometry": g} for o, g in zip(objets, formes)])
    from outils.monde_s57.navigation import refaire_a_neuf   # import tardif : navigation importe fonds
    refaire_a_neuf(chemin)   # tout est écrit : octets indépendants du fichier de départ


def ecrire(chemin, table: str, objets: list[dict], source: dict) -> None:
    """Remplace une table du relevé au maître, sans toucher aux autres ; None : champ nul."""
    geometrie, champs = gabarit.RELEVE[table]
    valeurs = {c: [(o | source).get(c) for o in objets] for c in champs}
    with gabarit.date_fixe():
        pyogrio.raw.write(
            chemin, shapely.to_wkb(np.array([o["geometry"] for o in objets], dtype=object)),
            [np.array([np.zeros(1, t)[0] if v is None else v for v in valeurs[c]], dtype=t) for c, t in champs.items()],
            list(champs), field_mask=[np.array([v is None for v in valeurs[c]], dtype=bool) for c in champs],
            layer=table, driver="GPKG", geometry_type=geometrie, crs=gabarit.scr())


def parts(forme, aire: float = 0.0) -> list:
    """Polygones d'une surface ramenée à la précision du maître, de plus d'`aire`."""
    return [g for g in squelette.morceaux(shapely.set_precision(forme, squelette.PRECISION), 2) if g.area >= aire]


def tranches_donnees(carte: dict, bornes: tuple, domaine, sondes: list, image, transformation) -> tuple[list, list]:
    """Relevé donné par la fiche : faces de l'eau du relevé entre les `isobathes` et le bord (contour, trait de côte,
    ouvrages), et rang de la tranche de chacune (0 estran, k entre les bornes k − 1 et k), d'après ses `etiquettes`
    et ses sondes. Contrôles bloquants ; puis, avec `teintes`, la teinte de la carte face aux tranches, listée."""
    lignes, valeurs = [shapely.LineString(i["ligne"]) for i in carte["isobathes"]], [i["valeur"] for i in carte["isobathes"]]
    ok(set(valeurs) <= set(bornes), f"{len(lignes)} isobathes de la fiche, chacune à une borne {bornes}")
    for k, ligne in enumerate(lignes):   # bout à moins de PEND du bord ou d'une autre ligne : posé dessus
        cible, c = shapely.union_all([domaine.boundary, *lignes[:k], *lignes[k + 1:]]), shapely.get_coordinates(ligne)
        for b in (0, -1):
            p = shapely.Point(c[b])
            if not ligne.is_closed and domaine.contains(p) and cible.distance(p) <= PEND:
                c[b] = shapely.get_coordinates(shapely.shortest_line(p, cible))[-1]
        lignes[k] = shapely.LineString(c)
    faces, _, pendants, _ = shapely.polygonize_full(shapely.get_parts(shapely.union_all(
        [domaine.boundary, *lignes], grid_size=squelette.PRECISION)))
    pendants = [g for g in shapely.get_parts(pendants.intersection(domaine.buffer(-squelette.PRECISION))) if g.length > 0]
    ok(not pendants, f"aucune isobathe ne pend (bouts à moins de {PEND:g} m du bord ou d'une autre ligne)" if not pendants
       else "isobathes qui pendent vers " + ", ".join("({:.0f}, {:.0f})".format(*g.coords[-1]) for g in pendants))
    faces = [f for f in shapely.get_parts(faces) if domaine.contains(f.point_on_surface())]
    arbre, dits = shapely.STRtree(faces), [set() for _ in faces]
    for x, y, v in [*carte.get("etiquettes", []), *((s["geometry"].x, s["geometry"].y, s["sonde"]) for s in sondes)]:
        if v not in bornes:   # une sonde égale à une borne est des deux côtés
            for i in arbre.query(shapely.Point(x, y), predicate="within"):
                dits[i].add(int(np.searchsorted(bornes, v, "right")))
    faux = [(f, d) for f, d in zip(faces, dits) if len(d) != 1]
    ok(not faux, f"{len(faces)} faces entre les isobathes, chacune dans une tranche et une seule" if not faux else
       "faces sans tranche ou à plusieurs (rangs) : " + ", ".join(
           "({:.0f}, {:.0f}) {}".format(*f.point_on_surface().coords[0], sorted(d)) for f, d in faux))
    rangs, contre = [d.pop() for d in dits], []
    for a, b in zip(*arbre.query(faces, predicate="touches")):
        commun = [g for g in shapely.get_parts(faces[a].boundary.intersection(faces[b].boundary)) if g.length > 0]
        if a < b and commun:
            milieu = commun[0].interpolate(0.5, normalized=True)
            j = bornes.index(valeurs[int(np.argmin(shapely.distance(np.array(lignes), milieu)))])
            if {rangs[a], rangs[b]} != {j, j + 1}:
                contre.append(f"({milieu.x:.0f}, {milieu.y:.0f}) isobathe {bornes[j]:g}, rangs {rangs[a]} et {rangs[b]}")
    ok(not contre, "deux faces voisines sont dans les deux tranches que sépare leur isobathe" if not contre else
       "faces voisines hors des tranches de leur isobathe : " + ", ".join(contre))
    if "teintes" in carte:   # [rouge, vert, bleu, de, à] : chaque teinte de la carte et les profondeurs qu'elle couvre
        t = np.array(carte["teintes"], float)
        ecart = np.stack([np.abs(image[:3] - c[:3, None, None]).max(0) for c in t])
        teinte = np.where(ecart.min(0) <= TOLERANCE, ecart.argmin(0), -1)
        numero = rasterio.features.rasterize([(f, n) for n, f in enumerate(faces)], teinte.shape, fill=-1,
                                             transform=transformation, dtype="int32")
        limites, listees = (-np.inf, *bornes, np.inf), 0
        for n, (f, r) in enumerate(zip(faces, rangs)):
            vus = teinte[(numero == n) & (teinte >= 0)]
            part = np.mean((t[vus, 3] >= limites[r + 1]) | (t[vus, 4] <= limites[r])) if len(vus) else 0.0
            if part > CONTREDIT:
                listees += 1
                print("  teinte contraire à la tranche {:g} à {:g} m sur {:.0%} de la face vers ({:.0f}, {:.0f}), {:.2f} ha".format(
                    limites[r], limites[r + 1], part, *f.point_on_surface().coords[0], f.area / 1e4))
        print(f"  teintes : {listees} faces sur {len(faces)} au-delà de {CONTREDIT:.0%} de pixels contraires (non bloquant)")
    return faces, rangs


def relever(zone: str, fiche: dict, chemin) -> None:
    carte = fiche["fonds"]["carte"]
    milieux = Milieux(fiche, Grille(fiche), chemin)
    image, transformation = lire_carte(carte)
    # Un ouvrage porté au-dessus de l'eau, que la fiche ajoute au squelette avec sa terre ([[squelette.ouvrages]]),
    # n'est pas une rive : la carte se relève sous lui. Sans cela, relevé rejoué le 13/11/2026, l'entrée des passerelles
    # du terminal de Grande-Bretagne faisait passer 3,8 ha du port de pêche de la tranche de 0 à 2 m à celle de 2 à 5 m.
    portes = {o.get("terre") for o in fiche.get("squelette", {}).get("ouvrages", [])}
    terre = shapely.union_all([shapely.union_all([o["geometry"] for o in milieux.terres if o["id_monde"] not in portes]),
                               *(o["geometry"] for o in milieux.cales)])
    domaine = milieux.emprise.difference(terre).intersection(surface(image[3] == 255, transformation))
    print(f"Relevé de la carte : {domaine.area / 1e4:.1f} ha, {100.0 * domaine.area / milieux.eau_maitre.area:.1f} % de "
          "l'eau du patch")

    def poser(formes: list[tuple], fond: int = 255) -> np.ndarray:
        """Valeur de chaque forme sur ses pixels, `fond` ailleurs ; la dernière posée l'emporte."""
        return rasterio.features.rasterize(formes, image.shape[1:], transform=transformation, fill=fond, dtype="uint8")

    utile, franc = (poser([(g, 1)], 0) == 1 for g in (domaine, domaine.buffer(-BORD)))
    sondes = [{"geometry": shapely.Point(x, y), "sonde": v} for x, y, v in carte["sondes"]]
    ok(all(domaine.contains(s["geometry"]) for s in sondes), f"{len(sondes)} sondes de la fiche dans le relevé")
    chenaux = [dict(c) for c in carte["chenaux"]]
    tirets = [c for c in chenaux if not c.get("tranche")]
    draguees(tirets, (image[:3].max(0) < SOMBRE) & franc, transformation, {tuple(s) for s in shapely.get_coordinates(terre)})
    neufs = []
    for c in tirets:
        (forme,) = parts(c["geometry"].intersection(domaine), MIETTE)   # d'un seul tenant, sinon contour à revoir
        c["geometry"] = accrocher(forme, terre, neufs)
        ok(neufs or c["geometry"].is_valid and c["geometry"].intersection(terre).area < 1e-6, f"étendue « {c['nom']} » : "
           "en eau, ses contacts avec les terres aux sommets du maître")
    if neufs:   # le relevé reprend sur le maître qui porte ces sommets : une passe et la suivante rendent le même
        neufs = sorted(set(neufs))
        print(f"  {len(neufs)} bouts de limite sur un quai sans sommet du maître à moins de {ACCROCHE:.0f} m : "
              + ", ".join(f"({x:.2f}, {y:.2f})" for x, y in neufs))
        poser_sommets(chemin, neufs)
        return relever(zone, fiche, chemin)

    bornes = tuple(carte.get("bornes", BORNES))
    if "isobathes" in carte:   # relevé donné par la fiche : ni teintes ni traits lus
        faces, rangs = tranches_donnees(carte, bornes, domaine, sondes, image, transformation)
        au_moins = lambda k: shapely.union_all([f for f, r in zip(faces, rangs) if r >= k])   # noqa: E731
    else:
        # Teintes : estran 0, de 0 à 5 m 1, de 5 à 10 m 2, plus de 10 m 3 ; 255 : inconnu.
        ecart = np.stack([np.abs(image[:3] - np.array(t, np.int16)[:, None, None]).max(0) for t in TEINTES])
        classes = np.where((ecart.min(0) <= TOLERANCE) & franc, ecart.argmin(0), 255).astype(np.uint8)
        classes[poser([(shapely.Point(x, y).buffer(r), 1) for x, y, r in carte["cercles"]], 0) == 1] = 255
        classes = rasterio.features.sieve(classes, SYMBOLE)
        # Retouches de la fiche : contour et rang de sa tranche (0 estran … 4 plus de 10 m).
        retouches = [(shapely.Polygon(r["contour"]), int(np.searchsorted(BORNES, r["profondeur"], "right")))
                     for r in carte.get("retouches", [])]
        forcees = poser([(g, (0, 1, 1, 2, 3)[k]) for g, k in retouches]) if retouches else np.full_like(classes, 255)
        classes = np.where(forcees != 255, forcees, classes)
        classes = mediane(boucher(classes, utile, 4), 4)

        # Isobathe 2 m : morceaux des fonds de 0 à 5 m entre les traits bleus (voir l'en-tête) ; cote 1 de 0 à 2 m, 2 de
        # 2 à 5 m.
        rouge, vert, bleu = image[:3]
        trait = (rouge < 180) & (bleu - rouge >= 38) & (vert - rouge >= 15)   # mesuré : trait (114 à 144, 147 à 171, 174 à 198)
        # traits ; le reste : leurs cotes, sauf les taches de moins de BRUIT pixels (bord d'un chiffre noir)
        longs, sans_bruit = (rasterio.features.sieve(trait.astype("uint8"), n, connectivity=8) == 1 for n in (TRAIT, BRUIT))
        noir = image[:3].max(0) < SOMBRE
        # chiffre ou trait noir posé sur le trait bleu ; de même, là où la fiche le demande ([fonds.carte].traits_colores),
        # un trait magenta (142, 46, 146 au cœur) ou vert (110, 170, 128 : limite « MR », feu vert) qui le croise et
        # l'interrompt, mesurés à Port 2000 le 14/11/2026 ; sans la clé, le relevé du pilote reste celui de ses gels
        rouge_, vert_, bleu_ = (c.astype(np.int32) for c in image[:3])
        croise = noir | carte.get("traits_colores", False) & (
            ((rouge_ - vert_ > 50) & (bleu_ - vert_ > 50)) | ((vert_ - rouge_ > 40) & (vert_ - bleu_ > 30)))
        encre = croise & (compter(longs, 2) > 0)
        coupe = (classes == 1) & ((compter(longs | encre, JOINT) > 0) | (compter(sans_bruit & ~longs, COTE) > 0))
        # Hors des morceaux : les retouches, et les boucles du symbole d'enrochement au pied des digues du maître, où le
        # trait s'arrête.
        coupe |= (forcees != 255) | ((poser([(milieux.enroches.buffer(ENROCHE), 1)], 0) == 1) & (compter(noir, 1) > 0))
        morceaux = np.array(parts(surface((classes == 1) & ~coupe & utile, transformation), MIETTE))
        arbre, portees = shapely.STRtree(morceaux), {}
        for s in sondes:
            i = arbre.nearest(s["geometry"])
            if 0.0 <= s["sonde"] < 5.0 and s["sonde"] != 2.0 and morceaux[i].distance(s["geometry"]) < JOINT + 1:
                portees.setdefault(int(i), []).append(s)
        for i, liste in portees.items():
            if len({s["sonde"] > 2.0 for s in liste}) > 1:
                raise AssertionError("un morceau porte des sondes des deux côtés de l'isobathe 2 m (trait interrompu : "
                                     "retouche à ajouter) : " + ", ".join(
                                         f"{s['sonde']:g} ({s['geometry'].x:.0f}, {s['geometry'].y:.0f})" for s in liste))
        cote = {i: 1 + (liste[0]["sonde"] > 2.0) for i, liste in portees.items()}
        dites = len(cote)

        def en_face() -> None:
            """Dans la teinte de 0 à 5 m, tout trait est l'isobathe 2 m : un morceau que seul un trait sépare de morceaux
            dits, tous du même côté, est de l'autre."""
            while True:
                neufs = {}
                for i, g in enumerate(morceaux):
                    large = g.buffer(2 * JOINT + 8)   # un trait de quatre pixels élargi de JOINT de chaque côté, et quatre de plus
                    faces = {3 - cote[int(j)] for j in arbre.query(large) if i not in cote and int(j) in cote
                             and morceaux[int(j)].intersection(large).area >= CONTACT}
                    if len(faces) == 1:
                        neufs[i] = faces.pop()
                if not neufs:
                    return
                cote.update(neufs)

        en_face()
        voisines = [shapely.STRtree(parts(surface(m & utile, transformation))) for m in (classes == 0, (classes >= 2) & (classes != 255))]
        for i, g in enumerate(morceaux):
            if i not in cote:
                large = g.buffer(JOINT + 3)
                borde = [sum(a.geometries[int(j)].intersection(large).area for j in a.query(large)) >= CONTACT for a in voisines]
                if borde[0] != borde[1]:
                    cote[i] = 1 if borde[0] else 2
        en_face()
        sans =[g.representative_point() for i, g in enumerate(morceaux) if i not in cote and g.area >= SANS_SONDE]
        ok(not sans, f"fonds de 0 à 5 m : {len(morceaux)} morceaux entre les traits d'isobathe, {dites} dits par leurs sondes, "
           f"{len(cote) - dites} par le trait qui les sépare d'un morceau dit ou la teinte qu'ils bordent ({sum(v == 1 for v in cote.values())} de 0 à 2 m, "
           f"{sum(v == 2 for v in cote.values())} de 2 à 5 m), {len(morceaux) - len(cote)} petits qui suivent leurs voisins ; "
           f"{len(retouches)} retouches" if not sans else
           "fonds de 0 à 5 m sans sonde ni voisin vers " + ", ".join(f"({p.x:.0f}, {p.y:.0f})" for p in sans))
        cotes = poser([(g, cote[i]) for i, g in enumerate(morceaux) if i in cote] + [(g, k) for g, k in retouches if k in (1, 2)])
        cotes = boucher(np.where(classes == 1, cotes, 255).astype(np.uint8), utile & (classes == 1), 3)
        classes = np.where(classes == 1, cotes, classes + (classes >= 2)).astype(np.uint8)   # 255 : hors du relevé
        # Un trait dont les deux bords sont dans la même tranche de 0 à 5 m ne sépare rien : ses morceaux se rejoignent
        # par une interruption (texte, symbole), à refermer par une retouche, sauf là où la fiche dit l'avoir vu
        # (traits_vus : deux isobathes trop serrées pour un morceau, trait hors de sa teinte).
        autour = [compter(classes == k, JOINT + 2) > 0 for k in range(5)]
        muets = [g for g in parts(surface(longs & utile & (autour[1] != autour[2]) & ~(autour[0] | autour[3] | autour[4]),
                                          transformation), MUET)
                 if all(g.distance(shapely.Point(p)) > VU for p in carte.get("traits_vus", []))]
        ok(not muets, "chaque trait d'isobathe des fonds de 0 à 5 m sépare les deux tranches" if not muets else
           "traits d'isobathe 2 m sans effet (morceaux qui se rejoignent : retouche à ajouter) vers " + ", ".join(
               "({:.0f}, {:.0f})".format(*g.representative_point().coords[0]) for g in muets))
        au_moins = lambda k: lisser(surface((classes >= k) & (classes != 255), transformation))   # noqa: E731

    # Étendues au moins aussi profondes que chaque isobathe, emboîtées de la plus profonde à la moins profonde (une
    # étendue draguée y est selon sa mention), puis débarrassées, de la moins profonde à la plus profonde, des éclats
    # nés de la découpe (parts et lacunes de moins de MIETTE).
    profond, etendues = shapely.Polygon(), {}
    for k, borne in reversed(list(enumerate(bornes, 1))):
        forme = au_moins(k)
        forme = forme.union(shapely.union_all([c["geometry"] for c in tirets if c["profondeur"] >= borne]))
        profond = etendues[borne] = profond.union(forme.difference(shapely.union_all(
            [c["geometry"] for c in tirets if c["profondeur"] < borne])))
    # Surfaces de la fiche : posées à leur contour après le lissage, qui porte sur tout le contour d'une étendue (une
    # retouche à la digue Olsen déplaçait des isobathes de 0,5 m au plus dans toute la zone, et le fond jusqu'à 2 km de
    # là) : le relevé ne change que sous elles.
    for s in carte.get("surfaces", []):
        for borne in bornes:
            etendues[borne] = (etendues[borne].union if borne <= s["profondeur"] else etendues[borne].difference)(
                shapely.Polygon(s["contour"]))
    dans = domaine
    for borne in bornes:
        forme = shapely.union_all(parts(etendues[borne].intersection(dans), MIETTE))
        # Lacune : éclat qui touche l'étendue ; un éclat isolé (poche d'eau entre des terres) reste moins profond, sinon
        # il descendait de borne en borne jusqu'à « plus de 10 m » (33 poches à l'estuaire de la Seine, 19/11/2026).
        dans = etendues[borne] = shapely.union_all([forme, *(g for g in parts(dans.difference(forme))
                                                             if g.area < MIETTE and g.intersects(forme))]
                                                    ) or shapely.MultiPolygon()   # vide : un bord vide, et non None
    for c in (c for c in chenaux if c.get("tranche")):   # plan d'eau sans tirets : sa tranche, en retrait de son talus
        haut = bornes[int(np.searchsorted(bornes, c["profondeur"]))]
        tranche = etendues[bornes[bornes.index(haut) - 1]].difference(etendues[haut])
        c["geometry"] = max(parts(shapely.Polygon(c["contour"]).intersection(tranche).buffer(-c["profondeur"] / PENTE)
                                  .simplify(FINESSE)), key=shapely.area)
    for c in chenaux:
        print(f"  étendue « {c['nom']} » : {c['profondeur']:g} m, {c['geometry'].area / 1e4:.2f} ha, "
              f"{len(c['geometry'].exterior.coords) - 1} sommets" + (" (tranche de la carte, sans tirets)" * bool(c.get("tranche"))))
    emboitees = [domaine, *(etendues[b] for b in bornes), shapely.Polygon()]
    tranches = [{"geometry": g, "DRVAL1": bas, "DRVAL2": haut}
                for dessus, dessous, bas, haut in zip(emboitees, emboitees[1:], (None, *bornes), (*bornes, None))
                for g in parts(dessus.difference(dessous))]
    limites = shapely.union_all([c["geometry"].boundary for c in tirets]).buffer(squelette.PRECISION)   # pas des isobathes
    isobathes = [{"geometry": g, "VALDCO": borne} for borne in bornes for g in squelette.morceaux(
        shapely.line_merge(etendues[borne].boundary.intersection(domaine.buffer(-1.0)).difference(limites)), 1)
        if g.length >= 1.0]

    source = {"SORIND": carte.get("sorind", "SHOM, carte marine, service RasterMarine d'Esri France, vues du "
                        f"{carte['date'][6:]}/{carte['date'][4:6]}/{carte['date'][:4]}") + " ; outils/monde_s57/releve_carte.py",
              "SORDAT": carte["date"]}
    tables = {"carte_tranches": tranches, "carte_isobathes": isobathes, "carte_chenaux": chenaux, "carte_sondes": sondes}
    for table, objets in tables.items():
        ecrire(chemin, table, objets, source)
    print(f"Relevé écrit : {chemin} (" + ", ".join(f"{t} {len(o)}" for t, o in tables.items()) + ")")
    for bas, haut in zip((None, *bornes), (*bornes, None)):
        aire = sum(o["geometry"].area for o in tranches if (o["DRVAL1"], o["DRVAL2"]) == (bas, haut))
        print(f"  tranche {'estran' if bas is None else f'{bas:g} m'} à {'plus' if haut is None else f'{haut:g} m'} : "
              f"{aire / 1e4:.1f} ha" + ("" if haut is None else
              f" ; isobathe {haut:g} m : {sum(o['geometry'].length for o in isobathes if o['VALDCO'] == haut) / 1e3:.2f} km"))

    # Contrôles, sur les tables relues.
    tranches = lire(chemin, "carte_tranches")
    aire = sum(o["geometry"].area for o in tranches)
    ok(abs(aire - domaine.area) < 1e-6 * aire, f"{len(tranches)} surfaces de tranche couvrent le relevé sans trou ni "
       f"chevauchement ({aire / 1e4:.1f} ha)")
    etendue = shapely.union_all([c["geometry"] for c in chenaux])
    ok(abs(etendue.area - sum(c["geometry"].area for c in chenaux)) < 1.0, f"{len(chenaux)} étendues draguées sans "
       f"chevauchement ({etendue.area / 1e4:.1f} ha)")
    faux = []
    for s in lire(chemin, "carte_sondes"):   # borne nulle (nan) : sans limite ; une sonde égale à une borne est des deux côtés
        bas, haut = next((o["DRVAL1"], o["DRVAL2"]) for o in tranches if o["geometry"].distance(s["geometry"]) < 1e-6)
        if s["sonde"] < bas or s["sonde"] > haut:
            faux.append(f"{s['sonde']:g} en ({s['geometry'].x:.0f}, {s['geometry'].y:.0f}) : tranche {bas:g} à {haut:g}")
    for ligne in faux:
        print("  sonde hors de sa tranche :", ligne)
    ok(not faux, f"{len(sondes)} sondes de la carte, chacune dans la tranche de sa valeur" if not faux else
       f"{len(faux)} sondes hors de leur tranche, listées ci-dessus")


def poser(zone: str, fiche: dict, chemin) -> None:
    """Cellule exportée posée sur la carte : écarts des isobathes, estran par secteur, aperçus."""
    carte = fiche["fonds"]["carte"]
    bornes = tuple(carte.get("bornes", BORNES))
    couches = apercu.relire(BUILD / "enc" / "ENC_ROOT" / f"{PRODUCTEUR}{BANDE}{fiche['s57']['cellule']}.000")
    lignes, valeurs = shapely.force_2d(couches["DEPCNT"][0]), couches["DEPCNT"][1]["VALDCO"]
    releve, tranches = lire(chemin, "carte_isobathes"), lire(chemin, "carte_tranches")
    domaine = shapely.union_all([o["geometry"] for o in tranches])
    champ = domaine.buffer(-ECART_BORD)

    def distances(depuis, vers, dans=champ) -> np.ndarray:
        """Distance à `vers` des points pris tous les PAS_MESURE le long de `depuis`, dans le champ de la mesure."""
        morceaux = squelette.morceaux(shapely.intersection(depuis, dans), 1)
        points = np.concatenate([shapely.line_interpolate_point(g, np.arange(0.0, g.length, PAS_MESURE)) for g in morceaux]
                                + [np.array([], dtype=object)])
        return shapely.distance(points, vers)

    print(f"Isobathes de la cellule et du relevé de la carte, à plus de {ECART_BORD:g} m des terres et des bords :")
    for borne in bornes:
        cellule = shapely.union_all(lignes[valeurs == borne])
        papier = shapely.union_all([o["geometry"] for o in releve if o["VALDCO"] == borne])
        aller, retour = distances(cellule, papier), distances(papier, cellule)
        if not len(aller) and not len(retour):   # isobathe ni dans la cellule ni sur la carte (10 m à la Seine)
            print(f"  {borne:g} m : ni dans la cellule ni sur la carte")
            continue
        print(f"  {borne:g} m : cellule → carte, {len(aller) * PAS_MESURE / 1e3:.2f} km, écart médian "
              f"{np.median(aller):.1f} m, 95 % sous {np.quantile(aller, 0.95):.1f} m, maximal {aller.max():.1f} m ; "
              f"carte → cellule, {len(retour) * PAS_MESURE / 1e3:.2f} km, médian {np.median(retour):.1f} m, 95 % sous "
              f"{np.quantile(retour, 0.95):.1f} m, maximal {retour.max():.1f} m")

    # Estran : teinte verte du plan (taches de plus de 200 pixels), tranche du relevé, zones de la cellule sous le zéro.
    image, transformation = lire_carte(carte)
    rouge, vert, bleu = image[:3]
    plan = rasterio.features.sieve(((vert > rouge + 8) & (vert > bleu + 10) & (vert > 170) & (image[3] == 255)
                                    ).astype("uint8"), 200).astype(bool)
    plan &= rasterio.features.rasterize([domaine], plan.shape, transform=transformation).astype(bool)
    estran = shapely.union_all([o["geometry"] for o in tranches if o["DRVAL1"] != o["DRVAL1"]])
    sec = shapely.union_all(shapely.force_2d(couches["DEPARE"][0][couches["DEPARE"][1]["DRVAL1"] < 0.0]))
    zero, zero_carte = (shapely.union_all(g) for g in (lignes[valeurs == 0.0], [o["geometry"] for o in releve if o["VALDCO"] == 0.0]))
    secteurs = {nom: shapely.Polygon(c) for nom, c in carte["secteurs"].items()}
    secteurs["reste"] = domaine.difference(shapely.union_all(list(secteurs.values())))
    print("Estran par secteur : teinte verte du plan dans l'eau du maître, relevé, cellule ; isobathe 0 de la cellule à "
          "celle du relevé")
    for nom, forme in secteurs.items():
        teinte = (plan & rasterio.features.rasterize([forme], plan.shape, transform=transformation).astype(bool)).sum()
        d, aire = distances(zero, zero_carte, forme), sec.intersection(forme).area
        print(f"  {nom} : plan {teinte / 1e4:.2f} ha, relevé {estran.intersection(forme).area / 1e4:.2f} ha, cellule "
              f"{aire / 1e4:.2f} ha ({100.0 * (aire / max(teinte, 1.0) - 1.0):+.0f} % du plan)"
              + (f" ; isobathe 0 : écart médian {np.median(d):.1f} m sur {len(d) * PAS_MESURE:.0f} m" if len(d) else ""))

    dossier = BUILD / "apercus" / zone
    for vue, (x0, y0, x1, y1) in carte["vues"].items():
        figure, axe = plt.subplots(figsize=(15, 15 * (y1 - y0) / (x1 - x0) + 0.6))
        fenetre = rasterio.windows.from_bounds(x0, y0, x1, y1, transformation).round_offsets().round_lengths()
        axe.imshow(np.moveaxis(image[:3, fenetre.row_off:fenetre.row_off + fenetre.height,
                                     fenetre.col_off:fenetre.col_off + fenetre.width], 0, -1).astype("uint8"),
                   extent=(x0, x1, y0, y1), interpolation="bilinear")
        for borne, couleur in zip(bornes, ("#e00000", "#d02090", "#e06000", "#008000", "#0060c0", "#606060")):
            for g in shapely.get_parts(lignes[valeurs == borne]):
                axe.plot(*shapely.get_coordinates(g).T, color=couleur, lw=1.2)
            axe.plot([], [], color=couleur, lw=1.2, label=f"cellule : isobathe {borne:g} m")
        for g in couches.get("DRGARE", ([],))[0]:   # cellule sans fond dragué (Seine, estuaire) : aucune couche
            axe.plot(*shapely.get_coordinates(g.exterior).T, color="#6000c0", lw=1.3, ls="--")
        axe.plot([], [], color="#6000c0", lw=1.3, ls="--", label="cellule : fond dragué")
        axe.set(xlim=(x0, x1), ylim=(y0, y1), aspect="equal", xlabel="x Lambert Manche (m)", ylabel="y Lambert Manche (m)",
                title="Plan du SHOM recalé (1 m par pixel) et cellule — jamais diffusé — Ne pas utiliser pour la navigation")
        axe.legend(loc="lower left", fontsize=8)
        figure.tight_layout()
        figure.savefig(dossier / f"plan_shom_cellule_{vue}.png", dpi=80)
        plt.close(figure)
        apercu.dessiner(couches, (x0, y0, x1, y1), dossier / f"cellule_plan_{vue}.png",
                        "Cellule relue par GDAL — Ne pas utiliser pour la navigation")
    print(f"Aperçus écrits : {dossier}\\plan_shom_cellule_*.png, cellule_plan_*.png ({len(carte['vues'])} cadres)")
    # Estran de la cellule que le plan ne porte pas (voisinage d'une maille hors du patch, par exemple : remarque d'ETDEL
    # du 15/11/2026 aux portes des formes de l'Eure). ESTIME : morceaux de plus de 20 m² à plus de 10 m de l'estran relevé.
    # Après les aperçus, qui servent à le voir.
    # Une cale découvre : ce n'est pas un estran de la carte (à une maille près, 5 m) quand la fiche le dit
    # ([fonds.carte].cales_hors_estran ; cale du port de service d'Antifer) ; sans la clé, le contrôle du pilote ne change pas.
    cales = shapely.union_all([o["geometry"] for o in lire(chemin, "SLCONS_A")
                               if carte.get("cales_hors_estran") and o["CATSLC"] in squelette.PENTES])
    faux = [g.representative_point() for g in shapely.get_parts(sec.difference(estran.buffer(10.0)).difference(
        cales.buffer(5.0))) if g.area > 20.0]
    ok(not faux, "aucun estran de la cellule hors de l'estran du plan" + "".join(f" ; ({p.x:.0f}, {p.y:.0f})" for p in faux))


if __name__ == "__main__":
    arguments = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    arguments.add_argument("zone", help="nom de la fiche config/zones/<zone>.toml et du dossier maitres/<zone>")
    arguments.add_argument("--cellule", action="store_true", help="pose la cellule exportée sur la carte, sans relever")
    arguments = arguments.parse_args()
    fiche = tomllib.loads((CONFIG / "zones" / f"{arguments.zone}.toml").read_text(encoding="utf-8"))
    (poser if arguments.cellule else relever)(arguments.zone, fiche, MAITRES / arguments.zone / "maitre.gpkg")

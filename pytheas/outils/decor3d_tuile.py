# ETDEL © 2026 — décor 3D (J11c) : construction d'une tuile (niveaux 0 et 1), des ponts à pylônes et du lointain
"""Assemblage d'une tuile du décor 3D (terrain, murs du bord de l'eau, bâtiments, ponts, amers) et écriture des .glb
par `pytheas.outils.modele3d_gltf.ecrire_glb` ; ponts à pylônes (BD TOPO : « Pylône de pont ») préparés pour toute
la zone ; lointain (toute l'emprise, couleurs par sommet). Voir `pytheas.outils.decor3d_zone` pour le cadre."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np

from pytheas.outils import amers_3d as A
from pytheas.outils.amers_3d import Assemblage
from pytheas.outils.decor3d_batiments import (COULEURS_MURS, Batiment, Compteur, Tablier, batiments_bdtopo,
                                             batiments_osm, extruder, mailler_tabliers, tabliers_bdtopo)
from pytheas.outils.decor3d_raster import (GrilleGeo, aire_signee, lire_bil, lire_jpeg, lire_tiff_flottant, remplir,
                                           simplifier_anneau)
from pytheas.outils.decor3d_terrain import Maillage, construire_sol, mailler, mailler_lointain, uv_image
from pytheas.outils.modele3d_gltf import Lot, NoeudEcrit, ecrire_glb
from pytheas.outils.modele3d_scene import Image3D, Materiau

NIVEAUX = (0, 1)
JUPE = {0: 3.0, 1: 8.0}                        # m : jupes sous les bords des tuiles (ESTIME)
SIMPLIFICATION = {0: 0.3, 1: 2.0}              # m : Douglas-Peucker des emprises des bâtiments
PAS_BATI_MNS = {0: 4.0, 1: 8.0}                # m : maillage des bâtiments tirés du DSM (repli anglais)
HAUTEUR_AMER_LOINTAIN = 40.0                   # m : amers repris dans le lointain
NATURES_EGLISE = ("Eglise", "Chapelle")
HAUTEUR_NEF = 15.0                             # m : nef d'une église dont le clocher est construit à part (ESTIME)


def _vers_tuile(ctx, n_c: float, e_c: float):
    def f(lat, lon):
        n, e = ctx.plan.vers_plan(np.asarray(lat, dtype=float), np.asarray(lon, dtype=float))
        return np.asarray(e) - e_c, -(np.asarray(n) - n_c)
    return f


def _dans_masques(ctx, x: float, z: float, n_c: float, e_c: float) -> bool:
    if not ctx.masques:
        return False
    n, e = n_c - z, e_c + x
    for m in ctx.masques:
        if len(m) >= 3 and m[:, 0].min() <= n <= m[:, 0].max() and m[:, 1].min() <= e <= m[:, 1].max():
            from pytheas.outils.osm_extrait import dans_anneau
            if dans_anneau(e, n, np.column_stack([m[:, 1], m[:, 0]])):
                return True
    return False


def _dans_tuile(x: float, z: float, demi: float) -> bool:
    return -demi <= x < demi and -demi <= z < demi


def _json_source(source, nom: str) -> list[dict]:
    import json
    if not source.a(nom):
        return []
    return json.loads(source.lire(nom).decode("utf-8")).get("features", [])


# --- Ponts à pylônes (toute la zone) -----------------------------------------------------------------------------
def preparer_ponts(ctx, tuiles: list[dict]) -> None:
    """Ponts à haubans et suspendus : pylônes de pont de la BD TOPO (construction_ponctuelle, nature détaillée
    « Pylône de pont ») de toutes les tuiles, regroupés en tours (montants à moins de 60 m), tours appariées le long
    du tablier hors sol le plus proche ; tour à deux montants : pont suspendu ; à un seul : pont à haubans à pylône en
    Y renversé. L'assemblage (repère de la zone, X = e, Z = −n) va dans la tuile choisie la plus proche du milieu du
    pont. Les tabliers hors sol de toutes les tuiles (dédoublonnés) vont de même dans la tuile choisie la plus proche
    de leur milieu (un tablier au-dessus de l'eau n'est perdu avec aucune tuile)."""
    ctx.ponts = {}
    ctx.tabliers = {}
    ctx.tuiles_choisies = [(int(t["i"]), int(t["j"])) for t in tuiles]
    pylones, tabliers = [], []
    for t in tuiles:
        nom = f"{t['i']}_{t['j']}"
        for o in _json_source(ctx.ign, f"bdtopo/construction_ponctuelle/{nom}.json"):
            pr = o.get("properties") or {}
            if pr.get("nature_detaillee") == "Pylône de pont" and pr.get("hauteur"):
                lon, lat = o["geometry"]["coordinates"][:2]
                n, e = ctx.plan.vers_plan(lat, lon)
                pylones.append((float(n), float(e), float(pr["hauteur"]), str(o.get("id"))))
        for couche, fer in (("troncon_de_route", False), ("troncon_de_voie_ferree", True)):
            for tb in tabliers_bdtopo(_json_source(ctx.ign, f"bdtopo/{couche}/{nom}.json"),
                                      lambda la, lo: _vers_tuile(ctx, 0.0, 0.0)(la, lo), ctx.p, fer):
                tabliers.append(tb)      # X = e, Z = −n
    tabliers = list({tb.ident: tb for tb in tabliers}.values())
    for tb in tabliers:
        c = tb.points[len(tb.points) // 2]
        ctx.tabliers.setdefault(_tuile_proche(ctx, -c[2], c[0]), []).append(tb)
    pylones = list({p[3]: p for p in pylones}.values())
    if not pylones:
        return
    # Tours : pylônes à moins de 60 m les uns des autres.
    tours: list[list[tuple]] = []
    for p in pylones:
        for tour in tours:
            if math.hypot(tour[0][0] - p[0], tour[0][1] - p[1]) < 60.0:
                tour.append(p)
                break
        else:
            tours.append([p])
    utilisees = set()
    for a in range(len(tours)):
        if a in utilisees:
            continue
        ca = np.mean([[q[0], q[1]] for q in tours[a]], axis=0)
        meilleure, distance = None, 2500.0
        for b in range(len(tours)):
            if b == a or b in utilisees:
                continue
            cb = np.mean([[q[0], q[1]] for q in tours[b]], axis=0)
            d = float(np.hypot(*(cb - ca)))
            if 150.0 < d < distance:
                meilleure, distance = b, d
        if meilleure is None:
            continue
        utilisees |= {a, meilleure}
        _construire_pont(ctx, tours[a], tours[meilleure], tabliers)


def _construire_pont(ctx, tour_a, tour_b, tabliers) -> None:
    ca = np.mean([[q[0], q[1]] for q in tour_a], axis=0)        # (n, e)
    cb = np.mean([[q[0], q[1]] for q in tour_b], axis=0)
    milieu = 0.5 * (ca + cb)
    axe_ne = (cb - ca) / np.linalg.norm(cb - ca)
    axe = np.array([axe_ne[1], -axe_ne[0]])                     # (X, Z) = (e, −n)
    # Tablier : points hors sol à moins de 80 m de l'axe entre les tours (et au-delà, pour les ancrages).
    points = []
    largeurs = []
    for tb in tabliers:
        for x, y, z in tb.points:
            n, e = -z, x
            rel = np.array([n, e]) - ca
            le_long = float(rel @ axe_ne)
            travers = abs(float(rel[0] * axe_ne[1] - rel[1] * axe_ne[0]))
            if travers < 80.0 and -800.0 < le_long < np.linalg.norm(cb - ca) + 800.0:
                points.append((le_long, y))
                largeurs.append(tb.largeur)
    if not points:
        ctx.journal(f"Décor 3D : pylônes de pont près de ({milieu[0]:.0f}, {milieu[1]:.0f}) sans tablier hors sol, "
                    f"non construits")
        return
    pts = np.array(points)
    portee = float(np.linalg.norm(cb - ca))
    pres_a = pts[np.argmin(np.abs(pts[:, 0]))]
    tablier_y = float(np.max(pts[np.abs(pts[:, 0] - 0.5 * portee) < 0.6 * portee, 1])) if len(pts) else float(pres_a[1])
    largeur = float(np.median(largeurs))
    asm = Assemblage()

    def xz(q):
        return np.array([q[1], -q[0]])

    def sol_de(q):
        h = ctx.grossier.hauteur(*ctx.plan.vers_wgs84(np.array([q[0]]), np.array([q[1]])), ctx.p)[0][0]
        return float(h) if np.isfinite(h) and h > 0.0 else 0.0

    if len(tour_a) >= 2 and len(tour_b) >= 2:
        tours = [(xz(tour_a[0]), xz(tour_a[1])), (xz(tour_b[0]), xz(tour_b[1]))]
        hauteurs = [max(q[2] for q in tour_a), max(q[2] for q in tour_b)]
        sols = [sol_de(tour_a[0]), sol_de(tour_b[0])]
        ancrages = (min(400.0, max(50.0, -float(pts[:, 0].min()))), min(400.0, max(50.0, float(pts[:, 0].max()) - portee)))
        A.pont_suspendu(asm, tours, hauteurs, sols, tablier_y, axe, ancrages)
        genre = "suspendu"
    else:
        pyl = [xz(tour_a[0]), xz(tour_b[0])]
        A.pont_haubane(asm, pyl, [tour_a[0][2], tour_b[0][2]], [sol_de(tour_a[0]), sol_de(tour_b[0])], tablier_y, axe,
                       largeur, portee)
        genre = "à haubans"
    cle = _tuile_proche(ctx, float(milieu[0]), float(milieu[1]))
    ctx.ponts[cle] = ctx.ponts.get(cle, []) + [asm]
    ctx.compter(f"ponts {genre} (pylônes de la BD TOPO)")
    ctx.journal(f"Décor 3D : pont {genre}, portée {portee:.0f} m entre pylônes, tablier à {tablier_y:.1f} m (ZH), "
                f"pylônes de {max(q[2] for q in tour_a + tour_b):.1f} m (BD TOPO)")


def _tuile_proche(ctx, n: float, e: float) -> tuple[int, int]:
    """Tuile choisie qui contient le point (n, e), sinon la tuile choisie dont le centre est le plus proche."""
    T = ctx.p["taille_tuile"]
    cle = (int(math.floor((n - ctx.emprise["n_min"]) / T)), int(math.floor((e - ctx.emprise["e_min"]) / T)))
    if cle in ctx.tuiles_choisies or not ctx.tuiles_choisies:
        return cle
    centres = np.array([ctx.centre_tuile(i, j) for i, j in ctx.tuiles_choisies])
    return ctx.tuiles_choisies[int(np.argmin(np.hypot(centres[:, 0] - n, centres[:, 1] - e)))]


# --- Amers ponctuels d'une tuile -----------------------------------------------------------------------------------
def _amers_tuile(ctx, nom: str, pays: str, n_c: float, e_c: float, sol, batiments_bruts: list[dict]) -> tuple[Assemblage, set]:
    """Amers de la tuile et identifiants des bâtiments qu'ils remplacent (fût d'un phare)."""
    asm = Assemblage()
    asm.clochers = []
    remplaces: set = set()
    demi = 0.5 * ctx.p["taille_tuile"]
    vers = _vers_tuile(ctx, n_c, e_c)

    def sol_en(x, z):
        h = sol.hauteur_en(np.array([x]), np.array([z]), brute=True)[0]
        return float(h) if np.isfinite(h) else 0.0

    def batiment_contenant(x, z):
        from pytheas.outils.osm_extrait import dans_anneau
        from pytheas.outils.decor3d_zone import anneaux_geojson
        for o in batiments_bruts:
            for poly in anneaux_geojson(o.get("geometry") or {}):
                a = np.column_stack(vers(poly[0][:, 1], poly[0][:, 0]))
                if a[:, 0].min() - 1 <= x <= a[:, 0].max() + 1 and a[:, 1].min() - 1 <= z <= a[:, 1].max() + 1 \
                        and dans_anneau(x, z, a):
                    return o, a
        return None, None

    if pays == "fr":
        for o in _json_source(ctx.ign, f"bdtopo/construction_ponctuelle/{nom}.json"):
            pr = o.get("properties") or {}
            lon, lat = o["geometry"]["coordinates"][:2]
            x, z = vers(np.array([lat]), np.array([lon]))
            x, z = float(x[0]), float(z[0])
            if not _dans_tuile(x, z, demi) or _dans_masques(ctx, x, z, n_c, e_c):
                continue
            nature = pr.get("nature") or ""
            detail = pr.get("nature_detaillee") or ""
            h = pr.get("hauteur")
            base = sol_en(x, z)
            if nature == "Phare":
                b, anneau = batiment_contenant(x, z)
                rayon = None
                if b is not None:
                    bp = b.get("properties") or {}
                    aire = abs(aire_signee(anneau))
                    if aire < 600.0:
                        remplaces.add(b.get("id"))
                        rayon = math.sqrt(aire / math.pi)
                        if not h and bp.get("hauteur"):
                            h = bp["hauteur"]
                decrit = A.description(pr.get("toponyme") or "")
                if not h and decrit is not None:
                    h = decrit["hauteur"]                  # hauteur publiée (AMERS_DECRITS, source citée)
                if not h:
                    ctx.compter("phares sans hauteur publiée (non construits)")
                    continue
                A.phare(asm, (x, z), base, float(h), pr.get("toponyme") or "", rayon)
                ctx.compter("phares (BD TOPO)")
            elif not h:
                continue
            elif nature == "Clocher":
                A.clocher(asm, (x, z), base, float(h))
                asm.clochers.append((x, z))
                ctx.compter("clochers (BD TOPO)")
            elif nature == "Cheminée":
                A.cheminee(asm, (x, z), base, float(h))
                ctx.compter("cheminées (BD TOPO)")
            elif nature == "Torchère":
                A.cheminee(asm, (x, z), base, float(h), torchere=True)
                ctx.compter("torchères (BD TOPO)")
            elif nature in ("Éolienne", "Eolienne"):
                A.eolienne(asm, (x, z), base, float(h), azimut=math.radians(225.0))
                ctx.compter("éoliennes (BD TOPO)")
            elif detail == "Pylône de pont":
                continue                                   # ponts : preparer_ponts
            elif nature == "Antenne" or (nature == "Autre construction élevée" and float(h) >= 25.0):
                A.mat(asm, (x, z), base, float(h))
                ctx.compter("antennes et constructions élevées (BD TOPO)")
            else:
                continue
            if float(h) >= HAUTEUR_AMER_LOINTAIN:
                asm.hauts.append((np.array([x, base, z]), float(h)))
        for o in _json_source(ctx.ign, f"bdtopo/pylone/{nom}.json"):
            pr = o.get("properties") or {}
            h = pr.get("hauteur")
            if not h or float(h) < 15.0:
                continue
            lon, lat = o["geometry"]["coordinates"][:2]
            x, z = vers(np.array([lat]), np.array([lon]))
            x, z = float(x[0]), float(z[0])
            if _dans_tuile(x, z, demi):
                A.pylone_electrique(asm, (x, z), sol_en(x, z), float(h))
                ctx.compter("pylônes électriques (BD TOPO)")
        for o in _json_source(ctx.ign, f"bdtopo/reservoir/{nom}.json"):
            pr = o.get("properties") or {}
            from pytheas.outils.decor3d_zone import anneaux_geojson
            for poly in anneaux_geojson(o.get("geometry") or {}):
                a = np.column_stack(vers(poly[0][:, 1], poly[0][:, 0]))
                c = a.mean(axis=0)
                if not _dans_tuile(c[0], c[1], demi) or _dans_masques(ctx, c[0], c[1], n_c, e_c):
                    continue
                aire = abs(aire_signee(a))
                perimetre = float(np.sum(np.hypot(*(np.roll(a, -1, axis=0) - a).T)))
                sol_r = pr.get("altitude_minimale_sol")
                base = float(sol_r) - ctx.p["zh_ign69"] if sol_r is not None and sol_r > -100 else sol_en(c[0], c[1])
                h = pr.get("hauteur")
                if not h:
                    h = 10.0
                    ctx.estimer("hauteur des réservoirs sans hauteur publiée (10 m)")
                circulaire = perimetre > 0 and 4.0 * math.pi * aire / perimetre ** 2 > 0.85
                if circulaire:
                    asm.cylindre(c, math.sqrt(aire / math.pi), math.sqrt(aire / math.pi), base - 1.0, base + float(h),
                                 "amer_reservoir", 24)
                else:
                    murs, toits = extruder([Batiment([a], base, base + float(h), "amer_reservoir")], 0.3, False)
                    for P, N, T in murs.values():
                        asm.ajouter("amer_reservoir", P, N, T)
                    if toits is not None:
                        asm.ajouter("amer_reservoir", *toits)
                ctx.compter("réservoirs (BD TOPO)")
    else:
        for lat, lon, tags in ctx.osm_points:
            x, z = vers(np.array([lat]), np.array([lon]))
            x, z = float(x[0]), float(z[0])
            if not _dans_tuile(x, z, demi) or _dans_masques(ctx, x, z, n_c, e_c):
                continue
            try:
                h = float(str(tags.get("height", "")).replace("m", "").strip())
            except ValueError:
                h = None
            genre = tags.get("man_made") or ("power_tower" if tags.get("power") == "tower" else "")
            base = sol_en(x, z)
            if genre == "lighthouse":
                if h is None:
                    ctx.estimer("hauteur des phares OSM sans hauteur (20 m)")
                    h = 20.0
                A.phare(asm, (x, z), base, h, tags.get("name", ""))
                ctx.compter("phares (OSM)")
            elif h is None:
                continue
            elif genre == "chimney":
                A.cheminee(asm, (x, z), base, h)
                ctx.compter("cheminées (OSM)")
            elif genre in ("tower", "mast") and h >= 15.0:
                A.mat(asm, (x, z), base, h)
                ctx.compter("tours et mâts (OSM)")
            elif genre == "power_tower" and h >= 15.0:
                A.pylone_electrique(asm, (x, z), base, h)
                ctx.compter("pylônes électriques (OSM)")
            else:
                continue
            if h >= HAUTEUR_AMER_LOINTAIN:
                asm.hauts.append((np.array([x, base, z]), h))
    return asm, remplaces


# --- Tuile ---------------------------------------------------------------------------------------------------------
def construire_tuile(ctx, i: int, j: int, pays: str, sortie: Path) -> dict | None:
    p = ctx.p
    T = float(p["taille_tuile"])
    demi = 0.5 * T
    n_c, e_c = ctx.centre_tuile(i, j)
    nom = f"{i}_{j}"
    mnt = dtm = None
    image = boite_image = None
    hauteur_mns = None
    if pays == "fr":
        if not ctx.ign.a(f"mnt/{nom}.bil"):
            return None
        m = ctx.ign.meta(f"mnt/{nom}.bil")
        lat0, lon0, lat1, lon1 = m["boite"]
        mnt = GrilleGeo.depuis_boite(lire_bil(ctx.ign.lire(f"mnt/{nom}.bil"), m["largeur"], m["hauteur"]),
                                     lon0, lat0, lon1, lat1)
        if ctx.ign.a(f"ortho/{nom}.jpg"):
            image = lire_jpeg(ctx.ign.lire(f"ortho/{nom}.jpg"))
            boite_image = tuple(ctx.ign.meta(f"ortho/{nom}.jpg")["boite"])
    else:
        if not ctx.ea.a(f"dtm/{nom}.tif"):
            return None
        e0, n0, e1, n1 = ctx.ea.meta(f"dtm/{nom}.tif")["osgb"]
        dtm = GrilleGeo.depuis_boite(lire_tiff_flottant(ctx.ea.lire(f"dtm/{nom}.tif")), e0, n0, e1, n1)
        dsm = None
        if ctx.ea.a(f"dsm/{nom}.tif"):
            dsm = GrilleGeo.depuis_boite(lire_tiff_flottant(ctx.ea.lire(f"dsm/{nom}.tif")), e0, n0, e1, n1)

            def hauteur_mns(anneau_xz, dsm=dsm, dtm=dtm):
                from pytheas.outils.decor3d_zone import osgb_depuis_wgs84
                c = anneau_xz.mean(axis=0)
                pts = np.vstack([c, 0.5 * (anneau_xz + c)])
                lat, lon = ctx.plan.vers_wgs84(n_c - pts[:, 1], e_c + pts[:, 0])
                est, nord = osgb_depuis_wgs84(lat, lon)
                d = dsm.echantillonner(est, nord) - dtm.echantillonner(est, nord)
                d = d[np.isfinite(d)]
                return float(np.median(d)) if len(d) else float("nan")
        if ctx.eox.a(f"{nom}.jpg"):
            image = lire_jpeg(ctx.eox.lire(f"{nom}.jpg"))
            boite_image = tuple(ctx.eox.meta(f"{nom}.jpg")["boite"])
    sol = construire_sol(ctx.plan, n_c, e_c, T, p["pas_mnt"], p, mnt_ign=mnt, dtm_ea=dtm, eaux=ctx.eaux,
                         terres_zone=ctx.terres_zone, jetees=ctx.jetees)
    emprises = getattr(ctx, "emprises_msfs", [])
    if (ctx.couverture_msfs is not None and len(ctx.couverture_msfs)) or len(emprises):
        # 0.25.0 : pas de terrain généré sous une scène importée : il la recouvrirait.
        from pytheas.outils.decor_msfs import dans_polygones, sous_la_scene
        r, c = np.indices(sol.terre.shape)
        pts_n, pts_e = sol.n1 - r * sol.pas, sol.e0 + c * sol.pas
        cache = sous_la_scene(pts_n, pts_e, ctx.couverture_msfs) if ctx.couverture_msfs is not None \
            else np.zeros(pts_n.shape, dtype=bool)
        if len(emprises):
            # Scène assemblée : emprise exacte de son sol, réduite d'une maille : le terrain gardé touche la scène, sans trou.
            reduites = [m - np.sign(m - m.mean(axis=0)) * sol.pas for m in emprises]
            cache |= dans_polygones(pts_n, pts_e, reduites)
        sol.terre = sol.terre & ~cache
        sol.hauteur = np.where(cache, np.nan, sol.hauteur)
    if not sol.terre.any():
        return None
    vers = _vers_tuile(ctx, n_c, e_c)
    compteur = Compteur()

    def sol_de(x, z):
        return sol.hauteur_en(x, z, brute=True)

    # Bâtiments.
    batiments_bruts = []
    batiments: list[Batiment] = []
    bati_mns = None
    if pays == "fr":
        batiments_bruts = _json_source(ctx.ign, f"bdtopo/batiment/{nom}.json")
    amers, remplaces = _amers_tuile(ctx, nom, pays, n_c, e_c, sol, batiments_bruts)
    if pays == "fr":
        gardes = [o for o in batiments_bruts if o.get("id") not in remplaces]
        batiments = batiments_bdtopo(gardes, vers, p, sol_de, compteur)
        # Églises : nef ramenée à HAUTEUR_NEF quand un clocher est construit dans leur emprise.
        from pytheas.outils.osm_extrait import dans_anneau
        for b in batiments:
            if b.nature in NATURES_EGLISE and any(dans_anneau(cx, cz, b.anneaux[0]) for cx, cz in amers.clochers):
                b.toit = min(b.toit, b.sol + HAUTEUR_NEF)
    else:
        lat_t, lon_t = ctx.plan.vers_wgs84(np.array([n_c - demi - 50, n_c + demi + 50]),
                                           np.array([e_c - demi - 50, e_c + demi + 50]))
        choisis = [(ll, tags) for ll, tags in ctx.osm_batiments
                   if lat_t.min() <= ll[0, 0] <= lat_t.max() and lon_t.min() <= ll[0, 1] <= lon_t.max()]
        batiments = batiments_osm(choisis, vers, p, sol_de, hauteur_mns or (lambda a: float("nan")), compteur)
        if not ctx.osm_batiments and dsm is not None:
            # Repli sans emprises OSM : bâtiments tirés du DSM de l'EA (toits lisses au-dessus du DTM).
            from pytheas.outils.decor3d_terrain import sol_batiments_mns
            surface = construire_sol(ctx.plan, n_c, e_c, T, p["pas_mnt"], p, dtm_ea=dsm)
            bati_mns = sol_batiments_mns(sol, surface, sol_min=p["phma"])   # au-dessus des plus hautes mers
            if bati_mns is not None:
                ctx.compter("tuiles à bâtiments tirés du DSM de l'EA (sans emprises OSM)")
    batiments = [b for b in batiments
                 if _dans_tuile(*b.anneaux[0].mean(axis=0), demi)
                 and not _dans_masques(ctx, *b.anneaux[0].mean(axis=0), n_c, e_c)]
    ctx.compter("bâtiments", len(batiments))
    ctx.estimer("hauteur des bâtiments sans hauteur publiée", sum(1 for b in batiments if b.estime))
    # Ponts : tabliers des tronçons hors sol de la tuile, pylônes et câbles des ponts dont le milieu est ici.
    ponts = Assemblage()
    tabliers = [Tablier(tb.points - np.array([e_c, 0.0, -n_c]), tb.largeur, tb.nom, tb.ident)
                for tb in getattr(ctx, "tabliers", {}).get((i, j), [])]
    if tabliers:
        ponts = mailler_tabliers(tabliers)
        ctx.compter("tronçons de pont (BD TOPO)", len(tabliers))
    for asm in getattr(ctx, "ponts", {}).get((i, j), []):
        ponts.etendre(asm, (-e_c, 0.0, n_c))
    amers.etendre(ponts)
    # Lointain : grands bâtiments et grands amers (repère de la zone).
    for b in batiments:
        if b.toit - b.sol >= p["batiment_lointain_hauteur_m"]:
            ctx.lointain_batiments.append(Batiment([a + np.array([e_c, -n_c]) for a in b.anneaux[:1]], b.sol, b.toit,
                                                   b.sorte))
    if ctx.lointain_amers is None:
        ctx.lointain_amers = Assemblage()
    for pos, h in amers.hauts:
        sous = Assemblage()
        sous.cylindre((pos[0] + e_c, pos[2] - n_c), max(2.0, h / 20.0), 1.0, pos[1] - 2.0, pos[1] + h, "lointain", 6)
        ctx.lointain_amers.etendre(sous)
    for asm in getattr(ctx, "ponts", {}).get((i, j), []):
        ctx.lointain_amers.etendre(asm)
    # Niveaux.
    niveaux = []
    distances = {0: float(p["distance_niveau0"]), 1: float(p["distance_niveau1"])}
    for niveau in NIVEAUX:
        pas = float(p[f"pas_niveau{niveau}"])
        dessus, murs = mailler(sol, pas, float(p["fond"]), JUPE[niveau])
        if dessus is None:
            return None
        if niveau == 0:
            choisis = batiments
        else:
            choisis = [b for b in batiments if b.aire >= p["batiment_niveau1_aire_m2"]
                       or b.toit - b.sol >= p["batiment_niveau1_hauteur_m"]]
        murs_b, toits = extruder(choisis, SIMPLIFICATION[niveau], niveau == 0)
        if bati_mns is not None:
            fond_bati = float(np.nanmin(sol.hauteur)) - 3.0 if np.isfinite(sol.hauteur).any() else 0.0
            toits_mns, murs_mns = mailler(bati_mns, PAS_BATI_MNS[niveau], fond_bati, 0.0)
            if toits_mns is not None:
                murs_b = dict(murs_b)
                murs_b["toits"] = (toits_mns.positions, toits_mns.normales, toits_mns.indices)
                if murs_mns is not None:
                    murs_b["murs_mns"] = (murs_mns.positions, murs_mns.normales, murs_mns.indices)
        texture = None
        if image is not None:
            texture = _jpeg_niveau(image, int(p[f"texture_niveau{niveau}"]), int(p[f"qualite_jpeg{niveau}"]))
        chemin = sortie / "t" / f"{nom}_{niveau}.glb"
        taille = _ecrire_tuile(ctx, chemin, f"tuile_{nom}_{niveau}", n_c, e_c, dessus, murs, murs_b, toits,
                               amers if niveau == 0 else _sans_cables(amers), texture, boite_image)
        from pytheas.outils.decor3d_zone import _sha256
        niveaux.append({"chemin": f"decor3d/t/{nom}_{niveau}.glb", "taille": taille, "sha256": _sha256(chemin),
                        "distance_max": distances[niveau]})
    ctx.compter("tuiles " + ("France (IGN)" if pays == "fr" else "Angleterre (EA)"))
    return {"i": i, "j": j, "n_c": n_c, "e_c": e_c, "source": "ouvert", "niveaux": niveaux}


def _sans_cables(asm: Assemblage) -> Assemblage:
    r = Assemblage(morceaux={k: v for k, v in asm.morceaux.items() if k != "amer_cable"}, feux=list(asm.feux))
    return r


def _jpeg_niveau(image: np.ndarray, taille: int, qualite: int) -> bytes:
    from pytheas.outils.decor3d_zone import _jpeg
    return _jpeg(image, taille, qualite)


def _materiaux() -> tuple[list[Materiau], dict[str, int]]:
    mats = [Materiau("sol", (1.0, 1.0, 1.0, 1.0), texture=0, rugosite=0.95),
            Materiau("rivage", (1.0, 1.0, 1.0, 1.0), texture=0, rugosite=0.9)]
    for nom, c in COULEURS_MURS.items():
        mats.append(Materiau(nom, (*c, 1.0), rugosite=0.9))
    mats.append(Materiau("toits", (0.30, 0.27, 0.25, 1.0), rugosite=0.8))   # toits tirés du DSM : choix de rendu
    for nom, c in A.COULEURS_AMERS.items():
        mats.append(Materiau(nom, (*c, 1.0), rugosite=0.6 if nom in ("amer_acier", "amer_cable") else 0.85))
    return mats, {m.nom: k for k, m in enumerate(mats)}


def _lot(P, N, T, mat: int, uv=None) -> Lot:
    return Lot(np.asarray(P, dtype=np.float32), np.asarray(N, dtype=np.float32),
               None if uv is None else np.asarray(uv, dtype=np.float32), None,
               np.asarray(T, dtype=np.uint32), mat)


def _ecrire_tuile(ctx, chemin: Path, nom: str, n_c: float, e_c: float, dessus: Maillage, murs: Maillage | None,
                  murs_b: dict, toits, amers: Assemblage, texture: bytes | None, boite_image) -> int:
    mats, indice = _materiaux()
    lots = []
    uv_ok = texture is not None and boite_image is not None
    if not uv_ok:
        mats[0] = Materiau("sol", (0.32, 0.36, 0.24, 1.0), rugosite=0.95)
        mats[1] = Materiau("rivage", (0.50, 0.48, 0.44, 1.0), rugosite=0.9)
    lots.append(_lot(dessus.positions, dessus.normales, dessus.indices, 0,
                     uv_image(dessus.latlon, boite_image) if uv_ok else None))
    if murs is not None:
        lots.append(_lot(murs.positions, murs.normales, murs.indices, indice["rivage"],
                         uv_image(murs.latlon, boite_image) if uv_ok else None))
    if toits is not None:
        P, N, T = toits
        uv = None
        if uv_ok:
            lat, lon = ctx.plan.vers_wgs84(n_c - P[:, 2], e_c + P[:, 0])
            uv = uv_image(np.column_stack([lat, lon]), boite_image)
        lots.append(_lot(P, N, T, 0, uv))
    for sorte, geo in murs_b.items():
        if geo is not None:
            lots.append(_lot(*geo, indice["murs_defaut" if sorte == "murs_mns" else sorte]))
    for mat, (P, N, T) in amers.fusion().items():
        lots.append(_lot(P, N, T, indice.get(mat, indice["amer_beton"])))
    feux = [NoeudEcrit(nom=f"{n}_{k}", translation=tuple(float(v) for v in pos)) for k, (n, pos) in
            enumerate(amers.feux)]
    images = [Image3D("orthophoto", texture, "image/jpeg")] if uv_ok else []
    racine = NoeudEcrit(nom=nom, lots=lots, enfants=feux)
    return ecrire_glb(chemin, racine, mats, images, generateur="Pytheas, atelier de zones (decor 3D)")


# --- Lointain --------------------------------------------------------------------------------------------------------
def construire_lointain(ctx, sortie: Path) -> dict | None:
    """Silhouette de toute l'emprise (repère de la zone : X = e, Z = −n, Y au ZH) : terrain au pas `pas_lointain`
    coloré par sommet (Sentinel-2 cloudless, craie sur les falaises), bâtiments de plus de batiment_lointain_hauteur_m,
    amers et ponts ; un seul matériau « lointain » à couleurs par sommet, sans texture."""
    from pytheas.outils.decor3d_terrain import couleur_falaise_pente
    from pytheas.outils.decor3d_zone import _sha256, _srgb_vers_lineaire
    p = ctx.p
    m = mailler_lointain(ctx.plan, ctx.brut, p, lambda la, lo: ctx.grossier.hauteur(la, lo, p)[0],
                         ctx.grossier.couleurs)
    if m is None:
        return None
    if ctx.grossier.couleurs is not None:
        rgb = np.stack([_canal(ctx.grossier.couleurs, m.latlon, k) for k in range(3)], axis=1)
        rgb = _srgb_vers_lineaire(np.nan_to_num(rgb, nan=90.0))
    else:
        rgb = np.tile([0.1, 0.13, 0.06], (len(m.positions), 1))
    f = couleur_falaise_pente(m.normales)[:, None]
    murs = np.arange(len(m.positions)) >= (m.sommets_dessus if m.sommets_dessus >= 0 else len(m.positions))
    f[murs] = 0.0                                       # murs du bord de l'eau : couleur du haut, assombrie
    rgb = rgb * (1 - f) + np.asarray(p["couleur_falaise"]) * f
    rgb[murs] *= 0.6
    lots_p, lots_n, lots_c, lots_t = [m.positions], [m.normales], [rgb], [m.indices]
    base = len(m.positions)
    murs_b, toits = extruder(ctx.lointain_batiments, 5.0, False)
    morceaux = [g for g in murs_b.values() if g is not None] + ([toits] if toits is not None else [])
    gris = np.array([0.35, 0.34, 0.32])
    if ctx.lointain_amers is not None:
        morceaux += list(ctx.lointain_amers.fusion().values())
    for P, N, T in morceaux:
        lots_p.append(P)
        lots_n.append(N)
        lots_c.append(np.tile(gris, (len(P), 1)))
        lots_t.append(T + base)
        base += len(P)
    P = np.concatenate(lots_p)
    couleurs = np.column_stack([np.concatenate(lots_c), np.ones(len(P))])
    lot = Lot(P.astype(np.float32), np.concatenate(lots_n).astype(np.float32), None, couleurs.astype(np.float32),
              np.concatenate(lots_t).astype(np.uint32), 0)
    chemin = sortie / "lointain.glb"
    taille = ecrire_glb(chemin, NoeudEcrit(nom="lointain", lots=[lot]), [Materiau("lointain", (1, 1, 1, 1), rugosite=0.95)],
                        [], generateur="Pytheas, atelier de zones (decor 3D)")
    ctx.compter("sommets du lointain", len(P))
    return {"chemin": "decor3d/lointain.glb", "taille": taille, "sha256": _sha256(chemin)}


def _canal(grille: GrilleGeo, latlon: np.ndarray, k: int) -> np.ndarray:
    g = GrilleGeo(grille.valeurs[:, :, k].astype(np.float64), grille.x0, grille.y1, grille.dx, grille.dy)
    return g.echantillonner(latlon[:, 1], latlon[:, 0])

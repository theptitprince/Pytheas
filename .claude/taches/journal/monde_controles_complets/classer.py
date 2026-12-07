# ETDEL © 2026 — rattache chaque écart des contrôles de monde.py aux changements des maîtres et du code (lecture seule)
r"""Relance (depuis D:\CLAUDE_CODE\_SIMU\chantiers\3D) :
   D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe -W ignore D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_controles_complets\classer.py
Lit le monde produit (build/monde), ne régénère rien, n'écrit que dans ce dossier. Il faut avoir lancé controles.py avant
(stash.pkl : points de sol). États des entrées (maître, MNT, fiche de chaque zone) : avant\ (git show
7673266^:maitres/<z>/maitre.gpkg, mnt_maitre.tif, config/zones/<z>.toml), ed4\ (les mêmes à 7673266 : édition 4) et
l'arbre de travail (urbanisme, LiDAR HD étendu, modèles de l'horizon). Code : generer.sol d'aujourd'hui (départage « la
plus basse ») ou l'ancien (journal\monde_sol_departage\generer_departage_bas.patch appliqué à l'envers, en mémoire).
Chaîne : 0 (avant, ancien code) → 1 (avant, code neuf) : départage → 2 (ed4) : édition 4 → 3 (aujourd'hui) : maîtres
depuis l'éd. 4 → 4 (bâti : sol du monde hors contour, monde.sol_maitre ; avant : MNT maître sur son rectangle élargi
de BORD). Le pas 3 du bâti est départagé par position (terrain 3D qui bouge, bâti ôté, couvert, nouvel id) ; celui des
palettes ne l'est pas (aucun état intermédiaire). Un écart dont la
chaîne retrouve les deux bouts (ancien découpage au pas 0, monde au dernier) se rattache aux pas où il bouge ; sinon
classes de position ; le reste est un défaut (defauts.pkl). Sorties : classement.txt, defauts.pkl ; cache :
cache_classer.pkl (bâtis et palettes de la chaîne ; à effacer si le monde, les maîtres ou le code changent)."""
import ast, collections, contextlib, pickle, sys, tomllib
from pathlib import Path
sys.path.insert(0, r"D:\CLAUDE_CODE\_SIMU\chantiers\3D")
import numpy as np, shapely, shapely.geometry, rasterio
from outils.monde_3d import monde as M, pyramide, generer as gen, grilles, sol as habillage
from outils.monde_s57 import gabarit

V = Path(__file__).parent
ZONES = ("le_havre", "port_2000")
TOL = 2e-4   # m : cote d'un sommet glTF (float32, |z| < 50 m) contre une cote calculée
CHAINE = (("avant", True), ("avant", False), ("ed4", False), ("neuf", False))   # (entrées, ancien code)
PAS = {1: "departage", 2: "edition 4", 3: "maitres depuis l'ed. 4 (urbanisme, LiDAR, horizon)",
       4: "sol du monde hors contour (bati en niveaux)"}


def sol_ancien():
    """generer.sol de 7673266 : le premier morceau du patch du départage appliqué à l'envers au fichier d'aujourd'hui."""
    patch = (V.parent / "monde_sol_departage" / "generer_departage_bas.patch").read_text(encoding="utf-8").replace("\r\n", "\n")
    lignes = patch.split("\n@@ ")[1].split("\n")[1:]
    neuf = "\n".join(l[1:] for l in lignes if l[:1] in (" ", "+"))
    vieux = "\n".join(l[1:] for l in lignes if l[:1] in (" ", "-"))
    src = Path(gen.__file__).read_text(encoding="utf-8").replace("\r\n", "\n")
    assert src.count(neuf) == 1, "generer.py ne porte plus le patch du départage"
    f = next(n for n in ast.parse(src.replace(neuf, vieux)).body if isinstance(n, ast.FunctionDef) and n.name == "sol")
    assert "arbre.nearest(" in ast.unparse(f) and "query_nearest" not in ast.unparse(f)
    ns = dict(gen.__dict__)
    exec(compile(ast.Module([f], []), "generer.sol de 7673266", "exec"), ns)
    return ns["sol"]


SOL_NEUF, SOL_ANCIEN, MAITRES = gen.sol, sol_ancien(), gen.MAITRES
FICHE = grilles._fiche


class Maitres:   # MAITRES / zone : le dossier de l'état pour Le Havre et Port 2000, l'arbre pour les autres maîtres
    def __init__(self, e):
        self.e = e

    def __truediv__(self, nom):
        return V / self.e / nom if nom in ZONES else MAITRES / nom


# ESTIME : un bâtiment à cheval sur le bord du rectangle prenait le MNT maître (bord prolongé) partout ; 60 m, demi-
# largeur d'un grand bâtiment : l'état 0 passe de 1 662 / 6 284 sommets sans homologue (bord strict) à 40 / 4 696
BORD = 60.0   # m


def sol_rectangle(fiche, sol_zone, sol_monde):
    x0, y0, x1, y1 = np.add(habillage.emprise_de(fiche["emprise"]), (-BORD, -BORD, BORD, BORD))

    def sol(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        z, dans = sol_monde(x, y), (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)
        if dans.any():
            z[dans] = sol_zone(x[dans], y[dans])
        return z
    return sol


@contextlib.contextmanager
def etat(entrees="neuf", ancien=False, sol_mnt=False):
    garde = gen.sol, gen.MAITRES, M.MAITRES, grilles._fiche, M.sol_maitre
    try:
        gen.sol = SOL_ANCIEN if ancien else SOL_NEUF
        if entrees != "neuf":
            gen.MAITRES = M.MAITRES = Maitres(entrees)
            grilles._fiche = lambda nom: tomllib.load(open(V / entrees / f"{nom}.toml", "rb")) if nom in ZONES else FICHE(nom)
        if sol_mnt:   # ancienne règle : MNT maître sur tout son rectangle ; hors de lui (amers de Sainte-Adresse), le monde
            M.sol_maitre = lambda fiche, sol_zone: sol_rectangle(fiche, sol_zone, garde[4](fiche, sol_zone))
        yield
    finally:
        gen.sol, gen.MAITRES, M.MAITRES, grilles._fiche, M.sol_maitre = garde


def points_proches(xy, centres, d):
    """Vrai pour chaque point (n × 2) à moins de d d'un des centres (m × 2)."""
    ok = np.zeros(len(xy), bool)
    if len(xy) and len(centres):
        ok[shapely.STRtree(shapely.points(centres)).query(shapely.points(xy), predicate="dwithin", distance=d)[0]] = True
    return ok


ARBRES = {}
def xy_ok(a, b, tol=1e-3):
    """Vrai pour chaque point de a qui a un point de b au même (x, y), à tol près."""
    if not len(a) or not len(b):
        return np.zeros(len(a), bool)
    if id(b) not in ARBRES:   # arbre construit une fois par tableau
        ARBRES[id(b)] = (b, shapely.STRtree(shapely.points(b[:, :2])))
    q = ARBRES[id(b)][1].query(shapely.points(a[:, :2]), predicate="dwithin", distance=tol)
    ok = np.zeros(len(a), bool)
    ok[q[0]] = True
    return ok


if __name__ == "__main__":   # monde.py lance des processus (spawn sous Windows)
    sortie = open(V / "classement.txt", "w", encoding="utf-8")

    def p(*a):
        print(*a)
        print(*a, file=sortie, flush=True)

    cache_f = V / "cache_classer.pkl"
    cache = pickle.load(open(cache_f, "rb")) if cache_f.exists() else {}

    # --- entrées de chaque état ---------------------------------------------------------------------------------
    maitres = {e: {z: gen.lire_maitre(Maitres(e) / z / "maitre.gpkg") if e != "neuf" else gen.lire_maitre(MAITRES / z / "maitre.gpkg")
                   for z in ZONES} for e in ("avant", "ed4", "neuf")}
    fiches = {e: {z: tomllib.load(open(V / e / f"{z}.toml", "rb")) if e != "neuf" else FICHE(z) for z in ZONES}
              for e in ("avant", "ed4", "neuf")}
    contour = {e: shapely.union_all([shapely.Polygon(fiches[e][z]["emprise"]["contour"]) for z in ZONES]) for e in fiches}
    ajoutee = {"e4": contour["ed4"].difference(contour["avant"]), "l": contour["neuf"].difference(contour["ed4"])}
    p(f"surface ajoutee aux contours : ed. 4 {ajoutee['e4'].area / 1e4:.1f} ha, depuis {ajoutee['l'].area / 1e4:.2f} ha ; "
      f"otee : {contour['avant'].difference(contour['neuf']).area / 1e4:.2f} ha")
    geoms = {e: {o["id_monde"]: o["geometry"] for z in ZONES for c in maitres[e][z].values() for o in c} for e in maitres}

    def changes(a, b):
        """ids de l'état b neufs ou au tracé changé depuis l'état a, et ids ôtés."""
        A, B = geoms[a], geoms[b]
        ch = {i for i, g in B.items() if i not in A or (g.symmetric_difference(A[i]).area > 0.05 if shapely.get_dimensions(g) == 2
                                                        else not shapely.equals_exact(g, A[i], 1e-3))}
        return ch, set(A) - set(B)
    ch_e4, ote_e4 = changes("avant", "ed4")
    ch_l, ote_l = changes("ed4", "neuf")
    bati_ids = {e: {o["id_monde"] for z in ZONES for c in gabarit.BATI for o in maitres[e][z][c]} for e in maitres}
    p(f"maitres : ed. 4 {len(ch_e4)} ids neufs ou changes, {len(ote_e4)} otes ; depuis l'ed. 4 {len(ch_l)} neufs ou changes "
      f"(dont bati {len(ch_l & bati_ids['neuf'])}), {len(ote_l)} otes (bati {len(ote_l & bati_ids['ed4'])} : "
      f"{sorted(ote_l)[:6]}...)")
    gels = {z: fiches["neuf"][z].get("gels", {}).get("admis", {}) for z in ZONES}
    ids_gel_e4 = {k.split(" | ")[0] for z in ZONES for k, v in gels[z].items() if "édition 4" in v}
    ids_gel = {k.split(" | ")[0] for z in ZONES for k in gels[z]}
    zone_ch = {k: shapely.union_all([geoms[e][i] for i in ids if not i.split("-")[1] == "BUISGL"]).buffer(12.5)
               for k, e, ids in (("e4", "ed4", ch_e4), ("l", "neuf", ch_l))}   # 7,5 m (generer.fond) + une maille de nœud
    zone_ote = {k: shapely.union_all([geoms[e][i] for i in ids]).buffer(1.0) for k, e, ids in
                (("e4", "avant", ote_e4), ("l", "ed4", ote_l))}
    for g in (*zone_ch.values(), *zone_ote.values(), *ajoutee.values()):
        shapely.prepare(g)

    # --- la chaîne : sol sous dalle, pieds des ouvrages, palettes ------------------------------------------------
    if "chaine" not in cache:
        pieds, palettes, sols = {}, {}, {}
        for k, (e, anc) in enumerate(CHAINE):
            with etat(e, anc):
                for z in ZONES:
                    m, f = gen.lire_maitre(gen.MAITRES / z / "maitre.gpkg"), grilles._fiche(z)
                    with rasterio.open(gen.MAITRES / z / "mnt_maitre.tif") as r:
                        a, (x0, y0) = r.read(1)[::-1].copy(), r.bounds[:2]
                    sols[(k, z)] = (gen.sol(a, 5, x0, y0, gen.plateformes(m)), x0, y0)
                    noeuds, pieces = gen.pieces_cotees(m, f, a, 5, x0, y0)
                    for q in pieces:
                        pieds.setdefault(k, {}).setdefault(q[0], []).append(q[-1])
                    tab = [g for i, c, _, g, mat, _ in pieces if c == "tablier" and mat is None and i not in gen.OUVERTURES] \
                        + [o["geometry"] for o in m["BRIDGE_A"]]
                    palettes[(k, z)] = {c: tuple(v["couleur"]) for c, v in habillage.preparer(f, m, tab, noeuds, 5.0, x0, y0)[0].items()}
                    print(f"chaine {k} {e}{' ancien code' if anc else ''} {z} : fait")
        cache["chaine"] = (pieds, palettes, sols)
        pickle.dump(cache, open(cache_f, "wb"))
    pieds, palettes, sols = cache["chaine"]
    # mailles du terrain 3D (generer.sol) qui bougent à chaque pas de la chaîne (centres)
    bouge = {}
    for k in (1, 2, 3):
        c = []
        for z in ZONES:
            (s0, x0, y0), (s1, x1, y1) = sols[(k - 1, z)], sols[(k, z)]
            assert s0.shape == s1.shape and (x0, y0) == (x1, y1), (z, k)
            l, cc = np.nonzero(np.abs(np.nan_to_num(s1, nan=-9999) - np.nan_to_num(s0, nan=-9999)) > 1e-4)
            c.append(np.column_stack([x0 + 5 * (cc + 0.5), y0 + 5 * (l + 0.5)]))
        bouge[k] = np.concatenate(c)
        p(f"terrain 3D (generer.sol) : mailles qui bougent au pas {k} ({PAS[k]}) : {len(bouge[k])}")
    for k in (1, 2, 3):
        p(f"palette, pas {k} ({PAS[k]}) : " + "; ".join(
            f"{z} {c} {palettes[(k - 1, z)].get(c)} -> {palettes[(k, z)].get(c)}" for z in ZONES
            for c in sorted(set(palettes[(k, z)]) | set(palettes[(k - 1, z)])) if palettes[(k, z)].get(c) != palettes[(k - 1, z)].get(c)))

    # --- monde ---------------------------------------------------------------------------------------------------
    monde = pyramide.lire_monde()
    listees = {(n, x, y): zo["nom"] for zo in monde["zones"] for n in (15, 13, 11, 9) for x, y in zo[f"tuiles_{n}"]}
    (zone,) = monde["zones"]
    tuiles = sorted((t for t, n in listees.items() if M.grille(*t) is not None), key=lambda t: (t[0], t[2], t[1]))
    S = M.preparer(zone, monde)
    p(f"maitres de la zone : {S['maitres']}")
    fin = {}
    for o in S["objets"]:
        fin.setdefault(o[1], []).append(o[-1])
    ecart_fin = [i for i in pieds[3] if i in fin and not np.allclose(sorted(pieds[3][i]), sorted(fin[i]), atol=1e-6)]
    p(f"pieds des ouvrages du bout de la chaine = ceux du monde (S['objets']) : {len(fin) - len(ecart_fin)} ids sur {len(fin)}"
      + (f" ; differents {ecart_fin[:5]}" if ecart_fin else ""))

    def chaine_pied(nom, zn, za):
        """Pas où bouge le pied d'une pièce de `nom` dont la cote est zn dans le monde et za dans l'ancien découpage."""
        if not all(nom in pieds[k] and len(pieds[k][nom]) == len(pieds[0][nom]) for k in range(4)):
            return None
        for j in range(len(pieds[0][nom])):
            f = [pieds[k][nom][j] for k in range(4)]
            if np.any(np.abs(np.asarray(zn) - f[3]) <= TOL) and np.any(np.abs(np.asarray(za) - f[0]) <= TOL):
                pas = [k for k in (1, 2, 3) if abs(f[k] - f[k - 1]) > 1e-6]
                if pas:
                    return "pied : " + " + ".join(PAS[k] for k in pas)
        return None

    # --- ouvrages (même lecture que controler_ouvrages) -------------------------------------------------------------
    polys = {t: M.emprise(*t) for t in tuiles if t[0] in (13, 15)}
    neufs, anciens = {}, {}
    for t in polys:
        for f in M.GLB[1:]:
            if (M.dossier(*t) / f).exists():
                for nom, (pp, _) in M.lire_glb(M.dossier(*t) / f).items():
                    if not nom.endswith("-colonly"):
                        neufs.setdefault(nom, []).append((pp + (*pyramide.coin_sud_ouest(*t), 0.0), polys[t]))
    for z in ZONES:
        for d in sorted((M.ANCIEN / z / "tuiles" / "1000").iterdir()):
            i, j = map(int, d.name.split("_"))
            for f in M.GLB[1:]:
                if (d / f).exists():
                    for nom, (pp, _) in M.lire_glb(d / f).items():
                        if not nom.endswith("-colonly"):
                            anciens.setdefault(nom, []).append(pp + (i * 1000.0, j * 1000.0, 0.0))
    union = shapely.union_all(list(polys.values()))
    dedans, du_maitre, geom = union.buffer(-1e-3), {}, {}
    for o in S["objets"]:
        du_maitre.setdefault(o[1], []).append(shapely.get_coordinates(o[4]))
        geom.setdefault(o[1], []).append(o[4])
    bilan, defauts = collections.Counter(), []
    p("\n== OUVRAGES : rattachement des ecarts")
    for nom, paquets in sorted(neufs.items()):
        if nom.split("-")[0] not in ("LHV", "PDM"):
            continue
        g = shapely.union_all(geom[nom])
        if nom not in anciens:
            cause = ("neuf, [gels.admis] edition 4" if nom in ids_gel_e4 else "neuf, [gels.admis] autre" if nom in ids_gel
                     else "neuf HORS GEL") + (", ed. 4" if nom in ch_e4 else ", depuis l'ed. 4" if nom in ch_l else "")
            zn = "dans surface ajoutee" if g.intersects(ajoutee["e4"]) or g.intersects(ajoutee["l"]) else "hors surface ajoutee"
            bilan[cause] += 1
            if "HORS GEL" in cause:
                defauts.append(("ouvrage", nom, "absent de l'ancien, hors gel", list(g.representative_point().coords[0])))
            p(f"  {nom} : absent de l'ancien -> {cause} ({zn})")
            continue
        neuf_p = np.concatenate([pp[shapely.distance(shapely.points(pp[:, :2]), poly.boundary) > 1e-3] for pp, poly in paquets])
        anc = np.concatenate(anciens[nom])
        sommet = shapely.dwithin(shapely.points(anc[:, :2]), shapely.multipoints(np.concatenate(du_maitre[nom])), 1e-3)
        coupe = (np.minimum(anc[:, :2] % 1000.0, 1000.0 - anc[:, :2] % 1000.0) < 1e-3).any(axis=1) & ~sommet
        a = M.apparies(neuf_p, anc, 1e-3)
        anc_f = anc[~coupe & shapely.contains_xy(dedans, anc[:, 0], anc[:, 1])]
        tout_neuf = np.concatenate([pp for pp, _ in paquets])
        b = M.apparies(anc_f, tout_neuf, 1e-3)
        if a.all() and b.all():
            continue
        cats, zmax, inconnus = collections.Counter(), 0.0, []
        for pts, ref, sens in ((neuf_p[~a], anc, "neuf"), (anc_f[~b], tout_neuf, "ancien")):
            for pt in pts:
                autres = ref[shapely.dwithin(shapely.points(ref[:, :2]), shapely.Point(pt[:2]), 1e-3)][:, 2]
                if len(autres):   # même (x, y) : cote seule
                    zmax = max(zmax, float(np.abs(autres - pt[2]).min()))
                    c = chaine_pied(nom, pt[2], autres) if sens == "neuf" else chaine_pied(nom, autres, pt[2])
                    if c is None:
                        c = ("cote seule, objet change ed. 4 a moins de 12,5 m" if g.intersects(zone_ch["e4"]) else
                             "cote seule, objet change depuis l'ed. 4 a moins de 12,5 m" if g.intersects(zone_ch["l"]) else
                             "cote seule, objet au gel ed4" if nom in ids_gel_e4 else "AUTRE cote seule")
                else:
                    autre = (geoms["avant"] if sens == "neuf" else geoms["neuf"]).get(nom)
                    c = ("sommet aligne sur le trace d'avant (<= 1 cm)" if autre is not None and
                         autre.boundary.distance(shapely.Point(pt[:2])) <= 0.0101 else
                         "surface ajoutee/jonction" if ajoutee["e4"].buffer(2.0).contains(shapely.Point(pt[:2])) else
                         "position, objet au gel ed4" if nom in ids_gel_e4 else
                         "position, objet change ed. 4" if nom in ch_e4 else
                         "position, objet change depuis l'ed. 4" if nom in ch_l else "AUTRE position")
                cats[c] += 1
                if c.startswith("AUTRE"):
                    inconnus.append((sens, np.round(pt, 3).tolist()))
        classe = "rattache" if not inconnus else "DEFAUT"
        bilan[classe] += 1
        p(f"  {nom} : {int((~a).sum())} neufs/{int((~b).sum())} anciens sans homologue ; "
          + ", ".join(f"{k} {v}" for k, v in cats.items()) + f" ; ecart de cote max {zmax:.3f} m -> {classe}"
          + (f" {inconnus[:4]}" if inconnus else ""))
        if inconnus:
            defauts.append(("ouvrage", nom, f"{len(inconnus)} sommets, ecart de cote max {zmax:.3f} m", inconnus[0][1]))
    p(f"bilan ouvrages : {dict(bilan)}")

    # --- bâti : bati.py (placer jumeaux) le long de la chaîne, contre l'ancien découpage ------------------------------
    p("\n== BATI (bati.py, placer jumeaux, contre Pytheas/monde/<zone>/remarquables/bati_*.glb)")
    ETATS_BATI = ((*CHAINE[0], True), (*CHAINE[1], True), (*CHAINE[2], True), (*CHAINE[3], True), (*CHAINE[3], False))
    if "batis" not in cache:
        batis = []
        for e, anc_c, smnt in ETATS_BATI:
            with etat(e, anc_c, smnt):
                r = M.placer(S, True)
            batis.append(M.sommets(r))
            print(f"bati {e}{' ancien code' if anc_c else ''}{' sol MNT maitre' if smnt else ''} : {len(batis[-1])} batiments")
        cache["batis"], cache["couverts"] = batis, r["couverts"]
        pickle.dump(cache, open(cache_f, "wb"))
    batis, couverts = cache["batis"], cache["couverts"].buffer(0.6)
    shapely.prepare(couverts)
    bati_ancien = []
    for z in ZONES:
        for f in sorted((M.ANCIEN / z / "remarquables").glob("bati_*.glb")):
            i, j = map(int, f.stem.split("_")[1:])
            bati_ancien.append(M.primitives(f.read_bytes())[0] | {"": np.array([[i * 1000.0, j * 1000.0, 0.0]])})
    anc = np.concatenate([v + pp[""] for pp in bati_ancien for k, v in pp.items() if k])
    tous = [np.concatenate(list(b.values())) for b in batis]
    A = [M.apparies(t, anc, 1e-3) for t in tous]
    B = [M.apparies(anc, t, 1e-3) for t in tous]
    par = []
    for b, a in zip(batis, A):
        d, q = 0, {}
        for i, v in b.items():
            q[i], d = a[d:d + len(v)], d + len(v)
        par.append(q)
    n = len(batis) - 1
    p(f"sommets : monde (bati.py) {len(tous[n])}, ancien {len(anc)} ; neufs sans ancien {int((~A[n]).sum())}, anciens sans neuf "
      f"{int((~B[n]).sum())} ; bout de la chaine (avant, ancien code, MNT maitre sur son rectangle) : neufs sans ancien "
      f"{int((~A[0]).sum())}, anciens sans neuf {int((~B[0]).sum())}")
    mask = {k: bouge[k] for k in (1, 2, 3)}

    def cause3(pts, lab):
        """Détail par position d'un écart au pas 3 (maîtres depuis l'éd. 4) : rien si le libellé n'y passe pas."""
        if PAS[3] not in lab or not len(pts):
            return collections.Counter({lab: len(pts)})
        x, y = pts[:, 0], pts[:, 1]
        return collections.Counter(lab + " / " + c for c in np.select(
            [points_proches(pts[:, :2], mask[3], 15.0), shapely.contains_xy(zone_ote["l"], x, y), shapely.contains_xy(couverts, x, y)],
            ["terrain 3D bouge a moins de 15 m (MNT LiDAR)", "bati ote depuis l'ed. 4", "sous un remarquable"], "autre (maitre)"))

    def position(pts, ref):
        """Classes de position (vectorisées) des sommets que la chaîne ne rattache pas."""
        x, y, meme = pts[:, 0], pts[:, 1], xy_ok(pts, ref)
        conds = [shapely.contains_xy(couverts, x, y), shapely.contains_xy(zone_ote["e4"], x, y), shapely.contains_xy(zone_ote["l"], x, y)]
        noms = ["sous un remarquable (couvert)", "bati ote ed. 4", "bati ote depuis l'ed. 4"]
        for k in (1, 2, 3):
            conds.append(meme & points_proches(pts[:, :2], mask[k], 15.0))
            noms.append(f"cote seule, terrain 3D bouge a moins de 15 m au pas : {PAS[k]}")
        conds += [shapely.contains_xy(ajoutee["e4"].buffer(2.0), x, y), shapely.contains_xy(ajoutee["l"].buffer(2.0), x, y)]
        noms += ["surface ajoutee ed. 4", "surface ajoutee depuis l'ed. 4"]
        return np.select(conds, noms, np.where(meme, "AUTRE cote seule", "AUTRE position"))

    cn, reste_n, trois_n = collections.Counter(), [], []
    for i, ok in par[n].items():
        if ok.all():
            continue
        ks = np.nonzero(~ok)[0]
        premier = next(k for k in range(n + 1) if i in batis[k])
        if premier > 0:
            cn[f"batiment apparu au pas : {PAS[premier]}" + (", id neuf au maitre" if i in ch_l else ", id deja au maitre")] += len(ks)
            continue
        forme = next((j for j in range(1, n + 1) if i not in batis[j] or len(batis[j][i]) != len(batis[j - 1][i])), None)
        if forme is not None:   # nombre de sommets changé le long de la chaîne : rattaché au pas s'il retrouve l'ancien
            if par[0][i].all():
                cn[f"chaine : {PAS[forme]} (construction)"] += len(ks)
            else:
                reste_n += [(i, batis[n][i][k]) for k in ks]
            continue
        for k in ks:
            pas = [PAS[j] for j in range(1, n + 1) if np.abs(batis[j][i][k] - batis[j - 1][i][k]).max() > TOL]
            if par[0][i][k] and pas:
                trois_n.append(("chaine : " + " + ".join(pas), batis[n][i][k]))
            else:
                reste_n.append((i, batis[n][i][k]))
    if trois_n:
        for lab in {l for l, _ in trois_n}:
            cn.update(cause3(np.array([q for l, q in trois_n if l == lab]), lab))
    if reste_n:
        cl = position(np.array([q for _, q in reste_n]), anc)
        cn.update(cl)
        inc_n = [(i, np.round(q, 2).tolist()) for (i, q), c in zip(reste_n, cl) if c.startswith("AUTRE")]
    else:
        inc_n = []
    ca = collections.Counter()
    Bs = np.array(B)
    sans, perdu = ~Bs[n], np.argmax(~Bs, axis=0)   # premier pas où l'ancien sommet n'a plus d'homologue
    for j in range(1, n + 1):
        ici = sans & Bs[0] & (perdu == j)
        if j == 3:
            ca.update(cause3(anc[ici], f"chaine : perdu au pas {PAS[j]}"))
        else:
            ca[f"chaine : perdu au pas {PAS[j]}"] += int(ici.sum())
    reste_a = sans & ~Bs[0]
    cl = position(anc[reste_a], tous[n])
    ca.update(cl)
    inc_a = [np.round(q, 2).tolist() for q, c in zip(anc[reste_a], cl) if c.startswith("AUTRE")]
    p(f"neufs sans ancien : {dict((k, v) for k, v in cn.items() if v)}")
    p(f"anciens sans neuf : {dict((k, v) for k, v in ca.items() if v)}")
    p(f"AUTRES neufs ({len(inc_n)}), batiments : {collections.Counter(i for i, _ in inc_n).most_common(15)}")
    p(f"AUTRES anciens ({len(inc_a)}) : {inc_a[:12]}")
    for i, c in collections.Counter(i for i, _ in inc_n).items():
        defauts.append(("bati", i, f"{c} sommets neufs sans ancien", next(q for j, q in inc_n if j == i)))
    if inc_a:
        gr = collections.Counter((int(x // 100) * 100, int(y // 100) * 100) for x, y, _ in inc_a)
        for (x, y), c in gr.items():
            defauts.append(("bati", f"anciens {x} {y}", f"{c} sommets anciens sans neuf", [x + 50, y + 50]))
    pickle.dump({"inc_n": inc_n, "inc_a": inc_a}, open(V / "bati_autres.pkl", "wb"))

    # --- sol dessiné ---------------------------------------------------------------------------------------------------
    p("\n== SOL (points loin d'un bord de classe)")
    st = pickle.load(open(V / "stash.pkl", "rb"))["sol"]
    neufs_bati = shapely.union_all([geoms["neuf"][i] for i in ch_l & bati_ids["neuf"]] + [geoms["ed4"][i] for i in ote_l]).buffer(habillage.COUR + 1.0)
    shapely.prepare(neufs_bati)
    inc_s = []
    for m, (nb, egaux, bords, loin) in st.items():
        cs = collections.Counter()
        reproduit = sum(any(palettes[(0, m)].get(c) == tuple(o) for c in palettes[(0, m)]) for *_, o, _ in loin)
        for x, y, o, nw in loin:
            o, nw, P = tuple(o), tuple(nw), shapely.Point(x, y)
            classes = [c for c in palettes[(3, m)] if palettes[(3, m)][c] == nw and palettes[(0, m)].get(c) == o]
            if classes:
                c = classes[0]
                pas = [PAS[k] for k in (1, 2, 3) if palettes[(k, m)].get(c) != palettes[(k - 1, m)].get(c)]
                cle = f"palette {c} : " + " + ".join(pas)
            elif ajoutee["e4"].contains(P) or ajoutee["l"].contains(P):
                cle = "surface ajoutee"
            elif zone_ote["e4"].contains(P) or couverts.contains(P):
                cle = "sous un remarquable ou bati ote ed. 4"
            elif neufs_bati.contains(P):
                cle = "classe changee : bati neuf ou ote depuis l'ed. 4 (cour, toit)"
            elif zone_ch["e4"].contains(P) or points_proches(np.array([[x, y]]), mask[2], 10.0)[0]:
                cle = "classe changee : objet ou terrain de l'ed. 4"
            else:
                cle = "AUTRE"
                inc_s.append((m, round(x, 2), round(y, 2), o, nw))
            cs[cle] += 1
        p(f"  {m} : {len(loin)} loin d'un bord sur {nb} ({egaux} egaux, {bords} au bord) ; couleur ancienne = une couleur de la "
          f"palette (avant, ancien code) : {reproduit}/{len(loin)} ; " + ", ".join(f"{k} {v}" for k, v in cs.most_common()))
    coul = collections.Counter((o, nw) for *_, o, nw in inc_s)
    p(f"AUTRES points de sol : {len(inc_s)} ; couleurs (ancien -> neuf) : {coul.most_common(8)}")
    for m, x, y, o, nw in inc_s:
        defauts.append(("sol", m, f"{o} -> {nw}", [x, y]))
    pickle.dump(inc_s, open(V / "sol_autres.pkl", "wb"))
    pickle.dump(defauts, open(V / "defauts.pkl", "wb"))
    p(f"\n== DEFAUTS ({len(defauts)})")
    for d in defauts[:60]:
        p("  ", *d)

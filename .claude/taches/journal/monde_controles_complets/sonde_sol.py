# ETDEL © 2026 — sonde : pourquoi des mailles du terrain 3D (generer.sol) changent d'un maitre a l'autre, a MNT d'avant fixe
r"""Pour chaque maille de sol differente (maitre d'avant contre neuf, MNT d'avant), la maille libre la plus proche
(generer.sol : sous une dalle, cote de la maille libre la plus proche) est-elle une maille que l'edition 4 a couverte
d'une dalle (libre avant, sous dalle apres) ou liberee ? Sinon la dalle a-t-elle change de cote (x3d_hauteur) ?
Relance : ...\Monde\.venv\Scripts\python.exe -W ignore -I ...\monde_controles_complets\sonde_sol.py"""
import sys, numpy as np, rasterio, shapely
sys.path.insert(0, r"D:\CLAUDE_CODE\_SIMU\chantiers\3D")
from outils.monde_3d import generer as gen
V = r"D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_controles_complets\avant"
N = r"D:\CLAUDE_CODE\_SIMU\chantiers\3D\maitres"
def libre_et_proches(a, x0, y0, surfaces):
    X, Y = np.meshgrid(x0 + 5 * (np.arange(a.shape[1]) + 0.5), y0 + 5 * (np.arange(a.shape[0]) + 0.5))
    libre = ~shapely.contains_xy(shapely.union_all([g for g, _ in surfaces]), X, Y)
    return X, Y, libre, shapely.STRtree(shapely.points(X[libre], Y[libre]))
for z in ("le_havre", "port_2000"):
    with rasterio.open(V + "\\" + z + "\mnt_maitre.tif") as r:
        a = r.read(1)[::-1].copy(); x0, y0 = r.bounds[:2]
    o, n = gen.lire_maitre(V + "\\" + z + "\maitre.gpkg"), gen.lire_maitre(N + "\\" + z + "\maitre.gpkg")
    po, pn = gen.plateformes(o), gen.plateformes(n)
    so, sn = gen.sol(a, 5, x0, y0, po), gen.sol(a, 5, x0, y0, pn)
    d = np.abs(np.nan_to_num(sn) - np.nan_to_num(so)) > 1e-4
    X, Y, lo, to = libre_et_proches(a, x0, y0, po)
    _, _, ln, tn = libre_et_proches(a, x0, y0, pn)
    couvert, libere = lo & ~ln, ln & ~lo
    print(z, f"mailles de sol differentes {int(d.sum())} ; libres avant et couvertes apres {int(couvert.sum())}, couvertes avant et libres apres {int(libere.sum())}")
    cx, cy = X[d], Y[d]
    pts = shapely.points(cx, cy)
    # (a) la maille libre la plus proche d'avant est une maille couverte par l'edition 4 ?
    Lo = np.column_stack([X[lo], Y[lo]])
    near_old = Lo[to.nearest(pts)]
    # (b) la maille libre la plus proche d'apres est une maille liberee ?
    Ln = np.column_stack([X[ln], Y[ln]])
    near_new = Ln[tn.nearest(pts)]
    cov = set(map(tuple, np.column_stack([X[couvert], Y[couvert]])))
    lib = set(map(tuple, np.column_stack([X[libere], Y[libere]])))
    a_ = np.array([tuple(p) in cov for p in near_old]); b_ = np.array([tuple(p) in lib for p in near_new])
    # (c) la dalle a change de cote ?
    dalles_hautes = [g for (g, h), (g2, h2) in zip(po, pn) if g.equals(g2) and h != h2] if len(po) == len(pn) else []
    c_ = shapely.contains_xy(shapely.union_all(dalles_hautes), cx, cy) if dalles_hautes else np.zeros(len(cx), bool)
    e_ = couvert[d]   # la maille elle-meme est devenue maille de dalle (couverte par l'edition 4)
    sans = ~(a_ | b_ | c_ | e_)
    print(f"   expliquees : voisine libre d'avant couverte {int(a_.sum())}, voisine libre d'apres liberee {int(b_.sum())}, cote de dalle changee {int(c_.sum())}, maille elle-meme couverte apres {int(e_.sum())} ; sans explication {int(sans.sum())}",
          [(round(float(x), 1), round(float(y), 1)) for x, y in zip(cx[sans][:6], cy[sans][:6])])
    # sans explication : la voisine libre d'avant est-elle toujours libre, a la meme distance qu'une voisine libre d'apres (egalite de distance, depart different de l'arbre) ?
    so_ = sans
    dold = np.hypot(*(near_old[so_] - np.column_stack([cx, cy])[so_]).T)
    dnew = np.hypot(*(near_new[so_] - np.column_stack([cx, cy])[so_]).T)
    encore = np.array([tuple(p) not in cov for p in near_old[so_]])
    print(f"   sans explication : voisine d'avant encore libre {int(encore.sum())}/{int(so_.sum())} ; meme distance avant/apres (< 1 mm) {int((np.abs(dold - dnew) < 1e-3).sum())}/{int(so_.sum())} ; distance max au voisin libre {float(dold.max()):.1f} m")
    import pickle
    # ecart complet (MNT neuf et maitre neuf contre MNT et maitre d'avant) : mailles du terrain 3D qui changent en tout
    with rasterio.open(N + "\\" + z + "\mnt_maitre.tif") as r:
        a2 = r.read(1)[::-1].copy()
    sf = gen.sol(a2, 5, x0, y0, pn)
    df = np.abs(np.nan_to_num(sf) - np.nan_to_num(so)) > 1e-4
    yf, xf = np.nonzero(df)
    print(f"   ecart complet (MNT et maitre) : {int(df.sum())} mailles ; dont maitre seul {int(d.sum())}")
    pickle.dump({"cx": x0 + 5 * (xf + 0.5), "cy": y0 + 5 * (yf + 0.5), "sans": sans}, open(sys.path[0] and (r"D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_controles_complets\sol_diff_" + z + ".pkl"), "wb"))

# ETDEL © 2026 — étude des fonds de la base : compléments (durées, R1+R2, marche au contour, coût de N, émergées)
import time as _time

from etude import *

jeu = jeux[0]
# 1. durées de recalcul en mémoire (grilles de toutes les tuiles écrites, sans écriture)
for nom in ("A", "Fb+N+R1", "E+N+R1"):
    t0 = _time.perf_counter()
    construire(nom)
    print(f"durée {nom} : {_time.perf_counter() - t0:.1f} s")

# 2. sans N : base bilinéaire au 13 et au 15, bornée par la carte (R2) ; avec R1
for nom in ("Fb+R1+R2", "E+R1+R2", "E+R1"):
    mos = construire(nom)
    for lecture in ("maille", "moteur"):
        alt, niv = lire(mos, lecture)
        c = controle(jeu, alt, niv)
        print(f"{nom} {lecture} : {resume(c)}")

# 3. coût de N : écart entre la base au plus proche et la base bilinéaire, aux niveaux 13 et 15 (mailles qui changent)
A = construire("A")
AN = construire("A+N")
for z in (15, 13):
    d = np.abs(AN[z][2].astype(float) - A[z][2].astype(float))
    d = d[np.isfinite(d) & (d > 0)]
    print(f"N, niveau {z} : {d.size} mailles changées, écart p50 {np.percentile(d, 50):.2f} p99 "
          f"{np.percentile(d, 99):.2f} max {d.max():.2f} m")

# 4. R1 : mailles du monde (15, 13) dont la source passe du MNT d'un maître hors contour à la base ; marches
X0, Y0 = S["boite"]
f5a, f5r = np.isfinite(S["f5"]), np.isfinite(f5_contours)
print(f"R1 : mailles de 5 m de MNT de maître hors contour : {int((f5a & ~f5r).sum())} ({(f5a & ~f5r).sum() * 25 / 1e4:.0f} ha)")
AR = construire("A+N+R1")
for nom_v, mos, f5m in (("A+N", AN, f5a), ("A+N+R1", AR, f5r)):
    a = mos[15]
    I0, J0, g = a
    # source au 15 : F5 (maître) ou base ; marches entre deux mailles voisines en eau de sources différentes
    c0, l0 = I0 - round(X0 / 5), J0 - round(Y0 / 5)
    src = np.zeros(g.shape, bool)
    ll, cc = np.mgrid[0:g.shape[0], 0:g.shape[1]]
    dans = (ll + l0 >= 0) & (ll + l0 < f5m.shape[0]) & (cc + c0 >= 0) & (cc + c0 < f5m.shape[1])
    src[dans] = f5m[(ll + l0)[dans], (cc + c0)[dans]]
    eau = g <= S["pm95"]
    sauts = []
    for sl1, sl2 in (((slice(None), slice(None, -1)), (slice(None), slice(1, None))),
                     ((slice(None, -1), slice(None)), (slice(1, None), slice(None)))):
        m = (src[sl1] != src[sl2]) & eau[sl1] & eau[sl2] & np.isfinite(g[sl1]) & np.isfinite(g[sl2])
        sauts.append(np.abs(g[sl1][m].astype(float) - g[sl2][m]))
    s = np.concatenate(sauts)
    print(f"{nom_v} : marche maître | base au niveau 15, en eau : {s.size} côtés de maille ({s.size * 5 / 1000:.1f} km), "
          f"p50 {np.percentile(s, 50):.2f} p95 {np.percentile(s, 95):.2f} max {s.max():.2f} m ; > 1 m : {(s > 1).sum()}")

# 5. émergées au monde là où la carte montre de l'eau (A, à la maille), seuil PM95 du lieu + 1 cm
alt, niv = lire(mosaiques_livrees(), "maille")
c = controle(jeu, alt, niv)
print("A maille : émergées", c["emergees"], "par niveau", dict(Counter(niv[c["faux"] & (alt > PM)].tolist())))
f = c["faux"]
print("A maille : amas de 5 km des écarts au 9 :", Counter((round(x / 5000) * 5, round(y / 5000) * 5)
                                                           for x, y in zip(X[f & (niv == 9)], Y[f & (niv == 9)])).most_common(10))
print("A maille : amas de 5 km des écarts au 11 :", Counter((round(x / 5000) * 5, round(y / 5000) * 5)
                                                            for x, y in zip(X[f & (niv == 11)], Y[f & (niv == 11)])).most_common(6))

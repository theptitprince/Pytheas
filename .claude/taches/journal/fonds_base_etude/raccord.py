# ETDEL © 2026 — étude des fonds de la base : cause des écarts aux niveaux 13 et 15 (raccord hors des contours)
from commun import *

livre = mosaiques_livrees()
jeu = preparer_jeu(jeu_derives())
X0, Y0 = S["boite"]
# source de chaque maille de F5 : (maître, dans son contour ?), refaite comme grilles.preparer
src = np.full(S["f5"].shape, -1, np.int8)
noms = S["maitres"]
for dans_contour in (True, False):
    for k, m in enumerate(noms):
        z, (x0, y0, _, _) = S["mnt"][m]
        l, c = round((y0 - Y0) / 5), round((x0 - X0) / 5)
        fen = (slice(l, l + z.shape[0]), slice(c, c + z.shape[1]))
        libre = src[fen] < 0
        if dans_contour:
            libre &= shapely.contains_xy(S["contour"][m], *np.meshgrid(x0 + 2.5 + 5 * np.arange(z.shape[1]),
                                                                         y0 + 2.5 + 5 * np.arange(z.shape[0])))
        src[fen][libre] = k + (0 if dans_contour else 10)
for lecture in ("maille", "moteur"):
    alt, niv = lire(livre, lecture)
    f = controle(jeu, alt, niv)["faux"]
    print(f"--- lecture {lecture}")
    for z in (15, 13):
        sel = f & (niv == z)
        x, y = X[sel], Y[sel]
        p = PAS[z]
        # maille du niveau qui contient le centre ; sources des mailles de 5 m qu'elle couvre
        i, j = np.floor(x / p).astype(int), np.floor(y / p).astype(int)
        genre = Counter()
        for ii, jj in zip(i, j):
            c0, l0 = round((ii * p - X0) / 5), round((jj * p - Y0) / 5)
            k = p // 5
            if 0 <= l0 and l0 + k <= src.shape[0] and 0 <= c0 and c0 + k <= src.shape[1]:
                s = src[l0:l0 + k, c0:c0 + k]
                if (s >= 0).all():
                    genre["MNT " + "+".join(sorted({(noms[v % 10] + (" hors contour" if v >= 10 else ""))
                                                    for v in s.ravel().tolist()}))] += 1
                    continue
            genre["base bilinéaire"] += 1
        ecart = (jeu["carte"] - (ZH - alt))[sel]
        ecb = (ALTB - alt)[sel]
        print(f"niveau {z} : {sel.sum()} mailles ; sources {dict(genre)} ; carte − fond jusqu'à {ecart.max():.2f} m ;"
              f" monde moins profond que la base de {np.median(-ecb):.2f} m en médiane, {(-ecb).max():.2f} au plus")
        # amas
        amas = Counter((round(a / 1000), round(b / 1000)) for a, b in zip(x, y))
        print("   amas (km) :", amas.most_common(8))

# ETDEL © 2026 — étude des fonds de la base : contrôle d'une mesure (eau devenue terre loin de la côte)
from commun import *

livre = mosaiques_livrees()
alt, niv = lire(livre, "maille")
D = DANS_BASE & ~EXCLUS & np.isfinite(alt)
e_t = D & (ALTB <= PM) & (alt > PM)
d = distance_a_la_cote(e_t, None)
k = np.argsort(d)[-5:]
xs, ys = X[e_t][k], Y[e_t][k]
for x, y, dd in zip(xs, ys, d[k]):
    l, c = indices(x, y)
    print(f"x {x:.1f} y {y:.1f} dist {dd:.0f} niveau {niv[l, c]} alt monde {alt[l, c]:.2f} base {ALTB[l, c]:.2f} "
          f"PM {PM[l, c]:.2f} ZH {ZH[l, c]:.2f} ; base 8x8 autour min/max {ALTB[l-4:l+4, c-4:c+4].min():.2f}/"
          f"{ALTB[l-4:l+4, c-4:c+4].max():.2f}")
print("niveaux des mailles eau→terre :", Counter(niv[e_t].tolist()))
print("par tranche de distance (m) :", np.histogram(d, bins=[0, 50, 100, 200, 300, 500, 1000, 3000])[0])

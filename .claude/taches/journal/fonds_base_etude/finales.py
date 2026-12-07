# ETDEL © 2026 — étude des fonds de la base : coût au réalisme des combinaisons retenues (sans N)
from etude import *

ref = construire("A")
for nom in ("Fb+R1+R2", "E+R1+R2"):
    mos = construire(nom)
    alt, _ = lire(mos, "maille")
    print(nom, realisme(alt))
    for z in (15, 13):   # mailles abaissées par R2 (plancher de la carte) face à la base bilinéaire
        a, b = construire("A+R1")[z][2].astype(float), mos[z][2].astype(float)
        d = (a - b)[np.isfinite(a) & np.isfinite(b) & (a - b > 0)]
        print(f"  R2 niveau {z} : {d.size} mailles abaissées, max {d.max() if d.size else 0:.2f} m")
    for z in (11, 9):
        a1, _ = lire_maille({z: mos[z]}, X, Y)
        D = DANS_BASE & ~EXCLUS & np.isfinite(a1)
        te = D & (ALTB > PM) & (a1 <= PM)
        print(f"  terrain niveau {z} : terre→eau {te.sum() * HA:.0f} ha, {distance_a_la_cote(te, None).max(initial=0):.0f} m")

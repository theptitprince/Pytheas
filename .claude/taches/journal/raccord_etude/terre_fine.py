# ETDEL © 2026 — étude du raccord : terre des MNT fins (au-dessus de la PM95) sous l'eau de la carte de la base
from toilelib import *

TR = rasterio.transform.from_origin(X0, Y0, 5, -5)
zones = sorted([(o["geom"], o["DRVAL1"]) for o in R.lire_couche(DERIVES, "DEPARE_A")], key=lambda z: z[1])
c = rasterio.features.rasterize(zones, out_shape=F5.shape, transform=TR, fill=np.nan, dtype="float64")
terre = np.isfinite(c) & (F5 > S["pm95"] + 0.01)
for lieu, m in (("dans les contours", terre & ~MARGE), ("hors contours", terre & MARGE)):
    v = F5[m]
    print(f"terre des MNT fins sous l'eau de la carte de la base, {lieu} : {m.sum() * 25 / 1e4:.1f} ha, "
          f"cote max {np.max(v, initial=-np.inf):.1f} m, > 5 m : {(v > 5).sum() * 25 / 1e4:.1f} ha")
    if m.any():
        k = np.argmax(np.where(m, F5, -np.inf))
        print(f"   la plus haute vers {XC.flat[k]:.0f} / {YC.flat[k]:.0f}")
from r3lib import composite
eau = np.isfinite(graver(zones, fill=np.nan, dtype="float64"))
for regle in ("moy", "max"):
    zc = composite(F5, regle).astype(float)
    terre25 = eau & (zc > PM)
    k = np.argmax(np.where(eau, zc, -np.inf))
    print(f"composite {regle} : mailles de 25 m en eau à la carte au-dessus de la PM95 : {terre25.sum() * HA:.1f} ha "
          f"(base seule : {(eau & (ALTB > PM)).sum() * HA:.1f}) ; la plus haute {zc.flat[k]:.1f} m vers {X.flat[k]:.0f} / {Y.flat[k]:.0f}")

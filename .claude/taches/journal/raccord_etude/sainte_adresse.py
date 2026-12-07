# ETDEL © 2026 — étude du raccord : plus petite mesure pour les mailles émergées (Sainte-Adresse : base bilinéaire au 13) :
# W, la base lue au 15 et au 13 en bilinéaire « eau seule » (un nœud dont la maille de 25 m est en eau n'interpole qu'entre
# mailles de 25 m en eau, poids renormalisés) ; monde changé, carte inchangée
from commun import *

_base_orig = grilles._base


def _base_eau(Sv, pas, i, j):
    sortie = _base_orig(Sv, pas, i, j)
    if pas > 10:
        return sortie
    x, y = (i + 0.5) * pas, (j + 0.5) * pas
    dedans = (x >= bx0 + 12.5) & (x <= bx1 - 12.5) & (y >= by0 + 12.5) & (y <= by1 - 12.5)
    u, v = (x[dedans] - bx0) / 25 - 0.5, (y[dedans] - by0) / 25 - 0.5
    c, l = np.floor(u).astype(int), np.floor(v).astype(int)
    fx, fy = u - c, v - l
    z = S["base64"]
    pm = S["pm95"]
    coins = [(l, c, (1 - fx) * (1 - fy)), (l, c + 1, fx * (1 - fy)), (l + 1, c, (1 - fx) * fy), (l + 1, c + 1, fx * fy)]
    lm, cm = np.floor((y[dedans] - by0) / 25).astype(int), np.floor((x[dedans] - bx0) / 25).astype(int)
    en_eau = z[lm, cm] <= pm                                   # la maille de 25 m du nœud est en eau
    somme, poids = np.zeros(u.shape), np.zeros(u.shape)
    for a, b, w in coins:
        e = z[a, b] <= pm
        somme += np.where(e, w * z[a, b], 0.0)
        poids += np.where(e, w, 0.0)
    nouveau = np.where(en_eau & (poids > 0), somme / np.where(poids > 0, poids, 1), sortie[dedans])
    sortie[dedans] = nouveau.astype(np.float32)
    return sortie


def monde_W(livre):
    """Le monde avec W : grilles recalculées avec la base « eau seule », fonds_25 inchangé."""
    grilles._base = _base_eau
    try:
        W = {z: (*v, PAS[z]) for z, v in assembler(S).items()}
    finally:
        grilles._base = _base_orig
    W[25] = livre[25]
    return W


if __name__ == "__main__":
    livre = mosaiques_livrees()
    W = monde_W(livre)
    for z in (15, 13):
        d = np.abs(W[z][2].astype(float) - livre[z][2].astype(float))
        d = d[np.isfinite(d) & (d > 0)]
        print(f"W, niveau {z} : {d.size} mailles changées, p50 {np.median(d):.2f}, p99 {np.percentile(d, 99):.2f}, max {d.max():.2f} m")
    jeux = {"aujourd'hui": preparer_jeu(jeu_derives()),
            "R3hcmonde2": preparer_jeu(jeu_derives(ICI / "sorties" / "R3hcmonde2" / "build" / "derives" / "base" / "derives_u3.gpkg"))}
    for nom, j in jeux.items():
        for lecture in ("maille", "moteur"):
            alt, niv = lire(W, lecture)
            c = controle(j, alt, niv)
            f = c["faux"]
            print(f"W + carte {nom}, {lecture} : {resume(c)} ; amas (km) "
                  f"{Counter((round(x / 1000), round(y / 1000)) for x, y in zip(X[f], Y[f])).most_common(4)}")

    # la borne de l'estran remise à celle d'aujourd'hui (−8,2 m) : ce que W laisse vraiment
    j = jeux["R3hcmonde2"]
    j["carte"] = np.where(j["carte"] < 0, -8.2, j["carte"])
    for lecture in ("maille", "moteur"):
        alt, niv = lire(W, lecture)
        c = controle(j, alt, niv)
        f = c["faux"]
        print(f"W + carte R3hcmonde2, estran remis à -8.2 m, {lecture} : {resume(c)} ; amas (km) "
              f"{Counter((round(x / 1000), round(y / 1000)) for x, y in zip(X[f], Y[f])).most_common(4)}")
    # d'où vient la borne de R3hcmonde2 : la maille de 25 m en eau à la carte la plus haute au-dessus du ZH
    with rasterio.open(ICI / "sorties" / "R3hcmonde2" / "maitres" / "base" / "mnt_maitre.tif") as fi:
        zc = fi.read(1)[::-1].astype(float)
    eau = np.isfinite(graver([(g, 1) for g, _ in jeu_derives()[1]], fill=np.nan, dtype="float64"))
    k = np.argmax(np.where(eau, zc - ZH, -np.inf))
    print(f"R3hcmonde2 : mailles de 25 m en eau à la carte au-dessus de la PM95 : {(eau & (zc > PM)).sum() * HA:.1f} ha ; la plus "
          f"haute {zc.flat[k]:.1f} m (H = {zc.flat[k] - ZH.flat[k]:.1f} m) vers {X.flat[k]:.0f} / {Y.flat[k]:.0f}, dans un contour : {EXCLUS.flat[k]}")

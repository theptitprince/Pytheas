# ETDEL © 2026 — étude du raccord : la toile T1 (monde seul retouché) et T1b (T1 bornée au plancher de la carte de la base).
# Bande hors des données fines (jamais dans un contour ni dans un MNT de maître, donc aucun DRGARE), le long de leur limite :
# en chaque nœud de 15 ou de 13 tiré de la base, z = base + w × marche, marche = (MNT fin − base) au bord, au point du bord le
# plus proche ; w = 1 − d / L, L = max(LMIN, |marche| / pente). Fonction de la position seule. Bords en eau seulement.
from commun import *

livre = mosaiques_livrees()
jeux = [preparer_jeu(jeu_derives()), preparer_jeu(jeu_cellule())]
X0, Y0 = S["boite"]
F5 = S["f5"]
BOITES = shapely.union_all([shapely.box(*b) for _, b in S["mnt"].values()])
assert all(BOITES.contains(p) for _, _, p, _ in S["drague"]), "DRGARE hors des MNT fins"
E = BOITES.boundary
PM5 = S["pm95"]
LMIN = 50.0   # m : deux mailles de 25 m de la base (consigne d'ETDEL : une ou deux)

# --- points du bord tous les 5 m (milieux des côtés des mailles de F5) : MNT fin juste dedans, base au même lieu
s = np.arange(2.5, E.length, 5.0)
P = shapely.get_coordinates(shapely.line_interpolate_point(E, s))
dedans = np.zeros(P.shape)
for dx, dy in ((2.5, 0), (-2.5, 0), (0, 2.5), (0, -2.5)):
    ok = shapely.contains_xy(BOITES, P[:, 0] + dx, P[:, 1] + dy) & ~shapely.contains_xy(BOITES, P[:, 0] - dx, P[:, 1] - dy)
    dedans[ok] = (dx, dy)
assert (np.abs(dedans).sum(axis=1) > 0).mean() > 0.99
Q = P + dedans
ci, li = np.floor((Q[:, 0] - X0) / 5).astype(int), np.floor((Q[:, 1] - Y0) / 5).astype(int)
fin = F5[li, ci].astype(float)
bas = grilles._base(S, 5, np.floor(Q[:, 0] / 5).astype(int), np.floor(Q[:, 1] / 5).astype(int)).astype(float)
MARCHE = fin - bas
EAU = (fin <= PM5) & (bas <= PM5) & np.isfinite(MARCHE)
print(f"bord des données fines : {E.length / 1000:.1f} km, en eau des deux côtés {EAU.sum() * 5 / 1000:.1f} km ; "
      f"|marche| en eau p50 {np.median(np.abs(MARCHE[EAU])):.2f}, p90 {np.percentile(np.abs(MARCHE[EAU]), 90):.2f}, "
      f"max {np.abs(MARCHE[EAU]).max():.2f} m")
ARBRE = shapely.STRtree(shapely.points(P[EAU]))
M_EAU = MARCHE[EAU]

# --- pentes des fonds de la base elle-même, en eau, hors des MNT fins, à moins de 2 km de leur bord (ESTIME : percentiles)
gy, gx = np.gradient(ALTB, 25.0)
pente = np.hypot(gx, gy)
pres = (ALTB <= PM) & ~shapely.contains_xy(BOITES, X, Y) & (
    shapely.distance(shapely.points(X.ravel(), Y.ravel()), E).reshape(X.shape) < 2000)
PENTES = {f"p{q}": float(np.percentile(pente[pres], q)) for q in (50, 75, 90)}
print("pentes des fonds de la base près du bord (ESTIME, percentiles) :", {k: f"{v * 100:.2f} %" for k, v in PENTES.items()})
PLANCHER = plancher(jeux[0]["carte"])


def corriger(mos, pente_, borne=False, plancher_=None):
    """Nœuds de 15 et de 13 hors des MNT fins : base + w × marche ; borne : jamais au-dessus du plancher de la carte
    (`plancher_`, par défaut celui de la carte de la base d'aujourd'hui)."""
    plancher_ = PLANCHER if plancher_ is None else plancher_
    L = np.maximum(LMIN, np.abs(M_EAU) / pente_)
    out, info = dict(mos), {}
    for z in (15, 13):
        I0, J0, a = mos[z][:3]
        p = PAS[z]
        jj, ii = np.nonzero(np.isfinite(a))
        xc, yc = (ii + I0 + 0.5) * p, (jj + J0 + 0.5) * p
        loin = ~shapely.contains_xy(BOITES, xc, yc)
        jj, ii, xc, yc = jj[loin], ii[loin], xc[loin], yc[loin]
        k, d = ARBRE.query_nearest(shapely.points(xc, yc), return_distance=True, all_matches=False)
        assert (k[0] == np.arange(len(xc))).all()
        w = np.clip(1 - d / L[k[1]], 0, 1)
        t_ = w > 0
        a2 = a.copy()
        v = a[jj[t_], ii[t_]].astype(float) + w[t_] * M_EAU[k[1][t_]]
        n_borne, de = 0, 0.0
        if borne:
            l_, c_ = indices(xc[t_], yc[t_])
            b = plancher_[l_, c_]
            sur = v > b
            n_borne, de = int(sur.sum()), float((v - b)[sur].max(initial=0))
            v = np.minimum(v, b)
        a2[jj[t_], ii[t_]] = v.astype(np.float32)
        out[z] = (I0, J0, a2, p)
        info[z] = {"noeuds": int(t_.sum()), "ha": t_.sum() * p * p / 1e4, "bornes": n_borne, "de": de,
                   "base": a[jj[t_], ii[t_]].astype(float), "toile": v, "xy": (xc[t_], yc[t_])}
    return out, info, L


def marche_bord(mos, z):
    """|Δ| aux côtés du niveau z en eau qui traversent le bord des données fines."""
    I0, J0, g = mos[z][:3]
    p = PAS[z]
    ll, cc = np.mgrid[0:g.shape[0], 0:g.shape[1]]
    dans = shapely.contains_xy(BOITES, (cc + I0 + 0.5) * p, (ll + J0 + 0.5) * p)
    eau = (g <= PM5) & np.isfinite(g)
    r = []
    for a, b in (((slice(None), slice(None, -1)), (slice(None), slice(1, None))),
                 ((slice(None, -1), slice(None)), (slice(1, None), slice(None)))):
        m = eau[a] & eau[b] & (dans[a] != dans[b])
        r.append(np.abs(g[a][m].astype(float) - g[b][m]))
    return np.concatenate(r)


def dire_marche(mos):
    for z in (15, 13):
        r = marche_bord(mos, z)
        print(f"  marche au bord, niveau {z} : {r.size} côtés, p50 {np.median(r):.2f}, max {r.max():.2f} m, > 1 m {(r > 1).sum()}")


def tuiles_changees(mos):
    tu = {}
    for z in (15, 13):
        I0, J0, a = livre[z][:3]
        b = mos[z][2]
        ch = 0
        for x, y in TUILES[z]:
            _, i0, j0, C, R_, *_ = grilles.rectangle(z, x, y)
            ch += not np.array_equal(a[j0 - J0:j0 - J0 + R_, i0 - I0:i0 - I0 + C],
                                     b[j0 - J0:j0 - J0 + R_, i0 - I0:i0 - I0 + C], equal_nan=True)
        tu[z] = ch
    return tu


# taches découvrantes de la base (ZH < base ≤ PM95, mailles de 25 m, 4-connexité), pour compter celles que la toile touche
_dec = (ALTB > ZH) & (ALTB <= PM)
BANCS = shapely.STRtree([shapely.geometry.shape(g) for g, v in rasterio.features.shapes(
    _dec[::-1].astype("uint8"), mask=_dec[::-1], transform=TRANSFORM, connectivity=4) if v == 1])


def realisme_toile(info, borne):
    for z in (15, 13):
        i = info[z]
        d = i["toile"] - i["base"]
        zh = surface("ZH", *i["xy"]).astype(float)
        dec_b, dec_t = (i["base"] > zh) & (i["base"] <= PM5), (i["toile"] > zh) & (i["toile"] <= PM5)
        ch = dec_b != dec_t
        touches = len(np.unique(BANCS.query(shapely.points(i["xy"][0][ch], i["xy"][1][ch]), predicate="intersects")[1]))             if ch.any() else 0
        print(f"  niveau {z} : {i['noeuds']} nœuds dans la toile ({i['ha']:.0f} ha) ; face à la base : plus profond > 1 m "
              f"{(d < -1).sum() * PAS[z] ** 2 / 1e4:.1f} ha, moins profond > 1 m {(d > 1).sum() * PAS[z] ** 2 / 1e4:.1f} ha"
              f" ; découvrants de la base perdus {(dec_b & ~dec_t).sum() * PAS[z] ** 2 / 1e4:.1f} ha, gagnés "
              f"{(dec_t & ~dec_b).sum() * PAS[z] ** 2 / 1e4:.1f} ha, taches découvrantes de la base touchées {touches} sur "
              f"{len(BANCS.geometries)}" + (f" ; bornés au plancher {i['bornes']}, de {i['de']:.2f} m au plus" if borne else ""))


if __name__ == "__main__":
  print("=== A (aujourd'hui)")
  dire_marche(livre)
  for nom_p, pente_ in PENTES.items():
      for borne in (False, True):
          mos, info, L = corriger(livre, pente_, borne)
          print(f"=== T1{'b' if borne else ''}, pente {nom_p} ({pente_ * 100:.2f} %) : L p10 {np.percentile(L, 10):.0f}, "
                f"p50 {np.median(L):.0f}, p90 {np.percentile(L, 90):.0f}, max {L.max():.0f} m ; L = LMIN sur "
                f"{(L == LMIN).mean() * 100:.0f} % du bord en eau")
          for lecture in ("maille", "moteur"):
              alt, niv = lire(mos, lecture)
              for j in jeux:
                  print(f"  {lecture}/{j['nom']} : {resume(controle(j, alt, niv))}")
          dire_marche(mos)
          realisme_toile(info, borne)
          # étendue de la toile hors des niveaux 15 et 13 (fonds_25 y répond : la toile y manque)
          bx = BOITES.buffer(L.max()).bounds
          gx_, gy_ = np.meshgrid(np.arange(bx[0] + 5, bx[2], 10.0), np.arange(bx[1] + 5, bx[3], 10.0))
          gx_, gy_ = gx_.ravel(), gy_.ravel()
          hors = ~shapely.contains_xy(BOITES, gx_, gy_)
          gx_, gy_ = gx_[hors], gy_[hors]
          k, d = ARBRE.query_nearest(shapely.points(gx_, gy_), return_distance=True, all_matches=False)
          dans_t = d < L[k[1]]
          _, niv = lire_maille({z: livre[z] for z in (15, 13)}, gx_[dans_t], gy_[dans_t])
          print(f"  toile hors des niveaux 15 et 13 (fonds_25 y répond) : {(niv == 0).sum() / 100:.0f} ha sur {dans_t.sum() / 100:.0f} ha")
          print(f"  tuiles dont la grille (et terrain.glb) change : {tuiles_changees(mos)}")
  t("fin")

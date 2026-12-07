# ETDEL © 2026 — contrôle de la chaîne de marée (ajustement, format, évaluation) sur une marée synthétique
"""Critère de sortie du socle (docs/30_monde.md, § 7.13.1) : marée en boucle sans saut, coefficient interpolé.

    python -m outils.monde_socle.maree_controle

Aucune donnée réelle : deux journées synthétiques aux amplitudes connues, sur la grille du produit Copernicus Marine,
passent par la chaîne de maree_ajuster (tout sauf la lecture du NetCDF) puis par maree/evaluation.py, dans un dossier
temporaire. Toutes les valeurs de la marée synthétique sont arbitraires, choisies pour le contrôle.
"""

import tempfile
import tomllib
from pathlib import Path

import numpy as np
from pytheas.commun import geo
from rasterio.transform import from_origin

from maree import evaluation
from outils.chemins import CONFIG
from outils.monde_socle import maree_ajuster as aj
from outils.monde_socle.maree_telecharger import DUREE, FICHE, PAS_TEMPS, PERIODE

DLON, DLAT = 1 / 33, 1 / 74        # pas du produit (manuel du produit, issue 3.0, § 2.a)
JOURS = {"ME": 46.5, "VE": 94.5}   # coefficients donnés aux deux journées synthétiques, hors de 45 et 95 comme les vraies
PORT = (49.48, 0.11)               # port synthétique à tenue du plein, à l'emplacement du Havre
TOLERANCE = 2e-3                   # ESTIME : m et m/s ; l'erreur de la chaîne (deux interpolations bilinéaires, float32) reste en dessous


def verite(lat, lon, e, echelle, retard):
    """Amplitudes complexes synthétiques [3 grandeurs, len(K) termes] : onde qui remonte la Manche, harmoniques croissant vers l'Est."""
    s, n = (lon - e["ouest"]) / (e["est"] - e["ouest"]), (lat - e["sud"]) / (e["nord"] - e["sud"])
    f = s / ((PORT[1] - e["ouest"]) / (e["est"] - e["ouest"]))  # 1 au port : sommet de la courbe de hauteur aplati au mieux
    onde = np.exp(-1j * (retard + 2.5 * s + 0.4 * n))
    h1 = echelle * (2.0 + 1.5 * s) * onde
    h = [h1, -0.4 * f * h1 * onde, f / 15 * h1 * onde**2]
    u1, v1 = echelle * (1.0 + 0.5 * n) * onde * np.exp(-0.8j), echelle * 0.4 * (1.2 - s) * onde * np.exp(0.5j)
    a = [h, [u1, 0.10 * u1 * onde, 0.03 * u1 * onde**2], [v1, 0.08 * v1 * onde, 0.02 * v1 * onde**2]]
    # Rangs au-delà du troisième : décroissants, pour que chaque terme de K soit éprouvé ; nuls en hauteur au port, dont le plein reste aplati.
    return np.array([[*g[:len(aj.K)], *(0.02 / (k - 2) * p * g[0] * onde ** (k - 1) for k in aj.K[3:])] for g, p in zip(a, (1 - f, 1, 1))])


def courbe(a, tau):
    """Σ_k Re(A_k·exp(i·k·ω·τ)) pour des amplitudes [..., len(K), points] et des instants tau → [..., instants, points]."""
    return np.einsum("...kp,kt->...tp", a, np.exp(1j * aj.OMEGA * np.outer(aj.K, tau))).real


def tenue(h, pas_s):
    """Durée (s) pendant laquelle la hauteur reste à moins de 10 cm de la pleine mer."""
    return np.count_nonzero(h > h.max() - 0.10) * pas_s


def main() -> None:
    region = tomllib.loads((CONFIG / "region_manche.toml").read_text(encoding="utf-8"))
    reference = tomllib.loads(FICHE.read_text(encoding="utf-8"))["reference"]
    e, g = region["emprise"], aj.grille(region)
    t = np.arange(0.0, DUREE, PAS_TEMPS)

    # 1. L'ajustement retrouve des amplitudes connues, malgré un niveau moyen et une pente ; un point à terre reste seul NaN.
    alea = np.random.default_rng(1)
    a_vrai = alea.normal(size=(len(aj.K), 4, 5)) + 1j * alea.normal(size=(len(aj.K), 4, 5))
    serie = 0.3 + 0.05 * t[:, None, None] / 86400 + courbe(a_vrai.reshape(len(aj.K), -1), t).reshape(len(t), 4, 5)
    serie[:, 2, 3] = np.nan
    a, pente, residu = aj.ajuster(t, serie)
    mer = np.isfinite(a[0])
    assert mer.sum() == 19 and not mer[2, 3]
    ecart = np.abs(a - a_vrai)[:, mer].max()
    assert ecart < 1e-9 and np.abs(pente[mer] - 0.05).max() < 1e-9 and residu[mer].max() < 1e-9
    print(f"1. ajustement : amplitudes connues retrouvées à {ecart:.1e} près, pente et niveau moyen écartés, terre isolée")
    # Une onde diurne de 10 cm, à la période de K1 (23,93 h) et à toute phase, fausse peu les harmoniques.
    fuite = max(np.abs(aj.ajuster(t, 0.10 * np.cos(2 * np.pi / (23.93 * 3600) * t + phase))[0]).max() for phase in np.arange(0, 6.3, 0.3))
    assert fuite < 0.005
    print(f"   onde diurne de 10 cm (période de K1) : {fuite * 1000:.1f} mm au plus reportés sur une amplitude")

    # 2. Chaîne complète : deux journées synthétiques sur la grille du produit, terre au Sud-Est, île au large.
    lon = e["ouest"] + DLON * (np.arange(int((e["est"] - e["ouest"]) / DLON)) + 0.5)
    lat = e["nord"] - DLAT * (np.arange(int((e["nord"] - e["sud"]) / DLAT)) + 0.5)
    lon2, lat2 = np.meshgrid(lon, lat)
    terre = ((lon2 > 0.5) & (lat2 < 49.3)) | ((np.abs(lon2 + 2.0) < 0.1) & (np.abs(lat2 - 50.0) < 0.05))
    transformation = from_origin(e["ouest"], e["nord"], DLON, DLAT)
    verites = {"ME": lambda la, lo: verite(la, lo, e, 0.5, 1.0), "VE": lambda la, lo: verite(la, lo, e, 1.0, 0.7)}
    journees, t_pm = {}, {}
    for regime, v in verites.items():
        champs = courbe(v(lat2, lon2).reshape(3, len(aj.K), -1), t).reshape(3, len(t), *lon2.shape)
        champs += np.array([0.3, 0.1, -0.05])[:, None, None, None] + 0.04 * t[None, :, None, None] / 86400
        champs[:, :, terre] = np.nan
        amplitudes, t_pm[regime], _, residus = aj.scenario(t, *champs, transformation, g, reference)
        assert np.isfinite(amplitudes).all() and np.nanmax(residus[0]) < 1e-9
        journees[regime] = (amplitudes, JOURS[regime])
    with tempfile.TemporaryDirectory() as tmp:
        aj.produire(Path(tmp), g, journees, {"port": reference["port"]})
        sc = evaluation.charger(tmp)
        zh, pm95 = (np.fromfile(Path(tmp) / f"{nom}.f32", dtype="<f4").reshape(g["ny"], g["nx"]) for nom in ("ZH", "PM95"))
    assert sc["coefficients"] == (45.0, 95.0) and sc["amplitudes"].shape == (2, 3, len(aj.K), g["ny"], g["nx"]) and sc["harmoniques"] == aj.K.tolist()

    def evaluer(x, y, tau, coefficient):
        return np.array([evaluation.maree(sc, x, y, s, coefficient) for s in tau])  # [instants, 3, points]

    # Points de contrôle en pleine mer, loin de la terre synthétique. Le courant attendu est porté dans les axes de la
    # grille par l'image du méridien (Nord vrai), sans passer par la convergence qu'emploie l'ajustement.
    la, lo = alea.uniform(49.6, 51.0, 300), alea.uniform(-6.0, 2.0, 300)
    x, y = geo.geo_vers_monde(la, lo)
    nord = np.subtract(geo.geo_vers_monde(la + 0.01, lo), (x, y))
    nord /= np.hypot(*nord)
    tau = np.arange(0.0, PERIODE, 300.0)
    for regime, v in verites.items():
        h, est, vers_nord = courbe(v(la, lo), tau + t_pm[regime])
        attendu = np.stack([h, est * nord[1] + vers_nord * nord[0], vers_nord * nord[1] - est * nord[0]], axis=1)
        ecart = np.abs(evaluer(x, y, tau, JOURS[regime]) - attendu).max(axis=(0, 2))
        assert ecart.max() < TOLERANCE, ecart
        print(f"2. chaîne {regime} (journée de coefficient {JOURS[regime]:g}) : hauteur à {ecart[0] * 1000:.2f} mm, courant dans les axes de la grille à {ecart[1:].max() * 1000:.2f} mm/s près, sur 300 points et un cycle")
    assert np.degrees(np.arctan2(nord[0], nord[1])).min() < -2 and np.degrees(np.arctan2(nord[0], nord[1])).max() > 2  # la rotation est bien éprouvée

    # 3. Boucle de 12 h 25 sans saut au raccord : même valeur un cycle plus tard, et rien ne casse de part et d'autre.
    raccord = np.abs(evaluer(x, y, [0.0, 3600.0, PERIODE - 0.5], 95.0) - evaluer(x, y, [PERIODE, 3600.0 + 7 * PERIODE, -0.5], 95.0)).max()
    saut = np.abs(evaluer(x, y, [PERIODE + 0.5], 95.0) - evaluer(x, y, [PERIODE - 0.5], 95.0)).max()
    pente_max = np.abs(np.diff(evaluer(x, y, np.arange(0.0, PERIODE, 1.0), 95.0), axis=0)).max()
    assert raccord < 1e-9 and saut <= 1.01 * pente_max
    print(f"3. boucle : écart d'un cycle au suivant {raccord:.1e} ; variation sur la seconde du raccord {saut * 1000:.3f} mm ou mm/s, pas plus qu'ailleurs dans le cycle ({pente_max * 1000:.3f})")

    # 4. Coefficient interpolé, linéaire et continu de 20 à 120 ; refusé au-delà.
    coefficients = np.arange(20.0, 120.5, 0.5)
    valeurs = np.array([evaluer(x, y, [5000.0], c)[0] for c in coefficients])
    courbure = np.abs(np.diff(valeurs, n=2, axis=0)).max()
    assert courbure < 1e-9 and np.abs(np.diff(valeurs, axis=0)).max() < 0.05
    milieu = np.abs(evaluer(x, y, tau, 70.5) - (evaluer(x, y, tau, 46.5) + evaluer(x, y, tau, 94.5)) / 2).max()
    assert milieu < 1e-9
    for hors in (19.9, 120.1):
        try:
            evaluation.maree(sc, x, y, 0.0, hors)
        except ValueError:
            continue
        raise AssertionError(f"coefficient {hors} accepté")
    print(f"4. coefficient : linéaire de 20 à 120 (courbure {courbure:.1e}), 5 cm ou cm/s au plus par demi-point ; 70,5 = moyenne de 46,5 et 94,5 ; hors bornes refusé")

    # 5. Heure-marée 0 = PM du port de référence, à tout coefficient.
    xr, yr = geo.geo_vers_monde(reference["latitude"], reference["longitude"])
    heures = np.concatenate([np.arange(-120.0, 121.0), np.arange(0.0, PERIODE, 60.0)])  # à la seconde autour de 0, à la minute ailleurs
    for c in (20.0, 45.0, 70.0, 95.0, 120.0):
        heure = heures[np.argmax(evaluer(xr, yr, heures, c)[:, 0])]
        assert abs(heure) <= 1.0, (c, heure)
    print(f"5. heure-marée : PM de {reference['port']} à 0 s (à 1 s près) pour les coefficients 20, 45, 70, 95 et 120")

    # 6. Tenue du plein : portée par les harmoniques, elle ressort de l'évaluation comme dans la marée synthétique.
    xp, yp = geo.geo_vers_monde(*PORT)
    dizaine = np.arange(0.0, PERIODE, 10.0)
    h = evaluer(xp, yp, dizaine, 94.5)[:, 0]
    h_vraie = courbe(verites["VE"](*PORT)[0][:, None], dizaine + t_pm["VE"])[:, 0]
    seule = courbe(verites["VE"](*PORT)[0][:, None] * (aj.K == 1)[:, None], dizaine)[:, 0]
    assert np.abs(h - h_vraie).max() < TOLERANCE and abs(tenue(h, 10.0) - tenue(h_vraie, 10.0)) <= 120
    assert tenue(h, 10.0) > 2 * tenue(seule, 10.0)
    print(f"6. tenue du plein au port synthétique : {tenue(h, 10.0) / 60:.0f} min à moins de 10 cm de la PM ({tenue(h_vraie, 10.0) / 60:.0f} dans la marée synthétique, {tenue(seule, 10.0) / 60:.0f} avec la fondamentale seule)")

    # 7. Surfaces dérivées : ZH = BM du coefficient 120, PM95 = PM du coefficient 95, telles que l'évaluation les donne.
    k = (alea.integers(0, g["ny"], 40), alea.integers(0, g["nx"], 40))
    xn, yn = g["x0"] + g["pas"] * k[1], g["y0"] + g["pas"] * k[0]
    minute = np.arange(0.0, PERIODE, 60.0)
    h120, h95 = evaluer(xn, yn, minute, 120.0)[:, 0], evaluer(xn, yn, minute, 95.0)[:, 0]
    assert np.abs(zh[k] - h120.min(axis=0)).max() < 1e-5 and np.abs(pm95[k] - h95.max(axis=0)).max() < 1e-5
    assert np.isfinite(zh).all() and np.isfinite(pm95).all() and (zh < 0).all() and (pm95 > 0).all()
    assert (zh[k] < h95.min(axis=0)).all()
    print(f"7. surfaces : ZH de {zh.min():.2f} à {zh.max():.2f} m, PM95 de {pm95.min():+.2f} à {pm95.max():+.2f} m par rapport au niveau moyen ; ZH sous la BM du coefficient 95 ; aucun trou, terre comprise")
    print(f"contrôle de la marée synthétique conforme ; grille {g['nx']} × {g['ny']} au pas de {g['pas']:g} m, {len(aj.K)} termes, {sc['amplitudes'].nbytes / 2e6:.1f} Mo par scénario")


if __name__ == "__main__":
    main()

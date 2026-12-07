# ETDEL © 2026 — contrôle du module géo de Pytheas (Lambert Manche) contre PROJ, dans les deux sens
"""Critère de sortie du socle (docs/30_monde.md, § 7.13.1) : conversions géographiques testées dans les deux sens.

    python -m outils.monde_socle.verifier_geo

Compare `pytheas.commun.geo` (numpy pur, celui du serveur) à PROJ (pyproj) sur une grille de l'emprise de la région,
avec la définition PROJ de `config/region_manche.toml` : une divergence de paramètres entre les deux se voit ici.
"""

import tomllib

import numpy as np
import pyproj
from pytheas.commun import geo

from outils.chemins import CONFIG

TOLERANCE_M = 1e-6      # ESTIME : mille fois sous le centimètre de COMF (§ 7.3.5), très au-dessus du bruit d'arrondi
TOLERANCE_DEG = 1e-11   # ESTIME : 1e-11° ≈ 1 µm au sol


def main() -> None:
    region = tomllib.loads((CONFIG / "region_manche.toml").read_text(encoding="utf-8"))
    proj = pyproj.Proj(region["projection"]["proj"])
    e = region["emprise"]
    lon, lat = np.meshgrid(np.linspace(e["ouest"], e["est"], 92), np.linspace(e["sud"], e["nord"], 31))

    x_ref, y_ref = proj(lon, lat)
    x, y = geo.geo_vers_monde(lat, lon)
    ecart_direct = float(np.max(np.hypot(x - x_ref, y - y_ref)))
    assert ecart_direct < TOLERANCE_M, f"direct : {ecart_direct} m"
    assert x.min() > 0 and y.min() > 0, "coordonnées négatives dans l'emprise (§ 7.3.1)"

    lon_ref, lat_ref = proj(x_ref, y_ref, inverse=True)
    lat2, lon2 = geo.monde_vers_geo(x_ref, y_ref)
    ecart_inverse = float(max(np.max(np.abs(lat2 - lat_ref)), np.max(np.abs(lon2 - lon_ref))))
    assert ecart_inverse < TOLERANCE_DEG, f"inverse : {ecart_inverse}°"

    # Convergence : même valeur que PROJ, et signe de la convention (γ > 0 à l'Est du méridien 1°20' O, § 4.7).
    gamma_ref = proj.get_factors(lon, lat).meridian_convergence
    gamma = geo.convergence(x_ref, y_ref)
    ecart_gamma = float(np.max(np.abs(gamma - gamma_ref)))
    assert ecart_gamma < 1e-9, f"convergence : {ecart_gamma}°"
    # Valeurs attendues : docs/00_cadre.md, § 4.7 (Le Havre +1,1°, Scilly −3,9° au bord Ouest de l'emprise, Dunkerque +2,8°), à 0,1° près.
    for nom, la, lo, attendu in (("Le Havre", 49.49, 0.11, 1.1), ("Scilly", 49.92, e["ouest"], -3.9), ("Dunkerque", 51.05, 2.37, 2.8)):
        g = geo.convergence(*geo.geo_vers_monde(la, lo))
        assert abs(g - attendu) < 0.1, f"convergence {nom} : {g:+.2f}°, attendu {attendu:+.1f}°"

    # Altération linéaire : 0,03 % au plus sur l'emprise (§ 7.3.1).
    alteration = float(np.max(np.abs(proj.get_factors(lon, lat).meridional_scale - 1.0)))
    print(f"direct {ecart_direct:.2e} m | inverse {ecart_inverse:.2e}° | convergence {ecart_gamma:.2e}° | "
          f"altération max {alteration * 100:.3f} % | x {x.min() / 1000:.0f}–{x.max() / 1000:.0f} km, y {y.min() / 1000:.0f}–{y.max() / 1000:.0f} km")
    assert alteration < 3.5e-4, f"altération {alteration * 100:.3f} % : au-delà de 0,03 % (§ 7.3.1)"
    print("module géo conforme à PROJ dans les deux sens")


if __name__ == "__main__":
    main()

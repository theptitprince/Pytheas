# ETDEL © 2026 — essai du chenal balisé au fond publié (base_fonds.fonds_chenaux, § 7.10.5)
"""python -m outils.monde_socle.essai_chenaux : la bande du chenal est approfondie au publié, une fosse plus profonde est
gardée, la terre n'est pas touchée, et une fiche sans [[fonds.chenaux]] rend le fond aux mêmes octets."""

import numpy as np

from outils.monde_s57.fonds import Grille
from outils.monde_socle.base_fonds import fonds_chenaux
from pytheas.commun import geo

if __name__ == "__main__":
    x0, y0 = 500000.0, 600000.0
    fiche = {"emprise": {"x_min": x0, "y_min": y0, "x_max": x0 + 500, "y_max": y0 + 500}, "mnt": {"pas_m": 25}}
    grille = Grille(fiche)
    zh = np.full(grille.forme, -2.5, "float32")
    z = np.full(grille.forme, -1.0, "float32")   # fond mesuré à ZH + 1,5 m : fermé à la BM
    terre = np.zeros(grille.forme, bool)
    terre[:, :4] = True                           # quatre colonnes de terre à l'Ouest
    z[10, 10] = -9.0                              # fosse plus profonde que le publié, sur l'axe
    lat, lon = geo.monde_vers_geo(np.array([x0 - 100, x0 + 500]), np.array([y0 + 237.5, y0 + 237.5]))
    chenal = {"nom": "essai", "axe": [[lon[0], lat[0]], [lon[1], lat[1]]], "largeur": 30.0, "profondeur": 3.0, "source": "essai"}
    avant = z.copy()
    apres, approfondi = fonds_chenaux(fiche | {"fonds": {"chenaux": [chenal]}}, grille, z, terre, zh)
    assert approfondi[10, 5:].sum() == 14 and not approfondi[10, :4].any(), approfondi[10]   # la rangée de l'axe, hors terre
    assert np.allclose(apres[10, 4:10], -5.5) and np.allclose(apres[10, 11:], -5.5), apres[10]   # ZH − 3,0 m
    assert apres[10, 10] == -9.0 and (apres[10, :4] == -1.0).all()   # fosse gardée, terre non touchée
    assert np.array_equal(apres[np.r_[0:9, 12:20]], avant[np.r_[0:9, 12:20]])   # hors de la bande : rien
    sans, rien = fonds_chenaux(fiche, grille, avant, terre, zh)
    assert sans.tobytes() == avant.tobytes() and not rien.any()   # fiche sans la clé : mêmes octets
    print("essai_chenaux : ok")

# ETDEL © 2026 — test du comblage du fond de secours sur ses pixels (python -m outils.monde_socle.test_base_fonds)
import numpy as np

from outils.monde_socle.base_fonds import RAYON_SECOURS, combler_pixels


def test_independant_de_l_etendue():
    """Deux extraits du même fond (rectangles de deux fenêtres voisines) comblent au bit de même, à plus d'un rayon de
    leur bord : la classe I (comblé de couture dépendant du rectangle) ne peut plus naître."""
    rng = np.random.default_rng(1)
    fond = np.cumsum(np.cumsum(rng.normal(size=(300, 400)), 0), 1).astype("float32")
    fond[rng.random(fond.shape) < 0.3] = np.nan
    fond[100:180, 50:300] = np.nan   # falaise et terre : trou plus large que le rayon, en partie laissé nan
    tout = combler_pixels(fond)
    r = RAYON_SECOURS + 2
    for l0, l1, c0, c1 in ((40, 260, 30, 330), (90, 200, 0, 250), (0, 300, 120, 400)):
        extrait = combler_pixels(fond[l0:l1, c0:c1])[r:-r, r:-r]
        attendu = tout[l0 + r:l1 - r, c0 + r:c1 - r]
        assert np.array_equal(extrait, attendu, equal_nan=True), (l0, l1, c0, c1)
    assert np.isnan(tout[140, 200]) and np.isfinite(tout[105, 200])   # au-delà du rayon : laissé à la maille
    connu = np.isfinite(fond)
    assert np.array_equal(tout[connu], fond[connu])   # pixels connus inchangés


if __name__ == "__main__":
    test_independant_de_l_etendue()
    print("comblage du fond de secours : 1 essai passé")

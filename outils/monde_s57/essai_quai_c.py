# ETDEL © 2026 — essai de la lecture étroite de la face de quai (fonds.devant_quais, décision d'ETDEL du 28/11/2026)
"""python -m outils.monde_s57.essai_quai_c : un nœud lu à terre devant une face passe à la cote du pied, un nœud derrière
la face ne bouge pas, et sans face le MNT reste aux mêmes octets."""

from types import SimpleNamespace

import numpy as np
import shapely

from outils.monde_s57.fonds import Grille, devant_quais

if __name__ == "__main__":
    x0, y0, pm95 = 500000.0, 600000.0, 4.0
    grille = Grille({"emprise": {"x_min": x0, "y_min": y0, "x_max": x0 + 100, "y_max": y0 + 100}, "mnt": {"pas_m": 5}})
    # Terre du maître à l'Ouest de la face x0 + 44 ; la grille la lit jusqu'au nœud x0 + 47,5, devant la face.
    z = np.where(grille.X < x0 + 50, 5.0, -9.0).astype("float32")
    z[:, 10] = -8.0                               # colonne x0 + 52,5 : seule eau voisine du nœud de devant
    z[0, 9] = pm95                                # nœud ramené à la PM95 : sec pour la grille, il passe aussi
    face = shapely.LineString([(x0 + 44, y0 - 10), (x0 + 44, y0 + 110)])
    milieux = SimpleNamespace(quais=[{"geometry": face}], solide_quais=shapely.box(x0 - 100, y0 - 100, x0 + 44, y0 + 200))
    avant = z.copy()
    change = devant_quais(grille, milieux, z, pm95)
    assert change[:, 9].all() and change.sum() == grille.forme[0], change.sum()   # colonne x0 + 47,5, devant la face
    assert (z[:, 9] == -8.0).all(), z[:, 9]       # au pied : la plus profonde des mailles d'eau voisines
    assert np.array_equal(z[:, :9], avant[:, :9])  # x0 + 42,5 (derrière la face, dans le carré coupé) et au-delà : rien
    assert np.array_equal(z[:, 10:], avant[:, 10:])
    sans = SimpleNamespace(quais=[], solide_quais=milieux.solide_quais)
    assert not devant_quais(grille, sans, avant.copy(), pm95).any()
    print("essai_quai_c : ok")

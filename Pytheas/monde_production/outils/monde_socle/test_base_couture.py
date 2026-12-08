# ETDEL © 2026 — test de base_couture.terre_sur_bord (python -m outils.monde_socle.test_base_couture)
# Géométries de synthèse, sans maître : le morceau mince de base_poole/base_southampton (28 239 m du bord).
import numpy as np
import shapely

from outils.monde_socle.base_couture import de_part_et_d_autre, terre_sur_bord


def test_morceau_mince():
    bord = shapely.LineString([(0, 0), (100, 0)])
    a, b = shapely.box(0, 0, 100, 50), shapely.box(0, -50, 100, 0)   # a au nord du bord, b au sud
    morceau = shapely.Polygon([(40, 0.002), (41.65, 0.002), (40.8, 0.322)])   # 1,65 m, 0,32 m de profondeur, à 2 mm du bord
    terre_b = shapely.box(30, -50, 50, 0)
    s = np.array([40.8, 45.0, 60.0])
    assert terre_sur_bord(bord, morceau, s).tolist() == [True, False, False]
    assert terre_sur_bord(bord, terre_b, s).tolist() == [True, True, False]   # 45 m : terre face à de l'eau, discordance
    assert not shapely.contains(morceau, de_part_et_d_autre(bord, a, s)[0][0])   # la sonde à DECALAGE le manquait
    assert not terre_sur_bord(bord, shapely.box(30, 0.03, 50, 10), s).any()   # terre à 3 cm du bord : hors du bord


test_morceau_mince(); print("ok")

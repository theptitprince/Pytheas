# ETDEL © 2026 — monde 3D : essai de la règle du sol d'un bâtiment au bord de l'eau (bati.plus_bas_a_terre)
"""Essai : `python -m outils.monde_3d.essai_bati_eau` (depuis la racine de Monde, PYTHONPATH=.)."""
import numpy as np

from outils.monde_3d.bati import plus_bas_a_terre

terre20 = np.r_[np.full(80, 2.0), 1.5, np.full(19, -6.0)]   # 20 % du pied en eau : posé sur la terre (1,5 m NM)
assert plus_bas_a_terre(terre20) == 1.5, plus_bas_a_terre(terre20)
eau99 = np.r_[np.full(99, -6.0), 3.0]                       # 99 % en eau : le fond garde le bâtiment
assert plus_bas_a_terre(eau99) == -6.0
assert plus_bas_a_terre(np.r_[np.full(50, 2.0), np.full(50, -4.0)]) == 2.0   # 50 % pile : encore à terre
assert plus_bas_a_terre(np.full(10, -3.0)) == -3.0                            # tout en eau
assert plus_bas_a_terre(np.full(10, 2.5)) == 2.5                              # tout à terre : inchangé
print("essai_bati_eau : ok")

# ETDEL © 2026 — test de la classe des nœuds abaissés au bord d'une emprise cotée (python -m outils.monde_recette.test_classe_a)
import numpy as np
import shapely

from outils.monde_recette.recette import TOL, ecart_dragage, juger_emprise

QUAI = shapely.box(0.0, 0.0, 20.0, 20.0)   # emprise cotée à 6 m
X, Y = np.array([1.0, 3.0, 10.0, 15.0]), np.full(4, 10.0)   # à 1 m, 3 m, 10 m et 5 m du bord


def juger(cote, abaisse):
    garde, admis = juger_emprise(np.array(cote), np.array(abaisse), X, Y, QUAI, 6.0)
    return ecart_dragage(garde, 6.0, False)[0] <= TOL, admis


def test_un_metre_admis():
    ok, admis = juger([-10.0, 6.0, 6.0, 6.0], [True, False, False, False])
    assert ok and admis == [(1.0, 16.0)]   # listé : distance au bord, écart


def test_trois_metres_echec():
    ok, admis = juger([6.0, -10.0, 6.0, 6.0], [False, True, False, False])
    assert not ok and admis == []


def test_non_abaisse_echec():
    ok, admis = juger([-10.0, 6.0, 6.0, 0.0], [True, False, False, False])
    assert not ok and admis == [(1.0, 16.0)]   # le nœud de 1 m reste admis, celui non abaissé hors de sa cote échoue


if __name__ == "__main__":
    for essai in (test_un_metre_admis, test_trois_metres_echec, test_non_abaisse_echec):
        essai()
    print("classe (a) : 3 essais passés")

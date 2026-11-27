# ETDEL © 2026 — test de pyramide.tuiles_11 et de base_tuile.verifier (python -m outils.monde_socle.test_base_tuile)
# Lit les maîtres et les MNT de base (maitres/<zone>/mnt_maitre.tif, hors du dépôt) : à lancer dans une copie qui les a.
from outils.monde_3d import pyramide
from outils.monde_socle import base_tuile

MONDE = pyramide.lire_monde()


def test_tuiles_11():
    for x, y in ((256, 171), (253, 173), (258, 173)):   # côte anglaise, tout en mer, côte française
        assert pyramide.tuiles_11(x, y) == base_tuile.listees_11(x, y, MONDE), (x, y)
    m = pyramide.mesures_11(256, 171)
    assert m[(1027, 687)][2] == 290 and m[(1026, 686)][2] == 77   # mailles d'estran notées dans monde.toml


def test_verifier():
    assert not base_tuile.verifier(256, 171, MONDE, ["base_hastings"])
    assert base_tuile.verifier(250, 171, MONDE, [])   # hors de tuiles_9, aucune fenêtre
    faux = {**MONDE, "maitres": {**MONDE["maitres"], "doublon": MONDE["maitres"]["base_hastings"]}}
    assert base_tuile.verifier(256, 171, faux, ["base_hastings"])   # rang déjà pris


test_tuiles_11(); test_verifier(); print("ok")

# ETDEL © 2026 — test de la recette : fonds dragué d'un chenal à sondes jugé d'un seul côté (§ 7.6.4)
import numpy as np
from outils.monde_recette.recette import ecart_dragage

COTE = -5.0


def test_chenal_sondes():
    assert not ecart_dragage(np.array([COTE, COTE + 0.06]), COTE, True)[0] <= 0.05   # 6 cm plus haute : échoue
    echec, n, creux = ecart_dragage(np.array([COTE, COTE - 3.0]), COTE, True)         # fosse de 3 m : passe, tracée
    assert echec <= 0.05 and n == 1 and abs(creux - 3.0) < 1e-9
    assert not ecart_dragage(np.array([COTE, COTE - 3.0]), COTE, False)[0] <= 0.05    # sans la clé : échoue comme avant


if __name__ == "__main__":
    test_chenal_sondes()
    print("ok")

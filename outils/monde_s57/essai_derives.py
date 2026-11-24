# ETDEL © 2026 — essai des sondes des dérivés (question 66 de docs/30_monde.md)
"""python -m outils.monde_s57.essai_derives : un carré à 50 % d'eau reçoit une sonde, en eau."""

import numpy as np

from outils.monde_s57.derives import sondes


def essai_carre_a_moitie_en_eau() -> None:
    cote = 4
    sondable = np.zeros((cote, cote), bool)
    sondable[:, cote // 2:] = True                      # moitié Est en eau, exactement 50 %
    fond = np.full((cote, cote), 12.34)
    fond[:, :cote // 2] = -1.0                          # moitié à terre ou découvrante, moins profonde que l'eau
    fond[1, 3] = 7.89                                   # la moins profonde des mailles en eau
    X, Y = np.meshgrid(np.arange(cote) + 0.5, -np.arange(cote) - 0.5)
    trouvees = sondes(fond, sondable, X, Y, cote)
    assert len(trouvees) == 1, trouvees
    p = trouvees[0]["geometry"]
    assert (p.x, p.y) == (3.5, -1.5) and trouvees[0]["sonde"] == 7.8, trouvees
    sondable[0, cote // 2] = False                      # moins de la moitié : aucune sonde
    assert sondes(fond, sondable, X, Y, cote) == []


if __name__ == "__main__":
    essai_carre_a_moitie_en_eau()
    print("ok : un carré à 50 % d'eau reçoit une sonde, en eau, sur la moins profonde de ses mailles en eau")

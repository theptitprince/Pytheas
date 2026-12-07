# ETDEL © 2026 — tests des équations du mouvement en courant (§ 5.2) : invariance en courant uniforme, 3DDL et 4DDL
"""§ 5.2 : corps rigide sur la vitesse fond, masses ajoutées et hydrodynamique sur la vitesse relative à l'eau. En
courant uniforme et constant, le mouvement relatif à l'eau est identique à celui sans courant, à la précision machine,
en 3DDL comme en 4DDL."""

from __future__ import annotations

import math

import numpy as np
import pytest

from pytheas.commun.types import DDL_3, DDL_4, Commandes, EnvironnementLocal
from pytheas.serveur.integrateur import pas_rk4
from pytheas.serveur.navire import modele_depuis_navire

from .conftest import DT, fiche

COURANT = np.array([0.8, -1.3])            # m/s, (Nord, Est), « vers où il porte »
PAS = 1000                                 # 20 s : la coque passe de la route au raccord de basse vitesse


def dans_le_navire(vecteur_ne: np.ndarray, cap: float) -> np.ndarray:
    """(u, v) d'un vecteur du plan de calcul vu du navire au cap grille `cap`."""
    c, s = math.cos(cap), math.sin(cap)
    return np.array([vecteur_ne[0] * c + vecteur_ne[1] * s, -vecteur_ne[0] * s + vecteur_ne[1] * c])


@pytest.mark.parametrize("nom, ddl", (("kvlcc2", DDL_3), ("kvlcc2", DDL_4), ("ferry_hiroshima", DDL_4)),
                         ids=("kvlcc2-3DDL", "kvlcc2-4DDL", "ferry_hiroshima-4DDL"))
def test_5_2_invariance_en_courant_uniforme(nom, ddl):
    """Navire lancé en dérive et en giration (gîté en 4DDL), sans vent (le vent apparent, lui, voit la vitesse fond)."""
    modele = modele_depuis_navire(fiche(nom), ddl, desactives=("vent",))
    cap, gite = 0.4, (0.05 if ddl == DDL_4 else 0.0)
    relatif = np.array([5.0, 1.2, 0.0, 0.0, 0.0, 0.012])                 # vitesse sur l'eau au départ
    porte = relatif.copy()
    porte[:2] += dans_le_navire(COURANT, cap)
    calme = modele.etat_initial(eta=[0.0, 0.0, 0.0, gite, 0.0, cap], nu=relatif)
    courant = modele.etat_initial(eta=[0.0, 0.0, 0.0, gite, 0.0, cap], nu=porte)
    eau_calme = EnvironnementLocal()
    eau_qui_porte = EnvironnementLocal(courant=np.tile(np.array([COURANT[0], COURANT[1], 0.0]), (3, 1)))
    for _ in range(PAS):
        calme = pas_rk4(modele, calme, Commandes(), eau_calme, DT)
        courant = pas_rk4(modele, courant, Commandes(), eau_qui_porte, DT)
    sur_l_eau = courant.nu.copy()
    sur_l_eau[:2] -= dans_le_navire(COURANT, float(courant.eta[5]))
    assert abs(float(calme.eta[5]) - cap) > 0.1                          # le navire a vraiment tourné
    assert courant.eta[3:] == pytest.approx(calme.eta[3:], abs=1e-10)    # gîte et cap
    assert sur_l_eau == pytest.approx(calme.nu, abs=1e-10)               # vitesses relatives à l'eau
    assert courant.eta[:2] - COURANT * PAS * DT == pytest.approx(calme.eta[:2], abs=1e-8)

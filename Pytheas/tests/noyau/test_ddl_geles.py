# ETDEL © 2026 — tests du noyau : état 6DDL, degrés de liberté gelés exactement nuls (règle 6, § 4.5)
"""Règle 6 et § 4.5 : l'état est en 6DDL dès le départ ; un degré de liberté gelé reste exactement nul."""

from __future__ import annotations

import numpy as np
import pytest

from pytheas.commun.types import DDL_3, DDL_4, LACET, ROULIS

from .exercice_noyau import NAVIRES, modele_joue, monde_essai


@pytest.mark.parametrize("ddl", (DDL_3, DDL_4), ids=("3DDL", "4DDL"))
@pytest.mark.parametrize("navire", NAVIRES)
def test_ddl_geles_exactement_nuls_sous_vent_et_courant(navire, ddl):
    """500 pas en route sous vent, rafales et courant de travers, barre à droite : positions et vitesses des degrés
    gelés valent 0.0 à chaque pas, pas « presque » ; les degrés actifs, eux, ont bougé."""
    monde = monde_essai((navire,), ddl=ddl)
    monde.recevoir(navire, {"barre": 0.3})
    geles = list(monde.modeles[navire].ddl_geles)
    assert geles == [i for i in range(6) if i not in ddl]
    for _ in range(500):
        monde.avancer()
        etat = monde.etats[navire]
        assert etat.eta.shape == (6,) and etat.nu.shape == (6,)
        assert np.all(etat.eta[geles] == 0.0) and np.all(etat.nu[geles] == 0.0), f"pas {monde.numero_pas}"
    etat = monde.etats[navire]
    assert np.all(np.isfinite(etat.eta)) and np.all(np.isfinite(etat.nu))
    assert etat.nu[LACET] != 0.0 and etat.eta[LACET] != 0.0
    if ROULIS in ddl:
        assert etat.eta[ROULIS] != 0.0


@pytest.mark.parametrize("navire", NAVIRES)
def test_etat_initial_met_les_ddl_geles_a_zero(navire):
    """§ 4.5 : un état de départ donné avec du pilonnement et du tangage part avec ces degrés exactement nuls."""
    modele = modele_joue(navire)
    etat = modele.etat_initial(eta=(1.0, 2.0, 3.0, 0.1, 0.2, 0.3), nu=(4.0, 5.0, 6.0, 0.01, 0.02, 0.03))
    geles = list(modele.ddl_geles)
    assert geles and np.all(etat.eta[geles] == 0.0) and np.all(etat.nu[geles] == 0.0)
    actifs = list(modele.ddl_actifs)
    assert np.all(etat.eta[actifs] != 0.0) and np.all(etat.nu[actifs] != 0.0)

# ETDEL © 2026 — tests du limiteur de charge des hélices à pas variable à grand J (pas nul qui surcharge)
"""Limiteur de charge : docs/10_physique.md § 5.4 ; `machine.pas_limite_charge`. Cas relevés à la recette A1
(Côte d'Opale, mode combiné, zone essai, défaut 5-a) : à grand J, K_Q au pas nul dépasse K_Q,max alors que des pas
plus grands sont admis."""

from __future__ import annotations

import pytest

from pytheas.serveur.physique.helices import J_MAX_SERIE
from pytheas.serveur.physique.machine import pas_limite_charge

from .conftest import modele

NAVIRE = "ferry_cote_d_opale"


def K_Q_de_pas(J: float):
    """K_Q(pas) de l'hélice bâbord du Côte d'Opale au coefficient d'avance J, comme l'appelle le module hélices."""
    p = next(module for module in modele(NAVIRE).modules if hasattr(module, "helices")).helices[0]
    _, c_Q = p.courbes.en_pas(min(J, J_MAX_SERIE))
    return lambda x: p.courbes.K_Q(c_Q, x * p.P_D_max)


def test_baisse_a_grande_vitesse_ne_rabat_plus_le_pas_a_zero():
    """Relevé à 443,42 s (17–18 nd, 128 tr/min, pas visé 0,7104) : le pas visé surcharge de peu, le pas nul aussi ;
    le limiteur rend le plus grand pas admis sous le pas visé, plus 0."""
    K, K_max, haut = K_Q_de_pas(0.8609402316919583), 0.005246307031886058, 0.7104230000000019
    assert K(0.0) > K_max and K(haut) > K_max
    pas = pas_limite_charge(K, K_max, haut)
    assert 0.70 < pas < haut and K(pas) <= K_max
    assert K(pas + 1e-9) > K_max                     # plus grand pas admis, à la dichotomie près


def test_stop_suit_l_actionneur_quand_aucun_pas_n_est_admis():
    """Relevé à 536,8 s (Stop, pas réel 0,161) : K_Q décroît avec le pas sur [0, 0,161] et aucun pas n'est admis ;
    réduire le pas chargerait davantage : le pas de moindre couple, le pas réel lui-même, est rendu."""
    K, K_max, haut = K_Q_de_pas(0.6944452143598671), 0.007649869714911733, 0.160998456921561
    assert min(K(haut * k / 100) for k in range(101)) > K_max
    assert pas_limite_charge(K, K_max, haut) == haut


def test_pas_nul_de_moindre_couple_rendu_quand_rien_n_est_admis():
    """K_Q croissant avec le pas et pas nul qui surcharge : 0, comme avant la correction."""
    assert pas_limite_charge(lambda x: 1.0 + x, 0.5, 0.8) == 0.0


@pytest.mark.parametrize("haut", [0.3, 1.0])
def test_cas_courants_inchanges(haut):
    """Pas visé admis : rendu tel quel ; pas nul admis : racine sur [0, haut]."""
    assert pas_limite_charge(lambda x: x, 2.0, haut) == haut
    assert pas_limite_charge(lambda x: x * x, 0.04, haut) == pytest.approx(0.2, abs=1e-12)

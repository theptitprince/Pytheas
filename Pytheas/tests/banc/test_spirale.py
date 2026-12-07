# ETDEL © 2026 — tests du banc d'essais : critère et lecture des spirales (MSC/Circ.1053, appendice 4)
"""Largeur de boucle admise (Circ.1053 app. 4 § 2.3.1) et largeurs lues sur des spirales construites à la main."""

from __future__ import annotations

import pytest

from pytheas.banc_essais.spirale import largeur_admise_deg, largeur_directe_deg, largeur_inverse_deg


@pytest.mark.parametrize("L_sur_V, attendu", [(5.0, 0.0), (9.0, 0.0), (18.0, 3.0), (45.0, 12.0), (60.0, 12.0)])
def test_largeur_admise(L_sur_V, attendu):
    assert largeur_admise_deg(L_sur_V) == pytest.approx(attendu)


def test_spirale_directe_stable_largeur_nulle():
    barres = [5.0, 0.0, -5.0, 0.0, 5.0]
    assert largeur_directe_deg(barres, [0.1, 1e-6, -0.1, -1e-6, 0.1]) == pytest.approx(0.0, abs=1e-4)


def test_spirale_directe_boucle():
    # Giration gardée jusqu'à −2° en descendant, jusqu'à +2° en montant ; bascules interpolées à −2,5° et +2,5°.
    barres = [5.0, 2.0, 0.0, -2.0, -3.0, -5.0, -2.0, 0.0, 2.0, 3.0, 5.0]
    r = [0.3, 0.2, 0.15, 0.1, -0.1, -0.3, -0.2, -0.15, -0.1, 0.1, 0.3]
    assert largeur_directe_deg(barres, r) == pytest.approx(5.0)


def test_spirale_inverse():
    assert largeur_inverse_deg([-5.0, -1.0, 0.0, 1.0, 5.0], [-0.3, -0.1, 0.0, 0.1, 0.3]) == 0.0
    # Branche à pente négative : barre de +1° à r′ −0,05 puis −1° à r′ +0,05.
    assert largeur_inverse_deg([-5.0, 1.0, 0.0, -1.0, 5.0], [-0.3, -0.05, 0.0, 0.05, 0.3]) == pytest.approx(2.0)

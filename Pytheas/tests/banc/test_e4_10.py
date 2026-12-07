# ETDEL © 2026 — tests du banc d'essais : vitesse du pas hors limiteur de charge (E4-10, § 5.13)
"""Lecture de la vitesse du pas sur des courses construites à la main : instants bornés par le limiteur et approche de
l'ordre écartés."""

from __future__ import annotations

import numpy as np
import pytest

from pytheas.banc_essais.essais_j4 import vitesses_pas_libres

V = 0.07       # fraction de P_D_max par seconde


def _course(depart: float, arrivee: float):
    t = np.arange(0.0, 30.0, 0.1)
    signe = 1.0 if arrivee > depart else -1.0
    P = depart + signe * np.minimum(V * t, abs(arrivee - depart))
    return t, P[:, None]


def test_pas_borne_par_le_limiteur():
    t, P = _course(1.0, -0.2)                         # ordre −1, borne arrière −0,2 atteinte puis tenue
    lim, borne = np.ones_like(P, dtype=bool), np.full_like(P, -0.2)
    v, duree = vitesses_pas_libres(t, P, lim, borne, -1.0)
    assert v == pytest.approx(V)
    assert duree == pytest.approx((1.0 - (-0.2 + 0.05)) / V, abs=0.15)


def test_approche_de_l_ordre_ecartee():
    t, P = _course(-1.0, 1.0)                         # ordre +1, limiteur inactif
    v, duree = vitesses_pas_libres(t, P, np.zeros_like(P, dtype=bool), np.ones_like(P), 1.0)
    assert v == pytest.approx(V)
    assert duree == pytest.approx((0.95 - (-1.0)) / V, abs=0.15)


def test_borne_moins_restrictive_que_l_ordre_ignoree():
    t, P = _course(0.5, -0.5)                         # ordre −0,5 ; borne −0,8 au-delà de l'ordre : seul l'ordre compte
    v, duree = vitesses_pas_libres(t, P, np.ones_like(P, dtype=bool), np.full_like(P, -0.8), -0.5)
    assert v == pytest.approx(V)
    assert duree == pytest.approx(0.95 / V, abs=0.15)

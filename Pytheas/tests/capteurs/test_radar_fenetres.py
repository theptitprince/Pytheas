# ETDEL © 2026 — tests du radar : deux fenêtres fines (5 m sur 3 M, 20 m sur 6 M), lecture de la plus fine qui couvre
"""Fenêtres fines du processus radar (docs/20_instruments.md § 6.3) : tailles, choix de la fenêtre à construire,
lecture par `Superposee` emboîtées."""

from __future__ import annotations

import numpy as np

from pytheas.serveur.capteurs.radar import processus as P
from pytheas.serveur.capteurs.radar.antenne import antennes_du_navire
from pytheas.serveur.capteurs.radar.grille import Grille, Superposee


def _grille(n0, e0, pas, cases, valeur):
    return Grille(n0, e0, pas, np.full((cases, cases), valeur, np.float16), np.full((cases, cases), 1, np.uint8))


def test_cotes_des_deux_fenetres():
    antennes = antennes_du_navire({})
    assert [P.cote_fenetre(antennes, pas, portee) for pas, portee in P.FENETRES] == [17_800.0, 35_680.0]


def test_lecture_de_la_plus_fine_qui_couvre():
    grossiere = _grille(-1000.0, -1000.0, 40.0, 50, 1.0)
    f20 = _grille(-400.0, -400.0, 20.0, 40, 2.0)
    f5 = _grille(-100.0, -100.0, 5.0, 40, 3.0)
    vue = Superposee(f5, Superposee(f20, grossiere))
    n = np.array([0.0, 99.0, 100.0, 399.0, 400.0, 999.0, 1000.0])
    hauteur, _ = vue.echantillonner(n, np.zeros_like(n))
    assert hauteur.tolist() == [3.0, 3.0, 2.0, 2.0, 1.0, 1.0, 0.0]


def test_fenetre_voulue_la_plus_fine_d_abord():
    exo = P._Exercice(1, {}, None, None, {}, cotes=[(17_800.0, 5.0), (35_680.0, 20.0)], fenetres=[None, None])
    exo.position = (10_000.0, -3_000.0)
    assert P.fenetre_voulue(exo) == (0, (4, -1))            # maille 2 225 m
    exo.fenetres[0] = ((4, -1), None, None)
    assert P.fenetre_voulue(exo) == (1, (2, -1))            # maille 4 460 m
    exo.fenetres[1] = ((2, -1), None, None)
    assert P.fenetre_voulue(exo) is None
    exo.position = (10_000.0 + 2_300.0, -3_000.0)           # hors de la maille de 5 m, dans celle de 20 m
    assert P.fenetre_voulue(exo) == (0, (6, -1))
    exo.cotes[0] = None                                      # panne de la fenêtre de 5 m : elle n'est plus demandée
    assert P.fenetre_voulue(exo) is None

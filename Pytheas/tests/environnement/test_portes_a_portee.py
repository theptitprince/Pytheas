# ETDEL © 2026 — test : l'état des portes d'écluse n'est calculé qu'à portée d'une porte visible, sans rien changer
"""`EnvironnementZone.portes_a_portee` (chantier cout_pas) : loin de toute porte visible en cabine, l'environnement
local ne calcule plus l'état des portes (marée relue à chaque écluse). Sans effet si, partout, une porte fermée proche
implique une porte visible à portée ; toutes fermées, les deux tests coïncident. Marée fabriquée, aucun fichier du
monde distribué n'est lu."""

from __future__ import annotations

import itertools

import numpy as np

from pytheas.serveur.environnement.champs import EnvironnementZone, GeometrieZone
from pytheas.serveur.environnement.maree_monde import MareeMonde, PlanEau, Porte

CARRE = GeometrieZone(np.array([0.0, 0.0, 10.0, 10.0]), np.array([0.0, 10.0, 10.0, 0.0]))
PORTES = (Porte("P1", "droite", ((500.0, 470.0), (500.0, 530.0)), ("A", "mer"), cabine=True),
          Porte("P2", "biais", ((1210.0, 2040.0), (1260.0, 2085.0)), ("A", "mer"), cabine=True, epaisseur=3.0),
          Porte("P3", "cachée", ((900.0, 900.0), (900.0, 960.0)), ("A", "mer"), cabine=False))


def fournisseur() -> EnvironnementZone:
    amplitudes = np.zeros((3, 1, 2, 2), dtype=complex)
    amplitudes[0] = 2.0                                     # h = 2 cos 2πt/P : écluse A (cote 1,5 m) ouverte à t = 0
    m = MareeMonde(95.0, 0.0, 44700.0, np.array([1]), 0.0, 0.0, 1000.0, amplitudes, 0.0,
                   plans=(PlanEau(CARRE, "ecluse", 1.5, (5.0, 5.0), "A"),), portes=PORTES)
    return EnvironnementZone(None, 1025.0, debut_unix=0.0, rafales_actives=False, monde=m)


def points(rayon: float):
    """Autour de chaque porte : bords de sa boîte élargie du rayon, à ±1 mm, et tirages dedans et autour."""
    f = fournisseur()
    index = f.portes_fermees(0, frozenset(q.id for q in PORTES))
    alea = np.random.default_rng(20261217)
    for o in index.obstacles:
        n0, n1, e0, e1 = o.boite
        for dn, de in itertools.product((-rayon - 1e-3, -rayon, -rayon + 1e-3), repeat=2):
            yield n0 + dn, e0 + de
            yield n1 - dn, e1 - de
        for n, e in alea.uniform((n0 - 3 * rayon, e0 - 3 * rayon), (n1 + 3 * rayon, e1 + 3 * rayon), (400, 2)):
            yield float(n), float(e)


def test_portes_a_portee_sans_effet():
    f = fournisseur()
    toutes = frozenset(q.id for q in PORTES)
    for rayon in (5.0, 157.25):
        for n, e in points(rayon):
            a_portee = f.portes_a_portee(n, e, rayon)
            # toutes fermées : mêmes réponses ; ouvertes par la marée (pas 0) ou fermées en partie : jamais une porte
            # fermée proche sans porte visible à portée
            assert bool(f.portes_fermees(0, toutes).proches(n, e, rayon)) == a_portee
            for forcees in (frozenset(), frozenset({"P1"}), frozenset({"P2"})):
                assert not f.portes_fermees(0, forcees).proches(n, e, rayon) or a_portee
            assert not f.portes_a_portee(float("nan"), e, rayon)

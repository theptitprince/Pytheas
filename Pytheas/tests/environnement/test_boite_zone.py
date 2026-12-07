# ETDEL © 2026 — tests du préfiltre par boîte englobante des polygones (zones, masques et plans d'eau)
"""`poids_zone_points` (préfiltre par la boîte de `GeometrieZone`) donne au bit près le calcul sans préfiltre
(`_poids_points` sur tous les points) : points dedans, dehors, sur les bords de la boîte et sur les sommets, bordure
nulle et non nulle, sur un polygone fabriqué et sur les plans et masques du monde `manche` s'il est présent."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

import pytheas
from pytheas.serveur.environnement.champs import GeometrieZone, _poids_points, poids_zone_points
from pytheas.serveur.environnement.maree_monde import _geometrie

PLANS_MANCHE = Path(pytheas.__file__).resolve().parents[1] / "monde" / "manche" / "plans_eau.json"


def points_essai(g: GeometrieZone, graine: int = 3) -> tuple[np.ndarray, np.ndarray]:
    """Sommets, milieux des côtés, bords et coins de la boîte (et à un ulp de part et d'autre), tirage autour."""
    n_min, n_max, e_min, e_max = g.boite
    rng = np.random.default_rng(graine)
    bords_n = np.array([n_min, n_max, np.nextafter(n_min, -np.inf), np.nextafter(n_max, np.inf), g.n.min(), g.n.max()])
    bords_e = np.array([e_min, e_max, np.nextafter(e_min, -np.inf), np.nextafter(e_max, np.inf), g.e.min(), g.e.max()])
    milieu_n, milieu_e = rng.uniform(n_min, n_max, bords_n.size), rng.uniform(e_min, e_max, bords_e.size)
    dn, de = n_max - n_min, e_max - e_min
    n = np.concatenate([g.n, 0.5 * (g.n + np.roll(g.n, -1)), np.repeat(bords_n, bords_e.size), bords_n, milieu_n,
                        rng.uniform(n_min - 0.2 * dn, n_max + 0.2 * dn, 5000)])
    e = np.concatenate([g.e, 0.5 * (g.e + np.roll(g.e, -1)), np.tile(bords_e, bords_n.size), milieu_e, bords_e,
                        rng.uniform(e_min - 0.2 * de, e_max + 0.2 * de, 5000)])
    return n, e


def egal_sans_prefiltre(g: GeometrieZone, bordure: float) -> None:
    n, e = points_essai(g)
    avec = poids_zone_points(g, n, e, bordure)
    assert np.array_equal(avec, _poids_points(g, n, e, bordure))
    assert avec.dtype == np.float64 and 0 < np.count_nonzero(avec) < avec.size     # dedans et dehors essayés


@pytest.mark.parametrize("bordure", [0.0, 100.0])
def test_polygone_fabrique(bordure):
    # Polygone concave en coordonnées Lambert Manche (ordre de grandeur des vraies), côtés horizontaux compris.
    e = 600000.0 + np.array([0.0, 800.0, 800.0, 400.0, 400.0, 0.0])
    n = 470000.0 + np.array([0.0, 0.0, 900.0, 900.0, 300.0, 600.0])
    egal_sans_prefiltre(GeometrieZone(n, e), bordure)


@pytest.mark.skipif(not PLANS_MANCHE.is_file(), reason="monde manche absent (monde/manche/plans_eau.json)")
def test_plans_et_masques_manche():
    doc = json.loads(PLANS_MANCHE.read_text(encoding="utf-8"))
    for p in doc.get("plans", ()):
        egal_sans_prefiltre(_geometrie(p["contour"]), 0.0)
    for m in doc.get("masques", ()):
        for bordure in (0.0, float(m.get("bordure_m", 0.0))):
            egal_sans_prefiltre(_geometrie(m["contour"]), bordure)

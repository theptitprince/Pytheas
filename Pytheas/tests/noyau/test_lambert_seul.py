# ETDEL © 2026 — tests du Lambert Manche seul : zone d'essai chargée dans le plan du monde (docs/00_cadre.md § 4.7)
"""La zone `essai` (zone.toml, positions WGS84) se charge en Lambert Manche : emprise centrée sur la projection de
son centre, orientation vraie des plateaux gardée, message « zone » toujours porteur du plan."""

from __future__ import annotations

import math

import pytest

from pytheas.commun import geo
from pytheas.commun.bibliotheque import lire_zone
from pytheas.commun.zone import charger_zone
from pytheas.serveur.environnement.uniforme import convergence_navire


@pytest.fixture(scope="module")
def essai():
    return charger_zone("essai"), lire_zone("essai")


def test_4_7_emprise_centree_sur_la_projection_du_centre(essai):
    zone, donnees = essai
    x, y = geo.geo_vers_monde(donnees["centre"]["lat"], donnees["centre"]["lon"])
    assert (zone.n_min, zone.n_max) == pytest.approx((y - 12000.0, y + 12000.0), abs=1e-9)
    assert (zone.e_min, zone.e_max) == pytest.approx((x - 12000.0, x + 12000.0), abs=1e-9)


def test_4_7_orientation_vraie_des_plateaux_gardee(essai):
    """orientation_deg de zone.toml est le cap vrai de l'axe : cap grille + γ au plateau le redonne."""
    zone, donnees = essai
    for lu, plateau in zip(donnees["bathymetrie"]["plateaux"], zone.bathymetrie.plateaux):
        gamma = geo.convergence(plateau.e, plateau.n)
        assert math.degrees(plateau.orientation) + gamma == pytest.approx(lu["orientation_deg"], abs=1e-9)


def test_4_7_convergence_de_la_zone_d_essai(essai):
    """46° N 6° O : γ = −3,56° (hors de l'emprise de la région, à l'Ouest du méridien 1°20′ O)."""
    zone, _ = essai
    n, e = 0.5 * (zone.n_min + zone.n_max), 0.5 * (zone.e_min + zone.e_max)
    assert math.degrees(convergence_navire(zone.plan, n, e)) == pytest.approx(-3.562, abs=1e-3)
    assert math.isnan(convergence_navire(zone.plan, math.nan, e))


def test_4_4_plan_toujours_dans_le_message_zone(essai):
    zone, _ = essai
    assert zone.message_zone()["plan"] == {"nom": geo.NOM_LAMBERT_MANCHE, "proj": geo.PROJ_LAMBERT_MANCHE}

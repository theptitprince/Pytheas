# ETDEL © 2026 — tests du noyau : ciel étoilé, place de quelques étoiles connues et catalogue livré
"""Hauteur et azimut des étoiles contre l'Observatoire naval des États-Unis (USNO, *Celestial Navigation Data*,
https://aa.usno.navy.mil/api/celnav?date=2026-12-16&time=23:00:00&coords=49.48,0.10, lu le 16/12/2026 : `hc` et `zn`,
sans réfraction). Tolérance 0,02° : nutation, aberration et mouvements propres négligés (`pytheas.commun.etoiles`)."""

from __future__ import annotations

import json
import math
from datetime import datetime, timezone

import pytest

from pytheas.commun.etoiles import orientation_ciel, temps_sideral_greenwich
from pytheas.commun.soleil import jour_julien

from .conftest import PHILEAS

DATE = datetime(2026, 12, 16, 23, tzinfo=timezone.utc)
LIEU = (49.48, 0.10)                              # rade du Havre
TOLERANCE = 0.02                                  # degrés
# nom : (ascension droite, déclinaison J2000 (°, HYG v4.4), hauteur, azimut USNO (°))
ETOILES = {
    "Polaire": (37.94625, 89.264109, 50.047274, 359.615974),
    "Sirius": (101.287215, -16.716116, 18.346145, 148.803572),
    "Véga": (279.2346, 38.783692, 1.86797, 337.969387),
    "Dubhe": (165.932325, 61.751033, 39.661898, 37.940328),
}


def _tourner(q, v):
    """Vecteur v tourné par le quaternion unitaire q (x, y, z, w)."""
    x, y, z, w = q
    tx, ty, tz = 2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0])
    return (v[0] + w * tx + y * tz - z * ty, v[1] + w * ty + z * tx - x * tz, v[2] + w * tz + x * ty - y * tx)


def _local(hauteur, azimut):
    h, a = math.radians(hauteur), math.radians(azimut)
    return math.cos(h) * math.sin(a), math.cos(h) * math.cos(a), math.sin(h)          # Est, Nord, haut


def test_temps_sideral_contre_usno():
    assert temps_sideral_greenwich(jour_julien(DATE)) == pytest.approx(70.59881829, abs=0.006)   # GHA d'Aries, apparent


@pytest.mark.parametrize("nom", ETOILES)
def test_place_des_etoiles_contre_usno(nom):
    ad, dec, hauteur, azimut = ETOILES[nom]
    a, d = math.radians(ad), math.radians(dec)
    vue = _tourner(orientation_ciel(DATE, *LIEU), (math.cos(d) * math.cos(a), math.cos(d) * math.sin(a), math.sin(d)))
    assert math.degrees(math.dist(vue, _local(hauteur, azimut))) < TOLERANCE


def test_catalogue_livre():
    """Les étoiles du test sont au catalogue de la vue 3D ; ni Soleil, ni étoile au-delà de la magnitude 6."""
    catalogue = json.loads((PHILEAS / "poste" / "vue3d" / "etoiles.json").read_text(encoding="utf-8"))
    etoiles = catalogue["etoiles"]
    assert "CC BY-SA 4.0" in catalogue["source"] and 4500 < len(etoiles) < 5500
    assert all(-1.5 < e[2] <= 6.0 for e in etoiles)
    for ad, dec, _, _ in ETOILES.values():
        assert any(abs(e[0] - ad) < 0.001 and abs(e[1] - dec) < 0.001 for e in etoiles[:60])

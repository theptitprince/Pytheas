# ETDEL © 2026 — tests de la variation magnétique : modèle WMM2025 et compas magnétique sur le monde manche
"""Variation magnétique du modèle magnétique mondial WMM2025 (`geo.champ_wmm`, `geo.declinaison_wmm`) comparée aux
valeurs d'essai officielles, et branchée sur le compas des navires d'une zone sans `[magnetisme]` (monde `manche`) ;
la zone `essai` garde sa déclinaison déclarée."""

from __future__ import annotations

import math
from datetime import datetime, timezone
from pathlib import Path

import pytest

from pytheas.commun.geo import champ_wmm, declinaison_wmm
from pytheas.serveur.capteurs import annee_decimale, cap_compas
from pytheas.serveur.flux import instantane_mesure
from pytheas.serveur.pilote import SOURCE_MAGNETIQUE
from pytheas.serveur.publication import prendre_instantane
from pytheas.serveur.scenario.exercice import charger_exercice

RACINE = Path(__file__).resolve().parents[2]
MANCHE = RACINE / "pytheas" / "banc_essais" / "scenarios" / "manche_ferry_215_maquette.toml"
ESSAI = RACINE / "pytheas" / "banc_essais" / "scenarios" / "essai_ferry_215_petits_fonds.toml"

# NOAA NCEI, WMM2025_TEST_VALUES.txt (02/2025, https://www.ncei.noaa.gov/sites/default/files/2025-02/
# WMM2025_TEST_VALUES.txt) : année, altitude (km), latitude, longitude (degrés), X, Y, Z (nT, au dixième), D (degrés,
# au centième).
ESSAIS_PAGE = [
    (2025.0, 0.0, 80.0, 0.0, 6521.6, 145.9, 54791.5, 1.28),
    (2025.0, 0.0, 0.0, 120.0, 39677.8, -109.6, -10580.2, -0.16),
    (2025.0, 0.0, -80.0, 240.0, 6117.5, 15751.9, -52022.5, 68.78),
    (2025.0, 100.0, 80.0, 0.0, 6216.0, 92.4, 52598.8, 0.85),
    (2025.0, 100.0, 0.0, 120.0, 37688.6, -96.2, -10152.1, -0.15),
    (2025.0, 100.0, -80.0, 240.0, 5907.6, 14780.3, -49540.7, 68.21),
    (2027.5, 0.0, 80.0, 0.0, 6500.8, 294.5, 54869.4, 2.59),
    (2027.5, 0.0, 0.0, 120.0, 39701.6, -167.4, -10381.8, -0.24),
    (2027.5, 0.0, -80.0, 240.0, 6200.7, 15730.3, -51783.7, 68.49),
    (2027.5, 100.0, 80.0, 0.0, 6196.7, 233.8, 52670.5, 2.16),
    (2027.5, 100.0, 0.0, 120.0, 37711.5, -148.7, -9969.8, -0.23),
    (2027.5, 100.0, -80.0, 240.0, 5984.0, 14760.1, -49317.7, 67.93),
]

# NOAA NCEI, WMM2025COF.zip, WMM2025_TestValues.txt (100 points ; extrait : 1 à 6, 21 à 24, 97 à 100) : année,
# altitude (km), latitude, longitude, D (degrés, au centième), X, Y, Z (nT, au millionième). Les 100 points passent
# (écart au plus 0,0007 nT et 0,005° le 17/12/2026).
ESSAIS_ARCHIVE = [
    (2025.0, 28, 89, -121, -99.77, -255.388723, -1482.460628, 56194.288771),
    (2025.0, 48, 80, -96, -29.91, 1875.982280, -1079.269389, 55623.044051),
    (2025.0, 54, 82, 87, 54.89, 1324.336929, 1883.428620, 56740.772059),
    (2025.0, 65, 43, 93, 0.50, 24299.852822, 210.517066, 50037.923998),
    (2025.0, 51, -33, 109, -5.49, 21737.778822, -2090.274098, -52710.003920),
    (2025.0, 39, -59, -8, -15.75, 14358.095523, -4049.107540, -24389.086374),
    (2026.0, 74, -57, 3, -22.51, 13268.119649, -5498.179626, -23576.062921),
    (2026.0, 46, -24, -122, 14.01, 25846.118652, 6448.863284, -18080.399376),
    (2026.0, 69, 23, 63, 1.17, 34558.605297, 708.078839, 25043.405885),
    (2026.0, 33, -3, -147, 9.71, 30514.086409, 5221.840663, -1146.978999),
    (2029.5, 18, 9, -172, 9.24, 30520.999126, 4966.941695, 8779.472279),
    (2029.5, 63, 88, 26, 36.52, 2041.140972, 1511.567287, 55286.620082),
    (2029.5, 33, 17, 5, 0.89, 34021.976056, 531.446418, 8341.137769),
    (2029.5, 77, -18, 138, 4.45, 31751.497580, 2472.257962, -34817.395113),
]


def _declinaison(x, y):
    return math.degrees(math.atan2(y, x))


@pytest.mark.parametrize("annee, h, lat, lon, X, Y, Z, D", ESSAIS_PAGE)
def test_valeurs_d_essai_de_la_page(annee, h, lat, lon, X, Y, Z, D):
    x, y, z = champ_wmm(lat, lon, h * 1000.0, annee)
    assert (x, y, z) == (pytest.approx(X, abs=0.05), pytest.approx(Y, abs=0.05), pytest.approx(Z, abs=0.05))
    assert _declinaison(x, y) == pytest.approx(D, abs=0.005)
    if h == 0.0:
        assert declinaison_wmm(lat, lon, annee) == pytest.approx(D, abs=0.005)


@pytest.mark.parametrize("annee, h, lat, lon, D, X, Y, Z", ESSAIS_ARCHIVE)
def test_valeurs_d_essai_de_l_archive(annee, h, lat, lon, D, X, Y, Z):
    x, y, z = champ_wmm(lat, lon, h * 1000.0, annee)
    assert (x, y, z) == (pytest.approx(X, abs=1e-3), pytest.approx(Y, abs=1e-3), pytest.approx(Z, abs=1e-3))
    assert _declinaison(x, y) == pytest.approx(D, abs=0.005)


@pytest.mark.parametrize("lat, lon, D, X, Y, Z", [(49.48333, 0.1, 1.433, 20637, 516, 43950),        # Le Havre
                                                    (51.11667, 1.33333, 1.727, 19717, 594, 44950)])   # Douvres
def test_le_havre_et_douvres_comme_le_calculateur_du_bgs(lat, lon, D, X, Y, Z):
    """British Geological Survey, service web du WMM2025 (https://geomag.bgs.ac.uk/web_service/GMModels/wmm/2025/,
    altitude 0, date 2026-12-17, lu le 17/12/2026 ; D au millième, X, Y, Z au nT). Le calculateur de la NOAA demande une
    inscription : non lu."""
    annee = annee_decimale(datetime(2026, 12, 17, tzinfo=timezone.utc))
    x, y, z = champ_wmm(lat, lon, 0.0, annee)
    assert declinaison_wmm(lat, lon, annee) == pytest.approx(D, abs=0.0005)
    assert (x, y, z) == (pytest.approx(X, abs=0.5), pytest.approx(Y, abs=0.5), pytest.approx(Z, abs=0.5))


@pytest.mark.skipif(not (RACINE / "monde" / "manche").is_dir(), reason="monde manche absent de la copie")
def test_compas_sur_manche_cap_vrai_moins_variation_moins_deviation():
    exercice = charger_exercice(MANCHE)
    nom = exercice.navire_joue
    instantane = instantane_mesure(exercice, prendre_instantane(exercice.monde))
    publie, mesure = instantane.navires[nom], instantane.mesures[nom]["magnetique"]
    attendue = math.radians(declinaison_wmm(publie["lat"], publie["lon"], annee_decimale(exercice.debut)))
    assert mesure["declinaison"] == pytest.approx(attendue, abs=math.radians(0.004))   # nœud de 1 km
    assert math.degrees(mesure["declinaison"]) > 1.0                                    # Est au Havre
    _, deviation = exercice.monde.magnetisme[nom]
    cap, delta = cap_compas(publie["cap_vrai"] - mesure["declinaison"], deviation)
    assert (mesure["cap"], mesure["deviation"]) == (pytest.approx(cap), pytest.approx(delta))
    assert delta != 0.0
    # cap vrai = cap compas + déviation + variation (Est positive : le compas lit moins que le vrai)
    assert math.remainder(publie["cap_vrai"] - mesure["cap"] - delta - mesure["declinaison"], math.tau) == \
        pytest.approx(0.0, abs=1e-9)
    pilote = exercice.monde.mesures_pilote(nom, source=SOURCE_MAGNETIQUE)
    assert math.remainder(pilote.cap - mesure["cap"], math.tau) == pytest.approx(0.0, abs=1e-6)


def test_zone_essai_garde_sa_declinaison():
    exercice = charger_exercice(ESSAI, apercu=True)
    assert exercice.monde.variation is None
    assert next(iter(exercice.monde.magnetisme.values()))[0] != 0.0

# ETDEL © 2026 — tests des capteurs de navigation : GPS, gyro, loch, sondeur, clinomètre, barre, instruments en service
"""Capteurs de navigation (docs/20_instruments.md § 6.2, § 6.5, § 6.8) : chaque essai se déduit de la consigne."""

from __future__ import annotations

import calendar
import copy
import math
from datetime import datetime

import pytest

from pytheas.serveur.capteurs import INSTRUMENTS, mesurer

DEUX_PI = 2.0 * math.pi
SANS_COMPAS = (0.0, (0.0,) * 5)                # variation nulle, compas sans déviation
INSTRUMENTS_6_5 = ("gps1", "gps2", "gyro1", "gyro2", "magnetique", "loch", "sondeur", "anemometre", "clinometre",
                   "ais")


def mesure(verite: dict, instrument: str) -> dict:
    return mesurer(verite, [instrument], *SANS_COMPAS)[instrument]


# --- Instruments en service (§ 6.2, § 6.5) ---------------------------------------------------------------------------
def test_liste_des_instruments_du_6_5():
    """§ 6.5 : instruments d'un navire."""
    assert sorted(INSTRUMENTS) == sorted(INSTRUMENTS_6_5)


@pytest.mark.parametrize("retire", [i for i in INSTRUMENTS_6_5 if i != "ais"])
def test_aucune_mesure_sans_l_instrument_en_service(verite, retire):
    """§ 6.2 : une mesure par instrument en service ; § 6.5 : pas de position sans GPS, de sonde sans sondeur, de vent
    sans anémomètre. L'AIS n'a pas de mesure propre (ses messages viennent du codage NMEA)."""
    service = [i for i in INSTRUMENTS_6_5 if i != retire]
    mesures = mesurer(verite(), service, *SANS_COMPAS)
    assert retire not in mesures
    assert set(mesures) == (set(service) - {"ais"}) | {"barre"}


def test_barre_toujours_publiee_dans_l_ordre_des_safrans(verite):
    """§ 6.2 : « barre » toujours, barre réelle de chaque safran dans l'ordre des safrans, même sans aucun instrument."""
    assert mesurer(verite(barres=[0.1, -0.05]), [], *SANS_COMPAS) == {"barre": {"barres": [0.1, -0.05]}}


def test_mesurer_est_pure_et_repetable(verite):
    """§ 4.8 : mêmes entrées, mêmes mesures ; la vérité n'est pas modifiée."""
    v = verite(r=0.01, v=0.3, vent_vitesse=8.0, vent_direction=1.0, sondes=[-0.2, 3.0])
    avant = copy.deepcopy(v)
    premier = mesurer(v, INSTRUMENTS_6_5, 0.02, (0.01, 0.02, -0.01, 0.005, 0.0))
    assert v == avant
    assert mesurer(v, INSTRUMENTS_6_5, 0.02, (0.01, 0.02, -0.01, 0.005, 0.0)) == premier


# --- GPS (§ 6.2) -----------------------------------------------------------------------------------------------------
def test_gps_position_vitesse_route_heure_qualite(verite):
    """§ 6.2 : lat, lon du navire (antenne en O), SOG, COG, heure UTC, qualité 1 (GPS autonome)."""
    cap = math.radians(57.0)
    gps = mesure(verite(cap_vrai=cap, u=5.0, v=0.5), "gps1")
    assert (gps["lat"], gps["lon"]) == (49.4567891, 0.1234567)
    assert gps["sog"] == pytest.approx(math.hypot(5.0, 0.5))
    assert gps["cog"] == pytest.approx(cap + math.atan2(0.5, 5.0))          # dérive sur tribord : route à droite du cap
    assert gps["utc"] == calendar.timegm((2026, 11, 10, 12, 0, 0))
    assert gps["qualite"] == 1


@pytest.mark.parametrize("vitesse, route_attendue", [(0.0, False), (0.0099, False), (0.01, True), (5.0, True)])
def test_gps_route_fond_sans_objet_sous_1_cm_par_seconde(verite, vitesse, route_attendue):
    """§ 6.2 : COG sans objet sous 0,01 m/s, même si une route fond lui est donnée."""
    gps = mesure(verite(u=vitesse, v=0.0, vitesse_fond=vitesse, route_fond=1.0), "gps1")
    assert (gps["cog"] is not None) is route_attendue
    assert gps["sog"] == vitesse


@pytest.mark.parametrize("route", [-0.1, 0.0, 3.0, DEUX_PI, DEUX_PI + 0.3])
def test_gps_route_fond_dans_0_2pi(verite, route):
    """§ 6.2 : angles en radians dans [0, 2π[."""
    cog = mesure(verite(route_fond=route), "gps1")["cog"]
    assert 0.0 <= cog < DEUX_PI
    assert math.cos(cog) == pytest.approx(math.cos(route)) and math.sin(cog) == pytest.approx(math.sin(route))


def test_gps_heure_utc_independante_du_fuseau_du_pc(verite):
    """§ 6.2 : heure UTC ; § 4.8 : rien ne dépend du PC (une date sans fuseau est une date UTC)."""
    gps = mesure(verite(utc=datetime(2026, 11, 10, 12, 0, 0)), "gps1")
    assert gps["utc"] == calendar.timegm((2026, 11, 10, 12, 0, 0))


# --- Gyrocompas (§ 6.2) ----------------------------------------------------------------------------------------------
@pytest.mark.parametrize("cap", [0.0, 1.0, -0.1, DEUX_PI, DEUX_PI + 0.3])
def test_gyro_cap_vrai_dans_0_2pi(verite, cap):
    """§ 6.2 : cap vrai, en radians dans [0, 2π[."""
    mesure_cap = mesure(verite(cap_vrai=cap), "gyro1")["cap"]
    assert 0.0 <= mesure_cap < DEUX_PI
    assert math.cos(mesure_cap) == pytest.approx(math.cos(cap)) and math.sin(mesure_cap) == pytest.approx(math.sin(cap))


@pytest.mark.parametrize("r", [0.01, -0.01, 0.0])
def test_gyro_rot_egal_r_signe(verite, r):
    """§ 6.2 : ROT = r, > 0 sur tribord."""
    assert mesure(verite(r=r), "gyro1")["rot"] == r


# --- Loch Doppler (§ 6.2) --------------------------------------------------------------------------------------------
def test_loch_vitesses_eau_et_fond_aux_deux_transducteurs(verite):
    """§ 6.2 : point P de l'axe à x_P : (u, v + r·x_P) ; eau : vitesses relatives à l'eau (u_r, v_r)."""
    loch = mesure(verite(u=5.0, v=0.2, r=0.01, u_r=4.6, v_r=-0.1, x_loch_avant=90.0, x_loch_arriere=-80.0), "loch")
    assert loch == pytest.approx({"u_eau": 4.6, "v_eau_avant": -0.1 + 0.9, "v_eau_arriere": -0.1 - 0.8,
                                  "u_fond": 5.0, "v_fond_avant": 0.2 + 0.9, "v_fond_arriere": 0.2 - 0.8})


def test_loch_giration_sur_tribord_l_avant_va_a_tribord(verite):
    """§ 4.7 : r > 0 abattée sur tribord, y tribord : en giration pure, l'avant va à tribord et l'arrière à bâbord."""
    loch = mesure(verite(u=0.0, v=0.0, r=0.02), "loch")
    assert loch["v_fond_avant"] > 0.0 > loch["v_fond_arriere"]
    assert loch["v_fond_avant"] == -loch["v_fond_arriere"] == pytest.approx(0.02 * 100.0)
    assert loch["u_fond"] == 0.0


def test_loch_symetrie_babord_tribord(verite):
    """Symétrie : (v, r) changés de signe, les vitesses transversales changent de signe, les longitudinales non."""
    tribord = mesure(verite(u=5.0, v=0.3, r=0.01, u_r=4.6, v_r=0.2), "loch")
    babord = mesure(verite(u=5.0, v=-0.3, r=-0.01, u_r=4.6, v_r=-0.2), "loch")
    for cle, valeur in tribord.items():
        assert babord[cle] == (valeur if cle.startswith("u_") else -valeur)


# --- Sondeur (§ 6.2, § 6.8) ------------------------------------------------------------------------------------------
def test_sondeur_distances_avant_et_arriere_et_tirants(verite):
    """§ 6.2 : distance au fond sous les transducteurs avant et arrière ; tirants d'eau avant et arrière."""
    sondeur = mesure(verite(sondes=[12.34, 5.6], tirants=[6.4, 6.5]), "sondeur")
    assert sondeur == {"avant": 12.34, "arriere": 5.6, "tirant_avant": 6.4, "tirant_arriere": 6.5}


@pytest.mark.parametrize("sondes, attendu", [([None, None], (None, None)), ([None, 3.0], (None, 3.0)),
                                             ([3.0, None], (3.0, None))])
def test_sondeur_sans_echo_rien(verite, sondes, attendu):
    """§ 6.2 : sans écho, rien, pour chaque transducteur."""
    sondeur = mesure(verite(sondes=sondes), "sondeur")
    assert (sondeur["avant"], sondeur["arriere"]) == attendu


@pytest.mark.parametrize("sondes, attendu", [([-0.42, 3.0], (0.0, 3.0)), ([3.0, -1.5], (3.0, 0.0)),
                                             ([-0.42, -1.07], (0.0, 0.0)), ([-0.0, 0.0], (0.0, 0.0))])
def test_sondeur_mesure_negative_lue_zero(verite, sondes, attendu):
    """§ 6.8 : mesure négative lue 0,0 (navire sur un fond plus haut que la quille), à l'avant comme à l'arrière, sans
    signe (pas de −0,0)."""
    sondeur = mesure(verite(sondes=sondes), "sondeur")
    assert (sondeur["avant"], sondeur["arriere"]) == attendu
    assert math.copysign(1.0, sondeur["avant"]) == 1.0 and math.copysign(1.0, sondeur["arriere"]) == 1.0


# --- Clinomètre (§ 6.2) ----------------------------------------------------------------------------------------------
@pytest.mark.parametrize("gite, assiette", [(0.03, -0.01), (-0.03, 0.01), (0.0, 0.0)])
def test_clinometre_gite_et_assiette_signees(verite, gite, assiette):
    """§ 6.2 : gîte (> 0 sur tribord) et assiette (> 0 l'avant qui se lève), signes gardés."""
    assert mesure(verite(gite=gite, assiette=assiette), "clinometre") == {"gite": gite, "assiette": assiette}

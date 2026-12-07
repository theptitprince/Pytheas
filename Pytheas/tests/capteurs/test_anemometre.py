# ETDEL © 2026 — tests de l'anémomètre : vent apparent mesuré, vent vrai calculé comme à bord et ses replis
"""Anémomètre (docs/20_instruments.md § 6.2) : apparent a = w − (u, v), angle = atan2(−a_y, −a_x) depuis l'avant, sens
des aiguilles d'une montre ; vent vrai calculé depuis l'apparent, le cap gyro et la vitesse du navire (GPS, à défaut
loch ramené au milieu) ; sans gyro, ou sans GPS ni loch, pas de vent vrai ; direction sans objet sous 0,01 m/s."""

from __future__ import annotations

import math

import pytest

from pytheas.serveur.capteurs import mesurer

DEUX_PI = 2.0 * math.pi
SANS_COMPAS = (0.0, (0.0,) * 5)
NORD, EST, SUD, OUEST = 0.0, math.pi / 2.0, math.pi, 1.5 * math.pi
TOUT = ("gps1", "gyro1", "loch", "anemometre")


def anemometre(verite: dict, service=TOUT) -> dict:
    return mesurer(verite, service, *SANS_COMPAS)["anemometre"]


def ecart(a: float, b: float) -> float:
    return abs((a - b + math.pi) % DEUX_PI - math.pi)


def vent_navire(vitesse: float, direction: float, cap: float) -> tuple[float, float]:
    """Vecteur vers lequel va l'air (w), repère navire : opposé à la direction vraie d'où vient le vent."""
    return -vitesse * math.cos(direction - cap), -vitesse * math.sin(direction - cap)


# --- Vent apparent ---------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("cap, direction, angle_attendu", [
    (NORD, NORD, 0.0), (NORD, EST, EST), (NORD, SUD, SUD), (NORD, OUEST, OUEST),     # vent d'Est : par tribord
    (EST, NORD, OUEST), (EST, SUD, EST), (OUEST, OUEST, 0.0)])
def test_apparent_navire_stoppe_depuis_l_avant_sens_horaire(verite, cap, direction, angle_attendu):
    """§ 6.2 : angle depuis l'avant, sens des aiguilles d'une montre ; navire stoppé : le vent vrai lui-même."""
    m = anemometre(verite(cap_vrai=cap, u=0.0, v=0.0, vent_vitesse=10.0, vent_direction=direction))
    assert ecart(m["apparent_angle"], angle_attendu) < 1e-9 and 0.0 <= m["apparent_angle"] < DEUX_PI
    assert m["apparent_vitesse"] == pytest.approx(10.0)


@pytest.mark.parametrize("u, v, angle_attendu, vitesse_attendue", [
    (5.0, 0.0, 0.0, 5.0),                    # en avant par calme : vent de la marche, de l'avant
    (-3.0, 0.0, SUD, 3.0),                   # en arrière : de l'arrière
    (0.0, 2.0, EST, 2.0),                    # dérive sur tribord : par tribord
    (0.0, -2.0, OUEST, 2.0)])
def test_apparent_par_calme_le_vent_de_la_marche(verite, u, v, angle_attendu, vitesse_attendue):
    m = anemometre(verite(u=u, v=v, vent_vitesse=0.0))
    assert ecart(m["apparent_angle"], angle_attendu) < 1e-9
    assert m["apparent_vitesse"] == pytest.approx(vitesse_attendue)


def test_apparent_formule_du_6_2(verite):
    """§ 6.2 : a = w − (u, v), angle = atan2(−a_y, −a_x)."""
    cap, u, v = math.radians(57.0), 6.0, -0.4
    wx, wy = vent_navire(12.0, math.radians(200.0), cap)
    m = anemometre(verite(cap_vrai=cap, u=u, v=v, vent_vitesse=12.0, vent_direction=math.radians(200.0)))
    assert ecart(m["apparent_angle"], math.atan2(-(wy - v), -(wx - u))) < 1e-9
    assert m["apparent_vitesse"] == pytest.approx(math.hypot(wx - u, wy - v))


def test_apparent_symetrie_babord_tribord(verite):
    """Même vent reçu à 40° sur un bord puis sur l'autre, dérive inversée : même vitesse, angles symétriques."""
    cap = math.radians(57.0)
    tribord = anemometre(verite(cap_vrai=cap, u=6.0, v=0.3, vent_vitesse=12.0, vent_direction=cap + math.radians(40.0)))
    babord = anemometre(verite(cap_vrai=cap, u=6.0, v=-0.3, vent_vitesse=12.0, vent_direction=cap - math.radians(40.0)))
    assert 0.0 < tribord["apparent_angle"] < math.pi < babord["apparent_angle"] < DEUX_PI
    assert babord["apparent_angle"] == pytest.approx(DEUX_PI - tribord["apparent_angle"])
    assert babord["apparent_vitesse"] == pytest.approx(tribord["apparent_vitesse"])


@pytest.mark.parametrize("vent, defini", [(0.0, False), (0.009, False), (0.011, True)])
def test_directions_sans_objet_sous_1_cm_par_seconde(verite, vent, defini):
    """§ 6.2 : direction sans objet sous 0,01 m/s, pour l'apparent comme pour le vrai (navire stoppé)."""
    m = anemometre(verite(u=0.0, v=0.0, vent_vitesse=vent, vent_direction=EST))
    assert (m["apparent_angle"] is not None) is defini
    assert (m["vrai_direction"] is not None) is defini and (m["vrai_angle"] is not None) is defini
    assert m["apparent_vitesse"] == pytest.approx(vent)
    assert m["vrai_vitesse"] == pytest.approx(vent) if defini else m["vrai_vitesse"] < 0.01


# --- Vent vrai calculé comme à bord ----------------------------------------------------------------------------------
def test_vrai_avec_gps_et_gyro_retrouve_le_vent_vrai_malgre_le_courant(verite):
    """§ 6.2 : vent vrai depuis l'apparent mesuré, le cap gyro et SOG, COG du GPS : le vent vrai, courant ou non."""
    cap, direction = math.radians(57.0), math.radians(200.0)
    m = anemometre(verite(cap_vrai=cap, u=6.0, v=0.5, u_r=4.5, v_r=-0.2, r=0.01, vent_vitesse=12.0,
                          vent_direction=direction))
    assert m["vrai_vitesse"] == pytest.approx(12.0)
    assert ecart(m["vrai_direction"], direction) < 1e-9 and 0.0 <= m["vrai_direction"] < DEUX_PI
    assert ecart(m["vrai_angle"], direction - cap) < 1e-9 and 0.0 <= m["vrai_angle"] < DEUX_PI


def test_vrai_navire_stoppe_egal_a_l_apparent(verite):
    """Navire stoppé (route fond sans objet) : vent vrai = vent apparent."""
    m = anemometre(verite(cap_vrai=EST, u=0.0, v=0.0, vent_vitesse=10.0, vent_direction=NORD))
    assert m["vrai_vitesse"] == pytest.approx(10.0)
    assert ecart(m["vrai_direction"], NORD) < 1e-9 and ecart(m["vrai_angle"], m["apparent_angle"]) < 1e-9


@pytest.mark.parametrize("r, x_avant, x_arriere", [(0.0, 100.0, -100.0), (0.02, 80.0, -40.0), (-0.02, 80.0, -40.0)])
def test_vrai_sans_gps_par_le_loch_ramene_au_milieu(verite, r, x_avant, x_arriere):
    """§ 6.2 : sans GPS, vitesse surface du loch ramenée au milieu : vent relatif à l'eau, différent du vent vrai par
    courant ; la giration et la place des transducteurs n'y changent rien."""
    cap, direction, u, v, u_r, v_r = math.radians(57.0), math.radians(200.0), 6.0, 0.5, 4.5, -0.2
    wx, wy = vent_navire(12.0, direction, cap)
    cx, cy = u - u_r, v - v_r                                    # courant, repère navire
    m = anemometre(verite(cap_vrai=cap, u=u, v=v, u_r=u_r, v_r=v_r, r=r, x_loch_avant=x_avant,
                          x_loch_arriere=x_arriere, vent_vitesse=12.0, vent_direction=direction),
                   ("gyro1", "loch", "anemometre"))
    assert m["vrai_vitesse"] == pytest.approx(math.hypot(wx - cx, wy - cy))
    assert ecart(m["vrai_angle"], math.atan2(-(wy - cy), -(wx - cx))) < 1e-9
    assert ecart(m["vrai_direction"], cap + math.atan2(-(wy - cy), -(wx - cx))) < 1e-9
    assert abs(m["vrai_vitesse"] - 12.0) > 0.5                   # ce n'est pas le vent vrai : le courant y est


@pytest.mark.parametrize("service", [("gps1", "gps2", "loch", "anemometre"), ("gyro1", "gyro2", "anemometre"),
                                     ("anemometre",)])
def test_pas_de_vent_vrai_sans_gyro_ou_sans_gps_ni_loch(verite, service):
    """§ 6.2 : sans gyro, ou sans GPS ni loch, pas de vent vrai ; l'apparent reste mesuré."""
    m = anemometre(verite(u=6.0, vent_vitesse=12.0, vent_direction=1.0), service)
    assert (m["vrai_angle"], m["vrai_vitesse"], m["vrai_direction"]) == (None, None, None)
    assert m["apparent_vitesse"] > 0.0 and m["apparent_angle"] is not None


def test_vrai_direction_sans_objet_sous_1_cm_par_seconde(verite):
    """§ 6.2 : direction sans objet sous 0,01 m/s (calme, navire en route)."""
    m = anemometre(verite(u=6.0, v=0.3, vent_vitesse=0.0))
    assert m["vrai_vitesse"] == pytest.approx(0.0, abs=1e-9)
    assert m["vrai_direction"] is None and m["vrai_angle"] is None

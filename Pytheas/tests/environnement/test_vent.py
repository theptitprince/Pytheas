# ETDEL © 2026 — tests des efforts du vent sur le navire (docs/10_physique.md § 5.7 ; signes du § 4.7)
"""Efforts du vent (`physique/vent.py`) : signes selon le bord, symétrie, vent apparent, ordres de grandeur."""

from __future__ import annotations

import math

import numpy as np
import pytest

from pytheas.commun.types import Commandes, EnvironnementLocal
from pytheas.serveur.physique import vent as module_vent

from .conftest import NOEUD, etat

V40 = 40.0 * NOEUD
G = 9.80665


@pytest.fixture(params=["ferry_cote_d_opale", "kvlcc2"])
def navire(request, navires):
    return navires[request.param]


@pytest.fixture
def vent(navire):
    return module_vent.creer(navire)


def calcul(module, air=(0.0, 0.0), rafale=(0.0, 0.0), courant=None, gite=0.0, **cinematique):
    """(efforts, ctx["vent"]) pour un air allant vers `air` (n, e)."""
    x = etat(**cinematique)
    x.eta[3] = gite
    champs = {"vent_vrai_10m": np.array(air, dtype=float), "rafale": np.array(rafale, dtype=float)}
    if courant is not None:
        champs["courant"] = np.tile(np.array(courant, dtype=float), (3, 1))
    ctx = {}
    efforts = module.efforts(x, EnvironnementLocal(**champs), Commandes(), ctx)
    return efforts, ctx["vent"]


def de_babord(angle_deg: float, vitesse: float = V40) -> tuple[float, float]:
    """Air d'un vent venant de `angle_deg` sur bâbord de l'avant, navire au cap 0."""
    a = math.radians(angle_deg)
    return -vitesse * math.cos(a), vitesse * math.sin(a)


def de_tribord(angle_deg: float, vitesse: float = V40) -> tuple[float, float]:
    n, e = de_babord(angle_deg, vitesse)
    return n, -e


# --- Signes et symétrie (§ 4.7, § 5.7) ----------------------------------------------------------------------------------
def test_5_7_nul_sans_vent_navire_arrete(vent):
    efforts, ctx = calcul(vent)
    assert tuple(efforts) == (0.0,) * 6
    assert ctx["vitesse_apparente"] == 0.0


def test_5_7_vent_de_babord_pousse_et_gite_sur_tribord(vent):
    efforts, _ = calcul(vent, de_babord(90.0))
    assert efforts.Y > 0.0 and efforts.K > 0.0          # § 4.7 : y tribord, K > 0 gîte sur tribord


def test_5_7_vent_de_tribord_pousse_et_gite_sur_babord(vent):
    efforts, _ = calcul(vent, de_tribord(90.0))
    assert efforts.Y < 0.0 and efforts.K < 0.0


@pytest.mark.parametrize("angle", [10.0, 30.0, 60.0, 85.0, 90.0, 95.0, 120.0, 150.0, 170.0])
def test_5_7_symetrie_babord_tribord(vent, angle):
    b, _ = calcul(vent, de_babord(angle))
    t, _ = calcul(vent, de_tribord(angle))
    assert t.X == pytest.approx(b.X, rel=1e-12)
    assert (t.Y, t.K, t.N) == pytest.approx((-b.Y, -b.K, -b.N), rel=1e-12)


def test_5_7_vent_debout_freine_vent_arriere_pousse(vent):
    debout, _ = calcul(vent, de_babord(0.0))
    arriere, _ = calcul(vent, de_babord(180.0))
    assert debout.X < 0.0 < arriere.X
    for efforts in (debout, arriere):                   # dans l'axe : ni effort latéral, ni moment
        assert abs(efforts.Y) < 1e-6 * abs(efforts.X) and abs(efforts.K) < 1e-3 and abs(efforts.N) < 1e-3


@pytest.mark.parametrize("angle", [0.0, 45.0, 90.0, 135.0, 180.0])
def test_5_7_pas_de_moment_de_tangage_ni_d_effort_vertical(vent, angle):
    efforts, _ = calcul(vent, de_babord(angle))
    assert efforts.M == 0.0 and efforts.Z == 0.0        # § 5.7 : M_W = 0


def test_5_7_efforts_dans_le_repere_navire(vent):
    """Au cap 090, un vent du Nord vient de bâbord : mêmes efforts qu'un vent d'Ouest au cap 000."""
    reference, _ = calcul(vent, de_babord(90.0))
    tourne, _ = calcul(vent, air=(-V40, 0.0), cap=math.pi / 2)
    assert tuple(tourne) == pytest.approx(tuple(reference), rel=1e-9, abs=1e-6)


def test_5_7_C_X_interpole_lineairement_entre_80_et_100(vent):
    X = {a: calcul(vent, de_babord(a))[0].X for a in (80.0, 85.0, 90.0, 100.0)}
    assert X[90.0] == pytest.approx(0.5 * (X[80.0] + X[100.0]), rel=1e-9)
    assert X[85.0] == pytest.approx(0.75 * X[80.0] + 0.25 * X[100.0], rel=1e-9)


def test_5_7_masse_volumique_de_l_air_et_pression_dynamique(vent, navire):
    """Y = ½·ρ_air·U²·A_L·C_Y, ρ_air = 1,225 kg/m³ ; l'effort croît comme U²."""
    assert module_vent.MASSE_VOLUMIQUE_AIR == 1.225
    efforts, ctx = calcul(vent, de_babord(90.0))
    assert efforts.Y == pytest.approx(0.5 * 1.225 * V40**2 * navire["vent"]["A_L"] * ctx["C_Y"], rel=1e-12)
    moitie, _ = calcul(vent, de_babord(90.0, 0.5 * V40))
    assert efforts.Y == pytest.approx(4.0 * moitie.Y, rel=1e-12)


def test_5_7_efforts_fonction_pure(vent):
    """§ 4.5 : `efforts` ne modifie pas l'état et rend deux fois la même chose."""
    x = etat(u=5.0, v=0.5, cap=0.3)
    avant = x.empreinte()
    env = EnvironnementLocal(vent_vrai_10m=np.array([3.0, -12.0]), rafale=np.array([0.5, 0.2]))
    a = vent.efforts(x, env, Commandes(), {})
    b = vent.efforts(x, env, Commandes(), {})
    assert a == b and x.empreinte() == avant


# --- Ordres de grandeur (§ 5.2, résultats du banc cités : vent de 40 nœuds par le travers) ----------------------------
@pytest.mark.parametrize("nom, gite_deg", [("ferry_cote_d_opale", 2.2), ("kvlcc2", 0.05)])
def test_5_7_gite_sous_40_noeuds_de_travers(navires, nom, gite_deg):
    """K_W = m·g·GM·sin φ (§ 5.2, roulis) : 2,2° pour le Côte d'Opale, 0,05° pour le KVLCC2, à ±10 % (§ 5.14, navire
    libre : la dérive n'est pas simulée ici)."""
    donnees = navires[nom]
    efforts, _ = calcul(module_vent.creer(donnees), de_babord(90.0))
    masse = donnees["masse"]["masse_volumique_eau"] * donnees["dimensions"]["deplacement_volume"]
    gite = math.degrees(math.asin(efforts.K / (masse * G * donnees["roulis"]["GM"])))
    assert gite == pytest.approx(gite_deg, rel=0.10)


# --- Vent apparent (§ 5.7) ----------------------------------------------------------------------------------------------
def test_5_7_sans_vent_vrai_resistance_de_l_air_en_route(vent):
    efforts, ctx = calcul(vent, u=10.0)
    assert efforts.X < 0.0
    assert ctx["vitesse_apparente"] == pytest.approx(10.0)
    assert ctx["angle_apparent"] == pytest.approx(0.0, abs=1e-12)        # vent apparent debout


def test_5_7_vent_arriere_egal_a_la_vitesse_sans_effort(vent):
    efforts, ctx = calcul(vent, air=(10.0, 0.0), u=10.0)
    assert tuple(efforts) == (0.0,) * 6 and ctx["vitesse_apparente"] == 0.0


def test_5_7_vent_apparent_egal_vent_vrai_moins_vitesse_fond(vent):
    """Cap 090 à 10 m/s, vent du Nord de 10 m/s (par le travers bâbord) : apparent de 10·√2 à 45° sur bâbord."""
    efforts, ctx = calcul(vent, air=(-10.0, 0.0), cap=math.pi / 2, u=10.0)
    assert ctx["vitesse_apparente"] == pytest.approx(10.0 * math.sqrt(2.0))
    assert math.degrees(ctx["angle_apparent"]) == pytest.approx(-45.0)   # > 0 sur tribord
    assert efforts.Y > 0.0 and efforts.X < 0.0


def test_5_7_derive_sur_tribord_vent_apparent_de_tribord(vent):
    efforts, _ = calcul(vent, v=2.0)
    assert efforts.Y < 0.0 and efforts.K < 0.0


def test_5_7_vitesse_fond_et_non_vitesse_sur_l_eau(vent):
    """Le courant ne change pas le vent apparent : c'est la vitesse fond qui compte."""
    sans, _ = calcul(vent, air=(-8.0, 6.0), u=7.0, v=0.4)
    avec, _ = calcul(vent, air=(-8.0, 6.0), u=7.0, v=0.4, courant=(1.5, -2.0, 0.0))
    assert avec == sans


def test_5_7_navire_droit_gite_negligee(vent):
    droit, _ = calcul(vent, de_babord(60.0))
    gite, _ = calcul(vent, de_babord(60.0), gite=math.radians(10.0))
    assert gite == droit


def test_5_7_la_rafale_s_ajoute_au_vent_moyen(vent):
    somme, _ = calcul(vent, air=(-9.0, 13.0))
    separes, _ = calcul(vent, air=(-10.0, 12.0), rafale=(1.0, 1.0))
    assert tuple(separes) == pytest.approx(tuple(somme), rel=1e-12)

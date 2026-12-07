# ETDEL © 2026 — tests du serveur : u_eau (vitesse longitudinale relative à l'eau, signée) du flux vérité
"""PROTOCOLE_RESEAU.md, message `etat` : `u_eau` = u_r, > 0 en avant ; navire culant sans courant : u_eau < 0 et
|u_eau| = vitesse_surface (v = 0)."""

from __future__ import annotations

import math

import pytest

from pytheas.serveur.publication import message_etat, prendre_instantane
from pytheas.serveur.scenario.exercice import charger_exercice

SCENARIO = """[identite]
nom = "u_eau"
format = 1

[simulation]
zone = "essai"
graine = 1

[[navires]]
nom = "propre"
modele = "kvlcc2"
joue = true
lat = 45.9459783
lon = -6.0967260
cap_vrai_deg = 0.0
vitesse_noeuds = {vitesse}
regime = "autopropulsion"
"""


@pytest.mark.parametrize("u, signe", [(4.0, 1.0), (-1.5, -1.0)])
def test_u_eau_signee(tmp_path, u, signe):
    chemin = tmp_path / "u_eau.toml"
    chemin.write_text(SCENARIO.format(vitesse=0.0), encoding="utf-8")
    exercice = charger_exercice(chemin)
    instantane = prendre_instantane(exercice.monde)
    etat = instantane.etats["propre"]
    etat.nu[:] = 0.0
    etat.nu[0] = u                                   # navire en avant, ou culant
    navire = message_etat(exercice, instantane, False, 1.0, 0.0)["navires"][0]
    assert signe * navire["u_eau"] > 0.0
    assert math.isclose(abs(navire["u_eau"]), navire["vitesse_surface"], rel_tol=1e-6)    # v = 0, sans courant

# ETDEL © 2026 — tests du serveur : puissance absorbée publiée des lignes à pas fixe (jauge de charge du conning)
"""docs/10_physique.md (À faire 0.26.0) et docs/50_postes.md § 11.9 : l'état publie « puissances » (kW, 2π·n·Q) d'un
navire à pas fixe dont la machine donne sa puissance maximale ; rien pour une machine qui ne la donne pas (trame
inchangée). Exercice en mémoire, sans réseau."""

from __future__ import annotations

import pytest

from pytheas.serveur.commandes import puissance_max_ligne
from pytheas.serveur.publication import message_etat, prendre_instantane
from pytheas.serveur.scenario.exercice import charger_exercice

SCENARIO = """[identite]
nom = "Puissance des lignes à pas fixe"
format = 1

[simulation]
zone = "essai"
graine = 1

[[navires]]
nom = "propre"
modele = "{modele}"
joue = true
lat = 45.9459783
lon = -6.0967260
cap_vrai_deg = 0.0
vitesse_noeuds = 12.0
regime = "autopropulsion"
"""


@pytest.mark.parametrize("modele, publiee", [("kvlcc2", True), ("ferry_hiroshima", False)])
def test_puissances_des_lignes_a_pas_fixe(tmp_path, modele, publiee):
    chemin = tmp_path / "puissance.toml"
    chemin.write_text(SCENARIO.format(modele=modele), encoding="utf-8")
    exercice = charger_exercice(chemin)
    navire = message_etat(exercice, prendre_instantane(exercice.monde), False, 1.0, 0.0)["navires"][0]
    if not publiee:
        assert "puissances" not in navire
        return
    maximale = puissance_max_ligne(exercice.navires["propre"].donnees)
    assert len(navire["puissances"]) == len(navire["regimes"]) == 1
    assert 0.0 < navire["puissances"][0] < maximale        # route établie à 12 nœuds, sous la puissance MCR

# ETDEL © 2026 — tests des navires retirés : un scénario enregistré qui les nomme se charge avec leur remplaçant
"""Retrait de l'E-Flexer et du VLCC TI Africa (ETDEL, 16/12/2026) : `bibliotheque.NAVIRES_REMPLACES`."""

from __future__ import annotations

import pytest

from pytheas.commun.bibliotheque import NAVIRES_REMPLACES, lire_scenario, lister_navires
from pytheas.serveur.salle import preparation_depuis_scenario
from pytheas.serveur.scenario.exercice import charger_exercice


@pytest.mark.parametrize("ancien, nouveau", NAVIRES_REMPLACES.items())
@pytest.mark.parametrize("livree", ("", "hasard", "marine_integrale"))
def test_navire_retire_charge_avec_son_remplacant(scenario, ancien, nouveau, livree):
    """Le navire garde son nom et sa place ; une livrée nommée du navire retiré n'arrête pas le chargement."""
    assert ancien not in lister_navires() and nouveau in lister_navires()
    fichier = scenario(scenario.navire(modele=ancien, suite=f'livree = "{livree}"\n' if livree else ""))
    exercice = charger_exercice(fichier)
    assert exercice.navires["cible"].modele_bibliotheque == nouveau
    preparation = preparation_depuis_scenario(fichier)
    (navire,) = preparation["navires"]
    assert (navire["nom"], navire["modele"], navire["motif"]) == ("cible", nouveau, "")
    (message,) = preparation["_remplacements"]
    assert all(nom in message for nom in ("cible", ancien, nouveau))


def test_sans_navire_retire_aucun_message(scenario):
    assert "remplacements" not in lire_scenario(scenario(scenario.navire()))

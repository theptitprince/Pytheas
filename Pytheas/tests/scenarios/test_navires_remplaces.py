# ETDEL © 2026 — tests des navires retirés ou renommés : un scénario enregistré qui porte l'ancien identifiant se charge
"""Navires nommés par leur type et leur longueur (ETDEL, 16/12/2026) : `bibliotheque.NAVIRES_REMPLACES`."""

from __future__ import annotations

import shutil

import pytest

from pytheas.commun import bibliotheque, chemins
from pytheas.commun.bibliotheque import NAVIRES_REMPLACES, lire_scenario, lister_navires
from pytheas.serveur.salle import preparation_depuis_scenario
from pytheas.serveur.scenario.exercice import charger_exercice


@pytest.mark.parametrize("ancien, nouveau", NAVIRES_REMPLACES.items())
def test_ancien_identifiant_charge_avec_le_nouveau(scenario, ancien, nouveau):
    """Le navire garde son nom et sa place ; une livrée nommée disparue avec lui n'arrête pas le chargement."""
    assert ancien not in lister_navires() and nouveau in lister_navires()
    fichier = scenario(scenario.navire(modele=ancien, suite='livree = "marine_integrale"\n'))
    exercice = charger_exercice(fichier)
    assert exercice.navires["cible"].modele_bibliotheque == nouveau
    preparation = preparation_depuis_scenario(fichier)
    (navire,) = preparation["navires"]
    assert (navire["nom"], navire["modele"], navire["motif"], navire["livree"]) == ("cible", nouveau, "", "")
    (message,) = preparation["_remplacements"]
    assert all(nom in message for nom in ("cible", ancien, nouveau))


@pytest.mark.parametrize("livree", ("rouge_breton", "hasard"))
def test_navire_renomme_garde_sa_livree(scenario, livree):
    donnees = lire_scenario(scenario(scenario.navire(modele="peche_chalutier", suite=f'livree = "{livree}"\n')))
    assert (donnees["navires"][0]["modele"], donnees["navires"][0]["livree"]) == ("chalutier_16", livree)


def test_sans_ancien_identifiant_aucun_message(scenario):
    assert "remplacements" not in lire_scenario(scenario(scenario.navire()))


def test_ancien_dossier_reste_sur_le_disque_non_propose(tmp_path, monkeypatch):
    """La construction copie les navires sans miroir : l'ancien dossier d'un navire renommé n'est pas un second navire."""
    for nom in ("ferry_barfleur", "ferry_158"):
        (tmp_path / nom).mkdir()
        shutil.copyfile(bibliotheque.chemin_navire("ferry_158"), tmp_path / nom / "navire.toml")
    monkeypatch.setattr(chemins, "RACINE_NAVIRES", tmp_path)
    assert "ferry_158" in lister_navires() and "ferry_barfleur" not in lister_navires()

# ETDEL © 2026 — tests du serveur : le message salle d'une fenêtre de cabine ne porte aucune vérité
"""Ce que reçoit une fenêtre de cabine (docs/50_postes.md § 11.10 ; règle « on joue le vrai » de docs/00_cadre.md)."""

from __future__ import annotations

import copy
import json

import pytest

from .conftest import NAVIRE, PROPRE_E, PROPRE_N

VENT = {"vitesse": 11.375, "direction": 2.125}           # valeurs reconnaissables dans une trame
COURANT = {"vitesse": 1.625, "direction": 4.375}


def _nombres(objet) -> set[float]:
    """Tous les nombres d'un message, à tout niveau."""
    if isinstance(objet, bool):
        return set()
    if isinstance(objet, (int, float)):
        return {float(objet)}
    if isinstance(objet, dict):
        objet = list(objet.values())
    if isinstance(objet, list):
        return set().union(*map(_nombres, objet)) if objet else set()
    return set()


@pytest.fixture
def salles(salle_preparation):
    """Préparation à vent et courant reconnaissables ; rend (salle de l'instructeur, fabrique de fenêtres)."""
    serveur, instructeur = salle_preparation
    preparation = copy.deepcopy(serveur.preparation_origine)
    preparation["environnement"].update(vent=VENT, courant=COURANT)
    reponse = instructeur.envoyer("preparation", preparation=preparation)
    assert reponse["type"] == "accuse", reponse
    instructeur.jusqua(lambda c: c.salle["preparation"]["environnement"]["vent"]["vitesse"] == VENT["vitesse"])
    return instructeur, serveur.cabine


def test_instructeur_recoit_la_preparation_entiere(salles):
    """§ 10.2 : le poste instructeur voit la vérité (témoin des tests ci-dessous : les valeurs y sont)."""
    instructeur, _ = salles
    (navire,) = instructeur.salle["preparation"]["navires"]
    assert navire["n"] == pytest.approx(PROPRE_N, abs=1.0) and navire["e"] == pytest.approx(PROPRE_E, abs=1.0)
    assert instructeur.salle["preparation"]["environnement"]["courant"] == COURANT


@pytest.mark.parametrize("fenetre", ["conning", "vue3d", "sondeur", "gps"])
def test_salle_de_cabine_sans_position_ni_vitesse_vraies(salles, fenetre):
    """§ 11.10 : une fenêtre ne reçoit que ce que voit ou mesure son poste : ni la position, ni le cap, ni la vitesse
    de départ des navires (vérité de la préparation)."""
    instructeur, cabine = salles
    (vrai,) = instructeur.salle["preparation"]["navires"]
    recus = _nombres(cabine(fenetre).salle)
    for champ in ("lat", "lon", "n", "e", "cap", "vitesse"):
        assert vrai[champ] not in recus, champ


@pytest.mark.parametrize("fenetre", ["conning", "vue3d", "rd33"])
def test_salle_de_cabine_sans_vent_ni_courant_vrais(salles, fenetre):
    """§ 11.10 : vent et courant ne se connaissent en cabine que par les instruments en service et les fenêtres."""
    _, cabine = salles
    recus = _nombres(cabine(fenetre).salle)
    assert not recus.intersection([*VENT.values(), *COURANT.values()])


def test_salle_de_cabine_sans_bibliotheque(salles):
    """§ 11.8, § 11.10 : la cabine ne choisit ni zone, ni navire, ni scénario : la bibliothèque reste au poste
    instructeur."""
    instructeur, cabine = salles
    assert instructeur.salle["bibliotheque"]["navires"]
    bibliotheque = cabine("conning").salle.get("bibliotheque", {})
    assert not any(bibliotheque.get(liste) for liste in ("zones", "navires", "scenarios"))


def test_salle_de_cabine_sans_adresse_des_autres_postes(salles):
    """§ 11.10 : la liste des fenêtres connectées (PC, adresses) est celle du poste instructeur (§ 10.2)."""
    instructeur, cabine = salles
    conning = cabine("conning")
    instructeur.jusqua(lambda c: any(f["adresse"] == "127.0.0.1" for f in c.salle.get("fenetres", [])))
    assert "127.0.0.1" not in json.dumps(conning.salle)


def test_salle_de_cabine_dit_son_navire_et_l_etat(salles):
    """§ 11.8 : la cabine sait son navire et l'état de l'exercice (bandeau de cabine)."""
    _, cabine = salles
    salle = cabine("conning").salle
    assert salle["navire"] == NAVIRE and salle["etat"] == "preparation"

# ETDEL © 2026 — tests de l'alerte `echouage` levée tant que le navire est figé pour cause `echouage` (recette F3)
"""docs/10_physique.md § 5.10 : le figeage retient le squat et la bande, la hauteur sous quille publiée non ; l'alerte
reste levée tant que le navire est figé pour cause `echouage`, pour un navire joué comme pour un navire de trafic."""

from __future__ import annotations

import pytest

from pytheas.serveur.publication import ECHOUAGE, _alerte_echouage, navires_publies, prendre_instantane
from pytheas.serveur.scenario.exercice import charger_exercice

from .conftest import E0, N0


def publies(scenario, cause):
    """Alertes publiées d'un navire joué et d'un navire de trafic, figés pour `cause` (None : non figés)."""
    fiche = scenario(scenario.navire("joue", joue=True, vitesse=0.0, suite='cabine = "Cabine 1"'),
                     scenario.navire("trafic", e=E0 + 2000.0, vitesse=0.0))
    exercice = charger_exercice(fiche)
    monde = exercice.monde
    monde.avancer()
    if cause:
        for etat in monde.etats.values():
            etat.discrets["fige"] = {"cause": cause, "objet": "fond de 6.4 m", "pas": 1}
    return {nom: ECHOUAGE in p["alertes"] for nom, p in navires_publies(exercice, prendre_instantane(monde)).items()}


@pytest.mark.parametrize("cause, attendu", [("echouage", True), ("ouvrage", False), (None, False)])
def test_5_10_alerte_echouage_navire_joue_et_trafic(scenario, cause, attendu):
    assert publies(scenario, cause) == {"joue": attendu, "trafic": attendu}


def test_5_10_cas_limite_critere_publie_non_leve_mais_fige_echouage():
    fond = {"echouage": False}                  # hsq entre 0 et bande + squat : le figeage l'a retenu, la hauteur non
    fige = type("E", (), {"discrets": {"fige": {"cause": "echouage"}}})()
    libre = type("E", (), {"discrets": {}})()
    assert _alerte_echouage(fond, fige) == [ECHOUAGE] and _alerte_echouage(None, fige) == [ECHOUAGE]
    assert _alerte_echouage(fond, libre) == [] and _alerte_echouage({"echouage": True}, libre) == [ECHOUAGE]

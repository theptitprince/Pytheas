# ETDEL © 2026 — tests du forçage des portes d'écluse au protocole : message environnement, champs, monde, scénario
"""0.29.0 : `environnement.portes_forcees` (accepté, id inconnu refusé sans effet, levée) ; `champs.portes[].forcee` et
`ouverte` effective ; `monde.portes_fermees` (portes `cabine` fermées) ; levée `[]` après un forçage du scénario."""

from __future__ import annotations

import dataclasses
import types

import numpy as np
import pytest

from pytheas.commun.protocole import ErreurProtocole, lire_message
from pytheas.commun.types import ReglagesEnvironnement
from pytheas.serveur import publication, publication_champs
from pytheas.serveur.monde import Monde
from pytheas.serveur.reseau import EXERCICE_EN_COURS, ServeurReseau
from pytheas.serveur.scenario.exercice import verifier_portes_forcees

from .test_maree_portes import PERIODE, ecluse, monde as maree, porte
from .test_portes_forcees import fournisseur


class Fournisseur:
    """Fournisseur minimal pour `message_champs` : marée fixe, un monde de portes."""
    maree_variable = False

    def __init__(self, m):
        self.monde, self.debut_unix = m, 0.0

    def instant(self, pas):
        return float(pas)

    def reglages_grille(self, reglages, n, e):
        return {"courant": np.zeros((n.size, 2)), "vent": np.zeros((n.size, 2))}

    def courant_maree(self, pas, n, e):
        return np.zeros(n.size), np.zeros(n.size)

    def surelevation(self, pas, n, e):
        return np.zeros(n.size)


def _exercice(m):
    zone = types.SimpleNamespace(n_min=0.0, n_max=1000.0, e_min=0.0, e_max=1000.0)
    monde = types.SimpleNamespace(environnement=Fournisseur(m))
    return types.SimpleNamespace(zone=zone, navires={}, monde=monde)


def _instantane(forcees=frozenset(), pas=0):
    return types.SimpleNamespace(numero_pas=pas, heure=float(pas), environnement=ReglagesEnvironnement(
        portes_forcees=frozenset(forcees)))


def _champs(monkeypatch, m, forcees):
    exercice = _exercice(m)
    monkeypatch.setattr(publication_champs, "_fournisseur", lambda e: e.monde.environnement)
    return publication_champs.message_champs(exercice, _instantane(forcees))["portes"]


def test_champs_forcee_et_ouverte_effective(monkeypatch):
    m = maree([ecluse("A", 1.5)], [porte("P", "A", "mer"), porte("Q", "A", "mer")])
    libres = _champs(monkeypatch, m, frozenset())
    assert [(q["ouverte"], "forcee" in q) for q in libres] == [(True, False), (True, False)]
    forcees = _champs(monkeypatch, m, frozenset({"P"}))
    assert [(q["ouverte"], q.get("forcee")) for q in forcees] == [(False, True), (True, None)]


def test_portes_fermees_cabine_seules_les_portes_cabine_fermees():
    m = maree([ecluse("A", 1.5)], [porte("P", "A", "mer"), porte("Q", "A", "mer"), porte("R", "A", "mer")])
    m = dataclasses.replace(m, portes=tuple(dataclasses.replace(q, cabine=q.id != "R") for q in m.portes))
    exercice = _exercice(m)
    assert publication.portes_fermees_cabine(exercice, _instantane()) == []                       # P, Q ouvertes
    assert publication.portes_fermees_cabine(exercice, _instantane({"Q", "R", "P"})) == ["P", "Q"]  # R invisible
    assert publication.portes_fermees_cabine(exercice, _instantane(pas=int(PERIODE / 4))) == ["P", "Q"]  # marée basse
    sans = _exercice(maree([ecluse("A", 1.5)], [porte("P", "A", "mer")]))
    assert publication.portes_fermees_cabine(sans, _instantane({"P"})) == []                       # aucune `cabine`


def _serveur(monde):
    """`ServeurReseau._environnement` appelée sur un serveur factice en exercice."""
    serveur = types.SimpleNamespace(
        salle=types.SimpleNamespace(etat=EXERCICE_EN_COURS, preparation={}), boucle=types.SimpleNamespace(monde=monde),
        exercice=types.SimpleNamespace(monde=monde), statistiques=types.SimpleNamespace(environnements=0),
        _environnement_accepte=monde.reglages_retenus(), _journal=lambda *_: None)
    session = types.SimpleNamespace(nom="instructeur")
    return lambda message: ServeurReseau._environnement(serveur, session, lire_message(message), 7)


def test_reseau_forcage_refus_sans_effet_et_levee():
    f, _ = fournisseur()
    monde = Monde(environnement=f)
    envoyer = _serveur(monde)
    accuse = envoyer('{"type":"environnement","id":7,"portes_forcees":["P"]}')
    assert accuse["type"] == "accuse" and monde.portes_forcees_retenues() == frozenset({"P"})
    with pytest.raises(ErreurProtocole, match="X"):                                   # un id inconnu : rien appliqué
        envoyer('{"type":"environnement","id":7,"visibilite":900,"portes_forcees":["Q","X"]}')
    assert monde.portes_forcees_retenues() == frozenset({"P"}) and monde.reglages_retenus().visibilite != 900.0
    monde.avancer()
    assert monde.environnement_effectif().portes_forcees == frozenset({"P"})
    envoyer('{"type":"environnement","id":7,"portes_forcees":[]}')
    monde.avancer()
    assert monde.environnement_effectif().portes_forcees == frozenset()


def test_reseau_zone_sans_porte_refuse():
    monde = Monde()
    with pytest.raises(ErreurProtocole, match="inconnue"):
        _serveur(monde)('{"type":"environnement","id":7,"portes_forcees":["P"]}')


def test_levee_apres_forcage_du_scenario():
    f, _ = fournisseur()
    monde = Monde(environnement=f, reglages_environnement=ReglagesEnvironnement(portes_forcees=frozenset({"P"})))
    assert monde.environnement_effectif().portes_forcees == frozenset({"P"})
    _serveur(monde)('{"type":"environnement","id":7,"portes_forcees":[]}')
    monde.avancer()
    assert monde.environnement_effectif().portes_forcees == frozenset()               # la levée l'emporte
    assert monde.journal_portes == [(0, [])]


def test_scenario_porte_inconnue_refusee_au_lancement():
    f, _ = fournisseur()
    monde = Monde(environnement=f, reglages_environnement=ReglagesEnvironnement(portes_forcees=frozenset({"X"})))
    with pytest.raises(ValueError, match="X"):
        verifier_portes_forcees(monde)
    verifier_portes_forcees(Monde(environnement=f, reglages_environnement=ReglagesEnvironnement(
        portes_forcees=frozenset({"P"}))))

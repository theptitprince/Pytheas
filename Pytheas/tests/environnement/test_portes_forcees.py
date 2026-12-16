# ETDEL © 2026 — tests du forçage des portes d'écluse par l'instructeur (portes_effectives, Monde, journal)
"""§ 5.8 (25/11/2026) : porte effective = ouverte par la marée et non forcée ; forçage déposé, accepté au début du
pas après la marée, journalisé, restauré, tronqué ; id inconnu refusé ; amorçage par les réglages du scénario ; le
journal d'ordres porte le genre `portes` et le rejeu le connaît ; le forçage ne touche pas aux niveaux."""

from __future__ import annotations

import dataclasses
import types

import numpy as np
import pytest

from pytheas.commun.types import ReglagesEnvironnement
from pytheas.outils.rejouer import GENRES_JOURNAL
from pytheas.serveur.monde import Monde

from .test_maree_portes import PERIODE, ecluse, monde as maree, porte


def fournisseur():
    m = maree([ecluse("A", 1.5)], [porte("P", "A", "mer"), porte("Q", "A", "mer")])
    return types.SimpleNamespace(monde=m), m


def test_portes_effectives():
    _, m = fournisseur()
    assert m.portes_effectives(0.0) == {"P": True, "Q": True}
    assert m.portes_effectives(0.0, frozenset({"P"})) == {"P": False, "Q": True}
    assert m.portes_effectives(PERIODE / 4, frozenset({"P"})) == {"P": False, "Q": False}   # fermée par la marée
    niveau = m.niveau(0.0, np.array([5.0]), np.array([5.0]))
    m.portes_effectives(0.0, frozenset({"P"}))
    assert (m.niveau(0.0, np.array([5.0]), np.array([5.0])) == niveau).all()                 # niveaux intacts


def test_depot_application_au_pas_et_journal():
    f, _ = fournisseur()
    monde = Monde(environnement=f)
    for _ in range(4):
        monde.avancer()
    monde.regler_portes(["Q", "P"])
    assert monde.portes_forcees == frozenset() and monde.journal_portes == []        # déposé, pas accepté
    assert monde.portes_forcees_retenues() == frozenset({"P", "Q"})
    assert monde.environnement_effectif().portes_forcees == frozenset()
    monde.avancer()
    assert monde.journal_portes == [(4, ["P", "Q"])]                                  # triés
    assert monde.environnement_effectif().portes_forcees == frozenset({"P", "Q"})
    monde.regler_portes([])
    monde.avancer()
    assert monde.journal_portes[-1] == (5, []) and monde.environnement_effectif().portes_forcees == frozenset()


def test_id_inconnu_refuse_sans_rien_deposer():
    f, _ = fournisseur()
    monde = Monde(environnement=f)
    with pytest.raises(ValueError, match="X"):
        monde.regler_portes(["P", "X"])
    monde.avancer()
    assert monde.journal_portes == [] and monde.portes_forcees == frozenset()
    with pytest.raises(ValueError):
        Monde().regler_portes(["P"])                                                  # fournisseur sans portes


def test_instantane_restauration_et_troncature():
    f, _ = fournisseur()
    monde = Monde(environnement=f)
    monde.regler_portes(["P"])
    monde.avancer()                                                                   # accepté au pas 0
    monde.regler_portes(["Q"])                                                        # en attente
    pris = monde.instantane()
    monde.avancer()
    monde.avancer()
    monde.regler_portes([])
    monde.avancer()
    monde.restaurer(pris)
    assert monde.portes_forcees == frozenset({"P"}) and monde.journal_portes == [(0, ["P"])]
    assert monde.portes_forcees_retenues() == frozenset({"Q"})
    monde.avancer()
    assert monde.portes_forcees == frozenset({"Q"}) and monde.journal_portes == [(0, ["P"]), (1, ["Q"])]


def test_amorce_par_le_scenario():
    monde = Monde(reglages_environnement=ReglagesEnvironnement(portes_forcees=frozenset({"P"})))
    assert monde.portes_forcees == frozenset({"P"})
    assert monde.environnement_effectif().portes_forcees == frozenset({"P"})
    assert dataclasses.replace(ReglagesEnvironnement()).portes_forcees == frozenset()


def test_genre_portes_rejoue():
    assert "portes" in GENRES_JOURNAL


def test_journal_portes_lu_et_mal_forme_refuse(tmp_path):
    from pytheas.outils.rejouer import ErreurRejeu, _lire_journal
    ok = tmp_path / "ordres.jsonl"
    ok.write_text('{"pas":0,"genre":"portes","forcees":["P"]}\n{"pas":5,"genre":"portes","forcees":[]}\n', encoding="utf-8")
    entrees = _lire_journal(ok, [])
    f, _ = fournisseur()
    monde = Monde(environnement=f)
    monde.regler_portes(entrees[0]["forcees"])
    assert [e["forcees"] for e in entrees] == [["P"], []]
    mal = tmp_path / "mal.jsonl"
    mal.write_text('{"pas":0,"genre":"portes","forcees":3}\n{"pas":1,"genre":"portes","forcees":[]}\n', encoding="utf-8")
    with pytest.raises(ErreurRejeu, match="mal formée"):
        _lire_journal(mal, [])


def _serveur_et_message(monkeypatch):
    """Serveur factice (seule la méthode `_environnement` est réelle) sur un Monde en exercice, marée réglable."""
    from pytheas.serveur import reseau
    f, _ = fournisseur()
    monde = Monde(environnement=f)
    neuf, _ = fournisseur()
    monkeypatch.setattr(reseau, "reglage_instructeur", lambda *a: (neuf, {"maree_coefficient": 95.0,
                                                                          "maree_pm": "2026-06-21T06:00:00Z"}))
    journal = []
    serveur = types.SimpleNamespace(
        salle=types.SimpleNamespace(etat=reseau.EXERCICE_EN_COURS), boucle=types.SimpleNamespace(monde=monde),
        statistiques=types.SimpleNamespace(environnements=0), _environnement_accepte=ReglagesEnvironnement(),
        _journal=journal.append)
    appel = lambda forcees: reseau.ServeurReseau._environnement(
        serveur, types.SimpleNamespace(nom="t"),
        {"type": "environnement", "maree": {"coefficient": 95, "pm": "2026-06-21T06:00:00Z"}, "portes_forcees": forcees},
        1)
    return monde, f, neuf, appel


def test_maree_et_portes_dans_un_meme_message(monkeypatch):
    monde, ancien, neuf, appel = _serveur_et_message(monkeypatch)
    appel(["P"])
    assert monde.environnement is ancien and monde.portes_forcees == frozenset()    # déposés, pas appliqués
    monde.avancer()
    assert monde.environnement is neuf and monde.portes_forcees == frozenset({"P"})  # les deux, au même pas
    assert monde.journal_maree[0][0] == monde.journal_portes[0][0]


def test_porte_inconnue_refuse_aussi_la_maree(monkeypatch):
    from pytheas.commun.protocole import ErreurProtocole
    monde, ancien, _, appel = _serveur_et_message(monkeypatch)
    with pytest.raises(ErreurProtocole, match="X"):
        appel(["P", "X"])
    monde.avancer()
    assert monde.environnement is ancien and monde.journal_maree == []
    assert monde.portes_forcees == frozenset() and monde.journal_portes == []


def test_reglage_journalise_avec_des_portes_forcees():
    """Le réglage de vent déposé avec des portes forcées s'écrit au journal (les portes ont leur genre `portes`)."""
    import json
    from pytheas.serveur.journaux import JournauxSession, ORDRES

    lignes = []
    session = JournauxSession.__new__(JournauxSession)
    session.reglages = 0
    session._ecrivain = types.SimpleNamespace(ajouter=lambda fichier, texte: lignes.append((fichier, texte)))
    for forcees in (frozenset({"P", "Q"}), frozenset()):
        session._ecrire_reglage(7, ReglagesEnvironnement(vent_vitesse=5.0, portes_forcees=forcees))
    assert [f for f, _ in lignes] == [ORDRES, ORDRES]
    for _, texte in lignes:
        ligne = json.loads(texte)
        assert ligne["genre"] == "environnement" and ligne["pas"] == 7
        assert "portes_forcees" not in ligne["reglages"] and ligne["reglages"]["vent_vitesse"] == 5.0

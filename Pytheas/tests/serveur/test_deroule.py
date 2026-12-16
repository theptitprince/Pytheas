# ETDEL © 2026 — tests du serveur : déroulé d'un exercice, disposition des cabines figée, trafic en pause
"""Déroulé d'un exercice au poste instructeur (docs/50_postes.md § 10.2, § 11.11).

Charger le monde établit le ferry de 215 m à sa vitesse (une dizaine de secondes) : les tests qui chargent sont lents."""

from __future__ import annotations

import pytest

from .conftest import CIBLE_E, CIBLE_N, NAVIRE

DISPOSITION = {"oeil": {"x": 0.0, "y": 0.0, "hauteur": 1.2}, "places": []}
# Eau libre de la rade de la zone d'essai, à 1 km au Nord du navire propre (n = 2 500, e = 4 000).
CIBLE = {"nom": "cible", "modele": "kvlcc2", "n": CIBLE_N, "e": CIBLE_E, "cap": 1.5708, "vitesse": 3.0}


def _charger(instructeur) -> None:
    """Charger : exercice ouvert, temps figé, pas encore déclenché."""
    assert instructeur.envoyer("exercice", action="lancer")["type"] == "accuse"
    instructeur.jusqua(lambda c: c.salle["etat"] == "en_cours")


def _lancer_puis_pause(instructeur) -> None:
    _charger(instructeur)
    assert instructeur.envoyer("exercice", action="declencher")["type"] == "accuse"
    assert instructeur.temps_avance()
    assert instructeur.envoyer("simulation", pause=True)["type"] == "accuse"
    assert instructeur.temps_fige()


def test_preparation_ordres_refuses(salle_preparation):
    """§ 10.2 : en préparation, aucun monde chargé : la cabine ne conduit pas encore."""
    serveur, instructeur = salle_preparation
    assert instructeur.salle["etat"] == "preparation" and instructeur.salle["declenche"] is False
    cabine = serveur.cabine("tout_en_un")
    assert cabine.envoyer("ordres", navire=NAVIRE, ordres={"barre": 0.0})["type"] == "erreur"


@pytest.mark.lent
def test_charger_fige_le_temps_et_admet_les_ordres(salle_preparation):
    """§ 10.2, déroulé 3 : au chargement le temps reste figé ; les cabines règlent leurs commandes (ordres déposés)."""
    serveur, instructeur = salle_preparation
    cabine = serveur.cabine("tout_en_un")
    _charger(instructeur)
    assert instructeur.salle["declenche"] is False
    assert instructeur.pas() == 0 and instructeur.temps_fige()
    reponse = cabine.envoyer("ordres", navire=NAVIRE, ordres={"barre": 0.1})
    assert reponse["type"] == "accuse", reponse
    assert instructeur.pas() == 0


@pytest.mark.lent
def test_lancer_pause_reprise(salle_preparation):
    """§ 10.2, déroulé 4 : Lancer / Pause ne fait que démarrer ou figer le chrono ; Décharger ramène en préparation."""
    _, instructeur = salle_preparation
    _charger(instructeur)
    assert instructeur.envoyer("exercice", action="declencher")["type"] == "accuse"
    instructeur.jusqua(lambda c: c.salle["declenche"])
    assert instructeur.temps_avance()
    assert instructeur.envoyer("simulation", pause=True)["type"] == "accuse"
    assert instructeur.temps_fige()
    fige = instructeur.pas()
    assert fige > 0
    assert instructeur.envoyer("simulation", pause=False)["type"] == "accuse"
    assert instructeur.temps_avance() and instructeur.pas() > fige      # le chrono repart d'où il était
    assert instructeur.envoyer("exercice", action="arreter")["type"] == "accuse"
    instructeur.jusqua(lambda c: c.salle["etat"] == "preparation")
    assert instructeur.salle["declenche"] is False


def test_lancer_sans_navire_refuse(salle_preparation):
    """§ 10.2 : rien à charger sans navire (préparation vide) : le lancement est refusé, le serveur reste en
    préparation."""
    serveur, instructeur = salle_preparation
    vide = dict(serveur.preparation_origine, navires=[])
    assert instructeur.envoyer("preparation", preparation=vide)["type"] == "accuse"
    assert instructeur.envoyer("exercice", action="lancer")["type"] == "erreur"
    assert instructeur.salle["etat"] == "preparation"


@pytest.mark.lent
def test_disposition_des_cabines_figee_monde_charge(salle_preparation):
    """§ 10.2, § 11.11 : la disposition des cabines se change en préparation, est figée pendant que le monde est
    chargé (dès le chargement, avant même le lancement du chrono), et se change de nouveau après Décharger."""
    _, instructeur = salle_preparation
    disposer = dict(action="disposer", cabine="Cabine 1", disposition=DISPOSITION)
    assert instructeur.envoyer("configurateur", **disposer)["type"] == "accuse"
    _charger(instructeur)
    assert instructeur.envoyer("configurateur", **disposer)["type"] == "erreur"
    assert instructeur.envoyer("exercice", action="declencher")["type"] == "accuse"
    assert instructeur.envoyer("configurateur", **disposer)["type"] == "erreur"
    assert instructeur.envoyer("simulation", pause=True)["type"] == "accuse"
    assert instructeur.envoyer("configurateur", **disposer)["type"] == "erreur"
    assert instructeur.envoyer("exercice", action="arreter")["type"] == "accuse"
    instructeur.jusqua(lambda c: c.salle["etat"] == "preparation")
    assert instructeur.envoyer("configurateur", **disposer)["type"] == "accuse"


@pytest.mark.lent
def test_trafic_ajoute_en_pause_present_a_la_reprise(salle_preparation):
    """§ 10.2 : trafic ajouté en pause ; à la reprise le serveur continue et le navire est au monde."""
    serveur, instructeur = salle_preparation
    _lancer_puis_pause(instructeur)
    reponse = instructeur.envoyer("pnj", action="ajouter", navire=CIBLE)
    assert reponse["type"] == "accuse", reponse
    assert instructeur.envoyer("simulation", pause=False)["type"] == "accuse"
    assert instructeur.temps_avance() and serveur.proc.poll() is None
    assert instructeur.navires_au_monde() == [NAVIRE, "cible"]


@pytest.mark.lent
def test_trafic_retire_en_marche(salle_preparation):
    """§ 10.2 : en direct, l'instructeur ajoute ou retire du trafic ; le serveur continue."""
    serveur, instructeur = salle_preparation
    _charger(instructeur)
    assert instructeur.envoyer("exercice", action="declencher")["type"] == "accuse"
    assert instructeur.envoyer("pnj", action="ajouter", navire=CIBLE)["type"] == "accuse"
    assert instructeur.temps_avance()
    assert instructeur.navires_au_monde() == [NAVIRE, "cible"]
    reponse = instructeur.envoyer("pnj", action="retirer", nom="cible")
    assert reponse["type"] == "accuse", reponse
    assert instructeur.temps_avance() and instructeur.temps_avance() and serveur.proc.poll() is None
    assert instructeur.navires_au_monde() == [NAVIRE]


@pytest.mark.lent
def test_trafic_ajoute_deplace_retire_en_pause(salle_preparation):
    """§ 10.2 : tout se modifie à tout moment, en pause ou non : trafic ajouté, déplacé puis retiré dans la même
    pause ; à la reprise le serveur continue, sans ce navire (cas qui a déjà planté : navire retiré)."""
    serveur, instructeur = salle_preparation
    _lancer_puis_pause(instructeur)
    reponse = instructeur.envoyer("pnj", action="ajouter", navire=CIBLE)
    assert reponse["type"] == "accuse", reponse
    reponse = instructeur.envoyer("deplacer", navire="cible", n=CIBLE_N + 100.0, e=CIBLE_E + 100.0, cap=0.0, vitesse=2.0)
    assert reponse["type"] == "accuse", reponse
    reponse = instructeur.envoyer("pnj", action="retirer", nom="cible")
    assert reponse["type"] == "accuse", reponse
    assert instructeur.envoyer("simulation", pause=False)["type"] == "accuse"
    assert instructeur.temps_avance() and instructeur.temps_avance()
    assert serveur.proc.poll() is None
    assert instructeur.navires_au_monde() == [NAVIRE]


@pytest.mark.lent
def test_navire_de_cabine_deplace_en_pause(salle_preparation):
    """§ 10.2 : déplacement d'un navire, n'importe lequel, en pause ; le serveur continue à la reprise."""
    serveur, instructeur = salle_preparation
    _lancer_puis_pause(instructeur)
    reponse = instructeur.envoyer("deplacer", navire=NAVIRE, n=CIBLE_N, e=CIBLE_E, cap=0.0)
    assert reponse["type"] == "accuse", reponse
    assert instructeur.envoyer("simulation", pause=False)["type"] == "accuse"
    assert instructeur.temps_avance() and serveur.proc.poll() is None

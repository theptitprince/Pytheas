# ETDEL © 2026 — tests du serveur : rôles des sessions, poste instructeur unique, version du protocole
"""Rôles et présentation (docs/00_cadre.md § 4.2, § 4.4 ; docs/50_postes.md § 10.2, § 11.8)."""

from __future__ import annotations

import pytest

from . import conftest
from .conftest import NAVIRE


def test_role_cabine_accorde(serveur):
    """§ 4.2 : une cabine commande un navire ; le rôle accordé est dit à la connexion."""
    cabine = serveur.cabine("conning")
    assert cabine.bienvenue["role"] == "cabine"
    assert cabine.bienvenue["navire_joue"] == NAVIRE


def test_role_instructeur_accorde(serveur):
    """§ 4.2 : le poste instructeur est admis sans clé ; il ne conduit aucun navire."""
    instructeur = serveur.instructeur()
    assert instructeur.bienvenue["role"] == "instructeur"
    assert instructeur.bienvenue["navire_joue"] == ""


@pytest.mark.parametrize("role", ["observateur", "poste", "supervision", "Instructeur", ""])
def test_autre_role_refuse(serveur, role):
    """§ 4.2 : cabine et instructeur seulement ; tout autre rôle est refusé, puis la connexion fermée."""
    client = serveur.client(role=role)
    assert client.refus is not None and client.refus["type"] == "refus"
    assert client.ferme_par_serveur()


@pytest.mark.parametrize("fenetre, remplacant", [("ais", "fa170"), ("anemometre", "rd33"), ("magnetique", "gyro"),
                                                  ("gps", "gp170"), ("loch", "ds80"), ("sondeur", "fe700"),
                                                  ("pilote", "navipilot"), ("gyro,ais", "fa170")])
def test_role_de_fenetre_retire_refuse(serveur, fenetre, remplacant):
    """§ 6.8 (Furuno partout) : un rôle retiré est refusé avec celui qui le remplace."""
    client = serveur.cabine(fenetre)
    assert client.refus is not None and remplacant in client.refus["message"]


def test_un_seul_poste_instructeur(serveur):
    """§ 10.2, § 4.2 : un seul poste instructeur actif à la fois ; le second est refusé tant que le premier est
    connecté."""
    serveur.instructeur()
    second = serveur.client(role="instructeur")
    assert second.refus is not None and second.refus["type"] == "refus"
    assert "un seul à la fois" in second.refus["message"]


def test_poste_instructeur_ferme_puis_rouvert(serveur):
    """§ 10.2 : le poste instructeur se ferme et se rouvre autant qu'on veut, sans rien passer au serveur."""
    for _ in range(3):
        poste = serveur.instructeur(suivi=False)
        assert poste.bienvenue is not None and poste.bienvenue["role"] == "instructeur", poste.refus
        poste.fermer()


def test_poste_instructeur_anterieur_avec_cle_admis(serveur):
    """PROTOCOLE_RESEAU.md, règle 5 : un poste d'une version antérieure qui envoie encore `cle` est admis (champ
    inconnu ignoré)."""
    poste = serveur.instructeur(cle="0f1e2d3c4b5a69788796a5b4c3d2e1f0")
    assert poste.bienvenue is not None and poste.bienvenue["role"] == "instructeur", poste.refus


@pytest.mark.parametrize("version", [0, 2])
def test_version_du_protocole_differente_refusee(serveur, monkeypatch, version):
    """§ 4.4 : version du protocole vérifiée à la connexion ; différente : refus, puis fermeture."""
    monkeypatch.setattr(conftest, "PROTOCOLE", version)
    client = serveur.cabine("conning")
    assert client.refus is not None and client.refus["type"] == "refus"
    assert client.ferme_par_serveur()


def test_version_du_protocole_annoncee(serveur):
    """§ 4.4 : PROTOCOLE vaut 1, annoncé dans la bienvenue."""
    assert serveur.cabine("clinometre").bienvenue["protocole"] == 1


@pytest.mark.parametrize("message", [
    {"type": "simulation", "pause": True},
    {"type": "simulation", "acceleration": 5.0},
    {"type": "environnement", "vent": {"vitesse": 10.0, "direction": 0.0}},
    {"type": "exercice", "action": "arreter"},
    {"type": "scenario", "action": "charger", "nom": "essai_ferry_215_petits_fonds"},
    {"type": "arret_serveur"},
], ids=lambda m: "{}_{}".format(m["type"], next(iter(c for c in m if c != "type"), "")))
def test_cabine_ne_regle_pas_l_exercice(serveur, message):
    """§ 11.8 : une cabine conduit et affiche : ni environnement, ni pause, ni accélération, ni choix du scénario,
    ni arrêt (essayé depuis la tout-en-un, la fenêtre qui a le plus de droits)."""
    cabine = serveur.cabine("tout_en_un")
    champs = {c: v for c, v in message.items() if c != "type"}
    assert cabine.envoyer(message["type"], **champs)["type"] == "erreur"
    assert serveur.proc.poll() is None

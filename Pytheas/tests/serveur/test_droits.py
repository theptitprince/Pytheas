# ETDEL © 2026 — tests du serveur : droits de conduite (poste instructeur, rôles de fenêtre, tout-en-un exclusive)
"""Droits vérifiés par le serveur (docs/50_postes.md § 10.2, § 11.1, § 11.8)."""

from __future__ import annotations

import pytest

from .conftest import NAVIRE

# § 11.8 : conduite : tout_en_un, conning, vue_conning, conduite ; toute autre fenêtre affiche seulement.
FENETRES_SANS_CONDUITE = ["vue3d", "sondeur", "feux", "signaux", "vue", "mouillage", "amarrage", "gps", "gyro", "fa170",
                          "fe700", "nl95", "ecdis", "radar", "sondeur,feux"]
FENETRES_DE_CONDUITE = ["conning", "vue_conning", "conduite", "conduite,sondeur"]
ORDRES_NEUTRES = {"barre": 0.0}


@pytest.mark.parametrize("ordres", [{"barre": 0.1}, {"pas": 0.2}, {"propulseur": 0.5}], ids=lambda o: next(iter(o)))
def test_instructeur_ne_donne_aucun_ordre(serveur, ordres):
    """§ 10.2 : le poste instructeur ne prend jamais la commande d'un navire conduit par une cabine : ni barre, ni
    machine, ni propulseur."""
    instructeur = serveur.instructeur()
    assert instructeur.envoyer("ordres", navire=NAVIRE, ordres=ordres)["type"] == "erreur"


@pytest.mark.parametrize("groupe", ["", "machines", "safrans", "propulseurs"])
def test_instructeur_ne_prend_pas_la_commande(serveur, groupe):
    """§ 10.2 : prise de commande refusée au poste instructeur ; aucun groupe ne lui revient."""
    instructeur = serveur.instructeur()
    temoin = serveur.cabine("sondeur")
    assert instructeur.envoyer("commande", navire=NAVIRE, groupe=groupe)["type"] == "erreur"
    assert temoin.envoyer("vue", navire=NAVIRE)["type"] == "erreur"     # échange de garde : tout a été traité
    assert temoin.commande is None or not any(temoin.commande["groupes"].values())


@pytest.mark.parametrize("fenetre", FENETRES_SANS_CONDUITE + ["pilote", "navipilot"])
def test_fenetre_d_affichage_ordres_refuses(serveur, fenetre):
    """§ 11.8 : seules les fenêtres qui conduisent donnent des ordres ; vue, instrument, appareil : refus."""
    cabine = serveur.cabine(fenetre)
    assert cabine.refus is None, cabine.refus
    assert cabine.envoyer("ordres", navire=NAVIRE, ordres=ORDRES_NEUTRES)["type"] == "erreur"


@pytest.mark.parametrize("fenetre", FENETRES_SANS_CONDUITE)
@pytest.mark.parametrize("groupe", ["", "machines"])
def test_fenetre_d_affichage_prise_de_commande_refusee(serveur, fenetre, groupe):
    """§ 11.8, § 11.12 : une fenêtre de vue ou d'instrument ne prend pas la commande ; le groupe reste vacant."""
    conning = serveur.cabine("conning")
    cabine = serveur.cabine(fenetre)
    assert cabine.envoyer("commande", navire=NAVIRE, groupe=groupe)["type"] == "erreur"
    assert conning.envoyer("ordres", navire=NAVIRE, ordres={"pas": 0.4})["type"] == "erreur"    # toujours vacant
    assert conning.commande is None or not any(conning.commande["groupes"].values())


@pytest.mark.parametrize("fenetre", FENETRES_DE_CONDUITE)
def test_fenetre_de_conduite_conduit(serveur, fenetre):
    """§ 11.8 : conning, vue_conning et conduite (seule ou en onglet) prennent la commande et donnent des ordres."""
    cabine = serveur.cabine(fenetre)
    assert cabine.envoyer("commande", navire=NAVIRE, groupe="safrans")["type"] == "accuse"
    assert cabine.envoyer("ordres", navire=NAVIRE, ordres=ORDRES_NEUTRES)["type"] == "accuse"


def test_ordres_pour_un_autre_navire_refuses(serveur):
    """§ 4.2 : une cabine commande son navire, pas un autre."""
    cabine = serveur.cabine("tout_en_un")
    assert cabine.envoyer("ordres", navire="autre", ordres=ORDRES_NEUTRES)["type"] == "erreur"


def test_tout_en_un_refusee_si_navire_deja_suivi(serveur):
    """§ 11.1 : la tout-en-un est exclusive : refusée si une autre fenêtre suit déjà le navire."""
    serveur.cabine("sondeur")
    tout_en_un = serveur.cabine("tout_en_un")
    assert tout_en_un.refus is not None and tout_en_un.refus["type"] == "refus"
    assert tout_en_un.ferme_par_serveur()


@pytest.mark.parametrize("fenetre", ["conning", "vue3d", "sondeur", "tout_en_un"])
def test_aucune_fenetre_ne_suit_le_navire_d_une_tout_en_un(serveur, fenetre):
    """§ 11.1 : aucune autre fenêtre ne peut suivre le navire d'une tout-en-un ensuite."""
    assert serveur.cabine("tout_en_un").refus is None
    autre = serveur.cabine(fenetre)
    assert autre.refus is not None and autre.refus["type"] == "refus"


def test_tout_en_un_exclusive_au_message_cabine(serveur):
    """§ 11.1 : même règle pour une fenêtre qui choisit son navire après le bonjour ; elle reste sans navire."""
    assert serveur.cabine("tout_en_un").refus is None
    autre = serveur.cabine("conning", navire="")
    assert autre.refus is None and autre.bienvenue["navire_joue"] == ""
    assert autre.envoyer("cabine", navire=NAVIRE)["type"] == "erreur"
    assert autre.envoyer("commande", navire=NAVIRE, groupe="machines")["type"] == "erreur"


def test_tout_en_un_tient_tous_les_groupes(serveur):
    """§ 11.1, § 11.12 : la tout-en-un tient tous les groupes d'organes, sans prise de commande."""
    tout_en_un = serveur.cabine("tout_en_un")
    reponse = tout_en_un.envoyer("ordres", navire=NAVIRE, ordres={"barre": 0.0, "pas": 0.4, "propulseur": 0.0})
    assert reponse["type"] == "accuse", reponse
    instructeur = serveur.instructeur()
    (fenetre,) = [f for f in instructeur.salle["fenetres"] if f["id"] == tout_en_un.bienvenue["fenetre_id"]]
    assert fenetre["groupes"] == ["machines", "safran_babord", "safran_tribord", "propulseurs"]

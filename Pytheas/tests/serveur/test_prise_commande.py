# ETDEL © 2026 — tests du serveur : prise de commande organe par organe (groupes, transfert, fermeture du poste)
"""Prise de commande par groupe d'organes (docs/50_postes.md § 11.12, § 12 ; docs/00_cadre.md § 4.2)."""

from __future__ import annotations

import pytest

from .conftest import NAVIRE

# § 11.12 : Côte d'Opale, les cinq boutons : machines, chaque safran (la synchro est locale à la fenêtre), propulseurs.
GROUPES_COTE_D_OPALE = ["machines", "safran_babord", "safran_tribord", "propulseurs"]
ORDRE_DU_GROUPE = {"machines": {"pas": 0.4}, "safran_babord": {"barre_babord": 0.0},
                   "safran_tribord": {"barre_tribord": 0.0}, "propulseurs": {"propulseur": 0.0}}


def _prendre(cabine, groupe: str) -> dict:
    """Prise de commande acceptée ; rend l'état du poste aux commandes publié ensuite."""
    reponse = cabine.envoyer("commande", navire=NAVIRE, groupe=groupe)
    assert reponse["type"] == "accuse", reponse
    moi = cabine.bienvenue["fenetre_id"]
    cabine.jusqua(lambda c: c.commande is not None and (moi in c.commande["groupes"].values()))
    return cabine.commande["groupes"]


def _tenus(groupes: dict, cabine) -> list[str]:
    return [groupe for groupe, poste in groupes.items() if poste == cabine.bienvenue["fenetre_id"]]


def test_groupes_du_navire(serveur):
    """§ 11.12 : groupes du Côte d'Opale, dans l'ordre du navire, seulement ceux qui lui servent."""
    conning = serveur.cabine("conning")
    assert [s["nom"] for s in conning.navires["navires"][0]["safrans"]] == ["babord", "tribord"]
    assert list(_prendre(conning, "machines")) == GROUPES_COTE_D_OPALE


def test_groupe_inconnu_refuse(serveur):
    """§ 11.12 : on ne prend que les groupes du navire (le Côte d'Opale n'a pas de barre commune)."""
    conning = serveur.cabine("conning")
    assert conning.envoyer("commande", navire=NAVIRE, groupe="barre")["type"] == "erreur"
    assert conning.envoyer("commande", navire=NAVIRE, groupe="guindeau")["type"] == "erreur"


def test_tout_est_vacant_au_depart(serveur):
    """§ 11.12 : au départ, personne n'a la commande : la première fenêtre de conduite ne tient rien."""
    conning = serveur.cabine("conning")
    instructeur = serveur.instructeur()
    (fenetre,) = [f for f in instructeur.salle["fenetres"] if f["id"] == conning.bienvenue["fenetre_id"]]
    assert fenetre["groupes"] == [] and fenetre["commande"] is False
    assert conning.commande is None or not any(conning.commande["groupes"].values())


@pytest.mark.parametrize("groupe", GROUPES_COTE_D_OPALE)
def test_ordre_refuse_sans_la_commande(serveur, groupe):
    """§ 11.12 : le serveur refuse les ordres d'un groupe non tenu (tout vacant : chaque organe)."""
    conning = serveur.cabine("conning")
    assert conning.envoyer("ordres", navire=NAVIRE, ordres=ORDRE_DU_GROUPE[groupe])["type"] == "erreur"


@pytest.mark.parametrize("groupe", GROUPES_COTE_D_OPALE)
def test_un_groupe_pris_ne_donne_que_ses_organes(serveur, groupe):
    """§ 11.12 : la commande se prend organe par organe : le groupe pris est commandé, les autres restent refusés."""
    conning = serveur.cabine("conning")
    assert _tenus(_prendre(conning, groupe), conning) == [groupe]
    for autre, ordres in ORDRE_DU_GROUPE.items():
        attendu = "accuse" if autre == groupe else "erreur"
        assert conning.envoyer("ordres", navire=NAVIRE, ordres=ordres)["type"] == attendu, autre


def test_ordres_meles_refuses_en_entier(serveur):
    """§ 11.12 : un message qui porte un ordre d'un groupe non tenu est refusé (la barre commune demande les deux
    safrans)."""
    conning = serveur.cabine("conning")
    _prendre(conning, "safran_babord")
    assert conning.envoyer("ordres", navire=NAVIRE, ordres={"barre": 0.0})["type"] == "erreur"
    assert conning.envoyer("ordres", navire=NAVIRE, ordres={"barre_babord": 0.0, "pas": 0.4})["type"] == "erreur"


def test_bouton_safrans_prend_tous_les_safrans(serveur):
    """§ 11.12 : SYNCHRO (et le pilote) : pour le serveur, le bouton prend les deux safrans, rien d'autre."""
    conning = serveur.cabine("conning")
    assert _tenus(_prendre(conning, "safrans"), conning) == ["safran_babord", "safran_tribord"]
    assert conning.envoyer("ordres", navire=NAVIRE, ordres={"barre": 0.0})["type"] == "accuse"


def test_un_appui_repete_ne_rend_pas_la_commande(serveur):
    """§ 11.12, § 12 : rien ne bascule : un appui prend toujours la commande, même répété."""
    conning = serveur.cabine("conning")
    _prendre(conning, "machines")
    assert conning.envoyer("commande", navire=NAVIRE, groupe="machines")["type"] == "accuse"
    assert conning.envoyer("ordres", navire=NAVIRE, ordres={"pas": 0.4})["type"] == "accuse"
    assert _tenus(conning.commande["groupes"], conning) == ["machines"]


def test_un_groupe_pris_par_une_autre_fenetre_change_de_main(serveur):
    """§ 11.12 : la commande se perd quand un autre poste la prend ; les autres groupes ne bougent pas."""
    a, b = serveur.cabine("conning"), serveur.cabine("conduite")
    _prendre(a, "machines")
    _prendre(a, "safran_babord")
    groupes = _prendre(b, "machines")
    assert groupes["machines"] == b.bienvenue["fenetre_id"]
    assert groupes["safran_babord"] == a.bienvenue["fenetre_id"]
    assert a.envoyer("ordres", navire=NAVIRE, ordres={"pas": 0.4})["type"] == "erreur"
    assert a.envoyer("ordres", navire=NAVIRE, ordres={"barre_babord": 0.0})["type"] == "accuse"
    assert b.envoyer("ordres", navire=NAVIRE, ordres={"pas": 0.4})["type"] == "accuse"


def test_synchro_perdue_safran_par_safran(serveur):
    """§ 11.12 : pendant la synchro de A, B prend le tribord : A garde le bâbord."""
    a, b = serveur.cabine("conning"), serveur.cabine("conning")
    _prendre(a, "safrans")
    groupes = _prendre(b, "safran_tribord")
    assert _tenus(groupes, a) == ["safran_babord"] and _tenus(groupes, b) == ["safran_tribord"]


def test_etat_commande_a_toutes_les_fenetres_du_navire(serveur):
    """§ 11.12 : plusieurs postes se partagent un navire et voient la même chose : `etat_commande` à chaque fenêtre du
    navire, celles qui ne conduisent pas et celle qui arrive ensuite comprises."""
    conning, sondeur = serveur.cabine("conning"), serveur.cabine("sondeur")
    groupes = _prendre(conning, "propulseurs")
    moi = conning.bienvenue["fenetre_id"]
    assert groupes == {"machines": "", "safran_babord": "", "safran_tribord": "", "propulseurs": moi}
    sondeur.jusqua(lambda c: c.commande is not None)
    assert sondeur.commande == {"type": "etat_commande", "navire": NAVIRE, "groupes": groupes}
    arrivee = serveur.cabine("vue3d")
    arrivee.jusqua(lambda c: c.commande is not None)
    assert arrivee.commande["groupes"] == groupes


def test_groupes_publies_au_poste_instructeur(serveur):
    """§ 10.2, § 11.12 : le poste instructeur voit les groupes tenus par chaque fenêtre (`salle.fenetres[].groupes`)."""
    conning = serveur.cabine("conning")
    _prendre(conning, "machines")
    _prendre(conning, "propulseurs")
    instructeur = serveur.instructeur()
    (fenetre,) = [f for f in instructeur.salle["fenetres"] if f["id"] == conning.bienvenue["fenetre_id"]]
    assert fenetre["groupes"] == ["machines", "propulseurs"] and fenetre["commande"] is True


def test_fermeture_du_poste_groupe_vacant(serveur):
    """§ 11.12, § 12 : le poste qui se ferme laisse ses groupes vacants ; les autres l'apprennent, et l'ordre d'une
    fenêtre restée là est toujours refusé (personne n'hérite de la commande)."""
    a, b = serveur.cabine("conning"), serveur.cabine("conning")
    _prendre(a, "machines")
    _prendre(b, "safran_babord")
    a.fermer()
    b.jusqua(lambda c: c.commande["groupes"]["machines"] == "")
    assert _tenus(b.commande["groupes"], b) == ["safran_babord"]
    assert b.envoyer("ordres", navire=NAVIRE, ordres={"pas": 0.4})["type"] == "erreur"

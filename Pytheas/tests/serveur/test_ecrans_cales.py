# ETDEL © 2026 — tests du serveur : fenêtre Instruments calée au configurateur (ses onglets, son identité)
"""Séance d'ETDEL du 14/12/2026 : « si on les fixe dans l'instructeur, les onglets ne suivent pas » (docs/50_postes.md
§ 10, § 11.11). Une fenêtre calée montre les onglets de sa place dès le monde chargé, sans bascule oubliée ; deux
fenêtres d'un même écran se calent dans la même cabine ; une fenêtre relancée retrouve sa place."""

import json

import pytest

from pytheas.commun.chemins import RACINE_BIBLIOTHEQUE
from pytheas.commun.protocole import FENETRES_RETIREES, roles_fenetre
from pytheas.serveur.cabines import (
    Cabines, ErreurCabines, ecrire_configuration, identifiant_ecran, lire_configuration, motif_roles,
)

ONGLETS = "conduite,navipilot,fe700,gp170"
ANNONCE = dict(poste="PC-CALE", appareil="a1b2c3d4e5f60718", ecran=1, largeur=1920, hauteur=1080,
               application="instruments", plateforme="windows", libre=False)
BASE = "PC-CALE#1@1920x1080"


def _place(nom, ident, roles, **champs):
    return {"nom": nom, "ident": ident, "roles": roles, "x": 0.0, "y": 0.8, "largeur": 0.5, "hauteur": 0.3, **champs}


def _disposition(*places):
    return {"oeil": {"x": 0.0, "y": 0.0, "hauteur": 1.2}, "places": list(places)}


def _affectation(client, **champs):
    """Dernière affectation reçue qui a ces champs (lue au besoin)."""
    for message in reversed(client.recus):
        if message["type"] == "affectation" and all(message.get(c) == v for c, v in champs.items()):
            return message
    return client.attendre("affectation", **champs)


def test_onglets_cales_montres_au_lancement_et_suivis(salle_preparation):
    """Écran placé et jamais basculé : en configuration pendant la préparation, ses onglets dès l'exercice lancé (la
    bascule y est refusée) ; en attente à l'arrêt, il reprend au rechargement ce qui est alors coché ; une fenêtre libre
    garde son rôle."""
    serveur, instructeur = salle_preparation
    cabine = instructeur.salle["preparation"]["navires"][0]["cabine"]
    calee, libre = serveur.cabine("ecran", navire=None), serveur.cabine("gyro,clinometre")
    for fenetre, annonce in ((calee, ANNONCE), (libre, {**ANNONCE, "ecran": 0, "libre": True})):
        fenetre._abonner()
        assert fenetre.envoyer("ecran", **annonce)["type"] == "accuse"

    def configurer(action, **champs):
        return instructeur.envoyer("configurateur", action=action, cabine=cabine, **champs)["type"]
    assert configurer("disposer", disposition=_disposition(_place("i", BASE, "conning"))) == "accuse"
    assert _affectation(calee, roles="conning")["mode"] == "configuration"
    assert configurer("disposer", disposition=_disposition(_place("i", BASE, ONGLETS))) == "accuse"
    assert instructeur.envoyer("exercice", action="lancer")["type"] == "accuse"
    assert _affectation(calee, mode="simulation")["roles"] == ONGLETS
    assert configurer("basculer", mode="configuration") == "erreur"           # disposition toujours figée
    # Relancée pendant l'exercice : ses onglets aussitôt.
    calee.fermer()
    relancee = serveur.cabine("ecran", navire=None)
    relancee._abonner()
    assert relancee.envoyer("ecran", **ANNONCE, reprise=BASE)["type"] == "accuse"
    assert _affectation(relancee, ident=BASE)["mode"] == "simulation"
    assert instructeur.envoyer("exercice", action="arreter")["type"] == "accuse"
    assert configurer("disposer", disposition=_disposition(_place("i", BASE, "gp170,rd33"))) == "accuse"
    assert _affectation(relancee, roles="gp170,rd33")["mode"] == "configuration"      # écran d'attente (16/12/2026)
    assert instructeur.envoyer("exercice", action="lancer")["type"] == "accuse"
    assert _affectation(relancee, mode="simulation", roles="gp170,rd33")
    assert instructeur.envoyer("exercice", action="arreter")["type"] == "accuse"
    # Rôles retirés (§ 6.8) : au rechargement, la fenêtre reprend les appareils qui les remplacent.
    assert configurer("disposer", disposition=_disposition(_place("i", BASE, "gyro,pilote,sondeur,gps,loch"))) == "accuse"
    assert instructeur.envoyer("exercice", action="lancer")["type"] == "accuse"
    assert _affectation(relancee, mode="simulation", roles="gyro,navipilot,fe700,gp170,ds80")
    assert instructeur.envoyer("exercice", action="arreter")["type"] == "accuse"
    assert not any(m["type"] == "affectation" for m in libre.recus)
    assert configurer("disposer", disposition=_disposition()) == "accuse"


def test_deux_fenetres_d_un_meme_ecran_se_calent():
    cabines = Cabines(None)
    assert cabines.annoncer({**ANNONCE, "application": "vue"}, set()) == BASE
    assert cabines.annoncer(ANNONCE, {BASE}) == BASE + "/2"
    cabines.disposer("C", _disposition(_place("vue", BASE, "vue3d"), _place("i", BASE + "/2", ONGLETS)))
    # Une fenêtre étendue (écrans joints) couvre toujours seule ses écrans.
    cabines.annoncer({**ANNONCE, "ecran": 0}, set())
    with pytest.raises(ErreurCabines, match="déjà couvert"):
        cabines.disposer("C", _disposition(_place("vue", "PC-CALE#0@1920x1080", "vue3d", ecrans=[1]),
                                           _place("i", BASE, ONGLETS)))


def test_fenetre_relancee_reprend_la_place_de_son_application():
    cabines = Cabines(None)
    cabines.annoncer({**ANNONCE, "application": "vue"}, set())
    cabines.annoncer(ANNONCE, {BASE})
    cabines.disposer("C", _disposition(_place("i", BASE + "/2", ONGLETS)))
    assert cabines.annoncer(ANNONCE, set()) == BASE + "/2"          # Instruments relancé avant la vue
    assert cabines.annoncer({**ANNONCE, "application": "vue"}, {BASE + "/2"}) == BASE
    assert cabines.annoncer({**ANNONCE, "application": "radar"}, set()) == BASE      # aucune place à lui
    cabines.disposer("C", _disposition(_place("r", BASE + "/2", "radar"), _place("i", BASE, ONGLETS)))
    assert cabines.annoncer({**ANNONCE, "application": "radar"}, set()) == BASE + "/2"


def test_telephone_tourne_garde_sa_place():
    cabines = Cabines(None)
    telephone = {**ANNONCE, "poste": "TELEPHONE", "ecran": 0, "largeur": 1116, "hauteur": 2484, "plateforme": "android"}
    droit = cabines.annoncer(telephone, set())
    cabines.disposer("C", _disposition(_place("i", droit, ONGLETS)))
    tourne = {**telephone, "largeur": 2484, "hauteur": 1116}
    assert cabines.annoncer(tourne, set()) == droit
    # Un écran de PC tourné reste un autre écran (identité : sa résolution).
    cabines.annoncer(ANNONCE, set())
    assert cabines.annoncer({**ANNONCE, "largeur": 1080, "hauteur": 1920}, set()) == identifiant_ecran("PC-CALE", 1, 1080, 1920)


def test_cabine_enregistree_aux_roles_retires_s_ouvre_avec_l_appareil(tmp_path):
    """§ 6.8 : un rôle retiré d'une cabine enregistrée (état du serveur, configuration) devient l'appareil de même
    fonction, une seule fois, sans perdre la cabine."""
    disposition = _disposition(_place("a", "", "conduite,pilote,sondeur,gps,gp170,loch"), _place("b", "", "gyro,ais"))
    attendus = ["conduite,navipilot,fe700,gp170,ds80", "gyro,fa170"]
    (tmp_path / "etat.json").write_text(json.dumps({"ecrans": {}, "dispositions": {"C": disposition}}), encoding="utf-8")
    places = Cabines(tmp_path).dispositions["C"]["places"]
    assert [p["roles"] for p in places] == attendus
    anciennes = [{**p, "roles": q["roles"]} for p, q in zip(places, disposition["places"])]
    texte = ecrire_configuration("C", {**Cabines(tmp_path).dispositions["C"], "places": anciennes})
    assert "loch" in texte and [p["roles"] for p in lire_configuration(texte)[1]["places"]] == attendus


def test_exemples_de_cabine_sans_role_retire():
    exemples = sorted((RACINE_BIBLIOTHEQUE / "cabines").glob("*.toml"))
    assert len(exemples) == 5
    for exemple in exemples:
        for ligne in exemple.read_text(encoding="utf-8").splitlines():
            if ligne.startswith("roles = "):
                roles = ligne.split('"')[1]
                assert motif_roles(roles) == "" and not set(roles_fenetre(roles)) & set(FENETRES_RETIREES), exemple.name


def _cabine_etat(application: str, presents: set[str], *places, libre: bool = False) -> dict:
    """État de la cabine « C » (message cabines) : un écran BASE annoncé avec cette application, ces places."""
    cabines = Cabines(None)
    cabines.annoncer({**ANNONCE, "application": application}, set())
    cabines.disposer("C", _disposition(*places))
    return cabines.etat({i: {"libre": libre} for i in presents}, {}, {})["cabines"][0]


def test_instruments_sur_une_place_de_vue_a_relancer():
    """Essai du 17/12/2026 : une fenêtre Instruments sur une place `vue_conning` reste à son écran de configuration ;
    le serveur la signale (`a_relancer`) et elle ne compte pas comme écran de conduite."""
    etat = _cabine_etat("instruments", {BASE}, _place("vue", BASE, "vue_conning"))
    assert etat["a_relancer"] == [{"place": "vue", "application": "instruments", "attendue": "vue"}]
    assert etat["conduite"] is False
    # La bonne application sur la même place : rien à relancer, la cabine peut manœuvrer.
    etat = _cabine_etat("vue", {BASE}, _place("vue", BASE, "vue_conning"))
    assert etat["a_relancer"] == [] and etat["conduite"] is True


def test_fenetre_libre_pas_a_relancer():
    """Une fenêtre libre garde son propre rôle et fonctionne : seuls les écrans pilotés sont signalés."""
    etat = _cabine_etat("instruments", {BASE}, _place("vue", BASE, "vue_conning"), libre=True)
    assert etat["a_relancer"] == []


def test_a_relancer_ni_absent_ni_editeur():
    # Écran absent : dans `absents`, pas dans `a_relancer`.
    etat = _cabine_etat("instruments", set(), _place("vue", BASE, "vue_conning"))
    assert etat["a_relancer"] == [] and etat["absents"] == ["vue"]
    # Application non annoncée (projet ouvert dans l'éditeur) : admet tous les rôles.
    etat = _cabine_etat("", {BASE}, _place("vue", BASE, "vue_conning"))
    assert etat["a_relancer"] == [] and etat["conduite"] is True


def test_instruments_sur_vue_conning_signale_et_sans_conduite_au_lancement(salle_preparation):
    """Réseau. Essai du 17/12/2026 : Instruments placé sur `vue_conning` ; signalé à relancer au poste instructeur, et
    la cabine sans écran de conduite, avant comme après le lancement."""
    serveur, instructeur = salle_preparation
    cabine = instructeur.salle["preparation"]["navires"][0]["cabine"]
    fenetre = serveur.cabine("ecran", navire=None)
    fenetre._abonner()
    assert fenetre.envoyer("ecran", **ANNONCE)["type"] == "accuse"
    assert instructeur.envoyer("configurateur", action="disposer", cabine=cabine,
                               disposition=_disposition(_place("vue", BASE, "vue_conning")))["type"] == "accuse"
    attendu = [{"place": "vue", "application": "instruments", "attendue": "vue"}]

    def signalee(client):
        return any(m["type"] == "cabines" and any(k["cabine"] == cabine and k["a_relancer"] == attendu
                                                  and not k["conduite"] for k in m["cabines"]) for m in client.recus)
    instructeur.jusqua(signalee)
    instructeur.recus.clear()
    assert instructeur.envoyer("exercice", action="lancer")["type"] == "accuse"
    assert _affectation(fenetre, mode="simulation")
    instructeur.jusqua(signalee)
    assert instructeur.envoyer("exercice", action="arreter")["type"] == "accuse"

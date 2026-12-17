# ETDEL © 2026 — tests du serveur : poste instructeur et cabines (regards, scénarios, cabines, écrans, afficheurs, labo)
"""Exigences du jalon « Instructeur et cabines » côté serveur (docs/50_postes.md § 10.2, § 11.8, § 11.11 ;
docs/20_instruments.md § 6.5)."""

from __future__ import annotations

import copy
import json
import time

import pytest

from pytheas.serveur import cabines

from .conftest import DELAI, NAVIRE

DISPOSITION_VIDE = {"oeil": {"x": 0.0, "y": 0.0, "hauteur": 1.2}, "places": []}


def _place(nom: str, ident: str = "", roles: str = "conning", x: float = 0.0, **autres) -> dict:
    return {"nom": nom, "ident": ident, "roles": roles, "x": x, "y": 0.8, "largeur": 0.5, "hauteur": 0.3, **autres}


def _annoncer(serveur, poste: str, ecran: int, **autres):
    """Fenêtre de cabine annoncée comme écran ; rend (client, identifiant de l'écran)."""
    fenetre = serveur.cabine("ecran", navire=None)
    reponse = fenetre.envoyer("ecran", poste=poste, ecran=ecran, largeur=1920, hauteur=1080, **autres)
    assert reponse["type"] == "accuse", reponse
    return fenetre, f"{poste}#{ecran}@1920x1080"


def _dernier(client, type_message: str) -> dict:
    return next(m for m in reversed(client.recus) if m["type"] == type_message)


def _instruments(client) -> dict:
    """Prochain datagramme « instruments » du client (abonné), ceux en attente écartés."""
    if client._udp is None:
        client._abonner()
    client._udp.settimeout(0.0)
    try:
        while True:
            client._udp.recv(65535)
    except OSError:
        pass
    client._udp.settimeout(DELAI)
    while True:
        datagramme = client._udp.recv(65535)
        if datagramme.startswith(b"{"):
            message = json.loads(datagramme)
            if message["type"] == "instruments":
                return message


# --- § 10.2 : regard des vues au poste instructeur -------------------------------------------------------------------
def test_regard_d_une_vue_relaye_au_poste_instructeur(serveur):
    """§ 10.2, question 6 (défaut) : le point de vue d'une vue 3D va au poste instructeur, complet ; le dernier est
    envoyé au poste qui arrive."""
    instructeur = serveur.instructeur()
    vue = serveur.cabine("vue3d")
    assert vue.envoyer("vue", navire=NAVIRE, poste="timonerie", azimut=0.5, site=0.0, champ=1.0)["type"] == "accuse"
    recu = instructeur.attendre("vue", navire=NAVIRE)
    assert recu["azimut"] == pytest.approx(0.5) and recu["poste"] == "timonerie"
    assert vue.envoyer("vue", navire=NAVIRE, azimut=1.0)["type"] == "accuse"
    recu = instructeur.attendre("vue", navire=NAVIRE)
    assert recu["azimut"] == pytest.approx(1.0) and recu["poste"] == "timonerie" and recu["champ"] == pytest.approx(1.0)
    instructeur.fermer()
    serveur.clients.remove(instructeur)
    arrive = serveur.instructeur()
    recu = next(m for m in arrive.recus if m["type"] == "vue") if any(m["type"] == "vue" for m in arrive.recus) \
        else arrive.attendre("vue", navire=NAVIRE)
    assert recu["azimut"] == pytest.approx(1.0)


# --- § 10.2 : suppression d'un scénario enregistré -------------------------------------------------------------------
def test_vue_relayee_porte_les_ecrans_de_vue_places(salle_preparation):
    """§ 11.9 : une fenêtre libre (onglet Vue) et le poste instructeur reçoivent les écrans de vue placés ouverts, à
    l'arrivée, avec chaque regard, et quand ils changent ; gardés tant qu'aucune vue n'est ouverte ; vue libre : liste
    vide."""
    serveur, instructeur = salle_preparation
    vue, ident = _annoncer(serveur, "PC-VUE", 0, application="vue")
    disposition = {**DISPOSITION_VIDE, "places": [_place("vue centre", ident, roles="vue3d")]}
    assert instructeur.envoyer("configurateur", action="disposer", cabine="Cabine 1",
                               disposition=disposition)["type"] == "accuse"
    assert instructeur.envoyer("configurateur", action="basculer", cabine="Cabine 1",
                               mode="simulation")["type"] == "accuse"
    placee = vue.attendre("affectation", mode="simulation")["vue"]
    assert vue.envoyer("vue", navire=NAVIRE, azimut=0.5, champ=0.7)["type"] == "accuse"
    assert instructeur.attendre("vue", navire=NAVIRE)["panorama"] == [placee]
    libre = serveur.cabine("conning")
    recu = libre.attendre("vue", navire=NAVIRE)
    assert recu["azimut"] == pytest.approx(0.5) and recu["panorama"] == [placee]
    assert instructeur.envoyer("configurateur", action="disposer", cabine="Cabine 1",
                               disposition=DISPOSITION_VIDE)["type"] == "accuse"
    autre = serveur.cabine("feux")                # aucune vue ouverte : dernier secteur gardé
    assert autre.attendre("vue", navire=NAVIRE)["panorama"] == [placee]
    serveur.cabine("vue3d")
    assert libre.attendre("vue", navire=NAVIRE)["panorama"] == []


def test_recul_des_yeux_relaye_a_toutes_les_vues_de_la_cabine(salle_preparation):
    """§ 11.2 : le recul réglé à l'onglet Vue, ou au clavier d'une vue, va à toutes les vues placées de la cabine."""
    serveur, instructeur = salle_preparation
    vues = [_annoncer(serveur, "PC-VUES", rang, application="vue") for rang in (0, 1)]
    places = [_place(f"vue {rang}", ident, roles="vue3d", x=0.6 * rang) for rang, (_, ident) in enumerate(vues)]
    for champs in ({"action": "disposer", "disposition": {**DISPOSITION_VIDE, "places": places}},
                   {"action": "basculer", "mode": "simulation"}):
        assert instructeur.envoyer("configurateur", cabine="Cabine 1", **champs)["type"] == "accuse"
    for vue, _ in vues:
        vue.attendre("affectation", mode="simulation")
    conning = serveur.cabine("conning")
    assert conning.envoyer("vue", navire=NAVIRE, recul=0.75)["type"] == "accuse"
    for vue, _ in vues:
        assert vue.attendre("vue", navire=NAVIRE, recul=0.75)["azimut"] is None
    assert vues[0][0].envoyer("vue", navire=NAVIRE, recul=-9.0)["type"] == "accuse"
    assert vues[1][0].attendre("vue", navire=NAVIRE)["recul"] == -5.0
    assert conning.attendre("vue", navire=NAVIRE)["recul"] == -5.0
    assert instructeur.envoyer("configurateur", action="disposer", cabine="Cabine 1",
                               disposition=DISPOSITION_VIDE)["type"] == "accuse"


def test_une_vue_qui_arrive_prend_l_etat_des_vues_deja_la(salle_preparation):
    """§ 11.11 : une vue placée qui s'ouvre ou se reconnecte publie d'abord son état ; celui des vues déjà là l'emporte."""
    serveur, instructeur = salle_preparation
    vues = [_annoncer(serveur, "PC-LIEES", rang, application="vue") for rang in (0, 1)]
    places = [_place(f"vue {rang}", ident, roles="vue3d", x=0.6 * rang) for rang, (_, ident) in enumerate(vues)]
    for champs in ({"action": "disposer", "disposition": {**DISPOSITION_VIDE, "places": places}},
                   {"action": "basculer", "mode": "simulation"}):
        assert instructeur.envoyer("configurateur", cabine="Cabine 1", **champs)["type"] == "accuse"
    (la, _), (arrive, _) = vues
    for vue in (la, arrive):
        vue.attendre("affectation", mode="simulation")
    depart = {"navire": NAVIRE, "poste": "timonerie", "azimut": 0.0, "site": 0.0, "champ": 0.7, "recul": 0.0}
    assert la.envoyer("vue", **{**depart, "azimut": 0.5, "recul": 1.0})["type"] == "accuse"
    assert arrive.envoyer("vue", **depart)["type"] == "accuse"
    assert arrive.envoyer("vue", navire=NAVIRE)["type"] == "erreur"                 # échange de garde
    recus = [m for m in arrive.recus if m["type"] == "vue"]
    assert "id" not in recus[-1] and (recus[-1]["azimut"], recus[-1]["recul"]) == (0.5, 1.0)     # réponse, pas un relais
    assert la.envoyer("vue", navire=NAVIRE, site=0.1)["type"] == "accuse"     # échange de garde
    assert not any(m["type"] == "vue" and m["azimut"] == 0.0 for m in la.recus)
    assert arrive.envoyer("vue", navire=NAVIRE, azimut=0.25)["type"] == "accuse"     # ensuite, vues liées
    assert la.attendre("vue", navire=NAVIRE)["azimut"] == pytest.approx(0.25)
    assert instructeur.envoyer("configurateur", action="disposer", cabine="Cabine 1",
                               disposition=DISPOSITION_VIDE)["type"] == "accuse"


@pytest.mark.parametrize("part, position, bas, attendu", [
    (1.0, "centre", 1.0, (0.0, 1.0)),       # défaut : tout l'écran
    (0.5, "centre", 1.0, (0.25, 0.75)),
    (0.5, "haut", 1.0, (0.0, 0.5)),         # horizon à 0,4 de l'écran depuis le haut : dans l'image
    (0.5, "bas", 1.0, (0.35, 0.85)),        # image remontée : horizon à 10 % de sa hauteur du bord
    (0.3, "haut", 1.0, (0.13, 0.43)),
    (0.5, "bas", 1.3, (0.5, 1.0)),          # horizon sous l'écran : rien à garder
    (0.5, "haut", 0.5, (0.0, 0.5)),         # horizon au-dessus de l'écran
])
def test_image_utile_garde_l_horizon(part, position, bas, attendu):
    """§ 11.11 : hauteur d'image utile et place d'une vue ; l'horizon (œil à 1,2 m) reste dans l'image, à sa place."""
    place = {"hauteur": 1.0 / 3.0, "bas": bas, "image_hauteur": part, "image_position": position}
    assert cabines.zone_image({"hauteur": 1.2}, place) == pytest.approx(attendu)


def test_image_utile_gardee_avec_la_cabine():
    place = {**_place("vue", roles="vue3d"), "image_hauteur": 0.4, "image_position": "haut"}
    texte = cabines.ecrire_configuration("Essai", {**DISPOSITION_VIDE, "places": [{**place, "orientation": 0.0,
                                                                                    "bas": 1.0}]})
    lue = cabines.lire_configuration(texte)[1]["places"][0]
    assert (lue["image_hauteur"], lue["image_position"]) == (0.4, "haut")
    # Cabine enregistrée avant ce réglage : image sur tout l'écran, comme avant.
    ancien = "\n".join(ligne for ligne in texte.splitlines() if not ligne.startswith("image_"))
    lue = cabines.lire_configuration(ancien)[1]["places"][0]
    assert (lue["image_hauteur"], lue["image_position"]) == (1.0, "centre")


def test_image_utile_envoyee_a_la_vue(salle_preparation):
    serveur, instructeur = salle_preparation
    vue, ident = _annoncer(serveur, "PC-BANDE", 0, application="vue")
    place = {**_place("bande", ident, roles="vue3d", bas=1.05), "image_hauteur": 0.5}
    assert instructeur.envoyer("configurateur", action="disposer", cabine="Bande",
                               disposition={**DISPOSITION_VIDE, "places": [place]})["type"] == "accuse"
    recue = vue.attendre("affectation", nom="bande")
    assert (recue["image_haut"], recue["image_bas"]) == (0.25, 0.75)
    place["image_hauteur"] = 0.2
    assert instructeur.envoyer("configurateur", action="disposer", cabine="Bande",
                               disposition={**DISPOSITION_VIDE, "places": [place]})["type"] == "erreur"
    assert instructeur.envoyer("configurateur", action="supprimer_cabine", cabine="Bande")["type"] == "accuse"


def test_scenario_enregistre_puis_supprime(salle_preparation):
    serveur, instructeur = salle_preparation
    assert instructeur.envoyer("scenario", action="enregistrer", nom="essai_a_supprimer")["type"] == "accuse"
    instructeur.jusqua(lambda c: "essai_a_supprimer" in [s["nom"] for s in c.salle["bibliotheque"]["scenarios"]])
    assert (serveur.enregistrements / "scenarios" / "essai_a_supprimer.toml").is_file()
    assert instructeur.envoyer("scenario", action="supprimer", nom="essai_a_supprimer")["type"] == "accuse"
    instructeur.jusqua(lambda c: "essai_a_supprimer" not in [s["nom"] for s in c.salle["bibliotheque"]["scenarios"]])
    assert not (serveur.enregistrements / "scenarios" / "essai_a_supprimer.toml").exists()
    assert instructeur.envoyer("scenario", action="supprimer", nom="essai_a_supprimer")["type"] == "erreur"


def test_scenario_livre_supprime_comme_un_enregistre(monkeypatch, tmp_path):
    """ETDEL, 17/12/2026 : aucun scénario n'est imposé ; un livré se supprime, l'enregistré qu'il masquait revient."""
    from pytheas.commun import bibliotheque
    from pytheas.serveur import salle

    livres, enregistres = tmp_path / "livres", tmp_path / "enregistrements"
    (enregistres / "scenarios").mkdir(parents=True)
    livres.mkdir()
    for chemin in (livres / "livre_seul.toml", livres / "double.toml", enregistres / "scenarios" / "double.toml"):
        chemin.write_text("", encoding="utf-8")
    monkeypatch.setattr(bibliotheque.chemins, "RACINE_BIBLIOTHEQUE", tmp_path / "sans_bibliotheque")
    monkeypatch.setenv(bibliotheque.VARIABLE_SCENARIOS, str(livres))
    monkeypatch.setattr(bibliotheque, "_enregistrements", enregistres)
    assert salle.Salle.supprimer("livre_seul") == livres / "livre_seul.toml"
    assert salle.Salle.supprimer("double") == livres / "double.toml"
    assert bibliotheque.lister_scenarios() == ["double"]               # l'enregistré masqué revient
    assert salle.Salle.supprimer("double") == enregistres / "scenarios" / "double.toml"
    assert bibliotheque.lister_scenarios() == []
    for inconnu in ("double", "../livres/x", ""):
        with pytest.raises(salle.ErreurPreparation, match="inconnu"):
            salle.Salle.supprimer(inconnu)



def test_scenarios_resumes_pour_l_explorateur(monkeypatch, tmp_path):
    """17/12/2026 : chaque scénario de la liste publiée porte zone, description, navires joués, trafic, cabines
    distinctes (défaut « Cabine <rang> ») et origine ; un fichier illisible garde son nom, résumé vide."""
    from pytheas.commun import bibliotheque
    from pytheas.serveur import salle

    livres, enregistres = tmp_path / "livres", tmp_path / "enregistrements"
    (enregistres / "scenarios").mkdir(parents=True)
    livres.mkdir()
    (livres / "trois.toml").write_text(
        '[identite]\nnom = "Trois navires"\ndescription = "' + "x" * 600 + '"\n[simulation]\nzone = "essai"\n'
        '[[navires]]\njoue = true\n[[navires]]\njoue = true\ncabine = "Cabine 1"\n[[navires]]\njoue = false\n',
        encoding="utf-8")
    (enregistres / "scenarios" / "casse.toml").write_text("[identite", encoding="utf-8")
    monkeypatch.setattr(bibliotheque.chemins, "RACINE_BIBLIOTHEQUE", tmp_path / "sans_bibliotheque")
    monkeypatch.setenv(bibliotheque.VARIABLE_SCENARIOS, str(livres))
    monkeypatch.setattr(bibliotheque, "_enregistrements", enregistres)
    casse, trois = salle.bibliotheque_salle()["scenarios"]
    assert trois == {"nom": "trois", "titre": "Trois navires", "zone": "essai",
                     "description": "x" * salle.LONGUEUR_MAX_DESCRIPTION, "navires_joues": 2, "trafic": 1,
                     "cabines": ["Cabine 1"], "livre": True}
    assert casse == {"nom": "casse", "titre": "casse", "zone": "", "description": "", "navires_joues": 0,
                     "trafic": 0, "cabines": [], "livre": False}

# --- § 11.11 : renommer, supprimer une cabine -------------------------------------------------------------------------
def test_cabine_renommee_puis_supprimee_la_preparation_suit(salle_preparation):
    _, instructeur = salle_preparation
    (navire,) = instructeur.salle["preparation"]["navires"]
    cabine = navire["cabine"]
    assert cabine
    assert instructeur.envoyer("configurateur", action="disposer", cabine=cabine,
                               disposition=DISPOSITION_VIDE)["type"] == "accuse"
    reponse = instructeur.envoyer("configurateur", action="renommer_cabine", cabine=cabine, nouveau_nom="Passerelle B")
    assert reponse["type"] == "accuse", reponse
    # Salle et cabines partent avant l'accusé.
    assert instructeur.salle["preparation"]["navires"][0]["cabine"] == "Passerelle B"
    assert [c["cabine"] for c in _dernier(instructeur, "cabines")["cabines"]] == ["Passerelle B"]
    assert instructeur.envoyer("configurateur", action="supprimer_cabine", cabine="Passerelle B")["type"] == "accuse"
    assert instructeur.salle["preparation"]["navires"][0]["cabine"] == ""
    assert _dernier(instructeur, "cabines")["cabines"] == []


def test_renommer_vers_une_cabine_existante_refuse(salle_preparation):
    _, instructeur = salle_preparation
    cabine = instructeur.salle["preparation"]["navires"][0]["cabine"]
    for nom in ("A", "B"):
        assert instructeur.envoyer("configurateur", action="disposer", cabine=nom,
                                   disposition=DISPOSITION_VIDE)["type"] == "accuse"
    assert instructeur.envoyer("configurateur", action="renommer_cabine", cabine="A",
                               nouveau_nom="B")["type"] == "erreur"
    assert instructeur.envoyer("configurateur", action="renommer_cabine", cabine="A",
                               nouveau_nom=cabine)["type"] == "erreur"
    for nom in ("A", "B"):
        assert instructeur.envoyer("configurateur", action="supprimer_cabine", cabine=nom)["type"] == "accuse"


# --- § 11.11, § 11.8 : fenêtre sur plusieurs écrans, taille de la fenêtre, une sortie son ----------------------------
def test_fenetre_sur_deux_ecrans_taille_et_son(salle_preparation):
    serveur, instructeur = salle_preparation
    fenetre, ident = _annoncer(serveur, "PC-ESSAI", 0, fenetre_largeur=3840, fenetre_hauteur=1080)
    autre, ident_autre = _annoncer(serveur, "PC-ESSAI", 1)
    etat = instructeur.attendre("cabines")
    while not any(e["ident"] == ident_autre for e in etat["ecrans"]):
        etat = instructeur.attendre("cabines")
    annonce = next(e for e in etat["ecrans"] if e["ident"] == ident)
    assert (annonce["fenetre_largeur"], annonce["fenetre_hauteur"]) == (3840, 1080)
    # L'écran 1 du PC, couvert par la fenêtre de l'écran 0, ne peut pas être une autre place.
    disposition = {**DISPOSITION_VIDE, "places": [_place("conning", ident, ecrans=[1]),
                                                  _place("autre", ident_autre, roles="fe700", x=1.0)]}
    reponse = instructeur.envoyer("configurateur", action="disposer", cabine="Essai", disposition=disposition)
    assert reponse["type"] == "erreur" and "couvert" in reponse["message"]
    deux_sons = {**DISPOSITION_VIDE, "places": [_place("conning", ident, son=True),
                                                _place("autre", ident_autre, roles="fe700", x=1.0, son=True)]}
    assert instructeur.envoyer("configurateur", action="disposer", cabine="Essai",
                               disposition=deux_sons)["type"] == "erreur"
    bonne = {**DISPOSITION_VIDE, "places": [_place("sondeur", ident_autre, roles="fe700", x=1.0),
                                            _place("conning", ident, ecrans=[1, 2], portrait=True,
                                                   plein_ecran=True)]}
    bonne["places"][0]["ident"] = ""
    assert instructeur.envoyer("configurateur", action="disposer", cabine="Essai", disposition=bonne)["type"] == "accuse"
    affectation = fenetre.attendre("affectation", nom="conning")
    assert affectation["ecrans"] == [0, 1, 2]
    assert affectation["portrait"] is True     # sens de l'écran choisi au configurateur, relayé à la fenêtre
    assert affectation["plein_ecran"] is True  # case « Plein écran » de la place (défaut : en fenêtre)
    assert affectation["son"] is True          # aucune place choisie : le conning (ROLES_SON) a le son
    bonne["places"][0]["son"] = True
    assert instructeur.envoyer("configurateur", action="disposer", cabine="Essai", disposition=bonne)["type"] == "accuse"
    assert fenetre.attendre("affectation", nom="conning")["son"] is False
    assert instructeur.envoyer("configurateur", action="supprimer_cabine", cabine="Essai")["type"] == "accuse"
    assert fenetre.attendre("affectation", cabine="")["plein_ecran"] is False   # sans place : en fenêtre


# --- § 11.11 : fenêtre passée sur un autre écran du PC : même numéro, même place (ETDEL, 14/11/2026) ---------------
def test_fenetre_deplacee_garde_numero_et_place(salle_preparation):
    serveur, instructeur = salle_preparation
    fenetre, ident = _annoncer(serveur, "PC-DEPLACE", 0)
    disposition = {**DISPOSITION_VIDE, "places": [_place("conning", ident)]}
    assert instructeur.envoyer("configurateur", action="disposer", cabine="Essai", disposition=disposition)["type"]         == "accuse"
    numero = fenetre.attendre("affectation", nom="conning")["numero"]
    assert fenetre.envoyer("ecran", poste="PC-DEPLACE", ecran=1, largeur=2560, hauteur=1440)["type"] == "accuse"
    etat = instructeur.attendre("cabines")
    while next(e for e in etat["ecrans"] if e["ident"] == ident)["ecran"] != 1:
        etat = instructeur.attendre("cabines")
    ecran = next(e for e in etat["ecrans"] if e["ident"] == ident)
    assert (ecran["numero"], ecran["largeur"], ecran["place"]) == (numero, 2560, "conning")
    assert not any(e["poste"] == "PC-DEPLACE" and e["ident"] != ident for e in etat["ecrans"])
    # Une autre fenêtre qui s'ouvre sur l'écran laissé libre en est une autre : autre numéro.
    autre, _ = _annoncer(serveur, "PC-DEPLACE", 0)
    etat = instructeur.attendre("cabines")
    while sum(e["poste"] == "PC-DEPLACE" for e in etat["ecrans"]) < 2:
        etat = instructeur.attendre("cabines")
    assert len({e["numero"] for e in etat["ecrans"] if e["poste"] == "PC-DEPLACE"}) == 2
    assert instructeur.envoyer("configurateur", action="supprimer_cabine", cabine="Essai")["type"] == "accuse"


def test_ecran_absent_non_attribue_supprime(salle_preparation):
    """ETDEL, 14/11/2026 : écran oublié au configurateur, jamais présent ni placé."""
    serveur, instructeur = salle_preparation
    fenetre, ident = _annoncer(serveur, "PC-OUBLI", 0)
    autre, place = _annoncer(serveur, "PC-OUBLI", 1)
    reponse = instructeur.envoyer("configurateur", action="supprimer_ecran", ident=ident)
    assert reponse["type"] == "erreur" and "présent" in reponse["message"]
    fenetre.fermer()
    serveur.clients.remove(fenetre)
    instructeur.jusqua(lambda c: not next(e for e in _dernier(c, "cabines")["ecrans"] if e["ident"] == ident)["present"])
    assert instructeur.envoyer("configurateur", action="supprimer_ecran", ident=ident)["type"] == "accuse"
    assert not any(e["ident"] == ident for e in _dernier(instructeur, "cabines")["ecrans"])
    disposition = {**DISPOSITION_VIDE, "places": [_place("conning", place)]}
    assert instructeur.envoyer("configurateur", action="disposer", cabine="Essai", disposition=disposition)["type"]         == "accuse"
    autre.fermer()
    serveur.clients.remove(autre)
    instructeur.jusqua(lambda c: not next(e for e in _dernier(c, "cabines")["ecrans"] if e["ident"] == place)["present"])
    reponse = instructeur.envoyer("configurateur", action="supprimer_ecran", ident=place)
    assert reponse["type"] == "erreur" and "placé" in reponse["message"]
    assert instructeur.envoyer("configurateur", action="supprimer_cabine", cabine="Essai")["type"] == "accuse"


def test_configuration_enregistree_garde_ecrans_son_sens_et_plein_ecran():
    from pytheas.serveur import cabines

    place = {**_place("conning", "PC#0@1080x1920", ecrans=[1], son=True, portrait=True, plein_ecran=True),
             "orientation": 0.0,
             "bas": 0.75, "pose": "debout"}
    disposition = {**cabines.disposition_vide(), "places": [place]}
    _, relue = cabines.lire_configuration(cabines.ecrire_configuration("Essai", disposition))
    (lue,) = relue["places"]
    assert (lue["ecrans"], lue["son"], lue["portrait"], lue["plein_ecran"]) == ([1], True, True, True)
    # Configuration enregistrée avant le champ plein_ecran : en fenêtre.
    texte = cabines.ecrire_configuration("Essai", disposition).replace("plein_ecran = true\n", "")
    assert "plein_ecran" not in texte.split("\n[[places]]")[1]
    assert cabines.lire_configuration(texte)[1]["places"][0]["plein_ecran"] is False


# --- § 6.5 : un interrupteur par copie, tous éteints au départ -------------------------------------------------------
def test_afficheurs_par_copie_eteints_au_depart(serveur):
    fenetre = serveur.cabine("conning")
    allumes = _instruments(fenetre)["navire"].get("afficheurs_allumes", [])
    assert not any(cle.endswith("@essai_copie") for cle in allumes)          # éteints au départ
    for copie in ("fe700@essai_copie", "conning@essai_copie"):
        reponse = fenetre.envoyer("afficheur", navire=NAVIRE, instrument="sondeur", marche=True, copie=copie)
        assert reponse["type"] == "accuse", reponse
    assert fenetre.envoyer("afficheur", navire=NAVIRE, instrument="sondeur", marche=False,
                           copie="fe700@essai_copie")["type"] == "accuse"
    limite = time.monotonic() + DELAI
    while time.monotonic() < limite:
        allumes = _instruments(fenetre)["navire"].get("afficheurs_allumes", [])
        if "sondeur/conning@essai_copie" in allumes:
            break
    assert "sondeur/conning@essai_copie" in allumes and "sondeur/fe700@essai_copie" not in allumes
    assert fenetre.envoyer("afficheur", navire=NAVIRE, instrument="sondeur", marche=False,
                           copie="conning@essai_copie")["type"] == "accuse"


# --- § 6.5 : deux GPS et deux gyros, chacun en service ou non ; GPS et gyro de chaque place -------------------------
def test_place_sur_gps2_et_gyro2(salle_preparation):
    serveur, instructeur = salle_preparation
    fenetre, ident = _annoncer(serveur, "PC-CAPTEURS", 0)
    refusee = {**DISPOSITION_VIDE, "places": [_place("gp170", ident, roles="gp170", gyro=3)]}
    assert instructeur.envoyer("configurateur", action="disposer", cabine="Essai", disposition=refusee)["type"] \
        == "erreur"
    disposition = {**DISPOSITION_VIDE, "places": [_place("gp170", ident, roles="gp170,navipilot", gps=2, gyro=2)],
                   "instruments": ["gps1", "gps2", "gyro2", "magnetique"]}
    assert instructeur.envoyer("configurateur", action="disposer", cabine="Essai",
                               disposition=disposition)["type"] == "accuse"
    affectation = fenetre.attendre("affectation", nom="gp170")
    assert (affectation["gps"], affectation["gyro"]) == (2, 2)
    def essai(client):          # cabine « Essai » du dernier état des cabines reçu (il précède parfois l'accusé)
        return next((c for m in reversed(client.recus) if m["type"] == "cabines" for c in m["cabines"]
                     if c["cabine"] == "Essai" and c["disposition"]["places"]), None)
    cabine = instructeur.jusqua(lambda c: essai(c) is not None) and essai(instructeur)
    assert cabine["disposition"]["instruments"] == ["gps1", "gps2", "gyro2", "magnetique"]
    assert (cabine["disposition"]["places"][0]["gps"], cabine["disposition"]["places"][0]["gyro"]) == (2, 2)
    assert instructeur.envoyer("configurateur", action="supprimer_cabine", cabine="Essai")["type"] == "accuse"


def test_configuration_enregistree_garde_gps_et_gyro_lit_les_anciens_noms():
    import tomllib

    import tomli_w

    from pytheas.serveur import cabines

    plan = {"orientation": 0.0, "bas": 0.75, "pose": "debout"}
    places = [{**_place("pilote", roles="navipilot", gyro=2), **plan}, {**_place("vue", roles="vue3d"), **plan}]
    disposition = {**cabines.disposition_vide(), "places": places,
                   "instruments": ["gps2", "gyro1", "gyro2"]}
    _, relue = cabines.lire_configuration(cabines.ecrire_configuration("Essai", disposition))
    assert [(p["gps"], p["gyro"]) for p in relue["places"]] == [(1, 2), (1, 1)]
    assert relue["instruments"] == ["gps2", "gyro1", "gyro2"]
    ancienne = tomllib.loads(cabines.ecrire_configuration("Essai", disposition))
    ancienne["configuration"]["instruments"] = ["gps", "gyro"]                  # configuration d'avant la 0.31.0
    assert cabines.lire_configuration(tomli_w.dumps(ancienne))[1]["instruments"] == ["gps1", "gps2", "gyro1", "gyro2"]


def _sources_nmea(client, pas: int) -> set[str]:
    """Sources (bloc d'étiquette s:) des datagrammes NMEA reçus par le client abonné sur `pas` pas de simulation."""
    from pytheas.commun.nmea import lire_datagramme

    if client._udp is None:
        client._abonner()
    client._udp.settimeout(DELAI)
    sources, fin = set(), None
    while True:
        datagramme = client._udp.recv(65535)
        if datagramme.startswith(b"{"):
            message = json.loads(datagramme)
            if message["type"] == "instruments":
                fin = message["pas"] + pas if fin is None else fin
                if message["pas"] >= fin:
                    return sources
        elif fin is not None:
            sources |= {etiquette.get("s", "") for etiquette, _ in lire_datagramme(datagramme)[0]}


def test_gps2_seul_en_service_emet_gp0002_pas_gp0001(salle_preparation):
    """§ 6.5, § 6.6 : GPS 1 hors service à la préparation, GYRO 1 et 2 en service : le serveur émet GP0002, HE0001 et
    HE0002, jamais GP0001."""
    serveur, instructeur = salle_preparation
    preparation = copy.deepcopy(serveur.preparation_origine)
    propre = next(navire for navire in preparation["navires"] if navire["nom"] == NAVIRE)
    propre["instruments"] = ["gps2", "gyro1", "gyro2", "magnetique", "loch", "sondeur"]
    assert instructeur.envoyer("preparation", preparation=preparation)["type"] == "accuse"
    instructeur.jusqua(lambda c: next(n for n in c.salle["preparation"]["navires"] if n["nom"] == NAVIRE)[
        "instruments"] == ["gps2", "gyro1", "gyro2", "magnetique", "loch", "sondeur"])
    assert instructeur.envoyer("exercice", action="lancer")["type"] == "accuse"
    instructeur.jusqua(lambda c: c.salle["etat"] == "en_cours")
    assert instructeur.envoyer("exercice", action="declencher")["type"] == "accuse"
    # Écoute depuis le conning : une fenêtre « gp170 » est l'unité principale du GPS ; éteinte, elle coupe ses phrases.
    sources = _sources_nmea(serveur.cabine("conning"), 150)                 # 3 s : GGA à 1 Hz
    assert {"GP0002", "HE0001", "HE0002"} <= sources and "GP0001" not in sources


# --- § 10.2 : un navire invalide ne bloque pas la préparation --------------------------------------------------------
def test_navire_invalide_garde_avec_son_motif(salle_preparation):
    serveur, instructeur = salle_preparation
    preparation = copy.deepcopy(serveur.preparation_origine)
    valide = preparation["navires"][0]
    preparation["navires"] += [
        {**valide, "nom": "loin", "cabine": "", "n": 9.0e6, "e": 9.0e6, "lat": None, "lon": None},
        {**valide, "nom": "inconnu", "cabine": "", "modele": "pas_un_modele"},
    ]
    reponse = instructeur.envoyer("preparation", preparation=preparation)
    assert reponse["type"] == "accuse", reponse
    instructeur.jusqua(lambda c: len(c.salle["preparation"]["navires"]) == 3)
    motifs = {n["nom"]: n["motif"] for n in instructeur.salle["preparation"]["navires"]}
    assert motifs[valide["nom"]] == ""
    assert "emprise" in motifs["loin"] and "modèle inconnu" in motifs["inconnu"]
    assert sorted(n["nom"] for n in instructeur.etat()["navires"]) == [valide["nom"]]     # aperçu : le valide seul


def test_trafic_place_hors_zone_refuse(salle_preparation):
    """§ 10.2 : un point refusé n'ajoute rien (le poste garde le mode armé et montre le motif)."""
    _, instructeur = salle_preparation
    navire = {"nom": "cible_loin", "modele": "kvlcc2", "n": 9.0e6, "e": 9.0e6, "cap": 0.0, "vitesse": 3.0}
    reponse = instructeur.envoyer("pnj", action="ajouter", navire=navire)
    assert reponse["type"] == "erreur" and "emprise" in reponse["message"]
    assert all(n["nom"] != "cible_loin" for n in instructeur.salle["preparation"]["navires"])


# --- § 10.2 : mode labo, efforts en direct ---------------------------------------------------------------------------
@pytest.mark.lent
def test_efforts_publies_deux_fois_par_seconde_en_labo(lancer_serveur):
    serveur = lancer_serveur("--sans-journaux", "--labo")
    instructeur = serveur.client(role="instructeur", champs=True)
    instructeur.attendre("efforts")
    debut = time.monotonic()
    recus = [instructeur.attendre("efforts") for _ in range(4)]
    assert time.monotonic() - debut < 4 * 0.5 + 1.0
    assert recus[-1]["pas"] > recus[0]["pas"]
    (navire,) = [n for n in recus[-1]["navires"] if n["nom"] == NAVIRE]
    assert navire["efforts"] and all(len(v) == 3 for v in navire["efforts"].values())


def test_pas_d_efforts_hors_labo(serveur):
    instructeur = serveur.client(role="instructeur", champs=True)
    for _ in range(2):                      # deux messages champs : au moins 2 s de publication
        instructeur.attendre("champs")
    assert all(m["type"] != "efforts" for m in instructeur.recus)

# ETDEL © 2026 — tests du serveur : retour d'un poste coupé, fenêtre embarquée gardée, appareil tourné
"""Séance d'essai du 14/12/2026 (docs/50_postes.md § 11.11) : un poste muet rend sa place et revient ; dessiner la
cabine ne retire ni rôle ni navire à une fenêtre libre embarquée ; un téléphone tourné reste le même écran."""

import json
import socket
import time

from pytheas.serveur.cabines import Cabines

from .conftest import NAVIRE, SCENARIO, Serveur

ANNONCE = dict(poste="PC-CABINE", appareil="a1b2c3d4e5f60718", ecran=0, largeur=1920, hauteur=1080,
               application="instruments", libre=True)
IDENT = "PC-CABINE#0@1920x1080"


def _preparation(tmp_path):
    return Serveur(tmp_path, "--sans-journaux", scenario=("--preparation", SCENARIO))


def _disposer(instructeur, **action):
    place = {"nom": "conning", "ident": IDENT, "roles": "conning", "x": 0.0, "y": 0.8, "largeur": 0.5, "hauteur": 0.3}
    disposition = {"oeil": {"x": 0.0, "y": 0.0, "hauteur": 1.2}, "places": [place]}
    assert instructeur.envoyer("configurateur", action="disposer", cabine="Cabine 1",
                               disposition=disposition)["type"] == "accuse"


def test_poste_muet_libere_puis_accepte_de_nouveau(tmp_path):
    """Réseau perdu : fenêtre tout-en-un (exclusive) muette ; la session coupée, son retour est accepté et conduit."""
    serveur = _preparation(tmp_path)
    try:
        muet = serveur.cabine("tout_en_un")
        udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        udp.sendto(json.dumps({"type": "abonnement", "session": muet.bienvenue["session"]}).encode(),
                   ("127.0.0.1", muet.bienvenue["port_udp"]))
        limite, retour = time.monotonic() + 12.0, None
        while time.monotonic() < limite:                # comme Phileas : un essai toutes les 2 s
            retour = serveur.cabine("tout_en_un")
            if retour.refus is None:
                break
            time.sleep(2.0)
        assert retour.refus is None and retour.bienvenue["navire_joue"] == NAVIRE
        assert any("expiré" in ligne for ligne in serveur.lignes)
    finally:
        serveur.fermer_clients()
        serveur.tuer()


def test_annonce_repetee_accusee_sans_rien_diffuser(tmp_path):
    """Contrôle de vie du poste : la même annonce d'écran n'est ni journalisée ni diffusée ; une autre l'est."""
    serveur = _preparation(tmp_path)
    try:
        poste = serveur.cabine("conning")
        assert poste.envoyer("ecran", **ANNONCE)["type"] == "accuse"
        assert poste.envoyer("ecran", **ANNONCE)["type"] == "accuse"
        salles = sum(m["type"] == "salle" for m in poste.recus)
        for _ in range(3):
            assert poste.envoyer("ecran", **ANNONCE)["type"] == "accuse"
        assert sum(m["type"] == "salle" for m in poste.recus) == salles
        assert poste.envoyer("ecran", **{**ANNONCE, "fenetre_largeur": 800})["type"] == "accuse"
        assert sum(m["type"] == "salle" for m in poste.recus) == salles + 1
    finally:
        serveur.fermer_clients()
        serveur.tuer()


def test_disposer_garde_la_fenetre_embarquee_basculer_la_prend(tmp_path):
    """Cabine dessinée entre deux exercices : la fenêtre libre embarquée garde rôle et navire ; basculée, elle est
    prise en main. Une fenêtre encore à l'accueil (sans navire) est prise dès qu'on la place."""
    serveur = _preparation(tmp_path)
    try:
        instructeur, poste = serveur.instructeur(), serveur.cabine("conning")
        poste.envoyer("ecran", **ANNONCE)
        _disposer(instructeur)
        for action in ("lancer", "arreter", "lancer"):
            assert instructeur.envoyer("exercice", action=action)["type"] == "accuse"
        poste.envoyer("cabine", navire=NAVIRE)
        fenetre = next(f for f in instructeur.jusqua(lambda c: c.salle["etat"] == "en_cours").salle["fenetres"]
                       if f["id"] == poste.bienvenue["fenetre_id"])
        assert (fenetre["navire"], fenetre["fenetre"]) == (NAVIRE, "conning")
        assert not any(m["type"] == "affectation" for m in poste.recus)
        assert instructeur.envoyer("exercice", action="arreter")["type"] == "accuse"
        assert instructeur.envoyer("configurateur", action="basculer", mode="configuration", cabine="Cabine 1",
                                   ident="")["type"] == "accuse"
        assert poste.attendre("affectation")["mode"] == "configuration"
        poste.fermer()
        serveur.clients.remove(poste)
        while any(e["present"] for e in instructeur.attendre("cabines")["ecrans"]):
            pass
        accueil = serveur.cabine("conning", navire="")
        accueil.envoyer("ecran", **ANNONCE)
        _disposer(instructeur)
        assert accueil.attendre("affectation")["nom"] == "conning"
    finally:
        serveur.fermer_clients()
        serveur.tuer()


def test_appareil_tourne_garde_son_ecran():
    cabines = Cabines()
    portrait = {**ANNONCE, "poste": "Fairphone 6", "largeur": 1116, "hauteur": 2484}
    ident = cabines.annoncer(portrait, set())
    paysage = {**portrait, "largeur": 2484, "hauteur": 1116}
    assert cabines.annoncer(paysage, set()) == ident
    assert cabines.annoncer({**paysage, "appareil": "f" * 16}, set()) != ident      # autre appareil du même modèle

# ETDEL © 2026 — tests du serveur : retour d'un poste coupé, fenêtres à l'arrêt et au rechargement
"""Séance d'essai du 14/12/2026 (docs/50_postes.md § 11.11) : un poste muet rend sa place et revient ; dessiner la
cabine ne retire ni rôle ni navire à une fenêtre libre embarquée ; arrêt et rechargement d'un exercice, appareils laissés
allumés compris (docs/20_instruments.md § 6.5)."""

import json
import socket
import time

from .conftest import NAVIRE, SCENARIO, Serveur
from .test_instructeur_cabines import _instruments, _sources_nmea

ANNONCE = dict(poste="PC-CABINE", appareil="a1b2c3d4e5f60718", ecran=0, largeur=1920, hauteur=1080,
               application="instruments", libre=True)


def _preparation(tmp_path):
    return Serveur(tmp_path, "--sans-journaux", scenario=("--preparation", SCENARIO))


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


def test_fenetres_placees_en_attente_a_l_arret_reprises_au_rechargement(tmp_path):
    """Règle d'ETDEL (16/12/2026) : exercice arrêté, les écrans placés passent à leur écran d'attente ; rechargé, chacun
    reprend ce que l'instructeur a configuré, fenêtre libre comprise, sans être relancé. Dessiner la cabine ne retire rien
    à une fenêtre libre embarquée ; placée pour une autre application, elle garde son rôle."""
    serveur = _preparation(tmp_path)
    try:
        instructeur, libre = serveur.instructeur(), serveur.cabine("conning")
        ecran, radar = serveur.cabine("ecran", navire=None), serveur.cabine("radar")
        idents = {}
        for client, pc, application in ((libre, "PC-A", "instruments"), (ecran, "PC-B", "instruments"),
                                        (radar, "PC-C", "radar")):
            client._abonner()
            client.envoyer("ecran", **{**ANNONCE, "poste": pc, "application": application, "libre": client is not ecran})
            idents[pc] = f"{pc}#0@1920x1080"

        def placer(a, b, c):
            places = [{"nom": pc, "ident": idents[pc], "roles": roles, "x": x, "y": 0.8, "largeur": 0.5, "hauteur": 0.3}
                      for (pc, x), roles in zip((("PC-A", -0.6), ("PC-B", 0.0), ("PC-C", 0.6)), (a, b, c))]
            assert instructeur.envoyer("configurateur", action="disposer", cabine="Cabine 1", disposition={
                "oeil": {"x": 0.0, "y": 0.0, "hauteur": 1.2}, "places": places})["type"] == "accuse"

        def exercice(action):
            assert instructeur.envoyer("exercice", action=action)["type"] == "accuse"

        def fenetres():
            return {f["poste"] or f["id"]: (f["fenetre"], f["navire"]) for f in instructeur.salle["fenetres"]}

        placer("gyro", "feux,signaux", "conning")             # PC-C : place qu'un radar ne sait pas montrer
        # Essai du 17/12/2026 : cette place est signalée au poste instructeur, à relancer avec la bonne application.
        relancer = [{"place": "PC-C", "application": "radar", "attendue": "instruments"}]
        instructeur.jusqua(lambda c_: any(m["type"] == "cabines" and any(
            k["cabine"] == "Cabine 1" and k["a_relancer"] == relancer for k in m["cabines"]) for m in c_.recus))
        instructeur.envoyer("configurateur", action="identifier", ident=idents["PC-A"])
        a, b, c = (client.bienvenue["fenetre_id"] for client in (libre, ecran, radar))
        assert fenetres()[a] == ("conning", NAVIRE) and fenetres()[b] == ("ecran", "")
        for _ in range(2):
            exercice("lancer")
            instructeur.jusqua(lambda c_: fenetres().get(b) == ("feux,signaux", NAVIRE))
            assert fenetres()[a] == ("gyro", NAVIRE) and fenetres()[c] == ("radar", NAVIRE)
            assert libre.attendre("affectation", mode="simulation")["roles"] == "gyro"
            exercice("arreter")
            instructeur.jusqua(lambda c_: fenetres().get(b) == ("ecran", ""))
            assert fenetres()[a] == ("ecran", "") and fenetres()[c] == ("radar", NAVIRE)
            assert libre.attendre("affectation", mode="configuration")["nom"] == "PC-A"
    finally:
        serveur.fermer_clients()
        serveur.tuer()


def test_appareils_allumes_le_restent_au_rechargement(tmp_path):
    """Règle d'ETDEL (16/12/2026) : éteints au premier lancement ; allumé, le GP-170 l'est encore au rechargement et
    l'ECDIS reçoit sa position sans que personne n'y touche, même si la fenêtre du GP-170, ouverte libre en cours
    d'exercice, a pris entre-temps sa place de la cabine ; éteint avant l'arrêt, il le reste."""
    serveur = _preparation(tmp_path)
    try:
        instructeur, ecdis = serveur.instructeur(), serveur.cabine("ecdis")
        place = {"nom": "PC-A", "ident": "PC-A#0@1920x1080", "roles": "gp170", "x": 0.0, "y": 0.8, "largeur": 0.5,
                 "hauteur": 0.3}
        assert instructeur.envoyer("configurateur", action="disposer", cabine="Cabine 1", disposition={
            "oeil": {"x": 0.0, "y": 0.0, "hauteur": 1.2}, "places": [place]})["type"] == "accuse"

        def exercice(*actions):
            for action in actions:
                assert instructeur.envoyer("exercice", action=action)["type"] == "accuse"

        def allumes():
            return _instruments(ecdis)["navire"].get("afficheurs_allumes", [])

        def position():                                      # 3 s : GGA à 1 Hz
            return "GP0001" in _sources_nmea(ecdis, 150)

        def regler(marche, copie):
            assert gps.envoyer("afficheur", navire=NAVIRE, instrument="gps", marche=marche, copie=copie)["type"] == "accuse"

        exercice("lancer", "declencher")
        gps = serveur.cabine("gp170", poste="PC-A", numero=1)
        gps._abonner()
        assert gps.envoyer("ecran", **{**ANNONCE, "poste": "PC-A"})["type"] == "accuse"
        time.sleep(1.5)                                      # unités présentes déclarées à la publication suivante
        assert allumes() == [] and not position()
        regler(True, "gp170@PC-A#1")
        assert position()
        for _ in range(2):
            exercice("arreter", "lancer", "declencher")
            time.sleep(1.5)
            assert allumes() == ["gps/gp170@PC-A#0@1920x1080"] and position()
        regler(False, "gp170@PC-A#0@1920x1080")
        exercice("arreter", "lancer", "declencher")
        time.sleep(1.5)
        assert allumes() == [] and not position()
    finally:
        serveur.fermer_clients()
        serveur.tuer()

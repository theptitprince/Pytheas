# ETDEL © 2026 — tests du serveur : écran repris par une fenêtre de cabine reconnectée (ecran.reprise)
"""Décision du 27/11/2026 : `ecran.reprise` (identifiant de la dernière affectation reçue) ; la session qui tient cet
écran n'est coupée que si elle est du même poste et du même appareil et muette depuis plus de DELAI_REPRISE (1,5 s).
Sans le champ, rien ne change (« /2 »). Reprend l'étude `cabine_slash2_point_n_etude` (test_reconnexion_slash2)."""

import json
import socket
import time

import pytest

from pytheas.serveur.cabines import identifiant_ecran

from .conftest import SCENARIO, Serveur

ANNONCE = dict(poste="PC-CABINE", appareil="a1b2c3d4e5f60718", ecran=0, largeur=1920, hauteur=1080,
               application="instruments")
BASE = "PC-CABINE#0@1920x1080"
SILENCE = 2.5          # s : câble arraché depuis plus de DELAI_REPRISE, moins que DUREE_ABONNEMENT (5 s)


def _ecran_de(etat, fenetre_id):
    return next((e for e in etat["ecrans"] if e["present"] and e["fenetre_id"] == fenetre_id), None)


def _dernier_cabines(client):
    return next(m for m in reversed(client.recus) if m["type"] == "cabines")


def _ancienne_placee(serveur):
    """Poste instructeur, et ancienne session annoncée, placée (« conning »), abonnée UDP une seule fois puis muette
    (câble arraché : rien ne part plus, la socket reste ouverte côté serveur)."""
    instructeur = serveur.instructeur()
    ancienne = serveur.cabine("ecran", navire=None)
    assert ancienne.envoyer("ecran", **ANNONCE)["type"] == "accuse"
    place = {"nom": "conning", "ident": BASE, "roles": "conning", "x": 0.0, "y": 0.8, "largeur": 0.5, "hauteur": 0.3}
    disposition = {"oeil": {"x": 0.0, "y": 0.0, "hauteur": 1.2}, "places": [place]}
    assert instructeur.envoyer("configurateur", action="disposer", cabine="Essai",
                               disposition=disposition)["type"] == "accuse"
    udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp.sendto(json.dumps({"type": "abonnement", "session": ancienne.bienvenue["session"]}).encode(),
               ("127.0.0.1", ancienne.bienvenue["port_udp"]))
    return instructeur, ancienne, udp


def _reconnecter(serveur, instructeur, **annonce):
    nouvelle = serveur.cabine("ecran", navire=None)
    nouvelle._abonner()
    assert nouvelle.envoyer("ecran", **annonce)["type"] == "accuse"
    fid = nouvelle.bienvenue["fenetre_id"]
    instructeur.jusqua(lambda c: c.recus[-1]["type"] == "cabines" and _ecran_de(c.recus[-1], fid) is not None)
    return nouvelle, _ecran_de(instructeur.recus[-1], fid)


def test_sans_reprise_la_fenetre_reconnectee_reste_slash2(tmp_path):
    """Un Phileas sans le champ : comme avant, « /2 » sans place, gardé après la mort de l'ancienne session."""
    serveur = Serveur(tmp_path, "--sans-journaux", scenario=("--preparation", SCENARIO))
    try:
        instructeur, _, _ = _ancienne_placee(serveur)
        time.sleep(SILENCE)
        nouvelle, ecran = _reconnecter(serveur, instructeur, **ANNONCE)
        assert ecran["ident"] == BASE + "/2" and ecran["place"] == ""
        instructeur.jusqua(lambda c: c.recus[-1]["type"] == "cabines" and not next(
            e for e in c.recus[-1]["ecrans"] if e["ident"] == BASE)["present"])
        ecran = _ecran_de(instructeur.recus[-1], nouvelle.bienvenue["fenetre_id"])
        assert ecran["ident"] == BASE + "/2" and ecran["place"] == ""
        assert not any("repris" in ligne for ligne in serveur.lignes)
    finally:
        serveur.fermer_clients()
        serveur.tuer()


def test_reprise_rend_l_ecran_et_coupe_l_ancienne_session(tmp_path):
    serveur = Serveur(tmp_path, "--sans-journaux", scenario=("--preparation", SCENARIO))
    try:
        instructeur, _, _ = _ancienne_placee(serveur)
        numero = _dernier_cabines(instructeur)["ecrans"][0]["numero"]
        time.sleep(SILENCE)
        t0 = time.monotonic()
        nouvelle, ecran = _reconnecter(serveur, instructeur, **ANNONCE, reprise=BASE)
        assert time.monotonic() - t0 < 3.0          # dès la reconnexion, avant l'expiration de l'abonnement
        assert ecran["ident"] == BASE and ecran["numero"] == numero and ecran["place"] == "conning"
        assert [e["ident"] for e in _dernier_cabines(instructeur)["ecrans"]] == [BASE]   # aucun « /2 »
        assert any("repris" in ligne and "ancienne session coupée" in ligne for ligne in serveur.lignes)
        affectation = next((m for m in reversed(nouvelle.recus) if m["type"] == "affectation"), None) or \
            nouvelle.attendre("affectation")
        assert affectation["ident"] == BASE and affectation["roles"] == "conning"
    finally:
        serveur.fermer_clients()
        serveur.tuer()


def test_reprise_ne_coupe_pas_une_session_qui_vient_d_envoyer(tmp_path):
    """Une vraie seconde fenêtre : l'ancienne a envoyé dans la dernière seconde, elle garde l'écran ; « /2 »."""
    serveur = Serveur(tmp_path, "--sans-journaux", scenario=("--preparation", SCENARIO))
    try:
        instructeur, ancienne, udp = _ancienne_placee(serveur)
        time.sleep(SILENCE)
        udp.sendto(json.dumps({"type": "abonnement", "session": ancienne.bienvenue["session"]}).encode(),
                   ("127.0.0.1", ancienne.bienvenue["port_udp"]))
        nouvelle, ecran = _reconnecter(serveur, instructeur, **ANNONCE, reprise=BASE)
        assert ecran["ident"] == BASE + "/2" and ecran["place"] == ""
        assert _ecran_de(_dernier_cabines(instructeur), ancienne.bienvenue["fenetre_id"])["ident"] == BASE
        affectation = next((m for m in reversed(nouvelle.recus) if m["type"] == "affectation"), None) or \
            nouvelle.attendre("affectation")
        assert affectation["ident"] == BASE + "/2"      # sa prochaine reprise nommera « /2 »
        assert not any("repris" in ligne for ligne in serveur.lignes)
    finally:
        serveur.fermer_clients()
        serveur.tuer()


def test_reprise_d_un_autre_appareil_ne_coupe_pas(tmp_path):
    serveur = Serveur(tmp_path, "--sans-journaux", scenario=("--preparation", SCENARIO))
    try:
        instructeur, ancienne, _ = _ancienne_placee(serveur)
        time.sleep(SILENCE)
        _, ecran = _reconnecter(serveur, instructeur, **{**ANNONCE, "appareil": "ffffffffffffffff"}, reprise=BASE)
        assert ecran["ident"] != BASE and ecran["place"] == ""
        assert _ecran_de(_dernier_cabines(instructeur), ancienne.bienvenue["fenetre_id"])["ident"] == BASE
        assert not any("repris" in ligne for ligne in serveur.lignes)
    finally:
        serveur.fermer_clients()
        serveur.tuer()


def test_deux_fenetres_vivantes_sur_le_meme_ecran_donnent_slash2(tmp_path):
    """Garde-fou (étude) : deux fenêtres vivantes (UDP renouvelé), même identité : la seconde reste « /2 », y compris
    après 8 s (aucun abonnement n'expire)."""
    serveur = Serveur(tmp_path, "--sans-journaux", scenario=("--preparation", SCENARIO))
    try:
        instructeur = serveur.instructeur()
        une, deux = serveur.cabine("ecran", navire=None), serveur.cabine("ecran", navire=None)
        une._abonner()
        deux._abonner()
        assert une.envoyer("ecran", **ANNONCE)["type"] == "accuse"
        assert deux.envoyer("ecran", **ANNONCE)["type"] == "accuse"
        time.sleep(8.0)
        assert instructeur.envoyer("configurateur", action="identifier", ident=BASE)["type"] == "accuse"
        idents = {e["fenetre_id"]: e["ident"] for e in _dernier_cabines(instructeur)["ecrans"] if e["present"]}
        assert idents == {une.bienvenue["fenetre_id"]: BASE, deux.bienvenue["fenetre_id"]: BASE + "/2"}
    finally:
        serveur.fermer_clients()
        serveur.tuer()


@pytest.mark.parametrize("poste", ["PC-CABINE ", "PC-" + "X" * 60])
def test_reprise_poste_nettoye_ou_borne(tmp_path, poste):
    """Poste à espace final ou plus long que la borne : `ecrans` garde le texte nettoyé, la reprise compare le même."""
    annonce = {**ANNONCE, "poste": poste}
    base = identifiant_ecran(poste, 0, 1920, 1080)
    serveur = Serveur(tmp_path, "--sans-journaux", scenario=("--preparation", SCENARIO))
    try:
        instructeur = serveur.instructeur()
        ancienne = serveur.cabine("ecran", navire=None)
        assert ancienne.envoyer("ecran", **annonce)["type"] == "accuse"
        udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        udp.sendto(json.dumps({"type": "abonnement", "session": ancienne.bienvenue["session"]}).encode(),
                   ("127.0.0.1", ancienne.bienvenue["port_udp"]))
        time.sleep(SILENCE)
        _, ecran = _reconnecter(serveur, instructeur, **annonce, reprise=base)
        assert ecran["ident"] == base
        assert any("repris" in ligne for ligne in serveur.lignes)
    finally:
        serveur.fermer_clients()
        serveur.tuer()

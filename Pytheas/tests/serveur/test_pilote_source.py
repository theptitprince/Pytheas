# ETDEL © 2026 — tests du serveur : pilote sans source du cap (refus, alarme), afficheur éteint sans effet, rejeu
"""Pilote, source du cap absente (docs/20_instruments.md § 6.5, § 6.9, § 6.10 ; docs/00_cadre.md § 4.8) : par le vrai
réseau, GYRO 1 et GYRO 2 hors service dès la préparation : mode cap refusé, alarme ; sur le compas magnétique, l'afficheur
du gyrocompas éteint puis rallumé ne change rien au pilote ; la session se rejoue au bit près."""

from __future__ import annotations

import copy
import subprocess
import sys

import pytest

from .conftest import NAVIRE, RACINE, SCENARIO

pytestmark = pytest.mark.lent


def _pilote(client, condition) -> dict:
    """Prochain état du pilote (etat_pilote) qui remplit `condition`."""
    while True:
        message = client.attendre("etat_pilote", navire=NAVIRE)
        if condition(message["pilote"]):
            return message["pilote"]


def _attendre_pas(instructeur, nombre: int) -> None:
    depart = instructeur.pas()
    while instructeur.pas() < depart + nombre:
        pass


@pytest.fixture(scope="module")
def essai(lancer_serveur):
    """Gyrocompas hors service à la préparation ; mode cap demandé sur le gyrocompas, puis sur le compas magnétique,
    afficheur du gyrocompas éteint et rallumé ; rend les états relevés et le dossier de la session close."""
    serveur = lancer_serveur(scenario=("--preparation", SCENARIO))
    instructeur = serveur.instructeur()
    preparation = copy.deepcopy(instructeur.salle["preparation"])
    propre = next(navire for navire in preparation["navires"] if navire["nom"] == NAVIRE)
    propre["instruments"] = [nom for nom in propre["instruments"] if nom not in ("gyro1", "gyro2")]
    assert instructeur.envoyer("preparation", preparation=preparation)["type"] == "accuse"
    assert instructeur.envoyer("exercice", action="lancer")["type"] == "accuse"
    instructeur.jusqua(lambda c: c.salle["etat"] == "en_cours")
    assert instructeur.envoyer("exercice", action="declencher")["type"] == "accuse"
    assert instructeur.temps_avance()
    conning = serveur.cabine("conning")
    assert conning.envoyer("commande", navire=NAVIRE, groupe="")["type"] == "accuse"
    releves = {"accuse_refus": conning.envoyer("pilote", navire=NAVIRE, mode="cap")}
    releves["refuse"] = _pilote(conning, lambda p: p["source_absente"])
    assert conning.envoyer("pilote", navire=NAVIRE, source="magnetique", mode="cap")["type"] == "accuse"
    releves["engage"] = _pilote(conning, lambda p: p["mode"] == "cap")
    assert conning.envoyer("afficheur", navire=NAVIRE, instrument="gyro", marche=False)["type"] == "accuse"
    _attendre_pas(instructeur, 25)
    assert conning.envoyer("afficheur", navire=NAVIRE, instrument="gyro", marche=True)["type"] == "accuse"
    _attendre_pas(instructeur, 25)
    releves["apres_afficheur"] = [
        m["pilote"] for m in conning.recus if m["type"] == "etat_pilote" and m.get("navire") == NAVIRE]
    dossier = serveur.dossier_session
    assert serveur.arreter() == 0
    return releves, dossier


def test_mode_cap_refuse_sur_un_gyrocompas_hors_service(essai):
    releves, _ = essai
    accuse = releves["accuse_refus"]
    assert accuse["type"] == "accuse" and accuse["pilote"]["mode"] == "manuel" and accuse["pilote"]["source_absente"]
    assert (releves["refuse"]["mode"], releves["refuse"]["source"]) == ("manuel", "gyro1")


def test_source_presente_choisie_alarme_tombee(essai):
    engage = essai[0]["engage"]
    assert (engage["source"], engage["source_absente"]) == ("magnetique", False)


def test_afficheur_eteint_ne_change_rien_au_pilote(essai):
    """§ 6.5 : l'afficheur éteint ne retire pas la source ; le pilote reste en mode cap, sans alarme."""
    etats = essai[0]["apres_afficheur"]
    depuis = next(i for i, p in enumerate(etats) if p["mode"] == "cap")
    assert all(p["mode"] == "cap" and not p["source_absente"] for p in etats[depuis:])


def test_session_rejouee_au_bit_pres(essai):
    _, dossier = essai
    rejeu = subprocess.run([sys.executable, "-m", "pytheas.outils.rejouer", str(dossier), "--sans-trace-fine"],
                           cwd=RACINE, capture_output=True, encoding="utf-8", errors="replace", timeout=600)
    assert rejeu.returncode == 0, rejeu.stdout[-3000:] + rejeu.stderr[-3000:]

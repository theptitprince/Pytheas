# ETDEL © 2026 — tests du serveur : statut de navigation et livrée du trafic, en préparation et en direct, rejeu
"""docs/50_postes.md, À faire 0.26.0 (§ 9.3, § 9.4, § 10.2, § 10.3) : statut du trafic donné à sa création et changé à
un point de route, livrée changée en place, par le vrai réseau ; session jouée puis rejouée au bit près."""

from __future__ import annotations

import json
import subprocess
import sys
import time

import pytest

from .conftest import CIBLE_E, CIBLE_N, DELAI, RACINE, SCENARIO

# Eau libre de la rade de la zone d'essai, à 1 km au Nord du navire propre (position de test_deroule.CIBLE ; ferry de
# 100 m : le pétrolier y touche le fond).
CIBLE = {"nom": "cible", "modele": "ferry_hiroshima", "n": CIBLE_N, "e": CIBLE_E, "cap": 1.5708, "vitesse": 3.0}
# Route vers l'Est : le statut change au point 0, 15 m devant le navire.
ROUTE = {"points": [{"n": CIBLE_N, "e": CIBLE_E + 15.0, "statut": "manoeuvre_restreinte"},
                    {"n": CIBLE_N, "e": CIBLE_E + 3000.0}],
         "vitesse": 3.0}


def _navire_prepare(instructeur, nom):
    return next(n for n in instructeur.salle["preparation"]["navires"] if n["nom"] == nom)


def test_statut_et_livree_en_preparation(salle_preparation):
    """§ 9.3, § 9.4 : en préparation, le trafic ajouté porte son statut ; sa livrée se change en place ; une livrée
    inconnue est refusée sans toucher au navire ; un statut à un navire de cabine est refusé."""
    serveur, instructeur = salle_preparation
    reponse = instructeur.envoyer("pnj", action="ajouter", navire={**CIBLE, "statut": "mouillage", "vitesse": 0.0})
    assert reponse["type"] == "accuse", reponse
    assert _navire_prepare(instructeur, "cible")["statut"] == "mouillage"
    assert instructeur.envoyer("pnj", action="livree", nom="cible", livree="rouge_ile")["type"] == "accuse"
    navire = _navire_prepare(instructeur, "cible")
    assert navire["livree"] == "rouge_ile" and navire["motif"] == "" and navire["statut"] == "mouillage"
    assert instructeur.envoyer("pnj", action="livree", nom="cible", livree="pas_une_livree")["type"] == "erreur"
    assert _navire_prepare(instructeur, "cible")["livree"] == "rouge_ile"
    preparation = json.loads(json.dumps(instructeur.salle["preparation"]))
    cabine = next(n for n in preparation["navires"] if n["cabine"])
    cabine["statut"] = "mouillage"
    assert instructeur.envoyer("preparation", preparation=preparation)["type"] == "erreur"


@pytest.mark.lent
def test_session_statut_change_a_un_point_de_route_rejouee(lancer_serveur, tmp_path_factory):
    """§ 9.3, § 10.3 : exercice en cours : trafic ajouté en direct avec son statut, route dont un point le change ;
    l'état publié le montre, feux et marques suivent ; sa livrée change en place (message navires) ; la session
    archivée (ajout, route, événements) se rejoue au bit près."""
    enregistrements = tmp_path_factory.mktemp("enregistrements")
    serveur = lancer_serveur("--enregistrements", str(enregistrements))
    instructeur = serveur.instructeur()
    reponse = instructeur.envoyer("pnj", action="ajouter", navire={**CIBLE, "statut": "non_maitre"})
    assert reponse["type"] == "accuse", reponse
    assert instructeur.envoyer("route", navire="cible", route=ROUTE)["type"] == "accuse"
    limite, cible = time.monotonic() + 2 * DELAI, None
    while time.monotonic() < limite:
        cible = next((n for n in instructeur.etat()["navires"] if n["nom"] == "cible"), None)
        if cible is not None and cible.get("statut") == "manoeuvre_restreinte":
            break
    assert cible is not None and cible["statut"] == "manoeuvre_restreinte", cible
    assert cible["marques"] == "BLB"
    avant = len(instructeur.recus)
    reponse = instructeur.envoyer("pnj", action="livree", nom="cible", livree="rouge_ile")
    assert reponse["type"] == "accuse", reponse
    # Trafic changé en direct : les postes ouverts reçoivent `navires` seul, pas la zone (décor gardé).
    recus = [m["type"] for m in instructeur.recus[avant:]]
    assert "navires" in recus and "zone" not in recus, recus
    (decrit,) = [n for n in instructeur.navires["navires"] if n["nom"] == "cible"]
    assert decrit["livree"] == "rouge_ile"
    dossier = serveur.dossier_session
    assert serveur.arreter() == 0

    lignes = (dossier / "journal_ordres.jsonl").read_text(encoding="utf-8").splitlines()
    ordres = [json.loads(ligne) for ligne in lignes]
    (ajout,) = [ligne for ligne in ordres if ligne["genre"] == "pnj"]
    assert ajout["description"]["etat"]["discrets"]["statut"] == "non_maitre"
    (route,) = [ligne for ligne in ordres if ligne["genre"] == "route"]
    assert route["route"]["points"][0]["statut"] == "manoeuvre_restreinte"
    anomalies = (dossier / "anomalies.jsonl").read_text(encoding="utf-8")
    assert '"quoi": "statut"' in anomalies.replace('":"', '": "') and "livree" in anomalies
    rejeu = _rejouer(dossier)
    assert rejeu.returncode == 0, rejeu.stdout[-3000:] + rejeu.stderr[-3000:]


def _rejouer(dossier) -> subprocess.CompletedProcess:
    """Outil de rejeu de la session archivée (code 0 : identique au bit près)."""
    return subprocess.run([sys.executable, "-m", "pytheas.outils.rejouer", str(dossier), "--sans-trace-fine"],
                          cwd=RACINE, capture_output=True, encoding="utf-8", errors="replace", timeout=600)


@pytest.mark.lent
def test_trafic_ajoute_avant_le_declenchement_publie_avec_son_statut(lancer_serveur, tmp_path_factory):
    """§ 9.3, § 10.2 : monde chargé, temps pas encore déclenché : le trafic ajouté est publié avec son statut (par
    défaut : en pêche pour un chalutier), avant comme après le déclenchement ; la session se rejoue au bit près."""
    enregistrements = tmp_path_factory.mktemp("enregistrements")
    serveur = lancer_serveur("--enregistrements", str(enregistrements), scenario=("--preparation", SCENARIO))
    instructeur = serveur.instructeur()
    assert instructeur.envoyer("exercice", action="lancer")["type"] == "accuse"
    instructeur.jusqua(lambda c: c.salle["etat"] == "en_cours")
    instructeur.etat()                       # abonné avant l'ajout : l'aperçu publié aussitôt est reçu
    chalut = {"nom": "chalut", "modele": "peche_chalutier", "n": CIBLE_N, "e": CIBLE_E, "cap": 1.5708, "vitesse": 2.0}
    reponse = instructeur.envoyer("pnj", action="ajouter", navire=chalut)
    assert reponse["type"] == "accuse", reponse
    (publie,) = [n for n in instructeur.etat()["navires"] if n["nom"] == "chalut"]
    assert publie["statut"] == "peche" and publie["barres"] == [] and instructeur.salle["declenche"] is False
    assert instructeur.envoyer("exercice", action="declencher")["type"] == "accuse"
    assert instructeur.temps_avance()
    (publie,) = [n for n in instructeur.etat()["navires"] if n["nom"] == "chalut"]
    assert publie["statut"] == "peche" and publie["marques"] == "VH"
    dossier = serveur.dossier_session
    assert serveur.arreter() == 0
    rejeu = _rejouer(dossier)
    assert rejeu.returncode == 0, rejeu.stdout[-3000:] + rejeu.stderr[-3000:]

# ETDEL © 2026 — tests : scénario livré « Entrée du port du Havre — Ferry 215 m », dix minutes sans personne à la barre
"""Seul scénario livré avec le simulateur (décision d'ETDEL du 17/12/2026) : il se lit et se vérifie, l'exercice se crée
sur le monde `manche` du dépôt, et 10 minutes de temps simulé (30 000 pas de 20 ms, hors réseau, sans ordre : barre
du ferry à zéro, courant de marée du monde) se passent sans échouage ni contact d'aucun navire (ni figé, ni événement
de contact du monde : genres « figeage », « bouee », « defense », `pytheas.serveur.contacts`) ; les navires à quai
restent immobiles et « a_quai » ; le ferry et le porte-conteneurs sortant se croisent dans le chenal d'accès.
Essai sauté s'il manque le monde. Les trois essais de dix minutes sont marqués `lent`."""

from __future__ import annotations

import math
from pathlib import Path

import pytest

from pytheas.commun.bibliotheque import lire_scenario
from pytheas.serveur.scenario.exercice import charger_exercice

RACINE = Path(__file__).resolve().parents[2]
SCENARIO = RACINE / "bibliotheque" / "scenarios" / "entree_du_havre_ferry_215.toml"
MONDE = RACINE / "monde" / "manche" / "monde.json"          # monde du dépôt où le test tourne
DIX_MINUTES = 30000                                          # pas de 20 ms
CONTACTS = ("figeage", "bouee", "defense")
A_QUAI = ("a_quai_port_2000_poste_4", "a_quai_port_2000_poste_9", "a_quai_roger_meunier")
# Axe du chenal d'accès (LHV-RECTRC-0001 du maître du Havre, n = y, e = x) : abscisse s le long de l'axe, vers l'entrée.
AXE_A, AXE_B = (472442.5, 600000.0), (471569.6, 603103.9)


def abscisse(etat) -> float:
    un, ue = AXE_B[0] - AXE_A[0], AXE_B[1] - AXE_A[1]
    lg = math.hypot(un, ue)
    return ((float(etat.eta[0]) - AXE_A[0]) * un + (float(etat.eta[1]) - AXE_A[1]) * ue) / lg


def test_scenario_livre_se_lit():
    donnees = lire_scenario(SCENARIO)
    assert donnees["identite"]["nom"] == "Entrée du port du Havre — Ferry 215 m"
    assert donnees["simulation"]["zone"] == "manche"
    navires = {n["nom"]: n for n in donnees["navires"]}
    assert [nom for nom, n in navires.items() if n["joue"]] == ["propre"] and navires["propre"]["modele"] == "ferry_215"
    assert all(navires[nom].get("statut") == "a_quai" for nom in A_QUAI)
    assert navires["porte_conteneurs_sortant"]["modele"].startswith("conteneurs_")
    assert sum(n["modele"].startswith("chalutier_") for n in navires.values()) == 2


@pytest.fixture(scope="module")
def dix_minutes():
    if not MONDE.is_file():
        pytest.skip(f"monde manche absent ({MONDE})")
    monde = charger_exercice(SCENARIO, zone=MONDE).monde
    depart = {nom: [float(v) for v in etat.eta[[0, 1, 5]]] for nom, etat in monde.etats.items()}
    ecart_min = math.inf
    for _ in range(DIX_MINUTES):
        monde.avancer()
        ferry, porte = monde.etats["propre"], monde.etats["porte_conteneurs_sortant"]
        ecart_min = min(ecart_min, math.dist(ferry.eta[:2], porte.eta[:2]))
    return monde, depart, ecart_min


@pytest.mark.lent
def test_dix_minutes_sans_echouage_ni_contact(dix_minutes):
    monde, _, _ = dix_minutes
    assert monde.numero_pas == DIX_MINUTES
    assert {nom: etat.discrets["fige"] for nom, etat in monde.etats.items() if "fige" in etat.discrets} == {}
    assert [ev for ev in monde.evenements if ev.get("genre") in CONTACTS] == []


@pytest.mark.lent
def test_dix_minutes_navires_a_quai_immobiles(dix_minutes):
    monde, depart, _ = dix_minutes
    for nom in A_QUAI:
        etat = monde.etats[nom]
        assert [float(v) for v in etat.eta[[0, 1, 5]]] == depart[nom]
        assert float(etat.nu[0]) == 0.0 and etat.discrets["statut"] == "a_quai" and etat.discrets["quai"] is True


@pytest.mark.lent
def test_dix_minutes_ferry_en_route_et_croisement(dix_minutes):
    """Ferry toujours à flot et en route vers l'entrée ; le porte-conteneurs est passé à l'Ouest de lui (croisement
    fait), à plus de 100 m de centre à centre (demi-largeurs : 13,9 m et 27,4 m)."""
    monde, depart, ecart_min = dix_minutes
    ferry, porte = monde.etats["propre"], monde.etats["porte_conteneurs_sortant"]
    assert float(ferry.nu[0]) > 3.0 and "fige" not in ferry.discrets
    assert abscisse(ferry) - abscisse(porte) > 500.0
    assert ecart_min > 100.0

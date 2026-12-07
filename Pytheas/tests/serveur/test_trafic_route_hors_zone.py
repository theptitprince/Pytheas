# ETDEL © 2026 — tests du serveur : route de trafic hors de la zone refusée aussi en préparation
"""docs/50_postes.md § 9.2, § 10.2 : en préparation comme en cours, une route dont un point sort de l'emprise ou dont une
vitesse sort de [0, 30 nœuds] est refusée avec son motif ; la route précédente du navire reste."""

from __future__ import annotations

from .conftest import CIBLE_E, CIBLE_N
from .test_trafic_statut import CIBLE, ROUTE, _navire_prepare


def test_route_hors_zone_refusee_en_preparation(salle_preparation):
    serveur, instructeur = salle_preparation
    assert instructeur.envoyer("pnj", action="ajouter", navire=CIBLE)["type"] == "accuse"
    assert instructeur.envoyer("route", navire="cible", route=ROUTE)["type"] == "accuse"
    hors = {"points": [{"n": CIBLE_N + 1.0e7, "e": CIBLE_E}], "vitesse": 3.0}
    reponse = instructeur.envoyer("route", navire="cible", route=hors)
    assert reponse["type"] == "erreur" and "hors de l'emprise" in str(reponse), reponse
    rapide = {"points": [{"n": CIBLE_N, "e": CIBLE_E + 100.0}], "vitesse": 99.0}
    assert instructeur.envoyer("route", navire="cible", route=rapide)["type"] == "erreur"
    navire = _navire_prepare(instructeur, "cible")
    assert navire["motif"] == "" and navire["route"]["points"][1]["e"] == CIBLE_E + 3000.0

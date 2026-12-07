# ETDEL © 2026 — test du serveur : message cabines au poste instructeur à chaque changement de préparation
"""Exercice préparé sans cabine (17/11/2026) : un navire ajouté avec une cabine sans écran fait paraître sa cabine."""

from __future__ import annotations

import copy



def _noms(client) -> list[str]:
    return [c["cabine"] for c in next(m for m in reversed(client.recus) if m["type"] == "cabines")["cabines"]]


def test_cabine_d_un_navire_ajoute_diffusee_sans_ecran(salle_preparation):
    serveur, instructeur = salle_preparation
    vue = serveur.cabine("vue3d")
    instructeur.jusqua(lambda c: any(m["type"] == "cabines" for m in c.recus))
    assert _noms(instructeur) == ["Cabine 1"]            # à l'ouverture : préparation seule, ni écran ni disposition
    preparation = copy.deepcopy(serveur.preparation_origine)
    preparation["navires"].append({**preparation["navires"][0], "nom": "second", "cabine": "Cabine 2",
                                    "n": preparation["navires"][0]["n"] + 1000.0, "lat": None, "lon": None})
    assert instructeur.envoyer("preparation", preparation=preparation)["type"] == "accuse"
    assert _noms(instructeur) == ["Cabine 1", "Cabine 2"]   # avant l'accusé : la cabine d'attente est déjà là
    for navire in preparation["navires"]:
        navire["cabine"] = ""
    assert instructeur.envoyer("preparation", preparation=preparation)["type"] == "accuse"
    assert _noms(instructeur) == []                      # un message vide efface les cabines d'attente
    n = len(instructeur.recus)
    assert instructeur.envoyer("preparation", preparation=preparation)["type"] == "accuse"
    assert _noms(instructeur) == [] and any(m["type"] == "cabines" for m in instructeur.recus[n:])   # un par changement
    assert all(m["type"] != "cabines" for m in vue.recus)                 # jamais aux autres rôles

# ETDEL © 2026 — tests : cartes S-57 livrées (rendus du paquet) dans le plan et l'emprise de leur zone
"""Chaque carte `carte_s57` publiée par une zone livrée (`monde\\<zone>\\`) recoupe l'emprise de sa zone et porte le
SHA-256 de son fichier. Défaut attrapé (essai du 17/12/2026) : rendu de la zone `essai` resté dans l'ancien plan
local après le passage au Lambert Manche, carte vide au poste instructeur et à l'ECDIS."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from pytheas.commun.zone import charger_zone

RACINE = Path(__file__).resolve().parents[2]
ZONES = sorted(p.parent.name for p in (RACINE / "monde").glob("*/zone.toml")) + \
    sorted(p.parent.name for p in (RACINE / "monde").glob("*/monde.json"))


@pytest.mark.parametrize("nom", ZONES)
def test_cartes_s57_dans_la_zone(nom):
    zone = charger_zone(nom)
    cartes = [f for f in (zone.paquet or {}).get("fichiers", []) if f["role"] == "carte_s57"]
    assert cartes, f"zone {nom} : aucune carte S-57 publiée"
    for carte in cartes:
        chemin = Path(zone.paquet["dossier"]) / carte["chemin"]
        assert hashlib.sha256(chemin.read_bytes()).hexdigest() == carte["sha256"], f"{carte['chemin']} : empreinte"
        emprise = json.loads(chemin.read_text(encoding="utf-8"))["emprise"]
        assert emprise["n_min"] < zone.n_max and emprise["n_max"] > zone.n_min \
            and emprise["e_min"] < zone.e_max and emprise["e_max"] > zone.e_min, \
            f"{carte['chemin']} : hors de l'emprise de la zone {nom} (rendu d'un autre plan ?)"

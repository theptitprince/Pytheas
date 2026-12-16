# ETDEL © 2026 — tests du serveur : orientation du ciel étoilé publiée dans les flux etat et monde
"""`navires[].ciel` : même valeur dans `etat` et `monde`, à la place du navire (pas au centre de la zone) et à l'heure
d'éclairage ; absente pour un exercice sans date."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from pytheas.commun.etoiles import orientation_ciel
from pytheas.serveur.publication import message_etat, message_monde, prendre_instantane
from pytheas.serveur.scenario.exercice import charger_exercice

from .test_u_eau_verite import SCENARIO


def test_ciel_au_navire_a_l_heure_d_eclairage(tmp_path):
    chemin = tmp_path / "essai.toml"
    chemin.write_text(SCENARIO.format(vitesse=0.0), encoding="utf-8")
    exercice = charger_exercice(chemin)
    exercice.debut = datetime(2026, 12, 16, 23, tzinfo=timezone.utc)
    instantane = prendre_instantane(exercice.monde)
    eclairage = {"decalage": 3600.0, "transition": 5.0, "changement": 1}
    etat = message_etat(exercice, instantane, False, 1.0, 0.0, eclairage=eclairage)["navires"][0]
    monde = message_monde(exercice, instantane, False, eclairage=eclairage)["navires"][0]
    attendu = orientation_ciel(exercice.debut + timedelta(hours=1), etat["lat"], etat["lon"])
    assert etat["ciel"] == monde["ciel"] == pytest.approx(attendu, abs=1e-6)
    exercice.debut = None
    assert "ciel" not in message_etat(exercice, instantane, False, 1.0, 0.0)["navires"][0]

# ETDEL © 2026 — tests du serveur : marée au navire et visibilité locale publiées dans les flux etat et monde
"""`maree` et `visibilite` des navires (`publication.champs_locaux_monde`) dans `etat` (fenêtre tout_en_un) et dans
`monde`, identiques au même pas ; absentes sans marée variable (zone `essai`) et sans zone de visibilité ; trames lues
par le protocole."""

from __future__ import annotations

import dataclasses
import math
from pathlib import Path

import pytest

from pytheas.commun.protocole import encoder_ligne, lire_message
from pytheas.commun.types import ReglagesEnvironnement, ZoneEnvironnement
from pytheas.serveur.publication import message_etat, message_monde, navires_publies, prendre_instantane
from pytheas.serveur.scenario.exercice import charger_exercice

from .test_u_eau_verite import SCENARIO

RACINE = Path(__file__).resolve().parents[2]
MANCHE = RACINE / "pytheas" / "banc_essais" / "scenarios" / "manche_cote_d_opale_maquette.toml"


def _brume(instantane, publie, visibilite=500.0):
    """Instantané avec une zone de visibilité de l'instructeur autour du navire `publie` (carré de ±0,05°)."""
    lat, lon = publie["lat"], publie["lon"]
    zone = ZoneEnvironnement("brume", ((lat - 0.05, lon - 0.05), (lat - 0.05, lon + 0.05), (lat + 0.05, lon + 0.05),
                                       (lat + 0.05, lon - 0.05)), visibilite=visibilite, bordure=100.0)
    reglages = dataclasses.replace(instantane.environnement, zones=(zone,))
    return dataclasses.replace(instantane, environnement=reglages)


def _champs(message):
    return [(n["nom"], n.get("maree"), n.get("visibilite")) for n in message["navires"]]


def _flux(exercice, instantane):
    etat, monde = message_etat(exercice, instantane, False, 1.0, 0.0), message_monde(exercice, instantane, False)
    for message in (etat, monde):
        lu = lire_message(encoder_ligne(message).decode())
        assert _champs(lu) == [(nom, maree, visibilite) for nom, maree, visibilite in _champs(message)]
    return etat, monde


@pytest.mark.skipif(not (RACINE / "monde" / "manche").is_dir(), reason="monde manche absent de la copie")
def test_maree_et_visibilite_identiques_dans_etat_et_monde():
    exercice = charger_exercice(MANCHE)
    instantane = prendre_instantane(exercice.monde)
    etat, monde = _flux(exercice, instantane)
    assert _champs(etat) == _champs(monde)
    assert all(math.isfinite(maree) and visibilite is None for _, maree, visibilite in _champs(etat))
    publie = etat["navires"][0]
    etat, monde = _flux(exercice, _brume(instantane, publie))
    assert _champs(etat) == _champs(monde)
    assert etat["navires"][0]["visibilite"] == 500.0 and etat["navires"][0]["maree"] == publie["maree"]


def test_absentes_sans_maree_variable_ni_zone(tmp_path):
    chemin = tmp_path / "essai.toml"
    chemin.write_text(SCENARIO.format(vitesse=0.0), encoding="utf-8")
    exercice = charger_exercice(chemin)
    instantane = prendre_instantane(exercice.monde)
    etat, monde = _flux(exercice, instantane)
    assert _champs(etat) == _champs(monde) == [("propre", None, None)]
    assert not any("maree" in n or "visibilite" in n for n in etat["navires"] + monde["navires"])
    brume = _brume(instantane, etat["navires"][0])
    etat, monde = _flux(exercice, brume)
    assert _champs(etat) == _champs(monde) == [("propre", None, 500.0)]
    partages = navires_publies(exercice, brume)          # dicts partagés des flux : jamais modifiés
    message_etat(exercice, brume, False, 1.0, 0.0, navires_calcules=partages)
    assert "visibilite" not in partages["propre"]


def test_retard_abandonne_publie_seulement_s_il_est_positif(tmp_path):
    """`etat.retard_abandonne` : absent à 0 (poste antérieur inchangé), présent et relu par le protocole sinon."""
    chemin = tmp_path / "essai.toml"
    chemin.write_text(SCENARIO.format(vitesse=0.0), encoding="utf-8")
    exercice = charger_exercice(chemin)
    instantane = prendre_instantane(exercice.monde)
    assert "retard_abandonne" not in message_etat(exercice, instantane, False, 1.0, 0.0)
    message = message_etat(exercice, instantane, False, 1.0, 0.0, retard_abandonne=30.0)
    assert lire_message(encoder_ligne(message).decode())["retard_abandonne"] == 30.0

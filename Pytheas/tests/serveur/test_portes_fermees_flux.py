# ETDEL © 2026 — tests du serveur : portes d'écluse fermées publiées dans les flux etat et monde, d'une seule source
"""0.29.0 : `portes_fermees` (portes `cabine` fermées, `publication.portes_fermees_cabine`) dans `etat` (fenêtre
tout_en_un) et dans `monde`, identique ; absent quand aucune porte `cabine` n'est fermée ; trames lues par le protocole."""

from __future__ import annotations

from pytheas.commun.protocole import encoder_ligne, lire_message
from pytheas.serveur import publication
from pytheas.serveur.publication import message_etat, message_monde, prendre_instantane
from pytheas.serveur.scenario.exercice import charger_exercice

from .test_u_eau_verite import SCENARIO


def _messages(tmp_path):
    chemin = tmp_path / "portes.toml"
    chemin.write_text(SCENARIO.format(vitesse=0.0), encoding="utf-8")
    exercice = charger_exercice(chemin)
    instantane = prendre_instantane(exercice.monde)
    return message_etat(exercice, instantane, False, 1.0, 0.0), message_monde(exercice, instantane, False)


def test_portes_fermees_dans_etat_et_monde(tmp_path, monkeypatch):
    monkeypatch.setattr(publication, "portes_fermees_cabine", lambda exercice, instantane: ["P", "Q"])
    etat, monde = _messages(tmp_path)
    assert etat["portes_fermees"] == monde["portes_fermees"] == ["P", "Q"]
    assert lire_message(encoder_ligne(etat).decode())["portes_fermees"] == ["P", "Q"]


def test_portes_fermees_absent_sans_porte_cabine(tmp_path):
    etat, monde = _messages(tmp_path)                 # zone essai : aucune porte
    assert "portes_fermees" not in etat and "portes_fermees" not in monde

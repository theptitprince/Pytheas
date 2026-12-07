# ETDEL © 2026 — tests du serveur : le rejeu annonce un journal incomplet (anomalies erreur_journaux)
"""Rejeu : anomalies « erreur_journaux » de anomalies.jsonl annoncées en tête des avertissements."""

from __future__ import annotations

import json

from pytheas.outils.rejouer import Session, _lire_anomalies, controler


def _avertissements(dossier) -> list[str]:
    session = Session(dossier, {"scenario": {"copie": "s.toml"}, "zone": {}}, [], [], anomalies=_lire_anomalies(dossier / "anomalies.jsonl"))
    return [a for a in controler(session) if a.startswith("journal incomplet")]


def test_deux_erreurs_journaux_annoncees(tmp_path):
    lignes = [json.dumps({"genre": "erreur_journaux"}), "pas du json {", json.dumps({"genre": "autre"}),
              json.dumps({"genre": "erreur_journaux"})]
    (tmp_path / "anomalies.jsonl").write_text("\n".join(lignes), encoding="utf-8")
    assert _avertissements(tmp_path) == ["journal incomplet : 2 écritures perdues, le rejeu peut diverger"]


def test_sans_fichier_aucun_message(tmp_path):
    assert _avertissements(tmp_path) == []

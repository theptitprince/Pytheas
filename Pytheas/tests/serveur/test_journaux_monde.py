# ETDEL © 2026 — tests du serveur : version du monde au journal de session, alertes brèves examinées
"""`edition_zone` (monde en pyramide et ancien format) et examen des alertes d'une durée de 0,1 s."""

from __future__ import annotations

import json
from types import SimpleNamespace

from pytheas.serveur import journaux


def test_edition_pyramide(tmp_path):
    (tmp_path / "paquet.json").write_text(json.dumps(
        {"version": "abc123", "cellules": {"XX3B": {"maitre": "m", "edition": 2}, "XX3A": {"edition": 1}}}), encoding="utf-8")
    zone = tmp_path / "monde.json"
    zone.write_text("{}", encoding="utf-8")
    assert journaux.edition_zone(zone) == {"editions": {"XX3A": "1", "XX3B": "2"}, "empreinte_paquet": "abc123"}


def test_edition_ancien_format_et_absent(tmp_path):
    (tmp_path / "paquet").mkdir()
    (tmp_path / "paquet" / "empreinte.toml").write_text('empreinte = "e1"\n', encoding="utf-8")
    assert journaux.edition_zone(tmp_path / "zone.toml") == {"editions": {}, "empreinte_paquet": "e1"}
    assert journaux.edition_zone(tmp_path / "vide" / "zone.toml") == {"editions": {}, "empreinte_paquet": ""}


def test_alerte_de_cinq_pas_examinee():
    """Alerte de 0,1 s (5 pas de 20 ms) : un pas multiple de l'examen tombe dedans, où qu'elle commence."""
    vus = []
    j = object.__new__(journaux.JournauxSession)
    j._pas_examen, j._pas_trace, j.retard = max(1, round(journaux.PERIODE_EXAMEN / 0.02)), 50, 0.0
    j._lire_instantane = lambda: None
    j._ecrivain = SimpleNamespace(executer=lambda f, *_: vus.append(1))
    j.relever = lambda monde: None
    for debut in range(1, 11):
        vus.clear()
        for pas in range(debut, debut + 5):
            j.apres_pas(SimpleNamespace(numero_pas=pas))
        assert len(vus) == 1, debut

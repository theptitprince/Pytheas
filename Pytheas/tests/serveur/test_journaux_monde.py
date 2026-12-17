# ETDEL © 2026 — tests du serveur : version du monde au journal de session, alertes brèves examinées, lignes d'avant la session
"""`edition_zone` (monde en pyramide et ancien format), examen des alertes d'une durée de 0,1 s, lignes du serveur
d'avant sa première session en tête de son serveur.log."""

from __future__ import annotations

import json
import re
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


def _session_factice(ecrits: list) -> journaux.JournauxSession:
    j = object.__new__(journaux.JournauxSession)
    j._monde, j._dt = SimpleNamespace(numero_pas=0), 0.02
    j._ecrivain = SimpleNamespace(ecrire=lambda fichier, texte, urgent=False: ecrits.append((fichier, texte)))
    return j


def test_lignes_d_avant_la_premiere_session_en_tete_de_son_serveur_log(capsys):
    """Essai du 17/12/2026 : les lignes d'avant le premier lancement (écrans annoncés…) vont en tête du serveur.log
    de la première session, horodatées à leur heure, les plus anciennes au-delà de la borne comptées ; pas dans la
    suivante."""
    from pytheas.serveur.__main__ import _Journal, _LignesAnterieures

    courante, premiere, seconde = [None], [], []
    journal = _Journal(lambda: SimpleNamespace(heure=0.0, numero_pas=0), lambda: courante[0], _LignesAnterieures(3))
    for k in range(5):
        journal(f"écran annoncé {k}")
    courante[0] = _session_factice(premiere)
    journal("exercice lancé")
    log = [texte for fichier, texte in premiere if fichier == journaux.JOURNAL_SERVEUR]
    bloc = log[0].splitlines()
    assert len(log) == 2 and log[1].endswith("] exercice lancé\n")
    assert "2 ligne(s) plus ancienne(s)" in bloc[0] and len(bloc) == 4
    for k, ligne in zip((2, 3, 4), bloc[1:]):
        assert re.fullmatch(rf"\d{{4}}-\d\d-\d\d \d\d:\d\d:\d\d\.\d{{3}} \[00:00:00\.00\] écran annoncé {k}", ligne)
    courante[0] = None
    journal("exercice arrêté")
    courante[0] = _session_factice(seconde)
    journal("exercice relancé")
    assert [texte[-17:] for _, texte in seconde] == ["exercice relancé\n"]
    assert "écran annoncé 0" in capsys.readouterr().out         # la sortie standard, elle, n'a rien perdu

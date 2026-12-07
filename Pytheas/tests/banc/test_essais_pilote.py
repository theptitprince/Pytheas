# ETDEL © 2026 — tests du banc du pilote : mesures, coups de barre, choix du réglage, section [pilote] de la fiche
"""Banc du pilote (docs/20_instruments.md § 6.9) : mesures et choix du réglage sur des cas construits à la main."""

from __future__ import annotations

import tomllib

import pytest

from pytheas.banc_essais.essais_pilote import (
    CAS, MesuresCas, choisir, coups_de_barre, mesurer, remplacer_section, voisins,
)


def test_coups_de_barre():
    assert coups_de_barre([0.0, 5.0, 0.0, -5.0, 0.0]) == (3, 20.0)
    # Va-et-vient de 0,2° : ni inversion ni coup ; course comptée quand même.
    assert coups_de_barre([0.0, 5.0, 4.8, 5.0, 0.0]) == (2, pytest.approx(10.4))
    assert coups_de_barre([1.0, 1.2, 1.0]) == (0, pytest.approx(0.4))


def test_mesurer():
    t = [0.0, 10.0, 20.0, 30.0, 40.0, 100.0, 200.0]
    e = [-30.0, -10.0, 1.5, 0.8, 0.2, 0.1, -0.05]       # virage sur tribord, fin du virage à 20 s
    m = mesurer(t, e, [0.0, 10.0, -5.0, 1.0, 0.0, 0.0, 0.0], +1, 20.0)
    assert m.depassement == 1.5
    assert m.residuel == pytest.approx(0.05)              # dernière minute : de 140 à 200 s
    assert m.tenue == 20.0                                # hors de ±0,5° jusqu'à 30 s
    assert m.conforme
    # Écart encore hors de ±0,5° au dernier point : jamais tenu ; sans fin de virage : jamais tenu.
    assert mesurer(t, e[:-1] + [0.6], [0.0] * 7, +1, 20.0).tenue is None
    assert mesurer(t, e, [0.0] * 7, +1, None).tenue is None
    assert mesurer(t, e, [0.0] * 7, -1, 20.0).depassement == 30.0


def _cas(depassement=0.1, residuel=0.1, tenue=10.0, course=50.0):
    return [MesuresCas(depassement, residuel, tenue, 100.0, 3, 10.0, course / len(CAS))] * len(CAS)


def test_choisir_la_barre_la_plus_calme_dans_les_criteres():
    bilans = {(1.0, 1.0): _cas(course=80.0), (2.0, 1.0): _cas(course=60.0), (0.5, 0.0): _cas(tenue=130.0, course=10.0),
              (4.0, 2.0): _cas(depassement=2.5, course=5.0)}
    assert choisir(bilans) == (2.0, 1.0)
    # À course égale, le plus petit gain.
    assert choisir({(2.0, 1.0): _cas(), (1.0, 4.0): _cas()}) == (1.0, 4.0)


def test_choisir_hors_criteres_le_moins_hors_critere():
    bilans = {(1.0, 1.0): _cas(tenue=240.0, course=10.0), (2.0, 1.0): _cas(tenue=150.0, course=90.0),
              (4.0, 2.0): _cas(tenue=None, course=1.0)}
    assert choisir(bilans) == (2.0, 1.0)


def test_voisins_a_mi_chemin_bornes_comprises():
    assert voisins((1.0, 0.0)) == [(g, c) for g in (0.71, 1.0, 1.41) for c in (0.0, 0.25)]
    assert voisins((8.0, 8.0)) == [(g, c) for g in (5.66, 8.0, 8.94) for c in (5.66, 8.0, 8.94)]
    assert voisins((0.25, 2.0))[0] == (0.16, 1.41)


def test_section_pilote_remplacee_ou_ajoutee():
    bloc = "[pilote]\n# méthode\ngain = 1.41\ncontre_barre = 0.5\n"
    sans = '[identite]\nnom = "x"\n'
    assert tomllib.loads(remplacer_section(sans, bloc))["pilote"] == {"gain": 1.41, "contre_barre": 0.5}
    avec = '[identite]\nnom = "x"\n\n[pilote]\ngain = 3.0\ncontre_barre = 3.0\n\n[apparence]\ncoque = "#000000"\n'
    texte = remplacer_section(avec, bloc)
    lu = tomllib.loads(texte)
    assert lu["pilote"] == {"gain": 1.41, "contre_barre": 0.5} and lu["apparence"] == {"coque": "#000000"}
    assert remplacer_section(texte, bloc) == texte

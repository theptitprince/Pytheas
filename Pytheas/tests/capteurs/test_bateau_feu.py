# ETDEL © 2026 — test du bateau-feu (genre, écho radar, absence de contact) ; non suivi par git.
from types import SimpleNamespace

import pytest

from pytheas.commun.zone import _genre_balise
from pytheas.serveur.capteurs.radar.processus import DEPLACEMENT_BATEAU_FEU, SOMMET_BATEAU_FEU, sigma_navire
from pytheas.serveur.physique.contact import BOUEE, obstacles_zone


@pytest.mark.parametrize("classe, attributs, genre", [
    ("LITVES", {}, "bateau_feu"),
    ("LITFLT", {}, "bateau_feu"),
    ("LIGHTS", {}, None),
    ("BOYCAR", {"CATCAM": 3}, "cardinale_sud"),
])
def test_genre_balise(classe, attributs, genre):
    assert _genre_balise({"classe": classe, "attributs": attributs}) == genre


def test_echo_radar_bateau_feu():
    assert DEPLACEMENT_BATEAU_FEU == pytest.approx(0.525, abs=0.001)           # kt
    assert sigma_navire(DEPLACEMENT_BATEAU_FEU, 9.4e9) == pytest.approx(1918, rel=0.01)    # bande X
    assert sigma_navire(DEPLACEMENT_BATEAU_FEU, 3.0e9) == pytest.approx(1083, rel=0.01)    # bande S
    assert SOMMET_BATEAU_FEU == 12.0


def test_pas_de_contact_bateau_feu():
    balises = (SimpleNamespace(nom="LV", genre="bateau_feu", n=100.0, e=200.0),
               SimpleNamespace(nom="B1", genre="cardinale_sud", n=300.0, e=400.0))
    zone = SimpleNamespace(ouvrages=(), balises=balises, a_terre=lambda n, e: False)
    obstacles = obstacles_zone(zone)
    assert [(o.genre, o.nom) for o in obstacles] == [(BOUEE, "B1")]

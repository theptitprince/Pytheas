# ETDEL © 2026 — tests du radar : grille et repères de marée repris d'un exercice à l'autre sur le même monde
"""`meme_monde` et `preparer_exercice` (docs/20_instruments.md § 6.3) : reprise sur le même monde, reconstruction
sinon, et au moindre doute."""

from __future__ import annotations

import dataclasses
from types import SimpleNamespace

import numpy as np

from pytheas.commun.zone import zone_vierge
from pytheas.serveur.capteurs.radar import processus as P


def _maree(x=(0.0, 100.0), contour=(0.0, 0.0, 50.0)):
    fleuve = SimpleNamespace(x=np.array(x), y=np.array([0.0, 0.0]), demi_largeur=np.array([10.0, 10.0]))
    plan = SimpleNamespace(geometrie=SimpleNamespace(n=np.array(contour), e=np.array([0.0, 50.0, 0.0])))
    return SimpleNamespace(fleuves=(fleuve,), plans=(plan,))


def test_meme_monde():
    terre = object()
    zone = dataclasses.replace(zone_vierge(), terres=(terre,))
    assert P.meme_monde(zone, None, zone, None)
    assert P.meme_monde(zone, None, zone.avec_maree(0.0), None)            # objets partagés, même marée fixe
    assert not P.meme_monde(zone, None, zone.avec_maree(2.0), None)        # maree_m imposée autre
    assert not P.meme_monde(None, None, zone, None)
    assert not P.meme_monde(zone, None, dataclasses.replace(zone, terres=[terre]), None)   # zone relue : objets neufs
    assert not P.meme_monde(zone, None, dataclasses.replace(zone, n_max=zone.n_max + 1.0), None)
    # marée d'un monde : autre coefficient, même géométrie ; géométrie autre ; présence autre
    assert P.meme_monde(zone, _maree(), zone, _maree())
    assert not P.meme_monde(zone, _maree(), zone, _maree(x=(0.0, 101.0)))
    assert not P.meme_monde(zone, _maree(), zone, _maree(contour=(0.0, 1.0, 50.0)))
    assert not P.meme_monde(zone, None, zone, _maree())
    assert not P.meme_monde(zone, _maree(), zone, SimpleNamespace(fleuves=()))      # doute (champ absent) : faux


def _donnees(meme=None):
    monde = {"emprise": (0.0, 1000.0, 0.0, 1000.0), "maree": 0.0, "maree_monde": None, "relief": None,
             "terres": [(np.array([[100.0, 100.0], [100.0, 500.0], [500.0, 500.0], [500.0, 100.0]]), (), 10.0)],
             "batiments": [], "amers": [], "ouvrages": []}
    donnees = {"monde": monde, "antennes": None, "navires": {}}
    if meme is not None:
        donnees["meme_monde"] = meme
    return donnees


def test_reprise_seulement_au_suivant_sur_le_meme_monde():
    premier = P.preparer_exercice(1, _donnees())
    repris = P.preparer_exercice(2, _donnees(True), premier)
    assert repris.grille is premier.grille
    neuve = P.preparer_exercice(2, _donnees(False), premier)
    assert neuve.grille is not premier.grille
    assert np.array_equal(neuve.grille.hauteur, premier.grille.hauteur)
    assert np.array_equal(neuve.grille.classe, premier.grille.classe)
    assert P.preparer_exercice(3, _donnees(True), premier).grille is not premier.grille      # non consécutif
    assert P.preparer_exercice(2, _donnees(), premier).grille is not premier.grille          # clé absente
    assert P.preparer_exercice(2, _donnees(1), premier).grille is not premier.grille         # type inattendu

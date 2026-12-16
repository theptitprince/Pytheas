# ETDEL © 2026 — tests de l'environnement : zone d'essai, fournisseur d'environnement et navires en mémoire
"""Fixtures des tests de `pytheas/serveur/environnement/` et de `physique/vent.py` (docs/10_physique.md § 5.7, § 5.8).

Tout est en mémoire : la zone d'essai (`monde/essai`), un fournisseur `EnvironnementZone` par test, aucun serveur.
"""

from __future__ import annotations

import dataclasses
import math
from datetime import datetime, timezone

import numpy as np
import pytest

from pytheas.commun import geo
from pytheas.commun.bibliotheque import lire_navire
from pytheas.commun.types import EtatNavire
from pytheas.commun.zone import charger_zone
from pytheas.serveur.environnement.champs import fournisseur_j12

DEBUT = datetime(2026, 11, 10, 12, 0, 0, tzinfo=timezone.utc)      # début d'exercice fixe : aucune horloge du PC
NOEUD = 1852.0 / 3600.0                                            # m/s
# Centre de la zone d'essai dans le plan de calcul (Lambert Manche, m) : origine des positions des essais ci-dessous.
_ESSAI = charger_zone("essai")
CENTRE_N, CENTRE_E = 0.5 * (_ESSAI.n_min + _ESSAI.n_max), 0.5 * (_ESSAI.e_min + _ESSAI.e_max)


@pytest.fixture(scope="session")
def zone_essai():
    return charger_zone("essai")


@pytest.fixture(scope="session")
def navires():
    """Données lues des deux navires de la tâche (navire.toml)."""
    return {nom: lire_navire(nom) for nom in ("ferry_cote_d_opale", "kvlcc2")}


@pytest.fixture
def fournisseur(zone_essai, navires):
    """Fabrique d'un fournisseur d'environnement de la zone d'essai, le navire « A » (Côte d'Opale) déclaré.
    `zone` : champs de la zone remplacés (marée, masses volumiques) ; `maree_m` : marée fixe du scénario."""
    def fabrique(graine: int = 7, noms=("A",), maree_m: float | None = None, **zone):
        z = dataclasses.replace(zone_essai, **zone) if zone else zone_essai
        if maree_m is not None:
            z = z.avec_maree(maree_m)
        f = fournisseur_j12(z, DEBUT, graine)
        dim = navires["ferry_cote_d_opale"]["dimensions"]
        for nom in noms:
            f.declarer_navire(nom, dim["Lpp"], dim["B"], 214.5, d=dim["d"], C_b=dim["C_b"])
        return f
    return fabrique


def etat(n: float = 0.0, e: float = 0.0, cap: float = 0.0, u: float = 0.0, v: float = 0.0) -> EtatNavire:
    """Navire au point (n, e) compté depuis le centre de la zone d'essai (m, grille), cap grille `cap` (rad), vitesse
    fond (u, v)."""
    x = EtatNavire.repos()
    x.eta[[0, 1, 5]] = CENTRE_N + n, CENTRE_E + e, cap
    x.nu[[0, 1]] = u, v
    return x


def carre(plan, demi: float = 2000.0, n0: float = 0.0, e0: float = 0.0) -> tuple:
    """Carré de demi-côté `demi` (m) centré en (n0, e0) depuis le centre de la zone d'essai, en (lat, lon) WGS84 comme
    le dessine l'instructeur."""
    n0, e0 = CENTRE_N + n0, CENTRE_E + e0
    coins = [(n0 - demi, e0 - demi), (n0 + demi, e0 - demi), (n0 + demi, e0 + demi), (n0 - demi, e0 + demi)]
    return tuple(tuple(float(x) for x in plan.vers_wgs84(n, e)) for n, e in coins)


def au_vrai(env, n: float = 0.0, e: float = 0.0):
    """Le même environnement, vent, rafale et courant tournés du Nord grille au Nord vrai (+γ au point (n, e) compté
    depuis le centre de la zone d'essai ; ψ = ψ_g + γ) : les essais des réglages s'écrivent en directions vraies."""
    g = math.radians(geo.convergence(CENTRE_E + e, CENTRE_N + n))
    c, s = math.cos(g), math.sin(g)
    tourner = lambda v: np.array([v[0] * c - v[1] * s, v[1] * c + v[0] * s])
    courant = env.courant.copy()
    courant[:, :2] = [tourner(p) for p in env.courant[:, :2]]
    return dataclasses.replace(env, vent_vrai_10m=tourner(env.vent_vrai_10m), rafale=tourner(env.rafale), courant=courant)


def vers(vitesse: float, direction_deg: float) -> np.ndarray:
    """Vecteur (n, e) d'un fluide qui VA vers la direction donnée."""
    a = np.radians(direction_deg)
    return vitesse * np.array([np.cos(a), np.sin(a)])

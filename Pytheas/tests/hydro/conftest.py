# ETDEL © 2026 — tests de l'hydrodynamique : fiches des navires et outils communs, tout en mémoire
"""Outils des tests de `pytheas/serveur/physique/` (coque_mmg, roulis, petits_fonds, berge, contact) : exigences de
docs/10_physique.md § 5.2, 5.3, 5.9 et 5.10. Aucune zone, aucun serveur, aucune horloge."""

from __future__ import annotations

import functools

import numpy as np

from pytheas.commun.bibliotheque import lire_navire, lister_navires
from pytheas.commun.types import EnvironnementLocal

NAVIRES = tuple(lister_navires())
MAQUETTES = ("kvlcc2_l7", "ferry_hiroshima_maquette")          # navires de validation, jamais joués
NAVIRES_JOUES = tuple(nom for nom in NAVIRES if nom not in MAQUETTES)
G = 9.80665                                                      # m/s², pesanteur normale
NOEUD = 1852.0 / 3600.0                                          # m/s
DT = 0.02                                                        # s, pas du simulateur (§ 4.8)


@functools.cache
def fiche(nom: str) -> dict:
    """navire.toml lu (à ne pas modifier : copier avant de changer une valeur)."""
    return lire_navire(nom)


def contexte(u: float = 0.0, v: float = 0.0, r: float = 0.0) -> dict:
    """Contexte d'un module évalué seul : vitesse relative à l'eau (u, v, r)."""
    return {"nu_r": np.array([u, v, 0.0, 0.0, 0.0, r])}


def fond_plat(hauteur: float) -> EnvironnementLocal:
    """Environnement d'un fond plat de `hauteur` m d'eau sous les cinq points de carène."""
    return EnvironnementLocal(hauteurs_eau=np.full(5, float(hauteur)))


# --- Contacts (§ 5.10) : un quai le long du méridien e = 0 (la terre à l'Est), une défense devant lui -----------------
def port_d_essai(fiche_defense: dict | None = None, largeur: float = 1.0):
    """(défense, quai, bouée) : quai nu sur e = 0, de n = 20 à 300 ; défense de `largeur` m de saillie sur n de −5 à
    5, adossée à la terre, face à l'eau en e = −largeur ; bouée en (0, −200). `fiche_defense` : energie (J),
    ecrasement (m), frottement de zone.toml ; sans elle, les valeurs par défaut du § 5.10."""
    from types import SimpleNamespace

    from pytheas.commun.zone import Ouvrage
    from pytheas.serveur.physique.contact import obstacles_zone

    ouvrages = (
        Ouvrage("defense", "defense", np.array([[-5.0, -0.5 * largeur], [5.0, -0.5 * largeur]]), largeur,
                **(fiche_defense or {})),
        Ouvrage("quai", "quai", np.array([[20.0, 0.0], [300.0, 0.0]]), 0.0),
    )
    zone = SimpleNamespace(ouvrages=ouvrages, a_terre=lambda n, e: e >= 0.0,
                           balises=(SimpleNamespace(nom="bouee", genre="laterale_babord", n=0.0, e=-200.0),))
    defense, quai, bouee = obstacles_zone(zone)
    return defense, quai, bouee


def a_quai(nom: str, ecrasement: float, face: float = -1.0, n: float = 0.0, u: float = 0.0, v: float = 0.0,
           gite: float = 0.0):
    """État du navire cap au Nord, tribord enfoncé de `ecrasement` m dans la face d'abscisse Est `face`, au droit de
    l'ordonnée Nord `n` ; vitesse fond (u, v) : v > 0 vers le quai."""
    from pytheas.commun.types import EtatNavire

    etat = EtatNavire.repos()
    etat.eta[[0, 1, 3]] = n, face - 0.5 * fiche(nom)["dimensions"]["B"] + ecrasement, gite
    etat.nu[[0, 1]] = u, v
    return etat


def masse(nom: str) -> float:
    return fiche(nom)["masse"]["masse_volumique_eau"] * fiche(nom)["dimensions"]["deplacement_volume"]

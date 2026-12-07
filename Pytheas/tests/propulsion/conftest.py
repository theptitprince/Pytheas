# ETDEL © 2026 — tests de la propulsion : navires de la bibliothèque, états posés et simulation en mémoire
"""Aides des tests de la propulsion et de la gouverne (docs/10_physique.md § 5.4 à 5.6, annexe A).

Tout est en mémoire : modèle d'un navire de la bibliothèque (machine à régime imposé du banc, ou machine du jeu),
état posé à la main, évaluation des modules ou intégration au pas de 20 ms (§ 4.8). Unités SI, radians."""

from __future__ import annotations

import copy
import dataclasses
import functools
import math

from pytheas.banc_essais.manoeuvres import etablir_actionneurs
from pytheas.commun.bibliotheque import lire_navire
from pytheas.commun.types import DDL_3, Commandes, Efforts, EnvironnementLocal
from pytheas.serveur.commandes import developper, familles_modele
from pytheas.serveur.integrateur import efforts_par_module, evaluer, pas_rk4
from pytheas.serveur.navire import modele_depuis_navire
from pytheas.serveur.physique.machine import avec_machine_dynamique, etablir_machine

PAS = 0.02                      # s, pas d'intégration (§ 4.8)
TR_MIN = 1.0 / 60.0             # tr/min → tr/s
NOEUD = 1852.0 / 3600.0         # nœud → m/s
G = 9.80665                     # m/s²
ENV = EnvironnementLocal()      # eau profonde, ni vent ni courant
RHO = ENV.masse_volumique_eau


@functools.lru_cache(maxsize=None)
def _donnees(nom: str) -> dict:
    return lire_navire(nom)


def donnees(nom: str) -> dict:
    """Fiche d'un navire de la bibliothèque, en copie : un test peut la modifier pour construire une variante."""
    return copy.deepcopy(_donnees(nom))


def modele_de(fiche: dict, jeu: bool = False, ddl=DDL_3):
    """Modèle d'une fiche ; jeu : la machine réelle ([machine.dynamique]) au lieu de la machine à régime imposé."""
    return modele_depuis_navire(avec_machine_dynamique(fiche) if jeu else fiche, ddl)


@functools.lru_cache(maxsize=None)
def modele(nom: str, jeu: bool = False):
    return modele_de(_donnees(nom), jeu)


def ordres(m, **valeurs: float) -> Commandes:
    """Ordres donnés au modèle, les ordres communs (barre, regime, pas, mode, propulseur) développés par pièce."""
    return Commandes(developper(valeurs, familles_modele(m)))


def poser(m, e, **actionneurs: float):
    """Copie de l'état où des actionneurs sont posés par leur nom."""
    copie = e.copie()
    for nom, valeur in actionneurs.items():
        copie.actionneurs[m.variables.index(nom)] = valeur
    return copie


def etat(m, u: float = 0.0, v: float = 0.0, r: float = 0.0, **actionneurs: float):
    """État posé : vitesses sur l'eau (u, v, r), actionneurs par leur nom, le reste nul."""
    return poser(m, m.etat_initial(nu=[u, v, 0.0, 0.0, 0.0, r]), **actionneurs)


def machine_en_service(m, c: Commandes, u: float = 0.0):
    """État à la vitesse u, machine du jeu en service sous les ordres c : régime et pas aux consignes, bouteilles
    pleines, régulateur non encore convergé."""
    return etablir_machine(m, etat(m, u=u), c)


def en_service(m, c: Commandes, u: float = 0.0):
    """Comme `machine_en_service`, tous les actionneurs établis (vitesse tenue) : plus long."""
    return etablir_actionneurs(m, machine_en_service(m, c, u), c, ENV)


def lire(m, e, nom: str) -> float:
    return float(e.actionneurs[m.variables.index(nom)])


def contexte(m, e, c: Commandes) -> dict:
    """Grandeurs publiées par les modules pour cet état et ces ordres."""
    return evaluer(m, e, c, ENV)[1]


def derivee(m, e, c: Commandes, nom: str) -> float:
    """Dérivée de l'actionneur `nom`."""
    return float(evaluer(m, e, c, ENV)[0][12 + m.variables.index(nom)])


def efforts(m, e, c: Commandes, module: str) -> Efforts:
    """Efforts (X, Y, Z, K, M, N) d'un seul module."""
    return Efforts(*efforts_par_module(m, e, c, ENV)[module])


def vitesse_tenue(m):
    """Le même modèle, vitesse du navire tenue constante : seuls les actionneurs et les états discrets évoluent."""
    return dataclasses.replace(m, dynamique=False)


def simuler(m, e, c: Commandes, duree: float, suivi=None):
    """État après `duree` secondes au pas de 20 ms sous des ordres constants ; suivi(t, etat) appelé après chaque
    pas."""
    for k in range(int(round(duree / PAS))):
        e = pas_rk4(m, e, c, ENV, PAS)
        if suivi is not None:
            suivi((k + 1) * PAS, e)
    return e


def ligne(m, e, c: Commandes, i: int = 0) -> dict:
    """État publié de la ligne d'arbres i de la machine du jeu (ctx["machine"]["lignes"][i])."""
    return contexte(m, e, c)["machine"]["lignes"][i]


def saut_maximal(valeurs) -> float:
    """Plus grand écart entre deux valeurs voisines, rapporté à la plus grande valeur absolue de la série."""
    echelle = max(abs(x) for x in valeurs)
    return max(abs(b - a) for a, b in zip(valeurs, valeurs[1:])) / echelle


def fini(*valeurs: float) -> bool:
    return all(math.isfinite(x) for x in valeurs)

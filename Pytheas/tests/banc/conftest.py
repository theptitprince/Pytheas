# ETDEL © 2026 — tests du banc d'essais : campagnes J1 partagées par les empreintes et les critères (fixtures locales)
"""Campagnes J1 du banc (docs/10_physique.md § 5.13), calculées une fois par session : chaque campagne est réduite à son
empreinte et à ses mesures, partagées par test_empreintes (§ 5) et test_criteres (§ 5.13)."""

from __future__ import annotations

import functools
from typing import NamedTuple

import pytest

from pytheas.banc_essais import campagne as cp
from pytheas.banc_essais import empreintes, references
from pytheas.banc_essais.essais_j4 import Mesure
from pytheas.banc_essais.rapport_complet import lister_navires, mesures_campagne

NAVIRES = tuple(lister_navires())
MAQUETTES = ("ferry_hiroshima_maquette", "kvlcc2_l7")      # navires de validation à l'échelle de la maquette : rapides
ESSAIS_J1 = tuple(e for e in cp.ESSAIS if e != "cout")     # le coût d'un pas est une mesure d'horloge, sans critère
# (navire, variante) de chaque campagne J1, comme le rapport complet.
CAMPAGNES = tuple((n, v) for n in NAVIRES for v in references.VARIANTES.get(n, {None: None}))


class ResultatJ1(NamedTuple):
    empreinte: dict[str, str]          # empreintes.empreinte_condensee
    mesures: list[Mesure]              # rapport_complet.mesures_campagne


def cle(navire: str, variante: str | None) -> str:
    return navire if variante is None else f"{navire}/{variante}"


def lent_sauf_maquettes(navire: str) -> tuple:
    return () if navire in MAQUETTES else (pytest.mark.lent,)


@functools.cache
def j1(navire: str, variante: str | None) -> ResultatJ1:
    """Campagne J1 du banc, sans le coût d'un pas ; les séries ne sont pas gardées (mémoire)."""
    c = cp.executer(navire, ESSAIS_J1, journal=lambda texte: None, variante=variante)
    return ResultatJ1(empreintes.empreinte_condensee(c), mesures_campagne(c))

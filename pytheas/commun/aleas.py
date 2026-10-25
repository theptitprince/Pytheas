# ETDEL © 2026 — générateurs aléatoires : un par sous-système et par navire, état sauvegardable (§ 4.8)
"""Générateurs aléatoires déterministes.

Chaque générateur est dérivé de (graine, navire, sous-système) par `numpy.random.SeedSequence` : ajouter
un capteur ne change pas les rafales. L'état d'un générateur est un dictionnaire (état de PCG64),
rangé dans `EtatNavire.aleas` : il est copié, sauvegardé et rejoué avec le reste de l'état.
Les tirages sont des fonctions pures : elles rendent les valeurs et le nouvel état, sans rien modifier.
"""

from __future__ import annotations

import copy
import zlib
from typing import Iterable

import numpy as np


def _cle(nom: str) -> int:
    """Clé entière stable d'un nom (indépendante de l'ordre de création et de PYTHONHASHSEED)."""
    return zlib.crc32(nom.encode("utf-8"))


def creer_aleas(graine: int, navire: str, sous_systemes: Iterable[str]) -> dict[str, dict]:
    """États initiaux des générateurs d'un navire, un par sous-système."""
    return {
        nom: np.random.PCG64(np.random.SeedSequence(graine, spawn_key=(_cle(navire), _cle(nom)))).state
        for nom in sous_systemes
    }


def _generateur(etat: dict) -> np.random.Generator:
    bits = np.random.PCG64()
    bits.state = copy.deepcopy(etat)
    return np.random.Generator(bits)


def tirer_normale(aleas: dict[str, dict], nom: str, taille: int | tuple[int, ...] = 1
                  ) -> tuple[np.ndarray, dict[str, dict]]:
    """Tirage de loi normale centrée réduite par le générateur `nom` : (valeurs, nouvel état des générateurs)."""
    generateur = _generateur(aleas[nom])
    valeurs = generateur.standard_normal(taille)
    return valeurs, {**aleas, nom: generateur.bit_generator.state}


def tirer_uniforme(aleas: dict[str, dict], nom: str, taille: int | tuple[int, ...] = 1
                   ) -> tuple[np.ndarray, dict[str, dict]]:
    """Tirage uniforme sur [0, 1[ par le générateur `nom` : (valeurs, nouvel état des générateurs)."""
    generateur = _generateur(aleas[nom])
    valeurs = generateur.random(taille)
    return valeurs, {**aleas, nom: generateur.bit_generator.state}

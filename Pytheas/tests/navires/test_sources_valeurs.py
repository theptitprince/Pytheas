# ETDEL © 2026 — tests de la règle « rien n'est inventé » : chaque valeur numérique d'une fiche a sa source ou # ESTIME
"""Règles du projet, règle 9 (rien n'est inventé), et docs/40_navires.md § 8 : contrôle par lecture du texte de la fiche (kvlcc2, ferry_cote_d_opale).

Une valeur numérique est tenue pour justifiée quand elle porte un commentaire : sur sa ligne ; au-dessus d'elle dans sa
section, ou juste au-dessus de l'en-tête de sa section ; sur la même clé d'une table précédente du même tableau
(seconde hélice, second safran, propulseurs suivants) ; ou quand l'en-tête de la fiche nomme la source de toutes les
valeurs sans autre mention. `[identite] format` est le numéro du format, pas une donnée du navire."""

from __future__ import annotations

import re

import pytest

from .conftest import texte_fiche

SECTION = re.compile(r"^\[\[?([\w.]+)\]\]?")
NUMERIQUE = re.compile(r"^(\w+)\s*=\s*[\[{]?\s*[-+]?\d")
SOURCE_PAR_DEFAUT = "Source de toutes les valeurs sans autre mention"


def valeurs_sans_source(texte: str) -> list[str]:
    lignes = texte.splitlines()
    en_tete = "\n".join(lignes[:next((i for i, l in enumerate(lignes) if SECTION.match(l)), len(lignes))])
    if SOURCE_PAR_DEFAUT in en_tete:
        return []
    section, couverte, precedente_commentaire = "", False, False
    justifiees: set[tuple[str, str]] = set()
    manquantes = []
    for numero, ligne in enumerate(lignes, start=1):
        s = ligne.strip()
        if m := SECTION.match(s):
            section, couverte = m.group(1), precedente_commentaire or "#" in s
        elif s.startswith("#"):
            couverte = True
        elif m := NUMERIQUE.match(s):
            cle = (section, m.group(1))
            if couverte or "#" in s or cle in justifiees:
                justifiees.add(cle)
            elif cle != ("identite", "format"):
                manquantes.append(f"ligne {numero} [{section}] {s[:60]}")
        precedente_commentaire = s.startswith("#")
    return manquantes


def test_controle_voit_une_valeur_nue():
    """Le contrôle lui-même : une valeur sans commentaire est relevée, une valeur commentée ne l'est pas."""
    assert valeurs_sans_source("[a]\nx = 1.0\ny = 2.0  # ESTIME : essai\n") == ["ligne 2 [a] x = 1.0"]
    assert valeurs_sans_source("# source\n[a]\nx = [1.0, 2.0]\n\n[b]\nz = 3\n") == ["ligne 6 [b] z = 3"]
    assert valeurs_sans_source("[[h]]\nx = 1  # LU\n\n[[h]]\nx = 2\n") == []


@pytest.mark.parametrize("nom", ("kvlcc2", "ferry_cote_d_opale"))
def test_chaque_valeur_a_sa_source(nom):
    """Règle 9 : toute valeur numérique a une source en commentaire ou la marque # ESTIME."""
    assert valeurs_sans_source(texte_fiche(nom)) == []


@pytest.mark.parametrize("nom", ("kvlcc2", "ferry_cote_d_opale"))
def test_sources_citees(nom):
    """§ 8.1 : [sources] nomme les publications ; règle 9 : la fiche dit ce qui est ESTIME."""
    from .conftest import fiche

    assert fiche(nom)["sources"] and all(str(v).strip() for v in fiche(nom)["sources"].values())
    assert "ESTIME" in texte_fiche(nom)

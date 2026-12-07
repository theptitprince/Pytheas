# ETDEL © 2026 — tests du noyau : dossiers des dépôts et lancement d'un Python neuf (fixtures locales)
"""Fixtures des tests du noyau (docs/00_cadre.md § 2 à § 4)."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]          # dépôt Pytheas
PHILEAS = RACINE.parent / "Phileas"                   # dépôt voisin (§ 4.6)
if not (PHILEAS / "project.godot").is_file() and (RACINE.parent.parent / "Phileas" / "project.godot").is_file():
    PHILEAS = RACINE.parent.parent / "Phileas"        # copie (_SIMU\chantiers\<nom>) : celui de _SIMU


@pytest.fixture(scope="session")
def racine() -> Path:
    return RACINE


@pytest.fixture(scope="session")
def phileas() -> Path:
    if not PHILEAS.is_dir():
        pytest.skip(f"dépôt Phileas absent : {PHILEAS}")
    return PHILEAS


@pytest.fixture(scope="session")
def python_neuf():
    """Lance un Python neuf (`arguments` après l'interpréteur) depuis le dossier des tests, Pytheas importable ;
    `environnement` complète les variables du processus. Rend la sortie standard ; échec si le code de retour n'est
    pas nul."""
    def lancer(*arguments: str, **environnement: str) -> str:
        variables = {**os.environ, "PYTHONPATH": str(RACINE), **environnement}
        fini = subprocess.run([sys.executable, *arguments], cwd=RACINE / "tests", env=variables,
                              capture_output=True, text=True, encoding="utf-8", timeout=120)
        assert fini.returncode == 0, fini.stderr
        return fini.stdout.strip()
    return lancer

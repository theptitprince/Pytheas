# ETDEL © 2026 — chemins de l'installation : racine (dépôt ou dossier de l'exécutable) et bibliothèque
"""Racine de l'installation et dossiers qui en dépendent.

En développement, la racine est le dépôt (dossier qui contient `pytheas/`, `bibliotheque/`, `phileas/`).
Une fois construit par PyInstaller (`installation/construire.bat`), le code est figé (`sys.frozen`) et la racine
est le dossier de l'exécutable `Pytheas.exe`, à côté duquel la construction copie `bibliotheque/` et
`config_locale.exemple.toml`. Tout chemin relatif d'un fichier de configuration se résout depuis cette racine.
"""

from __future__ import annotations

import sys
from pathlib import Path


def racine_installation() -> Path:
    """Dépôt en développement ; dossier de l'exécutable une fois figé par PyInstaller."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[2]


RACINE: Path = racine_installation()
RACINE_BIBLIOTHEQUE: Path = RACINE / "bibliotheque"

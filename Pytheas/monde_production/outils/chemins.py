# ETDEL © 2026 — chemins de la production du monde (Pytheas\monde_production), communs à tous ses outils
"""Les outils se lancent depuis monde_production : .venv\\Scripts\\python.exe -m outils.<agent>.<outil>."""

import os
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]  # _SIMU\Pytheas\monde_production
PYTHEAS = RACINE.parent                        # projet Pytheas du même dépôt (monde livré : PYTHEAS / "monde")
SIMU = RACINE.parents[1]                       # racine du dépôt unique _SIMU


def _principal(simu: Path) -> Path:
    """Dossier principal _SIMU : depuis un chantier (worktree), .git est un fichier « gitdir: …/_SIMU/.git/worktrees/<nom> »."""
    git = simu / ".git"
    if git.is_file():
        return Path(git.read_text(encoding="utf-8").split("gitdir:", 1)[1].strip()).parents[2]
    return simu


PRINCIPAL = _principal(SIMU)                   # _SIMU lui-même, que l'on soit dans le dépôt ou dans un chantier
CAPTURES = PRINCIPAL / "captures"              # captures et planches, jamais versionnées (créées au besoin)
# Sources hors du dépôt (seul sources\registre.csv est versionné) : SIMU_SOURCES si elle est donnée, sinon le dossier
# de sauvegarde posé à côté de _SIMU.
SOURCES = Path(os.environ.get("SIMU_SOURCES") or PRINCIPAL.parent / "_SAUVEGARDE_SOURCES_SIMU" / "sources_monde")
if not SOURCES.is_dir():
    print(f"Sources du monde introuvables : {SOURCES}. Reposer le dossier de sauvegarde _SAUVEGARDE_SOURCES_SIMU à côté "
          f"de {SIMU}, ou donner son dossier sources_monde par la variable d'environnement SIMU_SOURCES.", file=sys.stderr)
REGISTRE = RACINE / "sources" / "registre.csv"  # versionné (§ 7.4.3)
CONFIG = RACINE / "config"
MAITRES = RACINE / "maitres"
BANQUE = RACINE / "banque"
BUILD = RACINE / "build"  # sorties régénérées, hors git

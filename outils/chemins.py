# ETDEL © 2026 — chemins du projet Monde, communs à tous ses outils
"""Les outils se lancent depuis la racine du dépôt ou d'une copie de travail : python -m outils.<agent>.<outil>."""

from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]  # dépôt Monde ou copie de travail (chantiers\<nom>)
# sources\ n'est pas versionné : une copie de travail lit celui du dépôt principal, _SIMU\Monde\sources.
SOURCES = next(p for p in RACINE.parents if (p / "Monde" / "sources").is_dir()) / "Monde" / "sources"
REGISTRE = RACINE / "sources" / "registre.csv"  # versionné (§ 7.4.3)
CONFIG = RACINE / "config"
MAITRES = RACINE / "maitres"
BANQUE = RACINE / "banque"
BUILD = RACINE / "build"  # sorties régénérées, hors git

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
# 0.24.0 : zones et navires hors du programme, un dossier par zone et par navire, à côté du programme (décision d'ETDEL
# du 04/11/2026 : le simulateur est livré vide). bibliotheque/zones et bibliotheque/navires restent lus en repli
# (ancienne disposition, celle des dossiers déjà installés).
RACINE_ZONES: Path = RACINE / "zones"
RACINE_NAVIRES: Path = RACINE / "navires"
# 0.13.2 : sous-dossiers du dossier des enregistrements ([chemins] enregistrements de config_locale.toml, option
# --enregistrements du serveur) : dossiers de session, scénarios enregistrés par l'instructeur. Les scénarios de
# l'instructeur ne vont jamais dans bibliotheque/scenarios, que remplace chaque mise à jour du dossier de Pytheas.
DOSSIER_SESSIONS = "sessions"
DOSSIER_SCENARIOS_ENREGISTRES = "scenarios"
# 0.17.0 (J9b) : écrans des cabines, dispositions et configurations enregistrées par le configurateur du poste
# instructeur (pytheas.serveur.cabines).
DOSSIER_CABINES = "cabines"
# J11 (0.19.0) : données brutes téléchargées par source (extraits figés, chacun avec son source.toml), hors git (§ 7.1),
# et dossier de cartes : cellules ENC S-57 ouvertes posées par l'utilisateur, converties pour le poste instructeur par
# l'atelier de zones (python -m pytheas.outils.construire_zone).
DOSSIER_TELECHARGEMENTS: Path = RACINE / "donnees" / "telechargements"
DOSSIER_CARTES: Path = RACINE / "donnees" / "cartes"

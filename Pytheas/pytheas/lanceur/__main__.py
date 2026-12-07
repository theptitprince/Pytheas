# ETDEL © 2026 — point d'entrée du lanceur : python -m pytheas.lanceur
"""Démarre le serveur de simulation, qui ouvre le poste instructeur (voir `pytheas.lanceur`).

    python -m pytheas.lanceur
    python -m pytheas.lanceur --scenario mon_exercice
    python -m pytheas.lanceur --sans-poste
    python -m pytheas.lanceur --liste
"""

from __future__ import annotations

import multiprocessing
import sys

from pytheas.lanceur import principal

if __name__ == "__main__":
    multiprocessing.freeze_support()
    sys.exit(principal())

# ETDEL © 2026 — script d'entrée de l'exécutable Pytheas.exe (PyInstaller), qui appelle pytheas.__main__
"""Point d'entrée donné à PyInstaller par `installation/construire.ps1`.

PyInstaller fige un script, pas un module lancé par « python -m » : ce script appelle simplement l'aiguillage de
`pytheas.__main__`, si bien que `Pytheas.exe` accepte les mêmes sous-commandes que `python -m pytheas`
(lanceur par défaut, serveur, banc_essais, --version).

`multiprocessing.freeze_support()` en premier : dans un exécutable figé, un sous-processus de multiprocessing
relance ce même exécutable, et c'est cet appel qui l'aiguille vers son travail.
"""

from __future__ import annotations

import multiprocessing
import sys

from pytheas.__main__ import principal

if __name__ == "__main__":
    multiprocessing.freeze_support()
    sys.exit(principal())

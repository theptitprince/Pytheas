# ETDEL © 2026 — paquet Pytheas : numéro de version (source unique) et réglages de processus
"""Pytheas, simulateur de passerelle et de manœuvre de navires.

Python calcule, Godot affiche : ce paquet contient le serveur de simulation sans écran,
le code commun (types, géodésie, protocoles), les outils et le banc d'essais.
"""

import os

# Source unique du numéro de version, recopiée dans ../Phileas/project.godot, les README et CHANGELOG.md.
__version__ = "0.25.0"

# Déterminisme et temps réel (§ 4.8) : un seul fil de calcul par bibliothèque d'algèbre linéaire.
# Imposé ici, avant tout import de numpy, dans le serveur comme dans ses sous-processus (mode « spawn ») : une valeur
# déjà posée sur le PC est remplacée.
for _variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_variable] = "1"
del _variable

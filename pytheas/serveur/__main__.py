# ETDEL © 2026 — point d'entrée du serveur de simulation : python -m pytheas.serveur
"""Serveur de simulation sans écran.

Jalon J0 : fait tourner la boucle physique temps réel sur un monde d'essai (un corps libre, sans effort)
et rend compte de la tenue du pas. Zones, scénarios, réseau et supervision arrivent à partir de J1b.
"""

from __future__ import annotations

import argparse
import multiprocessing
import sys
import time

import pytheas  # fixe OPENBLAS_NUM_THREADS avant l'import de numpy (§ 4.8)
from pytheas.serveur.boucle import ACCELERATION_MAX, BouclePhysique
from pytheas.serveur.integrateur import MassesNavire, ModeleNavire
from pytheas.serveur.monde import Monde

import numpy as np


def _arguments(argv: list[str] | None) -> argparse.Namespace:
    analyseur = argparse.ArgumentParser(prog="python -m pytheas.serveur",
                                        description="Serveur de simulation Pytheas (sans écran).")
    analyseur.add_argument("--duree", type=float, default=5.0, help="durée de fonctionnement en secondes d'horloge")
    analyseur.add_argument("--acceleration", type=float, default=1.0, help=f"accélération (1 à {ACCELERATION_MAX:g})")
    analyseur.add_argument("--zone", help="zone à charger (à partir de J1b)")
    analyseur.add_argument("--scenario", help="scénario à charger (à partir de J1b)")
    analyseur.add_argument("--supervision", action="store_true", help="console de supervision (à partir de J6)")
    analyseur.add_argument("--version", action="version", version=f"Pytheas {pytheas.__version__}")
    return analyseur.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _arguments(argv)
    for option in ("zone", "scenario"):
        if getattr(args, option):
            print(f"--{option} : disponible à partir du jalon J1b.", file=sys.stderr)
            return 2
    if args.supervision:
        print("--supervision : disponible à partir du jalon J6.", file=sys.stderr)
        return 2

    # Monde d'essai : un corps libre de 1 000 t lancé à 5 m/s, sans effort.
    masses = MassesNavire.depuis(1.0e6, (0.0, 0.0, 0.0), np.diag([1.0e8, 1.0e9, 1.0e9]))
    modele = ModeleNavire(masses)
    monde = Monde()
    monde.ajouter_navire("essai", modele, modele.etat_initial(nu=[5.0, 0, 0, 0, 0, 0]))

    print(f"Pytheas {pytheas.__version__} — serveur sans écran, pas {monde.dt * 1000:g} ms, "
          f"accélération ×{args.acceleration:g}, {args.duree:g} s")
    boucle = BouclePhysique(monde, acceleration=args.acceleration)
    debut = time.perf_counter()
    boucle.start()
    try:
        time.sleep(args.duree)
    except KeyboardInterrupt:
        pass
    boucle.arreter()
    ecoule = time.perf_counter() - debut

    s = boucle.stats
    print(f"Heure de simulation {monde.heure:.2f} s pour {ecoule:.2f} s d'horloge "
          f"(attendu ×{args.acceleration:g} : {ecoule * args.acceleration:.2f} s)")
    print(f"{s.pas_effectues} pas ; calcul moyen {s.duree_pas_moyenne * 1e6:.0f} µs, max {s.duree_pas_max * 1e6:.0f} µs ; "
          f"retard max {s.retard_max * 1000:.1f} ms")
    n, e = monde.etats["essai"].eta[0:2]
    print(f"Corps libre : n = {n:.3f} m, e = {e:.3f} m (attendu n = 5 × heure)")
    return 0


if __name__ == "__main__":
    multiprocessing.freeze_support()
    sys.exit(main())

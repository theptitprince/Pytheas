# ETDEL © 2026 — banc d'essais : point d'entrée (python -m pytheas.banc_essais)
"""Lance les essais J1 (point d'autopropulsion, giration ±35°, zig-zag ±10/10 et ±20/20, coût d'un pas) et,
pour un navire à deux lignes d'arbres ou à propulseur latéral, les essais bi-hélice (« lignes », « propulseur ») ;
pour un navire à hélices à pas variable (ferry classe E-Flexer, 0.6.0), point d'autopropulsion sur le pas, giration
à la barre maximale, ligne en drapeau (« lignes »), vitesse et puissance E1 et E2 (« vitesse »), propulseurs au repos
et en route E8 (« propulseur »), évitage sur place E7 (« evitage »).

    python -m pytheas.banc_essais --navire kvlcc2
    python -m pytheas.banc_essais --navire kvlcc2 kvlcc2_l7 --rapport --tracer
    python -m pytheas.banc_essais --navire kvlcc2_l7 --essais giration --tracer
    python -m pytheas.banc_essais --navire ferry_hiroshima_maquette ferry_hiroshima --rapport --tracer
    python -m pytheas.banc_essais --navire ferry_eflexer --rapport --tracer

Un navire qui a des variantes de calcul publiées (references.VARIANTES : Cal.(1) et Cal.(2) du ferry
d'Okuda et al. 2021) est essayé dans chacune.

Code de sortie : 0 si tout est conforme, 1 si un écart dépasse la tolérance, un critère OMI ou un critère chiffré
des essais de plausibilité (E1, E2, E8 du ferry E-Flexer), 2 si un navire n'a pas les modules physiques nécessaires.
"""

from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")   # avant numpy (§ 4.8)
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import argparse
import math
import multiprocessing
import sys
from pathlib import Path

from pytheas.commun.chemins import RACINE  # dépôt, ou dossier de Pytheas.exe une fois figé


def _nom_programme() -> str:
    """Nom du programme dans l'aide : sous-commande « banc_essais » de l'exécutable une fois figé."""
    if getattr(sys, "frozen", False):
        return f"{Path(sys.executable).name} banc_essais"
    return "python -m pytheas.banc_essais"


def analyser(arguments: list[str] | None = None) -> argparse.Namespace:
    from pytheas.banc_essais.campagne import ESSAIS
    from pytheas.serveur.monde import PAS_NOMINAL

    p = argparse.ArgumentParser(prog=_nom_programme(),
                                description="Banc d'essais Pytheas : giration et zig-zag scriptés (jalon J1), "
                                            "essais bi-hélice (lignes d'arbres, propulseur latéral).")
    p.add_argument("--navire", nargs="+", default=["kvlcc2"],
                   help="navire(s) de la bibliothèque (ex. kvlcc2 kvlcc2_l7)")
    p.add_argument("--essais", nargs="+", choices=ESSAIS, default=list(ESSAIS),
                   help="essais à faire (le point d'autopropulsion est toujours calculé)")
    p.add_argument("--pas", type=float, default=PAS_NOMINAL, help="pas d'intégration (s), 0,02 par défaut")
    p.add_argument("--cap-giration", type=float, default=360.0,
                   help="changement de cap (°) auquel la giration s'arrête (≥ 180 pour D′_T)")
    p.add_argument("--rapport", action="store_true", help="écrit le rapport Markdown dans --sortie")
    p.add_argument("--tracer", action="store_true", help="trace trajectoires et séries (matplotlib) dans --sortie")
    p.add_argument("--sortie", type=Path, default=RACINE / "enregistrements" / "banc_essais",
                   help="dossier du rapport et des graphiques (hors git)")
    return p.parse_args(arguments)


def principal(arguments: list[str] | None = None) -> int:
    args = analyser(arguments)
    # Console Windows (cp1252) : U₀, ψ, δ, ′… ne s'y écrivent pas ; sortie en UTF-8, caractère remplacé sinon.
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8", errors="replace")
    from pytheas.banc_essais import campagne as cp
    from pytheas.banc_essais import rapport

    if args.cap_giration < 180.0:
        print("--cap-giration doit valoir au moins 180° (diamètre tactique)", file=sys.stderr)
        return 2
    from pytheas.banc_essais import references

    campagnes, images, code = [], {}, 0
    for navire in args.navire:
        for variante in references.VARIANTES.get(navire, {None: None}):
            try:
                c = cp.executer(navire, args.essais, args.pas, math.radians(args.cap_giration), variante=variante)
            except cp.ModelesAbsents as erreur:
                print(f"[{navire}] essais impossibles : {erreur}", file=sys.stderr)
                code = 2
                break
            campagnes.append(c)
            print()
            print(rapport.resume_texte(c))
            print()
            if not cp.tout_conforme(c):
                code = max(code, 1)
            if args.tracer:
                images[c.cle] = rapport.tracer(c, args.sortie)
                for chemin in images[c.cle]:
                    print(f"graphique : {chemin}")
    if args.rapport and campagnes:
        args.sortie.mkdir(parents=True, exist_ok=True)
        nom = "rapport_j1_" + "_".join(dict.fromkeys(c.navire for c in campagnes)) + ".md"
        chemin = args.sortie / nom
        chemin.write_text(rapport.rapport_markdown(campagnes, images), encoding="utf-8")
        print(f"rapport : {chemin}")
    if code == 1:
        print("Au moins une grandeur hors tolérance ou hors critère : écart consigné, sans correction.")
    return code


if __name__ == "__main__":
    multiprocessing.freeze_support()
    sys.exit(principal())

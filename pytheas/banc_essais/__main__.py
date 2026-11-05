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
    python -m pytheas.banc_essais --complet --rapport --tracer --sortie donnees/rapports/banc_j2
    python -m pytheas.banc_essais --complet --navire kvlcc2 --essais arret machine --rapport
    python -m pytheas.banc_essais --complet --essais roulis --rapport --tracer      # J3 : roulis 4DDL seul
    python -m pytheas.banc_essais --complet --essais petits_fonds --rapport --tracer   # J5 : petits fonds seuls
    python -m pytheas.banc_essais --fiches [--navire kvlcc2|ferry_hiroshima|ferry_eflexer|peche_chalutier|tous] --sortie DOSSIER

Fiches des navires (jalon J5b, --fiches) : une fiche PDF de manœuvre par navire joué (KVLCC2, ferry d'Hiroshima, ferry
classe E-Flexer ; « tous » par défaut), toutes les valeurs calculées par le simulateur à la génération (module
`fiches`, mise en page `fiches_pdf`) ; fichiers fiche_<navire>.pdf dans --sortie (enregistrements/fiches par défaut).

Rapport complet (jalon J2, --complet) : tous les navires de la bibliothèque (ou ceux de --navire ; « tous » les
désigne aussi), essais J1 et essais J4 pertinents pour chacun (« arret », « marche_arriere », « machine », « modes »,
« evitage », « basse_vitesse »), essais J3 du roulis en 4DDL (« roulis » : extinction, gîte en giration et sous le
vent) et essais J5 des petits fonds (« petits_fonds » : giration et zig-zag du KVLCC2 en petits fonds, squat, chenal
dragué, ferry d'Hiroshima contre Okuda et al. 2021) ; un seul rapport Markdown, progression affichée. Les essais J3,
J4 ou J5 demandés sans --complet le déclenchent.

Un navire qui a des variantes de calcul publiées (references.VARIANTES : Cal.(1) et Cal.(2) du ferry
d'Okuda et al. 2021) est essayé dans chacune.

Code de sortie : 0 si tout est conforme, 1 si un écart dépasse la tolérance, un critère OMI ou un critère chiffré
des essais de plausibilité (E1, E2, E8 du ferry E-Flexer), 2 si un navire n'a pas les modules physiques nécessaires.
Avec --complet : 1 seulement s'il reste une mesure NON CONFORME (les écarts consignés de J1 et J4 n'y comptent pas).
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

from pytheas.commun.bibliotheque import ErreurBibliotheque
from pytheas.commun.chemins import RACINE  # dépôt, ou dossier de Pytheas.exe une fois figé


def _nom_programme() -> str:
    """Nom du programme dans l'aide : sous-commande « banc_essais » de l'exécutable une fois figé."""
    if getattr(sys, "frozen", False):
        return f"{Path(sys.executable).name} banc_essais"
    return "python -m pytheas.banc_essais"


def analyser(arguments: list[str] | None = None) -> argparse.Namespace:
    from pytheas.banc_essais.campagne import ESSAIS
    from pytheas.banc_essais.essais_j3 import GROUPES as GROUPES_J3
    from pytheas.banc_essais.essais_j4 import GROUPES
    from pytheas.banc_essais.essais_j5 import GROUPES as GROUPES_J5
    from pytheas.serveur.monde import PAS_NOMINAL

    p = argparse.ArgumentParser(prog=_nom_programme(),
                                description="Banc d'essais Pytheas : giration et zig-zag scriptés (jalon J1), "
                                            "essais bi-hélice (lignes d'arbres, propulseur latéral) ; avec --complet, "
                                            "tous les navires et les essais J3 et J4 en un seul rapport.")
    p.add_argument("--navire", nargs="+", default=None,
                   help="navire(s) de la bibliothèque (ex. kvlcc2 kvlcc2_l7) ou « tous » ; kvlcc2 par défaut, "
                        "tous avec --complet")
    p.add_argument("--essais", nargs="+",
                   choices=tuple(dict.fromkeys(ESSAIS + GROUPES + GROUPES_J3 + GROUPES_J5)),
                   default=None,
                   help="essais à faire (le point d'autopropulsion est toujours calculé) ; essais J1 par défaut, "
                        "tous avec --complet")
    p.add_argument("--complet", action="store_true",
                   help="rapport complet (J2) : essais J1, J3 et J4 de chaque navire, un seul rapport")
    p.add_argument("--pas", type=float, default=PAS_NOMINAL, help="pas d'intégration (s), 0,02 par défaut")
    p.add_argument("--cap-giration", type=float, default=360.0,
                   help="changement de cap (°) auquel la giration s'arrête (≥ 180 pour D′_T)")
    p.add_argument("--rapport", action="store_true", help="écrit le rapport Markdown dans --sortie")
    p.add_argument("--tracer", action="store_true", help="trace trajectoires et séries (matplotlib) dans --sortie")
    p.add_argument("--fiches", action="store_true",
                   help="fiches PDF des navires joués (J5b) : kvlcc2, ferry_hiroshima, ferry_eflexer, peche_chalutier, "
                        "ou ceux de --navire")
    p.add_argument("--apercus", type=Path, default=None,
                   help="avec --fiches : écrit aussi chaque page en PNG dans ce dossier (contrôle de la mise en page)")
    p.add_argument("--sortie", type=Path, default=None,
                   help="dossier du rapport et des graphiques, ou des fiches (hors git) ; enregistrements/banc_essais "
                        "par défaut, enregistrements/fiches avec --fiches")
    return p.parse_args(arguments)


def principal(arguments: list[str] | None = None) -> int:
    args = analyser(arguments)
    # Console Windows (cp1252) : U₀, ψ, δ, ′… ne s'y écrivent pas ; sortie en UTF-8, caractère remplacé sinon.
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8", errors="replace")
    if args.fiches:
        return _fiches(args)
    if args.sortie is None:
        args.sortie = RACINE / "enregistrements" / "banc_essais"
    from pytheas.banc_essais import campagne as cp
    from pytheas.banc_essais import rapport

    if args.cap_giration < 180.0:
        print("--cap-giration doit valoir au moins 180° (diamètre tactique)", file=sys.stderr)
        return 2
    from pytheas.banc_essais import rapport_complet as rc
    from pytheas.banc_essais import references

    if args.essais is not None and any(e not in cp.ESSAIS for e in args.essais):
        args.complet = True              # essais J4 demandés : rapport complet
    if args.navire is not None and "tous" in args.navire:
        args.navire = rc.lister_navires()
        if not args.navire:
            print("aucun navire installé : poser un dossier dans « navires »", file=sys.stderr)
            return 2
    if args.complet:
        return _complet(args, rc)
    args.navire = args.navire or ["kvlcc2"]
    args.essais = args.essais or list(cp.ESSAIS)

    campagnes, images, code = [], {}, 0
    for navire in args.navire:
        for variante in references.VARIANTES.get(navire, {None: None}):
            try:
                c = cp.executer(navire, args.essais, args.pas, math.radians(args.cap_giration), variante=variante)
            except (cp.ModelesAbsents, ErreurBibliotheque) as erreur:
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


def _fiches(args: argparse.Namespace) -> int:
    """Fiches des navires (J5b) : une fiche PDF par navire joué, valeurs calculées par le simulateur."""
    import time

    from pytheas.banc_essais import fiches
    from pytheas.commun.bibliotheque import lister_navires

    navires = list(fiches.NAVIRES_FICHES) if args.navire is None or "tous" in args.navire else args.navire
    inconnus = [n for n in navires if n not in fiches.NAVIRES_FICHES]
    if inconnus:
        print(f"pas de fiche pour {inconnus} : navires joués {', '.join(fiches.NAVIRES_FICHES)}", file=sys.stderr)
        return 2
    installes = set(lister_navires())          # 0.24.0 : navires posés dans « navires »
    absents = [n for n in navires if n not in installes]
    if absents and args.navire is not None and "tous" not in args.navire:
        print(f"navire(s) non installé(s) : {', '.join(absents)}", file=sys.stderr)
        return 2
    navires = [n for n in navires if n in installes]
    if absents:
        print(f"navires non installés, sans fiche : {', '.join(absents)}", flush=True)
    if not navires:
        print("aucun navire à fiche installé : poser un dossier dans « navires »", file=sys.stderr)
        return 2
    sortie = args.sortie or RACINE / "enregistrements" / "fiches"
    debut = time.perf_counter()
    produits = fiches.generer(navires, sortie, journal=lambda texte: print(texte, flush=True), apercus=args.apercus)
    for _, chemin, resultat in produits:
        print(f"{chemin} : {resultat.pages} pages")
    print(f"durée totale : {time.perf_counter() - debut:.0f} s")
    return 0


def _complet(args: argparse.Namespace, rc) -> int:
    """Rapport complet (J2) : tous les navires retenus, essais J1, J3 et J4, un seul rapport Markdown."""
    import time

    from pytheas.banc_essais.campagne import ESSAIS
    from pytheas.banc_essais.essais_j3 import GROUPES as GROUPES_J3
    from pytheas.banc_essais.essais_j4 import GROUPES
    from pytheas.banc_essais.essais_j5 import GROUPES as GROUPES_J5

    navires = args.navire or rc.lister_navires()
    if not navires:
        print("aucun navire installé : poser un dossier dans « navires »", file=sys.stderr)
        return 2
    essais = args.essais or list(dict.fromkeys(ESSAIS + GROUPES + GROUPES_J3 + GROUPES_J5))
    inconnus = [n for n in navires if n not in rc.lister_navires()]
    if inconnus:
        print(f"navire(s) absent(s) de la bibliothèque : {inconnus}", file=sys.stderr)
        return 2
    print(f"Rapport complet : {len(navires)} navire(s) ({', '.join(navires)}) ; essais {', '.join(essais)}")
    debut = time.perf_counter()
    blocs = rc.executer_complet(navires, essais, args.pas, math.radians(args.cap_giration), args.sortie,
                                tracer=args.tracer, journal=lambda texte: print(texte, flush=True))
    duree = time.perf_counter() - debut
    lignes = rc.synthese(blocs)
    largeurs = [max(len(l[i]) for l in lignes) for i in range(len(lignes[0]))]
    print()
    for l in lignes:
        print("  ".join(c.replace("*", "").ljust(largeurs[i]) for i, c in enumerate(l)).rstrip())
    if args.rapport:
        args.sortie.mkdir(parents=True, exist_ok=True)
        chemin = args.sortie / rc.nom_rapport(navires)
        try:   # dossier de sortie relatif au dépôt : aucun chemin personnel dans le rapport
            sortie = args.sortie.resolve().relative_to(RACINE.resolve()).as_posix()
        except ValueError:
            sortie = args.sortie.name
        commande = (f"python -m pytheas.banc_essais --complet --navire {' '.join(navires)} --essais "
                    f"{' '.join(essais)} --rapport{' --tracer' if args.tracer else ''} --sortie {sortie}")
        chemin.write_text(rc.rapport_markdown(blocs, commande, duree), encoding="utf-8")
        print(f"rapport : {chemin}")
    print(f"durée totale : {duree:.0f} s")
    if any(b.erreurs for b in blocs):
        return 2
    return 0 if rc.tout_conforme(blocs) else 1


if __name__ == "__main__":
    multiprocessing.freeze_support()
    sys.exit(principal())

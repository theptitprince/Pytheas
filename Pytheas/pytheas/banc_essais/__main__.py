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
    python -m pytheas.banc_essais --navire ferry_cote_d_opale --rapport --tracer
    python -m pytheas.banc_essais --complet --rapport --tracer --sortie enregistrements/rapports/banc
    python -m pytheas.banc_essais --complet --navire kvlcc2 --essais arret machine --rapport
    python -m pytheas.banc_essais --complet --essais roulis --rapport --tracer      # J3 : roulis 4DDL seul
    python -m pytheas.banc_essais --complet --essais petits_fonds --rapport --tracer   # J5 : petits fonds seuls
    python -m pytheas.banc_essais --complet --essais spirale --rapport --tracer   # spirales directe et inverse
    python -m pytheas.banc_essais --complet --essais pilote --rapport --tracer    # banc du pilote automatique
    python -m pytheas.banc_essais --regler-pilote [NOM...]                         # réglages du pilote → fiches
    python -m pytheas.banc_essais --fiches [--navire NOM... | tous] --sortie DOSSIER

Fiches des navires (jalon J5b, --fiches) : une fiche PDF de manœuvre par navire de la bibliothèque qui se conduit (pas les
maquettes du banc ; « tous » par défaut), toutes les valeurs calculées par le simulateur à la génération (module
`fiches`, mise en page `fiches_pdf`) ; fichiers fiche_<navire>.pdf dans --sortie (enregistrements/fiches par défaut).
Un navire qui ne passe pas n'empêche pas les suivants ; code de sortie 1 s'il y en a un.

Rapport complet (jalon J2, --complet) : tous les navires de la bibliothèque (ou ceux de --navire ; « tous » les
désigne aussi), essais J1 et essais J4 pertinents pour chacun (« arret », « marche_arriere », « machine », « modes »,
« evitage », « basse_vitesse », « crabe », « continuite », « non_regression »), essais J3 du roulis en 4DDL
(« roulis » : extinction, gîte en giration et sous le vent) et essais J5 des petits fonds (« petits_fonds » : giration et zig-zag du KVLCC2 en petits fonds, squat, chenal
dragué, ferry d'Hiroshima contre Okuda et al. 2021) et les spirales directe et inverse des navires joués (« spirale »,
MSC/Circ.1053 app. 4) ; un seul rapport Markdown, progression affichée. Les essais J3,
J4, J5 ou les spirales demandés sans --complet le déclenchent.

Réglages du pilote automatique (--regler-pilote, § 6.9) : gain et contre-barre de chaque navire joué cités (tous sans
nom) cherchés au banc du pilote (`essais_pilote`) et écrits dans la section [pilote] de sa fiche ; code de sortie 1
si un navire reste hors des critères (meilleur réglage trouvé écrit quand même).

Un navire qui a des variantes de calcul publiées (references.VARIANTES : Cal.(1) et Cal.(2) du ferry
d'Okuda et al. 2021) est essayé dans chacune.

Code de sortie : 0 s'il ne reste aucune mesure NON CONFORME (valeur publiée, critère OMI, critère chiffré d'un essai),
1 sinon, 2 si un navire n'a pas les modules physiques nécessaires. Un écart consigné (§ 5.13) qui retrouve sa valeur
consignée, dans sa bande (`references.ECARTS_CONSIGNES`), n'est pas une non-conformité ; sorti de sa bande, il l'est.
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
    from pytheas.banc_essais.spirale import GROUPES as GROUPES_SPIRALE
    from pytheas.banc_essais.essais_pilote import GROUPES as GROUPES_PILOTE
    from pytheas.serveur.monde import PAS_NOMINAL

    p = argparse.ArgumentParser(prog=_nom_programme(),
                                description="Banc d'essais Pytheas : giration et zig-zag scriptés (jalon J1), "
                                            "essais bi-hélice (lignes d'arbres, propulseur latéral) ; avec --complet, "
                                            "tous les navires et les essais J3 et J4 en un seul rapport.")
    p.add_argument("--navire", nargs="+", default=None,
                   help="navire(s) de la bibliothèque (ex. kvlcc2 kvlcc2_l7) ou « tous » ; kvlcc2 par défaut, "
                        "tous avec --complet")
    p.add_argument("--essais", nargs="+",
                   choices=tuple(dict.fromkeys(ESSAIS + GROUPES + GROUPES_J3 + GROUPES_J5 + GROUPES_SPIRALE
                                               + GROUPES_PILOTE)),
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
                   help="fiches PDF des navires (J5b) : tous ceux de la bibliothèque qui se conduisent, ou ceux de --navire")
    p.add_argument("--regler-pilote", nargs="*", default=None, metavar="NAVIRE",
                   help="cherche le gain et la contre-barre du pilote de ces navires joués (tous sans nom) et les "
                        "écrit dans leur fiche")
    p.add_argument("--apercus", type=Path, default=None,
                   help="avec --fiches : écrit aussi chaque page en PNG dans ce dossier (contrôle de la mise en page)")
    p.add_argument("--sortie", type=Path, default=None,
                   help="dossier du rapport et des graphiques, ou des fiches (hors git) ; enregistrements/rapports "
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
    if args.regler_pilote is not None:
        return _regler_pilote(args.regler_pilote)
    if args.sortie is None:
        args.sortie = RACINE / "enregistrements" / "rapports"
    from pytheas.banc_essais import campagne as cp
    from pytheas.banc_essais import rapport

    if args.cap_giration < 180.0:
        print("--cap-giration doit valoir au moins 180° (diamètre tactique)", file=sys.stderr)
        return 2
    from pytheas.banc_essais import rapport_complet as rc
    from pytheas.banc_essais import references

    from pytheas.banc_essais import essais_j3, essais_j4, essais_j5, essais_pilote, spirale
    if args.essais is not None and any(e in essais_j4.GROUPES + essais_j3.GROUPES + essais_j5.GROUPES
                                       + spirale.GROUPES + essais_pilote.GROUPES for e in args.essais):
        args.complet = True              # groupe du rapport complet demandé (« evitage » est aussi un essai J1)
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
        print("Au moins une grandeur NON CONFORME (hors tolérance ou hors critère, sans écart consigné).")
    return code


def _fiches(args: argparse.Namespace) -> int:
    """Fiches des navires (J5b) : une fiche PDF par navire joué, valeurs calculées par le simulateur."""
    import time

    from pytheas.banc_essais import fiches

    disponibles = fiches.navires_a_fiche()     # 0.24.0 : navires posés dans « navires »
    if not disponibles:
        print("aucun navire à fiche installé : poser un dossier dans « navires »", file=sys.stderr)
        return 2
    navires = disponibles if args.navire is None or "tous" in args.navire else args.navire
    inconnus = [n for n in navires if n not in disponibles]
    if inconnus:
        print(f"pas de fiche pour {inconnus} : navires joués {', '.join(disponibles)}", file=sys.stderr)
        return 2
    sortie = args.sortie or RACINE / "enregistrements" / "fiches"
    debut = time.perf_counter()
    produits, echecs = [], []
    for navire in navires:
        try:
            produits += fiches.generer([navire], sortie, journal=lambda texte: print(texte, flush=True),
                                       apercus=args.apercus)
        except Exception as erreur:      # noqa: BLE001 — rapporté tel quel, les autres navires continuent
            echecs.append(navire)
            print(f"[{navire}] fiche non écrite : {type(erreur).__name__} : {erreur}", file=sys.stderr, flush=True)
    for _, chemin, resultat in produits:
        print(f"{chemin} : {resultat.pages} pages")
    print(f"durée totale : {time.perf_counter() - debut:.0f} s")
    sans_vues = [n for n in navires if fiches.lire_vues(n) is None]
    if sans_vues:
        print(f"silhouette simple, vues du modèle 3D absentes : {', '.join(sans_vues)} ; pour les faire, depuis le dépôt : "
              "godot --path ../Phileas res://navires3d/vitrine.tscn -- --vues")
    if echecs:
        print(f"fiches non écrites : {', '.join(echecs)}", file=sys.stderr)
        return 1
    return 0


def _regler_pilote(navires: list[str]) -> int:
    """Réglages du pilote des navires joués cités (tous sans nom), écrits dans leur fiche."""
    from pytheas.banc_essais import essais_pilote

    joues = essais_pilote.navires_joues()
    navires = joues if not navires or "tous" in navires else navires
    inconnus = [n for n in navires if n not in joues]
    if inconnus:
        print(f"navire(s) non joué(s) ou absent(s) : {inconnus} ; navires joués : {', '.join(joues)}", file=sys.stderr)
        return 2
    hors = essais_pilote.regler(navires, journal=lambda texte: print(texte, flush=True))
    if hors:
        print(f"hors critères du § 6.9, meilleur réglage trouvé écrit : {', '.join(hors)}")
    return 1 if hors else 0


def _complet(args: argparse.Namespace, rc) -> int:
    """Rapport complet (J2) : tous les navires retenus, essais J1, J3 et J4, un seul rapport Markdown."""
    import time

    from pytheas.banc_essais.campagne import ESSAIS
    from pytheas.banc_essais.essais_j3 import GROUPES as GROUPES_J3
    from pytheas.banc_essais.essais_j4 import GROUPES
    from pytheas.banc_essais.essais_j5 import GROUPES as GROUPES_J5
    from pytheas.banc_essais.spirale import GROUPES as GROUPES_SPIRALE
    from pytheas.banc_essais.essais_pilote import GROUPES as GROUPES_PILOTE

    navires = args.navire or rc.lister_navires()
    if not navires:
        print("aucun navire installé : poser un dossier dans « navires »", file=sys.stderr)
        return 2
    essais = args.essais or list(dict.fromkeys(ESSAIS + GROUPES + GROUPES_J3 + GROUPES_J5 + GROUPES_SPIRALE
                                               + GROUPES_PILOTE))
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

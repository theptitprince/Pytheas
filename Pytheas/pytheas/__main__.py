# ETDEL © 2026 — point d'entrée unique : python -m pytheas (lanceur, serveur, banc d'essais) et Pytheas.exe
"""Point d'entrée unique de Pytheas.

    python -m pytheas [options du lanceur]      lanceur : serveur de simulation et poste instructeur
    python -m pytheas lanceur [options]         idem, sous-commande explicite
    python -m pytheas serveur [options]         = python -m pytheas.serveur
    python -m pytheas banc_essais [options]     = python -m pytheas.banc_essais
    python -m pytheas rejouer <session> [opts]  = python -m pytheas.outils.rejouer (rejeu d'une session du serveur)
    python -m pytheas --version

C'est aussi le point d'entrée de l'exécutable construit `Pytheas.exe` (`installation/pytheas_exe.py`), qui accepte
les mêmes sous-commandes : une fois figé, il n'y a plus de « python -m », et le lanceur démarre le serveur par
`Pytheas.exe serveur ...`.

Aiguillage : sans argument, ou quand le premier argument est une option (« --sans-poste »), c'est le lanceur.
Les modules des sous-commandes ne sont importés qu'à l'usage : `--version` reste immédiat et n'importe pas numpy.

Sorties en UTF-8 (une console ou un tube en cp1252 ne savent pas écrire ψ, δ, ×) et vidées à chaque ligne : le
lanceur relaie ainsi le journal du serveur au fil de l'eau, y compris dans l'exécutable figé, qui ne dépend pas
des variables PYTHONUNBUFFERED et PYTHONIOENCODING.
"""

from __future__ import annotations

import multiprocessing
import sys

import pytheas

SOUS_COMMANDES = ("lanceur", "serveur", "banc_essais", "rejouer")


def nom_programme() -> str:
    """« Pytheas.exe » une fois figé par PyInstaller, « python -m pytheas » sinon."""
    return "Pytheas.exe" if getattr(sys, "frozen", False) else "python -m pytheas"


def usage() -> str:
    prog = nom_programme()
    return (f"Pytheas {pytheas.__version__} — simulateur de passerelle et de manœuvre\n\n"
            f"    {prog} [options du lanceur]       serveur de simulation et poste instructeur\n"
            f"    {prog} lanceur [options]          idem\n"
            f"    {prog} serveur [options]          serveur de simulation seul\n"
            f"    {prog} banc_essais [options]      banc d'essais (giration, zig-zag)\n"
            f"    {prog} rejouer <session>          rejeu d'une session du serveur, comparé au bit près\n"
            f"    {prog} --version\n\n"
            f"Options d'une sous-commande : {prog} <sous-commande> --help")


def _sorties_utf8() -> None:
    """UTF-8, caractère remplacé plutôt qu'une erreur ; tampon vidé à chaque ligne."""
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)


def principal(arguments: list[str] | None = None) -> int:
    """Aiguille vers la sous-commande ; rend son code de sortie (2 pour une sous-commande inconnue)."""
    arguments = sys.argv[1:] if arguments is None else list(arguments)
    _sorties_utf8()
    if arguments[:1] in (["--version"], ["-V"]):
        print(f"Pytheas {pytheas.__version__}")
        return 0
    if arguments[:1] in (["-h"], ["--help"], ["--aide"]):
        print(usage())
        return 0

    if not arguments or arguments[0].startswith("-"):
        commande, reste = "lanceur", arguments
    else:
        commande, reste = arguments[0], arguments[1:]
    if commande == "lanceur":
        from pytheas.lanceur import principal as lanceur
        return lanceur(reste)
    if commande == "serveur":
        from pytheas.serveur.__main__ import main as serveur
        return serveur(reste)
    if commande == "banc_essais":
        from pytheas.banc_essais.__main__ import principal as banc_essais
        return banc_essais(reste)
    if commande == "rejouer":
        from pytheas.outils.rejouer import principal as rejouer
        return rejouer(reste)
    print(f"{nom_programme()} : sous-commande inconnue « {commande} » "
          f"(sous-commandes : {', '.join(SOUS_COMMANDES)})\n\n{usage()}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    multiprocessing.freeze_support()
    sys.exit(principal())

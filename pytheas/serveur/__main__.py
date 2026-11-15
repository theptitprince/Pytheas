# ETDEL © 2026 — point d'entrée du serveur de simulation : python -m pytheas.serveur
"""Serveur de simulation sans écran.

    python -m pytheas.serveur --scenario essai_libre
    python -m pytheas.serveur --scenario essai_chenal --acceleration 5 --pause
    python -m pytheas.serveur --scenario mon_dossier/essai_libre.toml --port-tcp 0 --port-udp 0 --duree 60
    python -m pytheas.serveur --duree 10          (sans scénario : essai J0 de la boucle sur un corps libre)

Avec --scenario (jalon J1b) : charge l'exercice (zone, navires, état initial), ouvre TCP et UDP, écrit sur la
sortie standard, seule sur sa ligne et aussitôt vidée, « PRET tcp=<port> udp=<port> » (le lanceur attend cette
ligne), démarre la boucle physique et sert les clients selon le protocole (`pytheas.commun.protocole`). Le
journal qui suit est horodaté par l'heure de simulation et écrit par un thread à part : une sortie qui n'est plus
lue ne retient jamais le service (au-delà de LIGNES_JOURNAL_MAX lignes en attente, les suivantes sont perdues et
comptées).

Journaux de session (`pytheas.serveur.journaux`) : avec --scenario, le serveur crée, avant la ligne PRET, un dossier
de session dans `<enregistrements>/sessions/` (option --enregistrements, sinon [chemins] enregistrements de
`config_locale.toml`) et l'annonce, seul sur sa ligne et aussitôt vidé : « SESSION dossier=<chemin absolu> ». Il y
écrit session.json, la copie du scénario, le journal des ordres et des réglages d'environnement, la trace des états,
les anomalies (dont l'exception qui arrêterait la boucle physique, avec sa trace) et serveur.log, copie de ce qu'il
écrit lui-même sur ses sorties et des traces de ces exceptions ; le lanceur y ajoute les siens. Toutes ces écritures sont faites par un thread à part : une
sortie lente ou impossible n'arrête ni ne retient jamais la simulation. Dossier impossible à créer : message, et le
service continue sans journaux. --sans-journaux : aucun dossier (essais). Rejeu : `python -m pytheas.outils.rejouer`.

Ports : option absente → configuration locale (`config_locale.toml`, où 0 désigne le port par défaut du
protocole) ; option 0 → port éphémère choisi par le système. Windows demande à la première ouverture
l'autorisation du pare-feu.

Écoute (--ecoute) : 127.0.0.1 par défaut pour `python -m pytheas.serveur` lancé seul (essais, développement : aucun
accès depuis le réseau, aucune demande du pare-feu) ; le lanceur (Pytheas.exe), lui, demande toutes les interfaces
(0.0.0.0, 0.15.1) pour que les cabines des autres PC se connectent. Le journal donne alors les adresses des cabines
(« Cabines : 192.168.1.10 — port 47300 », `pytheas.serveur.adresses`), publiées aussi au poste instructeur ; le poste
instructeur ouvert par le serveur se connecte, lui, par la boucle locale (127.0.0.1) quand l'écoute est générale.

Sous Windows, le serveur se retire dès son démarrage du bridage d'exécution que le système impose aux processus
d'arrière-plan (EcoQoS : vitesse d'exécution et résolution de minuterie ; `pytheas.commun.systeme`, mesures dans
`soustraire_au_bridage`) ; un refus du système (Windows ancien) est sans conséquence.

Poste instructeur (--instructeur, 0.13.2, décision d'ETDEL) : le fermer n'arrête plus le serveur ; l'exercice
continue, et la console affiche « Poste instructeur fermé : Entrée pour le rouvrir, Ctrl+C pour arrêter le serveur ».
Entrée (une ligne lue sur l'entrée standard, par un thread qui lit le descripteur 0 sans tampon Python) rouvre le poste
avec une nouvelle clé (l'ancienne ne vaut plus) ; entrée standard fermée (tube vide, lanceur sans console) : le poste
ne peut plus être rouvert, le serveur continue jusqu'à Ctrl+C. Le poste instructeur peut demander l'arrêt du serveur
(message arret_serveur, bouton « Arrêter le serveur ») : arrêt normal, code 0.

Arrêt : à la fin de --duree (secondes d'horloge ; 0 ou absent : sans limite), sur Ctrl+C (SIGINT), sur Ctrl+Break
(SIGBREAK sous Windows : c'est ainsi que le lanceur arrête un serveur démarré dans un nouveau groupe de
processus), sur SIGTERM ailleurs. Chaque client reçoit « fin », les sockets sont fermées, puis le journal en
attente et les statistiques de la boucle et du réseau sont écrits ; si la sortie n'est pas lue, le processus
attend qu'elle le soit pour se terminer. La fermeture de la console arrête aussi le processus, mais Windows ne lui
laisse pas toujours le temps d'un arrêt propre.

Codes de sortie : 0 arrêt normal ; 1 boucle physique arrêtée sur une erreur ; 2 erreur d'options ou de
bibliothèque (scénario, zone, navire, configuration locale, port indisponible). À l'arrêt, les journaux de session
ont DELAI_FERMETURE s (`pytheas.serveur.journaux`) pour finir d'écrire ; au-delà (sortie bloquée), ils sont
abandonnés et le serveur s'arrête quand même.

Radar (--radar <navire>, J20) : processus radar séparé (`pytheas.serveur.capteurs.radar`) pour le navire désigné
(nom dans l'exercice ou modèle de la bibliothèque) ; vidéo brute en UDP vers --radar-video (127.0.0.1:47302 par
défaut) ; réglages de l'émetteur (émission, portée, impulsion) lus dans --radar-reglages et relus quand le fichier
change. Sans --radar : aucun processus radar, serveur inchangé.

Sans --scenario : comportement du jalon J0 conservé (boucle temps réel sur un corps libre, compte rendu de la
tenue du pas ; --duree 5 s par défaut).
"""

from __future__ import annotations

import argparse
import asyncio
import math
import multiprocessing
import os
import queue
import signal
import sys
import threading
import time
from pathlib import Path
from typing import TYPE_CHECKING, Any, Callable

import pytheas  # fixe OPENBLAS_NUM_THREADS avant l'import de numpy (§ 4.8)
from pytheas.commun.protocole import PERIODE_ETATS
from pytheas.commun.systeme import BRIDAGE_SERVEUR, soustraire_au_bridage
from pytheas.serveur.boucle import ACCELERATION_MAX, BouclePhysique
from pytheas.serveur.integrateur import MassesNavire, ModeleNavire
from pytheas.serveur.journaux import JournauxSession
from pytheas.serveur.monde import Monde

import numpy as np

if TYPE_CHECKING:
    from pytheas.serveur.reseau import ServeurReseau
    from pytheas.serveur.salle import Salle

DUREE_ESSAI_J0 = 5.0         # s d'horloge, essai J0 sans --duree
PERIODE_ETATS_MIN = 0.01     # s : au-delà de 100 Hz, la publication prendrait sur le temps du thread physique
PERIODE_ETATS_MAX = 10.0     # s
SURVEILLANCE = 0.5           # s d'horloge entre deux contrôles de la boucle physique
PORT_MAX = 65535
LIGNES_JOURNAL_MAX = 1000    # lignes en attente d'écriture ; au-delà (sortie non lue), les suivantes sont perdues

# Options propres au service d'un scénario (refusées par l'essai J0).
_OPTIONS_SCENARIO = ("zone", "ecoute", "port_tcp", "port_udp", "pause", "periode_etats", "enregistrements",
                     "sans_journaux", "cle_fichier", "godot", "rendu", "sans_module", "radar", "radar_video",
                     "radar_reglages")


def _nom_programme() -> str:
    """Nom du programme dans l'aide : sous-commande « serveur » de l'exécutable une fois figé par PyInstaller."""
    return f"{Path(sys.executable).name} serveur" if getattr(sys, "frozen", False) else "python -m pytheas.serveur"


def _arguments(argv: list[str] | None) -> argparse.Namespace:
    analyseur = argparse.ArgumentParser(prog=_nom_programme(),
                                        description="Serveur de simulation Pytheas (sans écran).")
    analyseur.add_argument("--scenario",
                           help="scénario à servir : nom d'un scénario enregistré ou chemin d'un .toml ; "
                                "absent : essai J0 de la boucle sur un corps libre")
    analyseur.add_argument("--preparation", nargs="?", const="", metavar="SCENARIO",
                           help="J6a : exercice en préparation, que prépare et lance le poste instructeur ; départ "
                                "du scénario donné (sans le lancer), sinon d'une préparation vide")
    analyseur.add_argument("--instructeur", action="store_true",
                           help="J6a : ouvre le poste instructeur (Pytheas-Instructeur.exe, ou Godot et le projet "
                                "voisin ..\\Phileas) avec la clé secrète du serveur ; fermé, il se rouvre par Entrée "
                                "dans la console, le serveur continuant. Sans --scenario : exercice en préparation")
    analyseur.add_argument("--cle-fichier", metavar="FICHIER",
                           help="J6a : fichier où écrire la clé secrète du poste instructeur (essais ; sinon un "
                                "dossier temporaire privé avec --instructeur) ; supprimé à l'arrêt")
    analyseur.add_argument("--godot", metavar="CHEMIN", help="J6a : Godot qui ouvre le poste instructeur (développement)")
    analyseur.add_argument("--rendu", choices=("compatibilite", "eleve", "forward_plus", "standard"),
                           help="J6a : moteur de rendu du poste instructeur (J8 : niveaux de rendu de Phileas, "
                                "pytheas.lanceur.NIVEAUX_RENDU ; forward_plus vaut standard)")
    analyseur.add_argument("--zone", help="zone qui remplace celle du scénario")
    analyseur.add_argument("--ecoute", help="adresse d'écoute (127.0.0.1 par défaut : ce PC seulement ; 0.0.0.0 : "
                                            "toutes les interfaces, cabines des autres PC)")
    analyseur.add_argument("--port-tcp", type=int, help="port TCP (0 : éphémère ; absent : configuration locale)")
    analyseur.add_argument("--port-udp", type=int, help="port UDP (0 : éphémère ; absent : configuration locale)")
    analyseur.add_argument("--acceleration", type=float,
                           help=f"accélération initiale, dans ]0, {ACCELERATION_MAX:g}] "
                                "(absent : celle du scénario ; 1 pour l'essai J0)")
    analyseur.add_argument("--pause", action="store_true", help="démarre en pause")
    analyseur.add_argument("--debut", metavar="DATE",
                           help="date et heure du début de l'exercice, ISO 8601 avec fuseau (ex. 2026-10-28T19:00Z) : "
                                "remplace [simulation] debut du scénario (éclairage des vues : jour, crépuscule, nuit)")
    analyseur.add_argument("--duree", type=float,
                           help="durée de fonctionnement en secondes d'horloge ; 0 ou absent : jusqu'à l'arrêt "
                                f"(essai J0 : {DUREE_ESSAI_J0:g} s par défaut)")
    analyseur.add_argument("--periode-etats", type=float,
                           help=f"période de publication des états en s d'horloge ({PERIODE_ETATS:g} par défaut)")
    analyseur.add_argument("--enregistrements", metavar="DOSSIER",
                           help="dossier des enregistrements, où sont créés les dossiers de session (sessions/) ; "
                                "absent : [chemins] enregistrements de config_locale.toml")
    analyseur.add_argument("--sans-journaux", action="store_true",
                           help="sans dossier de session ni journaux sur disque (essais)")
    analyseur.add_argument("--labo", action="store_true",
                           help="mode labo : toute fenêtre de cabine reçoit la vérité (état complet), signalée, au lieu "
                                "des flux monde, instruments et NMEA (essais, mise au point de la physique)")
    analyseur.add_argument("--sans-module", action="append", metavar="MODULE",
                           help="module de forces retiré de tous les navires (essais, débogage ; répétable : vent, "
                                "berge, petits_fonds… ; noté dans la session et repris par le rejeu)")
    analyseur.add_argument("--sans-nmea", action="store_true",
                           help="sans sortie NMEA des cabines vers leur adresse ([nmea] de config_locale.toml)")
    analyseur.add_argument("--radar", metavar="NAVIRE",
                           help="J20 : radar du navire désigné (nom dans l'exercice ou modèle), processus séparé")
    analyseur.add_argument("--radar-video", metavar="ADRESSE:PORT",
                           help="J20 : destination UDP de la vidéo brute du radar (127.0.0.1:47302 par défaut)")
    analyseur.add_argument("--radar-reglages", metavar="FICHIER",
                           help="J20 : réglages de l'émetteur du radar (TOML : emission, portee_milles, impulsion_us), "
                                "relus quand le fichier change")
    analyseur.add_argument("--supervision", action="store_true", help="console de supervision (à partir de J6)")
    analyseur.add_argument("--version", action="version", version=f"Pytheas {pytheas.__version__}")
    return analyseur.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Point d'entrée (aussi appelé par `python -m pytheas serveur` et par l'exécutable) ; rend le code de sortie."""
    # Console Windows (cp1252) : ×, µ, «, ψ… ne s'y écrivent pas ; sortie en UTF-8, caractère remplacé sinon.
    # Tampon vidé à chaque ligne : le lanceur relaie le journal au fil de l'eau.
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
    arguments = sys.argv[1:] if argv is None else list(argv)
    args = _arguments(arguments)
    if args.supervision:
        print("--supervision : disponible à partir du jalon J6.", file=sys.stderr)
        return 2
    # Windows : hors du bridage d'exécution (EcoQoS) avant le premier pas ; sans effet ailleurs, échec ignoré.
    soustraire_au_bridage(BRIDAGE_SERVEUR)
    if args.scenario is None and args.preparation is None and not args.instructeur:
        return _essai_j0(args)
    return _servir(args, arguments)


# --- Service d'un scénario (J1b) ------------------------------------------------------------------------
def _servir(args: argparse.Namespace, arguments: list[str]) -> int:
    """Options vérifiées, salle préparée (exercice du --scenario chargé, ou préparation), puis service en réseau
    jusqu'à l'arrêt."""
    from pytheas.serveur.salle import Salle, preparation_depuis_exercice, preparation_depuis_scenario, preparation_vide
    from pytheas.serveur.scenario.exercice import charger_exercice, regler_modules_desactives

    erreur = _verifier_options(args)
    if erreur:
        print(erreur, file=sys.stderr)
        return 2
    modules_desactives = list(dict.fromkeys(args.sans_module or ()))
    try:
        regler_modules_desactives(modules_desactives)
    except ValueError as panne:
        print(f"--sans-module : {panne}", file=sys.stderr)
        return 2
    try:
        port_tcp, port_udp = _ports(args)
        enregistrements = None if args.sans_journaux else _enregistrements(args)
    except ValueError as panne:           # ErreurConfig
        print(f"configuration locale : {panne}", file=sys.stderr)
        return 2
    from pytheas.commun.bibliotheque import regler_enregistrements, scenarios_en_double

    # 0.13.2 : scénarios enregistrés par l'instructeur, dans <enregistrements>/scenarios (lus et écrits).
    regler_enregistrements(None if args.enregistrements is None else Path(args.enregistrements))
    for nom in (args.scenario, args.preparation):
        if nom and Path(nom).suffix != ".toml" and nom in scenarios_en_double():
            print(f"scénario « {nom} » : présent dans la bibliothèque et parmi les scénarios enregistrés ; celui de "
                  "la bibliothèque est pris (renommer le scénario enregistré pour le charger)", file=sys.stderr)
    debut = None
    if args.debut is not None:
        from pytheas.commun.soleil import lire_date
        try:
            debut = lire_date(args.debut)
        except ValueError as panne:
            print(f"--debut {args.debut!r} : date ISO 8601 avec fuseau attendue ({panne})", file=sys.stderr)
            return 2
    exercice = None
    try:
        if args.scenario is not None:
            # 0.22.0 : la date de --debut va à l'exercice entier (marée, courants, soleil, Lune, nuit des PNJ).
            exercice = charger_exercice(args.scenario, zone=args.zone, debut=debut)
            try:
                preparation = preparation_depuis_scenario(args.scenario)
            except ValueError:
                preparation = preparation_depuis_exercice(exercice)
            if args.zone is not None:
                preparation = preparation_depuis_exercice(exercice)
            acceleration = exercice.acceleration if args.acceleration is None else args.acceleration
            pause = args.pause or exercice.pause
        else:
            preparation = (preparation_depuis_scenario(args.preparation) if args.preparation
                           else preparation_vide(args.zone))
            acceleration = 1.0 if args.acceleration is None else args.acceleration
            pause = False
        if debut is not None:
            preparation["debut"] = args.debut
    except ValueError as panne:           # ErreurBibliotheque, données de navire ou de zone incohérentes
        # Le message de la bibliothèque nomme déjà le fichier, le scénario ou le navire en cause.
        print(f"exercice impossible à charger : {panne}", file=sys.stderr)
        return 2
    if not 0.0 < acceleration <= ACCELERATION_MAX:
        print(f"accélération {acceleration:g} hors de ]0, {ACCELERATION_MAX:g}]", file=sys.stderr)
        return 2
    duree = args.duree or 0.0
    periode_etats = PERIODE_ETATS if args.periode_etats is None else args.periode_etats
    ecoute = args.ecoute or "127.0.0.1"
    options = dict(enregistrements=enregistrements, acceleration=acceleration,
                   ligne_de_commande=list(getattr(sys, "orig_argv", sys.argv)),
                   reglages_session={"options": arguments, "duree": duree, "periode_etats": periode_etats,
                                     "ecoute": ecoute, "port_tcp": port_tcp, "port_udp": port_udp,
                                     "modules_desactives": modules_desactives})
    try:
        if exercice is not None:
            salle = Salle(preparation, exercice, None, scenario_source=args.scenario, zone_option=args.zone,
                          **options)
        else:
            salle = Salle.en_preparation(preparation, repli=args.zone is None and not args.preparation, **options)
    except ValueError as panne:
        print(f"préparation impossible : {panne}", file=sys.stderr)
        return 2
    try:
        radar = _demarrer_radar(args, salle)
    except ValueError as panne:
        print(f"radar : {panne}", file=sys.stderr)
        salle.fermer()
        return 2
    try:
        # Boucle Selector, aussi sous Windows : la boucle Proactor y ferme pour toujours la socket d'écoute TCP dès
        # qu'une connexion est remise à zéro avant d'être acceptée.
        return asyncio.run(_executer(salle, args, ecoute=ecoute, port_tcp=port_tcp, port_udp=port_udp,
                                     lancer=exercice is not None, pause=pause, duree=duree,
                                     periode_etats=periode_etats),
                           loop_factory=asyncio.SelectorEventLoop)
    finally:
        salle.terminer("arrêt avant le service", 1)      # sans effet si _executer a déjà tout fermé
        salle.fermer()
        if radar is not None:
            _sortie(radar.arreter(), None)


def _demarrer_radar(args: argparse.Namespace, salle: Salle) -> Any:
    """J20 : processus radar du navire de --radar, branché sur la salle (rappel du thread physique, installation de
    chaque exercice) ; None sans --radar. ValueError si une option du radar est fausse."""
    if args.radar is None:
        if args.radar_video is not None or args.radar_reglages is not None:
            raise ValueError("--radar-video et --radar-reglages vont avec --radar")
        return None
    from pytheas.serveur.capteurs.radar import PORT_VIDEO_DEFAUT, Reglages, ServeurRadar
    from pytheas.serveur.capteurs.radar.processus import lire_reglages

    adresse, port = "127.0.0.1", PORT_VIDEO_DEFAUT
    if args.radar_video is not None:
        adresse, _, texte = args.radar_video.rpartition(":")
        if not adresse or not texte.isdigit() or not 0 < int(texte) <= PORT_MAX:
            raise ValueError(f"--radar-video {args.radar_video!r} : adresse:port attendu")
        port = int(texte)
    reglages, fichier = Reglages(), None
    if args.radar_reglages is not None:
        fichier = Path(args.radar_reglages).resolve()
        try:
            reglages = lire_reglages(fichier, reglages)
        except Exception as panne:           # OSError, ValueError, TOMLDecodeError
            raise ValueError(f"--radar-reglages {fichier} : {panne}") from panne
    radar = ServeurRadar(args.radar, (adresse, port), reglages, fichier, journal=lambda texte: salle.journal(texte))
    radar.demarrer()
    salle.installations.append(radar.installer)
    salle.rappels_apres_pas.append(radar.rappel)
    salle.radar = radar
    radar.installer(salle.exercice)
    return radar


def _dossier_cabines() -> Path | None:
    """0.17.0 : dossier des écrans et configurations des cabines (<enregistrements>/cabines) ; None s'il est
    introuvable (configurations non enregistrées)."""
    from pytheas.commun.bibliotheque import dossier_cabines_enregistrees

    try:
        return dossier_cabines_enregistrees()
    except (OSError, ValueError):
        return None


def _enregistrements(args: argparse.Namespace) -> Path:
    """Dossier des enregistrements : option --enregistrements, sinon configuration locale (ErreurConfig)."""
    if args.enregistrements is not None:
        return Path(args.enregistrements).resolve()
    from pytheas.commun.config import lire_config_locale

    return lire_config_locale().enregistrements


def _signaler_journaux(texte: str) -> None:
    """Message des journaux de session (écriture impossible…), appelé depuis leur thread : sur la sortie d'erreur."""
    _ecrire_ligne(texte, sys.stderr)


def _sortie(texte: str, session: JournauxSession | None, erreur: bool = False) -> None:
    """Ligne écrite hors du journal horodaté (annonce, PRET, bilan, erreur), aussitôt vidée, et copiée dans
    serveur.log."""
    _ecrire_ligne(texte, sys.stderr if erreur else sys.stdout)
    if session is not None:
        session.ligne(texte)


def _verifier_options(args: argparse.Namespace) -> str:
    """Message d'erreur des options numériques, ou chaîne vide."""
    for option in ("port_tcp", "port_udp"):
        port = getattr(args, option)
        if port is not None and not 0 <= port <= PORT_MAX:
            return f"--{option.replace('_', '-')} {port} : port de 0 à {PORT_MAX} attendu (0 : éphémère)"
    if args.acceleration is not None and not 0.0 < args.acceleration <= ACCELERATION_MAX:
        return f"--acceleration {args.acceleration:g} : hors de ]0, {ACCELERATION_MAX:g}]"
    if args.duree is not None and not (math.isfinite(args.duree) and args.duree >= 0.0):
        return f"--duree {args.duree:g} : durée positive ou nulle attendue (0 : jusqu'à l'arrêt)"
    if args.periode_etats is not None and not PERIODE_ETATS_MIN <= args.periode_etats <= PERIODE_ETATS_MAX:
        return (f"--periode-etats {args.periode_etats:g} : de {PERIODE_ETATS_MIN:g} à {PERIODE_ETATS_MAX:g} s "
                "attendu")
    if args.scenario is not None and args.preparation is not None:
        return "--scenario et --preparation s'excluent (--scenario : exercice lancé ; --preparation : à préparer)"
    return ""


def _config_nmea(args: argparse.Namespace):
    """0.16.0 : sortie NMEA des cabines ([nmea] de config_locale.toml) ; None avec --sans-nmea ou si elle est coupée."""
    from pytheas.commun.config import lire_config_locale
    from pytheas.serveur.flux import lire_config_nmea

    if getattr(args, "sans_nmea", False):
        return None
    config = lire_config_nmea(lire_config_locale().nmea)
    return config if config.active else None


def _ports(args: argparse.Namespace) -> tuple[int, int]:
    """Ports TCP et UDP : options, sinon configuration locale (lue seulement si une option manque)."""
    if args.port_tcp is not None and args.port_udp is not None:
        return args.port_tcp, args.port_udp
    from pytheas.commun.config import lire_config_locale

    config = lire_config_locale()
    return (config.port_tcp if args.port_tcp is None else args.port_tcp,
            config.port_udp if args.port_udp is None else args.port_udp)


async def _executer(salle: Salle, args: argparse.Namespace, ecoute: str, port_tcp: int, port_udp: int,
                    lancer: bool, pause: bool, duree: float, periode_etats: float) -> int:
    """Serveur réseau dans la boucle asyncio, exercice lancé (--scenario) ou en préparation (poste instructeur),
    poste instructeur ouvert (--instructeur) ; rend le code de sortie.

    Les journaux de session (un dossier par lancement de l'exercice) consignent tout : journal, sorties, état de
    départ et trace, ordres et réglages, exception de la boucle physique (crochet des threads), exception d'une tâche
    asyncio, exception imprévue du serveur ; la session en cours est fermée en sortant.
    """
    from pytheas.serveur.poste_instructeur import FichierCle, tirer_cle
    from pytheas.serveur.reseau import ServeurReseau
    from pytheas.serveur.salle import BoucleArretee

    exercice = salle.exercice
    journal = _Journal(lambda: salle.exercice.monde, lambda: salle.session)
    salle.journal = journal
    salle.sortie = lambda texte: _sortie(texte, salle.session)
    if lancer:
        _sortie(f"Pytheas {pytheas.__version__} — serveur de simulation : scénario « {exercice.nom} » "
                f"({exercice.titre}), zone « {exercice.zone.nom} », navire joué « {exercice.navire_joue} » ; "
                f"pas {exercice.monde.dt * 1000:g} ms, accélération ×{salle.acceleration:g}"
                f"{', en pause' if pause else ''}", None)
    else:
        _sortie(f"Pytheas {pytheas.__version__} — serveur de simulation : exercice en préparation "
                f"(« {salle.preparation['nom']} », zone « {salle.preparation['zone']} », "
                f"{len(salle.preparation['navires'])} navire(s)) ; le poste instructeur le prépare et le lance", None)
    salle.boucle = BoucleArretee(exercice.monde, salle.acceleration) if salle.boucle is None else salle.boucle
    cle = tirer_cle()
    # Signaux pris avant la ligne PRET : le lanceur peut demander l'arrêt dès qu'il l'a lue.
    demande = _DemandeArret(asyncio.get_running_loop())
    demande.installer()
    crochet_precedent = threading.excepthook
    threading.excepthook = _crochet_threads(salle, crochet_precedent)
    asyncio.get_running_loop().set_exception_handler(_gestionnaire_asyncio(salle))
    motif, code = "arrêt inattendu", 1
    fichier_cle: FichierCle | None = None
    instructeur: _GardienInstructeur | None = None
    serveur: ServeurReseau | None = None
    debut = time.perf_counter()
    try:
        try:
            serveur = ServeurReseau(exercice, salle.boucle, ecoute, port_tcp, port_udp, periode_etats, journal,
                                    salle=salle, cle_instructeur=cle, nmea=_config_nmea(args),
                                    labo=bool(getattr(args, "labo", False)),
                                    dossier_cabines=_dossier_cabines())
            if serveur.labo:
                _sortie("MODE LABO : les fenêtres des cabines reçoivent la vérité (état complet), pas les "
                        "instruments", salle.session)
            serveur.demande_arret = demande.demander         # 0.13.2 : bouton « Arrêter le serveur »
            await serveur.demarrer()
        except (OSError, ValueError) as panne:   # port pris, adresse inconnue ; zone trop grande
            motif, code = f"serveur réseau impossible à ouvrir ({ecoute}, TCP {port_tcp}, UDP {port_udp}) : {panne}", 2
            _sortie(motif, salle.session, erreur=True)
            return 2
        if lancer:
            salle.lancer(exercice_complet=exercice, pause=pause)     # dossier de session annoncé (ligne SESSION)
        if args.cle_fichier is not None or args.instructeur:
            try:
                fichier_cle = FichierCle(cle, args.cle_fichier)
            except OSError as panne:
                _sortie(f"clé du poste instructeur impossible à écrire ({panne}) : aucun poste instructeur",
                        salle.session, erreur=True)
        _sortie(f"PRET tcp={serveur.port_tcp} udp={serveur.port_udp}", salle.session)
        journal.ouvrir()
        debut = time.perf_counter()
        if args.instructeur and fichier_cle is not None:
            instructeur = _GardienInstructeur(args, ecoute, serveur, journal, fichier_cle)
            erreur_ouverture = instructeur.ouvrir(nouvelle_cle=False)
            if erreur_ouverture:
                motif, code = f"poste instructeur impossible à ouvrir : {erreur_ouverture}", 2
                journal(motif)
                instructeur = None
        if code != 2:
            motif, code = await _attendre_arret(demande, salle, duree, instructeur)
        journal(f"arrêt : {motif}")
        await serveur.arreter(f"arrêt du serveur : {motif}")
        if instructeur is not None:
            instructeur.fermer()
            fichier_cle = instructeur.fichier_cle
        salle.boucle.arreter()
        journal.fermer()
        _bilan(salle.exercice.monde, salle.boucle, serveur, time.perf_counter() - debut, salle.session)
        return code
    except BaseException as panne:
        if salle.session is not None and not isinstance(panne, (KeyboardInterrupt, SystemExit,
                                                                asyncio.CancelledError)):
            salle.session.exception("exception_serveur", type(panne), panne, panne.__traceback__)
        motif = f"exception imprévue du serveur : {panne!r}"
        raise
    finally:
        demande.retirer()
        threading.excepthook = crochet_precedent
        if instructeur is not None:
            instructeur.fermer()
            fichier_cle = instructeur.fichier_cle
        salle.terminer(motif, code)
        if fichier_cle is not None:
            fichier_cle.supprimer()


def _ligne_de_commande(commande: list[str]) -> str:
    from pytheas.lanceur import ligne_de_commande

    return ligne_de_commande(commande)


def _crochet_threads(salle: Salle, precedent: Any) -> Any:
    """Crochet des exceptions non rattrapées d'un thread : anomalie avec sa trace dans la session en cours
    (« exception_physique » pour la boucle physique), puis le crochet précédent (trace sur la sortie d'erreur)."""
    def crochet(args: threading.ExceptHookArgs) -> None:
        session = salle.session
        if session is not None and args.exc_type is not SystemExit:
            genre = "exception_physique" if args.thread is salle.boucle else "exception_serveur"
            session.exception(genre, args.exc_type, args.exc_value, args.exc_traceback,
                              thread=None if args.thread is None else args.thread.name)
        precedent(args)

    return crochet


def _gestionnaire_asyncio(salle: Salle) -> Any:
    """Gestionnaire des exceptions de la boucle asyncio (tâche du réseau en erreur) : anomalie « erreur_reseau »
    avec sa trace dans la session en cours, puis le gestionnaire par défaut (message sur la sortie d'erreur)."""
    def gerer(boucle_asyncio: asyncio.AbstractEventLoop, contexte: dict[str, Any]) -> None:
        panne = contexte.get("exception")
        session = salle.session
        if session is not None:
            session.exception("erreur_reseau", None if panne is None else type(panne), panne,
                              None if panne is None else panne.__traceback__,
                              contexte=str(contexte.get("message", "")))
        boucle_asyncio.default_exception_handler(contexte)

    return gerer


async def _attendre_arret(demande: _DemandeArret, salle: Salle, duree: float,
                          instructeur: Any = None) -> tuple[str, int]:
    """Attend un signal d'arrêt (ou la demande du poste instructeur), la fin de `duree` (0 : sans limite) ou la mort
    de la boucle physique d'un exercice en cours (exception). 0.13.2 : la fermeture du poste instructeur n'arrête plus
    le serveur ; `instructeur` (gardien du poste) est surveillé à chaque tour : message, puis réouverture sur Entrée.

    Rend (motif, code de sortie).
    """
    echeance = time.monotonic() + duree if duree > 0.0 else math.inf
    while True:
        boucle = salle.boucle
        arretee = getattr(boucle, "_arret", None)
        if isinstance(boucle, BouclePhysique) and not boucle.is_alive() and arretee is not None \
                and not arretee.is_set() and boucle.ident is not None:
            return "boucle physique arrêtée sur une erreur (voir ci-dessus)", 1
        if instructeur is not None:
            instructeur.surveiller()
        reste = echeance - time.monotonic()
        if reste <= 0.0:
            return f"durée de {duree:g} s écoulée", 0
        try:
            await asyncio.wait_for(demande.evenement.wait(), min(SURVEILLANCE, reste))
        except TimeoutError:
            continue
        return demande.motif(), 0


class _DemandeArret:
    """Signaux d'arrêt → événement asyncio.

    Le gestionnaire Python d'un signal s'exécute dans le thread principal, qui porte la boucle asyncio ; il ne fait
    que programmer l'événement. Sous Windows, la boucle Selector n'installe pas de descripteur de réveil des
    signaux : le signal est traité à son prochain réveil, au plus SURVEILLANCE s plus tard (moins quand les états
    sont publiés plus souvent). `signal.signal` plutôt que `loop.add_signal_handler`, absent sous Windows.
    """

    NOMS = {"SIGINT": "Ctrl+C (SIGINT)", "SIGBREAK": "Ctrl+Break (SIGBREAK)", "SIGTERM": "SIGTERM"}

    def __init__(self, boucle_asyncio: asyncio.AbstractEventLoop) -> None:
        self.evenement = asyncio.Event()
        self._boucle_asyncio = boucle_asyncio
        self._recu: int | None = None
        self._motif_demande = ""
        self._precedents: dict[int, object] = {}

    def installer(self) -> None:
        for nom in self.NOMS:
            numero = getattr(signal, nom, None)
            if numero is not None:
                self._precedents[numero] = signal.signal(numero, self._signal)

    def retirer(self) -> None:
        for numero, precedent in self._precedents.items():
            signal.signal(numero, precedent)
        self._precedents.clear()

    def motif(self) -> str:
        if self._recu is None:
            return self._motif_demande or "demande d'arrêt"
        nom = signal.Signals(self._recu).name
        return self.NOMS.get(nom, nom)

    def demander(self, motif: str) -> None:
        """0.13.2 : arrêt demandé par le poste instructeur (dans la boucle asyncio)."""
        if self._recu is None and not self._motif_demande:
            self._motif_demande = motif
        self.evenement.set()

    def _signal(self, numero: int, cadre: object) -> None:
        if self._recu is None:
            self._recu = numero
        self._boucle_asyncio.call_soon_threadsafe(self.evenement.set)


MESSAGE_INSTRUCTEUR_FERME = "Poste instructeur fermé : Entrée pour le rouvrir, Ctrl+C pour arrêter le serveur"


class _LecteurEntree:
    """Lignes tapées dans la console du serveur (0.13.2 : Entrée rouvre le poste instructeur).

    Un thread lit le descripteur 0 par `os.read`, sans passer par `sys.stdin` : un thread démon bloqué dans la lecture
    tamponnée de sys.stdin tiendrait son verrou à la fin de l'interpréteur (erreur fatale) ; os.read n'a pas de verrou.
    Démarré dès l'ouverture du poste, il consomme aussi les lignes tapées pendant que le poste est ouvert : seules
    comptent celles qui arrivent après sa fermeture (`prendre_ligne` les efface avant d'attendre). Entrée fermée
    (DEVNULL, tube fermé) ou illisible : `fermee` devient vrai.
    """

    def __init__(self) -> None:
        self._ligne = threading.Event()
        self.fermee = False
        self._thread: threading.Thread | None = None

    def demarrer(self) -> None:
        if self._thread is None:
            self._thread = threading.Thread(target=self._lire, name="entree-console", daemon=True)
            self._thread.start()

    def _lire(self) -> None:
        try:
            while True:
                morceau = os.read(0, 4096)
                if not morceau:
                    break
                if b"\n" in morceau or b"\r" in morceau:
                    self._ligne.set()
        except (OSError, ValueError):
            pass
        self.fermee = True

    def oublier(self) -> None:
        """Lignes tapées jusqu'ici oubliées."""
        self._ligne.clear()

    def prendre_ligne(self) -> bool:
        """Vrai (une fois) si une ligne est arrivée depuis le dernier appel ou `oublier`."""
        if self._ligne.is_set():
            self._ligne.clear()
            return True
        return False


class _GardienInstructeur:
    """Poste instructeur ouvert par le serveur (0.13.2) : ouverture avec une clé neuve, surveillance de sa fermeture
    (message dans la console, sans arrêter le serveur) et réouverture sur Entrée."""

    def __init__(self, args: argparse.Namespace, ecoute: str, serveur: ServeurReseau, journal: _Journal,
                 fichier_cle: Any) -> None:
        self._args = args
        self._ecoute = ecoute
        self._serveur = serveur
        self._journal = journal
        self.fichier_cle = fichier_cle
        self.poste: Any = None
        self._ferme_signale = False
        self._entree = _LecteurEntree()
        self.ouvertures = 0

    def ouvrir(self, nouvelle_cle: bool = True) -> str:
        """Ouvre le poste (avec une nouvelle clé si `nouvelle_cle`) ; motif de l'échec, "" s'il est ouvert."""
        from pytheas.serveur.adresses import adresse_de_connexion
        from pytheas.serveur.poste_instructeur import FichierCle, PosteInstructeur, commande_instructeur, tirer_cle

        try:
            if nouvelle_cle:
                cle = tirer_cle()
                ancien, self.fichier_cle = self.fichier_cle, None
                if ancien is not None:
                    ancien.supprimer()
                self.fichier_cle = FichierCle(cle, self._args.cle_fichier)
                self._serveur.changer_cle(cle)
            commande = commande_instructeur(self._args.godot, self._args.rendu or "",
                                            adresse_de_connexion(self._ecoute), self._serveur.port_tcp,
                                            self._serveur.port_udp, self.fichier_cle.chemin)
            poste = PosteInstructeur(commande, self._journal)
            self._journal(f"ouverture du poste instructeur : {_ligne_de_commande(commande)}")
            poste.demarrer()
        except Exception as panne:            # PosteIntrouvable, OSError, configuration locale
            return str(panne) or panne.__class__.__name__
        self.poste = poste
        self.ouvertures += 1
        self._ferme_signale = False
        self._entree.demarrer()
        return ""

    def surveiller(self) -> None:
        """Poste fermé : message (une fois), puis réouverture dès qu'une ligne est tapée dans la console."""
        poste = self.poste
        if poste is not None and poste.code() is None:
            return
        if not self._ferme_signale:
            self._ferme_signale = True
            code = None if poste is None else poste.code()
            if poste is not None:
                poste.fermer()                # dernières lignes relayées
                self._journal(f"poste instructeur fermé (code {code}) : l'exercice continue")
            self._entree.oublier()
            _sortie(MESSAGE_INSTRUCTEUR_FERME, None)
            if self._entree.fermee:
                _sortie("Entrée standard fermée : le poste instructeur ne peut pas être rouvert d'ici ; Ctrl+C pour "
                        "arrêter le serveur", None)
            return
        if self._entree.prendre_ligne():
            erreur = self.ouvrir()
            if erreur:
                self._journal(f"poste instructeur impossible à rouvrir : {erreur}")
                _sortie(MESSAGE_INSTRUCTEUR_FERME, None)

    def fermer(self) -> None:
        if self.poste is not None and self.poste.code() is None:
            self.poste.fermer()


class _Journal:
    """Journal sur la sortie standard, chaque ligne préfixée de l'heure de simulation.

    Pendant le service (`ouvrir` … `fermer`), il est appelé dans la boucle asyncio et ne fait que déposer la ligne
    dans une file bornée, qu'un thread écrit : une sortie qui n'est plus lue (tube plein, console figée par une
    sélection) ne retient ni les accusés ni les états. File pleine : la ligne est perdue, et le nombre de lignes
    perdues est écrit juste avant la ligne suivante qui passe. Avant et après le service, il écrit directement.
    Avec une session, chaque ligne est aussi déposée, sans attente, pour serveur.log (et classée en anomalie si elle
    en est une : `JournauxSession.ligne_journal`), qu'elle passe ou non sur la sortie standard.
    """

    def __init__(self, monde: Callable[[], Monde], session: Callable[[], JournauxSession | None]) -> None:
        self._monde_courant = monde              # J6a : monde et session de l'exercice servi, qui changent
        self._session_courante = session
        self._file: queue.Queue[tuple[str, int, str | None]] = queue.Queue(LIGNES_JOURNAL_MAX)
        self._verrou = threading.Lock()
        self._perdues = 0                              # lignes perdues depuis le dernier dépôt réussi
        self._thread: threading.Thread | None = None   # None : écriture directe

    @property
    def _monde(self) -> Monde:
        return self._monde_courant()

    def __call__(self, texte: str) -> None:
        heure = _heure(self._monde.heure)
        session = self._session_courante()
        if session is not None:
            session.ligne_journal(heure, texte)
        if self._thread is None:
            _ecrire_ligne(f"[{heure}] {texte}")
        else:
            self._deposer(heure, texte)

    def ouvrir(self) -> None:
        """Début du service : les lignes passent désormais par la file et le thread du journal."""
        self._thread = threading.Thread(target=self._ecrire, name="journal", daemon=True)
        self._thread.start()

    def fermer(self) -> None:
        """Fin du service : attend que le thread ait écrit toute la file, pertes comprises, puis revient à l'écriture
        directe. Attente sans limite, comme toute écriture dans une sortie qui n'est pas lue : un thread qui écrirait
        encore quand l'interpréteur se termine l'arrêterait sur une erreur fatale."""
        thread = self._thread
        if thread is None:
            return
        with self._verrou:
            perdues, self._perdues = self._perdues, 0
        self._file.put((_heure(self._monde.heure), perdues, None))      # None : fin du thread
        thread.join()
        self._thread = None

    def _deposer(self, heure: str, texte: str) -> None:
        """Dépose une ligne sans attendre, avec le compte des lignes perdues juste avant ; file pleine : perdue."""
        with self._verrou:
            try:
                self._file.put_nowait((heure, self._perdues, texte))
            except queue.Full:
                self._perdues += 1
            else:
                self._perdues = 0

    def _ecrire(self) -> None:
        while True:
            heure, perdues, texte = self._file.get()
            if perdues:
                _ecrire_ligne(f"[{heure}] {perdues} ligne(s) de journal perdue(s) : sortie non lue")
            if texte is None:
                return
            _ecrire_ligne(f"[{heure}] {texte}")


def _ecrire_ligne(ligne: str, flux: Any = None) -> None:
    """Une ligne sur la sortie standard (ou `flux`), aussitôt vidée."""
    try:
        # Une seule écriture : une écriture d'un autre thread ne coupe pas la ligne.
        print(f"{ligne}\n", end="", file=sys.stdout if flux is None else flux, flush=True)
    except (OSError, ValueError):       # sortie fermée (lanceur parti) : le journal se tait, le serveur continue
        pass


def _heure(secondes: float) -> str:
    """Heure de simulation « hh:mm:ss.cc » depuis le début de l'exercice."""
    centiemes = round(secondes * 100.0)
    heures, centiemes = divmod(centiemes, 360_000)
    minutes, centiemes = divmod(centiemes, 6_000)
    return f"{heures:02d}:{minutes:02d}:{centiemes // 100:02d}.{centiemes % 100:02d}"


def _bilan(monde: Monde, boucle: BouclePhysique, serveur: ServeurReseau, ecoule: float,
           session: JournauxSession | None = None) -> None:
    """Statistiques de la boucle physique et du réseau, écrites à l'arrêt (et copiées dans serveur.log)."""
    s, r = boucle.stats, serveur.statistiques
    _sortie(f"Heure de simulation {_heure(monde.heure)} ({monde.heure:.2f} s) pour {ecoule:.2f} s d'horloge ; "
            f"{s.pas_effectues} pas, calcul moyen {s.duree_pas_moyenne * 1e6:.0f} µs, "
            f"max {s.duree_pas_max * 1e6:.0f} µs ; retard max {s.retard_max * 1000:.1f} ms", session)
    if r.etats:
        publication = (f"{r.etats} états publiés en {r.datagrammes} datagrammes ({r.etats_sautes} sautés, "
                       f"{r.erreurs_udp} erreurs UDP), "
                       f"construits et codés en {r.duree_etat_moyenne * 1e6:.0f} µs en moyenne "
                       f"({r.duree_etat_max * 1e6:.0f} µs au plus), {r.taille_etat_max} octets au plus")
    else:
        publication = "aucun état publié"
    _sortie(f"Réseau : {r.sessions} session(s), {r.refus} refus ; {r.ordres} ordres acceptés, {r.erreurs} erreurs ; "
            f"{publication}", session)


# --- Essai J0 ----------------------------------------------------------------------------------------------
def _essai_j0(args: argparse.Namespace) -> int:
    """Jalon J0 : boucle temps réel sur un corps libre, compte rendu de la tenue du pas."""
    superflues = [f"--{option.replace('_', '-')}" for option in _OPTIONS_SCENARIO
                  if getattr(args, option) is not None and getattr(args, option) is not False]
    if superflues:
        print(f"{', '.join(superflues)} : seulement avec --scenario", file=sys.stderr)
        return 2
    acceleration = 1.0 if args.acceleration is None else args.acceleration
    duree = DUREE_ESSAI_J0 if args.duree is None else args.duree
    if not 0.0 < acceleration <= ACCELERATION_MAX:
        print(f"--acceleration {acceleration:g} : hors de ]0, {ACCELERATION_MAX:g}]", file=sys.stderr)
        return 2
    if not (math.isfinite(duree) and duree >= 0.0):
        print(f"--duree {duree:g} : durée positive ou nulle attendue", file=sys.stderr)
        return 2

    # Monde d'essai : un corps libre de 1 000 t lancé à 5 m/s, sans effort.
    masses = MassesNavire.depuis(1.0e6, (0.0, 0.0, 0.0), np.diag([1.0e8, 1.0e9, 1.0e9]))
    modele = ModeleNavire(masses)
    monde = Monde()
    monde.ajouter_navire("essai", modele, modele.etat_initial(nu=[5.0, 0, 0, 0, 0, 0]))

    print(f"Pytheas {pytheas.__version__} — serveur sans écran, pas {monde.dt * 1000:g} ms, "
          f"accélération ×{acceleration:g}, {duree:g} s")
    boucle = BouclePhysique(monde, acceleration=acceleration)
    debut = time.perf_counter()
    boucle.start()
    try:
        time.sleep(duree)
    except KeyboardInterrupt:
        pass
    boucle.arreter()
    ecoule = time.perf_counter() - debut

    s = boucle.stats
    print(f"Heure de simulation {monde.heure:.2f} s pour {ecoule:.2f} s d'horloge "
          f"(attendu ×{acceleration:g} : {ecoule * acceleration:.2f} s)")
    print(f"{s.pas_effectues} pas ; calcul moyen {s.duree_pas_moyenne * 1e6:.0f} µs, "
          f"max {s.duree_pas_max * 1e6:.0f} µs ; retard max {s.retard_max * 1000:.1f} ms")
    n, e = monde.etats["essai"].eta[0:2]
    print(f"Corps libre : n = {n:.3f} m, e = {e:.3f} m (attendu n = 5 × heure)")
    return 0


if __name__ == "__main__":
    multiprocessing.freeze_support()
    sys.exit(main())

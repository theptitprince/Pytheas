# ETDEL © 2026 — point d'entrée du serveur de simulation : python -m pytheas.serveur
"""Serveur de simulation sans écran.

    python -m pytheas.serveur --scenario essai_libre
    python -m pytheas.serveur --scenario essai_chenal --acceleration 5 --pause
    python -m pytheas.serveur --scenario bibliotheque/scenarios/essai_libre.toml --port-tcp 0 --port-udp 0 --duree 60
    python -m pytheas.serveur --scenario essai_libre --horizon-prediction 300      (avec prédiction de manœuvre)
    python -m pytheas.serveur --duree 10          (sans scénario : essai J0 de la boucle sur un corps libre)

Avec --scenario (jalon J1b) : charge l'exercice (zone, navires, état initial), ouvre TCP et UDP, écrit sur la
sortie standard, seule sur sa ligne et aussitôt vidée, « PRET tcp=<port> udp=<port> » (le lanceur attend cette
ligne), démarre la boucle physique et sert les clients selon le protocole v0 (`pytheas.commun.protocole`). Le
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

Prédiction de manœuvre (0.4.0) : --horizon-prediction S, s de simulation couvertes par chaque prédiction du navire
joué (de HORIZON_PREDICTION_MIN à HORIZON_PREDICTION_MAX, multiple de l'échantillon ; 0 : sans prédiction). Depuis la
0.6.0, sans l'option, le serveur ne prédit pas (HORIZON_PREDICTION_SERVEUR = 0 : aucun processus ouvrier, bienvenue
annonce « prediction » null ; décision d'ETDEL du 27/10/2026, le prédicteur dynamique est supprimé en 0.7.0) ; le
lanceur ne l'active pas. Avec l'option, les prédictions sont calculées dans un processus ouvrier
(`pytheas.serveur.predicteur`), arrêté avec le serveur ; le journal donne son numéro de processus quand il est prêt.

Sous Windows, le serveur se retire dès son démarrage du bridage d'exécution que le système impose aux processus
d'arrière-plan (EcoQoS : vitesse d'exécution et résolution de minuterie ; `pytheas.commun.systeme`, mesures dans
`soustraire_au_bridage`) ; un refus du système (Windows ancien) est sans conséquence.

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

Sans --scenario : comportement du jalon J0 conservé (boucle temps réel sur un corps libre, compte rendu de la
tenue du pas ; --duree 5 s par défaut).
"""

from __future__ import annotations

import argparse
import asyncio
import math
import multiprocessing
import queue
import signal
import sys
import threading
import time
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytheas  # fixe OPENBLAS_NUM_THREADS avant l'import de numpy (§ 4.8)
from pytheas.commun.protocole import ECHANTILLON_PREDICTION, HORIZON_PREDICTION_DEFAUT, PERIODE_ETATS
from pytheas.commun.systeme import BRIDAGE_SERVEUR, soustraire_au_bridage
from pytheas.serveur.boucle import ACCELERATION_MAX, BouclePhysique
from pytheas.serveur.integrateur import MassesNavire, ModeleNavire
from pytheas.serveur.journaux import DELAI_FERMETURE, LIGNE_SESSION, JournauxSession
from pytheas.serveur.monde import Monde
from pytheas.serveur.predicteur import HORIZON_PREDICTION_MAX, HORIZON_PREDICTION_MIN, nombre_points

import numpy as np

if TYPE_CHECKING:
    from pytheas.serveur.reseau import ServeurReseau
    from pytheas.serveur.scenario.exercice import Exercice

DUREE_ESSAI_J0 = 5.0         # s d'horloge, essai J0 sans --duree
PERIODE_ETATS_MIN = 0.01     # s : au-delà de 100 Hz, la publication prendrait sur le temps du thread physique
PERIODE_ETATS_MAX = 10.0     # s
SURVEILLANCE = 0.5           # s d'horloge entre deux contrôles de la boucle physique
PORT_MAX = 65535
LIGNES_JOURNAL_MAX = 1000    # lignes en attente d'écriture ; au-delà (sortie non lue), les suivantes sont perdues
# s : horizon de prédiction sans --horizon-prediction ; 0 : sans prédiction (décision d'ETDEL du 27/10/2026 : le
# serveur est le monde réel en direct ; prédicteur dynamique supprimé en 0.7.0, l'option reste pour la 0.6.0).
HORIZON_PREDICTION_SERVEUR = 0.0

# Options propres au service d'un scénario (refusées par l'essai J0).
_OPTIONS_SCENARIO = ("zone", "ecoute", "port_tcp", "port_udp", "pause", "periode_etats", "horizon_prediction",
                     "enregistrements", "sans_journaux")


def _nom_programme() -> str:
    """Nom du programme dans l'aide : sous-commande « serveur » de l'exécutable une fois figé par PyInstaller."""
    return f"{Path(sys.executable).name} serveur" if getattr(sys, "frozen", False) else "python -m pytheas.serveur"


def _arguments(argv: list[str] | None) -> argparse.Namespace:
    analyseur = argparse.ArgumentParser(prog=_nom_programme(),
                                        description="Serveur de simulation Pytheas (sans écran).")
    analyseur.add_argument("--scenario",
                           help="scénario à servir : nom dans bibliotheque/scenarios ou chemin d'un .toml ; "
                                "absent : essai J0 de la boucle sur un corps libre")
    analyseur.add_argument("--zone", help="zone qui remplace celle du scénario")
    analyseur.add_argument("--ecoute", help="adresse d'écoute (127.0.0.1 par défaut ; 0.0.0.0 : toutes les interfaces)")
    analyseur.add_argument("--port-tcp", type=int, help="port TCP (0 : éphémère ; absent : configuration locale)")
    analyseur.add_argument("--port-udp", type=int, help="port UDP (0 : éphémère ; absent : configuration locale)")
    analyseur.add_argument("--acceleration", type=float,
                           help=f"accélération initiale, dans ]0, {ACCELERATION_MAX:g}] "
                                "(absent : celle du scénario ; 1 pour l'essai J0)")
    analyseur.add_argument("--pause", action="store_true", help="démarre en pause")
    analyseur.add_argument("--duree", type=float,
                           help="durée de fonctionnement en secondes d'horloge ; 0 ou absent : jusqu'à l'arrêt "
                                f"(essai J0 : {DUREE_ESSAI_J0:g} s par défaut)")
    analyseur.add_argument("--periode-etats", type=float,
                           help=f"période de publication des états en s d'horloge ({PERIODE_ETATS:g} par défaut)")
    analyseur.add_argument("--horizon-prediction", type=float,
                           help="s de simulation couvertes par la prédiction de manœuvre du navire joué, de "
                                f"{HORIZON_PREDICTION_MIN:g} à {HORIZON_PREDICTION_MAX:g}, multiple de "
                                f"{ECHANTILLON_PREDICTION:g} (ex. {HORIZON_PREDICTION_DEFAUT:g}) ; absent ou 0 : "
                                "sans prédiction (par défaut ; prédicteur supprimé en 0.7.0)")
    analyseur.add_argument("--enregistrements", metavar="DOSSIER",
                           help="dossier des enregistrements, où sont créés les dossiers de session (sessions/) ; "
                                "absent : [chemins] enregistrements de config_locale.toml")
    analyseur.add_argument("--sans-journaux", action="store_true",
                           help="sans dossier de session ni journaux sur disque (essais)")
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
    if args.scenario is None:
        return _essai_j0(args)
    return _servir(args, arguments)


# --- Service d'un scénario (J1b) ------------------------------------------------------------------------
def _servir(args: argparse.Namespace, arguments: list[str]) -> int:
    """Options vérifiées, exercice chargé, dossier de session créé, puis service en réseau jusqu'à l'arrêt."""
    from pytheas.serveur.scenario.exercice import charger_exercice

    erreur = _verifier_options(args)
    if erreur:
        print(erreur, file=sys.stderr)
        return 2
    try:
        port_tcp, port_udp = _ports(args)
        enregistrements = None if args.sans_journaux else _enregistrements(args)
    except ValueError as panne:           # ErreurConfig
        print(f"configuration locale : {panne}", file=sys.stderr)
        return 2
    try:
        exercice = charger_exercice(args.scenario, zone=args.zone)
    except ValueError as panne:           # ErreurBibliotheque, données de navire ou de zone incohérentes
        # Le message de la bibliothèque nomme déjà le fichier, le scénario ou le navire en cause.
        print(f"exercice impossible à charger : {panne}", file=sys.stderr)
        return 2
    acceleration = exercice.acceleration if args.acceleration is None else args.acceleration
    if not 0.0 < acceleration <= ACCELERATION_MAX:
        print(f"accélération {acceleration:g} hors de ]0, {ACCELERATION_MAX:g}]", file=sys.stderr)
        return 2
    pause = args.pause or exercice.pause
    duree = args.duree or 0.0
    periode_etats = PERIODE_ETATS if args.periode_etats is None else args.periode_etats
    horizon = HORIZON_PREDICTION_SERVEUR if args.horizon_prediction is None else args.horizon_prediction

    session = None
    if enregistrements is not None:
        session = _creer_session(enregistrements, exercice, args, arguments, {
            "acceleration": acceleration, "pause": pause, "duree": duree, "periode_etats": periode_etats,
            "horizon_prediction": horizon, "ecoute": args.ecoute or "127.0.0.1", "port_tcp": port_tcp,
            "port_udp": port_udp})
    try:
        # Boucle Selector, aussi sous Windows : la boucle Proactor y ferme pour toujours la socket d'écoute TCP dès
        # qu'une connexion est remise à zéro avant d'être acceptée.
        return asyncio.run(_executer(
            exercice, ecoute=args.ecoute or "127.0.0.1", port_tcp=port_tcp, port_udp=port_udp,
            acceleration=acceleration, pause=pause, duree=duree, periode_etats=periode_etats,
            horizon_prediction=horizon, session=session),
            loop_factory=asyncio.SelectorEventLoop)
    finally:
        if session is not None:      # déjà fermée par _executer, sauf si la boucle asyncio n'a pas pu tourner
            _fermer_session(session, exercice.monde, None, "arrêt avant le service", 1)


def _enregistrements(args: argparse.Namespace) -> Path:
    """Dossier des enregistrements : option --enregistrements, sinon configuration locale (ErreurConfig)."""
    if args.enregistrements is not None:
        return Path(args.enregistrements).resolve()
    from pytheas.commun.config import lire_config_locale

    return lire_config_locale().enregistrements


def _creer_session(enregistrements: Path, exercice: Exercice, args: argparse.Namespace, arguments: list[str],
                   reglages: dict[str, Any]) -> JournauxSession | None:
    """Dossier de session créé et annoncé (ligne SESSION) ; None, avec un message, s'il ne peut pas l'être."""
    try:
        session = JournauxSession.creer(enregistrements, exercice, args.scenario, args.zone,
                                        list(getattr(sys, "orig_argv", sys.argv)),
                                        {"options": arguments, **reglages}, signaler=_signaler_journaux)
    except OSError as panne:
        print(f"journaux de session impossibles dans {enregistrements} ({panne}) : le service continue sans "
              "journaux", file=sys.stderr)
        return None
    _sortie(f"{LIGNE_SESSION}{session.dossier}", session)
    return session


def _signaler_journaux(texte: str) -> None:
    """Message des journaux de session (écriture impossible…), appelé depuis leur thread : sur la sortie d'erreur."""
    _ecrire_ligne(texte, sys.stderr)


def _sortie(texte: str, session: JournauxSession | None, erreur: bool = False) -> None:
    """Ligne écrite hors du journal horodaté (annonce, PRET, bilan, erreur), aussitôt vidée, et copiée dans
    serveur.log."""
    _ecrire_ligne(texte, sys.stderr if erreur else sys.stdout)
    if session is not None:
        session.ligne(texte)


def _fermer_session(session: JournauxSession, monde: Monde, boucle: BouclePhysique | None, motif: str,
                    code: int) -> None:
    """Ferme les journaux de session : derniers ordres et réglages relevés, état final (boucle arrêtée seulement),
    « fin » de session.json.

    Boucle arrêtée, le monde est au repos : le dernier relevé de ses journaux (`JournauxSession.relever`) écrit les
    ordres et réglages appliqués au début d'un pas que la physique n'a pas fini (exception), que l'état final, pris
    au milieu de ce pas, montre déjà ; le rejeu peut ainsi rejouer ce pas et reproduire l'exception."""
    from pytheas.serveur.publication import prendre_instantane

    if session.ferme:
        return
    au_repos = boucle is None or not boucle.is_alive()
    if au_repos:
        session.relever(monde)
    final = prendre_instantane(monde) if au_repos else None
    if not session.fermer({"pas": monde.numero_pas, "heure": monde.heure, "motif": motif, "code": code}, final):
        _ecrire_ligne(f"journaux de session : écriture inachevée en {DELAI_FERMETURE:g} s (sortie bloquée ?), "
                      f"abandonnée : {session.dossier}", sys.stderr)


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
    horizon = args.horizon_prediction
    if horizon is not None and horizon != 0.0:
        attendu = (f"--horizon-prediction {horizon:g} : 0 (sans prédiction) ou de {HORIZON_PREDICTION_MIN:g} à "
                   f"{HORIZON_PREDICTION_MAX:g} s, multiple de {ECHANTILLON_PREDICTION:g} s, attendu")
        if not HORIZON_PREDICTION_MIN <= horizon <= HORIZON_PREDICTION_MAX:      # NaN compris
            return attendu
        try:
            nombre_points(horizon, ECHANTILLON_PREDICTION)
        except ValueError:
            return attendu
    return ""


def _ports(args: argparse.Namespace) -> tuple[int, int]:
    """Ports TCP et UDP : options, sinon configuration locale (lue seulement si une option manque)."""
    if args.port_tcp is not None and args.port_udp is not None:
        return args.port_tcp, args.port_udp
    from pytheas.commun.config import lire_config_locale

    config = lire_config_locale()
    return (config.port_tcp if args.port_tcp is None else args.port_tcp,
            config.port_udp if args.port_udp is None else args.port_udp)


async def _executer(exercice: Exercice, ecoute: str, port_tcp: int, port_udp: int, acceleration: float,
                    pause: bool, duree: float, periode_etats: float, horizon_prediction: float,
                    session: JournauxSession | None = None) -> int:
    """Boucle physique dans son thread, serveur réseau dans la boucle asyncio ; rend le code de sortie.

    Avec `session`, tout est aussi consigné dans le dossier de session : journal, sorties, état de départ et trace,
    ordres et réglages relevés après chaque pas, exception qui arrêterait la boucle physique (crochet des threads),
    exception d'une tâche asyncio, exception imprévue du serveur ; la session est fermée en sortant.
    """
    from pytheas.serveur.publication import instantane_initial
    from pytheas.serveur.reseau import ServeurReseau

    monde = exercice.monde
    journal = _Journal(monde, session)
    _sortie(f"Pytheas {pytheas.__version__} — serveur de simulation : scénario « {exercice.nom} » "
            f"({exercice.titre}), zone « {exercice.zone.nom} », navire joué « {exercice.navire_joue} » ; "
            f"pas {monde.dt * 1000:g} ms, accélération ×{acceleration:g}{', en pause' if pause else ''}", session)

    serveur: ServeurReseau

    def apres_pas(monde_physique: Monde) -> None:
        serveur.rappel_apres_pas(monde_physique)     # `serveur` existe avant le démarrage de la boucle
        if session is not None:
            session.apres_pas(monde_physique)        # dépôts sans attente, jamais d'exception

    boucle = BouclePhysique(monde, acceleration=acceleration, apres_pas=apres_pas)
    boucle.pause(pause)
    # Signaux pris avant la ligne PRET : le lanceur peut demander l'arrêt dès qu'il l'a lue.
    demande = _DemandeArret(asyncio.get_running_loop())
    demande.installer()
    crochet_precedent = threading.excepthook
    if session is not None:
        threading.excepthook = _crochet_threads(session, boucle, crochet_precedent)
        asyncio.get_running_loop().set_exception_handler(_gestionnaire_asyncio(session))
    motif, code = "arrêt inattendu", 1
    try:
        try:
            serveur = ServeurReseau(exercice, boucle, ecoute, port_tcp, port_udp, periode_etats, journal,
                                    horizon_prediction)
            await serveur.demarrer()
        except (OSError, ValueError) as panne:   # port pris, adresse inconnue ; zone ou prédiction trop grandes
            motif, code = f"serveur réseau impossible à ouvrir ({ecoute}, TCP {port_tcp}, UDP {port_udp}) : {panne}", 2
            _sortie(motif, session, erreur=True)
            return 2
        if session is not None:
            session.etat_initial(instantane_initial(monde))
        _sortie(f"PRET tcp={serveur.port_tcp} udp={serveur.port_udp}", session)
        journal.ouvrir()
        debut = time.perf_counter()
        boucle.start()
        if session is not None:
            session.suivre(boucle, lambda: serveur.dernier_instantane)
        try:
            motif, code = await _attendre_arret(demande, boucle, duree)
        finally:
            journal(f"arrêt : {motif}")
            await serveur.arreter(f"arrêt du serveur : {motif}")
            boucle.arreter()
            journal.fermer()
        _bilan(monde, boucle, serveur, time.perf_counter() - debut, session)
        return code
    except BaseException as panne:
        if session is not None and not isinstance(panne, (KeyboardInterrupt, SystemExit, asyncio.CancelledError)):
            session.exception("exception_serveur", type(panne), panne, panne.__traceback__)
        motif = f"exception imprévue du serveur : {panne!r}"
        raise
    finally:
        demande.retirer()
        threading.excepthook = crochet_precedent
        if session is not None:
            _fermer_session(session, monde, boucle, motif, code)


def _crochet_threads(session: JournauxSession, boucle: BouclePhysique, precedent: Any) -> Any:
    """Crochet des exceptions non rattrapées d'un thread : anomalie avec sa trace (« exception_physique » pour la
    boucle physique), puis le crochet précédent (trace sur la sortie d'erreur, comme avant)."""
    def crochet(args: threading.ExceptHookArgs) -> None:
        if args.exc_type is not SystemExit:
            genre = "exception_physique" if args.thread is boucle else "exception_serveur"
            session.exception(genre, args.exc_type, args.exc_value, args.exc_traceback,
                              thread=None if args.thread is None else args.thread.name)
        precedent(args)

    return crochet


def _gestionnaire_asyncio(session: JournauxSession) -> Any:
    """Gestionnaire des exceptions de la boucle asyncio (tâche du réseau en erreur) : anomalie « erreur_reseau »
    avec sa trace, puis le gestionnaire par défaut (message sur la sortie d'erreur)."""
    def gerer(boucle_asyncio: asyncio.AbstractEventLoop, contexte: dict[str, Any]) -> None:
        panne = contexte.get("exception")
        session.exception("erreur_reseau", None if panne is None else type(panne), panne,
                          None if panne is None else panne.__traceback__, contexte=str(contexte.get("message", "")))
        boucle_asyncio.default_exception_handler(contexte)

    return gerer


async def _attendre_arret(demande: _DemandeArret, boucle: BouclePhysique, duree: float) -> tuple[str, int]:
    """Attend un signal d'arrêt, la fin de `duree` (0 : sans limite) ou la mort de la boucle physique.

    Rend (motif, code de sortie).
    """
    echeance = time.monotonic() + duree if duree > 0.0 else math.inf
    while True:
        if not boucle.is_alive():
            return "boucle physique arrêtée sur une erreur (voir ci-dessus)", 1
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
            return "demande d'arrêt"
        nom = signal.Signals(self._recu).name
        return self.NOMS.get(nom, nom)

    def _signal(self, numero: int, cadre: object) -> None:
        if self._recu is None:
            self._recu = numero
        self._boucle_asyncio.call_soon_threadsafe(self.evenement.set)


class _Journal:
    """Journal sur la sortie standard, chaque ligne préfixée de l'heure de simulation.

    Pendant le service (`ouvrir` … `fermer`), il est appelé dans la boucle asyncio et ne fait que déposer la ligne
    dans une file bornée, qu'un thread écrit : une sortie qui n'est plus lue (tube plein, console figée par une
    sélection) ne retient ni les accusés ni les états. File pleine : la ligne est perdue, et le nombre de lignes
    perdues est écrit juste avant la ligne suivante qui passe. Avant et après le service, il écrit directement.
    Avec une session, chaque ligne est aussi déposée, sans attente, pour serveur.log (et classée en anomalie si elle
    en est une : `JournauxSession.ligne_journal`), qu'elle passe ou non sur la sortie standard.
    """

    def __init__(self, monde: Monde, session: JournauxSession | None = None) -> None:
        self._monde = monde
        self._session = session
        self._file: queue.Queue[tuple[str, int, str | None]] = queue.Queue(LIGNES_JOURNAL_MAX)
        self._verrou = threading.Lock()
        self._perdues = 0                              # lignes perdues depuis le dernier dépôt réussi
        self._thread: threading.Thread | None = None   # None : écriture directe

    def __call__(self, texte: str) -> None:
        heure = _heure(self._monde.heure)
        if self._session is not None:
            self._session.ligne_journal(heure, texte)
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
    if r.predictions or r.pannes_prediction:
        _sortie(f"Prédiction : {r.predictions} calculées ({r.predictions_absentes} absentes), {r.pannes_prediction} "
                f"panne(s) de l'ouvrier ; calcul moyen {r.duree_prediction_moyenne * 1000:.0f} ms, "
                f"max {r.duree_prediction_max * 1000:.0f} ms ; processeur de l'ouvrier {r.cpu_prediction:.2f} s "
                f"({100.0 * r.cpu_prediction / ecoule if ecoule > 0.0 else 0.0:.0f} % d'un cœur) ; "
                f"{r.datagrammes_prediction} datagrammes, {r.taille_prediction_max} octets au plus", session)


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

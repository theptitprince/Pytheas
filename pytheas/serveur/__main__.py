# ETDEL © 2026 — point d'entrée du serveur de simulation : python -m pytheas.serveur
"""Serveur de simulation sans écran.

    python -m pytheas.serveur --scenario essai_libre
    python -m pytheas.serveur --scenario essai_chenal --acceleration 5 --pause
    python -m pytheas.serveur --scenario bibliotheque/scenarios/essai_libre.toml --port-tcp 0 --port-udp 0 --duree 60
    python -m pytheas.serveur --duree 10          (sans scénario : essai J0 de la boucle sur un corps libre)

Avec --scenario (jalon J1b) : charge l'exercice (zone, navires, état initial), ouvre TCP et UDP, écrit sur la
sortie standard, seule sur sa ligne et aussitôt vidée, « PRET tcp=<port> udp=<port> » (le lanceur attend cette
ligne), démarre la boucle physique et sert les clients selon le protocole v0 (`pytheas.commun.protocole`). Le
journal qui suit est horodaté par l'heure de simulation et écrit par un thread à part : une sortie qui n'est plus
lue ne retient jamais le service (au-delà de LIGNES_JOURNAL_MAX lignes en attente, les suivantes sont perdues et
comptées).

Ports : option absente → configuration locale (`config_locale.toml`, où 0 désigne le port par défaut du
protocole) ; option 0 → port éphémère choisi par le système. Windows demande à la première ouverture
l'autorisation du pare-feu.

Arrêt : à la fin de --duree (secondes d'horloge ; 0 ou absent : sans limite), sur Ctrl+C (SIGINT), sur Ctrl+Break
(SIGBREAK sous Windows : c'est ainsi que le lanceur arrête un serveur démarré dans un nouveau groupe de
processus), sur SIGTERM ailleurs. Chaque client reçoit « fin », les sockets sont fermées, puis le journal en
attente et les statistiques de la boucle et du réseau sont écrits ; si la sortie n'est pas lue, le processus
attend qu'elle le soit pour se terminer. La fermeture de la console arrête aussi le processus, mais Windows ne lui
laisse pas toujours le temps d'un arrêt propre.

Codes de sortie : 0 arrêt normal ; 1 boucle physique arrêtée sur une erreur ; 2 erreur d'options ou de
bibliothèque (scénario, zone, navire, configuration locale, port indisponible).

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
from typing import TYPE_CHECKING

import pytheas  # fixe OPENBLAS_NUM_THREADS avant l'import de numpy (§ 4.8)
from pytheas.commun.protocole import PERIODE_ETATS
from pytheas.serveur.boucle import ACCELERATION_MAX, BouclePhysique
from pytheas.serveur.integrateur import MassesNavire, ModeleNavire
from pytheas.serveur.monde import Monde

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

# Options propres au service d'un scénario (refusées par l'essai J0).
_OPTIONS_SCENARIO = ("zone", "ecoute", "port_tcp", "port_udp", "pause", "periode_etats")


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
    args = _arguments(argv)
    if args.supervision:
        print("--supervision : disponible à partir du jalon J6.", file=sys.stderr)
        return 2
    if args.scenario is None:
        return _essai_j0(args)
    return _servir(args)


# --- Service d'un scénario (J1b) ------------------------------------------------------------------------
def _servir(args: argparse.Namespace) -> int:
    """Options vérifiées, exercice chargé, puis service en réseau jusqu'à l'arrêt."""
    from pytheas.serveur.scenario.exercice import charger_exercice

    erreur = _verifier_options(args)
    if erreur:
        print(erreur, file=sys.stderr)
        return 2
    try:
        port_tcp, port_udp = _ports(args)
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
    # Boucle Selector, aussi sous Windows : la boucle Proactor y ferme pour toujours la socket d'écoute TCP dès
    # qu'une connexion est remise à zéro avant d'être acceptée.
    return asyncio.run(_executer(
        exercice, ecoute=args.ecoute or "127.0.0.1", port_tcp=port_tcp, port_udp=port_udp,
        acceleration=acceleration, pause=args.pause or exercice.pause, duree=args.duree or 0.0,
        periode_etats=PERIODE_ETATS if args.periode_etats is None else args.periode_etats),
        loop_factory=asyncio.SelectorEventLoop)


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
                    pause: bool, duree: float, periode_etats: float) -> int:
    """Boucle physique dans son thread, serveur réseau dans la boucle asyncio ; rend le code de sortie."""
    from pytheas.serveur.reseau import ServeurReseau

    monde = exercice.monde
    journal = _Journal(monde)
    print(f"Pytheas {pytheas.__version__} — serveur de simulation : scénario « {exercice.nom} » ({exercice.titre}), "
          f"zone « {exercice.zone.nom} », navire joué « {exercice.navire_joue} » ; pas {monde.dt * 1000:g} ms, "
          f"accélération ×{acceleration:g}{', en pause' if pause else ''}")

    serveur: ServeurReseau

    def apres_pas(monde_physique: Monde) -> None:
        serveur.rappel_apres_pas(monde_physique)     # `serveur` existe avant le démarrage de la boucle

    boucle = BouclePhysique(monde, acceleration=acceleration, apres_pas=apres_pas)
    boucle.pause(pause)
    # Signaux pris avant la ligne PRET : le lanceur peut demander l'arrêt dès qu'il l'a lue.
    demande = _DemandeArret(asyncio.get_running_loop())
    demande.installer()
    try:
        try:
            serveur = ServeurReseau(exercice, boucle, ecoute, port_tcp, port_udp, periode_etats, journal)
            await serveur.demarrer()
        except (OSError, ValueError) as panne:   # port pris, adresse inconnue ; zone trop grande pour le protocole
            print(f"serveur réseau impossible à ouvrir ({ecoute}, TCP {port_tcp}, UDP {port_udp}) : {panne}",
                  file=sys.stderr)
            return 2
        print(f"PRET tcp={serveur.port_tcp} udp={serveur.port_udp}", flush=True)
        journal.ouvrir()
        debut = time.perf_counter()
        boucle.start()
        motif, code = "arrêt inattendu", 1
        try:
            motif, code = await _attendre_arret(demande, boucle, duree)
        finally:
            journal(f"arrêt : {motif}")
            await serveur.arreter(f"arrêt du serveur : {motif}")
            boucle.arreter()
            journal.fermer()
        _bilan(monde, boucle, serveur, time.perf_counter() - debut)
        return code
    finally:
        demande.retirer()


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
    """

    def __init__(self, monde: Monde) -> None:
        self._monde = monde
        self._file: queue.Queue[tuple[str, int, str | None]] = queue.Queue(LIGNES_JOURNAL_MAX)
        self._verrou = threading.Lock()
        self._perdues = 0                              # lignes perdues depuis le dernier dépôt réussi
        self._thread: threading.Thread | None = None   # None : écriture directe

    def __call__(self, texte: str) -> None:
        if self._thread is None:
            _ecrire_ligne(f"[{_heure(self._monde.heure)}] {texte}")
        else:
            self._deposer(texte)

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

    def _deposer(self, texte: str) -> None:
        """Dépose une ligne sans attendre, avec le compte des lignes perdues juste avant ; file pleine : perdue."""
        heure = _heure(self._monde.heure)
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


def _ecrire_ligne(ligne: str) -> None:
    try:
        print(f"{ligne}\n", end="")     # une seule écriture : une écriture d'un autre thread ne coupe pas la ligne
    except (OSError, ValueError):       # sortie fermée (lanceur parti) : le journal se tait, le serveur continue
        pass


def _heure(secondes: float) -> str:
    """Heure de simulation « hh:mm:ss.cc » depuis le début de l'exercice."""
    centiemes = round(secondes * 100.0)
    heures, centiemes = divmod(centiemes, 360_000)
    minutes, centiemes = divmod(centiemes, 6_000)
    return f"{heures:02d}:{minutes:02d}:{centiemes // 100:02d}.{centiemes % 100:02d}"


def _bilan(monde: Monde, boucle: BouclePhysique, serveur: ServeurReseau, ecoule: float) -> None:
    """Statistiques de la boucle physique et du réseau, écrites à l'arrêt."""
    s, r = boucle.stats, serveur.statistiques
    print(f"Heure de simulation {_heure(monde.heure)} ({monde.heure:.2f} s) pour {ecoule:.2f} s d'horloge ; "
          f"{s.pas_effectues} pas, calcul moyen {s.duree_pas_moyenne * 1e6:.0f} µs, "
          f"max {s.duree_pas_max * 1e6:.0f} µs ; retard max {s.retard_max * 1000:.1f} ms")
    if r.etats:
        publication = (f"{r.etats} états publiés en {r.datagrammes} datagrammes ({r.etats_sautes} sautés, "
                       f"{r.erreurs_udp} erreurs UDP), "
                       f"construits et codés en {r.duree_etat_moyenne * 1e6:.0f} µs en moyenne "
                       f"({r.duree_etat_max * 1e6:.0f} µs au plus), {r.taille_etat_max} octets au plus")
    else:
        publication = "aucun état publié"
    print(f"Réseau : {r.sessions} session(s), {r.refus} refus ; {r.ordres} ordres acceptés, {r.erreurs} erreurs ; "
          f"{publication}")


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

# ETDEL © 2026 — tests du serveur : serveur en sous-processus sur des ports libres, petit client du protocole
"""Fixtures des tests du serveur par le vrai réseau (docs/00_cadre.md § 4.2, § 4.4 ; docs/50_postes.md § 10 à 12).

Le serveur tourne en sous-processus (`python -m pytheas.serveur`), ports éphémères lus sur sa ligne PRET ; il n'écrit
que dans le dossier temporaire de pytest. Le client parle le protocole de `pytheas/commun/PROTOCOLE_RESEAU.md`."""

from __future__ import annotations

import json
import re
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

from pytheas.commun.geo import geo_vers_monde

RACINE = Path(__file__).resolve().parents[2]
SCENARIO = "pytheas/banc_essais/scenarios/essai_cote_d_opale_petits_fonds.toml"
NAVIRE = "propre"                # navire joué du scénario d'essai (ferry classe E-Flexer)
# Départ du navire propre de SCENARIO (ses lat, lon) dans le plan de calcul : (n, e) = (y, x) du Lambert Manche.
PROPRE_E, PROPRE_N = geo_vers_monde(46.0224801, -5.9483417)
# Eau libre de la rade, 1 km au Nord du navire propre : point (3 500, 4 000) du plan local du générateur de la zone.
CIBLE_E, CIBLE_N = geo_vers_monde(46.0314768, -5.9483333)
PROTOCOLE = 1                    # docs/00_cadre.md § 4.4
DELAI = 30.0                     # s d'horloge accordées à une réponse du serveur (garde-fou, pas une mesure)
DELAI_DEMARRAGE = 120.0


class Client:
    """Session TCP : bonjour, lecture ligne à ligne, envoi d'un message et attente de sa réponse."""

    def __init__(self, port: int, **bonjour):
        self.sock = socket.create_connection(("127.0.0.1", port), timeout=DELAI)
        self._lecture = self.sock.makefile("rb")
        self.recus: list[dict] = []          # tout ce que le serveur a envoyé, dans l'ordre
        self._id = 0
        self._udp: socket.socket | None = None
        self.bienvenue: dict | None = None
        self.refus: dict | None = None
        self.navires: dict | None = None
        self.salle: dict | None = None       # dernier message salle reçu
        self.commande: dict | None = None    # dernier message etat_commande reçu (None : tout est vacant)
        self.ecrire({"type": "bonjour", "protocole": PROTOCOLE, "client": "tests", **bonjour})
        premier = self.lire()
        if premier["type"] != "bienvenue":
            self.refus = premier
            return
        self.bienvenue = premier
        self.jusqua(lambda c: c.salle is not None)

    def ecrire(self, message: dict) -> None:
        self.sock.sendall(json.dumps(message).encode("utf-8") + b"\n")

    def lire(self, delai: float = DELAI) -> dict:
        self.sock.settimeout(delai)
        ligne = self._lecture.readline()
        if not ligne:
            raise EOFError("connexion fermée par le serveur")
        message = json.loads(ligne)
        self.recus.append(message)
        if message["type"] == "salle":
            self.salle = message
        elif message["type"] == "navires":
            self.navires = message
        elif message["type"] == "etat_commande":
            self.commande = message
        return message

    def jusqua(self, condition) -> "Client":
        """Lit jusqu'à ce que `condition(client)` soit vraie (salle, navires et etat_commande tenus à jour) : un message
        salle peut précéder l'accusé qui l'annonce."""
        while not condition(self):
            self.lire()
        return self

    def attendre(self, type_message: str, **champs) -> dict:
        """Lit jusqu'au prochain message de ce type (et de ces champs)."""
        while True:
            message = self.lire()
            if message["type"] == type_message and all(message.get(c) == v for c, v in champs.items()):
                return message

    def envoyer(self, type_message: str, **champs) -> dict:
        """Envoie un message avec un id et rend l'accusé ou l'erreur qui le porte."""
        self._id += 1
        self.ecrire({"type": type_message, "id": self._id, **champs})
        while True:
            message = self.lire()
            if message["type"] in ("accuse", "erreur") and message.get("id") == self._id:
                return message

    def _abonner(self) -> None:
        """Abonnement UDP, renouvelé chaque seconde jusqu'à la fermeture : sans renouvellement, le serveur coupe la
        session au bout de 5 s (poste parti sans fermer)."""
        self._udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        abonnement = json.dumps({"type": "abonnement", "session": self.bienvenue["session"]}).encode()
        adresse = ("127.0.0.1", self.bienvenue["port_udp"])
        self._udp.sendto(abonnement, adresse)

        def renouveler(udp=self._udp) -> None:
            try:
                while True:
                    time.sleep(1.0)
                    udp.sendto(abonnement, adresse)
            except OSError:
                pass                         # socket fermée : fin de la session
        threading.Thread(target=renouveler, daemon=True).start()

    def etat(self) -> dict:
        """Prochain état publié (flux UDP `etat`, la vérité : poste instructeur ou tout-en-un), ceux en attente écartés."""
        if self._udp is None:
            self._abonner()
        self._udp.settimeout(0.0)
        try:
            while True:
                self._udp.recv(65535)
        except OSError:
            pass
        self._udp.settimeout(DELAI)
        while True:
            datagramme = self._udp.recv(65535)
            if datagramme.startswith(b"{"):              # sinon NMEA (IEC 61162-450)
                message = json.loads(datagramme)
                if message["type"] == "etat":
                    return message

    def pas(self) -> int:
        """Numéro du pas du prochain état publié."""
        return int(self.etat()["pas"])

    def navires_au_monde(self) -> list[str]:
        """Noms des navires du prochain état publié."""
        return [navire["nom"] for navire in self.etat()["navires"]]

    def temps_avance(self) -> bool:
        """Vrai dès que le pas publié augmente (au plus DELAI secondes d'attente)."""
        depart, limite = self.pas(), time.monotonic() + DELAI
        while time.monotonic() < limite:
            if self.pas() > depart:
                return True
        return False

    def temps_fige(self) -> bool:
        """Vrai si le pas publié ne change plus (une publication de marge laissée à la mise en pause)."""
        self.pas()
        time.sleep(0.3)
        depart = self.pas()
        time.sleep(0.5)
        return self.pas() == depart

    def ferme_par_serveur(self) -> bool:
        """Vrai si le serveur a fermé la connexion (après un refus)."""
        try:
            while True:
                self.lire(5.0)
        except EOFError:
            return True
        except OSError:
            return False

    def fermer(self) -> None:
        for objet in (self._udp, self._lecture, self.sock):
            try:
                objet.close()
            except (OSError, AttributeError):
                pass


class Serveur:
    """Serveur Pytheas en sous-processus ; `client`, `cabine`, `instructeur` ouvrent des sessions fermées à l'arrêt."""

    def __init__(self, dossier: Path, *options: str, scenario: tuple[str, ...] = ("--scenario", SCENARIO)):
        self.dossier = dossier
        self.enregistrements = dossier / "enregistrements"       # jamais le dossier d'enregistrements du PC
        self.lignes: list[str] = []
        self.clients: list[Client] = []
        self._pret = threading.Event()
        self.port_tcp = self.port_udp = 0
        self.proc = subprocess.Popen(
            [sys.executable, "-m", "pytheas.serveur", *scenario, "--sans-nmea", "--port-tcp", "0", "--port-udp", "0",
             "--enregistrements", str(self.enregistrements), *options],
            cwd=RACINE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
            encoding="utf-8", errors="replace")
        threading.Thread(target=self._lire_sortie, daemon=True).start()
        if not self._pret.wait(DELAI_DEMARRAGE) or not self.port_tcp:
            self.tuer()
            raise RuntimeError("serveur non démarré :\n" + "\n".join(self.lignes))

    def _lire_sortie(self) -> None:
        for ligne in self.proc.stdout:
            self.lignes.append(ligne.rstrip("\n"))
            trouve = re.match(r"PRET tcp=(\d+) udp=(\d+)", ligne)
            if trouve:
                self.port_tcp, self.port_udp = int(trouve[1]), int(trouve[2])
                self._pret.set()
        self._pret.set()                     # sortie fermée sans ligne PRET : démarrage manqué

    @property
    def dossier_session(self) -> Path:
        """Dossier de session annoncé par le serveur (ligne « SESSION dossier=… »)."""
        for ligne in self.lignes:
            if ligne.startswith("SESSION dossier="):
                return Path(ligne.split("=", 1)[1])
        raise AssertionError("aucune ligne SESSION :\n" + "\n".join(self.lignes))

    def client(self, **bonjour) -> Client:
        client = Client(self.port_tcp, **bonjour)
        self.clients.append(client)
        return client

    def cabine(self, fenetre: str, navire: str | None = NAVIRE, **bonjour) -> Client:
        return self.client(role="cabine", fenetre=fenetre, navire=navire, **bonjour)

    def instructeur(self, suivi: bool = True, **bonjour) -> Client:
        """Poste instructeur ; un seul à la fois : attend que le serveur ait vu partir le précédent, déjà fermé."""
        limite = time.monotonic() + DELAI
        while True:
            client = Client(self.port_tcp, role="instructeur", **bonjour)
            if client.refus is None or time.monotonic() > limite:
                if suivi:
                    self.clients.append(client)
                return client
            client.fermer()
            time.sleep(0.05)

    def fermer_clients(self) -> None:
        for client in self.clients:
            client.fermer()
        self.clients.clear()

    def arreter(self) -> int:
        """Arrêt propre demandé par le poste instructeur (message arret_serveur) ; rend le code de sortie."""
        self.fermer_clients()
        if self.proc.poll() is None:
            try:
                self.instructeur(suivi=False).envoyer("arret_serveur")
            except (OSError, EOFError, ValueError):
                pass
        try:
            return self.proc.wait(DELAI)
        except subprocess.TimeoutExpired:
            self.tuer()
            return -1

    def tuer(self) -> None:
        if self.proc.poll() is None:
            self.proc.kill()
            self.proc.wait(DELAI)


def _lancer(tmp_path_factory):
    serveurs: list[Serveur] = []

    def lancer(*options: str, **cles) -> Serveur:
        serveur = Serveur(tmp_path_factory.mktemp("serveur"), *options, **cles)
        serveurs.append(serveur)
        return serveur
    yield lancer
    for serveur in serveurs:
        serveur.fermer_clients()
        serveur.tuer()


@pytest.fixture(scope="module")
def lancer_serveur(tmp_path_factory):
    """Fabrique de serveurs du module, arrêtés à la fin ; chacun a son dossier temporaire."""
    yield from _lancer(tmp_path_factory)


@pytest.fixture(scope="session")
def _serveurs_partages(tmp_path_factory):
    yield from _lancer(tmp_path_factory)


@pytest.fixture(scope="session")
def _serveur_en_cours(_serveurs_partages):
    return _serveurs_partages("--sans-journaux")


@pytest.fixture(scope="session")
def _serveur_preparation(_serveurs_partages):
    serveur = _serveurs_partages("--sans-journaux", scenario=("--preparation", SCENARIO))
    instructeur = serveur.instructeur(suivi=False)
    serveur.preparation_origine = instructeur.salle["preparation"]
    instructeur.fermer()
    return serveur


def _attendre_depart_sessions(serveur: Serveur) -> None:
    """Le serveur a vu partir les sessions fermées quand une nouvelle fenêtre est seule sur le navire."""
    limite = time.monotonic() + DELAI
    while time.monotonic() < limite:
        temoin = Client(serveur.port_tcp, role="cabine", fenetre="sondeur", navire=NAVIRE)
        try:
            if temoin.refus is None:         # sinon : une tout-en-un pas encore partie
                temoin.jusqua(lambda c: c.salle["cabines"][0]["fenetres"] == 1)
                return
        finally:
            temoin.fermer()
        time.sleep(0.05)
    raise RuntimeError("sessions du test précédent toujours ouvertes")


@pytest.fixture
def serveur(_serveur_en_cours):
    """Serveur du scénario d'essai, exercice en cours (Côte d'Opale « propre », Cabine 1), partagé par les tests ; les
    sessions du test sont fermées à la fin (groupes de commande rendus vacants)."""
    yield _serveur_en_cours
    _serveur_en_cours.fermer_clients()
    _attendre_depart_sessions(_serveur_en_cours)


@pytest.fixture
def salle_preparation(_serveur_preparation):
    """(serveur, instructeur) d'un serveur lancé en préparation sur le scénario d'essai, partagé par les tests et remis
    en préparation, préparation d'origine, à la fin de chacun."""
    serveur = _serveur_preparation
    yield serveur, serveur.instructeur()
    serveur.fermer_clients()
    instructeur = serveur.instructeur(suivi=False)
    try:
        if instructeur.salle["etat"] != "preparation":
            instructeur.envoyer("exercice", action="arreter")
            instructeur.jusqua(lambda c: c.salle["etat"] == "preparation")
        if instructeur.salle["preparation"] != serveur.preparation_origine:
            reponse = instructeur.envoyer("preparation", preparation=serveur.preparation_origine)
            assert reponse["type"] == "accuse", reponse
    finally:
        instructeur.fermer()

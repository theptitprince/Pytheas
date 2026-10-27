# ETDEL © 2026 — serveur réseau : sessions TCP, abonnements UDP et publication des états (protocole v0)
"""Serveur réseau de Pytheas (jalon J1b) : sert un exercice à ses clients selon le protocole v0.

Les messages, leurs champs, leurs unités et le déroulement d'une session sont spécifiés dans
`pytheas/commun/PROTOCOLE_RESEAU.md` (mise en œuvre Python : `pytheas.commun.protocole`) ; ce module n'en est que la
mise en œuvre côté serveur. Python calcule, les clients affichent : tout passe par le réseau, même sur un seul PC
(§ 3).

Threads (§ 4.8)
---------------
- Boucle physique : son propre thread (`BouclePhysique`), que le réseau ne retient jamais. Elle ne parle à ce
  module que par `rappel_apres_pas`, qui remplace la référence du dernier instantané (affectation atomique) : ni
  verrou, ni file, ni réveil de la boucle asyncio.
- Réseau : asyncio, dans le thread principal. Les ordres repartent vers la boucle physique par `boucle.envoyer`
  (file sûre entre threads), appliqués au début du pas suivant et journalisés avec son numéro ; les réglages
  d'environnement par `Monde.regler_environnement` (dépôt protégé par un verrou), appliqués et journalisés de même ;
  pause et accélération par `boucle.pause` et `boucle.regler_acceleration`. Ce module marche sur toute boucle
  asyncio ; le point d'entrée (`pytheas.serveur.__main__`) prend la boucle Selector, aussi sous Windows.
- `dernier_instantane` : dernier instantané pris par la boucle physique, lisible depuis tout thread (journaux de
  session).
- Journal : la fonction `journal` reçue est appelée dans la boucle asyncio et ne doit donc jamais attendre (le
  point d'entrée dépose les lignes dans une file qu'un thread écrit).

TCP
---
Une tâche par client, CONNEXIONS_MAX connexions au plus en même temps (une de plus est coupée aussitôt). Lecture
ligne à ligne, TAILLE_MAX_LIGNE octets au plus, fin de ligne comprise : une ligne trop longue vaut une erreur puis
la fermeture (la suite du flux ne se resynchronise pas) ; tout autre message invalide vaut une erreur et la
session continue. Le premier message doit être un bonjour conforme, reçu dans les
DELAI_PRESENTATION secondes, sinon refus et fermeture. Le rôle annoncé est journalisé ; en J1b, tout client peut
commander tout navire de l'exercice (droits par rôle : avec la station instructeur). Les messages d'un client sont
traités dans l'ordre, la main rendue à la boucle asyncio entre deux. Écritures avec délai : un client qui ne lit
plus ses messages est abandonné au bout de DELAI_ECRITURE, sans retenir personne d'autre. Les fermetures se font
en douceur (fin d'émission, puis lecture de ce que le client envoie encore) : un refus, une erreur ou une fin
envoyé juste avant n'est pas perdu dans une remise à zéro de la connexion. Un client abandonné, perdu ou muet à
l'arrêt est coupé net : sa socket est libérée même s'il garde la connexion ouverte sans lire. Ce que le journal
cite d'un client (nom, rôle, message fautif) y entre borné et sans caractère de commande.

TCP et UDP écoutent sur une même adresse numérique : celle donnée, ou la première IPv4 du nom donné.

Ordres (0.5.0, règle générale en 0.6.0 : `pytheas.serveur.commandes`) : un message « ordres » est développé (chaque
ordre sans suffixe d'une famille de pièces nommées en un ordre suffixé par pièce : « regime » en « regime_<nom> »,
« barre » en « barre_<nom> », « pas » en « pas_<nom> », « propulseur » en « propulseur_<nom> »), vérifié (commandes
de la liste « commandes » du navire) et borné (barres, régimes, pas à [0, 1], drapeaux à 0 ou 1, propulseurs latéraux
à [−1, 1]) avant d'être déposé ; l'accusé rend les valeurs retenues, développées. Le message « navires » vient de
`commandes.message_navires` (hélices nommées et leur type, safrans nommés, propulseurs, commandes complètes).

Environnement (0.4.0) : un message « environnement » change le vent, le courant ou les deux ; les valeurs sont
bornées (`protocole.borner_environnement`) à partir des derniers réglages acceptés (ceux du scénario au départ),
déposées dans le monde et rendues complètes dans l'accusé : c'est la cible retenue. Depuis la 0.6.0, le monde y mène
le vent et le courant effectifs en `monde.RAMPE_ENVIRONNEMENT_S` s de temps simulé (rampe, `pytheas.serveur.monde`) ;
l'état publie les valeurs effectives. Chaque réglage accepté est journalisé (nœuds et degrés vrais, la cible) et
relance la prédiction s'il change quelque chose ; la prédiction part de la cible retenue, sans la rampe.

UDP
---
Un abonnement par session : adresse source du dernier datagramme « abonnement » qui porte le jeton de la
session ; il expire sans renouvellement pendant DUREE_ABONNEMENT et prend fin avec la session. Toutes les
`periode_etats` s d'horloge, le message « etat » est construit une fois à partir du dernier instantané, codé une
fois, puis envoyé à chaque abonné ; un nouvel abonné reçoit aussitôt l'état courant. Les envois UDP ne bloquent
jamais : si le tampon d'émission déborde, l'état est sauté plutôt que mis en file (un état périmé ne sert à rien).
Cadence : échéances absolues sur l'horloge de la boucle asyncio, sans dérive de la cadence moyenne ; sous Windows,
le réveil de la boucle suit la minuterie du système (≈ 15,6 ms), d'où une gigue de cet ordre.

Prédiction de manœuvre (0.4.0)
------------------------------
Avec un horizon de prédiction (option --horizon-prediction du point d'entrée ; absente ou 0 : sans prédiction, ni
processus ouvrier, bienvenue annonce alors « prediction » null ; sans prédiction par défaut depuis la 0.6.0, décision
d'ETDEL du 27/10/2026, le prédicteur dynamique étant supprimé en 0.7.0), les prédictions du navire joué sont
calculées par un `Predicteur`
(`pytheas.serveur.predicteur` : simulation accélérée du même modèle, dans un processus séparé) et publiées en UDP
(message « prediction »). Une tâche asyncio les mène :
- déclenchement : à chaque changement des ordres du navire joué ou de l'environnement accepté (tout client), et dès que
  PERIODE_PREDICTION s de simulation se sont écoulées depuis l'état de départ de la précédente ; une seule à la
  fois, une demande arrivée pendant un calcul en lance une juste après. Entre deux calculs, un repos d'horloge
  borne la part de processeur de l'ouvrier : au moins REPOS_PREDICTION_MIN, et au moins RAPPORT_REPOS_PREDICTION
  fois la durée du calcul qui vient de finir. Un changement d'ordres n'attend que REPOS_PREDICTION_MIN (délai de
  l'ordre à la prédiction), sauf si le calcul qui vient de finir est lui-même parti ainsi : sous une rafale
  d'ordres, repos courts et repos pleins alternent. En accéléré, le repos espace les prédictions de plus de
  PERIODE_PREDICTION s de simulation (revue 0.4.0, horizon de 600 s, calcul de 136 ms : 1,2 s au plus à ×4, 5,9 s
  au plus à ×20 ; la prédiction reçue a jusqu'à 8 s de retard sur l'état publié) ;
- état de départ : dernier instantané (lecture atomique de la référence), avec les ordres en cours ET les ordres
  acceptés pas encore appliqués : chaque ordre accepté est gardé (dernière valeur de chaque commande) et recouvre les
  commandes de l'instantané. Tous les ordres passent par ce module, et un ordre appliqué ne change plus rien quand on
  le recouvre de sa propre valeur : le résultat est exactement ce que le monde appliquera, en pause comme en marche.
  De même, la demande emporte les derniers réglages d'environnement acceptés (appliqués ou encore en attente) ;
- publication : le datagramme est construit et codé une fois, envoyé à chaque abonné dès qu'il est prêt (numero
  croissant), renvoyé toutes les PERIODE_PREDICTION s d'horloge, et aussitôt à un nouvel abonné. Une prédiction
  absente (calcul divergent) n'est pas envoyée, et la précédente n'est plus renvoyée ;
- démarrage : `demarrer` ne rend la main qu'une fois l'ouvrier prêt (DELAI_DEMARRAGE_OUVRIER au plus) ; le point
  d'entrée écrit PRET ensuite, et un Ctrl+C ou un Ctrl+Break reçu après PRET trouve un ouvrier qui les ignore ;
- panne de l'ouvrier (processus mort, exception) : journalisée une fois, la prédiction est coupée pour le reste du
  service (bienvenue l'annonce null), le serveur continue ;
- arrêt : l'ouvrier est arrêté avec le serveur, sans processus restant (`Predicteur.arreter`).
Mesures (budget du lot S de 0.4.0) : voir REPOS_PREDICTION_MIN.
"""

from __future__ import annotations

import asyncio
import math
import secrets
import socket
import time
from concurrent.futures import wait as attendre_futurs
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Callable, Iterable, Mapping

import pytheas
from pytheas.commun.bibliotheque import NOEUD
from pytheas.commun.protocole import (
    ACCUSE, AU_REVOIR, BIENVENUE, BONJOUR, DUREE_ABONNEMENT, ENVIRONNEMENT, ERREUR, FIN, ORDRES, PERIODE_ETATS,
    PERIODE_PREDICTION, PORT_TCP_DEFAUT, PORT_UDP_DEFAUT, PROTOCOLE, SIMULATION, TAILLE_MAX_DATAGRAMME,
    TAILLE_MAX_LIGNE, ErreurProtocole, borner_environnement, decoder, encoder_datagramme, encoder_ligne, erreur,
    est_nombre, lire_abonnement, lire_bonjour, lire_environnement, lire_id, lire_ordres, lire_simulation,
    message_reglages, refus,
)
from pytheas.commun.types import Commandes, ReglagesEnvironnement
from pytheas.serveur.boucle import ACCELERATION_MAX, BouclePhysique
from pytheas.serveur.commandes import borner_ordres, commandes_navire, message_navires
from pytheas.serveur.monde import Monde
from pytheas.serveur.predicteur import Predicteur, ResultatPrediction, message_prediction
from pytheas.serveur.publication import Instantane, instantane_initial, message_etat, prendre_instantane

if TYPE_CHECKING:
    from pytheas.serveur.scenario.exercice import Exercice

NOM_SERVEUR = "pytheas"

# Délais d'horloge (choix d'exploitation, pas des grandeurs du protocole).
DELAI_PRESENTATION = 10.0   # s entre la connexion et le bonjour ; un client conforme l'envoie aussitôt connecté
DELAI_ECRITURE = 5.0        # s pour qu'un client lise ce qui lui est envoyé en TCP, sinon il est abandonné
DELAI_FERMETURE = 1.0       # s accordées au client pour lire le dernier message et fermer de son côté
DELAI_ARRET = 2.0           # s d'attente des clients après « fin », à l'arrêt du serveur
TAMPON_UDP_MAX = 65536      # octets en attente d'émission UDP au-delà desquels un état est sauté
LONGUEUR_MAX_MESSAGE = 300  # caractères d'un texte d'erreur ou de refus (il peut citer ce que le client a envoyé)
LONGUEUR_MAX_NOM = 40       # caractères d'un nom de client, de rôle ou de version recopié dans le journal
ERREURS_JOURNALISEES = 10   # erreurs journalisées par session : un client déréglé ne noie pas le journal
ID_MAX = 2**53 - 1          # « id » : entier que Godot relit exactement (il lit tous les nombres JSON en flottant)
# Connexions TCP servies en même temps ; les suivantes sont coupées aussitôt. La boucle Selector ne suit pas plus de
# 512 sockets sous Windows (select) : au-delà, elle s'arrêterait sur une erreur, et le serveur avec elle.
CONNEXIONS_MAX = 64

# Prédiction : repos d'horloge entre deux calculs de durée c (part de processeur de l'ouvrier bornée à
# 1/(1 + RAPPORT_REPOS_PREDICTION) quand les demandes périodiques se suivent sans répit, à ×20 ; sous une rafale
# d'ordres, où repos courts et pleins alternent, à 2c/(3c + REPOS_PREDICTION_MIN)) ; scrutation de l'heure de
# simulation et des renvois. Mesures (PC de développement, ouvrier retiré du bridage d'exécution de Windows, revue
# 0.4.0) : horizon de 600 s, calcul de 134 à 139 ms : ouvrier à 14 % d'un cœur à ×1 et 47 % à ×20 (budget : 25 et
# 60 %), 53 % au plus sous une rafale (borne ci-dessus) ; ordre → prédiction publiée en 141 ms (médiane), 266 ms
# au plus sur 12 ordres à ×1 (budget : 0,5 s). Un ordre arrivé juste après le début d'un calcul périodique attend
# la fin de ce calcul, un repos court, puis son calcul : 2c + REPOS_PREDICTION_MIN. Pire cas (revue 0.4.0) : un
# ordre arrivé juste après le début d'un calcul lui-même parti sur un repos court (deux ordres rapprochés) attend
# la fin de ce calcul, un repos plein, puis son calcul : 3c. Le calcul coûtait c ≈ 0,23 ms par seconde d'horizon
# (600 s : 134 à 148 ms ; 660 s : 137 à 160 ms selon les essais), d'où l'horizon maximal de 660 s (900 s, admis
# avant, menait à 0,62 s). Avec le module vent (J1b) : 157 ms à 600 s en air calme (3c = 0,47 s), 168 ms avec vent
# et courant réglés (3c = 0,505 s), 172 ms à 660 s (3c = 0,52 s) : HORIZON_PREDICTION_MAX ramené à 600 s
# (pytheas.serveur.predicteur).
REPOS_PREDICTION_MIN = 0.1         # s
RAPPORT_REPOS_PREDICTION = 1.0
SCRUTATION_PREDICTION = 0.05       # s
# Attente de l'ouvrier prêt par demarrer, avant la ligne PRET (mesure : 0,06 à 0,22 s, construction figée comprise ;
# plusieurs secondes sur un PC chargé). Au-delà, le service démarre sans l'attendre.
DELAI_DEMARRAGE_OUVRIER = 10.0     # s

# Caractères de commande (C0, DEL, C1) d'un texte venu d'un client, échappés avant d'entrer dans le journal : un nom
# de client ou un type de message ne peut ni couper une ligne du journal ni en forger une (la ligne PRET, que le
# lanceur cherche dans la sortie du serveur).
_ECHAPPEMENTS = {code: f"\\x{code:02x}" for code in (*range(0x20), *range(0x7F, 0xA0))}


@dataclass
class StatistiquesReseau:
    """Compteurs du serveur réseau, écrits à l'arrêt."""

    sessions: int = 0               # sessions ouvertes depuis le démarrage
    refus: int = 0                  # connexions refusées à la présentation, ou coupées au-delà de CONNEXIONS_MAX
    ordres: int = 0                 # messages « ordres » acceptés
    environnements: int = 0         # messages « environnement » acceptés
    erreurs: int = 0                # messages « erreur » envoyés
    etats: int = 0                  # messages « etat » construits et codés
    datagrammes: int = 0            # datagrammes « etat » envoyés (un par abonné et par état)
    etats_sautes: int = 0           # envois sautés, tampon d'émission UDP plein
    erreurs_udp: int = 0            # erreurs signalées par la socket UDP (abonné parti : port fermé)
    duree_etat_moyenne: float = 0.0  # s, construction et codage d'un message « etat »
    duree_etat_max: float = 0.0
    taille_etat_max: int = 0        # octets
    predictions: int = 0            # prédictions calculées par l'ouvrier (absentes comprises)
    predictions_absentes: int = 0   # calcul divergent : rien d'envoyé
    datagrammes_prediction: int = 0  # datagrammes « prediction » envoyés (premiers envois et renvois)
    pannes_prediction: int = 0      # pannes de l'ouvrier (la prédiction est alors coupée)
    duree_prediction_moyenne: float = 0.0  # s d'horloge d'un calcul, dans l'ouvrier
    duree_prediction_max: float = 0.0
    cpu_prediction: float = 0.0     # s de processeur de l'ouvrier depuis son initialisation (dernier relevé)
    taille_prediction_max: int = 0  # octets


@dataclass(eq=False)
class _Session:
    """Une session TCP ouverte (après bienvenue) et son abonnement UDP éventuel."""

    numero: int                     # numéro de connexion, pour le journal
    jeton: str                      # 32 caractères hexadécimaux, secret partagé avec le client
    pair: str                       # adresse TCP du client
    ecrivain: asyncio.StreamWriter
    client: str
    role: str
    adresse_udp: tuple | None = None   # adresse source du dernier abonnement ; None : pas d'abonnement vivant
    renouvellement: float = 0.0        # horloge asyncio du dernier abonnement reçu
    terminee: bool = False             # « fin » envoyé : la session ne répond plus
    erreurs: int = 0                   # messages « erreur » envoyés à ce client

    @property
    def nom(self) -> str:
        return f"session {self.numero} ({_abreger(self.client, LONGUEUR_MAX_NOM) or 'client anonyme'})"


class _LigneTropLongue(Exception):
    """Ligne TCP de plus de TAILLE_MAX_LIGNE octets : erreur, puis fermeture."""


class _ClientAbandonne(Exception):
    """Le client ne lit plus ce qui lui est envoyé : il est abandonné."""


class ServeurReseau:
    """Sert un exercice en TCP (sessions) et en UDP (états), en parallèle de la boucle physique."""

    def __init__(self, exercice: Exercice, boucle: BouclePhysique, ecoute: str = "127.0.0.1",
                 port_tcp: int = PORT_TCP_DEFAUT, port_udp: int = PORT_UDP_DEFAUT,
                 periode_etats: float = PERIODE_ETATS, journal: Callable[[str], None] = print,
                 horizon_prediction: float = 0.0) -> None:
        """À construire avant le démarrage de la boucle physique : l'état initial est lu directement dans le monde.

        Les messages « zone » et « navires », qui ne changent pas, sont codés ici une fois pour toutes :
        ErreurProtocole si l'un d'eux dépasse TAILLE_MAX_LIGNE. horizon_prediction : s de simulation couvertes par
        chaque prédiction du navire joué, 0 sans prédiction ; ValueError si ce n'est pas un multiple de
        l'échantillon ou si le pire cas d'un message « prediction » ne tient pas dans un datagramme.
        """
        if not (est_nombre(periode_etats) and periode_etats > 0.0):
            raise ValueError(f"période de publication des états invalide : {periode_etats!r}")
        if not (est_nombre(horizon_prediction) and horizon_prediction >= 0.0):
            raise ValueError(f"horizon de prédiction invalide : {horizon_prediction!r}")
        self._predicteur: Predicteur | None = (Predicteur.pour_exercice(exercice, horizon_prediction)
                                               if horizon_prediction > 0.0 else None)
        self.exercice = exercice
        self.boucle = boucle
        self.periode_etats = float(periode_etats)
        self.statistiques = StatistiquesReseau()
        self._ecoute = ecoute
        self._port_tcp_demande = port_tcp
        self._port_udp_demande = port_udp
        self._journal = journal
        self._instantane: Instantane = instantane_initial(exercice.monde)
        # Derniers réglages d'environnement acceptés (cibles, appliquées ou en attente) : ceux du scénario au départ.
        # L'instantané publie, lui, l'environnement effectif (rampe en cours comprise).
        self._environnement_accepte: ReglagesEnvironnement = exercice.monde.reglages_retenus()
        self._lignes_description = (encoder_ligne(exercice.zone.message_zone())
                                    + encoder_ligne(message_navires(exercice)))
        self._serveur_tcp: asyncio.Server | None = None
        self._transport_udp: asyncio.DatagramTransport | None = None
        self._boucle_asyncio: asyncio.AbstractEventLoop | None = None
        self._ports: tuple[int, int] | None = None
        self._sessions: dict[str, _Session] = {}
        self._taches_clients: set[asyncio.Task] = set()
        self._tache_publication: asyncio.Task | None = None
        self._connexions = 0
        self._arrete = False
        self._derniere_erreur_publication = ""
        # Prédiction (tout est lu et écrit dans la boucle asyncio, sauf l'instantané).
        self._tache_prediction: asyncio.Task | None = None
        self._reveil_prediction = asyncio.Event()
        self._prediction_demandee = False
        self._heure_prediction: float | None = None   # heure de l'état de départ de la dernière prédiction lancée
        self._ordres_acceptes: dict[str, float] = {}   # navire joué : dernière valeur acceptée de chaque commande
        self._numero_prediction = 0
        self._prediction: bytes | None = None          # dernier datagramme « prediction » à renvoyer
        self._envoi_prediction = 0.0                   # horloge asyncio du dernier envoi à tous les abonnés
        self._prediction_absente = False               # calcul divergent signalé (journal : une fois par série)
        self._arret_ouvrier: asyncio.Future | None = None   # arrêt de l'ouvrier en cours (thread)

    # --- Cycle de vie --------------------------------------------------------------------------------
    async def demarrer(self) -> None:
        """Ouvre TCP et UDP (port 0 : éphémère) et lance la publication des états ; ne démarre pas la boucle.

        OSError si un port ne peut pas être ouvert (déjà pris, adresse d'écoute inconnue) ; rien ne reste ouvert.
        TCP et UDP écoutent sur une seule et même adresse numérique (`_adresse_ecoute`). Avec la prédiction, rend la
        main une fois l'ouvrier prêt (DELAI_DEMARRAGE_OUVRIER s au plus).
        """
        if self._serveur_tcp is not None:
            raise RuntimeError("serveur réseau déjà démarré")
        self._boucle_asyncio = asyncio.get_running_loop()
        adresse = await _adresse_ecoute(self._boucle_asyncio, self._ecoute)
        serveur_tcp = await asyncio.start_server(self._servir_client, adresse, self._port_tcp_demande,
                                                 limit=TAILLE_MAX_LIGNE)
        try:
            transport_udp, _ = await self._boucle_asyncio.create_datagram_endpoint(
                lambda: _ProtocoleAbonnements(self), local_addr=(adresse, self._port_udp_demande))
        except BaseException:
            serveur_tcp.close()
            await serveur_tcp.wait_closed()
            raise
        self._serveur_tcp, self._transport_udp = serveur_tcp, transport_udp
        self._ports = (serveur_tcp.sockets[0].getsockname()[1], transport_udp.get_extra_info("sockname")[1])
        self._tache_publication = asyncio.create_task(self._publier_periodiquement(), name="publication-etats")
        nom = self._ecoute if self._ecoute == adresse else f"{self._ecoute} ({adresse})"
        self._journal(f"écoute sur {nom} : TCP {self.port_tcp}, UDP {self.port_udp} ; "
                      f"états toutes les {self.periode_etats:g} s")
        predicteur = self._predicteur
        if predicteur is not None:
            self._journal(f"prédiction de manœuvre de « {predicteur.navire} » : {predicteur.horizon:g} s, un point "
                          f"toutes les {predicteur.echantillon:g} s, pas d'intégration {predicteur.pas:g} s, "
                          "processus séparé")
            try:
                predicteur.demarrer()
            except Exception as panne:      # processus impossible à créer : le serveur sert sans prédiction
                self._couper_prediction(panne)
            else:
                # L'ouvrier partage la console du serveur ; il n'ignore Ctrl+C et Ctrl+Break qu'une fois son
                # initialiseur passé, et un signal reçu avant le tuerait en plein démarrage de Python (erreur fatale
                # sur la sortie d'erreur, ou panne journalisée). La main n'est donc rendue (et la ligne PRET écrite,
                # après laquelle le lanceur peut envoyer Ctrl+Break) qu'une fois l'ouvrier prêt, ou au bout de
                # DELAI_DEMARRAGE_OUVRIER : attente dans un thread, une panne se lit ensuite dans la tâche.
                await asyncio.get_running_loop().run_in_executor(
                    None, attendre_futurs, [predicteur.pret], DELAI_DEMARRAGE_OUVRIER)
                self._tache_prediction = asyncio.create_task(self._predire_en_continu(), name="prediction")

    @property
    def port_tcp(self) -> int:
        """Port TCP réellement ouvert."""
        return self._ports_ouverts()[0]

    @property
    def port_udp(self) -> int:
        """Port UDP réellement ouvert."""
        return self._ports_ouverts()[1]

    @property
    def sessions_ouvertes(self) -> int:
        return len(self._sessions)

    @property
    def abonnements(self) -> int:
        """Sessions dont l'abonnement UDP est vivant."""
        return sum(1 for session in self._sessions.values() if session.adresse_udp is not None)

    @property
    def predicteur(self) -> Predicteur | None:
        """Prédicteur en service ; None sans prédiction ou après une panne de l'ouvrier."""
        return self._predicteur

    @property
    def dernier_instantane(self) -> Instantane:
        """Dernier instantané pris par la boucle physique (avant le premier pas : l'instantané initial, ordres et
        réglages déposés comptés comme en cours). Lecture atomique de la référence, depuis tout thread ; l'instantané
        n'est jamais modifié."""
        return self._instantane

    @property
    def environnement_accepte(self) -> ReglagesEnvironnement:
        """Derniers réglages d'environnement acceptés (appliqués, ou en attente du pas suivant)."""
        return self._environnement_accepte

    def _ports_ouverts(self) -> tuple[int, int]:
        if self._ports is None:
            raise RuntimeError("serveur réseau non démarré")
        return self._ports

    def rappel_apres_pas(self, monde: Monde) -> None:
        """Thread physique, après chaque pas : publie le nouvel instantané par une simple affectation."""
        self._instantane = prendre_instantane(monde)

    async def arreter(self, message: str = "arrêt du serveur") -> None:
        """Envoie « fin » à chaque client, ferme les sessions, puis les sockets. Sans effet la seconde fois."""
        if self._arrete:
            return
        self._arrete = True
        for tache in (self._tache_publication, self._tache_prediction):
            if tache is not None:
                tache.cancel()
                await asyncio.wait({tache})
        if self._predicteur is not None:
            # L'ouvrier s'arrête dans un thread, pendant que les clients reçoivent « fin ».
            self._arret_ouvrier = asyncio.get_running_loop().run_in_executor(None, self._predicteur.arreter)
        if self._serveur_tcp is not None:
            self._serveur_tcp.close()          # plus aucune connexion acceptée
        sessions = list(self._sessions.values())
        ligne_fin = encoder_ligne({"type": FIN, "message": _abreger(message)})
        await asyncio.gather(*(self._terminer(session, ligne_fin) for session in sessions), return_exceptions=True)
        taches = set(self._taches_clients)
        if taches:
            # Chaque client lit « fin » et ferme : sa tâche se termine. Les retardataires sont coupés.
            _, restantes = await asyncio.wait(taches, timeout=DELAI_ARRET)
            for tache in restantes:
                tache.cancel()
            await asyncio.gather(*restantes, return_exceptions=True)
        if self._transport_udp is not None:
            # abort plutôt que close : rien à vider (un état en vol est périmé), et la socket est libérée même si
            # un envoi est en cours (la boucle Proactor de Windows ne termine pas un close() dans ce cas).
            self._transport_udp.abort()
        if self._serveur_tcp is not None:
            try:
                await asyncio.wait_for(self._serveur_tcp.wait_closed(), DELAI_ARRET)
            except TimeoutError:
                pass
        if self._arret_ouvrier is not None:
            await self._arret_ouvrier
        self._journal(f"serveur réseau arrêté : « fin » envoyé à {len(sessions)} client(s)")

    async def _terminer(self, session: _Session, ligne_fin: bytes) -> None:
        """« fin » à un client, puis fin d'émission ; sa tâche lit sans répondre jusqu'à ce qu'il ferme."""
        session.terminee = True
        session.adresse_udp = None
        ecrivain = session.ecrivain
        try:
            ecrivain.write(ligne_fin)
            await asyncio.wait_for(ecrivain.drain(), DELAI_FERMETURE)
            if ecrivain.can_write_eof():
                ecrivain.write_eof()
        except (TimeoutError, OSError, RuntimeError):
            # Client parti ou muet (sa tâche sera coupée après DELAI_ARRET), ou session qui se fermait déjà
            # d'elle-même (RuntimeError : fin d'émission déjà faite).
            pass

    # --- Sessions TCP ----------------------------------------------------------------------------------
    async def _servir_client(self, lecteur: asyncio.StreamReader, ecrivain: asyncio.StreamWriter) -> None:
        """Tâche d'un client TCP, de la connexion à la fermeture ; aucune exception n'en sort, sauf l'annulation."""
        tache = asyncio.current_task()
        self._connexions += 1
        numero = self._connexions
        pair = _adresse_texte(ecrivain.get_extra_info("peername"))
        if len(self._taches_clients) >= CONNEXIONS_MAX:
            self.statistiques.refus += 1
            self._journal(f"connexion {numero} ({pair}) coupée : déjà {CONNEXIONS_MAX} connexions ouvertes")
            ecrivain.transport.abort()
            return
        if tache is not None:
            self._taches_clients.add(tache)
        session: _Session | None = None
        motif = "connexion fermée par le client"
        incident = False      # fin anormale : journalisée même avant l'ouverture de la session
        en_douceur = True
        tampon = bytearray()  # octets reçus et pas encore rendus en lignes (voir _lire_ligne)
        try:
            presentation = await self._presenter(numero, pair, lecteur, ecrivain, tampon)
            if presentation is not None:
                session = self._ouvrir_session(numero, pair, ecrivain, *presentation)
                motif = await self._dialoguer(session, lecteur, tampon)
        except asyncio.CancelledError:
            motif, en_douceur = "arrêt du serveur, client muet après « fin »", False
            raise
        except _ClientAbandonne:
            motif, en_douceur, incident = f"client abandonné : rien lu en {DELAI_ECRITURE:g} s", False, True
        except OSError as panne:                       # ConnectionResetError, ConnectionAbortedError…
            motif, en_douceur, incident = f"connexion perdue ({panne.__class__.__name__})", False, True
        except Exception as panne:
            motif, incident = f"erreur interne du serveur : {panne!r}", True
        finally:
            if session is not None:
                self._sessions.pop(session.jeton, None)
                self._journal(f"{session.nom} fermée : {_abreger(motif)}")
            elif incident:
                self._journal(f"connexion {numero} ({pair}) fermée avant la session : {_abreger(motif)}")
            await self._fermer(lecteur, ecrivain, en_douceur)
            if tache is not None:
                self._taches_clients.discard(tache)

    async def _presenter(self, numero: int, pair: str, lecteur: asyncio.StreamReader,
                         ecrivain: asyncio.StreamWriter, tampon: bytearray) -> tuple[str, str, str] | None:
        """(client, role, version) d'un bonjour conforme ; sinon refus envoyé, et None."""
        try:
            ligne = await asyncio.wait_for(self._lire_ligne(lecteur, tampon), DELAI_PRESENTATION)
        except TimeoutError:
            motif = f"aucun « {BONJOUR} » reçu en {DELAI_PRESENTATION:g} s"
        except _LigneTropLongue as panne:
            motif = str(panne)
        else:
            if ligne is None:
                self._journal(f"connexion {numero} ({pair}) fermée sans présentation")
                return None
            try:
                message = decoder(ligne)
                client, role = lire_bonjour(message)
            except (ValueError, OverflowError) as panne:     # ErreurProtocole, nombres démesurés
                motif = str(panne)
            except RecursionError:                           # valeur trop imbriquée pour être parcourue
                motif = "message trop imbriqué"
            else:
                if not self._arrete:
                    version = message.get("version")
                    return client, role, version if isinstance(version, str) else ""
                motif = "serveur en cours d'arrêt"
        self.statistiques.refus += 1
        self._journal(f"connexion {numero} ({pair}) refusée : {_abreger(motif)}")
        await self._envoyer(ecrivain, encoder_ligne(refus(_abreger(motif))))
        return None

    def _ouvrir_session(self, numero: int, pair: str, ecrivain: asyncio.StreamWriter, client: str, role: str,
                        version: str) -> _Session:
        """Crée et enregistre la session d'un client qui s'est présenté."""
        session = _Session(numero, secrets.token_hex(16), pair, ecrivain, client, role)
        # Enregistrée avant l'envoi de bienvenue : l'abonnement UDP du client peut arriver dès qu'il l'a lu.
        self._sessions[session.jeton] = session
        self.statistiques.sessions += 1
        self._journal(f"{session.nom} ouverte : version {_abreger(version, LONGUEUR_MAX_NOM) or '?'}, "
                      f"rôle {_abreger(role, LONGUEUR_MAX_NOM) or '?'}, depuis {pair}")
        return session

    def _bienvenue(self, session: _Session) -> bytes:
        """Lignes bienvenue, zone et navires d'une nouvelle session."""
        exercice = self.exercice
        bienvenue = {
            "type": BIENVENUE,
            "protocole": PROTOCOLE,
            "serveur": NOM_SERVEUR,
            "version": pytheas.__version__,
            "session": session.jeton,
            "port_udp": self.port_udp,
            "dt": float(exercice.monde.dt),
            "periode_etats": self.periode_etats,
            "scenario": {"nom": exercice.nom, "titre": exercice.titre},
            "navire_joue": exercice.navire_joue,
            "prediction": None,
        }
        predicteur = self._predicteur
        if predicteur is not None:
            bienvenue["prediction"] = {"horizon": predicteur.horizon, "echantillon": predicteur.echantillon}
        return encoder_ligne(bienvenue) + self._lignes_description

    async def _dialoguer(self, session: _Session, lecteur: asyncio.StreamReader, tampon: bytearray) -> str:
        """Bienvenue, puis messages du client jusqu'à la fermeture ; rend le motif de la fin de session."""
        await self._envoyer(session.ecrivain, self._bienvenue(session))
        while True:
            try:
                ligne = await self._lire_ligne(lecteur, tampon)
            except _LigneTropLongue as panne:
                if not session.terminee:
                    self._noter_erreur(session, str(panne))
                    await self._envoyer(session.ecrivain, encoder_ligne(erreur(_abreger(str(panne)))))
                return str(panne)
            if ligne is None:
                return "connexion fermée par le client"
            if session.terminee:
                continue          # « fin » envoyé : on lit sans répondre jusqu'à ce que le client ferme
            reponse = self._traiter(session, ligne)
            if reponse is None:
                return "au revoir du client"
            if reponse["type"] == ERREUR:
                self._noter_erreur(session, reponse["message"])
            await self._envoyer(session.ecrivain, encoder_ligne(reponse))
            # Les lignes déjà reçues se lisent sans attente : sans ce passage de main, un client qui envoie en
            # rafale garderait la boucle asyncio pour lui seul (publication des états et autres clients retardés).
            await asyncio.sleep(0)

    def _noter_erreur(self, session: _Session, texte: str) -> None:
        """Compte une erreur envoyée ; les ERREURS_JOURNALISEES premières de chaque session vont au journal."""
        self.statistiques.erreurs += 1
        session.erreurs += 1
        if session.erreurs <= ERREURS_JOURNALISEES:
            suite = " (les suivantes ne sont plus journalisées)" if session.erreurs == ERREURS_JOURNALISEES else ""
            self._journal(f"{session.nom} : erreur : {texte}{suite}")

    def _traiter(self, session: _Session, ligne: bytes) -> dict[str, Any] | None:
        """Réponse (accusé ou erreur) à une ligne du client ; None pour au_revoir."""
        id_message: int | None = None
        type_message = "?"
        try:
            message = decoder(ligne)
            type_message = message["type"]
            if type_message == AU_REVOIR:
                # Aucun champ documenté (PROTOCOLE_RESEAU.md § 5) : un « id », même invalide, est un champ inconnu,
                # ignoré (§ 2, § 4.2 règle 5) ; la session se ferme.
                return None
            id_message = _lire_id(message)
            if type_message == ORDRES:
                return self._ordres(message, id_message)
            if type_message == SIMULATION:
                return self._simulation(session, message, id_message)
            if type_message == ENVIRONNEMENT:
                return self._environnement(session, message, id_message)
            if type_message == BONJOUR:
                raise ErreurProtocole(f"{BONJOUR} déjà reçu : session ouverte")
            raise ErreurProtocole(f"type de message inconnu : « {type_message} »")
        except (ValueError, OverflowError) as panne:   # ErreurProtocole, nombres démesurés : message refusé
            texte = str(panne)
        except RecursionError:                         # valeur trop imbriquée pour être parcourue : message refusé
            texte = "message trop imbriqué"
        except Exception as panne:
            texte = f"erreur interne du serveur sur « {type_message} »"
            self._journal(f"{session.nom} : {_abreger(texte)} : {_abreger(repr(panne))}")
        return erreur(_abreger(texte), id_message)

    def _ordres(self, message: Mapping[str, Any], id_message: int | None) -> dict[str, Any]:
        """Ordres développés, validés, bornés, déposés pour le pas suivant ; accusé avec les valeurs retenues."""
        nom, ordres = lire_ordres(message)
        navire = self.exercice.navires.get(nom)
        if navire is None:
            raise ErreurProtocole(f"navire inconnu : « {nom} » (navires : {', '.join(self.exercice.navires)})")
        try:
            retenus = borner_ordres(navire, ordres)
        except KeyError as panne:
            commande = panne.args[0] if panne.args else "?"
            raise ErreurProtocole(f"commande inconnue pour « {nom} » : « {commande} » "
                                  f"(commandes : {', '.join(commandes_navire(navire))})") from panne
        retenus = {commande: float(valeur) for commande, valeur in retenus.items()}
        self.boucle.envoyer(nom, retenus)
        self.statistiques.ordres += 1
        if nom == self.exercice.navire_joue:
            precedents = self._ordres_prediction(self._instantane)
            self._ordres_acceptes.update(retenus)
            if self._predicteur is not None and any(precedents.get(c) != v for c, v in retenus.items()):
                self._prediction_demandee = True
                self._reveil_prediction.set()
        return {"type": ACCUSE, "id": id_message, "ordres": retenus}

    def _simulation(self, session: _Session, message: Mapping[str, Any], id_message: int | None) -> dict[str, Any]:
        """Pause et accélération de la boucle physique ; tout est vérifié avant d'appliquer quoi que ce soit."""
        pause, acceleration = lire_simulation(message)
        if acceleration is not None and not 0.0 < acceleration <= ACCELERATION_MAX:
            raise ErreurProtocole(f"{SIMULATION} : accélération {acceleration:g} hors de ]0, {ACCELERATION_MAX:g}]")
        changements = []
        if acceleration is not None:
            self.boucle.regler_acceleration(acceleration)
            changements.append(f"accélération ×{acceleration:g}")
        if pause is not None:
            self.boucle.pause(pause)
            changements.append("pause" if pause else "reprise")
        self._journal(f"{session.nom} : {', '.join(changements)}")
        return {"type": ACCUSE, "id": id_message}

    def _environnement(self, session: _Session, message: Mapping[str, Any], id_message: int | None) -> dict[str, Any]:
        """Vent et courant bornés, déposés pour le pas suivant ; accusé avec les réglages retenus, complets."""
        vent, courant = lire_environnement(message)
        precedents = self._environnement_accepte
        retenus = borner_environnement(precedents, vent, courant)
        self.boucle.monde.regler_environnement(retenus)
        self._environnement_accepte = retenus
        self.statistiques.environnements += 1
        self._journal(f"{session.nom} : environnement : {_decrire_environnement(retenus)}")
        if self._predicteur is not None and retenus != precedents:
            self._prediction_demandee = True
            self._reveil_prediction.set()
        return {"type": ACCUSE, "id": id_message, "environnement": message_reglages(retenus)}

    async def _lire_ligne(self, lecteur: asyncio.StreamReader, tampon: bytearray) -> bytes | None:
        """Ligne complète, fin de ligne comprise ; None à la fermeture (une ligne inachevée est ignorée).

        `tampon`, propre à la connexion, garde d'un appel à l'autre ce qui a été reçu au-delà de la ligne rendue.
        read() plutôt que readline() : read() relit à chaque appel l'erreur de la connexion, alors que readline(),
        réveillé par un bout de ligne livré avec une remise à zéro (boucle Proactor de Windows), attendrait sans fin.
        """
        debut = 0                            # tampon[:debut] ne contient pas de fin de ligne
        while True:
            fin = tampon.find(b"\n", debut)
            if fin >= 0:
                if fin + 1 > TAILLE_MAX_LIGNE:
                    raise _LigneTropLongue(f"ligne de {fin + 1} octets (maximum {TAILLE_MAX_LIGNE}) : "
                                           "connexion fermée")
                ligne = bytes(tampon[:fin + 1])
                del tampon[:fin + 1]
                return ligne
            if len(tampon) >= TAILLE_MAX_LIGNE:
                raise _LigneTropLongue(f"ligne de plus de {TAILLE_MAX_LIGNE} octets : connexion fermée")
            debut = len(tampon)
            morceau = await lecteur.read(TAILLE_MAX_LIGNE)
            if not morceau:
                return None
            tampon += morceau

    async def _envoyer(self, ecrivain: asyncio.StreamWriter, donnees: bytes) -> None:
        """Écrit et attend que le tampon se vide ; _ClientAbandonne au-delà de DELAI_ECRITURE."""
        ecrivain.write(donnees)
        try:
            await asyncio.wait_for(ecrivain.drain(), DELAI_ECRITURE)
        except TimeoutError as panne:
            raise _ClientAbandonne() from panne

    async def _fermer(self, lecteur: asyncio.StreamReader, ecrivain: asyncio.StreamWriter, en_douceur: bool) -> None:
        """Fermeture d'une connexion, socket libérée dans tous les cas.

        En douceur : fin d'émission, puis lecture de ce qui reste jusqu'à la fermeture du client (DELAI_FERMETURE au
        plus) : fermer avec des données non lues remettrait la connexion à zéro et le client perdrait le dernier
        message (refus, erreur ou fin). Sinon (client abandonné, connexion perdue, arrêt) : abandon immédiat du
        transport. `close()` attendrait que le client lise ce qui reste à lui envoyer, et un client qui ne lit plus
        garderait sa socket ouverte côté serveur aussi longtemps que lui-même la garde."""
        try:
            if en_douceur and not ecrivain.is_closing():
                if ecrivain.can_write_eof():
                    ecrivain.write_eof()
                await asyncio.wait_for(_vider(lecteur), DELAI_FERMETURE)
        except (TimeoutError, OSError, ValueError):
            pass
        finally:
            if en_douceur:
                ecrivain.close()
            else:
                ecrivain.transport.abort()
            try:
                await asyncio.wait_for(ecrivain.wait_closed(), DELAI_FERMETURE)
            except (TimeoutError, OSError):
                ecrivain.transport.abort()      # données restées en attente d'un client qui ne lit plus : jetées

    # --- Abonnements et publication UDP --------------------------------------------------------------
    def _recevoir_abonnement(self, donnees: bytes, adresse: tuple) -> None:
        """Datagramme reçu : un abonnement au jeton connu (re)fixe l'adresse d'envoi ; le reste est ignoré."""
        if len(donnees) > TAILLE_MAX_DATAGRAMME or self._arrete:
            return
        try:
            jeton = lire_abonnement(decoder(donnees))
        except (ValueError, OverflowError):
            return                 # datagramme étranger ou mal formé : ignoré, sans réponse
        session = self._sessions.get(jeton)
        if session is None or session.terminee or self._boucle_asyncio is None:
            return                 # jeton inconnu : ignoré, sans réponse (protocole)
        nouvelle = session.adresse_udp != adresse
        session.adresse_udp = adresse
        session.renouvellement = self._boucle_asyncio.time()
        if nouvelle:
            self._journal(f"{session.nom} : abonnement UDP depuis {_adresse_texte(adresse)}")
            self._publier((adresse,))          # premier état sans attendre la prochaine échéance
            self._envoyer_prediction((adresse,))    # et dernière prédiction, s'il y en a une

    async def _publier_periodiquement(self) -> None:
        """Publication des états toutes les `periode_etats` s d'horloge, à échéances absolues."""
        boucle_asyncio = asyncio.get_running_loop()
        echeance = boucle_asyncio.time()
        while True:
            echeance += self.periode_etats
            if boucle_asyncio.time() - echeance > self.periode_etats:
                echeance = boucle_asyncio.time()    # boucle retenue plus d'une période : recalage, sans rafale
            await asyncio.sleep(max(echeance - boucle_asyncio.time(), 0.0))
            self._expirer(boucle_asyncio.time())
            destinataires = {s.adresse_udp for s in self._sessions.values() if s.adresse_udp is not None}
            if destinataires:
                self._publier(destinataires)

    def _expirer(self, maintenant: float) -> None:
        """Abonnements non renouvelés depuis DUREE_ABONNEMENT : l'envoi des états cesse."""
        for session in self._sessions.values():
            if session.adresse_udp is not None and maintenant - session.renouvellement > DUREE_ABONNEMENT:
                self._journal(f"{session.nom} : abonnement UDP expiré ({_adresse_texte(session.adresse_udp)}, "
                              f"rien depuis {DUREE_ABONNEMENT:g} s)")
                session.adresse_udp = None

    def _publier(self, destinataires: Iterable[tuple]) -> None:
        """Construit et code l'état une fois, puis l'envoie à chaque destinataire ; jamais d'exception."""
        transport = self._transport_udp
        if transport is None or transport.is_closing():
            return
        s = self.statistiques
        try:
            debut = time.perf_counter()
            instantane = self._instantane            # lecture atomique de la référence
            boucle = self.boucle
            message = message_etat(self.exercice, instantane, boucle.en_pause, boucle.acceleration,
                                   boucle.stats.retard)
            donnees = encoder_datagramme(message)
            duree = time.perf_counter() - debut
            s.etats += 1
            s.duree_etat_moyenne += (duree - s.duree_etat_moyenne) / s.etats
            s.duree_etat_max = max(s.duree_etat_max, duree)
            s.taille_etat_max = max(s.taille_etat_max, len(donnees))
            for adresse in destinataires:
                if transport.get_write_buffer_size() > TAMPON_UDP_MAX:
                    s.etats_sautes += 1
                    continue
                transport.sendto(donnees, adresse)
                s.datagrammes += 1
        except Exception as panne:      # la publication ne s'arrête jamais sur une panne : elle la signale
            self._signaler_panne_publication(panne)

    def _signaler_panne_publication(self, panne: Exception) -> None:
        """Journalise une panne de publication, une seule fois tant que le même motif se répète."""
        texte = f"{panne.__class__.__name__} : {panne}"
        if texte != self._derniere_erreur_publication:
            self._derniere_erreur_publication = texte
            self._journal(f"publication des états impossible : {_abreger(texte)}")

    # --- Prédiction de manœuvre --------------------------------------------------------------------------------
    def _destinataires(self) -> set[tuple]:
        """Adresses des abonnements UDP vivants."""
        return {session.adresse_udp for session in self._sessions.values() if session.adresse_udp is not None}

    def _ordres_prediction(self, instantane: Instantane) -> dict[str, float]:
        """Ordres du navire joué à tenir constants : ceux de l'instantané, recouverts des ordres acceptés (appliqués
        ou encore en attente dans la boucle physique)."""
        commandes = instantane.commandes.get(self.exercice.navire_joue, Commandes())
        return {**commandes.ordres, **self._ordres_acceptes}

    async def _predire_en_continu(self) -> None:
        """Tâche de la prédiction : calculs à la demande et périodiques, un seul à la fois, publication et renvois."""
        boucle_asyncio = asyncio.get_running_loop()
        predicteur = self._predicteur
        if predicteur is None or predicteur.pret is None:
            return
        try:
            processus, initialisation = await asyncio.wrap_future(predicteur.pret)
        except Exception as panne:            # ouvrier mort au démarrage, initialiseur en erreur
            self._couper_prediction(panne)
            return
        self._journal(f"prédiction : ouvrier prêt (processus {processus}, modèle chargé en {initialisation:.2f} s)")
        # Horloge à partir de laquelle un calcul peut partir : après le repos plein (permis), ou après le repos court
        # (permis_court) pour un changement d'ordres, si le calcul qui vient de finir n'est pas lui-même parti sur un
        # repos court (court_admis).
        permis = permis_court = boucle_asyncio.time()
        court_admis = True
        while True:
            maintenant = boucle_asyncio.time()
            if self._prediction is not None and maintenant - self._envoi_prediction >= PERIODE_PREDICTION:
                self._envoyer_prediction(self._destinataires(), a_tous=True)
            instantane = self._instantane      # lecture atomique de la référence
            ordres_changes = self._prediction_demandee
            due = (ordres_changes or self._heure_prediction is None
                   or instantane.heure - self._heure_prediction >= PERIODE_PREDICTION)
            limite = permis_court if ordres_changes and court_admis else permis
            if due and maintenant >= limite:
                self._prediction_demandee = False
                try:
                    await self._calculer_prediction(predicteur, instantane)
                except Exception as panne:     # ouvrier mort (BrokenProcessPool), exception dans l'ouvrier
                    self._couper_prediction(panne)
                    return
                fin = boucle_asyncio.time()
                court_admis = maintenant >= permis           # parti sur un repos plein : le suivant peut être court
                permis_court = fin + REPOS_PREDICTION_MIN
                permis = fin + max(REPOS_PREDICTION_MIN, RAPPORT_REPOS_PREDICTION * (fin - maintenant))
                continue
            echeance = maintenant + SCRUTATION_PREDICTION      # heure de simulation scrutée
            if due:
                echeance = min(echeance, limite)
            if self._prediction is not None:
                echeance = min(echeance, self._envoi_prediction + PERIODE_PREDICTION)
            try:
                await asyncio.wait_for(self._reveil_prediction.wait(), max(echeance - maintenant, 0.0))
            except TimeoutError:
                pass
            self._reveil_prediction.clear()

    async def _calculer_prediction(self, predicteur: Predicteur, instantane: Instantane) -> None:
        """Une prédiction depuis l'instantané, puis sa publication ; absente (calcul divergent) : rien n'est envoyé."""
        nom = self.exercice.navire_joue
        self._heure_prediction = instantane.heure
        resultat: ResultatPrediction = await predicteur.demander(
            instantane.etats[nom], self._ordres_prediction(instantane), instantane.numero_pas,
            self._environnement_accepte)
        s = self.statistiques
        s.predictions += 1
        s.duree_prediction_moyenne += (resultat.duree - s.duree_prediction_moyenne) / s.predictions
        s.duree_prediction_max = max(s.duree_prediction_max, resultat.duree)
        s.cpu_prediction = resultat.cpu
        donnees, motif = None, "calcul divergent"
        if resultat.points is not None:
            message = message_prediction(self._numero_prediction + 1, instantane.numero_pas, instantane.heure, nom,
                                         predicteur.echantillon, resultat.points)
            try:
                donnees = encoder_datagramme(message)
            except ErreurProtocole as panne:     # positions démesurées, au-delà du pire cas prévu
                motif = str(panne)
        if donnees is None:
            s.predictions_absentes += 1
            self._prediction = None
            if not self._prediction_absente:
                self._prediction_absente = True
                self._journal(f"prédiction absente : {_abreger(motif)} (rien n'est envoyé tant que cela dure)")
            return
        if self._prediction_absente:
            self._prediction_absente = False
            self._journal("prédiction rétablie")
        self._numero_prediction += 1
        self._prediction = donnees
        s.taille_prediction_max = max(s.taille_prediction_max, len(donnees))
        self._envoyer_prediction(self._destinataires(), a_tous=True)

    def _envoyer_prediction(self, destinataires: Iterable[tuple], a_tous: bool = False) -> None:
        """Envoie la dernière prédiction ; a_tous : envoi à tous les abonnés, qui fait courir le délai de renvoi."""
        donnees, transport = self._prediction, self._transport_udp
        if donnees is None or transport is None or transport.is_closing():
            return
        if a_tous and self._boucle_asyncio is not None:
            self._envoi_prediction = self._boucle_asyncio.time()
        for adresse in destinataires:
            if transport.get_write_buffer_size() > TAMPON_UDP_MAX:
                continue                       # tampon plein : renvoyée au plus tard dans PERIODE_PREDICTION s
            transport.sendto(donnees, adresse)
            self.statistiques.datagrammes_prediction += 1

    def _couper_prediction(self, panne: BaseException) -> None:
        """Panne de l'ouvrier : journalisée une fois, prédiction coupée, ouvrier arrêté ; le service continue."""
        predicteur, self._predicteur = self._predicteur, None
        self._prediction = None
        if predicteur is None:
            return
        self.statistiques.pannes_prediction += 1
        texte = f"{panne.__class__.__name__} : {panne}" if str(panne) else panne.__class__.__name__
        self._journal(f"prédiction coupée, panne de l'ouvrier ({_abreger(texte)}) ; le service continue sans "
                      "prédiction")
        self._arret_ouvrier = asyncio.get_running_loop().run_in_executor(None, predicteur.arreter)


class _ProtocoleAbonnements(asyncio.DatagramProtocol):
    """Socket UDP du serveur : reçoit les abonnements, émet les états."""

    def __init__(self, serveur: ServeurReseau) -> None:
        self._serveur = serveur

    def datagram_received(self, data: bytes, addr: tuple) -> None:
        self._serveur._recevoir_abonnement(data, addr)

    def error_received(self, exc: Exception) -> None:
        # Par exemple ICMP « port injoignable » d'un abonné parti, que Windows rend à la lecture suivante (boucle
        # Selector du point d'entrée ; la boucle Proactor l'ignore). L'expiration de l'abonnement suffit ; la socket
        # continue de recevoir.
        self._serveur.statistiques.erreurs_udp += 1


# --- Aides ----------------------------------------------------------------------------------------------
async def _adresse_ecoute(boucle_asyncio: asyncio.AbstractEventLoop, ecoute: str) -> str:
    """Adresse numérique unique où écouter : la première IPv4 du nom, sinon sa première adresse.

    Un nom qui donne plusieurs adresses (« localhost » : ::1 et 127.0.0.1) ouvrirait sinon une socket TCP par
    adresse, à des ports différents en port éphémère (la ligne PRET n'en annoncerait qu'un), et la socket UDP sur
    la seule première. IPv4 d'abord : Phileas résout les noms en IPv4. OSError (socket.gaierror) pour un nom inconnu.
    """
    infos = await boucle_asyncio.getaddrinfo(ecoute, None, type=socket.SOCK_DGRAM, flags=socket.AI_PASSIVE)
    if not infos:
        raise OSError(f"adresse d'écoute « {ecoute} » sans adresse IP")
    ipv4 = [info for info in infos if info[0] == socket.AF_INET]
    return str((ipv4 or infos)[0][4][0])


def _lire_id(message: Mapping[str, Any]) -> int | None:
    """« id » d'un message client : absent ou null → None ; présent, il doit être un entier de 0 à 2⁵³ − 1."""
    if message.get("id") is None:
        return None
    id_message = lire_id(message)
    if id_message is None or id_message > ID_MAX:
        raise ErreurProtocole(f"« id » doit être un entier de 0 à {ID_MAX}")
    return id_message


async def _vider(lecteur: asyncio.StreamReader) -> None:
    """Lit et jette tout jusqu'à la fermeture par le client."""
    while await lecteur.read(TAILLE_MAX_LIGNE):
        pass


def _abreger(texte: str, longueur: int | None = None) -> str:
    """Texte qui peut citer ce qu'envoie le client, prêt pour le journal ou pour un message : caractères de commande
    échappés, puis borné à `longueur` caractères (LONGUEUR_MAX_MESSAGE par défaut)."""
    longueur = LONGUEUR_MAX_MESSAGE if longueur is None else longueur
    texte = texte.translate(_ECHAPPEMENTS)
    return texte if len(texte) <= longueur else texte[:longueur - 1] + "…"


def _decrire_environnement(reglages: ReglagesEnvironnement) -> str:
    """Réglages pour le journal, en affichage marin : nœuds et degrés vrais (vent : d'où il vient ; courant : vers où
    il porte)."""
    def degres(direction: float) -> int:
        return round(math.degrees(direction)) % 360

    return (f"vent {reglages.vent_vitesse / NOEUD:.1f} nœuds du {degres(reglages.vent_direction):03d}°, "
            f"courant {reglages.courant_vitesse / NOEUD:.1f} nœuds au {degres(reglages.courant_direction):03d}°")


def _adresse_texte(adresse: Any) -> str:
    if isinstance(adresse, tuple) and len(adresse) >= 2:
        return f"{adresse[0]}:{adresse[1]}"
    return str(adresse)

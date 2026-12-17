# ETDEL © 2026 — serveur réseau : sessions TCP, rôles, abonnements UDP et publication des états (protocole v1)
"""Serveur réseau de Pytheas : sert un exercice à ses clients selon le protocole.

Les messages, leurs champs, leurs unités et le déroulement d'une session sont spécifiés dans
`pytheas/commun/PROTOCOLE_RESEAU.md` (mise en œuvre Python : `pytheas.commun.protocole`) ; ce module n'en est que la
mise en œuvre côté serveur. Python calcule, les clients affichent : tout passe par le réseau, même sur un seul PC
(§ 3).

Threads (§ 4.8)
---------------
- Boucle physique : son propre thread (`BouclePhysique`), que le réseau ne retient jamais. Elle ne parle à ce
  module que par `rappel_apres_pas`, qui remplace la référence du dernier instantané (affectation atomique) : ni
  verrou, ni file, ni réveil de la boucle asyncio. Aux pas qui précèdent l'échéance de publication (FENETRE_MESURES),
  ce rappel y joint les mesures des capteurs (`flux.instantane_mesure`) : asyncio ne calcule aucune mesure.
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
DELAI_PRESENTATION secondes, sinon refus et fermeture. Le rôle annoncé est journalisé ; il fixe les droits de la
session (« Rôles », plus bas). Les messages d'un client sont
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
l'état publie les valeurs effectives. Chaque réglage accepté est journalisé (nœuds et degrés vrais, la cible).
Marée d'un monde (`maree` du message) : coefficient, port et heure UTC de la PM convertis en réglages du scénario et
fournisseur neuf construit ici (`environnement.maree_monde.reglage_instructeur`) ; refus avec motif (port inconnu,
marée fixe, cours d'eau trop espacés) : rien du message n'est appliqué ; courbes `marees` renvoyées au changement.

UDP
---
Un abonnement par session : adresse source du dernier datagramme « abonnement » qui porte le jeton de la
session ; sans renouvellement pendant DUREE_ABONNEMENT, il expire et la session est coupée (poste parti sans fermer) ;
il prend fin avec la session. Toutes les
`periode_etats` s d'horloge, le message « etat » est construit une fois à partir du dernier instantané, codé une
fois, puis envoyé à chaque abonné ; un nouvel abonné reçoit aussitôt l'état courant. Les envois UDP ne bloquent
jamais : si le tampon d'émission déborde, l'état est sauté plutôt que mis en file (un état périmé ne sert à rien).
Cadence : échéances absolues sur l'horloge de la boucle asyncio, sans dérive de la cadence moyenne ; sous Windows,
le réveil de la boucle suit la minuterie du système (≈ 15,6 ms), d'où une gigue de cet ordre.

Rôles (J6a, protocole 1 ; `pytheas.serveur.salle`) : une session est une **cabine** ou le **poste instructeur**.
- Le poste instructeur (17/11/2026 : sans clé, décision d'ETDEL ; le serveur n'est jamais exposé sur Internet, § 4.4)
  seul règle la simulation (pause, accélération), l'environnement, la préparation, le lancement et l'arrêt de l'exercice,
  la libération d'un navire figé et les scénarios ; 0.15.2 : le déplacement d'un navire (message deplacer,
  à tout moment, en pause ou non, § 10.2) ; il ne conduit aucun navire (ordres refusés).
- Une cabine conduit le navire qu'elle a choisi (bonjour.navire, ou message cabine), parmi ceux qu'a attribués
  l'instructeur ; sans choix, le premier navire attribué. Plusieurs fenêtres peuvent suivre le même navire ; seules
  les fenêtres de conduite (FENETRES_CONDUITE, § 11.8) donnent des ordres, pour les groupes d'organes qu'elles
  tiennent, appliqués dans l'ordre d'arrivée (le dernier reçu l'emporte, commande par commande) ; les autres
  affichent seulement (ordres refusés). Une fenêtre tout-en-un suit seule son navire : refusée (bonjour : refus ;
  message cabine : erreur) si une autre fenêtre le suit déjà, et toute autre fenêtre est refusée sur un navire que
  suit une tout-en-un. Ses messages d'instructeur sont refusés (erreur « réservé au poste instructeur »), ses ordres
  aussi quand l'exercice est en préparation, pour un autre navire que le sien, ou pour un navire figé.
- 0.13.2 : un seul poste instructeur connecté à la fois (un second est refusé tant que le premier est connecté) ; le
  message arret_serveur du poste instructeur demande l'arrêt du serveur
  (`demande_arret`, posé par le point d'entrée).
- Message salle (état de l'exercice, préparation, cabines, bibliothèque ; réduit, pour une fenêtre de cabine, à ce
  que son poste connaît : `_salle_cabine`, § 11.10) envoyé à chaque session à l'ouverture, puis à
  toutes à chaque changement (préparation, lancement, arrêt, choix d'un navire par une cabine, départ d'une cabine) ;
  quand la préparation change, zone et navires sont renvoyés avant lui.
Les commandes de l'instructeur qui reconstruisent l'exercice (préparation, scénario, lancement, arrêt) passent une à
une (verrou asyncio) et s'exécutent hors de la boucle asyncio (`asyncio.to_thread`) : l'exercice complet de l'E-Flexer
prend plusieurs secondes à construire, pendant lesquelles le réseau et la publication continuent.

Onglets du conning (J7, 0.14.0) : une fenêtre de cabine peut regrouper plusieurs rôles d'onglets (« fe700,feux » :
`protocole.roles_fenetre` ; un regroupement qui contient un autre rôle est refusé, `protocole.motif_fenetre`). Droits
par organe (`protocole.fenetre_admise`, § 11.8) : ordres de conduite des fenêtres de conduite (FENETRES_CONDUITE) ;
feux de navigation (message feux) des fenêtres tout-en-un, conning et feux ; signaux sonores (message signal) des
fenêtres tout-en-un, conning et signaux ; point de vue de la vue extérieure (message vue) des fenêtres tout-en-un,
conning et vue ; refus explicites (erreur). Feux : noms vérifiés (`commandes.noms_feux`), valeurs ramenées à 0 ou 1,
déposés dans le monde (`Monde.regler_feux` : appliqués au début du pas suivant, journalisés, rejoués), accusés
(`accuse.feux`), exercice en cours seulement. Signal : action et motif vérifiés (ACTIONS_SIGNAL, MOTIF_SIGNAL_MAX,
DUREE_SIGNAL_MAX), relayé aussitôt à toutes les fenêtres de cabine (message son : position du navire au dernier
instantané, fréquence et portée de son sifflet, heure de simulation), noté dans le monde (`Monde.noter_cabine`,
journalisé au pas suivant), exercice en cours seulement ; un sifflet tenu dont la fenêtre se ferme est coupé (son
« fin »). Vue : poste vérifié (POSTES_VUE), azimut ramené dans [0, 2π[, site borné à ±π/2, champ borné à [CHAMP_MIN,
CHAMP_MAX] ; relayée aussitôt (même message, id null) aux autres fenêtres du même navire, notée dans le monde en cours
d'exercice ; le dernier ordre de vue reçu l'emporte (le clavier et la souris d'une vue 3D restent utilisables).

Marques de jour et pilote automatique (0.15.1) : message marques (fenêtres tout-en-un, conning et feux : lettres de
haut en bas vérifiées par le protocole, déposées dans le monde par `Monde.regler_marques`, appliquées au début du pas
suivant, journalisées, rejouées, publiées dans l'état ; accusé `marques`) ; message pilote (fenêtres tout-en-un,
conning et NAVIPILOT, FENETRES_PILOTE : réglages bornés par `pilote.borner_reglage`, déposés par `Monde.regler_pilote`,
journalisés, rejoués ; accusé `pilote` : état prévu après le réglage) ; exercice en cours et navire non figé
seulement. État du pilote : message etat_pilote (état public complet, `pilote.etat_public`) envoyé aux fenêtres du
navire à l'embarquement (bienvenue, message cabine) s'il a déjà été réglé, puis à chaque changement relevé à la publication des états
(réglage appliqué, reprise en manuel par un ordre de barre, fin d'un virage, alarme d'écart de cap). Météo visuelle :
nuages et pluie du message environnement, bornés à [0, 1] (`protocole.borner_environnement`), rampe de 60 s comme la
visibilité, journalisés.

Acquittement des alarmes (0.15.2, ETDEL : « l'alarme acquittée sur une fenêtre devrait l'être sur toutes les fenêtres
et stopper le buzzer ; là il faut stopper le buzzer dans chaque fenêtre ») : message acquitter (navire, alarme « genre:nom »,
`protocole.lire_code_alarme`) d'une fenêtre de cabine du navire qui affiche cette alarme (`protocole.fenetres_alarme` :
tout-en-un et conning pour les alarmes de conduite, plus le FE-700 pour « sondeur:seuil », le NAVIPILOT
pour « pilote:ecart_cap »), exercice en cours (en pause aussi) ; noté aussitôt dans le monde (`Monde.acquitter` : pas
en cours, journalisé, rejoué) ; accusé simple ; puis message etat_acquittements (toutes les alarmes acquittées du navire
et le pas de leur dernier acquittement) envoyé aussitôt à toutes les fenêtres du navire, et à chaque fenêtre qui
embarque sur un navire qui en a. Le serveur ne juge pas de la présence de l'alarme : la fenêtre tient une alarme pour
acquittée si son acquittement n'est pas antérieur au début de l'occurrence qu'elle voit.

Accès des cabines (0.15.1, demande d'ETDEL) : à l'ouverture des sockets, le serveur établit ses adresses de réseau
local (`pytheas.serveur.adresses` : IPv4 hors boucle et liaison locales, la principale d'abord ; aucune en écoute
locale), les écrit dans son journal (« Cabines : 192.168.1.10 — port 47300 ») et les publie au poste instructeur
seulement, dans son bienvenue (`reseau` : adresses, port TCP, écoute locale).

J9a (0.16.0) :
- Deux flux (idée d'ETDEL) : chaque session reçoit le flux de son rôle (`pytheas.serveur.flux`) : etat (vérité) au
  poste instructeur et à la tout-en-un (outil d'essai) ; monde aux fenêtres de vue (vue3d, vue_conning) ;
  instruments (navire de la cabine, sans mesure) et NMEA (IEC 61162-450 : mesures des instruments en service, AIS)
  aux autres fenêtres de cabine (et à vue_conning). Sortie NMEA de chaque cabine vers son adresse (OpenCPN), selon
  [nmea] de config_locale.toml (`flux.SortieNmea`). Octets envoyés comptés par flux (statistiques).
- Identité des fenêtres (bonjour.poste : PC, bonjour.numero : rang sur ce PC ; bienvenue.fenetre_id), listées par
  cabine et par PC dans le message salle (fenetres).
- Poste aux commandes par groupe d'organes (machines, safrans, propulseurs ; `pytheas.serveur.poste_commande`,
  § 11.12) : vacant au départ, pris seulement par les boutons (message commande, champ groupe, d'une fenêtre de
  FENETRES_COMMANDE ; transfert direct) ; état publié à toutes les fenêtres du navire (message etat_commande) ;
  ordres d'un groupe que la fenêtre ne tient pas : erreur ; pilote : tous les safrans. Plusieurs fenêtres peuvent se
  partager un navire. Poste fermé, parti sans fermer (abonnement UDP expiré), passé à un autre navire ou à un rôle
  qui ne commande pas : ses groupes sont vacants, ordres gardés. La tout-en-un, exclusive, tient tout. Feux, signaux,
  instruments, afficheurs, AIS : depuis toute fenêtre admise. Journalisé (événement « commande »).
- Afficheurs (message afficheur : interrupteur d'un instrument du navire) et transpondeur AIS (message ais : en
  service, statut de navigation) de toute fenêtre de cabine du navire, exercice lancé ; notés aussitôt dans le monde.
- Déroulé en quatre temps : préparation (temps figé, cabines sans commande) ; « lancer » ouvre l'exercice en pause, temps
  pas encore déclenché (`salle.declenche` faux) : les cabines règlent instruments et commandes, qui prennent effet au
  premier pas, et les voient aussitôt (`avec_en_attente` : ordres déposés) ; « declencher » (ou une reprise de la
  simulation) déclenche le temps ; ensuite, pause et reprise pour débriefer.
- Heure d'éclairage (message eclairage de l'instructeur, à tout moment, en préparation aussi) : décalage sur l'heure
  de l'exercice, déposé dans le monde (`Monde.regler_eclairage`), publié aussitôt dans les flux et dans
  salle.eclairage.

J9b (0.17.0) :
- Écrans de cabine (`pytheas.serveur.cabines`) : une fenêtre de cabine s'annonce par le message ecran (PC, identifiant
  d'appareil, écran, résolution, taille, application) ; le serveur lui donne son identifiant stable et son grand
  numéro, puis son affectation (message affectation, à chaque changement) : non attribuée ou en mode configuration,
  la session ne suit aucun navire (fenêtre « ecran ») ; en mode simulation, le serveur la lie lui-même à la place
  (rôles de la place, navire attribué à sa cabine) et la fenêtre suit. Une fenêtre lancée avec son propre rôle
  (`libre`) n'est affectée qu'à la demande de l'instructeur (basculer, ou placée par lui). Le poste instructeur reçoit
  l'état des écrans et des cabines (message cabines) à son arrivée et à chaque changement (écran annoncé, parti,
  disposition, bascule, attributions des navires) ; son configurateur dispose les places, bascule les écrans,
  identifie un écran (grand numéro qui clignote), enregistre, charge, exporte et importe les configurations.
- Vues liées (panoramique) : le point de vue publié par une vue liée (bonjour.vue_liee, ou écran de vue affecté en
  simulation) est relayé aussi aux autres vues liées du navire.
"""

from __future__ import annotations

import asyncio
import base64
import hashlib
import math
import secrets
import socket
import threading
import time
from datetime import timedelta
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, Callable, Iterable, Mapping

import pytheas
from pytheas.commun.bibliotheque import NOEUD, releve_bibliotheque
from pytheas.commun.protocole import (
    ACCUSE, ACTION_ARRETER, ACTION_CHARGER, ACTION_ENREGISTRER, ACTION_LANCER, ACTIONS_EXERCICE, ACTIONS_SCENARIO,
    ARRET_SERVEUR, AU_REVOIR, BIENVENUE, BONJOUR, CABINE, DUREE_ABONNEMENT, ENVIRONNEMENT, ERREUR, EXERCICE,
    PERIODE_ABONNEMENT,
    EXERCICE_EN_COURS, FENETRE_TOUT_EN_UN, FENETRES_CONDUITE, FIN, LIBERER, ORDRES, PERIODE_ETATS, PORT_TCP_DEFAUT, PORT_UDP_DEFAUT, PREPARATION, PROTOCOLE, ROLE_CABINE,
    ROLE_INSTRUCTEUR, ROLES, SALLE, SCENARIO, SIMULATION, TAILLE_MAX_DATAGRAMME, TAILLE_MAX_LIGNE, TYPES_INSTRUCTEUR,
    ACTION_DEBUT, ACTION_FIN, ACTION_MOTIF, ACTIONS_SIGNAL, CHAMP_MAX, RECUL_VUE_MAX, CHAMP_MIN, DUREE_SIGNAL_MAX, FENETRES_FEUX,
    FENETRE_VUE3D, FENETRES_SIGNAUX, FENETRES_VUE, FEUX, MOTIF_SIGNAL_MAX, POSTES_VUE, SIGNAL, SON, VUE,
    CHAMPS_PILOTE, ETAT_PILOTE, FENETRES_MARQUES, FENETRES_PILOTE, MARQUES, PILOTE, lire_meteo,
    DEPLACER, EXERCICE_PREPARATION, PNJ, ROUTE, ACTION_AJOUTER, COMMANDE_CHOIX_PROPULSEURS, ACQUITTER, ACQUITTEMENTS_MAX, ETAT_ACQUITTEMENTS,
    fenetres_alarme,
    ACTION_DECLENCHER, AFFICHEUR, AIS, COMMANDE, ECLAIRAGE, FENETRES_RADAR, REGLAGES_RADAR, FENETRES_COMMANDE, FENETRES_MONDE, FENETRES_VERITE,
    AFFICHEURS, STATUT_AIS_MAX, TRANSITION_ECLAIRAGE_MAX, lire_voyage_ais,
    COMMANDE_BARRE, ETAT_COMMANDE, GROUPE_SAFRANS,
    ACTIONS_CONFIGURATEUR, CONFIGURATEUR, ECRAN, FENETRE_ECRAN, MODE_CONFIGURATION, MODE_SIMULATION,
    FICHIER, FICHIER_MORCEAU, TAILLE_MORCEAU,
    LONGUEUR_COPIE, PERIODE_EFFORTS, ACTION_SUPPRIMER, ACTION_RETIRER, ACTION_LIVREE,
    PERIODE_CHAMPS, PERIODE_MAREES, ZONES, lire_maree, lire_portes_forcees, lire_rafales, lire_zones, message_zone_environnement,
    zones_retenues,
    ErreurProtocole, angle_0_2pi, borner_environnement, decoder, encoder_datagramme, encoder_ligne, erreur, est_nombre,
    fenetre_admise, lire_abonnement, lire_bonjour_complet, lire_client, lire_environnement, lire_id, lire_ordres,
    lire_simulation, message_reglages, motif_fenetre, refus, roles_fenetre,
)
from pytheas.commun.types import ReglagesEnvironnement
from pytheas.serveur import poste_commande
from pytheas.serveur.poste_commande import PosteCommande
from pytheas.serveur.adresses import acces_cabines, ecoute_locale, texte_cabines
from pytheas.serveur.boucle import ACCELERATION_MAX, BouclePhysique
from pytheas.serveur.cabines import (LONGUEUR_NOM_POSTE, Cabines, _texte_sur, application_des_roles,
                                      type_navire_modele)
from pytheas.serveur.commandes import (
    borner_ordres, commandes_navire, longueur_navire, message_navires, mode_requis_propulseurs, noms_feux,
    propulseurs_alimentables,
)
from pytheas.commun.soleil import lire_date
from pytheas.serveur.feux_navire import sifflet_navire
from pytheas.serveur.flux import (
    FLUX_ETAT, FLUX_INSTRUMENTS, FLUX_MONDE, FLUX_NMEA, ConfigNmea, Flux, SortieNmea, declarer_unites_principales,
    instantane_mesure,
)
from pytheas.serveur.monde import Monde
from pytheas.serveur.environnement.maree_monde import reglage_instructeur
from pytheas.serveur.publication_champs import message_champs, message_efforts, message_marees
from pytheas.serveur.pilote import (
    borner_reglage, etat_public, pilote_initial, regler as regler_pilote, source_retenue,
)
from pytheas.serveur.publication import Instantane, instantane_initial, prendre_instantane
from pytheas.serveur.salle import (
    ErreurPreparation, Salle, bibliotheque_salle, lire_preparation, preparation_publiee,
)

if TYPE_CHECKING:
    from pytheas.serveur.scenario.exercice import Exercice

NOM_SERVEUR = "pytheas"

# Délais d'horloge (choix d'exploitation, pas des grandeurs du protocole).
DELAI_PRESENTATION = 10.0   # s entre la connexion et le bonjour ; un client conforme l'envoie aussitôt connecté
DELAI_ECRITURE = 5.0        # s pour qu'un client lise ce qui lui est envoyé en TCP, sinon il est abandonné
DELAI_FERMETURE = 1.0       # s accordées au client pour lire le dernier message et fermer de son côté
DELAI_ARRET = 2.0           # s d'attente des clients après « fin », à l'arrêt du serveur
DELAI_REPRISE = 1.5 * PERIODE_ABONNEMENT   # s ; vivante : renouvelle toutes les 1 s (gigue) ; morte : revient après 2 s
TAMPON_UDP_MAX = 65536      # octets en attente d'émission UDP au-delà desquels un état est sauté
LONGUEUR_MAX_MESSAGE = 300  # caractères d'un texte d'erreur ou de refus (il peut citer ce que le client a envoyé)
LONGUEUR_MAX_NOM = 40       # caractères d'un nom de client, de rôle ou de version recopié dans le journal
ERREURS_JOURNALISEES = 10   # erreurs journalisées par session : un client déréglé ne noie pas le journal
APPAREILS_HORS_EXCLUSIVITE = {"ecdis", "radar"}   # fenêtres admises à côté d'une tout-en-un (ETDEL, 15/11/2026)
ID_MAX = 2**53 - 1         # « id » : entier que Godot relit exactement (il lit tous les nombres JSON en flottant)
# Connexions TCP servies en même temps ; les suivantes sont coupées aussitôt. La boucle Selector ne suit pas plus de
# 512 sockets sous Windows (select) : au-delà, elle s'arrêterait sur une erreur, et le serveur avec elle.
CONNEXIONS_MAX = 64
# 0.15.2 : modes de la machine en clair, pour le refus d'une mise en service des propulseurs hors du mode requis.
_MODES_LISIBLES = {"manoeuvre": "manœuvre", "combine": "combiné"}
# Actions du configurateur qui changent la disposition des cabines : places, rôles, mode de leurs écrans (§ 11.11).
_ACTIONS_DISPOSITION = ("disposer", "charger", "basculer", "renommer_cabine", "supprimer_cabine")


# Caractères de commande (C0, DEL, C1) d'un texte venu d'un client, échappés avant d'entrer dans le journal : un nom
# de client ou un type de message ne peut ni couper une ligne du journal ni en forger une (la ligne PRET, que le
# lanceur cherche dans la sortie du serveur).
_ECHAPPEMENTS = {code: f"\\x{code:02x}" for code in (*range(0x20), *range(0x7F, 0xA0))}
# Pas d'horloge avant l'échéance de publication à partir desquels le thread physique joint les mesures des capteurs à
# l'instantané : le dernier pas avant l'échéance en porte, sans calcul à chaque pas (choix de mise en œuvre).
FENETRE_MESURES = 1.5
PERIODE_BIBLIOTHEQUE = 2.0       # s entre deux regards sur les dossiers des zones, des navires et des scénarios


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


@dataclass(eq=False)
class _Session:
    """Une session TCP ouverte (après bienvenue) et son abonnement UDP éventuel."""

    numero: int                     # numéro de connexion, pour le journal
    jeton: str                      # 32 caractères hexadécimaux, secret partagé avec le client
    pair: str                       # adresse TCP du client
    ecrivain: asyncio.StreamWriter
    client: str
    role: str
    fenetre: str = ""                  # J6a : rôle de la fenêtre d'une cabine (informatif)
    navire: str = ""                   # J6a : navire conduit par la cabine ; "" : aucun
    navire_demande: str | None = None  # J6a : navire demandé au bonjour (None : le premier attribué)
    adresse_udp: tuple | None = None   # adresse source du dernier abonnement ; None : pas d'abonnement vivant
    renouvellement: float = 0.0        # horloge asyncio du dernier abonnement reçu
    recu: float = 0.0                  # 27/11/2026 : horloge asyncio du dernier message reçu (TCP ou abonnement)
    terminee: bool = False             # « fin » envoyé : la session ne répond plus
    erreurs: int = 0                   # messages « erreur » envoyés à ce client
    sifflet_tenu: bool = False         # J7 : sifflet tenu (signal « debut » sans « fin ») : coupé à la fermeture
    poste: str = ""                    # 0.16.0 : PC qui porte la fenêtre (bonjour.poste)
    numero_fenetre: int = 1            # 0.16.0 : rang de la fenêtre sur ce PC (bonjour.numero)
    vue_liee: bool = False             # 0.17.0 : vue panoramique liée (bonjour.vue_liee)
    champs: bool = False               # J12 : champs et courbes de marée demandés (bonjour.champs)
    annonce: dict | None = None        # 16/12/2026 : dernier message ecran traité
    vue_publiee: str = ""              # 16/12/2026 : navire dont cette vue liée a déjà publié (ou reçu) le point de vue
    ecran_ident: str = ""              # 0.17.0 : écran annoncé (message ecran) ; "" : aucun
    ecran_libre: bool = True           # 0.17.0 : fenêtre à rôle propre, affectée seulement à la demande de l'instructeur
    affectation: dict | None = None    # 0.17.0 : dernière affectation envoyée (sans « clignoter »)
    radar: Any = None                  # J20 : ServeurRadar de la fenêtre radar (créé à la première émission), ou None
    reglages_radar: Any = None         # J20 : réglages reçus (Reglages), gardés en veille et appliqués au démarrage

    @property
    def fenetre_id(self) -> str:
        """0.16.0 : identifiant de la fenêtre (bienvenue.fenetre_id, etat_commande.groupes, salle.fenetres)."""
        return f"f{self.numero}"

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
                 periode_etats: float = PERIODE_ETATS, journal: Callable[[str], None] = print, *,
                 salle: Salle | None = None, nmea: ConfigNmea | None = None, labo: bool = False, dossier_cabines: Any = None) -> None:
        """À construire avant le démarrage de la boucle physique : l'état initial est lu directement dans le monde.

        Les messages « zone » et « navires », qui ne changent pas, sont codés ici une fois pour toutes :
        ErreurProtocole si l'un d'eux dépasse TAILLE_MAX_LIGNE.
        """
        if not (est_nombre(periode_etats) and periode_etats > 0.0):
            raise ValueError(f"période de publication des états invalide : {periode_etats!r}")
        self.exercice = exercice
        self.boucle = boucle
        self.periode_etats = float(periode_etats)
        self.statistiques = StatistiquesReseau()
        self._ecoute = ecoute
        self._port_tcp_demande = port_tcp
        self._port_udp_demande = port_udp
        self._journal = journal
        self._instantane: Instantane = instantane_initial(exercice.monde)
        # 0.15.2 : numéro de l'exercice servi (champ « exercice » de l'état), augmenté à chaque installation (préparation
        # changée, lancement, arrêt) : le pas y repart de 0, et un client sait qu'il ne s'agit pas d'états déréglés.
        self.numero_exercice = 0
        # J12 : échéance du prochain message champs (horloge asyncio) ; courbes de marée envoyées (exercice, tranche
        # de PERIODE_MAREES s) et à quels postes.
        self._prochains_champs = 0.0
        self._prochains_efforts = 0.0              # 0.31.0 : message efforts (mode labo) et pas du dernier envoyé
        self._pas_efforts = -1
        self._cle_marees: tuple | None = None
        # 0.31.0 : dernier regard relayé de chaque navire (message vue complet), envoyé au poste instructeur qui arrive.
        self._regards: dict[str, dict[str, Any]] = {}
        self._marees_envoyees: set = set()
        # Derniers réglages d'environnement acceptés (cibles, appliquées ou en attente) : ceux du scénario au départ.
        # L'instantané publie, lui, l'environnement effectif (rampe en cours comprise).
        self._environnement_accepte: ReglagesEnvironnement = exercice.monde.reglages_retenus()
        self._lignes_description = (encoder_ligne(exercice.zone.message_zone())
                                    + encoder_ligne(message_navires(exercice)))
        # 0.26.0 : à la prochaine diffusion avec description, seul `navires` part (trafic changé en direct, zone inchangée :
        # les postes ouverts ne refont pas leur décor) ; vide : description entière.
        self._navires_seuls = b""
        self._serveur_tcp: asyncio.Server | None = None
        self._transport_udp: asyncio.DatagramTransport | None = None
        self._boucle_asyncio: asyncio.AbstractEventLoop | None = None
        self._ports: tuple[int, int] | None = None
        self._sessions: dict[str, _Session] = {}
        self._taches_clients: set[asyncio.Task] = set()
        self._tache_publication: asyncio.Task | None = None
        self._tache_bibliotheque: asyncio.Task | None = None
        self._connexions = 0
        self._dernier_examen = 0.0          # horloge asyncio du dernier examen des abonnements (`_expirer`)
        self._arrete = False
        self._derniere_erreur_publication = ""
        # J6a : direction de l'exercice.
        self.salle = salle if salle is not None else Salle.depuis_exercice(exercice, boucle, journal=journal)
        self.salle.installations.append(self.installer)
        self.salle.rappels_apres_pas.append(self.rappel_apres_pas)
        self.salle.lire_instantane = lambda: self._instantane
        self._verrou_direction: asyncio.Lock | None = None
        self._bibliotheque: dict | None = None
        # 0.13.2 : appelé (dans la boucle asyncio, après l'accusé) quand le poste instructeur demande l'arrêt du
        # serveur, avec le motif ; None : demande refusée (serveur sans point d'entrée qui sache s'arrêter).
        self.demande_arret: Callable[[str], None] | None = None
        # 0.15.1 : dernier état public du pilote envoyé pour chaque navire (etat_pilote à chaque changement).
        self._pilotes_publies: dict[str, dict[str, Any]] = {}
        # 0.15.1 (demande d'ETDEL) : accès des cabines (adresses de réseau local, port TCP, écoute locale), établi à
        # l'ouverture des sockets et publié au poste instructeur (bienvenue.reseau) ; None avant.
        self.acces: dict[str, Any] | None = None
        # 0.16.0 (J9a) : flux par rôle (etat, monde, instruments, NMEA) et leurs compteurs d'octets ; poste aux
        # commandes de chaque navire (07/11/2026 : par groupe, identifiants de fenêtre ; navires attribués d'office, voir
        # `_assigner_commande`) ; ordres déposés depuis le dernier pas, montrés pendant la pause ; sortie NMEA des cabines
        # (None : aucune).
        self.flux = Flux()
        # Échéance de publication (time.perf_counter) que vise le calcul des mesures ; panne de ce calcul (thread
        # physique), signalée par la publication.
        self._echeance_mesures = 0.0
        self._panne_mesures: Exception | None = None
        self._commandes: dict[str, PosteCommande] = {}
        self._commandes_attribuees: set[str] = set()
        self._ordres_apercu: dict[str, dict[str, float]] = {}
        self.sortie_nmea: SortieNmea | None = SortieNmea(nmea) if nmea is not None and nmea.active else None
        # 0.16.0 : mode labo (`--labo`, essais et mise au point de la physique ; cahier des charges § 2, règle 4 : « le
        # mode labo et la station instructeur l'affichent toujours, signalée comme telle ») : toute fenêtre de cabine
        # reçoit la vérité (etat), comme jusqu'à la 0.15.2, au lieu des flux monde, instruments et NMEA.
        self.labo = bool(labo)
        # 0.17.0 (J9b) : écrans des cabines, dispositions et configurations (dossier None : rien n'est écrit).
        self.cabines = Cabines(dossier_cabines)
        self._clignoter: set[str] = set()
        self._arrets_radar: list[threading.Thread] = []   # J20 : radars en cours d'arrêt, attendus par `arreter`

    def installer(self, exercice: Exercice, boucle: Any) -> None:
        """J6a : nouvel exercice servi (préparation changée, lancement, arrêt) : description recodée, instantané initial
        et réglages d'environnement repris de son monde. Appelé par la salle, avant le démarrage de la boucle."""
        lignes = encoder_ligne(exercice.zone.message_zone()) + encoder_ligne(message_navires(exercice))
        self._zone_nom = exercice.zone.nom
        self.exercice = exercice
        self.boucle = boucle
        self._instantane = instantane_initial(exercice.monde)
        # Numéro augmenté après l'instantané (la publication lit le numéro d'abord) : jamais un état de l'exercice
        # précédent publié sous le nouveau numéro (au pire, un premier état du nouveau sous l'ancien, écarté).
        self.numero_exercice += 1
        self._environnement_accepte = exercice.monde.reglages_retenus()
        self._lignes_description = lignes
        self._navires_seuls = b""
        self._pilotes_publies = {}
        self.flux.reinitialiser()                  # 0.16.0 : compteurs NMEA et échéances AIS
        self._ordres_apercu = {}

    # --- Cycle de vie --------------------------------------------------------------------------------
    async def demarrer(self) -> None:
        """Ouvre TCP et UDP (port 0 : éphémère) et lance la publication des états ; ne démarre pas la boucle.

        OSError si un port ne peut pas être ouvert (déjà pris, adresse d'écoute inconnue) ; rien ne reste ouvert.
        TCP et UDP écoutent sur une seule et même adresse numérique (`_adresse_ecoute`).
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
        self._bibliotheque_connue = releve_bibliotheque()     # relevé avant la tâche : rien d'ajouté ensuite n'échappe
        self._tache_bibliotheque = asyncio.create_task(self._surveiller_bibliotheque(), name="bibliotheque")
        if self.sortie_nmea is not None:          # 0.16.0 : sortie NMEA des cabines
            try:
                self.sortie_nmea.ouvrir()
            except OSError as panne:
                self._journal(f"sortie NMEA des cabines impossible : {panne}")
                self.sortie_nmea = None
        nom = self._ecoute if self._ecoute == adresse else f"{self._ecoute} ({adresse})"
        self._journal(f"écoute sur {nom} : TCP {self.port_tcp}, UDP {self.port_udp} ; "
                      f"états toutes les {self.periode_etats:g} s")
        # 0.15.1 : adresses des cabines (nom du PC résolu hors de la boucle asyncio : il peut attendre le réseau).
        if ecoute_locale(self._ecoute) or ecoute_locale(adresse):
            self.acces = acces_cabines(self._ecoute, adresse, self.port_tcp)
        else:
            self.acces = await self._boucle_asyncio.run_in_executor(
                None, acces_cabines, self._ecoute, adresse, self.port_tcp)
        self._journal(texte_cabines(self.acces))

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
    def dernier_instantane(self) -> Instantane:
        """Dernier instantané pris par la boucle physique (avant le premier pas : l'instantané initial, ordres et
        réglages déposés comptés comme en cours). Lecture atomique de la référence, depuis tout thread ; l'instantané
        n'est jamais modifié."""
        return self._instantane

    @property
    def environnement_accepte(self) -> ReglagesEnvironnement:
        """Derniers réglages d'environnement acceptés (appliqués, ou en attente du pas suivant)."""
        return self._environnement_accepte

    @property
    def instructeur_connecte(self) -> bool:
        """0.13.2 : vrai si une session d'instructeur est ouverte."""
        return any(session.role == ROLE_INSTRUCTEUR and not session.terminee for session in self._sessions.values())

    def _ports_ouverts(self) -> tuple[int, int]:
        if self._ports is None:
            raise RuntimeError("serveur réseau non démarré")
        return self._ports

    def rappel_apres_pas(self, monde: Monde) -> None:
        """Thread physique, après chaque pas : publie le nouvel instantané par une simple affectation (0.15.2 : complété
        des libérations et des déplacements déposés pendant ce pas, `avec_en_attente`). 0.16.0 : les ordres déposés
        avant ce pas y sont appliqués : leur aperçu est oublié."""
        self._ordres_apercu = {}
        instantane = self.avec_en_attente(prendre_instantane(monde), monde)
        exercice, boucle = self.exercice, self.boucle
        if (exercice.monde is monde and time.perf_counter()
                >= self._echeance_mesures - FENETRE_MESURES * float(monde.dt) / boucle.acceleration):
            try:
                instantane = instantane_mesure(exercice, instantane)
            except Exception as panne:      # jamais d'exception dans la boucle physique : la publication la signale
                self._panne_mesures = panne
        self._instantane = instantane

    def avec_en_attente(self, instantane: Instantane, monde: Monde | None = None) -> Instantane:
        """0.15.2 : instantané complété des libérations et des déplacements déposés et pas encore appliqués
        (`Monde.apercu_en_attente`) : pendant la pause, les postes voient aussitôt le navire déplacé ou libéré, tel
        qu'il sera au pas suivant ; l'instantané lui-même s'il n'y en a pas."""
        monde = self.exercice.monde if monde is None else monde
        apercu = monde.apercu_en_attente(instantane.etats, instantane.commandes)
        etats, commandes = apercu if apercu is not None else (instantane.etats, instantane.commandes)
        environnement = instantane.environnement
        # 0.16.0 : ordres déposés pendant la pause (exercice lancé, temps pas encore déclenché, ou en pause) ; au pas
        # 0, environnement déposé (condition initiale, appliqué sans rampe au premier pas).
        if self._ordres_apercu:
            commandes = dict(commandes)
            for nom, ordres in self._ordres_apercu.items():
                if nom in commandes:
                    commandes[nom] = commandes[nom].avec(ordres)
        if instantane.numero_pas == 0 and getattr(monde, "sans_rampe_au_depart", False):
            environnement = monde.reglages_retenus()
        if apercu is None and not self._ordres_apercu and environnement is instantane.environnement:
            return instantane
        return Instantane(instantane.numero_pas, instantane.heure, etats, commandes, environnement)

    async def arreter(self, message: str = "arrêt du serveur") -> None:
        """Envoie « fin » à chaque client, ferme les sessions, puis les sockets. Sans effet la seconde fois."""
        if self._arrete:
            return
        self._arrete = True
        if self._tache_publication is not None:
            self._tache_publication.cancel()
            await asyncio.wait({self._tache_publication})
        if self._tache_bibliotheque is not None:
            self._tache_bibliotheque.cancel()
            await asyncio.wait({self._tache_bibliotheque})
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
        if self._arrets_radar:                  # J20 : bilans des radars écrits avant celui du serveur
            await asyncio.to_thread(lambda: [thread.join() for thread in self._arrets_radar])
        if self.sortie_nmea is not None:
            self.sortie_nmea.fermer()
        if self._transport_udp is not None:
            # abort plutôt que close : rien à vider (un état en vol est périmé), et la socket est libérée même si
            # un envoi est en cours (la boucle Proactor de Windows ne termine pas un close() dans ce cas).
            self._transport_udp.abort()
        if self._serveur_tcp is not None:
            try:
                await asyncio.wait_for(self._serveur_tcp.wait_closed(), DELAI_ARRET)
            except TimeoutError:
                pass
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
                session = self._ouvrir_session(numero, pair, ecrivain, presentation)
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
                if session.sifflet_tenu and not self._arrete:
                    self._couper_sifflet(session)        # J7 : sifflet tenu d'une fenêtre perdue
                self._liberer_commande(session)          # 0.16.0 : poste aux commandes fermé : commande vacante
                self._arreter_radar(session)             # J20 : fenêtre radar fermée
                if session.ecran_ident and not self._arrete:  # 0.17.0 : écran parti (absent au configurateur)
                    asyncio.get_running_loop().create_task(self._diffuser_cabines())
                if session.role == ROLE_CABINE and session.navire and not self._arrete:
                    asyncio.get_running_loop().create_task(self.diffuser_salle())   # une fenêtre de moins
            elif incident:
                self._journal(f"connexion {numero} ({pair}) fermée avant la session : {_abreger(motif)}")
            await self._fermer(lecteur, ecrivain, en_douceur)
            if tache is not None:
                self._taches_clients.discard(tache)

    async def _presenter(self, numero: int, pair: str, lecteur: asyncio.StreamReader,
                         ecrivain: asyncio.StreamWriter, tampon: bytearray) -> dict[str, Any] | None:
        """Bonjour conforme (forme canonique : client, version, role, navire, fenetre) d'un client admis dans
        son rôle ; sinon refus envoyé, et None."""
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
                bonjour = lire_bonjour_complet(message)
            except (ValueError, OverflowError) as panne:     # ErreurProtocole, nombres démesurés
                motif = str(panne)
            except RecursionError:                           # valeur trop imbriquée pour être parcourue
                motif = "message trop imbriqué"
            else:
                motif = self._motif_refus_role(bonjour)
                if not motif and not self._arrete:
                    return bonjour
                motif = motif or "serveur en cours d'arrêt"
        self.statistiques.refus += 1
        self._journal(f"connexion {numero} ({pair}) refusée : {_abreger(motif)}")
        await self._envoyer(ecrivain, encoder_ligne(refus(_abreger(motif))))
        return None

    def _motif_refus_role(self, bonjour: Mapping[str, Any]) -> str:
        """J6a : motif du refus d'un rôle (rôle inconnu, second poste instructeur), "" s'il est admis."""
        role = bonjour["role"]
        if role not in ROLES:
            return f"rôle « {_abreger(role, LONGUEUR_MAX_NOM)} » inconnu (rôles : {', '.join(ROLES)})"
        if role == ROLE_INSTRUCTEUR:
            if self.instructeur_connecte:
                return "un poste instructeur est déjà connecté à ce serveur : un seul à la fois"
            return ""
        # J7 : rôles regroupés en onglets (sondeur, feux, signaux, vue, conning) seulement.
        motif = motif_fenetre(bonjour["fenetre"])
        if motif:
            return motif
        # Cabine (0.13.2) : fenêtre tout-en-un exclusive sur son navire.
        _, motif = self._choisir_navire(bonjour["navire"], bonjour["fenetre"], None)
        return motif

    def _ouvrir_session(self, numero: int, pair: str, ecrivain: asyncio.StreamWriter,
                        bonjour: Mapping[str, Any]) -> _Session:
        """Crée et enregistre la session d'un client qui s'est présenté (J6a : rôle, navire, fenêtre)."""
        client, role, version = bonjour["client"], bonjour["role"], bonjour["version"]
        session = _Session(numero, secrets.token_hex(16), pair, ecrivain, client, role,
                           fenetre=bonjour["fenetre"] if role == ROLE_CABINE else "",
                           navire_demande=bonjour["navire"] if role == ROLE_CABINE else None,
                           poste=_abreger(bonjour.get("poste", ""), LONGUEUR_MAX_NOM),
                           numero_fenetre=int(bonjour.get("numero", 1)),
                           vue_liee=bool(bonjour.get("vue_liee", False)),
                           champs=bool(bonjour.get("champs", False)),
                           recu=asyncio.get_running_loop().time())
        if role == ROLE_CABINE:
            session.navire, _ = self._choisir_navire(session.navire_demande, session.fenetre, session)
            self._assigner_commande(session)
        # Enregistrée avant l'envoi de bienvenue : l'abonnement UDP du client peut arriver dès qu'il l'a lu.
        self._sessions[session.jeton] = session
        self.statistiques.sessions += 1
        navire = f", navire « {session.navire} »" if session.navire else ""
        fenetre = f", fenêtre {_abreger(session.fenetre, LONGUEUR_MAX_NOM)}" if session.fenetre else ""
        self._journal(f"{session.nom} ouverte : version {_abreger(version, LONGUEUR_MAX_NOM) or '?'}, "
                      f"rôle {_abreger(role, LONGUEUR_MAX_NOM) or '?'}{fenetre}{navire}, depuis {pair}")
        return session

    # --- Salle (J6a) ---------------------------------------------------------------------------------
    def _attribues(self) -> dict[str, str]:
        """Navires attribués à une cabine dans la préparation : nom → cabine, dans l'ordre de la préparation."""
        return {navire["nom"]: navire["cabine"] for navire in self.salle.preparation["navires"]
                if navire["cabine"] and not navire.get("motif")}

    def _motif_exclusivite(self, navire: str, fenetre: str, sauf: _Session | None) -> str:
        """0.13.2 : motif du refus d'une fenêtre `fenetre` sur `navire` (fenêtre tout-en-un exclusive), "" si elle
        peut le suivre ; les sessions de cabine liées à ce navire comptent, sauf `sauf`."""
        # ECDIS et radar, appareils à part, s'ajoutent à une tout-en-un (décision d'ETDEL, 15/11/2026)
        if set(roles_fenetre(fenetre)) <= APPAREILS_HORS_EXCLUSIVITE:
            return ""
        autres = [autre for autre in self._sessions.values() if autre is not sauf and autre.role == ROLE_CABINE
                  and not autre.terminee and autre.navire == navire
                  and not set(roles_fenetre(autre.fenetre)) <= APPAREILS_HORS_EXCLUSIVITE]
        if not autres:
            return ""
        if FENETRE_TOUT_EN_UN in roles_fenetre(fenetre):
            roles = ", ".join(sorted({_abreger(autre.fenetre, LONGUEUR_MAX_NOM) or "?" for autre in autres}))
            return (f"fenêtre tout-en-un refusée : le navire « {navire} » est déjà suivi par {len(autres)} autre(s) "
                    f"fenêtre(s) ({roles}) ; une fenêtre tout-en-un doit être seule sur son navire")
        if any(FENETRE_TOUT_EN_UN in roles_fenetre(autre.fenetre) for autre in autres):
            return (f"fenêtre {_abreger(fenetre, LONGUEUR_MAX_NOM)} refusée : le navire « {navire} » est suivi par "
                    "une fenêtre tout-en-un, qui doit rester seule sur son navire (la fermer d'abord)")
        return ""

    def _choisir_navire(self, demande: str | None, fenetre: str, sauf: _Session | None) -> tuple[str, str]:
        """(navire, motif de refus) d'une fenêtre de cabine : le navire demandé s'il est attribué, sinon (demande None)
        le premier attribué qu'elle peut suivre ; "" si elle attend une attribution. Un navire attribué qu'elle ne
        peut pas suivre (fenêtre tout-en-un exclusive) donne le motif du refus."""
        attribues = self._attribues()
        candidats = list(attribues) if demande is None else [demande] if demande in attribues else []
        motif = ""
        for navire in candidats:
            motif = self._motif_exclusivite(navire, fenetre, sauf)
            if not motif:
                return navire, ""
        return "", motif

    def message_salle(self, session: _Session | None = None) -> dict[str, Any]:
        """Message salle (J6a) vu par `session` (son navire), avec le nombre de fenêtres de chaque cabine ; une fenêtre
        de cabine n'en reçoit que ce que son poste connaît (`_salle_cabine`)."""
        if self._bibliotheque is None:
            self._bibliotheque = bibliotheque_salle()
        fenetres: dict[str, int] = {}
        for autre in self._sessions.values():
            if autre.role == ROLE_CABINE and autre.navire and not autre.terminee:
                fenetres[autre.navire] = fenetres.get(autre.navire, 0) + 1
        attribues = self._attribues()
        message = {
            "type": SALLE,
            "etat": self.salle.etat,
            "navire": "" if session is None else session.navire,
            "preparation": preparation_publiee(self.salle.preparation),
            "cabines": [{"navire": nom, "cabine": cabine, "fenetres": fenetres.get(nom, 0)}
                        for nom, cabine in attribues.items()],
            "bibliotheque": self._bibliotheque,
            # 0.16.0 : temps déclenché ; fenêtres de cabine connectées (cabine, rôles, PC, rang, adresse, commande).
            "declenche": bool(getattr(self.salle, "declenche", True)),
            "fenetres": [{"id": autre.fenetre_id, "navire": autre.navire, "cabine": attribues.get(autre.navire, ""),
                          "fenetre": autre.fenetre, "poste": autre.poste, "numero": autre.numero_fenetre,
                          "adresse": autre.pair.rsplit(":", 1)[0],
                          "commande": bool(self._groupes_tenus(autre)), "groupes": self._groupes_tenus(autre)}
                         for autre in sorted(self._sessions.values(), key=lambda s: s.numero)
                         if autre.role == ROLE_CABINE and not autre.terminee],
        }
        if session is not None and session.role == ROLE_CABINE:
            return self._salle_cabine(message)
        routes = self.salle.routes_en_vigueur() if hasattr(self.salle, "routes_en_vigueur") else {}
        if routes:                       # 0.18.0 : routes des PNJ pendant l'exercice en cours
            message["routes"] = routes
        eclairage = getattr(self.exercice.monde, "eclairage", None)
        debut = getattr(self.exercice, "debut", None)
        if eclairage and int(eclairage.get("changement", 0)) and debut is not None:
            heure = debut + timedelta(seconds=float(self._instantane.heure) + float(eclairage["decalage"]))
            message["eclairage"] = {"heure": heure.isoformat().replace("+00:00", "Z"),
                                    "decalage": float(eclairage["decalage"]),
                                    "transition": float(eclairage["transition"])}
        return message

    @staticmethod
    def _salle_cabine(message: Mapping[str, Any]) -> dict[str, Any]:
        """§ 11.10 : salle d'une fenêtre de cabine, réduite à ce que son poste connaît et dont elle se sert : état de
        l'exercice, son navire, navires attribués aux cabines (nom, modèle, titre, cabine), date de début (ciel des
        vues). Ce que l'instructeur prépare n'y est pas : environnement et position, cap et vitesse de départ, que le
        protocole rend obligatoires, partent neutres (calme, zéros) ; trafic, zones, routes, heure d'éclairage (elle
        est dans les flux), bibliothèque et fenêtres des autres postes sont omis."""
        preparation = message["preparation"]
        return {"type": SALLE, "etat": message["etat"], "navire": message["navire"],
                "preparation": {"nom": preparation["nom"], "titre": preparation["titre"], "zone": preparation["zone"],
                                "debut": preparation["debut"],
                                "environnement": message_reglages(ReglagesEnvironnement()),
                                "navires": [{"nom": navire["nom"], "modele": navire["modele"],
                                             "titre": navire["titre"], "cabine": navire["cabine"], "lat": 0.0,
                                             "lon": 0.0, "n": 0.0, "e": 0.0, "cap": 0.0, "vitesse": 0.0}
                                            for navire in preparation["navires"]
                                            if navire["cabine"] and not navire.get("motif")]},
                "cabines": message["cabines"], "declenche": message["declenche"]}

    async def diffuser_salle(self, description: bool = False, sauf: _Session | None = None) -> None:
        """Salle (précédée de zone et navires si `description`) envoyée à chaque session ouverte ; les cabines dont
        le navire n'est plus attribué le perdent, celles qui en attendaient un le reçoivent."""
        sessions = [session for session in self._sessions.values() if not session.terminee and session is not sauf]
        # Navires des cabines recalculés dans l'ordre d'arrivée des fenêtres (0.13.2 : tout-en-un exclusive ; la plus
        # ancienne garde son navire, une suivante en conflit attend qu'il se libère).
        cabines = sorted((session for session in self._sessions.values()
                          if session.role == ROLE_CABINE and not session.terminee), key=lambda s: s.numero)
        anciens = {session.jeton: session.navire for session in cabines}
        # 0.17.0 : écrans affectés (non libres) liés à leur place : rôles, navire attribué à leur cabine.
        for session in cabines:
            if session.ecran_ident and not session.ecran_libre:
                self._lier_ecran(session)
        for session in cabines:
            session.navire = ""
        for session in cabines:
            session.navire, _ = self._choisir_navire(session.navire_demande, session.fenetre, session)
        for session in cabines:                       # 0.16.0 : poste aux commandes qui change de navire
            if anciens.get(session.jeton) != session.navire:
                self._liberer_commande(session, anciens.get(session.jeton, ""))
                self._arreter_radar(session)             # J20 : radar de l'ancien navire
            self._assigner_commande(session)
        lignes = (self._navires_seuls or self._lignes_description) if description else b""
        if description:
            self._navires_seuls = b""
        for session in sessions:
            donnees = lignes + encoder_ligne(self.message_salle(session))
            try:
                await self._envoyer(session.ecrivain, donnees)
            except (_ClientAbandonne, OSError, RuntimeError):
                pass       # sa tâche s'en apercevra à la lecture suivante
        for session in cabines:                       # 07/11/2026 : autre navire : qui tient quoi sur celui-ci
            if anciens.get(session.jeton) != session.navire and session in sessions:
                self._envoyer_commande(session)
                self._envoyer_regard(session)
        # 0.17.0 : affectation des écrans, à chaque changement (et grand numéro qui clignote à la demande).
        navires = self._navires_cabines()
        for session in cabines:
            if not session.ecran_ident or session.terminee:
                continue
            clignoter = session.ecran_ident in self._clignoter
            if session.ecran_libre and not clignoter:
                continue
            affectation = self.cabines.affectation(session.ecran_ident, navires)
            if affectation == session.affectation and not clignoter:
                continue
            if not session.ecran_libre:
                session.affectation = affectation
            try:
                await self._envoyer(session.ecrivain, encoder_ligne({**affectation, "clignoter": clignoter}))
                self._envoyer_regard(session)         # après l'affectation, qui donne les places même fermées
            except (_ClientAbandonne, OSError, RuntimeError):
                pass
        self._clignoter.clear()
        # § 11.9 : écran de vue placé, ajouté ou retiré : secteurs vus renvoyés à ceux qui les dessinent.
        for nom, regard in self._regards.items():
            panorama = self._panorama(nom)
            if panorama == regard["panorama"]:
                continue
            regard["panorama"] = panorama
            for session in self._sessions.values():
                if session.role == ROLE_INSTRUCTEUR and not session.terminee:
                    asyncio.get_running_loop().create_task(self._envoyer_a([session], encoder_ligne(regard)))
                elif session.navire == nom:
                    self._envoyer_regard(session)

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
            "scenario": {"nom": self.salle.preparation["nom"], "titre": self.salle.preparation["titre"]},
            "navire_joue": session.navire,
            "role": session.role,
            "fenetre_id": session.fenetre_id,            # 0.16.0
        }
        if session.role == ROLE_INSTRUCTEUR and self.acces is not None:
            bienvenue["reseau"] = dict(self.acces)        # 0.15.1 : accès des cabines, au poste instructeur seulement
        return (encoder_ligne(bienvenue) + self._lignes_description
                + encoder_ligne(self.message_salle(session)))

    async def _dialoguer(self, session: _Session, lecteur: asyncio.StreamReader, tampon: bytearray) -> str:
        """Bienvenue, puis messages du client jusqu'à la fermeture ; rend le motif de la fin de session."""
        await self._envoyer(session.ecrivain, self._bienvenue(session))
        if session.role == ROLE_INSTRUCTEUR and (self.cabines.ecrans or self.cabines.dispositions
                                                or self._navires_cabines()):
            # 0.17.0 : état des écrans et des cabines (configurateur), s'il y en a ; sinon au premier changement.
            # 17/11/2026 : aussi des navires de la préparation qui ont une cabine, sans écran ni disposition.
            await self._envoyer(session.ecrivain, encoder_ligne(self.message_cabines()))
        if session.role == ROLE_INSTRUCTEUR:
            for regard in list(self._regards.values()):
                await self._envoyer(session.ecrivain, encoder_ligne(regard))
        if session.role == ROLE_CABINE:
            await self.diffuser_salle(sauf=session)     # une fenêtre de plus sur ce navire (elle l'a déjà)
            self._envoyer_pilote(session)               # 0.15.1 : état du pilote de son navire
            self._envoyer_acquittements(session)        # 0.15.2 : alarmes acquittées de son navire
            self._envoyer_commande(session)             # 07/11/2026 : qui tient quoi sur son navire
            self._envoyer_regard(session)               # § 11.9 : secteur vu, pour l'onglet Vue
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
            session.recu = asyncio.get_running_loop().time()
            if session.terminee:
                continue          # « fin » envoyé : on lit sans répondre jusqu'à ce que le client ferme
            reponse = await self._traiter(session, ligne)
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

    async def _traiter(self, session: _Session, ligne: bytes) -> dict[str, Any] | None:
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
            if type_message in TYPES_INSTRUCTEUR and session.role != ROLE_INSTRUCTEUR:
                raise ErreurProtocole(f"{type_message} : réservé au poste instructeur")
            if type_message == ORDRES:
                return self._ordres(session, message, id_message)
            if type_message == SIMULATION:
                return self._simulation(session, message, id_message)
            if type_message == ENVIRONNEMENT:
                return self._environnement(session, message, id_message)
            if type_message == ZONES:                     # J12
                return self._zones(session, message, id_message)
            if type_message == CABINE:
                return await self._cabine(session, message, id_message)
            if type_message == ARRET_SERVEUR:
                return self._arret_serveur(session, message, id_message)
            if type_message == FEUX:
                return self._feux(session, message, id_message)
            if type_message == SIGNAL:
                return self._signal(session, message, id_message)
            if type_message == VUE:
                return self._vue(session, message, id_message)
            if type_message == MARQUES:
                return self._marques(session, message, id_message)
            if type_message == PILOTE:
                return self._pilote(session, message, id_message)
            if type_message == ACQUITTER:
                return self._acquitter(session, message, id_message)
            if type_message == COMMANDE:                  # 0.16.0
                return await self._commande(session, message, id_message)
            if type_message == AFFICHEUR:
                return self._afficheur(session, message, id_message)
            if type_message == AIS:
                return self._ais(session, message, id_message)
            if type_message == REGLAGES_RADAR:            # J20
                return self._radar(session, message, id_message)
            if type_message == ECLAIRAGE:
                return await self._eclairage(session, message, id_message)
            if type_message == ECRAN:                     # 0.17.0
                return await self._ecran(session, message, id_message)
            if type_message == CONFIGURATEUR:
                return await self._configurateur(session, message, id_message)
            if type_message == FICHIER:                   # 0.19.0
                return await self._fichier(session, message, id_message)
            if type_message in (PREPARATION, EXERCICE, LIBERER, SCENARIO, DEPLACER, PNJ, ROUTE):
                return await self._direction(session, type_message, message, id_message)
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

    def _ordres(self, session: _Session, message: Mapping[str, Any], id_message: int | None) -> dict[str, Any]:
        """Ordres développés, validés, bornés, déposés pour le pas suivant ; accusé avec les valeurs retenues.

        J6a : seulement d'une cabine, pour son navire, exercice en cours, navire non figé ; seulement d'une fenêtre
        de conduite, pour les groupes qu'elle tient ; 0.15.2 : mise en service de propulseurs refusée hors du mode
        requis."""
        nom, ordres = lire_ordres(message)
        if session.role != ROLE_CABINE:
            raise ErreurProtocole("ordres : le poste instructeur ne conduit aucun navire")
        if not fenetre_admise(session.fenetre, FENETRES_CONDUITE):
            raise ErreurProtocole(f"ordres refusés : la fenêtre « {_abreger(session.fenetre, LONGUEUR_MAX_NOM)} » "
                                  f"affiche seulement (fenêtres de conduite : {', '.join(FENETRES_CONDUITE)})")
        navire = self.exercice.navires.get(nom)
        if navire is None:
            raise ErreurProtocole(f"navire inconnu : « {nom} » (navires : {', '.join(self.exercice.navires)})")
        if nom != session.navire:
            propre = f"« {session.navire} »" if session.navire else "aucun navire (attente d'une attribution)"
            raise ErreurProtocole(f"ordres pour « {nom} » refusés : cette cabine conduit {propre}")
        if self.salle.etat != EXERCICE_EN_COURS:
            raise ErreurProtocole("exercice en préparation : ordres refusés jusqu'à son lancement")
        self._verifier_commande(session, nom, "ordres", poste_commande.groupes_requis(self._poste_commande(nom), ordres))
        fige = self._instantane.etats.get(nom)
        fige = None if fige is None else fige.discrets.get("fige")
        if fige is not None:
            raise ErreurProtocole(f"navire figé ({fige.get('cause', '?')}) : ordres ignorés jusqu'à sa libération "
                                  "par l'instructeur")
        try:
            retenus = borner_ordres(navire, ordres)
        except KeyError as panne:
            commande = panne.args[0] if panne.args else "?"
            raise ErreurProtocole(f"commande inconnue pour « {nom} » : « {commande} » "
                                  f"(commandes : {', '.join(commandes_navire(navire))})") from panne
        retenus = {commande: float(valeur) for commande, valeur in retenus.items()}
        if retenus.get(COMMANDE_CHOIX_PROPULSEURS, 0.0) != 0.0:
            # 0.15.2 (ETDEL) : hors du mode requis de la machine (E-Flexer : manœuvre, générateurs attelés), mise en
            # service des propulseurs refusée, d'après les ordres en cours publiés et ceux du message (le monde applique
            # de toute façon la règle : `commandes.regle_service_propulseurs`).
            en_cours = self._instantane.commandes.get(nom)
            ordres_apres = {**(en_cours.ordres if en_cours is not None else {}), **retenus}
            if not propulseurs_alimentables(navire.modele, ordres_apres):
                raise ErreurProtocole("propulseurs d'étrave : mise en service refusée hors du mode "
                                      f"{_MODES_LISIBLES.get(mode_requis_propulseurs(navire.modele) or '', '?')} "
                                      "de la machine")
        self.boucle.envoyer(nom, retenus)
        self.statistiques.ordres += 1
        if self.boucle.en_pause:
            # 0.16.0 : exercice en pause (lancé, temps pas encore déclenché) : ordres montrés aussitôt aux postes
            # (aperçu de l'instantané), appliqués au premier pas.
            self._ordres_apercu = {**self._ordres_apercu, nom: {**self._ordres_apercu.get(nom, {}), **retenus}}
            self._montrer_en_attente()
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
            if not pause and self.salle.etat == EXERCICE_EN_COURS and not self.salle.declenche:
                self.salle.declencher()             # 0.16.0 : la première reprise déclenche le temps
                asyncio.get_running_loop().create_task(self.diffuser_salle())
                changements.append("déclenchement du temps")
            else:
                self.boucle.pause(pause)
                changements.append("pause" if pause else "reprise")
        self._journal(f"{session.nom} : {', '.join(changements)}")
        return {"type": ACCUSE, "id": id_message}

    def _environnement(self, session: _Session, message: Mapping[str, Any], id_message: int | None) -> dict[str, Any]:
        """Vent, courant et visibilité (J12a) bornés, déposés pour le pas suivant ; accusé avec les réglages retenus,
        complets. Marée d'un monde (`maree`) : fournisseur neuf construit ici, hors du fil de la physique, avant tout
        dépôt (refus avec son motif : rien du message n'est appliqué) ; en cours d'exercice, il remplace l'ancien au
        début du pas suivant ; en préparation, il remplace celui de l'aperçu et ses réglages vont au scénario.
        0.29.0 : `portes_forcees` (jeu complet, `[]` lève tout) : ids contrôlés avant tout dépôt (id inconnu ou monde
        sans portes : refus avec son motif) ; en exercice déposé pour le pas suivant (journalisé), en préparation
        retenu pour l'aperçu et le scénario."""
        vent, courant, visibilite = lire_environnement(message)
        nuages, pluie = lire_meteo(message)                 # 0.15.1
        rafales = lire_rafales(message)                     # J12 : facteur de rafale
        maree = lire_maree(message)
        portes = lire_portes_forcees(message)
        en_cours = self.salle.etat == EXERCICE_EN_COURS
        if portes is not None:
            monde_portes = (self.boucle.monde if en_cours else self.exercice.monde)
            connues = {q.id for q in getattr(getattr(monde_portes.environnement_retenu(), "monde", None), "portes", ())}
            if set(portes) - connues:
                raise ErreurProtocole("porte(s) inconnue(s) : " + ", ".join(sorted(set(portes) - connues)))
        if maree is not None:
            monde = self.boucle.monde if en_cours else self.exercice.monde
            fournisseur, reglages_maree = reglage_instructeur(monde.environnement, maree["coefficient"], maree["pm"])
            if en_cours:
                monde.regler_maree(fournisseur, reglages_maree)
            else:
                self.salle.preparation["_maree_monde"] = reglages_maree
                monde.environnement = fournisseur
            self._journal(f"{session.nom} : marée : coefficient {reglages_maree['maree_coefficient']:g}, "
                          f"PM de {fournisseur.monde.port_reference} le {maree['pm']}")
        if portes is not None:
            if en_cours:
                self.boucle.monde.regler_portes(portes)
            else:
                self.salle.preparation["_portes_forcees"] = sorted(set(portes))
                self.exercice.monde.portes_forcees = frozenset(portes)
            self._journal(f"{session.nom} : portes forcées : " + (", ".join(sorted(set(portes))) or "aucune"))
        if all(v is None for v in (vent, courant, visibilite, nuages, pluie, rafales)):
            self.statistiques.environnements += 1
            if not en_cours:
                self._instantane = instantane_initial(self.exercice.monde)
                asyncio.get_running_loop().create_task(self.diffuser_salle())
            return {"type": ACCUSE, "id": id_message, "environnement": message_reglages(self._environnement_accepte)}
        retenus = borner_environnement(self._environnement_accepte, vent, courant, visibilite, nuages, pluie, rafales)
        if en_cours:
            self.boucle.monde.regler_environnement(retenus)
        else:
            # J6a, préparation : environnement de départ de la préparation (sans rampe au lancement), et aperçu.
            self.salle.preparation["environnement"] = message_reglages(retenus)
            self.exercice.monde.reglages_environnement = retenus
            self._instantane = instantane_initial(self.exercice.monde)
            asyncio.get_running_loop().create_task(self.diffuser_salle())
        self._environnement_accepte = retenus
        self.statistiques.environnements += 1
        self._journal(f"{session.nom} : environnement : {_decrire_environnement(retenus)}")
        return {"type": ACCUSE, "id": id_message, "environnement": message_reglages(retenus)}

    def _zones(self, session: _Session, message: Mapping[str, Any], id_message: int | None) -> dict[str, Any]:
        """J12 : zones d'environnement de l'instructeur (le jeu complet), bornées ; en cours d'exercice, déposées pour
        le pas suivant (rampe de 60 s, journalisées) ; en préparation, zones de départ de la préparation (aperçu) ;
        accusé avec les zones retenues."""
        zones = zones_retenues(lire_zones(message))
        if self.salle.etat == EXERCICE_EN_COURS:
            self.boucle.monde.regler_zones(zones)
        else:
            self.salle.preparation["zones"] = [message_zone_environnement(zone) for zone in zones]
            self.exercice.monde.zones_environnement = zones
            self._instantane = instantane_initial(self.exercice.monde)
            asyncio.get_running_loop().create_task(self.diffuser_salle())
        self.statistiques.environnements += 1
        self._journal(f"{session.nom} : zones d'environnement : "
                      + (", ".join(zone.nom for zone in zones) if zones else "aucune"))
        self._prochains_champs = 0.0                 # champs renvoyés à la prochaine échéance
        return {"type": ACCUSE, "id": id_message, "zones": [message_zone_environnement(zone) for zone in zones]}

    def _envoyer_champs(self, maintenant: float) -> None:
        """J12 : champs de l'environnement (message champs) au poste instructeur, et aux fenêtres de cabine en mode
        labo, toutes les PERIODE_CHAMPS s d'horloge ; courbes de marée des ports (message marees) au poste instructeur
        à chaque exercice servi et toutes les PERIODE_MAREES s de l'exercice. Jamais d'exception."""
        if maintenant < self._prochains_champs:
            return
        self._prochains_champs = maintenant + PERIODE_CHAMPS
        destinataires = [s for s in self._sessions.values() if not s.terminee and s.champs
                         and (s.role == ROLE_INSTRUCTEUR or (self.labo and s.role == ROLE_CABINE))]
        if not destinataires:
            return
        try:
            instantane = self._instantane
            champs = message_champs(self.exercice, instantane)
            if champs is None:
                return
            champs["zones"] = [message_zone_environnement(z) for z in self.exercice.monde.zones_retenues()]
            ligne = encoder_ligne(champs)
            asyncio.get_running_loop().create_task(self._envoyer_a(destinataires, ligne))
            instructeurs = [s for s in destinataires if s.role == ROLE_INSTRUCTEUR]
            # Le fournisseur retenu est dans la clé : une marée réglée (fournisseur remplacé) renvoie les courbes.
            cle = (self.numero_exercice, int(instantane.heure // PERIODE_MAREES),
                   self.exercice.monde.environnement_retenu())
            if instructeurs and (cle != self._cle_marees or any(s not in self._marees_envoyees for s in instructeurs)):
                marees = message_marees(self.exercice, instantane)
                if marees is not None:
                    asyncio.get_running_loop().create_task(self._envoyer_a(instructeurs, encoder_ligne(marees)))
                self._cle_marees = cle
                self._marees_envoyees = set(instructeurs)
        except Exception as panne:              # publication : jamais d'exception dans la boucle asyncio
            self._signaler_panne_publication(panne)

    def _envoyer_efforts(self, maintenant: float) -> None:
        """0.31.0, mode labo : efforts par module (message efforts) aux destinataires des champs, toutes les
        PERIODE_EFFORTS s d'horloge, pour les courbes en direct ; rien en pause (pas inchangé). Jamais d'exception."""
        if not self.labo or maintenant < self._prochains_efforts:
            return
        self._prochains_efforts = maintenant + PERIODE_EFFORTS
        instantane = self._instantane
        destinataires = [s for s in self._sessions.values() if not s.terminee and s.champs]
        if not destinataires or instantane.numero_pas == self._pas_efforts:
            return
        try:
            efforts = message_efforts(self.exercice, instantane)
            if efforts is not None:
                self._pas_efforts = instantane.numero_pas
                asyncio.get_running_loop().create_task(self._envoyer_a(destinataires, encoder_ligne(efforts)))
        except Exception as panne:              # publication : jamais d'exception dans la boucle asyncio
            self._signaler_panne_publication(panne)

    async def _cabine(self, session: _Session, message: Mapping[str, Any], id_message: int | None) -> dict[str, Any]:
        """J6a : une cabine choisit le navire qu'elle conduit (attribué par l'instructeur) ; 0.13.2 : et, s'il est donné,
        le rôle de sa fenêtre (écran d'accueil), sous la règle de la fenêtre tout-en-un exclusive."""
        lu = lire_client(message, CABINE)
        nom, fenetre = lu["navire"], lu["fenetre"]
        if session.role != ROLE_CABINE:
            raise ErreurProtocole("cabine : le poste instructeur ne conduit aucun navire")
        attribues = self._attribues()
        if nom not in attribues:
            raise ErreurProtocole(f"navire « {nom} » non attribué à une cabine "
                                  f"(attribués : {', '.join(attribues) or 'aucun'})")
        fenetre = session.fenetre if fenetre is None else fenetre
        motif = motif_fenetre(fenetre) or self._motif_exclusivite(nom, fenetre, session)
        if motif:
            raise ErreurProtocole(motif)
        changement = "" if fenetre == session.fenetre else f", fenêtre {_abreger(fenetre, LONGUEUR_MAX_NOM)}"
        if nom != session.navire:
            self._liberer_commande(session)               # poste passé à un autre navire
            self._arreter_radar(session)                  # J20 : radar de l'ancien navire
        session.navire_demande = nom
        session.navire = nom
        session.fenetre = fenetre
        self._journal(f"{session.nom} : conduit « {nom} » ({attribues[nom]}){changement}")
        asyncio.get_running_loop().create_task(self.diffuser_salle())
        self._envoyer_pilote(session)                     # 0.15.1 : état du pilote du navire choisi
        self._envoyer_acquittements(session)              # 0.15.2 : alarmes acquittées du navire choisi
        self._envoyer_commande(session)                   # 07/11/2026 : qui tient quoi sur le navire choisi
        self._envoyer_regard(session)                     # § 11.9 : secteur vu, pour l'onglet Vue
        return {"type": ACCUSE, "id": id_message, "navire": nom}

    # --- Marques de jour et pilote automatique (0.15.1) --------------------------------------------------------
    def _marques(self, session: _Session, message: Mapping[str, Any], id_message: int | None) -> dict[str, Any]:
        """Marques de jour du navire de la cabine (lettres de haut en bas, "" : aucune), appliquées au début du pas
        suivant, journalisées et rejouées ; accusé avec les marques retenues."""
        lu = lire_client(message, MARQUES)
        nom = self._navire_cabine(session, lu["navire"], MARQUES, FENETRES_MARQUES, "les marques de jour")
        if self.salle.etat != EXERCICE_EN_COURS:
            raise ErreurProtocole("exercice en préparation : marques refusées jusqu'à son lancement")
        self.boucle.monde.regler_marques(nom, lu["marques"])
        self._journal(f"{session.nom} : marques de jour de « {nom} » : {lu['marques'] or 'aucune'}")
        return {"type": ACCUSE, "id": id_message, "marques": lu["marques"]}

    def _pilote(self, session: _Session, message: Mapping[str, Any], id_message: int | None) -> dict[str, Any]:
        """Réglage du pilote automatique du navire de la cabine, borné, appliqué au début du pas suivant, journalisé
        et rejoué ; accusé avec l'état prévu du pilote après ce réglage."""
        lu = lire_client(message, PILOTE)
        nom = self._navire_cabine(session, lu["navire"], PILOTE, FENETRES_PILOTE, "le pilote automatique")
        if self.salle.etat != EXERCICE_EN_COURS:
            raise ErreurProtocole("exercice en préparation : pilote refusé jusqu'à son lancement")
        self._verifier_commande(session, nom, "pilote",
                                poste_commande.groupes_requis(self._poste_commande(nom), (COMMANDE_BARRE,)))
        monde = self.boucle.monde
        parametres = monde.parametres_pilote.get(nom)
        if parametres is None:
            raise ErreurProtocole(f"navire « {nom} » sans pilote automatique")
        etat = self._instantane.etats.get(nom)
        fige = None if etat is None else etat.discrets.get("fige")
        if fige is not None:
            raise ErreurProtocole(f"navire figé ({fige.get('cause', '?')}) : pilote refusé jusqu'à sa libération "
                                  "par l'instructeur")
        retenu = borner_reglage({cle: lu[cle] for cle in CHAMPS_PILOTE}, parametres)
        monde.regler_pilote(nom, retenu)
        actuel = None if etat is None else etat.discrets.get("pilote")
        initial = pilote_initial(parametres, getattr(monde, "loi_pilote", 2))
        avant = actuel if actuel is not None else initial
        absentes = monde.sources_absentes(nom)
        source = source_retenue(avant, retenu, absentes)       # 0.16.0 : mesures de la source retenue
        prevu = (regler_pilote(avant, retenu, monde.mesures_pilote(nom, etat, source=source), absentes)
                 if etat is not None else initial)
        texte = ", ".join(f"{cle} {valeur}" if isinstance(valeur, str) else f"{cle} {valeur:.4g}"
                          for cle, valeur in retenu.items())
        self._journal(f"{session.nom} : pilote de « {nom} » : {texte}")
        return {"type": ACCUSE, "id": id_message, "pilote": etat_public(prevu)}

    def _etat_pilote(self, nom: str) -> dict[str, Any] | None:
        """Message etat_pilote du navire `nom` au dernier instantané (réglages par défaut s'il n'a jamais été réglé) ;
        None pour un navire inconnu ou sans paramètres de pilote."""
        parametres = self.exercice.monde.parametres_pilote.get(nom)
        etat = self._instantane.etats.get(nom)
        if parametres is None or etat is None:
            return None
        pilote = etat.discrets.get("pilote")
        return {"type": ETAT_PILOTE, "navire": nom,
                "pilote": etat_public(pilote if pilote is not None else pilote_initial(parametres))}

    def _acquitter(self, session: _Session, message: Mapping[str, Any], id_message: int | None) -> dict[str, Any]:
        """0.15.2 : acquittement d'une alarme du navire de la cabine, par une fenêtre qui l'affiche, exercice en cours
        (en pause aussi) ; noté aussitôt dans le monde (journalisé, rejoué), puis état des acquittements du navire
        envoyé à toutes ses fenêtres (en-tête)."""
        lu = lire_client(message, ACQUITTER)
        alarme = lu["alarme"]
        nom = self._navire_cabine(session, lu["navire"], ACQUITTER, fenetres_alarme(alarme), f"l'alarme « {alarme} »")
        if self.salle.etat != EXERCICE_EN_COURS:
            raise ErreurProtocole("exercice en préparation : aucune alarme à acquitter")
        monde = self.exercice.monde
        if alarme not in monde.acquittements_navire(nom) and len(monde.acquittements_navire(nom)) >= ACQUITTEMENTS_MAX:
            raise ErreurProtocole(f"acquittement refusé : déjà {ACQUITTEMENTS_MAX} alarmes acquittées pour « {nom} »")
        pas = monde.acquitter(nom, alarme)
        self._journal(f"{session.nom} : alarme « {alarme} » de « {nom} » acquittée (pas {pas})")
        self._diffuser_acquittements(nom)
        return {"type": ACCUSE, "id": id_message}

    def _message_acquittements(self, nom: str) -> dict[str, Any]:
        """0.15.2 : message etat_acquittements du navire `nom` (alarmes acquittées et pas de leur dernier acquittement)."""
        return {"type": ETAT_ACQUITTEMENTS, "navire": nom,
                "acquittements": {alarme: int(pas) for alarme, pas in
                                  sorted(self.exercice.monde.acquittements_navire(nom).items())}}

    def _diffuser_acquittements(self, nom: str) -> None:
        """0.15.2 : état des acquittements envoyé aussitôt à toutes les fenêtres du navire `nom`."""
        sessions = [session for session in self._sessions.values() if session.role == ROLE_CABINE
                    and not session.terminee and session.navire == nom]
        if sessions:
            asyncio.get_running_loop().create_task(
                self._envoyer_a(sessions, encoder_ligne(self._message_acquittements(nom))))

    def _envoyer_acquittements(self, session: _Session) -> None:
        """0.15.2 : état des acquittements du navire de la session (embarquement), seulement s'il y en a (sinon les
        échanges d'une cabine restent ceux de la 0.15.1)."""
        if session.role != ROLE_CABINE or not session.navire or self.salle.etat != EXERCICE_EN_COURS:
            return
        if self.exercice.monde.acquittements_navire(session.navire):
            asyncio.get_running_loop().create_task(
                self._envoyer_a([session], encoder_ligne(self._message_acquittements(session.navire))))

    def _envoyer_pilote(self, session: _Session) -> None:
        """État du pilote du navire de la session (embarquement), envoyé sans attendre la boucle de publication,
        seulement s'il a déjà été réglé (sinon : manuel aux réglages par défaut, et les échanges d'une cabine restent
        ceux de la 0.15.0)."""
        if session.role != ROLE_CABINE or not session.navire:
            return
        etat = self._instantane.etats.get(session.navire)
        if etat is None or "pilote" not in etat.discrets:
            return
        message = self._etat_pilote(session.navire)
        if message is not None:
            asyncio.get_running_loop().create_task(self._envoyer_a([session], encoder_ligne(message)))

    def _diffuser_pilotes(self) -> None:
        """etat_pilote envoyé aux fenêtres de chaque navire dont l'état public du pilote a changé depuis le dernier
        envoi (relevé à chaque publication des états) ; jamais d'exception."""
        try:
            for nom, etat in self._instantane.etats.items():
                pilote = etat.discrets.get("pilote")
                if pilote is None:
                    continue
                public = etat_public(pilote)
                if self._pilotes_publies.get(nom) == public:
                    continue
                self._pilotes_publies[nom] = public
                sessions = [session for session in self._sessions.values() if session.role == ROLE_CABINE
                            and not session.terminee and session.navire == nom]
                if sessions:
                    ligne = encoder_ligne({"type": ETAT_PILOTE, "navire": nom, "pilote": public})
                    asyncio.get_running_loop().create_task(self._envoyer_a(sessions, ligne))
        except Exception as panne:
            self._signaler_panne_publication(panne)

    # --- Onglets du conning (J7) : feux, signaux sonores, point de vue ---------------------------------------
    def _navire_cabine(self, session: _Session, nom: str, type_message: str, admises: tuple[str, ...],
                       organe: str) -> str:
        """Navire d'un message feux, signal ou vue : celui de la cabine, d'une fenêtre admise pour cet organe."""
        if session.role != ROLE_CABINE:
            raise ErreurProtocole(f"{type_message} : le poste instructeur ne conduit aucun navire")
        if not fenetre_admise(session.fenetre, admises):
            raise ErreurProtocole(f"{type_message} refusé : la fenêtre « {_abreger(session.fenetre, LONGUEUR_MAX_NOM)} »"
                                  f" n'a pas {organe} (fenêtres admises : {', '.join(admises)})")
        if nom not in self.exercice.navires:
            raise ErreurProtocole(f"navire inconnu : « {nom} » (navires : {', '.join(self.exercice.navires)})")
        if nom != session.navire:
            propre = f"« {session.navire} »" if session.navire else "aucun navire (attente d'une attribution)"
            raise ErreurProtocole(f"{type_message} pour « {nom} » refusé : cette cabine suit {propre}")
        return nom

    def _feux(self, session: _Session, message: Mapping[str, Any], id_message: int | None) -> dict[str, Any]:
        """J7 : feux de navigation du navire de la cabine (nom → 0 ou 1), appliqués au début du pas suivant,
        journalisés et rejoués ; accusé avec les valeurs retenues."""
        lu = lire_client(message, FEUX)
        nom = self._navire_cabine(session, lu["navire"], FEUX, FENETRES_FEUX, "le tableau des feux")
        if self.salle.etat != EXERCICE_EN_COURS:
            raise ErreurProtocole("exercice en préparation : feux refusés jusqu'à son lancement")
        noms = noms_feux(self.exercice.navires[nom])
        retenus: dict[str, float] = {}
        for feu, valeur in lu["feux"].items():
            if feu not in noms:
                connus = ", ".join(noms) or "aucun : navire sans feux décrits"
                raise ErreurProtocole(f"feu inconnu pour « {nom} » : « {_abreger(feu, LONGUEUR_MAX_NOM)} » "
                                      f"(feux : {connus})")
            retenus[feu] = 1.0 if valeur >= 0.5 else 0.0
        self.boucle.monde.regler_feux(nom, retenus, noms)
        allumes = ", ".join(feu for feu, valeur in retenus.items() if valeur) or "aucun"
        eteints = ", ".join(feu for feu, valeur in retenus.items() if not valeur) or "aucun"
        self._journal(f"{session.nom} : feux de « {nom} » : allumés {allumes} ; éteints {eteints}")
        return {"type": ACCUSE, "id": id_message, "feux": retenus}

    def _signal(self, session: _Session, message: Mapping[str, Any], id_message: int | None) -> dict[str, Any]:
        """J7 : signal sonore du navire de la cabine (motif, ou sifflet tenu : début, fin), relayé à toutes les
        fenêtres de cabine (message son) et journalisé."""
        lu = lire_client(message, SIGNAL)
        nom = self._navire_cabine(session, lu["navire"], SIGNAL, FENETRES_SIGNAUX, "les signaux sonores")
        action, motif = lu["action"], [float(duree) for duree in lu["motif"]]
        if action not in ACTIONS_SIGNAL:
            raise ErreurProtocole(f"signal : action « {_abreger(action, LONGUEUR_MAX_NOM)} » inconnue "
                                  f"({', '.join(ACTIONS_SIGNAL)})")
        if action == ACTION_MOTIF:
            if not 1 <= len(motif) <= MOTIF_SIGNAL_MAX:
                raise ErreurProtocole(f"signal : motif de 1 à {MOTIF_SIGNAL_MAX} durées attendu")
            if any(duree > DUREE_SIGNAL_MAX for duree in motif):
                raise ErreurProtocole(f"signal : durée de plus de {DUREE_SIGNAL_MAX:g} s dans le motif")
        else:
            motif = []
        if self.salle.etat != EXERCICE_EN_COURS:
            raise ErreurProtocole("exercice en préparation : signaux refusés jusqu'à son lancement")
        session.sifflet_tenu = action == ACTION_DEBUT
        self._diffuser_son(nom, action, motif)
        self.boucle.monde.noter_cabine({"genre": "signal", "navire": nom, "action": action, "motif": motif,
                                        "fenetre": session.fenetre})
        texte = " ".join(f"{duree:g}" for duree in motif) + " s" if motif else action
        self._journal(f"{session.nom} : signal sonore de « {nom} » : {texte}")
        return {"type": ACCUSE, "id": id_message}

    def _diffuser_son(self, nom: str, action: str, motif: list[float]) -> None:
        """Message son (J7) envoyé à toutes les fenêtres de cabine : position du navire au dernier instantané,
        fréquence et portée de son sifflet, heure de simulation."""
        instantane = self._instantane
        etat = instantane.etats.get(nom)
        n, e = (float(etat.eta[0]), float(etat.eta[1])) if etat is not None else (0.0, 0.0)
        sifflet = sifflet_navire(longueur_navire(self.exercice.navires[nom]))
        son = {"type": SON, "navire": nom, "action": action, "motif": motif,
               "n": n if math.isfinite(n) else 0.0, "e": e if math.isfinite(e) else 0.0,
               "frequence": sifflet["frequence"], "portee": sifflet["portee"], "heure": float(instantane.heure)}
        cabines = [autre for autre in self._sessions.values() if autre.role == ROLE_CABINE and not autre.terminee]
        asyncio.get_running_loop().create_task(self._envoyer_a(cabines, encoder_ligne(son)))

    def _couper_sifflet(self, session: _Session) -> None:
        """J7 : sifflet tenu d'une fenêtre qui se ferme : son « fin » relayé et journalisé."""
        session.sifflet_tenu = False
        if session.navire in self.exercice.navires:
            self._diffuser_son(session.navire, ACTION_FIN, [])
            if self.salle.etat == EXERCICE_EN_COURS:
                self.boucle.monde.noter_cabine({"genre": "signal", "navire": session.navire, "action": ACTION_FIN,
                                                "motif": [], "fenetre": session.fenetre})
            self._journal(f"{session.nom} : sifflet tenu coupé (fenêtre fermée)")

    def _vue(self, session: _Session, message: Mapping[str, Any], id_message: int | None) -> dict[str, Any]:
        """J7 : point de vue de la vue extérieure du navire de la cabine, relayé aux autres fenêtres du navire (vue
        3D) et journalisé en cours d'exercice ; accusé. 0.15.1 : le point de vue publié par une fenêtre vue 3D (changé
        à son clavier ou à sa souris) va aux autres fenêtres du navire sauf aux vues 3D (onglet Vue, qui le montre) :
        deux vues 3D d'un même navire ne se recopient pas."""
        lu = lire_client(message, VUE)
        nom = self._navire_cabine(session, lu["navire"], VUE, FENETRES_VUE, "la vue extérieure")
        poste, azimut, site, champ = lu["poste"], lu["azimut"], lu["site"], lu["champ"]
        if poste is not None and poste not in POSTES_VUE:
            raise ErreurProtocole(f"vue : poste « {_abreger(poste, LONGUEUR_MAX_NOM)} » inconnu "
                                  f"({', '.join(POSTES_VUE)})")
        relais = {"type": VUE, "id": None, "navire": nom, "poste": poste,
                  "azimut": None if azimut is None else angle_0_2pi(azimut) + 0.0,
                  "site": None if site is None else min(max(site, -0.5 * math.pi), 0.5 * math.pi) + 0.0,
                  "champ": None if champ is None else min(max(champ, CHAMP_MIN), CHAMP_MAX),
                  "recul": None if lu["recul"] is None else min(max(lu["recul"], -RECUL_VUE_MAX), RECUL_VUE_MAX),
                  "panorama": self._panorama(nom)}
        depuis_vue3d = FENETRE_VUE3D in roles_fenetre(session.fenetre)
        # 0.17.0 (J9b) : une vue liée (panoramique) relaie aussi aux autres vues liées du navire.
        liee = self._vue_liee(session)
        if liee and session.vue_publiee != nom:
            # 16/12/2026 : une vue qui s'ouvre ou se reconnecte publie d'abord son état : elle prend celui des vues déjà là.
            session.vue_publiee = nom
            if any(autre is not session and not autre.terminee and autre.navire == nom and autre.vue_publiee == nom
                   and self._vue_liee(autre) for autre in self._sessions.values()):
                asyncio.get_running_loop().create_task(self._envoyer_a([session], encoder_ligne(self._regards[nom])))
                return {"type": ACCUSE, "id": id_message}
        autres = [autre for autre in self._sessions.values() if autre is not session and autre.role == ROLE_CABINE
                  and not autre.terminee and autre.navire == nom
                  and not (depuis_vue3d and FENETRE_VUE3D in roles_fenetre(autre.fenetre)
                           and not (liee and self._vue_liee(autre)))]
        asyncio.get_running_loop().create_task(self._envoyer_a(autres, encoder_ligne(relais)))
        # § 10.2 (question 6, défaut) : le regard de chaque vue va aussi au poste instructeur, complet (champs inchangés
        # repris du précédent), qui le dessine sur sa carte.
        self._regards[nom] = {**self._regards.get(nom, {}), **{c: v for c, v in relais.items() if v is not None}}
        instructeurs = [s for s in self._sessions.values() if s.role == ROLE_INSTRUCTEUR and not s.terminee]
        asyncio.get_running_loop().create_task(self._envoyer_a(instructeurs, encoder_ligne(self._regards[nom])))
        if self.salle.etat == EXERCICE_EN_COURS:
            self.boucle.monde.noter_cabine({"genre": "vue", "navire": nom, "poste": poste, "azimut": relais["azimut"],
                                            "site": relais["site"], "champ": relais["champ"],
                                            "fenetre": session.fenetre})
        return {"type": ACCUSE, "id": id_message}

    def _panorama(self, navire: str) -> list[dict[str, float]]:
        """Écrans de vue placés (cabine dessinée) ouverts sur ce navire ; vide : ses vues sont libres. Aucune vue
        ouverte (fermée, en reconnexion) : les derniers connus."""
        vues = [session for session in self._sessions.values() if session.navire == navire and not session.terminee
                and fenetre_admise(session.fenetre, (FENETRE_TOUT_EN_UN, *FENETRES_MONDE))]
        if not vues:
            return self._regards.get(navire, {}).get("panorama", [])
        return [session.affectation["vue"] for session in vues
                if session.affectation is not None and session.affectation["vue"] is not None]

    def _envoyer_regard(self, session: _Session) -> None:
        """Dernier point de vue publié du navire, à une fenêtre qui arrive (onglet Vue) ; pas à une vue 3D : elle garde
        le sien."""
        regard = self._regards.get(session.navire)
        if (regard is not None and session.role == ROLE_CABINE and not session.terminee
                and not fenetre_admise(session.fenetre, (FENETRE_TOUT_EN_UN, *FENETRES_MONDE))):
            asyncio.get_running_loop().create_task(self._envoyer_a([session], encoder_ligne(regard)))

    def _vue_liee(self, session: _Session) -> bool:
        """0.17.0 : vue panoramique liée : annoncée au bonjour, ou écran de vue affecté en simulation."""
        if session.vue_liee:
            return True
        return bool(session.ecran_ident and not session.ecran_libre and session.affectation is not None
                    and session.affectation.get("mode") == MODE_SIMULATION
                    and session.affectation.get("vue") is not None)

    # --- 0.17.0 (J9b) : écrans des cabines et configurateur ------------------------------------------------------
    def _navires_cabines(self) -> dict[str, str]:
        """Cabine → premier navire qui lui est attribué dans la préparation."""
        navires: dict[str, str] = {}
        for nom, cabine in self._attribues().items():
            navires.setdefault(cabine, nom)
        return navires

    def _modeles_cabines(self) -> dict[str, str]:
        modeles: dict[str, str] = {}
        for navire in self.salle.preparation["navires"]:
            if navire["cabine"] and not navire.get("motif"):
                modeles.setdefault(navire["cabine"], navire["modele"])
        return modeles

    def _presents(self) -> dict[str, dict[str, Any]]:
        return {session.ecran_ident: {"adresse": session.pair.rsplit(":", 1)[0], "fenetre_id": session.fenetre_id,
                                      "libre": session.ecran_libre}
                for session in sorted(self._sessions.values(), key=lambda s: s.numero)
                if session.ecran_ident and not session.terminee}

    def message_cabines(self) -> dict[str, Any]:
        """Message cabines (état des écrans et des cabines), au poste instructeur."""
        attribues = self._attribues()
        # Une fenêtre placée dont l'application ne montre pas les rôles de sa place (à relancer) ne conduit pas ; une
        # fenêtre libre montre le rôle qu'elle a choisi.
        conduites = {attribues[s.navire] for s in self._sessions.values()
                     if s.role == ROLE_CABINE and not s.terminee and s.navire in attribues
                     and fenetre_admise(s.fenetre, FENETRES_CONDUITE)
                     and (s.ecran_libre or not s.ecran_ident
                          or not (application := self.cabines.ecrans.get(s.ecran_ident, {}).get("application"))
                          or application_des_roles(s.fenetre) == application)}
        return self.cabines.etat(self._presents(), self._navires_cabines(), self._modeles_cabines(), conduites)

    async def _diffuser_cabines(self) -> None:
        instructeurs = [s for s in self._sessions.values() if s.role == ROLE_INSTRUCTEUR and not s.terminee]
        if instructeurs:
            await self._envoyer_a(instructeurs, encoder_ligne(self.message_cabines()))

    def _lier_ecran(self, session: _Session) -> None:
        """Écran affecté : la session prend les rôles de sa place et le navire de sa cabine (mode simulation), ou ne
        suit aucun navire (non attribué, mode configuration : fenêtre « ecran »)."""
        affectation = self.cabines.affectation(session.ecran_ident, self._navires_cabines())
        if affectation["mode"] == MODE_SIMULATION and affectation["roles"]:
            session.fenetre = affectation["roles"]
            session.navire_demande = affectation["navire"]
        else:
            session.fenetre = FENETRE_ECRAN
            session.navire_demande = ""

    def _reprendre_places(self) -> None:
        """Exercice lancé (ETDEL, 16/12/2026) : une fenêtre libre dont l'écran a une place aux rôles de son application
        est prise en main : elle montre ce que l'instructeur a configuré."""
        for session in self._sessions.values():
            if session.ecran_ident and session.ecran_libre:
                roles = self.cabines.affectation(session.ecran_ident, {})["roles"]
                if roles and application_des_roles(roles) == self.cabines.ecrans[session.ecran_ident]["application"]:
                    session.ecran_libre = False
                    # ses appareils, nommés jusque-là d'après le PC et le rang de la fenêtre, le sont d'après l'écran
                    avant, apres = f"@{session.poste}#{session.numero_fenetre}", f"@{session.ecran_ident}"
                    monde = self.exercice.monde
                    for navire in list(monde.reglages_cabines):
                        allumes = monde.reglage_cabine(navire, "afficheurs_allumes", [])
                        if any(cle.endswith(avant) for cle in allumes):
                            monde.poser_reglage(navire, "afficheurs_allumes", sorted(
                                cle.removesuffix(avant) + apres if cle.endswith(avant) else cle for cle in allumes))

    async def _ecran(self, session: _Session, message: Mapping[str, Any], id_message: int | None) -> dict[str, Any]:
        """0.17.0 : annonce d'un écran : identifiant, grand numéro, puis affectation (salle et affectation envoyées,
        poste instructeur averti)."""
        lu = lire_client(message, ECRAN)
        if session.role != ROLE_CABINE:
            raise ErreurProtocole(f"{ECRAN} : réservé aux fenêtres de cabine")
        annonce = {cle: valeur for cle, valeur in lu.items() if cle != "id"}
        if annonce == session.annonce:   # 16/12/2026 : même annonce : le poste vérifie que la session vit
            return {"type": ACCUSE, "id": id_message}
        reprise = lu["reprise"] if not session.ecran_ident else ""
        connu = self.cabines.ecrans.get(reprise, {})
        # mêmes nettoyage et bornes que Cabines.annoncer, qui range ces deux textes dans `ecrans`
        poste, appareil = _texte_sur(lu["poste"], LONGUEUR_NOM_POSTE), _texte_sur(lu["appareil"], 64)
        for autre in list(self._sessions.values()):
            # 27/11/2026 : fenêtre reconnectée avant que le serveur ne voie morte son ancienne session : celle-ci,
            # même poste et même appareil, muette depuis plus de DELAI_REPRISE, est coupée et l'écran repris.
            if (reprise and autre is not session and autre.ecran_ident == reprise and not autre.terminee
                    and appareil and connu.get("appareil") == appareil
                    and connu.get("poste") == poste
                    and asyncio.get_running_loop().time() - autre.recu > DELAI_REPRISE):
                self._journal(f"{autre.nom} : écran « {_abreger(reprise, 80)} » repris par {session.nom} "
                              "(fenêtre reconnectée), ancienne session coupée")
                autre.ecran_ident, autre.terminee = "", True
                autre.ecrivain.transport.abort()
        presents = {autre.ecran_ident for autre in self._sessions.values()
                    if autre is not session and autre.ecran_ident and not autre.terminee}
        actuel = session.ecran_ident or (reprise if reprise not in presents else "")
        ident = self.cabines.annoncer(lu, presents, actuel)
        if self.salle.etat == EXERCICE_EN_COURS:
            self.cabines.basculer(MODE_SIMULATION, ident=ident)
        if ident != session.ecran_ident:
            session.affectation = None
        session.ecran_ident = ident
        session.ecran_libre = bool(lu["libre"])
        session.annonce = annonce
        numero = int(self.cabines.ecrans[ident]["numero"])
        self._journal(f"{session.nom} : écran {numero} « {_abreger(ident, 80)} » ({lu['application'] or 'phileas'}"
                      f"{', libre' if session.ecran_libre else ''})")
        await self.diffuser_salle()
        await self._diffuser_cabines()
        return {"type": ACCUSE, "id": id_message}

    async def _configurateur(self, session: _Session, message: Mapping[str, Any],
                             id_message: int | None) -> dict[str, Any]:
        """0.17.0 : action du configurateur du poste instructeur ; accusé, puis affectations, salle et état des
        cabines envoyés. Monde chargé, la disposition est figée : disposer, charger et basculer sont refusés."""
        lu = lire_client(message, CONFIGURATEUR)
        action, cabine, ident = lu["action"], lu["cabine"], lu["ident"]
        if action not in ACTIONS_CONFIGURATEUR:
            raise ErreurProtocole(f"configurateur : action « {_abreger(action, LONGUEUR_MAX_NOM)} » inconnue "
                                  f"({', '.join(ACTIONS_CONFIGURATEUR)})")
        if action in _ACTIONS_DISPOSITION and self.salle.etat == EXERCICE_EN_COURS:
            raise ErreurProtocole(f"configurateur : « {action} » refusé : la disposition des cabines est figée pendant "
                                  "que le monde est chargé (la changer après Décharger)")
        pilotes: set[str] = set()                     # écrans désormais affectés par l'instructeur
        if action == "disposer":
            if lu["disposition"] is None:
                raise ErreurProtocole("configurateur : disposition attendue")
            pilotes = self.cabines.disposer(cabine, lu["disposition"])
            texte = (f"disposition de « {_abreger(cabine, LONGUEUR_MAX_NOM)} » : "
                     f"{len(lu['disposition']['places'])} place(s)")
        elif action == "basculer":
            pilotes = self.cabines.basculer(lu["mode"], cabine, ident)
            texte = f"{len(pilotes)} écran(s) en mode {_abreger(lu['mode'], LONGUEUR_MAX_NOM)}"
        elif action == "identifier":
            if ident not in self.cabines.ecrans:
                raise ErreurProtocole(f"écran « {_abreger(ident, 80)} » inconnu")
            self._clignoter.add(ident)
            texte = f"identification de l'écran {int(self.cabines.ecrans[ident]['numero'])}"
        elif action == "supprimer_ecran":
            if ident in self._presents():
                raise ErreurProtocole("configurateur : écran présent : fermer d'abord sa fenêtre")
            self.cabines.supprimer_ecran(ident)
            texte = f"écran « {_abreger(ident, 80)} » supprimé"
        elif action == "enregistrer":
            type_navire = type_navire_modele(self._modeles_cabines().get(cabine, ""))
            chemin = await asyncio.to_thread(self.cabines.enregistrer, cabine, lu["nom"], lu["remplacer"],
                                             type_navire)
            texte = f"configuration enregistrée : {chemin}"
        elif action == "charger":
            pilotes = await asyncio.to_thread(self.cabines.charger, cabine, lu["nom"])
            texte = f"configuration « {lu['nom']} » chargée pour « {_abreger(cabine, LONGUEUR_MAX_NOM)} »"
        elif action == "supprimer":
            await asyncio.to_thread(self.cabines.supprimer, lu["nom"])
            texte = f"configuration « {lu['nom']} » supprimée"
        elif action == "renommer":
            await asyncio.to_thread(self.cabines.renommer, lu["nom"], lu["nouveau_nom"])
            texte = f"configuration « {lu['nom']} » renommée « {lu['nouveau_nom']} »"
        elif action in ("renommer_cabine", "supprimer_cabine"):
            # La préparation suit : ses navires de cette cabine passent à la nouvelle (ou à aucune).
            nouveau = lu["nouveau_nom"].strip() if action == "renommer_cabine" else ""
            if action == "renommer_cabine" and nouveau != cabine and (nouveau in self._navires_cabines()
                                                                      or nouveau in self.cabines.dispositions):
                raise ErreurProtocole(f"configurateur : cabine « {_abreger(nouveau, LONGUEUR_MAX_NOM)} » déjà existante")
            if action == "renommer_cabine" and not nouveau:
                raise ErreurProtocole("configurateur : nouveau nom de la cabine attendu")
            await self._cabine_dans_preparation(cabine, nouveau)     # avant les cabines : un refus ne change rien
            pilotes = (self.cabines.renommer_cabine(cabine, nouveau) if action == "renommer_cabine"
                       else self.cabines.supprimer_cabine(cabine))
            allumes = self.salle.appareils_allumes.pop(cabine, None)
            if nouveau and allumes:
                self.salle.appareils_allumes[nouveau] = allumes
            texte = (f"cabine « {_abreger(cabine, LONGUEUR_MAX_NOM)} » "
                     + (f"renommée « {_abreger(nouveau, LONGUEUR_MAX_NOM)} »" if nouveau else "supprimée"))
        elif action == "exporter":
            archive = await asyncio.to_thread(self.cabines.exporter, lu["nom"])
            texte = f"configurations exportées : {archive}"
        else:
            noms = await asyncio.to_thread(self.cabines.importer, lu["archive"], lu["remplacer"])
            texte = f"configurations importées : {', '.join(noms)}"
        if action in _ACTIONS_DISPOSITION:
            for autre in self._sessions.values():
                # 16/12/2026 : une fenêtre libre déjà embarquée garde rôle et navire quand on dessine la cabine
                if autre.ecran_ident in pilotes and (action == "basculer" or not autre.navire):
                    autre.ecran_libre = False
        self._journal(f"{session.nom} : configurateur : {texte}")
        await self.diffuser_salle()
        await self._diffuser_cabines()
        return {"type": ACCUSE, "id": id_message}

    async def _cabine_dans_preparation(self, cabine: str, nouvelle: str) -> None:
        """Navires de la préparation attribués à `cabine` passés à `nouvelle` ("" : sans cabine), aperçu reconstruit."""
        recue = preparation_publiee(self.salle.preparation)
        if not any(navire["cabine"] == cabine for navire in recue["navires"]):
            return
        for navire in recue["navires"]:
            if navire["cabine"] == cabine:
                navire["cabine"] = nouvelle
        preparation = lire_preparation(recue, self.salle.preparation, [zone["nom"] for zone in self._biblio()["zones"]],
                                       {navire["modele"]: navire["titre"] for navire in self._biblio()["navires"]})
        if self._verrou_direction is None:
            self._verrou_direction = asyncio.Lock()
        async with self._verrou_direction:
            await asyncio.to_thread(self.salle.preparer, preparation)

    async def _envoyer_a(self, sessions: list[_Session], ligne: bytes) -> None:
        """Une ligne envoyée à plusieurs sessions ; un client qui ne lit plus est laissé à sa tâche."""
        for session in sessions:
            if session.terminee:
                continue
            try:
                await self._envoyer(session.ecrivain, ligne)
            except (_ClientAbandonne, OSError, RuntimeError):
                pass       # sa tâche s'en apercevra à la lecture suivante

    async def _fichier(self, session: _Session, message: Mapping[str, Any], id_message: int | None) -> dict[str, Any]:
        """0.19.0 (J11) : fichier publié du paquet de la zone servie (zone.paquet.fichiers), envoyé en morceaux de
        TAILLE_MORCEAU octets codés en base64 (fichier_morceau), puis accusé. 0.21.0 (J11c) : aussi les fichiers
        secondaires du paquet (tuiles du décor 3D et de la carte, listées par leurs index et par l'empreinte). Tout autre
        chemin est refusé."""
        lu = lire_client(message, FICHIER)
        zone = self.exercice.zone
        publies = {f["chemin"]: f for f in ((zone.paquet or {}).get("fichiers", []))}
        publie = publies.get(lu["chemin"]) or (zone.paquet or {}).get("secondaires", {}).get(lu["chemin"])
        if publie is None:
            raise ErreurProtocole(f"fichier : « {_abreger(lu['chemin'])} » n'est pas un fichier publié de la zone")
        chemin = Path(zone.paquet["dossier"]) / publie["chemin"]
        try:
            octets = await asyncio.get_running_loop().run_in_executor(None, chemin.read_bytes)
        except OSError as panne:
            raise ErreurProtocole(f"fichier : « {publie['chemin']} » illisible sur le serveur") from panne
        empreinte = hashlib.sha256(octets).hexdigest()
        nombre = max(1, -(-len(octets) // TAILLE_MORCEAU))
        for rang in range(nombre):
            morceau = octets[rang * TAILLE_MORCEAU:(rang + 1) * TAILLE_MORCEAU]
            ligne = encoder_ligne({"type": FICHIER_MORCEAU, "id": id_message, "chemin": publie["chemin"],
                                   "rang": rang, "nombre": nombre, "taille": len(octets), "sha256": empreinte,
                                   "donnees": base64.b64encode(morceau).decode("ascii")})
            await self._envoyer(session.ecrivain, ligne)
        self._journal(f"{session.nom} : fichier {publie['chemin']} envoyé ({len(octets)} octets, {nombre} morceaux)")
        return {"type": ACCUSE, "id": id_message}

    def _arret_serveur(self, session: _Session, message: Mapping[str, Any], id_message: int | None) -> dict[str, Any]:
        """0.13.2 : le poste instructeur demande l'arrêt du serveur ; accusé, puis arrêt (chaque client reçoit fin)."""
        lire_client(message, ARRET_SERVEUR)
        if self.demande_arret is None:
            raise ErreurProtocole("arret_serveur : ce serveur ne peut pas être arrêté depuis le poste instructeur")
        self._journal(f"{session.nom} : arrêt du serveur demandé par le poste instructeur")
        asyncio.get_running_loop().call_soon(self.demande_arret, "arrêt demandé par le poste instructeur")
        return {"type": ACCUSE, "id": id_message}

    async def _direction(self, session: _Session, type_message: str, message: Mapping[str, Any],
                         id_message: int | None) -> dict[str, Any]:
        """J6a : messages de l'instructeur qui touchent à l'exercice (préparation, lancement et arrêt, libération,
        scénarios), un à la fois ; les plus longs hors de la boucle asyncio. Accusé, puis salle diffusée."""
        lu = lire_client(message, type_message)
        if self._verrou_direction is None:
            self._verrou_direction = asyncio.Lock()
        async with self._verrou_direction:
            description = True
            try:
                if type_message == PREPARATION:
                    # Hors de la boucle asyncio : le premier chargement d'une zone du monde dure plusieurs secondes.
                    preparation = await asyncio.to_thread(
                        lire_preparation, lu["preparation"], self.salle.preparation,
                        [zone["nom"] for zone in self._biblio()["zones"]],
                        {navire["modele"]: navire["titre"] for navire in self._biblio()["navires"]})
                    await asyncio.to_thread(self.salle.preparer, preparation)
                    texte = f"préparation « {preparation['nom']} » : {len(preparation['navires'])} navire(s)"
                elif type_message == EXERCICE:
                    action = lu["action"]
                    if action not in ACTIONS_EXERCICE:
                        raise ErreurProtocole(f"exercice : action « {_abreger(action, LONGUEUR_MAX_NOM)} » inconnue "
                                              f"({', '.join(ACTIONS_EXERCICE)})")
                    if action == ACTION_LANCER:
                        # 0.16.0 (J9a) : exercice ouvert en pause, temps figé : les cabines règlent instruments et
                        # commandes ; le temps part au déclenchement.
                        self._journal("lancement de l'exercice : construction des navires…")
                        await asyncio.to_thread(self.salle.lancer, None, True)
                        # Disposition figée dès maintenant : un écran calé laissé en configuration y resterait, sans
                        # ses onglets ni sa vue.
                        self.cabines.basculer(MODE_SIMULATION)
                    elif action == ACTION_DECLENCHER:
                        self.salle.declencher()
                        description = False
                    else:
                        await asyncio.to_thread(self.salle.arreter)
                        self.cabines.basculer(MODE_CONFIGURATION)     # ETDEL, 16/12/2026 : écrans d'attente
                    texte = f"exercice : {action}"
                elif type_message == LIBERER:
                    self.salle.liberer(lu["navire"])
                    self._montrer_en_attente()          # 0.15.2 : en pause, navire libéré publié aussitôt
                    texte, description = f"libération de « {lu['navire']} »", False
                elif type_message in (PNJ, ROUTE):          # 0.18.0 (J10)
                    texte, description = await self._pnj_route(type_message, lu)
                elif type_message == DEPLACER:              # 0.15.2
                    nom = lu["navire"]
                    if self.salle.etat == EXERCICE_PREPARATION:
                        recue = self.salle.preparation_deplacee(nom, lu["n"], lu["e"], lu["cap"], lu["vitesse"])
                        preparation = lire_preparation(recue, self.salle.preparation,
                                                       [zone["nom"] for zone in self._biblio()["zones"]],
                                                       {navire["modele"]: navire["titre"]
                                                        for navire in self._biblio()["navires"]})
                        await asyncio.to_thread(self.salle.preparer, preparation)
                        texte = f"« {nom} » déplacé dans la préparation"
                    else:
                        libere = self.salle.deplacer(nom, lu["n"], lu["e"], lu["cap"], lu["vitesse"])
                        self._montrer_en_attente()
                        texte = f"« {nom} » déplacé" + (" et libéré" if libere else "")
                        description = False
                else:
                    action = lu["action"]
                    if action == ACTION_CHARGER:
                        await asyncio.to_thread(self.salle.charger, lu["nom"])
                        texte = f"scénario « {lu['nom']} » chargé dans la préparation"
                    elif action == ACTION_ENREGISTRER:
                        chemin = await asyncio.to_thread(self.salle.enregistrer, lu["nom"], lu["titre"],
                                                         lu["remplacer"])
                        self._bibliotheque = None          # liste des scénarios à relire
                        texte, description = f"préparation enregistrée : {chemin}", False
                    elif action == ACTION_SUPPRIMER:
                        chemin = await asyncio.to_thread(self.salle.supprimer, lu["nom"])
                        self._bibliotheque = None
                        texte, description = f"scénario supprimé : {chemin}", False
                    else:
                        raise ErreurProtocole(f"scenario : action « {_abreger(action, LONGUEUR_MAX_NOM)} » inconnue "
                                              f"({', '.join(ACTIONS_SCENARIO)})")
            except (ErreurPreparation, RuntimeError) as panne:
                raise ErreurProtocole(str(panne)) from panne
            except ValueError as panne:          # ErreurBibliotheque : préparation impossible (à terre, contact…)
                if isinstance(panne, ErreurProtocole):
                    raise
                raise ErreurProtocole(f"préparation impossible : {panne}") from panne
            self._journal(f"{session.nom} : {texte}")
            if type_message == EXERCICE and lu["action"] == ACTION_LANCER:
                self._reprendre_places()
            await self.diffuser_salle(description=description)
            await self._diffuser_cabines()      # 17/11/2026 : cabine d'attente d'un navire ajouté (poste instructeur)
        return {"type": ACCUSE, "id": id_message}

    async def _pnj_route(self, type_message: str, lu: Mapping[str, Any]) -> tuple[str, bool]:
        """0.18.0 : PNJ ajouté ou retiré, route d'un PNJ (0.26.0 : livrée changée en place) ; en préparation, par la
        préparation ; en cours, en direct
        (journalisé ; un ajout se prépare hors de la boucle asyncio). Rend (texte du journal, description à diffuser)."""
        biblio = ([zone["nom"] for zone in self._biblio()["zones"]],
                  {navire["modele"]: navire["titre"] for navire in self._biblio()["navires"]})
        if self.salle.etat == EXERCICE_PREPARATION:
            if type_message == PNJ and lu["action"] == ACTION_LIVREE:          # 0.26.0
                recue = self.salle.preparation_livree(lu["nom"], lu["livree"])
                texte = f"livrée de « {lu['nom']} » dans la préparation"
            elif type_message == PNJ:
                recue = self.salle.preparation_pnj(lu["action"], lu["navire"], lu["nom"])
                texte = (f"Trafic : « {lu['navire']['nom']} » ajouté à la préparation" if lu["action"] == ACTION_AJOUTER
                         else f"« {lu['nom']} » retiré de la préparation")
            else:
                recue = self.salle.preparation_route(lu["navire"], lu["route"])
                texte = f"route de « {lu['navire']} » dans la préparation"
            preparation = lire_preparation(recue, self.salle.preparation, *biblio)
            await asyncio.to_thread(self.salle.preparer, preparation)
            if type_message == PNJ and lu["action"] == ACTION_AJOUTER:
                # § 10.2 : un point refusé n'ajoute rien (le poste garde le mode armé et montre le motif).
                nom = lu["navire"]["nom"]
                motif = next((n.get("motif", "") for n in self.salle.preparation["navires"] if n["nom"] == nom), "")
                if motif:
                    retiree = lire_preparation(self.salle.preparation_pnj(ACTION_RETIRER, None, nom),
                                               self.salle.preparation, *biblio)
                    await asyncio.to_thread(self.salle.preparer, retiree)
                    raise ErreurProtocole(f"Trafic : « {nom} » refusé : {motif}")
            return texte, True
        if type_message == ROUTE:
            self.salle.regler_route(lu["navire"], lu["route"])
            return f"route de « {lu['navire']} » réglée en direct", False
        if lu["action"] == ACTION_AJOUTER:
            self._journal(f"Trafic : « {lu['navire']['nom']} » : établissement en route droite…")
            depot, navire = await asyncio.to_thread(self.salle.preparer_pnj, lu["navire"])
            self.salle.ajouter_pnj(depot, navire)
            texte = f"Trafic : « {depot.nom} » ajouté en direct"
        elif lu["action"] == ACTION_LIVREE:                 # 0.26.0 : livrée changée en place
            texte = f"Trafic : livrée de « {lu['nom']} » : « {self.salle.regler_livree(lu['nom'], lu['livree'])} »"
        else:
            self.salle.retirer_pnj(lu["nom"])
            texte = f"Trafic : « {lu['nom']} » retiré en direct"
        # Description recodée : navires du trafic ajoutés, retirés ou repeints en direct ; les postes ouverts ne reçoivent
        # que `navires`, ceux qui arrivent la description entière.
        self._navires_seuls = encoder_ligne(message_navires(self.exercice))
        self._lignes_description = encoder_ligne(self.exercice.zone.message_zone()) + self._navires_seuls
        self._montrer_en_attente()
        return texte, True

    def _montrer_en_attente(self) -> None:
        """0.15.2 : instantané complété des libérations et des déplacements en attente, publié aussitôt à tous les
        abonnés (exercice en pause : sans cela, les postes ne les verraient qu'à la reprise)."""
        if self.salle.etat != EXERCICE_EN_COURS:
            return
        self._instantane = self.avec_en_attente(self._instantane)
        destinataires = [s for s in self._sessions.values() if s.adresse_udp is not None]
        if destinataires:
            self._publier(destinataires)

    async def _surveiller_bibliotheque(self) -> None:
        """0.24.0 : le serveur reste ouvert : une zone, un navire ou un scénario ajouté, retiré ou fini de copier est vu
        sans relancer. La zone manquante est prise une fois le dossier stable d'un regard au suivant ; une panne ne
        coupe pas la surveillance."""
        connus = essaye = self._bibliotheque_connue
        while True:
            await asyncio.sleep(PERIODE_BIBLIOTHEQUE)
            try:
                actuels = await asyncio.to_thread(releve_bibliotheque)
                if actuels != connus:
                    connus = actuels
                    self._bibliotheque = None
                    self._journal(f"bibliothèque : {len(actuels[0])} zone(s), {len(actuels[1])} navire(s), "
                                  f"{len(actuels[2])} scénario(s)")
                    await self._diffuser_sous_verrou(False)
                elif actuels != essaye:
                    modifiees = {entree[0] for entree in set(actuels[0]) ^ set(essaye[0])}
                    essaye = actuels
                    if self._verrou_direction is None:
                        self._verrou_direction = asyncio.Lock()
                    async with self._verrou_direction:
                        if await asyncio.to_thread(self.salle.suivre_dossiers, modifiees):
                            await self.diffuser_salle(True)
            except Exception as panne:
                self._journal(f"surveillance des dossiers : {panne}")

    async def _diffuser_sous_verrou(self, description: bool) -> None:
        if self._verrou_direction is None:
            self._verrou_direction = asyncio.Lock()
        async with self._verrou_direction:
            await self.diffuser_salle(description)

    def _biblio(self) -> dict:
        if self._bibliotheque is None:
            self._bibliotheque = bibliotheque_salle()
        return self._bibliotheque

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
        session.renouvellement = session.recu = self._boucle_asyncio.time()
        if nouvelle:
            self._journal(f"{session.nom} : abonnement UDP depuis {_adresse_texte(adresse)}")
            self._publier([session])           # premier état sans attendre la prochaine échéance

    async def _publier_periodiquement(self) -> None:
        """Publication des états toutes les `periode_etats` s d'horloge, à échéances absolues."""
        boucle_asyncio = asyncio.get_running_loop()
        echeance = boucle_asyncio.time()
        while True:
            echeance += self.periode_etats
            if boucle_asyncio.time() - echeance > self.periode_etats:
                echeance = boucle_asyncio.time()    # boucle retenue plus d'une période : recalage, sans rafale
            self._echeance_mesures = time.perf_counter() + echeance - boucle_asyncio.time()
            await asyncio.sleep(max(echeance - boucle_asyncio.time(), 0.0))
            self._expirer(boucle_asyncio.time())
            self._diffuser_pilotes()                    # 0.15.1 : état du pilote à chaque changement (TCP)
            self._envoyer_champs(boucle_asyncio.time())  # J12 : champs et marées au poste instructeur
            self._envoyer_efforts(boucle_asyncio.time())
            destinataires = [s for s in self._sessions.values() if s.adresse_udp is not None]
            self._publier(destinataires, cabines=True)

    def _expirer(self, maintenant: float) -> None:
        """Abonnement non renouvelé depuis DUREE_ABONNEMENT : le poste est parti sans fermer (PC coupé net, connexion
        TCP à moitié ouverte) ; sa session est coupée, ce qui rend ses groupes de commande (§ 11.12). Si la boucle
        asyncio a été retenue, les renouvellements reçus entre-temps ne sont pas encore lus : rien n'expire à cette
        échéance, le délai repart."""
        retenue = maintenant - self._dernier_examen > self.periode_etats + PERIODE_ABONNEMENT
        self._dernier_examen = maintenant
        for session in self._sessions.values():
            if session.adresse_udp is None:
                continue
            if retenue:
                session.renouvellement = maintenant
            elif maintenant - session.renouvellement > DUREE_ABONNEMENT:
                self._journal(f"{session.nom} : abonnement UDP expiré ({_adresse_texte(session.adresse_udp)}, "
                              f"rien depuis {DUREE_ABONNEMENT:g} s) : poste parti sans fermer, session coupée")
                session.adresse_udp = None
                session.ecrivain.transport.abort()

    def _publier(self, destinataires: Iterable[_Session], cabines: bool = False) -> None:
        """0.16.0 : construit les datagrammes de cette échéance une fois chacun (`flux.Publication`), puis envoie à
        chaque session ceux de son flux (`flux_session`) ; `cabines` : échéance périodique, avec la sortie NMEA des
        cabines ; sinon publication hors échéance (premier état d'une session, changement montré en pause), qui n'en
        compte aucune et ne porte aucune phrase NMEA. Jamais d'exception."""
        transport = self._transport_udp
        if transport is None or transport.is_closing():
            return
        s = self.statistiques
        if self._panne_mesures is not None:
            panne, self._panne_mesures = self._panne_mesures, None
            self._signaler_panne_publication(panne)
        try:
            debut = time.perf_counter()
            numero_exercice = self.numero_exercice   # avant l'instantané (voir installer)
            instantane = self._instantane            # lecture atomique de la référence
            boucle = self.boucle
            if cabines and self.salle.etat == EXERCICE_EN_COURS:   # § 6.5 : unités principales des cabines
                fenetres: dict[str, list[str]] = {}
                for session in self._sessions.values():
                    if session.role == ROLE_CABINE and session.navire and not session.terminee:
                        fenetres.setdefault(session.navire, []).append(session.fenetre)
                declarer_unites_principales(self.exercice.monde, fenetres)
            publication = self.flux.publication(self.exercice, instantane, boucle.en_pause, boucle.acceleration,
                                                boucle.retard_actuel(), numero_exercice,
                                                bool(getattr(self.salle, "declenche", True)),
                                                hors_echeance=not cabines,
                                                acceleration_effective=boucle.acceleration_effective(),
                                                retard_abandonne=boucle.retard_abandonne())
            for session in destinataires:
                adresse = session.adresse_udp
                if adresse is None or session.terminee:
                    continue
                for flux, donnees in self._datagrammes_session(session, publication):
                    if transport.get_write_buffer_size() > TAMPON_UDP_MAX:
                        s.etats_sautes += 1
                        continue
                    transport.sendto(donnees, adresse)
                    self.flux.compter(flux, donnees)
                    if flux == FLUX_ETAT:
                        s.datagrammes += 1
                        s.taille_etat_max = max(s.taille_etat_max, len(donnees))
            if cabines and self.sortie_nmea is not None:
                self.sortie_nmea.envoyer(publication, self._attribues())
            duree = time.perf_counter() - debut
            s.etats += 1
            s.duree_etat_moyenne += (duree - s.duree_etat_moyenne) / s.etats
            s.duree_etat_max = max(s.duree_etat_max, duree)
        except Exception as panne:      # la publication ne s'arrête jamais sur une panne : elle la signale
            self._signaler_panne_publication(panne)

    def flux_session(self, session: _Session) -> tuple[str, ...]:
        """0.16.0 : flux UDP d'une session selon son rôle : etat (poste instructeur, tout-en-un) ; monde (vue3d) ;
        monde, instruments et NMEA (vue_conning) ; instruments et NMEA (autres fenêtres de cabine)."""
        if session.role != ROLE_CABINE or self.labo:
            return (FLUX_ETAT,)
        roles = roles_fenetre(session.fenetre)
        if any(role in FENETRES_VERITE for role in roles):
            return (FLUX_ETAT,)
        flux: tuple[str, ...] = (FLUX_MONDE,) if any(role in FENETRES_MONDE for role in roles) else ()
        if any(role not in (FENETRE_VUE3D,) for role in roles):
            flux += (FLUX_INSTRUMENTS, FLUX_NMEA)
        return flux

    def _datagrammes_session(self, session: _Session, publication: Any) -> list[tuple[str, bytes]]:
        """Datagrammes (flux, octets) d'une session pour cette publication."""
        datagrammes: list[tuple[str, bytes]] = []
        for flux in self.flux_session(session):
            if flux == FLUX_ETAT:
                datagrammes.extend((flux, donnees) for donnees in publication.etats())
            elif flux == FLUX_MONDE:
                datagrammes.extend((flux, donnees) for donnees in publication.mondes())
            elif not session.navire:
                continue
            elif flux == FLUX_INSTRUMENTS:
                donnees = publication.instruments(session.navire)
                if donnees is not None:
                    datagrammes.append((flux, donnees))
            elif flux == FLUX_NMEA:
                datagrammes.extend((flux, donnees) for donnees in publication.nmea_450(session.navire))
        return datagrammes

    # --- 0.16.0 (J9a) : poste aux commandes, afficheurs, AIS, éclairage ------------------------------------------
    def _poste_commande(self, nom: str) -> PosteCommande:
        """Poste aux commandes du navire `nom` (07/11/2026 : par groupe d'organes, `pytheas.serveur.poste_commande`),
        refait si ses groupes ont changé (autre modèle sous le même nom, à la préparation) ; vide pour un navire que
        l'exercice n'a pas."""
        navire = self.exercice.navires.get(nom)
        if navire is None:
            return self._commandes.get(nom, PosteCommande())
        etat = self._commandes.get(nom)
        if etat is None or tuple(etat.groupes) != poste_commande.groupes_navire(navire):
            etat = self._commandes[nom] = poste_commande.poste_commande_navire(navire, etat)
        return etat

    def _groupes_tenus(self, session: _Session) -> list[str]:
        """Groupes que tient cette fenêtre (salle.fenetres[].groupes)."""
        if not session.navire or session.role != ROLE_CABINE:
            return []
        return self._poste_commande(session.navire).tenus_par(session.fenetre_id)

    def _assigner_commande(self, session: _Session) -> None:
        """La tout-en-un, exclusive sur son navire, tient tout. Les autres fenêtres ne prennent la commande que par les
        boutons, sauf `poste_commande.PREMIER_POSTE_PREND_TOUT` (la première liée au navire prend ce qu'elle peut tenir,
        une fois). Une fenêtre passée à un rôle qui ne commande pas ne tient plus rien."""
        if session.role != ROLE_CABINE or not session.navire:
            return
        if not fenetre_admise(session.fenetre, FENETRES_COMMANDE):
            self._liberer_commande(session)
            return
        etat = self._poste_commande(session.navire)
        if FENETRE_TOUT_EN_UN in roles_fenetre(session.fenetre):
            if etat.tenus_par(session.fenetre_id):
                return
        elif not poste_commande.PREMIER_POSTE_PREND_TOUT or session.navire in self._commandes_attribuees:
            return
        self._commandes_attribuees.add(session.navire)
        poste_commande.appuyer(etat, self._bouton_tout(session), session.fenetre_id)
        self._noter_commande(session.navire, session)

    @staticmethod
    def _bouton_tout(session: _Session) -> str:
        """Bouton qui donne tout ce que la fenêtre peut tenir : tous les groupes si elle conduit, sinon les safrans (fenêtre
        du pilote)."""
        return "" if fenetre_admise(session.fenetre, FENETRES_CONDUITE) else GROUPE_SAFRANS

    def _liberer_commande(self, session: _Session, navire: str | None = None) -> None:
        """Poste fermé ou passé à un autre navire : ses groupes deviennent vacants."""
        navire = session.navire if navire is None else navire
        if navire and poste_commande.liberer(self._poste_commande(navire), session.fenetre_id):
            self._noter_commande(navire, None)
            if not self._arrete:
                self._diffuser_commande(navire)

    def _noter_commande(self, navire: str, session: _Session | None) -> None:
        """Changement du poste aux commandes : journal du serveur et événement des cabines du monde (journalisé, sans
        effet ; `session` : le poste qui a pressé, None s'il en part un)."""
        etat = self._poste_commande(navire)
        tenus = ", ".join(f"{groupe} {poste}" for groupe, poste in etat.groupes.items() if poste)
        self._journal(f"poste aux commandes de « {navire} » : {tenus or 'vacant'}")
        try:
            if navire in self.exercice.monde.modeles:
                self.exercice.monde.noter_cabine({"genre": "commande", "navire": navire,
                                                  "fenetre": "" if session is None else session.fenetre_id,
                                                  "groupes": dict(etat.groupes)})
        except Exception as panne:
            self._journal(f"poste aux commandes non journalisé : {panne!r}")

    def _verifier_commande(self, session: _Session, nom: str, quoi: str, requis: Iterable[str]) -> None:
        """ErreurProtocole si la fenêtre ne tient pas l'un des groupes requis (spectatrice pour ce groupe)."""
        etat = self._poste_commande(nom)
        manquants = [groupe for groupe in requis if etat.groupes.get(groupe) != session.fenetre_id]
        if manquants:
            vacant = all(not etat.groupes.get(groupe) for groupe in manquants)
            raise ErreurProtocole(f"{quoi} refusés : fenêtre spectatrice pour {', '.join(manquants)} "
                                  f"({'commande vacante' if vacant else 'tenu par un autre poste'}) ; "
                                  "prendre la commande d'abord")

    def _message_commande(self, nom: str) -> dict[str, Any]:
        """Message etat_commande du navire `nom`."""
        etat = self._poste_commande(nom)
        return {"type": ETAT_COMMANDE, "navire": nom, "groupes": dict(etat.groupes)}

    def _diffuser_commande(self, nom: str) -> None:
        """Qui tient quoi, envoyé aussitôt à toutes les fenêtres du navire `nom`."""
        sessions = [session for session in self._sessions.values() if session.role == ROLE_CABINE
                    and not session.terminee and session.navire == nom]
        if sessions:
            asyncio.get_running_loop().create_task(
                self._envoyer_a(sessions, encoder_ligne(self._message_commande(nom))))

    def _envoyer_commande(self, session: _Session) -> None:
        """Qui tient quoi sur le navire de la session (embarquement), seulement si quelqu'un tient quelque chose (sinon
        tout est vacant, ce que la fenêtre suppose d'elle-même, et les échanges d'une cabine restent ceux d'avant) ; rien à
        la tout-en-un, qui tient tout."""
        if session.role != ROLE_CABINE or not session.navire:
            return
        etat = self._poste_commande(session.navire)
        if etat.vacant() or FENETRE_TOUT_EN_UN in roles_fenetre(session.fenetre):
            return
        asyncio.get_running_loop().create_task(
            self._envoyer_a([session], encoder_ligne(self._message_commande(session.navire))))

    async def _commande(self, session: _Session, message: Mapping[str, Any], id_message: int | None) -> dict[str, Any]:
        """Prise de commande (`groupe` ; absent : tout ce que la fenêtre peut tenir) par une fenêtre qui peut conduire : règles
        de `poste_commande.appuyer`, transfert direct, sans accord."""
        lu = lire_client(message, COMMANDE)
        nom = self._navire_cabine(session, lu["navire"], COMMANDE, FENETRES_COMMANDE, "la prise de commande")
        bouton = lu["groupe"] or self._bouton_tout(session)
        if bouton != GROUPE_SAFRANS and not fenetre_admise(session.fenetre, FENETRES_CONDUITE):
            raise ErreurProtocole(f"{COMMANDE} refusé : la fenêtre « {_abreger(session.fenetre, LONGUEUR_MAX_NOM)} » ne "
                                  f"peut prendre que les safrans (bouton « {GROUPE_SAFRANS} »)")
        etat = self._poste_commande(nom)
        avant = etat.copie()
        try:
            poste_commande.appuyer(etat, bouton, session.fenetre_id)
        except ValueError:
            raise ErreurProtocole(f"{COMMANDE} : bouton « {_abreger(bouton, LONGUEUR_MAX_NOM)} » inconnu sur « {nom} » "
                                  f"(boutons : {', '.join(poste_commande.boutons_admis(etat))})") from None
        if etat != avant:
            self._noter_commande(nom, session)
            self._diffuser_commande(nom)
            asyncio.get_running_loop().create_task(self.diffuser_salle())
        return {"type": ACCUSE, "id": id_message}

    def _afficheur(self, session: _Session, message: Mapping[str, Any], id_message: int | None) -> dict[str, Any]:
        """0.16.0 : interrupteur d'un afficheur d'instrument du navire (toute fenêtre de cabine du navire), exercice
        lancé ; noté aussitôt dans le monde (journalisé)."""
        lu = lire_client(message, AFFICHEUR)
        nom = self._navire_cabine(session, lu["navire"], AFFICHEUR, tuple(roles_fenetre(session.fenetre)),
                                  "d'afficheur")
        instrument = lu["instrument"]
        if instrument not in AFFICHEURS:            # 0.31.0 : codes d'afficheur (gps, gyro…), pas les capteurs
            raise ErreurProtocole(f"afficheur : instrument « {_abreger(instrument, LONGUEUR_MAX_NOM)} » inconnu "
                                  f"({', '.join(AFFICHEURS)})")
        if self.salle.etat != EXERCICE_EN_COURS:
            raise ErreurProtocole("exercice en préparation : afficheurs réglés après le lancement")
        copie = "".join(c for c in lu["copie"] if c.isprintable())[:LONGUEUR_COPIE]
        pas = self.exercice.monde.regler_afficheur(nom, instrument, lu["marche"], copie)
        self._journal(f"{session.nom} : afficheur « {instrument}/{copie} » de « {nom} » "
                      f"{'allumé' if lu['marche'] else 'éteint'} (pas {pas})")
        return {"type": ACCUSE, "id": id_message}

    def _radar(self, session: _Session, message: Mapping[str, Any], id_message: int | None) -> dict[str, Any]:
        """J20 : réglages de l'émetteur-récepteur du radar de la fenêtre (émetteur TX A ou TX B, émission, échelle,
        impulsion, accord), appliqués au rayon suivant par son processus radar. Le radar de la fenêtre (un par fenêtre,
        comme deux radars sur une passerelle) est créé au premier message en émission, vidéo vers l'adresse de la
        session et `port_video` ; en veille sans radar, les réglages sont gardés pour son démarrage."""
        from pytheas.serveur.capteurs.radar import PORT_VIDEO_DEFAUT, Reglages, ServeurRadar
        from pytheas.serveur.capteurs.radar.antenne import antennes_du_navire
        from pytheas.serveur.capteurs.radar.processus import appliquer_reglages

        lu = lire_client(message, REGLAGES_RADAR)
        nom = self._navire_cabine(session, lu["navire"], REGLAGES_RADAR, FENETRES_RADAR, "de radar")
        radar = session.radar
        if radar is not None:
            antennes = radar.antennes
        else:
            try:                          # émetteurs du navire, ceux qu'installera son radar (fiche illisible : défaut)
                antennes = antennes_du_navire(self.exercice.navires[nom].donnees)
            except (ValueError, KeyError, TypeError):
                antennes = None
        demande: dict[str, Any] = {}
        if lu["emission"] is not None:
            demande["emission"] = lu["emission"]
        if lu["portee"] is not None:
            demande["portee_milles"] = round(lu["portee"] / 1852.0, 3)
        if lu["impulsion"] is not None:
            demande["impulsion_us"] = "auto" if lu["impulsion"] == 0 else round(lu["impulsion"] * 1e6, 3)
        if lu["emetteur"] is not None:
            demande["emetteur"] = int(lu["emetteur"])
        if lu["afc"] is not None:
            demande["afc"] = lu["afc"]
        if lu["accord"] is not None:
            demande["accord"] = lu["accord"]
        try:
            # Contrôlé sur les émetteurs du navire (mêmes échelles pour TX A et TX B) ; départ en veille.
            reglages = appliquer_reglages(session.reglages_radar or Reglages(emission=False), demande, antennes)
        except ValueError as panne:
            raise ErreurProtocole(f"radar : {panne}") from panne
        session.reglages_radar = reglages
        self._journal(f"{session.nom} : radar de « {nom} » : {demande}")
        if radar is not None:
            radar.commander(**demande)
        elif reglages.emission:
            pair = session.ecrivain.get_extra_info("peername")
            port = PORT_VIDEO_DEFAUT if lu["port_video"] is None else int(lu["port_video"])
            radar = ServeurRadar(nom, (pair[0], port), reglages, journal=self._journal)
            radar.installer(self.exercice)               # données fixes en file, ligne « radar de … » au journal
            session.radar = radar
            # Copie à l'écriture : le thread physique parcourt sans verrou la liste qu'il a lue (salle.py).
            self.salle.installations = [*self.salle.installations, radar.installer]
            self.salle.rappels_apres_pas = [*self.salle.rappels_apres_pas, radar.rappel]
            threading.Thread(target=radar.demarrer, name="radar-demarrage", daemon=True).start()
        return {"type": ACCUSE, "id": id_message}

    def _arreter_radar(self, session: _Session) -> None:
        """J20 : radar de la fenêtre retiré (fermeture de la session, autre navire) et arrêté dans un thread à part,
        qui écrit son bilan ; réglages oubliés (la fenêtre renvoie les siens pour le nouveau navire)."""
        radar, session.radar, session.reglages_radar = session.radar, None, None
        if radar is None:
            return
        self.salle.rappels_apres_pas = [r for r in self.salle.rappels_apres_pas if r != radar.rappel]
        self.salle.installations = [i for i in self.salle.installations if i != radar.installer]
        thread = threading.Thread(target=lambda: self._journal(radar.arreter()), name="radar-arret")
        thread.start()
        self._arrets_radar = [t for t in self._arrets_radar if t.is_alive()] + [thread]

    def _ais(self, session: _Session, message: Mapping[str, Any], id_message: int | None) -> dict[str, Any]:
        """0.16.0 : transpondeur AIS du navire de la cabine (en service, statut de navigation), exercice lancé ; noté
        aussitôt dans le monde (journalisé)."""
        lu = lire_client(message, AIS)
        nom = self._navire_cabine(session, lu["navire"], AIS, tuple(roles_fenetre(session.fenetre)),
                                  "de transpondeur AIS")
        statut = lu["statut"]
        if statut is not None and not 0 <= statut <= STATUT_AIS_MAX:
            raise ErreurProtocole(f"ais : statut de navigation {statut:g} hors de 0 à {STATUT_AIS_MAX}")
        voyage = lire_voyage_ais(lu)
        if self.salle.etat != EXERCICE_EN_COURS:
            raise ErreurProtocole("exercice en préparation : AIS réglé après le lancement")
        pas = self.exercice.monde.regler_ais(nom, lu["en_service"], None if statut is None else int(statut), voyage)
        self._journal(f"{session.nom} : AIS de « {nom} » : {self.exercice.monde.reglage_cabine(nom, 'ais')} "
                      f"(pas {pas})")
        return {"type": ACCUSE, "id": id_message}

    async def _eclairage(self, session: _Session, message: Mapping[str, Any],
                         id_message: int | None) -> dict[str, Any]:
        """Heure de l'exercice changée par l'instructeur (date et heure ISO 8601 ; null : début + temps écoulé), à tout
        moment : jour et nuit, marée, heure UTC à bord ; transition bornée à TRANSITION_ECLAIRAGE_MAX ; déposée dans le monde, salle diffusée."""
        lu = lire_client(message, ECLAIRAGE)
        transition = min(float(lu["transition"]), TRANSITION_ECLAIRAGE_MAX)
        debut = getattr(self.exercice, "debut", None)
        if lu["heure"] is None:
            decalage = 0.0
        else:
            if debut is None:
                raise ErreurProtocole("éclairage : exercice sans date de début")
            try:
                heure = lire_date(lu["heure"])
            except ValueError as panne:
                raise ErreurProtocole(f"éclairage : date « {_abreger(lu['heure'], LONGUEUR_MAX_NOM)} » : date ISO "
                                      "8601 avec fuseau attendue") from panne
            decalage = (heure - debut).total_seconds() - float(self._instantane.heure)
        self.exercice.monde.regler_eclairage(decalage, transition)
        self._journal(f"{session.nom} : heure de l'exercice : décalage {decalage:+.0f} s, transition {transition:g} s")
        await self.diffuser_salle()
        return {"type": ACCUSE, "id": id_message}

    def _signaler_panne_publication(self, panne: Exception) -> None:
        """Journalise une panne de publication, une seule fois tant que le même motif se répète."""
        texte = f"{panne.__class__.__name__} : {panne}"
        if texte != self._derniere_erreur_publication:
            self._derniere_erreur_publication = texte
            self._journal(f"publication des états impossible : {_abreger(texte)}")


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
            f"courant {reglages.courant_vitesse / NOEUD:.1f} nœuds au {degres(reglages.courant_direction):03d}°, "
            f"visibilité {reglages.visibilite / 1852.0:.2f} M, nuages {reglages.nuages:.2f}, pluie {reglages.pluie:.2f}")


def _adresse_texte(adresse: Any) -> str:
    if isinstance(adresse, tuple) and len(adresse) >= 2:
        return f"{adresse[0]}:{adresse[1]}"
    return str(adresse)

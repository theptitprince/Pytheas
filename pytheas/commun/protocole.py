# ETDEL © 2026 — protocole réseau v0 : messages entre le serveur de simulation et ses clients (Phileas, outils)
"""Protocole réseau v0 de Pytheas (jalon J1b) : seule définition des messages échangés.

Python calcule, Godot affiche : tout passe par le réseau, même sur un seul PC (§ 3). Le client Godot
(`phileas/reseau/client_pytheas.gd`) suit ce document à la lettre ; toute évolution passe par l'agent principal,
et PROTOCOLE augmente dès qu'un message existant ne se relit plus.

Transport
---------
- **TCP**, port PORT_TCP_DEFAUT du serveur : une session par client. Messages fiables dans les deux sens :
  présentation, description du monde, ordres, réglages de la simulation, accusés et erreurs.
- **UDP**, port PORT_UDP_DEFAUT du serveur : états publiés par le serveur toutes les `periode_etats` secondes
  d'horloge (perte tolérée, rien n'est renvoyé). Le client s'abonne en envoyant depuis sa socket UDP un
  datagramme « abonnement » qui porte son jeton de session, vers le port UDP du serveur ; le serveur envoie les
  états à l'adresse source de ce datagramme. Le client renouvelle l'abonnement toutes les PERIODE_ABONNEMENT
  secondes ; sans renouvellement pendant DUREE_ABONNEMENT secondes, il expire. Il prend fin avec la session TCP.

Codage
------
- Un message est un objet JSON (RFC 8259) en UTF-8, qui a un champ "type" (chaîne).
- TCP : un message par ligne, terminé par "\\n" ; une ligne fait au plus TAILLE_MAX_LIGNE octets.
- UDP : un message par datagramme, au plus TAILLE_MAX_DATAGRAMME octets.
- Nombres : NaN et infinis interdits ; une grandeur sans objet ou infinie (profondeur en eau profonde, route
  fond à l'arrêt) vaut null, de même qu'un nombre non fini de l'état (calcul divergent : voir etat). Les entiers
  (pas, id) restent sous 2⁵³ : Godot lit tous les nombres JSON en flottant.
- Unités SI ; angles en radians ; caps et routes dans [0, 2π[ ; positions dans le plan de calcul de la zone
  (n vers le Nord grille, e vers l'Est, en m ; § 4.7) et en WGS84 (lat, lon en degrés décimaux, positifs au
  Nord et à l'Est). Régimes en tr/s. L'affichage marin (nœuds, degrés et minutes, tr/min) est fait par les clients.
- Un champ inconnu est ignoré (ajout compatible) ; un "type" inconnu reçu par le serveur vaut une erreur.

Déroulement d'une session
-------------------------
1. client → serveur, TCP   bonjour
2. serveur → client, TCP   bienvenue, puis zone, puis navires (ou refus, puis fermeture)
3. client → serveur, UDP   abonnement, puis toutes les PERIODE_ABONNEMENT s
   serveur → client, UDP   etat, toutes les periode_etats s, tant que l'abonnement vit
4. client → serveur, TCP   ordres, simulation          serveur → client, TCP   accuse ou erreur
5. client → serveur, TCP   au_revoir, ou simple fermeture ; à son arrêt, le serveur envoie fin à chaque client.

Messages TCP du client
----------------------
bonjour      {"type": "bonjour", "protocole": 0, "client": "phileas", "version": "0.3.0", "role": "poste"}
             Premier message obligatoire. role : "poste" en J1b (instructeur, supervision, gnomon plus tard).
ordres       {"type": "ordres", "id": 12, "navire": "propre", "ordres": {"barre": 0.17, "regime": 1.2}}
             Ordres pour un navire de l'exercice ; seules les commandes présentes changent. Commandes connues :
             celles de la liste "commandes" du navire (message navires). Un nom de navire ou de commande
             inconnu, ou une valeur qui n'est pas un nombre fini, fait refuser tout le message (erreur, rien
             n'est appliqué). Une valeur hors limites est bornée (barre à ±barre_max, régime à
             [regime_min, regime_max]) ; l'accusé rend les valeurs retenues. Appliqués au début du pas suivant
             et journalisés avec son numéro (§ 4.8).
simulation   {"type": "simulation", "id": 13, "pause": true, "acceleration": 5.0}
             Champs facultatifs. acceleration dans ]0, 20] (ACCELERATION_MAX du serveur), sinon erreur.
au_revoir    {"type": "au_revoir"}          le serveur ferme la session.

"id" : entier ≥ 0 choisi par le client, rendu dans l'accusé ou l'erreur.

Messages TCP du serveur
-----------------------
bienvenue    {"type": "bienvenue", "protocole": 0, "serveur": "pytheas", "version": "0.3.0",
              "session": "<jeton : 32 caractères hexadécimaux>", "port_udp": 47301, "dt": 0.02,
              "periode_etats": 0.1, "scenario": {"nom": "essai_libre", "titre": "..."}, "navire_joue": "propre"}
refus        {"type": "refus", "message": "..."}     version de protocole différente, ou premier message
                                                     qui n'est pas bonjour ; le serveur ferme ensuite.
zone         {"type": "zone", "nom": "essai", "titre": "...", "synthetique": true,
              "centre": {"lat": 46.0, "lon": -6.0},
              "emprise": {"n_min": m, "n_max": m, "e_min": m, "e_max": m},
              "profondeur": null,                    null : eau profonde partout (J1b)
              "terres": [{"nom": "...", "points": [[n, e], ...]}],
                                                     polygones simples, fermés implicitement, sens quelconque
              "balises": [{"nom": "...", "genre": "cardinale_nord", "n": m, "e": m, "lat": deg, "lon": deg}],
              "attributions": ["..."]}               mentions de source à afficher (§ 9)
             genre (balisage AISM, région A) : un de GENRES_BALISES.
navires      {"type": "navires", "navires": [{
                 "nom": "propre", "modele": "kvlcc2", "titre": "KVLCC2", "type_navire": "...", "joue": true,
                 "Lpp": m, "B": m, "d": m,
                 "nombre_safrans": 1, "barre_max": rad, "vitesse_barre": rad/s,
                 "nombre_helices": 1, "regime_min": tr/s, "regime_max": tr/s,
                 "transmetteur": [{"position": "stop", "libelle": "Stop", "regime": tr/s}, ...],
                 "commandes": ["barre", "regime"]}]}
             transmetteur : positions du transmetteur d'ordres, régime croissant. regime_min vaut 0 en J1b
             (marche arrière à partir de J4).
accuse       {"type": "accuse", "id": 12, "ordres": {"barre": 0.17, "regime": 1.2}}
             "ordres" seulement en réponse à un message ordres : valeurs retenues après bornage.
erreur       {"type": "erreur", "id": 12, "message": "..."}      id null si le message fautif n'en avait pas.
fin          {"type": "fin", "message": "..."}                   arrêt du serveur ; il ferme ensuite.

Messages UDP
------------
abonnement   client → serveur   {"type": "abonnement", "session": "<jeton>"}
             Un jeton inconnu est ignoré sans réponse.
etat         serveur → client   {"type": "etat", "pas": 1234, "heure": 24.68, "pause": false,
                                 "acceleration": 1.0, "retard": 0.0, "navires": [{
                 "nom": "propre",
                 "n": m, "e": m, "lat": deg, "lon": deg,
                 "cap_grille": rad, "cap_vrai": rad,
                 "u": m/s, "v": m/s, "r": rad/s,        vitesses fond, repère navire (r > 0 : abattée sur tribord)
                 "vitesse_fond": m/s, "route_fond": rad | null (vraie ; null sous VITESSE_ROUTE_MIN),
                 "vitesse_surface": m/s,                norme de la vitesse relative à l'eau (u_r, v_r)
                 "barre_ordonnee": rad, "barres": [rad, ...],        barre réelle de chaque safran
                 "regime_ordonne": tr/s, "regimes": [tr/s, ...],     régime réel de chaque hélice
                 "alertes": []}]}                       ALERTES présentes, liste vide en temps normal
             heure = pas × dt (s de simulation). Le client écarte un état dont le pas est inférieur au
             dernier reçu (datagrammes déréglés) ; un pas égal est normal en pause.
             Si le calcul diverge, un nombre non fini de l'état (position, cap, vitesse, barre, régime…) est
             publié null, et l'état part quand même ; un poste peut écarter cet état et le signaler comme illisible.
"""

from __future__ import annotations

import json
import math
from typing import Any, Mapping

# --- Constantes -----------------------------------------------------------------------------------
PROTOCOLE = 0

# Ports par défaut du serveur (0 dans config_locale.toml : ces valeurs). Hors des ports enregistrés courants.
PORT_TCP_DEFAUT = 47300
PORT_UDP_DEFAUT = 47301

TAILLE_MAX_LIGNE = 65536         # octets, ligne TCP avec son "\n"
TAILLE_MAX_DATAGRAMME = 8192     # octets
PERIODE_ETATS = 0.1              # s d'horloge entre deux états publiés (10 Hz)
PERIODE_ABONNEMENT = 1.0         # s, renouvellement de l'abonnement UDP par le client
DUREE_ABONNEMENT = 5.0           # s sans renouvellement avant expiration
VITESSE_ROUTE_MIN = 0.01         # m/s : en dessous, la route fond n'a pas de sens (null)

# Types de messages.
BONJOUR = "bonjour"
BIENVENUE = "bienvenue"
REFUS = "refus"
ZONE = "zone"
NAVIRES = "navires"
ORDRES = "ordres"
SIMULATION = "simulation"
ACCUSE = "accuse"
ERREUR = "erreur"
AU_REVOIR = "au_revoir"
FIN = "fin"
ABONNEMENT = "abonnement"
ETAT = "etat"

TYPES_CLIENT_TCP = (BONJOUR, ORDRES, SIMULATION, AU_REVOIR)
TYPES_SERVEUR_TCP = (BIENVENUE, REFUS, ZONE, NAVIRES, ACCUSE, ERREUR, FIN)

# Balisage AISM, région A (§ 7) : couleurs et voyants sont dessinés par les clients.
GENRES_BALISES = (
    "laterale_babord", "laterale_tribord",
    "cardinale_nord", "cardinale_est", "cardinale_sud", "cardinale_ouest",
    "danger_isole", "eaux_saines", "speciale",
)

# Alertes d'un navire dans l'état publié.
A_TERRE = "a_terre"        # un point de la carène est dans un polygone de terre (pas d'échouement physique en J1b)
HORS_ZONE = "hors_zone"    # le milieu du navire est hors de l'emprise de la zone
ALERTES = (A_TERRE, HORS_ZONE)


_LONGUEUR_CITATION = 40   # caractères d'une valeur du client citée dans un motif d'erreur


class ErreurProtocole(ValueError):
    """Message mal formé, trop long ou non conforme au protocole."""


# --- Codage ---------------------------------------------------------------------------------------
def encoder(message: Mapping[str, Any]) -> bytes:
    """Message → JSON UTF-8 compact, sans fin de ligne. NaN et infinis refusés (ErreurProtocole)."""
    if not isinstance(message.get("type"), str):
        raise ErreurProtocole("message sans champ « type »")
    try:
        texte = json.dumps(message, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    except (TypeError, ValueError) as erreur:
        raise ErreurProtocole(f"message « {message.get('type')} » non codable : {erreur}") from erreur
    return texte.encode("utf-8")


def encoder_ligne(message: Mapping[str, Any]) -> bytes:
    """Message TCP : JSON suivi de "\\n", TAILLE_MAX_LIGNE octets au plus."""
    ligne = encoder(message) + b"\n"
    if len(ligne) > TAILLE_MAX_LIGNE:
        raise ErreurProtocole(f"ligne de {len(ligne)} octets (maximum {TAILLE_MAX_LIGNE})")
    return ligne


def encoder_datagramme(message: Mapping[str, Any]) -> bytes:
    """Message UDP : JSON seul, TAILLE_MAX_DATAGRAMME octets au plus."""
    donnees = encoder(message)
    if len(donnees) > TAILLE_MAX_DATAGRAMME:
        raise ErreurProtocole(f"datagramme de {len(donnees)} octets (maximum {TAILLE_MAX_DATAGRAMME})")
    return donnees


def decoder(donnees: bytes | str) -> dict[str, Any]:
    """Ligne TCP (avec ou sans "\\n") ou datagramme → message. ErreurProtocole s'il est mal formé."""
    if isinstance(donnees, bytes):
        try:
            donnees = donnees.decode("utf-8")
        except UnicodeDecodeError as erreur:
            raise ErreurProtocole("message qui n'est pas en UTF-8") from erreur
    try:
        message = json.loads(donnees, parse_constant=_constante_interdite, parse_float=_flottant_fini)
    except json.JSONDecodeError as erreur:
        raise ErreurProtocole(f"JSON invalide : {erreur.msg} (colonne {erreur.colno})") from erreur
    except ErreurProtocole:
        raise
    except ValueError as erreur:
        # Entier de plus de 4300 chiffres : limite de conversion des entiers de Python.
        raise ErreurProtocole("nombre démesuré") from erreur
    except RecursionError as erreur:
        # Imbrication au-delà de ce que tient l'analyseur JSON (quelques 10⁴ niveaux, sous TAILLE_MAX_LIGNE).
        raise ErreurProtocole("message trop imbriqué") from erreur
    if not isinstance(message, dict):
        raise ErreurProtocole("un message est un objet JSON")
    if not isinstance(message.get("type"), str):
        raise ErreurProtocole("message sans champ « type »")
    return message


def _constante_interdite(nom: str) -> Any:
    raise ErreurProtocole(f"constante {nom} interdite (NaN et infinis ne sont pas du JSON)")


def _flottant_fini(texte: str) -> float:
    # json lit 1e400 comme un infini : refusé comme les constantes Infinity et NaN.
    valeur = float(texte)
    if not math.isfinite(valeur):
        raise ErreurProtocole(f"nombre {texte[:20]} hors des flottants")
    return valeur


# --- Lecture des messages des clients -----------------------------------------------------------------
def est_nombre(valeur: Any) -> bool:
    """Nombre JSON fini (les booléens, que Python range parmi les entiers, n'en sont pas)."""
    if not isinstance(valeur, (int, float)) or isinstance(valeur, bool):
        return False
    try:
        return math.isfinite(valeur)
    except OverflowError:  # entier au-delà des flottants
        return False


def lire_id(message: Mapping[str, Any]) -> int | None:
    """Identifiant d'un message client : entier ≥ 0 (un flottant entier, venu de Godot, est accepté), sinon None."""
    valeur = message.get("id")
    if est_nombre(valeur) and valeur >= 0 and float(valeur).is_integer():
        return int(valeur)
    return None


def lire_bonjour(message: Mapping[str, Any]) -> tuple[str, str]:
    """(client, role) d'un bonjour conforme ; ErreurProtocole (motif du refus) sinon."""
    if message.get("type") != BONJOUR:
        raise ErreurProtocole(f"premier message attendu : {BONJOUR}")
    protocole = message.get("protocole")
    if not est_nombre(protocole) or protocole != PROTOCOLE:
        raise ErreurProtocole(f"protocole {_citer(protocole)} non pris en charge (serveur : protocole {PROTOCOLE})")
    client, role = message.get("client", ""), message.get("role", "poste")
    if not isinstance(client, str) or not isinstance(role, str):
        raise ErreurProtocole("bonjour : « client » et « role » sont des chaînes")
    return client, role


def lire_ordres(message: Mapping[str, Any]) -> tuple[str, dict[str, float]]:
    """(navire, ordres) d'un message ordres ; noms et bornes sont vérifiés par le serveur, qui connaît les navires."""
    navire, ordres = message.get("navire"), message.get("ordres")
    if not isinstance(navire, str) or not navire:
        raise ErreurProtocole("ordres : « navire » manquant")
    if not isinstance(ordres, dict) or not ordres:
        raise ErreurProtocole("ordres : « ordres » doit être un objet non vide")
    lus: dict[str, float] = {}
    for nom, valeur in ordres.items():
        if not est_nombre(valeur):
            raise ErreurProtocole(f"ordres : « {nom} » n'est pas un nombre fini")
        lus[nom] = float(valeur)
    return navire, lus


def lire_simulation(message: Mapping[str, Any]) -> tuple[bool | None, float | None]:
    """(pause, acceleration) d'un message simulation, None pour un champ absent ; bornes vérifiées par le serveur."""
    pause, acceleration = message.get("pause"), message.get("acceleration")
    if pause is not None and not isinstance(pause, bool):
        raise ErreurProtocole("simulation : « pause » doit valoir true ou false")
    if acceleration is not None and not est_nombre(acceleration):
        raise ErreurProtocole("simulation : « acceleration » doit être un nombre fini")
    if pause is None and acceleration is None:
        raise ErreurProtocole("simulation : ni « pause » ni « acceleration »")
    return pause, None if acceleration is None else float(acceleration)


def lire_abonnement(message: Mapping[str, Any]) -> str:
    """Jeton de session d'un datagramme d'abonnement."""
    session = message.get("session")
    if message.get("type") != ABONNEMENT or not isinstance(session, str):
        raise ErreurProtocole("abonnement attendu, avec son jeton « session »")
    return session


def _citer(valeur: Any) -> str:
    """Valeur d'un client citée dans un motif d'erreur : forme JSON d'un nombre, d'une chaîne, de true, false ou null
    (bornée à _LONGUEUR_CITATION caractères), sinon seulement « objet » ou « tableau ».

    Jamais repr() d'une valeur quelconque : json lit des tableaux imbriqués sur plus de niveaux que repr n'en
    parcourt (RecursionError).
    """
    if valeur is not None and not isinstance(valeur, (str, int, float)):     # bool est un int
        return "objet" if isinstance(valeur, Mapping) else "tableau"
    texte = json.dumps(valeur, ensure_ascii=False)
    return texte if len(texte) <= _LONGUEUR_CITATION else texte[:_LONGUEUR_CITATION - 1] + "…"


# --- Aides à la construction des messages du serveur ------------------------------------------------
def angle_0_2pi(angle: float) -> float:
    """Angle ramené dans [0, 2π[ (caps et routes publiés)."""
    resultat = math.fmod(angle, 2.0 * math.pi)
    if resultat < 0.0:
        resultat += 2.0 * math.pi
    return 0.0 if resultat >= 2.0 * math.pi else resultat


def erreur(message: str, id_message: int | None = None) -> dict[str, Any]:
    return {"type": ERREUR, "id": id_message, "message": message}


def refus(message: str) -> dict[str, Any]:
    return {"type": REFUS, "message": message}

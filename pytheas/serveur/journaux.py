# ETDEL © 2026 — journaux de session du serveur : dossier de session, écritures dans un thread, anomalies
"""Journaux de session du serveur de simulation : de quoi retrouver après coup les bogues logiciels ET les erreurs de
simulation, et rejouer une session au bit près (`pytheas.outils.rejouer`, § 4.8).

Dossier de session
------------------
À chaque lancement du serveur avec --scenario (sauf --sans-journaux), un dossier
`<[chemins] enregistrements>/sessions/AAAA-MM-JJ_hhmmss_<scenario>/` (heure locale du début ; suffixe « _2 », « _3 »…
si deux sessions du même scénario démarrent dans la même seconde). Le serveur l'annonce sur sa sortie standard, seule
sur sa ligne, avant la ligne PRET : `SESSION dossier=<chemin absolu>` (LIGNE_SESSION) ; le lanceur y écrit ses
propres journaux (`lanceur.log`, `poste.log`). Aucune session n'est effacée d'office : l'instructeur les supprime
quand il le souhaite (§ 10.3).

Fichiers (UTF-8, fins de ligne LF) :
- `session.json` : versions de Pytheas, de Python et de numpy, plateforme, ligne de commande, empreinte du code
  (« code » : `empreinte_code`, que le rejeu compare, car le code change en cours de jalon sans changer de version ;
  et `git describe --always --dirty` du dépôt quand il est disponible, pour information), scénario (chemin,
  empreinte SHA-256 et nom de sa copie dans le dossier), zone et navires (chemins et empreintes ; zone : aussi son
  édition, `edition_zone`, § 10.3 ; navires : aussi gain et contre-barre de départ de leur pilote), graine, dt, réglages
  de départ, heure de début. Complété à l'arrêt par « fin » (heure, pas, motif, code de sortie,
  lignes écrites, pertes, erreurs d'écriture) ; réécrit en entier (fichier temporaire, puis remplacement).
- `<scenario>.toml` : copie du scénario servi, que le rejeu recharge.
- `journal_ordres.jsonl` : un objet JSON par ligne, dans l'ordre d'application, chacun avec le numéro du pas au début
  duquel il a été appliqué (§ 4.8) : ordres `{"pas", "genre": "ordres", "navire", "ordres": {commande: valeur}}`
  (`Monde.journal`, ordres initiaux du scénario compris, au pas 0 ; toutes les commandes du navire, regime_<nom> et
  propulseur_<nom> compris, 0.5.0, barre_<nom>, pas_<nom> et drapeau_<nom>, 0.6.0 : les ordres sans suffixe y sont
  déjà développés par pièce nommée, `commandes.familles_modele`) et réglages d'environnement
  `{"pas", "genre": "environnement", "reglages": {champ: valeur}}` (`Monde.journal_environnement`, champs de
  `ReglagesEnvironnement`, J12 : facteur_rafale hors défaut, zones à part) ; J12 : zones d'environnement de
  l'instructeur `{"pas", "genre": "zones", "zones": [zone du protocole, SI]}` (`Monde.journal_zones`, le jeu complet),
  redéposées par le rejeu ; J6a : libérations d'un navire figé `{"pas", "genre": "liberation", "navire"}`
  (`Monde.journal_liberations`), redéposées par le rejeu ; J7 : ordres de feux de navigation
  `{"pas", "genre": "feux", "navire", "feux": {nom: 0 ou 1}}` (`Monde.journal_feux`), redéposés par le rejeu, et
  événements des cabines (`Monde.journal_cabines`, sans effet sur le monde, que le rejeu lit sans les redéposer) :
  signaux sonores `{"pas", "genre": "signal", "navire", "action", "motif", "fenetre"}` et points de vue de la vue
  extérieure `{"pas", "genre": "vue", "navire", "poste", "azimut", "site", "champ", "fenetre"}` ; 0.15.1 : marques de
  jour `{"pas", "genre": "marques", "navire", "marques"}` (`Monde.journal_marques`) et réglages du pilote automatique
  `{"pas", "genre": "pilote", "navire", "reglage": {champ: valeur}}` (`Monde.journal_pilote`, réglages retenus),
  redéposés par le rejeu ; réglages d'environnement : nuages et pluie écrits seulement hors de leur défaut (lignes de
  la 0.15.0 inchangées sous le temps par défaut) ; 0.15.2 : déplacements d'un navire par l'instructeur
  `{"pas", "genre": "deplacement", "navire", "n", "e", "cap_grille", "vitesse"}` (`Monde.journal_deplacements`,
  m, rad, m/s), redéposés par le rejeu ; acquittements des alarmes `{"pas", "genre": "acquittement", "navire",
  "alarme"}` (`Monde.journal_acquittements`, pas où l'acquittement a été noté, aussitôt, même en pause), redéposés par
  le rejeu, relevés après tous les autres genres : le pas d'un acquittement n'est jamais inférieur à celui des lignes
  du même relevé (il est noté au pas en cours), et le journal reste en pas croissants. 0.16.0 : réglages des cabines
  `{"pas", "genre": "reglage", "navire", "cle", "valeur"}` (« afficheurs_allumes » : liste ; « unites_principales » :
  liste, § 6.5 ; « ais » : {en_service, statut} ; `Monde.journal_reglages`) et heure d'éclairage `{"pas", "genre": "eclairage", "decalage", "transition"}`
  (`Monde.journal_eclairage`, s ; journalisée au pas où le monde la prend), relevés avec les acquittements dans l'ordre
  des pas, redéposés par le rejeu ; événements des cabines sans effet `{"pas", "genre": "commande", "navire", "fenetre", "groupes"}`
  (prise de commande) et `{"pas", "genre": "declenchement"}` (déclenchement du temps) ; 0.18.0 : PNJ ajoutés ou
  retirés en direct `{"pas", "genre": "pnj", "action", "description"}` (`Monde.journal_pnj` : pour un ajout, le
  navire du message pnj, son état de départ complet et ses ordres) et routes des PNJ `{"pas", "genre": "route",
  "navire", "route"}` (`Monde.journal_routes`, route canonique ou null), redéposés par le rejeu ; marée d'un monde
  réglée par l'instructeur `{"pas", "genre": "maree", "reglages": {"maree_coefficient", "maree_port", "maree_pm_h"}}`
  (`Monde.journal_maree`, réglages convertis), que le rejeu reconstruit par la même fabrique. Nombres écrits par repr :
  relus exactement. Portes d'écluse forcées fermées `{"pas", "genre": "portes", "forcees": [id triés]}` (`Monde.journal_portes`).
- `trace_etats.csv` : une ligne par navire et par seconde de simulation (pas multiples de PERIODE_TRACE / dt), plus
  l'état de départ (pas 0) et l'état final ; colonnes COLONNES_TRACE (unités dans leur nom). Séparateur virgule, point
  décimal, nombres écrits par repr (relus exactement) ; valeur non finie : champ vide ; plusieurs safrans, hélices ou
  alertes : valeurs séparées par une espace. Les grandeurs sont celles du message « etat » publié aux postes
  (`publication.message_etat`). `empreinte` : SHA-256 de l'état complet du navire (`EtatNavire.empreinte`), que le
  rejeu compare ; `retard_s` (surveillance du temps réel, ci-dessous) est la seule colonne qui ne se rejoue pas.
  Navire à hélices nommées (0.5.0) : `regime_ordonne_tr_min` est la moyenne des régimes ordonnés (comme l'état) ;
  régimes ordonnés par ligne d'arbres et propulseurs ne sont pas des colonnes (format de la 0.4.0 gardé) : ils sont
  dans journal_ordres.jsonl, dans l'empreinte (actionneurs) et dans la trace fine du rejeu. De même (0.6.0) pour un
  navire à safrans nommés (`barre_ordonnee_deg` : moyenne des barres ordonnées) et à pas variable
  (`regimes_reels_tr_min` : régime de la machine, 0 en drapeau) : barres ordonnées par safran, pas ordonnés et réels
  (actionneurs pas_<nom>), drapeaux et puissances ne sont pas des colonnes.
- `anomalies.jsonl` : un objet JSON par ligne, `{"horloge", "pas", "heure", "genre", ...}`, genres GENRES_ANOMALIES.
- `serveur.log` : copie de ce que le serveur écrit lui-même sur ses sorties (journal horodaté, annonce, PRET, bilan,
  erreurs de démarrage et d'arrêt) et, ligne à ligne, de la trace de chaque exception consignée dans anomalies.jsonl
  (exception de la boucle physique, d'une tâche asyncio ou du serveur), écrite avant le message d'arrêt qui y
  renvoie ; chaque ligne précédée de l'heure d'horloge. N'y sont pas : les avertissements de Python (numpy…) et les
  messages des journaux eux-mêmes (écriture impossible), qui ne vont que sur la sortie d'erreur.

Threads (§ 4.8)
---------------
Toutes les écritures sont faites par un thread à part (`Ecrivain`), jamais dans le thread physique ni dans la boucle
asyncio du réseau. Les autres threads ne font que déposer, sans attendre, dans une file bornée (CAPACITE_FILE) : une
sortie lente ou bloquée (disque plein, lecteur réseau figé) ne retient jamais la simulation ni le service ; file
pleine, le dépôt est perdu et compté (anomalie « journaux_pertes », et « pertes » de session.json : un journal des
ordres incomplet rend le rejeu non représentatif, ce que l'outil de rejeu signale). Une erreur d'écriture coupe le
seul fichier en cause (signalée une fois au journal du serveur) ; le service continue.
- Thread physique, après chaque pas (`apres_pas`) : relève les nouvelles entrées de `Monde.journal` et de
  `Monde.journal_environnement` (`relever`), et, tous les PERIODE_EXAMEN s de simulation, le dernier instantané
  publié (`ServeurReseau.dernier_instantane`) ; une panne de ce relevé est notée (anomalie « erreur_journaux ») et
  n'atteint jamais la boucle. Un dernier relevé est fait à l'arrêt, boucle arrêtée (`relever`, appelé par le
  serveur avant `fermer`) : un ordre ou un réglage appliqué au début du pas où la physique a levé une exception
  (avancer n'est pas allé jusqu'à apres_pas) est ainsi journalisé, et le rejeu peut reproduire l'exception.
- Thread d'écriture : met en forme (message « etat », empreintes), examine chaque instantané relevé (calcul non fini,
  entrée et sortie d'alerte), écrit la trace aux secondes rondes ; vide ses tampons dans les fichiers toutes les
  PERIODE_VIDAGE s d'horloge (et aussitôt pour une anomalie), par des écritures non tamponnées : ce qui est écrit est
  confié au système, et un processus tué ne perd que la dernière période. Ordre d'écriture fixe : le journal des
  ordres avant la trace, si bien qu'un état tracé n'a jamais d'ordre manquant.
- Surveillance du temps réel (thread à part, toutes les PERIODE_SURVEILLANCE s d'horloge) : heure de simulation due
  d'après l'horloge et l'accélération, moins l'heure atteinte par la boucle physique. Au-delà de SEUIL_RETARD :
  anomalie « retard_debut » ; fin quand il repasse sous la moitié du seuil (« retard_fin », retard maximal et durée).
  En pause, au premier relevé après une reprise et à chaque changement d'accélération, la référence est reprise sur
  l'heure atteinte. (Le « retard » des statistiques de la boucle, mesuré après le rattrapage, reste sous un pas.)

Coût (PC de développement, essai_libre) : `apres_pas` 0,24 µs par pas en moyenne dans le thread physique (dépôt tous
les dix pas compris), pour un pas de 120 µs ; dans le thread d'écriture, examen d'un instantané (message « etat »)
97 µs, ligne de trace 109 µs, empreinte 3 µs. À ×20, 6 s d'horloge, 3 essais : calcul moyen d'un pas
159 à 162 µs avec les journaux, 156 à 162 µs sans ; aucun écart mesurable.

Anomalies (`anomalies.jsonl`)
-----------------------------
calcul_non_fini (examen des instantanés : premier nombre non fini de l'état de chaque navire), exception_physique
(exception qui arrête la boucle physique, avec sa trace), exception_serveur (exception imprévue du serveur, avec sa
trace), erreur_reseau (exception d'une tâche asyncio, erreur interne du serveur réseau), retard_debut et retard_fin,
message_refuse (message
d'un client refusé, connexion refusée à la présentation), contact (J6a : événement de contact du monde,
`Monde.evenements` relevés après chaque pas par le thread physique : figeage, bouée touchée, appui sur une défense,
libération ; champs de l'événement, `pytheas.serveur.contacts`), alerte_entree et alerte_sortie (alertes du message « etat »,
examinées tous les PERIODE_EXAMEN s de simulation), journaux_pertes, erreur_journaux.
Celles du serveur réseau sont tirées de son journal (`classer_ligne_journal`, motifs de `pytheas.serveur.reseau`).
"""

from __future__ import annotations

import csv
import functools
import hashlib
import io
import json
import math
import platform
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
import traceback
from dataclasses import asdict, is_dataclass
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any, Callable, Iterable, Mapping, Sequence

from pytheas.commun.protocole import message_zone_environnement
from pytheas.commun.types import FACTEUR_RAFALE_NUL, NUAGES_DEFAUT, PLUIE_DEFAUT

if TYPE_CHECKING:
    from pytheas.serveur.boucle import BouclePhysique
    from pytheas.serveur.monde import Monde
    from pytheas.serveur.publication import Instantane
    from pytheas.serveur.scenario.exercice import Exercice

# --- Réglages ------------------------------------------------------------------------------------------
DOSSIER_SESSIONS = "sessions"         # sous-dossier de [chemins] enregistrements
LIGNE_SESSION = "SESSION dossier="    # préfixe de la ligne d'annonce du dossier, seule sur sa ligne avant PRET
FORMAT_SESSION = 1                    # format de session.json

SESSION = "session.json"
ORDRES = "journal_ordres.jsonl"
TRACE = "trace_etats.csv"
ANOMALIES = "anomalies.jsonl"
JOURNAL_SERVEUR = "serveur.log"
# Ordre d'écriture des fichiers à chaque vidage : le journal des ordres avant la trace qui en dépend.
ORDRE_FICHIERS = (ORDRES, ANOMALIES, TRACE, JOURNAL_SERVEUR)

PERIODE_TRACE = 1.0          # s de simulation entre deux lignes de trace
# s de simulation entre deux examens d'instantané (alertes, calcul non fini) : la période des états publiés
# (PERIODE_ETATS), pour qu'une alerte vue en cabine (0,1 s suffit) soit au journal.
PERIODE_EXAMEN = 0.1
PERIODE_VIDAGE = 1.0         # s d'horloge entre deux vidages des tampons dans les fichiers
CAPACITE_FILE = 20_000       # dépôts en attente au plus ; au-delà, perdus et comptés
DELAI_FERMETURE = 5.0        # s d'horloge accordées au thread d'écriture pour finir à l'arrêt
DELAI_GIT = 5.0              # s d'horloge accordées à git describe (empreinte du code)
PERIODE_SURVEILLANCE = 0.05  # s d'horloge entre deux relevés de la surveillance du temps réel
# s de simulation : dix pas de 20 ms. Choix d'exploitation : cette surveillance mesure en service normal un retard
# maximal de 19 à 21 ms à ×1 (un pas : l'heure due avance continûment, l'heure atteinte par pas entiers) et de 32 à
# 38 ms à ×20 (PC de développement, essai_libre, 6 s d'horloge, 3 essais par accélération) ;
# un retard de dix pas est un incident, pas une gigue.
SEUIL_RETARD = 0.2

COLONNES_TRACE = (
    "pas", "heure_s", "navire", "n_m", "e_m", "lat_deg", "lon_deg", "cap_vrai_deg", "u_m_s", "v_m_s", "r_deg_min",
    "vitesse_fond_nd", "barre_ordonnee_deg", "barres_reelles_deg", "regime_ordonne_tr_min", "regimes_reels_tr_min",
    "alertes", "retard_s", "empreinte",
)
COLONNES_NON_REJOUEES = ("retard_s",)     # mesures d'horloge : seule différence admise au rejeu

GENRES_ANOMALIES = (
    "calcul_non_fini", "exception_physique", "exception_serveur", "erreur_reseau", "retard_debut", "retard_fin",
    "message_refuse", "alerte_entree",
    "alerte_sortie", "journaux_pertes", "erreur_journaux", "contact",
)

# Lignes du journal du serveur réseau qui sont des anomalies (`pytheas.serveur.reseau`) : motif, genre.
_CLASSEMENT: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"erreur interne du serveur"), "erreur_reseau"),
    (re.compile(r"^publication des états impossible : "), "erreur_reseau"),
    (re.compile(r"^session \d+ \(.*\) : erreur : "), "message_refuse"),
    (re.compile(r"^connexion \d+ \(.*\) refusée : "), "message_refuse"),
)

_NOMS_ETA = ("n", "e", "d", "phi", "theta", "psi_g")
_NOMS_NU = ("u", "v", "w", "p", "q", "r")
_FIN = object()               # dernier élément de la file du thread d'écriture


# --- Aides ---------------------------------------------------------------------------------------------
def horodatage(instant: datetime | None = None) -> str:
    """Heure d'horloge locale « AAAA-MM-JJ hh:mm:ss.mmm » des lignes de journal."""
    instant = datetime.now() if instant is None else instant
    return instant.strftime("%Y-%m-%d %H:%M:%S.") + f"{instant.microsecond // 1000:03d}"


def horloge_iso(instant: datetime | None = None) -> str:
    """Heure d'horloge locale ISO 8601 avec son décalage horaire (« 2026-10-27T00:12:03.123+01:00 »)."""
    instant = datetime.now().astimezone() if instant is None else instant.astimezone()
    return instant.isoformat(timespec="milliseconds")


def json_ligne(objet: Mapping[str, Any]) -> str:
    """Objet JSON sur une ligne, terminé par "\\n" ; un nombre non fini (interdit en JSON) devient sa chaîne."""
    try:
        texte = json.dumps(objet, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    except ValueError:
        texte = json.dumps(_sans_non_finis(objet), ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return texte + "\n"


def _sans_non_finis(valeur: Any) -> Any:
    if isinstance(valeur, float) and not math.isfinite(valeur):
        return repr(valeur)
    if isinstance(valeur, Mapping):
        return {cle: _sans_non_finis(element) for cle, element in valeur.items()}
    if isinstance(valeur, (list, tuple)):
        return [_sans_non_finis(element) for element in valeur]
    return valeur


def empreinte_fichier(chemin: Path) -> str | None:
    """SHA-256 du contenu de `chemin` ; None s'il est illisible."""
    try:
        return hashlib.sha256(Path(chemin).read_bytes()).hexdigest()
    except OSError:
        return None


def edition_zone(chemin_zone: Path) -> dict[str, Any]:
    """§ 10.3 : édition de la zone : {"editions": {cellule: EDTN} des cellules S-57 publiées du paquet (lues dans
    leur rendu), "empreinte_paquet": empreinte de paquet/empreinte.toml} ; vides pour une zone sans paquet."""
    import tomllib

    from pytheas.commun.bibliotheque import dossier_paquet

    dossier = dossier_paquet(chemin_zone)
    try:
        paquet = tomllib.loads((dossier / "empreinte.toml").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return _edition_pyramide(dossier)
    editions = {}
    for publie in paquet.get("publies", []):
        if isinstance(publie, dict) and publie.get("role") == "carte_s57":
            try:
                rendu = json.loads((dossier / str(publie.get("chemin", ""))).read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            editions[str(rendu.get("cellule", ""))] = str(rendu.get("edition", ""))
    return {"editions": dict(sorted(editions.items())), "empreinte_paquet": str(paquet.get("empreinte", ""))}


def _edition_pyramide(dossier: Path) -> dict[str, Any]:
    """Monde en pyramide : `paquet.json` à la racine de la zone (« version », « cellules » {nom: {"edition"}}) ;
    vides s'il manque ou est illisible."""
    try:
        paquet = json.loads((dossier / "paquet.json").read_text(encoding="utf-8"))
        cellules = {str(nom): str(c.get("edition", "")) for nom, c in paquet.get("cellules", {}).items()}
        return {"editions": dict(sorted(cellules.items())), "empreinte_paquet": str(paquet.get("version", ""))}
    except (OSError, ValueError, AttributeError):
        return {"editions": {}, "empreinte_paquet": ""}


@functools.lru_cache(maxsize=1)
def empreinte_code() -> dict[str, Any]:
    """Empreinte du code de Pytheas qui tourne, notée dans session.json (« code ») et comparée par le rejeu : le code
    change en cours de jalon sans changer de numéro de version, et un rejeu fait avec un autre code diverge sans
    défaut de déterminisme (§ 4.8). {"methode", "empreinte", "git"} :
    - exécutable figé (PyInstaller) : méthode « executable », SHA-256 de l'exécutable (il porte les modules Python) ;
    - sinon : méthode « sources », SHA-256 des fichiers .py du paquet pytheas, pris dans l'ordre de leur chemin
      relatif (chemin en UTF-8, octet nul, contenu, octet nul) ;
    - git : `git describe --always --dirty` du dépôt qui contient le paquet (pour information, non comparé), None hors
      d'un dépôt, sans git, ou sans réponse en DELAI_GIT s.
    Calculée une fois par processus : environ 40 ms au démarrage du serveur, git compris (0,5 Mo de sources, PC de
    développement)."""
    if getattr(sys, "frozen", False):
        return {"methode": "executable", "empreinte": empreinte_fichier(Path(sys.executable)), "git": None}
    import pytheas

    paquet = Path(pytheas.__file__).resolve().parent
    condensat = hashlib.sha256()
    try:
        for chemin in sorted(paquet.rglob("*.py"), key=lambda c: c.relative_to(paquet).as_posix()):
            condensat.update(chemin.relative_to(paquet).as_posix().encode("utf-8") + b"\0")
            condensat.update(chemin.read_bytes() + b"\0")
        empreinte: str | None = condensat.hexdigest()
    except OSError:
        empreinte = None
    return {"methode": "sources", "empreinte": empreinte, "git": _git_describe(paquet.parent)}


def _git_describe(racine: Path) -> str | None:
    """`git describe --always --dirty` du dépôt `racine` ; None s'il n'y en a pas ou que git ne répond pas."""
    if not (racine / ".git").exists():
        return None
    try:
        resultat = subprocess.run(["git", "-C", str(racine), "describe", "--always", "--dirty"], capture_output=True,
                                  text=True, encoding="utf-8", errors="replace", timeout=DELAI_GIT,
                                  stdin=subprocess.DEVNULL,
                                  creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except (OSError, subprocess.SubprocessError):
        return None
    return (resultat.stdout.strip() or None) if resultat.returncode == 0 else None


def nom_dossier_session(scenario: str, debut: datetime) -> str:
    """« AAAA-MM-JJ_hhmmss_<scenario> », le scénario réduit aux lettres, chiffres, « - » et « _ »."""
    propre = re.sub(r"[^0-9A-Za-z_-]+", "_", scenario).strip("_") or "scenario"
    return f"{debut:%Y-%m-%d_%H%M%S}_{propre}"


def creer_dossier_session(dossier_sessions: Path, scenario: str, debut: datetime | None = None) -> Path:
    """Crée le dossier d'une nouvelle session dans `dossier_sessions` ; OSError s'il ne peut pas être créé."""
    debut = datetime.now() if debut is None else debut
    dossier_sessions = Path(dossier_sessions)
    dossier_sessions.mkdir(parents=True, exist_ok=True)
    base = nom_dossier_session(scenario, debut)
    for rang in range(1, 1000):
        dossier = dossier_sessions / (base if rang == 1 else f"{base}_{rang}")
        try:
            dossier.mkdir()
        except FileExistsError:
            continue
        return dossier.resolve()
    raise OSError(f"{dossier_sessions} : déjà 999 sessions « {base} »")


def classer_ligne_journal(texte: str) -> str | None:
    """Genre d'anomalie d'une ligne du journal du serveur réseau, None si ce n'en est pas une."""
    for motif, genre in _CLASSEMENT:
        if motif.search(texte):
            return genre
    return None


def _nombre(valeur: float | None) -> str:
    """Nombre de la trace : repr (relu exactement), champ vide pour une valeur absente ou non finie."""
    if valeur is None:
        return ""
    valeur = float(valeur)
    return repr(valeur) if math.isfinite(valeur) else ""


def _degres(valeur: float | None, facteur: float = 1.0) -> str:
    return "" if valeur is None else _nombre(math.degrees(valeur) * facteur)


def lignes_trace(exercice: Exercice, instantane: Instantane, retard: float = 0.0,
                 message: Mapping[str, Any] | None = None) -> list[list[str]]:
    """Lignes de `trace_etats.csv` (COLONNES_TRACE) des navires d'un instantané, dans l'ordre du scénario.

    `message` : message « etat » de cet instantané s'il est déjà construit (`publication.message_etat`).
    """
    from pytheas.banc_essais.manoeuvres import NOEUD
    from pytheas.serveur.publication import message_etat

    if message is None:
        message = message_etat(exercice, instantane, False, 1.0, 0.0)
    lignes = []
    for navire in message["navires"]:
        etat = instantane.etats[navire["nom"]]
        vitesse = navire["vitesse_fond"]
        regime = navire["regime_ordonne"]
        lignes.append([
            str(int(instantane.numero_pas)), _nombre(instantane.heure), navire["nom"],
            _nombre(navire["n"]), _nombre(navire["e"]), _nombre(navire["lat"]), _nombre(navire["lon"]),
            _degres(navire["cap_vrai"]), _nombre(navire["u"]), _nombre(navire["v"]), _degres(navire["r"], 60.0),
            _nombre(None if vitesse is None else vitesse / NOEUD),
            _degres(navire["barre_ordonnee"]), " ".join(_degres(barre) for barre in navire["barres"]),
            _nombre(None if regime is None else regime * 60.0),
            " ".join(_nombre(None if r is None else r * 60.0) for r in navire["regimes"]),
            " ".join(navire["alertes"]), _nombre(retard), etat.empreinte(),
        ])
    return lignes


def texte_csv(lignes: Iterable[Sequence[str]]) -> str:
    """Lignes CSV (virgule, guillemets si besoin, fin de ligne LF)."""
    tampon = io.StringIO()
    csv.writer(tampon, lineterminator="\n").writerows(lignes)
    return tampon.getvalue()


def champs_non_finis(etat: Any, variables: Sequence[str] = ()) -> list[str]:
    """Noms des composantes non finies de l'état d'un navire (η, ν, actionneurs), liste vide s'il est fini."""
    import numpy as np

    noms = []
    for tableau, etiquettes in ((etat.eta, _NOMS_ETA), (etat.nu, _NOMS_NU), (etat.actionneurs, tuple(variables))):
        valeurs = np.asarray(tableau, dtype=float)
        for indice in np.flatnonzero(~np.isfinite(valeurs)):
            noms.append(etiquettes[indice] if indice < len(etiquettes) else f"#{indice}")
    return noms


# --- Écritures dans un thread -------------------------------------------------------------------------
def _ecrire_octets(flux: Any, octets: bytes) -> None:
    """Écrit tous les octets dans un fichier ouvert sans tampon (FileIO) ; OSError si le système refuse."""
    vue = memoryview(octets)
    while vue:
        ecrits = flux.write(vue)
        if not ecrits:
            raise OSError("écriture sans effet")
        vue = vue[ecrits:]


class Ecrivain:
    """Fichiers texte d'un dossier, écrits par un thread à part (« journaux » du serveur et du lanceur).

    Depuis n'importe quel thread : `ecrire` (lignes déjà mises en forme) et `executer` (travail fait dans le thread
    d'écriture, qui écrit par `ajouter`) déposent sans attendre dans une file de `capacite` éléments ; file pleine ou
    écrivain fermé, le dépôt est perdu et compté (`pertes`). Le thread vide ses tampons toutes les `periode` s, aussitôt
    après un dépôt urgent, et à la fermeture, fichier par fichier dans l'ordre `ordre` (les autres ensuite), par des
    écritures non tamponnées (`open(..., "ab", buffering=0)`) : rien ne reste dans le processus entre deux vidages, et
    un thread retenu par une écriture qui ne revient pas ne peut pas bloquer la fin de l'interpréteur sur le verrou
    d'un tampon. Une erreur d'écriture coupe le fichier en cause (`erreurs`), signalée une fois par `signaler`.
    """

    def __init__(self, dossier: Path, nom: str = "journaux", ordre: Sequence[str] = (),
                 signaler: Callable[[str], None] | None = None,
                 sur_pertes: Callable[[dict[str, int]], None] | None = None,
                 capacite: int = CAPACITE_FILE, periode: float = PERIODE_VIDAGE) -> None:
        self.dossier = Path(dossier)
        self._signaler = signaler
        self._sur_pertes = sur_pertes
        self._periode = periode
        self._file: queue.Queue[Any] = queue.Queue(capacite)
        self._verrou = threading.Lock()
        self._pertes: dict[str, int] = {}
        self._pertes_signalees: dict[str, int] = {}
        self._ferme = False
        self._fin_deposee = False
        self._termine = threading.Event()
        self._fermeture: Callable[[], None] | None = None
        # Thread d'écriture seulement :
        self._tampons: dict[str, list[str]] = {fichier: [] for fichier in ordre}
        self._flux: dict[str, Any] = {}
        self._urgent = False
        self.lignes: dict[str, int] = {}          # lignes écrites, par fichier
        self.erreurs: dict[str, str] = {}         # première erreur d'écriture, par fichier (fichier coupé)
        self.pannes_travail = 0                   # travaux en erreur
        self._thread = threading.Thread(target=self._executer, name=nom, daemon=True)
        self._thread.start()

    # --- Dépôts (tout thread) ------------------------------------------------------------------------
    def ecrire(self, fichier: str, texte: str, urgent: bool = False) -> bool:
        """Dépose du texte (lignes complètes) pour `fichier` ; False s'il est perdu."""
        return self._deposer((fichier, texte, urgent), fichier)

    def executer(self, travail: Callable[[], None], fichier: str) -> bool:
        """Dépose un travail fait dans le thread d'écriture ; `fichier` : celui à qui compter une perte."""
        return self._deposer(travail, fichier)

    def _deposer(self, element: Any, fichier: str) -> bool:
        if not self._ferme:
            try:
                self._file.put_nowait(element)
                return True
            except queue.Full:
                pass
        with self._verrou:
            self._pertes[fichier] = self._pertes.get(fichier, 0) + 1
        return False

    @property
    def pertes(self) -> dict[str, int]:
        """Dépôts perdus (file pleine ou écrivain fermé), par fichier."""
        with self._verrou:
            return dict(self._pertes)

    # --- Thread d'écriture ---------------------------------------------------------------------------------
    def ajouter(self, fichier: str, texte: str, urgent: bool = False) -> None:
        """Thread d'écriture seulement (travaux) : texte à écrire au prochain vidage."""
        self._tampons.setdefault(fichier, []).append(texte)
        self._urgent = self._urgent or urgent

    def _executer(self) -> None:
        echeance = time.monotonic() + self._periode
        try:
            while True:
                try:
                    element = self._file.get(timeout=max(0.0, echeance - time.monotonic()))
                except queue.Empty:
                    element = None
                if element is _FIN:
                    while True:                      # ce qui a été déposé avant la fermeture
                        try:
                            reste = self._file.get_nowait()
                        except queue.Empty:
                            break
                        if reste is not _FIN:
                            self._traiter(reste)
                    if self._fermeture is not None:
                        self._traiter(self._fermeture)
                    self.vider()
                    return
                if element is not None:
                    self._traiter(element)
                if self._urgent or time.monotonic() >= echeance:
                    self.vider()
                    echeance = time.monotonic() + self._periode
        finally:
            for flux in self._flux.values():
                try:
                    flux.close()
                except OSError:
                    pass
            self._termine.set()

    def _traiter(self, element: Any) -> None:
        if isinstance(element, tuple):
            self.ajouter(*element)
            return
        try:
            element()
        except Exception as panne:            # un travail en erreur ne coupe jamais l'écrivain
            self.pannes_travail += 1
            if self.pannes_travail == 1 and self._signaler is not None:
                self._signaler(f"journaux : travail en erreur ({panne!r}) ; les suivants ne sont plus signalés")
            self.ajouter(ANOMALIES, json_ligne({"horloge": horloge_iso(), "pas": None, "heure": None,
                                                 "genre": "erreur_journaux", "lieu": "thread d'écriture",
                                                 "message": repr(panne), "trace": traceback.format_exc()}),
                         urgent=True)

    def vider(self) -> None:
        """Thread d'écriture seulement : écrit les tampons dans les fichiers (voir la docstring de la classe)."""
        self._urgent = False
        if self._sur_pertes is not None:
            pertes = self.pertes
            nouvelles = {fichier: n - self._pertes_signalees.get(fichier, 0) for fichier, n in pertes.items()
                         if n > self._pertes_signalees.get(fichier, 0)}
            if nouvelles:
                self._pertes_signalees = pertes
                try:
                    self._sur_pertes(nouvelles)
                except Exception:
                    pass
        for fichier, morceaux in self._tampons.items():
            if not morceaux:
                continue
            texte = "".join(morceaux)
            morceaux.clear()
            if fichier in self.erreurs:
                continue
            try:
                flux = self._flux.get(fichier)
                if flux is None:
                    flux = self._flux[fichier] = open(self.dossier / fichier, "ab", buffering=0)
                _ecrire_octets(flux, texte.encode("utf-8", errors="replace"))
            except (OSError, ValueError) as panne:
                self.erreurs[fichier] = f"{panne.__class__.__name__} : {panne}"
                if self._signaler is not None:
                    self._signaler(f"journaux : écriture de {self.dossier / fichier} impossible ({panne}) ; "
                                   "ce fichier n'est plus écrit")
                continue
            self.lignes[fichier] = self.lignes.get(fichier, 0) + texte.count("\n")

    # --- Fermeture -------------------------------------------------------------------------------------
    def fermer(self, delai: float = DELAI_FERMETURE, fermeture: Callable[[], None] | None = None) -> bool:
        """Fait écrire ce qui est déposé (puis `fermeture`, travail du thread d'écriture), ferme les fichiers ; attend
        `delai` s au plus. False si le thread n'a pas fini (écriture bloquée) : il est alors abandonné."""
        limite = time.monotonic() + delai
        if not self._ferme:
            self._fermeture = fermeture
            self._ferme = True                # plus aucun dépôt accepté
        if not self._fin_deposee:             # file pleine d'un écrivain bloqué : réessayé au prochain appel
            try:
                self._file.put(_FIN, timeout=delai)
            except queue.Full:
                return False
            self._fin_deposee = True
        return self._termine.wait(max(0.0, limite - time.monotonic()))

    @property
    def termine(self) -> bool:
        return self._termine.is_set()


# --- Journaux d'une session du serveur ------------------------------------------------------------------
def chemin_scenario_option(scenario: str | Path) -> Path:
    """Fichier .toml désigné par l'option --scenario (nom dans la bibliothèque ou chemin), comme `charger_exercice`."""
    from pytheas.commun.bibliotheque import chemin_scenario

    chemin = Path(scenario)
    return chemin.resolve() if chemin.suffix == ".toml" else chemin_scenario(str(scenario))


def chemin_zone_option(exercice: Exercice, zone: str | Path | None) -> Path:
    """zone.toml de l'exercice : celui de l'option --zone si c'est un chemin, sinon celui de la bibliothèque."""
    from pytheas.commun.bibliotheque import FICHIER_MONDE, chemin_zone

    if zone is not None and (Path(zone).suffix == ".toml" or Path(zone).name == FICHIER_MONDE):
        return Path(zone).resolve()
    return chemin_zone(str(zone) if zone is not None else exercice.zone.nom)


def empreinte_zone(chemin: Path) -> str | None:
    """Empreinte de la zone notée dans session.json : SHA-256 de zone.toml ; zone livrée par le monde (monde.json) :
    empreinte de tous les fichiers que le serveur emploie et publie (`Zone.paquet`) ; None si elle est illisible."""
    from pytheas.commun.bibliotheque import FICHIER_MONDE
    from pytheas.commun.zone import charger_zone

    if Path(chemin).name != FICHIER_MONDE:
        return empreinte_fichier(chemin)
    try:
        return charger_zone(chemin).paquet["empreinte"]
    except ValueError:
        return None


def decrire_session(exercice: Exercice, scenario: str | Path, zone: str | Path | None,
                    ligne_de_commande: Sequence[str], reglages: Mapping[str, Any], debut: datetime) -> dict[str, Any]:
    """Contenu de session.json au démarrage (sans « fin »)."""
    import numpy as np

    import pytheas
    from pytheas.commun.bibliotheque import chemin_navire

    chemin_scenario = chemin_scenario_option(scenario)
    chemin_zone = chemin_zone_option(exercice, zone)
    navires = []
    for nom, navire in exercice.navires.items():
        # Modèle donné par le chemin de son navire.toml (lire_navire l'admet) ou par son nom dans la bibliothèque.
        modele = Path(navire.modele_bibliotheque)
        chemin = modele.resolve() if modele.suffix == ".toml" else chemin_navire(navire.modele_bibliotheque)
        # Réglages de départ du pilote (fiche du navire, § 6.9), repris par le rejeu même si la fiche change ensuite.
        pilote = exercice.monde.parametres_pilote[nom]
        navires.append({"nom": nom, "modele": navire.modele_bibliotheque, "joue": navire.joue, "chemin": str(chemin),
                        "empreinte": empreinte_fichier(chemin),
                        "pilote": {"gain": pilote.gain, "contre_barre": pilote.contre_barre}})
    return {
        "format": FORMAT_SESSION,
        "pytheas": pytheas.__version__,
        "python": sys.version,
        "numpy": np.__version__,
        "plateforme": platform.platform(),
        "executable": sys.executable,
        "fige": bool(getattr(sys, "frozen", False)),
        "code": dict(empreinte_code()),
        "ligne_de_commande": list(ligne_de_commande),
        "debut": horloge_iso(debut),
        "scenario": {"nom": exercice.nom, "titre": exercice.titre, "option": str(scenario),
                     "chemin": str(chemin_scenario), "empreinte": empreinte_fichier(chemin_scenario),
                     "copie": chemin_scenario.name},
        "zone": {"nom": exercice.zone.nom, "option": None if zone is None else str(zone), "chemin": str(chemin_zone),
                 "empreinte": empreinte_zone(chemin_zone), **edition_zone(chemin_zone)},
        "navires": navires,
        "navire_joue": exercice.navire_joue,
        "graine": exercice.graine,
        # 0.22.0 : date et heure UTC du début de l'exercice (marée, courants), reprise par le rejeu (option --debut).
        "date_exercice": exercice.debut.isoformat().replace("+00:00", "Z") if getattr(exercice, "debut", None)
        else None,
        "dt": float(exercice.monde.dt),
        "periode_trace": PERIODE_TRACE,
        **dict(reglages),
    }


class JournauxSession:
    """Journaux d'une session du serveur, dans son dossier (voir la docstring du module)."""

    def __init__(self, dossier: Path, exercice: Exercice, description: Mapping[str, Any],
                 signaler: Callable[[str], None] | None = None) -> None:
        self.dossier = Path(dossier)
        self.exercice = exercice
        self.description = dict(description)
        self._monde = exercice.monde
        self._dt = float(exercice.monde.dt)
        self._pas_trace = max(1, round(PERIODE_TRACE / self._dt))
        self._pas_examen = max(1, round(PERIODE_EXAMEN / self._dt))
        self._signaler = signaler
        self._ecrivain = Ecrivain(self.dossier, "journaux-session", ORDRE_FICHIERS, signaler, self._noter_pertes)
        self._ecrivain.ecrire(TRACE, texte_csv([COLONNES_TRACE]))
        self._lire_instantane: Callable[[], Instantane] | None = None
        # Thread physique :
        self._vus_ordres = 0
        self._vus_environnement = 0
        self._vus_zones = 0                 # J12 : zones d'environnement de l'instructeur
        self._vus_portes = 0                # portes d'écluse forcées fermées par l'instructeur
        self._vus_maree = 0                 # marée d'un monde réglée par l'instructeur
        self._vus_liberations = 0
        self._vus_deplacements = 0
        self._vus_acquittements = 0
        self._vus_reglages = 0                  # 0.16.0
        self._vus_eclairage = 0
        self._vus_evenements = 0
        self._vus_feux = 0
        self._vus_cabines = 0
        self._vus_marques = 0
        self._vus_pilote = 0
        self._vus_routes = 0              # 0.18.0
        self._vus_pnj = 0
        self._pannes_releve: set[str] = set()
        # Thread d'écriture :
        self._alertes: dict[str, frozenset[str]] = {}
        self._non_finis: set[str] = set()
        self._dernier_pas_trace = -1
        self.ordres = 0
        self.reglages = 0
        # Surveillance du temps réel :
        self.retard = 0.0
        self.retard_max = 0.0
        self._arret_surveillance = threading.Event()
        self._surveillance: threading.Thread | None = None
        self._ferme = False

    @classmethod
    def creer(cls, enregistrements: Path, exercice: Exercice, scenario: str | Path, zone: str | Path | None,
              ligne_de_commande: Sequence[str], reglages: Mapping[str, Any],
              signaler: Callable[[str], None] | None = None) -> JournauxSession:
        """Crée le dossier de session, y copie le scénario et écrit session.json ; OSError si le dossier ou ses
        premiers fichiers ne peuvent pas être écrits (le dossier commencé est alors laissé)."""
        debut = datetime.now()
        dossier = creer_dossier_session(Path(enregistrements) / DOSSIER_SESSIONS, exercice.nom, debut)
        description = decrire_session(exercice, scenario, zone, ligne_de_commande, reglages, debut)
        shutil.copyfile(description["scenario"]["chemin"], dossier / description["scenario"]["copie"])
        _ecrire_json(dossier / SESSION, description)
        for fichier in (ORDRES, ANOMALIES):        # présents même vides : pas d'ordre, pas d'anomalie
            (dossier / fichier).touch()
        return cls(dossier, exercice, description, signaler)

    # --- Dépôts ----------------------------------------------------------------------------------------
    def ligne(self, texte: str) -> None:
        """Une ligne du serveur (sortie standard ou d'erreur) pour serveur.log ; sans attente, tout thread."""
        self._ecrivain.ecrire(JOURNAL_SERVEUR, f"{horodatage()} {texte}\n")

    def ligne_journal(self, heure: str, texte: str) -> None:
        """Une ligne du journal horodaté du serveur ([heure de simulation] texte) : copiée dans serveur.log, et
        classée en anomalie si elle en est une (`classer_ligne_journal`) ; sans attente, tout thread."""
        horloge, pas = datetime.now(), self._monde.numero_pas
        self._ecrivain.ecrire(JOURNAL_SERVEUR, f"{horodatage(horloge)} [{heure}] {texte}\n")
        genre = classer_ligne_journal(texte)
        if genre is not None:
            self._ecrivain.ecrire(ANOMALIES, json_ligne({"horloge": horloge_iso(horloge), "pas": pas,
                                                          "heure": pas * self._dt, "genre": genre,
                                                          "message": texte}), urgent=True)

    def anomalie(self, genre: str, pas: int | None = None, **details: Any) -> None:
        """Dépose une anomalie (genre de GENRES_ANOMALIES) ; `pas` : numéro du pas, le pas courant par défaut."""
        pas = self._monde.numero_pas if pas is None else pas
        self._ecrivain.ecrire(ANOMALIES, json_ligne({"horloge": horloge_iso(), "pas": pas, "heure": pas * self._dt,
                                                     "genre": genre, **details}), urgent=True)

    def exception(self, genre: str, type_exception: type[BaseException] | None, valeur: BaseException | None,
                  trace: Any, **details: Any) -> None:
        """Anomalie d'une exception, avec sa trace complète ; la trace est aussi copiée dans serveur.log, ligne à ligne,
        sous une ligne d'en-tête (elle part par ailleurs sur la sortie d'erreur du serveur, que serveur.log ne recopie
        pas) : le message d'arrêt qui y renvoie (« voir ci-dessus ») la trouve juste avant lui."""
        texte = "".join(traceback.format_exception(type_exception, valeur, trace)) if type_exception else ""
        self.anomalie(genre, message=repr(valeur), trace=texte, **details)
        contexte = f" ({details['contexte']})" if details.get("contexte") else ""
        lignes = [f"anomalie {genre} : {valeur!r}{contexte}", *texte.splitlines()]
        horloge = horodatage()
        self._ecrivain.ecrire(JOURNAL_SERVEUR, "".join(f"{horloge} {ligne}\n" for ligne in lignes), urgent=True)

    # --- Thread physique -------------------------------------------------------------------------------
    def suivre(self, boucle: BouclePhysique, lire_instantane: Callable[[], Instantane]) -> None:
        """À appeler juste après le démarrage de la boucle : instantanés lus par `lire_instantane` (le dernier publié,
        `ServeurReseau.dernier_instantane`) et surveillance du temps réel."""
        self._lire_instantane = lire_instantane
        self._surveillance = threading.Thread(target=self._surveiller, args=(boucle,), name="surveillance-temps-reel",
                                              daemon=True)
        self._surveillance.start()

    def etat_initial(self, instantane: Instantane) -> None:
        """État de départ (pas 0, ordres initiaux comptés comme en cours : `publication.instantane_initial`)."""
        self._ecrivain.executer(functools.partial(self._examiner, instantane, 0.0, True), TRACE)

    def apres_pas(self, monde: Monde) -> None:
        """Thread physique, après chaque pas : relève les journaux du monde et, tous les PERIODE_EXAMEN s, le dernier
        instantané ; dépôts sans attente, jamais d'exception (une panne est notée une fois)."""
        self.relever(monde)
        try:
            pas = monde.numero_pas
            if pas % self._pas_examen == 0 and self._lire_instantane is not None:
                self._ecrivain.executer(functools.partial(self._examiner, self._lire_instantane(), self.retard,
                                                          pas % self._pas_trace == 0), TRACE)
        except Exception as panne:
            self._panne_releve("relevé des instantanés", panne)

    def relever(self, monde: Monde) -> None:
        """Dépose pour journal_ordres.jsonl les entrées de `Monde.journal` et de `Monde.journal_environnement` pas
        encore relevées ; sans attente, jamais d'exception (une panne est notée une fois). Appelée par le thread
        physique après chaque pas (`apres_pas`), puis une dernière fois à l'arrêt, la boucle physique arrêtée (jamais
        pendant qu'elle tourne) : les ordres et réglages appliqués au début d'un pas qui n'a pas abouti (exception de
        la physique) ne sont relevés que là."""
        try:
            journal = monde.journal
            if len(journal) != self._vus_ordres:
                debut = self._vus_ordres if len(journal) > self._vus_ordres else len(journal)   # retour arrière
                for entree in journal[debut:]:
                    self._ecrivain.executer(functools.partial(self._ecrire_ordre, entree), ORDRES)
                self._vus_ordres = len(journal)
        except Exception as panne:
            self._panne_releve("relevé des ordres", panne)
        try:
            reglages = monde.journal_environnement
            if len(reglages) != self._vus_environnement:
                debut = self._vus_environnement if len(reglages) > self._vus_environnement else len(reglages)
                for pas, reglage in reglages[debut:]:
                    self._ecrivain.executer(functools.partial(self._ecrire_reglage, pas, reglage), ORDRES)
                self._vus_environnement = len(reglages)
        except Exception as panne:
            self._panne_releve("relevé des réglages d'environnement", panne)
        try:            # J12 : zones d'environnement de l'instructeur (redéposées par le rejeu)
            zones = getattr(monde, "journal_zones", ())
            if len(zones) != self._vus_zones:
                debut = self._vus_zones if len(zones) > self._vus_zones else len(zones)
                for pas, jeu in zones[debut:]:
                    self._ecrivain.ecrire(ORDRES, json_ligne({"pas": int(pas), "genre": "zones",
                                                              "zones": [message_zone_environnement(z) for z in jeu]}))
                self._vus_zones = len(zones)
        except Exception as panne:
            self._panne_releve("relevé des zones d'environnement", panne)
        try:            # marée d'un monde réglée par l'instructeur (reconstruite par le rejeu)
            marees = getattr(monde, "journal_maree", ())
            if len(marees) != self._vus_maree:
                debut = self._vus_maree if len(marees) > self._vus_maree else len(marees)
                for pas, reglages in marees[debut:]:
                    self._ecrivain.ecrire(ORDRES, json_ligne({"pas": int(pas), "genre": "maree", "reglages": reglages}))
                self._vus_maree = len(marees)
        except Exception as panne:
            self._panne_releve("relevé des réglages de la marée", panne)
        try:            # portes d'écluse forcées fermées (redéposées par le rejeu)
            portes = getattr(monde, "journal_portes", ())
            if len(portes) != self._vus_portes:
                debut = self._vus_portes if len(portes) > self._vus_portes else len(portes)
                for pas, forcees in portes[debut:]:
                    self._ecrivain.ecrire(ORDRES, json_ligne({"pas": int(pas), "genre": "portes",
                                                              "forcees": list(forcees)}))
                self._vus_portes = len(portes)
        except Exception as panne:
            self._panne_releve("relevé des portes forcées", panne)
        try:            # J6a : libérations (journal des ordres) et événements de contact (anomalies)
            liberations = getattr(monde, "journal_liberations", ())
            if len(liberations) != self._vus_liberations:
                debut = self._vus_liberations if len(liberations) > self._vus_liberations else len(liberations)
                for pas, navire in liberations[debut:]:
                    self._ecrivain.ecrire(ORDRES, json_ligne({"pas": int(pas), "genre": "liberation",
                                                              "navire": navire}))
                self._vus_liberations = len(liberations)
            deplacements = getattr(monde, "journal_deplacements", ())     # 0.15.2
            if len(deplacements) != self._vus_deplacements:
                debut = self._vus_deplacements if len(deplacements) > self._vus_deplacements else len(deplacements)
                for pas, navire, n, e, cap_grille, vitesse in deplacements[debut:]:
                    self._ecrivain.ecrire(ORDRES, json_ligne({"pas": int(pas), "genre": "deplacement", "navire": navire,
                                                              "n": float(n), "e": float(e),
                                                              "cap_grille": float(cap_grille),
                                                              "vitesse": float(vitesse)}))
                self._vus_deplacements = len(deplacements)
            evenements = getattr(monde, "evenements", ())
            if len(evenements) != self._vus_evenements:
                debut = self._vus_evenements if len(evenements) > self._vus_evenements else len(evenements)
                for evenement in evenements[debut:]:
                    pas = int(evenement["pas"])
                    details = {cle: valeur for cle, valeur in evenement.items() if cle not in ("pas", "genre")}
                    self._ecrivain.ecrire(ANOMALIES, json_ligne({"horloge": horloge_iso(), "pas": pas,
                                                                 "heure": pas * self._dt,
                                                                 # 0.18.0 : événements des routes des PNJ.
                                                                 "genre": "route" if evenement["genre"] == "route"
                                                                 else "contact",
                                                                 "evenement": evenement["genre"], **details}),
                                          urgent=True)
                self._vus_evenements = len(evenements)
        except Exception as panne:
            self._panne_releve("relevé des libérations et des contacts", panne)
        try:            # J7 : feux de navigation (redéposés par le rejeu) et événements des cabines (lus seulement)
            feux = getattr(monde, "journal_feux", ())
            if len(feux) != self._vus_feux:
                debut = self._vus_feux if len(feux) > self._vus_feux else len(feux)
                for pas, navire, ordre in feux[debut:]:
                    self._ecrivain.ecrire(ORDRES, json_ligne({"pas": int(pas), "genre": "feux", "navire": navire,
                                                              "feux": {nom: float(v) for nom, v in ordre.items()}}))
                self._vus_feux = len(feux)
            cabines = getattr(monde, "journal_cabines", ())
            if len(cabines) != self._vus_cabines:
                debut = self._vus_cabines if len(cabines) > self._vus_cabines else len(cabines)
                for pas, evenement in cabines[debut:]:
                    self._ecrivain.ecrire(ORDRES, json_ligne({"pas": int(pas), **evenement}))
                self._vus_cabines = len(cabines)
        except Exception as panne:
            self._panne_releve("relevé des feux et des événements des cabines", panne)
        try:            # 0.15.1 : marques de jour et réglages du pilote automatique (redéposés par le rejeu)
            marques = getattr(monde, "journal_marques", ())
            if len(marques) != self._vus_marques:
                debut = self._vus_marques if len(marques) > self._vus_marques else len(marques)
                for pas, navire, hissees in marques[debut:]:
                    self._ecrivain.ecrire(ORDRES, json_ligne({"pas": int(pas), "genre": "marques", "navire": navire,
                                                              "marques": str(hissees)}))
                self._vus_marques = len(marques)
            pilote = getattr(monde, "journal_pilote", ())
            if len(pilote) != self._vus_pilote:
                debut = self._vus_pilote if len(pilote) > self._vus_pilote else len(pilote)
                for pas, navire, reglage in pilote[debut:]:
                    self._ecrivain.ecrire(ORDRES, json_ligne({"pas": int(pas), "genre": "pilote", "navire": navire,
                                                              "reglage": dict(reglage)}))
                self._vus_pilote = len(pilote)
        except Exception as panne:
            self._panne_releve("relevé des marques et du pilote", panne)
        try:            # 0.18.0 : PNJ ajoutés ou retirés en direct, routes des PNJ (redéposés par le rejeu)
            pnj = getattr(monde, "journal_pnj", ())
            if len(pnj) != self._vus_pnj:
                debut = self._vus_pnj if len(pnj) > self._vus_pnj else len(pnj)
                for pas, action, description in pnj[debut:]:
                    self._ecrivain.ecrire(ORDRES, json_ligne({"pas": int(pas), "genre": "pnj", "action": str(action),
                                                              "description": description}))
                self._vus_pnj = len(pnj)
            routes = getattr(monde, "journal_routes", ())
            if len(routes) != self._vus_routes:
                debut = self._vus_routes if len(routes) > self._vus_routes else len(routes)
                for pas, navire, route in routes[debut:]:
                    self._ecrivain.ecrire(ORDRES, json_ligne({"pas": int(pas), "genre": "route", "navire": navire,
                                                              "route": route}))
                self._vus_routes = len(routes)
        except Exception as panne:
            self._panne_releve("relevé du trafic et des routes", panne)
        try:            # 0.15.2 : acquittements des alarmes (redéposés par le rejeu), relevés en dernier (voir l'en-tête)
            # 0.16.0 : avec les réglages des cabines (afficheurs, AIS) et l'heure d'éclairage, notés eux aussi au pas en
            # cours, aussitôt : lignes des trois journaux écrites ensemble, dans l'ordre de leur pas.
            lignes: list[tuple[int, str]] = []
            acquittements = getattr(monde, "journal_acquittements", ())
            if len(acquittements) != self._vus_acquittements:
                debut = (self._vus_acquittements if len(acquittements) > self._vus_acquittements
                         else len(acquittements))
                for pas, navire, alarme in acquittements[debut:]:
                    lignes.append((int(pas), json_ligne({"pas": int(pas), "genre": "acquittement", "navire": navire,
                                                         "alarme": str(alarme)})))
                self._vus_acquittements = len(acquittements)
            reglages = getattr(monde, "journal_reglages", ())
            if len(reglages) != self._vus_reglages:
                debut = self._vus_reglages if len(reglages) > self._vus_reglages else len(reglages)
                for pas, navire, cle, valeur in reglages[debut:]:
                    lignes.append((int(pas), json_ligne({"pas": int(pas), "genre": "reglage", "navire": navire,
                                                         "cle": str(cle), "valeur": valeur})))
                self._vus_reglages = len(reglages)
            eclairages = getattr(monde, "journal_eclairage", ())
            if len(eclairages) != self._vus_eclairage:
                debut = self._vus_eclairage if len(eclairages) > self._vus_eclairage else len(eclairages)
                for pas, decalage, transition in eclairages[debut:]:
                    lignes.append((int(pas), json_ligne({"pas": int(pas), "genre": "eclairage",
                                                         "decalage": float(decalage),
                                                         "transition": float(transition)})))
                self._vus_eclairage = len(eclairages)
            for _, ligne in sorted(lignes, key=lambda entree: entree[0]):
                self._ecrivain.ecrire(ORDRES, ligne)
        except Exception as panne:
            self._panne_releve("relevé des acquittements", panne)

    def _panne_releve(self, lieu: str, panne: Exception) -> None:
        if lieu in self._pannes_releve:
            return
        self._pannes_releve.add(lieu)
        self.anomalie("erreur_journaux", lieu=lieu, message=repr(panne), trace=traceback.format_exc())

    # --- Thread d'écriture ---------------------------------------------------------------------------------
    def _ecrire_ordre(self, entree: Any) -> None:
        self.ordres += 1
        self._ecrivain.ajouter(ORDRES, json_ligne({"pas": int(entree.numero_pas), "genre": "ordres",
                                                   "navire": entree.navire,
                                                   "ordres": {c: float(v) for c, v in entree.ordres.items()}}))

    def _ecrire_reglage(self, pas: int, reglage: Any) -> None:
        self.reglages += 1
        champs = asdict(reglage) if is_dataclass(reglage) else dict(reglage)
        champs.pop("zones", None)            # J12 : zones de l'instructeur journalisées à part (genre « zones »)
        champs.pop("portes_forcees", None)   # 0.29.0 : portes forcées journalisées à part (genre « portes »)
        for cle, defaut in (("nuages", NUAGES_DEFAUT), ("pluie", PLUIE_DEFAUT),     # 0.15.1 : hors défaut seulement
                            ("facteur_rafale", FACTEUR_RAFALE_NUL)):               # J12
            if champs.get(cle) == defaut:
                champs.pop(cle)
        self._ecrivain.ajouter(ORDRES, json_ligne({"pas": int(pas), "genre": "environnement",
                                                   "reglages": {c: float(v) for c, v in champs.items()}}))

    def _examiner(self, instantane: Instantane, retard: float, tracer: bool) -> None:
        """Calcul non fini et alertes de chaque navire ; ligne de trace aux secondes rondes."""
        from pytheas.serveur.publication import message_etat

        pas = int(instantane.numero_pas)
        message = message_etat(self.exercice, instantane, False, 1.0, 0.0)
        for navire in message["navires"]:
            nom = navire["nom"]
            if nom not in self._non_finis:
                variables = self.exercice.navires[nom].modele.variables if nom in self.exercice.navires else ()
                champs = champs_non_finis(instantane.etats[nom], variables)
                if champs:
                    self._non_finis.add(nom)
                    self._anomalie_ecrivain("calcul_non_fini", pas, navire=nom, champs=champs)
            alertes = frozenset(navire["alertes"])
            avant = self._alertes.get(nom, frozenset())
            for alerte in sorted(alertes - avant):
                self._anomalie_ecrivain("alerte_entree", pas, navire=nom, alerte=alerte, lat=navire["lat"],
                                        lon=navire["lon"])
            for alerte in sorted(avant - alertes):
                self._anomalie_ecrivain("alerte_sortie", pas, navire=nom, alerte=alerte, lat=navire["lat"],
                                        lon=navire["lon"])
            self._alertes[nom] = alertes
        if tracer and pas != self._dernier_pas_trace:
            self._dernier_pas_trace = pas
            self._ecrivain.ajouter(TRACE, texte_csv(lignes_trace(self.exercice, instantane, retard, message)))

    def _anomalie_ecrivain(self, genre: str, pas: int, **details: Any) -> None:
        self._ecrivain.ajouter(ANOMALIES, json_ligne({"horloge": horloge_iso(), "pas": pas, "heure": pas * self._dt,
                                                      "genre": genre, **details}), urgent=True)

    def _noter_pertes(self, pertes: dict[str, int]) -> None:
        self._anomalie_ecrivain("journaux_pertes", self._monde.numero_pas, pertes=pertes)

    # --- Surveillance du temps réel ------------------------------------------------------------------------
    def _surveiller(self, boucle: BouclePhysique) -> None:
        """Retard de la boucle physique sur l'horloge (voir la docstring du module), relevé toutes les
        PERIODE_SURVEILLANCE s jusqu'à l'arrêt de la boucle ou de la surveillance."""
        monde, dt = self._monde, self._dt
        pas_depart = monde.numero_pas
        attendu: float | None = None
        precedent: tuple[float, bool, float] | None = None       # (horloge, pause, accélération)
        debut_retard: float | None = None
        episode_max = 0.0
        while not self._arret_surveillance.wait(PERIODE_SURVEILLANCE):
            if not boucle.is_alive():
                break
            maintenant = time.perf_counter()
            pause, acceleration, pas = boucle.en_pause, boucle.acceleration, monde.numero_pas
            heure = pas * dt
            if (attendu is None or precedent is None or pause or precedent[1] or acceleration != precedent[2]
                    or pas == pas_depart):
                attendu = heure
            else:
                attendu = max(attendu + (maintenant - precedent[0]) * acceleration, heure)
            precedent = (maintenant, pause, acceleration)
            retard = attendu - heure
            self.retard = retard
            self.retard_max = max(self.retard_max, retard)
            if debut_retard is None:
                if retard > SEUIL_RETARD:
                    debut_retard = maintenant
                    episode_max = retard
                    self.anomalie("retard_debut", pas=pas, retard=retard, acceleration=acceleration)
            else:
                episode_max = max(episode_max, retard)
                if retard < 0.5 * SEUIL_RETARD:
                    self.anomalie("retard_fin", pas=pas, retard_max=episode_max,
                                  duree_horloge=maintenant - debut_retard)
                    debut_retard = None
        if debut_retard is not None:
            self.anomalie("retard_fin", retard_max=episode_max, duree_horloge=time.perf_counter() - debut_retard,
                          motif="arrêt de la surveillance pendant le retard")

    # --- Fermeture ---------------------------------------------------------------------------------------
    def fermer(self, fin: Mapping[str, Any], instantane_final: Instantane | None = None,
               delai: float = DELAI_FERMETURE) -> bool:
        """Arrête la surveillance, trace l'état final, complète session.json par `fin` et ferme les fichiers, en
        `delai` s au plus ; False si l'écriture n'a pas fini (elle est abandonnée). Sans effet la seconde fois."""
        if self._ferme:
            return self._ecrivain.termine
        self._ferme = True
        self._arret_surveillance.set()
        if self._surveillance is not None:
            self._surveillance.join(1.0)
        if instantane_final is not None:
            self._ecrivain.executer(functools.partial(self._examiner, instantane_final, self.retard, True), TRACE)
        return self._ecrivain.fermer(delai, functools.partial(self._ecrire_fin, dict(fin)))

    def _ecrire_fin(self, fin: dict[str, Any]) -> None:
        """Dernier travail du thread d'écriture : tampons vidés (lignes comptées), puis session.json complété."""
        self._ecrivain.vider()
        description = dict(self.description)
        description["fin"] = {
            "horloge": horloge_iso(),
            **fin,
            "ordres": self.ordres,
            "reglages_environnement": self.reglages,
            "lignes_trace": max(0, self._ecrivain.lignes.get(TRACE, 0) - 1),
            "retard_max": self.retard_max,
            "pertes": self._ecrivain.pertes,
            "erreurs_ecriture": dict(self._ecrivain.erreurs),
        }
        self.description = description
        try:
            _ecrire_json(self.dossier / SESSION, description)
        except OSError as panne:
            if self._signaler is not None:
                self._signaler(f"journaux : {self.dossier / SESSION} impossible à compléter ({panne})")

    @property
    def ferme(self) -> bool:
        """Vrai une fois `fermer` appelé."""
        return self._ferme

    @property
    def pertes(self) -> dict[str, int]:
        return self._ecrivain.pertes

    @property
    def erreurs_ecriture(self) -> dict[str, str]:
        return dict(self._ecrivain.erreurs)


def _ecrire_json(chemin: Path, contenu: Mapping[str, Any]) -> None:
    """Fichier JSON indenté écrit en entier : fichier temporaire, puis remplacement."""
    temporaire = chemin.with_name(chemin.name + ".tmp")
    texte = json.dumps(_sans_non_finis(contenu), ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    with open(temporaire, "w", encoding="utf-8", newline="\n") as flux:
        flux.write(texte)
    temporaire.replace(chemin)

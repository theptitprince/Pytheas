# ETDEL © 2026 — radar : processus séparé, instantanés du thread physique, réglages de l'émetteur, envoi de la vidéo
"""Processus radar (§ 4.2, § 4.8) et son pendant dans le serveur.

Un radar par fenêtre radar (`reseau._radar`) : créé au premier message `radar` en émission, rattaché à la session
(navire de la cabine, vidéo vers l'adresse de la session et son port vidéo), arrêté à la fermeture de la session ou au
changement de navire. Ni la boucle asyncio ni le thread physique n'attendent son processus : `demarrer` et `arreter`
tournent dans un thread à part ; ce qui arrive avant le démarrage (exercice, réglages) attend dans les files.

Côté serveur (`ServeurRadar`) :
- `rappel(monde)`, ajouté à `Salle.rappels_apres_pas`, tourne dans le thread physique : tous les PAS_PAR_INSTANTANE
  pas (0,1 s simulée), il ajoute à une `collections.deque` bornée (ajout atomique, sans verrou ni appel système) un
  instantané léger (numéro de l'exercice, numéro du pas, heure, nom, pose et vitesses de chaque navire du monde, trafic
  compris ; vent vrai moyen au navire porteur, zones comprises, et pluie de l'environnement effectif, relus toutes les
  PAS_PAR_METEO pas ; version de la marée d'un monde) ; un thread du serveur (« radar-envoi ») le passe à la file `multiprocessing` du processus. File
  pleine : les plus vieux sont jetés et comptés ; la physique n'attend jamais, le radar ne rétroagit jamais sur elle ;
- `installer(exercice, boucle)`, ajouté à `Salle.installations` : données fixes d'un nouvel exercice (zone vue par le
  radar, antenne du navire désigné, dimensions et σ des navires, graine), envoyées une fois ; le radar repart de zéro,
  sauf la grille et les repères de marée, repris du précédent quand le monde est le même (`meme_monde`) ;
- `commander(**reglages)` : réglages de l'émetteur-récepteur (émetteur choisi TX A ou TX B, émission ou veille, portée,
  impulsion, accord AFC ou manuel), appliqués au premier rayon calculé après leur réception (message `radar`) ;
- `demarrer()` : lancement du processus (thread à part) ; `arreter()` : fin du processus, bilan (thread à part).

Côté processus (`boucle_radar`, contexte « spawn », numpy seul, aucune bibliothèque graphique) : à chaque instantané,
les rayons que l'antenne balaie de cet instantané au suivant (gisement tiré de l'heure de simulation : angle =
heure × vitesse de rotation, phase nulle) sont calculés sur lui (`echos.py`) et partent en UDP (`video.py`). En retard,
le processus ne prend que le dernier instantané reçu et calcule depuis lui les rayons manqués (un tour au plus) :
l'image reste continue, au prix du déterminisme pendant la surcharge. File trouvée pleine (préparation de la grille,
décrochage de plus de 5 s) : le serveur a jeté les plus récents, aucun lot sur ce périmé ; le suivant repart du
gisement courant, sans rattrapage. En pause, aucun pas, aucun rayon : l'image du
client reste figée. En veille, rien n'est émis. Marée d'un monde : envoyée avec l'exercice (fonction pure du temps),
niveau de l'eau recalculé ici à l'instant du pas de chaque instantané (`grille_au_pas`). Réglée par l'instructeur
(`Monde.regler_maree`) : `rappel` envoie le modèle neuf (message « maree », version suivante) au premier instantané
déposé après son application, et chaque instantané porte sa version ; le lot prend la marée de cette version, attendue
si elle n'est pas encore arrivée (`changer_maree`). Un réglage appliqué au pas N sert donc aux lots des pas > N ; le lot
du pas N lui-même (N multiple de PAS_PAR_INSTANTANE) garde l'ancienne marée : son instantané est déposé à la fin du pas
N − 1, avant l'application.

Fenêtres fines (FENETRES) : quand la grille de la zone est plus grossière que leur pas (monde en tuiles), une fenêtre
au pas de 5 m (3 M) et une au pas de 20 m (6 M) autour de l'antenne (`fenetre_voulue`, `construire_fenetre` : grille
et appartenance de ses cases aux plans et cours d'eau) sont lues là où elles couvrent, la plus fine d'abord, la grille
grossière ailleurs. Marée d'un monde dans une fenêtre : mer au point, plan d'eau à son niveau (un calcul par plan et
par lot), cours d'eau à sa loi au centre de la case grossière (un calcul par case grossière distincte). Le centre de
chacune est un nœud d'un réseau fixe du plan (côté / MAILLES_FENETRE, origine 0) : son contenu ne dépend que de sa
position. Elles sont construites dans un thread du processus (« radar-fenetre »), une à la fois, la plus fine d'abord ;
l'ancienne sert jusqu'à ce que la nouvelle soit prête.

Deux émetteurs-récepteurs (TX A, TX B : `antenne.antennes_du_navire`) ; seul celui choisi par l'écran (réglage
`emetteur`) est calculé, l'autre est arrêté. À la bascule, le nouveau part au premier lot suivant, avec l'échelle et
l'impulsion en cours, au gisement que lui donne l'heure (sa vitesse de rotation propre) ; son AFC repart du désaccord
de la commande manuelle. Accord : `antenne.perte_desaccord`, appliquée aux échos et au fouillis, pas au bruit ;
indicateur d'accord dans l'octet 7 de la vidéo (`video.py`).

Bruit : un générateur par tour d'antenne, dérivé de (graine, navire, « radar_<tour> ») par `pytheas.commun.aleas`
(TX B : « radar_tx1_<tour> ») ; texture du fouillis de mer : un autre par tour, (graine, navire, « radar_mer_<tour> » ;
TX B : « radar_tx1_mer_<tour> »), tiré seulement s'il y a du vent (sans vent ni pluie, la vidéo est celle d'avant le
fouillis, au bit près).
"""

from __future__ import annotations

import math
import multiprocessing
import queue
import socket
import sys
import time
import threading
from collections import deque
from dataclasses import dataclass, field, replace
from typing import Any

import numpy as np

from pytheas.commun.aleas import creer_aleas, tirer_normale
from pytheas.commun.maree import bilineaire
from pytheas.serveur.capteurs.radar import fouillis
from pytheas.serveur.capteurs.radar.antenne import (
    IMPULSIONS, MILLE, NOMBRE_CASES, PLAGE_ACCORD, RAYONS_PAR_TOUR, TEMPS_AFC, Antenne, antennes_du_navire,
    impulsion_choisie, perte_desaccord,
)
from pytheas.serveur.capteurs.radar.echos import DB_PAS, DB_ZERO, Coques, Diffuseurs, snr_rayons, video
from pytheas.serveur.capteurs.radar.grille import (
    CASES_MAX, PAS_MIN, Superposee, _remplir_anneaux, construire_grille, monde_radar,
)
from pytheas.serveur.capteurs.radar.video import coder

PAS_PAR_INSTANTANE = 5               # 0,1 s simulée à 20 ms
POINTS_BLOC = 4_000_000              # repères de la marée : points × sommets par bloc (≈ 32 Mo par tableau en float64)
# Vent et pluie relus toutes les secondes simulées (choix de conception : ils varient en dizaines de secondes, rampes
# de 60 s ; relire les zones de l'instructeur coûte une trentaine de µs au thread physique).
PAS_PAR_METEO = 50
TAILLE_FILE = 50                     # instantanés en attente (5 s simulées) ; au-delà, les plus récents sont jetés
PERIODE_ENVOI = 0.02                 # s d'horloge entre deux passages du thread d'envoi
# Balise (bouée, perche) : « typical navigation buoy » de MSC.192(79), tableau 2 et note 3 : σ 5,0 m² en bande X,
# 0,5 m² en bande S, hauteur 3,5 m. ESTIME : zone.toml ne dit pas si une marque porte un réflecteur (le
# `balisage.json` du monde le dira, RADRFL) : toutes sans réflecteur.
SIGMA_BALISE = {"X": 5.0, "S": 0.5}
HAUTEUR_BALISE = 3.5
# Bateau-feu (genre bateau_feu, S-57 LITVES et LITFLT) : MSC.192(79), tableau 2, n'en donne pas, ni la NGA Pub 114 (« Red
# hull, light tower amidships ») ni Trinity House la coque. σ d'un navire (`sigma_navire`, Skolnik) de déplacement
# 525 t (0,525 kt ; σ ≈ 1 920 m² en bande X, 1 080 m² en S). Source : déplacement publié de LV 18, de la même classe que
# LV 21 (133 ft hors tout, 26,5 ft de largeur, tirant d'eau 12,5 ft = 3,80 m), https://www.geograph.org.uk/photo/3610883
# (« Displacement: 525 t »), coque de LV 21 : National Historic Ships UK, registre n° 2330 (40,57 × 8,08 m, tirant d'eau
# 3,81 m). ESTIME : valeur de LV 18 appliquée à LV 21 et à tout bateau-feu ; recoupement 34,75 × 8,08 × 3,81 m × Cb 0,48 ×
# 1,025 = 525 t (Cb tiré de ce 525 t, non indépendant). sigma_navire extrapolée sous son domaine (quelques kilotonnes
# et plus). Diffuseurs répartis de l'eau au sommet, comme un navire ; sommet 12 m : hauteur du feu
# de Greenwich, au haut de la tour (OSM seamark:light:height, nœud 1445191917 ; Sandettie 15 m), la plus basse des deux.
DEPLACEMENT_BATEAU_FEU = 0.525      # kt
# ESTIME : LV 21 (coque) et le feu de Greenwich (sommet) appliqués à tout bateau-feu, seul bateau-feu documenté trouvé, pris pour type.
SOMMET_BATEAU_FEU = 12.0             # m
# Sommet d'un navire sans [silhouette] : ESTIME, rapport toit de la timonerie / L_OA de l'E-Flexer (26,6 / 214,5 m).
RAPPORT_SOMMET = 0.124
# Diffuseurs d'une coque : espacés d'un tiers d'ouverture horizontale à leur distance, entre 1 et DIFFUSEURS_MAX.
DIFFUSEURS_MAX = 64
PORTEE_DEFAUT = 6.0                  # milles
# Fenêtre fine : centre sur un réseau de maille c = côté / MAILLES_FENETRE ; reconstruite quand l'antenne s'écarte de
# plus de c du centre (en n ou en e), vers le nœud le plus proche (à c/2 au plus). L'antenne a donc toujours un disque
# de rayon côté/2 − 3c/2 dans la fenêtre en service, la dernière demi-maille servant à la route faite pendant la
# construction (c/2 = 1,1 km pour un côté de 17,8 km : 87 s de construction à 25 nœuds). Choix de conception : 8, à mi-
# chemin entre une fenêtre plus grande (plus de 4 c de marge) et des reconstructions plus fréquentes.
MAILLES_FENETRE = 8
# Fenêtres fines, de la plus fine à la plus large : (pas en m, portée couverte au plus en milles ; None : la plus grande
# qui tienne dans CASES_MAX). 5 m : 3 M (journal radar_fenetre_fine). 20 m sur 6 M : décision d'ETDEL du 24/11/2026
# (« se rapprocher d'un vrai radar et de la précision »), voie (b) de l'étude radar_pas_grille_etude : 3,2 M de cases,
# sous la cellule radar entre 3 et 6 M (105 m en distance à 0,7 µs, 92 à 184 m en azimut en bande X).
FENETRES = ((PAS_MIN, None), (20.0, 6.0))
# Appartenance au couloir d'un cours d'eau : blocs de 8 × 8 cases fines (40 m) écartés d'un coup (`appartenance_fenetre`).
BLOC_COULOIR = 8


def sigma_navire(deplacement_kt: float, frequence: float) -> float:
    """σ médiane d'un navire à incidence rasante (m²) : 52·f^½·D^{3/2}, f en MHz, D déplacement en kilotonnes
    (Skolnik M. I., 1974, *An empirical formula for the radar cross section of ships at grazing incidence*, IEEE
    Trans. AES-10 (2) ; Skolnik, Radar Handbook, 3e éd., chap. 14). Mesurée sur des navires de quelques kilotonnes à
    quelques dizaines ; extrapolée au-delà. Sans effet d'aspect (σ médiane)."""
    return 52.0 * math.sqrt(frequence / 1e6) * max(deplacement_kt, 0.0) ** 1.5


def dimensions_navire(donnees: dict) -> tuple[float, float, float, float]:
    """(demi-longueur, demi-largeur, sommet au-dessus de l'eau, déplacement en kt) d'un navire depuis sa fiche lue ;
    σ selon la bande de l'émetteur (`sigma_navire`)."""
    dimensions = donnees["dimensions"]
    silhouette = donnees.get("silhouette")
    longueur = float(silhouette["L_OA"]) if silhouette else float(dimensions["Lpp"])
    if silhouette:
        sommet = float(silhouette["franc_bord"]) + float(silhouette["chateau_hauteur"])
    else:
        sommet = max(2.0, RAPPORT_SOMMET * longueur)
    deplacement = float(dimensions["deplacement_volume"]) * float(donnees["masse"]["masse_volumique_eau"]) / 1e6
    return longueur / 2.0, float(dimensions["B"]) / 2.0, sommet, deplacement


@dataclass(frozen=True)
class Reglages:
    """Réglages de l'émetteur-récepteur."""

    emission: bool = True
    portee_milles: float = PORTEE_DEFAUT
    impulsion: float | None = None    # s ; None : selon la portée (`antenne.IMPULSION_AUTO`)
    emetteur: int = 0                 # 0 : TX A, 1 : TX B
    afc: bool = True                  # accord automatique (AFC) ; faux : manuel (MAN)
    accord: float = 0.5               # position de la commande manuelle TUNE, 0 à 1


def appliquer_reglages(reglages: Reglages, demande: dict, antennes: tuple[Antenne, ...] | None = None) -> Reglages:
    """Réglages modifiés par une demande {emission, portee_milles, impulsion_us (nombre ou « auto »), emetteur
    (0, 1…), afc (booléen), accord (0 à 1)} ; ValueError si une valeur est refusée (rien n'est changé). `antennes` :
    émetteurs du navire (None : TX A et TX B par défaut)."""
    inconnues = set(demande) - {"emission", "portee_milles", "impulsion_us", "emetteur", "afc", "accord"}
    if inconnues:
        raise ValueError(f"réglages radar inconnus : {', '.join(sorted(inconnues))}")
    if antennes is None:
        antennes = antennes_du_navire({})
    nouveaux = reglages
    for cle in ("emission", "afc"):
        if cle in demande:
            if not isinstance(demande[cle], bool):
                raise ValueError(f"{cle} : vrai ou faux")
            nouveaux = replace(nouveaux, **{cle: demande[cle]})
    if "emetteur" in demande:
        emetteur = demande["emetteur"]
        if isinstance(emetteur, bool) or not isinstance(emetteur, int) or not 0 <= emetteur < len(antennes):
            raise ValueError(f"emetteur {emetteur} : de 0 à {len(antennes) - 1} "
                             f"({', '.join(f'TX {chr(65 + k)} ({a.bande})' for k, a in enumerate(antennes))})")
        nouveaux = replace(nouveaux, emetteur=emetteur)
    if "accord" in demande:
        accord = float(demande["accord"])
        if not 0.0 <= accord <= 1.0:
            raise ValueError(f"accord {accord:g} : de 0 à 1")
        nouveaux = replace(nouveaux, accord=accord)
    if "portee_milles" in demande:
        portees = antennes[nouveaux.emetteur].portees_milles
        portee = float(demande["portee_milles"])
        if portee not in portees:
            raise ValueError(f"portee_milles {portee:g} : une des portées {', '.join(f'{p:g}' for p in portees)}")
        nouveaux = replace(nouveaux, portee_milles=portee)
    if "impulsion_us" in demande:
        valeur = demande["impulsion_us"]
        if valeur == "auto":
            nouveaux = replace(nouveaux, impulsion=None)
        else:
            impulsion = next((i for i in IMPULSIONS if abs(i * 1e6 - float(valeur)) < 1e-9), None)
            if impulsion is None:
                raise ValueError(f"impulsion_us {valeur} : « auto » ou une de "
                                 f"{', '.join(f'{i * 1e6:g}' for i in IMPULSIONS)}")
            nouveaux = replace(nouveaux, impulsion=impulsion)
    return nouveaux


def rayons_a(pas: int, antenne: Antenne, pas_par_seconde: int) -> int:
    """Nombre de rayons balayés depuis le début de l'exercice jusqu'au pas `pas` (entier, sans dérive) :
    pas × tr/min × 2048 / (60 × pas par seconde), arrondi en dessous."""
    return (pas * antenne.rotation_tr_min * RAYONS_PAR_TOUR) // (60 * pas_par_seconde)


# --- Côté serveur -------------------------------------------------------------------------------------------------
class ServeurRadar:
    """Radar d'un navire du serveur (voir l'en-tête du module)."""

    def __init__(self, navire: str, destination: tuple[str, int], reglages: Reglages = Reglages(),
                 journal: Any = print) -> None:
        self.navire = navire
        self.nom_navire: str | None = None             # nom du navire dans l'exercice servi (installer)
        self.antennes: tuple[Antenne, ...] | None = None   # ses émetteurs-récepteurs (TX A, TX B)
        self.destination = destination
        self.reglages = reglages
        self.journal = journal
        self._numero = 0
        self._exercice: Any = None
        self._noms: tuple[str, ...] = ()
        self._meteo: tuple[float, float, float] | None = None
        self._maree: Any = None                        # marée d'un monde envoyée en dernier (modèle)
        self._maree_debut = 0.0                        # et son heure (s Unix du pas 0 à l'horloge de l'exercice)
        self._version_maree = 0                        # marées envoyées depuis l'exercice (0 : celle de l'exercice)
        self._processus: Any = None
        # Files créées tout de suite (rapide) : installer et commander servent avant que le processus ne tourne.
        contexte = multiprocessing.get_context("spawn")
        self._entree = contexte.Queue(TAILLE_FILE)
        self._controle = contexte.Queue()
        self._resultats = contexte.Queue()
        self._verrou = threading.Lock()                # demarrer et arreter, chacun dans son thread
        self._arrete = False
        self._depots: deque = deque(maxlen=TAILLE_FILE)
        self._fin_envoi = threading.Event()
        self._envoi: threading.Thread | None = None
        # Coût dans le thread physique (pas qui déposent un instantané) et instantanés jetés (file pleine).
        self.depots = 0
        self.jetes = 0
        self.duree_totale = 0.0
        self.duree_max = 0.0

    def demarrer(self) -> None:
        """Processus lancé (quelques dizaines de ms sous Windows) : à appeler hors de la boucle asyncio et du thread
        physique. Sans effet après `arreter`."""
        with self._verrou:
            if self._arrete:
                return
            self._processus = multiprocessing.get_context("spawn").Process(
                target=boucle_radar, name="radar", daemon=True,
                args=(self._entree, self._controle, self._resultats, self.destination, self.reglages))
            self._processus.start()
            self._envoi = threading.Thread(target=self._envoyer, name="radar-envoi", daemon=True)
            self._envoi.start()

    def _envoyer(self) -> None:
        """Thread d'envoi : instantanés déposés par le thread physique passés à la file du processus."""
        while not self._fin_envoi.wait(PERIODE_ENVOI):
            while self._depots:
                instantane = self._depots.popleft()
                try:
                    self._entree.put_nowait(instantane)
                except queue.Full:
                    self.jetes += 1

    def installer(self, exercice: Any, boucle: Any = None) -> None:
        """Nouvel exercice servi : données fixes envoyées une fois, radar remis à zéro."""
        numero = self._numero + 1
        nom = self.navire if self.navire in exercice.navires else next(
            (n for n, navire in exercice.navires.items() if navire.modele_bibliotheque == self.navire), None)
        if nom is None and exercice.navires:
            self.journal(f"radar : navire « {self.navire} » absent de l'exercice : aucun rayon")
        antennes = None
        if nom is not None:
            try:
                antennes = antennes_du_navire(exercice.navires[nom].donnees)
            except (ValueError, KeyError, TypeError) as panne:
                self.journal(f"radar : fiche de « {nom} » : {panne} : aucun rayon")
                nom = None
        self.nom_navire = nom
        self.antennes = antennes
        environnement = getattr(exercice.monde, "environnement", None)
        meme = meme_monde(None if self._exercice is None else self._exercice.zone, self._maree, exercice.zone,
                          getattr(environnement, "monde", None))
        self._controle.put(("exercice", numero, {
            "monde": monde_radar(exercice.zone, environnement), "meme_monde": meme,
            "navire": nom, "antennes": antennes, "graine": int(exercice.graine),
            "pas_par_seconde": int(round(1.0 / float(exercice.monde.dt))),
            "navires": self._dimensions(exercice)}))
        # Exercice publié au thread physique après le message : un « maree » ne précède jamais son « exercice ».
        self._maree = getattr(environnement, "monde", None)
        self._maree_debut = _debut_maree(environnement)
        self._version_maree = 0
        self._meteo = None
        self._noms = tuple(exercice.monde.etats)
        self._numero = numero
        self._exercice = exercice
        if nom is not None:
            emetteurs = ", ".join(f"TX {chr(65 + k)} ({a.bande}, {a.nom}) à {a.hauteur:.1f} m, x = {a.x:.1f} m"
                                  for k, a in enumerate(antennes))
            self.journal(f"radar de « {nom} » : {emetteurs} ; vidéo vers {self.destination[0]}:{self.destination[1]}")

    def _dimensions(self, exercice: Any) -> dict[str, tuple]:
        return {nom: dimensions_navire(navire.donnees) for nom, navire in list(exercice.navires.items())}

    def rappel(self, monde: Any) -> None:
        """Thread physique, après chaque pas : instantané léger déposé tous les PAS_PAR_INSTANTANE pas."""
        if monde.numero_pas % PAS_PAR_INSTANTANE:
            return
        debut = time.perf_counter()
        exercice = self._exercice
        if exercice is None or exercice.monde is not monde:
            return
        etats = monde.etats
        noms = tuple(etats)
        if noms != self._noms:          # trafic ajouté ou retiré en direct (rare)
            self._noms = noms
            self._controle.put(("navires", self._numero, self._dimensions(exercice)))
        poses = tuple((float(e.eta[0]), float(e.eta[1]), float(e.eta[5]), float(e.nu[0]), float(e.nu[1]),
                       float(e.nu[5])) for e in etats.values())
        if self._meteo is None or monde.numero_pas % PAS_PAR_METEO == 0:
            # Vent vrai moyen au navire (zones de l'instructeur comprises) et pluie, pour le fouillis.
            env = monde.environnement_effectif()
            vent, direction = env.vent_vitesse, env.vent_direction
            locaux = getattr(monde.environnement, "reglages_locaux", None)
            if env.zones and locaux is not None and self.nom_navire in etats:
                porteur = etats[self.nom_navire]
                vn, ve = locaux(env, float(porteur.eta[0]), float(porteur.eta[1]))["vent"]   # vers où il va
                vent, direction = math.hypot(vn, ve), math.atan2(-ve, -vn) % (2.0 * math.pi)
            self._meteo = (float(vent), float(direction), float(env.pluie))
        modele = getattr(monde.environnement, "monde", None)
        # shortcut: réglage appliqué au pas N multiple de PAS_PAR_INSTANTANE : l'instantané N, déposé à la fin du pas
        # N − 1, garde l'ancienne marée (déterministe, rejeu compris) ; retenir l'instantané un pas de plus si besoin.
        debut_maree = _debut_maree(monde.environnement)
        # marée ou heure de l'exercice réglée par l'instructeur (`Monde.regler_maree`, `regler_eclairage`), déjà appliquée
        if modele is not self._maree or (modele is not None and debut_maree != self._maree_debut):
            self._maree, self._maree_debut = modele, debut_maree
            self._version_maree += 1
            pas = [journal[-1][0] for journal in (monde.journal_maree, monde.journal_eclairage) if journal]
            self._controle.put(("maree", self._numero, (modele, debut_maree, float(monde.environnement.dt)),
                                max(pas, default=int(monde.numero_pas))))
        if len(self._depots) == TAILLE_FILE:
            self.jetes += 1                  # le plus vieux part à l'ajout
        self._depots.append((self._numero, int(monde.numero_pas), float(monde.heure), noms, poses, self._meteo,
                             self._version_maree))
        duree = time.perf_counter() - debut
        self.depots += 1
        self.duree_totale += duree
        self.duree_max = max(self.duree_max, duree)

    def commander(self, **demande: Any) -> None:
        """Réglages de l'émetteur-récepteur (clés de `appliquer_reglages`), appliqués au rayon suivant."""
        self._controle.put(("reglages", demande))

    def arreter(self, attente: float = 5.0) -> str:
        """Processus arrêté (jusqu'à 3 × `attente` s : à appeler hors de la boucle asyncio) ; rend le bilan (une
        ligne)."""
        bilan: dict[str, Any] = {}
        with self._verrou:
            self._arrete = True
            if self._envoi is not None:
                self._fin_envoi.set()
                self._envoi.join(attente)
                self._envoi = None
            if self._processus is not None:
                self._controle.put(("fin",))
                try:
                    bilan = self._resultats.get(timeout=attente)
                except queue.Empty:
                    pass
                self._processus.join(attente)
                if self._processus.is_alive():
                    self._processus.terminate()
                self._processus = None
        moyenne = self.duree_totale / self.depots * 1e6 if self.depots else 0.0
        texte = (f"Radar de « {self.nom_navire or self.navire} » vers {self.destination[0]}:{self.destination[1]} : "
                 f"{self.depots} instantanés déposés par le thread physique ({moyenne:.1f} µs en moyenne, "
                 f"{self.duree_max * 1e6:.1f} µs au plus), {self.jetes} jetés (file pleine)")
        if bilan:
            texte += (f" ; processus : {bilan['lots']} lots, {bilan['rayons']} rayons envoyés en "
                      f"{bilan['octets'] / 1e6:.1f} Mo, calcul moyen {bilan['calcul_moyen'] * 1e3:.1f} ms par lot "
                      f"({bilan['calcul_max'] * 1e3:.1f} ms au plus), {bilan['sautes']} instantanés sautés, "
                      f"{bilan['erreurs']} erreurs d'envoi, grille {bilan['grille']} ; fenêtre fine : "
                      f"{bilan['fenetres']} construites ({bilan['fenetre_duree']:.1f} s au plus), pendant les "
                      f"constructions {bilan['sautes_fenetre']} instantanés sautés et calcul de "
                      f"{bilan['calcul_max_fenetre'] * 1e3:.1f} ms au plus")
        return texte


# --- Côté processus -----------------------------------------------------------------------------------------------
@dataclass
class _Exercice:
    numero: int
    donnees: dict
    grille: Any
    antennes: tuple[Antenne, ...] | None
    navires: dict
    dernier: int | None = None        # prochain rayon à calculer (numéro absolu depuis le début de l'exercice)
    bruits: dict = field(default_factory=dict)
    textures: dict = field(default_factory=dict)      # texture de la mer par (tour, portée, impulsion)
    emetteur: int = 0                 # émetteur calculé (TX A : 0)
    # AFC : (heure de départ, désaccord de départ en Hz), None : à reprendre au prochain lot ; accordé au départ.
    afc: tuple[float, float] | None = (0.0, 0.0)
    # Marée d'un monde : repères par case de chaque cours d'eau et plan d'eau (`reperes_maree`), None : à la volée.
    reperes: list | None = None
    # Fenêtres fines, de la plus fine à la plus large : (côté en m, pas en m) de chacune (`cote_fenetre`), None après
    # une panne ; celle en service, (centre, grille, repères) de `construire_fenetre`, None avant la première.
    cotes: list = field(default_factory=list)
    fenetres: list = field(default_factory=list)
    position: tuple | None = None     # antenne (n, e) au dernier lot calculé
    # Marées d'un monde reçues, par version (0 : celle de l'exercice) ; version en service dans `donnees`.
    marees: list = field(default_factory=list)
    version: int = 0

    @property
    def antenne(self) -> Antenne | None:
        return None if self.antennes is None else self.antennes[self.emetteur]

    def prefixe(self) -> str:
        """Préfixe des générateurs de l'émetteur calculé (TX A : « radar_ », celui d'avant les deux émetteurs)."""
        return "radar_" if self.emetteur == 0 else f"radar_tx{self.emetteur}_"


def _bruit_tour(exercice: _Exercice, tour: int) -> np.ndarray:
    """Tirages normaux (RAYONS_PAR_TOUR, NOMBRE_CASES, 2) du tour d'antenne : générateur (graine, navire, tour)."""
    if tour not in exercice.bruits:
        nom = f"{exercice.prefixe()}{tour}"
        aleas = creer_aleas(exercice.donnees["graine"], exercice.donnees["navire"], (nom,))
        valeurs, _ = tirer_normale(aleas, nom, (RAYONS_PAR_TOUR, NOMBRE_CASES, 2))
        exercice.bruits = {t: b for t, b in exercice.bruits.items() if t >= tour - 1}
        exercice.bruits[tour] = valeurs.astype(np.float32)
    return exercice.bruits[tour]


def cibles(exercice: _Exercice, noms: tuple, poses: tuple, n_a: float, e_a: float) -> tuple[Coques, Diffuseurs]:
    """Coques des autres navires et diffuseurs (navires et balises) d'un instantané."""
    antenne = exercice.antenne
    cn, ce, ccap, cl, cb, ch = [], [], [], [], [], []
    dn, de, ds, dbas, dhaut, dprop = [], [], [], [], [], []
    for nom, (n, e, cap, _u, _v, _r) in zip(noms, poses):
        if nom == exercice.donnees["navire"] or nom not in exercice.navires:
            continue
        demi_l, demi_b, sommet, deplacement = exercice.navires[nom]
        sigma = sigma_navire(deplacement, antenne.frequence)
        indice = len(cn)
        cn.append(n), ce.append(e), ccap.append(cap), cl.append(demi_l), cb.append(demi_b), ch.append(sommet)
        distance = max(math.hypot(n - n_a, e - e_a), 1.0)
        nombre = int(min(DIFFUSEURS_MAX, max(1, math.ceil(2.0 * demi_l / (distance * antenne.ouverture_h / 3.0)))))
        for t in (np.arange(nombre) + 0.5) / nombre * 2.0 - 1.0:
            dn.append(n + t * demi_l * math.cos(cap)), de.append(e + t * demi_l * math.sin(cap))
            ds.append(sigma / nombre), dbas.append(0.0), dhaut.append(sommet), dprop.append(indice)
    sigma_bateau_feu = sigma_navire(DEPLACEMENT_BATEAU_FEU, antenne.frequence)
    for _nom, genre, n, e in exercice.donnees["monde"]["balises"]:
        # shortcut: un bateau-feu est un seul point sans coque qui masque (cap inconnu, il évite sur son corps-mort) ; à
        # reprendre si son écho doit s'étaler en gisement ou cacher ce qui est derrière lui.
        if genre == "bateau_feu":
            ds.append(sigma_bateau_feu), dbas.append(0.0), dhaut.append(SOMMET_BATEAU_FEU)
        else:
            ds.append(SIGMA_BALISE[antenne.bande]), dbas.append(HAUTEUR_BALISE), dhaut.append(HAUTEUR_BALISE)
        dn.append(n), de.append(e), dprop.append(-1)
    a = np.asarray
    return (Coques(a(cn, float), a(ce, float), a(ccap, float), a(cl, float), a(cb, float), a(ch, float)),
            Diffuseurs(a(dn, float), a(de, float), a(ds, float), a(dbas, float), a(dhaut, float), a(dprop, int)))


def _texture_tour(exercice: _Exercice, tour: int, portee: float, impulsion: float) -> np.ndarray:
    """Texture de la mer d'un tour entier (RAYONS_PAR_TOUR, NOMBRE_CASES), gamma de forme `fouillis.forme_texture` par
    case, moyenne 1 : générateur (graine, navire, « radar_mer_<tour> »), tirée d'un coup à la première demande pour
    cette portée et cette impulsion ; elle ne dépend donc ni du premier rayon calculé ni du découpage en lots."""
    cle = (tour, portee, impulsion)
    if cle not in exercice.textures:
        nom = f"{exercice.prefixe()}mer_{tour}"
        bits = np.random.PCG64()
        bits.state = creer_aleas(exercice.donnees["graine"], exercice.donnees["navire"], (nom,))[nom]
        forme = fouillis.forme_texture(exercice.antenne, portee, impulsion)
        tiree = np.random.Generator(bits).gamma(forme, 1.0 / forme, size=(RAYONS_PAR_TOUR, NOMBRE_CASES))
        exercice.textures = {c: t for c, t in exercice.textures.items() if tour - 1 <= c[0] < tour}
        exercice.textures[cle] = tiree.astype(np.float32)
    return exercice.textures[cle]


def calculer_lot(exercice: _Exercice, reglages: Reglages, pas: int, heure: float, noms: tuple, poses: tuple,
                 meteo: tuple | None = None) -> list[bytes]:
    """Datagrammes des rayons balayés de l'instantané `pas` au suivant (un rayon par datagramme) ; avance
    `exercice.dernier`. Aucun en veille ou sans navire porteur. `meteo` : (vent vrai moyen au navire (m/s), direction
    vraie d'où il vient (rad), pluie de 0 à 1) de l'instantané, None : ni vent ni pluie."""
    if (exercice.antennes is not None and reglages.emetteur != exercice.emetteur
            and reglages.emetteur < len(exercice.antennes)):
        # Bascule : l'autre émetteur s'arrête, celui-ci part de son gisement à cette heure, AFC à reprendre.
        exercice.emetteur = reglages.emetteur
        exercice.dernier, exercice.bruits, exercice.textures, exercice.afc = None, {}, {}, None
    antenne, navire = exercice.antenne, exercice.donnees["navire"]
    pps = exercice.donnees["pas_par_seconde"]
    if antenne is None or navire not in noms:
        return []
    ecart = ecart_accord(exercice, reglages, heure)
    fin = rayons_a(pas + PAS_PAR_INSTANTANE, antenne, pps)
    debut = rayons_a(pas, antenne, pps) if exercice.dernier is None else exercice.dernier
    debut = max(debut, fin - RAYONS_PAR_TOUR)
    exercice.dernier = max(fin, debut)
    n, e, cap, *_ = poses[noms.index(navire)]
    n_a = n + antenne.x * math.cos(cap) - antenne.y * math.sin(cap)
    e_a = e + antenne.x * math.sin(cap) + antenne.y * math.cos(cap)
    exercice.position = (n_a, e_a)              # aussi en veille : la fenêtre fine suit le navire
    if fin <= debut or not reglages.emission:
        return []
    portee = reglages.portee_milles * MILLE
    impulsion = impulsion_choisie(reglages.portee_milles, reglages.impulsion)
    coques, diffuseurs = cibles(exercice, noms, poses, n_a, e_a)
    rayons = np.arange(debut, fin)
    plan = exercice.donnees["monde"]["plan"]
    lat, lon = plan.vers_wgs84(n, e)
    convergence = math.radians(float(plan.convergence(lat, lon)))
    ciel = None if meteo is None else fouillis.meteo(*meteo, convergence)
    if ciel is not None and ciel.nulle:
        ciel = None
    tours = rayons // RAYONS_PAR_TOUR
    texture = None
    if ciel is not None and ciel.etat_mer > 0.0:
        texture = np.empty((len(rayons), NOMBRE_CASES), np.float32)
        for tour in np.unique(tours):
            dans = tours == tour
            texture[dans] = _texture_tour(exercice, int(tour), portee, impulsion)[rayons[dans] % RAYONS_PAR_TOUR]
    snr, diffus = snr_rayons(grille_au_pas(exercice, pas, n_a, e_a, portee), antenne, portee, impulsion, n_a, e_a,
                             cap, coques, diffuseurs, rayons, ciel, texture)
    perte = perte_desaccord(antenne, impulsion, ecart)
    if perte != 1.0:                  # désaccord : échos et fouillis affaiblis, bruit inchangé
        snr = snr * perte
        diffus = None if diffus is None else diffus * perte
    bruit = np.empty((len(rayons), NOMBRE_CASES, 2), np.float32)
    for tour in np.unique(tours):
        dans = tours == tour
        bruit[dans] = _bruit_tour(exercice, int(tour))[rayons[dans] % RAYONS_PAR_TOUR]
    codes = video(snr, bruit, diffus)
    cap_vrai = (cap + convergence) % (2.0 * math.pi)
    indicateur = int(round(255.0 * perte))
    return [coder(int(m // RAYONS_PAR_TOUR), pas, heure, int(m % RAYONS_PAR_TOUR), cap_vrai, portee, impulsion,
                  DB_ZERO, DB_PAS, codes[k:k + 1], exercice.emetteur, indicateur) for k, m in enumerate(rayons)]


def objets_maree(modele: Any, grille: Any) -> list:
    """Cours d'eau puis plans d'eau d'une marée d'un monde, chacun en (modèle réduit à lui seul et sans masques,
    sommets, i0, i1, j0, j1) : cases [i0, i1[ × [j0, j1[ de la grille dont le centre est dans sa boîte (un cours d'eau :
    ses nœuds à deux demi-largeurs près ; hors de la boîte, jamais dedans)."""
    eau = replace(modele, masques=())                  # les masques ne touchent que le courant
    boites = [(replace(eau, plans=(), fleuves=(f,)), f.x.size - 1, f.y.min() - 2.0 * f.demi_largeur.max(),
               f.y.max() + 2.0 * f.demi_largeur.max(), f.x.min() - 2.0 * f.demi_largeur.max(),
               f.x.max() + 2.0 * f.demi_largeur.max()) for f in eau.fleuves]
    boites += [(replace(eau, fleuves=(), plans=(p,)), p.geometrie.n.size, p.geometrie.n.min(), p.geometrie.n.max(),
                p.geometrie.e.min(), p.geometrie.e.max()) for p in eau.plans]
    ni, nj = grille.hauteur.shape
    objets = []
    for objet, sommets, n0, n1, e0, e1 in boites:
        i0 = max(0, math.ceil((n0 - grille.n0) / grille.pas - 0.5))
        i1 = max(i0, min(ni, math.floor((n1 - grille.n0) / grille.pas - 0.5) + 1))
        j0 = max(0, math.ceil((e0 - grille.e0) / grille.pas - 0.5))
        j1 = max(j0, min(nj, math.floor((e1 - grille.e0) / grille.pas - 0.5) + 1))
        objets.append((objet, sommets, i0, i1, j0, j1))
    return objets


def _reperes_objet(objet: Any, grille: Any, i: np.ndarray, j: np.ndarray) -> tuple:
    """Repères du seul objet (`MareeMonde.reperes`) aux centres des cases (i, j) : (dedans, s, f) d'un cours d'eau,
    (dedans,) d'un plan d'eau."""
    fleuves, plans, _ = objet.reperes(grille.n0 + (i + 0.5) * grille.pas, grille.e0 + (j + 0.5) * grille.pas)
    return fleuves[0][:3] if fleuves else plans


def reperes_maree(modele: Any, grille: Any) -> list:
    """Repères de chaque objet de `objets_maree` sur sa boîte, en tableaux (i1 − i0, j1 − j0), une fois par exercice
    (ils ne dépendent que de la case) ; calculés par blocs de lignes d'au plus POINTS_BLOC points × sommets."""
    caches = []
    for objet, sommets, i0, i1, j0, j1 in objets_maree(modele, grille):
        colonnes = np.arange(j0, j1)
        lignes = max(1, POINTS_BLOC // max(1, colonnes.size * sommets))
        blocs = []
        for a in range(i0, i1, lignes) or [i0]:
            rang = np.arange(a, min(i1, a + lignes))
            blocs.append(_reperes_objet(objet, grille, np.repeat(rang, colonnes.size), np.tile(colonnes, rang.size)))
        cache = [np.concatenate([b[k] for b in blocs]).reshape(i1 - i0, j1 - j0) for k in range(len(blocs[0]))]
        if len(cache) == 3:
            cache[1] = cache[1].astype(np.int16)        # segment : un indice de nœud
        caches.append(tuple(cache))
    return caches


def appartenance_fenetre(modele: Any, grille: Any) -> list:
    """Appartenance de chaque case de la fenêtre fine (par son centre) à chaque objet de `objets_maree`, sur sa boîte,
    en tableaux booléens (i1 − i0, j1 − j0) : plan d'eau par balayage des lignes (`grille._remplir_anneaux`, règle
    pair-impair de `poids_zone_points` sans bordure) ; cours d'eau par `Fleuve.reperer`, seulement dans les blocs de
    BLOC_COULOIR² cases qu'une capsule d'un segment peut toucher (distance du centre du bloc au segment, moins la
    demi-diagonale du bloc et 1 m pour les arrondis, au plus la plus grande demi-largeur des deux nœuds : la distance
    est 1-lipschitzienne et la demi-largeur interpolée en reste en deçà) ; ailleurs hors du couloir, sans calcul."""
    caches = []
    for objet, _, i0, i1, j0, j1 in objets_maree(modele, grille):
        if objet.plans:
            geometrie = objet.plans[0].geometrie
            masque = np.zeros(grille.hauteur.shape, bool)
            _remplir_anneaux(masque, [np.column_stack((geometrie.n, geometrie.e))], grille.n0, grille.e0, grille.pas)
            caches.append(masque[i0:i1, j0:j1].copy())
            continue
        f = objet.fleuves[0]
        dedans = np.zeros((i1 - i0, j1 - j0), bool)
        x0, y0, dx, dy = f.x[:-1], f.y[:-1], np.diff(f.x), np.diff(f.y)
        portee = np.maximum(f.demi_largeur[:-1], f.demi_largeur[1:])
        rayon = BLOC_COULOIR * grille.pas / math.sqrt(2.0) + 1.0
        debuts = np.arange(j0, j1, BLOC_COULOIR)
        x = grille.e0 + (debuts + BLOC_COULOIR / 2.0) * grille.pas
        for a in range(i0, i1, BLOC_COULOIR):
            y = grille.n0 + (a + BLOC_COULOIR / 2.0) * grille.pas
            u = np.clip(((x[:, None] - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
            proches = (np.hypot(x[:, None] - (x0 + u * dx), y - (y0 + u * dy)) - rayon <= portee).any(axis=1)
            if not proches.any():
                continue
            colonnes = np.arange(j0, j1)[np.repeat(proches, BLOC_COULOIR)[:j1 - j0]]
            lignes = np.arange(a, min(i1, a + BLOC_COULOIR))
            ii, jj = np.repeat(lignes, colonnes.size), np.tile(colonnes, lignes.size)
            dedans[ii - i0, jj - j0] = f.reperer(grille.e0 + (jj + 0.5) * grille.pas,
                                                 grille.n0 + (ii + 0.5) * grille.pas)[0]
        caches.append(dedans)
    return caches


def _reperes_cases(grille: Any, cache: list | None, objets: list, i: np.ndarray, j: np.ndarray
                   ) -> tuple[tuple, np.ndarray]:
    """Repères de la marée (`MareeMonde.reperes`, sans masques) au centre des cases (i, j) de `grille` : de son cache
    (`reperes_maree`), sinon calculés ici (mêmes valeurs au bit près) ; et les cases dans un objet."""
    fleuves, plans = [], []
    tous = np.zeros(i.shape, bool)
    for k, (objet, _, i0, i1, j0, j1) in enumerate(objets):
        dans = (i >= i0) & (i < i1) & (j >= j0) & (j < j1)
        if cache is None:
            valeurs = _reperes_objet(objet, grille, i[dans], j[dans])
        else:
            valeurs = tuple(a[i[dans] - i0, j[dans] - j0] for a in cache[k])
        dedans = np.zeros(i.shape, bool)
        dedans[dans] = valeurs[0]
        tous |= dedans
        if objet.fleuves:
            s = np.zeros(i.shape, np.int64)
            f = np.zeros(i.shape)
            s[dans], f[dans] = valeurs[1], valeurs[2]
            fleuves.append((dedans, s, f, np.where(s == 0, f, 1.0)))    # poids de `Fleuve.reperer`
        else:
            plans.append(dedans)
    return (tuple(fleuves), tuple(plans), ()), tous


def grille_au_pas(exercice: _Exercice, pas: int, n_a: float, e_a: float, portee: float) -> Any:
    """Grille vue au pas `pas` : marée d'un monde recalculée ici (fonction pure du temps, instant du pas comme
    `EnvironnementZone.instant`, niveau au-dessus du ZH comme `surelevation`), en chaque point lu : la mer seule aux
    nœuds de sa grille couvrant la portée autour de l'antenne, puis en bilinéaire (la même valeur qu'au point : le
    niveau est linéaire en les amplitudes, interpolées en bilinéaire sur ces nœuds) ; dans un plan d'eau ou un cours
    d'eau, le modèle complet au centre de la case lue (la hauteur de la grille est par case), une fois par case
    distincte, avec l'appartenance et le repérage calculés une fois par grille (`reperes_maree`). Fenêtre fine en
    service, là où elle couvre, la plus fine d'abord (`Superposee` emboîtées) : appartenance par case de la fenêtre,
    niveau par régime (`niveau_fenetre`). Sans marée d'un monde, telle quelle."""
    maree = exercice.donnees["monde"].get("maree_monde")
    fines = [f[1:] for f in reversed(exercice.fenetres) if f is not None]      # la plus large d'abord
    if maree is None or exercice.grille is None:
        vue = exercice.grille
        for g, _ in fines:
            vue = Superposee(g, vue)
        return vue
    modele, debut_unix, dt = maree
    t = debut_unix + pas * dt
    p = modele.pas
    mer = replace(modele, fleuves=(), plans=(), masques=())
    eau = replace(modele, masques=())
    i = np.arange(math.floor((e_a - portee - p - modele.x0) / p), math.ceil((e_a + portee + p - modele.x0) / p) + 1)
    j = np.arange(math.floor((n_a - portee - p - modele.y0) / p), math.ceil((n_a + portee + p - modele.y0) / p) + 1)
    e_noeuds, n_noeuds = np.meshgrid(modele.x0 + i * p, modele.y0 + j * p)
    noeuds = mer.niveau(t, n_noeuds, e_noeuds) - modele.zh

    def au_niveau(g: Any, cache: list | None) -> Any:
        objets = objets_maree(modele, g)

        def niveau(n: np.ndarray, e: np.ndarray) -> np.ndarray:
            valeur = bilineaire(noeuds, (e - modele.x0) / p - i[0], (n - modele.y0) / p - j[0])
            ci = np.floor((n - g.n0) / g.pas).astype(np.int64)        # la case d'`echantillonner`
            cj = np.floor((e - g.e0) / g.pas).astype(np.int64)
            boites = np.zeros(n.shape, bool)
            for _, _, i0, i1, j0, j1 in objets:
                boites |= (ci >= i0) & (ci < i1) & (cj >= j0) & (cj < j1)
            if not boites.any():
                return valeur
            nj = g.hauteur.shape[1]
            cases, rang = np.unique(ci[boites] * nj + cj[boites], return_inverse=True)
            reperes, dedans = _reperes_cases(g, cache, objets, cases // nj, cases % nj)
            if dedans.any():                                 # une évaluation par case distincte, en son centre
                choisis = (tuple(tuple(a[dedans] for a in r) for r in reperes[0]),
                           tuple(d[dedans] for d in reperes[1]), ())
                c_i, c_j = cases[dedans] // nj, cases[dedans] % nj
                niveaux = eau.niveau(t, g.n0 + (c_i + 0.5) * g.pas, g.e0 + (c_j + 0.5) * g.pas, choisis) - modele.zh
                rang = rang.ravel()
                sous = valeur[boites]
                sous[dedans[rang]] = niveaux[(np.cumsum(dedans) - 1)[rang[dedans[rang]]]]
                valeur[boites] = sous
            return valeur

        return g.au_niveau(niveau)

    G = exercice.grille

    def fenetre_au_niveau(g: Any, cache: list | None) -> Any:
        """Fenêtre `g` vue au pas : appartenance par case de la fenêtre, niveau par régime (`niveau_fenetre`)."""
        objets = objets_maree(modele, g)
        niveaux_plans = {}
        for objet, *_ in objets:
            for plan in objet.plans:                 # comme `MareeMonde.evaluer` : uniforme dans le plan
                niveau = plan.niveau
                if plan.porte is not None:
                    pn, pe = plan.porte
                    niveau = max(float(eau._eau_libre(t, np.array([pe]), np.array([pn]))[0][0]), niveau)
                niveaux_plans[id(objet)] = niveau - modele.zh

        def niveau_fenetre(n: np.ndarray, e: np.ndarray) -> np.ndarray:
            """Mer au point ; dans un plan d'eau, son niveau ; dans un cours d'eau, sa loi (raccord à la mer compris)
            au centre de la case grossière qui contient le centre de la case de la fenêtre. Appartenance de la case
            par son centre (cache de `appartenance_fenetre`, sinon `MareeMonde.reperes` : mêmes valeurs)."""
            valeur = bilineaire(noeuds, (e - modele.x0) / p - i[0], (n - modele.y0) / p - j[0])
            ci = np.floor((n - g.n0) / g.pas).astype(np.int64)
            cj = np.floor((e - g.e0) / g.pas).astype(np.int64)
            for k, (objet, _, i0, i1, j0, j1) in enumerate(objets):     # cours d'eau puis plans, comme `evaluer`
                dans = (ci >= i0) & (ci < i1) & (cj >= j0) & (cj < j1)
                if not dans.any():
                    continue
                if cache is None:
                    nj = g.hauteur.shape[1]
                    cases, rang = np.unique(ci[dans] * nj + cj[dans], return_inverse=True)
                    membres = _reperes_objet(objet, g, cases // nj, cases % nj)[0][rang.ravel()]
                else:
                    membres = cache[k][ci[dans] - i0, cj[dans] - j0]
                dedans = np.zeros(n.shape, bool)
                dedans[dans] = membres
                if not dedans.any():
                    continue
                if objet.plans:
                    valeur[dedans] = niveaux_plans[id(objet)]
                    continue
                # shortcut: un cours d'eau remplace la valeur (pas de mélange de deux cours d'eau qui se recouvrent :
                # un seul, la Seine, en 0.29.0) ; à revoir avec un second cours d'eau.
                gi = np.floor((g.n0 + (ci[dedans] + 0.5) * g.pas - G.n0) / G.pas).astype(np.int64)
                gj = np.floor((g.e0 + (cj[dedans] + 0.5) * g.pas - G.e0) / G.pas).astype(np.int64)
                j_min = int(gj.min())
                nj = int(gj.max()) - j_min + 1
                cases, rang = np.unique(gi * nj + (gj - j_min), return_inverse=True)
                cn, ce = G.n0 + (cases // nj + 0.5) * G.pas, G.e0 + (cases % nj + j_min + 0.5) * G.pas
                _, s, f, w = objet.fleuves[0].reperer(ce, cn)
                reperes = (((np.ones(cases.size, bool), s, f, w),), (), ())
                valeur[dedans] = (objet.niveau(t, cn, ce, reperes) - modele.zh)[rang.ravel()]
            return valeur

        return g.au_niveau(niveau_fenetre)

    vue = au_niveau(G, exercice.reperes)
    for g, cache in fines:
        vue = Superposee(fenetre_au_niveau(g, cache), vue)
    return vue


def cote_fenetre(antennes: tuple[Antenne, ...] | None, pas: float = PAS_MIN, portee_max: float | None = None
                 ) -> float | None:
    """Côté (m) de la fenêtre au pas `pas` : celle de la plus grande portée des émetteurs, au plus `portee_max` milles,
    dont le disque, autour de l'antenne où qu'elle soit (rayon côté/2 − 3c/2, `MAILLES_FENETRE`), tient dans CASES_MAX
    cases de `pas` ; côté multiple de MAILLES_FENETRE × `pas` (maille et origines multiples du pas, cases de deux
    fenêtres de même pas confondues). None sans émetteur ou si aucune portée ne tient."""
    if not antennes:
        return None
    multiple = MAILLES_FENETRE * pas
    rapport = 2.0 * MAILLES_FENETRE / (MAILLES_FENETRE - 3)          # côté / rayon couvert
    cotes = [math.ceil(rapport * p * MILLE / multiple) * multiple for a in antennes for p in a.portees_milles
             if portee_max is None or p <= portee_max]
    tenant = [c for c in cotes if (c / pas) ** 2 <= CASES_MAX]
    return max(tenant) if tenant else None


def fenetre_voulue(exercice: _Exercice) -> tuple[int, tuple[int, int]] | None:
    """(rang dans `exercice.cotes`, centre en mailles n et e) de la plus fine des fenêtres à construire, None si
    celles en service conviennent (antenne à moins d'une maille de leur centre) ou sans fenêtre."""
    if exercice.position is None:
        return None
    n, e = exercice.position
    for k, (cote, fenetre) in enumerate(zip(exercice.cotes, exercice.fenetres)):
        if cote is None:
            continue
        maille = cote[0] / MAILLES_FENETRE
        if fenetre is not None:
            kn, ke = fenetre[0]
            if max(abs(n - kn * maille), abs(e - ke * maille)) <= maille:
                continue
        return k, (round(n / maille), round(e / maille))
    return None


def construire_fenetre(donnees: dict, centre: tuple[int, int], cote: float, pas: float = PAS_MIN) -> tuple:
    """(centre, grille au pas `pas` de côté `cote` centrée sur le nœud `centre`, appartenance de ses cases aux plans et
    cours d'eau de la marée d'un monde ou None) ; fonction pure de la position, coûteuse (secondes)."""
    maille = cote / MAILLES_FENETRE
    n, e, demi = centre[0] * maille, centre[1] * maille, cote / 2.0
    monde = donnees["monde"]
    grille = construire_grille({**monde, "emprise": (n - demi, n + demi, e - demi, e + demi)}, pas)
    maree = monde.get("maree_monde")
    return centre, grille, None if maree is None else appartenance_fenetre(maree[0], grille)


def ecart_accord(exercice: _Exercice, reglages: Reglages, heure: float) -> float:
    """Désaccord (Hz) de l'oscillateur local sur le magnétron (fréquence nominale, dérive nulle) à l'heure `heure` :
    MAN : position de la commande, (accord − 0,5)·2·PLAGE_ACCORD ; AFC : désaccord de départ (celui de la commande à
    l'enclenchement de l'AFC ou à la bascule d'émetteur ; nul au début de l'exercice) ramené à zéro linéairement en
    TEMPS_AFC."""
    manuel = (reglages.accord - 0.5) * 2.0 * PLAGE_ACCORD
    if not reglages.afc:
        exercice.afc = None
        return manuel
    if exercice.afc is None:
        exercice.afc = (heure, manuel)
    debut, depart = exercice.afc
    return depart * max(0.0, 1.0 - (heure - debut) / TEMPS_AFC)


def _debut_maree(environnement: Any) -> float:
    """s Unix du pas 0 à l'horloge de l'exercice (`EnvironnementZone.instant(0)`) ; 0 sans horloge."""
    return float(environnement.instant(0)) if hasattr(environnement, "instant") else 0.0


def meme_monde(avant: Any, maree_avant: Any, zone: Any, maree: Any) -> bool:
    """Vrai si la grille et les repères de marée de la zone `avant` (marée d'un monde `maree_avant`, ou None) valent
    pour `zone` (`maree`) : mêmes objets lus (`charger_zone` rend la même zone tant que ses fichiers ne changent pas,
    `Zone.avec_maree` les partage), même emprise et `cote_terre`, même marée dans la grille (marée fixe : sa hauteur),
    même géométrie des cours d'eau et plans d'eau (relue de fleuves.json et plans_eau.json à chaque exercice). Au
    moindre doute, faux : la grille est reconstruite."""
    try:
        if avant is None or any(getattr(zone, c) is not getattr(avant, c)
                                for c in ("terres", "decor", "ouvrages", "bathymetrie")):
            return False
        cles = ("n_min", "n_max", "e_min", "e_max", "cote_terre")
        if [getattr(zone, c) for c in cles] != [getattr(avant, c) for c in cles] or (maree is None) != (
                maree_avant is None):
            return False
        if maree is None:
            return float(zone.maree) == float(avant.maree)
        return (len(maree.fleuves) == len(maree_avant.fleuves) and len(maree.plans) == len(maree_avant.plans)
                and all(np.array_equal(getattr(f, a), getattr(g, a)) for f, g in zip(maree.fleuves, maree_avant.fleuves)
                        for a in ("x", "y", "demi_largeur"))
                and all(np.array_equal(p.geometrie.n, q.geometrie.n) and np.array_equal(p.geometrie.e, q.geometrie.e)
                        for p, q in zip(maree.plans, maree_avant.plans)))
    except Exception:
        return False


def preparer_exercice(numero: int, donnees: dict, ancien: _Exercice | None = None) -> _Exercice:
    """Exercice du processus radar : grille fabriquée depuis la zone vue par le radar ; grille et repères de marée
    repris d'`ancien` s'il est l'exercice précédent et que le serveur dit le monde le même (`meme_monde`)."""
    monde = donnees["monde"]
    maree = monde.get("maree_monde")
    if ancien is not None and ancien.numero == numero - 1 and donnees.get("meme_monde") is True:
        grille, reperes = ancien.grille, ancien.reperes
    else:
        vide = not (monde["terres"] or monde["batiments"] or monde["amers"] or monde["ouvrages"]
                    or monde.get("relief") is not None)
        grille = None if vide else construire_grille(monde)
        reperes = None if maree is None or grille is None else reperes_maree(maree[0], grille)
    cotes = [(c, pas) for pas, portee in FENETRES if grille is not None and grille.pas > pas
             and (c := cote_fenetre(donnees["antennes"], pas, portee)) is not None]
    return _Exercice(numero, donnees, grille, donnees["antennes"], dict(donnees["navires"]), reperes=reperes,
                     cotes=cotes, fenetres=[None] * len(cotes), marees=[maree])


def changer_maree(exercice: _Exercice, version: int) -> None:
    """Marée d'un monde de la version `version` (reçue) mise en service. Repères en cache, fenêtre fine et grille
    gardés : ils ne dépendent que de la géométrie des plans et cours d'eau, la même à tout coefficient (fleuves.json,
    plans_eau.json) ; le niveau d'écluse (PM − marge), porté par le modèle, change avec lui."""
    monde = {**exercice.donnees["monde"], "maree_monde": exercice.marees[version]}
    exercice.donnees = {**exercice.donnees, "monde": monde}
    exercice.version = version


def boucle_radar(entree: Any, controle: Any, resultats: Any, destination: tuple[str, int], reglages: Reglages) -> None:
    """Corps du processus radar (voir l'en-tête du module)."""
    prise = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    exercice: _Exercice | None = None
    bilan = {"lots": 0, "rayons": 0, "octets": 0, "calcul_moyen": 0.0, "calcul_max": 0.0, "sautes": 0,
             "erreurs": 0, "grille": "aucune", "fenetres": 0, "fenetre_duree": 0.0, "sautes_fenetre": 0,
             "calcul_max_fenetre": 0.0}
    calcul_total = 0.0
    travail = None                    # fenêtre fine en construction : (exercice, rang, fil, sortie, début)
    en_retard = False                 # le dernier lot a sauté des instantanés : aucune construction lancée

    def traiter(message: tuple) -> bool:
        """Un message de commande ; vrai pour « fin »."""
        nonlocal exercice, reglages
        genre = message[0]
        if genre == "fin":
            return True
        if genre == "exercice":
            debut = time.perf_counter()
            exercice = preparer_exercice(message[1], message[2], exercice)
            g = exercice.grille
            bilan["grille"] = ("aucune" if g is None else
                               f"{g.hauteur.shape[0]}×{g.hauteur.shape[1]} au pas de {g.pas:g} m en "
                               f"{time.perf_counter() - debut:.2f} s")
        elif genre == "navires" and exercice is not None and message[1] == exercice.numero:
            exercice.navires = dict(message[2])
        elif genre == "maree" and exercice is not None and message[1] == exercice.numero:
            exercice.marees.append(message[2])            # en service aux instantanés qui la demandent
        elif genre == "reglages":
            try:
                reglages = appliquer_reglages(reglages, message[1],
                                              exercice.antennes if exercice is not None else None)
            except ValueError as panne:
                print(f"radar : {panne}", file=sys.stderr, flush=True)
        return False

    try:
        while True:
            if travail is not None and not travail[2].is_alive():      # construite : en service au lot suivant
                pour, rang, _, sortie, debut = travail
                travail = None
                if not sortie:
                    pour.cotes[rang] = None                           # panne (dite par le thread) : sans elle
                elif pour is exercice:
                    exercice.fenetres[rang] = tuple(sortie)
                    bilan["fenetres"] += 1
                    bilan["fenetre_duree"] = max(bilan["fenetre_duree"], time.perf_counter() - debut)
            voulue = None if travail is not None or exercice is None or en_retard else fenetre_voulue(exercice)
            if voulue is not None:
                rang, centre = voulue
                sortie: list = []
                fil = threading.Thread(target=lambda s, *a: s.extend(construire_fenetre(*a)), name="radar-fenetre",
                                       args=(sortie, exercice.donnees, centre, *exercice.cotes[rang]), daemon=True)
                travail = (exercice, rang, fil, sortie, time.perf_counter())
                fil.start()
            fin = False
            while not fin:                                # messages de commande, dans l'ordre
                try:
                    fin = traiter(controle.get_nowait())
                except queue.Empty:
                    break
            if fin:
                break
            try:
                dernier = entree.get(timeout=0.05)
            except queue.Empty:
                continue
            en_retard = False
            pris = 1
            while True:                                   # en retard : seul le dernier instantané compte
                try:
                    suivant = entree.get_nowait()
                except queue.Empty:
                    break
                bilan["sautes"] += 1
                bilan["sautes_fenetre"] += travail is not None
                en_retard = True
                dernier = suivant
                pris += 1
            if pris >= TAILLE_FILE:
                # File pleine : le serveur a jeté les plus récents, celui-ci est périmé (jusqu'à 5 s). Aucun lot ; le
                # suivant, frais, repart du gisement courant, sans tour rattrapé.
                bilan["sautes"] += 1
                bilan["sautes_fenetre"] += travail is not None
                if exercice is not None:
                    exercice.dernier = None
                continue
            numero, pas, heure, noms, poses, meteo, version = dernier
            if exercice is None or numero != exercice.numero:
                continue
            debut = time.perf_counter()
            # Marée de l'instantané : attendue si elle n'est pas encore là (deux files, sans ordre entre elles).
            # shortcut: aucune issue si le modèle n'arrive jamais (radar muet) ; à revoir si l'envoi peut échouer.
            while not fin and exercice.numero == numero and len(exercice.marees) <= version:
                try:
                    fin = traiter(controle.get(timeout=1.0))
                except queue.Empty:
                    pass
            if fin:
                break
            if exercice.numero != numero:                 # nouvel exercice reçu pendant l'attente
                continue
            if version != exercice.version:
                changer_maree(exercice, version)
            datagrammes = calculer_lot(exercice, reglages, pas, heure, noms, poses, meteo)
            for datagramme in datagrammes:
                try:
                    prise.sendto(datagramme, destination)
                    bilan["octets"] += len(datagramme)
                except OSError:
                    bilan["erreurs"] += 1
            duree = time.perf_counter() - debut
            if datagrammes:
                bilan["lots"] += 1
                bilan["rayons"] += len(datagrammes)
                calcul_total += duree
                bilan["calcul_max"] = max(bilan["calcul_max"], duree)
                bilan["calcul_moyen"] = calcul_total / bilan["lots"]
                if travail is not None:
                    bilan["calcul_max_fenetre"] = max(bilan["calcul_max_fenetre"], duree)
    finally:
        prise.close()
        resultats.put(bilan)

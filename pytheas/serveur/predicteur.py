# ETDEL © 2026 — prédicteur de manœuvre : simulation accélérée du navire joué, dans un processus séparé (0.4.0)
"""Prédiction de manœuvre du navire joué (message UDP « prediction » du protocole v0, `pytheas.commun.protocole`).

Principe
--------
Une prédiction est une simulation accélérée du même modèle physique que l'exercice (architecture « prédicteur,
processus séparés »), jamais une extrapolation cinématique : depuis l'état d'un pas du monde, les ordres et les
réglages d'environnement en cours tenus constants (ordres et réglages acceptés et pas encore appliqués compris),
`predire` fait tourner un `Monde` à un seul navire. Rien n'y est recopié : même modèle (`ModeleNavire`, mêmes modules
dans l'ordre du registre), même intégrateur et même déroulement d'un pas (`Monde.avancer` : ordres appliqués au début
du premier pas, environnement, `pas_rk4`, mises à jour discrètes des modules), même fournisseur d'environnement que
l'exercice, avec les réglages (vent, courant) que la demande emporte. Seul le pas d'intégration change :
PAS_PREDICTION au lieu du pas de l'exercice. Le fournisseur reçoit le numéro du pas du monde qui correspond à
l'heure prédite (pas de départ + heure écoulée / dt), comme si le monde avançait.

Résultat : (n, e, ψ_g) aux instants k·échantillon, k = 0…horizon/échantillon (points[0] : l'état de départ), dans
le plan de calcul (m, m, rad ; cap grille non borné). Calcul divergent (un nombre non fini dans l'état, ou une
erreur arithmétique des fonctions mathématiques sur des valeurs démesurées) : None, la prédiction est absente.

Pas d'intégration
-----------------
Choisi par mesure contre le pas de l'exercice, 0,02 s (lot S de 0.4.0) : KVLCC2 de `essai_libre`, 600 s prédites
depuis des états pris dans le monde au pas de 0,02 s, ordres figés ; écart de position du milieu et de cap au bout
de 600 s (le maximum sur tous les points de la prédiction est le même). Critère : ≤ 10 m et ≤ 0,5° partout ; le
plus grand pas ≤ 1 s qui divise l'échantillon et tient le critère partout est retenu. Écarts (m / degrés) :

    cas (ordres figés au départ de la prédiction)              0,25 s          0,5 s           1 s
    route droite à 6, 10 et 15,5 nœuds                         < 0,001         < 0,001         < 0,001
    giration ±35° depuis 6, 10 et 15,5 nœuds                   < 0,001         0,003 / 0,0001  2,8 / 0,21
    barre en mouvement (5 s après un ordre de 35°)             < 0,001         0,002 / 0,0000  2,6 / 0,17
    contre-barre −35° après 120 s de giration                  < 0,001         < 0,001         3,1 / 0,20
    zig-zag 20/20 en cours (10 et 15,5 nœuds, t = 40 à 160 s)  < 0,001         < 0,001         0,15 / 0,036
    10 nœuds → Stop ; → En avant toute                         < 0,001         < 0,001         < 0,001
    10 nœuds → Stop et barre 35°                               < 0,001         0,002 / 0,0000  2,3 / 0,11
    stoppé → En avant toute, barre 0 ou 35° (basse vitesse)    < 0,001         0,001 / 0,0001  2,2 / 0,26
    départ de essai_arret ; essai_arret → Demi en avant        < 0,001         < 0,001         < 0,001
    petites barres 1, 2, 5 et 10° depuis 6, 10 et 15,5 nœuds   0,013 / 0,0003  0,045 / 0,0010  101 / 3,8

Retenu : 0,5 s. Le pas de 1 s tient les cas du contrat (pire 3,1 m et 0,26°) mais pas les petites barres, d'où les
lignes ajoutées : la zone linéaire de l'appareil à gouverner (constante de temps τ = 0,21 s, `safrans.py`) est hors
du domaine de stabilité du RK4 à 1 s (|h/τ| = 4,7 > 2,8) et la barre réelle s'y fige à 0,5° de l'ordre (point fixe
parasite : les quatre étapes du RK4 se compensent), soit une erreur de moitié sur une barre de 1° (101 m et 3,8° à
15,5 nœuds). À 0,5 s, |h/τ| = 2,3 : stable. Coût d'une prédiction de 600 s sur le PC de développement : 125 ms au
pas de 0,5 s (62 ms à 1 s, 250 ms à 0,25 s).

Ferry bi-hélice (0.5.0, lot S ; tests/scenarios/test_bihelice.py) : même mesure, 600 s depuis essai_ferry_libre
(15,6 nœuds) et essai_ferry_arret (stoppé), ordres figés et suivis tels quels (« regime_<nom> » par ligne d'arbres,
« propulseur_<nom> », poussée réelle du propulseur prise dans l'état) : route droite, giration 35°, barre 1°, une
ligne d'arbres stoppée (avec ou sans barre 35°), stop et propulseur d'étrave à 15,6 nœuds, propulseur seul à ±1 et
−0,3 navire stoppé, propulseur et une ligne en avant toute, les deux lignes en avant toute et barre 35° depuis
l'arrêt. Écart au pas de 0,5 s, au plus sur toute la prédiction : 0,074 m (barre 1°) et 0,0033° (propulseur −0,3) ;
le pas retenu convient. La montée du propulseur (zone linéaire de constante de temps 0,25 s, module
propulseurs_lateraux) et la barre (0,22 s) restent dans le domaine de stabilité du RK4 (|h/τ| = 2,0 et 2,3).
Ces constantes de temps viennent de navire.toml (temps de montée, vitesse de barre) : un navire dont une zone linéaire
donnerait h/τ > RAPPORT_PAS_TAU_MAX au pas de prédiction est refusé au démarrage, avec la clé à élargir
(`verifier_stabilite`).

Ferry classe E-Flexer (0.6.0, lot S ; tests/scenarios/test_eflexer.py) : hélices à pas variable (servomoteur de pas,
actionneur « pas_<nom> », zone linéaire de constante de temps 0,57 s, h/τ = 0,88), deux safrans séparés (0,22 s,
h/τ = 2,3), trois propulseurs d'étrave (0,25 s, h/τ = 2,0). Même mesure, 600 s depuis essai_eflexer_libre (22 nœuds),
essai_eflexer_une_ligne (18 nœuds sur une ligne, l'autre en drapeau) et essai_eflexer_arret (stoppé), ordres figés
et suivis tels quels (« pas_<nom> », « drapeau_<nom> », « barre_<nom> », « propulseur_<nom> ») : route droite,
giration 35°, barre 1°, une ligne mise en drapeau, pas nul et pas maximal (limite de charge active) sur les deux
lignes, une ligne au pas maximal avec barre 10°, propulseurs seuls à +1 et −0,3, propulseurs à −1 et une ligne au pas
maximal, les deux lignes au pas maximal et barre 35° depuis l'arrêt. Écart au pas de 0,5 s, au plus sur toute la
prédiction : 0,097 m (barre 1°) et 0,0040° (propulseurs à −0,3) ; le pas retenu convient. Coût d'un calcul de 600 s
(PC de développement) : 282 à 383 ms hors de l'ouvrier ; dans l'ouvrier, 318 à 341 ms (ligne bâbord en drapeau,
propulseur et barre 10°) et, au pire, 397 à 407 ms (limiteur de charge actif sur les deux lignes, dont la dichotomie
tourne à chaque étage du RK4 : deux lignes au pas maximal à 22 nœuds, ou depuis l'arrêt avec barre 35°), soit
3c ≈ 1,2 s, au-delà du budget de délai (voir HORIZON_PREDICTION_MAX).

Processus séparé
----------------
`Predicteur` fait tourner les prédictions dans un processus ouvrier (`ProcessPoolExecutor`, un seul ouvrier,
contexte « spawn », aussi dans l'exécutable figé où `multiprocessing.freeze_support` aiguille le sous-processus).
L'ouvrier construit une fois pour toutes, dans son initialiseur, le modèle du navire (`modele_depuis_navire`, la
fonction de l'exercice) à partir du navire.toml lu, et reçoit le fournisseur d'environnement de l'exercice lui-même,
transmis par pickle (le fournisseur est un objet picklable : voir `pytheas.serveur.scenario.exercice`) : le monde et
l'ouvrier calculent avec le même environnement. Chaque demande transmet l'état (`EtatNavire`, jamais modifié après
sa création), les ordres (dictionnaire) et les réglages d'environnement (`ReglagesEnvironnement`, immuable) ; le
résultat revient par un futur attendable depuis asyncio. L'ouvrier
ignore Ctrl+C et Ctrl+Break dès son initialiseur passé (`pret` rempli ; avant, un tel signal le tue : le serveur
réseau attend donc `pret` avant d'annoncer PRET) : il partage la console et le groupe de processus du serveur, et
c'est le serveur qui l'arrête (`Predicteur.arreter` : plus aucun processus ensuite, l'ouvrier est terminé s'il ne
s'arrête pas de lui-même dans le délai). Serveur tué sans arrêt propre (gestionnaire des tâches, lanceur qui le
termine au bout de 10 s) : un thread de l'ouvrier attend la fin du serveur et termine l'ouvrier aussitôt (mesuré :
0,05 à 0,25 s). Sous Windows, un ouvrier qui attend entre deux calculs est classé par le système en arrière-plan
économe (EcoQoS, « power throttling ») : bridé, un calcul de 600 s y passait de 128 à 350 ms environ à ×1 (revue
0.4.0), hors des budgets de processeur et de délai du serveur réseau. Son initialiseur l'en retire
(`pytheas.commun.systeme.soustraire_au_bridage`, vitesse d'exécution ; le serveur fait de même pour lui).

Message
-------
`message_prediction` : n et e arrondis au décimètre, cap grille ramené dans [0, 2π[ et arrondi à 1e-5 rad (un
arrondi à 2π devient 0). Pire cas (`taille_pire_cas` : numéro, pas et heure maximaux, coordonnées de
COORDONNEE_MAX en valeur absolue) : à HORIZON_PREDICTION_MAX = 600 s, 4 257 octets pour « propre » et 4 331 pour un
nom de 40 caractères accentués, sous TAILLE_MAX_DATAGRAMME (8 192) ; le datagramme tiendrait jusqu'à 900 s
(6 371 octets). Le nom du navire, que la bibliothèque ne borne pas, est contrôlé au
démarrage (`verifier_taille`).
"""

from __future__ import annotations

import asyncio
import math
import multiprocessing
import os
import signal
import threading
import time
from concurrent.futures import Future, ProcessPoolExecutor
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Mapping

import numpy as np

from pytheas.commun.protocole import (
    ECHANTILLON_PREDICTION, HORIZON_PREDICTION_DEFAUT, PREDICTION, TAILLE_MAX_DATAGRAMME, angle_0_2pi, encoder,
)
from pytheas.commun.systeme import BRIDAGE_VITESSE, soustraire_au_bridage
from pytheas.commun.types import EtatNavire, ReglagesEnvironnement
from pytheas.serveur.integrateur import ModeleNavire
from pytheas.serveur.monde import PAS_NOMINAL, FournisseurEnvironnement, Monde
from pytheas.serveur.physique import machine, propulseurs_lateraux, safrans

if TYPE_CHECKING:
    from pytheas.serveur.scenario.exercice import Exercice

PAS_PREDICTION = 0.5            # s, pas d'intégration de la prédiction (mesure : voir l'en-tête)
# Plus grand rapport h/τ admis entre le pas de prédiction et la constante de temps de la zone linéaire d'un
# actionneur (verifier_stabilite). Le RK4 est stable sur ẋ = −x/τ pour h/τ < 2,7853 (racine réelle de
# R(z) = 1 + z + z²/2 + z³/6 + z⁴/24 = 1, CALCULÉ), mais l'écart n'y est presque plus réduit (R → 1). ESTIME : marge
# prise à 2,5, où R = 0,65 (l'écart à l'ordre baisse d'un tiers à chaque pas) ; actionneurs en service mesurés
# corrects par le lot S (voir l'en-tête) : barre du KVLCC2 et du ferry, h/τ = 2,34 et 2,31 (R = 0,51) ; propulseur
# d'étrave du ferry, h/τ = 2,0 (R = 0,33).
RAPPORT_PAS_TAU_MAX = 2.5
# s, horizon admis par le serveur (option --horizon-prediction). Le poste montre ses silhouettes sur une durée de
# 1 min au moins, et au plus de l'horizon moins une minute (âge possible de la prédiction devant l'heure affichée,
# MARGE_HORIZON de phileas/poste/manoeuvre.gd) : à 60 s, la silhouette d'une minute tombait au-delà du dernier point
# dès que la prédiction avait vieilli, absente de 87 % des images à ×1 (revue 0.4.0).
HORIZON_PREDICTION_MIN = 120.0
# s. Borné par le délai ordre → prédiction publiée (0,5 s au plus à ×1, lot S de 0.4.0) : le délai atteint 3c au
# pire (REPOS_PREDICTION_MIN de pytheas.serveur.reseau), c étant la durée d'un calcul (PC de développement, ouvrier
# non bridé). Revue de 0.4.0 : c ≈ 0,23 ms par seconde d'horizon, 3c = 0,46 s à 660 s, horizon maximal admis alors
# (900 s menait à 0,62 s). Le module vent (J1b, résistance de l'air du navire en route) porte c à 0,261 ms par
# seconde d'horizon en air calme (mesure d'intégration J1b, dans l'ouvrier, barre 20° : 660 s en 172 ms, 3c =
# 0,52 s, hors budget) : horizon maximal ramené à 600 s, l'horizon par défaut (157 ms, 3c = 0,47 s). Avec vent et
# courant réglés, le fournisseur calcule en plus la convergence à chaque pas : 168 ms à 600 s (0,280 ms/s), 3c =
# 0,505 s, 1 % au-delà du budget dans ce pire cas théorique. Ferry bi-hélice (0.5.0, mesure du lot S dans l'ouvrier,
# 7 calculs de 600 s, barre 20°, une ligne stoppée ou le propulseur) : 201 à 206 ms au plus court, 3c = 0,60 à
# 0,62 s, 20 % au-delà du budget (deux hélices, safran équivalent, propulseur) : limite connue, horizon maximal
# laissé à 600 s en attendant une décision (horizon réduit pour ce navire, ou coût d'un pas réduit). Ferry classe
# E-Flexer (0.6.0, dans l'ouvrier, 5 calculs de 600 s ; série B de Wageningen à chaque évaluation, limiteur de charge
# par dichotomie à chaque étage du RK4 quand il agit, deux safrans, trois propulseurs) : 318 à 341 ms avec une ligne
# en drapeau, le propulseur et barre 10° (lot S, puis revue) ; pire cas mesuré à la revue, limiteur actif sur les
# deux lignes (pas maximal à 22 nœuds, ou depuis l'arrêt avec barre 35°) : 397 à 407 ms, 3c ≈ 1,2 s, 2,4 fois le
# budget (horizon tenant le budget sur ce pire cas : environ 250 s ; giration à 17° de barre au pas de route : 375 ms
# en moyenne sur le vrai serveur, à ×20) : même limite connue, même attente de décision, à
# dimensionner sur ce pire cas (horizon réduit pour ce navire, ou limiteur moins coûteux : sécante ou Newton, pas
# limite calculé une fois par pas). Le pire cas d'un message tient dans un datagramme (voir l'en-tête et
# taille_pire_cas).
HORIZON_PREDICTION_MAX = 600.0
DECIMALES_POSITION = 1          # n, e publiés au décimètre
DECIMALES_CAP = 5               # cap grille publié à 1e-5 rad
DELAI_ARRET_OUVRIER = 5.0       # s laissées à l'ouvrier pour finir son calcul et s'arrêter avant d'être terminé

# Pire cas d'un message : coordonnées du plan de calcul de COORDONNEE_MAX en valeur absolue (100 000 km), bien
# au-delà de toute emprise de zone (que la bibliothèque ne borne pas) et de tout trajet d'un navire autour d'elle :
# le quart de méridien fait 10 002 km. Une prédiction qui en sortirait quand même ne serait pas envoyée (absente).
COORDONNEE_MAX = 1.0e8          # m
ENTIER_MAX = 2**53 - 1          # numero, pas : entiers que Godot relit exactement (protocole)

Point = tuple[float, float, float]


# --- Fonction pure ----------------------------------------------------------------------------------------
def nombre_points(horizon: float, echantillon: float) -> int:
    """Nombre de points d'une prédiction : horizon/échantillon + 1 ; ValueError si l'horizon n'est pas un multiple
    entier (strictement positif) de l'échantillon."""
    if not (math.isfinite(horizon) and math.isfinite(echantillon) and horizon > 0.0 and echantillon > 0.0):
        raise ValueError(f"horizon {horizon!r} et échantillon {echantillon!r} : nombres finis > 0 attendus")
    rapport = horizon / echantillon
    if abs(rapport - round(rapport)) > 1e-9 * rapport:
        raise ValueError(f"horizon {horizon:g} s : multiple de l'échantillon ({echantillon:g} s) attendu")
    return int(round(rapport)) + 1


def pas_par_echantillon(echantillon: float, pas: float) -> int:
    """Nombre de pas d'intégration entre deux points ; ValueError si `pas` ne divise pas l'échantillon."""
    if not (math.isfinite(pas) and pas > 0.0):
        raise ValueError(f"pas d'intégration {pas!r} : nombre fini > 0 attendu")
    rapport = echantillon / pas
    if rapport < 1.0 - 1e-9 or abs(rapport - round(rapport)) > 1e-9 * rapport:
        raise ValueError(f"pas d'intégration {pas:g} s : il doit diviser l'échantillon ({echantillon:g} s)")
    return int(round(rapport))


def predire(modele: ModeleNavire, etat: EtatNavire, ordres: Mapping[str, float],
            environnement: FournisseurEnvironnement, navire: str, numero_pas: int,
            horizon: float = HORIZON_PREDICTION_DEFAUT, echantillon: float = ECHANTILLON_PREDICTION,
            pas: float = PAS_PREDICTION, dt: float = PAS_NOMINAL,
            reglages: ReglagesEnvironnement = ReglagesEnvironnement()) -> list[Point] | None:
    """Positions prédites (n, e, ψ_g) aux instants k·échantillon, k = 0…horizon/échantillon ; None si le calcul
    diverge.

    `etat` : état du navire à la fin du pas `numero_pas` du monde (non modifié) ; `ordres` : ordres en cours, tenus
    constants, appliqués au début du premier pas comme le fait le monde ; `environnement` : fournisseur de
    l'exercice (numéros de pas du monde, au pas `dt`) ; `pas` : pas d'intégration, diviseur de l'échantillon ;
    `reglages` : réglages d'environnement en cours (vent, courant), tenus constants.
    """
    points_attendus = nombre_points(horizon, echantillon)
    pas_echantillon = pas_par_echantillon(echantillon, pas)
    rapport = pas / dt

    def environnement_decale(nom: str, etat_navire: EtatNavire, numero: int, reglages_monde: ReglagesEnvironnement):
        return environnement(nom, etat_navire, numero_pas + round(numero * rapport), reglages_monde)

    monde = Monde(dt=pas, environnement=environnement_decale, reglages_environnement=reglages)
    monde.ajouter_navire(navire, modele, etat)
    monde.recevoir(navire, ordres)
    points: list[Point] = []
    # Une divergence se manifeste par des NaN ou des infinis (numpy) ou par une erreur des fonctions de math sur des
    # valeurs démesurées : l'une comme l'autre rend la prédiction absente, sans avertissement dans le journal.
    with np.errstate(all="ignore"):
        try:
            while True:
                eta = monde.etats[navire].eta
                point = (float(eta[0]), float(eta[1]), float(eta[5]))
                if not all(map(math.isfinite, point)):
                    return None
                points.append(point)
                if len(points) == points_attendus:
                    return points
                for _ in range(pas_echantillon):
                    monde.avancer()
                    courant = monde.etats[navire]
                    if not (np.isfinite(courant.eta).all() and np.isfinite(courant.nu).all()):
                        return None
        except (ArithmeticError, ValueError):
            return None


# --- Message ----------------------------------------------------------------------------------------------
def message_prediction(numero: int, numero_pas: int, heure: float, navire: str, echantillon: float,
                       points: list[Point]) -> dict[str, Any]:
    """Message protocole « prediction » complet ; arrondis : n, e au décimètre, cap grille à 1e-5 rad dans [0, 2π[."""
    return {
        "type": PREDICTION,
        "numero": int(numero),
        "pas": int(numero_pas),
        "heure": float(heure),
        "navire": navire,
        "echantillon": float(echantillon),
        "points": [[_position(n), _position(e), _cap(cap)] for n, e, cap in points],
    }


def _position(valeur: float) -> float:
    return round(valeur, DECIMALES_POSITION) + 0.0     # + 0.0 : pas de « -0.0 » publié


def _cap(cap_grille: float) -> float:
    arrondi = round(angle_0_2pi(cap_grille), DECIMALES_CAP)
    return 0.0 if arrondi >= 2.0 * math.pi else arrondi    # 6.28319 > 2π : c'est le Nord grille


def taille_pire_cas(navire: str, horizon: float, echantillon: float = ECHANTILLON_PREDICTION,
                    dt: float = PAS_NOMINAL) -> int:
    """Octets du plus long message « prediction » possible pour ce navire et cet horizon (numéro, pas et heure
    maximaux ; coordonnées de COORDONNEE_MAX en valeur absolue, négatives, une décimale ; cap de 7 caractères)."""
    coordonnee = -(COORDONNEE_MAX - 0.1)
    points = [(coordonnee, coordonnee, 1.23457)] * nombre_points(horizon, echantillon)
    message = message_prediction(ENTIER_MAX, ENTIER_MAX, ENTIER_MAX * dt + 0.01, navire, echantillon, points)
    return len(encoder(message))


def verifier_taille(navire: str, horizon: float, echantillon: float = ECHANTILLON_PREDICTION,
                    dt: float = PAS_NOMINAL) -> None:
    """ValueError si le pire cas d'une prédiction de ce navire ne tient pas dans un datagramme."""
    taille = taille_pire_cas(navire, horizon, echantillon, dt)
    if taille > TAILLE_MAX_DATAGRAMME:
        raise ValueError(f"prédiction de « {navire} » sur {horizon:g} s : jusqu'à {taille} octets, au-delà d'un "
                         f"datagramme ({TAILLE_MAX_DATAGRAMME} octets) ; réduire l'horizon")


def constantes_de_temps(donnees_navire: dict) -> list[tuple[str, str, float]]:
    """(organe, clé de navire.toml qui élargit la zone linéaire, τ en s) des actionneurs à zone linéaire du navire :
    servomoteurs de pas des lignes à pas variable (`physique/machine.py`, 0.6.0), appareils à gouverner
    (`physique/safrans.py`) et propulseurs latéraux (`physique/propulseurs_lateraux.py`)."""
    resultat: list[tuple[str, str, float]] = []
    moteur = machine.creer(donnees_navire)
    if isinstance(moteur, machine.MachinePasVariable):
        resultat += [(f"servomoteur de pas de la ligne « {ligne.nom} »", "zone_lineaire_pas", ligne.tau)
                     for ligne in moteur.lignes]
    gouverne = safrans.creer(donnees_navire)
    if gouverne is not None:
        organes = gouverne.appareils if isinstance(gouverne, safrans.SafranEquivalent) else gouverne.safrans
        resultat += [(f"appareil à gouverner du safran n° {i + 1}", "zone_lineaire_barre_deg", organe.tau)
                     for i, organe in enumerate(organes)]
    lateraux = propulseurs_lateraux.creer(donnees_navire)
    if lateraux is not None:
        resultat += [(f"propulseur « {p.nom} »", "zone_lineaire", p.tau) for p in lateraux.propulseurs]
    return resultat


def verifier_stabilite(navire: str, donnees_navire: dict, pas: float = PAS_PREDICTION) -> None:
    """ValueError si une zone linéaire d'actionneur du navire est trop raide pour le RK4 au pas de la prédiction.

    Sur ẋ = −x/τ, un pas de RK4 multiplie l'écart par R(−h/τ) = 1 − h/τ + (h/τ)²/2 − (h/τ)³/6 + (h/τ)⁴/24 :
    instable au-delà de h/τ = 2,785, et de plus en plus lent à rejoindre l'ordre en s'en approchant (R → 1) ; au-delà,
    la barre, le pas ou le régime du propulseur de la prédiction se figent loin de l'ordre (propulseur à 2 s de montée,
    h/τ = 5 : 95 % du régime, 90 % de la poussée). Ce pas n'est pas celui de l'exercice (20 ms) : seul le prédicteur est concerné, d'où le
    contrôle ici, au démarrage du serveur, plutôt qu'à la lecture de navire.toml (les maquettes, jamais jouées, ont
    des τ de quelques centièmes de seconde)."""
    for organe, cle, tau in constantes_de_temps(donnees_navire):
        if pas / tau > RAPPORT_PAS_TAU_MAX:
            raise ValueError(
                f"« {navire} », {organe} : zone linéaire de constante de temps {tau:.3f} s, trop courte pour le pas "
                f"de prédiction de {pas:g} s (h/τ = {pas / tau:.2f} > {RAPPORT_PAS_TAU_MAX:g} ; τ ≥ "
                f"{pas / RAPPORT_PAS_TAU_MAX:.3f} s attendu) ; élargir {cle} dans navire.toml")


# --- Processus ouvrier --------------------------------------------------------------------------------------
@dataclass(frozen=True)
class ResultatPrediction:
    """Ce que rend l'ouvrier pour une demande."""

    points: list[Point] | None      # None : calcul divergent
    duree: float                    # s d'horloge du calcul, dans l'ouvrier
    cpu: float                      # s de processeur consommées par l'ouvrier depuis son initialisation


@dataclass(frozen=True)
class _Reglages:
    """Arguments picklables de l'initialiseur de l'ouvrier."""

    donnees_navire: dict
    environnement: FournisseurEnvironnement     # fournisseur de l'exercice, picklable
    navire: str
    horizon: float
    echantillon: float
    pas: float
    dt: float


_ouvrier: dict[str, Any] = {}       # dans le processus ouvrier : modèle, environnement et réglages


def _initialiser_ouvrier(reglages: _Reglages) -> None:
    """Initialiseur de l'ouvrier : signaux de console ignorés, surveillance du serveur, retrait du bridage
    d'exécution de Windows, modèle construit une fois (le fournisseur d'environnement arrive tout fait)."""
    for nom in ("SIGINT", "SIGBREAK"):
        numero = getattr(signal, nom, None)
        if numero is not None:
            signal.signal(numero, signal.SIG_IGN)
    threading.Thread(target=_surveiller_serveur, name="surveillance-serveur", daemon=True).start()
    soustraire_au_bridage(BRIDAGE_VITESSE)
    debut = time.perf_counter()
    from pytheas.serveur.navire import modele_depuis_navire

    _ouvrier["modele"] = modele_depuis_navire(reglages.donnees_navire)
    _ouvrier["environnement"] = reglages.environnement
    _ouvrier["reglages"] = reglages
    _ouvrier["initialisation"] = time.perf_counter() - debut
    _ouvrier["cpu_depart"] = time.process_time()


def _surveiller_serveur() -> None:
    """Thread de l'ouvrier : le termine dès que le serveur meurt sans l'avoir arrêté (processus tué).

    Sans lui, l'ouvrier attendrait sans fin sa prochaine demande : il garde lui-même une extrémité d'écriture de sa
    file de demandes (transmise par « spawn »), qui ne voit donc jamais de fin, et il garderait ouverts les tubes de
    sortie du serveur (le lanceur, qui les lit jusqu'au bout, attendrait aussi).
    """
    serveur = multiprocessing.parent_process()
    if serveur is not None:
        serveur.join()
        os._exit(0)


def _presenter_ouvrier() -> tuple[int, float]:
    """(numéro du processus ouvrier, s d'horloge de son initialisation) : première demande, qui le démarre."""
    return os.getpid(), _ouvrier["initialisation"]


def _calculer(etat: EtatNavire, ordres: dict[str, float], numero_pas: int,
              environnement: ReglagesEnvironnement) -> ResultatPrediction:
    """Une prédiction, dans l'ouvrier."""
    reglages: _Reglages = _ouvrier["reglages"]
    debut = time.perf_counter()
    points = predire(_ouvrier["modele"], etat, ordres, _ouvrier["environnement"], reglages.navire, numero_pas,
                     reglages.horizon, reglages.echantillon, reglages.pas, reglages.dt, environnement)
    return ResultatPrediction(points, time.perf_counter() - debut, time.process_time() - _ouvrier["cpu_depart"])


class Predicteur:
    """Prédictions du navire joué dans un processus séparé : démarrage, demandes, arrêt sans processus restant.

    Utilisé depuis un seul thread (la boucle asyncio du serveur réseau). Une panne de l'ouvrier (processus mort,
    exception) se lit dans le futur de la demande ; c'est l'appelant qui décide de la suite.
    """

    def __init__(self, donnees_navire: dict, environnement: FournisseurEnvironnement, navire: str,
                 horizon: float = HORIZON_PREDICTION_DEFAUT, echantillon: float = ECHANTILLON_PREDICTION,
                 pas: float = PAS_PREDICTION, dt: float = PAS_NOMINAL) -> None:
        """ValueError si l'horizon n'est pas un multiple de l'échantillon, si le pas ne divise pas l'échantillon, si
        le pire cas d'un message ne tient pas dans un datagramme, ou si le RK4 au pas de prédiction ne suit pas un
        actionneur du navire (verifier_stabilite). `environnement` : fournisseur de l'exercice, picklable (il est
        transmis à l'ouvrier)."""
        nombre_points(horizon, echantillon)
        pas_par_echantillon(echantillon, pas)
        verifier_taille(navire, horizon, echantillon, dt)
        verifier_stabilite(navire, donnees_navire, pas)
        self.navire = navire
        self.horizon = float(horizon)
        self.echantillon = float(echantillon)
        self.pas = float(pas)
        self._reglages = _Reglages(donnees_navire, environnement, navire, self.horizon, self.echantillon, self.pas,
                                   float(dt))
        self._executeur: ProcessPoolExecutor | None = None
        self.pret: Future | None = None   # (numéro du processus, s d'initialisation), une fois l'ouvrier prêt

    @classmethod
    def pour_exercice(cls, exercice: Exercice, horizon: float = HORIZON_PREDICTION_DEFAUT,
                      pas: float = PAS_PREDICTION) -> Predicteur:
        """Prédicteur du navire joué de l'exercice : son navire.toml et le fournisseur d'environnement du monde."""
        navire = exercice.navires[exercice.navire_joue]
        return cls(navire.donnees, exercice.monde.environnement, exercice.navire_joue, horizon,
                   ECHANTILLON_PREDICTION, pas, exercice.monde.dt)

    def demarrer(self) -> None:
        """Lance l'ouvrier ; son initialisation se fait en arrière-plan (`pret` est rempli quand elle est finie)."""
        if self._executeur is not None:
            raise RuntimeError("prédicteur déjà démarré")
        self._executeur = ProcessPoolExecutor(max_workers=1, mp_context=multiprocessing.get_context("spawn"),
                                              initializer=_initialiser_ouvrier, initargs=(self._reglages,))
        self.pret = self._executeur.submit(_presenter_ouvrier)

    def demander(self, etat: EtatNavire, ordres: Mapping[str, float], numero_pas: int,
                 reglages: ReglagesEnvironnement = ReglagesEnvironnement()) -> asyncio.Future[ResultatPrediction]:
        """Demande une prédiction, avec les réglages d'environnement en cours ; à appeler dans la boucle asyncio. Les
        demandes s'exécutent l'une après l'autre."""
        if self._executeur is None:
            raise RuntimeError("prédicteur non démarré")
        return asyncio.wrap_future(self._executeur.submit(_calculer, etat, dict(ordres), int(numero_pas), reglages))

    def arreter(self, attente: float = DELAI_ARRET_OUVRIER) -> None:
        """Arrête l'ouvrier : le calcul en cours se termine (`attente` s au plus), les demandes en attente sont
        annulées ; au-delà, l'ouvrier est terminé. Bloquant ; sans effet si le prédicteur n'a pas démarré."""
        executeur, self._executeur = self._executeur, None
        if executeur is None:
            return
        # Processus copiés avant shutdown, qui oublie la table (même démarche que terminate_workers de Python 3.14,
        # absent de Python 3.13 que le projet admet encore) ; attente bornée, que shutdown(wait=True) n'offre pas.
        processus = list((executeur._processes or {}).values())
        executeur.shutdown(wait=False, cancel_futures=True)
        echeance = time.monotonic() + attente
        for ouvrier in processus:
            ouvrier.join(max(echeance - time.monotonic(), 0.0))
            if ouvrier.is_alive():
                ouvrier.terminate()
                ouvrier.join(attente)

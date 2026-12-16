# ETDEL © 2026 — types communs : état d'un navire, commandes, efforts, environnement local, contrat des modules (§ 4.5)
"""Types partagés par le serveur, les modules physiques, le banc d'essais et les outils.

Conventions (§ 4.7) : SI ; repère de calcul Nord grille–Est–Bas (n, e, d) ; repère navire x avant,
y tribord, z bas, origine O au milieu de Lpp, dans le plan diamétral, à la flottaison au repos ;
angles d'Euler zyx (ψ_g, θ, φ). K > 0 gîte sur tribord, M > 0 cabrage, N > 0 abattée sur tribord.
"""

from __future__ import annotations

import copy
import hashlib
import json
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any, Mapping, NamedTuple, Protocol

import numpy as np

# --- Degrés de liberté -------------------------------------------------------------------
# Même indice dans eta = (n, e, d, φ, θ, ψ_g) et dans nu = (u, v, w, p, q, r) : un degré de liberté gelé
# l'est à la fois en position et en vitesse.
CAVALEMENT, EMBARDEE, PILONNEMENT, ROULIS, TANGAGE, LACET = range(6)

DDL_3 = (CAVALEMENT, EMBARDEE, LACET)               # plan horizontal (§ 5.1, étape 1)
DDL_4 = (CAVALEMENT, EMBARDEE, ROULIS, LACET)       # roulis couplé (étape 2, J3)
DDL_6 = (CAVALEMENT, EMBARDEE, PILONNEMENT, ROULIS, TANGAGE, LACET)  # étape 3, J13

Contexte = dict[str, Any]
"""Grandeurs intermédiaires publiées par les modules au cours d'une évaluation (ex. n, J_P, K_T de l'hélice)."""


# --- État ----------------------------------------------------------------------------------
@dataclass
class EtatNavire:
    """État complet d'un navire : tout ce qui évolue dans le temps est ici, jamais dans un module (§ 4.5)."""

    eta: np.ndarray          # (n, e, d, φ, θ, ψ_g) : position dans le plan de calcul et angles d'Euler zyx
    nu: np.ndarray           # (u, v, w, p, q, r) : vitesses fond dans le repère navire
    actionneurs: np.ndarray  # variables continues déclarées par les modules, intégrées par le même RK4
    discrets: dict = field(default_factory=dict)  # états discrets : ancre crochée, frein, contact…
    aleas: dict = field(default_factory=dict)     # états des générateurs aléatoires de ce navire (§ 4.8)

    @classmethod
    def repos(cls, nombre_actionneurs: int = 0) -> EtatNavire:
        """Navire immobile à l'origine du plan de calcul, cap grille nul."""
        return cls(np.zeros(6), np.zeros(6), np.zeros(nombre_actionneurs))

    def copie(self) -> EtatNavire:
        """Copie indépendante (prédicteur, sauvegarde, retour arrière)."""
        return EtatNavire(self.eta.copy(), self.nu.copy(), self.actionneurs.copy(),
                          copy.deepcopy(self.discrets), copy.deepcopy(self.aleas))

    def empreinte(self) -> str:
        """Empreinte SHA-256 au bit près de l'état complet (tests de déterminisme)."""
        h = hashlib.sha256()
        for tableau in (self.eta, self.nu, self.actionneurs):
            h.update(np.ascontiguousarray(tableau, dtype=np.float64).tobytes())
        h.update(json.dumps(self.discrets, sort_keys=True, default=_serialiser).encode())
        h.update(json.dumps(self.aleas, sort_keys=True, default=_serialiser).encode())
        return h.hexdigest()


def _serialiser(objet: Any) -> Any:
    """Forme canonique des objets non JSON pour l'empreinte (tableaux au bit près, flottants exacts)."""
    if isinstance(objet, np.ndarray):
        return {"dtype": str(objet.dtype), "forme": objet.shape, "octets": objet.tobytes().hex()}
    if isinstance(objet, np.generic):
        return objet.item()
    return repr(objet)


# --- Commandes -----------------------------------------------------------------------------
@dataclass(frozen=True)
class Commandes:
    """Ordres en cours pour un navire (barre ordonnée, transmetteurs, propulseurs…), par nom.

    Les noms sont déclarés par les modules qui les lisent. Une commande reçue est appliquée au début
    du pas suivant et journalisée avec son numéro (§ 4.8).
    """

    ordres: Mapping[str, float] = field(default_factory=dict)

    def __post_init__(self) -> None:
        object.__setattr__(self, "ordres", MappingProxyType(dict(self.ordres)))

    def valeur(self, nom: str, defaut: float = 0.0) -> float:
        return self.ordres.get(nom, defaut)

    def avec(self, nouveaux: Mapping[str, float]) -> Commandes:
        """Commandes en cours complétées ou modifiées par de nouveaux ordres."""
        return Commandes({**self.ordres, **nouveaux})


# --- Efforts -------------------------------------------------------------------------------
class Efforts(NamedTuple):
    """Efforts en N et N·m, repère navire, réduits à l'origine O (§ 4.7)."""

    X: float = 0.0
    Y: float = 0.0
    Z: float = 0.0
    K: float = 0.0
    M: float = 0.0
    N: float = 0.0


EFFORTS_NULS = Efforts()


# --- Environnement local --------------------------------------------------------------------
POINTS_CARENE = ("avant", "milieu", "arriere", "babord", "tribord")
POINTS_COURANT = ("avant", "milieu", "arriere")


@dataclass
class EnvironnementLocal:
    """Environnement vu par un navire, calculé par le monde pour chaque navire (§ 4.5).

    Vecteurs dans le repère de calcul (n, e, d) : le courant et le vent sont des vitesses du fluide
    (sens « vers où il va »). L'affichage marin (« d'où vient le vent ») est fait par les clients.
    """

    # Hauteur d'eau (m) sous les points de carène POINTS_CARENE ; infinie = eau profonde.
    hauteurs_eau: np.ndarray = field(default_factory=lambda: np.full(len(POINTS_CARENE), np.inf))
    # Courant (m/s) aux points POINTS_COURANT, une ligne (n, e, d) par point.
    courant: np.ndarray = field(default_factory=lambda: np.zeros((len(POINTS_COURANT), 3)))
    # Vent vrai moyen à 10 m et rafale (m/s), composantes (n, e).
    vent_vrai_10m: np.ndarray = field(default_factory=lambda: np.zeros(2))
    rafale: np.ndarray = field(default_factory=lambda: np.zeros(2))
    # Distances (m) aux berges et ouvrages proches, par nom de point ; rempli à partir de J7.
    distances_berges: dict = field(default_factory=dict)
    nature_fond: str = "inconnue"
    # J6a : obstacles proches (défenses, faces d'ouvrages, bouées : `pytheas.serveur.physique.contact.Obstacle`),
    # fournis par l'environnement de la zone ; () loin du port : le module contacts ne fait alors rien.
    obstacles: tuple = ()
    # 0.29.0 : hauteurs d'eau (m) aux points du contour de la coque (`physique.contact.points_contour`), pour l'échouage
    # seul (`pytheas.serveur.contacts`) ; inf là où une face de contact proche juge à leur place ; None hors du monde livré.
    hauteurs_contour: np.ndarray | None = None
    # ESTIME : ordre de grandeur usuel de l'eau de mer (salinité ~35 g/kg, ~15 °C) ; la zone fournira sa valeur (J7).
    masse_volumique_eau: float = 1025.0
    # J12 : hauteurs d'eau (m, marée comprise, 0 à terre, inf en eau profonde) aux points du profil de berge du navire
    # (`pytheas.serveur.physique.berge.points_profil`, repère navire horizontal) ; None sans fond (banc d'essais, zone
    # sans bathymétrie) : le module berge ne fait alors rien.
    profil_berge: np.ndarray | None = None

    @property
    def courant_milieu(self) -> np.ndarray:
        return self.courant[POINTS_COURANT.index("milieu")]


# Contacts (J6a, § 5.10) : causes du figeage d'un navire (EtatNavire.discrets["fige"]["cause"]) : échouage (hauteur sous
# quille négative), abordage (contact entre deux navires), défense écrasée au-delà de son énergie nominale, ouvrage sans
# défense heurté au-dessus d'une faible vitesse normale (`pytheas.serveur.contacts`).
CAUSES_FIGEAGE = ("echouage", "abordage", "defense", "ouvrage")

# Visibilité météorologique par défaut d'un exercice (J12a), m : 10 milles, la visibilité de référence de la portée
# nominale des feux (AISM, recommandation E-200-2 ; portée nominale : portée lumineuse par visibilité météorologique de
# 10 milles). Choix de conception (bonne visibilité), à confirmer par ETDEL (docs/questions_en_attente.md).
VISIBILITE_DEFAUT = 18520.0
# Météo visuelle (0.15.1) : couverture du ciel (0 à 1) et intensité de la pluie (0 aucune, 0,3 faible, 0,6 modérée,
# 1 forte), pour l'affichage seulement ; la pluie ne change pas la visibilité d'elle-même (l'instructeur règle les
# deux). Défauts, choix de conception : ciel à 0,4 (partiellement nuageux), pas de pluie.
NUAGES_DEFAUT = 0.4
PLUIE_DEFAUT = 0.0


# J12 : facteur de rafale sans rafale (rafale de 3 s sur vent moyen de 10 min égale à 1 : vent sans turbulence) ;
# défaut des réglages construits sans facteur (sessions antérieures à la 0.22.0, essais) : aucune rafale.
FACTEUR_RAFALE_NUL = 1.0
# J12 : largeur par défaut de la bordure d'une zone d'environnement (m) : ses réglages s'y raccordent linéairement à
# ceux du dehors. Choix de conception (ESTIME : quelques longueurs de navire, aucune source), réglable par zone.
BORDURE_ZONE_DEFAUT = 500.0


@dataclass(frozen=True)
class ZoneEnvironnement:
    """J12 : zone d'environnement dessinée par l'instructeur (souhait d'ETDEL du 26/10/2026), rangée dans le scénario.

    Polygone simple en WGS84 (`points` : (lat, lon) en degrés, fermé implicitement) ; réglages facultatifs (None : la
    zone ne change pas cette grandeur) qui **remplacent** dans la zone ceux de l'exercice : vent vrai moyen à 10 m
    (vitesse m/s, direction vraie d'où il vient, rad), courant réglé (vitesse m/s, direction vraie vers où il porte,
    rad ; il s'ajoute, comme le courant réglé de l'exercice, au courant de marée), visibilité (m), facteur de rafale.
    Raccord sur la bordure intérieure de largeur `bordure` (m) : poids 0 sur le contour, 1 à `bordure` du contour.
    `intensite` (0 à 1) : rampe d'apparition ou de disparition (`Monde`), 1 pour une zone établie."""

    nom: str
    points: tuple[tuple[float, float], ...]
    vent_vitesse: float | None = None
    vent_direction: float | None = None
    courant_vitesse: float | None = None
    courant_direction: float | None = None
    visibilite: float | None = None
    facteur_rafale: float | None = None
    bordure: float = BORDURE_ZONE_DEFAUT
    intensite: float = 1.0


@dataclass(frozen=True)
class ReglagesEnvironnement:
    """Vent et courant uniformes de l'exercice (J1b, § 11.1), réglés par les postes : appliqués au début d'un pas
    et journalisés avec son numéro, comme les ordres (§ 4.8).

    Convention marine, directions vraies en radians dans [0, 2π[ : le vent par la direction d'où il vient, le courant
    par la direction vers où il porte. Vitesses en m/s ; vent vrai moyen à 10 m. Le fournisseur d'environnement en
    tire les vecteurs du repère de calcul d'EnvironnementLocal (sens « vers où va le fluide », convergence appliquée).

    Visibilité (J12a, 0.11.0) : visibilité météorologique uniforme (m, portée optique météorologique de l'OMM, seuil
    de contraste de 5 %), sans effet sur la physique : elle sert aux vues (brume de la passerelle 3D, portée des
    feux). Défaut VISIBILITE_DEFAUT.

    Météo visuelle (0.15.1) : couverture du ciel `nuages` et intensité de la pluie `pluie` (0 à 1), sans effet sur la
    physique ni sur la visibilité (rendu du ciel, de la mer et de la pluie par les vues). Défauts NUAGES_DEFAUT et
    PLUIE_DEFAUT.

    Rafales (J12, 0.22.0) : `facteur_rafale`, rafale de 3 s sur vent moyen de 10 min (`pytheas.serveur.environnement.
    rafales`) ; FACTEUR_RAFALE_NUL (défaut) : aucune rafale. Zones d'environnement de l'instructeur (J12) : `zones`,
    zones effectives (rampes comprises) posées par le monde ; elles ne sont pas dans les réglages déposés.
    """

    vent_vitesse: float = 0.0
    vent_direction: float = 0.0
    courant_vitesse: float = 0.0
    courant_direction: float = 0.0
    visibilite: float = VISIBILITE_DEFAUT
    nuages: float = NUAGES_DEFAUT
    pluie: float = PLUIE_DEFAUT
    facteur_rafale: float = FACTEUR_RAFALE_NUL
    zones: tuple[ZoneEnvironnement, ...] = ()
    portes_forcees: frozenset = frozenset()      # id des portes d'écluse forcées fermées (posé par le monde, § 5.8)


# --- Contrat des modules de forces --------------------------------------------------------------
class ModuleForces(Protocol):
    """Contrat d'un module de forces (§ 4.5) : fonctions pures, aucun état dans `self`.

    Ordre d'évaluation fixé par le registre (`pytheas.serveur.physique`). À chaque évaluation de l'intégrateur,
    tous les modules publient d'abord leurs efforts (dans l'ordre du registre), puis leurs dérivées :
    `derivees` peut donc lire dans `ctx` ce que publient les modules suivants.
    """

    nom: str
    variables: tuple[str, ...]   # composantes de `actionneurs` que le module possède
    a_des_discrets: bool         # vrai si `maj_discrete` peut changer quelque chose (sinon elle n'est pas appelée)

    def derivees(self, etat: EtatNavire, cmd: Commandes, ctx: Contexte) -> np.ndarray:
        """Dérivées de ses variables (même ordre que `variables`), intégrées par le même RK4 que le mouvement."""
        ...

    def efforts(self, etat: EtatNavire, env: EnvironnementLocal, cmd: Commandes, ctx: Contexte) -> Efforts:
        """Efforts (X, Y, Z, K, M, N) repère navire, origine O ; publie ses grandeurs intermédiaires dans ctx."""
        ...

    def maj_discrete(self, etat: EtatNavire, cmd: Commandes, ctx: Contexte) -> dict:
        """Une fois par pas, après l'intégration : nouveaux états discrets (fonction pure)."""
        ...


class ModuleBase:
    """Base facultative d'un module : sans variable, sans effort, sans état discret."""

    nom: str = "module"
    variables: tuple[str, ...] = ()
    a_des_discrets: bool = False

    def derivees(self, etat: EtatNavire, cmd: Commandes, ctx: Contexte) -> np.ndarray:
        return np.zeros(len(self.variables))

    def efforts(self, etat: EtatNavire, env: EnvironnementLocal, cmd: Commandes, ctx: Contexte) -> Efforts:
        return EFFORTS_NULS

    def maj_discrete(self, etat: EtatNavire, cmd: Commandes, ctx: Contexte) -> dict:
        return {}

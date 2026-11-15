# ETDEL © 2026 — fournisseur d'environnement uniforme : vent et courant réglés par les postes (J1b, § 11.1)
"""Environnement uniforme de l'exercice : le même vent et le même courant partout, réglés depuis les postes.

Fournisseur d'environnement au sens du monde (`pytheas.serveur.monde.FournisseurEnvironnement`) :
(nom du navire, état, numéro du pas, réglages en vigueur) → (EnvironnementLocal, état des générateurs du navire).

Conventions :
- réglages (`ReglagesEnvironnement`, convention marine) : directions vraies en radians, le vent par la direction
  d'où il vient, le courant par la direction vers où il porte ; vitesses en m/s, vent vrai moyen à 10 m ;
- EnvironnementLocal : vecteurs dans le repère de calcul (n, e, d), sens « vers où va le fluide » (§ 4.5) ;
- conversion vrai → grille par la convergence des méridiens γ à la position du navire (§ 4.7) : une direction
  vraie α devient la direction grille α − γ (comme le cap, ψ_g = ψ − γ). Vent venant de α : l'air va vers α + π,
  d'où (n, e) = −V·(cos(α − γ), sin(α − γ)). Courant portant vers α : (n, e, d) = V·(cos(α − γ), sin(α − γ), 0).

Le courant est le même aux trois points POINTS_COURANT (avant, milieu, arrière) : γ est pris à la position du
navire (origine O), pas en chaque point (écart de convergence entre l'avant et l'arrière d'un VLCC orienté
Est-Ouest : 4·10⁻⁵ rad au plus, soit 4·10⁻⁵ m/s sur un courant de 1 m/s). Le courant est donc constant dans le
repère de calcul tant que le navire ne se déplace pas en Est ; quand il se déplace, sa direction grille suit γ
(dγ/de ≈ sin φ / R, soit environ 1,2·10⁻⁷ rad par mètre vers l'Est à Calais). L'invariance du § 5.2 (mouvement
relatif à l'eau identique à celui sans courant) est exacte pour un courant constant dans le repère de calcul ; ici
elle l'est à cette rotation près (essai : écart de 4·10⁻⁵ m/s sur une giration de 5 min par 2 nœuds de courant).

Masse volumique de l'eau : celle de la zone. Hauteurs d'eau (J5) : celles de la zone (`Zone.hauteurs_eau` :
bathymétrie au zéro hydrographique, marée nulle, ou profondeur unique) aux cinq points de carène POINTS_CARENE (avant
et arrière à ±Lpp/2 sur l'axe, milieu, flancs bâbord et tribord à ±B/2 au milieu), placés par la position et le cap
grille du navire ; dimensions de chaque navire déclarées par `declarer_navire` (l'exercice le fait pour chacun ; un
navire non déclaré a ses cinq points au milieu). Zone sans profondeur ni bathymétrie, ou position non finie :
hauteurs infinies (eau profonde), comme avant J5. Aucun aléa : la rafale est nulle (rafales : J7) et le vent fourni
est le vent moyen, sans tirage ; l'état des générateurs du navire est rendu tel quel.

Obstacles (J6a) : les défenses, faces d'ouvrages et bouées de la zone (`physique.contact.obstacles_zone`, calculés une
fois) dont la boîte est à moins de la demi-longueur hors tout du navire plus 50 m de son milieu sont fournis dans
`EnvironnementLocal.obstacles` (module « contacts », figeage de `pytheas.serveur.contacts`) ; loin du port : ().

Fonction pure (§ 4.5), sans état : un objet figé et picklable (le prédicteur le transmet à son processus ouvrier).
Sans vent ni courant, aucun calcul géodésique n'est fait. Elle ne lève jamais pour un état divergent (position non
finie ou démesurée) : la convergence y vaut NaN, et le vent et le courant fournis aussi (`convergence_navire`).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from pytheas.commun import geo
from pytheas.commun.geo import PlanCalcul
from pytheas.commun.types import (
    POINTS_CARENE, POINTS_COURANT, EnvironnementLocal, EtatNavire, ReglagesEnvironnement,
)

# Points de carène dans le repère navire, en demi-longueur et demi-largeur (ordre de POINTS_CARENE).
_POINTS_REPERE = {"avant": (1.0, 0.0), "milieu": (0.0, 0.0), "arriere": (-1.0, 0.0), "babord": (0.0, -1.0),
                  "tribord": (0.0, 1.0)}
_X_CARENE = np.array([_POINTS_REPERE[point][0] for point in POINTS_CARENE])
_Y_CARENE = np.array([_POINTS_REPERE[point][1] for point in POINTS_CARENE])


def points_carene(n: float, e: float, cap_grille: float, Lpp: float, B: float) -> tuple[np.ndarray, np.ndarray]:
    """(n, e) des cinq points de carène POINTS_CARENE d'un navire au milieu (n, e), cap grille donné."""
    x, y = 0.5 * Lpp * _X_CARENE, 0.5 * B * _Y_CARENE
    c, s = math.cos(cap_grille), math.sin(cap_grille)
    return n + x * c - y * s, e + x * s + y * c


def convergence_navire(plan: PlanCalcul, n: float, e: float) -> float:
    """Convergence des méridiens γ (rad) au point (n, e) du plan de calcul ; γ > 0 : Nord grille à l'Est du Nord vrai.

    Calcul direct depuis les coordonnées du plan (Karney 2011, transverse de Mercator inverse) : ξ = (n + y₀)/A,
    η = e/A ; ξ′ = ξ − Σ β_j sin 2jξ cosh 2jη, η′ = η − Σ β_j cos 2jξ sinh 2jη (comme `PlanCalcul.vers_wgs84`) ;
    γ = atan(tan ξ′ · tanh η′) + atan2(q, p), p = 1 − Σ 2jβ_j cos 2jξ cosh 2jη, q = Σ 2jβ_j sin 2jξ sinh 2jη
    (convergence de la sphère conforme, plus l'argument de la dérivée de la série). Même résultat que
    `plan.convergence(*plan.vers_wgs84(n, e))` à 10⁻¹⁵ rad près (essai), en 1,5 µs au lieu de 80 µs : le fournisseur
    est appelé à chaque pas du monde et du prédicteur. Lit les coefficients du plan (A, β_j, y₀), que `geo.py` ne rend
    pas publics.

    Point non fini ou démesuré (calcul divergent : math.sin d'un infini lève ValueError, math.cosh(2jη) dépasse les
    flottants dès |e| ≈ 3,8·10⁸ m et lève OverflowError) : NaN, sans exception. Le courant et le vent qui en découlent
    sont NaN, comme l'état du navire, qui est publié null (protocole) ; une exception arrêterait au contraire la boucle
    physique et toute publication.
    """
    if not (math.isfinite(n) and math.isfinite(e)):
        return math.nan
    if isinstance(plan, geo.PlanMonde):       # zone livrée par le monde : convergence du Lambert Manche (§ 7.12.2)
        return math.radians(geo.convergence(e, n))
    A, y0 = plan._A, plan._ordonnee0
    xi, eta = (n + y0) / A, e / A
    xi_p, eta_p, p, q = xi, eta, 1.0, 0.0
    try:
        for j, beta in enumerate(plan._beta.tolist(), start=1):
            k = 2.0 * j
            s, c = math.sin(k * xi), math.cos(k * xi)
            sh, ch = math.sinh(k * eta), math.cosh(k * eta)
            xi_p -= beta * s * ch
            eta_p -= beta * c * sh
            p -= k * beta * c * ch
            q += k * beta * s * sh
        return math.atan(math.tan(xi_p) * math.tanh(eta_p)) + math.atan2(q, p)
    except (ValueError, OverflowError):
        return math.nan


def vecteur_vent(reglages: ReglagesEnvironnement, gamma: float) -> np.ndarray:
    """Vent vrai à 10 m dans le repère de calcul, composantes (n, e), sens « vers où va l'air » (m/s)."""
    vitesse = reglages.vent_vitesse
    if vitesse == 0.0:
        return np.zeros(2)
    direction_grille = reglages.vent_direction - gamma        # d'où vient le vent, en direction grille
    return np.array([-vitesse * math.cos(direction_grille), -vitesse * math.sin(direction_grille)])


def vecteur_courant(reglages: ReglagesEnvironnement, gamma: float) -> np.ndarray:
    """Courant dans le repère de calcul, composantes (n, e, d), sens « vers où il porte » (m/s)."""
    vitesse = reglages.courant_vitesse
    if vitesse == 0.0:
        return np.zeros(3)
    direction_grille = reglages.courant_direction - gamma
    return np.array([vitesse * math.cos(direction_grille), vitesse * math.sin(direction_grille), 0.0])


@dataclass(frozen=True, eq=False)
class EnvironnementUniforme:
    """Fournisseur d'environnement uniforme d'une zone : son plan de calcul (convergence) et l'eau de la zone."""

    plan: PlanCalcul
    masse_volumique_eau: float
    # J5 : la zone (hauteurs d'eau) et les dimensions (Lpp, B) de chaque navire, par nom.
    zone: Any = None
    dimensions: dict = field(default_factory=dict)
    # J6a : obstacles physiques de la zone (défenses, faces d'ouvrages, bouées : `physique.contact.obstacles_zone`)
    # et rayon de recherche de chaque navire (demi-longueur hors tout plus MARGE_RECHERCHE), par nom.
    obstacles: Any = ()
    rayons: dict = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.masse_volumique_eau > 0.0:
            raise ValueError(f"masse volumique de l'eau {self.masse_volumique_eau} : valeur strictement positive "
                             "attendue")

    @classmethod
    def depuis_zone(cls, zone) -> EnvironnementUniforme:
        """Fournisseur de la zone (`pytheas.commun.zone.Zone`) : son plan de calcul et sa masse volumique de l'eau."""
        from pytheas.serveur.physique.contact import IndexObstacles, obstacles_zone

        return cls(zone.plan, float(zone.masse_volumique_eau), zone, obstacles=IndexObstacles(obstacles_zone(zone)))

    def declarer_navire(self, nom: str, Lpp: float, B: float, longueur_hors_tout: float | None = None) -> None:
        """Dimensions du navire `nom` pour placer ses points de carène (J5) ; J6a : sa longueur hors tout (Lpp à
        défaut) pour chercher les obstacles proches."""
        self.dimensions[nom] = (float(Lpp), float(B))
        from pytheas.serveur.physique.contact import MARGE_RECHERCHE

        longueur = float(Lpp) if longueur_hors_tout is None else float(longueur_hors_tout)
        self.rayons[nom] = 0.5 * longueur + MARGE_RECHERCHE

    def obstacles_proches(self, nom: str, etat: EtatNavire) -> tuple:
        """Obstacles de la zone à portée du navire (J6a) ; () sans obstacle, ou navire non déclaré."""
        if not self.obstacles or nom not in self.rayons:
            return ()
        return self.obstacles.proches(float(etat.eta[0]), float(etat.eta[1]), self.rayons[nom])

    def hauteurs(self, nom: str, etat: EtatNavire) -> np.ndarray | None:
        """Hauteurs d'eau aux points de carène ; None en eau profonde (zone sans fond, position non finie)."""
        zone = self.zone
        if zone is None or zone.eau_profonde:
            return None
        n, e, psi = float(etat.eta[0]), float(etat.eta[1]), float(etat.eta[5])
        if not (math.isfinite(n) and math.isfinite(e) and math.isfinite(psi)):
            return None
        Lpp, B = self.dimensions.get(nom, (0.0, 0.0))
        return zone.hauteurs_eau(*points_carene(n, e, psi, Lpp, B))

    def __call__(self, nom: str, etat: EtatNavire, numero_pas: int,
                 reglages: ReglagesEnvironnement) -> tuple[EnvironnementLocal, dict]:
        hauteurs = self.hauteurs(nom, etat)
        fond = {} if hauteurs is None else {"hauteurs_eau": hauteurs}
        obstacles = self.obstacles_proches(nom, etat)
        if obstacles:
            fond["obstacles"] = obstacles
        if reglages.vent_vitesse == 0.0 and reglages.courant_vitesse == 0.0:
            return EnvironnementLocal(masse_volumique_eau=self.masse_volumique_eau, **fond), etat.aleas
        gamma = convergence_navire(self.plan, float(etat.eta[0]), float(etat.eta[1]))
        courant = np.tile(vecteur_courant(reglages, gamma), (len(POINTS_COURANT), 1))
        environnement = EnvironnementLocal(courant=courant, vent_vrai_10m=vecteur_vent(reglages, gamma),
                                           masse_volumique_eau=self.masse_volumique_eau, **fond)
        return environnement, etat.aleas

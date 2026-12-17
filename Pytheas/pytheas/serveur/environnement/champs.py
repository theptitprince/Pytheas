# ETDEL © 2026 — environnement d'une zone (J12) : marée, courants de marée, zones de l'instructeur, rafales, berge
"""Fournisseur d'environnement d'un exercice J12 (`EnvironnementZone`) : le monde réel de la zone, en direct.

Fournisseur au sens du monde (`pytheas.serveur.monde.FournisseurEnvironnement`) : (nom du navire, état, numéro du pas,
réglages effectifs) → (EnvironnementLocal, état des générateurs du navire, rendu tel quel). Fonction pure du pas et de
l'état (§ 4.5) : le temps vaut t = début de l'exercice (UTC) + numéro du pas × dt ; aucun état ne change d'un appel à
l'autre, sinon des caches de valeurs déjà fonctions pures de t (un dictionnaire remplacé d'un bloc : sans effet sur le
résultat, quel que soit le thread qui appelle — monde, publication, capteurs).

Grandeurs (conventions du § 4.7 ; directions vraies des réglages ramenées au repère de calcul par la convergence γ à la
position du navire, comme `EnvironnementUniforme`) :

1. **Marée fixe** (zone.toml [maree] hauteur_m, scénario `maree_m`) : la hauteur fixe de la zone, la même partout ;
   hauteur d'eau = cote au ZH de la zone + marée, au moins 0. Une zone qui demande une marée de zone ([maree] modele
   autre que « fixe ») est refusée : la marée variable vient du monde (point 7).
2. **Courant** : courant de marée du monde (point 7) + courant réglé de l'exercice (uniforme, rampe du monde),
   remplacé dans une zone de l'instructeur qui règle le sien ; aux trois points POINTS_COURANT (l'intégrateur lit
   celui du milieu).
3. **Vent** : vent réglé (uniforme), remplacé dans une zone qui règle le sien, plus la **rafale** du navire
   (`rafales.Rafales`, graine propre au navire, facteur de rafale réglé ou de la zone) dans `EnvironnementLocal.rafale`.
4. **Zones de l'instructeur** (`ZoneEnvironnement`, réglages effectifs `zones`) : poids = intensité (rampe du monde) ×
   raccord linéaire sur la bordure intérieure ; composition dans l'ordre des zones, v ← v + w·(v_zone − v), sur les
   vecteurs (vent, courant), sur le coefficient d'extinction 1/V (visibilité, comme sa rampe) et sur le facteur de
   rafale. La position qui décide est le milieu du navire.
5. **Berge** : hauteurs d'eau aux points du profil du module berge (`physique.berge.points_profil`) dans
   `EnvironnementLocal.profil_berge` ; None sans fond.
6. **Masse volumique de l'eau** : celle de la zone, ou (section [[eau.masses_volumiques]] de zone.toml) interpolée par
   l'inverse du carré de la distance aux points déclarés et à l'eau de la zone, placée à RAYON_MASSE_VOLUMIQUE
   (Seine : eau douce à saumâtre). Enfoncement en eau moins dense
   que l'eau de la zone (ESTIME, question 233) : ΔT = d·(C_b/C_wp)·(ρ_zone/ρ − 1), C_wp ≈ (1 + 2·C_b)/3
   (approximation usuelle du coefficient de flottaison, Schneekluth & Bertram 1998) ; compté comme une baisse de la
   hauteur d'eau sous le navire (hauteurs de carène et profil de berge), sans changer les coefficients hydrodynamiques.

7. **Marée d'un monde** (0.29.0, `maree_monde.MareeMonde`, zone livrée par le monde qui livre `maree/`, sans
   `maree_m` au scénario) : hauteur au-dessus du ZH de la zone (`niveaux.zh` de monde.json) et courant de marée
   (axes de la grille, aux trois points de la coque) : mer VE et ME, cours d'eau, plans d'eau, masques.
8. **Pied des faces de quai** (§ 5.8, décision B d'ETDEL du 27/11/2026, zone du monde) : un point de carène lu à terre
   à moins d'un pas de grille d'une face de quai prend la hauteur lue un pas devant elle (`hauteurs_pied_des_quais`).

9. **Contour de la coque** (0.29.0, zone du monde) : hauteurs d'eau à PAS_CONTOUR m au plus tout autour de la coque, pour
   l'échouage seul (`EnvironnementLocal.hauteurs_contour`) ; un point lu à terre à moins d'un pas de grille d'une face de
   contact vaut l'infini : c'est le contact qui juge (`_laisser_aux_faces`).

Sans marée du monde, sans zone, sans rafale et sans densité variable, le calcul est celui
d'`EnvironnementUniforme` au bit près (mêmes opérations), le profil de berge en plus.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import datetime, timezone
from functools import lru_cache
from typing import Any

import numpy as np

from pytheas.commun import geo
from pytheas.commun.aleas import creer_aleas
from pytheas.commun.bibliotheque import CLES_MAREE_MONDE
from pytheas.commun.maree import ErreurMaree
from pytheas.commun.types import (
    FACTEUR_RAFALE_NUL, POINTS_COURANT, EnvironnementLocal, EtatNavire, ReglagesEnvironnement, ZoneEnvironnement,
)
from pytheas.serveur.environnement.uniforme import (
    EnvironnementUniforme, convergence_navire, points_carene, vecteur_courant, vecteur_vent,
)
from pytheas.serveur.physique.contact import OUVRAGE, PAS_CONTOUR

EXTINCTION = -math.log(0.05)         # Koschmieder : σ·V = −ln 0,05 (seuil de contraste de 5 %, OMM)
# ESTIME (aucune source) : distance (m) à laquelle l'eau de la zone pèse autant qu'un point de masse volumique déclaré
# ([[eau.masses_volumiques]], inverse du carré de la distance) : les points de la Seine n'adoucissent pas toute la baie.
RAYON_MASSE_VOLUMIQUE = 5000.0
# ESTIME (garde numérique) : élargissement (m) de la boîte d'un polygone ; l'abscisse de croisement calculée peut sortir
# de son côté de quelques ulp (≈ 1e-10 m aux coordonnées Lambert, ~1e6 m) : 1 mm les couvre de loin.
MARGE_BOITE = 1e-3


# --- Zones de l'instructeur ---------------------------------------------------------------------------------------------
@dataclass(frozen=True, eq=False)
class GeometrieZone:
    """Polygone d'une zone dans le plan de calcul (points (n, e), fermé implicitement)."""

    n: np.ndarray
    e: np.ndarray
    boite: tuple = field(init=False, repr=False)      # (n min, n max, e min, e max), élargie de MARGE_BOITE

    def __post_init__(self):
        object.__setattr__(self, "boite", (float(self.n.min()) - MARGE_BOITE, float(self.n.max()) + MARGE_BOITE,
                                           float(self.e.min()) - MARGE_BOITE, float(self.e.max()) + MARGE_BOITE))

    def poids(self, n: float, e: float, bordure: float) -> float:
        """0 dehors ; dedans, distance au contour / bordure, borné à 1 (raccord linéaire sur la bordure intérieure)."""
        n1, e1 = self.n, self.e
        n2, e2 = np.roll(n1, -1), np.roll(e1, -1)
        coupes = (n1 > n) != (n2 > n)
        with np.errstate(divide="ignore", invalid="ignore"):
            e_croisement = e1 + (n - n1) * (e2 - e1) / (n2 - n1)
        if int(np.count_nonzero(coupes & (e < e_croisement))) % 2 == 0:
            return 0.0
        if bordure <= 0.0:
            return 1.0
        dn, de = n2 - n1, e2 - e1
        longueur2 = np.maximum(dn * dn + de * de, 1e-12)
        t = np.clip(((n - n1) * dn + (e - e1) * de) / longueur2, 0.0, 1.0)
        distance = float(np.min(np.hypot(n - (n1 + t * dn), e - (e1 + t * de))))
        return min(distance / bordure, 1.0)


def poids_zone_points(geometrie: GeometrieZone, n: np.ndarray, e: np.ndarray, bordure: float) -> np.ndarray:
    """Comme `GeometrieZone.poids`, pour un tableau de points (grille des champs du poste instructeur)."""
    n = np.asarray(n, dtype=float)
    e = np.asarray(e, dtype=float)
    # Hors de la boîte : en n, aucun côté coupé ; en e, tous les côtés coupés à droite (nombre pair) ou aucun : dehors
    # au sens pair-impair, poids nul quelle que soit la bordure ; le calcul, ligne à ligne, est inchangé sur le reste.
    n_min, n_max, e_min, e_max = geometrie.boite
    proches = (n >= n_min) & (n <= n_max) & (e >= e_min) & (e <= e_max)
    poids = np.zeros(n.shape)
    if proches.any():
        poids[proches] = _poids_points(geometrie, n[proches], e[proches], bordure)
    return poids


def _poids_points(geometrie: GeometrieZone, n: np.ndarray, e: np.ndarray, bordure: float) -> np.ndarray:
    n = n[:, None]
    e = e[:, None]
    n1, e1 = geometrie.n[None, :], geometrie.e[None, :]
    n2, e2 = np.roll(geometrie.n, -1)[None, :], np.roll(geometrie.e, -1)[None, :]
    coupes = (n1 > n) != (n2 > n)
    with np.errstate(divide="ignore", invalid="ignore"):
        e_croisement = e1 + (n - n1) * (e2 - e1) / (n2 - n1)
    dedans = (np.count_nonzero(coupes & (e < e_croisement), axis=1) % 2).astype(bool)
    if bordure <= 0.0:
        return dedans.astype(float)
    dn, de = n2 - n1, e2 - e1
    longueur2 = np.maximum(dn * dn + de * de, 1e-12)
    t = np.clip(((n - n1) * dn + (e - e1) * de) / longueur2, 0.0, 1.0)
    distance = np.min(np.hypot(n - (n1 + t * dn), e - (e1 + t * de)), axis=1)
    return np.where(dedans, np.minimum(distance / bordure, 1.0), 0.0)


# --- Pied des faces de quai (§ 5.8, décision B d'ETDEL du 27/11/2026) ---------------------------------------------------
def pas_au_point(bathymetrie: Any, n: float, e: float) -> float:
    """Pas (m) de la grille qui donne le fond en (n, e) : `BathymetrieNiveaux`, le niveau le plus fin présent au point
    (celui que `cotes` interpole) ; sinon le pas de la grille."""
    if hasattr(bathymetrie, "niveaux"):
        point = (np.array([float(n)]), np.array([float(e)]))
        for m in bathymetrie.niveaux:                       # du plus fin au plus grossier
            if bathymetrie._repond(m, *point)[3][0]:
                return float(m.pas)
    return float(bathymetrie.pas)


def hauteurs_pied_des_quais(hauteurs: np.ndarray, cotes: np.ndarray, pn: np.ndarray, pe: np.ndarray, faces,
                            bathymetrie: Any, cote_terre: float, hauteur) -> np.ndarray:
    """Hauteurs d'eau aux points de carène (pn, pe), de cotes `cotes` (`bathymetrie.cotes`), corrigées au pied des faces
    de quai : un point lu à terre (cote < `cote_terre`) à moins d'un pas de grille (`pas_au_point`, borné à la
    profondeur de la face : jamais plus loin que le contact) d'une face (au droit du segment, d'un côté ou de l'autre)
    prend la hauteur `hauteur(cote)` de la cote lue à un pas devant la face côté eau, si ce point-là lit de l'eau
    (sinon, angle rentrant : la face ne s'applique pas) ; jamais moins profond (le plus profond des faces retenues). Le
    mur que lit le fond devient la face de quai et non l'isoligne PM95 de la grille, qui en déborde de quelques
    décimètres. Rend `hauteurs` même (même objet) si aucun point n'est à terre. Fonction pure."""
    a_terre = np.flatnonzero(cotes < cote_terre)
    if a_terre.size == 0:
        return hauteurs
    hauteurs = np.array(hauteurs, dtype=float)
    for k in a_terre:
        n, e = float(pn[k]), float(pe[k])
        pas = pas_au_point(bathymetrie, n, e)
        for o in faces:
            tn, te = o.b[0] - o.a[0], o.b[1] - o.a[1]
            longueur2 = tn * tn + te * te
            if longueur2 == 0.0:
                continue
            f = ((n - o.a[0]) * tn + (e - o.a[1]) * te) / longueur2
            if not 0.0 <= f <= 1.0:                         # au-delà des bouts du segment : pas de projection
                continue
            pied_n, pied_e = o.a[0] + f * tn, o.a[1] + f * te
            if abs((n - pied_n) * o.normale[0] + (e - pied_e) * o.normale[1]) >= min(pas, o.profondeur):
                continue
            qn, qe = pied_n + pas * o.normale[0], pied_e + pas * o.normale[1]
            cote_q = bathymetrie.cote(qn, qe)
            if cote_q < cote_terre:
                continue
            hauteurs[k] = max(hauteurs[k], float(hauteur(cote_q)))
    return hauteurs


def _laisser_aux_faces(hauteurs: np.ndarray, a_terre: np.ndarray, pn: np.ndarray, pe: np.ndarray, faces) -> np.ndarray:
    """Hauteurs aux points du contour de la coque, infinies pour un point à terre à moins de la profondeur d'une face de
    contact (bouts compris : aux angles d'un ouvrage la grille déborde du trait). Rend `hauteurs` même sans point à terre."""
    if not a_terre.any():
        return hauteurs
    hauteurs = hauteurs.copy()
    for o in faces:
        tn, te = o.b[0] - o.a[0], o.b[1] - o.a[1]
        longueur2 = tn * tn + te * te
        if longueur2 == 0.0:
            continue
        f = np.clip(((pn - o.a[0]) * tn + (pe - o.a[1]) * te) / longueur2, 0.0, 1.0)
        proches = np.hypot(pn - o.a[0] - f * tn, pe - o.a[1] - f * te) < PAS_CONTOUR
        hauteurs[a_terre & proches] = math.inf
    return hauteurs


def _vecteur_vrai(vitesse: float, direction: float, vers: bool) -> tuple[float, float]:
    """(Nord vrai, Est vrai) d'un vent (d'où il vient : vers = False) ou d'un courant (vers où il porte)."""
    signe = 1.0 if vers else -1.0
    return signe * vitesse * math.cos(direction), signe * vitesse * math.sin(direction)


def _grille(nord: float, est: float, gamma: float) -> tuple[float, float]:
    """Composantes (n, e) du repère de calcul d'un vecteur (Nord vrai, Est vrai) : rotation de −γ."""
    c, s = math.cos(gamma), math.sin(gamma)
    return nord * c + est * s, est * c - nord * s


# Obstacles et marée ne dépendent que de la zone (gardée en mémoire par `charger_zone`), du début et des réglages de
# marée : gardés d'un exercice à l'autre, sinon chaque geste de l'instructeur en préparation les recalcule (0,7 s sur
# manche). Objets immuables, partagés.
@lru_cache(maxsize=2)
def _obstacles(zone):
    from pytheas.serveur.physique.contact import IndexObstacles, obstacles_zone

    return IndexObstacles(obstacles_zone(zone))


@lru_cache(maxsize=4)
def _maree(zone, debut_unix: float, reglages: tuple):
    from pytheas.serveur.environnement.maree_monde import maree_monde

    return maree_monde(zone, debut_unix, dict(reglages))


# --- Fournisseur -----------------------------------------------------------------------------------------------------
@dataclass(frozen=True, eq=False)
class EnvironnementZone(EnvironnementUniforme):
    """Fournisseur J12 (voir l'en-tête) ; les champs d'`EnvironnementUniforme`, plus ceux-ci."""

    debut_unix: float = 0.0
    dt: float = 0.02
    graine: int = 0
    rafales_actives: bool = True
    masses_volumiques: tuple = ()          # ((n, e, ρ), …) : [[eau.masses_volumiques]] de zone.toml
    berges: dict = field(default_factory=dict)      # nom → (x, y) du profil de berge
    rafales: dict = field(default_factory=dict)     # nom → Rafales
    coques: dict = field(default_factory=dict)      # nom → (d, C_b) : enfoncement en eau douce
    contours: dict = field(default_factory=dict)    # nom → (x, y) du contour de la coque, zone du monde seulement
    monde: Any = None                      # 0.29.0 : marée d'un monde (maree_monde.MareeMonde), sinon None
    decalage: float = 0.0                  # s : heure de l'exercice changée en cours (`Monde.regler_eclairage`)
    _cache: dict = field(default_factory=dict, repr=False)

    # --- Construction -------------------------------------------------------------------------------------------
    @classmethod
    def depuis_zone_j12(cls, zone, debut: datetime, graine: int, dt: float = 0.02,
                        rafales_actives: bool = True, reglages_maree: dict | None = None) -> EnvironnementZone:
        debut_unix = debut.replace(tzinfo=debut.tzinfo or timezone.utc).timestamp()
        if zone.maree_variable:
            raise ErreurMaree(f"zone {zone.nom} : [maree] modele = {zone.maree_modele.get('modele')!r} n'est plus "
                              "servi (marée de zone retirée) ; marée fixe ([maree] hauteur_m, ou maree_m du scénario) "
                              "ou marée du monde")
        masses = []
        for point in getattr(zone, "masses_volumiques", ()):
            n, e = zone.plan.vers_plan(float(point["lat"]), float(point["lon"]))
            masses.append((float(n), float(e), float(point["masse_volumique"])))
        return cls(zone.plan, float(zone.masse_volumique_eau), zone, obstacles=_obstacles(zone),
                   debut_unix=float(debut_unix), dt=float(dt), graine=int(graine),
                   rafales_actives=bool(rafales_actives), masses_volumiques=tuple(masses),
                   # 0.29.0 : marée livrée par le monde, sauf marée fixe du scénario (maree_m)
                   monde=None if zone.maree_forcee else _maree(zone, debut_unix, tuple(
                       (c, reglages_maree[c]) for c in CLES_MAREE_MONDE if c in (reglages_maree or {}))))

    def declarer_navire(self, nom: str, Lpp: float, B: float, longueur_hors_tout: float | None = None,
                        d: float | None = None, C_b: float | None = None, contour: Any = None) -> dict:
        """Dimensions du navire (points de carène, obstacles) ; J12 : profil de berge (tirant d'eau d), coque
        (enfoncement en eau douce), raies des rafales du navire tirées de son générateur (graine du scénario, nom du
        navire, sous-système : § 4.8). Rend l'état de ce générateur après le tirage, à ranger dans
        `EtatNavire.aleas`."""
        super().declarer_navire(nom, Lpp, B, longueur_hors_tout)
        from pytheas.serveur.environnement.rafales import SOUS_SYSTEME, Rafales
        from pytheas.serveur.physique.berge import points_profil

        if d is not None:
            self.berges[nom] = points_profil(float(Lpp), float(B), float(d))
            self.coques[nom] = (float(d), 0.8 if C_b is None else float(C_b))
        if contour is not None and getattr(self.zone, "cote_terre", None) is not None:
            from pytheas.serveur.physique.contact import points_contour

            self.contours[nom] = points_contour(contour)
        self.rafales[nom], aleas = Rafales.tirer(creer_aleas(self.graine, nom, (SOUS_SYSTEME,)))
        return aleas

    # --- Temps, marée --------------------------------------------------------------------------------------------
    def instant(self, numero_pas: int) -> float:
        """Instant UTC (s Unix) du pas à l'horloge de l'exercice : début + pas × dt + changement d'heure."""
        return self.debut_unix + numero_pas * self.dt + self.decalage

    @property
    def maree_variable(self) -> bool:
        return self.monde is not None

    def surelevation(self, numero_pas: int, n, e) -> np.ndarray | float:
        """Hauteur de la marée au-dessus du ZH de référence de la zone (m) aux points (n, e) au pas ; la marée fixe
        de la zone sans marée variable."""
        if self.monde is not None:
            return self.monde.niveau(self.instant(numero_pas), n, e) - self.monde.zh
        return float(self.zone.maree) if self.zone is not None else 0.0

    def hauteurs_points(self, numero_pas: int, n, e, centre: tuple[float, float] | None = None) -> np.ndarray:
        """Hauteurs d'eau (m, au moins 0) aux points (n, e) au pas (zone sans fond : infinies). `centre` (n, e) : la
        marée y est calculée une fois pour tous les points (points d'un même navire : la marée varie sur des dizaines
        de kilomètres, pas sur la longueur d'un navire)."""
        zone = self.zone
        n = np.asarray(n, dtype=float)
        if zone is None or zone.eau_profonde:
            return np.full(n.shape, math.inf)
        if not self.maree_variable:
            return zone.hauteurs_eau(n, e)
        if centre is not None and self.monde is not None:
            maree = float(self.surelevation(numero_pas, np.array([centre[0]]), np.array([centre[1]]))[0])
        else:
            maree = self.surelevation(numero_pas, n, e)
        if zone.bathymetrie is not None:
            return np.maximum(zone.bathymetrie.cotes(n, e) + maree, 0.0)
        return np.full(n.shape, zone.profondeur) + maree

    def _hauteur_des_cotes(self, numero_pas: int, centre: tuple[float, float]):
        """Cote(s) au ZH → hauteur(s) d'eau, mêmes opérations que `hauteurs_points` (zone à bathymétrie, points d'un
        navire de milieu `centre`) : la marée est lue une fois."""
        if not self.maree_variable:
            maree = self.zone.maree                    # `Zone.hauteurs_eau`
            if maree == 0.0:
                return lambda cotes: np.maximum(cotes, 0.0)
        else:
            maree = float(self.surelevation(numero_pas, np.array([centre[0]]), np.array([centre[1]]))[0])
        return lambda cotes: np.maximum(cotes + maree, 0.0)

    def masse_volumique(self, n: float, e: float) -> float:
        if not self.masses_volumiques:
            return self.masse_volumique_eau
        points = np.array(self.masses_volumiques)
        d2 = np.maximum((points[:, 0] - n) ** 2 + (points[:, 1] - e) ** 2, 1.0)
        w = 1.0 / d2
        w_zone = 1.0 / RAYON_MASSE_VOLUMIQUE ** 2         # loin des points : l'eau de la zone
        return float((np.sum(w * points[:, 2]) + w_zone * self.masse_volumique_eau) / (np.sum(w) + w_zone))

    def enfoncement(self, nom: str, rho: float) -> float:
        """Enfoncement supplémentaire (m) en eau moins dense que celle de la zone (voir l'en-tête), 0 sinon."""
        if rho >= self.masse_volumique_eau or nom not in self.coques:
            return 0.0
        d, C_b = self.coques[nom]
        return d * C_b / ((1.0 + 2.0 * C_b) / 3.0) * (self.masse_volumique_eau / rho - 1.0)

    # --- Courant et zones ------------------------------------------------------------------------------------------
    def courant_maree(self, numero_pas: int, n, e) -> tuple[np.ndarray, np.ndarray]:
        """Courant de marée (Nord vrai, Est vrai), m/s, aux points ; zéros sans marée du monde."""
        n = np.asarray(n, dtype=float)
        if self.monde is not None:              # axes de la grille → vrais : rotation de +γ au point
            _, cn, ce = self.monde.evaluer(self.instant(numero_pas), n, e)
            gamma = np.radians(geo.convergence(np.asarray(e, dtype=float), n))
            c, s = np.cos(gamma), np.sin(gamma)
            return cn * c - ce * s, ce * c + cn * s
        return np.zeros(n.shape), np.zeros(n.shape)

    def _geometrie(self, zone: ZoneEnvironnement) -> GeometrieZone:
        cles = self._cache.setdefault("zones", {})
        geometrie = cles.get(zone.points)
        if geometrie is None:
            points = np.array(zone.points, dtype=float).reshape(-1, 2)
            n, e = self.plan.vers_plan(points[:, 0], points[:, 1])
            geometrie = GeometrieZone(np.atleast_1d(n).astype(float), np.atleast_1d(e).astype(float))
            cles[zone.points] = geometrie
        return geometrie

    def reglages_locaux(self, reglages: ReglagesEnvironnement, n: float, e: float) -> dict[str, Any]:
        """Vent et courant réglés (Nord vrai, Est vrai), visibilité et facteur de rafale au point (n, e), zones de
        l'instructeur comprises (voir l'en-tête)."""
        vent = _vecteur_vrai(reglages.vent_vitesse, reglages.vent_direction, False)
        courant = _vecteur_vrai(reglages.courant_vitesse, reglages.courant_direction, True)
        extinction = EXTINCTION / reglages.visibilite
        facteur = reglages.facteur_rafale
        for zone in reglages.zones:
            if not (math.isfinite(n) and math.isfinite(e)):
                break
            w = zone.intensite * self._geometrie(zone).poids(n, e, zone.bordure)
            if w <= 0.0:
                continue
            if zone.vent_vitesse is not None:
                cible = _vecteur_vrai(zone.vent_vitesse, zone.vent_direction or 0.0, False)
                vent = (vent[0] + w * (cible[0] - vent[0]), vent[1] + w * (cible[1] - vent[1]))
            if zone.courant_vitesse is not None:
                cible = _vecteur_vrai(zone.courant_vitesse, zone.courant_direction or 0.0, True)
                courant = (courant[0] + w * (cible[0] - courant[0]), courant[1] + w * (cible[1] - courant[1]))
            if zone.visibilite is not None:
                extinction += w * (EXTINCTION / zone.visibilite - extinction)
            if zone.facteur_rafale is not None:
                facteur += w * (zone.facteur_rafale - facteur)
        return {"vent": vent, "courant": courant, "visibilite": EXTINCTION / extinction, "facteur_rafale": facteur}

    def reglages_grille(self, reglages: ReglagesEnvironnement, n: np.ndarray, e: np.ndarray) -> dict[str, np.ndarray]:
        """Comme `reglages_locaux`, sur un tableau de points : vent et courant réglés (Nord vrai, Est vrai : tableaux
        (points, 2)), visibilité (m)."""
        n = np.asarray(n, dtype=float)
        vent = np.tile(np.array(_vecteur_vrai(reglages.vent_vitesse, reglages.vent_direction, False)), (n.size, 1))
        courant = np.tile(np.array(_vecteur_vrai(reglages.courant_vitesse, reglages.courant_direction, True)),
                          (n.size, 1))
        extinction = np.full(n.size, EXTINCTION / reglages.visibilite)
        for zone in reglages.zones:
            w = zone.intensite * poids_zone_points(self._geometrie(zone), n, np.asarray(e, dtype=float), zone.bordure)
            if zone.vent_vitesse is not None:
                cible = np.array(_vecteur_vrai(zone.vent_vitesse, zone.vent_direction or 0.0, False))
                vent = vent + w[:, None] * (cible - vent)
            if zone.courant_vitesse is not None:
                cible = np.array(_vecteur_vrai(zone.courant_vitesse, zone.courant_direction or 0.0, True))
                courant = courant + w[:, None] * (cible - courant)
            if zone.visibilite is not None:
                extinction = extinction + w * (EXTINCTION / zone.visibilite - extinction)
        return {"vent": vent, "courant": courant, "visibilite": EXTINCTION / extinction}

    def visibilite_locale(self, reglages: ReglagesEnvironnement, n: float, e: float) -> float:
        """Visibilité météorologique (m) au point, zones comprises (vues : brume à la position de la caméra)."""
        if not reglages.zones:
            return float(reglages.visibilite)
        return float(self.reglages_locaux(reglages, n, e)["visibilite"])

    # --- Appel du monde ----------------------------------------------------------------------------------------------
    def __call__(self, nom: str, etat: EtatNavire, numero_pas: int,
                 reglages: ReglagesEnvironnement) -> tuple[EnvironnementLocal, dict]:
        # L'environnement ne dépend que du navire, du pas, de la position et du cap (eta) et des réglages : le dernier
        # résultat de chaque navire est gardé (la publication et le pas suivant demandent le même ; objet jamais
        # modifié par ceux qui le lisent).
        cle = (numero_pas, etat.eta.tobytes(), reglages)
        derniers = self._cache.setdefault("navires", {})
        dernier = derniers.get(nom)
        if dernier is not None and dernier[0] == cle:
            return dernier[1], etat.aleas
        env = self._calculer(nom, etat, numero_pas, reglages)
        derniers[nom] = (cle, env)
        return env, etat.aleas

    def portes_fermees(self, numero_pas: int, forcees: frozenset) -> Any:
        """Faces (`physique.contact.obstacles_porte`, index) des portes d'écluse visibles en cabine (clé `cabine`) et
        fermées au pas (état effectif, forçage compris), dans l'ordre du fichier ; None sans porte visible. Calculé
        une fois par pas (cache : fonction pure du pas et du forçage)."""
        visibles = [q for q in getattr(self.monde, "portes", ()) if q.cabine]
        if not visibles:
            return None
        cle = (numero_pas, forcees)
        dernier = self._cache.get("portes")
        if dernier is not None and dernier[0] == cle:
            return dernier[1]
        from pytheas.serveur.physique.contact import IndexObstacles, obstacles_porte

        ouvertes = self.monde.portes_effectives(self.instant(numero_pas), forcees)
        index = IndexObstacles([o for q in visibles if not ouvertes[q.id] for o in obstacles_porte(q)])
        self._cache["portes"] = (cle, index)
        return index

    def portes_a_portee(self, n: float, e: float, rayon: float) -> bool:
        """Une face d'une porte visible en cabine, ouverte ou fermée, est-elle à moins de `rayon` de (n, e) ? Sinon
        aucune porte fermée n'y est proche et leur état (marée relue à chaque écluse) n'a pas à être calculé. Index de
        toutes les portes visibles, fonction du seul monde, gardé en cache."""
        index = self._cache.get("portes_visibles")
        if index is None:
            from pytheas.serveur.physique.contact import IndexObstacles, obstacles_porte

            index = IndexObstacles([o for q in getattr(self.monde, "portes", ()) if q.cabine
                                    for o in obstacles_porte(q)])
            self._cache["portes_visibles"] = index
        return bool(index.proches(n, e, rayon))

    def _calculer(self, nom: str, etat: EtatNavire, numero_pas: int,
                  reglages: ReglagesEnvironnement) -> EnvironnementLocal:
        n, e, psi = float(etat.eta[0]), float(etat.eta[1]), float(etat.eta[5])
        fini = math.isfinite(n) and math.isfinite(e) and math.isfinite(psi)
        champs: dict[str, Any] = {}
        rho = self.masse_volumique(n, e) if fini else self.masse_volumique_eau
        enfoncement = self.enfoncement(nom, rho) if fini else 0.0
        zone = self.zone
        obstacles = self.obstacles_proches(nom, etat)
        if zone is not None and not zone.eau_profonde and fini:
            Lpp, B = self.dimensions.get(nom, (0.0, 0.0))
            pn, pe = points_carene(n, e, psi, Lpp, B)
            berge = self.berges.get(nom)
            if berge is not None:                                   # profil de berge, évalué avec les carènes
                c, s = math.cos(psi), math.sin(psi)
                x, y = berge
                pn = np.concatenate((pn, n + x * c - y * s))
                pe = np.concatenate((pe, e + x * s + y * c))
            fin_berge = len(pn)
            contour = self.contours.get(nom)
            if contour is not None:
                c, s = math.cos(psi), math.sin(psi)
                x, y = contour
                pn = np.concatenate((pn, n + x * c - y * s))
                pe = np.concatenate((pe, e + x * s + y * c))
            # § 5.8 (B) : zone du monde, faces de quai de la zone (ses ouvrages, `_quais_monde` ; les portes
            # d'écluse sont ajoutées plus bas) ; points de carène seulement.
            faces = [o for o in obstacles if o.genre == OUVRAGE] if zone.cote_terre is not None else ()
            if faces:
                hauteur = self._hauteur_des_cotes(numero_pas, (n, e))
                cotes = zone.bathymetrie.cotes(pn, pe)
                hauteurs = hauteur(cotes)
                hauteurs[:5] = hauteurs_pied_des_quais(hauteurs[:5], cotes[:5], pn[:5], pe[:5], faces, zone.bathymetrie,
                                                       zone.cote_terre, hauteur)
                if contour is not None:
                    hauteurs[fin_berge:] = _laisser_aux_faces(hauteurs[fin_berge:], cotes[fin_berge:] < zone.cote_terre,
                                                              pn[fin_berge:], pe[fin_berge:], faces)
            else:
                hauteurs = self.hauteurs_points(numero_pas, pn, pe, centre=(n, e))
            if enfoncement > 0.0:
                hauteurs = np.maximum(hauteurs - enfoncement, 0.0)
            champs["hauteurs_eau"] = hauteurs[:5]
            if berge is not None:
                champs["profil_berge"] = hauteurs[5:fin_berge]
            if contour is not None:
                champs["hauteurs_contour"] = hauteurs[fin_berge:]
        if fini and nom in self.rayons and self.portes_a_portee(n, e, self.rayons[nom]):  # § 5.8 : portes fermées
            portes = self.portes_fermees(numero_pas, reglages.portes_forcees)
            proches = portes.proches(n, e, self.rayons[nom]) if portes else ()
            if proches:
                obstacles = tuple(obstacles) + proches
        if obstacles:
            champs["obstacles"] = obstacles
        rafale = None
        if fini:
            locaux = self.reglages_locaux(reglages, n, e) if reglages.zones else None
            gamma = None
            # Courant : marée aux trois points + courant réglé (zones comprises).
            if reglages.courant_vitesse != 0.0 or locaux is not None or self.monde is not None:
                gamma = convergence_navire(self.plan, n, e)
                if locaux is None:
                    courant = vecteur_courant(reglages, gamma)
                else:
                    cn, ce = _grille(*locaux["courant"], gamma)
                    courant = np.array([cn, ce, 0.0])
                courants = np.tile(courant, (len(POINTS_COURANT), 1))
                if self.monde is not None:
                    # 0.29.0 : courant de marée du monde, déjà dans les axes de la grille, aux trois points de la coque
                    # (POINTS_COURANT : avant, milieu, arrière ; masques et plans d'eau vus point par point).
                    x = 0.5 * self.dimensions.get(nom, (0.0, 0.0))[0] * np.array([1.0, 0.0, -1.0])
                    _, cn, ce = self.monde.evaluer(self.instant(numero_pas), n + x * math.cos(psi),
                                                   e + x * math.sin(psi))
                    courants = courants + np.column_stack((cn, ce, np.zeros(3)))
                champs["courant"] = courants
            # Vent moyen (zones comprises) et rafale du navire.
            if reglages.vent_vitesse != 0.0 or locaux is not None:
                gamma = convergence_navire(self.plan, n, e) if gamma is None else gamma
                if locaux is None:
                    w_n, w_e = vecteur_vent(reglages, gamma).tolist()      # mêmes opérations que le fournisseur uniforme
                    facteur = reglages.facteur_rafale
                else:
                    w_n, w_e = _grille(*locaux["vent"], gamma)
                    facteur = locaux["facteur_rafale"]
                vent = np.array([w_n, w_e])
                if w_n != 0.0 or w_e != 0.0:
                    champs["vent_vrai_10m"] = vent
                    rafales = self.rafales.get(nom)
                    if self.rafales_actives and rafales is not None and facteur > FACTEUR_RAFALE_NUL:
                        rafale = rafales.rafale(self.debut_unix + numero_pas * self.dt, vent, facteur)   # sans saut d'heure
                        champs["rafale"] = rafale
        return EnvironnementLocal(masse_volumique_eau=rho, **champs)


def fournisseur_j12(zone, debut: datetime, graine: int, dt: float = 0.02, rafales_actives: bool = True,
                    reglages_maree: dict | None = None):
    """Fournisseur d'environnement d'un exercice à partir de la 0.22.0 (voir l'en-tête) ; 0.29.0 : `reglages_maree`,
    clés maree_coefficient, maree_port et maree_pm_h de [environnement] (marée d'un monde, `maree_monde`)."""
    return EnvironnementZone.depuis_zone_j12(zone, debut, graine, dt, rafales_actives, reglages_maree)

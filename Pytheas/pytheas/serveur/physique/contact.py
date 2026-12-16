# ETDEL © 2026 — contacts (J6a) : géométrie des coques et des ouvrages, défenses et ouvrages physiques (module « contacts »)
"""Contacts du navire avec les ouvrages du port (§ 5.10, jalon J6a) : géométrie et module de forces « contacts ».

Géométrie (choix de conception de J6a, simple et déterministe) :
- **contour de la coque** : polygone convexe de CONTOUR_COQUE (le même que celui que dessine la carte de Phileas,
  étrave pointue, arrière à tableau arrondi), à l'échelle de la longueur hors tout L_OA ([silhouette] L_OA, à défaut
  [vent] L_OA, à défaut Lpp) et de la largeur B, centré au milieu de L_OA ([vent] x_milieu_L_OA, 0 à défaut : le
  milieu de Lpp) ; repère navire (x avant, y tribord) ; dans le plan, au cap grille du navire ;
- **ouvrages** du paquet de zone ([[ouvrages]] de zone.toml, `pytheas.commun.zone.Ouvrage`) découpés en segments :
  défense (genre « defense » : segment de son axe, demi-épaisseur largeur/2, face avant à largeur/2 de l'axe vers
  l'eau, face arrière contre le quai ou le duc-d'Albe), quai (genre « quai » : arête du quai, la terre derrière), duc-
  d'Albe (genre « duc_d_albe » : contour fermé, chaque face tournée vers l'extérieur) ; tout autre ouvrage ouvert est
  traité comme un quai, tout autre ouvrage fermé comme un duc-d'Albe ;
- **normale** de chaque segment : vers l'eau (choisie au chargement : la face arrière d'une défense est dans un quai,
  une terre ou un duc-d'Albe ; un quai a la terre derrière lui ; un duc-d'Albe, l'extérieur de son contour) ;
- **pénétration** d'une coque dans un segment : la coque est coupée à la bande du segment (abscisse le long du segment
  entre ses deux bouts, profondeur derrière la face bornée à `profondeur` : épaisseur de la défense, demi-côté du
  duc-d'Albe, PROFONDEUR_QUAI pour un quai, le pas de la grille des fonds sur une zone du monde), puis δ = rayon −
  min((p − a)·ν) sur les sommets du polygone coupé ; point de contact : le sommet qui réalise ce minimum ;
- **ouvrages du monde** (0.29.0, `pytheas.commun.zone._quais_monde`) : quais (ci-dessus) ; appontements et digues en surface,
  contour fermé dont une face ne répond que de ce qui est entré par elle (`contact_ouvrage`), angles saillants arrondis ;
  passerelles et pontons tracés par leur axe, deux faces opposées et un rond à chaque sommet (murs aussi, là où ils
  n'ont de terre d'aucun côté) ; ducs-d'Albe et pieux, un rond, dont la face est tirée de la coque
  (`_face_ronde`) ;
- **bouées** (balises flottantes de la zone) : disque de rayon RAYON_BOUEE ;
- abordage : intersection des deux polygones convexes (axes séparateurs).

Module de forces « contacts » (dernier du registre, § 4.5 : fonction pure, paramètres seulement dans `self`) :
pour chaque obstacle proche fourni par l'environnement local (`EnvironnementLocal.obstacles`, J6a), effort normal
F_n = k·δ + c·δ̇ (δ̇ : vitesse d'écrasement, nul ou négatif à la détente ; F_n ≥ 0 : une défense ne tire jamais), le
long de la normale, et frottement tangentiel −μ·F_n·tanh(v_t / V_FROTTEMENT) (frottement de Coulomb régularisé),
appliqués au point de contact et réduits à O (X, Y, N ; ni K ni M : les défenses sont près de la flottaison, moment
de roulis négligé, choix de conception). Sans obstacle proche, le module rend des efforts nuls de signe négatif
(EFFORTS_NEUTRES) : x + (−0,0) = x exactement pour tout x, le calcul d'un navire loin du port est donc identique au
bit près à celui de la 0.12.0.

Valeurs (toutes ESTIME, méthode dans docs/recherches/j6a_contacts_accostage.md) :
- défense : énergie nominale E_nom (zone.toml `energie_kJ`, défaut ENERGIE_DEFENSE_DEFAUT), écrasement nominal
  δ_nom = FRACTION_ECRASEMENT × largeur (zone.toml `ecrasement_m` à défaut) ; ressort linéaire équivalent en énergie :
  k = 2·E_nom/δ_nom² (½·k·δ_nom² = E_nom), réaction nominale R_nom = 2·E_nom/δ_nom ; amortissement réduit
  AMORTISSEMENT_DEFENSE (c = 2ζ√(k·m), m masse du navire) ; frottement μ (zone.toml `frottement`, défaut
  FROTTEMENT_DEFENSE) ;
- ouvrage sans défense (quai nu, duc-d'Albe sans défense) : contact de pénalité, k = m·(2π/PERIODE_OUVRAGE)²
  (proportionnelle à la masse : quelques centimètres d'écrasement à faible vitesse, toujours stable au pas de 20 ms),
  ζ = AMORTISSEMENT_OUVRAGE, μ = FROTTEMENT_OUVRAGE ;
- raideur de toute défense bornée à m·(2π/PERIODE_MIN)² : une maquette de quelques mètres reste intégrable.
L'énergie absorbée par une défense est celle du ressort à l'écrasement courant, E(δ) = ½·k·δ², k borné ; au-delà de
E_nom, le navire est figé (`pytheas.serveur.contacts`).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from functools import lru_cache
from typing import Any, Iterable, Sequence

import numpy as np

from pytheas.commun.types import Commandes, Contexte, Efforts, EnvironnementLocal, EtatNavire, ModuleBase

# Contour de la coque, en fractions de la longueur hors tout (x) et de la largeur (y) : celui de la carte de Phileas
# (Phileas/poste/carte_2d.gd, FORME_COQUE), polygone convexe, de l'étrave vers tribord, l'arrière et bâbord.
CONTOUR_COQUE: tuple[tuple[float, float], ...] = (
    (0.50, 0.00), (0.45, 0.28), (0.38, 0.46), (0.30, 0.50),
    (-0.38, 0.50), (-0.46, 0.43), (-0.50, 0.30),
    (-0.50, -0.30), (-0.46, -0.43), (-0.38, -0.50),
    (0.30, -0.50), (0.38, -0.46), (0.45, -0.28),
)

# Genres d'obstacles.
DEFENSE = "defense"
OUVRAGE = "ouvrage"
BOUEE = "bouee"
GENRE_QUAI = "quai"
GENRE_DUC_D_ALBE = "duc_d_albe"
GENRE_MUR = "mur"

# --- Valeurs (ESTIME, voir l'en-tête et la note docs/recherches/j6a_contacts_accostage.md) ---------------------------
# Énergie nominale d'une défense sans fiche : défense d'un poste de ferry de 20 000 t (PIANC 2002, § 4.2 : énergie
# normale ½·M·V_B²·C_M·C_E·C_S·C_C ≈ 180 kJ pour l'E-Flexer à 0,15 m/s, C_M = 1 + 2T/B ≈ 1,46, C_E ≈ 0,5 ; facteur
# d'accostage anormal 2 des rouliers et ferries ≈ 360 kJ), arrondie à 400 kJ.
ENERGIE_DEFENSE_DEFAUT = 400.0e3      # J
# Écrasement nominal d'une défense sans fiche, en fraction de sa saillie (largeur) : 70 % (ordre de grandeur des
# défenses à cône et à cellule des catalogues, 70 à 72 % de leur hauteur ; ESTIME).
FRACTION_ECRASEMENT = 0.70
AMORTISSEMENT_DEFENSE = 0.15          # amortissement réduit ζ d'une défense en caoutchouc (hystérésis ; ESTIME)
FROTTEMENT_DEFENSE = 0.2              # μ, plaque frontale en polyéthylène sur acier (PIANC 2002 : 0,1 à 0,2 ; ESTIME)
PERIODE_OUVRAGE = 4.0                 # s, période propre du contact de pénalité d'un ouvrage nu (ESTIME)
AMORTISSEMENT_OUVRAGE = 0.3           # ζ du contact d'un ouvrage nu (ESTIME)
FROTTEMENT_OUVRAGE = 0.3              # μ, acier sur béton (ESTIME, ordre de grandeur)
PERIODE_MIN = 2.0                     # s : période propre la plus courte d'un contact (stabilité du RK4 à 20 ms)
V_FROTTEMENT = 0.05                   # m/s, régularisation du frottement (ESTIME)
PROFONDEUR_QUAI = 50.0                # m : profondeur d'un quai derrière sa face (terre-plein)
SEUIL_MINCE = 0.85                   # ESTIME : rapport 2·aire/périmètre sur demi-boîte sous lequel un contour est mince (carré droit : 1)
RAYON_BOUEE = 1.5                     # m : bouée de 3 m de diamètre (ESTIME)
MARGE_RECHERCHE = 50.0                # m ajoutés à la demi-longueur du navire pour chercher les obstacles proches
EPAISSEUR_TEST = 0.25                 # m : point d'essai derrière une face pour choisir sa normale
RAYON_ANGLE = 0.05                    # m : arrondi des angles saillants d'un ouvrage du monde (ESTIME : émousse un angle droit de 2 cm)
MARGE_REJET = 1e-6                    # m : au-dessus des arrondis du découpage (1e-10 m aux coordonnées Lambert), `penetration`
PAS_CONTOUR = 5.0                     # m : pas des points du contour de la coque, celui de la grille la plus fine du monde

# Efforts nuls neutres : −0,0 ajouté à tout flottant le laisse inchangé au bit près (+0,0 changerait −0,0 en +0,0).
EFFORTS_NEUTRES = Efforts(-0.0, -0.0, -0.0, -0.0, -0.0, -0.0)


@dataclass(frozen=True)
class Obstacle:
    """Un obstacle proche (segment d'ouvrage, défense ou bouée), dans le plan de calcul (m).

    Ouvrage rond (0.29.0 : duc-d'Albe, pieu, sommet d'une passerelle) : a = b = centre, `rayon` ; sa face est tirée de la
    coque à chaque examen (`contact_ouvrage`).
    Défense et ouvrage : segment a → b, normale unitaire `normale` vers l'eau, `rayon` (demi-épaisseur de la défense ;
    0 pour une face d'ouvrage), `profondeur` (épaisseur de matière derrière la face prise en compte), raideur k (N/m ;
    défense : sa raideur propre ; ouvrage : None, raideur de pénalité tirée de la masse du navire), énergie et
    écrasement nominaux (défense), frottement μ, amortissement réduit ζ. Bouée : centre a, rayon.
    """

    genre: str
    nom: str
    a: tuple[float, float]
    b: tuple[float, float] = (0.0, 0.0)
    normale: tuple[float, float] = (0.0, 0.0)
    rayon: float = 0.0
    profondeur: float = 0.0
    raideur: float | None = None
    energie_nominale: float = 0.0
    ecrasement_nominal: float = 0.0
    frottement: float = 0.0
    amortissement: float = 0.0
    boite: tuple[float, float, float, float] = (0.0, 0.0, 0.0, 0.0)   # n_min, n_max, e_min, e_max
    # 0.29.0 : ouvrage du monde fermé, son contour (`contact_ouvrage` : une face ne répond que de ce qui est entré par elle).
    contour: tuple[tuple[float, float], ...] = ()


# --- Coque ----------------------------------------------------------------------------------------------------------
def dimensions_contour(donnees: dict) -> tuple[float, float, float]:
    """(longueur hors tout, largeur, abscisse du milieu de L_OA) du navire (m), voir l'en-tête."""
    dimensions = donnees["dimensions"]
    silhouette = donnees.get("silhouette") or {}
    vent = donnees.get("vent") or {}
    longueur = float(silhouette.get("L_OA", vent.get("L_OA", dimensions["Lpp"])))
    return longueur, float(dimensions["B"]), float(vent.get("x_milieu_L_OA", 0.0))


def contour_coque(donnees: dict) -> tuple[tuple[float, float], ...]:
    """Sommets (x, y) du contour de la coque dans le repère navire (m), CONTOUR_COQUE à l'échelle.

    Fiche avec `[contact] demi_largeur_tableau` w (m) : sommets du tableau en (−0,50 ; ±w/B) et hanche (−0,46 ; ±h),
    h placée entre la corde fin du flanc (−0,38 ; 0,50) – tableau et le flanc (0,50) dans la même proportion que la
    hanche du contour générique (0,43 entre sa corde 0,367 et 0,50) : le contour reste convexe pour 0 < w/B < 0,50.
    Sans le paramètre, CONTOUR_COQUE tel quel (au bit près).
    """
    longueur, largeur, x_milieu = dimensions_contour(donnees)
    forme = CONTOUR_COQUE
    w = (donnees.get("contact") or {}).get("demi_largeur_tableau")
    if w is not None:
        t = float(w) / largeur
        if not 0.0 < t < 0.5:
            raise ValueError(f"[contact] demi_largeur_tableau {w} m hors de ]0 ; B/2[ (B = {largeur} m)")
        (xf, yf), (xh, yh), (xt, yt) = CONTOUR_COQUE[4:7]
        corde = lambda y_tableau: yf + (y_tableau - yf) * (xh - xf) / (xt - xf)   # noqa: E731
        h = corde(t) + (yh - corde(yt)) / (yf - corde(yt)) * (yf - corde(t))
        forme = CONTOUR_COQUE[:5] + ((xh, h), (xt, t), (xt, -t), (xh, -h)) + CONTOUR_COQUE[9:]
    return tuple((x_milieu + x * longueur, y * largeur) for x, y in forme)


def points_plan(contour: Sequence[tuple[float, float]], n: float, e: float,
                cap_grille: float) -> list[tuple[float, float]]:
    """Sommets du contour dans le plan de calcul (n, e), navire au milieu (n, e), cap grille donné."""
    c, s = math.cos(cap_grille), math.sin(cap_grille)
    return [(n + x * c - y * s, e + x * s + y * c) for x, y in contour]


def boite(points: Iterable[tuple[float, float]]) -> tuple[float, float, float, float]:
    points = list(points)
    return (min(p[0] for p in points), max(p[0] for p in points), min(p[1] for p in points),
            max(p[1] for p in points))


def boites_disjointes(b1: tuple[float, float, float, float], b2: tuple[float, float, float, float],
                      marge: float = 0.0) -> bool:
    return (b1[1] + marge < b2[0] or b2[1] + marge < b1[0] or b1[3] + marge < b2[2] or b2[3] + marge < b1[2])


@lru_cache(maxsize=64)
def points_contour(contour: Sequence[tuple[float, float]], pas: float = PAS_CONTOUR) -> tuple[np.ndarray, np.ndarray]:
    """(x, y) du contour de la coque (repère navire), sommets compris, à `pas` m au plus l'un de l'autre."""
    points = []
    for (xa, ya), (xb, yb) in zip(contour, (*contour[1:], contour[0])):
        k = max(1, math.ceil(math.hypot(xb - xa, yb - ya) / pas))
        points += [(xa + (xb - xa) * i / k, ya + (yb - ya) * i / k) for i in range(k)]
    x, y = np.array(points).T
    x.flags.writeable = y.flags.writeable = False          # tableaux partagés (cache)
    return x, y


# --- Géométrie --------------------------------------------------------------------------------------------------
def _couper(points: list[tuple[float, float]], axe: tuple[float, float], origine: tuple[float, float],
            seuil: float) -> list[tuple[float, float]]:
    """Polygone coupé au demi-plan (p − origine)·axe ≥ seuil (Sutherland-Hodgman)."""
    if not points:
        return points
    def cote(p: tuple[float, float]) -> float:
        return (p[0] - origine[0]) * axe[0] + (p[1] - origine[1]) * axe[1] - seuil
    resultat: list[tuple[float, float]] = []
    precedent = points[-1]
    d_precedent = cote(precedent)
    for point in points:
        d = cote(point)
        if d >= 0.0:
            if d_precedent < 0.0:
                f = d_precedent / (d_precedent - d)
                resultat.append((precedent[0] + f * (point[0] - precedent[0]),
                                 precedent[1] + f * (point[1] - precedent[1])))
            resultat.append(point)
        elif d_precedent >= 0.0:
            f = d_precedent / (d_precedent - d)
            resultat.append((precedent[0] + f * (point[0] - precedent[0]),
                             precedent[1] + f * (point[1] - precedent[1])))
        precedent, d_precedent = point, d
    return resultat


def _coque_dans_la_bande(points: list[tuple[float, float]], obstacle: Obstacle) -> list[tuple[float, float]]:
    """Coque coupée à la bande du segment : entre ses deux bouts, jusqu'à `profondeur` derrière sa face."""
    a, b = obstacle.a, obstacle.b
    longueur = math.hypot(b[0] - a[0], b[1] - a[1])
    if longueur <= 0.0:
        return []
    t = ((b[0] - a[0]) / longueur, (b[1] - a[1]) / longueur)
    coupe = _couper(points, t, a, 0.0)
    coupe = _couper(coupe, (-t[0], -t[1]), a, -longueur)
    return _couper(coupe, obstacle.normale, a, -obstacle.rayon - obstacle.profondeur)


def _face_ronde(points: list[tuple[float, float]], obstacle: Obstacle) -> Obstacle:
    """Ouvrage rond vu par la coque : sa face tangente à la direction du point de la coque le plus proche du centre (donc
    parallèle au flanc qui s'y appuie), de la largeur du rond."""
    cn, ce = obstacle.a
    proche, distance, normale = None, math.inf, (0.0, 0.0)
    for (an, ae), (bn, be) in zip(points, (*points[1:], points[0])):
        dn, de = bn - an, be - ae
        f = min(1.0, max(0.0, ((cn - an) * dn + (ce - ae) * de) / (dn * dn + de * de)))
        qn, qe = an + f * dn - cn, ae + f * de - ce
        d = math.hypot(qn, qe)
        if d < distance:
            proche, distance, normale = (qn, qe), d, (-de, dn)
    if distance > 1e-9:
        dedans = _dans_polygone(obstacle.a, points)
        normale = (-proche[0], -proche[1]) if dedans else proche
    else:                                             # centre sur le bord de la coque : vers l'intérieur de la coque
        milieu = (sum(p[0] for p in points) / len(points) - cn, sum(p[1] for p in points) / len(points) - ce)
        if normale[0] * milieu[0] + normale[1] * milieu[1] < 0.0:
            normale = (-normale[0], -normale[1])
    norme = math.hypot(*normale)
    nu = (normale[0] / norme, normale[1] / norme)
    r = obstacle.rayon
    return replace(obstacle, a=(cn + r * nu[1], ce - r * nu[0]), b=(cn - r * nu[1], ce + r * nu[0]), normale=nu)


def obstacles_atteints(points: list[tuple[float, float]], obstacles: Iterable[Obstacle]) -> list[Obstacle]:
    """Obstacles moins les ouvrages dont la boîte ne touche pas celle de la coque (aucun contact possible) : un port en met
    une centaine à portée. Défenses et bouées sont toutes gardées (calcul inchangé)."""
    cadre = boite(points)
    return [o for o in obstacles if o.genre != OUVRAGE or not boites_disjointes(cadre, o.boite)]


def contact_ouvrage(points: list[tuple[float, float]], obstacle: Obstacle
                    ) -> tuple[Obstacle, float, tuple[float, float] | None]:
    """(face, écrasement, point de contact) d'une coque contre une défense ou un ouvrage : `penetration`, l'ouvrage rond
    d'abord orienté (`_face_ronde`), et une face d'un contour fermé du monde retenue seulement si la coque est entrée
    par elle : le milieu de ce qu'elle a de plus enfoncé doit avoir cette face pour plus proche. Sans cela, un flanc
    appuyé de 1 cm au ras d'un angle serait aussi pris en travers par la face du bout, enfoncé de toute sa profondeur."""
    if obstacle.genre == OUVRAGE and obstacle.a == obstacle.b:
        if distance_point_polygone(obstacle.a, points) >= obstacle.rayon:
            return obstacle, 0.0, None
        obstacle = _face_ronde(points, obstacle)
    delta, point = penetration(points, obstacle)
    if point is not None and obstacle.contour:
        a, nu = obstacle.a, obstacle.normale
        fond = [p for p in _coque_dans_la_bande(points, obstacle)
                if (p[0] - a[0]) * nu[0] + (p[1] - a[1]) * nu[1] <= 1e-6 - delta]
        milieu = (0.5 * (min(p[0] for p in fond) + max(p[0] for p in fond)),
                  0.5 * (min(p[1] for p in fond) + max(p[1] for p in fond)))
        contour = obstacle.contour
        if any(_distance_segment(milieu, *cote) < delta - 1e-6 for cote in zip(contour, (*contour[1:], contour[0]))):
            return obstacle, 0.0, None
    return obstacle, delta, point


def _distance_segment(p: tuple[float, float], a: tuple[float, float], b: tuple[float, float]) -> float:
    dn, de = b[0] - a[0], b[1] - a[1]
    longueur2 = dn * dn + de * de
    f = 0.0 if longueur2 == 0.0 else min(1.0, max(0.0, ((p[0] - a[0]) * dn + (p[1] - a[1]) * de) / longueur2))
    return math.hypot(p[0] - a[0] - f * dn, p[1] - a[1] - f * de)


def penetration(points: list[tuple[float, float]], obstacle: Obstacle) -> tuple[float, tuple[float, float] | None]:
    """(écrasement δ, point de contact) d'une coque (sommets dans le plan) contre un segment de défense ou d'ouvrage ;
    (0, None) sans contact. δ = rayon − min((p − a)·ν) sur la coque coupée à la bande du segment. Coque tout entière hors
    de la bande (cas de presque toutes les faces d'un port) : rendu sans la couper, à MARGE_REJET près, même résultat."""
    a, b, nu = obstacle.a, obstacle.b, obstacle.normale
    h = [(p[0] - a[0]) * nu[0] + (p[1] - a[1]) * nu[1] for p in points]
    if min(h) > obstacle.rayon + MARGE_REJET or max(h) < -obstacle.rayon - obstacle.profondeur - MARGE_REJET:
        return 0.0, None
    tn, te = b[0] - a[0], b[1] - a[1]
    longueur = math.hypot(tn, te)
    s = [(p[0] - a[0]) * tn + (p[1] - a[1]) * te for p in points]         # abscisse × longueur
    if max(s) < -MARGE_REJET * longueur or min(s) > (longueur + MARGE_REJET) * longueur:
        return 0.0, None
    coupe = _coque_dans_la_bande(points, obstacle)
    if not coupe:
        return 0.0, None
    meilleur = None
    h_min = math.inf
    for p in coupe:
        h = (p[0] - a[0]) * nu[0] + (p[1] - a[1]) * nu[1]
        if h < h_min:
            h_min, meilleur = h, p
    delta = obstacle.rayon - h_min
    if delta <= 0.0:
        return 0.0, None
    return delta, meilleur


def distance_point_polygone(point: tuple[float, float], polygone: list[tuple[float, float]]) -> float:
    """Distance d'un point à un polygone convexe (0 dedans)."""
    distance = math.inf
    positifs = negatifs = 0
    k = len(polygone)
    for i in range(k):
        a, b = polygone[i], polygone[(i + 1) % k]
        dn, de = b[0] - a[0], b[1] - a[1]
        pn, pe = point[0] - a[0], point[1] - a[1]
        longueur2 = dn * dn + de * de
        f = 0.0 if longueur2 == 0.0 else min(1.0, max(0.0, (pn * dn + pe * de) / longueur2))
        distance = min(distance, math.hypot(pn - f * dn, pe - f * de))
        produit = dn * pe - de * pn
        if produit > 0.0:
            positifs += 1
        elif produit < 0.0:
            negatifs += 1
    # Dedans (polygone convexe de sens quelconque) : le point est du même côté de tous les côtés.
    return 0.0 if positifs == 0 or negatifs == 0 else distance


def polygones_se_coupent(p1: list[tuple[float, float]], p2: list[tuple[float, float]]) -> bool:
    """Vrai si deux polygones convexes se coupent (théorème des axes séparateurs ; contact au bord compris)."""
    for polygone in (p1, p2):
        k = len(polygone)
        for i in range(k):
            a, b = polygone[i], polygone[(i + 1) % k]
            axe = (-(b[1] - a[1]), b[0] - a[0])
            projections1 = [q[0] * axe[0] + q[1] * axe[1] for q in p1]
            projections2 = [q[0] * axe[0] + q[1] * axe[1] for q in p2]
            if max(projections1) < min(projections2) or max(projections2) < min(projections1):
                return False
    return True


def vitesse_point(etat: EtatNavire, point: tuple[float, float]) -> tuple[float, float]:
    """Vitesse fond (n, e) du point `point` (plan de calcul) lié au navire : R(ψ)·(u − r·y, v + r·x)."""
    n0, e0, psi = float(etat.eta[0]), float(etat.eta[1]), float(etat.eta[5])
    u, v, r = float(etat.nu[0]), float(etat.nu[1]), float(etat.nu[5])
    c, s = math.cos(psi), math.sin(psi)
    dn, de = point[0] - n0, point[1] - e0
    x, y = dn * c + de * s, -dn * s + de * c
    ux, vy = u - r * y, v + r * x
    return ux * c - vy * s, ux * s + vy * c


def raideur(obstacle: Obstacle, masse: float) -> float:
    """Raideur effective du contact (N/m) pour un navire de masse `masse` (kg), voir l'en-tête."""
    if obstacle.raideur is None:
        return masse * (2.0 * math.pi / PERIODE_OUVRAGE) ** 2
    return min(obstacle.raideur, masse * (2.0 * math.pi / PERIODE_MIN) ** 2)


def energie_defense(obstacle: Obstacle, delta: float, masse: float) -> float:
    """Énergie (J) emmagasinée par une défense écrasée de δ : ½·k·δ²."""
    return 0.5 * raideur(obstacle, masse) * delta * delta


# --- Obstacles d'une zone ------------------------------------------------------------------------------------------
def _segments(points: np.ndarray, ferme: bool) -> list[tuple[tuple[float, float], tuple[float, float]]]:
    pts = [(float(p[0]), float(p[1])) for p in points]
    if ferme and pts[0] == pts[-1]:
        pts = pts[:-1]
    paires = list(zip(pts, pts[1:]))
    if ferme:
        paires.append((pts[-1], pts[0]))
    return [(a, b) for a, b in paires if a != b]


def _normales(a: tuple[float, float], b: tuple[float, float]) -> tuple[tuple[float, float], tuple[float, float]]:
    longueur = math.hypot(b[0] - a[0], b[1] - a[1])
    t = ((b[0] - a[0]) / longueur, (b[1] - a[1]) / longueur)
    return (-t[1], t[0]), (t[1], -t[0])


def _boite_segment(a, b, marge: float) -> tuple[float, float, float, float]:
    return (min(a[0], b[0]) - marge, max(a[0], b[0]) + marge, min(a[1], b[1]) - marge, max(a[1], b[1]) + marge)


def _dans_polygone(point: tuple[float, float], polygone: list[tuple[float, float]]) -> bool:
    """Point dans un contour quelconque (règle pair-impair ; `distance_point_polygone` ne vaut que pour un contour convexe :
    0.25.0, un appontement à encoches y paraissait partout dehors, et ses longues faces regardaient vers l'intérieur)."""
    dedans = False
    n, e = point
    k = len(polygone)
    for i in range(k):
        a, b = polygone[i], polygone[(i + 1) % k]
        if (a[1] > e) != (b[1] > e) and n < a[0] + (e - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
            dedans = not dedans
    return dedans


def _ferme(ouvrage: Any) -> bool:
    points = ouvrage.points
    return len(points) >= 4 and float(points[0][0]) == float(points[-1][0]) and float(points[0][1]) == float(points[-1][1])


def _aire_contour(contour: list[tuple[float, float]]) -> float:
    return 0.5 * abs(sum(contour[k][0] * contour[k - 1][1] - contour[k - 1][0] * contour[k][1]
                         for k in range(len(contour))))


def _perimetre(contour: list[tuple[float, float]]) -> float:
    return sum(math.hypot(contour[k][0] - contour[k - 1][0], contour[k][1] - contour[k - 1][1])
               for k in range(len(contour)))


def _votes_polyligne(zone: Any, segments: list) -> list[int] | None:
    """Repli du côté terre d'un quai d'une zone du monde (`cote_terre`), quand le test à ±EPAISSEUR_TEST du milieu
    d'un segment échoue (isoligne PM95 de la grille derrière le trait S-57) : chaque segment testé à ± le pas de la
    grille, +1 si l'eau est du côté de la première normale de `_normales`, −1 de la seconde, 0 indécis ; un segment
    indécis prend le vote de toute la polyligne (somme). None hors d'une zone du monde."""
    if getattr(zone, "cote_terre", None) is None:
        return None
    pas = float(zone.bathymetrie.pas)
    votes = []
    for a, b in segments:
        milieu = (0.5 * (a[0] + b[0]), 0.5 * (a[1] + b[1]))
        nu = _normales(a, b)[0]
        derriere = zone.a_terre(milieu[0] - nu[0] * pas, milieu[1] - nu[1] * pas)
        devant = zone.a_terre(milieu[0] + nu[0] * pas, milieu[1] + nu[1] * pas)
        votes.append(int(derriere and not devant) - int(devant and not derriere))
    return votes


def _point(p: Any) -> tuple[float, float]:
    return float(p[0]), float(p[1])


def _rond(nom: str, centre: tuple[float, float], rayon: float, profondeur: float = 0.0) -> Obstacle:
    """Ouvrage nu rond (duc-d'Albe, pieu, bout ou coude d'une passerelle), voir `_face_ronde`."""
    return Obstacle(OUVRAGE, nom, centre, centre, rayon=rayon, profondeur=profondeur, frottement=FROTTEMENT_OUVRAGE,
                    amortissement=AMORTISSEMENT_OUVRAGE, boite=_boite_segment(centre, centre, rayon))


def _angles_saillants(contour: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Centres des arrondis de RAYON_ANGLE tangents aux deux côtés de chaque angle saillant d'un contour fermé : l'angle qui
    entre dans un flanc plat y répond par la normale du flanc, ce qu'aucune de ses deux faces ne sait faire."""
    centres = []
    sens = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(contour, (*contour[1:], contour[0])))
    for avant, ici, apres in zip((contour[-1], *contour[:-1]), contour, (*contour[1:], contour[0])):
        (un, ue), (vn, ve) = ((p[0] - ici[0], p[1] - ici[1]) for p in (avant, apres))
        lu, lv = math.hypot(un, ue), math.hypot(vn, ve)
        un, ue, vn, ve = un / lu, ue / lu, vn / lv, ve / lv
        sinus = un * ve - ue * vn                              # angle saillant : même côté que l'intérieur
        if sinus * sens < 0.0 and abs(sinus) > 1e-3:
            centres.append((ici[0] + RAYON_ANGLE * (un + vn) / abs(sinus), ici[1] + RAYON_ANGLE * (ue + ve) / abs(sinus)))
    return centres


def _deux_faces(nom: str, a: tuple[float, float], b: tuple[float, float], demi: float) -> list[Obstacle]:
    """Ouvrage mince d'axe a → b : deux faces opposées à `demi` m de l'axe, chacune portant la moitié de l'épaisseur
    (avec l'épaisseur entière, la face opposée tirerait au travers un navire qui vient d'entamer la première)."""
    faces = []
    for nu in _normales(a, b):
        fa = (a[0] + demi * nu[0], a[1] + demi * nu[1])
        fb = (b[0] + demi * nu[0], b[1] + demi * nu[1])
        faces.append(Obstacle(OUVRAGE, nom, fa, fb, nu, 0.0, demi, None, 0.0, 0.0,
                              FROTTEMENT_OUVRAGE, AMORTISSEMENT_OUVRAGE, _boite_segment(fa, fb, demi)))
    return faces


def obstacles_zone(zone: Any, journal=print) -> tuple[Obstacle, ...]:
    """Obstacles physiques d'une zone (`pytheas.commun.zone.Zone`) : segments de ses ouvrages (défenses, quais,
    ducs-d'Albe) et bouées ; normales tournées vers l'eau (voir l'en-tête). ValueError si la normale d'une défense ou
    d'un quai ne peut pas être choisie (ni l'un ni l'autre côté n'est adossé à un ouvrage ou à une terre) ; zone du
    monde : repli par `_votes_polyligne`, et un segment encore indécis est écarté (jamais deviné) et listé à `journal`."""
    ouvrages = tuple(getattr(zone, "ouvrages", ()))
    solides = [[(float(p[0]), float(p[1])) for p in o.points[:-1]] for o in ouvrages
               if o.genre != DEFENSE and _ferme(o)]
    faces_quais = [seg for o in ouvrages if o.genre != DEFENSE and not _ferme(o) for seg in _segments(o.points, False)]

    def adosse(point: tuple[float, float]) -> bool:
        if zone.a_terre(*point) or any(_dans_polygone(point, s) for s in solides):
            return True
        for a, b in faces_quais:            # contre la face d'un quai : à moins de EPAISSEUR_TEST derrière
            ds = (point[0] - a[0], point[1] - a[1])
            longueur = math.hypot(b[0] - a[0], b[1] - a[1])
            t = ((b[0] - a[0]) / longueur, (b[1] - a[1]) / longueur)
            s = ds[0] * t[0] + ds[1] * t[1]
            if 0.0 <= s <= longueur and abs(-ds[0] * t[1] + ds[1] * t[0]) <= 1e-6:
                return True
        return False

    obstacles: list[Obstacle] = []
    ecartes: list[str] = []
    du_monde = getattr(zone, "cote_terre", None) is not None
    for ouvrage in ouvrages:
        ferme = _ferme(ouvrage)
        if ouvrage.genre == DEFENSE:
            rayon = 0.5 * float(ouvrage.largeur)
            energie = ENERGIE_DEFENSE_DEFAUT if ouvrage.energie is None else float(ouvrage.energie)
            ecrasement = (FRACTION_ECRASEMENT * float(ouvrage.largeur) if ouvrage.ecrasement is None
                          else float(ouvrage.ecrasement))
            frottement = FROTTEMENT_DEFENSE if ouvrage.frottement is None else float(ouvrage.frottement)
            for a, b in _segments(ouvrage.points, False):
                milieu = (0.5 * (a[0] + b[0]), 0.5 * (a[1] + b[1]))
                choix = [nu for nu in _normales(a, b)
                         if adosse((milieu[0] - nu[0] * (rayon + EPAISSEUR_TEST),
                                    milieu[1] - nu[1] * (rayon + EPAISSEUR_TEST)))
                         and not adosse((milieu[0] + nu[0] * (rayon + EPAISSEUR_TEST),
                                         milieu[1] + nu[1] * (rayon + EPAISSEUR_TEST)))]
                if len(choix) != 1:
                    raise ValueError(f"défense « {ouvrage.nom} » : ni quai, ni terre, ni duc-d'Albe derrière elle "
                                     "(normale vers l'eau indéterminée)")
                obstacles.append(Obstacle(DEFENSE, ouvrage.nom, a, b, choix[0], rayon, rayon,
                                          2.0 * energie / ecrasement ** 2, energie, ecrasement, frottement,
                                          AMORTISSEMENT_DEFENSE, _boite_segment(a, b, rayon)))
        elif ferme:
            contour = [(float(p[0]), float(p[1])) for p in ouvrage.points[:-1]]
            centre = (sum(p[0] for p in contour) / len(contour), sum(p[1] for p in contour) / len(contour))
            demi_cote = 0.5 * min(boite(contour)[1] - boite(contour)[0], boite(contour)[3] - boite(contour)[2])
            # 0.19.0 (J11) : ouvrage mince (appontement, jetée étroite d'OpenStreetMap, contour élargi d'une ligne) :
            # épaisseur derrière la face = demi-largeur moyenne 2·aire/périmètre au lieu de la demi-boîte, et normale
            # vers l'extérieur du contour (point d'essai hors du polygone) au lieu de l'éloignement du centre. Un
            # ouvrage trapu (duc-d'Albe) garde la règle d'avant. 0.25.0 : seuil 0,85 au lieu de 0,5 : un rectangle de 170 × 27 m
            # posé en biais gardait une demi-boîte de 41,5 m, et la zone de sa face opposée débordait de 14 m côté eau (carré
            # ou disque droit : rapport 1).
            mince = 2.0 * _aire_contour(contour) / max(_perimetre(contour), 1e-9)
            est_mince = mince < SEUIL_MINCE * demi_cote
            if est_mince:
                demi_cote = mince
            for a, b in _segments(ouvrage.points, True):
                milieu = (0.5 * (a[0] + b[0]), 0.5 * (a[1] + b[1]))
                dehors = [nu for nu in _normales(a, b)
                          if not _dans_polygone((milieu[0] + 1e-3 * nu[0], milieu[1] + 1e-3 * nu[1]), contour)]
                if len(dehors) == 1:
                    nu = dehors[0]
                else:
                    nu = max(_normales(a, b), key=lambda nu: (milieu[0] + nu[0] - centre[0]) * nu[0]
                             + (milieu[1] + nu[1] - centre[1]) * nu[1])
                obstacles.append(Obstacle(OUVRAGE, ouvrage.nom, a, b, nu, 0.0, demi_cote, None, 0.0, 0.0,
                                          FROTTEMENT_OUVRAGE, AMORTISSEMENT_OUVRAGE, _boite_segment(a, b, demi_cote),
                                          tuple(contour) if du_monde else ()))
            if du_monde:
                obstacles += [_rond(ouvrage.nom, angle, RAYON_ANGLE, demi_cote) for angle in _angles_saillants(contour)]
        elif len(ouvrage.points) == 1:           # duc-d'Albe ou pieu du monde : un point, `largeur` = diamètre
            obstacles.append(_rond(ouvrage.nom, _point(ouvrage.points[0]), 0.5 * float(ouvrage.largeur)))
        elif ouvrage.genre == GENRE_MUR:         # mur du monde que la grille ne porte pas : de l'eau des deux côtés
            demi, pas = 0.5 * float(ouvrage.largeur), float(zone.bathymetrie.pas)
            for a, b in _segments(ouvrage.points, False):
                if not any(zone.a_terre(0.5 * (a[0] + b[0]) + d * nu[0], 0.5 * (a[1] + b[1]) + d * nu[1])
                           for nu in _normales(a, b) for d in (EPAISSEUR_TEST, 0.5 * pas, pas)):
                    obstacles += [*_deux_faces(ouvrage.nom, a, b, demi), _rond(ouvrage.nom, a, demi),
                                  _rond(ouvrage.nom, b, demi)]
        else:
            segments = _segments(ouvrage.points, False)
            choix = [[nu for nu in _normales(a, b)
                      if zone.a_terre(milieu[0] - nu[0] * EPAISSEUR_TEST, milieu[1] - nu[1] * EPAISSEUR_TEST)
                      and not zone.a_terre(milieu[0] + nu[0] * EPAISSEUR_TEST, milieu[1] + nu[1] * EPAISSEUR_TEST)]
                     for a, b in segments for milieu in [(0.5 * (a[0] + b[0]), 0.5 * (a[1] + b[1]))]]
            votes = _votes_polyligne(zone, segments) if any(len(c) != 1 for c in choix) else None
            demi = 0.5 * float(ouvrage.largeur) if du_monde else 0.0       # passerelle ou ponton : largeur de part et d'autre
            if demi > 0.0:
                obstacles += [_rond(ouvrage.nom, _point(p), demi) for p in ouvrage.points]
            # Zone du monde : terre assurée derrière la face sur le pas de la grille (celui du vote), pas sur les 50 m
            # du terre-plein de la zone d'essai, qui atteignaient l'eau navigable derrière les quais étroits.
            profondeur = PROFONDEUR_QUAI if getattr(zone, "cote_terre", None) is None else float(zone.bathymetrie.pas)
            for k, ((a, b), choisies) in enumerate(zip(segments, choix)):
                if len(choisies) == 1:
                    nu = choisies[0]
                elif demi > 0.0 and not votes[k]:          # eau des deux côtés : une face de chaque côté de l'axe
                    obstacles += _deux_faces(ouvrage.nom, a, b, demi)
                    continue
                elif votes is None:
                    raise ValueError(f"ouvrage « {ouvrage.nom} » : face sans terre d'un seul côté (normale vers l'eau "
                                     "indéterminée)")
                elif (vote := votes[k] or sum(votes)) == 0:
                    ecartes.append(f"« {ouvrage.nom} » ({a[1]:.1f}, {a[0]:.1f}) → ({b[1]:.1f}, {b[0]:.1f})")
                    continue
                else:
                    nu = _normales(a, b)[0 if vote > 0 else 1]
                obstacles.append(Obstacle(OUVRAGE, ouvrage.nom, a, b, nu, 0.0, profondeur, None, 0.0, 0.0,
                                          FROTTEMENT_OUVRAGE, AMORTISSEMENT_OUVRAGE, _boite_segment(a, b, profondeur)))
    if ecartes:
        journal(f"contacts : {len(ecartes)} face(s) de quai sans côté terre décidé, écartée(s) (x, y du plan) : "
                + " ; ".join(ecartes))
    for balise in getattr(zone, "balises", ()):
        if balise.genre == "bateau_feu":     # shortcut: coque de 40 m sans contact, à reprendre au jalon Amarrage (J15)
            continue
        centre = (float(balise.n), float(balise.e))
        if zone.a_terre(*centre):            # tourelle bâtie sur une roche : la roche fait l'échouage
            continue
        obstacles.append(Obstacle(BOUEE, balise.nom, centre, rayon=RAYON_BOUEE,
                                  boite=(centre[0] - RAYON_BOUEE, centre[0] + RAYON_BOUEE,
                                         centre[1] - RAYON_BOUEE, centre[1] + RAYON_BOUEE)))
    return tuple(obstacles)


# ESTIME : ordre de grandeur de l'épaisseur d'une porte busquée en acier (bordé amont et aval sur ossature, environ
# 1 m) ; écart connu tant que Monde ne livre pas la clé `epaisseur` de plans_eau.json.
EPAISSEUR_PORTE = 1.0                # m


def obstacles_porte(porte: Any) -> tuple[Obstacle, ...]:
    """Porte d'écluse fermée (§ 5.8, `maree_monde.Porte`) : deux faces d'ouvrage nu (raideur de pénalité tirée de la
    masse, comme un quai nu), son segment décalé de ±e/2 le long de chacune de ses normales, normales opposées
    (`_deux_faces`) ; e = `porte.epaisseur`, EPAISSEUR_PORTE à défaut."""
    e = EPAISSEUR_PORTE if porte.epaisseur is None else float(porte.epaisseur)
    a, b = (tuple(map(float, p)) for p in porte.segment)
    if a == b:
        return ()
    return tuple(_deux_faces(porte.nom or porte.id, a, b, 0.5 * e))


CELLULE_INDEX = 500.0                # m : maille de l'index des obstacles


class IndexObstacles:
    """Obstacles rangés par maille de CELLULE_INDEX m (recherche des obstacles proches sans parcourir toute la zone ;
    l'ordre de la zone est gardé dans chaque réponse)."""

    def __init__(self, obstacles: Sequence[Obstacle]) -> None:
        self.obstacles = tuple(obstacles)
        self.mailles: dict[tuple[int, int], tuple[int, ...]] = {}
        mailles: dict[tuple[int, int], list[int]] = {}
        for indice, o in enumerate(self.obstacles):
            for i in range(math.floor(o.boite[0] / CELLULE_INDEX), math.floor(o.boite[1] / CELLULE_INDEX) + 1):
                for j in range(math.floor(o.boite[2] / CELLULE_INDEX), math.floor(o.boite[3] / CELLULE_INDEX) + 1):
                    mailles.setdefault((i, j), []).append(indice)
        self.mailles = {cle: tuple(valeur) for cle, valeur in mailles.items()}

    def __bool__(self) -> bool:
        return bool(self.obstacles)

    def proches(self, n: float, e: float, rayon: float) -> tuple[Obstacle, ...]:
        """Obstacles dont la boîte est à moins de `rayon` du point (n, e), dans l'ordre de la zone."""
        if not self.obstacles or not (math.isfinite(n) and math.isfinite(e) and abs(n) < 1e9 and abs(e) < 1e9):
            return ()
        indices: set[int] = set()
        for i in range(math.floor((n - rayon) / CELLULE_INDEX), math.floor((n + rayon) / CELLULE_INDEX) + 1):
            for j in range(math.floor((e - rayon) / CELLULE_INDEX), math.floor((e + rayon) / CELLULE_INDEX) + 1):
                indices.update(self.mailles.get((i, j), ()))
        if not indices:
            return ()
        return tuple(o for o in (self.obstacles[k] for k in sorted(indices))
                     if o.boite[0] - rayon <= n <= o.boite[1] + rayon and o.boite[2] - rayon <= e <= o.boite[3] + rayon)


# --- Module de forces « contacts » ---------------------------------------------------------------------------------
class ModuleContacts(ModuleBase):
    """Réactions des défenses et des ouvrages proches (voir l'en-tête) ; publie ctx["contacts"]."""

    nom = "contacts"
    variables = ()
    a_des_discrets = False

    def __init__(self, contour: tuple[tuple[float, float], ...], masse: float) -> None:
        if not masse > 0.0:
            raise ValueError("contacts : masse du navire > 0 attendue")
        self.contour = tuple(contour)
        self.masse = float(masse)

    def efforts(self, etat: EtatNavire, env: EnvironnementLocal, cmd: Commandes, ctx: Contexte) -> Efforts:
        obstacles = getattr(env, "obstacles", ())
        if not obstacles:
            return EFFORTS_NEUTRES
        n0, e0, psi = float(etat.eta[0]), float(etat.eta[1]), float(etat.eta[5])
        if not (math.isfinite(n0) and math.isfinite(e0) and math.isfinite(psi)):
            return EFFORTS_NEUTRES
        points = points_plan(self.contour, n0, e0, psi)
        c, s = math.cos(psi), math.sin(psi)
        X = Y = N = 0.0
        publies = []
        for obstacle in obstacles_atteints(points, obstacles):
            if obstacle.genre == BOUEE:
                continue
            obstacle, delta, point = contact_ouvrage(points, obstacle)
            if point is None:
                continue
            k = raideur(obstacle, self.masse)
            amortissement = 2.0 * obstacle.amortissement * math.sqrt(k * self.masse)
            vn, ve = vitesse_point(etat, point)
            nu = obstacle.normale
            vitesse_ecrasement = -(vn * nu[0] + ve * nu[1])
            F_n = max(0.0, k * delta + amortissement * vitesse_ecrasement)
            longueur = math.hypot(obstacle.b[0] - obstacle.a[0], obstacle.b[1] - obstacle.a[1])
            t = ((obstacle.b[0] - obstacle.a[0]) / longueur, (obstacle.b[1] - obstacle.a[1]) / longueur)
            v_t = vn * t[0] + ve * t[1]
            F_t = -obstacle.frottement * F_n * math.tanh(v_t / V_FROTTEMENT)
            F_nord = F_n * nu[0] + F_t * t[0]
            F_est = F_n * nu[1] + F_t * t[1]
            # Repère navire : X = F·x̂, Y = F·ŷ ; bras de levier (x, y) du point de contact.
            Xp = F_nord * c + F_est * s
            Yp = -F_nord * s + F_est * c
            dn, de = point[0] - n0, point[1] - e0
            x, y = dn * c + de * s, -dn * s + de * c
            X += Xp
            Y += Yp
            N += x * Yp - y * Xp
            publies.append({"nom": obstacle.nom, "genre": obstacle.genre, "delta": delta, "F_n": F_n})
        if not publies:
            return EFFORTS_NEUTRES
        ctx["contacts"] = publies
        return Efforts(X, Y, 0.0, 0.0, 0.0, N)


def creer(donnees: dict) -> ModuleContacts | None:
    """Module contacts d'un navire.toml lu : contour de la coque et masse (ρ·∇)."""
    dimensions, masse = donnees.get("dimensions"), donnees.get("masse")
    if not dimensions or not masse:
        return None
    return ModuleContacts(contour_coque(donnees),
                          float(masse["masse_volumique_eau"]) * float(dimensions["deplacement_volume"]))

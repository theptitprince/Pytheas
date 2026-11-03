# ETDEL © 2026 — décor 3D (J11c) : amers construits par l'atelier (phares, clochers, cheminées, torchères, éoliennes,
# pylônes, réservoirs, ponts haubanés et suspendus) d'après la BD TOPO et des descriptions publiées
"""Amers du décor 3D, construits en primitives simples (cylindres, cônes, poutres) et assemblés par matériau.

Positions et hauteurs : BD TOPO de l'IGN (Licence Ouverte 2.0) — `construction_ponctuelle` (nature Phare, Clocher,
Cheminée, Torchère, Antenne, Éolienne, Autre construction élevée / Pylône de pont…, champ `hauteur`), `reservoir`
(emprise et hauteur), `pylone` (hauteur) ; côté anglais, OpenStreetMap (`man_made=lighthouse|tower|chimney|crane|
mast`, `power=tower`, `height`). Les formes (galerie et lanterne d'un phare, flèche d'un clocher, pales d'une éolienne,
haubans, câbles porteurs et suspentes) sont des choix de rendu (ESTIME) aux proportions des descriptions publiées
citées dans AMERS_DECRITS ; aucune position n'est saisie à la main.

Feux d'obstacle : nœud vide nommé `feu_obstacle_<portée m>` au sommet des constructions d'au moins HAUTEUR_FEU_OBSTACLE
(ESTIME : ordre de grandeur des obstacles balisés de l'arrêté du 23 avril 2018 relatif au balisage des obstacles à la
navigation aérienne) ; le poste les allume la nuit (feu rouge fixe).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

HAUTEUR_FEU_OBSTACLE = 80.0      # m (ESTIME, voir l'en-tête)
PORTEE_FEU_OBSTACLE = 12000.0    # m, portée d'affichage du point lumineux (choix de rendu)

# Couleurs des matériaux des amers (linéaires, choix de rendu) ; le poste les dessine avec le matériau du décor.
COULEURS_AMERS = {
    "amer_blanc": (0.85, 0.85, 0.83),
    "amer_noir": (0.05, 0.05, 0.05),
    "amer_rouge": (0.62, 0.06, 0.04),
    "amer_vert": (0.05, 0.35, 0.15),
    "amer_beton": (0.58, 0.57, 0.53),
    "amer_acier": (0.36, 0.38, 0.40),
    "amer_ardoise": (0.16, 0.18, 0.21),
    "amer_brique": (0.45, 0.20, 0.12),
    "amer_reservoir": (0.80, 0.80, 0.77),
    "amer_cable": (0.25, 0.26, 0.27),
    "amer_lanterne": (0.30, 0.34, 0.33),
}

# Descriptions publiées des amers remarquables nommés (formes et couleurs) ; position et hauteur viennent toujours de
# la BD TOPO ou d'OSM. Clé : texte cherché dans le toponyme (BD TOPO) ou le nom (OSM), en minuscules.
AMERS_DECRITS = {
    "phare de calais": {"genre": "phare", "fut": "rond", "couleur": "amer_blanc", "lanterne": "amer_noir",
                        "hauteur": 59.0,
                        "source": "Wikipédia, « Phare de Calais » (consulté le 03/11/2026) : 59 m, brique, 1848, fût "
                                  "blanc, dessous de la lanterne noir ; forme du fût non publiée : rond, ESTIME"},
    "risban": {"genre": "phare", "fut": "rond", "couleur": "amer_blanc", "lanterne": "amer_noir",
                           "hauteur": 63.0,
                           "source": "Wikipédia, « Phare de Dunkerque » (phare du Risban dans la BD TOPO) : 63 m (tour de 55 m), tour cylindrique de "
                                     "3,90 m de diamètre, brique enduite, fût blanc et noir, double couronne noire, 1843"},
    "gris-nez": {"genre": "phare", "fut": "rond", "couleur": "amer_blanc", "lanterne": "amer_noir", "hauteur": 31.0,
                 "source": "Wikipédia, « Phare du cap Gris-Nez » : 31 m, 1957 ; forme et couleurs non publiées : "
                           "ESTIME"},
    "antifer": {"genre": "phare", "fut": "octogonal", "couleur": "amer_blanc", "lanterne": "amer_noir",
                "hauteur": 37.9,
                "source": "Wikipédia, « Phare d'Antifer » : 37,90 m, tour octogonale à faces incurvées, 1949-1955 ; "
                          "couleurs non publiées : ESTIME"},
    "hève": {"genre": "phare", "fut": "rond", "couleur": "amer_blanc", "lanterne": "amer_noir", "hauteur": 32.0,
             "source": "Wikipédia, « Phare de la Hève » : 32 m, 1951 ; forme et couleurs non publiées : ESTIME"},
    "fatouville": {"genre": "phare", "fut": "rond", "couleur": "amer_blanc", "lanterne": "amer_noir",
                   "hauteur": 32.0,
                   "source": "Wikipédia, « Phare de Fatouville » : 32 m, 1850, désaffecté en 1907 ; forme et couleurs "
                             "non publiées : ESTIME"},
}


@dataclass
class Assemblage:
    """Primitives par matériau : {matériau: [(positions, normales, triangles)]} ; nœuds de feux d'obstacle."""
    morceaux: dict[str, list] = field(default_factory=dict)
    feux: list[tuple[str, np.ndarray]] = field(default_factory=list)
    hauts: list[tuple[np.ndarray, float]] = field(default_factory=list)   # (position du pied, hauteur) des grands

    def ajouter(self, materiau: str, pos: np.ndarray, nor: np.ndarray, tri: np.ndarray) -> None:
        self.morceaux.setdefault(materiau, []).append((pos, nor, tri))

    def fusion(self) -> dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]]:
        resultat = {}
        for mat, liste in self.morceaux.items():
            base = 0
            P, N, T = [], [], []
            for pos, nor, tri in liste:
                P.append(pos)
                N.append(nor)
                T.append(tri + base)
                base += len(pos)
            resultat[mat] = (np.concatenate(P), np.concatenate(N), np.concatenate(T))
        return resultat

    def etendre(self, autre: "Assemblage", decalage=(0.0, 0.0, 0.0)) -> None:
        d = np.asarray(decalage, dtype=float)
        for mat, liste in autre.morceaux.items():
            for pos, nor, tri in liste:
                self.ajouter(mat, pos + d, nor, tri)
        self.feux += [(nom, p + d) for nom, p in autre.feux]

    # --- Primitives ---
    def cylindre(self, centre, r_bas: float, r_haut: float, bas: float, haut: float, materiau: str, segments: int = 12,
                 dessus: bool = True, phase: float = 0.0) -> None:
        cx, cz = float(centre[0]), float(centre[1])
        a = phase + np.arange(segments) * 2.0 * math.pi / segments
        ca, sa = np.cos(a), np.sin(a)
        pente = (r_bas - r_haut) / max(haut - bas, 1e-6)
        nl = np.column_stack([ca, np.full(segments, pente), sa])
        nl /= np.linalg.norm(nl, axis=1, keepdims=True)
        bas_p = np.column_stack([cx + r_bas * ca, np.full(segments, bas), cz + r_bas * sa])
        haut_p = np.column_stack([cx + r_haut * ca, np.full(segments, haut), cz + r_haut * sa])
        # Faces plates par segment (lisibles de loin) : 4 sommets par face.
        b = np.roll(np.arange(segments), -1)
        idx = np.arange(segments)
        P = np.concatenate([bas_p[idx], bas_p[b], haut_p[b], haut_p[idx]])
        milieu = a + math.pi / segments
        nf = np.column_stack([np.cos(milieu), np.full(segments, pente), np.sin(milieu)])
        nf /= np.linalg.norm(nf, axis=1, keepdims=True)
        N = np.concatenate([nf, nf, nf, nf])
        s = segments
        T = np.concatenate([np.column_stack([idx, idx + 3 * s, idx + 2 * s]),
                            np.column_stack([idx, idx + 2 * s, idx + s])])
        self._ajouter_oriente(materiau, P, N, T)
        if dessus and r_haut > 0.01:
            centre_h = np.array([[cx, haut, cz]])
            P2 = np.concatenate([centre_h, haut_p])
            T2 = np.column_stack([np.zeros(s, dtype=np.int64), 1 + b, 1 + idx])
            self._ajouter_oriente(materiau, P2, np.tile([0.0, 1.0, 0.0], (len(P2), 1)), T2)

    def boite(self, centre, sx: float, sz: float, bas: float, haut: float, materiau: str, angle: float = 0.0) -> None:
        """Pavé vertical de côtés sx (selon X tourné de `angle` autour de Y) et sz."""
        c, s = math.cos(angle), math.sin(angle)
        ux = np.array([c, 0.0, -s]) * 0.5 * sx
        uz = np.array([s, 0.0, c]) * 0.5 * sz
        o = np.array([float(centre[0]), 0.0, float(centre[1])])
        coins = [o - ux - uz, o + ux - uz, o + ux + uz, o - ux + uz]
        self._pave(coins, bas, haut, materiau)

    def poutre(self, a, b, largeur: float, hauteur: float, materiau: str, recouvrement: float = 0.0) -> None:
        """Poutre de section largeur × hauteur (largeur horizontale) de a à b (centres de section)."""
        a = np.asarray(a, dtype=float)
        b = np.asarray(b, dtype=float)
        d = b - a
        longueur = np.linalg.norm(d)
        if longueur < 1e-6:
            return
        d /= longueur
        a = a - d * recouvrement
        b = b + d * recouvrement
        lateral = np.cross(d, [0.0, 1.0, 0.0])
        if np.linalg.norm(lateral) < 1e-6:
            lateral = np.array([1.0, 0.0, 0.0])
        lateral /= np.linalg.norm(lateral)
        haut = np.cross(lateral, d)
        haut /= np.linalg.norm(haut)
        if haut[1] < 0:
            haut = -haut
        l = lateral * 0.5 * largeur
        h = haut * 0.5 * hauteur
        sommets = [a - l - h, a + l - h, a + l + h, a - l + h, b - l - h, b + l - h, b + l + h, b - l + h]
        faces = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (0, 3, 2, 1), (4, 5, 6, 7)]
        self._faces(sommets, faces, materiau, centre=0.5 * (a + b))

    def cone(self, centre, rayon: float, bas: float, haut: float, materiau: str, segments: int = 8) -> None:
        self.cylindre(centre, rayon, 0.0, bas, haut, materiau, segments, dessus=False)

    def feu_obstacle(self, position) -> None:
        self.feux.append((f"feu_obstacle_{int(PORTEE_FEU_OBSTACLE)}", np.asarray(position, dtype=float)))

    def _pave(self, coins_bas, bas: float, haut: float, materiau: str) -> None:
        s = [c + np.array([0.0, bas, 0.0]) for c in coins_bas] + [c + np.array([0.0, haut, 0.0]) for c in coins_bas]
        faces = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]
        self._faces(s, faces, materiau, centre=np.mean(s, axis=0))

    def _faces(self, sommets, faces, materiau: str, centre) -> None:
        P, N, T = [], [], []
        for f in faces:
            q = [np.asarray(sommets[k], dtype=float) for k in f]
            n = np.cross(q[1] - q[0], q[2] - q[0])
            if np.linalg.norm(n) < 1e-12:
                continue
            n /= np.linalg.norm(n)
            if np.dot(n, np.mean(q, axis=0) - centre) < 0:
                n = -n
            base = len(P)
            P += q
            N += [n] * 4
            T += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
        if P:
            self._ajouter_oriente(materiau, np.array(P), np.array(N), np.array(T, dtype=np.int64))

    def _ajouter_oriente(self, materiau: str, P, N, T) -> None:
        T = np.asarray(T, dtype=np.int64).copy()
        a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
        inverser = np.einsum("ij,ij->i", np.cross(b - a, c - a), N[T[:, 0]]) < 0
        T[inverser] = T[inverser][:, [0, 2, 1]]
        self.ajouter(materiau, P, N, T)


# --- Amers ponctuels ------------------------------------------------------------------------------------------------
def description(nom: str) -> dict | None:
    bas = (nom or "").lower()
    for cle, d in AMERS_DECRITS.items():
        if cle in bas:
            return d
    return None


def phare(asm: Assemblage, centre, sol: float, hauteur: float, nom: str = "", rayon: float | None = None) -> None:
    """Phare : fût (rond, octogonal ou carré selon la description publiée, blanc par défaut), galerie, lanterne vitrée
    sombre, dôme ; proportions ESTIME (rayon ~ hauteur / 12, lanterne de 4 m)."""
    d = description(nom) or {"fut": "rond", "couleur": "amer_blanc", "lanterne": "amer_noir"}
    r = rayon or max(2.0, hauteur / 12.0)
    lanterne = min(4.0, 0.15 * hauteur)
    fut = hauteur - lanterne - 1.0
    segments = {"rond": 16, "octogonal": 8, "carre": 4}[d["fut"]]
    phase = math.pi / segments if d["fut"] == "carre" else 0.0
    asm.cylindre(centre, r, r * 0.8, sol - 2.0, sol + fut, d["couleur"], segments, phase=phase)
    asm.cylindre(centre, r * 0.8 + 0.8, r * 0.8 + 0.8, sol + fut, sol + fut + 0.5, "amer_noir", 16)
    asm.cylindre(centre, r * 0.45, r * 0.45, sol + fut + 0.5, sol + fut + 0.5 + lanterne * 0.75, "amer_lanterne", 12)
    asm.cone(centre, r * 0.5, sol + fut + 0.5 + lanterne * 0.75, sol + hauteur, d["lanterne"], 12)


def clocher(asm: Assemblage, centre, sol: float, hauteur: float, cote: float = 7.0) -> None:
    """Clocher : tour carrée de pierre aux deux tiers, flèche d'ardoise (choix de rendu, ESTIME)."""
    tour = hauteur * 0.62
    asm.boite(centre, cote, cote, sol - 2.0, sol + tour, "amer_beton")
    asm.cylindre(centre, cote * 0.62, 0.0, sol + tour, sol + hauteur, "amer_ardoise", 8, dessus=False,
                 phase=math.pi / 8)


def cheminee(asm: Assemblage, centre, sol: float, hauteur: float, torchere: bool = False) -> None:
    """Cheminée industrielle (fût conique de béton, rayures rouges et blanches au-delà de 60 m : balisage diurne des
    obstacles) ou torchère (fût d'acier fin) ; feu d'obstacle au sommet des plus hautes."""
    if torchere:
        r = max(0.8, hauteur / 60.0)
        asm.cylindre(centre, r, r * 0.7, sol - 1.0, sol + hauteur, "amer_acier", 8)
        asm.cylindre(centre, r * 1.6, r * 1.6, sol + hauteur - 1.5, sol + hauteur, "amer_noir", 8)
    else:
        r = max(1.5, hauteur / 25.0)
        if hauteur >= 60.0:
            bandes = 7
            for k in range(bandes):
                b = sol + hauteur * (0.55 + 0.45 * k / bandes)
                h = sol + hauteur * (0.55 + 0.45 * (k + 1) / bandes)
                rb = r - (r * 0.4) * (b - sol) / hauteur
                rh = r - (r * 0.4) * (h - sol) / hauteur
                asm.cylindre(centre, rb, rh, b, h, "amer_rouge" if k % 2 == 0 else "amer_blanc", 12)
            asm.cylindre(centre, r, r - r * 0.4 * 0.55, sol - 2.0, sol + hauteur * 0.55, "amer_beton", 12, dessus=False)
        else:
            asm.cylindre(centre, r, r * 0.6, sol - 2.0, sol + hauteur, "amer_beton", 12)
    if hauteur >= HAUTEUR_FEU_OBSTACLE:
        asm.feu_obstacle([centre[0], sol + hauteur + 0.5, centre[1]])


def mat(asm: Assemblage, centre, sol: float, hauteur: float) -> None:
    """Antenne : mât en treillis rendu par un fût fin effilé (ESTIME)."""
    asm.cylindre(centre, max(0.6, hauteur / 70.0), 0.25, sol - 1.0, sol + hauteur, "amer_acier", 4,
                 phase=math.pi / 4)
    if hauteur >= HAUTEUR_FEU_OBSTACLE:
        asm.feu_obstacle([centre[0], sol + hauteur + 0.5, centre[1]])


def eolienne(asm: Assemblage, centre, sol: float, hauteur: float, azimut: float = 0.0) -> None:
    """Éolienne tripale : mât conique blanc de hauteur publiée (BD TOPO : hauteur du mât), nacelle, trois pales de
    0,42 × hauteur (proportions des machines de 2 à 3 MW, ESTIME), figées."""
    r = max(1.2, hauteur / 40.0)
    asm.cylindre(centre, r, r * 0.55, sol - 1.0, sol + hauteur, "amer_blanc", 12)
    c, s = math.cos(azimut), math.sin(azimut)
    cx, cz = float(centre[0]), float(centre[1])
    nacelle_a = np.array([cx - 4.0 * s, sol + hauteur + 1.5, cz + 4.0 * c])
    nacelle_b = np.array([cx + 6.0 * s, sol + hauteur + 1.5, cz - 6.0 * c])
    asm.poutre(nacelle_a, nacelle_b, 3.5, 3.5, "amer_blanc")
    moyeu = np.array([cx - 4.5 * s, sol + hauteur + 1.5, cz + 4.5 * c])
    pale = 0.42 * hauteur
    axe_lat = np.array([c, 0.0, s])
    for k in range(3):
        angle = math.radians(90.0 + 120.0 * k)
        direction = axe_lat * math.cos(angle) + np.array([0.0, 1.0, 0.0]) * math.sin(angle)
        asm.poutre(moyeu, moyeu + direction * pale, 2.2, 0.5, "amer_blanc")
    asm.feu_obstacle([cx, sol + hauteur + 3.5, cz])


def pylone_electrique(asm: Assemblage, centre, sol: float, hauteur: float) -> None:
    """Pylône à treillis : tronc de pyramide fin, consoles (ESTIME : base ~ hauteur / 7)."""
    base = max(4.0, hauteur / 7.0)
    asm.cylindre(centre, base * 0.7, 0.6, sol - 1.0, sol + hauteur, "amer_acier", 4, dessus=False,
                 phase=math.pi / 4)
    for k, f in enumerate((0.72, 0.86)):
        asm.boite(centre, hauteur * 0.32 / (1 + k * 0.3), 1.0, sol + hauteur * f, sol + hauteur * f + 1.2, "amer_acier")
    if hauteur >= HAUTEUR_FEU_OBSTACLE:
        asm.feu_obstacle([centre[0], sol + hauteur + 0.5, centre[1]])


# --- Ponts à pylônes ------------------------------------------------------------------------------------------------
def pont_haubane(asm: Assemblage, pylones: list[np.ndarray], hauteurs: list[float], sols: list[float],
                 tablier_y: float, axe: np.ndarray, largeur: float, portee: float) -> None:
    """Pont à haubans à pylônes en Y renversé (pont de Normandie : « deux pylônes en forme de Y renversé » ; portée
    principale entre pylônes et longueur des travées de rive d'après la BD TOPO ; nappes de haubans en éventail
    tous les 20 m, ESTIME). `pylones` : positions (X, Z) ; `axe` : direction horizontale unitaire (X, Z) du tablier."""
    lateral = np.array([-axe[1], axe[0]])
    for (x, z), h, sol in zip(pylones, hauteurs, sols):
        sommet = sol + h
        jonction = tablier_y + 0.45 * (sommet - tablier_y)
        ecart = 0.5 * largeur + 4.0
        for cote in (-1.0, 1.0):
            pied = np.array([x + lateral[0] * ecart * 1.4 * cote, sol - 2.0, z + lateral[1] * ecart * 1.4 * cote])
            haut = np.array([x, jonction, z])
            asm.poutre(pied, haut, 6.0, 8.0, "amer_beton", recouvrement=1.0)
        asm.poutre(np.array([x, jonction - 2.0, z]), np.array([x, sommet, z]), 6.0, 9.0, "amer_beton")
        asm.poutre(np.array([x - lateral[0] * ecart, tablier_y - 3.0, z - lateral[1] * ecart]),
                   np.array([x + lateral[0] * ecart, tablier_y - 3.0, z + lateral[1] * ecart]), 4.0, 4.0, "amer_beton")
        asm.feu_obstacle([x, sommet + 0.5, z])
        # Haubans : du haut du pylône (ancrages entre 70 et 97 % de la hauteur) au tablier, des deux côtés.
        n = max(4, int(0.5 * portee / 20.0))
        for sens in (-1.0, 1.0):
            for k in range(1, n + 1):
                d = k * 0.5 * portee / (n + 0.5)
                ancrage = tablier_y + (0.70 + 0.27 * k / n) * (sommet - tablier_y)
                for bord in (-1.0, 1.0):
                    pied = np.array([x + axe[0] * d * sens + lateral[0] * bord * 0.5 * largeur, tablier_y + 0.5,
                                     z + axe[1] * d * sens + lateral[1] * bord * 0.5 * largeur])
                    asm.poutre(np.array([x, ancrage, z]), pied, 0.35, 0.35, "amer_cable")


def pont_suspendu(asm: Assemblage, tours: list[tuple[np.ndarray, np.ndarray]], hauteurs: list[float],
                  sols: list[float], tablier_y: float, axe: np.ndarray, ancrages: tuple[float, float]) -> None:
    """Pont suspendu à deux tours en portique (pont de Tancarville : tours de béton à deux montants et entretoises,
    deux câbles porteurs, suspentes ; positions des montants et hauteurs d'après la BD TOPO ; suspentes tous les
    12 m, flèche du câble jusqu'à 3 m au-dessus du tablier à mi-portée, ESTIME). `tours` : (montant 1, montant 2) en
    (X, Z) ; `ancrages` : abscisses le long de `axe`, depuis la première tour, des extrémités des câbles."""
    sommets = []
    for (m1, m2), h, sol in zip(tours, hauteurs, sols):
        sommet = sol + h
        for m in (m1, m2):
            asm.poutre(np.array([m[0], sol - 2.0, m[1]]), np.array([m[0], sommet, m[1]]), 6.0, 5.0, "amer_beton")
        for f in (0.0, 0.55, 1.0):
            y = tablier_y - 4.0 + f * (sommet - tablier_y)
            asm.poutre(np.array([m1[0], y, m1[1]]), np.array([m2[0], y, m2[1]]), 4.0, 4.0, "amer_beton")
        sommets.append((m1, m2, sommet))
        asm.feu_obstacle([0.5 * (m1[0] + m2[0]), sommet + 0.5, 0.5 * (m1[1] + m2[1])])
    if len(sommets) != 2:
        return
    (a1, a2, ya), (b1, b2, yb) = sommets
    for c_a, c_b in ((a1, b1), (a2, b2)):
        portee = float(np.hypot(c_b[0] - c_a[0], c_b[1] - c_a[1]))
        u = (c_b - c_a) / max(portee, 1e-6)
        points = []
        n = max(8, int(portee / 12.0))
        for k in range(n + 1):
            t = k / n
            base = c_a + u * portee * t
            y_lin = ya + (yb - ya) * t
            fleche = (0.5 * (ya + yb) - (tablier_y + 3.0)) * 4.0 * t * (1.0 - t)
            points.append(np.array([base[0], y_lin - fleche, base[1]]))
        for p0, p1 in zip(points[:-1], points[1:]):
            asm.poutre(p0, p1, 0.8, 0.8, "amer_cable", recouvrement=0.2)
        for p in points[1:-1]:
            asm.poutre(np.array([p[0], tablier_y, p[2]]), p, 0.15, 0.15, "amer_cable")
        # Travées de rive : de chaque tour à l'ancrage, en ligne droite (câble tendu).
        for depart, y, signe, longueur in ((c_a, ya, -1.0, ancrages[0]), (c_b, yb, 1.0, ancrages[1])):
            fin = depart + u * signe * abs(longueur)
            asm.poutre(np.array([depart[0], y, depart[1]]), np.array([fin[0], tablier_y + 1.0, fin[1]]), 0.8, 0.8,
                       "amer_cable")

# ETDEL © 2026 — bathymétrie paramétrique d'une zone : fond, plateaux, talus côtier, chenaux dragués (J5, § 7.5)
"""Bathymétrie d'une zone, décrite par des paramètres dans la section [bathymetrie] de zone.toml (format dans
`pytheas.commun.bibliotheque`), entièrement synthétique pour la zone d'essai (§ 7.5).

Cotes au zéro hydrographique (§ 4.7), en mètres, positives vers le bas : hauteur d'eau = sonde + hauteur de marée ;
marée nulle en J5, la hauteur d'eau est donc la cote. Construction, dans le plan de calcul de la zone (n, e) :

1. fond naturel = min(fond, plateaux, talus côtier) :
   - fond : cote générale de la zone ;
   - plateau : ellipse (demi-axes a selon son axe, b en travers, orientation comme un cap grille), cote constante au
     sommet, puis talus linéaire jusqu'au fond sur la largeur `talus`, mesurée le long du rayon issu du centre
     (distance hors de l'ellipse = |p|·(1 − 1/ρ), ρ rayon normalisé : exacte sur ce rayon) ;
   - talus côtier : cote = pente_cotiere × distance à la terre la plus proche, nulle dans une terre ;
2. chenal dragué : rectangle (axe de `debut` à `fin`, largeur au plafond `largeur`), cote de dragage au plafond, talus
   de pente `pente_talus` (m/m) au-delà, selon la distance au rectangle ; la cote retenue est la plus profonde du fond
   naturel et du chenal (un chenal ne remblaie jamais).

Évaluation rapide et déterministe (numpy pur, aucun aléa) : le fond naturel est calculé une fois au chargement sur une
grille régulière de pas PAS_GRILLE m couvrant l'emprise, interpolé bilinéairement ; la distance à la terre est calculée
sur une grille de pas PAS_GRILLE_COTE puis rééchantillonnée (champ lisse) ; le chenal, à bords vifs, est évalué
analytiquement. Hors de l'emprise, la grille est tenue à sa valeur de bord. La grille publiée aux postes (message
« zone ») est l'échantillonnage du champ complet (chenaux compris) au pas `pas_grille_message`, cotes arrondies au
décimètre.
"""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass, field

import numpy as np

PAS_GRILLE = 50.0            # m : grille du fond naturel (talus de plateaux de 600 m au moins dans la zone d'essai)
PAS_GRILLE_COTE = 200.0      # m : grille de la distance à la terre (champ lisse, rééchantillonné à PAS_GRILLE)
DECIMALES_COTES = 1          # cotes publiées au décimètre
_BLOC = 4096                 # points traités à la fois (mémoire bornée)


@dataclass(frozen=True)
class Plateau:
    nom: str
    n: float
    e: float
    demi_axe: float           # m, selon l'orientation
    demi_largeur: float       # m, en travers
    orientation: float        # rad, cap grille de l'axe
    cote: float               # m au sommet
    talus: float              # m, largeur du talus jusqu'au fond


@dataclass(frozen=True)
class Chenal:
    nom: str
    n_debut: float
    e_debut: float
    n_fin: float
    e_fin: float
    largeur: float            # m, au plafond
    cote: float               # m, cote de dragage
    pente_talus: float        # m/m

    @property
    def longueur(self) -> float:
        return math.hypot(self.n_fin - self.n_debut, self.e_fin - self.e_debut)

    def contour(self) -> list[list[float]]:
        """Les quatre coins du plafond (n, e), dans l'ordre du tour."""
        L = self.longueur
        un, ue = (self.n_fin - self.n_debut) / L, (self.e_fin - self.e_debut) / L
        tn, te = -ue * 0.5 * self.largeur, un * 0.5 * self.largeur          # demi-largeur, vers la droite de l'axe
        return [[self.n_debut - tn, self.e_debut - te], [self.n_fin - tn, self.e_fin - te],
                [self.n_fin + tn, self.e_fin + te], [self.n_debut + tn, self.e_debut + te]]


def _plateau_cote(p: Plateau, fond: float, n: np.ndarray, e: np.ndarray) -> np.ndarray:
    dn, de = n - p.n, e - p.e
    c, s = math.cos(p.orientation), math.sin(p.orientation)
    x = dn * c + de * s                  # le long de l'axe
    y = -dn * s + de * c                 # en travers
    rho = np.sqrt((x / p.demi_axe) ** 2 + (y / p.demi_largeur) ** 2)
    rayon = np.hypot(x, y)
    with np.errstate(divide="ignore", invalid="ignore"):
        dehors = np.where(rho > 1.0, rayon * (1.0 - 1.0 / rho), 0.0)
    return p.cote + (fond - p.cote) * np.clip(dehors / p.talus, 0.0, 1.0)


def _distance_aux_terres(terres: tuple[np.ndarray, ...], n: np.ndarray, e: np.ndarray) -> np.ndarray:
    """Distance (m) de chaque point à la terre la plus proche, 0 dans une terre (règle pair-impair)."""
    distance = np.full(n.shape, np.inf)
    dedans = np.zeros(n.shape, dtype=bool)
    for points in terres:
        n1, e1 = points[:, 0], points[:, 1]
        n2, e2 = np.roll(n1, -1), np.roll(e1, -1)
        dn, de = n2 - n1, e2 - e1
        longueur2 = dn * dn + de * de
        for debut in range(0, n.size, _BLOC):
            pn, pe = n[debut:debut + _BLOC, None], e[debut:debut + _BLOC, None]
            t = np.clip(((pn - n1) * dn + (pe - e1) * de) / longueur2, 0.0, 1.0)
            d = np.hypot(pn - (n1 + t * dn), pe - (e1 + t * de)).min(axis=1)
            distance[debut:debut + _BLOC] = np.minimum(distance[debut:debut + _BLOC], d)
            coupes = (n1 > pn) != (n2 > pn)
            with np.errstate(divide="ignore", invalid="ignore"):
                e_croisement = e1 + (pn - n1) * (e2 - e1) / (n2 - n1)
            impair = (np.count_nonzero(coupes & (pe < e_croisement), axis=1) % 2).astype(bool)
            dedans[debut:debut + _BLOC] |= impair
    distance[dedans] = 0.0
    return distance


def _bilineaire(grille: np.ndarray, n0: float, e0: float, pas: float, n: np.ndarray, e: np.ndarray) -> np.ndarray:
    lignes, colonnes = grille.shape
    i = np.clip((n - n0) / pas, 0.0, lignes - 1.0)
    j = np.clip((e - e0) / pas, 0.0, colonnes - 1.0)
    i0 = np.minimum(np.floor(i).astype(int), lignes - 2)
    j0 = np.minimum(np.floor(j).astype(int), colonnes - 2)
    fi, fj = i - i0, j - j0
    return ((1.0 - fi) * ((1.0 - fj) * grille[i0, j0] + fj * grille[i0, j0 + 1])
            + fi * ((1.0 - fj) * grille[i0 + 1, j0] + fj * grille[i0 + 1, j0 + 1]))


def _bilineaire_eau(grille: np.ndarray, n0: float, e0: float, pas: float, n: np.ndarray, e: np.ndarray,
                    cote_terre: float) -> np.ndarray:
    """`_bilineaire`, sauf dans un carré qui mêle des mailles de terre (cote < `cote_terre`) et des mailles en eau :
    un point du côté de l'eau (valeur brute ≥ `cote_terre`) y prend le plus profond de la valeur brute et de
    l'interpolation sur les seules mailles en eau (poids bilinéaires renormalisés). Le mur d'un quai reste vertical au
    lieu de s'étaler en rampe sur une maille ; « à terre » ne change jamais (la cote ne fait que croître côté eau)."""
    brute = _bilineaire(grille, n0, e0, pas, n, e)
    lignes, colonnes = grille.shape
    i = np.clip((n - n0) / pas, 0.0, lignes - 1.0)
    j = np.clip((e - e0) / pas, 0.0, colonnes - 1.0)
    i0 = np.minimum(np.floor(i).astype(int), lignes - 2)
    j0 = np.minimum(np.floor(j).astype(int), colonnes - 2)
    fi, fj = i - i0, j - j0
    poids = somme = 0.0
    terre = False
    for coin, w in (((i0, j0), (1.0 - fi) * (1.0 - fj)), ((i0, j0 + 1), (1.0 - fi) * fj),
                    ((i0 + 1, j0), fi * (1.0 - fj)), ((i0 + 1, j0 + 1), fi * fj)):
        c = grille[coin].astype(float)          # comparé en float64, comme « à terre »
        eau = c >= cote_terre
        terre = terre | ~eau
        poids = poids + np.where(eau, w, 0.0)
        somme = somme + np.where(eau, w * c, 0.0)
    melange = terre & (brute >= cote_terre) & (poids > 0.0)
    eau_seule = somme / np.where(melange, poids, 1.0)
    return np.where(melange, np.maximum(eau_seule, brute), brute)


_CACHE_GRILLES: dict[str, np.ndarray] = {}


@dataclass(frozen=True, eq=False)
class Bathymetrie:
    """Champ de cotes d'une zone (voir l'en-tête) ; terres en (n, e) pour le talus côtier."""

    fond: float
    pente_cotiere: float
    plateaux: tuple[Plateau, ...]
    chenaux: tuple[Chenal, ...]
    terres: tuple[np.ndarray, ...] = field(repr=False)
    n_min: float
    n_max: float
    e_min: float
    e_max: float
    pas_grille_message: float
    isobathes: tuple[float, ...]
    _grille: np.ndarray = field(init=False, repr=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "plateaux", tuple(self.plateaux))
        object.__setattr__(self, "chenaux", tuple(self.chenaux))
        object.__setattr__(self, "terres", tuple(np.asarray(t, dtype=float) for t in self.terres))
        object.__setattr__(self, "isobathes", tuple(float(x) for x in self.isobathes))
        object.__setattr__(self, "_grille", self._grille_naturelle())

    # --- Construction de la grille du fond naturel ---------------------------------------------------
    def _axes(self, pas: float) -> tuple[np.ndarray, np.ndarray]:
        lignes = int(math.ceil((self.n_max - self.n_min) / pas)) + 1
        colonnes = int(math.ceil((self.e_max - self.e_min) / pas)) + 1
        return self.n_min + pas * np.arange(lignes), self.e_min + pas * np.arange(colonnes)

    def _cle(self) -> str:
        h = hashlib.sha256()
        h.update(repr((self.fond, self.pente_cotiere, self.plateaux, self.n_min, self.n_max, self.e_min,
                       self.e_max, PAS_GRILLE, PAS_GRILLE_COTE)).encode())
        for terre in self.terres:
            h.update(np.ascontiguousarray(terre).tobytes())
        return h.hexdigest()

    def _grille_naturelle(self) -> np.ndarray:
        cle = self._cle()
        if cle in _CACHE_GRILLES:
            return _CACHE_GRILLES[cle]
        axe_n, axe_e = self._axes(PAS_GRILLE)
        N, E = np.meshgrid(axe_n, axe_e, indexing="ij")
        cotes = np.full(N.shape, float(self.fond))
        for plateau in self.plateaux:
            cotes = np.minimum(cotes, _plateau_cote(plateau, self.fond, N, E))
        if self.terres and self.pente_cotiere > 0.0:
            cote_n, cote_e = self._axes(PAS_GRILLE_COTE)
            Nc, Ec = np.meshgrid(cote_n, cote_e, indexing="ij")
            distance = _distance_aux_terres(self.terres, Nc.ravel(), Ec.ravel()).reshape(Nc.shape)
            distance = _bilineaire(distance, self.n_min, self.e_min, PAS_GRILLE_COTE, N.ravel(), E.ravel())
            cotes = np.minimum(cotes, self.pente_cotiere * distance.reshape(N.shape))
        cotes.setflags(write=False)
        _CACHE_GRILLES[cle] = cotes
        return cotes

    # --- Évaluation ---------------------------------------------------------------------------------------
    def cotes(self, n, e) -> np.ndarray:
        """Cote (m, ZH, positive vers le bas) aux points (n, e) du plan (tableaux de même forme)."""
        n = np.asarray(n, dtype=float)
        e = np.asarray(e, dtype=float)
        cotes = _bilineaire(self._grille, self.n_min, self.e_min, PAS_GRILLE, n, e)
        for chenal in self.chenaux:
            cotes = np.maximum(cotes, self._cote_chenal(chenal, n, e))
        return cotes

    @staticmethod
    def _cote_chenal(c: Chenal, n: np.ndarray, e: np.ndarray) -> np.ndarray:
        L = c.longueur
        un, ue = (c.n_fin - c.n_debut) / L, (c.e_fin - c.e_debut) / L
        dn, de = n - c.n_debut, e - c.e_debut
        s = dn * un + de * ue
        t = -dn * ue + de * un
        hors_long = np.maximum(np.maximum(-s, s - L), 0.0)
        hors_large = np.maximum(np.abs(t) - 0.5 * c.largeur, 0.0)
        return c.cote - c.pente_talus * np.hypot(hors_long, hors_large)

    def cote(self, n: float, e: float) -> float:
        return float(self.cotes(np.array([n]), np.array([e]))[0])

    def cotes_carte(self, n, e) -> np.ndarray:
        """J11c : cotes montrées par la carte (un seul zéro hydrographique : les mêmes que `cotes`)."""
        return self.cotes(n, e)

    # --- Message aux postes -------------------------------------------------------------------------------
    def message(self) -> dict:
        """Partie « bathymetrie » du message « zone » : grille échantillonnée, chenaux, isobathes."""
        axe_n, axe_e = self._axes(self.pas_grille_message)
        N, E = np.meshgrid(axe_n, axe_e, indexing="ij")
        cotes = np.round(self.cotes(N, E), DECIMALES_COTES)
        return {
            "grille": {"n_min": self.n_min, "e_min": self.e_min, "pas": self.pas_grille_message,
                       "lignes": int(N.shape[0]), "colonnes": int(N.shape[1]),
                       "cotes": [float(x) for x in cotes.ravel()]},
            "chenaux": [{"nom": c.nom, "cote": c.cote, "largeur": c.largeur,
                         "points": [[round(x, 2) for x in point] for point in c.contour()]} for c in self.chenaux],
            "isobathes": list(self.isobathes),
        }


@dataclass(frozen=True, eq=False)
class BathymetrieGrille:
    """J11 (0.19.0) : bathymétrie d'une zone réelle, grille régulière de cotes dans le plan de calcul, livrée dans le
    paquet de la zone par le projet Monde (§ 7.16) : cotes au zéro hydrographique, m, positives vers le bas, négatives
    au-dessus du ZH (estran, terre). Même interface que `Bathymetrie` (cotes, cote, message, chenaux, isobathes, fond) :
    la physique, la carte S-57 et la carte des postes s'en servent sans savoir d'où vient le fond.

    Évaluation : interpolation bilinéaire sur la grille (n_0 + i·pas, e_0 + j·pas), tenue à sa valeur de bord hors de
    la grille ; les chenaux dragués éventuels approfondissent seulement, comme pour `Bathymetrie`.

    J11c (0.21.0) : plusieurs zéros hydrographiques. La grille donne les cotes au ZH local de chaque secteur (ce que
    montre la carte : `grille`, `cotes_carte`, `message`) ; `secteurs` (même forme, entiers) donne le secteur de chaque
    case et `ecarts_zh` la cote de son ZH au-dessus du ZH de référence de la zone (ZH_local − ZH_ref, m, IGN69). La
    physique (`cotes`, `cote`) travaille au ZH de référence de la zone, où s'applique la marée : cote_ref = cote_locale
    − écart, calculée une fois au chargement case par case (pas d'interpolation des écarts). Sans secteurs, les deux
    sont la même grille (zone de Calais, comportement de J11). La grille est gardée en float32 si elle est fournie
    ainsi (même valeurs : les calculs se font en float64)."""

    grille: np.ndarray = field(repr=False)     # (lignes, colonnes) : cotes au ZH
    n0: float
    e0: float
    pas: float
    n_min: float
    n_max: float
    e_min: float
    e_max: float
    pas_grille_message: float
    isobathes: tuple[float, ...]
    chenaux: tuple[Chenal, ...] = ()
    plateaux: tuple[Plateau, ...] = ()
    terres: tuple[np.ndarray, ...] = field(default=(), repr=False)
    secteurs: np.ndarray | None = field(default=None, repr=False)   # J11c : secteur de ZH de chaque case
    ecarts_zh: tuple[float, ...] = ()                               # J11c : ZH du secteur − ZH de référence (m)
    # Zone du monde : cote de la PM du coefficient 95 (zh − pm95, m, ZH) ; une maille moins profonde est la terre et
    # ne relève pas le fond de l'eau voisine (`_bilineaire_eau`, physique seulement) ; None ailleurs.
    cote_terre: float | None = None
    _physique: np.ndarray = field(init=False, repr=False, default=None)

    def __post_init__(self) -> None:
        brute = np.asarray(self.grille)
        grille = np.array(brute, dtype=np.float32 if brute.dtype == np.float32 else float)
        if grille.ndim != 2 or min(grille.shape) < 2 or not np.all(np.isfinite(grille)):
            raise ValueError("grille de cotes : tableau (≥ 2, ≥ 2) de nombres finis attendu")
        grille.setflags(write=False)
        object.__setattr__(self, "grille", grille)
        physique = grille
        ecarts = tuple(float(x) for x in self.ecarts_zh)
        object.__setattr__(self, "ecarts_zh", ecarts)
        if self.secteurs is not None:
            secteurs = np.asarray(self.secteurs).astype(np.uint8)
            if secteurs.shape != grille.shape or secteurs.min() < 0 or secteurs.max() >= len(ecarts):
                raise ValueError("secteurs de zéro hydrographique : grille de même forme, indices dans ecarts_zh")
            secteurs.setflags(write=False)
            object.__setattr__(self, "secteurs", secteurs)
            if any(x != 0.0 for x in ecarts):
                physique = (grille.astype(float) - np.asarray(ecarts)[secteurs]).astype(grille.dtype)
                physique.setflags(write=False)
        object.__setattr__(self, "_physique", physique)
        object.__setattr__(self, "chenaux", tuple(self.chenaux))
        object.__setattr__(self, "plateaux", tuple(self.plateaux))
        object.__setattr__(self, "isobathes", tuple(float(x) for x in self.isobathes))

    @classmethod
    def depuis_monde(cls, altitudes: np.ndarray, x0: float, y0: float, pas: float, zh: float,
                     **reste) -> BathymetrieGrille:
        """Grille livrée par le projet Monde (§ 7.12.1) : altitudes en m au-dessus du niveau moyen, positives vers le
        haut, lignes du Sud au Nord, colonnes d'Ouest en Est, valeur au centre de maille, coin sud-ouest en (x0, y0) du
        Lambert Manche. Cote au ZH, positive vers le bas = zh − altitude (`zh` : cote du zéro hydrographique au-dessus
        du niveau moyen, négative) ; les nœuds de l'interpolation sont les centres de maille. `reste` : emprise, pas
        du message et isobathes."""
        return cls(np.float32(zh) - np.asarray(altitudes, dtype=np.float32), y0 + 0.5 * pas, x0 + 0.5 * pas, pas,
                   **reste)

    @property
    def fond(self) -> float:
        """Cote la plus profonde de la grille (borne de la dernière tranche de profondeur de la carte)."""
        return float(np.max(self.grille))

    @property
    def cote_min(self) -> float:
        """Cote la plus haute (la plus négative : estran découvrant, terre) de la grille."""
        return float(np.min(self.grille))

    def cotes(self, n, e) -> np.ndarray:
        """Cotes au ZH de référence de la zone (physique : hauteur d'eau = cote + marée) ; zone du monde : fond vertical
        au pied des mailles de terre (`_bilineaire_eau`)."""
        return self._cotes(self._physique, n, e, self.cote_terre)

    def cotes_carte(self, n, e) -> np.ndarray:
        """J11c : cotes au ZH local de chaque secteur (sondes de la carte) ; les mêmes sans secteurs."""
        return self._cotes(self.grille, n, e)

    def _cotes(self, grille: np.ndarray, n, e, cote_terre: float | None = None) -> np.ndarray:
        n = np.asarray(n, dtype=float)
        e = np.asarray(e, dtype=float)
        if cote_terre is None:
            cotes = _bilineaire(grille, self.n0, self.e0, self.pas, n, e)
        else:
            cotes = _bilineaire_eau(grille, self.n0, self.e0, self.pas, n, e, cote_terre)
        for chenal in self.chenaux:
            cotes = np.maximum(cotes, Bathymetrie._cote_chenal(chenal, n, e))
        return cotes

    def cote(self, n: float, e: float) -> float:
        return float(self.cotes(np.array([n]), np.array([e]))[0])

    def _axes(self, pas: float) -> tuple[np.ndarray, np.ndarray]:
        lignes = int(math.ceil((self.n_max - self.n_min) / pas)) + 1
        colonnes = int(math.ceil((self.e_max - self.e_min) / pas)) + 1
        return self.n_min + pas * np.arange(lignes), self.e_min + pas * np.arange(colonnes)

    def message(self, pas: float | None = None) -> dict:
        """Partie « bathymetrie » du message « zone » (grille échantillonnée au pas `pas`, défaut
        pas_grille_message), comme `Bathymetrie.message`."""
        pas = self.pas_grille_message if pas is None else float(pas)
        axe_n, axe_e = self._axes(pas)
        N, E = np.meshgrid(axe_n, axe_e, indexing="ij")
        cotes = np.round(self.cotes_carte(N, E), DECIMALES_COTES)
        return {
            "grille": {"n_min": self.n_min, "e_min": self.e_min, "pas": pas,
                       "lignes": int(N.shape[0]), "colonnes": int(N.shape[1]),
                       "cotes": [float(x) + 0.0 for x in cotes.ravel()]},
            "chenaux": [{"nom": c.nom, "cote": c.cote, "largeur": c.largeur,
                         "points": [[round(x, 2) for x in point] for point in c.contour()]} for c in self.chenaux],
            "isobathes": list(self.isobathes),
        }

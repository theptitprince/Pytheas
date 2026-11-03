# ETDEL © 2026 — rafales du vent (J12) : turbulence près de la mer (spectres NPD et Kaimal), facteur de rafale réglable
"""Rafales du vent vrai à 10 m (§ 5.7) : fluctuation (n, e) à ajouter au vent moyen, fonction pure du temps.

Note de recherche : `docs/recherches/j12_environnement.md` (section « Rafales »).

Spectres
--------
- Composante longitudinale u′ (dans le sens du vent moyen) : spectre NPD (Frøya) d'ISO 19901-1 et DNV-RP-C205
  (Andersen & Løvseth 2006), au-dessus de la mer :

      S_u(f) = 320·(U₀/10)²·(z/10)^0,45 / (1 + f̃ⁿ)^(5/(3n)),   f̃ = 172·f·(z/10)^(2/3)·(U₀/10)^(−0,75),   n = 0,468

  f en Hz, U₀ vent moyen à z = 10 m, défini sur [1/600, 0,5] Hz (ISO 19901-1, rapporté par la documentation SIMO de
  SINTEF). U₀ est le vent moyen sur une heure dans la norme ; le vent moyen de l'exercice (10 min) est pris pour U₀
  (ESTIME : la forme ne dépend de U₀ que par (U₀/10)^(−0,75), soit 5 % de décalage en fréquence pour 7 % d'écart).
  Seule la FORME est prise : le niveau est fixé par le facteur de rafale (ci-dessous).
- Composante latérale v′ (perpendiculaire au vent moyen, dans le plan horizontal) : spectre de Kaimal de la CEI
  61400-1 (éd. 3, annexe B, modèle de turbulence de Kaimal, repris pour l'éolien en mer par la CEI 61400-3) :

      f·S_v(f)/σ_v² = 4·f·L_v/U / (1 + 6·f·L_v/U)^(5/3),   L_v = 2,7·Λ₁,   Λ₁ = 0,7·z (z ≤ 60 m),   σ_v = 0,8·σ_u

  (L_v = 18,9 m à 10 m), sur la même bande [1/600, 0,5] Hz (ESTIME : bande de la composante longitudinale) ; u′ et v′
  indépendantes (modèle de la CEI, sans cospectre). La composante verticale est sans objet ici.

Facteur de rafale et intensité de turbulence
--------------------------------------------
`facteur` G = rafale de 3 s / vent moyen sur 10 min (définition de l'OMM : Harper, Kepert & Ginger 2008 et 2010,
G_{τ,T₀} avec τ = 3 s, T₀ = 600 s). Relation avec l'intensité de turbulence I = σ_u/U : valeur attendue du maximum
d'un processus gaussien stationnaire sur une durée T₀ (Davenport 1964), appliquée à la vitesse moyennée sur τ :

    G = 1 + g·σ_τ/U,   g = √(2·ln(ν·T₀)) + 0,5772/√(2·ln(ν·T₀))

σ_τ écart type de u′ moyennée sur τ (filtre sinc²(π·f·τ)), ν = √(m₂/m₀) fréquence moyenne de passage par zéro de ce
processus (moments du spectre filtré). σ_τ = r·σ_u et ν ne dépendent que de la forme du spectre, d'où
I = (G − 1)/(g·r) (DÉDUIT de Davenport ; c'est la démarche du modèle ESDU qu'adaptent Harper et al.). Les moments
sont pris sur les raies effectivement synthétisées : le signal produit a exactement l'écart type σ_u, et son facteur
de rafale est celui de la théorie de Davenport (essais : `tests/environnement/test_rafales.py`).

FACTEUR_RAFALE_DEFAUT = 1,23 : mer ouverte (« at-sea », à plus de 20 km de la côte), rafale de 3 s dans 10 min à
10 m, Harper, Kepert & Ginger (2008), tableau 1 (recommandations reprises dans WMO/TD-No. 1555, 2010 ; le tableau
final n'a pas été relu ici). Pour mémoire, même tableau : 1,38 en vent de mer à la côte (« off-sea »), 1,52 en vent de
terre à la côte (« off-land »), 1,66 à terre. facteur ≤ 1 → rafale exactement nulle.

Génération (reproductible au bit près, sans état qui évolue)
-----------------------------------------------------------
Somme de NOMBRE_HARMONIQUES raies par composante (méthode de représentation spectrale de Shinozuka & Deodatis 1991,
fréquences tirées au hasard dans chaque bande pour éviter toute période commune) : bandes en progression géométrique
sur [1/600, 0,5] Hz ; dans la bande k, fréquence f_k et phase φ_k tirées une fois pour toutes d'un générateur numpy
issu de la seule graine (`numpy.random.default_rng(SeedSequence(graine))`) ; amplitude a_k = √(2·S(f_k)·Δf_k),
normalisée pour que Σ a_k²/2 = σ² :

    u′(t) = σ_u·Σ â_k·cos(2π·f_k·t + φ_k)

Rien n'évolue : la rafale à l'instant t ne dépend que de (graine, t, vent moyen, facteur) ; sauvegarde, reprise et
rejeu la redonnent au bit près sans état de générateur. Caches : `depuis_graine` (une instance par graine) et les
amplitudes normalisées par vitesse du vent (pures, déterministes).

Vecteur rendu, repère de calcul (n, e), m/s, sens « vers où va l'air » comme `vent_ne` : u′·ê + v′·ê⊥, ê = vent_ne/U,
ê⊥ = (−ê_e, ê_n) (ê tourné de 90° vers la droite, vu du dessus). Vent nul ou facteur ≤ 1 : np.zeros(2) exact.
"""

from __future__ import annotations

import functools
import math
from dataclasses import dataclass

import numpy as np

# OMM (Harper, Kepert & Ginger 2008, tableau 1 ; WMO/TD-No. 1555, 2010) : rafale de 3 s dans 10 min, mer ouverte.
FACTEUR_RAFALE_DEFAUT = 1.23
DUREE_RAFALE = 3.0                 # s, τ : rafale de 3 s (OMM)
PERIODE_REFERENCE = 600.0          # s, T₀ : vent moyen sur 10 min (OMM)

# ISO 19901-1 / DNV-RP-C205 : spectre NPD (Frøya) et son domaine de définition.
HAUTEUR_REFERENCE = 10.0           # m
NPD_A = 172.0
NPD_N = 0.468
NPD_EXPOSANT_VENT = -0.75
F_MIN = 1.0 / 600.0                # Hz
F_MAX = 0.5                        # Hz

# CEI 61400-1 (éd. 3), annexe B : modèle de Kaimal.
KAIMAL_LAMBDA_Z = 0.7              # Λ₁ = 0,7·z pour z ≤ 60 m
KAIMAL_L_V = 2.7                   # L_v = 2,7·Λ₁
RAPPORT_SIGMA_V = 0.8              # σ_v = 0,8·σ_u
L_V = KAIMAL_L_V * KAIMAL_LAMBDA_Z * HAUTEUR_REFERENCE      # 18,9 m

GAMMA_EULER = 0.5772156649015329   # Davenport (1964) : constante d'Euler du maximum attendu
NOMBRE_HARMONIQUES = 128           # raies par composante (pas relatif des bandes : 4,6 %)


def forme_npd(f: np.ndarray, U: float) -> np.ndarray:
    """Forme du spectre NPD à 10 m (sans son niveau), f en Hz, U vent moyen (m/s)."""
    f_tilde = NPD_A * f * (U / 10.0) ** NPD_EXPOSANT_VENT
    return (1.0 + f_tilde ** NPD_N) ** (-5.0 / (3.0 * NPD_N))


def forme_kaimal_laterale(f: np.ndarray, U: float) -> np.ndarray:
    """S_v(f)/σ_v² de Kaimal (CEI 61400-1), f en Hz, U vent moyen (m/s)."""
    a = L_V / U
    return 4.0 * a / (1.0 + 6.0 * a * f) ** (5.0 / 3.0)


def facteur_pic(nu_T0: float) -> float:
    """Facteur de pic de Davenport (1964) : √(2 ln νT₀) + γ/√(2 ln νT₀) (2 ln νT₀ tenu ≥ 1, garde-fou)."""
    x = max(2.0 * math.log(nu_T0), 1.0) if nu_T0 > 0.0 else 1.0
    return math.sqrt(x) + GAMMA_EULER / math.sqrt(x)


@dataclass(frozen=True, eq=False)
class Rafales:
    """Raies des deux composantes, tirées une fois de la graine ; fonction pure `rafale(t, vent_ne, facteur)`."""

    graine: int
    frequences_u: np.ndarray       # Hz
    largeurs_u: np.ndarray         # Hz, largeur de la bande de chaque raie
    phases_u: np.ndarray           # rad
    frequences_v: np.ndarray
    largeurs_v: np.ndarray
    phases_v: np.ndarray

    @classmethod
    def depuis_graine(cls, graine: int) -> Rafales:
        """Rafales d'une graine (entier ≥ 0) ; les tirages ne dépendent que de la graine (instance en cache)."""
        return _depuis_graine(int(graine))

    def rafale(self, t: float, vent_ne: np.ndarray, facteur: float) -> np.ndarray:
        """Rafale (n, e) en m/s à l'instant t (s), à ajouter au vent moyen `vent_ne` (n, e, vers où va l'air)."""
        if not facteur > 1.0:
            return np.zeros(2)
        v_n, v_e = float(vent_ne[0]), float(vent_ne[1])
        U = math.hypot(v_n, v_e)
        if U == 0.0 or not math.isfinite(U):
            return np.zeros(2)
        a_u, a_v, K = _amplitudes(self, U)
        sigma_u = (facteur - 1.0) / K * U
        deux_pi_t = 2.0 * math.pi * float(t)
        u_prime = sigma_u * float(np.dot(a_u, np.cos(deux_pi_t * self.frequences_u + self.phases_u)))
        v_prime = RAPPORT_SIGMA_V * sigma_u * float(np.dot(a_v, np.cos(deux_pi_t * self.frequences_v
                                                                        + self.phases_v)))
        e_n, e_e = v_n / U, v_e / U
        return np.array([u_prime * e_n - v_prime * e_e, u_prime * e_e + v_prime * e_n])

    def intensite_turbulence(self, U: float, facteur: float) -> float:
        """I = σ_u/U pour un vent moyen U et un facteur de rafale G (0 si G ≤ 1 ou U = 0)."""
        if not facteur > 1.0 or not U > 0.0:
            return 0.0
        return (facteur - 1.0) / _amplitudes(self, float(U))[2]

    def amplitudes(self, U: float) -> tuple[np.ndarray, np.ndarray, float]:
        """(â_u, â_v normalisées à une variance unité, K = g·r) pour un vent moyen U > 0 (lecture seule)."""
        return _amplitudes(self, float(U))


def _bandes(rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    bords = np.geomspace(F_MIN, F_MAX, NOMBRE_HARMONIQUES + 1)
    frequences = rng.uniform(bords[:-1], bords[1:])
    phases = rng.uniform(0.0, 2.0 * math.pi, NOMBRE_HARMONIQUES)
    largeurs = np.diff(bords)
    for tableau in (frequences, phases, largeurs):
        tableau.flags.writeable = False
    return frequences, largeurs, phases


@functools.lru_cache(maxsize=256)
def _depuis_graine(graine: int) -> Rafales:
    if graine < 0:
        raise ValueError(f"rafales : graine {graine} négative")
    rng = np.random.default_rng(np.random.SeedSequence(graine))
    f_u, l_u, p_u = _bandes(rng)
    f_v, l_v, p_v = _bandes(rng)
    return Rafales(graine, f_u, l_u, p_u, f_v, l_v, p_v)


def _normaliser(poids: np.ndarray) -> np.ndarray:
    """Amplitudes â_k = √(2·w_k/Σw) : Σ â_k²/2 = 1."""
    a = np.sqrt(2.0 * poids / float(np.sum(poids)))
    a.flags.writeable = False
    return a


@functools.lru_cache(maxsize=512)
def _amplitudes(rafales: Rafales, U: float) -> tuple[np.ndarray, np.ndarray, float]:
    a_u = _normaliser(forme_npd(rafales.frequences_u, U) * rafales.largeurs_u)
    a_v = _normaliser(forme_kaimal_laterale(rafales.frequences_v, U) * rafales.largeurs_v)
    # Davenport (1964) sur la vitesse moyennée sur τ : variance σ_τ² = r²·σ_u² et moment d'ordre 2 des raies filtrées.
    variance_raies = 0.5 * a_u * a_u * np.sinc(rafales.frequences_u * DUREE_RAFALE) ** 2
    r2 = float(np.sum(variance_raies))
    nu = math.sqrt(float(np.sum(rafales.frequences_u ** 2 * variance_raies)) / r2)
    K = facteur_pic(nu * PERIODE_REFERENCE) * math.sqrt(r2)
    return a_u, a_v, K

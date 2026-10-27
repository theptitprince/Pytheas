# ETDEL © 2026 — série B de Wageningen : polynômes de K_T et K_Q en eau libre (Oosterveld & van Oossanen 1975)
"""Hélices de la série B de Wageningen : coefficients de poussée et de couple en eau libre (§ 5.4).

    K_T = Σ C_T(s,t,u,v) · J^s · (P/D)^t · (A_E/A_0)^u · Z^v        (39 termes)
    K_Q = Σ C_Q(s,t,u,v) · J^s · (P/D)^t · (A_E/A_0)^u · Z^v        (47 termes)

J = V_A/(n·D) coefficient d'avance, P/D rapport de pas (à 0,7 R), A_E/A_0 rapport de surface développée, Z nombre de
pales ; K_T = T/(ρ·n²·D⁴), K_Q = Q/(ρ·n²·D⁵) en eau libre. Polynômes établis par régression multiple sur les essais
en eau libre des hélices de la série, ramenés à un nombre de Reynolds de 2·10⁶ (corde et vitesse de la section à
0,75 R) :
    Oosterveld M.W.C., van Oossanen P. (1975). Further computer-analyzed data of the Wageningen B-screw series.
    International Shipbuilding Progress 22(251):251–262.
Coefficients transcrits UNE fois ci-dessous depuis la table ouverte du dépôt MSS (Marine Systems Simulator) de
T. I. Fossen, licence MIT (avis reproduit en fin de fichier) : fichier LIBRARY/modeling/utiles/WageningData.txt,
identique terme à terme au fichier WageningData.mat lu par LIBRARY/modeling/wageningen.m (contrôlé le 27/10/2026,
dépôt https://github.com/cybergalactic/MSS, dernière modification du fichier : commit ac792a9, 10/07/2024), qui
renvoie à Barnitsas M.M., Ray D., Kinley P. (1981), KT, KQ and efficiency curves for the Wageningen B-series
propellers, University of Michigan, Department of Naval Architecture and Marine Engineering, publication n° 237.
Table titrée « Re = 2 x 10^6 » : pas de correction d'échelle (les corrections ΔK_T et ΔK_Q d'Oosterveld & van
Oossanen pour Re > 2·10⁶ ne sont pas transcrites ; ESTIME : valeurs de maquette gardées à l'échelle réelle, ce
qui surestime un peu le couple du navire).

Vérification sur des valeurs publiées (tests/propulsion/test_propulsion_cpp.py) : exemple 1 du livre de Kuiper
(1992), The Wageningen Propeller Series, MARIN publication 92-001, hélice B4-55, repris au tableau A3 de
Helma S. (2020), Surprising behaviour of the Wageningen B-screw series polynomials, J. Mar. Sci. Eng. 8(3):211,
doi:10.3390/jmse8030211 (CC BY 4.0) : ces polynômes redonnent K_T et K_Q publiés à 0,2 % près (arrondis du
tableau) et la « solution exacte » (P/D 1,004 ; J 0,7007 ; K_T 0,1823 ; K_Q 0,03124) à 0,02 % près.

Domaine de la série (en dehors : extrapolation, signalée par `dans_le_domaine`) :
- Z de 2 à 7 et A_E/A_0 de 0,30 à 1,05 : hélices essayées (Helma 2020, tableau 1) ;
- P/D de 0,6 à 1,4 : plage retenue par le contrat de l'étape (0.6.0, § 2.1), celle des données B4-70 d'Oosterveld
  & van Oossanen (1975) reprises par Smogeli Ø.N. (2006), Control of marine propellers, thèse NTNU 2006:187,
  § 2.1.5 et § 8.1.2 (« 0.6 ≤ P/D ≤ 1.4 ») ;
- J ≥ 0 (premier quadrant). Contrôle numérique de ce fichier (27/10/2026, Z = 4) : K_T et K_Q croissent avec P/D
  sur tout le domaine de pas tant que J < 1,18 pour A_E/A_0 = 0,61 et J < 1,055 pour A_E/A_0 = 0,705 ; au-delà
  (poussée fortement négative), le polynôme n'est plus monotone en P/D.

Ce module ne contient que la série publiée ; l'extension au pas variable (petits pas, drapeau) est dans
`pytheas.serveur.physique.helices` (ESTIME).
"""

from __future__ import annotations

from dataclasses import dataclass

# (C, s, t, u, v) : coefficient, exposants de J, P/D, A_E/A_0, Z. Ordre et valeurs de WageningData.txt (MSS).
COEFFICIENTS_KT: tuple[tuple[float, int, int, int, int], ...] = (
    (+0.00880496, 0, 0, 0, 0),
    (-0.204554, 1, 0, 0, 0),
    (+0.166351, 0, 1, 0, 0),
    (+0.158114, 0, 2, 0, 0),
    (-0.147581, 2, 0, 1, 0),
    (-0.481497, 1, 1, 1, 0),
    (+0.415437, 0, 2, 1, 0),
    (+0.0144043, 0, 0, 0, 1),
    (-0.0530054, 2, 0, 0, 1),
    (+0.0143481, 0, 1, 0, 1),
    (+0.0606826, 1, 1, 0, 1),
    (-0.0125894, 0, 0, 1, 1),
    (+0.0109689, 1, 0, 1, 1),
    (-0.133698, 0, 3, 0, 0),
    (+0.00638407, 0, 6, 0, 0),
    (-0.00132718, 2, 6, 0, 0),
    (+0.168496, 3, 0, 1, 0),
    (-0.0507214, 0, 0, 2, 0),
    (+0.0854559, 2, 0, 2, 0),
    (-0.0504475, 3, 0, 2, 0),
    (+0.010465, 1, 6, 2, 0),
    (-0.00648272, 2, 6, 2, 0),
    (-0.00841728, 0, 3, 0, 1),
    (+0.0168424, 1, 3, 0, 1),
    (-0.00102296, 3, 3, 0, 1),
    (-0.0317791, 0, 3, 1, 1),
    (+0.018604, 1, 0, 2, 1),
    (-0.00410798, 0, 2, 2, 1),
    (-0.000606848, 0, 0, 0, 2),
    (-0.0049819, 1, 0, 0, 2),
    (+0.0025983, 2, 0, 0, 2),
    (-0.000560528, 3, 0, 0, 2),
    (-0.00163652, 1, 2, 0, 2),
    (-0.000328787, 1, 6, 0, 2),
    (+0.000116502, 2, 6, 0, 2),
    (+0.000690904, 0, 0, 1, 2),
    (+0.00421749, 0, 3, 1, 2),
    (+0.0000565229, 3, 6, 1, 2),
    (-0.00146564, 0, 3, 2, 2),
)

COEFFICIENTS_KQ: tuple[tuple[float, int, int, int, int], ...] = (
    (+0.00379368, 0, 0, 0, 0),
    (+0.00886523, 2, 0, 0, 0),
    (-0.032241, 1, 1, 0, 0),
    (+0.00344778, 0, 2, 0, 0),
    (-0.0408811, 0, 1, 1, 0),
    (-0.108009, 1, 1, 1, 0),
    (-0.0885381, 2, 1, 1, 0),
    (+0.188561, 0, 2, 1, 0),
    (-0.00370871, 1, 0, 0, 1),
    (+0.00513696, 0, 1, 0, 1),
    (+0.0209449, 1, 1, 0, 1),
    (+0.00474319, 2, 1, 0, 1),
    (-0.00723408, 2, 0, 1, 1),
    (+0.00438388, 1, 1, 1, 1),
    (-0.0269403, 0, 2, 1, 1),
    (+0.0558082, 3, 0, 1, 0),
    (+0.0161886, 0, 3, 1, 0),
    (+0.00318086, 1, 3, 1, 0),
    (+0.015896, 0, 0, 2, 0),
    (+0.0471729, 1, 0, 2, 0),
    (+0.0196283, 3, 0, 2, 0),
    (-0.0502782, 0, 1, 2, 0),
    (-0.030055, 3, 1, 2, 0),
    (+0.0417122, 2, 2, 2, 0),
    (-0.0397722, 0, 3, 2, 0),
    (-0.00350024, 0, 6, 2, 0),
    (-0.0106854, 3, 0, 0, 1),
    (+0.00110903, 3, 3, 0, 1),
    (-0.000313912, 0, 6, 0, 1),
    (+0.0035985, 3, 0, 1, 1),
    (-0.00142121, 0, 6, 1, 1),
    (-0.00383637, 1, 0, 2, 1),
    (+0.0126803, 0, 2, 2, 1),
    (-0.00318278, 2, 3, 2, 1),
    (+0.00334268, 0, 6, 2, 1),
    (-0.00183491, 1, 1, 0, 2),
    (+0.000112451, 3, 2, 0, 2),
    (-0.0000297228, 3, 6, 0, 2),
    (+0.000269551, 1, 0, 1, 2),
    (+0.00083265, 2, 0, 1, 2),
    (+0.00155334, 0, 2, 1, 2),
    (+0.000302683, 0, 6, 1, 2),
    (-0.0001843, 0, 0, 2, 2),
    (-0.000425399, 0, 3, 2, 2),
    (+0.0000869243, 3, 3, 2, 2),
    (-0.0004659, 0, 6, 2, 2),
    (+0.0000554194, 1, 6, 2, 2),
)

# Domaine de la série (voir l'en-tête).
P_D_MIN, P_D_MAX = 0.6, 1.4
AE_A0_MIN, AE_A0_MAX = 0.30, 1.05
Z_MIN, Z_MAX = 2, 7
# Exposants de J et de P/D présents dans les deux tables (contrôlé à l'import ci-dessous).
EXPOSANTS_J = (0, 1, 2, 3)
EXPOSANTS_P_D = (0, 1, 2, 3, 6)


def _somme(table, J: float, P_D: float, AE_A0: float, Z: float) -> float:
    return sum(C * J**s * P_D**t * AE_A0**u * Z**v for C, s, t, u, v in table)


def K_T(J: float, P_D: float, AE_A0: float, Z: float) -> float:
    """K_T de la série B, somme directe des 39 termes (forme de référence de la publication)."""
    return _somme(COEFFICIENTS_KT, J, P_D, AE_A0, Z)


def K_Q(J: float, P_D: float, AE_A0: float, Z: float) -> float:
    """K_Q de la série B, somme directe des 47 termes (forme de référence de la publication)."""
    return _somme(COEFFICIENTS_KQ, J, P_D, AE_A0, Z)


def dans_le_domaine(P_D: float, AE_A0: float, Z: float) -> bool:
    """Vrai si (P/D, A_E/A_0, Z) est dans le domaine des hélices essayées (voir l'en-tête)."""
    return P_D_MIN <= P_D <= P_D_MAX and AE_A0_MIN <= AE_A0 <= AE_A0_MAX and Z_MIN <= Z <= Z_MAX


def _reduire(table, AE_A0: float, Z: float) -> tuple[tuple[float, ...], ...]:
    """Matrice A[s][k] telle que le polynôme vaille Σ A[s][k]·J^s·(P/D)^EXPOSANTS_P_D[k] pour A_E/A_0 et Z donnés."""
    A = [[0.0] * len(EXPOSANTS_P_D) for _ in EXPOSANTS_J]
    for C, s, t, u, v in table:
        A[s][EXPOSANTS_P_D.index(t)] += C * AE_A0**u * Z**v
    return tuple(tuple(ligne) for ligne in A)


@dataclass(frozen=True)
class PolynomesSerieB:
    """K_T(J, P/D) et K_Q(J, P/D) d'une hélice de la série B de Z et A_E/A_0 donnés.

    Les termes en A_E/A_0 et Z sont regroupés une fois (`_reduire`) : il reste 20 termes en J et P/D, évalués à
    chaque pas de calcul ; même polynôme que `K_T` et `K_Q` à l'arrondi près.
    """

    AE_A0: float
    Z: int
    A_T: tuple[tuple[float, ...], ...]
    A_Q: tuple[tuple[float, ...], ...]

    @classmethod
    def creer(cls, AE_A0: float, Z: int) -> PolynomesSerieB:
        return cls(AE_A0=AE_A0, Z=Z, A_T=_reduire(COEFFICIENTS_KT, AE_A0, Z),
                   A_Q=_reduire(COEFFICIENTS_KQ, AE_A0, Z))

    @staticmethod
    def _en_pas(A: tuple[tuple[float, ...], ...], J: float) -> tuple[float, ...]:
        """Coefficients c_k du polynôme en P/D à J fixé : Σ_k c_k·(P/D)^EXPOSANTS_P_D[k]."""
        J2 = J * J
        J3 = J2 * J
        return tuple(A[0][k] + A[1][k] * J + A[2][k] * J2 + A[3][k] * J3 for k in range(len(EXPOSANTS_P_D)))

    @staticmethod
    def _valeur(c: tuple[float, ...], P_D: float) -> float:
        P2 = P_D * P_D
        P3 = P2 * P_D
        return c[0] + c[1] * P_D + c[2] * P2 + c[3] * P3 + c[4] * P3 * P3

    def coefficients_en_pas(self, J: float) -> tuple[tuple[float, ...], tuple[float, ...]]:
        """(c_T, c_Q) : polynômes en P/D de K_T et K_Q au coefficient d'avance J."""
        return self._en_pas(self.A_T, J), self._en_pas(self.A_Q, J)

    def K_T(self, J: float, P_D: float) -> float:
        return self._valeur(self._en_pas(self.A_T, J), P_D)

    def K_Q(self, J: float, P_D: float) -> float:
        return self._valeur(self._en_pas(self.A_Q, J), P_D)

    @classmethod
    def valeur_en_pas(cls, c: tuple[float, ...], P_D: float) -> float:
        """Valeur d'un polynôme en P/D rendu par `coefficients_en_pas`."""
        return cls._valeur(c, P_D)


# Les deux tables n'emploient que les exposants prévus par la forme réduite.
assert all(s in EXPOSANTS_J and t in EXPOSANTS_P_D for table in (COEFFICIENTS_KT, COEFFICIENTS_KQ)
           for _, s, t, _, _ in table)
assert len(COEFFICIENTS_KT) == 39 and len(COEFFICIENTS_KQ) == 47

# Avis de licence de la source des coefficients (dépôt MSS, fichier LICENSE), reproduit comme elle le demande :
#
# MIT License
#
# Copyright (c) 2004 Thor I. Fossen
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

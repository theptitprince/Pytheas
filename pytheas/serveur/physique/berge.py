# ETDEL © 2026 — module effet de berge (J12) : succion et moment d'écart de l'avant près d'une berge (Norrbin 1974)
"""Effet de berge (§ 5.9) : force latérale Y et moment de lacet N induits par une berge proche, en route parallèle.

Note de recherche : `docs/recherches/j12_environnement.md` (section « Effet de berge »).

Formulation retenue (seule formulation publiée avec des coefficients génériques lus ici)
----------------------------------------------------------------------------------------
Norrbin (1974), essais d'une maquette de pétrolier propulsée (L = 5,024 m, B = 0,852 m, T = 0,339 m, C_B = 0,821)
le long d'une berge verticale, reproduite par Vantorre, Delefortrie, Eloot & Laforce (2003), éq. (1) et fig. 1 :

    Y = ρ·C_B·B·T·u²·η₀·[0,0926 + 0,372·(T/h)²]
    N = −ρ·C_B·L·B·T·u²·η₀·[0,0025 + 0,0755·(T/h)²]

η₀ = B/y₀, y₀ distance de l'axe du navire à la berge verticale (fig. 1 : « B/η₀ »), h hauteur d'eau, T tirant d'eau,
L longueur entre perpendiculaires, u vitesse d'avance sur l'eau. Signes (Norrbin, et Vantorre et al. 2003 § 4.1 :
« force latérale vers la berge, moment qui écarte l'avant de la berge ») : berge sur tribord → Y > 0 (vers tribord),
N < 0 (l'avant abat sur bâbord). Moment au milieu du navire (origine O de Pytheas, § 4.7).

Les formulations plus récentes (Ch'ng, Doctors & Renilson 1993 ; Vantorre et al. 2003, éq. 9 à 18 ; Lataire &
Vantorre 2008 ; Lataire, Vantorre & Delefortrie 2015) ont des coefficients propres à chaque maquette, non publiés
(Lataire : « axes intentionnellement laissés vides pour raison de confidentialité ») ou, pour la régression générique
de Vantorre et al. (2003), un domaine (6 < L/B < 7,3 ; 2,6 < B/T < 3 ; 17,8 < L/T < 21,5) qui exclut les trois navires
joués et exige l'enfoncement moyen et la poussée : écartées (note, § 1).

Lecture d'une berge quelconque dans le profil latéral (env.profil_berge)
------------------------------------------------------------------------
- Distance à la berge, de chaque bord : distance de l'axe au premier point du profil, en s'éloignant du navire, où la
  hauteur d'eau devient inférieure à T/2 (y_s3 et y_p3 de Ch'ng et al. 1993, fig. 2, repris par Vantorre et al. 2003,
  éq. 4 : distance à la berge à mi-tirant d'eau), interpolée linéairement entre les deux points qui l'encadrent (un
  point d'eau profonde, hauteur infinie, ne s'interpole pas : la berge est prise au point peu profond). Pour une berge
  verticale, y_s3 = y₀ : la formule de Norrbin s'applique telle quelle. Berges en pente : ESTIME (la distance à
  mi-tirant d'eau remplace y₀, comme le font Ch'ng et Vantorre ; écart à Lataire et al. chiffré dans la note).
- Deux berges : η = B·(φ_t/y_t − φ_b/y_b), superposition des deux bords (paramètre y_B de Vantorre et al. 2003,
  éq. 4, η = 2·y_B ; DÉDUIT) ; nul au milieu d'un chenal symétrique.
- Largeur d'influence (Lataire & Vantorre 2008, éq. 2 ; Lataire et al. 2007, éq. 3) : y_infl = B·(5·Fr_h + 5),
  comptée depuis l'axe (DÉDUIT : leur fig. 4, moment négligeable au-delà de 8·B depuis l'axe à Fr_h ≈ 0,65, ce que
  donne la formule). Au-delà, la berge est sans effet. Raccord (ESTIME, pour la continuité des efforts quand la berge
  entre dans la zone) : φ(y) = S((y_infl − y)/(0,2·y_infl)), S(x) = 3x² − 2x³ borné à [0, 1] : φ = 1 jusqu'à
  0,8·y_infl, 0 à y_infl.
- Hauteur d'eau h : moyenne des hauteurs d'eau en travers du maître-couple, d'un bord à l'autre (Lataire & Vantorre
  2008, fig. 6 ; Lataire et al. 2007, § 3.2), chaque hauteur bornée à 3·T (même source : « h > 3T ⇒ h = 3T », limite
  de l'eau profonde de l'AIPCN) ; c'est aussi la hauteur du nombre de Froude de profondeur Fr_h = |u|/√(g·h).

Domaine (ctx["berge"]["hors_domaine"], aucun effet sur le calcul sauf la borne de h/T)
--------------------------------------------------------------------------------------
- h/T < H_T_TRANSITION = 1,1 : la force latérale d'un navire remorqué s'inverse (répulsion) entre h/T = 1,1 et 1,3
  (Vantorre et al. 2003, § 4.2 ; Lataire 2015 : répulsion en très petits fonds) ; Norrbin ne le représente pas.
  h/T est borné à H_T_MIN = 1,07, plus petite valeur essayée par Vantorre et al. (2003, tableau 2) (ESTIME).
- Fr_h > FR_H_MAX = 0,84 : au-delà de 84 % de la vitesse critique (Lataire & Vantorre 2008, éq. 23 ; vitesse
  critique de l'eau libre Fr_h = 1, DÉDUIT : sans berge proche la vitesse critique de Schijf tend vers √(g·h)).
- marche arrière (u < 0) : hors du quadrant essayé ; Y en u², N en u·|u| (l'arrière joue le rôle de l'avant, ESTIME).
- berge sous la coque (profil < T/2 dès le bord du navire) : contact ; distance prise au bord, B/2.

Hors du modèle (note) : berges noyées plus profondes que T/2 (Lataire et al. 2007 : jusqu'à 86 % du moment d'une berge
émergée), effet de l'hélice (Vantorre 2003, Lataire 2015), effort longitudinal, transitoires au bout d'un quai
(profil au seul maître-couple), dérive et vitesse de lacet (route parallèle seulement).

Interface avec l'environnement : `points_profil(Lpp, B, d)` rend les points (x, y) du repère navire horizontal où le
module veut la hauteur d'eau ; l'environnement les place par la position et le cap grille du navire et fournit
`env.profil_berge` (même forme, m, marée comprise, 0 à terre, np.inf en eau profonde), None sans bathymétrie.

Eau libre exacte : profil None, ou aucune hauteur inférieure à T/2 dans le profil, ou berges toutes au-delà de y_infl,
ou u = 0 → EFFORTS_NULS et rien de publié dans ctx (calcul des autres modules identique au bit près). De même sur fond
sec (h ≤ 0 : tout le travers à terre, navire échoué puis libéré).
Publié dans ctx["berge"] quand une berge agit : Y, N (N, N·m), eta, y_tribord, y_babord (m, inf sans berge),
y_infl (m), h (m), h_T, Fr_h, cote (« tribord » ou « babord » : berge la plus proche), hors_domaine (booléen).
"""

from __future__ import annotations

import math

import numpy as np

from pytheas.commun.types import (
    EFFORTS_NULS, Commandes, Contexte, Efforts, EnvironnementLocal, EtatNavire, ModuleBase,
)
from pytheas.serveur.physique.petits_fonds import coefficient_bloc, lissage

G_PESANTEUR = 9.80665             # m/s², pesanteur normale (CGPM 1901)

# Norrbin (1974), reproduit par Vantorre et al. (2003), éq. (1).
NORRBIN_Y0 = 0.0926
NORRBIN_Y2 = 0.372
NORRBIN_N0 = 0.0025
NORRBIN_N2 = 0.0755

# Ch'ng et al. (1993), fig. 2 ; Vantorre et al. (2003), éq. (4) : distance à la berge à mi-tirant d'eau.
FRACTION_TIRANT_EAU = 0.5
# Lataire & Vantorre (2008), éq. (2) : y_infl = B·(5·Fr_h + 5).
INFLUENCE_PENTE = 5.0
INFLUENCE_CONSTANTE = 5.0
FR_H_PROFIL_MAX = 1.0              # profil tracé jusqu'à y_infl(Fr_h = 1) = 10·B (au-delà de la vitesse critique)
RACCORD_INFLUENCE = 0.2            # ESTIME : raccord sur les derniers 20 % de y_infl (voir l'en-tête)
# Lataire et al. (2007), § 3.2 : hauteurs locales bornées à 3·T pour la hauteur d'eau sous le navire.
H_T_PROFOND = 3.0
H_T_MIN = 1.07                     # Vantorre et al. (2003), tableau 2 : plus petit h/T essayé (borne, ESTIME)
H_T_TRANSITION = 1.1               # Vantorre et al. (2003), § 4.2 : inversion de la force latérale sous 1,1 à 1,3
FR_H_MAX = 0.84                    # Lataire & Vantorre (2008), éq. (23)

# Profil : 5 points en travers du maître-couple (bord à bord), puis NOMBRE_COTE points de chaque bord, à des distances
# de l'axe en progression géométrique de DISTANCE_MIN·B à DISTANCE_MAX·B (plus serrés près du navire, où η varie le
# plus vite : pas relatif de 8,7 %). Ordre : travers (bâbord → tribord), tribord (du plus près au plus loin), bâbord
# (du plus près au plus loin). 77 points.
TRAVERS = (-0.5, -0.25, 0.0, 0.25, 0.5)
NOMBRE_COTE = 36
DISTANCE_MIN = 0.55
DISTANCE_MAX = INFLUENCE_PENTE * FR_H_PROFIL_MAX + INFLUENCE_CONSTANTE     # 10·B
_RAPPORTS = np.geomspace(DISTANCE_MIN, DISTANCE_MAX, NOMBRE_COTE)
_N_TRAVERS = len(TRAVERS)
_I_TRIBORD = slice(_N_TRAVERS, _N_TRAVERS + NOMBRE_COTE)
_I_BABORD = slice(_N_TRAVERS + NOMBRE_COTE, _N_TRAVERS + 2 * NOMBRE_COTE)
_BORD_TRIBORD = _N_TRAVERS - 1     # point de travers au bord tribord (y = +B/2)
_BORD_BABORD = 0                   # point de travers au bord bâbord (y = −B/2)
NOMBRE_POINTS = _N_TRAVERS + 2 * NOMBRE_COTE


def points_profil(Lpp: float, B: float, d: float) -> tuple[np.ndarray, np.ndarray]:
    """Points (x, y) du profil latéral, repère navire horizontal (x avant depuis le milieu de Lpp, y tribord), m.

    Tous au maître-couple (x = 0) : 5 en travers, puis NOMBRE_COTE à tribord et NOMBRE_COTE à bâbord (voir l'ordre
    ci-dessus), jusqu'à 10·B de l'axe, largeur d'influence de Lataire & Vantorre (2008) à la vitesse critique."""
    B = float(B)
    y = np.concatenate((np.asarray(TRAVERS) * B, _RAPPORTS * B, -_RAPPORTS * B))
    return np.zeros_like(y), y


def distance_berge(hauteurs_cote: np.ndarray, hauteur_bord: float, distances: np.ndarray, B: float,
                   seuil: float) -> tuple[float, bool]:
    """(distance de l'axe à la berge à mi-tirant d'eau, m, inf sans berge ; berge sous la coque).

    hauteurs_cote : hauteurs d'eau d'un bord, du plus près au plus loin, aux distances `distances` de l'axe ;
    hauteur_bord : hauteur d'eau au bord du navire (y = ±B/2) ; seuil = T/2."""
    if hauteur_bord < seuil:
        return 0.5 * B, True
    peu_profonds = np.flatnonzero(hauteurs_cote < seuil)
    if peu_profonds.size == 0:
        return math.inf, False
    k = int(peu_profonds[0])
    h_k = float(hauteurs_cote[k])
    s_k = float(distances[k])
    if k == 0:
        h_avant, s_avant = hauteur_bord, 0.5 * B
    else:
        h_avant, s_avant = float(hauteurs_cote[k - 1]), float(distances[k - 1])
    if not math.isfinite(h_avant):
        return s_k, False                  # eau profonde au point précédent : berge prise au point peu profond
    # h_avant ≥ seuil > h_k : interpolation linéaire de la position où la hauteur vaut T/2.
    return s_avant + (h_avant - seuil) / (h_avant - h_k) * (s_k - s_avant), False


def poids_influence(y: float, y_infl: float) -> float:
    """φ(y) : 1 jusqu'à 0,8·y_infl, 0 à partir de y_infl (raccord ESTIME, voir l'en-tête)."""
    return lissage((y_infl - y) / (RACCORD_INFLUENCE * y_infl))


def hauteur_sous_navire(hauteurs_travers: np.ndarray, d: float) -> float:
    """Moyenne des hauteurs d'eau en travers, chacune bornée à 3·T (non finie : 3·T) ; Lataire et al. (2007)."""
    borne = H_T_PROFOND * d
    h = np.where(np.isfinite(hauteurs_travers), np.minimum(hauteurs_travers, borne), borne)
    return float(np.mean(h))


def efforts_norrbin(rho: float, C_b: float, Lpp: float, B: float, T: float, u: float, eta: float,
                    h: float) -> tuple[float, float]:
    """(Y, N) de Norrbin (1974) pour η = B/y₀ signé (> 0 berge à tribord), u vitesse d'avance sur l'eau."""
    t_h2 = (T / h) ** 2
    facteur = rho * C_b * B * T * eta
    Y = facteur * u * u * (NORRBIN_Y0 + NORRBIN_Y2 * t_h2)
    N = -facteur * Lpp * u * abs(u) * (NORRBIN_N0 + NORRBIN_N2 * t_h2)
    return Y, N


class Berge(ModuleBase):
    """Module « berge » : effet de berge de Norrbin (1974) lu dans le profil latéral. Paramètres seulement dans self."""

    nom = "berge"
    variables = ()
    a_des_discrets = False

    def __init__(self, Lpp: float, B: float, d: float, C_b: float) -> None:
        if not (Lpp > 0.0 and B > 0.0 and d > 0.0 and 0.0 < C_b < 1.0):
            raise ValueError("berge : Lpp, B, d > 0 et 0 < C_b < 1 exigés")
        self.Lpp, self.B, self.d, self.C_b = float(Lpp), float(B), float(d), float(C_b)
        self.seuil = FRACTION_TIRANT_EAU * self.d
        self.distances = _RAPPORTS * self.B

    def efforts(self, etat: EtatNavire, env: EnvironnementLocal, cmd: Commandes, ctx: Contexte) -> Efforts:
        profil = getattr(env, "profil_berge", None)
        if profil is None:
            return EFFORTS_NULS
        u = float(ctx["nu_r"][0])
        if u == 0.0:
            return EFFORTS_NULS
        p = np.asarray(profil, dtype=float)
        if not bool(np.any(p < self.seuil)):
            return EFFORTS_NULS            # aucune berge dans le profil : eau libre
        if p.shape != (NOMBRE_POINTS,):
            raise ValueError(f"berge : profil de forme {p.shape}, {NOMBRE_POINTS} points attendus")
        h = hauteur_sous_navire(p[:_N_TRAVERS], self.d)
        if h <= 0.0:
            return EFFORTS_NULS            # fond sec en travers (navire échoué puis libéré) : pas d'eau, pas d'effort
        Fr_h = abs(u) / math.sqrt(G_PESANTEUR * h)
        y_infl = self.B * (INFLUENCE_PENTE * Fr_h + INFLUENCE_CONSTANTE)
        y_t, contact_t = distance_berge(p[_I_TRIBORD], float(p[_BORD_TRIBORD]), self.distances, self.B, self.seuil)
        y_b, contact_b = distance_berge(p[_I_BABORD], float(p[_BORD_BABORD]), self.distances, self.B, self.seuil)
        phi_t = poids_influence(y_t, y_infl) if math.isfinite(y_t) else 0.0
        phi_b = poids_influence(y_b, y_infl) if math.isfinite(y_b) else 0.0
        if phi_t == 0.0 and phi_b == 0.0:
            return EFFORTS_NULS            # berges au-delà de la largeur d'influence
        eta = self.B * ((phi_t / y_t if phi_t > 0.0 else 0.0) - (phi_b / y_b if phi_b > 0.0 else 0.0))
        h_T = h / self.d
        h_calcul = max(h, H_T_MIN * self.d)
        Y, N = efforts_norrbin(env.masse_volumique_eau, self.C_b, self.Lpp, self.B, self.d, u, eta, h_calcul)
        ctx["berge"] = {
            "Y": Y, "N": N, "eta": eta, "y_tribord": y_t, "y_babord": y_b, "y_infl": y_infl, "h": h, "h_T": h_T,
            "Fr_h": Fr_h, "cote": "tribord" if y_t <= y_b else "babord",
            "hors_domaine": bool(h_T < H_T_TRANSITION or Fr_h > FR_H_MAX or u < 0.0 or contact_t or contact_b),
        }
        return Efforts(Y=Y, N=N)


def creer(donnees: dict) -> Berge:
    """Module effet de berge de tout navire : Lpp, B, d et C_b de [dimensions] (C_b, sinon ∇/(Lpp·B·d))."""
    dimensions = donnees["dimensions"]
    return Berge(dimensions["Lpp"], dimensions["B"], dimensions["d"], coefficient_bloc(donnees))

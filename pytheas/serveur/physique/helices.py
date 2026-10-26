# ETDEL © 2026 — module hélices : hélices à pas fixe (FPP), sillage en giration, poussée, effort X_P (MMG)
"""Hélices à pas fixe, modèle MMG standard (§ 5.4).

Source : Yasukawa H., Yoshimura Y. (2015). Introduction of MMG standard method for ship maneuvering
predictions. J Mar Sci Technol 20:37–52, § 2.4, éq. (8) à (11), (15) et (16) ; paramètres KVLCC2 en
section 5.1 et tableau 3 (annexe A du cahier des charges).

Notations de l'article (origine au milieu du navire, x avant, y tribord, z bas, comme au § 4.7) :
    β    = tan⁻¹(−v_m/u)                 angle de dérive au milieu ; U = √(u² + v_m²) ; r′ = r·Lpp/U
    β_P  = β − x′_P·r′                   (15) angle d'incidence géométrique à l'hélice
    (1 − w_P)/(1 − w_P0) = 1 + [1 − exp(−C_1·|β_P|)]·(C_2 − 1)      (16), C_2 selon le signe de β_P
    J_P  = u·(1 − w_P)/(n_P·D_P)         (11)
    K_T  = k_0 + k_1·J_P + k_2·J_P²      (10)
    T    = ρ·n_P²·D_P⁴·K_T(J_P)          (9)
    X_P  = (1 − t_P)·T                   (8)
Les vitesses sont relatives à l'eau (ctx["nu_r"], § 5.2). Une hélice hors de l'axe (y_P ≠ 0, lignes d'arbres
multiples, § 5.4) donne en plus N_P = −y_P·X_P (moment de la poussée en O) ; nul pour le KVLCC2 (y_P = 0).

Domaine : premier quadrant seulement (n_P > 0, marche avant ; u_P = u·(1 − w_P) ≥ 0, navire avançant).
La poussée est écrite sous la forme développée T = ρ·D_P²·[k_0·(n_P·D_P)² + k_1·(n_P·D_P)·u_P + k_2·u_P²],
identique à (9)–(11) pour n_P > 0 et définie aussi en n_P = 0 (pas de division par n_P).
Hors domaine (en attendant les 4 quadrants de J4), la même loi est évaluée sur n_P⁺ = max(n_P, 0) et
u_P⁺ = max(u_P, 0) : effort continu en (n_P, u), borné, jamais NaN, mais NON REPRÉSENTATIF de la physique
(en n_P ≤ 0 à l'avant, il reste la traînée −ρ·|k_2|·D_P²·u_P² extrapolée du polynôme ; en marche arrière
du navire, la poussée au point fixe). Le drapeau ctx["helices"][i]["hors_domaine"] le signale.

Publie ctx["helices"] : une entrée par hélice (indexée comme [[helices]]) avec n_P, J_P, K_T, w_P, T, u_P,
X_P, beta_P, hors_domaine. Lorsque n_P⁺ = 0, J_P et K_T n'ont pas de valeur finie : J_P = +∞ et K_T est sa
limite (signe de k_2 × ∞) si u_P⁺ > 0, sinon J_P = 0 et K_T = k_0. Le safran ne s'en sert donc pas
directement : il utilise T, identiquement égal à ρ·n_P²·D_P⁴·K_T.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from pytheas.commun.types import Commandes, Contexte, Efforts, EnvironnementLocal, EtatNavire, ModuleBase

TYPES_PRIS_EN_CHARGE = ("FPP",)


@dataclass(frozen=True)
class ParametresHelice:
    """Paramètres d'une hélice FPP, en SI (positions en m dans le repère O)."""

    D_P: float          # diamètre (m)
    x_P: float          # position longitudinale (m) = x′_P·Lpp
    x_P_prime: float    # position longitudinale sans dimension (β_P, éq. 15)
    y_P: float          # position transversale (m), > 0 à tribord
    t_P: float          # coefficient de succion
    w_P0: float         # sillage effectif en route droite
    k_0: float          # K_T(J) = k_0 + k_1·J + k_2·J²
    k_1: float
    k_2: float
    C_1: float          # correction de sillage en giration (éq. 16)
    C_2_positif: float  # C_2 pour β_P > 0
    C_2_negatif: float  # C_2 pour β_P < 0

    @classmethod
    def depuis_toml(cls, section: dict, Lpp: float) -> ParametresHelice:
        type_helice = section.get("type")
        if type_helice not in TYPES_PRIS_EN_CHARGE:
            raise ValueError(f"[[helices]] type « {type_helice} » non pris en charge en J1 "
                             f"(attendu : {TYPES_PRIS_EN_CHARGE})")
        return cls(
            D_P=float(section["D_P"]),
            x_P=float(section["x_P_prime"]) * Lpp,
            x_P_prime=float(section["x_P_prime"]),
            y_P=float(section["y_P"]),
            t_P=float(section["t_P"]),
            w_P0=float(section["w_P0"]),
            k_0=float(section["k_0"]),
            k_1=float(section["k_1"]),
            k_2=float(section["k_2"]),
            C_1=float(section["C_1"]),
            C_2_positif=float(section["C_2_beta_P_positif"]),
            C_2_negatif=float(section["C_2_beta_P_negatif"]),
        )

    def K_T(self, J_P: float) -> float:
        """K_T(J_P) = k_0 + k_1·J_P + k_2·J_P² (éq. 10)."""
        return self.k_0 + (self.k_1 + self.k_2 * J_P) * J_P


def angle_derive(u: float, v_m: float) -> float:
    """β = tan⁻¹(−v_m/u) (article, § 2.1), étendu par atan2 sur u⁺ = max(u, 0) : borné à ±π/2, nul à l'arrêt."""
    return math.atan2(-v_m, max(u, 0.0))


def rapport_sillage(p: ParametresHelice, beta: float, U: float, r: float, Lpp: float) -> tuple[float, float]:
    """(1 − w_P)/(1 − w_P0) (éq. 16) et β_P = β − x′_P·r′ (éq. 15), avec r′ = r·Lpp/U.

    À U = 0 avec r ≠ 0, |β_P| → ∞ et le rapport tend vers C_2 (éq. 17) : limite prise sans division par zéro.
    """
    numerateur = beta * U - p.x_P_prime * r * Lpp      # β_P·U
    if U > 0.0:
        beta_P = numerateur / U
    else:
        beta_P = math.copysign(math.inf, numerateur) if numerateur != 0.0 else 0.0
    C_2 = p.C_2_positif if beta_P > 0.0 else p.C_2_negatif
    return 1.0 + (1.0 - math.exp(-p.C_1 * abs(beta_P))) * (C_2 - 1.0), beta_P


class HelicesFPP(ModuleBase):
    """Hélices FPP du MMG standard ; lit ctx["n_P"] (machine), publie ctx["helices"]."""

    nom = "helices"
    variables: tuple[str, ...] = ()
    a_des_discrets = False

    def __init__(self, helices: tuple[ParametresHelice, ...], Lpp: float) -> None:
        self.helices = helices
        self.Lpp = Lpp

    def efforts(self, etat: EtatNavire, env: EnvironnementLocal, cmd: Commandes, ctx: Contexte) -> Efforts:
        if "n_P" not in ctx:
            raise KeyError("ctx['n_P'] absent : le module machine doit précéder les hélices (registre)")
        regimes = ctx["n_P"]
        nu_r = ctx["nu_r"]
        u, v_m, r = float(nu_r[0]), float(nu_r[1]), float(nu_r[5])
        U = math.hypot(u, v_m)
        beta = angle_derive(u, v_m)
        rho = env.masse_volumique_eau

        publication = []
        X = N = 0.0
        for p, n_P in zip(self.helices, regimes):
            rapport, beta_P = rapport_sillage(p, beta, U, r, self.Lpp)
            w_P = 1.0 - (1.0 - p.w_P0) * rapport
            u_P = u * (1.0 - w_P)
            n_plus, u_plus = max(n_P, 0.0), max(u_P, 0.0)
            nD = n_plus * p.D_P
            # Forme développée de (9)–(11), définie aussi en n_P = 0.
            T = rho * p.D_P**2 * (p.k_0 * nD * nD + p.k_1 * nD * u_plus + p.k_2 * u_plus * u_plus)
            if nD > 0.0:
                J_P = u_plus / nD
                K_T = p.K_T(J_P)
            elif u_plus > 0.0:
                J_P, K_T = math.inf, math.copysign(math.inf, p.k_2)
            else:
                J_P, K_T = 0.0, p.k_0
            X_P = (1.0 - p.t_P) * T
            X += X_P
            N += -p.y_P * X_P
            publication.append({
                "n_P": n_P, "J_P": J_P, "K_T": K_T, "w_P": w_P, "T": T, "u_P": u_P, "X_P": X_P,
                "beta_P": beta_P, "hors_domaine": n_P <= 0.0 or u_P < 0.0,
            })
        ctx["helices"] = publication
        return Efforts(X=X, N=N)


def creer(donnees: dict) -> HelicesFPP | None:
    """Module hélices du navire, ou None si navire.toml n'a pas de [[helices]]."""
    sections = donnees.get("helices")
    if not sections:
        return None
    Lpp = float(donnees["dimensions"]["Lpp"])
    return HelicesFPP(tuple(ParametresHelice.depuis_toml(s, Lpp) for s in sections), Lpp)

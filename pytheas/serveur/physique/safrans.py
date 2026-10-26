# ETDEL © 2026 — module safrans : appareil à gouverner (barre réelle) et efforts de safran X_R, Y_R, N_R (MMG)
"""Safrans et appareil à gouverner (§ 5.5).

Source des efforts : Yasukawa H., Yoshimura Y. (2015). Introduction of MMG standard method for ship
maneuvering predictions. J Mar Sci Technol 20:37–52, § 2.5, éq. (18) à (25), annexe A éq. (39)–(40) ;
paramètres KVLCC2 au tableau 3 (annexe A du cahier des charges).

    X_R = −(1 − t_R)·F_N·sin δ ;  Y_R = −(1 + a_H)·F_N·cos δ ;  N_R = −(x_R + a_H·x_H)·F_N·cos δ     (18)
    F_N = ½·ρ·A_R·U_R²·f_α·sin α_R                                                                (19)
    U_R = √(u_R² + v_R²) ;  α_R = δ − tan⁻¹(v_R/u_R)                                               (20), (21)
    v_R = U·γ_R·β_R ;  β_R = β − ℓ′_R·r′ ;  γ_R selon le signe de β_R                              (23), (24)
    u_R = ε·u·(1 − w_P)·√(η·{1 + κ·[√(1 + 8·K_T/(π·J_P²)) − 1]}² + (1 − η)) ;  η = D_P/H_R          (25), (40)
avec x_R = x′_R·Lpp, x_H = x′_H·Lpp. Vitesses relatives à l'eau (ctx["nu_r"], § 5.2).

Convention de signe : l'article prend x avant, y tribord, z bas (§ 2.1) et, par (18)–(21), δ > 0 donne
α_R > 0 en route droite, F_N > 0, Y_R < 0 et N_R = −(x_R + a_H·x_H)·F_N > 0 puisque x_R + a_H·x_H < 0
(KVLCC2 : (−0,5 − 0,312 × 0,464)·Lpp = −0,645·Lpp). δ > 0 est donc la barre à tribord qui fait abattre
sur tribord : c'est la convention du § 4.7, aucune inversion n'est appliquée.

Mise en forme de (25) : avec u_P = u·(1 − w_P) et J_P = u_P/(n_P·D_P), on a identiquement
u_P·√(1 + 8·K_T/(π·J_P²)) = √(u_P² + 8·T/(π·ρ·D_P²)) puisque T = ρ·n_P²·D_P⁴·K_T. D'où
    u_R = ε·√(η·[u_P + κ·(√(u_P² + 8·T/(π·ρ·D_P²)) − u_P)]² + (1 − η)·u_P²),
égal à (25) partout où (25) est défini (u_P > 0), et prolongé continûment au point fixe (u_P = 0, J_P = 0).
β_R·U = β·U − ℓ′_R·r·Lpp est calculé sans division par U.

Domaine : navire avançant (u > 0) et hélice dans son premier quadrant (voir helices.py). Hors domaine (en
attendant le modèle unifié basse vitesse du § 5.3 et les 4 quadrants de J4) : u⁺ = max(u, 0) et u_P⁺ =
max(u_P, 0) dans u_R, radicande du sillage d'hélice borné à 0, α_R par atan2 ; efforts finis et continus,
NON REPRÉSENTATIFS, signalés par ctx["safrans"][i]["hors_domaine"].

Appareil à gouverner : chaque safran i a une variable continue « barre_reelle_<i> » (rad), intégrée par le
RK4 (§ 4.5), qui rejoint l'ordre « barre » borné à ±barre_max :
    δ̇ = sat_ω((δ_c − δ)/τ),  τ = Δ/ω,  ω = vitesse_barre,  δ_c = sat_{δ_max}(ordre)
C'est une saturation de vitesse (vitesse constante ω tant que |δ_c − δ| > Δ) suivie d'une zone linéaire
étroite de largeur Δ où la barre rejoint l'ordre exponentiellement avec la constante de temps τ (asservissement
de recopie). La loi est continue et lipschitzienne (pas de commutation discontinue que le RK4 intégrerait mal),
ne dépasse jamais l'ordre et reste dans ±δ_max. Δ n'est pas publié : voir ZONE_LINEAIRE_BARRE_DEG.
SOLAS II-1/29 (35° d'un bord à 30° de l'autre en 28 s au plus) demande ω ≥ 65°/28 s ≈ 2,32 °/s. KVLCC2 à
l'échelle réelle : 2,34 °/s (SIMMAN 2008 ; rampes de barre des fig. 16 et 17 de l'article ; source et
divergences — 1,76 °/s au § 5.1, 2,32 °/s des instructions SIMMAN — dans bibliotheque/navires/kvlcc2/navire.toml).

Publie ctx["safrans"] : une entrée par safran (indexée comme [[safrans]]) avec delta, u_R, v_R, U_R, alpha_R,
beta_R, F_N, X_R, Y_R, N_R, hors_domaine.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from pytheas.commun.types import Commandes, Contexte, Efforts, EnvironnementLocal, EtatNavire, ModuleBase
from pytheas.serveur.physique.helices import angle_derive

# ESTIME : largeur de la zone linéaire de l'appareil à gouverner, non publiée dans l'article (qui ne donne que la
# vitesse de barre). Choisie de l'ordre de la précision de recopie usuelle d'un appareil à gouverner (≈ 0,5°) :
# assez étroite pour que la barre tourne à vitesse constante sur presque toute la course (écart à une loi à vitesse
# constante pure ≤ τ ≈ 0,21 s à 2,34 °/s), assez large pour que τ reste très supérieur au pas de 20 ms (RK4 stable
# et sans dépassement). Clé facultative de [[safrans]] : zone_lineaire_barre_deg.
ZONE_LINEAIRE_BARRE_DEG = 0.5


@dataclass(frozen=True)
class ParametresSafran:
    """Paramètres d'un safran et de son appareil à gouverner, en SI (angles en rad, positions en m)."""

    helice: int         # indice de l'hélice qui souffle sur ce safran
    D_P: float          # diamètre de cette hélice (m), pour η
    A_R: float          # surface (m²)
    H_R: float          # hauteur (m)
    eta: float          # η = D_P/H_R (éq. 40)
    x_R: float          # x′_R·Lpp (m)
    y_R: float          # position transversale (m) ; 0 dans le plan diamétral
    t_R: float
    a_H: float
    x_H: float          # x′_H·Lpp (m)
    gamma_R_negatif: float   # γ_R pour β_R < 0
    gamma_R_positif: float   # γ_R pour β_R > 0
    l_R_prime: float    # ℓ′_R
    epsilon: float
    kappa: float
    f_alpha: float
    vitesse_barre: float     # ω (rad/s)
    barre_max: float         # δ_max (rad)
    tau: float               # constante de temps de la zone linéaire (s)

    @classmethod
    def depuis_toml(cls, section: dict, donnees: dict) -> ParametresSafran:
        Lpp = float(donnees["dimensions"]["Lpp"])
        helices = donnees.get("helices", [])
        indice = int(section["helice"])
        if not 0 <= indice < len(helices):
            raise ValueError(f"[[safrans]] helice = {indice} : aucune hélice de cet indice dans [[helices]]")
        D_P, H_R = float(helices[indice]["D_P"]), float(section["H_R"])
        eta = D_P / H_R
        if not 0.0 < eta <= 1.0:
            raise ValueError(f"[[safrans]] η = D_P/H_R = {eta:.3f} hors de ]0, 1] : éq. (39)–(40) inapplicable")
        vitesse = math.radians(float(section["vitesse_barre_deg_s"]))
        zone = math.radians(float(section.get("zone_lineaire_barre_deg", ZONE_LINEAIRE_BARRE_DEG)))
        if vitesse <= 0.0 or zone <= 0.0:
            raise ValueError("[[safrans]] vitesse_barre_deg_s et zone_lineaire_barre_deg doivent être > 0")
        return cls(
            helice=indice, D_P=D_P, A_R=float(section["A_R"]), H_R=H_R, eta=eta,
            x_R=float(section["x_R_prime"]) * Lpp,
            # Position transversale : plan diamétral par défaut (safran unique dans l'axe, cas du KVLCC2).
            y_R=float(section.get("y_R", 0.0)),
            t_R=float(section["t_R"]), a_H=float(section["a_H"]), x_H=float(section["x_H_prime"]) * Lpp,
            gamma_R_negatif=float(section["gamma_R_beta_R_negatif"]),
            gamma_R_positif=float(section["gamma_R_beta_R_positif"]),
            l_R_prime=float(section["l_R_prime"]),
            epsilon=float(section["epsilon"]), kappa=float(section["kappa"]), f_alpha=float(section["f_alpha"]),
            vitesse_barre=vitesse, barre_max=math.radians(float(section["barre_max_deg"])), tau=zone / vitesse,
        )


def vitesse_barre(p: ParametresSafran, ordre: float, delta: float) -> float:
    """δ̇ de l'appareil à gouverner : saturation de vitesse et zone linéaire étroite (voir l'en-tête)."""
    consigne = min(max(ordre, -p.barre_max), p.barre_max)
    return min(max((consigne - delta) / p.tau, -p.vitesse_barre), p.vitesse_barre)


def vitesse_entree_longitudinale(p: ParametresSafran, u_P: float, T: float, rho: float) -> float:
    """u_R (éq. 25) mise en forme sans J_P (voir l'en-tête), bornée hors domaine."""
    u_P = max(u_P, 0.0)
    sillage = math.sqrt(max(u_P * u_P + 8.0 * T / (math.pi * rho * p.D_P**2), 0.0))  # u_P·√(1 + 8K_T/(πJ_P²))
    dans_le_jet = u_P + p.kappa * (sillage - u_P)
    return p.epsilon * math.sqrt(p.eta * dans_le_jet * dans_le_jet + (1.0 - p.eta) * u_P * u_P)


class Safrans(ModuleBase):
    """Safrans MMG et leurs appareils à gouverner ; lit ctx["helices"], publie ctx["safrans"]."""

    nom = "safrans"
    a_des_discrets = False

    def __init__(self, safrans: tuple[ParametresSafran, ...], Lpp: float) -> None:
        self.safrans = safrans
        self.Lpp = Lpp
        self.variables = tuple(f"barre_reelle_{i}" for i in range(len(safrans)))

    def derivees(self, etat: EtatNavire, cmd: Commandes, ctx: Contexte) -> np.ndarray:
        ordre = float(cmd.valeur("barre"))
        actionneurs = ctx["actionneurs"]
        return np.array([vitesse_barre(p, ordre, actionneurs[nom]) for p, nom in zip(self.safrans, self.variables)])

    def efforts(self, etat: EtatNavire, env: EnvironnementLocal, cmd: Commandes, ctx: Contexte) -> Efforts:
        if "helices" not in ctx:
            raise KeyError("ctx['helices'] absent : le module hélices doit précéder les safrans (registre)")
        helices = ctx["helices"]
        actionneurs = ctx["actionneurs"]
        nu_r = ctx["nu_r"]
        u, v_m, r = float(nu_r[0]), float(nu_r[1]), float(nu_r[5])
        U = math.hypot(u, v_m)
        beta = angle_derive(u, v_m)
        rho = env.masse_volumique_eau

        publication = []
        X = Y = N = 0.0
        for p, nom in zip(self.safrans, self.variables):
            delta = actionneurs[nom]
            helice = helices[p.helice]
            u_R = vitesse_entree_longitudinale(p, helice["u_P"], helice["T"], rho)
            beta_R_U = beta * U - p.l_R_prime * r * self.Lpp                 # β_R·U (éq. 24 × U)
            gamma_R = p.gamma_R_positif if beta_R_U > 0.0 else p.gamma_R_negatif
            v_R = gamma_R * beta_R_U                                          # éq. 23
            alpha_R = delta - math.atan2(v_R, u_R)                            # éq. 21 (atan2 : u_R ≥ 0)
            U_R2 = u_R * u_R + v_R * v_R                                      # éq. 20
            F_N = 0.5 * rho * p.A_R * U_R2 * p.f_alpha * math.sin(alpha_R)   # éq. 19
            sin_d, cos_d = math.sin(delta), math.cos(delta)
            X_R = -(1.0 - p.t_R) * F_N * sin_d                                # éq. 18
            Y_R = -(1.0 + p.a_H) * F_N * cos_d
            N_R = -(p.x_R + p.a_H * p.x_H) * F_N * cos_d - p.y_R * X_R        # + moment de X_R hors de l'axe
            X += X_R
            Y += Y_R
            N += N_R
            if U > 0.0:
                beta_R = beta_R_U / U
            else:   # limite de β_R = β − ℓ′_R·r·Lpp/U quand U → 0
                beta_R = math.copysign(math.inf, beta_R_U) if beta_R_U != 0.0 else 0.0
            publication.append({
                "delta": delta, "u_R": u_R, "v_R": v_R, "U_R": math.sqrt(U_R2), "alpha_R": alpha_R,
                "beta_R": beta_R, "F_N": F_N, "X_R": X_R, "Y_R": Y_R, "N_R": N_R,
                "hors_domaine": u <= 0.0 or helice["hors_domaine"],
            })
        ctx["safrans"] = publication
        return Efforts(X=X, Y=Y, N=N)


def creer(donnees: dict) -> Safrans | None:
    """Module safrans du navire, ou None si navire.toml n'a pas de [[safrans]]."""
    sections = donnees.get("safrans")
    if not sections:
        return None
    return Safrans(tuple(ParametresSafran.depuis_toml(s, donnees) for s in sections),
                   float(donnees["dimensions"]["Lpp"]))

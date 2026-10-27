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

Safran unique équivalent (ESR, 0.5.0 ; section [safran_equivalent] de navire.toml) — navire bi-hélice bi-safran
dont les interactions ont été identifiées sur le modèle à safran unique équivalent : Okuda R., Yasukawa H.,
Sano M., Hirata N., Furukawa Y., Matsuda A. (2021). Shallow Water Maneuvering Simulation of a Twin-Screw Ship by the
MMG-Based Equivalent Single Rudder Model. Conf. Proc. JASNAOE 32:479–484, doi:10.14856/conf.32.0_479, § 2.5,
éq. (16) à (22) ; même modèle dans Yasukawa H., Hirata N., Tanaka S., Ito S. (2011), J. Japan Inst. Navig.
125:209–219, doi:10.9749/jin.125.209, annexe A.4, éq. (12) à (18). Les deux safrans, braqués du même angle δ, sont
remplacés par un safran dans le plan diamétral, en x_R ; φ = 0 (3DDL) :

    X_R = −(1 − t_R)·F_N·sin δ ;  Y_R = −(1 + a_H)·F_N·cos δ ;  N_R = −(x_R + a_H·x_H)·F_N·cos δ          (16)
    F_N = 2 × ½·ρ·A_R·U_R²·f_α·sin α_R      (A_R, f_α : ceux d'UN safran)                                (17)
    U_R = √(u_R² + v_R²) ;  α_R = δ − tan⁻¹(v_R/u_R)                                                     (18)
    v_R = U·γ_R·β_R ;  β_R = β − ℓ′_R·r′  (un seul γ_R, quel que soit le signe de β_R)                    (19)
    u_R = ε·u_P·√(η·{1 + κ·[√(1 + 8·K_T/(π·J_P²)) − 1]}² + (1 − η)),
          J_P = (J_P1 + J_P2)/2,  K_T = (K_T1 + K_T2)/2,  u_P = (u_P1 + u_P2)/2                          (20)
    a_H = a_H0 + a_Hβ·|β| ;  x′_H = x′_H0 + x′_Hβ·|β|      (variation_beta = true : « Cal. (2) »)        (21), (22)
    a_H = a_H0 ;  x′_H = x′_H0                              (variation_beta = false : « Cal. (1) », § 5.2)
Mise en forme de (20), comme pour (25) ci-dessus : avec u_P et T moyennés sur les hélices,
u_P·√(1 + 8·K_T/(π·J_P²)) = √(u_P² + 8·T/(π·ρ·D_P²)). C'est exactement (20) quand les hélices ont le même diamètre
et le même régime (condition des auteurs, § 2.4 : « 左右同一回転数 ») ; avec des régimes différents par ligne
d'arbres, (20) n'est plus défini par l'article et la moyenne des poussées en est le prolongement retenu (ESTIME : le
modèle ESR, identifié à régimes égaux, ne couvre ni la marche sur une seule ligne ni la barre différentielle).
F_N : ½·ρ·(ΣA_R)·U_R²·f_α·sin α_R, égal à (17) pour deux safrans de même surface. δ : moyenne des barres réelles des
safrans (égales tant que les appareils à gouverner sont identiques et reçoivent le même ordre ; une différence,
panne d'un appareil par exemple, sort du domaine du modèle). (21)–(22) sont des lissages des essais de barre en
dérive, faits sur |β| ≤ 10° en eau profonde (fig. 4 de 2021 : points de −10° à +10° ; § 4.2 (1) : en eau profonde,
a_H ne varie presque pas avec β). L'article ne dit rien de leur emploi au-delà. ESTIME (choix du modèle, pas des
auteurs) : droites prolongées jusqu'à |β| = BETA_MAX_INTERACTIONS_DEG (20°, plage des essais captifs en dérive de
la coque en eau profonde : 2019A, § 4.1, « −20° à 20° par pas de 5° » ; 2021, fig. 5 a), puis tenues à leur valeur
de 20° au-delà, où le drapeau hors_domaine est levé. Sans cette borne, a_H = 0,229 − 0,217·|β| changerait de signe
vers 60° (β est borné à ±π/2 par `angle_derive`). La giration de 35° du banc reste dans la borne (|β| ≤ 15°).
β : dérive au milieu (éq. 3 de 2021), en radians.

Clés de [safran_equivalent] : x_R_prime, t_R, variation_beta (booléen), a_H0, a_H_beta, x_H0_prime,
x_H_beta_prime, gamma_R, l_R_prime, epsilon, kappa, f_alpha, et eta (facultatif : sinon D_P/H_R). Les [[safrans]]
ne donnent alors que la géométrie et l'appareil à gouverner : A_R, H_R, y_R (facultatif), helice (facultatif, pour
mémoire), vitesse_barre_deg_s, barre_max_deg, zone_lineaire_barre_deg (facultatif) ; une clé d'interaction
(t_R, a_H…) dans un [[safrans]] est refusée, pour qu'aucun coefficient ne soit lu deux fois. Chaque safran garde son
actionneur « barre_reelle_<i> ». Publication : ctx["safrans"] (une entrée par safran : sa barre réelle, les
grandeurs communes u_R, v_R, U_R, alpha_R, beta_R, et la moitié de F_N, X_R, Y_R, N_R de l'ESR, efforts d'un
safran au sens de l'éq. 17) et ctx["safran_equivalent"] (delta, u_R, v_R, U_R, alpha_R, beta, beta_R, a_H, x_H_prime,
F_N, X_R, Y_R, N_R, J_P, K_T, u_P, hors_domaine).
Safrans de l'ESR nommés (0.6.0, clé `nom` facultative avec [safran_equivalent]) : chaque appareil à gouverner suit
l'ordre « barre_<nom> », à défaut « barre » ; sans nom, l'ordre « barre » (0.5.0, inchangé). Même règle pour les
safrans du modèle MMG par safran (classe Safrans, clé `nom` facultative pour un safran, exigée par la bibliothèque sur
tous dès qu'il y en a plusieurs) : le serveur développe « barre » en « barre_<nom> » dès la réception.

Safrans séparés (0.6.0, clé `modele = "separes"` dans CHAQUE [[safrans]], sans section [safran_equivalent] ; contrat
de l'étape « ferry E-Flexer » § 2.1, fiche de construction § 4.3 b et c) — classe SafransSepares, navire à deux
lignes d'arbres et deux safrans dont les moyeux d'hélice sont dans le bulbe du safran (safran i dans l'axe de son
hélice : y_R = y_P). ESTIME (méthode de la fiche) : les coefficients d'interaction identifiés sur le modèle à safran
unique équivalent (Okuda et al. 2021 ci-dessus : t_R, a_H, x′_H et leurs variations en |β|, γ_R, ℓ′_R, ε, κ, f_α, η)
sont appliqués safran par safran, chacun dans le jet de SON hélice et à son propre angle de barre :

    F_Ni = ½·ρ·A_Ri·U_Ri²·f_α·sin α_Ri                     u_Ri : éq. (20) avec u_P et T de l'hélice i
    X_R = −(1 − t_R)·Σ F_Ni·sin δ_i
    Y_R = −(1 + a_H)·Σ F_Ni·cos δ_i
    N_R = −(x_R + a_H·x_H)·Σ F_Ni·cos δ_i + Σ y_Ri·(1 − t_R)·F_Ni·sin δ_i

Le dernier terme est le moment de X_Ri appliqué hors de l'axe (N = x·Y − y·X) ; il s'annule quand les deux bords sont
égaux. v_R = U·γ_R·β_R (un seul γ_R) est commun aux deux safrans. Avec deux hélices identiques dans le même état et
deux barres égales, la somme redonne exactement l'ESR (aux arrondis près) : c'est le cas du navire en route droite ;
en giration ou en dérive, les deux hélices ne voient plus le même sillage (éq. 14 et 15 de 2021) et le modèle séparé
s'écarte de l'ESR (la moyenne de l'éq. 20 n'est pas la moyenne des u_Ri) : écart mesuré dans
tests/propulsion/test_propulsion_safrans_separes.py. Les coefficients de l'ESR ont été identifiés à barres et régimes
égaux : leur emploi pour des barres ou des pas différents est une extrapolation (fiche § 6, limite 3).

Volet (facultatif, fiche § 4.3 c, ESTIME : aucune formule publiée vérifiée de la force normale d'un safran à volet) :
la déflexion du volet, k_F·δ par rapport au safran, ajoute à l'incidence l'angle τ_eff·k_F·δ (théorie de la plaque
mince : un volet de corde relative c_f/c braqué de δ_f décale l'incidence de portance nulle de τ·δ_f, avec
τ = (π − θ_f + sin θ_f)/π et cos θ_f = 2·c_f/c − 1 ; Warsaw University of Technology, MEiL, Aerodynamics I, L03 ;
τ_eff ≤ τ, borne vérifiée à la lecture), puis l'incidence efficace est bornée à l'angle de décrochage α_s :

    α_eff,i = α_Ri + τ_eff·k_F·δ_i ;  F_Ni = ½·ρ·A_Ri·U_Ri²·f_α·sin(min(|α_eff,i|, α_s))·signe(α_eff,i)

Clés : volet_corde (c_f/c), volet_k_F, volet_tau_eff (toutes trois ou aucune), alpha_decrochage_deg (facultative ;
sans elle, pas de borne, comme le MMG standard). Sans volet ni décrochage, F_Ni est exactement celle de l'éq. (17)
pour un safran.

Clés de chaque [[safrans]] séparé : modele = "separes", nom (ordre « barre_<nom> », à défaut « barre »), helice
(indice de son hélice dans [[helices]]), A_R, H_R, vitesse_barre_deg_s, barre_max_deg, zone_lineaire_barre_deg
(facultative), y_R (facultatif : y_P de son hélice, seule valeur admise), et les clés de [safran_equivalent] :
x_R_prime, t_R, variation_beta, a_H0, a_H_beta, x_H0_prime, x_H_beta_prime, gamma_R, l_R_prime, epsilon, kappa,
f_alpha, eta (facultatif : D_P/H_R). Actionneurs « barre_reelle_<i> » ; publie ctx["safrans"] (par safran : delta,
u_R, v_R, U_R, alpha_R, alpha_effectif, beta_R, a_H, x_H_prime, F_N, X_R, Y_R, N_R, decroche, hors_domaine).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from pytheas.commun.types import Commandes, Contexte, Efforts, EnvironnementLocal, EtatNavire, ModuleBase
from pytheas.serveur.physique.helices import MOTIF_NOM, angle_derive

# ESTIME : largeur de la zone linéaire de l'appareil à gouverner, non publiée dans l'article (qui ne donne que la
# vitesse de barre). Choisie de l'ordre de la précision de recopie usuelle d'un appareil à gouverner (≈ 0,5°) :
# assez étroite pour que la barre tourne à vitesse constante sur presque toute la course (écart à une loi à vitesse
# constante pure ≤ τ ≈ 0,21 s à 2,34 °/s), assez large pour que τ reste très supérieur au pas de 20 ms (RK4 stable
# et sans dépassement). Clé facultative de [[safrans]] : zone_lineaire_barre_deg.
ZONE_LINEAIRE_BARRE_DEG = 0.5

# ESTIME : borne de |β| pour les éq. (21) et (22) du safran unique équivalent (voir l'en-tête) : plage des essais
# captifs en dérive de la coque en eau profonde (Okuda et al. 2019, Conf. Proc. JASNAOE 29:477–482, § 4.1 ; 2021,
# fig. 5 a), les lissages de a_H et x′_H n'ayant été mesurés que sur |β| ≤ 10° (2021, fig. 4).
BETA_MAX_INTERACTIONS_DEG = 20.0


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
    nom: str | None = None   # 0.6.0 : ordre « barre_<nom> » (à défaut « barre ») ; None : ordre « barre »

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
        nom = section.get("nom")
        if nom is not None and not (isinstance(nom, str) and MOTIF_NOM.fullmatch(nom)):
            raise ValueError(f"[[safrans]] nom = {nom!r} : minuscules sans accent, chiffres et « _ » "
                             "attendus (pas de chiffre en tête)")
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
            nom=nom,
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
        # Safran nommé : le serveur développe « barre » en « barre_<nom> » dès la réception (noms_safrans) ; sans nom,
        # l'ordre « barre » (0.5.0, inchangé).
        return np.array([vitesse_barre(p, ordre if p.nom is None else ordre_barre(cmd, p.nom), actionneurs[nom])
                         for p, nom in zip(self.safrans, self.variables)])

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


# --- Safran unique équivalent (ESR) ---------------------------------------------------------------------
CLES_INTERACTION_SAFRAN = ("x_R_prime", "t_R", "a_H", "x_H_prime", "gamma_R_beta_R_negatif",
                           "gamma_R_beta_R_positif", "l_R_prime", "epsilon", "kappa", "f_alpha")
CLES_ESR = ("x_R_prime", "t_R", "variation_beta", "a_H0", "a_H_beta", "x_H0_prime", "x_H_beta_prime",
            "gamma_R", "l_R_prime", "epsilon", "kappa", "f_alpha")
CLES_ESR_FACULTATIVES = ("eta",)
CLES_VOLET = ("volet_corde", "volet_k_F", "volet_tau_eff", "alpha_decrochage_deg")
COMMANDE_BARRE = "barre"
PREFIXE_BARRE = "barre_"


def ordre_barre(cmd: Commandes, nom: str) -> float:
    """Barre ordonnée du safran <nom> (rad) : « barre_<nom> », à défaut « barre », sinon 0."""
    return float(cmd.valeur(PREFIXE_BARRE + nom, cmd.valeur(COMMANDE_BARRE)))


@dataclass(frozen=True)
class AppareilGouverner:
    """Un safran du modèle ESR : surface, hauteur, position et appareil à gouverner (angles en rad)."""

    A_R: float
    H_R: float
    y_R: float
    vitesse_barre: float     # ω (rad/s)
    barre_max: float         # δ_max (rad)
    tau: float               # constante de temps de la zone linéaire (s)
    nom: str | None = None   # 0.6.0 : ordre « barre_<nom> » (à défaut « barre ») ; None : ordre « barre »

    @classmethod
    def depuis_toml(cls, section: dict) -> AppareilGouverner:
        interdites = [cle for cle in CLES_INTERACTION_SAFRAN + CLES_VOLET + ("modele",) if cle in section]
        if interdites:
            raise ValueError(f"[[safrans]] avec [safran_equivalent] : {interdites} sans objet (coefficients "
                             "d'interaction dans [safran_equivalent] seulement ; volet et modele : safrans séparés)")
        vitesse = math.radians(float(section["vitesse_barre_deg_s"]))
        zone = math.radians(float(section.get("zone_lineaire_barre_deg", ZONE_LINEAIRE_BARRE_DEG)))
        if vitesse <= 0.0 or zone <= 0.0:
            raise ValueError("[[safrans]] vitesse_barre_deg_s et zone_lineaire_barre_deg doivent être > 0")
        A_R, H_R = float(section["A_R"]), float(section["H_R"])
        if not (A_R > 0.0 and H_R > 0.0):
            raise ValueError(f"[[safrans]] A_R = {A_R}, H_R = {H_R} : valeurs strictement positives attendues")
        nom = section.get("nom")
        if nom is not None and not (isinstance(nom, str) and MOTIF_NOM.fullmatch(nom)):
            raise ValueError(f"[[safrans]] nom = {nom!r} : minuscules sans accent, chiffres et « _ » "
                             "attendus (pas de chiffre en tête)")
        return cls(A_R=A_R, H_R=H_R, y_R=float(section.get("y_R", 0.0)), vitesse_barre=vitesse,
                   barre_max=math.radians(float(section["barre_max_deg"])), tau=zone / vitesse, nom=nom)


@dataclass(frozen=True)
class ParametresSafranEquivalent:
    """Coefficients du safran unique équivalent (Okuda et al. 2021, tableau 3), en SI (positions en m)."""

    A_R_total: float         # ΣA_R (m²) : 2·A_R de l'éq. (17)
    D_P: float               # diamètre des hélices (m), le même pour toutes
    eta: float               # η = D_P/H_R
    x_R: float               # x′_R·Lpp (m)
    t_R: float
    variation_beta: bool
    a_H0: float
    a_H_beta: float
    x_H0: float              # x′_H0·Lpp (m)
    x_H_beta: float          # x′_Hβ·Lpp (m par radian de |β|)
    gamma_R: float
    l_R_prime: float
    epsilon: float
    kappa: float
    f_alpha: float

    @classmethod
    def depuis_toml(cls, section: dict, appareils: tuple[AppareilGouverner, ...], donnees: dict
                    ) -> ParametresSafranEquivalent:
        manquantes = [cle for cle in CLES_ESR if cle not in section]
        if manquantes:
            raise ValueError(f"[safran_equivalent] incomplète, il manque {manquantes}")
        inconnues = sorted(set(section) - set(CLES_ESR) - set(CLES_ESR_FACULTATIVES))
        if inconnues:
            raise ValueError(f"[safran_equivalent] : clé(s) inconnue(s) {inconnues}")
        if not isinstance(section["variation_beta"], bool):
            raise ValueError(f"[safran_equivalent] variation_beta = {section['variation_beta']!r} : true ou false")
        helices = donnees.get("helices", [])
        if not helices:
            raise ValueError("[safran_equivalent] sans [[helices]] : l'éq. (20) moyenne J_P, K_T et u_P des hélices")
        diametres = {float(h["D_P"]) for h in helices}
        if len(diametres) != 1:
            raise ValueError(f"[safran_equivalent] : hélices de diamètres différents {sorted(diametres)}")
        D_P = diametres.pop()
        if "eta" in section:
            eta = float(section["eta"])
        else:
            hauteurs = {a.H_R for a in appareils}
            if len(hauteurs) != 1:
                raise ValueError(f"[safran_equivalent] : safrans de hauteurs différentes {sorted(hauteurs)}, "
                                 "donner eta")
            eta = D_P / hauteurs.pop()
        if not 0.0 < eta <= 1.0:
            raise ValueError(f"[safran_equivalent] η = {eta:.3f} hors de ]0, 1] : éq. (20) inapplicable")
        Lpp = float(donnees["dimensions"]["Lpp"])
        return cls(
            A_R_total=sum(a.A_R for a in appareils), D_P=D_P, eta=eta,
            x_R=float(section["x_R_prime"]) * Lpp, t_R=float(section["t_R"]),
            variation_beta=section["variation_beta"],
            a_H0=float(section["a_H0"]), a_H_beta=float(section["a_H_beta"]),
            x_H0=float(section["x_H0_prime"]) * Lpp, x_H_beta=float(section["x_H_beta_prime"]) * Lpp,
            gamma_R=float(section["gamma_R"]), l_R_prime=float(section["l_R_prime"]),
            epsilon=float(section["epsilon"]), kappa=float(section["kappa"]), f_alpha=float(section["f_alpha"]),
        )

    def interactions(self, beta: float) -> tuple[float, float]:
        """(a_H, x_H) : éq. (21) et (22) avec variation_beta, |β| borné à BETA_MAX_INTERACTIONS_DEG (ESTIME, voir
        l'en-tête) ; sinon a_H0 et x_H0 (Cal. (1))."""
        if not self.variation_beta:
            return self.a_H0, self.x_H0
        b = min(abs(beta), math.radians(BETA_MAX_INTERACTIONS_DEG))
        return self.a_H0 + self.a_H_beta * b, self.x_H0 + self.x_H_beta * b


class SafranEquivalent(ModuleBase):
    """Deux safrans (ou plus) braqués ensemble, efforts par le safran unique équivalent ; lit ctx["helices"]."""

    nom = "safrans"
    a_des_discrets = False

    def __init__(self, appareils: tuple[AppareilGouverner, ...], esr: ParametresSafranEquivalent,
                 Lpp: float) -> None:
        self.appareils = appareils
        self.esr = esr
        self.Lpp = Lpp
        self.variables = tuple(f"barre_reelle_{i}" for i in range(len(appareils)))

    def derivees(self, etat: EtatNavire, cmd: Commandes, ctx: Contexte) -> np.ndarray:
        ordre = float(cmd.valeur("barre"))
        actionneurs = ctx["actionneurs"]
        return np.array([vitesse_barre(p, ordre if p.nom is None else ordre_barre(cmd, p.nom), actionneurs[nom])
                         for p, nom in zip(self.appareils, self.variables)])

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
        p = self.esr

        barres = [actionneurs[nom] for nom in self.variables]
        delta = sum(barres) / len(barres)
        nombre = len(helices)
        u_P = sum(h["u_P"] for h in helices) / nombre
        T = sum(h["T"] for h in helices) / nombre
        u_R = vitesse_entree_longitudinale(p, u_P, T, rho)                    # éq. (20), voir l'en-tête
        beta_R_U = beta * U - p.l_R_prime * r * self.Lpp                       # β_R·U
        v_R = p.gamma_R * beta_R_U                                             # éq. (19)
        alpha_R = delta - math.atan2(v_R, u_R)                                 # éq. (18) (atan2 : u_R ≥ 0)
        U_R2 = u_R * u_R + v_R * v_R
        F_N = 0.5 * rho * p.A_R_total * U_R2 * p.f_alpha * math.sin(alpha_R)  # éq. (17)
        a_H, x_H = p.interactions(beta)                                        # éq. (21), (22)
        sin_d, cos_d = math.sin(delta), math.cos(delta)
        X_R = -(1.0 - p.t_R) * F_N * sin_d                                     # éq. (16)
        Y_R = -(1.0 + a_H) * F_N * cos_d
        N_R = -(p.x_R + a_H * x_H) * F_N * cos_d
        if U > 0.0:
            beta_R = beta_R_U / U
        else:
            beta_R = math.copysign(math.inf, beta_R_U) if beta_R_U != 0.0 else 0.0
        hors_domaine = (u <= 0.0 or any(h["hors_domaine"] for h in helices)
                        or (p.variation_beta and abs(beta) > math.radians(BETA_MAX_INTERACTIONS_DEG)))
        U_R = math.sqrt(U_R2)
        part = 1.0 / len(self.appareils)
        ctx["safrans"] = [{
            "delta": d, "u_R": u_R, "v_R": v_R, "U_R": U_R, "alpha_R": alpha_R, "beta_R": beta_R,
            "F_N": part * F_N, "X_R": part * X_R, "Y_R": part * Y_R, "N_R": part * N_R, "hors_domaine": hors_domaine,
        } for d in barres]
        J_P = [h["J_P"] for h in helices]
        K_T = [h["K_T"] for h in helices]
        ctx["safran_equivalent"] = {
            "delta": delta, "u_R": u_R, "v_R": v_R, "U_R": U_R, "alpha_R": alpha_R, "beta": beta, "beta_R": beta_R,
            "a_H": a_H, "x_H_prime": x_H / self.Lpp, "F_N": F_N, "X_R": X_R, "Y_R": Y_R, "N_R": N_R,
            "J_P": sum(J_P) / nombre, "K_T": sum(K_T) / nombre, "u_P": u_P, "T": T, "hors_domaine": hors_domaine,
        }
        return Efforts(X=X_R, Y=Y_R, N=N_R)


# --- Safrans séparés (0.6.0) ------------------------------------------------------------------------------
MODELE_SEPARES = "separes"
CLES_SEPARES = ("nom", "helice", "A_R", "H_R", "vitesse_barre_deg_s", "barre_max_deg") + CLES_ESR
CLES_SEPARES_FACULTATIVES = ("modele", "y_R", "eta", "zone_lineaire_barre_deg") + CLES_VOLET
# Écart admis entre y_R et le y_P de l'hélice du safran (arrondis d'écriture du navire.toml), en mètres.
TOLERANCE_ALIGNEMENT_M = 1e-6


def efficacite_volet(corde_relative: float) -> float:
    """τ de la plaque mince (borne haute de τ_eff) : (π − θ_f + sin θ_f)/π, cos θ_f = 2·c_f/c − 1 (voir l'en-tête)."""
    theta = math.acos(2.0 * corde_relative - 1.0)
    return (math.pi - theta + math.sin(theta)) / math.pi


@dataclass(frozen=True)
class ParametresSafranSepare:
    """Un safran séparé, dans le jet de son hélice : géométrie, appareil à gouverner, interactions (de l'ESR)
    appliquées à ce safran, volet ; SI (angles en rad, positions en m)."""

    nom: str
    helice: int
    D_P: float               # diamètre de son hélice (m), pour l'éq. (20)
    A_R: float
    H_R: float
    eta: float
    x_R: float
    y_R: float
    t_R: float
    variation_beta: bool
    a_H0: float
    a_H_beta: float
    x_H0: float
    x_H_beta: float
    gamma_R: float
    l_R_prime: float
    epsilon: float
    kappa: float
    f_alpha: float
    vitesse_barre: float
    barre_max: float
    tau: float
    gain_volet: float        # τ_eff·k_F (0 sans volet)
    alpha_decrochage: float  # α_s (rad) ; +∞ sans borne

    @classmethod
    def depuis_toml(cls, section: dict, donnees: dict) -> ParametresSafranSepare:
        manquantes = [cle for cle in CLES_SEPARES if cle not in section]
        if manquantes:
            raise ValueError(f"[[safrans]] modele « {MODELE_SEPARES} » : il manque {manquantes}")
        inconnues = sorted(set(section) - set(CLES_SEPARES) - set(CLES_SEPARES_FACULTATIVES))
        if inconnues:
            raise ValueError(f"[[safrans]] {section['nom']} : clé(s) inconnue(s) {inconnues}")
        nom = section["nom"]
        if not (isinstance(nom, str) and MOTIF_NOM.fullmatch(nom)):
            raise ValueError(f"[[safrans]] nom = {nom!r} : minuscules sans accent, chiffres et « _ » "
                             "attendus (pas de chiffre en tête)")
        if not isinstance(section["variation_beta"], bool):
            raise ValueError(f"[[safrans]] {nom} variation_beta = {section['variation_beta']!r} : true ou false")
        helices = donnees.get("helices", [])
        indice = section["helice"]
        if not (isinstance(indice, int) and not isinstance(indice, bool) and 0 <= indice < len(helices)):
            raise ValueError(f"[[safrans]] {nom} helice = {indice!r} : aucune hélice de cet indice dans [[helices]]")
        y_P = float(helices[indice]["y_P"])
        y_R = float(section.get("y_R", y_P))
        if abs(y_R - y_P) > TOLERANCE_ALIGNEMENT_M:
            raise ValueError(f"[[safrans]] {nom} : y_R = {y_R} m, safran séparé dans l'axe de son hélice "
                             f"(y_P = {y_P} m) attendu")
        D_P, A_R, H_R = float(helices[indice]["D_P"]), float(section["A_R"]), float(section["H_R"])
        if not (A_R > 0.0 and H_R > 0.0):
            raise ValueError(f"[[safrans]] {nom} : A_R = {A_R}, H_R = {H_R} : valeurs strictement positives attendues")
        eta = float(section["eta"]) if "eta" in section else D_P / H_R
        if not 0.0 < eta <= 1.0:
            raise ValueError(f"[[safrans]] {nom} η = {eta:.3f} hors de ]0, 1] : éq. (20) inapplicable")
        vitesse = math.radians(float(section["vitesse_barre_deg_s"]))
        zone = math.radians(float(section.get("zone_lineaire_barre_deg", ZONE_LINEAIRE_BARRE_DEG)))
        if vitesse <= 0.0 or zone <= 0.0:
            raise ValueError("[[safrans]] vitesse_barre_deg_s et zone_lineaire_barre_deg doivent être > 0")
        volet = [cle in section for cle in CLES_VOLET[:3]]
        if any(volet) and not all(volet):
            raise ValueError(f"[[safrans]] {nom} : volet_corde, volet_k_F et volet_tau_eff vont ensemble")
        gain = 0.0
        if all(volet):
            corde, k_F, tau_eff = (float(section[cle]) for cle in CLES_VOLET[:3])
            if not (0.0 < corde < 1.0 and k_F >= 0.0):
                raise ValueError(f"[[safrans]] {nom} : volet_corde dans ]0, 1[ et volet_k_F ≥ 0 attendus")
            tau_max = efficacite_volet(corde)
            if not 0.0 <= tau_eff <= tau_max:
                raise ValueError(f"[[safrans]] {nom} : volet_tau_eff = {tau_eff} hors de [0, {tau_max:.4f}] (plaque "
                                 f"mince, volet de corde relative {corde})")
            gain = tau_eff * k_F
        alpha_s = math.inf
        if "alpha_decrochage_deg" in section:
            alpha_s = math.radians(float(section["alpha_decrochage_deg"]))
            if not 0.0 < alpha_s <= 0.5 * math.pi:
                raise ValueError(f"[[safrans]] {nom} : alpha_decrochage_deg dans ]0, 90] attendu")
        Lpp = float(donnees["dimensions"]["Lpp"])
        return cls(
            nom=nom, helice=indice, D_P=D_P, A_R=A_R, H_R=H_R, eta=eta,
            x_R=float(section["x_R_prime"]) * Lpp, y_R=y_R, t_R=float(section["t_R"]),
            variation_beta=section["variation_beta"], a_H0=float(section["a_H0"]),
            a_H_beta=float(section["a_H_beta"]), x_H0=float(section["x_H0_prime"]) * Lpp,
            x_H_beta=float(section["x_H_beta_prime"]) * Lpp, gamma_R=float(section["gamma_R"]),
            l_R_prime=float(section["l_R_prime"]), epsilon=float(section["epsilon"]),
            kappa=float(section["kappa"]), f_alpha=float(section["f_alpha"]),
            vitesse_barre=vitesse, barre_max=math.radians(float(section["barre_max_deg"])), tau=zone / vitesse,
            gain_volet=gain, alpha_decrochage=alpha_s,
        )

    def interactions(self, beta: float) -> tuple[float, float]:
        """(a_H, x_H) : comme ParametresSafranEquivalent.interactions (éq. 21 et 22 de 2021, |β| borné)."""
        if not self.variation_beta:
            return self.a_H0, self.x_H0
        b = min(abs(beta), math.radians(BETA_MAX_INTERACTIONS_DEG))
        return self.a_H0 + self.a_H_beta * b, self.x_H0 + self.x_H_beta * b


class SafransSepares(ModuleBase):
    """Safrans séparés, chacun dans le jet de son hélice, à volet facultatif (voir l'en-tête) ; lit ctx["helices"]."""

    nom = "safrans"
    a_des_discrets = False

    def __init__(self, safrans: tuple[ParametresSafranSepare, ...], Lpp: float) -> None:
        noms = [p.nom for p in safrans]
        if len(set(noms)) != len(noms):
            raise ValueError(f"[[safrans]] : noms en double {noms}")
        self.safrans = safrans
        self.Lpp = Lpp
        self.noms_safrans = tuple(noms)
        self.variables = tuple(f"barre_reelle_{i}" for i in range(len(safrans)))

    def derivees(self, etat: EtatNavire, cmd: Commandes, ctx: Contexte) -> np.ndarray:
        actionneurs = ctx["actionneurs"]
        return np.array([vitesse_barre(p, ordre_barre(cmd, p.nom), actionneurs[nom])
                         for p, nom in zip(self.safrans, self.variables)])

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
        beta_hors_domaine = abs(beta) > math.radians(BETA_MAX_INTERACTIONS_DEG)

        publication = []
        X = Y = N = 0.0
        for p, nom in zip(self.safrans, self.variables):
            delta = actionneurs[nom]
            helice = helices[p.helice]
            u_R = vitesse_entree_longitudinale(p, helice["u_P"], helice["T"], rho)   # éq. (20), hélice du safran
            beta_R_U = beta * U - p.l_R_prime * r * self.Lpp                       # β_R·U
            v_R = p.gamma_R * beta_R_U                                             # éq. (19)
            alpha_R = delta - math.atan2(v_R, u_R)                                 # éq. (18) (atan2 : u_R ≥ 0)
            alpha_eff = alpha_R + p.gain_volet * delta                             # volet (ESTIME)
            decroche = abs(alpha_eff) > p.alpha_decrochage
            alpha_borne = math.copysign(p.alpha_decrochage, alpha_eff) if decroche else alpha_eff
            U_R2 = u_R * u_R + v_R * v_R
            F_N = 0.5 * rho * p.A_R * U_R2 * p.f_alpha * math.sin(alpha_borne)    # éq. (17), un safran
            a_H, x_H = p.interactions(beta)                                        # éq. (21), (22)
            sin_d, cos_d = math.sin(delta), math.cos(delta)
            X_R = -(1.0 - p.t_R) * F_N * sin_d                                     # éq. (16), safran par safran
            Y_R = -(1.0 + a_H) * F_N * cos_d
            N_R = -(p.x_R + a_H * x_H) * F_N * cos_d - p.y_R * X_R                 # + moment de X_R hors de l'axe
            X += X_R
            Y += Y_R
            N += N_R
            if U > 0.0:
                beta_R = beta_R_U / U
            else:
                beta_R = math.copysign(math.inf, beta_R_U) if beta_R_U != 0.0 else 0.0
            publication.append({
                "delta": delta, "u_R": u_R, "v_R": v_R, "U_R": math.sqrt(U_R2), "alpha_R": alpha_R,
                "alpha_effectif": alpha_eff, "beta_R": beta_R, "a_H": a_H, "x_H_prime": x_H / self.Lpp,
                "F_N": F_N, "X_R": X_R, "Y_R": Y_R, "N_R": N_R, "decroche": decroche,
                "hors_domaine": u <= 0.0 or helice["hors_domaine"] or (p.variation_beta and beta_hors_domaine),
            })
        ctx["safrans"] = publication
        return Efforts(X=X, Y=Y, N=N)


def creer(donnees: dict) -> Safrans | SafranEquivalent | SafransSepares | None:
    """Module safrans du navire, ou None si navire.toml n'a pas de [[safrans]].

    Avec une section [safran_equivalent] : modèle à safran unique équivalent (voir l'en-tête) ; avec
    modele = "separes" dans chaque [[safrans]] : safrans séparés (0.6.0) ; sinon un modèle MMG par safran (KVLCC2,
    inchangé).
    """
    sections = donnees.get("safrans")
    if not sections:
        if "safran_equivalent" in donnees:
            raise ValueError("[safran_equivalent] sans [[safrans]] : aucun appareil à gouverner")
        return None
    Lpp = float(donnees["dimensions"]["Lpp"])
    modeles = {s.get("modele") for s in sections}
    if MODELE_SEPARES in modeles:
        if modeles != {MODELE_SEPARES}:
            raise ValueError(f"[[safrans]] : modele = « {MODELE_SEPARES} » sur tous les safrans ou sur aucun")
        if "safran_equivalent" in donnees:
            raise ValueError(f"[[safrans]] modele « {MODELE_SEPARES} » : coefficients dans chaque [[safrans]], sans "
                             "[safran_equivalent]")
        return SafransSepares(tuple(ParametresSafranSepare.depuis_toml(s, donnees) for s in sections), Lpp)
    inconnus = modeles - {None}
    if inconnus:
        raise ValueError(f"[[safrans]] modele = {sorted(map(str, inconnus))} inconnu (attendu : « {MODELE_SEPARES} » "
                         "ou rien)")
    if "safran_equivalent" in donnees:
        appareils = tuple(AppareilGouverner.depuis_toml(s) for s in sections)
        esr = ParametresSafranEquivalent.depuis_toml(donnees["safran_equivalent"], appareils, donnees)
        return SafranEquivalent(appareils, esr, Lpp)
    return Safrans(tuple(ParametresSafran.depuis_toml(s, donnees) for s in sections), Lpp)

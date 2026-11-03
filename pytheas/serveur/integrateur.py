# ETDEL © 2026 — intégrateur RK4 6DDL : cinématique, équations du mouvement (§ 5.2), degrés de liberté gelés
"""Intégration d'un navire sur un pas fixe par Runge-Kutta d'ordre 4.

Vecteur intégré : x = (eta[6], nu[6], actionneurs[k]).

Équations du mouvement (§ 5.2 ; Fossen 2011, chap. 3) : corps rigide sur la vitesse fond ν,
masse ajoutée et hydrodynamique sur la vitesse relative à l'eau ν_r = ν − ν_c :

    M_RB·ν̇ + C_RB(ν)·ν + M_A·ν̇_r + C_A*(ν_r)·ν_r = τ

C_A* ne garde que les termes du MMG (−m_y·v_r·r en X, +m_x·u_r·r en Y) : pas de moment de Munk explicite,
il est contenu dans N′_v. Pour un courant constant dans le repère de calcul, ν̇_c = −ω × ν_c
(en 3DDL : u̇_c = r·v_c, v̇_c = −r·u_c). D'où :

    (M_RB + M_A)·ν̇ = τ − C_RB(ν)·ν − C_A*(ν_r)·ν_r + M_A·ν̇_c

Les degrés de liberté gelés ont des dérivées et des valeurs exactement nulles (§ 5.1) : seules les lignes
des degrés actifs sont résolues.

Repère des vitesses en 4DDL (J3) : tant que le pilonnement et le tangage sont gelés (3DDL et 4DDL), ν est exprimé dans
le repère navire **horizontal** (Hamamoto & Kim 1993), qui suit le cap mais pas la gîte : c'est celui du MMG à 4DDL
d'Okuda et al. (2019, § 2.1, « 船体水面固定座標系 ») et de Yasukawa et al. (2019), dans lequel sont identifiées les
dérivées en φ. Cinématique : ṅ = u·cos ψ_g − v·sin ψ_g, ė = u·sin ψ_g + v·cos ψ_g, φ̇ = p, ψ̇_g = r ; le courant
est ramené dans ce repère par la seule rotation de cap. Les équations du corps rigide (C_RB, M_RB en O) redonnent
alors exactement l'éq. (5) de 2019A, et l'invariance en courant uniforme (§ 5.2) reste exacte (en repère gîté, la
composante verticale du courant, w_c = sin φ·(…), serait perdue par le pilonnement gelé). En 3DDL, φ = 0 : mêmes
opérations, au bit près, qu'avant J3. Avec le pilonnement ou le tangage actifs (J13), repère navire complet (Euler zyx).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Sequence

import numpy as np

from pytheas.commun.types import (
    DDL_3, PILONNEMENT, ROULIS, TANGAGE, Commandes, Contexte, EnvironnementLocal, EtatNavire, ModuleForces,
)


# --- Masses -------------------------------------------------------------------------------------
def _antisymetrique(a: np.ndarray) -> np.ndarray:
    """S(a), telle que S(a)·b = a × b."""
    return np.array([[0.0, -a[2], a[1]], [a[2], 0.0, -a[0]], [-a[1], a[0], 0.0]])


@dataclass(frozen=True)
class MassesNavire:
    """Masses du corps rigide (réduites à O) et masses ajoutées d'un navire."""

    masse: float               # m (kg)
    r_g: np.ndarray            # (x_G, y_G, z_G) (m), repère navire
    I_o: np.ndarray            # tenseur d'inertie en O (kg·m²)
    M_RB: np.ndarray           # matrice de masse du corps rigide 6×6, en O
    M_A: np.ndarray            # matrice de masse ajoutée 6×6

    @classmethod
    def depuis(cls, masse: float, r_g: Sequence[float], I_g: np.ndarray,
               M_A: np.ndarray | None = None) -> MassesNavire:
        """M_RB en O à partir de la masse, de G et du tenseur d'inertie en G (Fossen 2011, chap. 3).

        M_RB = [[m·I₃, −m·S(r_g)], [m·S(r_g), I_o]], avec I_o = I_g − m·S(r_g)² (théorème de Huygens).
        """
        r_g = np.asarray(r_g, dtype=float)
        S = _antisymetrique(r_g)
        I_o = np.asarray(I_g, dtype=float) - masse * S @ S
        M_RB = np.block([[masse * np.eye(3), -masse * S], [masse * S, I_o]])
        M_A = np.zeros((6, 6)) if M_A is None else np.asarray(M_A, dtype=float)
        return cls(masse, r_g, I_o, M_RB, M_A)

    @classmethod
    def depuis_navire(cls, donnees: dict, ddl_actifs: Sequence[int] = DDL_3,
                      M_A: np.ndarray | None = None) -> MassesNavire:
        """Masses du corps rigide à partir d'un navire.toml lu par `pytheas.commun.bibliotheque.lire_navire`.

        m = ρ·∇ ; I_zG = m·(k_zz·Lpp)², I_xG = m·(k_xx·B)², I_yG = m·(k_yy·Lpp)². Les grandeurs qui ne servent
        qu'aux degrés de liberté gelés peuvent manquer : elles n'entrent dans aucune ligne résolue.
        """
        dim, mas = donnees["dimensions"], donnees["masse"]
        masse = mas["masse_volumique_eau"] * dim["deplacement_volume"]
        actifs = set(ddl_actifs)
        besoins = {"z_G": actifs & {PILONNEMENT, ROULIS, TANGAGE}, "k_xx": actifs & {ROULIS},
                   "k_yy": actifs & {TANGAGE}}
        manquantes = [cle for cle, ddl in besoins.items() if ddl and cle not in mas]
        if manquantes:
            raise ValueError(f"[masse] : {manquantes} exigés par les degrés de liberté actifs {sorted(actifs)}")
        I_g = np.diag([
            masse * (mas.get("k_xx", 0.0) * dim["B"]) ** 2,
            masse * (mas.get("k_yy", 0.0) * dim["Lpp"]) ** 2,
            masse * (mas["k_zz"] * dim["Lpp"]) ** 2,
        ])
        r_g = (mas["x_G"], mas.get("y_G", 0.0), mas.get("z_G", 0.0))
        return cls.depuis(masse, r_g, I_g, M_A)


# --- Modèle d'un navire -------------------------------------------------------------------------
@dataclass
class ModeleNavire:
    """Ce qui ne change pas pendant une simulation : masses, modules ordonnés, degrés de liberté actifs."""

    masses: MassesNavire
    modules: Sequence[ModuleForces] = ()      # déjà dans l'ordre du registre (pytheas.serveur.physique)
    ddl_actifs: tuple[int, ...] = DDL_3
    dynamique: bool = True                     # False : cinématique seule, ν imposé constant (essais)
    # Équipements nommés de navire.toml (0.5.0, `pytheas.serveur.navire`) : noms des hélices ([[helices]] nom ; () pour
    # une hélice sans nom) et des propulseurs latéraux ([[propulseurs]] nom) ; 0.6.0 : noms des hélices à pas variable
    # (type = "CPP", parmi noms_helices) et des safrans ([[safrans]] nom ; () pour des safrans sans nom). Le monde et
    # le serveur en tirent les commandes regime_<nom>, pas_<nom>, drapeau_<nom>, barre_<nom> et propulseur_<nom>
    # (`pytheas.serveur.commandes`) ; l'intégration n'en dépend pas.
    noms_helices: tuple[str, ...] = ()
    noms_propulseurs: tuple[str, ...] = ()
    noms_helices_pas_variable: tuple[str, ...] = ()
    noms_safrans: tuple[str, ...] = ()

    # Calculé à la construction.
    ddl_geles: tuple[int, ...] = field(init=False)
    variables: tuple[str, ...] = field(init=False)
    _tranches: list[slice] = field(init=False, repr=False)
    _M_inv_actif: np.ndarray = field(init=False, repr=False)
    _actifs: np.ndarray = field(init=False, repr=False)
    _geles: np.ndarray = field(init=False, repr=False)
    _avec_discrets: bool = field(init=False, repr=False)
    repere_horizontal: bool = field(init=False)   # J3 : pilonnement et tangage gelés (voir l'en-tête)

    def __post_init__(self) -> None:
        self.noms_helices = tuple(self.noms_helices)
        self.noms_propulseurs = tuple(self.noms_propulseurs)
        self.noms_helices_pas_variable = tuple(self.noms_helices_pas_variable)
        self.noms_safrans = tuple(self.noms_safrans)
        self.ddl_actifs = tuple(sorted(set(self.ddl_actifs)))
        self.ddl_geles = tuple(i for i in range(6) if i not in self.ddl_actifs)
        self._actifs = np.array(self.ddl_actifs, dtype=int)
        self._geles = np.array(self.ddl_geles, dtype=int)
        self.repere_horizontal = PILONNEMENT not in self.ddl_actifs and TANGAGE not in self.ddl_actifs
        M = self.masses.M_RB + self.masses.M_A
        self._M_inv_actif = np.linalg.inv(M[np.ix_(self._actifs, self._actifs)])
        variables: list[str] = []
        self._tranches = []
        for module in self.modules:
            debut = len(variables)
            variables.extend(module.variables)
            self._tranches.append(slice(debut, len(variables)))
        if len(set(variables)) != len(variables):
            raise ValueError(f"variables d'actionneurs déclarées deux fois : {variables}")
        self.variables = tuple(variables)
        self._avec_discrets = any(getattr(m, "a_des_discrets", True) for m in self.modules)

    def etat_initial(self, eta: Sequence[float] | None = None, nu: Sequence[float] | None = None,
                     actionneurs: Sequence[float] | None = None) -> EtatNavire:
        """État de départ cohérent avec le modèle : degrés de liberté gelés mis exactement à zéro."""
        etat = EtatNavire(
            np.zeros(6) if eta is None else np.array(eta, dtype=float),
            np.zeros(6) if nu is None else np.array(nu, dtype=float),
            np.zeros(len(self.variables)) if actionneurs is None else np.array(actionneurs, dtype=float),
        )
        if etat.actionneurs.shape != (len(self.variables),):
            raise ValueError(f"{len(self.variables)} actionneurs attendus : {self.variables}")
        etat.eta[self._geles] = 0.0
        etat.nu[self._geles] = 0.0
        return etat


# --- Cinématique --------------------------------------------------------------------------------
def matrice_rotation(phi: float, theta: float, psi: float) -> np.ndarray:
    """R = Rz(ψ)·Ry(θ)·Rx(φ), du repère navire vers le repère de calcul (Fossen 2011, chap. 2)."""
    cf, sf = math.cos(phi), math.sin(phi)
    ct, st = math.cos(theta), math.sin(theta)
    cp, sp = math.cos(psi), math.sin(psi)
    return np.array([
        [cp * ct, -sp * cf + cp * st * sf, sp * sf + cp * cf * st],
        [sp * ct, cp * cf + sf * st * sp, -cp * sf + st * sp * cf],
        [-st, ct * sf, ct * cf],
    ])


def angles_repere(modele: ModeleNavire, eta: np.ndarray) -> tuple[float, float, float]:
    """(φ, θ, ψ_g) de la rotation du repère des vitesses vers le repère de calcul : φ = 0 en repère horizontal
    (pilonnement et tangage gelés, voir l'en-tête), sinon les angles d'Euler de l'état."""
    if modele.repere_horizontal:
        return 0.0, float(eta[4]), float(eta[5])
    return float(eta[3]), float(eta[4]), float(eta[5])


def derivee_eta(eta: np.ndarray, nu: np.ndarray) -> np.ndarray:
    """η̇ = J(η)·ν (Fossen 2011, chap. 2) ; à plat : ṅ = u·cos ψ − v·sin ψ, ė = u·sin ψ + v·cos ψ, ψ̇ = r."""
    phi, theta, psi = eta[3], eta[4], eta[5]
    R = matrice_rotation(phi, theta, psi)
    cf, sf = math.cos(phi), math.sin(phi)
    ct, tt = math.cos(theta), math.tan(theta)
    p, q, r = nu[3], nu[4], nu[5]
    sortie = np.empty(6)
    sortie[0:3] = R @ nu[0:3]
    sortie[3] = p + sf * tt * q + cf * tt * r
    sortie[4] = cf * q - sf * r
    sortie[5] = (sf * q + cf * r) / ct
    return sortie


# --- Dynamique ----------------------------------------------------------------------------------
def _efforts_corps_rigide(masses: MassesNavire, nu: np.ndarray) -> np.ndarray:
    """C_RB(ν)·ν, paramétrage indépendant de la vitesse linéaire (Fossen 2011, chap. 3).

    Forces : m·ω×v − m·ω×(r_g×ω) ; moments : m·r_g×(ω×v) − (I_o·ω)×ω.
    En 3DDL : (−m·(v·r + x_G·r²), m·u·r, m·x_G·u·r), comme au § 5.2.
    """
    m = masses.masse
    xg, yg, zg = masses.r_g.tolist()
    u, v, w, p, q, r = nu.tolist()
    (I11, I12, I13), (I21, I22, I23), (I31, I32, I33) = masses.I_o.tolist()
    # Produits vectoriels écrits en scalaires : np.cross coûte plus cher que le calcul sur 3 composantes.
    a1, a2, a3 = _vectoriel(p, q, r, u, v, w)                        # ω × v
    b1, b2, b3 = _vectoriel(p, q, r, *_vectoriel(xg, yg, zg, p, q, r))  # ω × (r_g × ω)
    c1, c2, c3 = _vectoriel(xg, yg, zg, a1, a2, a3)                  # r_g × (ω × v)
    d1, d2, d3 = _vectoriel(I11 * p + I12 * q + I13 * r, I21 * p + I22 * q + I23 * r,
                            I31 * p + I32 * q + I33 * r, p, q, r)    # (I_o·ω) × ω
    return np.array([m * (a1 - b1), m * (a2 - b2), m * (a3 - b3), m * c1 - d1, m * c2 - d2, m * c3 - d3])


def _vectoriel(a1: float, a2: float, a3: float, b1: float, b2: float, b3: float) -> tuple[float, float, float]:
    """a × b sur des scalaires."""
    return a2 * b3 - a3 * b2, a3 * b1 - a1 * b3, a1 * b2 - a2 * b1


def _efforts_masse_ajoutee(masses: MassesNavire, nu: np.ndarray, nu_r: np.ndarray) -> np.ndarray:
    """C_A*(ν_r)·ν_r limité aux termes du MMG (§ 5.2) : −m_y·v_r·r en X, +m_x·u_r·r en Y."""
    m_x, m_y = masses.M_A[0, 0], masses.M_A[1, 1]
    r = nu[5]
    sortie = np.zeros(6)
    sortie[0] = -m_y * nu_r[1] * r
    sortie[1] = m_x * nu_r[0] * r
    return sortie


def efforts_par_module(modele: ModeleNavire, etat: EtatNavire, cmd: Commandes,
                       env: EnvironnementLocal) -> dict[str, tuple[float, ...]]:
    """J12 (mode labo, poste instructeur) : efforts (X, Y, Z, K, M, N) de chaque module, dans l'ordre du registre, avec
    le même contexte que `evaluer` (fonction pure, sans effet sur la simulation)."""
    angles = angles_repere(modele, etat.eta)
    R = matrice_rotation(*angles)
    nu_c = np.zeros(6)
    nu_c[0:3] = R.T @ env.courant_milieu
    ctx: Contexte = {"nu_r": etat.nu - nu_c, "nu_c": nu_c,
                     "actionneurs": dict(zip(modele.variables, etat.actionneurs.tolist()))}
    return {module.nom: tuple(float(x) for x in module.efforts(etat, env, cmd, ctx)) for module in modele.modules}


def evaluer(modele: ModeleNavire, etat: EtatNavire, cmd: Commandes, env: EnvironnementLocal
            ) -> tuple[np.ndarray, Contexte]:
    """Dérivée ẋ = (η̇, ν̇, ȧ) de l'état, et le contexte rempli par les modules."""
    eta, nu = etat.eta, etat.nu
    angles = angles_repere(modele, eta)
    R = matrice_rotation(*angles)
    nu_c = np.zeros(6)
    nu_c[0:3] = R.T @ env.courant_milieu          # courant (repère de calcul) exprimé dans le repère navire
    nu_r = nu - nu_c
    ctx: Contexte = {
        "nu_r": nu_r,
        "nu_c": nu_c,
        "actionneurs": dict(zip(modele.variables, etat.actionneurs.tolist())),
    }

    # Efforts, dans l'ordre du registre ; puis dérivées des actionneurs (elles peuvent lire tout ctx).
    tau = np.zeros(6)
    for module in modele.modules:
        tau += module.efforts(etat, env, cmd, ctx)
    derivee_actionneurs = np.empty(len(modele.variables))
    for module, tranche in zip(modele.modules, modele._tranches):
        if tranche.stop > tranche.start:
            derivee_actionneurs[tranche] = module.derivees(etat, cmd, ctx)

    derivee = np.empty(12 + len(modele.variables))
    if modele.repere_horizontal and eta[3] != 0.0:   # 4DDL gîté : cinématique du repère horizontal (φ̇ = p, ψ̇ = r)
        derivee[0:6] = derivee_eta(np.array([eta[0], eta[1], eta[2], 0.0, eta[4], eta[5]]), nu)
    else:
        derivee[0:6] = derivee_eta(eta, nu)
    if modele.dynamique:
        masses = modele.masses
        nu_c_point = np.zeros(6)
        nu_c_point[0:3] = _vectoriel(*nu_c[0:3].tolist(), *nu[3:6].tolist())   # −ω × ν_c = ν_c × ω
        second_membre = (tau - _efforts_corps_rigide(masses, nu) - _efforts_masse_ajoutee(masses, nu, nu_r)
                         + masses.M_A @ nu_c_point)
        nu_point = np.zeros(6)
        nu_point[modele._actifs] = modele._M_inv_actif @ second_membre[modele._actifs]
        derivee[6:12] = nu_point
    else:
        derivee[6:12] = 0.0
    derivee[modele._geles] = 0.0                  # η̇ des degrés gelés
    derivee[12:] = derivee_actionneurs
    ctx["tau"] = tau
    return derivee, ctx


def _etat_depuis(x: np.ndarray, etat: EtatNavire) -> EtatNavire:
    return EtatNavire(x[0:6], x[6:12], x[12:], etat.discrets, etat.aleas)


def pas_rk4(modele: ModeleNavire, etat: EtatNavire, cmd: Commandes, env: EnvironnementLocal,
            dt: float) -> EtatNavire:
    """Un pas de RK4 classique, puis la mise à jour discrète des modules. Fonction pure : `etat` n'est pas modifié.

    Les commandes et l'environnement local sont tenus constants pendant le pas (appliqués au début du pas, § 4.8).
    """
    x0 = np.concatenate((etat.eta, etat.nu, etat.actionneurs))
    k1, _ = evaluer(modele, etat, cmd, env)
    k2, _ = evaluer(modele, _etat_depuis(x0 + 0.5 * dt * k1, etat), cmd, env)
    k3, _ = evaluer(modele, _etat_depuis(x0 + 0.5 * dt * k2, etat), cmd, env)
    k4, _ = evaluer(modele, _etat_depuis(x0 + dt * k3, etat), cmd, env)
    x1 = x0 + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)

    suivant = EtatNavire(x1[0:6].copy(), x1[6:12].copy(), x1[12:].copy(), dict(etat.discrets), etat.aleas)
    if modele._avec_discrets:
        _, ctx = evaluer(modele, suivant, cmd, env)
        for module in modele.modules:
            if getattr(module, "a_des_discrets", True):
                suivant.discrets.update(module.maj_discrete(suivant, cmd, ctx))
    return suivant

# ETDEL © 2026 — banc d'essais : contrôles des navires à deux lignes d'arbres et à propulseur latéral
"""Contrôles propres à l'étape bi-hélice (contrat 0.5.0, § 3, lot V), le navire restant une boîte noire.

Le navire n'est connu que par les interfaces du contrat : ordres `regime_<nom>` par ligne d'arbres et
`propulseur_<nom>` (fraction de −1 à +1, > 0 pousse l'étrave sur tribord), actionneur `propulseur_<nom>`,
contexte publié `ctx["helices"]` (T de chaque hélice) et `ctx["propulseurs"]` (Fn…), efforts de chaque module
(`manoeuvres.efforts_par_module`). Les valeurs attendues viennent des publications (`references`), jamais du
code ni du navire.toml testés.

- **Une seule ligne d'arbres en avant** (l'autre stoppée, barre à zéro) depuis la route droite établie : le navire
  abat du côté de la ligne stoppée (la poussée de la ligne restée en avant, appliquée à son ordonnée, donne
  N = −y·X : ligne bâbord seule, y = −y_P, N > 0, abattée sur tribord).
- **Moment des hélices** : N_P = (1 − t_P)·(T_bâbord − T_tribord)·y_P et X_P = (1 − t_P)·(T_bâbord + T_tribord)
  (Okuda et al. 2021, éq. 11, indice 1 tribord, 2 bâbord, y_P ordonnée de l'arbre tribord), avec t_P et y_P
  publiés et les poussées publiées dans le contexte ; en route droite, les poussées sont aussi recalculées sur les
  K_T publiés par bord (2019A) et le sillage du jeu B (2021, éq. 15).
- **Propulseur latéral à l'arrêt** : montée de la poussée, signes (Y, N, abattée), proportionnalité à
  ordre·|ordre|, accélérations initiales comparées à la solution des équations du mouvement (§ 5.2) au repos,
  vitesse de rotation après 60 s ; **réduction avec la vitesse** (f_X, f_Y, f_N de Yasukawa et al. 2011).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from pytheas.banc_essais import references
from pytheas.banc_essais.manoeuvres import (
    G_NORMALE, Enregistrement, PointAutopropulsion, efforts_par_module, etablir_actionneurs, ordres_regime,
    simuler_programme,
)
from pytheas.commun.types import Commandes, EnvironnementLocal
from pytheas.serveur.integrateur import ModeleNavire, evaluer
from pytheas.serveur.monde import PAS_NOMINAL

MODULE_HELICES = "helices"
MODULE_PROPULSEURS = "propulseurs_lateraux"


# --- Une seule ligne d'arbres ------------------------------------------------------------------------
@dataclass
class LigneSeule:
    ligne_stoppee: str
    rec: Enregistrement
    duree_adim: float

    @property
    def r_fin(self) -> float:
        return float(self.rec.nu[-1, 5])

    @property
    def delta_psi(self) -> float:
        return float(self.rec.psi[-1] - self.rec.psi[0])


def essai_ligne_seule(modele: ModeleNavire, point: PointAutopropulsion, U0: float, Lpp: float,
                      ligne_stoppee: str, dt: float = PAS_NOMINAL, env: EnvironnementLocal | None = None,
                      duree_adim: float = 10.0) -> LigneSeule:
    """Depuis la route droite établie à U₀ (deux lignes au régime d'autopropulsion), la ligne `ligne_stoppee` est
    stoppée (régime ordonné 0) à t = 0, l'autre garde son régime, barre à zéro ; durée duree_adim·Lpp/U₀."""
    if ligne_stoppee not in point.helices:
        raise ValueError(f"ligne « {ligne_stoppee} » inconnue : {point.helices}")
    regimes = {nom: (0.0 if nom == ligne_stoppee else point.regime) for nom in point.helices}
    programme = [(0.0, {"barre": 0.0, **ordres_regime(point.helices, regimes)})]
    rec = simuler_programme(modele, point.etat, programme, duree_adim * Lpp / U0, dt, env, U0, Lpp,
                            point.regime, essai=f"ligne {ligne_stoppee} stoppée")
    return LigneSeule(ligne_stoppee, rec, duree_adim)


# --- Moment des hélices N_P --------------------------------------------------------------------------
@dataclass
class ControleNP:
    regimes: dict[str, float]           # tr/s par ligne
    poussees: dict[str, float]          # N, publiées dans ctx["helices"]
    poussees_publiees: dict[str, float]  # N, recalculées sur les K_T publiés (route droite)
    X_P: float                          # efforts du module « helices » (N, N·m)
    Y_P: float
    N_P: float
    X_P_attendu: float                  # (1 − t_P)(T_bd + T_td), poussées du contexte
    N_P_attendu: float                  # (1 − t_P)(T_bd − T_td)·y_P, poussées du contexte
    N_P_publie: float                   # même formule, poussées recalculées sur les K_T publiés


def controle_N_P(modele: ModeleNavire, point: PointAutopropulsion, U0: float, regimes: dict[str, float],
                 donnees: references.DonneesFerry, env: EnvironnementLocal | None = None) -> ControleNP:
    """Efforts des hélices en route droite à U₀ (v = r = 0, barre 0) sous des régimes par ligne donnés.

    Contrat 0.5.0 § 2.1 : y_P > 0 à tribord ; noms « babord » et « tribord ». Les régimes sont ordonnés et les
    actionneurs établis à vitesse tenue constante (`etablir_actionneurs`).
    """
    env = env or EnvironnementLocal()
    cmd = Commandes({"barre": 0.0, **ordres_regime(point.helices, regimes)})
    etat = etablir_actionneurs(modele, point.etat, cmd, env)
    efforts, ctx = efforts_par_module(modele, etat, cmd, env)
    e = efforts[MODULE_HELICES]
    poussees = {nom: float(ctx["helices"][i]["T"]) for i, nom in enumerate(point.helices)}
    T_bd, T_td = poussees["babord"], poussees["tribord"]
    t_P, y_P = references.T_P_FERRY, donnees.y_P
    rho = env.masse_volumique_eau
    w_max, beta_max, C0 = references.SILLAGE_JEU_B
    u_a = U0 * (1.0 - w_max * math.exp(C0 * beta_max ** 2))           # route droite : β_P = 0 (éq. 15)
    publiees = {}
    for nom, k in (("tribord", references.K_T_TRIBORD), ("babord", references.K_T_BABORD)):
        n, D = regimes[nom], donnees.D_P
        # T = ρ·n²·D⁴·K_T(J), J = u_a/(n·D), écrit sans division : ρ·D²·(k0·n²·D² + k1·n·D·u_a + k2·u_a²)
        publiees[nom] = rho * D * D * (k[0] * n * n * D * D + k[1] * n * D * u_a + k[2] * u_a * u_a)
    return ControleNP(dict(regimes), poussees, publiees, e.X, e.Y, e.N,
                      (1.0 - t_P) * (T_bd + T_td), (1.0 - t_P) * (T_bd - T_td) * y_P,
                      (1.0 - t_P) * (publiees["babord"] - publiees["tribord"]) * y_P)


# --- Propulseur latéral --------------------------------------------------------------------------------
@dataclass
class PointReduction:
    Fn: float
    X: float                  # N, efforts du module propulseurs_lateraux, ordre +1 établi, route droite
    Y: float
    N: float
    X_ordre_negatif: float    # N, même point, ordre −1 (information)


@dataclass
class EssaiPropulseur:
    nom: str
    indice: int                           # dans [[propulseurs]]
    x_attendu: float                      # m, x′ publié·Lpp
    T_attendue: float                     # N, poussée maximale ESTIME du contrat
    rotation: Enregistrement              # à l'arrêt, ordre +1 à t = 0
    temps_montee: float | None            # s pour que l'ordre réel atteigne 0,999
    X0: float = math.nan                  # efforts au repos, ordre +1 établi (N, N·m)
    Y0: float = math.nan
    N0: float = math.nan
    Y_moitie: float = math.nan            # ordre +0,5 établi
    Y_oppose: float = math.nan            # ordre −1 établi
    N_oppose: float = math.nan
    v_point0: float = math.nan            # accélérations au repos, ordre +1 établi (tous modules)
    r_point0: float = math.nan
    v_point0_attendu: float = math.nan    # solution des équations du mouvement au repos (§ 5.2), données publiées
    r_point0_attendu: float = math.nan
    reduction: list[PointReduction] = field(default_factory=list)

    @property
    def r_60(self) -> float:
        """Vitesse de rotation (rad/s) au bout de l'enregistrement (60 s)."""
        return float(self.rotation.nu[-1, 5])


def accelerations_au_repos(Y: float, N: float, donnees: references.DonneesFerry, rho: float) -> tuple[float, float]:
    """v̇ et ṙ au repos sous un effort latéral Y et un moment N (u = v = r = 0, tous les efforts de vitesse nuls).

    Équations du § 5.2 au repos : (m + m_y)·v̇ + m·x_G·ṙ = Y ; m·x_G·v̇ + (I_zG + m·x_G² + J_z)·ṙ = N, avec m = ρ∇,
    m_y et J_z du jeu B (2021, Tableau 3, BEM), I_zG = m·(k_zz·L)², k_zz/L = 0,25 (2021, § 5.1).
    """
    L, d = donnees.Lpp, donnees.d
    m = rho * donnees.volume
    m_y = references.M_Y_PRIME_FERRY * 0.5 * rho * L * L * d
    J_z = references.J_Z_PRIME_FERRY * 0.5 * rho * L ** 4 * d
    I_zG = m * (references.K_ZZ_FERRY * L) ** 2
    a11, a12, a22 = m + m_y, m * donnees.x_G, I_zG + m * donnees.x_G ** 2 + J_z
    det = a11 * a22 - a12 * a12
    return (Y * a22 - a12 * N) / det, (a11 * N - a12 * Y) / det


def essai_propulseur(modele: ModeleNavire, helices: tuple[str, ...], nom: str, indice: int,
                     donnees: references.DonneesFerry, Lpp: float, env: EnvironnementLocal | None = None,
                     dt: float = PAS_NOMINAL, duree: float = 60.0,
                     nombres_de_Froude: tuple[float, ...] = (0.05, 0.1, 0.2), regime_par_vitesse: float = 0.0
                     ) -> EssaiPropulseur:
    """Propulseur latéral `nom` : à l'arrêt (hélices stoppées, barre 0), puis en route droite à plusieurs Fn.

    `regime_par_vitesse` (tr/s par m/s) : régime des hélices en route droite à U (U·regime_par_vitesse), pour que
    les hélices tournent comme en route ; seuls les efforts du module propulseurs_lateraux sont lus.
    """
    env = env or EnvironnementLocal()
    ordre_nom = f"propulseur_{nom}"
    stop = {"barre": 0.0, **ordres_regime(helices, 0.0)}
    repos = modele.etat_initial()
    rec = simuler_programme(modele, repos, [(0.0, {**stop, ordre_nom: 1.0})], duree, dt, env,
                            essai=f"propulseur {nom} à l'arrêt")
    reel = rec.actionneur(ordre_nom)
    atteint = np.flatnonzero(reel >= 0.999)
    resultat = EssaiPropulseur(nom, indice, references.X_PRIME_ETRAVE * Lpp, references.POUSSEE_ETRAVE_N, rec,
                               None if atteint.size == 0 else float(rec.t[atteint[0]]))

    def au_repos(ordre: float):
        cmd = Commandes({**stop, ordre_nom: ordre})
        etat = etablir_actionneurs(modele, repos, cmd, env, dt)
        efforts, ctx = efforts_par_module(modele, etat, cmd, env)
        return efforts[MODULE_PROPULSEURS], etat, cmd

    e, etat, cmd = au_repos(1.0)
    resultat.X0, resultat.Y0, resultat.N0 = e.X, e.Y, e.N
    derivee, _ = evaluer(modele, etat, cmd, env)
    resultat.v_point0, resultat.r_point0 = float(derivee[7]), float(derivee[11])
    resultat.v_point0_attendu, resultat.r_point0_attendu = accelerations_au_repos(
        resultat.T_attendue, resultat.T_attendue * resultat.x_attendu, donnees, env.masse_volumique_eau)
    resultat.Y_moitie = au_repos(0.5)[0].Y
    e_oppose = au_repos(-1.0)[0]
    resultat.Y_oppose, resultat.N_oppose = e_oppose.Y, e_oppose.N

    for Fn in nombres_de_Froude:
        U = Fn * math.sqrt(G_NORMALE * Lpp)
        en_route = modele.etat_initial(nu=(U, 0.0, 0.0, 0.0, 0.0, 0.0))
        valeurs = []
        for ordre in (1.0, -1.0):
            cmd = Commandes({"barre": 0.0, **ordres_regime(helices, U * regime_par_vitesse), ordre_nom: ordre})
            etat = etablir_actionneurs(modele, en_route, cmd, env, dt)
            valeurs.append(efforts_par_module(modele, etat, cmd, env)[0][MODULE_PROPULSEURS])
        resultat.reduction.append(PointReduction(Fn, valeurs[0].X, valeurs[0].Y, valeurs[0].N, valeurs[1].X))
    return resultat

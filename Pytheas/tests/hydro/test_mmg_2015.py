# ETDEL © 2026 — tests des équations du mouvement (§ 5.2) : sans courant, réduction exacte au MMG de 2015
"""§ 5.2 : « sans courant, ces équations se réduisent exactement à celles de Yasukawa & Yoshimura (2015) ».

En 3DDL, origine au milieu de Lpp, G en x_G (Yasukawa & Yoshimura 2015, éq. 1) :
    (m + m_x)·u̇ − (m + m_y)·v·r − x_G·m·r² = X
    (m + m_y)·v̇ + (m + m_x)·u·r + x_G·m·ṙ = Y
    (I_zG + x_G²·m + J_z)·ṙ + x_G·m·(v̇ + u·r) = N
sans moment de Munk ; m = ρ·∇, m_x = m′_x·½ρL²d, m_y = m′_y·½ρL²d, J_z = J′_z·½ρL⁴d, I_zG = m·(k_zz·L)² (données de
chaque navire.toml ; celles du KVLCC2 sont l'annexe A, vérifiée par test_coque). Cinématique du § 4.7 : ṅ = u·cos ψ −
v·sin ψ, ė = u·sin ψ + v·cos ψ, ψ̇ = r. Les efforts X, Y, N sont donnés par un module d'essai ; la dérivée de l'état est
celle de l'intégrateur (`evaluer`). Invariance en courant uniforme : test_courant ; DDL gelés : tests/noyau.
"""

from __future__ import annotations

import dataclasses
import math

import numpy as np
import pytest

from pytheas.commun.types import DDL_3, Commandes, Efforts, EnvironnementLocal, ModuleBase
from pytheas.serveur.integrateur import evaluer
from pytheas.serveur.navire import modele_depuis_navire

from .conftest import G, NAVIRES, fiche

# Conditions d'essai (u à Fn = 0,15 ; dérive, giration, cap et efforts adimensionnels), pas des données de navire.
CAS = (  # (v/u, r′, ψ, X′, Y′, N′)
    (0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
    (0.0, 0.0, 1.0, -0.012, 0.0, 0.0),
    (-0.15, 0.4, 0.7, 0.004, 0.03, -0.006),
    (0.25, -0.7, 2.9, -0.02, -0.05, 0.011),
    (-0.05, 0.9, -1.3, 0.0, 0.08, -0.02),
)


class EffortsDonnes(ModuleBase):
    nom = "essai"

    def __init__(self, efforts: Efforts) -> None:
        self._efforts = efforts

    def efforts(self, etat, env, cmd, ctx):
        return self._efforts


def mmg_2015(nom: str, u: float, v: float, r: float, X: float, Y: float, N: float) -> np.ndarray:
    """(u̇, v̇, ṙ) des équations de Yasukawa & Yoshimura (2015), éq. 1."""
    dim, masse, coque = fiche(nom)["dimensions"], fiche(nom)["masse"], fiche(nom)["coque"]
    rho, L, d = masse["masse_volumique_eau"], dim["Lpp"], dim["d"]
    m, x_G, adim = rho * dim["deplacement_volume"], masse["x_G"], 0.5 * rho * L * L * d
    m_x, m_y, J_z = coque["m_x_prime"] * adim, coque["m_y_prime"] * adim, coque["J_z_prime"] * adim * L * L
    I_zG = m * (masse["k_zz"] * L) ** 2
    A = np.array([[m + m_x, 0.0, 0.0], [0.0, m + m_y, x_G * m], [0.0, x_G * m, I_zG + x_G ** 2 * m + J_z]])
    b = np.array([X + (m + m_y) * v * r + x_G * m * r * r, Y - (m + m_x) * u * r, N - x_G * m * u * r])
    return np.linalg.solve(A, b)


@pytest.mark.parametrize("nom", NAVIRES)
def test_5_2_sans_courant_reduction_exacte_au_mmg_de_2015(nom):
    dim, rho = fiche(nom)["dimensions"], fiche(nom)["masse"]["masse_volumique_eau"]
    L, d = dim["Lpp"], dim["d"]
    u = 0.15 * math.sqrt(G * L)
    modele = modele_depuis_navire(fiche(nom), DDL_3)
    for v_sur_u, r_prime, psi, Xp, Yp, Np in CAS:
        v, r = v_sur_u * u, r_prime * u / L
        echelle = 0.5 * rho * L * d * (u * u + v * v)
        efforts = Efforts(X=Xp * echelle, Y=Yp * echelle, N=Np * echelle * L)
        essai = dataclasses.replace(modele, modules=(EffortsDonnes(efforts),))
        etat = essai.etat_initial(eta=(10.0, -20.0, 0.0, 0.0, 0.0, psi), nu=(u, v, 0.0, 0.0, 0.0, r))
        derivee, _ = evaluer(essai, etat, Commandes(), EnvironnementLocal())
        eta_point, nu_point = derivee[:6], derivee[6:12]
        attendu = mmg_2015(nom, u, v, r, *efforts[:2], efforts.N)
        acceleration = u * u / L                                          # échelle des accélérations
        assert nu_point[[0, 1, 5]] == pytest.approx(attendu, rel=1e-10, abs=1e-12 * acceleration), (v_sur_u, r_prime)
        assert eta_point[[0, 1, 5]] == pytest.approx(
            [u * math.cos(psi) - v * math.sin(psi), u * math.sin(psi) + v * math.cos(psi), r], rel=1e-14, abs=1e-14)

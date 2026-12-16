# ETDEL © 2026 — tests du roulis couplé (§ 5.2) : moment de roulis, signes, périodes d'extinction
"""Module roulis (`physique/roulis.py`) contre docs/10_physique.md § 5.2, « Roulis couplé » :
K = −z_H·Y_H − z_R·Y_R − z_T·Y_T + K_W − m·g·GM·sin φ − K_ṗ·p − K_ṗṗ·p·|p| ; K > 0 et φ > 0 : gîte sur tribord (§ 4.7)."""

from __future__ import annotations

import functools
import math

import pytest

from pytheas.commun.types import DDL_4, ROULIS, Commandes, EnvironnementLocal, EtatNavire
from pytheas.serveur.integrateur import pas_rk4
from pytheas.serveur.navire import modele_depuis_navire
from pytheas.serveur.physique import ORDRE_MODULES, roulis

from .conftest import DT, G, fiche

# § 5.2, « Résultats du banc (essais E3) » : périodes d'extinction, en secondes.
PERIODES = {"kvlcc2": 19.9, "ferry_hiroshima": 14.2, "ferry_cote_d_opale": 18.1}
NAVIRES_4DDL = tuple(PERIODES)


def grandeurs(nom: str) -> dict[str, float]:
    """m, I_xx + J_xx, GM, d et la section [roulis], recalculés de la fiche : m = ρ·∇, I_xx = m·(k_xx·B)²."""
    donnees = fiche(nom)
    dim, masse, section = donnees["dimensions"], donnees["masse"], donnees["roulis"]
    m = masse["masse_volumique_eau"] * dim["deplacement_volume"]
    I_xx = m * (masse["k_xx"] * dim["B"]) ** 2
    return {"m": m, "inertie": I_xx * (1.0 + section["J_xx_sur_I_xx"]), "GM": section["GM"], "d": dim["d"], **section}


def moment(nom: str, phi: float = 0.0, p: float = 0.0, **publies) -> float:
    """K rendu par le module roulis seul, à la gîte φ et à la vitesse de roulis p, avec ce que publient les autres."""
    etat = EtatNavire.repos()
    etat.eta[ROULIS], etat.nu[ROULIS] = phi, p
    efforts = roulis.creer(fiche(nom)).efforts(etat, EnvironnementLocal(), Commandes(), dict(publies))
    assert (efforts.X, efforts.Y, efforts.Z, efforts.M, efforts.N) == (0.0, 0.0, 0.0, 0.0, 0.0)
    return efforts.K


@pytest.mark.parametrize("nom", NAVIRES_4DDL)
def test_5_2_rappel_hydrostatique(nom):
    """−m·g·GM·sin φ : s'oppose à la gîte, des deux bords."""
    g = grandeurs(nom)
    for phi in (math.radians(5.0), -math.radians(20.0)):
        K = moment(nom, phi=phi)
        assert K == pytest.approx(-g["m"] * G * g["GM"] * math.sin(phi), rel=1e-12)
        assert K * phi < 0.0


@pytest.mark.parametrize("nom", NAVIRES_4DDL)
def test_5_2_amortissement(nom):
    """−K_ṗ·p − K_ṗṗ·p·|p|, K_ṗ = (2/π)·a·√(m·g·GM·(I_xx + J_xx)), K_ṗṗ = 0,75·b·(180/π)·(I_xx + J_xx)."""
    g = grandeurs(nom)
    K_p = (2.0 / math.pi) * g["a"] * math.sqrt(g["m"] * G * g["GM"] * g["inertie"])
    K_pp = 0.75 * g["b_par_deg"] * (180.0 / math.pi) * g["inertie"]
    for p in (0.02, -0.05):
        K = moment(nom, p=p)
        assert K == pytest.approx(-K_p * p - K_pp * p * abs(p), rel=1e-12)
        assert K * p < 0.0


@pytest.mark.parametrize("nom", NAVIRES_4DDL)
def test_5_2_moments_des_efforts_lateraux(nom):
    """−z_H·Y_H − z_R·Y_R − z_T·Y_T : un effort vers tribord appliqué sous la flottaison gîte sur bâbord."""
    g = grandeurs(nom)
    K = moment(nom, coque={"Y_H": 4.0e5}, safrans=[{"Y_R": 1.0e5}, {"Y_R": 0.5e5}], propulseurs=[{"Y": 2.0e5}])
    attendu = -g["d"] * (g["z_H_sur_d"] * 4.0e5 + g["z_R_sur_d"] * 1.5e5 + g["z_T_sur_d"] * 2.0e5)
    assert K == pytest.approx(attendu, rel=1e-12)
    assert K < 0.0


# --- Extinction de roulis : navire stoppé, coque et roulis seuls, gîte de 5° lâchée -----------------------------------
@functools.cache
def periode_d_extinction(nom: str) -> float:
    """Période moyenne (s) entre les passages par zéro descendants de φ, sur six périodes."""
    modele = modele_depuis_navire(fiche(nom), DDL_4,
                                  desactives=tuple(m for m in ORDRE_MODULES if m not in ("coque", "roulis")))
    etat = modele.etat_initial(eta=[0.0, 0.0, 0.0, math.radians(5.0), 0.0, 0.0])
    env = EnvironnementLocal(masse_volumique_eau=fiche(nom)["masse"]["masse_volumique_eau"])
    passages, avant = [], float(etat.eta[ROULIS])
    for k in range(int(6.5 * PERIODES[nom] / DT)):
        etat = pas_rk4(modele, etat, Commandes(), env, DT)
        phi = float(etat.eta[ROULIS])
        if avant > 0.0 >= phi:
            passages.append((k + avant / (avant - phi)) * DT)
        avant = phi
    return (passages[-1] - passages[0]) / (len(passages) - 1)


def periode_de_la_formule(nom: str) -> float:
    g = grandeurs(nom)
    return 2.0 * math.pi * math.sqrt(g["inertie"] / (g["m"] * G * g["GM"]))


@pytest.mark.parametrize("nom", NAVIRES_4DDL)
def test_5_2_periode_d_extinction(nom):
    """19,9 s (KVLCC2), 14,2 s (ferry d'Hiroshima), 18,1 s (Côte d'Opale)."""
    assert periode_d_extinction(nom) == pytest.approx(PERIODES[nom], abs=0.05)


@pytest.mark.parametrize("nom", NAVIRES_4DDL)
def test_5_2_periode_a_moins_de_10_pour_cent_de_la_formule(nom):
    """À moins de 10 % de 2π·√((I_xx + J_xx)/(m·g·GM))."""
    assert periode_d_extinction(nom) == pytest.approx(periode_de_la_formule(nom), rel=0.10)


@pytest.mark.parametrize("nom", (
    pytest.param("kvlcc2", marks=pytest.mark.xfail(strict=True, reason=(
        "§ 5.2 : la période du KVLCC2 est raccourcie de 4,6 % (19,93 s contre 20,89 s), pas allongée de 5 à 8 % : "
        "son centre de gravité est sous la flottaison (z_G = +2,59 m), k_xx et GM sont publiés"))),
    "ferry_hiroshima", "ferry_cote_d_opale"))
def test_5_2_le_couplage_embardee_roulis_allonge_la_periode_de_5_a_8_pour_cent(nom):
    allongement = periode_d_extinction(nom) / periode_de_la_formule(nom) - 1.0
    assert 0.045 <= allongement < 0.085            # « de 5 à 8 % », au pour cent près

# ETDEL © 2026 — tests des hélices à pas fixe : polynôme du MMG, sillage, lignes d'arbres, régime nul ou infime
"""Hélices à pas fixe : docs/10_physique.md § 5.4 « Hélices à pas fixe » et annexe A (KVLCC2)."""

from __future__ import annotations

import math

import pytest

from .conftest import NOEUD, RHO, TR_MIN, contexte, donnees, efforts, etat, fini, modele, modele_de, ordres

U0 = 15.5 * NOEUD            # annexe A : vitesse d'essai à l'échelle réelle
N0 = 73.71 * TR_MIN          # annexe A : régime du point d'autopropulsion à l'échelle réelle


def kvlcc2_sans_quatre_quadrants():
    """KVLCC2 réduit au premier quadrant (sans la sous-table des quatre quadrants)."""
    fiche = donnees("kvlcc2")
    del fiche["helices"][0]["quatre_quadrants"]
    return fiche, modele_de(fiche)


def test_annexe_a_helice_du_kvlcc2():
    """Annexe A : coefficients publiés de l'hélice (aucun coefficient publié n'est retouché)."""
    helice = donnees("kvlcc2")["helices"][0]
    attendu = {"D_P": 9.86, "t_P": 0.220, "w_P0": 0.35, "k_0": 0.2931, "k_1": -0.2753, "k_2": -0.1385,
               "C_1": 2.0, "C_2_beta_P_positif": 1.6, "C_2_beta_P_negatif": 1.1, "x_P_prime": -0.48}
    assert {cle: helice[cle] for cle in attendu} == attendu
    reelle = helice["quatre_quadrants"]
    assert (reelle["P_D"], reelle["main"], reelle["J_lim"]) == (0.721, "droite", 0.80)
    maquette = donnees("kvlcc2_l7")["helices"][0]
    attendu.update(D_P=0.216, w_P0=0.40)
    assert {cle: maquette[cle] for cle in attendu} == attendu


def test_premier_quadrant_polynome_du_mmg():
    """§ 5.4 : K_T(J) = k0 + k1·J + k2·J², T = ρ·n²·D⁴·K_T ; la succion est t_P."""
    m, helice = modele("kvlcc2"), donnees("kvlcc2")["helices"][0]
    e, c = etat(m, u=U0), ordres(m, regime=N0)
    publie = contexte(m, e, c)["helices"][0]
    J = U0 * (1.0 - helice["w_P0"]) / (N0 * helice["D_P"])
    T = RHO * N0**2 * helice["D_P"] ** 4 * (helice["k_0"] + helice["k_1"] * J + helice["k_2"] * J * J)
    assert publie["J_P"] == pytest.approx(J, rel=1e-12)
    assert publie["T"] == pytest.approx(T, rel=1e-12)
    assert publie["X_P"] == pytest.approx((1.0 - helice["t_P"]) * T, rel=1e-12)
    assert efforts(m, e, c, "helices").X == pytest.approx(publie["X_P"], rel=1e-12)


@pytest.mark.parametrize("regime", [0.0, 0.5 * N0, N0])
def test_forme_developpee_definie_a_regime_nul(regime):
    """§ 5.4 : la forme développée T = ρ·D²·[k0·(nD)² + k1·(nD)·u_P + k2·u_P²] est définie en n = 0."""
    fiche, m = kvlcc2_sans_quatre_quadrants()
    helice = fiche["helices"][0]
    D, u_P, nD = helice["D_P"], U0 * (1.0 - helice["w_P0"]), regime * helice["D_P"]
    attendu = RHO * D * D * (helice["k_0"] * nD * nD + helice["k_1"] * nD * u_P + helice["k_2"] * u_P * u_P)
    assert contexte(m, etat(m, u=U0), ordres(m, regime=regime))["helices"][0]["T"] == pytest.approx(attendu, rel=1e-12)


@pytest.mark.parametrize("navire", ["kvlcc2", "ferry_hiroshima"])
@pytest.mark.parametrize("regime", [0.0, 5e-324, 1e-200, 1e-170, 1e-120, -5e-324, -1e-170, -1e-120])
@pytest.mark.parametrize("u", [0.0, 5.0, -3.0])
def test_ligne_arretee_ou_regime_infime_sans_plantage(navire, regime, u):
    """§ 5.4 (défini en n = 0) : un régime nul, ou si petit que son carré est nul, n'arrête pas le calcul (cas qui a
    déjà planté) : efforts finis, nuls navire stoppé."""
    m = modele(navire)
    c = contexte(m, etat(m, u=u), ordres(m, regime=regime))
    for helice in c["helices"]:
        assert fini(helice["T"], helice["X_P"], helice.get("Q", 0.0))
    assert fini(*c["tau"])
    if u == 0.0:
        assert all(abs(helice["T"]) < 1e-200 for helice in c["helices"])


@pytest.mark.parametrize("v, r", [(-1.0, 0.0), (1.0, 0.0), (0.0, 0.01), (0.5, -0.008)])
def test_sillage_mmg_en_giration(v, r):
    """§ 5.4 : sillage MMG standard, (1 − w_P)/(1 − w_P0) = 1 + [1 − exp(−C₁·|β_P|)]·(C₂ − 1), β_P = β − x′_P·r′,
    C₂ selon le signe de β_P (éq. 15 et 16 de 2015)."""
    fiche, m = donnees("kvlcc2"), modele("kvlcc2")
    helice, L, u = fiche["helices"][0], fiche["dimensions"]["Lpp"], 6.0
    U = math.hypot(u, v)
    beta_P = math.atan2(-v, u) - helice["x_P_prime"] * r * L / U
    C_2 = helice["C_2_beta_P_positif"] if beta_P > 0.0 else helice["C_2_beta_P_negatif"]
    rapport = 1.0 + (1.0 - math.exp(-helice["C_1"] * abs(beta_P))) * (C_2 - 1.0)
    publie = contexte(m, etat(m, u=u, v=v, r=r), ordres(m, regime=N0))["helices"][0]
    assert publie["beta_P"] == pytest.approx(beta_P, abs=1e-12)
    assert publie["w_P"] == pytest.approx(1.0 - (1.0 - helice["w_P0"]) * rapport, abs=1e-12)


@pytest.mark.parametrize("beta", [0.0, 0.35, -0.35, 0.1])
def test_sillage_gaussien_par_bord(beta):
    """§ 5.4 : sillage gaussien par bord, w_P = w_Pmax·exp(C₀·(β_P − β_Pmax)²) (Okuda et al. 2021, éq. 15) ; maximal au
    β_Pmax du bord de l'hélice."""
    fiche, m = donnees("ferry_hiroshima"), modele("ferry_hiroshima")
    u = 6.0
    publie = contexte(m, etat(m, u=u, v=-u * math.tan(beta)), ordres(m, regime=2.5))["helices"]
    for helice, p in zip(fiche["helices"], publie):
        attendu = helice["w_P_max"] * math.exp(helice["C_0"] * (beta - helice["beta_P_max"]) ** 2)
        assert p["w_P"] == pytest.approx(attendu, abs=1e-12)
        if beta == helice["beta_P_max"]:
            assert p["w_P"] == pytest.approx(helice["w_P_max"], abs=1e-12)


def test_vitesse_axiale_locale_en_giration():
    """§ 5.4 (option) : vitesse axiale locale (u − y_P·r) de chaque hélice en giration."""
    fiche, m = donnees("ferry_hiroshima"), modele("ferry_hiroshima")
    u, r = 6.0, 0.02                      # abattée sur tribord : la ligne bâbord est à l'extérieur
    babord, tribord = contexte(m, etat(m, u=u, r=r), ordres(m, regime=2.5))["helices"]
    for helice, p in zip(fiche["helices"], (babord, tribord)):
        assert p["u_P"] == pytest.approx((u - helice["y_P"] * r) * (1.0 - p["w_P"]), rel=1e-12)
    assert babord["u_P"] / (1.0 - babord["w_P"]) > u > tribord["u_P"] / (1.0 - tribord["w_P"])


def test_moment_des_lignes_d_arbres():
    """§ 5.4 : N_P = −y_P·X_P par hélice, soit N_P = (1 − t_P)·(T₂ − T₁)·y_P pour deux hélices symétriques
    (1 tribord, 2 bâbord) ; la ligne tribord qui pousse le plus fait abattre sur bâbord (N < 0, § 4.7)."""
    fiche, m = donnees("ferry_hiroshima"), modele("ferry_hiroshima")
    e, c = etat(m), ordres(m, regime_babord=1.0, regime_tribord=3.0)
    babord, tribord = contexte(m, e, c)["helices"]
    F = efforts(m, e, c, "helices")
    y = [helice["y_P"] for helice in fiche["helices"]]
    assert y[0] == -y[1] < 0.0
    assert F.X == pytest.approx(babord["X_P"] + tribord["X_P"], rel=1e-12)
    assert F.N == pytest.approx(-y[0] * babord["X_P"] - y[1] * tribord["X_P"], rel=1e-12)
    t_P = fiche["helices"][0]["t_P"]
    assert fiche["helices"][1]["t_P"] == t_P
    assert F.N == pytest.approx((1.0 - t_P) * (babord["T"] - tribord["T"]) * y[1], rel=1e-12)
    assert tribord["T"] > babord["T"] > 0.0 and F.N < 0.0

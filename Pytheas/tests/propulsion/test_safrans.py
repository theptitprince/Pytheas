# ETDEL © 2026 — tests des safrans et de l'appareil à gouverner : signes, symétrie, MMG, volet, vitesse de barre
"""Safrans et appareil à gouverner : docs/10_physique.md § 5.5 et annexe A (KVLCC2) ; conventions de signe § 4.7."""

from __future__ import annotations

import math

import pytest

from pytheas.commun.bibliotheque import lister_navires
from pytheas.serveur.commandes import commandes_modele

from .conftest import (
    NOEUD, PAS, RHO, TR_MIN, contexte, donnees, efforts, etat, fini, lire, machine_en_service, modele, modele_de,
    ordres, poser, simuler, vitesse_tenue,
)

U0 = 15.5 * NOEUD
N0 = 73.71 * TR_MIN
RAD = math.radians


def safran_kvlcc2(delta_deg: float, u: float = U0, v: float = 0.0, r: float = 0.0, regime: float = N0):
    """(efforts du module safrans, grandeurs publiées du safran) du KVLCC2, barre réelle posée."""
    m = modele("kvlcc2")
    e, c = etat(m, u=u, v=v, r=r, barre_reelle_0=RAD(delta_deg)), ordres(m, regime=regime)
    return efforts(m, e, c, "safrans"), contexte(m, e, c)["safrans"][0]


def safrans_cote_d_opale(u=6.0, v=0.0, r=0.0, babord=0.0, tribord=0.0, pas_babord=0.5, pas_tribord=0.5):
    """(efforts du module safrans, grandeurs publiées des deux safrans) du Côte d'Opale, barres réelles en degrés."""
    m = modele("ferry_cote_d_opale")
    e = etat(m, u=u, v=v, r=r, pas_babord=pas_babord, pas_tribord=pas_tribord,
             barre_reelle_0=RAD(babord), barre_reelle_1=RAD(tribord))
    c = ordres(m, pas_babord=pas_babord, pas_tribord=pas_tribord)
    return efforts(m, e, c, "safrans"), contexte(m, e, c)["safrans"]


# --- Données publiées ----------------------------------------------------------------------------------------------
def test_annexe_a_safran_du_kvlcc2():
    """Annexe A : safran, interactions et vitesse de barre du KVLCC2 (2,34 °/s au réel, 15,8 °/s en L7)."""
    safran = donnees("kvlcc2")["safrans"][0]
    attendu = {"H_R": 15.80, "A_R": 112.5, "x_R_prime": -0.5, "t_R": 0.387, "a_H": 0.312, "x_H_prime": -0.464,
               "gamma_R_beta_R_negatif": 0.395, "gamma_R_beta_R_positif": 0.640, "l_R_prime": -0.710,
               "epsilon": 1.09, "kappa": 0.50, "f_alpha": 2.747, "vitesse_barre_deg_s": 2.34}
    assert {cle: safran[cle] for cle in attendu} == attendu
    maquette = donnees("kvlcc2_l7")["safrans"][0]
    attendu.update(H_R=0.345, A_R=0.0539, vitesse_barre_deg_s=15.8)
    assert {cle: maquette[cle] for cle in attendu} == attendu


# --- Signes et symétrie --------------------------------------------------------------------------------------------
@pytest.mark.parametrize("navire, ordres_route, barres", [
    ("kvlcc2", {"regime": N0}, ("barre_reelle_0",)),
    ("ferry_hiroshima", {"regime": 2.5}, ("barre_reelle_0", "barre_reelle_1")),
    ("ferry_cote_d_opale", {"pas": 0.5}, ("barre_reelle_0", "barre_reelle_1")),
])
def test_barre_a_tribord_fait_abattre_sur_tribord(navire, ordres_route, barres):
    """§ 4.7 et annexe A : δ > 0 barre à tribord, qui fait abattre sur tribord (N > 0) : en route, l'arrière est poussé
    sur bâbord (Y < 0) et le safran freine (X < 0) ; l'inverse barre à bâbord."""
    m = modele(navire)
    c = ordres(m, **ordres_route)
    pas = {nom: 0.5 for nom in m.variables if nom.startswith("pas_")}
    tribord = efforts(m, etat(m, u=6.0, **pas, **{nom: RAD(15.0) for nom in barres}), c, "safrans")
    babord = efforts(m, etat(m, u=6.0, **pas, **{nom: RAD(-15.0) for nom in barres}), c, "safrans")
    assert tribord.N > 0.0 and tribord.Y < 0.0 and tribord.X < 0.0
    assert babord.N < 0.0 and babord.Y > 0.0 and babord.X < 0.0


@pytest.mark.parametrize("delta", [5.0, 20.0, 35.0])
def test_symetrie_des_deux_bords_kvlcc2(delta):
    """§ 4.7 : en route droite, les barres +δ et −δ donnent le même X et des Y, N opposés."""
    tribord, _ = safran_kvlcc2(delta)
    babord, _ = safran_kvlcc2(-delta)
    assert babord.X == pytest.approx(tribord.X, rel=1e-12)
    assert babord.Y == pytest.approx(-tribord.Y, rel=1e-12)
    assert babord.N == pytest.approx(-tribord.N, rel=1e-12)


def test_symetrie_des_deux_bords_safrans_separes():
    """§ 4.7 et § 5.5 : deux bords symétriques (Côte d'Opale) : l'état miroir (embardée, lacet, barres et lignes échangées
    d'un bord à l'autre) donne le même X et des Y, N opposés."""
    un, _ = safrans_cote_d_opale(v=0.7, r=0.01, babord=15.0, tribord=5.0, pas_babord=0.7, pas_tribord=0.3)
    miroir, _ = safrans_cote_d_opale(v=-0.7, r=-0.01, babord=-5.0, tribord=-15.0, pas_babord=0.3, pas_tribord=0.7)
    assert miroir.X == pytest.approx(un.X, rel=1e-12)
    assert miroir.Y == pytest.approx(-un.Y, rel=1e-12)
    assert miroir.N == pytest.approx(-un.N, rel=1e-12)


# --- Modèle MMG (KVLCC2) -------------------------------------------------------------------------------------------
def test_mmg_vitesse_d_entree_effort_normal_et_interactions():
    """§ 5.5 : MMG (2015, éq. 18 à 25) : vitesse d'entrée dans le flux de l'hélice, effort normal, interactions
    coque-safran t_R, a_H, x_H, ε, κ (coefficients de l'annexe A)."""
    fiche, m = donnees("kvlcc2"), modele("kvlcc2")
    safran, helice, L = fiche["safrans"][0], fiche["helices"][0], fiche["dimensions"]["Lpp"]
    delta = RAD(20.0)
    e, c = etat(m, u=U0, barre_reelle_0=delta), ordres(m, regime=N0)
    x = contexte(m, e, c)
    H, S = x["helices"][0], x["safrans"][0]
    eta = helice["D_P"] / safran["H_R"]
    jet = 1.0 + safran["kappa"] * (math.sqrt(1.0 + 8.0 * H["K_T"] / (math.pi * H["J_P"] ** 2)) - 1.0)
    u_R = safran["epsilon"] * H["u_P"] * math.sqrt(eta * jet * jet + (1.0 - eta))
    F_N = 0.5 * RHO * safran["A_R"] * u_R * u_R * safran["f_alpha"] * math.sin(delta)
    assert S["u_R"] == pytest.approx(u_R, rel=1e-12)
    assert S["alpha_R"] == pytest.approx(delta, abs=1e-12)
    assert S["F_N"] == pytest.approx(F_N, rel=1e-12)
    F = efforts(m, e, c, "safrans")
    assert F.X == pytest.approx(-(1.0 - safran["t_R"]) * F_N * math.sin(delta), rel=1e-12)
    assert F.Y == pytest.approx(-(1.0 + safran["a_H"]) * F_N * math.cos(delta), rel=1e-12)
    bras = (safran["x_R_prime"] + safran["a_H"] * safran["x_H_prime"]) * L
    assert F.N == pytest.approx(-bras * F_N * math.cos(delta), rel=1e-12)


@pytest.mark.parametrize("v, r", [(-0.8, 0.0), (0.8, 0.0), (0.0, 0.006), (0.3, -0.004)])
def test_mmg_angle_effectif_en_derive_et_en_giration(v, r):
    """§ 5.5 : angle effectif : v_R = U·γ_R·β_R, β_R = β − ℓ′_R·r′, γ_R selon le signe de β_R (0,395 ou 0,640), puis
    α_R = δ − atan(v_R/u_R)."""
    fiche = donnees("kvlcc2")
    safran, L = fiche["safrans"][0], fiche["dimensions"]["Lpp"]
    u, delta = 7.0, 10.0
    _, S = safran_kvlcc2(delta, u=u, v=v, r=r, regime=1.2)
    U = math.hypot(u, v)
    beta_R = math.atan2(-v, u) - safran["l_R_prime"] * r * L / U
    gamma_R = safran["gamma_R_beta_R_positif"] if beta_R > 0.0 else safran["gamma_R_beta_R_negatif"]
    assert S["v_R"] == pytest.approx(U * gamma_R * beta_R, rel=1e-12)
    assert S["alpha_R"] == pytest.approx(RAD(delta) - math.atan2(S["v_R"], S["u_R"]), abs=1e-12)
    assert S["U_R"] == pytest.approx(math.hypot(S["u_R"], S["v_R"]), rel=1e-12)


def test_vitesse_d_entree_definie_au_point_fixe():
    """§ 5.5 : u_R par la forme développée, définie au point fixe : navire stoppé, hélice en avant, le safran dans le
    jet gouverne ; hélice stoppée, plus aucun effort."""
    au_point_fixe, S = safran_kvlcc2(20.0, u=0.0, regime=N0)
    assert S["u_R"] > 0.0 and fini(S["u_R"], S["F_N"])
    assert au_point_fixe.N > 0.0 and au_point_fixe.Y < 0.0
    stoppe, S = safran_kvlcc2(20.0, u=0.0, regime=0.0)
    assert (stoppe.X, stoppe.Y, stoppe.N) == (0.0, 0.0, 0.0)


@pytest.mark.parametrize("v, plafonne", [(0.0, False), (2.0, True), (6.0, True), (-6.0, False)])
def test_decrochage_plafond_de_l_effort_normal(v, plafonne):
    """§ 5.5 : décrochage : plafond de l'effort normal au-delà de α_s (KVLCC2 : 35°)."""
    safran = donnees("kvlcc2")["safrans"][0]
    assert safran["alpha_decrochage_deg"] == 35.0
    _, S = safran_kvlcc2(35.0, u=4.0, v=v)
    reduit = S["F_N"] / (0.5 * RHO * safran["A_R"] * S["U_R"] ** 2 * safran["f_alpha"])
    assert (abs(S["alpha_R"]) > RAD(35.0) + 1e-9) == plafonne
    attendu = math.sin(RAD(35.0)) if plafonne else math.sin(S["alpha_R"])
    assert reduit == pytest.approx(attendu, rel=1e-9)


# --- Grande dérive et marche arrière -------------------------------------------------------------------------------
def test_navire_culant_le_safran_agit_a_l_envers():
    """§ 5.5 : navire culant : α_R par atan2 et effort en u_R·|u_R| : barre à tribord, l'eau vient de l'arrière et
    pousse l'arrière sur tribord (Y > 0), l'avant vient sur bâbord (N < 0)."""
    for regime in (0.0, 0.5):
        F, S = safran_kvlcc2(20.0, u=-3.0, regime=regime)
        assert S["u_R"] < 0.0
        assert F.Y > 0.0 and F.N < 0.0


@pytest.mark.parametrize("u, v, regime", [(0.0, 2.0, 0.0), (0.0, -2.0, 0.0), (0.0, 2.0, 1.0), (-1.0, 3.0, -0.5),
                                          (0.0, 0.0, 0.0), (0.0, 0.0, -1.0)])
def test_grande_derive_efforts_finis(u, v, regime):
    """§ 5.5 : grande dérive (entrée transversale −v_m) et hélice en arrière : efforts définis et finis, même navire
    stoppé ou en travers."""
    for navire in ("kvlcc2", "ferry_hiroshima"):
        m = modele(navire)
        barres = {nom: RAD(20.0) for nom in m.variables if nom.startswith("barre_reelle_")}
        F = efforts(m, etat(m, u=u, v=v, **barres), ordres(m, regime=regime), "safrans")
        assert fini(*F)


@pytest.mark.parametrize("beta_deg, attendu", [(0.0, "a_H0"), (30.0, "constant"), (60.0, "constant"), (75.0, "entre"),
                                               (90.0, "nul")])
def test_interaction_a_H_en_grande_derive(beta_deg, attendu):
    """§ 5.5 : a_H constant jusqu'à 60° de dérive, puis nul à 90° (Okuda et al. 2023)."""
    def a_H(angle):
        beta = RAD(angle)
        _, safrans = safrans_cote_d_opale(u=4.0 * math.cos(beta), v=-4.0 * math.sin(beta), babord=10.0, tribord=10.0)
        return safrans[0]["a_H"]

    valeur = a_H(beta_deg)
    if attendu == "a_H0":
        assert valeur == donnees("ferry_cote_d_opale")["safrans"][0]["a_H0"]
    elif attendu == "constant":
        assert valeur == pytest.approx(a_H(45.0), rel=1e-4) and valeur > 0.0
    elif attendu == "entre":
        assert 0.0 < valeur < a_H(60.0)
    else:
        assert valeur == pytest.approx(0.0, abs=1e-9)


# --- Safran unique équivalent et safrans séparés -------------------------------------------------------------------
def test_safran_unique_equivalent():
    """§ 5.5 : safran unique équivalent : F_N = 2 × ½ρ·A_R·U_R²·f_α·sin α_R, J_P, K_T et u_P moyennés sur les deux
    hélices."""
    fiche, m = donnees("ferry_hiroshima"), modele("ferry_hiroshima")
    e = etat(m, u=6.0, v=-0.4, r=0.005, barre_reelle_0=RAD(15.0), barre_reelle_1=RAD(15.0))
    x = contexte(m, e, ordres(m, regime_babord=2.0, regime_tribord=2.6))
    esr, helices = x["safran_equivalent"], x["helices"]
    A_R, f_alpha = fiche["safrans"][0]["A_R"], fiche["safran_equivalent"]["f_alpha"]
    F_N = 2.0 * 0.5 * RHO * A_R * esr["U_R"] ** 2 * f_alpha * math.sin(esr["alpha_R"])
    assert esr["F_N"] == pytest.approx(F_N, rel=1e-12)
    for cle in ("J_P", "K_T", "u_P"):
        assert esr[cle] == pytest.approx(0.5 * (helices[0][cle] + helices[1][cle]), rel=1e-12)


@pytest.mark.parametrize("beta", [0.0, 0.1, -0.1, 0.3])
def test_safran_equivalent_interactions_selon_la_derive(beta):
    """§ 5.5, Cal.(2) : a_H = a_H0 + a_Hβ·|β| et x′_H = x′_H0 + x′_Hβ·|β|."""
    fiche, m = donnees("ferry_hiroshima"), modele("ferry_hiroshima")
    q = fiche["safran_equivalent"]
    e = etat(m, u=6.0 * math.cos(beta), v=-6.0 * math.sin(beta), barre_reelle_0=RAD(10.0), barre_reelle_1=RAD(10.0))
    esr = contexte(m, e, ordres(m, regime=2.5))["safran_equivalent"]
    assert esr["a_H"] == pytest.approx(q["a_H0"] + q["a_H_beta"] * abs(beta), rel=1e-12)
    assert esr["x_H_prime"] == pytest.approx(q["x_H0_prime"] + q["x_H_beta_prime"] * abs(beta), rel=1e-12)


@pytest.mark.parametrize("delta", [20.0, -10.0])
def test_safrans_separes_retrouvent_le_safran_equivalent(delta):
    """§ 5.5 : safrans séparés : les coefficients du safran équivalent appliqués safran par safran redonnent le safran
    équivalent quand les deux bords sont égaux (ferry d'Hiroshima rendu symétrique, mêmes coefficients)."""
    equivalent = donnees("ferry_hiroshima")
    babord, tribord = equivalent["helices"]
    babord.update({cle: tribord[cle] for cle in ("k_0", "k_1", "k_2")})
    babord["quatre_quadrants"] = dict(tribord["quatre_quadrants"], main="gauche")
    separes = donnees("ferry_hiroshima")
    separes["helices"] = [dict(h) for h in equivalent["helices"]]
    coefficients = separes.pop("safran_equivalent")
    for safran, nom in zip(separes["safrans"], ("babord", "tribord")):
        safran.update(coefficients, nom=nom, modele="separes")
    resultats = []
    for fiche in (equivalent, separes):
        m = modele_de(fiche)
        e = etat(m, u=6.0, barre_reelle_0=RAD(delta), barre_reelle_1=RAD(delta))
        resultats.append(efforts(m, e, ordres(m, regime=2.5), "safrans"))
    assert resultats[1].X == pytest.approx(resultats[0].X, rel=1e-9)
    assert resultats[1].Y == pytest.approx(resultats[0].Y, rel=1e-9)
    assert resultats[1].N == pytest.approx(resultats[0].N, rel=1e-9)
    assert resultats[0].N * delta > 0.0


def test_safrans_separes_bras_de_levier_geometrique():
    """§ 5.5 : safrans séparés : chaque u_R est tiré de son hélice, et le bras de levier géométrique
    y_R·(1 − t_R)·F_N·sin δ s'ajoute : un seul safran braqué, le moment diffère d'un bord à l'autre de ce terme."""
    fiche = donnees("ferry_cote_d_opale")
    t_R = fiche["safrans"][0]["t_R"]
    y_babord, y_tribord = (helice["y_P"] for helice in fiche["helices"])
    delta = 20.0
    a_babord, safrans = safrans_cote_d_opale(babord=delta)
    a_tribord, _ = safrans_cote_d_opale(tribord=delta)
    F_N = safrans[0]["F_N"]
    assert safrans[1]["F_N"] == 0.0 and F_N > 0.0
    assert a_tribord.Y == pytest.approx(a_babord.Y, rel=1e-12)
    ecart = (y_tribord - y_babord) * (1.0 - t_R) * F_N * math.sin(RAD(delta))
    assert a_tribord.N - a_babord.N == pytest.approx(ecart, rel=1e-9)
    # hélice bâbord au pas nul : son safran perd le jet, pas celui de tribord
    _, sans_jet = safrans_cote_d_opale(babord=delta, tribord=delta, pas_babord=0.0, pas_tribord=0.5)
    assert sans_jet[0]["u_R"] < sans_jet[1]["u_R"]


# --- Volet ---------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("delta", [10.0, 30.0, 45.0, -30.0])
def test_volet_incidence_effective_et_plafond(delta):
    """§ 5.5 : volet : α_eff = α_R + τ_eff·k_F·δ et F_N ∝ sin(min(|α_eff|, α_s))."""
    safran = donnees("ferry_cote_d_opale")["safrans"][0]
    gain = safran["volet_tau_eff"] * safran["volet_k_F"]
    _, (S, _) = safrans_cote_d_opale(babord=delta, tribord=delta)
    assert S["alpha_R"] == pytest.approx(RAD(delta), abs=1e-12)
    assert S["alpha_effectif"] == pytest.approx((1.0 + gain) * RAD(delta), abs=1e-12)
    alpha_s = RAD(safran["alpha_decrochage_deg"])
    borne = math.copysign(min(abs(S["alpha_effectif"]), alpha_s), delta)
    reduit = S["F_N"] / (0.5 * RHO * safran["A_R"] * S["U_R"] ** 2 * safran["f_alpha"])
    assert reduit == pytest.approx(math.sin(borne), rel=1e-9)


def test_volet_sans_gain_sur_l_eau_venant_de_l_arriere():
    """§ 5.5 : le gain du volet n'agit que sur l'eau venant de l'avant."""
    _, (S, _) = safrans_cote_d_opale(u=-3.0, babord=20.0, tribord=20.0, pas_babord=0.0, pas_tribord=0.0)
    assert S["alpha_effectif"] == S["alpha_R"]


def test_volet_efficacite_bornee_par_la_plaque_mince():
    """§ 5.5 : τ_eff est un paramètre de calage, au plus 0,586 (plaque mince, volet du Côte d'Opale)."""
    fiche = donnees("ferry_cote_d_opale")
    for safran in fiche["safrans"]:
        safran["volet_tau_eff"] = 0.586
    modele_de(fiche)
    for safran in fiche["safrans"]:
        safran["volet_tau_eff"] = 0.60
    with pytest.raises(ValueError):
        modele_de(fiche)


# --- Appareil à gouverner ------------------------------------------------------------------------------------------
def barre_apres(navire: str, ordre_deg: float, instants, depart_deg: float = 0.0, jeu: bool = False) -> dict:
    """Barre réelle (degrés) aux instants donnés, l'ordre étant donné à t = 0 (navire stoppé)."""
    m = modele(navire, jeu)
    releve = {}

    def suivi(t, x):
        for instant in instants:
            if abs(t - instant) < 0.5 * PAS:
                releve[instant] = math.degrees(lire(m, x, "barre_reelle_0"))

    simuler(vitesse_tenue(m), etat(m, barre_reelle_0=RAD(depart_deg)), ordres(m, barre=RAD(ordre_deg)), max(instants),
            suivi)
    return releve


@pytest.mark.parametrize("navire, vitesse", [("kvlcc2", 2.34), ("kvlcc2_l7", 15.8)])
def test_vitesse_de_barre_du_kvlcc2(navire, vitesse):
    """§ 5.5 et annexe A : vitesse de barre du KVLCC2 : 2,34 °/s à l'échelle réelle, 15,8 °/s pour la maquette L7."""
    barre = barre_apres(navire, 35.0, (0.5, 1.0, 2.0))
    assert barre[1.0] - barre[0.5] == pytest.approx(0.5 * vitesse, rel=1e-9)
    assert barre[2.0] == pytest.approx(2.0 * vitesse, rel=1e-9)
    assert barre_apres(navire, -35.0, (2.0,))[2.0] == pytest.approx(-2.0 * vitesse, rel=1e-9)


def test_solas_35_d_un_bord_a_30_de_l_autre_en_28_s():
    """§ 5.5 : SOLAS II-1/29 : de 35° d'un bord à 30° de l'autre en 28 s au plus (KVLCC2)."""
    barre = barre_apres("kvlcc2", 35.0, (27.0, 28.0), depart_deg=-35.0)
    assert barre[27.0] < 30.0 <= barre[28.0]


def test_barre_sans_depassement_et_dans_ses_butees():
    """§ 5.5 : la barre réelle rejoint l'ordre par une saturation de vitesse suivie d'une zone linéaire étroite : loi
    continue, sans dépassement ; elle reste dans ±δ_max (35° pour le KVLCC2, jusqu'à 45° pour un safran à volet)."""
    m = modele("kvlcc2")
    vues = []
    simuler(vitesse_tenue(m), etat(m), ordres(m, barre=RAD(20.0)), 15.0,
            lambda t, x: vues.append(math.degrees(lire(m, x, "barre_reelle_0"))))
    assert all(b >= a for a, b in zip(vues, vues[1:]))                     # monotone : pas d'oscillation
    assert max(vues) <= 20.0 and vues[-1] == pytest.approx(20.0, abs=1e-3)
    assert max(b - a for a, b in zip(vues, vues[1:])) <= 2.34 * PAS * (1.0 + 1e-9)   # pas de saut
    assert barre_apres("kvlcc2", 60.0, (40.0,))[40.0] == pytest.approx(35.0, abs=1e-3)
    assert barre_apres("ferry_cote_d_opale", 60.0, (40.0,))[40.0] == pytest.approx(45.0, abs=1e-3)


def test_chaque_safran_suit_son_ordre():
    """§ 5.5 : safrans séparés : chaque safran suit son ordre de barre."""
    m = modele("ferry_cote_d_opale")
    vitesse = donnees("ferry_cote_d_opale")["safrans"][0]["vitesse_barre_deg_s"]
    e = simuler(vitesse_tenue(m), etat(m), ordres(m, barre_babord=RAD(20.0), barre_tribord=RAD(-10.0)), 2.0)
    assert math.degrees(lire(m, e, "barre_reelle_0")) == pytest.approx(2.0 * vitesse, rel=1e-9)
    assert math.degrees(lire(m, e, "barre_reelle_1")) == pytest.approx(-2.0 * vitesse, rel=1e-9)
    e = simuler(vitesse_tenue(m), e, ordres(m, barre_babord=RAD(20.0), barre_tribord=RAD(-10.0)), 10.0)
    assert math.degrees(lire(m, e, "barre_reelle_0")) == pytest.approx(20.0, abs=1e-3)
    assert math.degrees(lire(m, e, "barre_reelle_1")) == pytest.approx(-10.0, abs=1e-3)


# --- Ni pompes ni pannes -------------------------------------------------------------------------------------------
def test_ni_pompes_ni_pannes_dans_la_bibliotheque():
    """§ 5.5 : ni pompes ni pannes de l'appareil à gouverner : pour chaque navire, le seul état de l'appareil est
    l'angle réel de chaque safran, sans état discret, et la seule commande est la barre."""
    for nom in lister_navires():
        m = modele(nom, jeu=True)
        module = next((x for x in m.modules if x.nom == "safrans"), None)
        if module is None:
            continue
        assert module.variables == tuple(f"barre_reelle_{i}" for i in range(len(module.variables))), nom
        assert module.a_des_discrets is False, nom
        gouverne = [c for c in commandes_modele(m) if "barre" in c or "pompe" in c or "panne" in c or "gouvern" in c]
        assert gouverne == ["barre"] + [f"barre_{x}" for x in m.noms_safrans], nom


def test_barre_independante_de_la_machine():
    """§ 5.5 : ni pompes ni pannes : la barre va à sa vitesse quel que soit l'état de la machine (moteur stoppé,
    bouteilles d'air vides) et sans que rien d'autre ne soit mis en service."""
    m = modele("kvlcc2", jeu=True)
    c = ordres(m, barre=RAD(35.0), regime=0.0)
    e = poser(m, machine_en_service(m, ordres(m, regime=0.0)), pression_air=0.0)
    e = simuler(m, e, c, 5.0)
    assert lire(m, e, "regime_reel_0") == 0.0
    assert math.degrees(lire(m, e, "barre_reelle_0")) == pytest.approx(5.0 * 2.34, rel=1e-9)
    assert not [cle for cle in e.discrets if "barre" in cle or "safran" in cle or "gouvern" in cle]

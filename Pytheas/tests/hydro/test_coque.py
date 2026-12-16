# ETDEL © 2026 — tests de la coque (§ 5.3, annexe A) : coefficients publiés, signes, symétrie, raccord de basse vitesse
"""Efforts de coque X_H, Y_H, N_H (`physique/coque_mmg.py`) contre docs/10_physique.md § 5.3 et annexe A, avec les
signes du § 4.7 (x avant, y tribord ; N > 0 et r > 0 : abattée sur tribord)."""

from __future__ import annotations

import copy
import math
from fractions import Fraction

import pytest

from pytheas.commun.types import EnvironnementLocal
from pytheas.serveur.physique import coque_mmg

from .conftest import G, NAVIRES, NOEUD, contexte, fiche

# Annexe A, « Coefficients de coque (tableau 3, vérifiés ; R′₀ : tableau 2) », les mêmes aux deux échelles.
ANNEXE_A = {
    "R_0_prime": 0.022, "X_vv_prime": -0.040, "X_vr_prime": 0.002, "X_rr_prime": 0.011, "X_vvvv_prime": 0.771,
    "Y_v_prime": -0.315, "Y_r_prime": 0.083, "Y_vvv_prime": -1.607, "Y_vvr_prime": 0.379, "Y_vrr_prime": -0.391,
    "Y_rrr_prime": 0.008, "N_v_prime": -0.137, "N_r_prime": -0.049, "N_vvv_prime": -0.030, "N_vvr_prime": -0.294,
    "N_vrr_prime": 0.055, "N_rrr_prime": -0.013, "m_x_prime": 0.022, "m_y_prime": 0.223, "J_z_prime": 0.011,
}
ANNEXE_A_DIMENSIONS = {
    "kvlcc2": {"Lpp": 320.0, "B": 58.0, "d": 20.8, "deplacement_volume": 312600.0, "C_b": 0.810},
    "kvlcc2_l7": {"Lpp": 7.00, "B": 1.27, "d": 0.46, "deplacement_volume": 3.27, "C_b": 0.810},
}
# § 5.3, « Coefficients » de la coque de basse vitesse : C_D, C_rY, C_rN, k_A.
BASSE_VITESSE = {"kvlcc2": (0.854, 1.749, 0.566, 1.316), "ferry_hiroshima": (0.74, 1.72, 1.01, 1.09),
                 "ferry_cote_d_opale": (0.64, 2.53, 1.08, 1.09)}


@pytest.fixture(scope="module", params=NAVIRES)
def navire(request):
    return request.param


@pytest.fixture(scope="module")
def modules():
    """Module coque de chaque navire, construit une fois."""
    return {nom: coque_mmg.creer(fiche(nom)) for nom in NAVIRES}


def efforts(module, u: float, v: float, r: float) -> tuple[float, float, float]:
    """(X_H, Y_H, N_H) du module coque seul, eau profonde, navire droit."""
    e = module.efforts(None, EnvironnementLocal(), None, contexte(u, v, r))
    return e.X, e.Y, e.N


def sans_basse_vitesse(nom: str):
    donnees = copy.deepcopy(fiche(nom))
    del donnees["coque"]["basse_vitesse"]
    return coque_mmg.creer(donnees)


def vitesse_d_essai(nom: str) -> float:
    return coque_mmg.vitesse_essai(fiche(nom))


# --- Annexe A : coefficients publiés, jamais retouchés ---------------------------------------------------------------
@pytest.mark.parametrize("nom", ("kvlcc2", "kvlcc2_l7"))
def test_annexe_A_coefficients_de_coque_du_kvlcc2(nom):
    coque = fiche(nom)["coque"]
    assert {cle: coque[cle] for cle in ANNEXE_A} == ANNEXE_A
    assert fiche(nom)["masse"]["k_zz"] == 0.25


@pytest.mark.parametrize("nom", ("kvlcc2", "kvlcc2_l7"))
def test_annexe_A_dimensions_du_kvlcc2(nom):
    dimensions = fiche(nom)["dimensions"]
    assert {cle: dimensions[cle] for cle in ANNEXE_A_DIMENSIONS[nom]} == ANNEXE_A_DIMENSIONS[nom]
    assert fiche(nom)["masse"]["x_G"] == {"kvlcc2": 11.2, "kvlcc2_l7": 0.25}[nom]


@pytest.mark.parametrize("nom, attendu", (("kvlcc2", 0.007885), ("kvlcc2_l7", 0.017475)))
def test_annexe_A_resistance_extrapolee_par_schoenherr(nom, attendu):
    """R′₀ = 0,022 de la maquette L3, extrapolé par le frottement de Schoenherr : 0,007885 au réel, 0,017475 en L7."""
    assert coque_mmg.R_0_prime_effectif(fiche(nom)) == pytest.approx(attendu, abs=5e-7)


@pytest.mark.parametrize("nom", sorted(BASSE_VITESSE))
def test_5_3_coefficients_de_basse_vitesse_des_navires_valides(nom):
    section = fiche(nom)["coque"]["basse_vitesse"]
    assert (section["C_D"], section["C_rY"], section["C_rN"], section["k_A"]) == BASSE_VITESSE[nom]


def test_5_3_tout_navire_de_la_bibliotheque_a_sa_coque_de_basse_vitesse(navire):
    assert coque_mmg.lire_basse_vitesse(fiche(navire)) is not None


@pytest.mark.parametrize("nom, r1, r2", (("kvlcc2", 1.0, 1.4), ("ferry_hiroshima", 1.0, 1.4),
                                         ("ferry_cote_d_opale", 1.4, 1.8)))
def test_5_3_bornes_du_raccord(nom, r1, r2):
    """β de 25 à 45°, r′ de 1,0 à 1,4 ; Côte d'Opale : r′ de 1,4 à 1,8."""
    tan1, tan2, borne1, borne2 = coque_mmg.parametres_raccord(fiche(nom))
    assert (math.degrees(math.atan(tan1)), math.degrees(math.atan(tan2))) == pytest.approx((25.0, 45.0))
    assert (borne1, borne2) == (r1, r2)


# --- Signes et symétrie ----------------------------------------------------------------------------------------------
@pytest.mark.parametrize("sens", (1.0, -1.0), ids=("avant", "arriere"))
def test_5_3_la_resistance_s_oppose_a_u(navire, modules, sens):
    for fraction in (1.0, 0.3, 0.02):
        u = sens * fraction * vitesse_d_essai(navire)
        X, Y, N = efforts(modules[navire], u, 0.0, 0.0)
        assert X * u < 0.0 and Y == 0.0 and N == 0.0


def test_5_3_l_effort_lateral_s_oppose_a_la_derive_sur_360_degres(navire, modules):
    """Dérive pure (r = 0), β de 5 à 355° : Y_H s'oppose à v à toute dérive, en avant comme en arrière."""
    for U in (vitesse_d_essai(navire), 0.5):
        for beta in range(5, 360, 10):
            u, v = U * math.cos(math.radians(beta)), -U * math.sin(math.radians(beta))
            assert efforts(modules[navire], u, v, 0.0)[1] * v < 0.0, (U, beta)


def test_5_3_symetrie_babord_tribord(navire, modules):
    """(v, r) → (−v, −r) : X_H inchangé, Y_H et N_H opposés (navire droit, coque symétrique)."""
    U0, L = vitesse_d_essai(navire), fiche(navire)["dimensions"]["Lpp"]
    for u in (U0, 0.3 * U0, 0.0, -0.3 * U0):
        for v in (0.02 * U0, 0.3 * U0, U0):
            for r in (-1.5 * U0 / L, 0.0, 0.2 * U0 / L, 2.0 * U0 / L):
                X, Y, N = efforts(modules[navire], u, v, r)
                miroir = efforts(modules[navire], u, -v, -r)
                assert miroir == pytest.approx((X, -Y, -N), rel=1e-12, abs=1e-9), (u, v, r)


def test_5_3_amortissement_de_lacet_a_vitesse_nulle(modules):
    """À u = v = 0 : X = Y = 0 et N = −½ρ·L⁴·d·C_D·C_rN²·r·|r|/32 (KVLCC2 : C_D 0,854, C_rN 0,566)."""
    for r in (math.radians(10.0) / 60.0, -math.radians(30.0) / 60.0):
        X, Y, N = efforts(modules["kvlcc2"], 0.0, 0.0, r)
        attendu = -0.5 * 1025.0 * 320.0 ** 4 * 20.8 * 0.854 * 0.566 ** 2 * r * abs(r) / 32.0
        assert (X, Y) == (0.0, 0.0)
        assert N == pytest.approx(attendu, rel=1e-12)
        assert N * r < 0.0


# --- Basse vitesse : efforts finis, raccord continu, MMG de route inchangé -------------------------------------------
def test_5_3_efforts_finis_quand_U_tend_vers_zero(navire, modules):
    assert efforts(modules[navire], 0.0, 0.0, 0.0) == (0.0, 0.0, 0.0)
    for etat in ((1e-9, 0.0, 0.0), (0.0, 1e-9, 0.0), (0.0, 0.0, 1e-9), (1e-12, -1e-9, 1e-6), (-1e-300, 1e-300, 0.0)):
        assert all(math.isfinite(x) for x in efforts(modules[navire], *etat)), etat


def test_5_3_sans_section_de_basse_vitesse_seuil_et_efforts_finis():
    """Navire sans [coque.basse_vitesse] : U_s = 0,01·√(g·Lpp) (KVLCC2 : 0,56 m/s), efforts finis et continus."""
    module = sans_basse_vitesse("kvlcc2")
    assert module.U_seuil == pytest.approx(0.01 * math.sqrt(G * 320.0))
    assert module.U_seuil == pytest.approx(0.56, abs=0.005)
    assert efforts(module, 0.0, 0.0, 0.01) == (0.0, 0.0, 0.0)
    for etat in ((1e-9, 1e-9, 1e-3), (0.0, 1e-12, 0.0)):
        assert all(math.isfinite(x) for x in efforts(module, *etat))
    dessous = efforts(module, module.U_seuil * (1.0 - 1e-9), 0.05, 1e-4)
    dessus = efforts(module, module.U_seuil * (1.0 + 1e-9), 0.05, 1e-4)
    assert dessous == pytest.approx(dessus, rel=1e-6)


def plus_grand_saut(module, etats: list[tuple[float, float, float]]) -> float:
    """Plus grand écart entre deux points voisins d'un balayage, rapporté à la plus grande valeur de la composante."""
    valeurs = [efforts(module, *etat) for etat in etats]
    return max(max(abs(b[k] - a[k]) for a, b in zip(valeurs, valeurs[1:])) / max(abs(x[k]) for x in valeurs)
               for k in range(3))


def verifier_continuite(module, balayage) -> None:
    """Efforts continus le long de `balayage(n)` (n intervalles) : quand le pas est divisé par 4, le plus grand écart
    entre voisins l'est aussi (0,25 pour une fonction continue ; un saut, lui, resterait)."""
    grossier, fin = plus_grand_saut(module, balayage(1500)), plus_grand_saut(module, balayage(6000))
    assert fin < 0.3 * grossier, (grossier, fin)


def test_5_3_raccord_continu_en_derive(navire, modules):
    """β de 0 à 180° (r = 0) : aucun saut aux bornes du raccord (25° et 45°) ni au passage en marche arrière."""
    U = 0.25 * vitesse_d_essai(navire)
    verifier_continuite(modules[navire], lambda n: [
        (U * math.cos(b), -U * math.sin(b), 0.0) for b in (math.pi * k / n for k in range(n + 1))])


def test_5_3_raccord_continu_en_vitesse_de_giration(navire, modules):
    """r′ de 0 à 2,5 (β = 10°) : aucun saut aux bornes du raccord (1,0 et 1,4 ; Côte d'Opale : 1,4 et 1,8)."""
    U, L = 0.25 * vitesse_d_essai(navire), fiche(navire)["dimensions"]["Lpp"]
    u, v = U * math.cos(math.radians(10.0)), -U * math.sin(math.radians(10.0))
    verifier_continuite(modules[navire], lambda n: [(u, v, 2.5 * k / n * U / L) for k in range(n + 1)])


@pytest.mark.parametrize("nom", ("kvlcc2", "kvlcc2_l7", "ferry_hiroshima", "ferry_cote_d_opale"))
def test_5_3_dans_le_domaine_du_mmg_la_coque_de_basse_vitesse_ne_change_rien_au_bit_pres(nom, modules):
    """|β| ≤ 20°, |r′| ≤ 0,8 (domaine des essais J1) : le poids du MMG vaut 1, efforts identiques sans la section."""
    seul = sans_basse_vitesse(nom)
    U0, L = vitesse_d_essai(nom), fiche(nom)["dimensions"]["Lpp"]
    for U in (U0, 0.4 * U0):
        for beta in (-20.0, -7.0, 0.0, 12.0, 20.0):
            for r_prime in (-0.8, -0.3, 0.0, 0.5, 0.8):
                etat = (U * math.cos(math.radians(beta)), -U * math.sin(math.radians(beta)), r_prime * U / L)
                assert efforts(modules[nom], *etat) == efforts(seul, *etat), (U, beta, r_prime)


# --- Résistance --------------------------------------------------------------------------------------------------------
def test_5_3_courbe_de_resistance_lineaire_en_U_et_tenue_hors_de_la_table():
    U, R = (2.0, 4.0, 8.0), (0.010, 0.014, 0.030)
    assert coque_mmg.interpoler_R_prime(3.0, U, R) == pytest.approx(0.012)
    assert coque_mmg.interpoler_R_prime(7.0, U, R) == pytest.approx(0.026)
    assert [coque_mmg.interpoler_R_prime(x, U, R) for x in (0.0, 2.0, 4.0, 8.0, 30.0)] == [
        0.010, 0.010, 0.014, 0.030, 0.030]


def test_5_3_la_courbe_de_resistance_remplace_R0_dans_X(modules):
    """Côte d'Opale : en route droite, X_H = −R′(U)·½ρ·Lpp·d·U², R′ lu dans la courbe de la fiche à la vitesse U."""
    donnees = fiche("ferry_cote_d_opale")
    courbe, dim = donnees["coque"]["resistance"], donnees["dimensions"]
    for noeuds, R in zip(courbe["U_noeuds"], courbe["R_prime"]):
        U = noeuds * NOEUD
        if U > 0.0:
            assert efforts(modules["ferry_cote_d_opale"], U, 0.0, 0.0)[0] == pytest.approx(
                -R * 0.5 * 1025.0 * dim["Lpp"] * dim["d"] * U * U, rel=1e-12)


# --- Intégrales de la traînée transversale ------------------------------------------------------------------------------
def integrales_exactes(v: float, b: float, L: float) -> tuple[Fraction, Fraction]:
    """∫ s·|s| dx et ∫ x·s·|s| dx, s = v + b·x, de −L/2 à L/2, en rationnels : primitives de ±(v + b·x)² de part et
    d'autre de la racine."""
    v, b, L = Fraction(v), Fraction(b), Fraction(L)

    def P0(x):
        return v * v * x + v * b * x * x + b * b * x ** 3 / 3

    def P1(x):
        return v * v * x * x / 2 + 2 * v * b * x ** 3 / 3 + b * b * x ** 4 / 4

    h = L / 2
    if b == 0 or abs(v / b) >= h:
        signe = 1 if v >= 0 else -1
        return signe * (P0(h) - P0(-h)), signe * (P1(h) - P1(-h))
    x0, signe = -v / b, (1 if b > 0 else -1)
    return (signe * ((P0(h) - P0(x0)) - (P0(x0) - P0(-h))), signe * ((P1(h) - P1(x0)) - (P1(x0) - P1(-h))))


def test_5_3_integrales_de_la_trainee_transversale_exactes_a_l_arrondi_pres():
    """« Forme fermée, avec une quadrature de Gauss à nombre de points fixe là où les différences s'annulent mal » :
    erreur relative sous 10⁻¹⁴ contre le calcul exact, jusqu'à |v| = 10⁻¹²·|b|·L/2 et de part et d'autre de la
    frontière |v| = |b|·L/2."""
    L = 320.0
    for b in (1.749e-2, -0.566e-3, 3.1e-7):
        c = abs(b) * L / 2
        for rapport in (1e-12, 3e-9, 2e-6, 4e-3, 0.3, 1.0 - 1e-9, 1.0 + 1e-9, 7.0, 1e5):
            for signe in (1.0, -1.0):
                v = signe * rapport * c
                I0, I1 = coque_mmg.integrales_flux_transversal(v, b, L)
                E0, E1 = integrales_exactes(v, b, L)
                assert abs((Fraction(I0) - E0) / E0) < 1e-14, (v, b)
                assert abs((Fraction(I1) - E1) / E1) < 1e-14, (v, b)

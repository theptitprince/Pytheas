# ETDEL © 2026 — tests des quatre quadrants des hélices à pas fixe : angle d'avance, continuité, signes, latéral
"""Quatre quadrants : docs/10_physique.md § 5.4 « Quatre quadrants »."""

from __future__ import annotations

import math

import pytest

from pytheas.commun.bibliotheque import lister_navires
from pytheas.serveur.physique import quatre_quadrants as qq

from .conftest import NOEUD, RHO, TR_MIN, contexte, donnees, efforts, etat, modele, modele_de, ordres, saut_maximal

U0 = 15.5 * NOEUD
N0 = 73.71 * TR_MIN


def helice_kvlcc2(u: float, regime: float) -> dict:
    m = modele("kvlcc2")
    return contexte(m, etat(m, u=u), ordres(m, regime=regime))["helices"][0]


def test_angle_d_avance_defini_partout():
    """§ 5.4 : β = atan2(u_P, 0,7·π·n·D), défini partout, y compris en n = 0."""
    D = 9.86
    assert qq.angle_avance(3.0, 0.0, D) == pytest.approx(0.5 * math.pi)
    assert qq.angle_avance(-3.0, 0.0, D) == pytest.approx(-0.5 * math.pi)
    assert qq.angle_avance(0.0, 0.0, D) == 0.0
    for u_P, n in ((2.0, 1.2), (2.0, -1.2), (-2.0, -1.2), (-2.0, 1.2)):
        assert qq.angle_avance(u_P, n, D) == pytest.approx(math.atan2(u_P, 0.7 * math.pi * n * D), abs=1e-15)
    publie = helice_kvlcc2(-4.0, -1.0)
    assert publie["beta_4q"] == pytest.approx(math.atan2(publie["u_P"], 0.7 * math.pi * -1.0 * D), abs=1e-12)


@pytest.mark.parametrize("u, regime", [(-2.0, -0.5), (3.0, 0.0), (4.0, -0.6)])
def test_efforts_comme_le_carre_de_la_vitesse_a_angle_d_avance_donne(u, regime):
    """§ 5.4 : T = C_T(β)·½ρ·V²·(π/4)·D² et Q = C_Q(β)·½ρ·V²·(π/4)·D³ : à β donné (vitesse et régime doublés
    ensemble), T et Q quadruplent."""
    simple, double = helice_kvlcc2(u, regime), helice_kvlcc2(2.0 * u, 2.0 * regime)
    assert double["beta_4q"] == pytest.approx(simple["beta_4q"], abs=1e-12)
    assert double["T"] == pytest.approx(4.0 * simple["T"], rel=1e-9)
    assert double["Q"] == pytest.approx(4.0 * simple["Q"], rel=1e-9)


def test_signes_de_la_serie_b4_70():
    """§ 5.4 : forme de la série B4-70 : poussée et couple positifs au point fixe en avant (β = 0), poussée négative
    au point fixe en arrière (β = 180°), hélice bloquée traînée par l'eau (β = 90° : poussée négative)."""
    for P_D in (0.8, 0.9, 1.0):
        serie = qq.SerieB4_70(P_D)
        assert serie.C_T(0.0) > 0.0 and serie.C_Q(0.0) > 0.0
        assert serie.C_T(math.pi) < 0.0
        assert serie.C_T(0.5 * math.pi) < 0.0


@pytest.mark.parametrize("beta", [-2.5, -1.0, 0.3, 1.2, 2.8])
def test_serie_b4_70_interpolation_bornee(beta):
    """§ 5.4 : entre P/D 0,8 et 1,0, interpolation linéaire bornée à [0,8 ; 1,0]."""
    bas, haut, milieu = qq.SerieB4_70(0.8), qq.SerieB4_70(1.0), qq.SerieB4_70(0.9)
    assert milieu.C_T(beta) == pytest.approx(0.5 * (bas.C_T(beta) + haut.C_T(beta)), rel=1e-12)
    assert milieu.C_Q(beta) == pytest.approx(0.5 * (bas.C_Q(beta) + haut.C_Q(beta)), rel=1e-12)
    assert qq.SerieB4_70(0.6).C_T(beta) == bas.C_T(beta) and qq.SerieB4_70(0.6).C_Q(beta) == bas.C_Q(beta)
    assert qq.SerieB4_70(1.3).C_T(beta) == haut.C_T(beta) and qq.SerieB4_70(1.3).C_Q(beta) == haut.C_Q(beta)


@pytest.mark.parametrize("u, regime", [(U0, N0), (0.0, N0), (3.0, 0.9), (U0, 1.1), (14.7, N0)])
def test_polynome_du_navire_exact_au_premier_quadrant(u, regime):
    """§ 5.4 : au premier quadrant, pour J ≤ J_lim, le polynôme MMG du navire s'applique exactement (au bit près)."""
    fiche = donnees("kvlcc2")
    del fiche["helices"][0]["quatre_quadrants"]
    sans = modele_de(fiche)
    reference = contexte(sans, etat(sans, u=u), ordres(sans, regime=regime))["helices"][0]
    publie = helice_kvlcc2(u, regime)
    assert 0.0 <= publie["J_P"] <= 0.80
    assert (publie["T"], publie["X_P"], publie["J_P"]) == (reference["T"], reference["X_P"], reference["J_P"])


@pytest.mark.parametrize("navire", ["kvlcc2", "ferry_hiroshima"])
@pytest.mark.parametrize("u", [5.0, 0.5, 0.0, -5.0])
def test_continuite_en_regime(navire, u):
    """§ 5.4 : formulation définie partout : les efforts ne sautent ni au changement de sens du régime (n = 0), ni au
    bord du domaine du polynôme, ni à la transition de succion (régime balayé de l'arrière toute à l'avant toute)."""
    m = modele(navire)
    pas_de_regime = 0.001 if navire == "kvlcc2" else 0.0022
    series = {"X": [], "Y": [], "N": []}
    for k in range(-1300, 1301):
        F = efforts(m, etat(m, u=u), ordres(m, regime=k * pas_de_regime), "helices")
        series["X"].append(F.X)
        series["Y"].append(F.Y)
        series["N"].append(F.N)
    assert saut_maximal(series["X"]) < 0.01
    for axe in ("Y", "N"):
        if max(abs(x) for x in series[axe]) > 0.0:
            assert saut_maximal(series[axe]) < 0.01


@pytest.mark.parametrize("navire, regime", [("kvlcc2", 1.0), ("kvlcc2", 0.0), ("kvlcc2", -1.0),
                                            ("ferry_hiroshima", 2.2), ("ferry_hiroshima", -2.2)])
def test_continuite_en_vitesse(navire, regime):
    """§ 5.4 : la poussée ne saute pas quand le navire passe de la marche avant à la marche arrière, hélice en avant,
    bloquée ou en arrière."""
    m = modele(navire)
    X = [efforts(m, etat(m, u=k * 0.005), ordres(m, regime=regime), "helices").X for k in range(-1800, 1801)]
    assert saut_maximal(X) < 0.01


def test_regime_positif_pousse_en_avant_quelle_que_soit_la_main():
    """§ 5.4 : n est compté positif dans le sens qui pousse en avant ; la main de l'hélice n'agit que sur les efforts
    latéraux."""
    fiche, m = donnees("ferry_hiroshima"), modele("ferry_hiroshima")
    assert [h["quatre_quadrants"]["main"] for h in fiche["helices"]] == ["gauche", "droite"]
    avant = contexte(m, etat(m), ordres(m, regime=2.0))["helices"]
    arriere = contexte(m, etat(m), ordres(m, regime=-2.0))["helices"]
    assert all(h["X_P"] > 0.0 and h["Y_P"] == 0.0 and h["N_P"] == 0.0 for h in avant)
    assert all(h["X_P"] < 0.0 for h in arriere)
    gauche, droite = arriere
    assert gauche["Y_P"] == pytest.approx(-droite["Y_P"], rel=1e-12) and droite["Y_P"] != 0.0
    assert gauche["N_P"] == pytest.approx(-droite["N_P"], rel=1e-12) and droite["N_P"] > 0.0


def test_efforts_desequilibres_de_l_helice_en_arriere():
    """§ 5.4 : Y_P = ρ·n²·D⁴·Y* et N_P = ρ·n²·D⁴·L·N* ; KVLCC2 : Y* = −0,032 et N* = +0,019 ; une hélice à droite
    fait abattre l'avant sur tribord en arrière (N > 0, § 4.7) ; rien en avant."""
    m = modele("kvlcc2")
    regime, D, L = -1.0, 9.86, 320.0
    e, c = etat(m), ordres(m, regime=regime)
    publie = contexte(m, e, c)["helices"][0]
    echelle = RHO * regime**2 * D**4
    assert publie["Y_P"] == pytest.approx(echelle * -0.032, rel=1e-12)
    assert publie["N_P"] == pytest.approx(echelle * L * 0.019, rel=1e-12)
    F = efforts(m, e, c, "helices")
    assert F.Y == pytest.approx(publie["Y_P"], rel=1e-12) and F.N == pytest.approx(publie["N_P"], rel=1e-12)
    assert F.N > 0.0 and F.X < 0.0
    en_avant = helice_kvlcc2(0.0, 1.0)
    assert en_avant["Y_P"] == 0.0 and en_avant["N_P"] == 0.0


def test_coefficients_lateraux_des_autres_navires():
    """§ 5.4 : hors KVLCC2, Y* = −0,048 et N* = +0,0166 (moyennes de Kitagawa 2024)."""
    ecarts = {}
    for nom in lister_navires():
        if nom.startswith("kvlcc2"):
            continue
        for helice in donnees(nom).get("helices", []):
            table = helice.get("quatre_quadrants", helice)
            if "Y_etoile_arriere" in table:
                valeurs = (table["Y_etoile_arriere"], table["N_etoile_arriere"])
                if valeurs != (-0.048, 0.0166):
                    ecarts[nom] = valeurs
    assert not ecarts


@pytest.mark.parametrize("regime", [1.0, 0.0])
def test_quatrieme_quadrant_sans_sillage(regime):
    """§ 5.4 : au 4e quadrant (n ≥ 0, vitesse axiale < 0), 1 − w_P = 1 pour toute hélice (Takashina 2024)."""
    assert helice_kvlcc2(-3.0, regime)["u_P"] == pytest.approx(-3.0, abs=1e-12)
    fiche, m = donnees("ferry_hiroshima"), modele("ferry_hiroshima")
    u, r = -3.0, 0.01
    publie = contexte(m, etat(m, u=u, r=r), ordres(m, regime=2.0 * regime))["helices"]
    for helice, p in zip(fiche["helices"], publie):
        assert p["u_P"] == pytest.approx(u - helice["y_P"] * r, abs=1e-12)


@pytest.mark.parametrize("u, regime", [(U0, N0), (U0, 0.3 * N0), (U0, -N0), (-3.0, -0.5), (-3.0, 0.5), (3.0, 0.0)])
def test_puissance_absorbee_dans_les_quatre_quadrants(u, regime):
    """§ 5.4 et § 11.9 : l'hélice à pas fixe publie la puissance absorbée 2π·n·Q (jauge de charge du conning), au
    moulinet comme en arrière ; nulle hélice bloquée."""
    publie = helice_kvlcc2(u, regime)
    assert publie["puissance"] == 2.0 * math.pi * publie["n_P"] * publie["Q"]

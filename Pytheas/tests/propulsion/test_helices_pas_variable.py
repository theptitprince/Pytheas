# ETDEL © 2026 — tests des hélices à pas variable : série B, pas commandé, limiteur de charge, drapeau, pas inversé
"""Hélices à pas variable : docs/10_physique.md § 5.4 « Hélices à pas variable » (Côte d'Opale, deux lignes symétriques)."""

from __future__ import annotations

import pytest

from pytheas.serveur.physique import wageningen_b

from .conftest import (
    RHO, TR_MIN, contexte, donnees, efforts, etat, lire, machine_en_service, modele, modele_de, ordres, saut_maximal,
    simuler, vitesse_tenue,
)

NAVIRE = "ferry_cote_d_opale"


def publie(u=0.0, v=0.0, r=0.0, babord=0.0, tribord=0.0, m=None, **autres):
    """Contexte du navire à régime constant, pas réel et pas ordonné égaux sur chaque ligne (fractions de P_D_max)."""
    m = m or modele(NAVIRE)
    c = ordres(m, pas_babord=babord, pas_tribord=tribord, **autres)
    return contexte(m, etat(m, u=u, v=v, r=r, pas_babord=babord, pas_tribord=tribord), c)


def test_serie_b_valeur_publiee():
    """§ 5.4 : courbes de la série B de Wageningen. Valeur publiée : hélice B4-55, P/D 1,004, J 0,7007 : K_T 0,1823 et
    K_Q 0,03124 (exemple 1 de Kuiper 1992, repris par Helma 2020, tableau A3)."""
    assert wageningen_b.K_T(0.7007, 1.004, 0.55, 4) == pytest.approx(0.1823, rel=1e-3)
    assert wageningen_b.K_Q(0.7007, 1.004, 0.55, 4) == pytest.approx(0.03124, rel=1e-3)


def test_regime_de_ligne_constant_et_pas_a_vitesse_limitee():
    """§ 5.4 : régime de ligne constant et pas commandé, à vitesse de variation limitée (0,08 P/D par seconde pour
    le Côte d'Opale)."""
    fiche, m = donnees(NAVIRE), modele(NAVIRE)
    helice = fiche["helices"][0]
    assert helice["vitesse_pas_P_D_s"] == 0.08
    regime = helice["regime_tr_min"] * TR_MIN
    for pas in (0.0, 0.3, 1.0):
        n_P = contexte(m, etat(m, pas_babord=pas, pas_tribord=pas), ordres(m, pas=pas))["n_P"]
        assert n_P == pytest.approx([regime, regime], rel=1e-12)
    apres = simuler(vitesse_tenue(m), etat(m), ordres(m, pas=1.0), 2.0)
    assert lire(m, apres, "pas_babord") == pytest.approx(2.0 * 0.08 / helice["P_D_max"], rel=1e-9)
    assert lire(m, apres, "pas_tribord") == lire(m, apres, "pas_babord")


@pytest.mark.parametrize("u", [0.0, 10.0])
def test_drapeau_ni_poussee_ni_couple(u):
    """§ 5.4 : drapeau : la ligne est débrayée et K_T = K_Q = 0, traînée négligée."""
    babord, tribord = publie(u=u, babord=0.9, tribord=0.9, drapeau_babord=1.0)["helices"]
    assert babord["drapeau"] and (babord["n_P"], babord["K_T"], babord["K_Q"], babord["T"], babord["Q"]) == (0.0,) * 5
    assert babord["X_P"] == 0.0
    assert not tribord["drapeau"] and tribord["T"] > 0.0 and tribord["Q"] > 0.0


@pytest.mark.parametrize("u", [0.0, 5.0, 10.0, -3.0])
@pytest.mark.parametrize("pas", [1.0, -1.0])
def test_limiteur_de_charge_borne_la_puissance(u, pas):
    """§ 5.4 : le pas est borné à tout instant pour que 2π·n·Q ne dépasse pas la puissance admise de la ligne
    (Côte d'Opale : charge en arrière bornée comme en avant)."""
    c = publie(u=u, babord=pas, tribord=pas)
    for helice, admise in zip(c["helices"], c["puissance_max"]):
        assert helice["puissance"] == pytest.approx(2.0 * 3.141592653589793 * helice["n_P"] * helice["Q"], rel=1e-12)
        assert helice["puissance"] <= admise * (1.0 + 1e-9)
    if u == 0.0:      # au point fixe, le pas entier surchargerait la machine : il est réduit
        assert all(h["limite_charge"] and abs(h["pas"]) < 1.0 for h in c["helices"])
        for helice, admise in zip(c["helices"], c["puissance_max"]):
            assert helice["puissance"] == pytest.approx(admise, rel=1e-6)


def test_charge_en_arriere_bornee_a_70_pour_cent_par_defaut():
    """§ 5.4 : en arrière, la charge est bornée à fraction_puissance_arriere fois la puissance admise (0,70 par
    défaut)."""
    fiche = donnees(NAVIRE)
    for helice in fiche["helices"]:
        del helice["fraction_puissance_arriere"]
    c = publie(babord=-1.0, tribord=-1.0, m=modele_de(fiche))
    for helice, admise in zip(c["helices"], c["puissance_max"]):
        assert helice["limite_charge"] and helice["T"] < 0.0
        assert helice["puissance"] == pytest.approx(0.70 * admise, rel=1e-6)


@pytest.mark.parametrize("pas", [0.2, 0.5, 0.65])
def test_pas_inverse_symetrique_au_point_fixe(pas):
    """§ 5.4 : Côte d'Opale, loi symétrique avec α_T = α_Q = 1 et pas effectif 1 (mesure ETDEL : rapport avant/arrière
    quasi 1:1) : au point fixe, T(−P) = −T(P) et Q inchangé."""
    avant, arriere = publie(babord=pas, tribord=pas)["helices"][1], publie(babord=-pas, tribord=-pas)["helices"][1]
    assert avant["T"] > 0.0 and arriere["T"] == pytest.approx(-avant["T"], rel=1e-9)
    assert arriere["Q"] == pytest.approx(avant["Q"], rel=1e-9)


@pytest.mark.parametrize("u, pas", [(4.0, 0.4), (8.0, 0.7)])
def test_principe_de_symetrie_a_chaque_pas_inverse(u, pas):
    """§ 5.4 : loi « symetrie » : T(−P, −V_a) = −T(P, V_a), Q inchangé, à chaque pas inversé."""
    avant = publie(u=u, babord=pas, tribord=pas)["helices"][1]
    # navire culant à la même vitesse d'entrée dans l'hélice, changée de signe (pas de sillage en culant)
    arriere = publie(u=-avant["u_P"], babord=-pas, tribord=-pas)["helices"][1]
    assert arriere["J_P"] == pytest.approx(-avant["J_P"], rel=1e-12)
    assert arriere["K_T"] == pytest.approx(-avant["K_T"], rel=1e-9)
    assert arriere["K_Q"] == pytest.approx(avant["K_Q"], rel=1e-9)


@pytest.mark.parametrize("x", [0.2, 0.5, 1.0])
def test_lignes_opposees_sans_poussee_longitudinale(x):
    """§ 5.4 : une ligne à +x % et l'autre à −x % font craber sans erre (critère E4-13) : au repos, les deux poussées
    s'annulent et il reste un couple d'évolution."""
    m = modele(NAVIRE)
    c = ordres(m, pas_babord=x, pas_tribord=-x)
    e = etat(m, pas_babord=x, pas_tribord=-x)
    babord, tribord = contexte(m, e, c)["helices"]
    F = efforts(m, e, c, "helices")
    assert babord["T"] > 0.0 > tribord["T"]
    assert abs(F.X) < 1e-9 * babord["T"]
    assert F.N > 0.0                      # bâbord en avant, tribord en arrière : abattée sur tribord (§ 4.7)


def test_effort_lateral_en_pas_inverse():
    """§ 5.4 : effort latéral en pas inversé en (θ − θ₀)², nul au pas de poussée nulle, calé pour donner Y* et N* au pas
    arrière maximal ; le signe suit la main : une hélice à droite fait abattre l'avant sur tribord en arrière."""
    fiche = donnees(NAVIRE)
    L = fiche["dimensions"]["Lpp"]
    assert [h["main"] for h in fiche["helices"]] == ["gauche", "droite"]
    for pas in (-0.25, -0.5):
        for helice, p in zip(fiche["helices"], publie(babord=pas, tribord=pas)["helices"]):
            main = 1.0 if helice["main"] == "droite" else -1.0
            echelle = RHO * p["n_P"] ** 2 * helice["D_P"] ** 4 * (pas / helice["pas_arriere_max"]) ** 2 * main
            assert p["Y_P"] == pytest.approx(echelle * helice["Y_etoile_arriere"], rel=1e-9)
            assert p["N_P"] == pytest.approx(echelle * L * helice["N_etoile_arriere"], rel=1e-9)
            assert (p["N_P"] > 0.0) == (helice["main"] == "droite")
    for pas in (0.0, 0.5):
        assert all(p["Y_P"] == 0.0 and p["N_P"] == 0.0 for p in publie(babord=pas, tribord=pas)["helices"])


def test_navire_culant_sans_sillage():
    """§ 5.4 : au 4e quadrant (vitesse axiale < 0), 1 − w_P = 1 pour toute hélice."""
    fiche = donnees(NAVIRE)
    u, r = -3.0, 0.01
    for helice, p in zip(fiche["helices"], publie(u=u, r=r, babord=0.5, tribord=0.5)["helices"]):
        assert p["u_P"] == pytest.approx(u - helice["y_P"] * r, abs=1e-12)


@pytest.mark.parametrize("u", [0.0, 6.0, 12.0])
def test_pas_nul_en_route_couple_faible_et_positif(u):
    """§ 5.4 : à pas nul, l'hélice qui avance freine (poussée négative) mais l'eau ne l'entraîne pas : le couple reste
    celui du point fixe, faible et positif (Hawdon, Carlton & Leathard 1976, fig. 4 et 12 : K_Q ≈ 0,008 de J = 0 à
    0,8)."""
    point_fixe = publie(u=0.0)["helices"][0]
    helice = publie(u=u)["helices"][0]
    assert helice["K_Q"] == pytest.approx(point_fixe["K_Q"], rel=1e-12) and helice["K_Q"] > 0.0
    assert helice["T"] < 0.0 if u > 0.0 else helice["T"] == pytest.approx(0.0, abs=1e-6)


@pytest.mark.parametrize("u", [0.0, 8.0, -3.0])
def test_continuite_en_pas(u):
    """§ 5.4 : pas inversé, pas nul prolongé, petits pas et série B se raccordent : la poussée et le couple ne sautent
    pas quand le pas va de l'arrière toute à l'avant toute."""
    series = {"T": [], "Q": []}
    for k in range(-1000, 1001):
        helice = publie(u=u, babord=k * 0.001, tribord=k * 0.001)["helices"][0]
        series["T"].append(helice["T"])
        series["Q"].append(helice["Q"])
    assert saut_maximal(series["T"]) < 0.01 and saut_maximal(series["Q"]) < 0.01


@pytest.mark.parametrize("pas", [0.6, 0.2, 0.0, -0.6])
def test_continuite_en_vitesse(pas):
    """§ 5.4 : 4e quadrant (pas avant, navire culant) et premier quadrant se raccordent : la poussée ne saute pas quand
    le navire passe de la marche arrière à la marche avant."""
    T = [publie(u=k * 0.005, babord=pas, tribord=pas)["helices"][0]["T"] for k in range(-1200, 2401)]
    assert saut_maximal(T) < 0.01


def test_lignes_symetriques_babord_tribord():
    """§ 4.7 et § 5.4 : deux lignes symétriques : l'état miroir (embardée, lacet et bords échangés) donne la même
    poussée longitudinale et un moment de lacet opposé."""
    m = modele(NAVIRE)

    def helices(v, r, babord, tribord):
        c = ordres(m, pas_babord=babord, pas_tribord=tribord)
        return efforts(m, etat(m, u=6.0, v=v, r=r, pas_babord=babord, pas_tribord=tribord), c, "helices")

    un, miroir = helices(0.8, 0.01, 0.7, 0.4), helices(-0.8, -0.01, 0.4, 0.7)
    assert miroir.X == pytest.approx(un.X, rel=1e-12)
    assert miroir.N == pytest.approx(-un.N, rel=1e-12) and un.N != 0.0


# --- Côte d'Opale en mode manœuvre (machine du jeu) -----------------------------------------------------------------
def test_poussee_au_levier_100_en_mode_manoeuvre():
    """§ 5.4 : Côte d'Opale en mode manœuvre, levier à 100 %, régime constant, point fixe : le limiteur de charge borne le
    pas pour que la ligne ne dépasse pas sa puissance admise."""
    m = modele(NAVIRE, jeu=True)
    c = ordres(m, pas=1.0, mode=1.0)
    for helice in contexte(m, machine_en_service(m, c), c)["helices"]:
        assert helice["limite_charge"] and 0.0 < helice["pas"] < 1.0 and helice["T"] > 0.0


def test_levier_egale_pas_en_mode_manoeuvre():
    """§ 5.4 : Côte d'Opale en mode manœuvre : levier ±x % → pas ±x % de P_D_max, 100 % au levier = P_D_max."""
    m = modele(NAVIRE, jeu=True)
    for levier in (1.0, 0.5, -0.5, -1.0):
        c = ordres(m, pas=levier, mode=1.0)
        assert contexte(m, etat(m), c)["pas_consigne"] == pytest.approx([levier] * 2, abs=1e-12)


def test_mode_combine_arriere_toute():
    """§ 5.4 : le mode combiné suit sa table (−0,62·P_D_max en arrière toute)."""
    m = modele(NAVIRE, jeu=True)
    assert contexte(m, etat(m), ordres(m, pas=-1.0, mode=0.0))["pas_consigne"] == [-0.62, -0.62]

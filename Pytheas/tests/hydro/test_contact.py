# ETDEL © 2026 — tests des contacts physiques (§ 5.10) : contour de coque, défenses, ouvrage nu, efforts loin du port
"""Module de forces « contacts » (`physique/contact.py`) contre docs/10_physique.md § 5.10, « Géométrie », « Défenses »
et « Ouvrage nu ». Port d'essai en mémoire (conftest) : la terre à l'Est, navire cap au Nord, tribord à quai."""

from __future__ import annotations

import math

import numpy as np
import pytest

from pytheas.commun.types import Commandes, EnvironnementLocal
from pytheas.serveur.contacts import ControleurContacts, GeometrieNavire
from pytheas.serveur.physique import contact

from .conftest import DT, NAVIRES, NAVIRES_JOUES, a_quai, fiche, masse, port_d_essai

NOM = "ferry_cote_d_opale"
DEFENSE, QUAI, BOUEE = port_d_essai()
K_DEFENSE = 2.0 * 400.0e3 / 0.7 ** 2          # N/m : k = 2·E_nom/δ_nom², 400 kJ et 70 % d'une saillie de 1 m


def efforts(etat, obstacles, nom: str = NOM):
    """(efforts, ctx["contacts"] ou None) du module contacts du navire sur les obstacles proches donnés."""
    ctx: dict = {}
    rendu = contact.creer(fiche(nom)).efforts(etat, EnvironnementLocal(obstacles=tuple(obstacles)), Commandes(), ctx)
    return rendu, ctx.get("contacts")


# --- Géométrie ---------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("nom", NAVIRES)
def test_5_10_contour_de_coque_convexe_de_13_sommets_a_l_echelle_de_L_OA_et_de_B(nom):
    contour = contact.contour_coque(fiche(nom))
    longueur, largeur, x_milieu = contact.dimensions_contour(fiche(nom))
    assert len(contour) == 13 and largeur == fiche(nom)["dimensions"]["B"]
    assert max(x for x, _ in contour) - x_milieu == pytest.approx(0.5 * longueur)
    assert min(x for x, _ in contour) - x_milieu == pytest.approx(-0.5 * longueur)
    assert (max(y for _, y in contour), min(y for _, y in contour)) == pytest.approx((0.5 * largeur, -0.5 * largeur))
    produits = [(b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
                for a, b, c in zip(contour, contour[1:] + contour[:1], contour[2:] + contour[:2])]
    assert all(p > 0.0 for p in produits) or all(p < 0.0 for p in produits)


@pytest.mark.parametrize("nom", NAVIRES)
def test_5_10_contour_generique_au_bit_pres_sans_demi_largeur_tableau(nom):
    donnees = fiche(nom)
    if "demi_largeur_tableau" in (donnees.get("contact") or {}):
        donnees = {k: v for k, v in donnees.items() if k != "contact"}
    longueur, largeur, x_milieu = contact.dimensions_contour(donnees)
    assert contact.contour_coque(donnees) == tuple((x_milieu + x * longueur, y * largeur)
                                                   for x, y in contact.CONTOUR_COQUE)


@pytest.mark.parametrize("nom, w", [("ferry_cote_d_opale", 12.93), ("roulier_coraggio", 12.37)])
def test_5_10_demi_largeur_tableau_de_fiche_tableau_et_hanche(nom, w):
    """Tableau en (−0,50 ; ±w/B), hanche à 0,4878·B (proportion de la hanche générique), contour convexe (test du dessus)."""
    assert fiche(nom)["contact"]["demi_largeur_tableau"] == w
    contour = contact.contour_coque(fiche(nom))
    longueur, largeur, x_milieu = contact.dimensions_contour(fiche(nom))
    assert contour[6] == pytest.approx((x_milieu - 0.5 * longueur, w)) and contour[7] == pytest.approx((contour[6][0], -w))
    t = w / largeur
    corde = 0.5 - (0.5 - t) * 2.0 / 3.0
    h = corde + (0.43 - 0.5 + 0.2 * 2.0 / 3.0) / (0.2 * 2.0 / 3.0) * (0.5 - corde)
    assert contour[5] == pytest.approx((x_milieu - 0.46 * longueur, h * largeur))
    assert contour[8] == pytest.approx((x_milieu - 0.46 * longueur, -h * largeur))
    with pytest.raises(ValueError):
        contact.contour_coque({**fiche(nom), "contact": {"demi_largeur_tableau": 0.5 * largeur}})


def test_5_10_abordage_par_axes_separateurs():
    coque = contact.contour_coque(fiche(NOM))
    B = fiche(NOM)["dimensions"]["B"]
    ici = contact.points_plan(coque, 0.0, 0.0, 0.0)
    assert contact.polygones_se_coupent(ici, contact.points_plan(coque, 30.0, 0.9 * B, 0.3))
    assert not contact.polygones_se_coupent(ici, contact.points_plan(coque, 0.0, 1.1 * B, 0.0))
    assert not contact.polygones_se_coupent(ici, contact.points_plan(coque, 400.0, 0.0, math.pi / 2))


def test_5_10_bouee_disque_de_1_5_m_et_index_a_mailles_de_500_m():
    assert BOUEE.genre == contact.BOUEE and BOUEE.rayon == 1.5
    assert contact.CELLULE_INDEX == 500.0
    index = contact.IndexObstacles((BOUEE, QUAI, DEFENSE))
    assert index.proches(0.0, -30.0, 150.0) == (QUAI, DEFENSE)          # dans l'ordre de la zone, bouée trop loin
    assert index.proches(5000.0, 5000.0, 150.0) == ()


# --- Défenses ----------------------------------------------------------------------------------------------------------
def test_5_10_defense_sans_fiche_400_kJ_70_pour_cent_de_la_saillie_et_0_2():
    assert (DEFENSE.energie_nominale, DEFENSE.ecrasement_nominal, DEFENSE.frottement) == (400.0e3, 0.7, 0.2)
    assert DEFENSE.raideur == pytest.approx(K_DEFENSE) and DEFENSE.amortissement == 0.15
    assert DEFENSE.normale == pytest.approx((0.0, -1.0))                # vers l'eau, à l'Ouest


def test_5_10_fiche_de_la_defense_et_ressort_equivalent_en_energie():
    defense, _, _ = port_d_essai({"energie": 900.0e3, "ecrasement": 0.5, "frottement": 0.3}, largeur=1.6)
    assert (defense.energie_nominale, defense.ecrasement_nominal, defense.frottement) == (900.0e3, 0.5, 0.3)
    assert 0.5 * defense.raideur * 0.5 ** 2 == pytest.approx(900.0e3)   # ½·k·δ_nom² = E_nom


def test_5_10_reaction_k_delta_le_long_de_la_normale_dans_le_plan_seulement():
    """Navire immobile, tribord enfoncé de 0,2 m dans la défense : repoussé vers bâbord de k·δ."""
    rendu, publies = efforts(a_quai(NOM, 0.2), (DEFENSE,))
    assert publies[0]["delta"] == pytest.approx(0.2) and publies[0]["F_n"] == pytest.approx(K_DEFENSE * 0.2)
    assert rendu.Y == pytest.approx(-K_DEFENSE * 0.2) and rendu.X == pytest.approx(0.0, abs=1e-6)
    assert abs(rendu.N) <= 5.0 * K_DEFENSE * 0.2                        # point d'appui sur les 10 m de la défense
    assert (rendu.Z, rendu.K, rendu.M) == (0.0, 0.0, 0.0)


def test_5_10_sans_ecrasement_pas_d_effort():
    rendu, publies = efforts(a_quai(NOM, -0.05), (DEFENSE, QUAI, BOUEE))
    assert publies is None and tuple(rendu) == (0.0,) * 6


def test_5_10_amortissement_de_la_defense():
    """ζ = 0,15 : à l'écrasement, la réaction croît de 2·ζ·√(k·m)·(vitesse d'écrasement)."""
    rendu, _ = efforts(a_quai(NOM, 0.2, v=0.1), (DEFENSE,))
    amortissement = 2.0 * 0.15 * math.sqrt(K_DEFENSE * masse(NOM))
    assert rendu.Y == pytest.approx(-(K_DEFENSE * 0.2 + amortissement * 0.1), rel=1e-9)


@pytest.mark.parametrize("u", (1.0, -1.0, 0.05))
def test_5_10_frottement_regularise(u):
    """μ·F_n·tanh(v_t/0,05 m/s), μ = 0,2, opposé au glissement le long de la défense."""
    rendu, _ = efforts(a_quai(NOM, 0.2, u=u), (DEFENSE,))
    assert rendu.X == pytest.approx(-0.2 * K_DEFENSE * 0.2 * math.tanh(u / 0.05), rel=1e-9)
    assert rendu.X * u < 0.0 and rendu.Y == pytest.approx(-K_DEFENSE * 0.2, rel=1e-9)


@pytest.mark.parametrize("nom", NAVIRES_JOUES)
def test_5_10_defense_figee_quand_son_energie_depasse_l_energie_nominale(nom):
    """« Défense chargée au-delà de son énergie nominale (½·k·δ² > E_nom) » : figé juste au-delà de l'écrasement δ_E
    où ½·k·δ_E² = E_nom, pas juste en deçà ; la raideur bornée pour le pas de 20 ms ne fait que reculer δ_E au-delà
    de δ_nom (chalutier de 16 m)."""
    k = contact.raideur(DEFENSE, masse(nom))
    delta_e = math.sqrt(2.0 * DEFENSE.energie_nominale / k)
    assert contact.energie_defense(DEFENSE, delta_e, masse(nom)) == pytest.approx(DEFENSE.energie_nominale)
    assert delta_e >= DEFENSE.ecrasement_nominal * (1.0 - 1e-12)
    controleur = ControleurContacts({"A": GeometrieNavire.depuis_navire(fiche(nom))})
    env = EnvironnementLocal(obstacles=(DEFENSE,), hauteurs_eau=np.full(5, math.inf))
    for facteur, fige in ((0.98, False), (1.02, True)):
        nouveaux, _ = controleur.examiner(7, {"A": a_quai(nom, facteur * delta_e)}, {"A": env}, frozenset())
        assert ("A" in nouveaux and "fige" in nouveaux["A"].discrets) == fige, facteur


@pytest.mark.parametrize("nom", NAVIRES)
def test_5_10_raideur_bornee_pour_rester_integrable_au_pas_de_20_ms(nom):
    """RK4 est stable tant que ω·dt < 2,78 : la défense, même raide devant le navire, reste en deçà."""
    raide, _, _ = port_d_essai({"energie": 4000.0e3, "ecrasement": 0.2}, largeur=1.0)
    for obstacle in (DEFENSE, raide, QUAI):
        assert math.sqrt(contact.raideur(obstacle, masse(nom)) / masse(nom)) * DT < 2.78


# --- Ouvrage nu --------------------------------------------------------------------------------------------------------
def test_5_10_ouvrage_nu_penalite_de_periode_propre_4_s():
    """ζ = 0,3, μ = 0,3 ; raideur telle que 2π·√(m/k) = 4 s."""
    assert QUAI.genre == contact.OUVRAGE and (QUAI.amortissement, QUAI.frottement) == (0.3, 0.3)
    assert QUAI.normale == pytest.approx((0.0, -1.0))
    assert 2.0 * math.pi * math.sqrt(masse(NOM) / contact.raideur(QUAI, masse(NOM))) == pytest.approx(4.0)
    rendu, publies = efforts(a_quai(NOM, 0.03, face=0.0, n=150.0), (QUAI,))
    assert publies[0]["delta"] == pytest.approx(0.03)
    assert rendu.Y == pytest.approx(-masse(NOM) * (2.0 * math.pi / 4.0) ** 2 * 0.03, rel=1e-9)


# --- Loin du port --------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("obstacles", ((), (BOUEE,), (DEFENSE, QUAI)), ids=("aucun obstacle", "bouee", "ouvrages loin"))
def test_5_10_loin_du_port_le_module_rend_moins_zero(obstacles):
    """−0,0 ajouté à un effort le laisse identique au bit près, même s'il vaut −0,0."""
    rendu, publies = efforts(a_quai(NOM, 0.0, face=-500.0), obstacles)
    assert publies is None
    assert all(x == 0.0 and math.copysign(1.0, x) == -1.0 for x in rendu)
    for effort in (1234.5, -0.0, 0.0, 5e-324):
        assert math.copysign(1.0, effort + rendu.X) == math.copysign(1.0, effort) and effort + rendu.X == effort

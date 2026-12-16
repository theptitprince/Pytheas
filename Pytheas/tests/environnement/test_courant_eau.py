# ETDEL © 2026 — tests du courant, de la hauteur d'eau, de la marée fixe et de la masse volumique (§ 5.8)
"""Fournisseur d'environnement (`environnement/champs.py`, `uniforme.py`) tel que le § 5.8 est en vigueur aujourd'hui
(docs/10_physique.md) ; conventions du § 4.5 (vecteurs « vers où va le fluide ») et du § 4.7 (ψ_g = ψ − γ)."""

from __future__ import annotations

import math

import numpy as np
import pytest

from pytheas.commun.maree import ErreurMaree
from pytheas.commun.types import POINTS_CARENE, EnvironnementLocal, ReglagesEnvironnement
from pytheas.serveur.environnement import EnvironnementUniforme
from pytheas.serveur.integrateur import evaluer
from pytheas.serveur.monde import Monde
from pytheas.serveur.navire import modele_depuis_navire
from pytheas.commun.types import Commandes

from .conftest import CENTRE_E, CENTRE_N, au_vrai, etat, vers

PENTE = (-3000.0, 0.0)          # point de la zone d'essai où le fond est en pente (41,9 m), depuis le centre


def courant_constant(vecteur_ne):
    """Fournisseur d'un courant uniforme et constant dans le repère de calcul, eau profonde, sans vent."""
    champ = np.tile(np.array([vecteur_ne[0], vecteur_ne[1], 0.0]), (3, 1))
    return lambda nom, x, pas, reglages: (EnvironnementLocal(courant=champ), x.aleas)


# --- Courant et vent réglés : conventions ---------------------------------------------------------------------------------
def test_5_8_courant_uniforme_porte_vers_sa_direction_aux_trois_points(fournisseur):
    env, _ = fournisseur()("A", etat(), 0, ReglagesEnvironnement(courant_vitesse=1.5, courant_direction=math.radians(60.0)))
    env = au_vrai(env)
    assert env.courant.shape == (3, 3)
    for point in env.courant:
        assert point[:2] == pytest.approx(vers(1.5, 60.0), abs=1e-12) and point[2] == 0.0
    assert env.courant_milieu[:2] == pytest.approx(vers(1.5, 60.0), abs=1e-12)


def test_5_7_vent_regle_par_la_direction_d_ou_il_vient(fournisseur):
    """§ 4.5 : vecteur « vers où va l'air » ; un vent du 090 va vers l'Ouest."""
    env, _ = fournisseur()("A", etat(), 0, ReglagesEnvironnement(vent_vitesse=12.0, vent_direction=math.radians(90.0)))
    assert au_vrai(env).vent_vrai_10m == pytest.approx(vers(12.0, 270.0), abs=1e-12)


def test_5_8_sans_reglage_ni_vent_ni_courant(fournisseur):
    """Zone d'essai : sans courant de marée ; rien ne bouge sans réglage, à toute heure."""
    for pas in (0, 100_000, 2_000_000):
        env, _ = fournisseur()("A", etat(), pas, ReglagesEnvironnement())
        assert not env.courant.any() and not env.vent_vrai_10m.any() and not env.rafale.any()


def test_4_7_directions_vraies_ramenees_au_plan_par_la_convergence(fournisseur, zone_essai):
    """ψ_g = ψ − γ : un courant portant au Nord vrai porte à −γ du Nord grille (zone d'essai, à l'Ouest du méridien
    1°20′ O du Lambert Manche : γ < 0, vers l'Est du Nord grille)."""
    n, e = 5000.0, 9000.0
    gamma = math.radians(float(zone_essai.plan.convergence(*zone_essai.plan.vers_wgs84(CENTRE_N + n, CENTRE_E + e))))
    assert gamma < -1e-4
    env, _ = fournisseur()("A", etat(n, e), 0, ReglagesEnvironnement(
        vent_vitesse=10.0, vent_direction=0.0, courant_vitesse=1.0, courant_direction=0.0))
    assert math.atan2(env.courant_milieu[1], env.courant_milieu[0]) == pytest.approx(-gamma, abs=1e-9)
    assert math.atan2(-env.vent_vrai_10m[1], -env.vent_vrai_10m[0]) == pytest.approx(-gamma, abs=1e-9)


def test_5_8_meme_calcul_que_le_fournisseur_uniforme_au_bit_pres(fournisseur, zone_essai):
    """Sans marée variable, sans zone, sans rafale et sans eau de densité variable."""
    f = fournisseur()
    uniforme = EnvironnementUniforme.depuis_zone(zone_essai)
    uniforme.declarer_navire("A", *f.dimensions["A"], 214.5)
    reglages = ReglagesEnvironnement(vent_vitesse=13.0, vent_direction=1.1, courant_vitesse=1.2, courant_direction=4.0)
    for x in (etat(), etat(*PENTE, cap=0.7), etat(5000.0, 9000.0, cap=-2.0)):
        a, _ = f("A", x, 1234, reglages)
        b, _ = uniforme("A", x, 1234, reglages)
        for champ in ("hauteurs_eau", "courant", "vent_vrai_10m", "rafale"):
            assert getattr(a, champ).tobytes() == getattr(b, champ).tobytes(), champ
        assert a.masse_volumique_eau == b.masse_volumique_eau


def test_4_5_fournisseur_fonction_pure(fournisseur):
    """Fonction pure du pas et de l'état : état intact, générateurs rendus tels quels, même réponse deux fois."""
    f = fournisseur()
    x = etat(*PENTE, cap=0.4, u=3.0)
    avant = x.empreinte()
    reglages = ReglagesEnvironnement(vent_vitesse=10.0, courant_vitesse=1.0, facteur_rafale=1.23)
    a, aleas = f("A", x, 500, reglages)
    f("A", x, 900, reglages)
    b, _ = f("A", x, 500, reglages)
    assert aleas is x.aleas and x.empreinte() == avant
    assert a.rafale.tobytes() == b.rafale.tobytes() and a.hauteurs_eau.tobytes() == b.hauteurs_eau.tobytes()


def test_position_non_finie_sans_exception(fournisseur):
    """Cas limite : un état divergent ne doit pas arrêter la boucle physique."""
    reglages = ReglagesEnvironnement(vent_vitesse=10.0, courant_vitesse=1.0, facteur_rafale=1.23)
    for valeur in (math.nan, math.inf, 1e300):
        env, _ = fournisseur()("A", etat(valeur, 0.0), 10, reglages)
        assert env.masse_volumique_eau == 1025.0


# --- Effet du courant sur le navire (§ 4.7, § 5.2) -----------------------------------------------------------------------
@pytest.fixture(scope="module")
def cote_d_opale():
    """Côte d'Opale sans le module vent (§ 4.5 : module désactivable) : sans lui, la vitesse fond donnerait un vent
    apparent (§ 5.7) qui s'ajouterait à l'effet du courant, seul objet de ces essais."""
    return modele_depuis_navire("ferry_cote_d_opale", desactives=("vent",))


def test_5_8_navire_stoppe_porte_par_le_courant_reste_a_sa_vitesse(cote_d_opale):
    """Hydrodynamique sur la vitesse relative à l'eau : stoppé, à la vitesse fond du courant, plus aucun effort."""
    courant = vers(1.0, 90.0)                                        # porte à l'Est, navire cap au Nord : par le travers
    fournir = courant_constant(courant)
    x = cote_d_opale.etat_initial(nu=(0.0, 1.0, 0.0, 0.0, 0.0, 0.0))
    derivee, ctx = evaluer(cote_d_opale, x, Commandes(), fournir("A", x, 0, None)[0])
    assert ctx["nu_r"][:2] == pytest.approx([0.0, 0.0], abs=1e-12)
    assert derivee[6:12] == pytest.approx(np.zeros(6), abs=1e-9)     # aucune accélération
    assert derivee[0:2] == pytest.approx(courant, abs=1e-12)         # vitesse fond = courant

    monde = Monde(environnement=fournir)
    monde.ajouter_navire("A", cote_d_opale, x)
    for _ in range(500):
        monde.avancer()
    assert monde.etats["A"].eta[:2] == pytest.approx(courant * 10.0, abs=1e-6)     # 10 s à 1 m/s vers l'Est
    assert monde.etats["A"].eta[5] == pytest.approx(0.0, abs=1e-9)


def test_5_8_invariance_en_courant_uniforme(cote_d_opale):
    """§ 5.2 : en courant uniforme et constant, le mouvement relatif à l'eau est celui sans courant (navire sur
    son erre, en embardée et en giration)."""
    courant = np.array([0.8, -1.3])
    relatif = (6.0, 0.4, 0.0, 0.0, 0.0, 0.01)                         # vitesse sur l'eau de départ
    calme = Monde()
    calme.ajouter_navire("A", cote_d_opale, cote_d_opale.etat_initial(nu=relatif))
    porte = Monde(environnement=courant_constant(courant))
    # Cap 0 au départ : le courant du repère de calcul s'ajoute tel quel à (u, v).
    porte.ajouter_navire("A", cote_d_opale, cote_d_opale.etat_initial(
        nu=(relatif[0] + courant[0], relatif[1] + courant[1], 0.0, 0.0, 0.0, relatif[5])))
    for _ in range(1000):
        calme.avancer()
        porte.avancer()
    a, b = calme.etats["A"], porte.etats["A"]
    assert b.eta[5] == pytest.approx(a.eta[5], abs=1e-9)
    assert b.eta[:2] - courant * calme.heure == pytest.approx(a.eta[:2], abs=1e-6)
    assert b.nu[5] == pytest.approx(a.nu[5], abs=1e-10)


@pytest.mark.lent
def test_5_8_navire_stoppe_derive_vers_la_vitesse_du_courant(cote_d_opale):
    """Parti immobile sur le fond dans 1 m/s de courant traversier, machines stoppées : il prend la vitesse du
    courant (plus de 0,7 m/s en 5 min, toujours croissant, sans jamais la dépasser)."""
    monde = Monde(environnement=courant_constant(vers(1.0, 90.0)))
    monde.ajouter_navire("A", cote_d_opale, cote_d_opale.etat_initial())
    vitesses = []
    for pas in range(15000):
        monde.avancer()
        if pas % 1500 == 1499:
            vitesses.append(float(monde.etats["A"].nu[1]))
    assert all(b > a for a, b in zip(vitesses, vitesses[1:]))
    assert 0.7 < vitesses[-1] < 1.0
    assert abs(monde.etats["A"].nu[0]) < 0.05


# --- Hauteur d'eau = sonde + marée ----------------------------------------------------------------------------------------
def test_5_8_hauteurs_aux_cinq_points_de_carene(fournisseur, zone_essai):
    """Avant et arrière à ±Lpp/2, flancs à ±B/2, placés par la position et le cap du navire."""
    f = fournisseur()
    Lpp, B = f.dimensions["A"]
    n, e = PENTE
    sonde = lambda dn, de: float(zone_essai.hauteurs_eau(np.array([CENTRE_N + n + dn]), np.array([CENTRE_E + e + de]))[0])
    i = {nom: k for k, nom in enumerate(POINTS_CARENE)}
    nord, _ = f("A", etat(n, e), 0, ReglagesEnvironnement())
    assert nord.hauteurs_eau.shape == (5,)
    assert nord.hauteurs_eau[i["milieu"]] == pytest.approx(sonde(0.0, 0.0))
    assert nord.hauteurs_eau[i["avant"]] == pytest.approx(sonde(Lpp / 2, 0.0))
    assert nord.hauteurs_eau[i["arriere"]] == pytest.approx(sonde(-Lpp / 2, 0.0))
    assert nord.hauteurs_eau[i["tribord"]] == pytest.approx(sonde(0.0, B / 2))
    assert nord.hauteurs_eau[i["babord"]] == pytest.approx(sonde(0.0, -B / 2))
    assert nord.hauteurs_eau[i["avant"]] != nord.hauteurs_eau[i["arriere"]]          # le fond est bien en pente
    est, _ = f("A", etat(n, e, cap=math.pi / 2), 0, ReglagesEnvironnement())
    assert est.hauteurs_eau[i["avant"]] == pytest.approx(sonde(0.0, Lpp / 2))
    assert est.hauteurs_eau[i["tribord"]] == pytest.approx(sonde(-B / 2, 0.0))


def test_5_8_profil_de_berge_de_77_points(fournisseur):
    env, _ = fournisseur()("A", etat(*PENTE), 0, ReglagesEnvironnement())
    assert env.profil_berge.shape == (77,)


def test_5_8_hauteur_d_eau_egale_sonde_plus_maree(fournisseur):
    sans, _ = fournisseur()("A", etat(*PENTE), 0, ReglagesEnvironnement())
    avec, _ = fournisseur(maree_m=2.5)("A", etat(*PENTE), 0, ReglagesEnvironnement())
    assert avec.hauteurs_eau == pytest.approx(sans.hauteurs_eau + 2.5, abs=1e-12)
    assert avec.profil_berge == pytest.approx(sans.profil_berge + 2.5, abs=1e-12)


def test_5_8_hauteur_d_eau_jamais_negative(fournisseur):
    """Fond sec : hauteur d'eau au moins 0."""
    env, _ = fournisseur(maree_m=-200.0)("A", etat(*PENTE), 0, ReglagesEnvironnement())
    assert env.hauteurs_eau.tolist() == [0.0] * 5 and not env.profil_berge.any()


def test_5_8_maree_fixe_nulle_par_defaut(fournisseur, zone_essai):
    assert zone_essai.maree == 0.0
    f = fournisseur()
    hauteurs = [f("A", etat(), pas, ReglagesEnvironnement())[0].hauteurs_eau[1] for pas in (0, 90_000, 1_000_000)]
    assert hauteurs == [30.0, 30.0, 30.0]


def test_5_8_maree_de_zone_refusee(fournisseur):
    """[maree] modele autre que « fixe » : plus servi, refusé avec son motif."""
    with pytest.raises(ErreurMaree, match="modele = 'synthetique'"):
        fournisseur(maree_modele={"modele": "synthetique"})


def test_5_8_scenario_qui_ecrit_maree_m_garde_sa_maree_fixe(fournisseur):
    f = fournisseur(maree_modele={"modele": "synthetique"}, maree_m=1.5)
    hauteurs = [f("A", etat(), pas, ReglagesEnvironnement())[0].hauteurs_eau[1] for pas in (0, 45_000, 90_000)]
    assert hauteurs == [31.5, 31.5, 31.5]


# --- Masse volumique de l'eau ---------------------------------------------------------------------------------------------
def points_eau(zone, *points):
    return tuple({"lat": float(lat), "lon": float(lon), "masse_volumique": rho}
                 for (lat, lon), rho in ((zone.plan.vers_wgs84(CENTRE_N + n, CENTRE_E + e), rho)
                                         for n, e, rho in points))


def test_5_8_masse_volumique_de_la_zone(fournisseur, zone_essai):
    assert zone_essai.masse_volumique_eau == 1025.0
    for x in (etat(), etat(*PENTE), etat(9000.0, -9000.0)):
        assert fournisseur()("A", x, 0, ReglagesEnvironnement())[0].masse_volumique_eau == 1025.0


def test_5_8_masse_volumique_interpolee_entre_les_points_declares(fournisseur, zone_essai):
    f = fournisseur(masses_volumiques=points_eau(zone_essai, (0.0, -100.0, 1000.0), (0.0, 100.0, 1020.0)))
    rho = lambda e: f("A", etat(0.0, e), 0, ReglagesEnvironnement())[0].masse_volumique_eau
    assert rho(-100.0) == pytest.approx(1000.0, abs=0.01)             # au point déclaré : sa valeur
    assert rho(100.0) == pytest.approx(1020.0, abs=0.01)
    assert rho(0.0) == pytest.approx(1010.0, abs=0.01)                # à mi-chemin : la moyenne
    assert rho(-100.0) < rho(-50.0) < rho(0.0) < rho(50.0) < rho(100.0)


def test_5_8_enfoncement_en_eau_moins_dense(fournisseur, zone_essai, navires):
    """ΔT = d·(C_b/C_wp)·(ρ_zone/ρ − 1), C_wp = (1 + 2·C_b)/3, compté comme une baisse de la hauteur d'eau."""
    dim = navires["ferry_cote_d_opale"]["dimensions"]
    f = fournisseur(masses_volumiques=points_eau(zone_essai, (0.0, 0.0, 1000.0)))
    douce, _ = f("A", etat(), 0, ReglagesEnvironnement())
    salee, _ = fournisseur()("A", etat(), 0, ReglagesEnvironnement())
    attendu = dim["d"] * dim["C_b"] / ((1.0 + 2.0 * dim["C_b"]) / 3.0) * (1025.0 / 1000.0 - 1.0)
    assert attendu == pytest.approx(0.131, abs=0.001)
    assert douce.masse_volumique_eau == pytest.approx(1000.0, abs=0.01)
    assert salee.hauteurs_eau - douce.hauteurs_eau == pytest.approx(np.full(5, attendu), rel=1e-4)
    assert salee.profil_berge - douce.profil_berge == pytest.approx(np.full(77, attendu), rel=1e-4)


def test_5_8_pas_d_enfoncement_en_eau_plus_dense(fournisseur, zone_essai):
    f = fournisseur(masses_volumiques=points_eau(zone_essai, (0.0, 0.0, 1030.0)))
    assert f("A", etat(), 0, ReglagesEnvironnement())[0].hauteurs_eau.tolist() == [30.0] * 5

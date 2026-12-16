# ETDEL © 2026 — tests des propulseurs latéraux : signes, efficacité selon la vitesse, montée, alimentation, défauts
"""Propulseurs latéraux : docs/10_physique.md § 5.6 ; conventions de signe § 4.7."""

from __future__ import annotations

import math

import numpy as np
import pytest

from pytheas.commun.types import EnvironnementLocal
from pytheas.serveur.integrateur import evaluer
from pytheas.serveur.navire import ddl_navire

from .conftest import (
    G, PAS, contexte, derivee, donnees, efforts, etat, lire, machine_en_service, modele, modele_de, ordres, poser,
    simuler, vitesse_tenue,
)

NAVIRE = "ferry_hiroshima"       # un propulseur d'étrave, sans mode requis
ACTIONNEUR = "propulseur_etrave"


def propulseur(reel: float, u: float = 0.0, v: float = 0.0, m=None):
    """(efforts du module, grandeurs publiées du propulseur) du ferry d'Hiroshima, régime réel posé (fraction)."""
    m = m or modele(NAVIRE)
    e, c = etat(m, u=u, v=v, **{ACTIONNEUR: reel}), ordres(m)
    return efforts(m, e, c, "propulseurs_lateraux"), contexte(m, e, c)["propulseurs"][0]


def vitesse_a(Fn: float) -> float:
    return Fn * math.sqrt(G * donnees(NAVIRE)["dimensions"]["Lpp"])


# --- Efforts -------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("reel", [1.0, 0.5, 0.25, -0.5, -1.0])
def test_poussee_et_signes_navire_stoppe(reel):
    """§ 5.6 : T = T_max·ν·|ν| ; ν > 0 pousse l'étrave sur tribord (Y > 0 et, propulseur sur l'avant, N > 0 : § 4.7) ;
    Y_B = T et N_B = x_B·T navire stoppé (f_Y = f_N = 1, f_X = 0)."""
    fiche = donnees(NAVIRE)
    p, L = fiche["propulseurs"][0], fiche["dimensions"]["Lpp"]
    T = p["poussee_max_N"] * reel * abs(reel)
    F, publie = propulseur(reel)
    assert publie["T"] == pytest.approx(T, rel=1e-12)
    assert (F.X, F.Y, F.N) == pytest.approx((0.0, T, p["x_prime"] * L * T), rel=1e-12)
    assert p["x_prime"] > 0.0 and F.Y * reel > 0.0 and F.N * reel > 0.0


@pytest.mark.parametrize("Fn, f_X, f_Y, f_N, hors_domaine", [
    (0.0, 0.0, 1.0, 1.0, False), (0.05, -0.25, 0.625, 0.775, False), (0.1, -0.5, 0.25, 0.55, False),
    (0.15, -0.75, 0.25, 0.55, False), (0.2, -1.0, 0.25, 0.55, False), (0.3, -1.0, 0.25, 0.55, True),
])
def test_efficacite_selon_la_vitesse(Fn, f_X, f_Y, f_N, hors_domaine):
    """§ 5.6 : Y_B = T·f_Y(Fn) et N_B = x_B·T·f_N(Fn), X_B = |T|·f_X(Fn) en route droite ; courbes du ferry de 155 m
    (f_Y = 0,25 et f_N = 0,55 à Fn = 0,1 ; −f_X = 1 à Fn = 0,2), interpolées et tenues au-delà du dernier point."""
    fiche = donnees(NAVIRE)
    p, L = fiche["propulseurs"][0], fiche["dimensions"]["Lpp"]
    T = p["poussee_max_N"]
    F, publie = propulseur(1.0, u=vitesse_a(Fn))
    assert publie["Fn"] == pytest.approx(Fn, abs=1e-12)
    assert F.Y == pytest.approx(T * f_Y, rel=1e-9)
    assert F.N == pytest.approx(p["x_prime"] * L * T * f_N, rel=1e-9)
    assert F.X == pytest.approx(T * f_X, rel=1e-9, abs=1e-6)
    assert publie["hors_domaine"] == hors_domaine


@pytest.mark.parametrize("reel", [1.0, -1.0, 0.6])
def test_trainee_du_jet_contre_le_mouvement(reel):
    """§ 5.6 : X_B = |T|·f_X(Fn)·u/U : la traînée du jet, quel que soit le sens de poussée, orientée contre le
    mouvement."""
    T = abs(donnees(NAVIRE)["propulseurs"][0]["poussee_max_N"] * reel * abs(reel))
    u = vitesse_a(0.2)
    en_avant, _ = propulseur(reel, u=u)
    culant, _ = propulseur(reel, u=-u)
    assert en_avant.X == pytest.approx(-T, rel=1e-9) and culant.X == pytest.approx(T, rel=1e-9)
    en_derive, publie = propulseur(reel, u=0.6 * u, v=0.8 * u)            # U inchangé, u/U = 0,6
    assert publie["Fn"] == pytest.approx(0.2, abs=1e-12)
    assert en_derive.X == pytest.approx(-0.6 * T, rel=1e-9)
    en_travers, _ = propulseur(reel, u=0.0, v=u)
    assert en_travers.X == pytest.approx(0.0, abs=1e-9 * T)


def test_symetrie_des_deux_sens_de_poussee():
    """§ 4.7 : la poussée sur bâbord est l'opposée de la poussée sur tribord (Y et N), la traînée est la même."""
    tribord, _ = propulseur(0.8, u=vitesse_a(0.07))
    babord, _ = propulseur(-0.8, u=vitesse_a(0.07))
    assert babord.Y == pytest.approx(-tribord.Y, rel=1e-12) and babord.N == pytest.approx(-tribord.N, rel=1e-12)
    assert babord.X == pytest.approx(tribord.X, rel=1e-12) and tribord.X < 0.0


def test_le_courant_agit_par_le_nombre_de_froude():
    """§ 5.6 : le courant agit par Fn (vitesse relative à l'eau) : navire stoppé sur le fond, courant debout, le
    propulseur perd son efficacité comme en route à la même vitesse sur l'eau."""
    m = modele(NAVIRE)
    vitesse = vitesse_a(0.1)
    courant = EnvironnementLocal(courant=np.tile([-vitesse, 0.0, 0.0], (3, 1)))     # cap au Nord, courant vers le Sud
    publie = evaluer(m, etat(m, **{ACTIONNEUR: 1.0}), ordres(m), courant)[1]["propulseurs"][0]
    assert publie["Fn"] == pytest.approx(0.1, abs=1e-12)
    assert (publie["f_Y"], publie["f_N"]) == pytest.approx((0.25, 0.55), rel=1e-9)
    assert publie["X"] < 0.0


# --- Montée en régime ----------------------------------------------------------------------------------------------
def test_montee_en_regime():
    """§ 5.6 : ν rejoint l'ordre (−1 à +1) à vitesse 1/t_m, avec une zone linéaire de fin de rampe, sans dépassement."""
    m = modele(NAVIRE)
    t_m = donnees(NAVIRE)["propulseurs"][0]["temps_montee_s"]
    vues = []
    fin = simuler(vitesse_tenue(m), etat(m), ordres(m, **{ACTIONNEUR: 1.0}), 2.0 * t_m,
                  lambda t, x: vues.append((t, lire(m, x, ACTIONNEUR))))
    a_mi_course = next(valeur for t, valeur in vues if abs(t - 0.5 * t_m) < 0.5 * PAS)
    assert a_mi_course == pytest.approx(0.5, rel=1e-9)
    assert all(b >= a for (_, a), (_, b) in zip(vues, vues[1:])) and max(valeur for _, valeur in vues) <= 1.0
    assert lire(m, fin, ACTIONNEUR) == pytest.approx(1.0, abs=1e-6)
    # renverse : de +1 à −1 en deux temps de montée
    renverse = simuler(vitesse_tenue(m), fin, ordres(m, **{ACTIONNEUR: -1.0}), t_m)
    assert lire(m, renverse, ACTIONNEUR) == pytest.approx(0.0, abs=1e-6)


def test_ordre_borne_a_100_pour_cent():
    """§ 5.6 : l'ordre va de −1 à +1 : au-delà, le régime réel ne dépasse pas 100 %."""
    m = modele(NAVIRE)
    fin = simuler(vitesse_tenue(m), etat(m), ordres(m, **{ACTIONNEUR: 3.0}), 12.0)
    assert lire(m, fin, ACTIONNEUR) == pytest.approx(1.0, abs=1e-6) and lire(m, fin, ACTIONNEUR) <= 1.0


# --- Alimentation dans un mode -------------------------------------------------------------------------------------
def cote_d_opale_en_mode(babord: float, tribord: float):
    """Côte d'Opale du jeu, lignes dans les modes donnés (0 combiné, 1 manœuvre), propulseur 1 à plein régime et les trois
    à l'ordre +1 : (modèle, état, ordres)."""
    m = modele("ferry_cote_d_opale", jeu=True)
    c = ordres(m, pas=0.0, mode_babord=babord, mode_tribord=tribord, propulseur=1.0)
    return m, poser(m, machine_en_service(m, c), propulseur_etrave_1=1.0), c


def test_mode_requis_des_navires_a_generateurs_atteles():
    """§ 5.6 : alimentation dans un mode : Côte d'Opale et Côte d'Opale, mode manœuvre."""
    for nom in ("ferry_cote_d_opale", "ferry_cote_d_opale"):
        assert donnees(nom)["machine"]["dynamique"]["propulseurs_mode_requis"] == "manoeuvre"


def test_alimentes_quand_toutes_les_lignes_sont_en_mode_manoeuvre():
    """§ 5.6 : dans le mode requis, les propulseurs ont leur puissance : ils montent vers l'ordre."""
    m, e, c = cote_d_opale_en_mode(1.0, 1.0)
    t_m = donnees("ferry_cote_d_opale")["propulseurs"][1]["temps_montee_s"]
    assert all(p["alimente"] for p in contexte(m, e, c)["propulseurs"])
    assert derivee(m, e, c, "propulseur_etrave_2") == pytest.approx(1.0 / t_m)
    assert derivee(m, e, c, "propulseur_etrave_1") == 0.0


def test_coupes_quand_aucune_ligne_n_est_en_mode_manoeuvre():
    """§ 5.6 : coupés quand plus aucune ligne n'est dans le mode requis : l'ordre effectif est nul et le régime
    redescend avec sa montée habituelle."""
    m, e, c = cote_d_opale_en_mode(0.0, 0.0)
    t_m = donnees("ferry_cote_d_opale")["propulseurs"][0]["temps_montee_s"]
    assert not any(p["alimente"] for p in contexte(m, e, c)["propulseurs"])
    assert derivee(m, e, c, "propulseur_etrave_1") == pytest.approx(-1.0 / t_m)
    assert derivee(m, e, c, "propulseur_etrave_2") == 0.0
    fin = simuler(vitesse_tenue(m), e, c, 2.0 * t_m)
    assert lire(m, fin, "propulseur_etrave_1") == pytest.approx(0.0, abs=1e-6)


@pytest.mark.parametrize("babord, tribord", [(1.0, 0.0), (0.0, 1.0)])
def test_alimentes_des_qu_une_ligne_est_en_mode_manoeuvre(babord, tribord):
    """§ 5.6 : les propulseurs sont alimentés dès qu'une ligne au moins est dans le mode requis."""
    m, e, c = cote_d_opale_en_mode(babord, tribord)
    assert all(p["alimente"] for p in contexte(m, e, c)["propulseurs"])
    assert derivee(m, e, c, "propulseur_etrave_2") > 0.0


def test_navire_sans_mode_requis_toujours_alimente():
    """§ 5.6 : sans mode requis (ferry d'Hiroshima, machine du jeu), les propulseurs ont toujours leur puissance."""
    m = modele(NAVIRE, jeu=True)
    c = ordres(m, regime=0.0, **{ACTIONNEUR: 1.0})
    e = machine_en_service(m, c)
    assert contexte(m, e, c)["propulseurs"][0]["alimente"]
    assert derivee(m, e, c, ACTIONNEUR) > 0.0


# --- Valeurs par défaut --------------------------------------------------------------------------------------------
@pytest.mark.parametrize("Fn", [0.0, 0.04, 0.1, 0.17, 0.2, 0.35])
def test_courbes_par_defaut_du_ferry_de_155_m(Fn):
    """§ 5.6 : f_X, f_Y, f_N donnés par points dans la fiche ; par défaut, courbes du ferry de 155 m de Yasukawa 2011
    (f_Y = 0,25 et f_N = 0,55 à Fn = 0,1 ; −f_X = 1 à Fn = 0,2)."""
    fiche = donnees(NAVIRE)
    for cle in ("Fn", "f_X", "f_Y", "f_N"):
        del fiche["propulseurs"][0][cle]
    sans_courbes = modele_de(fiche)
    F, publie = propulseur(1.0, u=vitesse_a(Fn), m=sans_courbes)
    reference, _ = propulseur(1.0, u=vitesse_a(Fn))                         # la fiche du ferry porte ces courbes
    assert (F.X, F.Y, F.N) == (reference.X, reference.Y, reference.N)
    if Fn == 0.1:
        assert (publie["f_X"], publie["f_Y"], publie["f_N"]) == pytest.approx((-0.5, 0.25, 0.55), rel=1e-9)
    if Fn >= 0.2:
        assert (publie["f_X"], publie["f_Y"], publie["f_N"]) == pytest.approx((-1.0, 0.25, 0.55), rel=1e-9)


# --- Roulis --------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("reel", [1.0, -0.7])
def test_moment_de_roulis_en_4ddl(reel):
    """§ 5.6 : en 4DDL, le moment de roulis vaut K_T = −z_T·Y_T."""
    fiche = donnees("ferry_cote_d_opale")
    m = modele_de(fiche, ddl=ddl_navire(fiche))
    e = etat(m, propulseur_etrave_1=reel, propulseur_etrave_3=reel)
    x = contexte(m, e, ordres(m))
    Y_T = sum(p["Y"] for p in x["propulseurs"])
    z_T = fiche["roulis"]["z_T_sur_d"] * fiche["dimensions"]["d"]
    assert z_T > 0.0 and Y_T * reel > 0.0
    assert x["roulis"]["K_T"] == pytest.approx(-z_T * Y_T, rel=1e-12)
    assert x["tau"][3] == pytest.approx(-z_T * Y_T, rel=1e-9)               # navire droit et stoppé : seul moment

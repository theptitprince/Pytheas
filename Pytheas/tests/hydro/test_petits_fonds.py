# ETDEL © 2026 — tests des petits fonds et du squat (§ 5.9) : domaine, eau profonde au bit près, facteurs, Barrass
"""Module petits_fonds (`physique/petits_fonds.py`) contre docs/10_physique.md § 5.9, « Petits fonds » et « Squat »."""

from __future__ import annotations

import math

import numpy as np
import pytest

from pytheas.commun.types import Commandes, EnvironnementLocal
from pytheas.serveur.integrateur import evaluer
from pytheas.serveur.navire import modele_depuis_navire
from pytheas.serveur.physique import petits_fonds

from .conftest import G, NAVIRES, NOEUD, contexte, fiche, fond_plat

H_T_ESSAYES = (3.0, 2.0, 1.5, 1.2)
FACTEURS = ("kijima_Yv", "kijima_Nr", "ankudinov_nv", "ankudinov_yv", "ankudinov_yr", "ankudinov_nr",
            "ankudinov_gnr", "sillage", "succion")


def publication(nom: str, hauteurs, u: float = 0.0, v: float = 0.0) -> dict | None:
    """ctx["petits_fonds"] d'un navire sur les hauteurs d'eau données (un nombre : fond plat), None si rien n'est publié."""
    env = fond_plat(hauteurs) if np.isscalar(hauteurs) else EnvironnementLocal(hauteurs_eau=np.asarray(hauteurs, float))
    ctx = contexte(u, v)
    efforts = petits_fonds.creer(fiche(nom)).efforts(None, env, None, ctx)
    assert tuple(efforts) == (0.0,) * 6                  # « il ne produit aucun effort »
    return ctx.get("petits_fonds")


def tirant(nom: str) -> float:
    return fiche(nom)["dimensions"]["d"]


# --- Profondeur et domaine ---------------------------------------------------------------------------------------------
def test_5_9_profondeur_moyenne_des_cinq_points_rapportee_au_tirant_d_eau_sans_le_squat():
    d = tirant("kvlcc2")
    hauteurs = np.array([30.0, 26.0, 40.0, 28.0, 31.0])
    stoppe, en_route = publication("kvlcc2", hauteurs), publication("kvlcc2", hauteurs, u=10.0 * NOEUD)
    assert stoppe["h_T"] == pytest.approx(31.0 / d)
    assert en_route["squat"] > 0.0 and en_route["h_T"] == stoppe["h_T"]


@pytest.mark.parametrize("nom", NAVIRES)
def test_5_9_les_corrections_s_appliquent_a_tout_navire(nom):
    """« Aux postes h/T peut descendre sous 2 à basse mer » : facteurs publiés pour la coque et l'hélice."""
    p = publication(nom, 1.5 * tirant(nom), u=2.0)
    assert p["poids"] == 1.0 and set(FACTEURS) <= set(p["facteurs"])
    assert all(math.isfinite(x) for x in p["facteurs"].values()) and p["resistance"] > 1.0


def test_5_9_sous_1_2_les_facteurs_sont_tenus_a_leur_valeur_de_1_2():
    d = tirant("kvlcc2")
    a_1_2 = publication("kvlcc2", 1.2 * d, u=3.0)
    for h_T in (1.19, 1.1, 1.01):
        plus_bas = publication("kvlcc2", h_T * d, u=3.0)
        assert (plus_bas["facteurs"], plus_bas["coque"], plus_bas["resistance"]) == (
            a_1_2["facteurs"], a_1_2["coque"], a_1_2["resistance"])


def test_5_9_raccord_lisse_de_3_a_4_puis_aucune_correction():
    d = tirant("kvlcc2")
    avant, apres = publication("kvlcc2", 2.999999 * d), publication("kvlcc2", 3.000001 * d)
    assert avant["poids"] == 1.0 and 0.0 < apres["poids"] < 1.0
    presque = publication("kvlcc2", 3.999 * d, u=3.0)
    for cle in FACTEURS:
        assert apres["facteurs"][cle] == pytest.approx(avant["facteurs"][cle], rel=1e-5)
        assert presque["facteurs"][cle] == pytest.approx(1.0, abs=1e-5)
    milieu = publication("kvlcc2", 3.5 * d)
    assert abs(milieu["facteurs"]["kijima_Yv"] - 1.0) < abs(avant["facteurs"]["kijima_Yv"] - 1.0)
    for h_T in (4.0, 6.0, 50.0):
        au_dela = publication("kvlcc2", h_T * d, u=3.0)
        assert au_dela["poids"] == 0.0 and not {"facteurs", "coque", "resistance"} & set(au_dela)


def test_5_9_eau_profonde_rien_de_publie():
    assert publication("kvlcc2", math.inf, u=5.0) is None


@pytest.mark.parametrize("nom", ("kvlcc2", "ferry_cote_d_opale"))
def test_5_9_en_eau_profonde_calcul_identique_au_bit_pres_au_calcul_sans_module(nom):
    """Hauteurs infinies ou h/T ≥ 4 : la dérivée de l'état est celle du navire sans le module, tous modules compris."""
    donnees = fiche(nom)
    avec, sans = modele_depuis_navire(donnees), modele_depuis_navire(donnees, desactives=("petits_fonds",))
    actionneurs = [0.05 if "barre" in v else 0.8 if "pas" in v else 0.0 for v in avec.variables]
    etat = avec.etat_initial(nu=[6.0, -0.7, 0.0, 0.0, 0.0, 0.008], actionneurs=actionneurs)
    reference, _ = evaluer(sans, etat, Commandes(), EnvironnementLocal())
    for hauteur in (math.inf, 4.0 * tirant(nom), 9.0 * tirant(nom)):
        derivee, _ = evaluer(avec, etat, Commandes(), fond_plat(hauteur))
        assert np.array_equal(derivee, reference), hauteur
    en_petits_fonds, _ = evaluer(avec, etat, Commandes(), fond_plat(1.5 * tirant(nom)))
    assert not np.array_equal(en_petits_fonds, reference)           # le module agit bien quand le fond est proche


# --- Formules retenues -------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("facteur", FACTEURS)
def test_5_9_chaque_formule_retenue_revient_a_1_en_eau_profonde(facteur):
    """Critère du § : les polynômes de Kijima écartés le sont parce qu'« ils ne reviennent pas à 1 en eau profonde »."""
    dim = fiche("kvlcc2")["dimensions"]
    bruts = petits_fonds.facteurs_bruts(0.0, dim["Lpp"], dim["B"], dim["d"], dim["C_b"])
    assert bruts[facteur] == pytest.approx(1.0, abs=1e-12)


@pytest.mark.parametrize("nom", NAVIRES)
def test_5_9_en_petits_fonds_le_navire_tient_mieux_sa_route_et_tourne_plus_difficilement(nom):
    """Amortissements d'embardée et de lacet accrus (facteurs de Y′_v et de N′_r au-dessus de 1) à h/T 1,5 et 1,2."""
    for h_T in (1.5, 1.2):
        coque = publication(nom, h_T * tirant(nom))["coque"]
        assert coque["Y_v_prime"] > 1.0 and coque["N_r_prime"] > 1.0, h_T


@pytest.mark.parametrize("nom", NAVIRES)
def test_5_9_la_correction_de_succion_n_inverse_pas_la_poussee(nom):
    for h_T in H_T_ESSAYES:
        assert publication(nom, h_T * tirant(nom))["facteurs"]["succion"] > 0.0, h_T


@pytest.mark.parametrize("nom", NAVIRES)
def test_5_9_la_correction_de_sillage_garde_son_signe(nom):
    for h_T in H_T_ESSAYES:
        assert publication(nom, h_T * tirant(nom))["facteurs"]["sillage"] > 0.0, h_T


# --- Squat de Barrass et hauteur sous quille ----------------------------------------------------------------------------
def test_5_9_squat_de_barrass():
    """S_max = K·C_b·V²/100, K = 5,74·S^0,76 borné à [1, 2], S = T/(8h) ; KVLCC2 à 10 nœuds, h/T = 1,2."""
    T, C_b = 20.8, 0.81
    p = publication("kvlcc2", 1.2 * T, u=10.0 * NOEUD)
    K = 5.74 * (1.0 / (8.0 * 1.2)) ** 0.76
    assert 1.0 < K < 2.0
    assert p["squat"] == pytest.approx(K * C_b * 10.0 ** 2 / 100.0, rel=1e-12)
    assert p["Fn_h"] == pytest.approx(10.0 * NOEUD / math.sqrt(G * 1.2 * T), rel=1e-12)


def test_5_9_K_de_barrass_borne_a_1_et_2():
    """h/T = 1,4 : 5,74·S^0,76 = 0,915, tenu à 1 ; fond très proche (S ≥ 0,25) : tenu à 2."""
    assert petits_fonds.squat_barrass(0.7, 12.0, 1.4 * 10.0, 10.0)["squat_barrass"] == pytest.approx(0.7 * 144.0 / 100.0)
    assert petits_fonds.squat_barrass(0.7, 12.0, 0.45 * 10.0, 10.0)["squat_barrass"] == pytest.approx(2.0 * 0.7 * 1.44)


@pytest.mark.parametrize("nom, extremite", (("kvlcc2", "avant"), ("ferry_cote_d_opale", "arriere")))
def test_5_9_squat_a_l_avant_si_C_b_depasse_0_7_a_l_arriere_sinon(nom, extremite):
    assert publication(nom, 1.3 * tirant(nom), u=5.0)["extremite"] == extremite


def test_5_9_squat_attenue_de_1_4_a_3():
    d = tirant("kvlcc2")
    squats = [publication("kvlcc2", h_T * d, u=10.0 * NOEUD)["squat"] for h_T in (1.4, 1.8, 2.4, 3.0, 3.5)]
    entier = publication("kvlcc2", 1.4 * d, u=10.0 * NOEUD)
    assert squats[0] == entier["squat_barrass"] > squats[1] > squats[2] > 0.0
    assert squats[3:] == [0.0, 0.0]


def test_5_9_hauteur_sous_quille_et_echouage():
    """hsq = plus petite hauteur d'eau aux points de carène − tirant d'eau − squat ; négative : échouage."""
    d = tirant("kvlcc2")
    p = publication("kvlcc2", [1.3 * d, 1.25 * d, 1.2 * d, 1.4 * d, 1.3 * d], u=8.0 * NOEUD)
    assert p["hsq"] == pytest.approx(1.2 * d - d - p["squat"], rel=1e-12)
    assert p["hsq"] > 0.0 and p["echouage"] is False
    touche = publication("kvlcc2", [1.3 * d, 1.25 * d, 1.01 * d, 1.4 * d, 1.3 * d], u=8.0 * NOEUD)
    assert touche["hsq"] < 0.0 and touche["echouage"] is True


def test_5_9_fond_sec_sans_plantage():
    """Navire à terre (hauteurs nulles), en route ou stoppé : aucune correction, échouage signalé."""
    for u in (0.0, 0.5, -0.5):
        p = publication("ferry_cote_d_opale", 0.0, u=u)
        assert p["poids"] == 0.0 and p["echouage"] is True and math.isfinite(p["hsq"])

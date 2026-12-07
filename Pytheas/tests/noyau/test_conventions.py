# ETDEL © 2026 — tests du noyau : repères, signes et cinématique horizontale (§ 4.7)
"""§ 4.7 : repère navire x avant, y tribord, z bas ; repère de calcul Nord grille–Est–Bas, Euler zyx ; K > 0 gîte sur
tribord, M > 0 cabrage, N > 0 et r > 0 abattée sur tribord, δ > 0 barre à tribord ; pilonnement positif vers le bas ;
vitesse relative à l'eau ν_r = ν − ν_c, vecteurs de l'environnement « vers où va le fluide »."""

from __future__ import annotations

import dataclasses
import math

import numpy as np
import pytest

from pytheas.commun.types import DDL_3, DDL_6, Commandes, EnvironnementLocal
from pytheas.serveur.integrateur import MassesNavire, ModeleNavire, derivee_eta, evaluer, matrice_rotation, pas_rk4
from pytheas.serveur.monde import Monde

from .exercice_noyau import DEPARTS, NAVIRES, EffortImpose, etat_etabli, modele_joue

DT = 0.02
CALME = EnvironnementLocal()
# Corps d'essai (masse 1 kg, inertie unité) : les navires n'ont ni pilonnement ni tangage actifs ; seul le signe compte.
CORPS = MassesNavire.depuis(1.0, (0.0, 0.0, 0.0), np.eye(3))
N, E, D, PHI, THETA, PSI = range(6)
U, V, W, P, Q, R = range(6)


def _avancer(modele, etat, pas, cmd=Commandes(), env=CALME):
    for _ in range(pas):
        etat = pas_rk4(modele, etat, cmd, env, DT)
    return etat


# --- Barre -----------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("navire", NAVIRES)
@pytest.mark.parametrize("bord", (+1.0, -1.0), ids=("tribord", "babord"))
def test_barre_a_tribord_abattee_sur_tribord(navire, bord):
    """δ > 0 = barre à tribord : la barre réelle est positive, le navire en route abat sur tribord (r > 0, cap grille
    croissant) ; l'inverse à bâbord."""
    ordres, vitesse = DEPARTS[navire]
    modele = modele_joue(navire)
    monde = Monde()
    monde.ajouter_navire(navire, modele, etat_etabli(modele, ordres, vitesse))
    monde.recevoir(navire, {**ordres, "barre": bord * math.radians(20.0)})
    for _ in range(1500):                    # 30 s
        monde.avancer()
    etat = monde.etats[navire]
    barres = [etat.actionneurs[i] for i, nom in enumerate(modele.variables) if nom.startswith("barre_reelle_")]
    assert barres and all(bord * barre > 0.0 for barre in barres)
    assert bord * etat.nu[R] > 0.0
    assert bord * etat.eta[PSI] > 0.0


# --- Signes des efforts et des angles --------------------------------------------------------------------------------
@pytest.mark.parametrize("effort, vitesse, position", (
    ("X", U, N),        # poussée vers l'avant, cap au Nord : u > 0, le navire monte au Nord
    ("Y", V, E),        # effort vers tribord, cap au Nord : v > 0, le navire part à l'Est
    ("Z", W, D),        # pilonnement positif vers le bas
    ("K", P, PHI),      # K > 0 : gîte sur tribord
    ("M", Q, THETA),    # M > 0 : cabrage
    ("N", R, PSI),      # N > 0 : abattée sur tribord
))
def test_signe_de_chaque_effort(effort, vitesse, position):
    """Un effort positif seul, sur un corps au repos cap au Nord, donne la vitesse et le déplacement positifs du même
    degré de liberté."""
    modele = ModeleNavire(CORPS, [EffortImpose(**{effort: 1.0})], DDL_6)
    etat = _avancer(modele, modele.etat_initial(), 50)
    autres = [i for i in range(6) if i != vitesse]
    assert etat.nu[vitesse] > 0.0 and etat.eta[position] > 0.0
    assert np.all(etat.nu[autres] == 0.0)


def test_gite_sur_tribord_tribord_descend():
    """φ > 0 = gîte sur tribord : un point à tribord (y > 0) passe sous la flottaison (d > 0)."""
    assert (matrice_rotation(0.1, 0.0, 0.0) @ np.array([0.0, 1.0, 0.0]))[2] > 0.0


def test_cabrage_l_avant_se_leve():
    """θ > 0 = cabrage : un point à l'avant (x > 0) monte (d < 0)."""
    assert (matrice_rotation(0.0, 0.1, 0.0) @ np.array([1.0, 0.0, 0.0]))[2] < 0.0


def test_abattee_sur_tribord_l_avant_va_a_droite():
    """ψ_g > 0 depuis le Nord : l'avant va vers l'Est ; cap grille 090 : l'avant à l'Est, tribord au Sud."""
    assert (matrice_rotation(0.0, 0.0, 0.1) @ np.array([1.0, 0.0, 0.0]))[1] > 0.0
    rotation = matrice_rotation(0.0, 0.0, math.pi / 2)
    assert np.allclose(rotation @ np.array([1.0, 0.0, 0.0]), [0.0, 1.0, 0.0], atol=1e-15)
    assert np.allclose(rotation @ np.array([0.0, 1.0, 0.0]), [-1.0, 0.0, 0.0], atol=1e-15)


@pytest.mark.parametrize("navire", NAVIRES)
@pytest.mark.parametrize("bord", (+1.0, -1.0), ids=("tribord", "babord"))
def test_moment_K_positif_gite_sur_tribord(navire, bord):
    """K > 0 = gîte sur tribord, sur le navire joué en 4DDL au repos : un moment K ajouté à ses modules l'incline du
    même bord (φ et p du signe de K)."""
    modele = modele_joue(navire)
    moment = bord * 0.01 * modele.masses.masse          # N·m, petit devant le rappel hydrostatique
    modele = dataclasses.replace(modele, modules=[*modele.modules, EffortImpose(K=moment)])
    etat = _avancer(modele, modele.etat_initial(), 50)
    assert bord * etat.eta[PHI] > 0.0 and bord * etat.nu[P] > 0.0


# --- Cinématique horizontale -----------------------------------------------------------------------------------------
@pytest.mark.parametrize("psi", (0.0, 0.4, math.pi / 2, 2.5, -1.0, 7.0))
def test_cinematique_horizontale(psi):
    """ṅ = u·cos ψ_g − v·sin ψ_g ; ė = u·sin ψ_g + v·cos ψ_g ; ψ̇_g = r (à plat)."""
    u, v, r = 6.0, -0.8, 0.02
    derivee = derivee_eta(np.array([100.0, -50.0, 0.0, 0.0, 0.0, psi]), np.array([u, v, 0.0, 0.0, 0.0, r]))
    attendu = [u * math.cos(psi) - v * math.sin(psi), u * math.sin(psi) + v * math.cos(psi), 0.0, 0.0, 0.0, r]
    assert np.allclose(derivee, attendu, rtol=0.0, atol=1e-14)


@pytest.mark.parametrize("cap, nu, attendu", (
    (0.0, (5.0, 0.0), (10.0, 0.0)),               # cap au Nord, en avant : vers le Nord
    (math.pi / 2, (5.0, 0.0), (0.0, 10.0)),       # cap à l'Est, en avant : vers l'Est
    (0.0, (0.0, 1.0), (0.0, 2.0)),                # cap au Nord, dérive sur tribord : vers l'Est
    (math.pi / 2, (0.0, 1.0), (-2.0, 0.0)),       # cap à l'Est, dérive sur tribord : vers le Sud
    (math.pi, (5.0, 0.0), (-10.0, 0.0)),          # cap au Sud
))
def test_route_suivie_dans_le_plan_de_calcul(cap, nu, attendu):
    """2 s à vitesse imposée : le déplacement (Nord, Est) est celui de la cinématique du § 4.7."""
    modele = ModeleNavire(CORPS, (), DDL_3, dynamique=False)
    depart = modele.etat_initial(eta=(0.0, 0.0, 0.0, 0.0, 0.0, cap), nu=(nu[0], nu[1], 0.0, 0.0, 0.0, 0.0))
    etat = _avancer(modele, depart, 100)
    assert np.allclose(etat.eta[[N, E]], attendu, rtol=0.0, atol=1e-9)
    assert etat.eta[PSI] == cap


def test_cap_grille_integre_sans_bornes():
    """Le moteur intègre le cap grille sans le ramener dans [0, 2π[ (normalisé à l'affichage seulement)."""
    modele = ModeleNavire(CORPS, (), DDL_3, dynamique=False)
    etat = _avancer(modele, modele.etat_initial(nu=(0.0, 0.0, 0.0, 0.0, 0.0, 0.5)), 1000)      # 20 s à 0,5 rad/s
    assert etat.eta[PSI] == pytest.approx(10.0, abs=1e-9)
    etat = _avancer(modele, modele.etat_initial(nu=(0.0, 0.0, 0.0, 0.0, 0.0, -0.5)), 1000)
    assert etat.eta[PSI] == pytest.approx(-10.0, abs=1e-9)


# --- Vitesse relative à l'eau ----------------------------------------------------------------------------------------
@pytest.mark.parametrize("cap, nu_c", (
    (0.0, (1.0, 0.0)),                 # cap au Nord : le courant portant au Nord vient de l'arrière
    (math.pi / 2, (0.0, -1.0)),        # cap à l'Est : il porte sur bâbord
    (math.pi, (-1.0, 0.0)),            # cap au Sud : il vient de l'avant
    (-math.pi / 2, (0.0, 1.0)),        # cap à l'Ouest : il porte sur tribord
))
def test_courant_vers_ou_il_porte_et_vitesse_relative(cap, nu_c):
    """Le courant de l'environnement local est la vitesse de l'eau dans le repère de calcul (« vers où il va ») ;
    ν_r = ν − ν_c, ν_c étant ce courant dans le repère navire."""
    modele = ModeleNavire(CORPS, (), DDL_3)
    etat = modele.etat_initial(eta=(0.0, 0.0, 0.0, 0.0, 0.0, cap), nu=(3.0, 0.5, 0.0, 0.0, 0.0, 0.0))
    env = EnvironnementLocal(courant=np.tile([1.0, 0.0, 0.0], (3, 1)))       # 1 m/s portant au Nord
    _, ctx = evaluer(modele, etat, Commandes(), env)
    assert np.allclose(ctx["nu_c"][:2], nu_c, rtol=0.0, atol=1e-15)
    assert np.allclose(ctx["nu_r"], etat.nu - ctx["nu_c"], rtol=0.0, atol=0.0)

# ETDEL © 2026 — tests du noyau : intégrateur RK4 à pas fixe, repos, dérive au courant (§ 4.7, § 4.8)
"""§ 4.8 : intégration RK4 à pas fixe ; § 4.7 : corps rigide sur la vitesse fond, hydrodynamique sur la vitesse
relative à l'eau ; cas limites : vitesse nulle, navire sans erre porté par le courant."""

from __future__ import annotations

import math

import numpy as np
import pytest

from pytheas.commun.bibliotheque import lire_navire
from pytheas.commun.types import DDL_3, Commandes, Efforts, EnvironnementLocal, ModuleBase
from pytheas.serveur.integrateur import MassesNavire, ModeleNavire, pas_rk4
from pytheas.serveur.navire import modele_depuis_navire

from .exercice_noyau import NAVIRES, modele_joue, ordres_developpes

CALME = EnvironnementLocal()
STOP = {"barre": 0.0, "regime": 0.0, "pas": 0.0}


class Ressort(ModuleBase):
    """Module d'essai : rappel X = −k·n (oscillateur harmonique le long du Nord, cap au Nord)."""

    nom = "essai"

    def __init__(self, raideur: float) -> None:
        self._raideur = raideur

    def efforts(self, etat, env, cmd, ctx):
        return Efforts(X=-self._raideur * etat.eta[0])


def _erreur_oscillateur(dt: float) -> float:
    pulsation = 20.0                                   # rad/s : ω·dt = 0,4 au pas de 20 ms
    modele = ModeleNavire(MassesNavire.depuis(1.0, (0.0, 0.0, 0.0), np.eye(3)), [Ressort(pulsation ** 2)], DDL_3)
    etat = modele.etat_initial(eta=(1.0, 0.0, 0.0, 0.0, 0.0, 0.0))
    for _ in range(round(1.0 / dt)):
        etat = pas_rk4(modele, etat, Commandes(), CALME, dt)
    return abs(etat.eta[0] - math.cos(pulsation * 1.0))


def test_integration_d_ordre_4():
    """§ 4.8, RK4 : sur un oscillateur de solution connue, l'erreur est divisée par 16 quand le pas est divisé
    par 2."""
    erreur_20, erreur_10, erreur_5 = (_erreur_oscillateur(dt) for dt in (0.02, 0.01, 0.005))
    assert erreur_20 < 1e-2
    assert 12.0 < erreur_20 / erreur_10 < 20.0
    assert 12.0 < erreur_10 / erreur_5 < 20.0


def test_pas_rk4_ne_modifie_pas_l_etat_recu():
    """§ 4.5 : l'état est copié, jamais modifié en place (sauvegarde, retour arrière)."""
    modele = modele_joue("kvlcc2")
    etat = modele.etat_initial(nu=(5.0, 0.2, 0.0, 0.0, 0.0, 0.01))
    avant = etat.empreinte()
    suivant = pas_rk4(modele, etat, Commandes({"barre": 0.3, "regime": 1.0}), CALME, 0.02)
    assert etat.empreinte() == avant and suivant.empreinte() != avant
    assert suivant.eta is not etat.eta and suivant.discrets is not etat.discrets


@pytest.mark.parametrize("navire", NAVIRES)
def test_navire_au_repos_reste_au_repos(navire):
    """Cas limite de la vitesse nulle : stoppé en eau calme, sans vent ni courant, le navire reste immobile et son
    état reste fini."""
    modele = modele_joue(navire)
    cmd = Commandes(ordres_developpes(modele, STOP))
    etat = modele.etat_initial()
    for _ in range(500):
        etat = pas_rk4(modele, etat, cmd, CALME, 0.02)
    assert np.all(np.isfinite(etat.eta)) and np.all(np.isfinite(etat.nu)) and np.all(np.isfinite(etat.actionneurs))
    assert np.allclose(etat.nu, 0.0, rtol=0.0, atol=1e-9) and np.allclose(etat.eta, 0.0, rtol=0.0, atol=1e-6)


@pytest.mark.parametrize("navire", NAVIRES)
@pytest.mark.parametrize("cap", (0.0, math.radians(30.0), math.radians(200.0)))
def test_navire_sans_erre_porte_par_le_courant(navire, cap):
    """§ 4.7 : hydrodynamique sur la vitesse relative à l'eau. Un navire stoppé qui va à la vitesse du courant
    (vitesse sur l'eau nulle) ne reçoit aucun effort de l'eau : il dérive avec elle, cap constant. Module vent
    désactivé : sans vent vrai, l'air freine encore un navire qui se déplace sur le fond (vent apparent)."""
    donnees = lire_navire(navire)
    modele = modele_depuis_navire(donnees, DDL_3, desactives=("vent",))     # machine à régime imposé, stoppée
    cmd = Commandes(ordres_developpes(modele, STOP))
    courant = np.array([0.6, -0.8, 0.0])                      # 1 m/s dans le plan de calcul
    env = EnvironnementLocal(courant=np.tile(courant, (3, 1)))
    u = courant[0] * math.cos(cap) + courant[1] * math.sin(cap)
    v = -courant[0] * math.sin(cap) + courant[1] * math.cos(cap)
    etat = modele.etat_initial(eta=(0.0, 0.0, 0.0, 0.0, 0.0, cap), nu=(u, v, 0.0, 0.0, 0.0, 0.0))
    for _ in range(500):                                      # 10 s
        etat = pas_rk4(modele, etat, cmd, env, 0.02)
    assert np.allclose(etat.eta[:2], 10.0 * courant[:2], rtol=0.0, atol=1e-9)
    assert etat.eta[5] == pytest.approx(cap, abs=1e-12)

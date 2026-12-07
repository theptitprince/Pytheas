# ETDEL © 2026 — tests des zones d'environnement de l'instructeur, des rampes et du journal des réglages (§ 5.8, § 10.2)
"""Zones dessinées par l'instructeur (docs/10_physique.md § 5.8, docs/50_postes.md § 10.2) : dedans, dehors,
raccord ; rampes de 60 s de temps simulé du vent, du courant, de la visibilité, du facteur de rafale et des zones ;
réglages acceptés au début d'un pas, journalisés avec son numéro et rejoués (docs/00_cadre.md § 4.8).

Zone de travail : carré de 4 km centré sur l'origine du plan ; le navire se déplace sur le méridien central (e = 0,
convergence nulle : directions vraies et grille confondues)."""

from __future__ import annotations

import math

import numpy as np
import pytest

from pytheas.commun.types import BORDURE_ZONE_DEFAUT, ReglagesEnvironnement, ZoneEnvironnement
from pytheas.serveur.monde import Monde

from .conftest import CENTRE_E, CENTRE_N, au_vrai, carre, etat, vers

RAD = math.radians
EXERCICE = ReglagesEnvironnement(vent_vitesse=10.0, vent_direction=RAD(0.0), courant_vitesse=1.0,
                                 courant_direction=RAD(90.0), visibilite=10000.0)
VENT_DEHORS, COURANT_DEHORS = vers(10.0, 180.0), vers(1.0, 90.0)
VENT_ZONE, COURANT_ZONE = vers(20.0, 270.0), vers(2.0, 0.0)          # vent du 090 à 20 m/s, courant au Nord 2 m/s

COEUR, MI_BORDURE, DEHORS = 0.0, 1750.0, 2100.0                      # n du navire : cœur, 250 m du contour, dehors


@pytest.fixture
def zone(zone_essai):
    def fabrique(**champs):
        base = {"vent_vitesse": 20.0, "vent_direction": RAD(90.0)}
        return ZoneEnvironnement("grain", champs.pop("points", carre(zone_essai.plan)), **{**base, **champs})
    return fabrique


def local(f, n, *zones, reglages=EXERCICE, cap=0.0, pas=0):
    return au_vrai(f("A", etat(n, 0.0, cap), pas, ReglagesEnvironnement(**{**reglages.__dict__, "zones": tuple(zones)}))[0], n)


# --- § 5.8 : dedans, dehors, raccord ---------------------------------------------------------------------------------------
def test_5_8_dehors_les_reglages_de_l_exercice(fournisseur, zone):
    f = fournisseur()
    env, reference = local(f, DEHORS, zone(courant_vitesse=2.0, courant_direction=0.0)), local(f, DEHORS)
    assert env.vent_vrai_10m == pytest.approx(VENT_DEHORS, abs=1e-12)
    assert env.vent_vrai_10m == pytest.approx(reference.vent_vrai_10m, abs=1e-12)
    assert env.courant == pytest.approx(reference.courant, abs=1e-12)


def test_5_8_dedans_les_reglages_de_la_zone(fournisseur, zone):
    env = local(fournisseur(), COEUR, zone(courant_vitesse=2.0, courant_direction=0.0))
    assert env.vent_vrai_10m == pytest.approx(VENT_ZONE, abs=1e-9)
    assert env.courant.shape == (3, 3)
    for point in env.courant:
        assert point[:2] == pytest.approx(COURANT_ZONE, abs=1e-9)


def test_5_8_raccord_lineaire_sur_la_bordure_interieure(fournisseur, zone):
    """Bordure de 500 m par défaut : à 250 m du contour, la moyenne des vecteurs ; au-delà de 500 m, la zone."""
    assert BORDURE_ZONE_DEFAUT == 500.0 and zone().bordure == 500.0
    f = fournisseur()
    assert local(f, MI_BORDURE, zone()).vent_vrai_10m == pytest.approx(0.5 * (VENT_DEHORS + VENT_ZONE), abs=1e-5)
    assert local(f, 1875.0, zone()).vent_vrai_10m == pytest.approx(0.75 * VENT_DEHORS + 0.25 * VENT_ZONE, abs=1e-5)
    assert local(f, 1500.0, zone()).vent_vrai_10m == pytest.approx(VENT_ZONE, abs=1e-5)
    assert local(f, 1400.0, zone()).vent_vrai_10m == pytest.approx(VENT_ZONE, abs=1e-9)


def test_5_8_continuite_au_contour(fournisseur, zone):
    f = fournisseur()
    dedans, dehors = local(f, 1999.9, zone()), local(f, 2000.1, zone())
    assert dedans.vent_vrai_10m == pytest.approx(dehors.vent_vrai_10m, abs=0.01)


def test_5_8_bordure_reglable(fournisseur, zone):
    f = fournisseur()
    assert local(f, MI_BORDURE, zone(bordure=1000.0)).vent_vrai_10m == pytest.approx(
        0.75 * VENT_DEHORS + 0.25 * VENT_ZONE, abs=1e-5)
    assert local(f, 1999.0, zone(bordure=0.0)).vent_vrai_10m == pytest.approx(VENT_ZONE, abs=1e-9)


def test_5_8_poids_egal_intensite_fois_raccord(fournisseur, zone):
    f = fournisseur()
    assert local(f, COEUR, zone(intensite=0.5)).vent_vrai_10m == pytest.approx(0.5 * (VENT_DEHORS + VENT_ZONE), abs=1e-9)
    assert local(f, MI_BORDURE, zone(intensite=0.5)).vent_vrai_10m == pytest.approx(
        0.75 * VENT_DEHORS + 0.25 * VENT_ZONE, abs=1e-5)
    assert local(f, COEUR, zone(intensite=0.0)).vent_vrai_10m == pytest.approx(VENT_DEHORS, abs=1e-12)


def test_5_8_une_zone_ne_change_que_ce_qu_elle_regle(fournisseur, zone, zone_essai):
    f = fournisseur()
    assert local(f, COEUR, zone()).courant_milieu[:2] == pytest.approx(COURANT_DEHORS, abs=1e-9)
    courant_seul = ZoneEnvironnement("veine", carre(zone_essai.plan), courant_vitesse=2.0, courant_direction=0.0)
    env = local(f, COEUR, courant_seul)
    assert env.vent_vrai_10m == pytest.approx(VENT_DEHORS, abs=1e-9)
    assert env.courant_milieu[:2] == pytest.approx(COURANT_ZONE, abs=1e-9)
    assert f.visibilite_locale(ReglagesEnvironnement(visibilite=10000.0, zones=(courant_seul,)), CENTRE_N, CENTRE_E) \
        == pytest.approx(10000.0)


def test_5_8_zones_composees_dans_leur_ordre(fournisseur, zone):
    """v ← v + w·(v_zone − v), zone après zone : au cœur de deux zones superposées, la dernière l'emporte ; sur sa
    bordure, elle se raccorde à la précédente et non à l'exercice."""
    f = fournisseur()
    grande = zone(points=carre(f.plan, 4000.0), vent_vitesse=30.0, vent_direction=RAD(180.0))
    vent_grande = vers(30.0, 0.0)
    assert local(f, COEUR, grande, zone()).vent_vrai_10m == pytest.approx(VENT_ZONE, abs=1e-9)
    assert local(f, COEUR, zone(), grande).vent_vrai_10m == pytest.approx(vent_grande, abs=1e-9)
    assert local(f, MI_BORDURE, grande, zone()).vent_vrai_10m == pytest.approx(0.5 * (vent_grande + VENT_ZONE), abs=1e-5)


def test_5_8_le_milieu_du_navire_decide(fournisseur, zone):
    """Milieu à 100 m dehors, avant à l'intérieur (cap au Sud, Lpp/2 = 101 m) : réglages du dehors, sans mélange."""
    env = local(fournisseur(), DEHORS, zone(), cap=math.pi)
    assert env.vent_vrai_10m == pytest.approx(VENT_DEHORS, abs=1e-12)


def test_5_8_visibilite_composee_sur_le_coefficient_d_extinction(fournisseur, zone):
    """σ = −ln 0,05 / V : à mi-bordure, 1/V est la moyenne des inverses (10 000 m dehors, 200 m dedans)."""
    f = fournisseur()
    reglages = ReglagesEnvironnement(visibilite=10000.0, zones=(zone(visibilite=200.0),))
    assert f.visibilite_locale(reglages, CENTRE_N + DEHORS, CENTRE_E) == pytest.approx(10000.0)
    assert f.visibilite_locale(reglages, CENTRE_N + COEUR, CENTRE_E) == pytest.approx(200.0)
    assert f.visibilite_locale(reglages, CENTRE_N + MI_BORDURE, CENTRE_E) == pytest.approx(2.0 / (1 / 10000.0 + 1 / 200.0), rel=1e-6)


def test_5_8_facteur_de_rafale_de_la_zone(fournisseur, zone):
    """Exercice sans rafale, zone qui fixe son facteur : rafale dans la zone seulement, celle de ce facteur."""
    f = fournisseur()
    z = zone(vent_vitesse=10.0, vent_direction=0.0, facteur_rafale=1.5)
    assert local(f, DEHORS, z, pas=400).rafale.tolist() == [0.0, 0.0]
    dedans = local(f, COEUR, z, pas=400).rafale
    assert np.hypot(*dedans) > 0.0
    partout = local(f, COEUR, pas=400, reglages=ReglagesEnvironnement(
        vent_vitesse=10.0, vent_direction=0.0, facteur_rafale=1.5)).rafale
    assert dedans == pytest.approx(partout, abs=1e-9)
    moitie = local(f, MI_BORDURE, z, pas=400).rafale                      # facteur 1,25 à mi-bordure
    assert moitie == pytest.approx(0.5 * partout, abs=1e-5)


def test_zone_et_position_non_finie_sans_exception(fournisseur, zone):
    env = fournisseur()("A", etat(math.nan, 0.0), 0, ReglagesEnvironnement(zones=(zone(),)))[0]
    assert env.masse_volumique_eau == 1025.0


# --- § 10.2 : rampes de 60 s de temps simulé ------------------------------------------------------------------------------
def monde_regle(reglages=None, dt=0.02, **champs) -> Monde:
    monde = Monde(dt=dt, **champs)
    if reglages is not None:
        monde.regler_environnement(reglages)
        monde.avancer()                                               # accepté au début du pas 0
    return monde


def test_10_2_vent_regle_applique_en_60_s_par_interpolation_des_vecteurs():
    cible = ReglagesEnvironnement(vent_vitesse=10.0, vent_direction=RAD(90.0))
    monde = monde_regle(cible)
    assert monde.environnement_effectif(0).vent_vitesse == 0.0
    mi = monde.environnement_effectif(1500)                              # 30 s
    assert (mi.vent_vitesse, mi.vent_direction) == pytest.approx((5.0, RAD(90.0)))
    assert monde.environnement_effectif(2999).vent_vitesse < 10.0
    assert monde.environnement_effectif(3000) == cible                   # 60 s
    assert monde.environnement_effectif(9000) == cible


def test_10_2_rampe_sur_les_vecteurs_et_non_sur_les_angles():
    """Du 000 au 090 à force égale : à mi-rampe, 7,07 m/s du 045 ; du 090 au 270 : le vent tombe à zéro."""
    monde = monde_regle(reglages_environnement=ReglagesEnvironnement(vent_vitesse=10.0, vent_direction=0.0))
    monde.regler_environnement(ReglagesEnvironnement(vent_vitesse=10.0, vent_direction=RAD(90.0)))
    monde.avancer()
    mi = monde.environnement_effectif(1500)
    assert (mi.vent_vitesse, mi.vent_direction) == pytest.approx((10.0 / math.sqrt(2.0), RAD(45.0)))

    monde = monde_regle(reglages_environnement=ReglagesEnvironnement(vent_vitesse=10.0, vent_direction=RAD(90.0)))
    monde.regler_environnement(ReglagesEnvironnement(vent_vitesse=10.0, vent_direction=RAD(270.0)))
    monde.avancer()
    assert monde.environnement_effectif(1500).vent_vitesse == pytest.approx(0.0, abs=1e-9)
    assert monde.environnement_effectif(750).vent_direction == pytest.approx(RAD(90.0))
    assert monde.environnement_effectif(2250).vent_direction == pytest.approx(RAD(270.0))


def test_10_2_rampe_en_temps_simule_quel_que_soit_le_pas():
    cible = ReglagesEnvironnement(courant_vitesse=2.0, courant_direction=RAD(180.0))
    monde = monde_regle(cible, dt=0.1)
    assert monde.environnement_effectif(300).courant_vitesse == pytest.approx(1.0)      # 30 s
    assert monde.environnement_effectif(599).courant_vitesse < 2.0
    assert monde.environnement_effectif(600) == cible                                   # 60 s


def test_10_2_rampe_de_visibilite_et_de_facteur_de_rafale():
    cible = ReglagesEnvironnement(visibilite=200.0, facteur_rafale=1.5)
    monde = monde_regle(cible, reglages_environnement=ReglagesEnvironnement(visibilite=10000.0, facteur_rafale=1.0))
    visibilites = [monde.environnement_effectif(pas).visibilite for pas in range(0, 3001, 300)]
    assert visibilites[0] == 10000.0 and visibilites[-1] == 200.0
    assert all(b < a for a, b in zip(visibilites, visibilites[1:]))                     # la brume tombe sans à-coup
    assert monde.environnement_effectif(1500).facteur_rafale == pytest.approx(1.25)
    assert monde.environnement_effectif(3000) == cible


def test_10_2_nouveau_reglage_en_cours_de_rampe_sans_a_coup():
    """La rampe repart de la valeur effective au pas d'acceptation."""
    monde = monde_regle(ReglagesEnvironnement(vent_vitesse=10.0, vent_direction=RAD(90.0)))
    for _ in range(1499):
        monde.avancer()                                                   # pas 1500 : 5 m/s
    monde.regler_environnement(ReglagesEnvironnement(vent_vitesse=20.0, vent_direction=RAD(90.0)))
    monde.avancer()
    assert monde.environnement_effectif(1500).vent_vitesse == pytest.approx(5.0)
    assert monde.environnement_effectif(3000).vent_vitesse == pytest.approx(12.5)
    assert monde.environnement_effectif(4500).vent_vitesse == 20.0


def test_10_2_conditions_initiales_sans_rampe():
    """Préparation : les réglages du scénario s'appliquent dès le départ ; un réglage du pas 0 d'un exercice chargé
    (temps figé) est une condition initiale, sans rampe."""
    cible = ReglagesEnvironnement(vent_vitesse=15.0, vent_direction=RAD(200.0), visibilite=500.0)
    assert Monde(reglages_environnement=cible).environnement_effectif(0) == cible
    monde = monde_regle(cible, sans_rampe_au_depart=True)
    assert monde.environnement_effectif(0) == cible and monde.environnement_effectif(1) == cible
    # Passé le pas 0, le même exercice reprend la rampe.
    monde.regler_environnement(ReglagesEnvironnement())
    monde.avancer()
    assert monde.environnement_effectif(1501).vent_vitesse == pytest.approx(7.5)


def test_10_2_zone_qui_apparait_et_disparait_en_60_s(fournisseur, zone):
    f = fournisseur()
    monde = Monde(environnement=f, reglages_environnement=EXERCICE)
    monde.regler_zones([zone()])
    monde.avancer()
    assert [z.intensite for z in monde.environnement_effectif(1500).zones] == pytest.approx([0.5])
    assert monde.environnement_effectif(3000).zones == (zone(),)
    # Vu du navire au cœur de la zone, à 30 s : à mi-chemin entre le vent de l'exercice et celui de la zone.
    env, _ = f("A", etat(), 1500, monde.environnement_effectif(1500))
    assert au_vrai(env).vent_vrai_10m == pytest.approx(0.5 * (VENT_DEHORS + VENT_ZONE), abs=1e-9)

    for _ in range(3999):
        monde.avancer()                                                   # pas 4000 : zone établie
    monde.regler_zones([])
    monde.avancer()
    assert [z.intensite for z in monde.environnement_effectif(5500).zones] == pytest.approx([0.5])
    assert monde.environnement_effectif(7000).zones == ()


def test_10_2_zone_de_preparation_sans_rampe(zone):
    monde = Monde(sans_rampe_au_depart=True)
    monde.regler_zones([zone()])
    monde.avancer()
    assert monde.environnement_effectif(1).zones == (zone(),)


# --- § 10.2, § 4.8 : journal et rejeu -------------------------------------------------------------------------------------
def test_4_8_reglage_accepte_au_debut_du_pas_suivant_et_journalise_avec_son_numero(zone):
    monde = Monde()
    for _ in range(7):
        monde.avancer()
    reglage = ReglagesEnvironnement(vent_vitesse=8.0, vent_direction=RAD(30.0), visibilite=3000.0)
    monde.regler_environnement(reglage)
    monde.regler_zones([zone()])
    assert monde.journal_environnement == [] and monde.journal_zones == []       # déposé, pas encore accepté
    assert monde.environnement_effectif() == ReglagesEnvironnement()
    monde.avancer()
    assert monde.journal_environnement == [(7, reglage)]
    assert monde.journal_zones == [(7, (zone(),))]
    assert monde.reglages_environnement == reglage


def test_10_2_reglages_et_zones_rejoues_a_l_identique(zone):
    """Le journal (cibles et numéros de pas) suffit à refaire l'environnement effectif de chaque pas, au bit près."""
    depots = {3: ReglagesEnvironnement(vent_vitesse=12.0, vent_direction=RAD(250.0), courant_vitesse=1.0),
              900: [zone(visibilite=300.0, facteur_rafale=1.4)],
              1700: ReglagesEnvironnement(vent_vitesse=4.0, vent_direction=RAD(20.0), visibilite=800.0,
                                          facteur_rafale=1.3),
              2600: [],
              3100: ReglagesEnvironnement(courant_vitesse=2.0, courant_direction=RAD(135.0))}

    def jouer(depots_par_pas, nombre=7000):
        monde, effectifs = Monde(), []
        for pas in range(nombre):
            for depot in depots_par_pas.get(pas, ()):
                (monde.regler_zones if isinstance(depot, (list, tuple)) else monde.regler_environnement)(depot)
            monde.avancer()
            effectifs.append(monde.environnement_effectif(pas))
        return monde, effectifs

    original, vus = jouer({pas: [depot] for pas, depot in depots.items()})
    assert [pas for pas, _ in original.journal_environnement] == [3, 1700, 3100]
    assert [pas for pas, _ in original.journal_zones] == [900, 2600]
    journal: dict[int, list] = {}
    for pas, reglage in original.journal_environnement:
        journal.setdefault(pas, []).append(reglage)
    for pas, zones in original.journal_zones:
        journal.setdefault(pas, []).append(zones)
    rejeu, revus = jouer(journal)
    assert revus == vus
    assert rejeu.journal_environnement == original.journal_environnement
    assert rejeu.journal_zones == original.journal_zones

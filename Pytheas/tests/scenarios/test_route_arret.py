# ETDEL © 2026 — tests du trafic : phase publiée « arret » et vitesse du dernier point d'une route qui continue
"""Décisions du 27/11/2026 : phase « arret » posée à la publication seulement (vitesse de segment nulle, navire
arrêté) ; avec la fin « continuer », la vitesse du dernier point est prise avant lui (0 : arrêt au point), puis gardée.
Reprend l'étude `cabine_slash2_point_n_etude` (test_phase_vitesse_nulle), assertions corrigées."""

import hashlib

import pytest

from pytheas.serveur.trafic.cinematique import (ParametresCinematiques, Pose, etat_public_route, pas_cinematique,
                                                route_initiale)

# ESTIME : paramètres d'un ferry de 200 m (ordre de grandeur, pour l'essai seulement)
P = ParametresCinematiques(longueur=200.0, largeur=30.0, tirant_eau=7.0, deplacement=21617.0, acceleration=0.025,
                           deceleration=0.035, rayon_min=600.0, periode_roulis=15.0)
NOEUD = 1852.0 / 3600.0


def _point(n, e, vitesse=None):
    return {"n": n, "e": e, "vitesse": vitesse, "attente": 0.0, "rayon": None, "barre": None}


def _rouler(route, u0, duree=1800.0, dt=0.2):
    """(phase publiée finale, état final, pose finale, phases publiées vues, empreinte de la trajectoire)."""
    etat, pose, h = route_initiale(route), Pose(0.0, 0.0, 0.0, u0), 0.0
    vues, trajectoire = [], []
    while h < duree:
        s = pas_cinematique(etat, P, pose, h, dt)
        etat, pose, h = s.route, Pose(s.n, s.e, s.cap, s.u), h + dt
        vues.append(etat_public_route(etat, pose.u)["phase"])
        trajectoire.append((s.n, s.e, s.cap, s.u))
    empreinte = hashlib.sha256(repr(trajectoire).encode()).hexdigest()[:16]
    return etat_public_route(etat, pose.u), etat, pose, vues, empreinte


def _route(points, vitesse, fin):
    return {"points": points, "vitesse": vitesse, "depart": None, "fin": fin}


def test_vitesse_de_route_nulle_publie_arret_une_fois_arrete():
    publie, etat, pose, vues, _ = _rouler(_route([_point(5000.0, 0.0), _point(10000.0, 0.0)], 0.0, "continuer"),
                                          10 * NOEUD)
    assert pose.u == 0.0 and pose.n < 5000.0 and publie == {"point": 0, "phase": "arret"}
    assert vues[0] == "route" and etat["phase"] == "route"      # en erre : « route » ; l'état ne porte pas « arret »


@pytest.mark.parametrize("fin", ["continuer", "stopper", "boucler"])
def test_vitesse_ensuite_nulle_a_l_avant_dernier_point(fin):
    route = _route([_point(1000.0, 0.0), _point(2000.0, 0.0, 0.0), _point(9000.0, 0.0)], 5 * NOEUD, fin)
    publie, etat, pose, _, _ = _rouler(route, 5 * NOEUD)
    assert pose.u == 0.0 and round(pose.n) == 2000 and publie == {"point": 2, "phase": "arret"}


def test_vitesse_ensuite_nulle_au_dernier_point_boucler():
    route = _route([_point(1000.0, 0.0), _point(2000.0, 0.0, 0.0)], 5 * NOEUD, "boucler")
    publie, _, pose, _, _ = _rouler(route, 5 * NOEUD)
    assert pose.u == 0.0 and publie == {"point": 1, "phase": "arret"}   # arrêté à mi-segment, vers le point 1 (étude)


def test_vitesse_ensuite_nulle_au_dernier_point_stopper():
    route = _route([_point(1000.0, 0.0), _point(2000.0, 0.0, 0.0)], 5 * NOEUD, "stopper")
    publie, _, pose, _, _ = _rouler(route, 5 * NOEUD)
    assert pose.u == 0.0 and publie == {"point": 1, "phase": "fin"}


def test_continuer_vitesse_nulle_au_dernier_point_arrete_au_point():
    route = _route([_point(1000.0, 0.0), _point(2000.0, 0.0, 0.0)], 5 * NOEUD, "continuer")
    publie, etat, pose, _, _ = _rouler(route, 5 * NOEUD)
    assert pose.u == 0.0 and pose.n == pytest.approx(2000.0, abs=1e-6) and pose.e == 0.0
    assert publie == {"point": 1, "phase": "arret"} and etat["phase"] == "fin"


@pytest.mark.parametrize("noeuds, attendu", [(7.0, 5.0), (3.0, 3.0)])
def test_continuer_vitesse_non_nulle_au_dernier_point_gardee_apres(noeuds, attendu):
    """Plus lente : prise avant le point (décélération anticipée, à 0,5 % près) puis gardée ; plus rapide : le navire
    garde sa vitesse (pas de réaccélération après le point)."""
    route = _route([_point(1000.0, 0.0), _point(2000.0, 0.0, noeuds * NOEUD)], 5 * NOEUD, "continuer")
    publie, etat, pose, _, _ = _rouler(route, 5 * NOEUD)
    assert publie == {"point": 1, "phase": "fin"} and pose.cap == 0.0 and pose.e == 0.0 and pose.n > 3000.0
    assert pose.u == pytest.approx(attendu * NOEUD, rel=5e-3)


# Trajectoires de référence relevées avec le code d'avant ces décisions (copie à 176a7cc) : identiques au bit près.
REFERENCES = {
    "sans_vitesse_u0_8": ([_point(1000.0, 0.0), _point(2000.0, 0.0)], 5 * NOEUD, 8 * NOEUD,
                          (4663.793333333156, 0.0, 0.0, 2.5722222222222224), "2b5095d27d240aa5"),
    "virage_sans_vitesse": ([_point(1000.0, 0.0), _point(2000.0, 800.0)], 5 * NOEUD, 5 * NOEUD,
                            (3847.0792287055983, 2277.6633829640823, 0.6747409422236121, 2.5722222222222224),
                            "19862b33f29d7534"),
    "dernier_meme_vitesse": ([_point(1000.0, 0.0), _point(2000.0, 800.0, 5 * NOEUD)], 5 * NOEUD, 3 * NOEUD,
                             (3830.2072566295574, 2264.165805303174, 0.6747409422235863, 2.5722222222222224),
                             "4532c042ceb4fd12"),
}


@pytest.mark.parametrize("nom", REFERENCES)
def test_continuer_sans_vitesse_nouvelle_au_dernier_point_inchange(nom):
    points, vitesse, u0, finale, empreinte = REFERENCES[nom]
    publie, _, pose, _, trace = _rouler(_route(points, vitesse, "continuer"), u0, duree=1800.0)
    assert (pose.n, pose.e, pose.cap, pose.u) == finale and trace == empreinte and publie["phase"] == "fin"


@pytest.mark.parametrize("fin", ["stopper", "mouiller"])
def test_route_finie_a_l_arret_reste_fin_meme_a_vitesse_nulle(fin):
    """Route de vitesse 0 dont le point est atteint encore en erre : finie (« fin »), pas « arret »."""
    publie, etat, pose, _, _ = _rouler(_route([_point(60.0, 0.0)], 0.0, fin), 10 * NOEUD)
    assert pose.u == 0.0 and etat["phase"] == "fin" and publie == {"point": 0, "phase": "fin"}


@pytest.mark.parametrize("vitesse_dernier", [None, 0.0, 4 * NOEUD])
def test_continuer_en_fin_mis_a_zero_reste_a_zero(vitesse_dernier):
    """Régression du chantier : en phase « fin » d'une route qui continue, un navire déplacé à 0 nd ne réaccélère pas."""
    route = _route([_point(1000.0, 0.0), _point(2000.0, 0.0, vitesse_dernier)], 8 * NOEUD, "continuer")
    _, etat, pose, _, _ = _rouler(route, 8 * NOEUD, duree=1800.0)
    assert etat["phase"] == "fin"
    n0 = pose.n
    for i in range(3000):                                       # 10 min à 0,2 s
        s = pas_cinematique(etat, P, Pose(pose.n, pose.e, pose.cap, 0.0), 1800.0 + 0.2 * i, 0.2)
        etat, pose = s.route, Pose(s.n, s.e, s.cap, s.u)
    assert pose.u == 0.0 and pose.n == n0

# ETDEL © 2026 — tests du modèle cinématique du trafic (docs/50_postes.md § 9.1)
"""§ 9.1 : cinématique pure du trafic : vitesse et giration bornées, arcs tangents, mouvements illustratifs,
déterminisme (docs/00_cadre.md § 4.8)."""

from __future__ import annotations

import copy
import math

import numpy as np
import pytest

from pytheas.commun.bibliotheque import lire_navire, lister_navires
from pytheas.serveur.trafic import cinematique as cin

from .conftest import DT, NOEUD, derouler, ecart_angle, route

DEG = math.pi / 180.0
V10 = 10.0 * NOEUD


def accelerations(sorties, u0):
    u = np.array([u0] + [s.u for s in sorties])
    return np.diff(u) / DT


# --- Vitesse -----------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("nom", lister_navires())
def test_9_1_acceleration_et_deceleration_selon_le_deplacement(nom):
    """§ 9.1 : 0,025·(21 617 m³/∇)^⅓ et 0,035·(21 617 m³/∇)^⅓ m/s², au plus 0,15."""
    donnees = lire_navire(nom)
    volume = donnees["dimensions"].get("deplacement_volume")
    if volume is None:
        pytest.skip("fiche sans [dimensions] deplacement_volume")
    p = cin.parametres_cinematiques(donnees)
    rapport = (21617.0 / float(volume)) ** (1.0 / 3.0)
    assert p.acceleration == pytest.approx(min(0.025 * rapport, 0.15), rel=1e-4)
    assert p.deceleration == pytest.approx(min(0.035 * rapport, 0.15), rel=1e-4)


def test_9_1_prise_d_erre_bornee_a_l_acceleration(ferry):
    """§ 9.1 : le ferry de référence prend son erre à 0,025 m/s², jamais plus."""
    sorties = derouler(route([(20000.0, 0.0)], 20.0 * NOEUD, fin="disparaitre"), ferry, (0.0, 0.0, 0.0, 0.0), 3000)
    a = accelerations(sorties, 0.0)
    assert a.max() <= 0.025 * (1.0 + 1e-3)
    assert sorties[-1].u == pytest.approx(0.025 * 60.0, rel=1e-3)      # 60 s à l'accélération bornée


def test_9_2_avant_l_heure_de_depart_casse_son_erre_et_attend_cap_tenu(ferry):
    """§ 9.2 : départ à une heure d'exercice : avant l'heure, le navire casse son erre (§ 9.1 : 0,035 m/s² au plus)
    et attend, cap tenu ; à l'heure, il part."""
    cap = 40.0 * DEG
    r = route([(20000.0 * math.cos(cap), 20000.0 * math.sin(cap))], V10, fin="disparaitre", depart=100.0)
    sorties = derouler(r, ferry, (0.0, 0.0, cap, 2.0), 6000)
    avant = sorties[:5000]                                             # 100 s
    a = accelerations(avant, 2.0)
    assert a.min() >= -0.035 * (1.0 + 1e-3) and a.max() <= 0.0
    assert all(s.cap == cap and s.r == 0.0 for s in avant)
    assert avant[-1].u == 0.0 and avant[-1].route["phase"] == "depart"
    assert sorties[-1].u > 0.0 and sorties[-1].route["phase"] == "route"


def test_9_1_arret_trop_court_a_trois_fois_la_deceleration_au_plus(ferry):
    """§ 9.1 : un arrêt demandé trop court se fait à 3 fois la décélération au plus ; le navire s'arrête au point."""
    # 10 m/s : 1 429 m pour s'arrêter à 0,035 m/s², 476 m à 3 fois ; point à 600 m.
    sorties = derouler(route([(600.0, 0.0)], 10.0, fin="stopper"), ferry, (0.0, 0.0, 0.0, 10.0), 12000)
    a = accelerations(sorties, 10.0)
    assert a.min() >= -3.0 * 0.035 * (1.0 + 1e-3)
    assert a.min() < -0.035 * 1.5                                      # la décélération douce n'y suffisait pas
    fin = sorties[-1]
    assert fin.u == 0.0 and math.hypot(fin.n - 600.0, fin.e) < 1.0


def test_9_1_pose_au_point_s_il_y_arrive_encore_en_erre(ferry):
    """§ 9.1 : le navire est posé au point s'il y arrive encore en erre (arrêt impossible même à 3 fois)."""
    sorties = derouler(route([(200.0, 0.0)], 10.0, fin="stopper"), ferry, (0.0, 0.0, 0.0, 10.0), 3000)
    arrivee = next(k for k, s in enumerate(sorties) if s.u == 0.0)
    a = accelerations(sorties[:arrivee], 10.0)                         # avant le pas où il est posé
    assert a.min() >= -3.0 * 0.035 * (1.0 + 1e-3)
    fin = sorties[-1]
    assert (fin.n, fin.e, fin.u) == (200.0, 0.0, 0.0)


# --- Giration ----------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("barre_deg, vitesse, attendu", [
    (10.0, 5.0, 202.5 / (2.0 * 10.0 * DEG)),     # Nomoto : L/(K′·δ), K′ = 2
    (35.0, 5.0, 1.5 * 202.5),                    # plancher 1,5·L
    (35.0, 20.0, 20.0 * 20.0),                   # taux borné : U·20 s
])
def test_9_1_rayon_de_giration(ferry, barre_deg, vitesse, attendu):
    """§ 9.1 : R(δ, U) = max(L/(K′·δ), 1,5·L, U·20 s), K′ = 2."""
    assert cin.rayon_barre(ferry, barre_deg * DEG, vitesse) == pytest.approx(attendu, rel=1e-3)


def virage(parametres, vitesse, cote=1.0, reglages=None, avance=1500.0, bras=4000.0):
    """Route Nord puis Est (cote = +1, tribord) ou Ouest (−1, bâbord) ; navire sur la route, `avance` m avant le
    point tournant."""
    r = route([(avance, 0.0, reglages or {}), (avance, cote * bras)], vitesse, fin="disparaitre")
    return derouler(r, parametres, (0.0, 0.0, 0.0, vitesse), 60000)


def test_9_1_signe_abattee_sur_tribord_r_positif(ferry):
    """§ 4.7 : r > 0 abattée sur tribord ; § 9.1 : symétrie bâbord/tribord exacte."""
    tribord, babord = virage(ferry, V10, 1.0), virage(ferry, V10, -1.0)
    assert max(s.r for s in tribord) > 0.0 and min(s.r for s in tribord) > -1e-9      # arrondis du recalage de cap
    assert len(tribord) == len(babord)
    for t, b in zip(tribord[::200], babord[::200]):
        assert (b.n, b.e, b.cap, b.r, b.u) == pytest.approx((t.n, -t.e, -t.cap, -t.r, t.u), abs=1e-9)


@pytest.mark.parametrize("reglages, attendu", [
    ({}, 202.5 / (2.0 * 10.0 * DEG)),                    # § 9.2 : automatique, R(10°)
    ({"rayon": 1000.0}, 1000.0),                         # rayon demandé
    ({"barre": 20.0 * DEG}, 1.5 * 202.5),                # barre demandée : L/(2·δ) = 290 m, sous le plancher
    ({"rayon": 100.0}, 1.5 * 202.5),                     # rayon demandé sous le plancher
])
def test_9_2_rayon_au_point_tournant(ferry, reglages, attendu):
    """§ 9.2 : rayon ou angle de barre de giration au point (automatique : R(10°)) ; § 9.1 : jamais sous 1,5·L."""
    sorties = virage(ferry, V10, 1.0, reglages)
    rayons = [s.u / s.r for s in sorties if s.r > 1e-6][1:-1]         # sans les pas d'entrée et de sortie, mixtes
    assert len(rayons) > 100, "aucun virage"
    assert min(rayons) == pytest.approx(attendu, rel=1e-3) and max(rayons) == pytest.approx(attendu, rel=1e-3)


def test_9_1_arc_tangent_aux_segments(ferry):
    """§ 9.1 : arcs tangents aux segments : en sortie de virage, le navire est sur le segment, à son cap."""
    sorties = virage(ferry, V10, 1.0)
    fin = sorties[-1]
    assert fin.disparu
    apres = [s for s in sorties if s.e > 1500.0]                       # bien après l'arc (R = 580 m)
    assert all(abs(s.n - 1500.0) < 1e-3 and abs(ecart_angle(s.cap, 0.5 * math.pi)) < 1e-6 and abs(s.r) < 1e-9
               for s in apres)
    assert all(s.u == pytest.approx(V10, rel=1e-3) for s in sorties)   # vitesse inchangée par défaut (§ 9.2)


def test_9_1_taux_de_giration_borne_a_un_vingtieme_de_radian_par_seconde(chalutier):
    """§ 9.1 : R ≥ U·20 s : un petit navire rapide ne tourne pas à plus de 1/20 rad/s (2,9 °/s)."""
    sorties = virage(chalutier, 12.0 * NOEUD, 1.0, {"barre": 35.0 * DEG}, avance=500.0, bras=2000.0)
    taux = max(s.r for s in sorties[:-1])
    assert taux == pytest.approx(1.0 / 20.0, rel=1e-3)


def test_9_1_reprise_de_route_par_un_arc_puis_une_droite(ferry):
    """§ 9.1 : reprise de route par un arc à R(30°) (ici 1,5·L, le plancher) puis une droite vers le point."""
    cible = (3000.0, 3000.0)
    sorties = derouler(route([cible], V10, fin="disparaitre"), ferry, (0.0, 0.0, 1.5 * math.pi, V10), 60000)
    assert sorties[-1].disparu
    en_virage = [abs(s.r) > 1e-9 for s in sorties[:-1]]
    bascule = en_virage.index(False)
    assert bascule > 100 and not any(en_virage[bascule:])              # un seul arc, puis plus aucune giration
    assert all(s.u / abs(s.r) == pytest.approx(1.5 * 202.5, rel=1e-3) for s in sorties[1:bascule - 1])
    droite = sorties[bascule]
    releve = math.atan2(cible[1] - droite.e, cible[0] - droite.n)
    assert abs(ecart_angle(droite.cap, releve)) < 1e-6                 # tangente menée au point
    assert math.hypot(sorties[-1].n - cible[0], sorties[-1].e - cible[1]) < V10 * DT + 1e-6


# --- Sans route, vent, mouvements illustratifs ----------------------------------------------------------------------------
@pytest.mark.parametrize("cap_deg, dn, de", [(0.0, 1.0, 0.0), (90.0, 0.0, 1.0), (225.0, -math.sqrt(0.5), -math.sqrt(0.5))])
def test_9_2_sans_route_garde_cap_et_vitesse(ferry, cap_deg, dn, de):
    """§ 9.2 « Sans route » : cap et vitesse gardés ; § 4.7 : n vers le Nord grille, e vers l'Est."""
    sorties = derouler(None, ferry, (0.0, 0.0, cap_deg * DEG, V10), 5000)
    fin = sorties[-1]
    assert fin.cap == cap_deg * DEG and fin.u == V10 and fin.r == 0.0
    assert (fin.n, fin.e) == pytest.approx((dn * V10 * 100.0, de * V10 * 100.0), abs=1e-6)


def etat_pnj(parametres, nom="cible", hs=0.0, cap=0.0, u=V10, vent_direction=0.0, graine=1):
    mouvements, aleas = cin.mouvements_initiaux(graine, nom, hs)
    return cin.etat_depart(0, 0.0, 0.0, cap, u, parametres, {cin.CLE_MOUVEMENTS: mouvements}, vent_direction, aleas)


def avancer(etat, parametres, pas, vent, vent_direction):
    etats = []
    for k in range(pas):
        etat, _, _ = cin.avancer_pnj(etat, parametres, k * DT, DT, vent, vent_direction)
        etats.append(etat)
    return etats


def test_9_1_le_vent_ne_deporte_pas_le_navire_et_mer_plate_sans_vent(chalutier):
    """§ 9.1 : ni le vent ni les mouvements illustratifs n'agissent sur la trajectoire ; mer plate sans vent."""
    calme = avancer(etat_pnj(chalutier), chalutier, 3000, 0.0, 0.0)
    travers = 0.5 * math.pi                                            # vent de 40 nœuds par le travers tribord
    vente = avancer(etat_pnj(chalutier, hs=cin.hauteur_significative(20.0), vent_direction=travers), chalutier, 3000,
                    20.0, travers)
    for c, v in zip(calme, vente):
        assert (c.eta[0], c.eta[1], c.eta[5], c.nu[0], c.nu[1], c.nu[5]) == (
            v.eta[0], v.eta[1], v.eta[5], v.nu[0], v.nu[1], v.nu[5])
    assert all(not e.eta[2:5].any() and not e.nu[2:5].any() for e in calme)
    assert max(abs(e.eta[3]) for e in vente) > 1.0 * DEG               # il roule bien sous le vent


@pytest.mark.parametrize("nom", ["peche_chalutier", "ferry_cote_d_opale", "kvlcc2"])
def test_9_1_mouvements_bornes_a_20_degres_de_roulis_et_8_de_tangage(nom):
    """§ 9.1 : mouvements illustratifs bornés à 20° de roulis et 8° de tangage, même par vent d'ouragan."""
    p = cin.parametres_cinematiques(lire_navire(nom))
    for direction in (0.0, 0.25 * math.pi, 0.5 * math.pi):
        etats = avancer(etat_pnj(p, hs=14.0, vent_direction=direction), p, 6000, 40.0, direction)
        assert max(abs(e.eta[3]) for e in etats) <= 20.0 * DEG + 1e-12
        assert max(abs(e.eta[4]) for e in etats) <= 8.0 * DEG + 1e-12


def test_9_1_phases_des_mouvements_tirees_de_la_graine_et_du_nom():
    """§ 9.1 : mouvements déterministes, phases tirées de la graine et du nom du navire (§ 4.8)."""
    assert cin.mouvements_initiaux(7, "cible") == cin.mouvements_initiaux(7, "cible")
    assert cin.mouvements_initiaux(7, "cible")[0]["phases"] != cin.mouvements_initiaux(7, "autre")[0]["phases"]
    assert cin.mouvements_initiaux(7, "cible")[0]["phases"] != cin.mouvements_initiaux(8, "cible")[0]["phases"]


# --- Déterminisme et contrat ---------------------------------------------------------------------------------------------
def test_4_8_cinematique_deterministe_au_bit_pres(ferry):
    """§ 4.8, § 9.1 : mêmes conditions, même trajectoire au bit près (mouvements illustratifs compris)."""
    def essai():
        r = route([(1500.0, 0.0, {"attente": 5.0}), (1500.0, 3000.0)], V10, fin="boucler")
        mouvements, aleas = cin.mouvements_initiaux(3, "cible", 2.0)
        discrets = {cin.CLE_ETAT: cin.route_initiale(r), cin.CLE_MOUVEMENTS: mouvements}
        etat = cin.etat_depart(0, 0.0, 0.0, 0.3, V10, ferry, discrets, 1.0, aleas)
        for k in range(4000):
            etat, _, _ = cin.avancer_pnj(etat, ferry, k * DT, DT, 12.0, 1.0)
        return etat
    a, b = essai(), essai()
    assert a.eta.tobytes() == b.eta.tobytes() and a.nu.tobytes() == b.nu.tobytes() and a.discrets == b.discrets


def test_4_5_fonctions_pures_l_etat_recu_n_est_pas_modifie(ferry):
    """§ 4.5, § 9.1 : fonctions pures de l'état : l'état reçu sort intact, le suivi de route est dans
    discrets["route"], les mouvements dans discrets["mouvements"]."""
    r = route([(30.0, 0.0), (30.0, 3000.0)], V10, fin="stopper")
    mouvements, aleas = cin.mouvements_initiaux(3, "cible", 2.0)
    discrets = {cin.CLE_ETAT: cin.route_initiale(r), cin.CLE_MOUVEMENTS: mouvements}
    etat = cin.etat_depart(0, 0.0, 0.0, 0.0, V10, ferry, discrets, 1.0, aleas)
    temoin = (etat.eta.copy(), etat.nu.copy(), copy.deepcopy(etat.discrets))
    nouveau = etat
    for k in range(400):                                               # passe le point 0 : l'état de route change
        nouveau, _, _ = cin.avancer_pnj(nouveau, ferry, k * DT, DT, 12.0, 1.0)
    assert np.array_equal(etat.eta, temoin[0]) and np.array_equal(etat.nu, temoin[1]) and etat.discrets == temoin[2]
    assert nouveau.discrets["route"]["point"] == 1 and "mouvements" in nouveau.discrets
    assert nouveau.nu[1] == 0.0                                        # cinématique pure : aucune dérive

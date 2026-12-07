# ETDEL © 2026 — tests des routes du trafic : points, vitesses par segment, attente, fins, routes du scénario (§ 9.2)
"""§ 9.2 : routes du trafic (docs/50_postes.md)."""

from __future__ import annotations

import math

import pytest

from pytheas.commun.bibliotheque import ErreurBibliotheque, lire_scenario
from pytheas.commun.protocole import lire_route
from pytheas.serveur.scenario.exercice import charger_exercice, route_scenario, section_route
from pytheas.serveur.trafic import cinematique as cin

from .conftest import DT, E0, N0, NOEUD, derouler, ecart_angle, route

V10 = 10.0 * NOEUD


# --- Points ------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("nombre, admis", [(0, False), (1, True), (50, True), (51, False)])
def test_9_2_de_1_a_50_points_tournants(nombre, admis):
    """§ 9.2 : 1 à 50 points tournants."""
    r = route([(100.0 * k, 0.0) for k in range(1, nombre + 1)], V10, fin="stopper")
    for lecteur in (cin.route_initiale, lire_route):
        if admis:
            lecteur(r)
        else:
            with pytest.raises(ValueError):
                lecteur(r)


@pytest.mark.parametrize("vitesse_au_point, attendue", [(None, V10), (5.0 * NOEUD, 5.0 * NOEUD), (14.0 * NOEUD, 14.0 * NOEUD)])
def test_9_2_vitesse_du_segment_qui_part_du_point(ferry, vitesse_au_point, attendue):
    """§ 9.2 : vitesse du segment qui part de chaque point, inchangée par défaut ; § 9.1 : changement borné."""
    r = route([(1000.0, 0.0, {"vitesse": vitesse_au_point}), (40000.0, 0.0)], V10, fin="disparaitre")
    sorties = derouler(r, ferry, (0.0, 0.0, 0.0, V10), 25000)          # 500 s
    assert sorties[-1].n > 1000.0 and sorties[-1].u == pytest.approx(attendue)
    u = [V10] + [s.u for s in sorties]
    a = [(u1 - u0) / DT for u0, u1 in zip(u, u[1:])]
    assert max(a) <= 0.025 * (1 + 1e-3) and min(a) >= -0.035 * (1 + 1e-3)


def test_9_2_attente_au_point(ferry):
    """§ 9.2 : attente au point : le navire s'y arrête, y attend la durée donnée, puis repart."""
    r = route([(300.0, 0.0, {"attente": 30.0}), (300.0, 5000.0)], 3.0, fin="disparaitre")
    sorties = derouler(r, ferry, (0.0, 0.0, 0.0, 3.0), 20000)
    attente = [s for s in sorties if s.route["phase"] == "attente"]
    assert len(attente) == pytest.approx(30.0 / DT, abs=2)
    assert all(s.u == 0.0 and math.hypot(s.n - 300.0, s.e) < 1.0 for s in attente)
    assert sorties[-1].u > 0.0 and sorties[-1].route["point"] == 1 and sorties[-1].e > 0.0


# --- Fin de route ------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("fin", ["stopper", "mouiller"])
def test_9_2_fin_stopper_ou_mouiller_arret_au_dernier_point(ferry, fin):
    """§ 9.2 : stopper ; mouiller : arrêt au dernier point (jusqu'au mouillage de J14) ; cap tenu."""
    sorties = derouler(route([(1000.0, 0.0), (1000.0, 2500.0)], V10, fin=fin), ferry, (0.0, 0.0, 0.0, V10), 45000)
    dernier = sorties[-1]
    assert dernier.route["phase"] == "fin" and not dernier.disparu
    assert dernier.u == 0.0 and dernier.r == 0.0
    assert math.hypot(dernier.n - 1000.0, dernier.e - 2500.0) < 1.0
    assert abs(ecart_angle(dernier.cap, 0.5 * math.pi)) < 1e-6         # arrivé sur son segment
    assert all(s.cap == dernier.cap and s.u == 0.0 for s in sorties[-500:])            # arrêté, cap tenu
    u = [s.u for s in sorties]
    assert min(b - a for a, b in zip(u, u[1:])) / DT >= -0.035 * (1 + 1e-3)            # arrêt prévu : décélération douce


def test_9_2_fin_disparaitre(ferry):
    """§ 9.2 : disparaître : le navire passe le dernier point et demande son retrait."""
    sorties = derouler(route([(500.0, 0.0)], V10, fin="disparaitre"), ferry, (0.0, 0.0, 0.0, V10), 10000)
    assert sorties[-1].disparu and not any(s.disparu for s in sorties[:-1])
    assert abs(sorties[-1].n - 500.0) < V10 * DT + 1e-6 and sorties[-1].u == pytest.approx(V10)


def test_9_2_fin_boucler(chalutier):
    """§ 9.2 : boucler : après le dernier point, la route recommence au point 0, sans arrêt."""
    r = route([(600.0, 0.0), (600.0, 600.0), (0.0, 600.0), (0.0, 0.0)], 5.0, fin="boucler")
    sorties = derouler(r, chalutier, (0.0, 0.0, 0.0, 5.0), 50000)      # 1 000 s : 5 km pour un tour de 2,4 km
    vises = [s.route["point"] for s in sorties]
    assert sorties[-1].route["tours"] >= 2 and not any(s.disparu for s in sorties)
    assert set(vises) == {0, 1, 2, 3}
    assert min(s.u for s in sorties) == pytest.approx(5.0, rel=1e-3)   # sans arrêt ni ralentissement
    assert max(max(abs(s.n - 300.0), abs(s.e - 300.0)) for s in sorties) < 300.0 + 15.0   # reste sur son carré


def test_9_2_fin_par_defaut_garde_cap_et_vitesse(ferry):
    """§ 9.2 : fin de route par défaut : le navire garde cap et vitesse."""
    r = lire_route({"points": [{"n": 500.0, "e": 0.0}], "vitesse": 5.0})          # fin non donnée
    sorties = derouler(r, ferry, (0.0, 0.0, 0.0, 5.0), 15000)          # 300 s : 1 500 m
    dernier = sorties[-1]
    assert not dernier.disparu and dernier.u == pytest.approx(5.0) and dernier.cap == 0.0
    assert dernier.n == pytest.approx(1500.0, abs=1.0)


# --- Route en direct -----------------------------------------------------------------------------------------------------
def test_9_2_route_en_direct_remplace_la_precedente_depuis_le_point_0(scenario, zone):
    """§ 9.2 : une route donnée en direct prend la place de la précédente, suivie depuis le point 0 ; appliquée au
    début du pas suivant et journalisée avec son numéro (§ 4.8)."""
    monde = charger_exercice(scenario()).monde
    premiere = lire_route(route([(N0 + 200.0, E0), (N0 + 200.0, E0 + 5000.0)], V10, fin="stopper"))
    monde.regler_route("cible", premiere)
    for _ in range(3000):                                              # 60 s à 10 nœuds : point 0 passé
        monde.avancer()
    assert monde.etats["cible"].discrets["route"]["point"] == 1
    seconde = lire_route(route([(N0 + 6000.0, E0), (N0 + 6000.0, E0 - 3000.0)], V10, fin="boucler"))
    monde.regler_route("cible", seconde)
    assert monde.route("cible") == premiere                            # pas avant le pas suivant
    monde.avancer()
    assert monde.route("cible") == seconde
    assert monde.etats["cible"].discrets["route"]["point"] == 0
    assert monde.journal_routes[-1] == (3000, "cible", seconde)


def test_9_2_sans_route_en_direct_garde_cap_et_vitesse(scenario):
    """§ 9.2 : « Sans route » : le navire garde cap et vitesse."""
    monde = charger_exercice(scenario()).monde
    monde.regler_route("cible", lire_route(route([(N0 + 500.0, E0 + 4000.0)], V10, fin="stopper")))
    for _ in range(1500):                                              # en giration vers le point
        monde.avancer()
    monde.regler_route("cible", None)
    monde.avancer()
    etat = monde.etats["cible"]
    cap, u = float(etat.eta[5]), float(etat.nu[0])
    for _ in range(1500):
        monde.avancer()
    etat = monde.etats["cible"]
    assert monde.route("cible") is None
    assert (float(etat.eta[5]), float(etat.nu[0]), float(etat.nu[5])) == (cap, u, 0.0)


def test_9_2_route_refusee_pour_un_navire_de_cabine(scenario):
    """§ 9.2 : une route n'est admise que pour un navire de trafic (en direct comme dans le scénario)."""
    fiche = scenario(scenario.navire("propre", joue=True), scenario.navire("cible", e=E0 + 3000.0))
    monde = charger_exercice(fiche, apercu=True).monde                 # aperçu : situation de départ, sans tourner
    une_route = lire_route(route([(N0 + 3000.0, E0)], V10, fin="stopper"))
    with pytest.raises(KeyError):
        monde.regler_route("propre", une_route)
    monde.regler_route("cible", une_route)
    lat, lon = scenario.wgs(N0 + 3000.0, E0)
    table = f"[navires.route]\nvitesse_noeuds = 10.0\n[[navires.route.points]]\nlat = {lat!r}\nlon = {lon!r}\n"
    with pytest.raises(ErreurBibliotheque, match="propre"):
        lire_scenario(scenario(scenario.navire("propre", joue=True, suite=table)))


# --- Route du scénario ---------------------------------------------------------------------------------------------------
def test_9_2_route_du_scenario_en_wgs84_suivie_des_le_pas_0(scenario, zone):
    """§ 9.2 : [navires.route] (vitesse_noeuds, depart_s, fin, points en WGS84 : lat, lon, vitesse_noeuds, attente_s,
    rayon_m ou barre_deg) ; la route part dès le pas 0."""
    (lat1, lon1), (lat2, lon2) = scenario.wgs(N0 + 2000.0, E0), scenario.wgs(N0 + 2000.0, E0 + 3000.0)
    table = (f'[navires.route]\nvitesse_noeuds = 12.0\ndepart_s = 0.0\nfin = "boucler"\n'
             f"[[navires.route.points]]\nlat = {lat1!r}\nlon = {lon1!r}\nvitesse_noeuds = 8.0\nattente_s = 20.0\n"
             f"rayon_m = 700.0\n[[navires.route.points]]\nlat = {lat2!r}\nlon = {lon2!r}\nbarre_deg = 15.0\n")
    monde = charger_exercice(scenario(scenario.navire(suite=table))).monde
    assert monde.numero_pas == 0
    lue = monde.route("cible")
    assert lue["vitesse"] == pytest.approx(12.0 * NOEUD) and lue["depart"] == 0.0 and lue["fin"] == "boucler"
    p1, p2 = lue["points"]
    assert (p1["n"], p1["e"]) == pytest.approx((N0 + 2000.0, E0), abs=0.01)            # WGS84 → plan, au cm
    assert (p2["n"], p2["e"]) == pytest.approx((N0 + 2000.0, E0 + 3000.0), abs=0.01)
    assert (p1["vitesse"], p1["attente"], p1["rayon"], p1["barre"]) == (pytest.approx(8.0 * NOEUD), 20.0, 700.0, None)
    assert (p2["vitesse"], p2["attente"], p2["rayon"]) == (None, 0.0, None)
    assert p2["barre"] == pytest.approx(math.radians(15.0))
    etat = monde.etats["cible"].discrets["route"]
    assert etat["point"] == 0 and etat["phase"] in ("depart", "route")
    for _ in range(50):
        monde.avancer()
    assert monde.etats["cible"].discrets["route"]["phase"] == "route"
    assert monde.etats["cible"].nu[0] > 10.0 * NOEUD                   # prend la vitesse du premier segment


def test_9_2_route_du_scenario_relue_telle_qu_ecrite(zone):
    """§ 9.2, § 10.1 : la route s'écrit dans le scénario comme elle s'y lit (enregistrement de la préparation)."""
    r = lire_route(route([(N0, E0, {"vitesse": 4.0, "attente": 60.0, "rayon": 800.0}),
                          (N0 + 900.0, E0 + 400.0, {"barre": 0.2})], 6.0, fin="disparaitre", depart=120.0))
    relue = route_scenario(section_route(r, zone), zone)
    for a, b in zip(r["points"], relue["points"]):
        assert (b["n"], b["e"]) == pytest.approx((a["n"], a["e"]), abs=0.01)
        for cle in ("vitesse", "attente", "rayon", "barre"):
            assert (a[cle] is None and b[cle] is None) or b[cle] == pytest.approx(a[cle])
    assert (relue["vitesse"], relue["depart"], relue["fin"]) == (pytest.approx(6.0), 120.0, "disparaitre")


@pytest.mark.parametrize("point, motif", [
    ("rayon_m = 500.0\nbarre_deg = 10.0\n", "rayon_m ou barre_deg"),   # § 9.2 : rayon OU barre
    ("cap_deg = 90.0\n", "cap_deg"),                                   # clé hors format
])
def test_9_2_point_de_route_faux_refuse_en_clair(scenario, point, motif):
    """§ 9.2 : rayon ou angle de barre, pas les deux ; une clé hors format est refusée et nommée."""
    lat, lon = scenario.wgs(N0 + 2000.0, E0)
    table = f"[navires.route]\nvitesse_noeuds = 10.0\n[[navires.route.points]]\nlat = {lat!r}\nlon = {lon!r}\n{point}"
    with pytest.raises(ErreurBibliotheque, match=motif):
        lire_scenario(scenario(scenario.navire(suite=table)))

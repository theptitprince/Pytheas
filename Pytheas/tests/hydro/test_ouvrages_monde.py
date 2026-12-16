# ETDEL © 2026 — tests : ouvrages de contact du monde (ducs-d'Albe, appontements, passerelles, pontons) et échouage sur toute la coque
"""Séance d'essai d'ETDEL du 14/12/2026 : le ferry de 215 m traversait l'appontement et les ducs-d'Albe du terminal de
Grande-Bretagne, et la plate-forme d'Antifer (docs/10_physique.md § 5.8 et § 5.10)."""

from __future__ import annotations

import math
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from pytheas.commun.types import EnvironnementLocal, EtatNavire
from pytheas.commun.zone import Ouvrage
from pytheas.serveur.contacts import ControleurContacts, GeometrieNavire
from pytheas.serveur.physique.contact import RAYON_ANGLE, contact_ouvrage, creer, obstacles_zone, points_contour, points_plan

from .conftest import fiche

NOM = "ferry_215"
GEO = GeometrieNavire.depuis_navire(fiche(NOM))
B, D = GEO.B, GEO.d
RACINE = Path(__file__).resolve().parents[2]


def faces(*ouvrages):
    """Obstacles d'une zone du monde en eau libre (aucune terre) qui porte ces ouvrages."""
    return obstacles_zone(SimpleNamespace(ouvrages=ouvrages, balises=(), cote_terre=-8.0, a_terre=lambda n, e: False,
                                          bathymetrie=SimpleNamespace(pas=5.0)), journal=pytest.fail)


def duc(n, e, rayon=1.5):
    return Ouvrage("duc", "duc_d_albe", np.array([[n, e]]), 2.0 * rayon)


def appontement(n0, n1, e0, e1):
    return Ouvrage("appontement", "appontement", np.array([[n0, e0], [n1, e0], [n1, e1], [n0, e1], [n0, e0]], float), 0.0)


def axe(genre, *points, largeur=2.0):
    return Ouvrage(genre, genre, np.array(points, dtype=float), largeur)


def etat(e, v=0.0, u=0.0, n=0.0, phi=0.0):
    """Ferry 215 m cap au Nord grille, milieu en (n, e)."""
    s = EtatNavire.repos()
    s.eta[[0, 1, 3]] = n, e, phi
    s.nu[[0, 1]] = u, v
    return s


def fige(s, **env):
    nouveaux, _ = ControleurContacts({"A": GEO}).examiner(1, {"A": s}, {"A": EnvironnementLocal(**env)})
    return nouveaux["A"].discrets.get("fige") if "A" in nouveaux else None


CAS = {"duc": (duc(0.0, 1.5),), "pieu": (duc(0.0, 0.3, 0.3),), "appontement": (appontement(-20.0, 20.0, 0.0, 15.0),),
       "mur": (axe("mur", (-30.0, 0.5), (30.0, 0.5), largeur=1.0),),
       "passerelle": (axe("passerelle", (-30.0, 1.0), (30.0, 1.0)),),
       "angle": (Ouvrage("angle", "appontement", np.array([[0.0, 0.0], [12.0, 9.0], [0.0, 18.0], [-9.0, 12.0], [0.0, 0.0]])
                         - (0.0, (math.sqrt(2.0) - 1.0) * RAYON_ANGLE), 0.0),),       # angle droit, arrondi affleurant e = 0
       "ponton": (axe("ponton", (-30.0, 1.25), (0.0, 1.25), (30.0, 1.25), largeur=2.5),)}   # bord Ouest de chacun en e = 0


@pytest.mark.parametrize("nom", CAS)
@pytest.mark.parametrize("v, cause", ((0.30, None), (0.50, "ouvrage")))
def test_flanc_contre_un_ouvrage(nom, v, cause):
    """Flanc tribord enfoncé de 1 cm : simulé sous 0,4 m/s, figé au-delà, comme un quai nu."""
    vu = fige(etat(0.01 - 0.5 * B, v), obstacles=faces(*CAS[nom]))
    assert (vu or {}).get("cause") == cause


@pytest.mark.parametrize("nom", CAS)
def test_l_etrave_qui_arrive_droit_dessus_est_figee(nom):
    """De face à 1 m/s, l'étrave est arrêtée au premier pas où elle entre dans l'ouvrage."""
    n_bas = {"duc": -1.5, "pieu": -0.3, "appontement": -20.0, "angle": -9.0}.get(nom, -30.0 - 0.5 * CAS[nom][0].largeur)
    e = {"duc": 1.5, "pieu": 0.3, "appontement": 7.0, "angle": 12.0, "mur": 0.5, "passerelle": 1.0, "ponton": 1.25}[nom]
    avant = max(x for x, _ in GEO.contour)
    assert fige(etat(e, u=1.0, n=n_bas - avant - 0.01), obstacles=faces(*CAS[nom])) is None
    assert fige(etat(e, u=1.0, n=n_bas - avant + 0.05), obstacles=faces(*CAS[nom]))["cause"] == "ouvrage"


@pytest.mark.parametrize("nom", CAS)
@pytest.mark.parametrize("n", (0.0, 25.0, -60.0))
def test_effort_dans_la_normale_du_flanc_meme_au_ras_d_un_angle(nom, n):
    """Flanc appuyé de 1 cm : la réaction écarte le navire (Y < 0) sans jamais le tirer dans l'axe, où qu'il soit le long de
    l'ouvrage ; la face du bout ou l'autre bord ne répondent pas."""
    module = creer(fiche(NOM))
    vu = module.efforts(etat(0.01 - 0.5 * B, n=n), EnvironnementLocal(obstacles=faces(*CAS[nom])), None, {})
    un_contact = module.masse * (2.0 * math.pi / 4.0) ** 2 * 0.01
    assert vu.X == pytest.approx(0.0, abs=1e-6 * un_contact)
    assert -6.0 * un_contact < vu.Y < -0.9 * un_contact


@pytest.mark.parametrize("nom", CAS)
def test_appui_lent_repousse(nom):
    """Embardée seule à 0,10 m/s, pas de 20 ms : repoussé, écrasement de quelques centimètres, rien de divergent."""
    module, env = creer(fiche(NOM)), EnvironnementLocal(obstacles=faces(*CAS[nom]))
    e, v, pire = -0.5 * B, 0.10, 0.0
    for _ in range(1500):
        v += 0.02 * module.efforts(etat(e, v), env, None, {}).Y / module.masse
        e += 0.02 * v
        pire = max(pire, e + 0.5 * B)
    assert 0.0 < pire < 0.10 and -0.10 <= v < 0.0


def test_echouage_entre_les_cinq_points():
    """Un haut-fond sous le seul contour (cinq points de carène en eau saine) fige le navire ; en eau saine, non."""
    x, _ = points_contour(GEO.contour)
    sain, cinq = np.full(x.shape, 20.0), np.full(5, 20.0)
    assert fige(etat(0.0, u=1.0), hauteurs_eau=cinq, hauteurs_contour=sain) is None
    haut = np.where((x > 40.0) & (x < 60.0), 0.0, sain)
    vu = fige(etat(0.0, u=1.0), hauteurs_eau=cinq, hauteurs_contour=haut)
    assert vu["cause"] == "echouage" and vu["objet"] == "fond de 0.0 m"


def test_gite_au_bord_qui_s_enfonce_seulement():
    """Gîte de 2° (0,49 m au bouchain), 0,30 m d'eau sous la quille d'un seul point : figé si ce point est le flanc qui
    s'enfonce, pas s'il est sur l'axe ni sur l'autre bord (échouage du 14/12/2026, 18:55:43 : le point haut était l'étrave)."""
    attendus = {0: False, 3: False, 4: True}                  # avant, bâbord, tribord ; φ > 0 : gîte sur tribord
    for k, attendu in attendus.items():
        h = np.full(5, 20.0)
        h[k] = D + 0.30
        assert (fige(etat(0.0, phi=math.radians(2.0)), hauteurs_eau=h) is not None) is attendu


# --- Monde livré ------------------------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def manche():
    if not (RACINE / "monde" / "manche" / "monde.json").is_file():
        pytest.skip("zone manche absente de monde\\")
    from datetime import datetime, timezone

    from pytheas.commun.zone import charger_zone
    from pytheas.serveur.environnement.champs import EnvironnementZone
    env = EnvironnementZone.depuis_zone_j12(charger_zone("manche"), datetime(2026, 6, 21, 10, tzinfo=timezone.utc), 1)
    env.declarer_navire("A", fiche(NOM)["dimensions"]["Lpp"], B, 214.5, d=D, C_b=GEO.C_b, contour=GEO.contour)
    return env


def examen(env, n, e, cap_grille, u):
    from pytheas.commun.types import ReglagesEnvironnement
    s = etat(e, u=u, n=n)
    s.eta[5] = math.radians(cap_grille)
    local, _ = env("A", s, 0, ReglagesEnvironnement())
    nouveaux, _ = ControleurContacts({"A": GEO}).examiner(1, {"A": s}, {"A": local})
    return nouveaux["A"].discrets.get("fige") if "A" in nouveaux else None


@pytest.mark.parametrize("lieu, n, e, cap_grille", (
    ("Le Havre, ducs-d'Albe et appontement du terminal de Grande-Bretagne", 471523.5, 604778.2, 255.6),
    ("Antifer, plate-forme Ouest de l'appontement pétrolier", 491614.7, 605688.3, 173.2)))
def test_positions_de_la_seance_du_14_12_2026(manche, lieu, n, e, cap_grille):
    """Positions de la trace où la coque était dans l'ouvrage sans contact ni échouage : figé maintenant."""
    assert examen(manche, n, e, cap_grille, -1.0) is not None, lieu


def test_mur_adosse_a_la_terre_sans_face():
    """Un mur que la grille porte (terre d'un côté) n'ajoute aucune face : l'échouage le juge."""
    zone = SimpleNamespace(ouvrages=CAS["mur"], balises=(), cote_terre=-8.0, a_terre=lambda n, e: e > 3.0,
                           bathymetrie=SimpleNamespace(pas=5.0))
    assert obstacles_zone(zone, journal=pytest.fail) == ()


@pytest.mark.parametrize("digue", ("Digue Sud", "Digue Charles Olsen", "Digue Nord"))
def test_digues_du_havre_arretent_le_navire_a_pleine_mer(manche, digue):
    """Digues de 1 à 7 m de large, que la grille de 5 m ne porte pas partout : chaque côté de plus de 10 m, abordé par le
    travers, est un contact, sans compter sur le fond."""
    contours = [o.points for o in manche.zone.ouvrages if o.nom == digue]
    assert contours
    for points in contours:
        for a, b in zip(points, points[1:]):
            if math.dist(a, b) < 10.0:
                continue
            milieu, cap = 0.5 * (a + b), math.atan2(b[1] - a[1], b[0] - a[0])
            recul = max(x for x, _ in GEO.contour) - 0.05                  # étrave 5 cm dans la digue, venue d'un bord ou de l'autre
            coques = [points_plan(GEO.contour, milieu[0] - recul * math.cos(psi), milieu[1] - recul * math.sin(psi), psi)
                      for psi in (cap + 0.5 * math.pi, cap - 0.5 * math.pi)]
            assert any(contact_ouvrage(coque, x)[1] > 0.0 for coque in coques
                       for x in manche.obstacles.proches(*milieu, 5.0) if x.nom == digue), milieu


def test_tous_les_ducs_d_albe_arretent_le_navire(manche):
    """Chaque duc-d'Albe et pieu du monde, pris sous le flanc tribord d'un navire qui vient dessus, est un contact."""
    ronds = [o for o in manche.zone.ouvrages if o.genre == "duc_d_albe"]
    assert len(ronds) > 100
    for o in ronds:
        n, e = (float(v) for v in o.points[0])
        points = points_plan(GEO.contour, n, e - 0.5 * B - 0.5 * float(o.largeur) + 0.01, 0.0)
        proches = [x for x in manche.obstacles.proches(n, e, 5.0) if x.nom == o.nom]
        assert any(contact_ouvrage(points, x)[1] > 0.0 for x in proches), o.nom


def test_rejet_rapide_sans_effet_sur_la_penetration(manche):
    """`penetration` écarte sans la découper une coque tout entière hors de la bande d'une face : même résultat, au bit près,
    que le découpage complet, sur les faces du Havre, coque loin, au ras et dedans."""
    from pytheas.serveur.physique import contact as C

    def complete(points, o):
        coupe = C._coque_dans_la_bande(points, o)
        h, p = min((((p[0] - o.a[0]) * o.normale[0] + (p[1] - o.a[1]) * o.normale[1], p) for p in coupe),
                   key=lambda c: c[0], default=(math.inf, None))
        return (o.rayon - h, p) if h < o.rayon else (0.0, None)

    touches = libres = 0
    for o in manche.obstacles.proches(471500.0, 605000.0, 4000.0):
        if o.genre == C.BOUEE or o.a == o.b:
            continue
        cap = math.atan2(o.b[1] - o.a[1], o.b[0] - o.a[0])
        for psi in (cap, cap + 0.02, cap + 1.2):
            for recul in (-5.0, -1e-9, 0.0, 1e-9, 1e-6, 2e-6, 0.3, 30.0):
                for f in (-1.0, 0.0, 0.5, 2.0):
                    x = 0.5 * B + o.rayon + recul
                    points = points_plan(GEO.contour, o.a[0] + f * (o.b[0] - o.a[0]) + x * o.normale[0],
                                         o.a[1] + f * (o.b[1] - o.a[1]) + x * o.normale[1], psi)
                    obtenu = C.penetration(points, o)
                    assert obtenu == complete(points, o), (o.nom, psi, recul, f)
                    touches += obtenu[1] is not None
                    libres += obtenu[1] is None
    assert touches > 100 and libres > 100

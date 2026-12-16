# ETDEL © 2026 — tests du trafic et des scénarios : zone d'essai, fiches de scénario écrites à la volée, déroulé cinématique
"""Fixtures des tests de `pytheas/serveur/trafic/` et `pytheas/serveur/scenario/` (docs/50_postes.md § 9, § 10.1)."""

from __future__ import annotations

import math

import pytest

from pytheas.commun.bibliotheque import lire_navire
from pytheas.commun.zone import charger_zone
from pytheas.serveur.trafic import cinematique as cin

DT = 0.02                       # s, pas fixe (docs/00_cadre.md § 4.8)
NOEUD = 1852.0 / 3600.0         # m/s
# Point de la zone d'essai par 100 m d'eau, loin de toute terre : 8 km au Sud et 8 km à l'Ouest (grille) du centre de la
# zone, dans le plan de calcul (Lambert Manche, m) : départ de tous les essais.
_ESSAI = charger_zone("essai")
N0 = 0.5 * (_ESSAI.n_min + _ESSAI.n_max) - 8000.0
E0 = 0.5 * (_ESSAI.e_min + _ESSAI.e_max) - 8000.0
# Basse de la Rade (7,7 m) : centre du plateau dans le plan de calcul (échouage d'un pétrolier de 20,8 m).
BASSE_N, BASSE_E = next((p.n, p.e) for p in _ESSAI.bathymetrie.plateaux if p.nom == "Basse de la Rade")
# Départ du navire propre du scénario du banc essai_cote_d_opale_petits_fonds (ses lat, lon), dans le plan de calcul.
PROPRE_N, PROPRE_E = _ESSAI.plan.vers_plan(46.0224801, -5.9483417)


@pytest.fixture(scope="session")
def zone():
    return charger_zone("essai")


@pytest.fixture(scope="session")
def ferry():
    """Paramètres cinématiques du ferry de référence du § 9.1 (∇ = 21 617 m³, Lpp = 202,5 m)."""
    return cin.parametres_cinematiques(lire_navire("ferry_cote_d_opale"))


@pytest.fixture(scope="session")
def chalutier():
    return cin.parametres_cinematiques(lire_navire("peche_chalutier"))


def route(points, vitesse, fin=None, depart=None):
    """Route canonique : points (n, e) ou (n, e, {réglages du point}), vitesse du premier segment (m/s)."""
    liste = []
    for point in points:
        reglages = point[2] if len(point) > 2 else {}
        liste.append({"n": float(point[0]), "e": float(point[1]), "vitesse": None, "attente": 0.0, "rayon": None,
                      "barre": None, **reglages})
    r = {"points": liste, "vitesse": float(vitesse), "depart": depart}
    if fin is not None:
        r["fin"] = fin
    return r


def derouler(route_canonique, parametres, pose, pas, heure0=0.0):
    """Sorties de `pas` pas cinématiques enchaînés (arrêt au retrait demandé) ; `pose` : (n, e, cap, u)."""
    etat = cin.route_initiale(route_canonique) if route_canonique is not None else None
    pose = cin.Pose(*map(float, pose))
    sorties = []
    for k in range(pas):
        s = cin.pas_cinematique(etat, parametres, pose, heure0 + k * DT, DT)
        sorties.append(s)
        etat, pose = s.route, cin.Pose(s.n, s.e, s.cap, s.u)
        if s.disparu:
            break
    return sorties


def ecart_angle(a, b):
    return math.remainder(a - b, 2.0 * math.pi)


@pytest.fixture
def scenario(tmp_path, zone):
    """Fabrique d'une fiche de scénario dans tmp_path : `scenario(navire(...), ..., tete=, simulation=,
    environnement=)` rend son chemin ; `scenario.navire(nom, n, e, ...)` et `scenario.wgs(n, e)` aident à l'écrire."""
    def wgs(n, e):
        lat, lon = zone.plan.vers_wgs84(n, e)
        return float(lat), float(lon)

    def navire(nom="cible", n=N0, e=E0, modele="ferry_cote_d_opale", cap=0.0, vitesse=10.0, joue=False, suite=""):
        lat, lon = wgs(n, e)
        return (f'[[navires]]\nnom = "{nom}"\nmodele = "{modele}"\njoue = {str(joue).lower()}\nlat = {lat!r}\n'
                f'lon = {lon!r}\ncap_vrai_deg = {cap!r}\nvitesse_noeuds = {vitesse!r}\nregime = "autopropulsion"\n'
                f'{suite}\n')

    def ecrire(*navires, tete="", simulation="", environnement="", zone_nom="essai"):
        chemin = tmp_path / f"fiche_{len(list(tmp_path.iterdir()))}.toml"
        chemin.write_text(f'[identite]\nnom = "Fiche de test"\nformat = 1\n{tete}\n[simulation]\n'
                          f'zone = "{zone_nom}"\ngraine = 20261110\n{simulation}\n[environnement]\n{environnement}\n'
                          + "\n".join(navires or (navire(),)), encoding="utf-8")
        return chemin

    ecrire.navire, ecrire.wgs = navire, wgs
    return ecrire

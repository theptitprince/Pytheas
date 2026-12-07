# ETDEL © 2026 — tests de la marée publiée au poste instructeur : comptée depuis le ZH du lieu, non celui du monde
"""Ligne « Marée » du navire et couche « Marée » de la carte (message champs) : hauteur au-dessus du ZH du lieu
(`maree/ZH.f32`) ; sans grille ZH, inchangée. Valeurs attendues recalculées ici depuis le niveau et la surface ZH."""

from __future__ import annotations

import types
from pathlib import Path

import numpy as np
import pytest

from pytheas.commun.geo import geo_vers_monde
from pytheas.commun.maree import surface
from pytheas.commun.types import ReglagesEnvironnement
from pytheas.serveur import publication_champs
from pytheas.serveur.environnement.maree_monde import _construire

RACINE = Path(__file__).resolve().parents[2] / "monde" / "manche"   # monde du dépôt où le test tourne
MAREE = RACINE / "maree"
ZH_MONDE = -4.79
reel = pytest.mark.skipif(not (MAREE / "ZH.json").is_file(), reason=f"ZH.json absent de {MAREE}")

POINTS = {"Brighton": (50.770, -0.120), "Dunkerque": (51.065, 2.35), "Le Havre": (49.481667, 0.106167)}


class Fournisseur:
    maree_variable = True
    debut_unix = 0.0
    plan = None

    def __init__(self, monde, zone):
        self.monde, self.zone = monde, zone

    def instant(self, pas):
        return float(pas)

    def surelevation(self, pas, n, e):
        return self.monde.niveau(self.instant(pas), n, e) - self.monde.zh

    def reglages_grille(self, reglages, n, e):
        return {"courant": np.zeros((n.size, 2)), "vent": np.zeros((n.size, 2))}

    def courant_maree(self, pas, n, e):
        return np.zeros(n.size), np.zeros(n.size)

    def __call__(self, nom, etat, pas, reglages):
        z = np.zeros(2)
        return types.SimpleNamespace(courant_milieu=z, vent_vrai_10m=z, rafale=z, masse_volumique_eau=1025.0), None

    def visibilite_locale(self, reglages, n, e):
        return 10000.0


def _monde(dossier_paquet):
    zone = types.SimpleNamespace(verticale={"zh": ZH_MONDE}, cote_terre=0.0, paquet={"dossier": str(dossier_paquet)})
    return zone, _construire(zone, 0.0, {"maree_coefficient": 95.0}, MAREE, RACINE / "plans_eau.json")


def _navire(monkeypatch, fournisseur, n, e, pas):
    monkeypatch.setattr(publication_champs, "convergence_navire", lambda plan, n_, e_: 0.0)
    etat = types.SimpleNamespace(eta=np.array([n, e, 0.0, 0.0, 0.0, 0.0]))
    instantane = types.SimpleNamespace(numero_pas=pas, environnement=ReglagesEnvironnement(), etats={"a": etat})
    exercice = types.SimpleNamespace(navires={}, monde=None)
    return publication_champs._navire(exercice, fournisseur, "a", instantane, False)["maree"]


@reel
@pytest.mark.parametrize("nom", POINTS)
def test_maree_du_navire_au_dessus_du_zh_du_lieu(monkeypatch, nom):
    zone, monde = _monde(RACINE)
    f = Fournisseur(monde, zone)
    x, y = geo_vers_monde(*POINTS[nom])
    zh = float(surface("ZH", np.array([x]), np.array([y]), MAREE)[0])
    for pas in (0, 11000, 22000, 33000):
        attendu = float(monde.niveau(float(pas), np.array([y]), np.array([x]))[0]) - zh
        assert _navire(monkeypatch, f, y, x, pas) == pytest.approx(attendu, abs=0.006)


@reel
def test_ecart_zh_chiffres():
    zone, monde = _monde(RACINE)
    f = Fournisseur(monde, zone)
    for nom, ecart in (("Brighton", 1.36), ("Dunkerque", 1.58), ("Le Havre", 0.0)):
        x, y = geo_vers_monde(*POINTS[nom])
        assert float(np.ravel(publication_champs._ecart_zh(f, np.array([y]), np.array([x])))[0]) == pytest.approx(ecart, abs=0.02)


@reel
def test_carte_et_navire_et_courbe_de_port_concordent(monkeypatch):
    """Courbe de port (niveau − ZH du port, comme `_marees_monde`) = marée du navire = couche de la carte au même point."""
    zone, monde = _monde(RACINE)
    f = Fournisseur(monde, zone)
    x, y = geo_vers_monde(*POINTS["Brighton"])
    zh_port = publication_champs._zh_ports(str(MAREE), ((x, y),), ZH_MONDE)[0]
    pas = 9000
    courbe = float(monde.niveau(float(pas), np.array([y]), np.array([x]))[0]) - zh_port
    assert _navire(monkeypatch, f, y, x, pas) == pytest.approx(courbe, abs=0.006)
    zone.n_min, zone.n_max, zone.e_min, zone.e_max = y, y + 100.0, x, x + 100.0
    exercice = types.SimpleNamespace(zone=zone, navires={}, monde=types.SimpleNamespace(environnement=f))
    monkeypatch.setattr(publication_champs, "_fournisseur", lambda e: f)
    instantane = types.SimpleNamespace(numero_pas=pas, heure=float(pas), environnement=ReglagesEnvironnement(), etats={})
    cm = publication_champs.message_champs(exercice, instantane)["maree"][0]
    assert cm / 100.0 == pytest.approx(courbe, abs=0.02)      # coin (y, x) de la grille


@reel
def test_sans_grille_zh_inchange(tmp_path, monkeypatch):
    _, monde = _monde(RACINE)
    zone = types.SimpleNamespace(cote_terre=None, paquet=None)        # zone d'essai : pas de dossier de marée
    f = Fournisseur(monde, zone)
    assert publication_champs._ecart_zh(f, np.array([1.0]), np.array([2.0])) == 0.0
    x, y = geo_vers_monde(*POINTS["Brighton"])
    attendu = round(float(monde.niveau(5.0, np.array([y]), np.array([x]))[0]) - ZH_MONDE, 2)
    assert _navire(monkeypatch, f, y, x, 5) == attendu

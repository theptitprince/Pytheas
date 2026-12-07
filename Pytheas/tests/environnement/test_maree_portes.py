# ETDEL © 2026 — tests de l'état des portes d'écluse de la marée du monde (portes_ouvertes)
"""Règle d'état (§ 5.8, décisions du 25/11/2026) sur un petit monde fabriqué : porte mer ouverte ou fermée de part et
d'autre de la cote (au niveau de la cote : fermée), porte entre deux plans tenus, porte vers un plan `maree`, plan en
plusieurs parties. Sur le fichier réel des plans d'eau (s'il est présent) : dix portes lues, un plan absent refusé,
niveaux identiques au bit près avec et sans clé `portes`."""

from __future__ import annotations

import json
import types
from pathlib import Path

import numpy as np
import pytest

from pytheas.commun.maree import ErreurMaree
from pytheas.serveur.environnement.champs import GeometrieZone
from pytheas.serveur.environnement.maree_monde import MareeMonde, PlanEau, Porte, _construire

PERIODE = 44700.0
CARRE = GeometrieZone(np.array([0.0, 0.0, 10.0, 10.0]), np.array([0.0, 10.0, 10.0, 0.0]))


def monde(plans, portes) -> MareeMonde:
    """Marée uniforme h = 2 cos(2π t / P) (un seul rang, grille 2 × 2), sans courant."""
    amplitudes = np.zeros((3, 1, 2, 2), dtype=complex)
    amplitudes[0] = 2.0
    return MareeMonde(95.0, 0.0, PERIODE, np.array([1]), 0.0, 0.0, 1000.0, amplitudes, 0.0,
                      plans=tuple(plans), portes=tuple(portes))


def ecluse(ident: str, cote: float) -> PlanEau:
    return PlanEau(CARRE, "ecluse", cote, (5.0, 5.0), ident)


def porte(ident: str, *entre: str) -> Porte:
    return Porte(ident, ident, ((0.0, 0.0), (1.0, 0.0)), entre)


def test_porte_mer_de_part_et_d_autre_de_la_cote():
    m = monde([ecluse("A", 1.5)], [porte("P", "A", "mer")])
    assert m.portes_ouvertes(0.0) == {"P": True}                 # h = 2 > 1,5
    assert m.portes_ouvertes(PERIODE / 4) == {"P": False}        # h ≈ 0
    t = PERIODE / 8
    cote = float(m._eau_libre(t, np.array([5.0]), np.array([5.0]))[0][0])
    assert monde([ecluse("A", cote)], [porte("P", "A", "mer")]).portes_ouvertes(t) == {"P": False}   # égalité : fermée
    assert monde([ecluse("A", np.nextafter(cote, -np.inf))], [porte("P", "A", "mer")]).portes_ouvertes(t) == {"P": True}


def test_porte_entre_deux_plans_tenus():
    m = monde([ecluse("A", 1.0), ecluse("B", 1.8)], [porte("P", "A", "B")])
    assert m.portes_ouvertes(0.0) == {"P": True}                 # 2 > 1 et 2 > 1,8
    assert m.portes_ouvertes(PERIODE * 0.04) == {"P": True}      # h ≈ 1,94 : au-dessus des deux cotes
    assert m.portes_ouvertes(PERIODE * 0.08) == {"P": False}     # h ≈ 1,75 : au-dessus de A, sous B : fermée


def test_porte_vers_plan_maree_ou_niveau_fixe():
    fixe = PlanEau(CARRE, "niveau_fixe", 9.0, id="F")
    m = monde([ecluse("A", 1.5), fixe], [porte("P", "A", "M"), porte("Q", "M", "mer"), porte("R", "F", "mer")])
    assert m.portes_ouvertes(0.0) == {"P": True, "Q": True, "R": True}
    assert m.portes_ouvertes(PERIODE / 4) == {"P": False, "Q": True, "R": True}     # seul un plan tenu impose


def test_plan_en_plusieurs_parties():
    m = monde([ecluse("A", 1.5), ecluse("A-1", 2.5), ecluse("AB", 9.0)], [porte("P", "A", "mer")])
    assert m.portes_ouvertes(0.0) == {"P": False}                # la partie A-1 compte, AB non


# --- fichier réel des plans d'eau (chantier maree_plans_eau, b01e796) ---------------------------------------------

MAREE = Path(__file__).resolve().parents[2] / "monde" / "manche" / "maree"   # monde du dépôt où le test tourne
PLANS = MAREE.parent / "plans_eau.json"
ZONE = types.SimpleNamespace(verticale={"zh": 0.0})
reel = pytest.mark.skipif(not PLANS.is_file() or not MAREE.is_dir(), reason=f"monde manche absent ({PLANS} ou {MAREE})")


def construire(chemin: Path, coefficient: float = 95.0) -> MareeMonde:
    return _construire(ZONE, 0.0, {"maree_coefficient": coefficient}, MAREE, chemin)


def ecrire(tmp_path: Path, doc: dict) -> Path:
    chemin = tmp_path / "plans_eau.json"
    chemin.write_text(json.dumps(doc), encoding="utf-8")
    return chemin


@reel
def test_niveaux_identiques_avec_et_sans_portes(tmp_path):
    doc = json.loads(PLANS.read_text(encoding="utf-8"))
    avec = construire(PLANS)
    sans = construire(ecrire(tmp_path, {k: v for k, v in doc.items() if k != "portes"}))
    assert len(avec.portes) == 10 and sans.portes == ()
    rng = np.random.default_rng(5)
    points = [np.array(p["contour"], dtype=float).reshape(-1, 2) for p in doc["plans"]]
    x = np.concatenate([q[:, 0].mean() + rng.uniform(-300, 300, 200) for q in points])
    y = np.concatenate([q[:, 1].mean() + rng.uniform(-300, 300, 200) for q in points])
    for t in np.arange(0.0, PERIODE, 3600.0):
        for a, b in zip(avec.evaluer(t, y, x), sans.evaluer(t, y, x)):
            assert np.array_equal(a, b)


@reel
def test_plan_absent_refuse(tmp_path):
    doc = json.loads(PLANS.read_text(encoding="utf-8"))
    doc["portes"][0]["entre"] = ["NUL-PLANS-0000", "mer"]
    with pytest.raises(ErreurMaree, match="NUL-PLANS-0000"):
        construire(ecrire(tmp_path, doc))


@reel
@pytest.mark.parametrize("coefficient", [45.0, 95.0])
def test_chaque_porte_s_ouvre_et_se_ferme(coefficient):
    m = construire(PLANS, coefficient)
    etats = [m.portes_ouvertes(t) for t in np.arange(0.0, m.periode, 300.0)]
    for p in m.portes:
        o = [e[p.id] for e in etats]
        assert any(o) and not all(o), p.id
    assert [e["HBF-PORTE-0001"] for e in etats] == [e["HBF-PORTE-0002"] for e in etats]


def _avec_mats(tmp_path, monkeypatch, mats):
    """Zone synthétique (scénarios simulés) : une porte mer / écluse portant `mats`."""
    from pytheas.serveur.environnement import maree_monde as mm
    amp = np.zeros((3, 1, 2, 2), dtype=np.complex64)
    monkeypatch.setattr(mm, "_scenarios", lambda d: {"coefficients": (45.0, 95.0), "amplitudes": (amp, amp),
                        "periode_s": PERIODE, "harmoniques": [1], "x0": 0.0, "y0": 0.0, "pas": 1000.0})
    doc = {"format": 1, "plans": [{"id": "P1", "regime": "maree", "contour": [[0, 0], [10, 0], [10, 10], [0, 10]]}],
           "portes": [{"id": "Q1", "entre": ["P1", "mer"], "segment": [[0, 0], [1, 0]], "mats": mats}]}
    return construire(ecrire(tmp_path, doc)).portes[0]


def test_mats_deux_ou_trois_nombres(tmp_path, monkeypatch):
    a = _avec_mats(tmp_path, monkeypatch, [[10.0, 20.0], [30.0, 40.0]])
    b = _avec_mats(tmp_path, monkeypatch, [[10.0, 20.0, 55.5], [30.0, 40.0, 60.0]])
    assert a.mats == b.mats == ((20.0, 10.0), (40.0, 30.0))


@pytest.mark.parametrize("mat", [[1.0], [1.0, 2.0, 3.0, 4.0]])
def test_mat_de_1_ou_4_nombres_refuse(tmp_path, monkeypatch, mat):
    with pytest.raises(ErreurMaree, match="illisible.*mât"):
        _avec_mats(tmp_path, monkeypatch, [mat])

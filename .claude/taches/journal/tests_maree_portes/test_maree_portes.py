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

MAREE = Path(r"D:\CLAUDE_CODE\_SIMU\chantiers\maree_plans_eau\maree")
ZONE = types.SimpleNamespace(verticale={"zh": 0.0})
reel = pytest.mark.skipif(not (MAREE / "plans_eau.json").is_file(), reason="dossier de marée avec portes absent")


def construire(chemin: Path, coefficient: float = 95.0) -> MareeMonde:
    return _construire(ZONE, 0.0, {"maree_coefficient": coefficient}, MAREE, chemin)


def ecrire(tmp_path: Path, doc: dict) -> Path:
    chemin = tmp_path / "plans_eau.json"
    chemin.write_text(json.dumps(doc), encoding="utf-8")
    return chemin


@reel
def test_niveaux_identiques_avec_et_sans_portes(tmp_path):
    doc = json.loads((MAREE / "plans_eau.json").read_text(encoding="utf-8"))
    avec = construire(MAREE / "plans_eau.json")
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
    doc = json.loads((MAREE / "plans_eau.json").read_text(encoding="utf-8"))
    doc["portes"][0]["entre"] = ["NUL-PLANS-0000", "mer"]
    with pytest.raises(ErreurMaree, match="NUL-PLANS-0000"):
        construire(ecrire(tmp_path, doc))


@reel
@pytest.mark.parametrize("coefficient", [45.0, 95.0])
def test_chaque_porte_s_ouvre_et_se_ferme(coefficient):
    m = construire(MAREE / "plans_eau.json", coefficient)
    etats = [m.portes_ouvertes(t) for t in np.arange(0.0, m.periode, 300.0)]
    for p in m.portes:
        o = [e[p.id] for e in etats]
        assert any(o) and not all(o), p.id
    assert [e["HBF-PORTE-0001"] for e in etats] == [e["HBF-PORTE-0002"] for e in etats]

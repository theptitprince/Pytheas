# ETDEL © 2026 — tests du compas magnétique : déviation à cinq coefficients, variation, refus d'une courbe trop forte
"""Compas magnétique (docs/20_instruments.md § 6.2) : cap compas = cap vrai − variation − déviation. La variation lue
dans `[magnetisme]` de zone.toml et corrigée selon l'année vaut pour la zone `essai` ; sans cette section, modèle WMM2025
(`tests/capteurs/test_variation_wmm.py`)."""

from __future__ import annotations

import math
import re
from datetime import datetime, timezone

import pytest

from pytheas.commun.bibliotheque import ErreurBibliotheque, chemin_navire, lire_navire
from pytheas.serveur.capteurs import annee_decimale, coefficients_deviation, declinaison_zone, mesurer

DEUX_PI = 2.0 * math.pi
# Courbe d'essai, en degrés comme dans [compas] de navire.toml (quelques degrés : compas compensé).
COMPAS = {"deviation_A": 0.5, "deviation_B": 2.0, "deviation_C": -1.5, "deviation_D": 0.5, "deviation_E": -0.3}


def deviation_6_2(zeta: float, coefficients) -> float:
    """§ 6.2 : δ(ζ) = A + B sin ζ + C cos ζ + D sin 2ζ + E cos 2ζ (écrite ici, sans le code essayé)."""
    a, b, c, d, e = coefficients
    return a + b * math.sin(zeta) + c * math.cos(zeta) + d * math.sin(2.0 * zeta) + e * math.cos(2.0 * zeta)


def ecart(a: float, b: float) -> float:
    return abs((a - b + math.pi) % DEUX_PI - math.pi)


def compas(verite, cap_vrai: float, variation: float, coefficients) -> dict:
    return mesurer(verite(cap_vrai=cap_vrai), ["magnetique"], variation, coefficients)["magnetique"]


def test_coefficients_en_degres_absents_nuls():
    """§ 6.2 : `[compas] deviation_A … deviation_E` de navire.toml, en degrés, absents : 0."""
    assert coefficients_deviation(COMPAS) == pytest.approx(tuple(math.radians(x) for x in (0.5, 2.0, -1.5, 0.5, -0.3)))
    assert coefficients_deviation({"deviation_B": 2.0}) == pytest.approx((0.0, math.radians(2.0), 0.0, 0.0, 0.0))
    assert coefficients_deviation({}) == (0.0,) * 5
    assert coefficients_deviation(None) == (0.0,) * 5


@pytest.mark.parametrize("cap_deg", range(0, 360, 30))
def test_cap_compas_resout_zeta_plus_deviation(verite, cap_deg):
    """§ 6.2 : ζ tel que ζ + δ(ζ) = ψ − variation ; mesure : cap compas dans [0, 2π[, déviation à ce cap, variation."""
    coefficients = coefficients_deviation(COMPAS)
    variation = math.radians(-1.7)
    m = compas(verite, math.radians(cap_deg), variation, coefficients)
    assert 0.0 <= m["cap"] < DEUX_PI
    assert ecart(m["cap"] + deviation_6_2(m["cap"], coefficients), math.radians(cap_deg) - variation) < 1e-9
    assert m["deviation"] == pytest.approx(deviation_6_2(m["cap"], coefficients))
    assert m["declinaison"] == variation


def test_sans_deviation_ni_variation_le_compas_lit_le_cap_vrai(verite):
    m = compas(verite, 1.0, 0.0, (0.0,) * 5)
    assert m == {"cap": pytest.approx(1.0), "deviation": 0.0, "declinaison": 0.0}


@pytest.mark.parametrize("variation_deg, deviation_deg", [(3.0, 0.0), (-3.0, 0.0), (0.0, 2.0), (0.0, -2.0), (3.0, 2.0)])
def test_erreur_est_le_compas_lit_moins(verite, variation_deg, deviation_deg):
    """§ 6.2 : cap compas = cap vrai − variation − déviation, variation et déviation > 0 vers l'Est (déviation
    constante : coefficient A seul)."""
    m = compas(verite, math.radians(100.0), math.radians(variation_deg), (math.radians(deviation_deg), 0.0, 0.0, 0.0, 0.0))
    assert math.degrees(m["cap"]) == pytest.approx(100.0 - variation_deg - deviation_deg)
    assert math.degrees(m["deviation"]) == pytest.approx(deviation_deg)


@pytest.mark.parametrize("coefficients", [(0.0, 0.51, 0.0, 0.0, 0.0), (0.0, 0.0, -0.51, 0.0, 0.0),
                                          (0.0, 0.0, 0.0, 0.26, 0.0), (0.0, 0.0, 0.0, 0.0, -0.26),
                                          (0.0, 0.2, -0.2, 0.03, 0.03)])
def test_courbe_trop_forte_refusee(verite, coefficients):
    """§ 6.2 : refusé si |B| + |C| + 2|D| + 2|E| > 0,5 (ce ne serait plus un compas en service)."""
    with pytest.raises(ValueError):
        compas(verite, 1.0, 0.0, coefficients)


@pytest.mark.parametrize("coefficients", [(0.0, 0.5, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0, -0.25, 0.0),
                                          (0.6, 0.0, 0.0, 0.0, 0.0), (0.0, 0.25, 0.25, 0.0, 0.0)])
def test_courbe_a_la_limite_acceptee_et_resolue(verite, coefficients):
    """§ 6.2 : jusqu'à |B| + |C| + 2|D| + 2|E| = 0,5 compris, le compas est en service (A n'y entre pas)."""
    m = compas(verite, 2.0, 0.0, coefficients)
    assert ecart(m["cap"] + deviation_6_2(m["cap"], coefficients), 2.0) < 1e-9


@pytest.mark.parametrize("b, c, refusee", [(20.0, 10.0, True), (2.0, 1.0, False)])
def test_compas_invalide_refuse_a_la_lecture_de_la_fiche(tmp_path, b, c, refusee):
    """§ 6.2 : un `[compas]` au-delà de 0,5 n'est pas un compas en service : la fiche est refusée à sa lecture, avant
    l'exercice (B = 20°, C = 10°, D = 0,5° du KVLCC2 : 0,54 rad)."""
    texte = chemin_navire("kvlcc2").read_text(encoding="utf-8")
    texte = re.sub(r"(?m)^deviation_B = .*$", f"deviation_B = {b}", texte, count=1)
    texte = re.sub(r"(?m)^deviation_C = .*$", f"deviation_C = {c}", texte, count=1)
    copie = tmp_path / "navire.toml"
    copie.write_text(texte, encoding="utf-8")
    if refusee:
        with pytest.raises(ErreurBibliotheque, match="compas"):
            lire_navire(copie)
    else:
        assert lire_navire(copie)["compas"]["deviation_B"] == b


def test_variation_de_la_zone_corrigee_selon_l_annee():
    """À faire 0.28.0 (état décrit) : variation lue dans `[magnetisme]` de zone.toml, corrigée selon l'année ; > 0 Est."""
    section = {"declinaison": -1.7, "annee": 2026.0, "variation_annuelle": 0.17}
    assert declinaison_zone(section, 2026.0) == pytest.approx(math.radians(-1.7))
    assert declinaison_zone(section, 2028.0) == pytest.approx(math.radians(-1.7 + 2 * 0.17))
    assert declinaison_zone({"declinaison": 2.5}, 2030.0) == pytest.approx(math.radians(2.5))
    assert declinaison_zone(None, 2026.0) == 0.0
    # À la date de la séance : le 2 juillet 2026 à midi UTC est le milieu de l'année (365 jours).
    assert annee_decimale(datetime(2026, 1, 1, tzinfo=timezone.utc)) == 2026.0
    assert annee_decimale(datetime(2026, 7, 2, 12, tzinfo=timezone.utc)) == pytest.approx(2026.5)
    assert annee_decimale(datetime(2026, 7, 2, 12)) == pytest.approx(2026.5)        # sans fuseau : UTC, pas l'heure du PC

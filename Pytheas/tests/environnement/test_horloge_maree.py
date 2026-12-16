# ETDEL © 2026 — tests de l'environnement : une seule horloge, instant de pleine mer fixé, lune calée sur la marée
"""Décisions d'ETDEL du 16/12/2026 (docs/50_postes.md § 10.2) : l'instructeur fixe l'instant d'une pleine mer (date et heure,
port de référence) et le coefficient ; la hauteur d'eau suit l'heure de l'exercice, changée à chaud comprise ; un scénario
antérieur garde sa marée ; la lune suit la marée."""

from __future__ import annotations

import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pytest

from pytheas.commun.lune import RETARDS_PM_H, position_lune_maree
from pytheas.commun.maree import ErreurMaree
from pytheas.commun.soleil import lire_date
from pytheas.serveur import salle
from pytheas.serveur.environnement.maree_monde import fournisseur_regle, reglage_instructeur, reglages_en_instant
from pytheas.serveur.publication import instantane_initial, message_lune
from pytheas.serveur.publication_champs import message_champs, message_marees

RACINE = Path(__file__).resolve().parents[2]
manche = pytest.mark.skipif(not (RACINE / "monde" / "manche").is_dir(), reason="monde manche absent de la copie")
DEBUT = lire_date(salle.DEBUT_DEFAUT)
PERIODE = 44700.0                        # s : maree/VE.json, periode_s
LAT_HAVRE, LON_HAVRE = 49.481667, 0.106167       # maree/ports.json


def _exercice(**cles):
    return salle.exercice_vide({**salle.preparation_vide("manche"), **cles})


def _port(exercice) -> dict:
    return message_champs(exercice, instantane_initial(exercice.monde))["ports"][0]


def _pleines_mers(exercice) -> list[float]:
    """Instants (s Unix) des pleines mers publiées au port de référence."""
    port = message_marees(exercice, instantane_initial(exercice.monde))["ports"][0]
    assert port["nom"] == "Le Havre"
    return [DEBUT.timestamp() + x["heure"] for x in port["extremes"] if x["pleine"]]


@manche
def test_par_defaut_pleine_mer_au_debut():
    exercice = _exercice()
    assert min(abs(t - DEBUT.timestamp()) for t in _pleines_mers(exercice)) <= 60.0
    assert _port(exercice)["hauteur"] == pytest.approx(7.94, abs=0.05)       # PM de vive-eau moyenne du modèle au Havre


@manche
@pytest.mark.parametrize("coefficient", [20, 45, 70, 95, 120])
def test_pleine_mer_a_l_instant_fixe(coefficient):
    exercice = _exercice()
    pm = DEBUT + timedelta(days=2, hours=5, minutes=17)
    neuf, reglages = reglage_instructeur(exercice.monde.environnement, coefficient, pm.isoformat())
    exercice.monde.environnement = neuf
    assert reglages == {"maree_coefficient": float(coefficient), "maree_pm": pm.isoformat()}
    ecarts = [(t - pm.timestamp() + PERIODE / 2) % PERIODE - PERIODE / 2 for t in _pleines_mers(exercice)]
    assert max(map(abs, ecarts)) <= 60.0                                     # à la minute, quel que soit le coefficient


@manche
def test_coefficient_change_le_marnage():
    hauteurs = {}
    for coefficient in (45, 95):
        exercice = _exercice()
        exercice.monde.environnement = reglage_instructeur(exercice.monde.environnement, coefficient, salle.DEBUT_DEFAUT)[0]
        port = message_marees(exercice, instantane_initial(exercice.monde))["ports"][0]
        h = [x["hauteur"] for x in port["extremes"]]
        hauteurs[coefficient] = max(h) - min(h)
    assert hauteurs[95] > hauteurs[45] + 2.0


@manche
def test_heure_changee_a_chaud_change_la_hauteur_comme_le_temps_ecoule():
    """+3 h à chaud, ou trois jours : la hauteur est celle de l'exercice qui aurait commencé à cette heure."""
    for decalage in (timedelta(hours=3), timedelta(days=3, hours=1)):
        a_chaud = _exercice()
        a_chaud.monde.regler_eclairage(decalage.total_seconds(), 5.0)
        attendu = _port(_exercice(debut=(DEBUT + decalage).isoformat()))
        assert _port(a_chaud) == attendu                                     # aussitôt, en pause aussi
        assert a_chaud.monde.environnement.decalage == 0.0                   # pas encore pris par la physique
        a_chaud.monde.avancer()
        assert a_chaud.monde.environnement.decalage == decalage.total_seconds()
        assert a_chaud.monde.journal_eclairage == [(0, decalage.total_seconds(), 5.0, True)]
        assert message_champs(a_chaud, instantane_initial(a_chaud.monde))["utc"] == (
            DEBUT + decalage).strftime("%Y-%m-%dT%H:%M:%SZ")


@manche
def test_maree_reglee_apres_l_heure_garde_l_heure():
    exercice = _exercice()
    exercice.monde.regler_eclairage(7200.0, 0.0)
    exercice.monde.avancer()
    exercice.monde.regler_maree(*reglage_instructeur(exercice.monde.environnement, 95, salle.DEBUT_DEFAUT))
    exercice.monde.avancer()
    assert exercice.monde.environnement.decalage == 7200.0


@manche
def test_session_anterieure_maree_insensible_a_l_heure_d_eclairage():
    exercice = _exercice()
    avant = exercice.monde.environnement
    exercice.monde.regler_eclairage(7200.0, 0.0, horloge=False)
    exercice.monde.avancer()
    assert exercice.monde.environnement is avant


@manche
@pytest.mark.parametrize("anciens", [{}, {"maree_pm_h": 3.0}, {"maree_coefficient": 60.0, "maree_port": "Dieppe", "maree_pm_h": -5.816666666666666}])
def test_scenario_anterieur_garde_sa_maree(anciens):
    """maree_pm_h (heures depuis le début, PM de Brest par défaut) converti en instant : même marée à la microseconde."""
    env = _exercice().monde.environnement
    ancien, neuf = fournisseur_regle(env, anciens), fournisseur_regle(env, reglages_en_instant(anciens, DEBUT))
    assert neuf.monde.origine == pytest.approx(ancien.monde.origine, abs=1e-5)
    assert neuf.monde.coefficient == ancien.monde.coefficient


@manche
def test_instant_illisible_refuse():
    with pytest.raises(ErreurMaree):
        reglage_instructeur(_exercice().monde.environnement, 95, "demain")


# --- Lune ------------------------------------------------------------------------------------------------------------
PM = datetime(2026, 12, 20, 14, 30, tzinfo=timezone.utc)


def _lune(date, coefficient=95.0, lat=LAT_HAVRE, lon=LON_HAVRE):
    return position_lune_maree(date, lat, lon, "Le Havre", LON_HAVRE, PM.timestamp(), PERIODE, coefficient)


def test_lune_au_meridien_au_retard_voulu():
    """Plein Sud, au plus haut, RETARDS_PM_H avant la pleine mer ; un tour par jour lunaire (deux marées)."""
    passage = PM - timedelta(hours=RETARDS_PM_H["Le Havre"])
    for tour in (0, 1, 5):
        t = passage + timedelta(seconds=2 * PERIODE * tour)
        assert _lune(t)["azimut"] == pytest.approx(math.pi, abs=1e-6)
        assert _lune(t)["hauteur"] > max(_lune(t + timedelta(minutes=m))["hauteur"] for m in (-20, 20))


def test_lune_se_leve_a_l_est_et_se_couche_a_l_ouest():
    passage = PM - timedelta(hours=RETARDS_PM_H["Le Havre"])
    pas = [passage + timedelta(minutes=m) for m in range(-745, 746)]
    h = [_lune(t)["hauteur"] for t in pas]
    lever = next(i for i in range(len(h) - 1) if h[i] < 0.0 <= h[i + 1])
    coucher = next(i for i in range(len(h) - 1) if h[i] >= 0.0 > h[i + 1])
    assert pas[lever] < passage < pas[coucher]
    assert math.radians(45) < _lune(pas[lever])["azimut"] < math.radians(135)
    assert math.radians(225) < _lune(pas[coucher])["azimut"] < math.radians(315)


@pytest.mark.parametrize("jours", [0, 3, 7, 11, 20])
def test_culmination_d_un_point_de_l_ecliptique(jours):
    """Hauteur au méridien = 90° − latitude + déclinaison du point de l'écliptique dont l'ascension droite est le temps
    sidéral du port (tan δ = tan ε · sin α), moins la parallaxe."""
    tours = round(jours * 86400.0 / (2 * PERIODE))
    t = PM - timedelta(hours=RETARDS_PM_H["Le Havre"]) + timedelta(seconds=2 * PERIODE * tours)
    jd = t.timestamp() / 86400.0 + 2440587.5
    alpha = math.radians((280.46061837 + 360.98564736629 * (jd - 2451545.0) + LON_HAVRE) % 360.0)
    delta = math.atan(math.tan(math.radians(23.4393)) * math.sin(alpha))
    h = math.radians(90.0 - LAT_HAVRE) + delta
    assert _lune(t)["hauteur"] == pytest.approx(h - math.radians(0.9508) * math.cos(h), abs=1e-4)


@pytest.mark.parametrize("heure", range(0, 24, 3))
@pytest.mark.parametrize("coefficient, voulu", [(95.0, 180.0), (45.0, 90.0)])
def test_phase_et_ecart_au_soleil(heure, coefficient, voulu):
    """Quelle que soit l'heure de PM : même ciel pour deux pleines mers successives, et lune à 90° au plus de la place que
    demande sa phase (écart au Soleil en heures de passage : le Soleil passe vers midi, la pleine lune vers minuit)."""
    pm = datetime(2026, 6, 21, heure, tzinfo=timezone.utc)
    lieu = (LAT_HAVRE, LON_HAVRE, "Le Havre", LON_HAVRE)
    une = position_lune_maree(pm, *lieu, pm.timestamp(), PERIODE, coefficient)
    autre = position_lune_maree(pm, *lieu, pm.timestamp() + PERIODE, PERIODE, coefficient)
    ecart = ((heure - RETARDS_PM_H["Le Havre"] - 12.0) / 24.0 * 360.0 - voulu) % 180.0
    if 5.0 < abs(ecart - 90.0):                                              # loin du partage : un seul choix possible
        assert autre["azimut"] == pytest.approx(une["azimut"], abs=1e-6)
    midi = datetime(2026, 6, 21, 12, tzinfo=timezone.utc)
    passage = max((midi + timedelta(minutes=10 * k) for k in range(-75, 75)), key=lambda t: position_lune_maree(
        t, *lieu, pm.timestamp(), PERIODE, coefficient)["hauteur"])
    elongation = (passage - midi).total_seconds() / 86400.0 * 360.0
    assert abs((elongation - voulu + 180.0) % 360.0 - 180.0) <= 96.0         # 90°, et la marge des pas de 10 min


def test_phase_d_apres_le_coefficient():
    assert (_lune(PM, 70.0)["fraction"], _lune(PM, 69.0)["fraction"]) == (1.0, 0.5)


@manche
@pytest.mark.parametrize("heures", [0, 3, 30])
def test_lune_publiee_au_meridien_avant_la_pleine_mer_reglee(heures):
    exercice = _exercice()
    pm = timedelta(hours=heures)
    exercice.monde.environnement = reglage_instructeur(exercice.monde.environnement, 95, (DEBUT + pm).isoformat())[0]
    plan = exercice.zone.plan                # lune publiée au centre de la zone, un peu à l'Est du port : passage plus tôt
    passage = pm.total_seconds() - 3600.0 * RETARDS_PM_H["Le Havre"] - (plan.lon0 - LON_HAVRE) / 360.0 * 2 * PERIODE
    azimut = message_lune(exercice, passage)["azimut"]
    assert math.sin(azimut) == pytest.approx(0.0, abs=2e-3)                  # au méridien, supérieur ou inférieur


def test_exemple_du_protocole():
    from pytheas.commun.protocole import lire_maree

    trame = json.loads((RACINE / "pytheas/commun/exemples_protocole/environnement_maree.json").read_text(encoding="utf-8"))
    assert lire_maree(json.loads(trame["trame"])) == {"coefficient": 95.0, "pm": "2026-06-21T10:30:00Z"}


@manche
def test_radar_a_la_meme_heure():
    """La marée du radar est lue au même instant que celle de la physique, heure changée à chaud comprise."""
    from pytheas.serveur.capteurs.radar.grille import monde_radar

    exercice = _exercice()
    exercice.monde.regler_eclairage(7200.0, 0.0)
    exercice.monde.avancer()
    environnement = exercice.monde.environnement
    modele, debut, dt = monde_radar(exercice.zone, environnement)["maree_monde"]
    assert modele is environnement.monde and debut + 500 * dt == pytest.approx(environnement.instant(500), abs=1e-6)

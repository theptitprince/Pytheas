# ETDEL © 2026 — tests des capteurs doublés : GPS 1 et 2, GYRO 1 et 2 (anciens noms, NMEA, AIS, anémomètre, pilote)
"""Deux GPS et deux gyros (docs/20_instruments.md § 6.5, § 6.6, § 6.9) : chacun en service ou non, la même mesure tant
que les capteurs sont parfaits ; sources GP0001/GP0002 et HE0001/HE0002, forme brute sans GP0002 ni HE0002 ; AIS et
anémomètre sur le premier en service ; pilote sur GYRO 1, GYRO 2 ou le magnétique ; anciens noms des scénarios et
configurations de cabine enregistrés lus."""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest

from pytheas.commun import nmea
from pytheas.commun.protocole import INSTRUMENTS, SOURCES_CAP, lire_instruments
from pytheas.serveur import pilote
from pytheas.serveur.capteurs import mesurer
from pytheas.serveur.pilote import Mesures, ParametresPilote

SANS_COMPAS = (0.0, (0.0,) * 5)
AUTRES = ("magnetique", "loch", "sondeur", "anemometre", "clinometre", "ais")
P200 = ParametresPilote(200.0, math.radians(35.0))     # navire d'essai du pilote (conditions d'essai)
U, CAP = 10.0, 1.0


def sources(phrases) -> set[str]:
    return {source for source, _ in phrases}


# --- Noms et anciens noms (contrat commun, point 1) -----------------------------------------------------------------
def test_noms_des_capteurs():
    assert INSTRUMENTS == ("gps1", "gps2", "gyro1", "gyro2", *AUTRES)
    assert SOURCES_CAP == ("gyro1", "gyro2", "magnetique")


@pytest.mark.parametrize("lus, attendus", [
    (["gps", "gyro", "loch"], ["gps1", "gps2", "gyro1", "gyro2", "loch"]),
    (["gps2", "gps"], ["gps2", "gps1"]),                       # doublon retiré, ordre gardé
    (["gyro1", "magnetique"], ["gyro1", "magnetique"]),        # nouveaux noms tels quels
    (["inconnu"], ["inconnu"]),                                # refusé ou écarté par l'appelant
    ([], [])])
def test_anciens_noms_lus(lus, attendus):
    assert lire_instruments(lus) == attendus


# --- Mesures : chaque capteur en service mesure, la même valeur jusqu'à J16 -----------------------------------------
def test_gps2_seul_en_service(verite):
    mesures = mesurer(verite(), ["gps2", "gyro1"], *SANS_COMPAS)
    assert "gps2" in mesures and "gps1" not in mesures and "gyro2" not in mesures
    assert mesures["gps2"] == mesurer(verite(), ["gps1"], *SANS_COMPAS)["gps1"]


def test_gps1_et_gps2_meme_mesure_gyro1_et_gyro2_aussi(verite):
    m = mesurer(verite(r=0.01, v=0.3), INSTRUMENTS, *SANS_COMPAS)
    assert m["gps1"] == m["gps2"] and m["gyro1"] == m["gyro2"]


def test_anemometre_sur_le_premier_gps_et_le_premier_gyro_en_service(verite):
    v = verite(u=6.0, v=0.3, vent_vitesse=12.0, vent_direction=1.0)
    attendu = mesurer(v, ("gps1", "gyro1", "anemometre"), *SANS_COMPAS)["anemometre"]
    assert attendu["vrai_vitesse"] is not None
    assert mesurer(v, ("gps2", "gyro2", "anemometre"), *SANS_COMPAS)["anemometre"] == attendu


# --- NMEA : sources, forme brute, lecture ---------------------------------------------------------------------------
def test_gps2_seul_emet_gp0002_pas_gp0001(verite):
    mesures = mesurer(verite(), ["gps2", "gyro2"], *SANS_COMPAS)
    phrases = nmea.phrases_a_emettre(mesures, -1, 0, 0.02)
    assert {"GP0002", "HE0002"} <= sources(phrases) and not {"GP0001", "HE0001"} & sources(phrases)
    datagrammes = b"".join(nmea.Emetteur450().datagrammes(phrases))
    assert b"s:GP0002" in datagrammes and b"s:GP0001" not in datagrammes
    lu = nmea.decoder(datagrammes)["mesures"]
    assert {"gps2", "gyro2"} <= set(lu) and not {"gps1", "gyro1"} & set(lu)
    assert lu["gps2"]["lat"] == pytest.approx(mesures["gps2"]["lat"], abs=1e-7)


def test_forme_brute_sans_gp0002_ni_he0002(verite):
    """§ 6.6 : la forme 0183 brute, sans source, ne porte que GPS 1 et GYRO 1 (comme le transducteur avant)."""
    phrases = nmea.toutes_les_phrases(mesurer(verite(), INSTRUMENTS, *SANS_COMPAS))
    assert {"GP0001", "GP0002", "HE0001", "HE0002"} <= sources(phrases)
    brut = nmea.datagramme_brut(phrases).decode("ascii")
    assert brut.count("$GPGGA") == 1 and brut.count("$HEHDT") == 1 and brut.count("$SDDPT") == 1
    assert set(nmea.decoder(brut.encode("ascii"))["mesures"]) >= {"gps1", "gyro1"}
    assert not {"gps2", "gyro2"} & set(nmea.decoder(brut.encode("ascii"))["mesures"])


def test_ais_sur_le_premier_gps_et_gyro_en_service(verite):
    seuls_2 = mesurer(verite(), ["gps2", "gyro2"], *SANS_COMPAS)
    message = nmea.lire_charge_ais(*nmea.charge_ais_position(227000001, 0, seuls_2))
    assert message["lat"] == pytest.approx(seuls_2["gps2"]["lat"], abs=1e-6)
    assert message["cap"] is not None
    assert nmea.charge_ais_position(227000001, 0, seuls_2) == nmea.charge_ais_position(
        227000001, 0, mesurer(verite(), ["gps1", "gyro1"], *SANS_COMPAS))


# --- Pilote sur GYRO 2 (contrat commun, point 5) ---------------------------------------------------------------------
def engager(source: str = "gyro1"):
    neuf = pilote.pilote_initial(P200)
    return pilote.regler(neuf, pilote.borner_reglage({"mode": "cap", "source": source}, P200),
                         Mesures(CAP, 0.0, U, 0.0))


def test_pilote_sur_gyro2():
    etat = engager("gyro2")
    assert (etat["source"], etat["mode"]) == ("gyro2", "cap")
    assert pilote.etat_public(etat)["source"] == "gyro2"


def test_pilote_gyro2_hors_service_refuse_puis_perdu():
    """GYRO 2 hors service : passage refusé (GYRO 1 gardé, sans alarme), mode cap sur lui refusé (alarme) ; perdu en
    mode cap : retour en manuel, alarme « source manquante » ; GYRO 1 reste une source présente."""
    etat = engager("gyro1")
    refuse = pilote.regler(etat, {"source": "gyro2"}, Mesures(CAP, 0.0, U, 0.0), ("gyro2",))
    assert (refuse["source"], refuse["mode"], "source_absente" in refuse) == ("gyro1", "cap", False)
    neuf = pilote.regler(pilote.pilote_initial(P200), {"source": "gyro2"}, Mesures(CAP, 0.0, U, 0.0))
    sans = pilote.regler(neuf, {"mode": "cap"}, Mesures(CAP, 0.0, U, 0.0), ("gyro2",))
    assert (sans["mode"], sans["source_absente"]) == ("manuel", True)
    perdu = pilote.surveiller_source(engager("gyro2"), ("gyro2",))
    assert (perdu["mode"], perdu["source_absente"]) == ("manuel", True)
    assert pilote.surveiller_source(engager("gyro1"), ("gyro2",)) == engager("gyro1")


# --- Trames d'exemple communes (pytheas/commun/exemples_nmea/, lues aussi par Phileas/reseau/nmea.gd) ----------------
EXEMPLES_NMEA = sorted((Path(nmea.__file__).parent / "exemples_nmea").glob("*.json"))
ANGLES = ("cap", "cog", "apparent_angle", "vrai_angle", "vrai_direction")


@pytest.mark.parametrize("fichier", EXEMPLES_NMEA, ids=lambda f: f.stem)
def test_trame_d_exemple_relue_a_ses_mesures(fichier):
    """Chaque trame relue donne ses mesures (clés : noms des instruments, gps2 et gyro2 par leur source), dans les
    tolérances écrites, et le compte de ses phrases valides et écartées."""
    attendu = json.loads(fichier.read_text(encoding="utf-8"))
    lecteur = nmea.LecteurNmea(attendu["cotes_safrans"])
    lecteur.recevoir(fichier.with_suffix(".txt").read_bytes())
    assert (lecteur.phrases_lues, lecteur.phrases_ecartees) == (attendu["phrases_valides"],
                                                                 attendu["phrases_ecartees"])
    assert set(lecteur.mesures) == set(attendu["mesures"])
    for instrument, valeurs in attendu["mesures"].items():
        for cle, valeur in valeurs.items():
            lu, tolerance = lecteur.mesures[instrument][cle], attendu["tolerances"][instrument][cle]
            if valeur is None or isinstance(valeur, list):
                assert lu == pytest.approx(valeur, abs=tolerance), (instrument, cle)
            else:
                ecart = abs(lu - valeur)
                if cle in ANGLES:
                    ecart = min(ecart, 2.0 * math.pi - ecart)        # 359,997° écrit 0.00
                assert ecart <= tolerance, (instrument, cle, lu, valeur)


# --- Scénario enregistré aux anciens noms (relecture de l'agent principal) -----------------------------------------
def test_scenario_aux_anciens_noms_lu_aux_quatre_capteurs(tmp_path):
    from pytheas.commun.bibliotheque import lire_scenario
    racine = Path(__file__).resolve().parents[2]
    texte = (racine / "pytheas/banc_essais/scenarios/essai_cote_d_opale_petits_fonds.toml").read_text(encoding="utf-8")
    chemin = tmp_path / "ancien.toml"
    chemin.write_text(texte.replace("[[navires]]\n", '[[navires]]\ninstruments = ["gps", "gyro", "loch"]\n', 1),
                      encoding="utf-8")
    assert lire_scenario(chemin)["navires"][0]["instruments"] == ["gps1", "gps2", "gyro1", "gyro2", "loch"]

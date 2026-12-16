# ETDEL © 2026 — tests du serveur : poste instructeur, retours de la séance d'essai du 14/12/2026
"""Décodage S-57 d'un bloc identique au décodage sous-champ par sous-champ ; aperçu de la préparation qui ne recalcule ni la
marée ni les obstacles inchangés ; pleine mer qui garde son heure UTC quand l'heure de début change ; seule la Manche
proposée au poste instructeur, la zone fictive `essai` restant servie quand elle est en préparation."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from pytheas.commun.zone import charger_zone
from pytheas.outils import iso8211
from pytheas.serveur.salle import (
    Salle, bibliotheque_publiee, bibliotheque_salle, exercice_vide, preparation_vide, zone_de_depart,
)

RACINE = Path(__file__).resolve().parents[2]
manche = pytest.mark.skipif(not (RACINE / "monde" / "manche").is_dir(), reason="monde manche absent de la copie")
LE_HAVRE = np.array([472167.3]), np.array([600958.1])            # (n, e), chenal du Havre


@pytest.mark.parametrize("formats, sous_champs, repetitif, octets", [
    ("(2b24)", ("YCOO", "XCOO"), True, bytes(range(1, 25))),                              # coordonnées
    ("(B(40),4b11)", ("NAME", "ORNT", "USAG", "TOPI", "MASK"), True, bytes(range(200, 218))),   # pointeurs
    ("(b11,b12,b14,b21,b22,b24)", tuple("ABCDEF"), False, bytes(range(240, 254))),
    ("(b12,A)", ("ATTL", "ATVL"), True, b"\x74\x00Le Havre\x1f\x85\x0012\x1f"),           # texte : pas d'un bloc
])
def test_decodage_d_un_bloc_identique(formats, sous_champs, repetitif, octets):
    champ = iso8211.DefinitionChamp("ESSA", "", sous_champs, formats, repetitif)
    attendu, position = [], 0
    while position < len(octets):
        ligne = {}
        for nom, code in zip(sous_champs, champ.codes):
            ligne[nom], position = iso8211.decoder_sous_champ(code, octets, position)
        attendu.append(ligne)
    assert champ.decoder(octets) == attendu and len(attendu) == (1 if not repetitif else len(attendu))


def test_champ_binaire_tronque_refuse():
    with pytest.raises(iso8211.ErreurISO8211):
        iso8211.DefinitionChamp("SG2D", "", ("YCOO", "XCOO"), "(2b24)", True).decoder(bytes(12))


def _niveau(environnement) -> float:
    return float(environnement.surelevation(0, *LE_HAVRE)[0])


@manche
def test_apercu_garde_maree_et_obstacles_inchanges():
    preparation = preparation_vide("manche")
    avant = exercice_vide(preparation).monde.environnement
    apres = exercice_vide(dict(preparation)).monde.environnement
    assert apres.monde is avant.monde and apres.obstacles is avant.obstacles
    reglee = exercice_vide({**preparation, "_maree_monde": {"maree_coefficient": 45.0}}).monde.environnement
    assert reglee.monde.coefficient == 45.0 and avant.monde.coefficient == 95.0
    assert reglee.obstacles is avant.obstacles


@manche
def test_heure_de_debut_change_le_niveau_pas_l_heure_de_pm():
    salle = Salle.en_preparation(preparation_vide("manche"))
    avant = salle.exercice.monde.environnement
    suivante = {**preparation_vide("manche"), "debut": "2026-06-21T13:00:00Z"}
    salle.garder_heure_pm(suivante)
    salle.preparer(suivante)
    apres = salle.exercice.monde.environnement
    marees = (apres.monde.origine - avant.monde.origine) / avant.monde.periode
    assert marees == pytest.approx(round(marees), abs=1e-6)                  # même PM, à un nombre entier de marées près
    # trois heures plus tard dans la même marée : le niveau qu'aurait eu le premier exercice à H+3
    attendu = float(avant.surelevation(int(3 * 3600 / avant.dt), *LE_HAVRE)[0])
    assert _niveau(apres) == pytest.approx(attendu, abs=1e-3) and abs(attendu - _niveau(avant)) > 1.0
    inchangee = dict(suivante)
    salle.garder_heure_pm(inchangee)
    assert inchangee == suivante                                             # même début : rien ne bouge


@manche
def test_seule_la_manche_proposee_a_l_instructeur():
    assert zone_de_depart() == "manche"
    bibliotheque = bibliotheque_salle()
    assert {"essai", "manche"} <= {z["nom"] for z in bibliotheque["zones"]}
    assert "essai" not in {z["nom"] for z in bibliotheque_publiee(bibliotheque, "manche")["zones"]}
    assert "essai" in {z["nom"] for z in bibliotheque_publiee(bibliotheque, "essai")["zones"]}
    assert charger_zone("essai").synthetique                                 # toujours servie au banc d'essais


def test_scenarios_d_une_zone_fictive_masques():
    bibliotheque = {"zones": [{"nom": "essai"}, {"nom": "manche"}], "navires": [], "_fictives": {"essai"},
                    "scenarios": [{"nom": "a"}, {"nom": "b"}, {"nom": "c"}], "_lieux": {"a": "essai", "b": "manche", "c": None}}
    publiee = bibliotheque_publiee(bibliotheque, "manche")
    assert publiee == {"zones": [{"nom": "manche"}], "navires": [], "scenarios": [{"nom": "b"}, {"nom": "c"}]}

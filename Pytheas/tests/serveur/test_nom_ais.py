# ETDEL © 2026 — tests du serveur : nom de navire propre à l'exercice, émis à l'AIS
"""ETDEL, 16/12/2026 (docs/50_postes.md § 10.2) : l'instructeur nomme les navires de l'exercice ; ce nom est dans la
préparation et le scénario, il sort au message AIS 5 et partout où le navire porte son nom ; vide : celui du modèle."""

from __future__ import annotations

import copy

import pytest

from pytheas.commun.nmea import _texte, charge_ais_5, texte_ais
from pytheas.serveur import salle
from pytheas.serveur.flux import _charge_statique
from pytheas.serveur.commandes import message_navires
from pytheas.serveur.scenario.exercice import charger_exercice, preparer_pnj

SCENARIO = """
[identite]
nom = "Noms"
format = 1
[simulation]
zone = "essai"
graine = 1
acceleration = 1.0
pause = false
[environnement]
vent_noeuds = 0.0
vent_direction_deg = 0.0
courant_noeuds = 0.0
courant_direction_deg = 0.0
[[navires]]
nom = "un"
modele = "ferry_eflexer"
joue = true
lat = 46.0224801
lon = -5.9483417
cap_vrai_deg = 90.0
vitesse_noeuds = 0.0
regime = "autopropulsion"
{nom_ais}
[[navires]]
nom = "deux"
modele = "ferry_eflexer"
joue = false
lat = 46.0404801
lon = -5.9483417
cap_vrai_deg = 90.0
vitesse_noeuds = 0.0
regime = "autopropulsion"
"""


def _scenario(tmp_path, nom_ais=""):
    chemin = tmp_path / "noms.toml"
    chemin.write_text(SCENARIO.format(nom_ais=nom_ais), encoding="utf-8")
    return chemin


def _nom_emis(navire, nom) -> str:
    """Nom lu dans le message 5 émis, comme un récepteur AIS (bits 112 à 231, ITU-R M.1371)."""
    charge, _ = _charge_statique(navire, nom)
    bits = "".join(format((ord(c) - 48) - (8 if ord(c) - 48 > 40 else 0), "06b") for c in charge)
    return _texte(bits, 112, 20)


def test_nom_de_l_exercice_emis_a_l_ais(tmp_path):
    exercice = charger_exercice(_scenario(tmp_path, 'nom_ais = "Côte de Nacre"'), apercu=True)
    un, deux = exercice.navires["un"], exercice.navires["deux"]
    assert _nom_emis(un, "un") == "COTE DE NACRE"
    defaut = str((deux.donnees.get("apparence") or {}).get("nom") or deux.donnees["identite"]["nom"])
    assert _nom_emis(deux, "deux") == texte_ais(defaut) != "COTE DE NACRE"     # le voisin du même modèle garde le sien
    publies = {n["nom"]: n for n in message_navires(exercice)["navires"]}
    assert (publies["un"]["nom_ais"], publies["un"]["titre"]) == ("COTE DE NACRE", "Côte de Nacre")
    assert publies["deux"]["nom_ais"] == texte_ais(defaut)


def test_scenario_sans_le_champ_inchange(tmp_path):
    exercice = charger_exercice(_scenario(tmp_path), apercu=True)
    assert _nom_emis(exercice.navires["un"], "un") == _nom_emis(exercice.navires["deux"], "deux")
    assert "nom_ais" not in salle.scenario_toml(salle.preparation_depuis_scenario(_scenario(tmp_path)))["navires"][0]


def test_garde_dans_la_preparation_et_le_scenario(tmp_path):
    preparation = salle.preparation_depuis_scenario(_scenario(tmp_path, 'nom_ais = "Côte de Nacre"'))
    assert [n["nom_ais"] for n in preparation["navires"]] == ["Côte de Nacre", ""]
    assert salle.scenario_toml(preparation)["navires"][0]["nom_ais"] == "Côte de Nacre"


def test_navire_de_trafic_ajoute_en_direct(tmp_path):
    exercice = charger_exercice(_scenario(tmp_path), apercu=True)
    n, e = (float(x) for x in exercice.monde.etats["deux"].eta[:2])
    depot, navire = preparer_pnj(exercice, {"nom": "trois", "modele": "ferry_eflexer", "n": n + 2000.0, "e": e, "cap": 0.0,
                                            "vitesse": 0.0, "livree": "", "route": None, "statut": "", "nom_ais": "Étoile"})
    assert _nom_emis(navire, "trois") == "ETOILE" and depot.description["navire"]["nom_ais"] == "Étoile"     # rejeu


@pytest.mark.parametrize("saisi, emis", [
    ("Côte d'Opale", "COTE D'OPALE"), ("Cœur de Lion", "COEUR DE LION"), ("Navire n° 12", "NAVIRE N  12"),
    ("Un nom de plus de vingt caractères", "UN NOM DE PLUS DE VI")])
def test_jeu_de_caracteres_de_l_ais(saisi, emis):
    assert texte_ais(saisi) == emis
    charge, _ = charge_ais_5(1, saisi, "", 0, 0, 0, 0, 0, 0, "")
    bits = "".join(format((ord(c) - 48) - (8 if ord(c) - 48 > 40 else 0), "06b") for c in charge)
    assert _texte(bits, 112, 20) == emis                                       # ce que le poste montre est ce qui sort


def test_par_le_reseau(salle_preparation):
    _, instructeur = salle_preparation
    preparation = copy.deepcopy(instructeur.salle["preparation"])
    preparation["navires"][0]["nom_ais"] = "Essai AIS"
    assert instructeur.envoyer("preparation", preparation=preparation)["type"] == "accuse"
    assert instructeur.salle["preparation"]["navires"][0]["nom_ais"] == "Essai AIS"
    assert instructeur.navires["navires"][0]["nom_ais"] == "ESSAI AIS"

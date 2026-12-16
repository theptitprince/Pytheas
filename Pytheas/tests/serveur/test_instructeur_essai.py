# ETDEL © 2026 — tests du serveur : poste instructeur, retours de la séance d'essai du 14/12/2026
"""Décodage S-57 d'un bloc identique au décodage sous-champ par sous-champ ; aperçu de la préparation qui ne recalcule ni la
marée ni les obstacles inchangés ; zones du poste instructeur lues dans les dossiers, la Manche ouverte d'office."""

from __future__ import annotations

from pathlib import Path

import pytest

from pytheas.commun import chemins
from pytheas.outils import iso8211
from pytheas.serveur import salle
from pytheas.serveur.salle import bibliotheque_salle, exercice_vide, preparation_vide, zone_de_depart

RACINE = Path(__file__).resolve().parents[2]
manche = pytest.mark.skipif(not (RACINE / "monde" / "manche").is_dir(), reason="monde manche absent de la copie")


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
    assert champ.decoder(octets) == attendu


def test_champ_binaire_tronque_refuse():
    with pytest.raises(iso8211.ErreurISO8211):
        iso8211.DefinitionChamp("SG2D", "", ("YCOO", "XCOO"), "(2b24)", True).decoder(bytes(12))


@manche
def test_apercu_garde_maree_et_obstacles_inchanges():
    preparation = preparation_vide("manche")
    avant = exercice_vide(preparation).monde.environnement
    apres = exercice_vide(dict(preparation)).monde.environnement
    assert apres.monde is avant.monde and apres.obstacles is avant.obstacles
    reglee = exercice_vide({**preparation, "_maree_monde": {"maree_coefficient": 45.0}}).monde.environnement
    assert reglee.monde.coefficient == 45.0 and avant.monde.coefficient == 95.0
    assert reglee.obstacles is avant.obstacles


def test_zones_lues_dans_les_dossiers(tmp_path, monkeypatch):
    """Un dossier ajouté ou supprimé change la liste sans relancer : elle est relue au disque à chaque demande."""
    (tmp_path / "manche").mkdir()
    (tmp_path / "manche" / "monde.json").write_text('{"nom": "Manche"}', encoding="utf-8")
    (tmp_path / "essai").mkdir()
    (tmp_path / "essai" / "zone.toml").write_text('[identite]\nnom = "Essai"\n', encoding="utf-8")
    monkeypatch.setattr(chemins, "RACINE_ZONES", tmp_path)
    assert [z["nom"] for z in bibliotheque_salle()["zones"]] == ["essai", "manche"]
    assert zone_de_depart() == salle.ZONE_PREFEREE == "manche"
    (tmp_path / "essai" / "zone.toml").unlink()
    assert [z["nom"] for z in bibliotheque_salle()["zones"]] == ["manche"]

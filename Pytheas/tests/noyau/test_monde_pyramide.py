# ETDEL © 2026 — essais du monde en pyramide de tuiles chargé par le serveur (zone.py, bibliotheque.py ; 0.29.0)
"""Monde synthétique (dossier temporaire) : index au format 2, fonds par la tuile la plus fine, hors du monde = cote la
plus profonde du niveau 9, `dans_emprise` = `present`. Monde réel `manche` (dossier
`monde\\manche` de la bibliothèque) : fonds, faces de quai et « à terre » de l'ancien découpage par zones,
dans ses contours. Les essais du monde réel sont sautés s'il manque."""

import json
import math
from pathlib import Path

import numpy as np
import pytest

from pytheas.commun import chemins
from pytheas.commun.bathymetrie import BathymetrieGrille, BathymetrieNiveaux
from pytheas.commun.bibliotheque import ErreurBibliotheque, chemin_zone, lire_json_monde
from pytheas.commun.geo import PROJ_LAMBERT_MANCHE
from pytheas.commun.protocole import ROLE_FICHIER_PLANS_EAU, encoder_ligne
from pytheas.commun.zone import Terre, charger_zone

ZH, PM95 = -4.79, 3.15
MANCHE = chemins.RACINE_ZONES / "manche"


def _ecrire_tuile(racine: Path, z: int, x: int, y: int, x0: float, y0: float, pas: float, altitudes: np.ndarray):
    dossier = racine / "tuiles" / str(z) / str(x) / str(y)
    dossier.mkdir(parents=True)
    altitudes.astype("<f4").tofile(dossier / "altitude.bin")
    (dossier / "altitude.json").write_text(json.dumps({
        "format": 1, "fichier": "altitude.bin", "type": "float32", "boutisme": "petit", "colonnes": altitudes.shape[1],
        "lignes": altitudes.shape[0], "pas_m": pas, "origine": {"x": x0, "y": y0}, "calage": "centre_de_maille",
        "ordre_lignes": "sud_vers_nord", "unite": "m", "reference": "niveau moyen"}), encoding="utf-8")
    return {"z": z, "x": x, "y": y, "coins": [[x0, y0]] * 4, "fichiers": ["altitude.bin", "altitude.json"],
            "source": ["base"]}


@pytest.fixture
def monde_synthetique(tmp_path):
    """Niveau 9 (pas 200 m, 10 × 10 mailles, −20 à −35 m au NM) et une tuile de 15 (pas 5 m) au milieu."""
    racine = tmp_path / "synth"
    racine.mkdir()
    grossier = -20.0 - np.arange(100, dtype=float).reshape(10, 10) * 0.15
    fin = np.full((40, 40), -12.0)
    tuiles = [_ecrire_tuile(racine, 9, 1, 1, 600000.0, 470000.0, 200.0, grossier),
              _ecrire_tuile(racine, 15, 2, 2, 600800.0, 470800.0, 5.0, fin)]
    (racine / "tuiles" / "index.json").write_text(json.dumps({"format": 2, "tuiles": tuiles, "placements": {}}),
                                                  encoding="utf-8")
    (racine / "monde.json").write_text(json.dumps({
        "format": 1, "zone": "synth", "nom": "Synthétique", "version": "0",
        "projection": {"nom": "Lambert Manche", "proj": PROJ_LAMBERT_MANCHE},
        "emprise": {"x_min": 600000, "x_max": 602000, "y_min": 470000, "y_max": 472000},
        "niveaux": {"reference": "niveau moyen", "zh": ZH, "pm95": PM95}, "tuiles": {"index": "tuiles/index.json"}}),
        encoding="utf-8")
    for nom in ("balisage.json", "obstacles.json"):
        (racine / nom).write_text(json.dumps({"format": 1, "objets": {}}), encoding="utf-8")
    (racine / "banque").mkdir()
    (racine / "banque" / "catalogue.json").write_text(json.dumps({"format": 1, "modeles": {}}), encoding="utf-8")
    return racine


def test_index_format_2(monde_synthetique):
    index = monde_synthetique / "tuiles" / "index.json"
    assert lire_json_monde(index, {"tuiles": ()}, formats=(2,))["format"] == 2
    with pytest.raises(ErreurBibliotheque, match="format 2 non pris en charge"):
        lire_json_monde(index, {"tuiles": ()})


def test_monde_synthetique(monde_synthetique):
    zone = charger_zone(monde_synthetique / "monde.json")
    fonds = zone.bathymetrie
    assert isinstance(fonds, BathymetrieNiveaux) and fonds.pas == 5.0
    # dans la tuile de 15 : 12 m sous le NM ; au 9 seul : maille (2, 2) ; hors du monde : la plus profonde du 9
    assert fonds.cote(470900.0, 600900.0) == pytest.approx(np.float32(ZH) + np.float32(12.0))
    assert fonds.cote(470500.0, 600500.0) == pytest.approx(np.float32(ZH) - np.float32(-20.0 - 22 * 0.15), abs=1e-5)
    hors = float(np.float32(ZH) - np.float32(-20.0 - 99 * 0.15))
    assert fonds.cote_hors_monde == hors and fonds.cote(480000.0, 610000.0) == hors
    assert zone.dans_emprise(470500.0, 600500.0) and not zone.dans_emprise(480000.0, 610000.0)
    assert not zone.dans_emprise(470050.0, 600050.0)      # dans le rectangle, hors des nœuds du 9 : hors du monde
    assert not zone.a_terre(480000.0, 610000.0)
    assert float(zone.hauteurs_eau(480000.0, 610000.0)) == pytest.approx(hors)
    employes = {f for f in zone.paquet["secondaires"]}
    assert "tuiles/15/2/2/altitude.json" in employes and "tuiles/9/1/1/altitude.bin" in employes
    assert zone.message_zone()["bathymetrie"]["grille"]["pas"] == 40.0     # 5 m doublé jusqu'à 4 000 cotes


reel = pytest.mark.skipif(not (MANCHE / "tuiles" / "index.json").is_file() or chemin_zone("manche").parent != MANCHE,
                          reason="monde manche absent")


@reel
def test_hors_du_monde():
    manche = charger_zone("manche")
    fonds = manche.bathymetrie
    n, e = 400000.0, 700000.0
    assert not fonds.present(n, e) and not manche.dans_emprise(n, e) and not manche.a_terre(n, e)
    assert fonds.cote(n, e) == fonds.cote_hors_monde == float(np.nanmax(fonds.niveaux[-1].grille.blocs))
    assert fonds.niveaux[-1].z == 9


SCENARIOS = ("manche_cote_d_opale_maquette", "port_2000_cote_d_opale_maquette", "port_2000_cote_d_opale_eure")


@reel
@pytest.mark.parametrize("nom", SCENARIOS)
def test_depart_des_scenarios_en_eau_sans_contact(nom):
    """Zone `manche`, coque du Côte d'Opale au départ : en eau, hors de toute face, défense, bouée et obstacle du monde,
    et marée du coefficient 95 à la PM du Havre (≈ 7,9 m au-dessus du ZH)."""
    from datetime import datetime, timezone
    from pytheas.commun.bibliotheque import lire_navire, lire_scenario
    from pytheas.commun.geo import convergence, geo_vers_monde
    from pytheas.serveur.environnement.maree_monde import maree_monde
    from pytheas.serveur.physique import contact as C

    scenario = lire_scenario(Path(__file__).resolve().parents[2] / "pytheas" / "banc_essais" / "scenarios" / f"{nom}.toml")
    assert scenario["simulation"]["zone"] == "manche"
    zone = charger_zone("manche")
    debut = datetime(2026, 11, 23, tzinfo=timezone.utc).timestamp()
    maree = maree_monde(zone, debut, scenario["environnement"])
    navire = scenario["navires"][0]
    fiche = lire_navire(navire["modele"])
    x, y = (float(v) for v in geo_vers_monde(navire["lat"], navire["lon"]))
    contour = C.points_plan(C.contour_coque(fiche), y, x,
                            math.radians(navire["cap_vrai_deg"] - float(convergence(x, y))))
    assert zone.dans_emprise(y, x) and not zone.a_terre(y, x)
    assert float(maree.niveau(debut, y, x)) - ZH == pytest.approx(7.9, abs=0.1)
    cotes = zone.bathymetrie.cotes(np.array([p[0] for p in contour]), np.array([p[1] for p in contour]))
    assert float(cotes.min()) + float(maree.niveau(debut, y, x)) - ZH - float(fiche["dimensions"]["d"]) > 0.0
    assert not any(zone.a_terre(*p) for p in contour)
    for o in C.obstacles_zone(zone, journal=lambda *_: None):
        if o.genre == C.BOUEE:
            assert C.distance_point_polygone(o.a, contour) > o.rayon, o.nom
        else:
            assert C.penetration(contour, o)[0] == 0.0, o.nom
    for ob in zone.obstacles_monde:
        assert C.distance_point_polygone((ob["y"], ob["x"]), contour) > float(ob.get("rayon", 0) or 0), ob["id"]


def test_grilles_de_l_index_seulement(monde_synthetique):
    """Une tuile hors de l'index n'est pas lue ; une grille listée et absente refuse la zone (monde à relivrer)."""
    _ecrire_tuile(monde_synthetique, 15, 3, 3, 600400.0, 470400.0, 5.0, np.full((40, 40), -30.0))     # hors index
    zone = charger_zone(monde_synthetique / "monde.json")
    assert zone.bathymetrie.cote(470500.0, 600500.0) == pytest.approx(np.float32(ZH) - np.float32(-20.0 - 22 * 0.15),
                                                                     abs=1e-5)
    assert all(not c.startswith("tuiles/15/3/3/") for c in zone.paquet["secondaires"])
    (monde_synthetique / "tuiles" / "15" / "2" / "2" / "altitude.json").unlink()
    (monde_synthetique / "monde.json").write_text((monde_synthetique / "monde.json").read_text(encoding="utf-8") + " ",
                                                  encoding="utf-8")      # monde relivré : relu
    with pytest.raises(ErreurBibliotheque, match="à relivrer"):
        charger_zone(monde_synthetique / "monde.json")


def test_manifeste_controle_une_fois(monde_synthetique):
    """Le manifeste est lu à chaque chargement (pas gardé d'un monde à l'autre) ; un fichier qu'il liste doit être là,
    à sa taille."""
    manifeste = monde_synthetique / "manifeste.json"
    balisage = monde_synthetique / "balisage.json"
    taille = balisage.stat().st_size
    manifeste.write_text(json.dumps({"format": 1, "zone": "synth", "version": "1", "fichiers": {
        "balisage.json": {"taille": taille, "sha256": "a" * 64}}}), encoding="utf-8")
    zone = charger_zone(monde_synthetique / "monde.json")
    assert [f["sha256"] for f in zone.paquet["fichiers"] if f["chemin"] == "balisage.json"] == ["a" * 64]
    manifeste.write_text(json.dumps({"format": 1, "zone": "synth", "version": "2", "fichiers": {
        "balisage.json": {"taille": taille + 1, "sha256": "b" * 64}}}), encoding="utf-8")
    (monde_synthetique / "monde.json").write_text((monde_synthetique / "monde.json").read_text(encoding="utf-8") + " ",
                                                  encoding="utf-8")      # monde relivré : relu
    with pytest.raises(ErreurBibliotheque, match="à relivrer"):
        charger_zone(monde_synthetique / "monde.json")


def test_plans_eau_publie(monde_synthetique):
    """0.29.0 : plans_eau.json publié aux postes (rôle « plans_eau », géométrie des portes de la vue 3D) quand le monde
    en livre un, sans entrer deux fois dans l'empreinte ; aucune entrée sans lui."""
    zone = charger_zone(monde_synthetique / "monde.json")
    assert all(f["chemin"] != "plans_eau.json" for f in zone.paquet["fichiers"])
    sans = zone.paquet["empreinte"]
    (monde_synthetique / "plans_eau.json").write_text(json.dumps({"format": 1, "plans": [], "portes": []}),
                                                      encoding="utf-8")
    (monde_synthetique / "monde.json").write_text((monde_synthetique / "monde.json").read_text(encoding="utf-8") + " ",
                                                  encoding="utf-8")      # monde relivré : relu
    zone = charger_zone(monde_synthetique / "monde.json")
    publie = [f for f in zone.paquet["fichiers"] if f["chemin"] == "plans_eau.json"]
    assert len(publie) == 1 and publie[0]["role"] == ROLE_FICHIER_PLANS_EAU
    assert zone.paquet["empreinte"] != sans
    assert any(f["chemin"] == "plans_eau.json" for f in zone.message_zone()["paquet"]["fichiers"])
    encoder_ligne(zone.message_zone())

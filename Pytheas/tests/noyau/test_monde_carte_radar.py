# ETDEL © 2026 — tests : carte S-57 et radar d'une zone livrée par le projet Monde (étapes E1 et E3)
"""Zone du monde (`monde\\<zone>\\` avec `ecdis/ENC_ROOT`) : une carte `carte_s57` publiée par cellule, au SHA-256 des fichiers ;
rendus refaits seulement quand la cellule ou le code change ; grille radar : terre là où −cote − marée > 0, bâti
sur les emprises des BUISGL ; terres vides (à terre : la grille) ; ouvrages : les seules faces de quai des cellules."""

from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import numpy as np
import pytest

from pytheas.commun.geo import PlanMonde
from pytheas.commun.zone import charger_zone
from pytheas.outils import rendu_s57
from pytheas.serveur.capteurs.radar.grille import CLASSE_BATI, CLASSE_EAU, CLASSE_TERRE, construire_grille, monde_radar

RACINE = Path(__file__).resolve().parents[2]
MAREE = 4.79      # m au-dessus du ZH : marée des scénarios de la maquette


def _zone(nom: str):
    if not (RACINE / "monde" / nom / "ecdis" / "ENC_ROOT").is_dir():
        pytest.skip(f"zone {nom} sans cellules dans monde\\")
    return charger_zone(nom)


def _sha(chemin: Path) -> str:
    return hashlib.sha256(chemin.read_bytes()).hexdigest()


@pytest.mark.parametrize("nom", ["manche"])
def test_deux_cartes_s57_publiees(nom):
    zone = _zone(nom)
    cartes = [f for f in zone.paquet["fichiers"] if f["role"] == "carte_s57"]
    assert len(cartes) == len(list((zone.paquet["dossier"] / "ecdis" / "ENC_ROOT").glob("*.000")))   # une par cellule
    for carte in cartes:
        fichier = zone.paquet["dossier"] / carte["chemin"]
        assert carte["sha256"] == _sha(fichier) and carte["taille"] == fichier.stat().st_size
        rendu = json.loads(fichier.read_text(encoding="utf-8"))
        cellule = zone.paquet["dossier"] / "ecdis" / "ENC_ROOT" / rendu["source"]["fichier"]
        assert rendu["source"]["sha256"] == _sha(cellule)
    assert zone.terres == () and {o.genre for o in zone.ouvrages} == {
        "quai", "appontement", "passerelle", "mur", "ponton", "duc_d_albe"}      # à terre : grille ; ouvrages de contact
    assert "batiments" not in json.dumps(zone.message_zone().get("decor", {})) or \
        zone.message_zone()["decor"]["batiments"] == []       # le bâti reste au serveur


def test_zone_sans_cellules_sans_carte():
    if not (RACINE / "monde" / "essai_monde" / "monde.json").is_file():
        pytest.skip("zone essai_monde absente")
    zone = charger_zone("essai_monde")
    assert not [f for f in zone.paquet["fichiers"] if f["role"] == "carte_s57"] and zone.decor is None


def test_rendus_refaits_seulement_si_perimes(tmp_path):
    source = RACINE / "monde" / "manche" / "ecdis" / "ENC_ROOT" / "XX4LHAPP.000"
    if not source.is_file():
        pytest.skip("cellule XX4LHAPP absente")
    (tmp_path / "ecdis" / "ENC_ROOT").mkdir(parents=True)
    shutil.copy(source, tmp_path / "ecdis" / "ENC_ROOT")
    emprise = {"n_min": 470000.0, "n_max": 473000.0, "e_min": 600000.0, "e_max": 606000.0}
    journal = []
    premiers = rendu_s57.rendre_monde(tmp_path, PlanMonde(), "t", emprise, journal.append)
    assert len(premiers) == 1 and len(journal) == 1
    assert rendu_s57.rendre_monde(tmp_path, PlanMonde(), "t", emprise, journal.append) == premiers
    assert len(journal) == 1                                   # à jour : rien de refait
    cles = tmp_path / rendu_s57.FICHIER_CLES
    cles.write_text(cles.read_text(encoding="utf-8").replace(rendu_s57.empreinte_code(), "autre"), encoding="utf-8")
    assert rendu_s57.rendre_monde(tmp_path, PlanMonde(), "t", emprise, journal.append) == premiers
    assert len(journal) == 2                                   # autre code : refait, même rendu
    (tmp_path / "ecdis" / "ENC_ROOT" / "XX4LHAPP.000").unlink()
    assert rendu_s57.rendre_monde(tmp_path, PlanMonde(), "t", emprise, journal.append) == []
    assert not list((tmp_path / "carte" / "rendu_s57").glob("*.json"))    # rendu d'une cellule retirée effacé


def _centres(grille):
    ni, nj = grille.classe.shape
    n = grille.n0 + (np.arange(ni) + 0.5) * grille.pas
    e = grille.e0 + (np.arange(nj) + 0.5) * grille.pas
    return np.meshgrid(n, e, indexing="ij")


@pytest.mark.parametrize("nom", ["manche"])
def test_terre_du_radar_selon_la_grille_des_fonds(nom):
    zone = _zone(nom).avec_maree(MAREE)
    monde = {**monde_radar(zone), "batiments": [], "amers": []}
    grille = construire_grille(monde)
    n, e = _centres(grille)
    hors_eau = -zone.bathymetrie.cotes(n, e) - MAREE
    assert np.mean(grille.classe == CLASSE_TERRE) == np.mean(hors_eau > 0.0) > 0.1
    assert np.array_equal(grille.classe == CLASSE_TERRE, hors_eau > 0.0)
    terre = hors_eau > 0.0
    assert np.allclose(grille.hauteur[terre].astype(float), hors_eau[terre], atol=0.06, rtol=1e-3)   # float16


@pytest.mark.parametrize("nom", ["manche"])
def test_bati_du_radar_sur_les_emprises_des_buisgl(nom):
    zone = _zone(nom).avec_maree(MAREE)
    buisgl = [b for b in zone.decor["batiments"] if b["genre"] == "BUISGL"]
    monde = {**monde_radar(zone), "relief": None, "amers": [],
             "batiments": [(np.asarray(b["points"], float), b["base"] + b["hauteur"]) for b in buisgl]}
    grille = construire_grille(monde)
    surface, petits = 0.0, 0
    for b in buisgl:
        p = np.asarray(b["points"], float)
        aire = 0.5 * abs(np.dot(p[:, 0], np.roll(p[:, 1], -1)) - np.dot(p[:, 1], np.roll(p[:, 0], -1)))
        surface += aire
        petits += aire < grille.pas ** 2          # plus petit qu'une case : une case de son centroïde, au plus
    cases = np.count_nonzero(grille.classe == CLASSE_BATI) * grille.pas ** 2
    assert 0.85 < cases / surface and cases < 1.1 * surface + petits * grille.pas ** 2                          # cases de 5 m sur des emprises qui se touchent
    assert np.all(grille.classe[grille.classe != CLASSE_BATI] == CLASSE_EAU)
    # sommet : HEIGHT + PM95 au-dessus du niveau moyen, compté ici au-dessus du ZH puis de l'eau
    assert grille.hauteur.max() == pytest.approx(max(b["hauteur"] for b in buisgl) - MAREE, abs=0.2)

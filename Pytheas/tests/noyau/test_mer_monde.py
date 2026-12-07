# ETDEL © 2026 — essais de la mer d'un monde en pyramide (pytheas.commun.mer, 0.29.0)
"""Terre par maximum (jetée de 10 m sur un niveau de 5 m), niveau le plus fin prioritaire, hors du monde, cote quantifiée,
cache refait quand la version change, production identique au bit."""

import json
import zlib
from types import SimpleNamespace

import numpy as np

from pytheas.commun.bathymetrie import TAILLE_BLOC, _Blocs, _Mosaique
from pytheas.commun.mer import CELLULES, INDEX_MER, TAILLE, mer_monde

COTE_TERRE = -7.94
X0, Y0 = 40 * TAILLE, 40 * TAILLE      # coin d'une pièce


def _niveau(z, valeurs, x0, y0, pas):
    lignes, colonnes = valeurs.shape
    bl, bc = -(-lignes // TAILLE_BLOC), -(-colonnes // TAILLE_BLOC)
    plein = np.full((bl * TAILLE_BLOC, bc * TAILLE_BLOC), np.nan, np.float32)
    plein[:lignes, :colonnes] = valeurs
    blocs = [np.full((TAILLE_BLOC, TAILLE_BLOC), np.nan, np.float32)]
    table = np.zeros((bl, bc), np.int64)
    for i in range(bl):
        for j in range(bc):
            table[i, j] = len(blocs)
            blocs.append(plein[i * TAILLE_BLOC:(i + 1) * TAILLE_BLOC, j * TAILLE_BLOC:(j + 1) * TAILLE_BLOC])
    return _Mosaique(z, _Blocs((lignes, colonnes), table, np.stack(blocs)), y0 + pas / 2, x0 + pas / 2, pas)


def _fonds():
    fin = np.full((128, 128), 10.0, np.float32)          # 640 m × 640 m d'eau de 10 m au pas de 5 m
    fin[:, 60:62] = -12.0                                # jetée de 10 m de large, Sud-Nord
    grossier = np.full((32, 32), 20.0, np.float32)       # 6,4 km au pas de 200 m : eau de 20 m…
    grossier[:4, :4] = -12.0                             # … et terre sous le niveau fin (qui l'emporte)
    return SimpleNamespace(niveaux=(_niveau(15, fin, X0, Y0, 5.0), _niveau(9, grossier, X0, Y0, 200.0)),
                           cote_terre=COTE_TERRE)


def _codes(dossier, index):
    piece = next(p for p in index["pieces"] if (p["x"], p["y"]) == (X0, Y0))
    return np.frombuffer(zlib.decompress((dossier / piece["chemin"]).read_bytes()), np.uint8).reshape(CELLULES, CELLULES)


def test_jetee_fine_terre_eau_fine_prioritaire_hors_monde(tmp_path):
    entree, pieces = mer_monde(tmp_path, _fonds(), "v1")
    index = json.loads((tmp_path / INDEX_MER).read_bytes())
    assert index["cote_origine"] == -8.0 and len(pieces) == 1
    codes = _codes(tmp_path, index)
    assert np.all(codes[:25, 12] == 0)                   # jetée (300 à 310 m) : maille 12 (300 à 325 m), terre
    assert np.all(codes[:25, 11] != 0) and np.all(codes[:25, 13] != 0)
    assert codes[5, 5] == 1 + round((10.0 + 8.0) / 0.5)  # niveau fin en eau sur la terre du grossier
    assert codes[100, 100] == 1 + round((20.0 + 8.0) / 0.5)
    assert np.all(codes[300:, :] == 255)                 # au-delà de 6,4 km : hors du monde


def test_cache_et_bit_a_bit(tmp_path):
    a, pa = mer_monde(tmp_path / "a", _fonds(), "v1")
    b, pb = mer_monde(tmp_path / "b", _fonds(), "v1")
    assert a == b and pa == pb
    fichier = tmp_path / "a" / next(iter(pa))
    fichier.write_bytes(b"x")
    assert mer_monde(tmp_path / "a", _fonds(), "v1") == (a, pa)    # pièce abîmée : refaite
    index = tmp_path / "a" / INDEX_MER
    index.write_text(index.read_text(encoding="utf-8").replace('"v1"', '"v0"'), encoding="utf-8")
    assert mer_monde(tmp_path / "a", _fonds(), "v1") == (a, pa)    # autre version : refaite

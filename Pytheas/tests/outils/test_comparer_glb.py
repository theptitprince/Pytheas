# ETDEL © 2026 — test du comparateur de .glb
import json
import struct

from .comparer_glb import comparer


def _glb(chemin, y=1.0, generator="Pytheas 0.29.0"):
    j = json.dumps({"asset": {"version": "2.0", "generator": generator},
                    "nodes": [{"name": "feu_cote_babord", "translation": [0.0, y, 0.0]}, {"name": "autre"}]}).encode()
    j += b" " * (-len(j) % 4)
    b = b"\0\0\0\0"
    chemin.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(b)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(b), b"BIN\0") + b)
    return chemin


def test_identiques_et_noeud_deplace(tmp_path):
    a, b = _glb(tmp_path / "a.glb"), _glb(tmp_path / "b.glb", generator="Pytheas 0.27.0")
    r = comparer(a, b)
    assert r["binaire_identique"] and not r["noeuds"] and not r["autres"]     # seule la chaîne generator change
    r = comparer(a, _glb(tmp_path / "c.glb", y=2.0))
    assert r["noeuds"] == [("feu_cote_babord", [0.0, 1.0, 0.0], [0.0, 2.0, 0.0])]

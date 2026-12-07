# ETDEL © 2026 — outil de test : comparaison de deux .glb (chunk binaire et nœuds), un SHA-256 différent ne prouvant rien (chaîne generator)
"""python -m tests.outils.comparer_glb a.glb b.glb  (depuis la racine du dépôt)."""
from __future__ import annotations

import json
import struct
import sys
from pathlib import Path


def lire(chemin) -> tuple[dict, bytes]:
    b = Path(chemin).read_bytes()
    n = struct.unpack_from("<I", b, 12)[0]
    return json.loads(b[20:20 + n]), b[20 + n + 8:]


def comparer(a, b) -> dict:
    """binaire_identique, generator (a, b), noeuds : [(nom, translation a, translation b)] des nœuds qui diffèrent, autres : clés JSON différentes."""
    (ja, ba), (jb, bb) = lire(a), lire(b)
    na, nb = ja.get("nodes", []), jb.get("nodes", [])
    return {"binaire_identique": ba == bb,
            "generator": (ja["asset"].get("generator"), jb["asset"].get("generator")),
            "noeuds": [(x.get("name"), x.get("translation"), y.get("translation")) for x, y in zip(na, nb) if x != y],
            "nombre_noeuds": (len(na), len(nb)),
            "autres": sorted(k for k in set(ja) | set(jb) if k not in ("asset", "nodes") and ja.get(k) != jb.get(k))}


if __name__ == "__main__":
    r = comparer(sys.argv[1], sys.argv[2])
    print("binaire identique :", r["binaire_identique"], "| generator :", *r["generator"])
    for nom, x, y in r["noeuds"]:
        print(" nœud", nom, x, "->", y)
    if r["nombre_noeuds"][0] != r["nombre_noeuds"][1]:
        print(" nombre de nœuds", *r["nombre_noeuds"])
    if r["autres"]:
        print(" clés différentes :", *r["autres"])

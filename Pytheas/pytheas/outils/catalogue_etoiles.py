# ETDEL © 2026 — catalogue des étoiles visibles à l'œil nu pour la vue 3D, tiré de la base HYG
"""Convertit la base HYG v4.4 (hyg_v44.csv.gz, CC BY-SA 4.0) en `Phileas/poste/vue3d/etoiles.json`.

    python -m pytheas.outils.catalogue_etoiles <hyg_v44.csv.gz> [--sortie FICHIER]

Étoiles jusqu'à MAGNITUDE_MAX (limite usuelle de l'œil nu), de la plus brillante à la plus faible ; par étoile :
ascension droite et déclinaison J2000 (degrés), magnitude visuelle, indice de couleur B − V (0 s'il manque).
Source téléchargée : `_SAUVEGARDE_SOURCES_SIMU/sources_monde/telechargements/hyg_etoiles`, jeu `hyg_etoiles` du registre.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
from pathlib import Path

MAGNITUDE_MAX = 6.0
SORTIE = Path(__file__).resolve().parents[3] / "Phileas" / "poste" / "vue3d" / "etoiles.json"
MENTION = ("HYG Database v4.4, David Nash (astronexus), https://codeberg.org/astronexus/hyg, CC BY-SA 4.0 "
           "(https://creativecommons.org/licenses/by-sa/4.0/) ; modifié : étoiles jusqu'à la magnitude 6, quatre "
           "colonnes ; ce fichier reste sous CC BY-SA 4.0")


def convertir(source: Path) -> list[list[float]]:
    """[ascension droite (°), déclinaison (°), magnitude, B − V] des étoiles gardées, par magnitude croissante."""
    with gzip.open(source, "rt", encoding="utf-8", newline="") as flux:
        etoiles = [[round(float(e["ra"]) * 15.0, 4), round(float(e["dec"]), 4), float(e["mag"]), float(e["ci"] or 0.0)]
                   for e in csv.DictReader(flux) if e["proper"] != "Sol" and float(e["mag"]) <= MAGNITUDE_MAX]
    return sorted(etoiles, key=lambda e: (e[2], e[0], e[1]))


def main() -> None:
    analyseur = argparse.ArgumentParser(description="catalogue des étoiles de la vue 3D")
    analyseur.add_argument("source", type=Path)
    analyseur.add_argument("--sortie", type=Path, default=SORTIE)
    options = analyseur.parse_args()
    etoiles = convertir(options.source)
    lignes = ",\n".join(json.dumps(e, separators=(",", ":")) for e in etoiles)
    texte = (f'{{"source": {json.dumps(MENTION, ensure_ascii=False)},\n'
             f'"colonnes": ["ad_deg", "dec_deg", "magnitude", "b_v"],\n"etoiles": [\n{lignes}\n]}}\n')
    options.sortie.write_text(texte, encoding="utf-8", newline="\n")
    print(f"{len(etoiles)} étoiles écrites dans {options.sortie}")


if __name__ == "__main__":
    main()

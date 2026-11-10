# ETDEL © 2026 — téléchargement des deux journées Copernicus Marine des scénarios de marée VE et ME
"""Deux journées du produit NWSHELF_ANALYSISFORECAST_PHY_004_013, pour les scénarios de marée (docs/30_monde.md, § 7.7.3).

Le téléchargement demande un compte Copernicus Marine (gratuit) : ETDEL se connecte lui-même, une fois, puis lance l'outil.

    uvx --python 3.13 copernicusmarine==2.5.1 login
    python -m outils.monde_socle.maree_telecharger

La boîte à outils de Copernicus Marine tourne à part, sous Python 3.13, par uvx : elle ne s'installe pas dans
l'environnement de Monde (ni PyYAML ni dask n'ont de roue pour Python 3.15). Journées : maree/journees.toml.
Sortie : sources\\telechargements\\copernicus_maree\\<régime>_hauteur.nc et <régime>_courant.nc, à inscrire au
registre des sources (jeu copernicus_maree, fichiers copernicus_maree/*.nc), puis python -m outils.monde_socle.registre.
"""

import subprocess
import tomllib
from datetime import timedelta

from outils.chemins import CONFIG, RACINE, SOURCES

BOITE_A_OUTILS = ("uvx", "--python", "3.13", "copernicusmarine==2.5.1")
PRODUIT = "NWSHELF_ANALYSISFORECAST_PHY_004_013"
# Jeux au quart d'heure, valeurs instantanées, grille de 1/33° en longitude sur 1/74° en latitude (manuel du produit,
# issue 3.0, novembre 2025, § 2.a et § 2.c ; catalogue public lu le 2026-11-10). Le courant est celui de surface.
JEUX = {
    "hauteur": ("cmems_mod_nws_phy-ssh_anfc_1.5km-2D_PT15M-i", ("zos",)),       # m au-dessus du géoïde
    "courant": ("cmems_mod_nws_phy-cur_anfc_1.5km-2D_PT15M-i", ("uo", "vo")),  # m/s vers l'Est et vers le Nord
}
PAS_TEMPS = 900.0               # s, pas des jeux
PERIODE = 12 * 3600 + 25 * 60   # s, cycle de 12 h 25 (§ 7.7.1)
DUREE = 2 * PERIODE             # deux cycles : les deux marées du jour, pour séparer l'inégalité diurne à l'ajustement
DOSSIER = SOURCES / "telechargements" / "copernicus_maree"
FICHE = RACINE / "maree" / "journees.toml"


def commandes():
    """(fichier de sortie, commande) de chaque extraction : deux régimes, hauteur et courant, emprise de la région."""
    e = tomllib.loads((CONFIG / "region_manche.toml").read_text(encoding="utf-8"))["emprise"]
    journees = tomllib.loads(FICHE.read_text(encoding="utf-8"))
    for regime in ("VE", "ME"):
        debut = journees[regime]["debut"]
        for nom, (jeu, variables) in JEUX.items():
            sortie = f"{regime}_{nom}.nc"
            yield sortie, [
                *BOITE_A_OUTILS, "subset", "--dataset-id", jeu, *(a for v in variables for a in ("--variable", v)),
                "--minimum-longitude", str(e["ouest"]), "--maximum-longitude", str(e["est"]),
                "--minimum-latitude", str(e["sud"]), "--maximum-latitude", str(e["nord"]),
                "--start-datetime", f"{debut:%Y-%m-%dT%H:%M:%S}",
                "--end-datetime", f"{debut + timedelta(seconds=DUREE):%Y-%m-%dT%H:%M:%S}",
                "--output-directory", str(DOSSIER), "--output-filename", sortie,
                "--overwrite", "--netcdf-compression-level", "1",
            ]


def main() -> None:
    DOSSIER.mkdir(parents=True, exist_ok=True)
    for sortie, commande in commandes():
        subprocess.run(commande, check=True)
        print(f"{sortie} : {(DOSSIER / sortie).stat().st_size / 1e6:.1f} Mo")
    print(f"journées dans {DOSSIER} ; à inscrire au registre des sources, puis : python -m outils.monde_socle.maree_ajuster")


if __name__ == "__main__":
    main()

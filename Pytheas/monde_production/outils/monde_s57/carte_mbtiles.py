# ETDEL © 2026 — carte marine du SHOM recalée sur le monde, d'après une carte en MBTiles de la collection d'ETDEL
"""Là où le service de cartes n'a pas de plan (Antifer : aucune dalle au niveau 10, carte trouée sur la digue aux
niveaux 9 et 8, relevé du 15/11/2026), la carte vient de la collection d'ETDEL (sources/etdel/cartes_shom, décision
d'ETDEL du 15/11/2026) : sous l'eau et sur l'estran la carte prime (docs/30_monde.md, § 7.4.2). Entrée :
sources/<dossier>/source.toml (mbtiles, niveau, pas, boite en Lambert Manche). Sortie : sources/<dossier>/carte.tif,
au format de carte_shom.py (trois canaux et un canal de validité, Lambert Manche). Rien n'est versionné ni diffusé.

    python -m outils.monde_s57.carte_mbtiles <dossier sous sources/>
"""

import io
import math
import sqlite3
import sys
import tomllib

import numpy as np
import rasterio
import rasterio.transform
import rasterio.warp
from PIL import Image

from outils.chemins import SOURCES
from outils.monde_s57 import gabarit

DEMI_TOUR = math.pi * 6378137.0   # m : demi-circonférence de la sphère de la projection des dalles (EPSG:3857)
COTE = 256                        # pixels : côté d'une dalle


def main() -> None:
    dossier = SOURCES / sys.argv[1]
    source = tomllib.loads((dossier / "source.toml").read_text(encoding="utf-8"))
    pas, niveau, boite = source["pas"], source["niveau"], source["boite"]
    pas_dalle = 2 * DEMI_TOUR / 2 ** niveau
    ouest, sud, est, nord = rasterio.warp.transform_bounds(gabarit.scr(), "EPSG:3857", *boite)
    i0, i1 = (int((x + DEMI_TOUR) // pas_dalle) for x in (ouest, est))
    j0, j1 = (int((DEMI_TOUR - y) // pas_dalle) for y in (nord, sud))   # rangées comptées depuis le Nord
    mosaique = np.zeros((4, (j1 - j0 + 1) * COTE, (i1 - i0 + 1) * COTE), "uint8")
    base = sqlite3.connect(f"file:{SOURCES / source['mbtiles']}?mode=ro", uri=True)
    for i in range(i0, i1 + 1):
        for j in range(j0, j1 + 1):   # MBTiles compte ses rangées depuis le Sud
            dalle = base.execute("select tile_data from tiles where zoom_level=? and tile_column=? and tile_row=?",
                                 (niveau, i, 2 ** niveau - 1 - j)).fetchone()
            assert dalle, f"{source['mbtiles']} : dalle {niveau}/{i}/{j} absente, la carte ne couvre pas la boîte"
            lignes, colonnes = slice((j - j0) * COTE, (j - j0 + 1) * COTE), slice((i - i0) * COTE, (i - i0 + 1) * COTE)
            mosaique[:3, lignes, colonnes] = np.asarray(Image.open(io.BytesIO(dalle[0])).convert("RGB")).transpose(2, 0, 1)
            mosaique[3, lignes, colonnes] = 255
    depart = rasterio.transform.from_origin(i0 * pas_dalle - DEMI_TOUR, DEMI_TOUR - j0 * pas_dalle,
                                            pas_dalle / COTE, pas_dalle / COTE)
    forme = (round((boite[3] - boite[1]) / pas), round((boite[2] - boite[0]) / pas))
    cible = rasterio.transform.from_origin(boite[0], boite[3], pas, pas)
    carte = np.zeros((4, *forme), "uint8")
    rasterio.warp.reproject(mosaique, carte, src_transform=depart, src_crs="EPSG:3857", dst_transform=cible,
                            dst_crs=gabarit.scr(), resampling=rasterio.warp.Resampling.bilinear)
    assert (carte[3] == 255).mean() > 0.99, "moins de 99 % de la boîte couverte"
    with rasterio.open(dossier / "carte.tif", "w", driver="GTiff", height=forme[0], width=forme[1], count=4,
                       dtype="uint8", crs=gabarit.scr(), transform=cible, compress="deflate") as f:
        f.write(carte)
    print(f"{dossier / 'carte.tif'} : {forme[1]} x {forme[0]} pixels de {pas:g} m, niveau {niveau} "
          f"({pas_dalle / COTE * math.cos(math.radians(source['latitude'])):.2f} m par pixel au sol), "
          f"{(i1 - i0 + 1) * (j1 - j0 + 1)} dalles")


if __name__ == "__main__":
    main()

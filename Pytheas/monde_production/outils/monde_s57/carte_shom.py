# ETDEL © 2026 — carte marine du SHOM recalée sur le monde : assemblage des vues du navigateur en Lambert Manche
"""Assemble les vues de la carte marine du SHOM prises dans le navigateur (service RasterMarine d'Esri France, qui ne
sert pas ses dalles hors de sa page) en une image recalée sur le monde : sous l'eau et sur l'estran la carte prime
(docs/30_monde.md, § 7.4.2). Entrée : sources/<dossier>/source.toml, une table [[vues]] par capture (fichier, emprise
de la carte affichée telle que la page la donne, en Lambert-93, rectangle de la carte dans la capture). Sortie :
sources/<dossier>/carte.tif, trois canaux et un canal de validité, en Lambert Manche, au pas des vues. Rien n'est
versionné ni diffusé (§ 7.4.3).

    python -m outils.monde_s57.carte_shom <dossier sous sources/>
"""

import sys
import tomllib

import numpy as np
import rasterio
import rasterio.transform
import rasterio.warp

from outils.chemins import SOURCES
from outils.monde_s57 import gabarit

# Habillage de la page par-dessus la carte, en pixels de la carte (lignes, colonnes) : boutons de zoom en haut à
# gauche, mention et logo en bas à droite ; ces coins viennent de la vue voisine.
HABILLAGE = ((slice(0, 95), slice(0, 62)), (slice(605, None), slice(560, None)))


def main() -> None:
    dossier = SOURCES / sys.argv[1]
    source = tomllib.loads((dossier / "source.toml").read_text(encoding="utf-8"))
    pas, (x0, y0, x1, y1) = source["pas"], source["boite"]   # boîte en Lambert Manche
    forme = (round((y1 - y0) / pas), round((x1 - x0) / pas))
    cible = rasterio.transform.from_origin(x0, y1, pas, pas)
    carte = np.zeros((4, *forme), "uint8")
    for vue in source["vues"]:
        with rasterio.open(dossier / vue["fichier"]) as f:
            image = f.read()
        gauche, haut, largeur, hauteur = vue["rect"]
        image = image[:3, haut:haut + hauteur, gauche:gauche + largeur]
        valide = np.full(image.shape[1:], 255, "uint8")
        for coin in HABILLAGE:
            valide[coin] = 0
        ouest, sud, est, nord = vue["emprise"]
        depart = rasterio.transform.from_bounds(ouest, sud, est, nord, largeur, hauteur)
        posee = np.zeros((4, *forme), "uint8")
        rasterio.warp.reproject(np.concatenate([image, valide[None]]), posee, src_transform=depart,
                                src_crs=source["scr"], dst_transform=cible, dst_crs=gabarit.scr(),
                                resampling=rasterio.warp.Resampling.bilinear)
        libre = (carte[3] < 255) & (posee[3] == 255)   # bord d'une vue rééchantillonné : écarté
        carte[:, libre] = posee[:, libre]
    assert (carte[3] == 255).mean() > 0.5, "vues : moins de la moitié de la boîte couverte"
    with rasterio.open(dossier / "carte.tif", "w", driver="GTiff", height=forme[0], width=forme[1], count=4,
                       dtype="uint8", crs=gabarit.scr(), transform=cible, compress="deflate") as f:
        f.write(carte)
    print(f"{dossier / 'carte.tif'} : {forme[1]} x {forme[0]} pixels de {pas:g} m, "
          f"{100.0 * (carte[3] == 255).mean():.1f} % de la boîte couverte par {len(source['vues'])} vues")


if __name__ == "__main__":
    main()

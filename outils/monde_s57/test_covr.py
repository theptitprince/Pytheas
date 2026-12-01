# ETDEL © 2026 — test du bord commun de deux fenêtres au seuil d'arrondi (python -m outils.monde_s57.test_covr)
import numpy as np
import shapely

from outils.monde_s57 import exporteur
from outils.monde_socle.base_terre import fenetre_lambert

# Bords d'une paire réelle (base_douvres | base_opale, méridien 1,40625° E, 12 km) : la longitude de la droite du
# Lambert Manche entre deux sommets au centimètre est à 0,5 unité (1e-7°) près d'un seuil d'arrondi, et le coin Sud
# diffère d'une unité de latitude d'une fenêtre à l'autre.
OUEST = dict(ouest=0.703125, est=1.40625, nord=51.1793430)
EST = dict(ouest=1.40625, est=2.109375, nord=51.1793430)


def anneau(fenetre: dict) -> shapely.Polygon:
    """Zone à données d'une cellule, relue des arêtes de sa topologie (positions S-57 entières, longitude puis latitude)."""
    contour, _ = fenetre_lambert(fenetre)
    zone = shapely.Polygon(contour)
    objet = {"classe": "M_COVR", "prim": 3, "geometrie": zone, "attributs": {"CATCOV": "1"}}
    sol = {"classe": "DEPARE", "prim": 3, "geometrie": zone, "attributs": {}}    # le groupe 1 couvre la zone
    _, noeuds, aretes = exporteur.topologie([objet, sol])
    points = []
    for _, rcid, sens, *_ in objet["fspt"]:
        debut, fin, milieu = aretes[rcid - 1]
        suite = np.vstack([noeuds[debut - 1][None], milieu, noeuds[fin - 1][None]])
        points += (suite if sens == 1 else suite[::-1])[:-1].tolist()
    return shapely.Polygon([(lon, lat) for lat, lon in points])


def test_bord_commun_sans_recouvrement_ni_trou():
    for sud_ouest, sud_est in ((50.7364552, 50.7364551), (50.7364551, 50.7364552)):
        a, b = anneau(dict(OUEST, sud=sud_ouest)), anneau(dict(EST, sud=sud_est))
        assert shapely.intersection(a, b).area == 0.0, "recouvrement"
        union = shapely.union(a, b)
        assert union.geom_type == "Polygon" and not union.interiors, "trou"


if __name__ == "__main__":
    test_bord_commun_sans_recouvrement_ni_trou()
    print("bord commun : 1 essai passé")

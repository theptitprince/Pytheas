# ETDEL © 2026 — test du bord commun de deux fenêtres au seuil d'arrondi (python -m outils.monde_s57.test_covr)
import tempfile
from pathlib import Path

import numpy as np
import shapely

from outils.monde_s57 import exporteur
from outils.monde_socle.base_terre import fenetre_lambert

# Bords d'une paire réelle (base_douvres | base_opale, méridien 1,40625° E, 12 km) : la longitude de la droite du
# Lambert Manche entre deux sommets au centimètre est à 0,5 unité (1e-7°) près d'un seuil d'arrondi, et le coin Sud
# diffère d'une unité de latitude d'une fenêtre à l'autre.
OUEST = dict(ouest=0.703125, est=1.40625, nord=51.1793430)
EST = dict(ouest=1.40625, est=2.109375, nord=51.1793430)


def anneau(fenetre: dict, voisine: dict, sans_voisine: bool = False) -> shapely.Polygon:
    """Zone à données d'une cellule, relue des arêtes de sa topologie (positions S-57 entières, longitude puis latitude)."""
    contour, _ = fenetre_lambert(fenetre)
    zone = shapely.Polygon(contour)
    objet = {"classe": "M_COVR", "prim": 3, "geometrie": zone, "attributs": {"CATCOV": "1"}}
    sol = {"classe": "DEPARE", "prim": 3, "geometrie": zone, "attributs": {}}    # le groupe 1 couvre la zone
    voisine = shapely.segmentize(shapely.Polygon(fenetre_lambert(voisine)[0]).exterior, exporteur.PAS_DENSIFICATION)
    voisines = (shapely.buffer(voisine, 0.05), shapely.linestrings(exporteur._positions(shapely.get_coordinates(voisine))))
    _, noeuds, aretes = exporteur.topologie([objet, sol], None if sans_voisine else voisines)
    points = []
    for _, rcid, sens, *_ in objet["fspt"]:
        debut, fin, milieu = aretes[rcid - 1]
        suite = np.vstack([noeuds[debut - 1][None], milieu, noeuds[fin - 1][None]])
        points += (suite if sens == 1 else suite[::-1])[:-1].tolist()
    return shapely.Polygon([(lon, lat) for lat, lon in points])


def test_bord_commun_sans_recouvrement_ni_trou():
    for sud_ouest, sud_est in ((50.7364552, 50.7364551), (50.7364551, 50.7364552)):
        ouest, est = dict(OUEST, sud=sud_ouest), dict(EST, sud=sud_est)
        a, b = anneau(ouest, est), anneau(est, ouest)
        assert shapely.intersection(a, b).area == 0.0, "recouvrement"
        union = shapely.union(a, b)
        assert union.geom_type == "Polygon" and not union.interiors, "trou"


def test_bord_qui_s_accorde_garde_ses_octets():
    ouest, est = dict(OUEST, sud=50.7364552), dict(EST, sud=50.7364552)
    assert anneau(ouest, est).wkt == anneau(ouest, est, sans_voisine=True).wkt


def test_ordre_d_export_sans_effet():
    """Le remède lit les fiches et les maîtres (limites_voisines), jamais une cellule écrite : DOVER puis OPALE et OPALE
    puis DOVER donnent les mêmes octets. Demande les dérivés et le MNT de ces deux zones (non versionnés) : sinon, passé."""
    zones = ("base_douvres", "base_opale")
    if not all((exporteur.BUILD / "derives" / z).exists() and (exporteur.MAITRES / z / "mnt_maitre.tif").exists()
               for z in zones):
        print("  ordre d'export : dérivés ou MNT absents, essai passé sans objet")
        return
    with tempfile.TemporaryDirectory() as tmp:
        sorties = {}
        for ordre, noms in (("a", zones), ("b", zones[::-1])):
            dossier = Path(tmp) / ordre
            for z in noms:
                exporteur.exporter(z, 0, dossier)
            sorties[ordre] = {c.name: c.read_bytes() for c in dossier.glob("*.000")}
        assert sorties["a"] and sorties["a"] == sorties["b"], "l'ordre d'export change les octets"


if __name__ == "__main__":
    test_bord_commun_sans_recouvrement_ni_trou()
    test_bord_qui_s_accorde_garde_ses_octets()
    test_ordre_d_export_sans_effet()
    print("bord commun : 3 essais passés")

# ETDEL © 2026 — essai de squelette.terre_mer : AIRE_MIN porte sur la terre entière, pas sur le morceau coupé par la limite
"""python -m outils.monde_s57.essai_squelette : dans un patch de 100 m, une bande de terre de 0,3 m le long de la limite
Ouest (30 m²), dont la terre continue au-delà, reste ; un îlot de 25 m² dans le patch et un îlot de 25 m² coupé par la
limite Est sont rendus à l'eau (couture base_poole / base_southampton, voie OSM 680981913)."""

import shapely

from outils.monde_s57.squelette import terre_mer


def essai_morceau_coupe_par_la_limite() -> None:
    emprise = shapely.box(0.0, 0.0, 100.0, 100.0)
    cote = lambda *p: ({"natural": "coastline"}, shapely.LineString(p))   # OSM : terre à gauche
    voies = {1: cote((0.3, -1000.0), (0.3, 1100.0)),                      # terre à l'Ouest, 0,3 m dans le patch
             2: cote((50.0, 50.0), (55.0, 50.0), (55.0, 55.0), (50.0, 55.0), (50.0, 50.0)),       # îlot intérieur
             3: cote((98.0, 40.0), (103.0, 40.0), (103.0, 45.0), (98.0, 45.0), (98.0, 40.0))}     # îlot sur la limite
    terres = terre_mer(voies, [], emprise, 500.0)[0]
    assert len(terres) == 1, [t.wkt for t in terres]
    assert abs(terres[0].area - 30.0) < 0.01 and terres[0].bounds == (0.0, 0.0, 0.3, 100.0), terres[0].wkt


if __name__ == "__main__":
    essai_morceau_coupe_par_la_limite()
    print("essai_squelette : 1 essai passé")

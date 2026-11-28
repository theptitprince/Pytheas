# ETDEL © 2026 — essai de la lecture étroite de la face de quai (fonds.devant_quais, décision d'ETDEL du 28/11/2026)
"""python -m outils.monde_s57.essai_quai_c : un nœud lu à terre devant une face passe à la cote du pied, un nœud derrière
la face ne bouge pas, et sans face le MNT reste aux mêmes octets ; une plate-forme de 12 m entre deux eaux, une darse de
15 m, un coin rentrant et un coin saillant ne voient abaisser aucun nœud de leur terre ; un segment enfoui dans la terre
(côté pris au vote de sa ligne) et une terre posée devant le bout d'une face n'en voient abaisser aucun à plus d'une
demi-maille dans la terre (garde)."""

from types import SimpleNamespace

import numpy as np
import shapely

from outils.monde_s57.fonds import Grille, devant_quais

if __name__ == "__main__":
    x0, y0, pm95 = 500000.0, 600000.0, 4.0
    grille = Grille({"emprise": {"x_min": x0, "y_min": y0, "x_max": x0 + 100, "y_max": y0 + 100}, "mnt": {"pas_m": 5}})
    # Terre du maître à l'Ouest de la face x0 + 44 ; la grille la lit jusqu'au nœud x0 + 47,5, devant la face.
    z = np.where(grille.X < x0 + 50, 5.0, -9.0).astype("float32")
    z[:, 10] = -8.0                               # colonne x0 + 52,5 : seule eau voisine du nœud de devant
    z[0, 9] = pm95                                # nœud ramené à la PM95 : sec pour la grille, il passe aussi
    face = shapely.LineString([(x0 + 44, y0 - 10), (x0 + 44, y0 + 110)])
    milieux = SimpleNamespace(quais=[{"geometry": face, "id_monde": "essai"}], solide_quais=shapely.box(x0 - 100, y0 - 100, x0 + 44, y0 + 200))
    avant = z.copy()
    change = devant_quais(grille, milieux, z, pm95)
    assert change[:, 9].all() and change.sum() == grille.forme[0], change.sum()   # colonne x0 + 47,5, devant la face
    assert (z[:, 9] == -8.0).all(), z[:, 9]       # au pied : la plus profonde des mailles d'eau voisines
    assert np.array_equal(z[:, :9], avant[:, :9])  # x0 + 42,5 (derrière la face, dans le carré coupé) et au-delà : rien
    assert np.array_equal(z[:, 10:], avant[:, 10:])
    sans = SimpleNamespace(quais=[], solide_quais=milieux.solide_quais)
    assert not devant_quais(grille, sans, avant.copy(), pm95).any()

    def cas(terre, faces, devant=(), marge=0.0) -> np.ndarray:
        """Nœuds lus à terre : ceux de la terre du maître, et ceux de `devant` (lus à terre par la grille) ; rend les
        nœuds changés, après avoir vérifié qu'aucun nœud de la terre n'a bougé."""
        dans = shapely.contains_xy(terre, grille.X, grille.Y)
        loin = dans & (shapely.distance(shapely.points(grille.X, grille.Y), terre.boundary) > marge)
        z = np.where(dans, 5.0, -9.0).astype("float32")
        for x, y in devant:
            z[(grille.X == x) & (grille.Y == y)] = 5.0
        avant = z.copy()
        change = devant_quais(grille, SimpleNamespace(quais=[{"geometry": f, "id_monde": "essai"} for f in faces], solide_quais=terre),
                              z, pm95)
        assert not (change & loin).any() and np.array_equal(z[loin], avant[loin]), np.argwhere(change & loin)
        return change

    # Plate-forme de 12 m (x0 + 44 à x0 + 56) entre deux eaux : nœuds x0 + 47,5 et x0 + 52,5 dans la plate-forme.
    bande = shapely.box(x0 + 44, y0 - 100, x0 + 56, y0 + 200)
    murs = [shapely.LineString([(x0 + 44, y0 - 10), (x0 + 44, y0 + 110)]),
            shapely.LineString([(x0 + 56, y0 + 110), (x0 + 56, y0 - 10)])]
    assert not cas(bande, murs).any()
    # Darse de 15 m (x0 + 44 à x0 + 59) entre deux terres ; la grille lit la terre jusqu'au nœud x0 + 47,5, qui passe.
    rives = shapely.box(x0 - 100, y0 - 100, x0 + 200, y0 + 200).difference(shapely.box(x0 + 44, y0 - 100, x0 + 59, y0 + 200))
    change = cas(rives, murs[:1] + [shapely.LineString([(x0 + 59, y0 + 110), (x0 + 59, y0 - 10)])],
                 [(x0 + 47.5, y0 + 52.5)])
    assert change.sum() == 1 and change[(grille.X == x0 + 47.5) & (grille.Y == y0 + 52.5)].all()
    # Coin rentrant de la terre (eau au Nord-Est de x0 + 44, y0 + 46), puis coin saillant (terre au Sud-Ouest).
    coin = shapely.LineString([(x0 + 44, y0 + 110), (x0 + 44, y0 + 46), (x0 + 110, y0 + 46)])
    assert not cas(shapely.box(x0 - 100, y0 - 100, x0 + 200, y0 + 200).difference(
        shapely.box(x0 + 44, y0 + 46, x0 + 200, y0 + 200)), [coin]).any()
    saillant = shapely.LineString([(x0 + 44, y0 - 10), (x0 + 44, y0 + 46), (x0 - 10, y0 + 46)])
    assert not cas(shapely.box(x0 - 100, y0 - 100, x0 + 44, y0 + 46), [saillant]).any()
    # Segment enfoui (x0 + 44, y0 + 70) → (x0 + 24, y0 + 50) dans la terre, au vote de sa ligne ; terre posée devant la face
    # (môle de x0 + 44 à x0 + 70, y0 + 30 à y0 + 50) : nœuds à plus de 2,5 m dedans laissés à terre.
    rive = shapely.box(x0 - 100, y0 - 100, x0 + 44, y0 + 200)
    cas(rive, [shapely.LineString([(x0 + 44, y0 + 110), (x0 + 44, y0 + 70), (x0 + 24, y0 + 50)])], marge=2.5)
    mole = shapely.union_all([rive, shapely.box(x0 + 44, y0 + 30, x0 + 70, y0 + 50)])
    cas(mole, [shapely.LineString([(x0 + 44, y0 + 110), (x0 + 44, y0 + 20)])], marge=2.5)
    assert not cas(shapely.box(x0 + 300, y0, x0 + 400, y0 + 100), murs).any()   # faces en pleine eau : aucun nœud lu à terre
    print("essai_quai_c : ok")

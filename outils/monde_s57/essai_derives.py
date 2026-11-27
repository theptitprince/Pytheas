# ETDEL © 2026 — essai des sondes des dérivés (question 66 de docs/30_monde.md)
"""python -m outils.monde_s57.essai_derives : un carré à 50 % d'eau reçoit une sonde, en eau ; un
centre sur le bord d'une terre est à terre ; le bout d'une isobathe près d'un sommet de côte ne laisse pas de trou ;
deux sommets à moins de 5 mm qui ferment l'anneau d'une surface n'en font plus qu'un (sans_doublons, comme une paire
interne)."""

import numpy as np
import shapely

from outils.monde_s57.derives import dans, sans_doublons, sondes


def essai_carre_a_moitie_en_eau() -> None:
    cote = 4
    sondable = np.zeros((cote, cote), bool)
    sondable[:, cote // 2:] = True                      # moitié Est en eau, exactement 50 %
    fond = np.full((cote, cote), 12.34)
    fond[:, :cote // 2] = -1.0                          # moitié à terre ou découvrante, moins profonde que l'eau
    fond[1, 3] = 7.89                                   # la moins profonde des mailles en eau
    X, Y = np.meshgrid(np.arange(cote) + 0.5, -np.arange(cote) - 0.5)
    trouvees = sondes(fond, sondable, X, Y, cote)
    assert len(trouvees) == 1, trouvees
    p = trouvees[0]["geometry"]
    assert (p.x, p.y) == (3.5, -1.5) and trouvees[0]["sonde"] == 7.8, trouvees
    sondable[0, cote // 2] = False                      # moins de la moitié : aucune sonde
    assert sondes(fond, sondable, X, Y, cote) == []


def essai_centre_sur_le_bord() -> None:
    terre = shapely.Polygon([(0, 0), (10, 0), (10, 10), (0, 10)])          # LNDARE
    biais = shapely.Polygon([(0, 0), (10, 10), (0, 10)])                     # arête à 45°
    X, Y = np.array([10.0, 5.0, 10.5, 5.0 + 2e-11]), np.array([5.0, 5.0, 5.0, 5.0])
    assert dans(terre, X, Y).tolist() == [True, True, False, True]          # sur l'arête, dedans, dehors, dedans
    assert dans(biais, X[3:], Y[3:]).all()                                   # à 2e-11 m de l'arête, côté eau


def essai_bout_pres_du_maitre() -> None:
    # Côte du maître de (-10, 0) à (10, 0) par F = (0, 0) ; l'isobathe finit en E, à 2,8 mm de F (base_poole).
    fixes = {(-10.0, 0.0), (0.0, 0.0), (10.0, 0.0)}
    arbre = shapely.STRtree(shapely.points(np.array(list(fixes))))
    a = shapely.Polygon([(-10, 0), (0, 0), (0.002, 0.002), (0, 10), (-10, 10)])     # F puis E
    b = shapely.Polygon([(0.002, 0.002), (10, 0), (10, 10), (0, 10)])               # E sans F
    union = shapely.union(sans_doublons(a, fixes, arbre), sans_doublons(b, fixes, arbre))
    assert union.equals(shapely.box(-10, 0, 10, 10)), union


def arbre_de(fixes: set) -> shapely.STRtree:
    return shapely.STRtree(shapely.points(np.array(list(fixes)).reshape(-1, 2)))


def essai_doublon_a_la_fermeture() -> None:
    # Anneau qui commence par (10,003 ; 10) et finit par (10 ; 10,002), à 3,6 mm : comme XX3SEINE (base, 26/11/2026)
    debut = shapely.Polygon([(10.003, 10.0), (20.0, 0.0), (0.0, 0.0), (10.0, 10.002)])
    c = shapely.get_coordinates(sans_doublons(debut, set(), arbre_de(set())).exterior)
    assert len(c) == 4 and (c[0] == c[-1]).all() and (10.0, 10.002) in map(tuple, c) and (10.003, 10.0) not in map(tuple, c), c
    # Paire interne : même règle (le plus petit en x puis y reste)
    interne = shapely.Polygon([(20.0, 0.0), (10.003, 10.0), (10.0, 10.002), (0.0, 0.0)])
    c = shapely.get_coordinates(sans_doublons(interne, set(), arbre_de(set())).exterior)
    assert len(c) == 4 and (10.0, 10.002) in map(tuple, c), c
    # Un sommet du maître (fixes) reste, même plus grand
    c = shapely.get_coordinates(sans_doublons(debut, {(10.003, 10.0)}, arbre_de({(10.003, 10.0)})).exterior)
    assert (10.003, 10.0) in map(tuple, c) and (10.0, 10.002) not in map(tuple, c), c
    # Sans paire proche : l'anneau tel quel
    carre = shapely.Polygon([(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)])
    assert shapely.equals_exact(sans_doublons(carre, set(), arbre_de(set())), carre, 0)


if __name__ == "__main__":
    essai_carre_a_moitie_en_eau()
    essai_centre_sur_le_bord()
    essai_bout_pres_du_maitre()
    print("ok : un carré à 50 % d'eau reçoit une sonde, en eau, sur la moins profonde de ses mailles en eau")
    print("ok : un centre posé sur le bord d'une terre est à terre")
    print("ok : le bout d'une isobathe à 2,8 mm d'un sommet de côte y est ramené, sans trou")
    essai_doublon_a_la_fermeture()
    print("ok : deux sommets à moins de 5 mm à la fermeture de l'anneau n'en font plus qu'un")

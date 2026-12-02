# ETDEL © 2026 — essai des sondes des dérivés (question 66 de docs/30_monde.md)
"""python -m outils.monde_s57.essai_derives : un carré à 50 % d'eau reçoit une sonde, en eau ; un
centre sur le bord d'une terre est à terre ; le bout d'une isobathe près d'un sommet de côte ne laisse pas de trou ;
deux sommets à moins de 5 mm qui ferment l'anneau d'une surface n'en font plus qu'un (sans_doublons, comme une paire
interne) ; une isobathe coupe un fil d'eau en biais entre des nœuds à terre, et ne longe pas une cale sans eau dessous
(isobathes, question 64) ; elle n'y passe pas là où le MNT n'atteint pas son niveau."""

import numpy as np
import shapely

from outils.monde_s57.derives import dans, interpoler, isobathes, sans_doublons, sondes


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


def essai_fil_en_biais() -> None:
    # Holes Bay (base_poole, journal monde_diag_253_172, f2_poole) réduit à deux carrés de 25 m : nœuds tous à terre,
    # fond de la carte du fil (-1,32 et -1,19 m) puis de l'eau qui ne découvre pas (+0,50 m, ESTIME : du côté 0-2 m,
    # dont le point intérieur lisait +0,02 m) ; un fil d'eau de 2 m de large les traverse en biais.
    pas, x0, y0 = 25.0, 0.0, 25.0
    fond = np.array([[-1.32, -1.19, 0.50], [-1.32, -1.19, 0.50]])
    a_terre = np.zeros(fond.shape, bool)
    fil = shapely.LineString([(0.0, 25.0), (50.0, 0.0)]).buffer(1.0, cap_style="flat")
    mnt = np.full(fond.shape, -1.0)   # ESTIME : fond du MNT, à terre sauf sous le nœud à +0,50 m
    mnt[:, 2] = 0.50
    assert len(isobathes(fond, x0, y0, pas, a_terre)) == 0              # règle 64 seule : le fil n'est pas coupé
    traits = shapely.union_all(np.append(shapely.linestrings(isobathes(fond, x0, y0, pas, a_terre, fil, mnt)), fil.boundary))
    faces = [f for f in shapely.get_parts(shapely.polygonize([traits])) if fil.contains(f.representative_point())]
    p = shapely.point_on_surface(faces)
    signes = np.sign(interpoler(fond, x0, y0, pas, shapely.get_x(p), shapely.get_y(p)))
    assert sorted(signes) == [-1.0, 1.0], signes                        # la partie qui découvre est une face à part


def essai_cale_sans_eau() -> None:
    # Antifer, carré 805,1248 (cale ANT-SLCONS-0106 au droit du quai ANT-SLCONS-0007, question 64) : deux nœuds de
    # quai à terre (+6,25 m), deux sur la cale (-7,67 et -8,31 m, dessus de la cale), aucun en eau. L'eau de la
    # carte y est sous la cale, sauf un filet de 4 cm le long de son arête : aucune isobathe.
    pas, x0, y0 = 5.0, 0.0, 5.0
    fond = np.array([[6.25, 6.25], [-7.67, -8.31]])
    a_terre = np.zeros(fond.shape, bool)
    assert len(isobathes(fond, x0, y0, pas, a_terre, shapely.Polygon(), np.full(fond.shape, 9.0))) == 0                     # eau sous la cale ôtée
    assert len(isobathes(fond, x0, y0, pas, a_terre, shapely.box(0.0, 2.46, 5.0, 2.5), np.full(fond.shape, 9.0))) == 0      # filet de 4 cm
    assert len(isobathes(fond, x0, y0, pas, a_terre, shapely.box(0.0, 2.0, 5.0, 3.0), np.full(fond.shape, 9.0))) > 0       # témoin : 1 m d'eau


def essai_chenal_sur_mnt_haut() -> None:
    # base_solent, carré 1946,1652 (02/12/2026) : quatre nœuds à terre, fonds prêtés par sans_terre (-0,60 et +0,79 m),
    # chenal du maître en travers ; le MNT sous les quatre nœuds est à 4,73 m au-dessus du ZH : aucune isobathe de 0 m.
    pas, x0, y0 = 25.0, 0.0, 25.0
    fond = np.array([[-0.60, 0.79], [-0.60, 0.79]])
    a_terre = np.zeros(fond.shape, bool)
    chenal = shapely.box(0.0, 10.0, 25.0, 15.0)
    assert len(isobathes(fond, x0, y0, pas, a_terre, chenal, np.full(fond.shape, -4.73))) == 0
    assert len(isobathes(fond, x0, y0, pas, a_terre, chenal, np.array([[-4.73, 0.10], [-4.73, -4.73]]))) > 0   # témoin


if __name__ == "__main__":
    essai_carre_a_moitie_en_eau()
    essai_centre_sur_le_bord()
    essai_bout_pres_du_maitre()
    print("ok : un carré à 50 % d'eau reçoit une sonde, en eau, sur la moins profonde de ses mailles en eau")
    print("ok : un centre posé sur le bord d'une terre est à terre")
    print("ok : le bout d'une isobathe à 2,8 mm d'un sommet de côte y est ramené, sans trou")
    essai_doublon_a_la_fermeture()
    print("ok : deux sommets à moins de 5 mm à la fermeture de l'anneau n'en font plus qu'un")
    essai_fil_en_biais()
    print("ok : un fil d'eau en biais entre des nœuds à terre est coupé par l'isobathe de 0 m")
    essai_cale_sans_eau()
    print("ok : aucune isobathe le long d'une cale sans eau dessous, ni sur un filet de 4 cm")
    essai_chenal_sur_mnt_haut()
    print("ok : entre nœuds à terre, aucune isobathe d'un niveau que le MNT n'atteint sous aucun d'eux")

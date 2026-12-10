# ETDEL © 2026 — essai des sondes des dérivés (question 66 de docs/30_monde.md)
"""python -m outils.monde_s57.essai_derives : un carré à 50 % d'eau reçoit une sonde, en eau ; un
centre sur le bord d'une terre est à terre ; le bout d'une isobathe près d'un sommet de côte ne laisse pas de trou ;
deux sommets à moins de 5 mm qui ferment l'anneau d'une surface n'en font plus qu'un (sans_doublons, comme une paire
interne) ; une isobathe coupe un fil d'eau en biais entre des nœuds à terre, et ne longe pas une cale sans eau dessous
(isobathes, question 64) ; elle n'y passe pas là où le MNT n'atteint pas son niveau, et se reporte au débouché du fil
(suivre_mnt, fil de Holes Bay mesuré sur le MNT de base_poole) ; une face sans centre de maille rejoint la moins
profonde de ses voisines, non celle qu'elle longe le plus (joindre, bande d'Antifer)."""

import numpy as np
import shapely

from outils.monde_s57.derives import (ISOBATHES, carres_en_eau, dans, interpoler, isobathes, joindre, sans_doublons,
                                     sondes, suivre_mnt)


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


def essai_fil_de_poole() -> None:
    # Holes Bay (base_poole, MNT 1abf1688, mesure du 07/12/2026) : nœuds 29 à 37 sur 22 à 32 du rejeu sur le rectangle
    # [15:75, 350:410] des mailles du maître, coin Nord-Ouest 50,73635 N 1,99503 O, pas de 25 m. Fond de la carte (FOND)
    # et du MNT (MNT, sous le ZH, la maille dont le nœud est le centre) au centimètre, nœuds en eau (EN_EAU : le fil en
    # diagonale, puis l'eau de la baie au Sud-Ouest), eau de la carte hors terres et ouvrages au millimètre. L'isobathe
    # de 0 m qui sépare le fil qui découvre de la baie à 0-2 m passe entre des fonds prêtés à des nœuds à terre, où le
    # MNT découvre : refusée là (essai_chenal_sur_mnt_haut), elle laissait une seule face au fil et à la baie.
    pas = 25.0
    fond = np.array([[-4.04, -4.02, -3.94, -4.06, -4.33, -4.71, -4.9, -5.23, -5.29, -5.29, -5.03],
                     [-4.04, -4.04, -4.06, -4.33, -4.71, -4.9, -5.23, -5.29, -5.29, -3.17, -5.29],
                     [-4.04, -4.06, -4.33, -4.71, -4.9, -5.23, -1.56, -2.0, -2.0, -3.17, -3.17],
                     [0.88, 0.95, -1.19, -1.26, -1.4, -1.4, -1.56, -1.56, -2.0, -2.0, -3.17],
                     [0.95, -0.74, -1.19, -1.19, -1.26, -1.4, -1.4, -1.56, -1.56, -2.0, -2.0],
                     [0.86, 0.9, -0.74, -1.19, -1.19, -1.26, -1.4, -1.4, -1.56, -1.56, -2.0],
                     [0.9, 0.96, -0.74, -0.74, -1.18, -1.26, -1.26, -1.4, -1.4, -1.56, -1.56],
                     [0.65, 0.67, 0.93, -1.18, -1.18, -1.18, -1.26, -1.26, -1.4, -1.4, -1.56],
                     [0.39, 0.52, 0.79, 1.05, 1.29, 1.16, 1.5, 0.84, -1.26, 0.6, -1.4]])
    mnt = np.array([[-3.78, -3.78, -3.79, -3.8, -3.82, -3.85, -4.27, -4.77, -2.96, -1.99, -1.89],
                    [-3.78, -3.78, -3.85, -3.94, -4.15, -4.37, -3.57, -2.67, -1.99, -1.51, -1.99],
                    [-3.83, -3.82, -3.93, -4.06, -4.3, -4.58, -2.79, -1.99, -1.41, -1.99, -1.99],
                    [-4.13, -4.07, -4.04, -4.02, -3.3, -2.52, -1.99, -1.24, -1.99, -1.99, -2.47],
                    [-4.18, -4.15, -3.95, -3.75, -2.28, -1.99, -1.17, -1.99, -1.99, -2.63, -2.98],
                    [-3.01, -3.33, -2.73, -2.08, -1.99, -0.53, -1.99, -2.24, -2.67, -3.08, -3.29],
                    [-1.99, -2.48, -1.99, -1.99, -0.09, -1.99, -2.16, -3.6, -3.59, -3.49, -3.57],
                    [1.27, 1.02, -1.99, -1.99, -1.99, -2.77, -3.27, -3.76, -3.67, -3.54, -3.5],
                    [1.2, 1.28, 1.35, -1.99, -2.4, -4.31, -4.16, -3.91, -3.75, -3.59, -3.44]])
    en_eau = np.zeros(fond.shape, bool)
    en_eau[[0, 1, 2, 3, 4, 5, 6, 7, 7, 8, 8, 8], [10, 9, 8, 7, 6, 5, 4, 0, 1, 0, 1, 2]] = True
    eau = shapely.from_wkt(
        "POLYGON ((0.48 -152.39, 1.83 -153.08, 9.01 -158.17, 15.72 -161.7, 24.3 -166.53, 31.71 -171.51, 37.93 -176.65, "
        "44.65 -181.22, 55.6 -181.41, 58.54 -177.16, 63.72 -168.5, 75.09 -157.82, 80.78 -152.95, 84.58 -149.69, "
        "93.99 -141.64, 101.54 -134.62, 228.44 -17.2, 246.981 0, 250 0, 250 -11.601, 219.63 -39.63, 143.97 -110.18, "
        "100.53 -150.18, 94.94 -155.48, 91.58 -158.64, 90.63 -159.53, 82.25 -167.46, 70.64 -178.37, 63.37 -181.2, "
        "61.83 -185.7, 63.87 -194.46, 71.944 -200, 0 -200, 0 -152.147, 0.48 -152.39))")
    I, J = np.nonzero(en_eau[1:-1, 1:-1])
    I, J = I + 1, J + 1   # nœuds en eau hors du bord du rectangle

    def faces(f):
        """(faces mêlées : un nœud en eau dont le MNT découvre et un qui ne découvre pas, nœuds plus hauts que la
        borne de leur face) ; borne : celle du fond f au point intérieur, comme deriver."""
        traits = shapely.union_all(np.append(shapely.linestrings(isobathes(f, 0.0, 0.0, pas, en_eau, eau, mnt)),
                                             eau.boundary))
        meles = hauts = 0
        for g in shapely.get_parts(shapely.polygonize([traits])):
            if eau.contains(p := g.representative_point()):
                m = mnt[I, J][shapely.contains_xy(g, pas * J, -pas * I)]
                k = int(np.searchsorted(ISOBATHES, interpoler(f, 0.0, 0.0, pas, p.x, p.y), side="right"))
                meles += bool((m < 0.0).any() and (m >= 0.0).any())
                hauts += int((m < (ISOBATHES[k - 1] if k else -np.inf)).sum())
        return meles, hauts

    assert faces(fond)[0] == 1, faces(fond)       # sans suivre_mnt : le fil qui découvre et la baie, une seule face
    suivi = suivre_mnt(fond, en_eau, carres_en_eau(en_eau, eau, 0.0, 0.0, pas)[1], mnt)
    assert (suivi <= fond).all() and faces(suivi) == (0, 0), faces(suivi)


def essai_cale_sans_eau() -> None:
    # Antifer, carré 805,1248 (cale ANT-SLCONS-0106 au droit du quai ANT-SLCONS-0007, question 64) : deux nœuds de
    # quai à terre (+6,25 m), deux sur la cale (-7,67 et -8,31 m, dessus de la cale), aucun en eau. L'eau de la
    # carte y est sous la cale, sauf un filet de 4 cm le long de son arête : aucune isobathe.
    pas, x0, y0 = 5.0, 0.0, 5.0
    fond = np.array([[6.25, 6.25], [-7.67, -8.31]])
    a_terre = np.zeros(fond.shape, bool)
    assert len(isobathes(fond, x0, y0, pas, a_terre, shapely.Polygon(), np.full(fond.shape, 9.0))) == 0                     # eau sous la cale ôtée
    assert len(isobathes(fond, x0, y0, pas, a_terre, shapely.box(0.0, 2.46, 5.0, 2.5), np.full(fond.shape, 9.0))) == 0      # filet de 4 cm
    seule = carres_en_eau(a_terre, shapely.box(0.0, 2.46, 5.0, 2.5), x0, y0, pas)[1]
    assert (suivre_mnt(fond, a_terre, seule, np.full(fond.shape, -11.0)) == fond).all()   # ni gardé ni abaissé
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


def essai_jonction_moins_profonde() -> None:
    # Bande d'Antifer (09/12/2026) : une face sans centre de maille de 1,6 m de large (S) borde l'estran (A) sur 2 m et
    # longe la tranche de 5 à 10 m (D) sur 40 m ; une autre (T) ne touche que S, en bout, et D en un point.
    faces = np.array([shapely.box(0.0, 0.0, 2.0, 2.0), shapely.box(0.0, 2.0, 40.0, 3.6),
                      shapely.box(40.0, 2.0, 40.5, 3.6), shapely.box(0.0, 3.6, 40.0, 50.0)])   # A, S, T, D
    bande = np.array([0, 2, 2, 3])                     # rang dans les bornes : estran, 2-5 m, 5-10 m
    etroites = np.array([False, True, True, False])
    assert joindre(faces, bande, etroites).tolist() == [0, 0, 0, 3], joindre(faces, bande, etroites)
    assert bande.tolist() == [0, 2, 2, 3] and etroites.tolist() == [False, True, True, False]   # entrées intactes


if __name__ == "__main__":
    essai_carre_a_moitie_en_eau()
    essai_centre_sur_le_bord()
    essai_bout_pres_du_maitre()
    print("ok : un carré à 50 % d'eau reçoit une sonde, en eau, sur la moins profonde de ses mailles en eau")
    print("ok : un centre posé sur le bord d'une terre est à terre")
    print("ok : le bout d'une isobathe à 2,8 mm d'un sommet de côte y est ramené, sans trou")
    essai_doublon_a_la_fermeture()
    print("ok : deux sommets à moins de 5 mm à la fermeture de l'anneau n'en font plus qu'un")
    essai_fil_de_poole()
    print("ok : le fil de Holes Bay qui découvre, en biais entre des nœuds à terre, est séparé de la baie et à l'estran")
    essai_cale_sans_eau()
    print("ok : aucune isobathe le long d'une cale sans eau dessous, ni sur un filet de 4 cm")
    essai_chenal_sur_mnt_haut()
    print("ok : entre nœuds à terre, aucune isobathe d'un niveau que le MNT n'atteint sous aucun d'eux")
    essai_jonction_moins_profonde()
    print("ok : une face sans centre de maille rejoint la moins profonde de ses voisines, non celle qu'elle longe le plus")

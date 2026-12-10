# ETDEL © 2026 — test des fonds de 15 d'une fenêtre de la base et du sommet d'une cuve mitoyenne (python -m outils.monde_recette.test_fenetres_cuves)
import numpy as np
import shapely

from outils.monde_recette.recette import TOL, classer_fonds_15, erreurs_cuve, plus_haut_construit

MNT = np.array([1.0, -3.0, 2.0, -8.0], np.float32)   # quatre mailles de 25 m de la fenêtre
PRESENT = np.ones(4, bool)
FIN = np.array([False, False, True, False])          # la troisième dans le contour d'un maître fin
MER = MNT < np.float32(4.0)                           # PM95 à 4 m : toutes en mer


def classer(livre, fin=FIN, mer=MER):
    return classer_fonds_15(np.array(livre, np.float32), MNT, PRESENT, fin, mer)


def test_egales():
    au_bit, renvoyees, fausses = classer(MNT)
    assert au_bit.tolist() == [True, True, False, True] and not renvoyees.any() and not fausses.any()


def test_hors_contour_a_terre_arretee():
    au_bit, renvoyees, fausses = classer([1.1, -3.0, 2.0, -8.0], mer=np.array([False, True, True, True]))
    assert fausses.tolist() == [True, False, False, False]   # hors contour fin, hors de la mer : jugée ici


def test_hors_contour_en_mer_renvoyee():
    au_bit, renvoyees, fausses = classer([1.0, -2.9, 2.0, -8.0])
    assert renvoyees.tolist() == [False, True, False, False] and not fausses.any()   # au « Fonds du monde »


def test_contour_fin_juge_par_son_maitre():
    livre = [1.0, -3.0, 2.1, -8.0]
    assert not classer(livre)[2].any()   # sortie du contrôle de la fenêtre
    # contrôle du maître fin : son MNT, sans contour d'autre maître fin ni mer (comme fonds_monde hors de la base)
    _, _, fausses = classer_fonds_15(np.array(livre, np.float32), MNT, FIN, np.zeros(4, bool), np.zeros(4, bool))
    assert fausses.tolist() == [False, False, True, False]


CUVE = shapely.box(0.0, 0.0, 10.0, 10.0)
VOISINE = shapely.box(10.0, 0.0, 20.0, 10.0)   # mitoyenne
PM95 = 0.0


def cuve(hauts, centres, voisins):
    arbre = shapely.STRtree([g for g, _ in voisins])
    construit = plus_haut_construit(np.array(hauts), np.array(centres), 15.91, arbre,
                                    np.array([h for _, h in voisins], float), PM95)
    return erreurs_cuve({"forme": "fixe", "robe": 12.0, "sommet": 15.91}, 15.91, construit, 0.0, CUVE.area)


def test_face_de_la_mitoyenne_admise():
    assert cuve([15.91, 16.01], [(5.0, 5.0), (10.2, 5.0)], [(CUVE, 15.91), (VOISINE, 16.01)]) == []


def test_cuve_trop_haute_sans_voisin_arretee():
    erreurs = cuve([16.01], [(5.0, 5.0)], [(CUVE, 15.91)])
    assert len(erreurs) == 1 and "plus haut point construit 16.01" in erreurs[0]


def test_cuve_trop_haute_contre_une_voisine_plus_basse_arretee():
    erreurs = cuve([15.91, 16.01], [(5.0, 5.0), (9.9, 5.0)], [(CUVE, 15.91), (VOISINE, 16.01 - 2 * TOL)])
    assert len(erreurs) == 1


if __name__ == "__main__":
    essais = (test_egales, test_hors_contour_a_terre_arretee, test_hors_contour_en_mer_renvoyee,
              test_contour_fin_juge_par_son_maitre, test_face_de_la_mitoyenne_admise,
              test_cuve_trop_haute_sans_voisin_arretee, test_cuve_trop_haute_contre_une_voisine_plus_basse_arretee)
    for essai in essais:
        essai()
    print(f"fenêtres et cuves : {len(essais)} essais passés")

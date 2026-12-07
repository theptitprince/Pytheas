# ETDEL © 2026 — tests : fond lu au pied des faces de quai (§ 5.8, décision B d'ETDEL du 27/11/2026)
"""`champs.hauteurs_pied_des_quais` sur une grille fabriquée (pas 5 m, mailles de terre à −10 m du ZH, d'eau à 12 m,
cote de terre −7,94 m comme Port 2000) : face de quai le long de l'axe n en e = 0, eau du côté des e croissants.
L'isoligne de terre de la bilinéaire passe à 0,47 m devant la face (la « dent » de l'étude)."""

from __future__ import annotations

import numpy as np

from pytheas.commun.bathymetrie import BathymetrieGrille, BathymetrieNiveaux, _Mosaique
from pytheas.serveur.environnement.champs import hauteurs_pied_des_quais, pas_au_point
from pytheas.serveur.physique.contact import OUVRAGE, Obstacle

PAS = 5.0
COTE_TERRE = -7.94
N = np.arange(-50.0, 100.0 + PAS, PAS)
E = np.arange(-50.0, 50.0 + PAS, PAS)
FACE = Obstacle(OUVRAGE, "quai", (0.0, 0.0), (50.0, 0.0), (0.0, 1.0), profondeur=PAS)
FOND_DARSE = Obstacle(OUVRAGE, "fond de darse", (50.0, 0.0), (50.0, 50.0), (-1.0, 0.0), profondeur=PAS)


def grille(terre_e_max=0.0, fond_de_darse=False):
    """Terre aux nœuds e ≤ `terre_e_max` (et n ≥ 50 avec `fond_de_darse`), eau ailleurs."""
    terre = (E[None, :] <= terre_e_max) | (fond_de_darse & (N[:, None] >= 50.0))
    cotes = np.where(terre, -10.0, 12.0)
    return BathymetrieGrille(cotes, N[0], E[0], PAS, N[0], N[-1], E[0], E[-1], PAS, (), cote_terre=COTE_TERRE)


def corriger(bathy, points, faces=(FACE,)):
    pn, pe = (np.array(v, dtype=float) for v in zip(*points))
    cotes = bathy.cotes(pn, pe)
    hauteur = lambda c: np.maximum(c, 0.0)                              # marée nulle
    hauteurs = hauteur(cotes)
    return hauteurs, hauteurs_pied_des_quais(hauteurs, cotes, pn, pe, faces, bathy, COTE_TERRE, hauteur)


def test_pas_lu_dans_la_grille():
    assert pas_au_point(grille(), 10.0, 0.0) == PAS


def test_dent_devant_la_face_et_flanc_derriere_lus_au_pied():
    """Dent (0,2 m devant), sur la face, 3 m derrière : à terre, 0 m ; corrigés à la hauteur lue un pas devant (12 m)."""
    avant, apres = corriger(grille(), [(20.0, 0.2), (20.0, 0.0), (20.0, -3.0)])
    assert avant.tolist() == [0.0, 0.0, 0.0] and apres.tolist() == [12.0, 12.0, 12.0]


def test_temoin_au_dela_d_un_pas_reste_a_terre():
    _, apres = corriger(grille(), [(20.0, -6.0)])
    assert apres.tolist() == [0.0]


def test_bout_de_face_sans_projection():
    """Au-delà de l'extrémité du segment (n = 55 et n = −5) : rien."""
    _, apres = corriger(grille(), [(55.0, 0.2), (-5.0, 0.2)])
    assert apres.tolist() == [0.0, 0.0]


def test_angle_rentrant_de_darse():
    """Fond de darse en n = 50 : près de l'angle, le point un pas devant la face lit de l'eau (n = 48) : corrigé ; tout
    contre le fond de darse (n = 49,9), le point un pas devant chaque face est à terre : la règle ne s'applique pas."""
    bathy = grille(fond_de_darse=True)
    _, apres = corriger(bathy, [(48.0, 0.2), (49.9, 0.2)], faces=(FACE, FOND_DARSE))
    assert apres.tolist() == [12.0, 0.0]


def test_grille_deja_en_eau_au_pied_de_la_face_inchangee():
    """Monde corrigé (choix C) : terre jusqu'à e = −5, maille au pied de la face en eau : aucun point à terre près de
    la face, aucune double correction (même objet rendu)."""
    bathy = grille(terre_e_max=-5.0)
    avant, apres = corriger(bathy, [(20.0, 0.2), (20.0, 0.0), (20.0, -1.0)])
    assert apres is avant and min(avant) > 0.0


def test_jamais_moins_profond():
    """Un point à terre dont la lecture brute est déjà plus profonde que le pied (marée haute) la garde."""
    bathy = grille()
    pn, pe = np.array([20.0]), np.array([0.2])
    apres = hauteurs_pied_des_quais(np.array([30.0]), bathy.cotes(pn, pe), pn, pe, (FACE,), bathy, COTE_TERRE,
                                    lambda c: 12.0)
    assert apres.tolist() == [30.0]


def test_grille_deja_en_eau_bande_derriere_la_face():
    """Monde corrigé (C) : derrière la face, là où la grille lit encore la terre à moins d'un pas (e = −4,8), B relève
    toujours le point au pied (bande de contact derrière la face, que C ne couvre pas)."""
    _, apres = corriger(grille(terre_e_max=-5.0), [(20.0, -4.8)])
    assert apres.tolist() == [12.0]


def test_quai_couvert_par_un_niveau_grossier_bande_bornee_a_la_face():
    """Pyramide où le quai n'est couvert que par un niveau de 25 m (Antifer, Seine) et la face a la profondeur de 5 m du
    niveau le plus fin du monde : la bande de B s'arrête à 5 m derrière la face (3 m : corrigé ; 10 m : à terre), le
    point lu devant reste à un pas (25 m) de la face."""
    pas = 25.0
    n, e = np.arange(-100.0, 200.0 + pas, pas), np.arange(-100.0, 100.0 + pas, pas)
    grossier = np.where(e[None, :] <= 0.0, -10.0, 12.0) + 0.0 * n[:, None]
    loin = np.full((2, 2), 12.0)                         # niveau fin, ailleurs (face de 5 m de profondeur)
    bathy = BathymetrieNiveaux((_Mosaique(16, loin, 10000.0, 10000.0, PAS), _Mosaique(13, grossier, n[0], e[0], pas)),
                               n[0], n[-1], e[0], e[-1], pas, (), cote_hors_monde=50.0, cote_terre=COTE_TERRE)
    assert pas_au_point(bathy, 50.0, -3.0) == pas
    _, apres = corriger(bathy, [(50.0, -3.0), (50.0, -10.0)])
    assert apres.tolist() == [12.0, 0.0]

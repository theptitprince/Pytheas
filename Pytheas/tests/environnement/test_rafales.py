# ETDEL © 2026 — tests des rafales du vent (docs/10_physique.md § 5.7) et de leur déterminisme (docs/00_cadre.md § 4.8)
"""Rafales (`environnement/rafales.py`, `champs.py`) : bande, niveau, composantes, graines par navire, sauvegarde."""

from __future__ import annotations

import numpy as np
import pytest

from pytheas.commun.aleas import creer_aleas, tirer_normale
from pytheas.commun.types import ReglagesEnvironnement
from pytheas.serveur.environnement.rafales import FACTEUR_RAFALE_DEFAUT, Rafales
from pytheas.serveur.monde import Monde
from pytheas.serveur.navire import modele_depuis_navire

from .conftest import etat

VENT_NORD = np.array([10.0, 0.0])       # air allant vers le Nord : u′ = composante n, v′ = composante e
DT = 0.25


@pytest.fixture(scope="module")
def serie():
    """100 min de rafale à 4 Hz, graine fixe, vent moyen de 10 m/s, facteur par défaut."""
    rafales = Rafales.depuis_graine(3)
    return np.array([rafales.rafale(t, VENT_NORD, FACTEUR_RAFALE_DEFAUT) for t in np.arange(0.0, 6000.0, DT)])


def reglages(**champs) -> ReglagesEnvironnement:
    base = {"vent_vitesse": 15.0, "vent_direction": np.radians(45.0), "facteur_rafale": FACTEUR_RAFALE_DEFAUT}
    return ReglagesEnvironnement(**{**base, **champs})


def rafales_navire(f, nom: str, pas=range(0, 3000, 250)) -> np.ndarray:
    return np.array([f(nom, etat(), k, reglages())[0].rafale for k in pas])


# --- § 5.7 : spectres, niveau, composantes ------------------------------------------------------------------------------
def test_5_7_128_raies_par_composante_dans_la_bande():
    rafales = Rafales.depuis_graine(3)
    for frequences in (rafales.frequences_u, rafales.frequences_v):
        assert frequences.shape == (128,)
        assert frequences.min() >= 1.0 / 600.0 and frequences.max() <= 0.5


def test_5_7_facteur_de_rafale_par_defaut_mer_ouverte():
    assert FACTEUR_RAFALE_DEFAUT == 1.23
    assert ReglagesEnvironnement().facteur_rafale == 1.0          # sans réglage : aucune rafale


def test_5_7_niveau_donne_par_le_facteur_de_rafale(serie):
    """G = rafale de 3 s / vent moyen de 10 min (OMM), en moyenne sur dix fenêtres de 10 min."""
    vitesse = np.hypot(10.0 + serie[:, 0], serie[:, 1])
    moyenne_3s = np.convolve(vitesse, np.ones(12) / 12.0, "valid")
    fenetre = int(600.0 / DT)
    G = [moyenne_3s[i * fenetre:(i + 1) * fenetre - 12].max() / vitesse[i * fenetre:(i + 1) * fenetre].mean()
         for i in range(10)]
    assert np.mean(G) == pytest.approx(1.23, abs=0.03)


def test_5_7_rafale_centree_sur_le_vent_moyen(serie):
    assert np.abs(serie.mean(axis=0)).max() < 0.05                # m/s, pour 10 m/s de vent moyen


def test_5_7_composante_laterale_0_8_fois_la_longitudinale(serie):
    sigma_u, sigma_v = serie.std(axis=0)
    assert sigma_v / sigma_u == pytest.approx(0.8, rel=0.10)


def test_5_7_direction_instantanee_environ_4_degres_d_ecart_type(serie):
    direction = np.degrees(np.arctan2(serie[:, 1], 10.0 + serie[:, 0]))
    assert direction.std() == pytest.approx(4.0, abs=1.0)


def test_5_7_rafale_proportionnelle_a_l_exces_du_facteur():
    rafales = Rafales.depuis_graine(3)
    simple = rafales.rafale(123.0, VENT_NORD, 1.23)
    double = rafales.rafale(123.0, VENT_NORD, 1.46)
    assert double == pytest.approx(2.0 * simple, rel=1e-9)


def test_5_7_composantes_dans_l_axe_du_vent():
    """Vent tourné de 90° : la rafale tourne avec lui (longitudinale dans l'axe, latérale en travers)."""
    rafales = Rafales.depuis_graine(3)
    u, v = rafales.rafale(321.0, VENT_NORD, 1.23)
    n, e = rafales.rafale(321.0, np.array([0.0, 10.0]), 1.23)
    assert (n, e) == pytest.approx((-v, u), abs=1e-12)


@pytest.mark.parametrize("vent, facteur", [((0.0, 0.0), 1.23), ((10.0, 0.0), 1.0), ((10.0, 0.0), 0.8)])
def test_5_7_rafale_nulle_sans_vent_ou_sans_facteur(vent, facteur):
    rafale = Rafales.depuis_graine(3).rafale(50.0, np.array(vent), facteur)
    assert rafale.tolist() == [0.0, 0.0]


def test_5_7_le_fournisseur_donne_la_rafale_du_navire(fournisseur):
    f = fournisseur()
    assert np.hypot(*f("A", etat(), 100, reglages())[0].rafale) > 0.0
    assert f("A", etat(), 100, reglages(facteur_rafale=1.0))[0].rafale.tolist() == [0.0, 0.0]
    assert f("A", etat(), 100, reglages(vent_vitesse=0.0))[0].rafale.tolist() == [0.0, 0.0]


# --- § 4.8 : un générateur par sous-système et par navire ---------------------------------------------------------------
def test_4_8_rafale_fonction_pure_du_temps(fournisseur):
    """§ 5.7 : rejouée au bit près ; l'ordre des appels n'y change rien."""
    f = fournisseur()
    aller = rafales_navire(f, "A")
    retour = rafales_navire(f, "A", pas=range(2750, -1, -250))[::-1]
    assert aller.tobytes() == retour.tobytes()


def test_4_8_meme_graine_memes_rafales(fournisseur):
    assert rafales_navire(fournisseur(graine=7), "A").tobytes() == rafales_navire(fournisseur(graine=7), "A").tobytes()


def test_4_8_autre_graine_autres_rafales(fournisseur):
    assert not np.allclose(rafales_navire(fournisseur(graine=7), "A"), rafales_navire(fournisseur(graine=8), "A"))


def test_4_8_un_generateur_par_navire(fournisseur):
    f = fournisseur(noms=("A", "B"))
    assert not np.allclose(rafales_navire(f, "A"), rafales_navire(f, "B"))


def test_4_8_ajouter_un_navire_ne_change_pas_les_rafales_des_autres(fournisseur):
    seul = rafales_navire(fournisseur(noms=("A",)), "A")
    f = fournisseur(noms=("Z", "A", "B"))                 # autres navires, déclarés avant et après
    rafales_navire(f, "Z")                                # et leurs rafales lues d'abord
    assert rafales_navire(f, "A").tobytes() == seul.tobytes()


def test_4_8_ajouter_un_capteur_ne_change_pas_les_rafales(fournisseur):
    """Les tirages d'un autre sous-système du navire (capteur) ne déplacent pas ses rafales."""
    f = fournisseur()
    sans = rafales_navire(f, "A")
    x = etat()
    x.aleas = creer_aleas(7, "A", ["gps", "anemometre"])
    _, x.aleas = tirer_normale(x.aleas, "anemometre", 1000)
    avec = np.array([f("A", x, k, reglages())[0].rafale for k in range(0, 3000, 250)])
    assert avec.tobytes() == sans.tobytes()


def test_4_8_generateurs_independants_par_sous_systeme_et_par_navire():
    seul = creer_aleas(7, "A", ["gps"])
    deux = creer_aleas(7, "A", ["anemometre", "gps"])
    assert tirer_normale(seul, "gps", 8)[0].tolist() == tirer_normale(deux, "gps", 8)[0].tolist()
    assert tirer_normale(deux, "gps", 8)[0].tolist() != tirer_normale(deux, "anemometre", 8)[0].tolist()
    assert tirer_normale(seul, "gps", 8)[0].tolist() != tirer_normale(creer_aleas(7, "B", ["gps"]), "gps", 8)[0].tolist()
    # Tirer dans un sous-système n'avance pas l'autre.
    _, apres = tirer_normale(deux, "anemometre", 100)
    assert tirer_normale(apres, "gps", 8)[0].tolist() == tirer_normale(seul, "gps", 8)[0].tolist()


def test_4_8_etat_des_tirages_dans_l_etat_sauvegarde():
    """L'état des générateurs est dans `EtatNavire.aleas` : la copie reprend les tirages où ils en étaient."""
    x = etat()
    x.aleas = creer_aleas(7, "A", ["gps"])
    _, x.aleas = tirer_normale(x.aleas, "gps", 5)
    sauvegarde = x.copie()
    suite, x.aleas = tirer_normale(x.aleas, "gps", 5)
    assert x.empreinte() != sauvegarde.empreinte()        # l'empreinte voit l'état des tirages
    assert tirer_normale(sauvegarde.aleas, "gps", 5)[0].tolist() == suite.tolist()


def test_4_8_sauvegarde_et_restauration_sous_rafales_au_bit_pres(fournisseur):
    """§ 4.5 : sauvegarde puis restauration en cours de route sous vent à rafales, suite identique au bit près."""
    f = fournisseur()
    modele = modele_depuis_navire("ferry_cote_d_opale")
    monde = Monde(environnement=f, reglages_environnement=reglages())
    monde.ajouter_navire("A", modele, modele.etat_initial())
    for _ in range(50):
        monde.avancer()
    instantane = monde.instantane()
    for _ in range(50):
        monde.avancer()
    premiere = monde.etats["A"].empreinte()
    assert premiere != instantane["etats"]["A"].empreinte()        # le vent a bien déplacé le navire
    monde.restaurer(instantane)
    for _ in range(50):
        monde.avancer()
    assert monde.etats["A"].empreinte() == premiere

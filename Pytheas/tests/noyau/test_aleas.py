# ETDEL © 2026 — tests du noyau : générateurs aléatoires par sous-système et par navire (§ 4.8)
"""§ 4.8 : un générateur par sous-système et par navire, dérivé de la graine, du navire et du sous-système, jamais
partagé ; les états des générateurs font partie de l'état sauvegardé."""

from __future__ import annotations

import copy

import numpy as np

from pytheas.commun.aleas import creer_aleas, tirer_normale, tirer_uniforme
from pytheas.commun.types import EtatNavire

from .exercice_noyau import canon


def _suite(aleas, nom, taille=8):
    return tirer_normale(aleas, nom, taille)[0]


def test_ajouter_un_sous_systeme_ne_change_pas_les_autres():
    """« Ajouter un capteur ne change pas les rafales », quel que soit l'ordre de création."""
    seul = creer_aleas(7, "propre", ("rafales",))
    avec = creer_aleas(7, "propre", ("gps", "rafales", "loch"))
    assert np.array_equal(_suite(seul, "rafales"), _suite(avec, "rafales"))


def test_un_generateur_par_navire_par_sous_systeme_et_par_graine():
    reference = _suite(creer_aleas(7, "propre", ("rafales",)), "rafales")
    assert np.array_equal(reference, _suite(creer_aleas(7, "propre", ("rafales",)), "rafales"))
    assert not np.array_equal(reference, _suite(creer_aleas(7, "cible", ("rafales",)), "rafales"))
    assert not np.array_equal(reference, _suite(creer_aleas(8, "propre", ("rafales",)), "rafales"))
    assert not np.array_equal(reference, _suite(creer_aleas(7, "propre", ("gps",)), "gps"))


def test_tirer_ne_fait_avancer_que_son_generateur_sans_toucher_l_etat_recu():
    """Tirage pur : l'état reçu est intact, le nouvel état n'a fait avancer que le générateur tiré."""
    aleas = creer_aleas(7, "propre", ("rafales", "gps"))
    avant = canon(aleas)
    valeurs, apres = tirer_normale(aleas, "rafales", 3)
    assert canon(aleas) == avant
    assert canon(apres["gps"]) == canon(aleas["gps"]) and canon(apres["rafales"]) != canon(aleas["rafales"])
    assert np.array_equal(valeurs, tirer_normale(aleas, "rafales", 3)[0])
    uniformes = tirer_uniforme(aleas, "gps", 100)[0]
    assert np.all((uniformes >= 0.0) & (uniformes < 1.0))


def test_les_generateurs_sont_dans_l_etat_copie_et_son_empreinte():
    """L'état des générateurs suit la copie de l'état du navire (sauvegarde) et entre dans son empreinte."""
    aleas = creer_aleas(7, "propre", ("rafales",))
    etat = EtatNavire(np.zeros(6), np.zeros(6), np.zeros(0), {}, aleas)
    copie = etat.copie()
    assert copie.empreinte() == etat.empreinte() and copie.aleas is not etat.aleas
    attendu = _suite(copie.aleas, "rafales")
    _, etat.aleas = tirer_normale(etat.aleas, "rafales", 5)
    assert etat.empreinte() != copie.empreinte()
    assert np.array_equal(_suite(copy.deepcopy(copie.aleas), "rafales"), attendu)

# ETDEL © 2026 — tests du figeage sur contact (§ 5.10) : causes, priorité, bouée, navire figé, règle de dégagement
"""Examen des contacts (`serveur/contacts.py`) contre docs/10_physique.md § 5.10, « Figeage », « Bouée heurtée »,
« Navire figé » et « Reprise ». Port d'essai en mémoire (conftest) : la terre à l'Est, navires cap au Nord."""

from __future__ import annotations

import math

import numpy as np
import pytest

from pytheas.commun.types import EnvironnementLocal
from pytheas.serveur.contacts import ControleurContacts, GeometrieNavire

from .conftest import a_quai, fiche, masse, port_d_essai

NOM = "ferry_eflexer"
DEFENSE, QUAI, BOUEE = port_d_essai()
D, B = fiche(NOM)["dimensions"]["d"], fiche(NOM)["dimensions"]["B"]


def examiner(etats: dict, obstacles=(), hauteur: float = math.inf, liberes=frozenset(), pas: int = 7,
             navire: str = NOM):
    """(états changés, événements) de l'examen au début du pas : mêmes obstacles proches et même fond pour tous."""
    controleur = ControleurContacts({nom: GeometrieNavire.depuis_navire(fiche(navire)) for nom in etats})
    env = EnvironnementLocal(obstacles=tuple(obstacles), hauteurs_eau=np.full(5, float(hauteur)))
    return controleur.examiner(pas, etats, {nom: env for nom in etats}, liberes)


def cause(etats: dict, nom: str = "A", **examen) -> str | None:
    nouveaux, _ = examiner(etats, **examen)
    return nouveaux[nom].discrets["fige"]["cause"] if nom in nouveaux and "fige" in nouveaux[nom].discrets else None


# --- Causes ------------------------------------------------------------------------------------------------------------
def test_5_10_sans_contact_rien_ne_change():
    assert examiner({"A": a_quai(NOM, -5.0, u=3.0)}, (DEFENSE, QUAI, BOUEE), hauteur=30.0) == ({}, [])


def test_5_10_abordage_fige_les_deux_navires():
    etats = {"A": a_quai(NOM, 0.0, face=-300.0, u=4.0), "B": a_quai(NOM, 0.0, face=-300.0 + 0.9 * B)}
    nouveaux, _ = examiner(etats)
    assert {nom: e.discrets["fige"]["cause"] for nom, e in nouveaux.items()} == {"A": "abordage", "B": "abordage"}
    assert (nouveaux["A"].discrets["fige"]["objet"], nouveaux["B"].discrets["fige"]["objet"]) == ("B", "A")


@pytest.mark.parametrize("approche, attendu", ((0.45, "ouvrage"), (0.35, None)))
def test_5_10_ouvrage_sans_defense_touche_au_dessus_de_0_4_m_s(approche, attendu):
    assert cause({"A": a_quai(NOM, 0.01, face=0.0, n=150.0, v=approche)}, obstacles=(QUAI,)) == attendu


@pytest.mark.parametrize("ecrasement, attendu", ((0.5, None), (0.75, "defense")))
def test_5_10_defense_chargee_au_dela_de_son_energie_nominale(ecrasement, attendu):
    """E-Flexer, défense de 400 kJ et 0,7 m : ½·k·δ² vaut 204 kJ à 0,5 m et 459 kJ à 0,75 m."""
    assert cause({"A": a_quai(NOM, ecrasement)}, obstacles=(DEFENSE,)) == attendu


def test_5_10_le_critere_de_la_defense_est_en_energie_et_non_en_ecrasement():
    """Chalutier de 16 m (120 t) : ½·k·δ² n'atteint 400 kJ qu'à 0,82 m ; à 0,75 m la défense n'est pas surchargée."""
    k = min(DEFENSE.raideur, masse("peche_chalutier") * (2.0 * math.pi / 2.0) ** 2)
    assert 0.5 * k * 0.75 ** 2 < DEFENSE.energie_nominale
    assert cause({"A": a_quai("peche_chalutier", 0.75)}, obstacles=(DEFENSE,), navire="peche_chalutier") is None


@pytest.mark.parametrize("u", (0.0, 6.0))
def test_5_10_echouage_a_toute_vitesse(u):
    assert cause({"A": a_quai(NOM, 0.0, face=-300.0, u=u)}, hauteur=D - 0.1) == "echouage"
    assert cause({"A": a_quai(NOM, 0.0, face=-300.0, u=0.0)}, hauteur=D + 0.5) is None


def test_5_10_echouage_par_la_gite():
    """Hauteur sous quille moins ½·B·|sin φ| : 0,5 m sous la quille, perdus à 5° de gîte (1,21 m au bouchain)."""
    for gite, attendu in ((0.0, None), (math.radians(5.0), "echouage"), (-math.radians(5.0), "echouage")):
        assert cause({"A": a_quai(NOM, 0.0, face=-300.0, gite=gite)}, hauteur=D + 0.5) == attendu


def test_5_10_une_terre_a_une_hauteur_d_eau_nulle():
    assert cause({"A": a_quai(NOM, 0.0, face=-300.0)}, hauteur=0.0) == "echouage"


def test_5_10_priorite_des_causes():
    """Abordage, puis ouvrage, puis défense, puis échouage."""
    sur_defense = a_quai(NOM, 0.75)
    assert cause({"A": sur_defense}, obstacles=(DEFENSE,), hauteur=D - 0.1) == "defense"
    sur_quai = a_quai(NOM, 0.01, face=0.0, n=150.0, v=0.5)
    assert cause({"A": sur_quai}, obstacles=(QUAI,), hauteur=D - 0.1) == "ouvrage"
    aborde = {"A": sur_quai, "B": a_quai(NOM, 0.0, face=-0.9 * B, n=150.0)}
    assert cause(aborde, obstacles=(QUAI,), hauteur=D - 0.1) == "abordage"


def test_9_1_navire_de_trafic_a_quai_ni_fige_par_un_ouvrage_ni_exempte_du_reste():
    """0.31.0 (trafic à quai) : discrets["quai"] (posé à la main ici ; l'accostage le pose) : aucun ouvrage ne le
    fige, même au-delà de 0,4 m/s ; l'abordage et l'échouage le figent toujours."""
    sur_quai = a_quai(NOM, 0.01, face=0.0, n=150.0, v=0.5)
    sur_quai.discrets["quai"] = True
    assert cause({"A": sur_quai}, obstacles=(QUAI,)) is None
    assert cause({"A": sur_quai}, obstacles=(QUAI,), hauteur=D - 0.1) == "echouage"
    aborde = {"A": sur_quai, "B": a_quai(NOM, 0.0, face=-0.9 * B, n=150.0)}
    assert cause(aborde, obstacles=(QUAI,)) == "abordage"


# --- Bouée, navire figé, reprise ------------------------------------------------------------------------------------------
def test_5_10_bouee_heurtee_la_simulation_continue():
    etat = a_quai(NOM, 0.0, face=-200.0 + 0.4 * B, u=5.0)               # la bouée de (0, −200) sous la coque
    nouveaux, evenements = examiner({"A": etat}, obstacles=(BOUEE,))
    assert [(e["genre"], e["objet"], e["navire"]) for e in evenements] == [("bouee", "bouee", "A")]
    assert "fige" not in nouveaux["A"].discrets and np.array_equal(nouveaux["A"].nu, etat.nu)
    assert examiner(nouveaux, obstacles=(BOUEE,))[1] == []               # journalisé une fois, à l'entrée en contact


def test_5_10_navire_fige_garde_position_et_cap_vitesses_nulles():
    etat = a_quai(NOM, 0.01, face=0.0, n=150.0, u=1.0, v=0.5)
    nouveaux, evenements = examiner({"A": etat}, obstacles=(QUAI,), pas=42)
    fige = nouveaux["A"]
    assert np.array_equal(fige.eta, etat.eta) and not np.any(fige.nu)
    assert set(fige.discrets["fige"]) == {"cause", "objet", "pas", "n", "e", "vitesse_normale", "energie"}
    assert (fige.discrets["fige"]["objet"], fige.discrets["fige"]["pas"]) == ("quai", 42)
    assert fige.discrets["fige"]["vitesse_normale"] == pytest.approx(0.5)
    assert [(e["genre"], e["cause"], e["navire"], e["pas"]) for e in evenements] == [("figeage", "ouvrage", "A", 42)]


def test_5_10_regle_de_degagement():
    """Un contact présent à la libération ne refige pas tant qu'il n'a pas cessé ; un nouveau contact refige."""
    echoue = a_quai(NOM, 0.0, face=-300.0, u=2.0)
    libere, _ = examiner({"A": echoue}, hauteur=D - 0.1, liberes={"A"})
    assert "fige" not in libere["A"].discrets
    assert cause(libere, hauteur=D - 0.1) is None                        # toujours échoué, toujours libre
    sur_la_defense = a_quai(NOM, 0.75)
    sur_la_defense.discrets.update(libere["A"].discrets)
    assert cause({"A": sur_la_defense}, obstacles=(DEFENSE,), hauteur=D - 0.1) == "defense"
    a_flot, _ = examiner(libere, hauteur=D + 5.0)                        # le contact a cessé : la règle tombe
    assert cause(a_flot or libere, hauteur=D - 0.1) == "echouage"

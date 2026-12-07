# ETDEL © 2026 — tests des feux et des marques du trafic selon sa situation, la nuit et la visibilité (§ 9.3)
"""§ 9.3 : feux et marques du trafic (docs/50_postes.md) : règle de base, heure d'éclairage, pêche, navire figé."""

from __future__ import annotations

import pytest

from pytheas.serveur.feux_navire import NOMS_FEUX, feux_pnj, marques_pnj, situation_pnj
from pytheas.serveur.scenario.exercice import charger_exercice

from .conftest import BASSE_E, BASSE_N, E0, N0

MILLE = 1852.0
ROUTE = {"mat_avant", "mat_arriere", "cote_babord", "cote_tribord", "poupe"}
NUIT = 'debut = "2026-06-21T23:30:00Z"'          # zone d'essai par 6° W : minuit solaire
CREPUSCULE = 'debut = "2026-06-21T20:35:00Z"'     # soleil vers −3° : marques, pas de feux (décision ETDEL, 17/11/2026)
APRES_CREPUSCULE = 'debut = "2026-06-21T21:10:00Z"'   # soleil vers −7,6° : feux allumés
JOUR = 'debut = "2026-06-21T12:30:00Z"'          # midi solaire
# Marques, de haut en bas, une lettre par forme : B = boule (code des marques du protocole).


def allumes(masque, noms=NOMS_FEUX):
    return {nom for bit, nom in enumerate(noms) if masque >> bit & 1}


def feux_du_monde(monde, nom):
    return allumes(int(monde.etats[nom].discrets.get("feux") or 0), monde.noms_feux[nom])


# --- Règle de base -----------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("nuit, visibilite, eclaire", [
    (False, 10.0 * MILLE, False),        # de jour, par bonne visibilité : éteints
    (True, 10.0 * MILLE, True),          # du coucher au lever du soleil
    (False, 1.9 * MILLE, True),          # visibilité de moins de 2 milles
    (False, 2.0 * MILLE, False),         # 2 milles : pas « moins de »
])
def test_9_3_feux_de_route_la_nuit_et_par_visibilite_reduite(nuit, visibilite, eclaire):
    """§ 9.3 : feux allumés du coucher au lever du soleil et par visibilité de moins de 2 milles ; en route : feux de
    mât, de côté, de poupe, rien d'autre."""
    situation = situation_pnj(None, "", NOMS_FEUX)
    assert allumes(feux_pnj(NOMS_FEUX, situation, True, nuit, visibilite)) == (ROUTE if eclaire else set())


def test_9_3_navire_echoue_deux_rouges_mouillage_trois_boules():
    """§ 9.3 : échoué : deux feux rouges et feux de mouillage, trois boules ; feux de route éteints."""
    situation = situation_pnj({"cause": "echouage"}, "", NOMS_FEUX)
    feux = allumes(feux_pnj(NOMS_FEUX, situation, False, True, 10.0 * MILLE))
    assert feux == {"rouge_1", "rouge_3", "mouillage_avant", "mouillage_arriere"}
    assert marques_pnj(situation) == "BBB"


@pytest.mark.parametrize("cause", ["abordage", "ouvrage", "defense"])
def test_9_3_navire_fige_par_un_autre_contact_deux_rouges_deux_boules(cause):
    """§ 9.3 : figé par un autre contact : deux feux rouges, deux boules."""
    situation = situation_pnj({"cause": cause}, "", NOMS_FEUX)
    assert allumes(feux_pnj(NOMS_FEUX, situation, False, True, 10.0 * MILLE)) == {"rouge_1", "rouge_3"}
    assert marques_pnj(situation) == "BB"


def test_9_3_en_route_aucune_marque():
    assert marques_pnj(situation_pnj(None, "", NOMS_FEUX)) == ""


# --- Dans le monde : heure d'éclairage, pêche, échouage --------------------------------------------------------------------
def test_9_3_feux_du_trafic_selon_l_heure_d_eclairage(scenario):
    """§ 9.3 : la nuit se juge à l'heure d'éclairage (centre du soleil sous −6°), refaite à chaque pas : de jour
    éteints ; l'instructeur avance l'éclairage de 11 h : allumés au pas suivant ; retour : éteints."""
    monde = charger_exercice(scenario(simulation=JOUR)).monde
    monde.avancer()
    assert feux_du_monde(monde, "cible") == set()
    monde.regler_eclairage(11.0 * 3600.0, 0.0)
    monde.avancer()
    assert feux_du_monde(monde, "cible") == ROUTE
    monde.regler_eclairage(0.0, 0.0)
    monde.avancer()
    assert feux_du_monde(monde, "cible") == set()


def test_9_3_feux_du_trafic_de_nuit_a_l_heure_de_l_exercice(scenario):
    """§ 9.3 : exercice de nuit : feux de route dès le premier pas, sans ordre de personne."""
    monde = charger_exercice(scenario(simulation=NUIT)).monde
    monde.avancer()
    assert feux_du_monde(monde, "cible") == ROUTE


def test_9_3_feux_du_trafic_par_visibilite_reduite_de_jour(scenario):
    """§ 9.3 : de jour, par visibilité de moins de 2 milles : feux allumés."""
    monde = charger_exercice(scenario(simulation=JOUR, environnement="visibilite_milles = 1.0")).monde
    monde.avancer()
    assert feux_du_monde(monde, "cible") == ROUTE


def test_9_3_feux_du_trafic_entre_0_et_moins_6_degres(scenario):
    """§ 9.3 : soleil à −3° : éteints ; à −7° : allumés ; à −3° par visibilité de 1 mille : allumés."""
    for simulation, environnement, attendu in ((CREPUSCULE, "", set()), (APRES_CREPUSCULE, "", ROUTE),
                                               (CREPUSCULE, "visibilite_milles = 1.0", ROUTE)):
        monde = charger_exercice(scenario(simulation=simulation, environnement=environnement)).monde
        monde.avancer()
        assert feux_du_monde(monde, "cible") == attendu


def monde_de_peche(scenario):
    fiche = scenario(scenario.navire("chalut", modele="peche_chalutier", vitesse=4.0),
                     scenario.navire("ferry", e=E0 + 2000.0), simulation=NUIT)
    monde = charger_exercice(fiche).monde
    monde.avancer()
    return monde


def test_9_3_navire_de_peche_feux_et_marque_de_peche(scenario):
    """§ 9.3 : navire de pêche : feux et marques de pêche (les autres navires n'en portent pas)."""
    monde = monde_de_peche(scenario)
    feux = feux_du_monde(monde, "chalut")
    assert {"peche_vert", "peche_blanc", "cote_babord", "cote_tribord", "poupe"} <= feux
    assert monde.marques("chalut") != "" and monde.marques("ferry") == ""
    assert not any(nom.startswith("peche") for nom in feux_du_monde(monde, "ferry"))


def test_9_3_navire_de_peche_feu_de_mat_avant_allume(scenario):
    """§ 9.3 : pêche : feu de mât avant allumé."""
    assert "mat_avant" in feux_du_monde(monde_de_peche(scenario), "chalut")


def test_9_1_echouage_fige_le_navire_de_trafic_qui_porte_les_feux_de_l_echoue(scenario):
    """§ 9.1 : un échouage fige le navire de trafic (§ 5.10) ; § 9.3 : il porte alors les feux et marques de
    l'échoué. Pétrolier de 20,8 m de tirant d'eau posé sur la Basse de la Rade (7,7 m)."""
    monde = charger_exercice(scenario(scenario.navire(modele="kvlcc2", vitesse=8.0), simulation=NUIT)).monde
    monde.avancer()
    monde.deplacer("cible", BASSE_N, BASSE_E, 0.0, 4.0)
    for _ in range(5):
        monde.avancer()
    etat = monde.etats["cible"]
    assert etat.discrets["fige"]["cause"] == "echouage"
    position = (float(etat.eta[0]), float(etat.eta[1]))
    for _ in range(50):
        monde.avancer()
    assert (float(monde.etats["cible"].eta[0]), float(monde.etats["cible"].eta[1])) == position
    assert feux_du_monde(monde, "cible") == {"rouge_1", "rouge_3", "mouillage_avant", "mouillage_arriere"}
    assert monde.marques("cible") == "BBB"

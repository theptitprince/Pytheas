# ETDEL © 2026 — tests du scénario : situation de départ sans mission, format lu, refus en clair (§ 10.1, § 2)
"""§ 10.1 (docs/50_postes.md) et § 2 principe 9 (docs/00_cadre.md) : un scénario n'est qu'une situation de départ."""

from __future__ import annotations

import ast
import math
from pathlib import Path

import numpy as np
import pytest

import pytheas
from pytheas.commun.bibliotheque import ErreurBibliotheque, lire_scenario
from pytheas.serveur.scenario.exercice import charger_exercice

from .conftest import BASSE_E, BASSE_N, PROPRE_E, PROPRE_N, E0, N0, NOEUD

RACINE = Path(pytheas.__file__).resolve().parent
ESSAI = RACINE / "banc_essais" / "scenarios" / "essai_cote_d_opale_petits_fonds.toml"


# --- Format lu ---------------------------------------------------------------------------------------------------------
def test_10_1_situation_de_depart_lue(scenario, zone):
    """§ 10.1 : [simulation] zone, graine, début ; [environnement] ; [[navires]] modèle, position WGS84, cap vrai,
    vitesse : l'exercice porte cette situation, au pas 0, sans rien de plus."""
    fiche = scenario(scenario.navire("cible", cap=90.0, vitesse=12.0), simulation='debut = "2026-03-01T06:00:00+01:00"',
                     environnement="vent_noeuds = 20.0\nvent_direction_deg = 270.0\ncourant_noeuds = 1.5\n"
                                   "courant_direction_deg = 45.0\nvisibilite_milles = 3.0")
    exercice = charger_exercice(fiche)
    monde = exercice.monde
    assert exercice.zone.nom == zone.nom and exercice.graine == 20261110 and monde.numero_pas == 0
    assert exercice.debut.isoformat() in ("2026-03-01T05:00:00+00:00", "2026-03-01T06:00:00+01:00")
    assert exercice.debut.timestamp() == 1772341200.0                  # 2026-03-01 05:00 UTC
    r = monde.reglages_environnement
    assert (r.vent_vitesse, r.vent_direction) == pytest.approx((20.0 * NOEUD, math.radians(270.0)))
    assert (r.courant_vitesse, r.courant_direction) == pytest.approx((1.5 * NOEUD, math.radians(45.0)))
    assert r.visibilite == pytest.approx(3.0 * 1852.0)
    assert list(exercice.navires) == ["cible"] and exercice.navires["cible"].modele_bibliotheque == "ferry_cote_d_opale"
    etat = monde.etats["cible"]
    assert (float(etat.eta[0]), float(etat.eta[1])) == pytest.approx((N0, E0), abs=0.01)
    assert float(etat.nu[0]) == pytest.approx(12.0 * NOEUD)


def test_4_7_cap_grille_egale_cap_vrai_moins_convergence(scenario, zone):
    """§ 4.7 : ψ_g = ψ − γ ; le cap vrai du scénario devient un cap grille par la convergence au point de départ
    (Ouest du méridien central : γ < 0, donc ψ_g > ψ)."""
    exercice = charger_exercice(scenario(scenario.navire(cap=45.0)))
    lat, lon = scenario.wgs(N0, E0)
    gamma = float(zone.plan.convergence(lat, lon))
    assert gamma < 0.0
    assert math.degrees(float(exercice.monde.etats["cible"].eta[5])) == pytest.approx(45.0 - gamma, abs=1e-9)


def test_10_1_defauts_du_scenario(scenario):
    """§ 10.1 : accélération 1, pas de pause, environnement calme et défauts écrits seulement hors défaut."""
    donnees = lire_scenario(scenario())
    assert donnees["simulation"]["acceleration"] == 1.0 and donnees["simulation"]["pause"] is False
    assert donnees["environnement"]["vent_noeuds"] == 0.0 and donnees["environnement"]["courant_noeuds"] == 0.0
    assert "nuages" not in donnees["environnement"] and "pluie" not in donnees["environnement"]


def test_10_1_un_scenario_peut_n_avoir_que_du_trafic(scenario):
    """§ 9 : tout navire sans cabine est un navire de trafic ; le choix se fait à l'exercice."""
    exercice = charger_exercice(scenario(scenario.navire("a"), scenario.navire("b", e=E0 + 2000.0)))
    assert exercice.navire_joue == "" and exercice.monde.pnj == {"a", "b"}
    assert all(exercice.monde.est_cinematique(nom) for nom in ("a", "b"))


@pytest.mark.lent
def test_10_1_scenario_d_essai_petits_fonds_se_charge():
    """Le scénario d'essai du banc se charge : Côte d'Opale joué, 12 nœuds, en zone d'essai."""
    exercice = charger_exercice(ESSAI)
    assert exercice.navire_joue == "propre" and exercice.zone.nom
    etat = exercice.monde.etats["propre"]
    assert float(etat.nu[0]) == pytest.approx(12.0 * NOEUD, rel=1e-6)
    assert (float(etat.eta[0]), float(etat.eta[1])) == pytest.approx((PROPRE_N, PROPRE_E), abs=0.05)
    assert not exercice.monde.pnj


def test_10_1_scenario_d_essai_petits_fonds_se_lit():
    """Version rapide : la fiche du scénario d'essai est au format 1 et passe tous les contrôles de lecture."""
    donnees = lire_scenario(ESSAI)
    assert donnees["simulation"]["zone"] == "essai" and donnees["navires"][0]["modele"] == "ferry_cote_d_opale"


# --- Refus en clair ------------------------------------------------------------------------------------------------------
def test_10_1_zone_inconnue_refusee_en_clair(scenario):
    with pytest.raises(ErreurBibliotheque, match="zone_qui_n_existe_pas"):
        charger_exercice(scenario(zone_nom="zone_qui_n_existe_pas"))


def test_10_1_navire_inconnu_refuse_en_clair(scenario):
    with pytest.raises(ErreurBibliotheque, match="navire_qui_n_existe_pas"):
        charger_exercice(scenario(scenario.navire(modele="navire_qui_n_existe_pas")))


def test_10_1_position_hors_zone_refusee_en_clair(scenario):
    """Emprise de la zone d'essai : ±12 km ; navire posé à 20 km."""
    with pytest.raises(ErreurBibliotheque, match=r"cible.*hors de l'emprise"):
        charger_exercice(scenario(scenario.navire(n=N0 + 28000.0)))


def test_10_1_navire_echoue_au_depart_refuse_en_clair(scenario):
    """Pétrolier de 20,8 m de tirant d'eau sur la Basse de la Rade (7,7 m)."""
    with pytest.raises(ErreurBibliotheque, match=r"cible.*échoué"):
        charger_exercice(scenario(scenario.navire(modele="kvlcc2", n=BASSE_N, e=BASSE_E)))


@pytest.mark.parametrize("cle, valeur", [("lat", 95.0), ("cap_vrai_deg", 360.0), ("vitesse_noeuds", -1.0)])
def test_10_1_valeur_hors_domaine_refusee_et_nommee(scenario, cle, valeur):
    valeurs = {"lat": 45.93, "lon": -6.1, "cap_vrai_deg": 0.0, "vitesse_noeuds": 5.0, cle: valeur}
    fiche = scenario('[[navires]]\nnom = "cible"\nmodele = "ferry_cote_d_opale"\njoue = false\nregime = "autopropulsion"\n'
                     + "".join(f"{nom} = {v!r}\n" for nom, v in valeurs.items()))
    with pytest.raises(ErreurBibliotheque, match=cle):
        lire_scenario(fiche)


def test_10_1_format_inconnu_refuse(scenario, tmp_path):
    fiche = scenario()
    fiche.write_text(fiche.read_text(encoding="utf-8").replace("format = 1", "format = 2"), encoding="utf-8")
    with pytest.raises(ErreurBibliotheque, match="format"):
        lire_scenario(fiche)


# --- Pas de mission ------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("ou, cle", [
    ("simulation", 'mission = "Accoster au poste 3"'), ("simulation", 'objectif = "Arriver avant 10 h"'),
    ("simulation", "score = 100"), ("navires", 'mission = "Suivre le chenal"'), ("navires", "panne_a_s = 120.0"),
    ("navires", 'declencheur = "position"'), ("environnement", "vent_a_s = 600.0"),
])
def test_10_1_aucun_champ_de_mission_dans_les_sections(scenario, ou, cle):
    """§ 10.1 : aucun objectif, score, texte de mission ni déclencheur programmé : refusé, clé nommée."""
    arguments = {"simulation": cle} if ou == "simulation" else {"environnement": cle} if ou == "environnement" else {}
    navires = (scenario.navire(suite=cle),) if ou == "navires" else ()
    with pytest.raises(ErreurBibliotheque, match=cle.split(" = ")[0]):
        lire_scenario(scenario(*navires, **arguments))


@pytest.mark.parametrize("section", [
    '[mission]\ntexte = "Accoster au poste 3"\n', '[objectifs]\nscore = 100\n',
    '[[declencheurs]]\nheure_s = 600.0\naction = "panne_barre"\n', '[[evenements]]\nheure_s = 60.0\n',
])
def test_10_1_aucune_section_de_mission_a_la_racine(scenario, section):
    """§ 10.1, § 2 principe 9 : un scénario n'est qu'une situation de départ : aucune section de mission, d'objectif
    ni de déclencheur n'est acceptée."""
    with pytest.raises(ErreurBibliotheque):
        lire_scenario(scenario(tete=section))


def test_10_1_l_exercice_ne_porte_ni_mission_ni_declencheur(scenario):
    """§ 10.1 : l'exercice construit ne porte que la situation de départ : rien qui ressemble à une mission."""
    exercice = charger_exercice(scenario())
    interdits = ("mission", "objectif", "score", "declench", "trigger")
    champs = list(vars(exercice)) + list(vars(exercice.monde))
    assert not [champ for champ in champs if any(mot in champ.lower() for mot in interdits)]


# --- Trafic uniquement simulé ---------------------------------------------------------------------------------------------
def test_9_trafic_uniquement_simule_aucune_entree_reseau_ni_flux_ais():
    """§ 9 : le trafic est uniquement simulé : le trafic et le scénario n'ouvrent ni réseau, ni port série, ni fichier
    de flux, et ne décodent aucune trame AIS (pas de chemin d'entrée d'un flux réel)."""
    interdits = {"socket", "asyncio", "serial", "urllib", "http", "requests", "websockets", "pyais", "ssl", "selectors"}
    for dossier in ("trafic", "scenario"):
        for fichier in (RACINE / "serveur" / dossier).rglob("*.py"):
            source = fichier.read_text(encoding="utf-8")
            importes = set()
            for noeud in ast.walk(ast.parse(source)):
                if isinstance(noeud, ast.Import):
                    importes |= {alias.name.split(".")[0] for alias in noeud.names}
                elif isinstance(noeud, ast.ImportFrom) and noeud.module:
                    importes.add(noeud.module.split(".")[0])
                    importes |= {mot for mot in noeud.module.split(".") if mot in ("nmea", "ais", "reseau")}
            assert not importes & (interdits | {"nmea", "ais", "reseau"}), f"{fichier.name} : {importes}"
            assert "AIVDM" not in source and "VDM" not in source, fichier.name


# --- Déterminisme --------------------------------------------------------------------------------------------------------
def test_4_8_meme_scenario_meme_monde_au_bit_pres(scenario):
    """§ 4.8 : même scénario (même graine), mêmes états au bit près après 500 pas, vent et route compris."""
    (lat, lon) = scenario.wgs(N0 + 1500.0, E0 + 1500.0)
    table = (f'[navires.route]\nvitesse_noeuds = 14.0\nfin = "boucler"\n[[navires.route.points]]\nlat = {lat!r}\n'
             f"lon = {lon!r}\n[[navires.route.points]]\nlat = {scenario.wgs(N0, E0)[0]!r}\nlon = {scenario.wgs(N0, E0)[1]!r}\n")
    fiche = scenario(scenario.navire("a", suite=table), scenario.navire("b", modele="peche_chalutier", e=E0 + 3000.0),
                     environnement="vent_noeuds = 30.0\nvent_direction_deg = 200.0")

    def essai():
        monde = charger_exercice(fiche).monde
        for _ in range(500):
            monde.avancer()
        return monde.etats
    un, deux = essai(), essai()
    for nom in ("a", "b"):
        assert un[nom].eta.tobytes() == deux[nom].eta.tobytes() and un[nom].nu.tobytes() == deux[nom].nu.tobytes()
        assert un[nom].discrets == deux[nom].discrets
    assert np.abs(un["b"].eta[3:5]).max() > 0.0                        # la mer du vent fait bien bouger le chalutier

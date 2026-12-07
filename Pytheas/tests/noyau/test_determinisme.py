# ETDEL © 2026 — tests du noyau : déterminisme, sauvegarde et restauration, ordres journalisés (§ 4.5, § 4.8)
"""§ 4.8 : pas fixe de 20 ms ; mêmes conditions et mêmes commandes, même trajectoire au bit près ; commandes
appliquées au début d'un pas et journalisées avec son numéro. § 4.5, test obligatoire : sauvegarde puis restauration
en cours de route, suite identique au bit près."""

from __future__ import annotations

import ast

import pytest

from pytheas.commun.types import ReglagesEnvironnement
from pytheas.serveur import monde as module_monde
from pytheas.serveur.monde import PAS_NOMINAL, Monde

from .exercice_noyau import DUREE, GRAINE, SCRIPT, deposer, derouler, empreinte_monde, monde_essai


def test_pas_fixe_de_20_ms():
    assert PAS_NOMINAL == 0.02
    assert Monde().dt == 0.02


def test_heure_de_simulation_numero_du_pas_fois_dt():
    """§ 4.4 : l'heure de simulation est le numéro du pas × dt, sans cumul d'arrondis."""
    monde = Monde()
    for pas in range(1, 1001):
        monde.avancer()
        assert monde.numero_pas == pas and monde.heure == pas * 0.02


def test_deux_lancements_meme_empreinte():
    """Deux lancements du même exercice (vent, rafales, courant, mêmes ordres aux mêmes pas) : même empreinte d'état
    à chaque pas."""
    premier, second = derouler(monde_essai()), derouler(monde_essai())
    assert len(premier) == DUREE and premier == second
    assert len(set(premier)) == DUREE                       # le monde a bougé à chaque pas


def test_l_empreinte_voit_la_graine_et_les_ordres():
    """Garde du test précédent : une autre graine (rafales) ou un ordre donné un pas plus tard changent l'empreinte."""
    reference = derouler(monde_essai())[-1]
    assert derouler(monde_essai(graine=GRAINE + 1))[-1] != reference
    decale = tuple((pas + 1 if pas == 40 else pas, genre, arguments) for pas, genre, arguments in SCRIPT)
    assert derouler(monde_essai(), script=decale)[-1] != reference


def test_sauvegarde_puis_restauration_suite_identique():
    """§ 4.5, test obligatoire : instantané pris en cours de route (renversement de marche et rampe de vent en cours,
    ordre déposé pas encore appliqué), suite jouée, restauration, suite rejouée : mêmes empreintes à chaque pas, mêmes
    journaux, et les mêmes que sans interruption."""
    reference = derouler(monde_essai())
    monde = monde_essai()
    debut = derouler(monde, 170)
    deposer(monde)                                          # ordre du pas 170 en attente dans l'instantané
    instantane = monde.instantane()
    monde.avancer()
    suite = [empreinte_monde(monde), *derouler(monde)]
    journal = [(e.numero_pas, e.navire, dict(e.ordres)) for e in monde.journal]
    journal_environnement = list(monde.journal_environnement)
    assert debut + suite == reference

    monde.restaurer(instantane)
    assert monde.numero_pas == 170 and empreinte_monde(monde) == debut[-1]
    assert all(e.numero_pas < 170 for e in monde.journal)
    monde.avancer()
    assert [empreinte_monde(monde), *derouler(monde)] == suite
    assert [(e.numero_pas, e.navire, dict(e.ordres)) for e in monde.journal] == journal
    assert monde.journal_environnement == journal_environnement


def test_l_instantane_est_independant_du_monde():
    """Un instantané ne bouge pas quand le monde continue : le restaurer deux fois redonne la même suite."""
    monde = monde_essai()
    derouler(monde, 60)
    instantane = monde.instantane()
    suites = []
    for _ in range(2):
        monde.restaurer(instantane)
        suites.append(derouler(monde, 120))
    assert suites[0] == suites[1]


def test_ordre_applique_au_debut_du_pas_suivant_et_journalise():
    """Un ordre reçu n'a aucun effet avant le pas suivant ; il est appliqué au début de ce pas (la barre réelle a
    bougé dès la fin du pas) et journalisé avec son numéro."""
    monde, temoin = monde_essai(("kvlcc2",)), monde_essai(("kvlcc2",))
    for _ in range(25):
        monde.avancer()
        temoin.avancer()
    journal_avant = len(monde.journal)
    monde.recevoir("kvlcc2", {"barre": 0.3})
    assert len(monde.journal) == journal_avant
    assert monde.commandes["kvlcc2"].valeur("barre") == 0.0
    assert empreinte_monde(monde) == empreinte_monde(temoin)          # rien n'a changé avant le pas

    monde.avancer()
    temoin.avancer()
    entree = monde.journal[-1]
    assert len(monde.journal) == journal_avant + 1
    assert (entree.numero_pas, entree.navire, dict(entree.ordres)) == (25, "kvlcc2", {"barre": 0.3})
    assert monde.commandes["kvlcc2"].valeur("barre") == 0.3
    indice = monde.modeles["kvlcc2"].variables.index("barre_reelle_0")
    assert monde.etats["kvlcc2"].actionneurs[indice] > 0.0 == temoin.etats["kvlcc2"].actionneurs[indice]


def test_ordre_donne_un_pas_plus_tard_journalise_un_pas_plus_tard():
    monde = monde_essai(("kvlcc2",))
    for _ in range(26):
        monde.avancer()
    monde.recevoir("kvlcc2", {"regime": 0.5})
    monde.avancer()
    assert monde.journal[-1].numero_pas == 26


def test_reglage_d_environnement_journalise_avec_son_pas():
    """Les réglages de l'instructeur suivent la règle des ordres : acceptés au début du pas suivant, journalisés avec
    son numéro."""
    monde = monde_essai(("kvlcc2",))
    for _ in range(10):
        monde.avancer()
    reglage = ReglagesEnvironnement(vent_vitesse=5.0, vent_direction=1.0)
    monde.regler_environnement(reglage)
    assert monde.journal_environnement == []
    monde.avancer()
    assert monde.journal_environnement == [(10, reglage)]


def test_rejeu_du_journal_au_bit_pres():
    """Rejouer, sur un monde neuf, chaque ordre et chaque réglage du journal juste avant le pas qu'il porte redonne
    la trajectoire au bit près."""
    joue = monde_essai()
    reference = derouler(joue)
    assert len(joue.journal) >= len(SCRIPT) and joue.journal_environnement

    rejoue = monde_essai()                                  # ses ordres de départ (pas 0) sont déjà déposés
    empreintes = []
    while rejoue.numero_pas < DUREE:
        pas = rejoue.numero_pas
        for entree in joue.journal:
            if entree.numero_pas == pas and pas > 0:
                rejoue.recevoir(entree.navire, entree.ordres)
        for pas_reglage, reglage in joue.journal_environnement:
            if pas_reglage == pas:
                rejoue.regler_environnement(reglage)
        rejoue.avancer()
        empreintes.append(empreinte_monde(rejoue))
    assert empreintes == reference


@pytest.mark.lent
def test_independance_de_pythonhashseed(python_neuf):
    """Même empreinte finale dans des processus neufs lancés avec des PYTHONHASHSEED différents, et la même que dans
    ce processus (rejeu au bit près sur la même machine)."""
    empreintes = {graine: python_neuf("-m", "noyau.exercice_noyau", PYTHONHASHSEED=graine)
                  for graine in ("0", "1", "20261110")}
    assert set(empreintes.values()) == {derouler(monde_essai())[-1]}, empreintes


def test_ni_parallel_ni_fastmath(racine):
    """§ 4.8 : pas de `parallel` ni de `fastmath` dans le cœur (`pytheas/serveur`, `pytheas/commun`)."""
    fautifs = []
    for dossier in ("serveur", "commun"):
        for fichier in (racine / "pytheas" / dossier).rglob("*.py"):
            for noeud in ast.walk(ast.parse(fichier.read_text(encoding="utf-8"))):
                if isinstance(noeud, ast.keyword) and noeud.arg in ("parallel", "fastmath") and not (
                        isinstance(noeud.value, ast.Constant) and noeud.value.value is False):
                    fautifs.append(f"{fichier.relative_to(racine)}:{noeud.value.lineno}")
    assert not fautifs


def test_le_monde_ne_lit_pas_l_horloge():
    """§ 2 et § 4.8 : le monde avance au numéro de pas, jamais à l'horloge du PC."""
    arbre = ast.parse(open(module_monde.__file__, encoding="utf-8").read())
    importes = {alias.name.split(".")[0] for noeud in ast.walk(arbre) if isinstance(noeud, ast.Import)
                for alias in noeud.names}
    importes |= {noeud.module.split(".")[0] for noeud in ast.walk(arbre)
                 if isinstance(noeud, ast.ImportFrom) and noeud.module}
    assert not importes & {"time", "datetime", "random", "asyncio"}

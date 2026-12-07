# ETDEL © 2026 — tests du noyau : contrat des modules de forces et registre (§ 4.5)
"""§ 4.5 : fonctions pures, aucun état évolutif dans `self`, ordre d'évaluation du registre."""

from __future__ import annotations

import copy
import importlib
import importlib.util

import numpy as np
import pytest

from pytheas.commun.bibliotheque import lire_navire
from pytheas.commun.chemins import RACINE_NAVIRES
from pytheas.commun.types import DDL_3, Commandes, EnvironnementLocal, ModuleBase
from pytheas.serveur.integrateur import MassesNavire, ModeleNavire, evaluer, pas_rk4
from pytheas.serveur.navire import creer_modules, ddl_navire, modele_depuis_navire
from pytheas.serveur.physique import FICHIERS_MODULES, ORDRE_MODULES, ordonner
from pytheas.serveur.physique.machine import avec_machine_dynamique, etablir_machine

from .exercice_noyau import NAVIRES, canon, contexte_initial, ordres_developpes

# § 4.5 : « petits fonds → machine → hélices → safrans → coque → berge → propulseurs latéraux → vent → roulis →
# mouillage → contacts ».
ORDRE_CONSIGNE = ("petits_fonds", "machine", "helices", "safrans", "coque", "berge", "propulseurs_lateraux", "vent",
                  "roulis", "mouillage", "contacts")
BIBLIOTHEQUE = tuple(sorted(dossier.name for dossier in RACINE_NAVIRES.iterdir()
                            if (dossier / "navire.toml").is_file()))
# Ordres essayés tour à tour ; ceux que le navire n'a pas sont ignorés par ses modules.
ORDRES = (
    {"barre": 0.3, "regime": 1.0, "pas": 0.6, "propulseur": 0.5},
    {"barre": -0.4, "regime": -0.5, "pas": -0.5, "propulseur": -1.0},
    {"barre": 0.0, "regime": 0.0, "pas": 0.0, "propulseur": 0.0},
)


def _situation(navire: str):
    """Navire de la bibliothèque tel que le jeu le construit, en route avec dérive, giration et gîte, sur petits
    fonds, sous vent, rafale et courant."""
    donnees = avec_machine_dynamique(lire_navire(navire))
    ddl = ddl_navire(donnees)
    modele = modele_depuis_navire(donnees, ddl)
    cmd = Commandes(ordres_developpes(modele, ORDRES[0]))
    etat = modele.etat_initial(eta=(10.0, -20.0, 0.0, 0.03, 0.0, 0.7), nu=(4.0, -0.5, 0.0, 0.01, 0.0, 0.004))
    etat = etablir_machine(modele, etat, cmd)
    env = EnvironnementLocal(hauteurs_eau=np.full(5, 1.5 * donnees["dimensions"]["d"]),
                             courant=np.tile([0.4, -0.3, 0.0], (3, 1)), vent_vrai_10m=np.array([-12.0, 6.0]),
                             rafale=np.array([1.5, -2.0]))
    return modele, etat, cmd, env


def test_ordre_du_registre():
    """§ 4.5 : l'ordre d'évaluation est celui de la consigne."""
    assert ORDRE_MODULES == ORDRE_CONSIGNE


@pytest.mark.parametrize("navire", BIBLIOTHEQUE)
def test_modules_assembles_dans_l_ordre_du_registre(navire):
    """§ 4.5 : les modules d'un navire sont évalués dans l'ordre du registre, chacun une fois."""
    noms = [module.nom for module in creer_modules(avec_machine_dynamique(lire_navire(navire)))]
    assert noms == [nom for nom in ORDRE_MODULES if nom in noms]
    assert len(set(noms)) == len(noms)


def test_registre_refuse_inconnu_et_doublon():
    """§ 4.5 : l'ordre ne se devine pas (module hors registre, module en double, désactivation inconnue)."""
    class Module(ModuleBase):
        def __init__(self, nom):
            self.nom = nom

    with pytest.raises(ValueError):
        ordonner([Module("inconnu")])
    with pytest.raises(ValueError):
        ordonner([Module("coque"), Module("coque")])
    with pytest.raises(ValueError):
        ordonner([Module("coque")], desactives=("inconnu",))
    assert [m.nom for m in ordonner([Module("vent"), Module("coque"), Module("machine")])] == \
        ["machine", "coque", "vent"]


def test_chaque_fichier_de_module_definit_creer():
    """§ 4.5 : chaque fichier de module définit `creer(donnees)` (un module pas encore écrit est sauté)."""
    assert set(FICHIERS_MODULES) == set(ORDRE_MODULES)
    for nom, fichier in FICHIERS_MODULES.items():
        chemin = f"pytheas.serveur.physique.{fichier}"
        if importlib.util.find_spec(chemin) is not None:
            assert callable(getattr(importlib.import_module(chemin), "creer", None)), nom


@pytest.mark.parametrize("navire", NAVIRES)
def test_chaque_module_se_desactive_par_configuration(navire):
    """§ 4.5 : chaque module peut être désactivé par configuration."""
    donnees = avec_machine_dynamique(lire_navire(navire))
    ddl = ddl_navire(donnees)
    presents = [module.nom for module in modele_depuis_navire(donnees, ddl).modules]
    for nom in presents:
        restants = [module.nom for module in modele_depuis_navire(donnees, ddl, desactives=(nom,)).modules]
        assert restants == [autre for autre in presents if autre != nom]


@pytest.mark.parametrize("navire", BIBLIOTHEQUE)
def test_fonctions_pures(navire):
    """§ 4.5 : `efforts`, `derivees` et `maj_discrete` appelées deux fois rendent la même chose, publient la même
    chose dans ctx, et laissent intacts l'état, les commandes, l'environnement et le module."""
    modele, etat, cmd, env = _situation(navire)
    etat_avant, env_avant, cmd_avant = etat.empreinte(), canon(env), canon(cmd)
    modules_avant = [canon(module) for module in modele.modules]

    ctx = contexte_initial(modele, etat, env)
    for module in modele.modules:
        ctx_1, ctx_2 = copy.deepcopy(ctx), copy.deepcopy(ctx)
        efforts_1 = module.efforts(etat, env, cmd, ctx_1)
        efforts_2 = module.efforts(etat, env, cmd, ctx_2)
        assert len(efforts_1) == 6, module.nom
        assert canon(tuple(efforts_1)) == canon(tuple(efforts_2)), f"efforts de {module.nom}"
        assert canon(ctx_1) == canon(ctx_2), f"ctx publié par {module.nom}"
        ctx = ctx_1
    for module in modele.modules:
        derivees_1 = module.derivees(etat, cmd, copy.deepcopy(ctx))
        derivees_2 = module.derivees(etat, cmd, copy.deepcopy(ctx))
        assert len(derivees_1) == len(module.variables), f"dérivées de {module.nom}"
        assert canon(np.asarray(derivees_1, dtype=float)) == canon(np.asarray(derivees_2, dtype=float)), module.nom
    for module in modele.modules:
        if module.a_des_discrets:
            discrets_1 = module.maj_discrete(etat, cmd, copy.deepcopy(ctx))
            discrets_2 = module.maj_discrete(etat, cmd, copy.deepcopy(ctx))
            assert canon(discrets_1) == canon(discrets_2), f"états discrets de {module.nom}"

    assert etat.empreinte() == etat_avant, "état modifié par un module"
    assert canon(env) == env_avant and canon(cmd) == cmd_avant
    for module, avant in zip(modele.modules, modules_avant):
        assert canon(module) == avant, f"{module.nom} a changé (état gardé dans self)"


@pytest.mark.parametrize("navire", BIBLIOTHEQUE)
def test_aucun_etat_dans_self_apres_une_simulation(navire):
    """§ 4.5 : après des centaines de pas sous des ordres qui changent (renversement de marche compris), les modules
    n'ont pas changé, l'état de départ non plus, et le même départ redonne la même arrivée au bit près."""
    modele, depart, _, env = _situation(navire)
    depart_avant = depart.empreinte()
    modules_avant = [canon(module) for module in modele.modules]

    def simuler():
        etat = depart
        for pas in range(300):
            cmd = Commandes(ordres_developpes(modele, ORDRES[pas // 100]))
            etat = pas_rk4(modele, etat, cmd, env, 0.02)
        return etat.empreinte()

    arrivee = simuler()
    assert depart.empreinte() == depart_avant, "pas_rk4 a modifié l'état reçu"
    for module, avant in zip(modele.modules, modules_avant):
        assert canon(module) == avant, f"{module.nom} a changé (état gardé dans self)"
    assert simuler() == arrivee
    assert arrivee != depart_avant


def test_efforts_de_tous_les_modules_avant_les_derivees():
    """§ 4.5 : à chaque évaluation, tous les modules publient leurs efforts, puis leurs dérivées : `derivees` d'un
    module lit ce que publie un module suivant."""
    class Premier(ModuleBase):
        nom, variables = "machine", ("x",)

        def derivees(self, etat, cmd, ctx):
            return np.array([ctx["publie_par_le_suivant"]])

    class Suivant(ModuleBase):
        nom = "vent"

        def efforts(self, etat, env, cmd, ctx):
            ctx["publie_par_le_suivant"] = 42.0
            return super().efforts(etat, env, cmd, ctx)

    masses = MassesNavire.depuis(1.0, (0.0, 0.0, 0.0), np.eye(3))
    modele = ModeleNavire(masses, ordonner([Suivant(), Premier()]), DDL_3)
    derivee, _ = evaluer(modele, modele.etat_initial(), Commandes(), EnvironnementLocal())
    assert derivee[12] == 42.0


def test_variable_d_actionneur_declaree_deux_fois_refusee():
    """§ 4.5 : chaque composante de `actionneurs` appartient à un seul module."""
    class A(ModuleBase):
        nom, variables = "machine", ("x",)

    class B(ModuleBase):
        nom, variables = "safrans", ("x",)

    with pytest.raises(ValueError):
        ModeleNavire(MassesNavire.depuis(1.0, (0.0, 0.0, 0.0), np.eye(3)), [A(), B()], DDL_3)

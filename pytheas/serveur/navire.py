# ETDEL © 2026 — assemblage d'un navire : modèle (masses, masses ajoutées, modules) à partir de navire.toml
"""Construit le `ModeleNavire` d'un navire de la bibliothèque.

Les modules sont créés par la fonction `creer(donnees)` de leur fichier (registre `pytheas.serveur.physique`),
dans l'ordre du registre ; un fichier de module absent ou un équipement absent du navire est simplement sauté.
La matrice de masse ajoutée vient de [coque] (m′_x, m′_y, J′_z du MMG), redimensionnée par ½ρ·Lpp²·d et
½ρ·Lpp⁴·d. Le modèle garde aussi les noms des hélices et des propulseurs latéraux de navire.toml (0.5.0 :
`bibliotheque.noms_helices`, `bibliotheque.noms_propulseurs`), des hélices à pas variable et des safrans (0.6.0 :
`bibliotheque.noms_helices_pas_variable`, `bibliotheque.noms_safrans`), d'où le monde et le serveur tirent les
commandes regime_<nom>, pas_<nom>, drapeau_<nom>, barre_<nom> et propulseur_<nom> (`pytheas.serveur.commandes`).

Degrés de liberté (J3) : `modele_depuis_navire` intègre en 3DDL par défaut (banc d'essais J1 et J4, valeurs publiées
en 3DDL) ; le jeu passe ceux du navire, `ddl_navire` ([roulis] ddl de navire.toml : 4 pour un navire joué qui a ses
données de roulis, 3 sinon). Sans le roulis parmi les degrés actifs, le module roulis est désactivé : le calcul est
celui de la 0.8.0, au bit près. Avec [roulis], M_A reçoit aussi J_xx (M_A[3, 3]) et le couplage embardée-roulis de la
masse ajoutée latérale, M_A[1, 3] = M_A[3, 1] = −m_y·α_z (Okuda et al. 2019, éq. 5 ; sans effet en 3DDL, où ces
lignes et colonnes ne sont pas résolues).
"""

from __future__ import annotations

import importlib
import importlib.util
from typing import Iterable, Sequence

import numpy as np

from pytheas.commun.bibliotheque import (
    lire_navire, noms_helices, noms_helices_pas_variable, noms_propulseurs, noms_safrans,
)
from pytheas.commun.types import DDL_3, DDL_4, ROULIS
from pytheas.serveur.integrateur import MassesNavire, ModeleNavire
from pytheas.serveur.physique import FICHIERS_MODULES, ORDRE_MODULES, ordonner

_PAQUET_PHYSIQUE = "pytheas.serveur.physique"


def masses_ajoutees(donnees: dict) -> np.ndarray:
    """M_A 6×6 à partir des coefficients MMG sans dimension de [coque] (nulle si absents)."""
    M_A = np.zeros((6, 6))
    coque = donnees.get("coque", {})
    if not coque:
        return M_A
    rho = donnees["masse"]["masse_volumique_eau"]
    L, d = donnees["dimensions"]["Lpp"], donnees["dimensions"]["d"]
    M_A[0, 0] = coque.get("m_x_prime", 0.0) * 0.5 * rho * L**2 * d
    M_A[1, 1] = coque.get("m_y_prime", 0.0) * 0.5 * rho * L**2 * d
    M_A[5, 5] = coque.get("J_z_prime", 0.0) * 0.5 * rho * L**4 * d
    roulis = donnees.get("roulis")
    if roulis:          # J3 : masse ajoutée en roulis et couplage embardée-roulis (sans effet en 3DDL)
        from pytheas.serveur.physique.roulis import inertie_roulis
        M_A[3, 3] = inertie_roulis(donnees)[2]
        M_A[1, 3] = M_A[3, 1] = -M_A[1, 1] * float(roulis["alpha_z_sur_d"]) * d
    return M_A


def ddl_navire(donnees: dict) -> tuple[int, ...]:
    """Degrés de liberté du navire joué : 4DDL si [roulis] ddl = 4, 3DDL sinon (navire sans données de roulis)."""
    roulis = donnees.get("roulis") or {}
    return DDL_4 if int(roulis.get("ddl", 3)) == 4 else DDL_3


def creer_modules(donnees: dict, desactives: Iterable[str] = ()) -> list:
    modules = []
    for nom in ORDRE_MODULES:
        nom_module = f"{_PAQUET_PHYSIQUE}.{FICHIERS_MODULES[nom]}"
        if importlib.util.find_spec(nom_module) is None:
            continue
        module = importlib.import_module(nom_module).creer(donnees)
        if module is not None:
            modules.append(module)
    return ordonner(modules, desactives)


def modele_depuis_navire(donnees_ou_nom: dict | str, ddl_actifs: Sequence[int] = DDL_3,
                         desactives: Iterable[str] = ()) -> ModeleNavire:
    """Modèle prêt à intégrer, à partir d'un navire de la bibliothèque (nom) ou de ses données déjà lues."""
    donnees = lire_navire(donnees_ou_nom) if isinstance(donnees_ou_nom, str) else donnees_ou_nom
    desactives = tuple(desactives)
    if ROULIS not in ddl_actifs:
        desactives += ("roulis",)           # roulis gelé : aucun moment K calculé (3DDL de la 0.8.0, au bit près)
    masses = MassesNavire.depuis_navire(donnees, ddl_actifs, masses_ajoutees(donnees))
    modules = creer_modules(donnees, desactives)
    if ROULIS in ddl_actifs and "roulis" not in desactives and not any(m.nom == "roulis" for m in modules):
        raise ValueError("roulis actif sans section [roulis] dans navire.toml (pas de rappel hydrostatique)")
    return ModeleNavire(masses, modules, ddl_actifs,
                        noms_helices=noms_helices(donnees), noms_propulseurs=noms_propulseurs(donnees),
                        noms_helices_pas_variable=noms_helices_pas_variable(donnees),
                        noms_safrans=noms_safrans(donnees))

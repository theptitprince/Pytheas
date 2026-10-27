# ETDEL © 2026 — assemblage d'un navire : modèle (masses, masses ajoutées, modules) à partir de navire.toml
"""Construit le `ModeleNavire` d'un navire de la bibliothèque.

Les modules sont créés par la fonction `creer(donnees)` de leur fichier (registre `pytheas.serveur.physique`),
dans l'ordre du registre ; un fichier de module absent ou un équipement absent du navire est simplement sauté.
La matrice de masse ajoutée vient de [coque] (m′_x, m′_y, J′_z du MMG), redimensionnée par ½ρ·Lpp²·d et
½ρ·Lpp⁴·d. Le modèle garde aussi les noms des hélices et des propulseurs latéraux de navire.toml (0.5.0 :
`bibliotheque.noms_helices`, `bibliotheque.noms_propulseurs`), des hélices à pas variable et des safrans (0.6.0 :
`bibliotheque.noms_helices_pas_variable`, `bibliotheque.noms_safrans`), d'où le monde et le serveur tirent les
commandes regime_<nom>, pas_<nom>, drapeau_<nom>, barre_<nom> et propulseur_<nom> (`pytheas.serveur.commandes`).
"""

from __future__ import annotations

import importlib
import importlib.util
from typing import Iterable, Sequence

import numpy as np

from pytheas.commun.bibliotheque import (
    lire_navire, noms_helices, noms_helices_pas_variable, noms_propulseurs, noms_safrans,
)
from pytheas.commun.types import DDL_3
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
    return M_A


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
    masses = MassesNavire.depuis_navire(donnees, ddl_actifs, masses_ajoutees(donnees))
    return ModeleNavire(masses, creer_modules(donnees, desactives), ddl_actifs,
                        noms_helices=noms_helices(donnees), noms_propulseurs=noms_propulseurs(donnees),
                        noms_helices_pas_variable=noms_helices_pas_variable(donnees),
                        noms_safrans=noms_safrans(donnees))

# ETDEL © 2026 — registre des modules de forces : ordre d'évaluation et activation (§ 4.5)
"""Registre des modules de forces : un fichier par module dans ce dossier (§ 5), ordre fixé ici.

L'environnement local de chaque navire est calculé par le monde avant les modules. Ensuite :
petits fonds (facteurs de correction) → machine → hélices → safrans → coque → propulseurs latéraux
→ vent → mouillage → contacts. Chaque module lit dans `ctx` ce que publient ceux qui le précèdent
(le safran lit n, J_P et K_T de l'hélice ; l'hélice lit les corrections de petits fonds).
"""

from __future__ import annotations

from typing import Iterable, Sequence

from pytheas.commun.types import ModuleForces

ORDRE_MODULES: tuple[str, ...] = (
    "petits_fonds",
    "machine",
    "helices",
    "safrans",
    "coque",
    "propulseurs_lateraux",
    "vent",
    "mouillage",
    "contacts",
)


def ordonner(modules: Iterable[ModuleForces], desactives: Iterable[str] = (),
             ordre: Sequence[str] = ORDRE_MODULES) -> list[ModuleForces]:
    """Modules triés dans l'ordre du registre, sans ceux qui sont désactivés par configuration.

    Un module inconnu du registre ou présent deux fois est refusé : l'ordre d'évaluation ne se devine pas.
    """
    desactives = set(desactives)
    par_nom: dict[str, ModuleForces] = {}
    for module in modules:
        if module.nom not in ordre:
            raise ValueError(f"module « {module.nom} » absent du registre {tuple(ordre)}")
        if module.nom in par_nom:
            raise ValueError(f"module « {module.nom} » présent deux fois")
        par_nom[module.nom] = module
    inconnus = desactives - set(ordre)
    if inconnus:
        raise ValueError(f"modules à désactiver inconnus du registre : {sorted(inconnus)}")
    return [par_nom[nom] for nom in ordre if nom in par_nom and nom not in desactives]

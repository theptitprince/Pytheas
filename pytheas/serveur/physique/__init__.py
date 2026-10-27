# ETDEL © 2026 — registre des modules de forces : ordre d'évaluation et activation (§ 4.5)
"""Registre des modules de forces : un fichier par module dans ce dossier (§ 5), ordre fixé ici.

L'environnement local de chaque navire est calculé par le monde avant les modules. Ensuite :
petits fonds (facteurs de correction) → machine → hélices → safrans → coque → propulseurs latéraux
→ vent → mouillage → contacts. Chaque module lit dans `ctx` ce que publient ceux qui le précèdent
(le safran lit n, J_P et K_T de l'hélice ; l'hélice lit les corrections de petits fonds).

Chaque fichier de module définit `creer(donnees: dict) -> ModuleForces | None`, qui construit le module à partir
du navire.toml lu (None si le navire n'a pas cet équipement). `pytheas.serveur.navire` les assemble.

Contrat (interface fixée par l'agent principal ; toute évolution passe par lui) :

Commandes (`Commandes.ordres`, SI) :
    "barre"    angle de barre ordonné (rad), > 0 à tribord ; le même pour tous les safrans
    "regime"   régime d'hélice ordonné (tr/s), le même pour toutes les lignes d'arbres (J1, FPP)

Actionneurs (variables continues, intégrées par le RK4) :
    "barre_reelle_<i>"   angle réel du safran i (rad), module safrans (appareil à gouverner)

Grandeurs publiées dans ctx (listes indexées comme [[helices]] et [[safrans]] de navire.toml) :
    ctx["nu_r"], ctx["nu_c"], ctx["actionneurs"]          posés par l'intégrateur avant les modules
    ctx["n_P"]        list[float]  régime de chaque hélice (tr/s)                      — machine
    ctx["helices"]    list[dict]   n_P, J_P, K_T, w_P, T (N), u_P (m/s) par hélice      — helices
    ctx["safrans"]    list[dict]   delta, u_R, v_R, alpha_R, F_N (N) par safran          — safrans
    ctx["coque"]      dict         X_H, Y_H, N_H (N, N·m), beta, r_prime                 — coque
    ctx["vent"]       dict         X_W, Y_W, N_W, K_W (N, N·m), vitesse_apparente (m/s),
                                   angle_apparent (rad, > 0 vent de tribord), C_X, C_Y, C_N, C_K  — vent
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


# Fichier de chaque module dans ce dossier.
FICHIERS_MODULES: dict[str, str] = {
    "petits_fonds": "petits_fonds",
    "machine": "machine",
    "helices": "helices",
    "safrans": "safrans",
    "coque": "coque_mmg",
    "propulseurs_lateraux": "propulseurs_lateraux",
    "vent": "vent",
    "mouillage": "mouillage",
    "contacts": "contact",
}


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

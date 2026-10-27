# ETDEL © 2026 — registre des modules de forces : ordre d'évaluation et activation (§ 4.5)
"""Registre des modules de forces : un fichier par module dans ce dossier (§ 5), ordre fixé ici.

L'environnement local de chaque navire est calculé par le monde avant les modules. Ensuite :
petits fonds (facteurs de correction) → machine → hélices → safrans → coque → propulseurs latéraux
→ vent → mouillage → contacts. Chaque module lit dans `ctx` ce que publient ceux qui le précèdent
(le safran lit n, J_P et K_T de l'hélice ; l'hélice lit les corrections de petits fonds).

Chaque fichier de module définit `creer(donnees: dict) -> ModuleForces | None`, qui construit le module à partir
du navire.toml lu (None si le navire n'a pas cet équipement). `pytheas.serveur.navire` les assemble.

Contrat (interface fixée par l'agent principal ; toute évolution passe par lui) :

Commandes (`Commandes.ordres`, SI ; liste, développement et bornage : `pytheas.serveur.commandes`) :
    "barre"              angle de barre ordonné (rad), > 0 à tribord ; le même pour tous les safrans (safran unique
                         équivalent compris : les deux safrans du même angle)
    "regime"             régime d'hélice ordonné (tr/s), le même pour toutes les lignes d'arbres (J1, FPP) ; n'existe
                         dans les ordres en cours que pour un navire sans hélice nommée
    "regime_<nom>"       (0.5.0) régime ordonné (tr/s) de la ligne d'arbres <nom> ([[helices]] nom) ; n'existe que
                         pour un navire à hélices nommées, où le serveur développe « regime » en un « regime_<nom> »
                         par hélice dès la réception (réseau et Monde.recevoir) : les modules ne voient pas
                         « regime » pour un tel navire ; un code qui fabrique ses Commandes sans passer par le monde
                         (banc d'essais, point d'autopropulsion) les développe par `commandes.developper`
    "propulseur_<nom>"   (0.5.0) ordre du propulseur latéral <nom> ([[propulseurs]] nom), sans dimension, de −1 à +1
                         (borné par le serveur) : fraction du régime maximal du propulseur ; > 0 pousse vers tribord
                         (Y > 0 ; N > 0, abattée de l'avant sur tribord, pour un propulseur sur l'avant) ; poussée
                         proportionnelle à ordre·|ordre|

Actionneurs (variables continues, intégrées par le RK4) :
    "barre_reelle_<i>"   angle réel du safran i (rad), module safrans (appareil à gouverner)
    "propulseur_<nom>"   (0.5.0) ordre réel du propulseur <nom> (fraction, de −1 à +1), module propulseurs_lateraux :
                         il suit l'ordre « propulseur_<nom> » avec la montée de la poussée (temps_montee_s) ; publié
                         aux postes (message etat, propulseurs[].reel)

Grandeurs publiées dans ctx (listes indexées comme [[helices]], [[safrans]] et [[propulseurs]] de navire.toml) :
    ctx["nu_r"], ctx["nu_c"], ctx["actionneurs"]          posés par l'intégrateur avant les modules
    ctx["n_P"]        list[float]  régime de chaque hélice (tr/s) : ordre « regime_<nom i> » de l'hélice i pour un
                                   navire à hélices nommées (à défaut « regime », puis 0 : Commandes fabriquées
                                   sans développement), sinon « regime » pour toutes                — machine
    ctx["helices"]    list[dict]   n_P, J_P, K_T, w_P, T (N), u_P (m/s), X_P (N), beta_P (rad), hors_domaine par
                                   hélice                                                — helices
    ctx["safrans"]    list[dict]   delta, u_R, v_R, U_R, alpha_R, beta_R, F_N, X_R, Y_R, N_R (N, N·m), hors_domaine
                                   par safran ; avec [safran_equivalent] : barre réelle du safran, grandeurs communes
                                   de l'ESR et la moitié de ses efforts (efforts d'un safran, éq. 17 de 2021) — safrans
    ctx["safran_equivalent"] dict  (0.5.0, section [safran_equivalent] seulement) safran unique équivalent : delta
                                   (moyenne des barres réelles), u_R, v_R, U_R, alpha_R, beta, beta_R, a_H, x_H_prime,
                                   F_N, X_R, Y_R, N_R, J_P, K_T, u_P, T (moyennes sur les hélices),
                                   hors_domaine                                          — safrans
    ctx["coque"]      dict         X_H, Y_H, N_H (N, N·m), beta, r_prime                 — coque
    ctx["propulseurs"] list[dict]  (0.5.0) par propulseur : ordre, reel (fractions), T (N), X, Y, N (N, N·m),
                                   Fn, f_X, f_Y, f_N, hors_domaine (Fn au-delà des courbes, ou navire
                                   culant)                                               — propulseurs_lateraux
    ctx["vent"]       dict         X_W, Y_W, N_W, K_W (N, N·m), vitesse_apparente (m/s),
                                   angle_apparent (rad, > 0 vent de tribord), C_X, C_Y, C_N, C_K  — vent

Noms des hélices et des propulseurs : `ModeleNavire.noms_helices` et `ModeleNavire.noms_propulseurs` (lus dans
navire.toml par `pytheas.serveur.navire`, vérifiés par `pytheas.commun.bibliotheque`). La commande
« propulseur_<nom> » n'est acceptée que si le module propulseurs_lateraux est présent et actif.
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

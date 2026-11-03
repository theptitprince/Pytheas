# ETDEL © 2026 — registre des modules de forces : ordre d'évaluation et activation (§ 4.5)
"""Registre des modules de forces : un fichier par module dans ce dossier (§ 5), ordre fixé ici.

L'environnement local de chaque navire est calculé par le monde avant les modules. Ensuite :
petits fonds (facteurs de correction) → machine → hélices → safrans → coque → berge (J12) → propulseurs latéraux
→ vent → roulis (J3) → mouillage → contacts. Chaque module lit dans `ctx` ce que publient ceux qui le précèdent
(le safran lit n, J_P et K_T de l'hélice ; l'hélice lit les corrections de petits fonds ; le roulis lit les efforts
latéraux de la coque, des safrans et des propulseurs).

Chaque fichier de module définit `creer(donnees: dict) -> ModuleForces | None`, qui construit le module à partir
du navire.toml lu (None si le navire n'a pas cet équipement). `pytheas.serveur.navire` les assemble.

Contrat (interface fixée par l'agent principal ; toute évolution passe par lui) :

Commandes (`Commandes.ordres`, SI ; liste, développement et bornage : `pytheas.serveur.commandes`).
Règle générale (0.6.0) : un ordre sans suffixe vaut pour toutes les pièces nommées de sa famille, et le serveur le
développe dès la réception (réseau et Monde.recevoir) en un ordre suffixé par pièce (`commandes.familles_modele`) :
les modules d'un navire à pièces nommées ne voient alors que les ordres suffixés. Un code qui fabrique ses Commandes
sans passer par le monde (banc d'essais, point d'autopropulsion, établissement des actionneurs au départ) peut les
développer par `commandes.developper` ; sinon, un module qui lit « <famille>_<nom> » prend à défaut l'ordre sans
suffixe, puis 0 (comme la machine pour « regime » en 0.5.0).
    "barre"              angle de barre ordonné (rad), > 0 à tribord ; le même pour tous les safrans (safran unique
                         équivalent compris : les deux safrans du même angle) ; n'existe dans les ordres en cours que
                         pour un navire à safrans sans nom
    "barre_<nom>"        (0.6.0) barre ordonnée (rad) du safran <nom> ([[safrans]] nom : safrans séparés, braqués un à
                         un) ; « barre » se développe en un « barre_<nom> » par safran ; bornée à ±barre_max
    "regime"             régime d'hélice ordonné (tr/s), le même pour toutes les lignes d'arbres (J1, FPP) ; n'existe
                         dans les ordres en cours que pour un navire sans hélice nommée ; aucun « regime » pour un
                         navire à pas variable. J4 : signé, > 0 en avant, < 0 en arrière, borné par le serveur à
                         [regime_min, regime_max] du navire ([transmetteur] regime_min_tr_min, crans arrière
                         positions_arriere) ; machine dynamique : c'est la consigne, que le régime réel suit
    "regime_<nom>"       (0.5.0) régime ordonné (tr/s, signé en J4) de la ligne d'arbres à pas fixe <nom>
                         ([[helices]] nom) ; « regime » se développe en un « regime_<nom> » par hélice nommée à pas fixe
    "pas"                (0.6.0) ordre de toutes les lignes à pas variable ; toujours développé en « pas_<nom> » (une
                         hélice à pas variable est toujours nommée)
    "pas_<nom>"          (0.6.0) pas ordonné de la ligne à pas variable <nom> ([[helices]] type = "CPP"), fraction du
                         pas maximal en avant P_D_max, de 0 à 1. J4 : machine à régime constant à pas inversé, de
                         [[helices]] pas_arriere_max (< 0) à 1 ; machine à modes (pas variable dynamique, « mode_<nom> »
                         parmi ses commandes), POSITION DU LEVIER de la ligne, de −1 (arrière toute) à +1 (avant
                         toute) : mode manœuvre, pas = levier en avant (comme en 0.6.0), levier·|pas_arriere_levier| en
                         arrière ; mode combiné, entrée du combinateur ; borné par le serveur
                         (`commandes.borne_basse_pas`)
    "mode"               (J4) mode de toutes les lignes d'une machine à modes, développé en « mode_<nom> »
    "mode_<nom>"         (J4) mode de la ligne <nom> d'une machine à modes : 0 combiné (MODE_COMBINE), 1 manœuvre
                         (MODE_MANOEUVRE) ; sans ordre, le mode par défaut de la machine ([machine.dynamique]
                         mode_defaut) ; le serveur ramène toute valeur à 0 ou 1 (1 dès 0,5)
    "drapeau_<nom>"      (0.6.0) 1 : ligne <nom> débrayée (n = 0), hélice en drapeau (K_T = K_Q = 0) ; 0 : embrayée,
                         à son régime constant ([[helices]] regime_tr_min) ; le serveur ramène toute valeur à 0 ou 1 ;
                         pas d'ordre commun « drapeau »
    "propulseur"         (0.6.0) ordre de tous les propulseurs latéraux, développé en « propulseur_<nom> » ; n'existe
                         qu'à partir de deux propulseurs (un navire à un propulseur garde les commandes de la 0.5.0)
    "propulseur_<nom>"   (0.5.0) ordre du propulseur latéral <nom> ([[propulseurs]] nom), sans dimension, de −1 à +1
                         (borné par le serveur) : fraction du régime maximal du propulseur ; > 0 pousse vers tribord
                         (Y > 0 ; N > 0, abattée de l'avant sur tribord, pour un propulseur sur l'avant) ; poussée
                         proportionnelle à ordre·|ordre|

Actionneurs (variables continues, intégrées par le RK4) :
    "barre_reelle_<i>"   angle réel du safran i (rad), module safrans (appareil à gouverner) ; safrans séparés
                         (0.6.0) : chacun suit son ordre « barre_<nom> »
    "pas_<nom>"          (0.6.0) pas réel de la ligne à pas variable <nom>, module machine, même unité que l'ordre
                         (fraction de P_D_max) : il suit l'ordre « pas_<nom> » à la vitesse de variation du pas
                         ([[helices]] vitesse_pas_P_D_s, en P/D par seconde) ; J4, machine à modes : il suit la
                         consigne de pas ctx["pas_consigne"]. (Le prédicteur dynamique, qui exigeait la stabilité des
                         actionneurs à son pas de 0,5 s, est supprimé en 0.7.0.)
    "propulseur_<nom>"   (0.5.0) ordre réel du propulseur <nom> (fraction, de −1 à +1), module propulseurs_lateraux :
                         il suit l'ordre « propulseur_<nom> » avec la montée de la poussée (temps_montee_s) ; publié
                         aux postes (message etat, propulseurs[].reel)
    machine dynamique (J4, `pytheas.serveur.physique.machine`, [machine.dynamique] mise à la place de [machine] par
                         `avec_machine_dynamique`, ce que fait l'exercice ; [machine] garde la machine à régime imposé
                         du banc J1) : « regime_reel_<i> » (tr/s, signé, publié aux postes : etat.regimes),
                         « consigne_<i> », « charge_<i> », « pression_air » (bar, deux-temps : etat.pression_air en
                         Pa), « charge_admise_<i> » (pas variable), « horloge_machine » ; au départ d'un exercice,
                         `etablir_machine` puis `etablir_actionneurs`
États discrets (J4) : EtatNavire.discrets["machine"] du module machine dynamique (phase de la séquence d'inversion,
tentatives, lancement refusé, compresseurs, embrayage et drapeau…), sérialisables en JSON (empreinte, journaux,
instantané du monde).

Grandeurs publiées dans ctx (listes indexées comme [[helices]], [[safrans]] et [[propulseurs]] de navire.toml) :
    ctx["nu_r"], ctx["nu_c"], ctx["actionneurs"]          posés par l'intégrateur avant les modules
    ctx["n_P"]        list[float]  régime de chaque hélice (tr/s) : ordre « regime_<nom i> » de l'hélice i pour un
                                   navire à hélices nommées (à défaut « regime », puis 0 : Commandes fabriquées
                                   sans développement), sinon « regime » pour toutes ; pas variable (0.6.0) : régime
                                   constant de la ligne embrayée, 0 en drapeau ; J4, machine dynamique : régime réel
                                   (signé) ; publié aux postes (etat, regimes)           — machine
    ctx["pas"], ctx["drapeaux"], ctx["puissance_max"]   (0.6.0, pas variable) par hélice : pas réel (actionneur
                                   « pas_<nom> », fraction de P_D_max), ligne en drapeau (booléen), puissance maximale
                                   de la ligne (W, [machine] puissance_max_kW)            — machine
    ctx["pas_consigne"] list[float] (J4, machine à modes) consigne de pas de chaque ligne (fraction de P_D_max,
                                   signée : mode manœuvre ou combinateur) → etat.pas_ordonnes  — machine
    ctx["machine"]    dict         (J4, machine dynamique ; absent d'une machine à régime imposé) : "type" ;
                                   "lignes" (par ligne de [[helices]] : regime, regime_consigne, regime_vise (consigne
                                   du mode ou du combinateur → etat.regimes_ordonnes d'une machine à modes, 0 en
                                   drapeau), regime_ordonne, phase, mode (« combine », « manoeuvre » → etat.modes),
                                   pas_consigne, levier, embrayage, urgence…) ; deux-temps : "air" (pression_bar,
                                   compresseurs, alarme_basse_pression, lancement_refuse, pression_min_bar,
                                   alarme_bar, pression_max_bar → etat.pression_air et compresseurs_air,
                                   etat.alarmes_machine « air_bas » et « lancement_refuse », navires.air_lancement en
                                   Pa ; lu par `pytheas.serveur.publication` et `pytheas.serveur.commandes`)
                                                                                         — machine
    ctx["helices"]    list[dict]   n_P, J_P, K_T, w_P, T (N), u_P (m/s), X_P (N), beta_P (rad), hors_domaine par
                                   hélice ; pas variable (0.6.0) en plus : P_D (pas effectif, rapport pas/diamètre,
                                   celui qui entre dans K_T et K_Q, après le limiteur de charge ; publié aux postes
                                   rapporté à P_D_max : etat, pas), pas (le même, fraction de P_D_max), K_Q,
                                   Q (N·m), puissance (W, 2π·n·Q ; publiée aux postes en kW : etat, puissances),
                                   pas_limite (fraction), limite_charge (booléen : pas réduit par le limiteur de
                                   charge), drapeau                                      — helices
    ctx["safrans"]    list[dict]   delta, u_R, v_R, U_R, alpha_R, beta_R, F_N, X_R, Y_R, N_R (N, N·m), hors_domaine
                                   par safran ; avec [safran_equivalent] : barre réelle du safran, grandeurs communes
                                   de l'ESR et la moitié de ses efforts (efforts d'un safran, éq. 17 de 2021) ;
                                   safrans séparés (0.6.0) : grandeurs et efforts propres à chaque safran, et en
                                   plus alpha_effectif (rad, incidence du safran à volet, avant le plafond de
                                   décrochage), decroche (booléen : |alpha_effectif| au-delà de l'angle de
                                   décrochage), a_H et x_H_prime (interaction coque-safran au β courant) — safrans
    ctx["safran_equivalent"] dict  (0.5.0, section [safran_equivalent] seulement) safran unique équivalent : delta
                                   (moyenne des barres réelles), u_R, v_R, U_R, alpha_R, beta, beta_R, a_H, x_H_prime,
                                   F_N, X_R, Y_R, N_R, J_P, K_T, u_P, T (moyennes sur les hélices),
                                   hors_domaine                                          — safrans
    ctx["coque"]      dict         X_H, Y_H, N_H (N, N·m), beta, r_prime, R_0_prime (résistance sans dimension
                                   en vigueur : R′₀ constant, ou R′(U) de la courbe [coque] resistance, 0.6.0)
                                                                                         — coque
    ctx["berge"]      dict         (J12, seulement quand une berge agit) Y, N (N, N·m), eta, y_tribord, y_babord (m),
                                   y_infl (m), h (m), h_T, Fr_h, cote (« tribord » ou « babord »), hors_domaine
                                                                                         — berge
    ctx["propulseurs"] list[dict]  (0.5.0) par propulseur : ordre, reel (fractions), T (N), X, Y, N (N, N·m),
                                   Fn, f_X, f_Y, f_N, hors_domaine (Fn au-delà des courbes, ou navire
                                   culant)                                               — propulseurs_lateraux
    ctx["vent"]       dict         X_W, Y_W, N_W, K_W (N, N·m), vitesse_apparente (m/s),
                                   angle_apparent (rad, > 0 vent de tribord), C_X, C_Y, C_N, C_K  — vent
    ctx["roulis"]     dict         (J3, 4DDL seulement) phi, p (rad, rad/s), K_GZ (rappel hydrostatique),
                                   K_amortissement, K_H, K_R, K_T (moments des efforts latéraux de coque, de
                                   safran et des propulseurs), K (N·m, somme rendue)               — roulis
    ctx["contacts"]   list[dict]   (J6a, seulement au contact d'une défense ou d'un ouvrage proche) par obstacle
                                   touché : nom, genre, delta (m, écrasement), F_n (N, réaction normale) — contacts
Commande commune des propulseurs d'étrave (J6a) : « propulseurs_en_service » (nombre en service, de 1 au nombre de
propulseurs ; 0.15.1 : « propulseurs_choisis », masque des propulseurs en service, au choix) est gardée dans les
ordres en cours, que le monde regroupe (`commandes.regrouper_propulseurs`) : le module propulseurs_lateraux ne voit
que des « propulseur_<nom> », 0 pour un propulseur hors service. 0.15.1 : il lit aussi le mode publié par le module
machine (ctx["machine"]["lignes"][i]["mode"]) quand ses propulseurs n'ont de puissance que dans un mode
([machine.dynamique] propulseurs_mode_requis).

Degrés de liberté (J3) : un navire est intégré en 3DDL par défaut (`navire.modele_depuis_navire`, banc J1 et J4) ; le
jeu prend ceux de son navire.toml ([roulis] ddl, `navire.ddl_navire`). En 3DDL le module roulis est désactivé et les
termes en φ de la coque ([coque.gite]) sont nuls (φ gelé exactement à 0) : calcul identique au bit près à la 0.8.0.

Noms des pièces : `ModeleNavire.noms_helices`, `noms_helices_pas_variable` (0.6.0, type = "CPP"), `noms_safrans`
(0.6.0) et `noms_propulseurs` (lus dans navire.toml par `pytheas.serveur.navire`, vérifiés par
`pytheas.commun.bibliotheque`). Les commandes « barre » et « barre_<nom> » n'existent qu'avec le module safrans,
« regime », « regime_<nom> », « pas », « pas_<nom> », « drapeau_<nom> », « mode » et « mode_<nom> » qu'avec le module
machine (mode : machine à modes seulement, d'après ses `commandes`), « propulseur » et « propulseur_<nom> » qu'avec le
module propulseurs_lateraux présent et actif.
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
    "berge",
    "propulseurs_lateraux",
    "vent",
    "roulis",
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
    "berge": "berge",
    "propulseurs_lateraux": "propulseurs_lateraux",
    "vent": "vent",
    "roulis": "roulis",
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

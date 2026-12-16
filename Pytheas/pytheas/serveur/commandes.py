# ETDEL © 2026 — commandes des navires de l'exercice : noms, développement des ordres sans suffixe, bornage, description
"""Commandes qu'un poste peut donner à un navire de l'exercice, et description du navire pour les postes (0.6.0, J4).

Noms des commandes (`Commandes.ordres`, SI ; contrat du registre `pytheas.serveur.physique` ; protocole § 5), dans
l'ordre de la liste d'un navire (`commandes_modele`) :
- module safrans : « barre » (rad, > 0 à tribord) ; navire à safrans nommés ([[safrans]] nom, 0.6.0 :
  `ModeleNavire.noms_safrans`) : puis « barre_<nom> » par safran, dans l'ordre de [[safrans]] ;
- module machine, hélices à pas fixe : « regime » (tr/s) ; hélices nommées ([[helices]] nom, 0.5.0 :
  `ModeleNavire.noms_helices`) : puis « regime_<nom> » par ligne d'arbres, dans l'ordre de [[helices]] ;
- module machine, hélices à pas variable (0.6.0, `ModeleNavire.noms_helices_pas_variable`, toujours nommées) :
  « pas » (fraction du pas maximal en avant P_D_max), puis « pas_<nom> » par ligne d'arbres, puis « drapeau_<nom> »
  par ligne (0 ou 1 ; 1 : ligne débrayée, hélice en drapeau) ; pas de « regime » : chaque ligne embrayée tourne à
  son régime constant (navire.toml) ou à celui du combinateur ; J4, machine à modes (« mode_<nom> » parmi les
  `commandes` du module machine, `pytheas.serveur.physique.machine`, pas variable dynamique) : « pas_<nom> » y est la
  position du levier de la ligne, de −1 à +1, puis « mode » et « mode_<nom> » par ligne (MODE_COMBINE 0,
  MODE_MANOEUVRE 1) ;
- module propulseurs_lateraux : « propulseur » (0.6.0) dès qu'il y a au moins ORDRE_COMMUN_PROPULSEURS propulseurs
  commandables, puis « propulseur_<nom> » par propulseur ([[propulseurs]] nom : `propulseurs_commandables`), fraction
  du régime maximal du propulseur ; > 0 : poussée vers tribord (l'avant abat sur tribord pour un propulseur d'étrave) ;
  J6a (0.13.0, commande commune des propulseurs d'étrave, demande d'ETDEL) : « propulseurs_en_service »
  (COMMANDE_EN_SERVICE), nombre de propulseurs en service, de 1 au nombre de propulseurs ; 0.15.1 (demande d'ETDEL :
  choisir lesquels) : remplacée par « propulseurs_choisis » (COMMANDE_CHOIX_PROPULSEURS), masque des propulseurs en
  service (bit i : propulseur i de [[propulseurs]] ; de 0 à 2^n − 1), dès qu'il y en a au moins
  ORDRE_COMMUN_PROPULSEURS. « propulseurs_en_service » n'est plus dans la liste (une cabine qui l'envoie est refusée),
  mais le monde la lit encore : les journaux de la 0.13.0 à la 0.15.0 se rejouent au bit près.
Commande commune des propulseurs (J6a) : on ne commande jamais un propulseur indépendamment des autres. Une cabine
donne l'ordre commun « propulseur » (développé, comme en 0.6.0, en « propulseur_<nom> » de même valeur) et les
propulseurs en service ; le monde, à chaque dépôt d'ordres (`regrouper_propulseurs`, appliqué par `Monde.avancer`
après la fusion des ordres), donne l'ordre commun aux propulseurs en service et ramène les autres à 0 : un propulseur
hors service ne pousse pas. 0.15.1, masque « propulseurs_choisis » : l'ordre commun est le premier ordre non nul des
propulseurs, dans l'ordre de [[propulseurs]] (après un regroupement, chacun vaut l'ordre commun ou 0 ; un ordre
« propulseur » du même dépôt les met tous à sa valeur), 0 s'il n'y en a pas : un changement de choix seul garde
l'ordre commun en cours, sauf quand aucun propulseur n'était en service (la cabine envoie donc l'ordre commun avec le
choix). J6a, nombre « propulseurs_en_service » k (journaux anciens) : les k premiers propulseurs reçoivent l'ordre du
premier (règle de la 0.13.0, au bit près). Le dernier reçu des deux l'emporte (`Monde._appliquer` retire l'autre des
ordres en cours). Tant qu'aucun des deux n'a été donné, rien n'est regroupé (ordres de la 0.12.0 inchangés ; tous en
service). Le regroupement ne dépend que des ordres déposés : déterministe, retrouvé au rejeu, qui redépose les mêmes
ordres.
0.15.2 (ETDEL : « le mode manœuvre ne doit pas allumer les propulseurs ; il doit permettre de les allumer ») : un
navire à mode requis (`mode_requis_propulseurs` ; E-Flexer : générateurs attelés, disponibles en mode manœuvre
seulement) part sans propulseur en service (`ordres_initiaux_propulseurs`) ; hors du mode requis, aucun ne se met ni ne
reste en service (`regle_service_propulseurs`, appliquée par `Monde._appliquer` avant le regroupement : repasser en mode
combiné les déclenche, et ils restent arrêtés au retour en manœuvre) ; le serveur réseau refuse la mise en service hors
du mode (`propulseurs_alimentables`).
La liste d'un navire de l'exercice (`commandes_navire`) est celle de l'exercice (`NavireExercice.commandes`),
complétée de celles que ses modules lisent (`commandes_modele`).

Développement, règle générale (0.6.0 ; « regime » seul en 0.5.0) : un ordre sans suffixe vaut pour toutes les pièces
nommées de sa famille (`familles_modele`) ; dès la réception (serveur réseau et `Monde.recevoir`), `developper` le
remplace, à sa place, par un ordre suffixé par pièce, de même valeur ; un ordre suffixé présent dans le même message
l'emporte sur ce développement. Familles : « barre » → « barre_<nom> » (safrans nommés) ; « regime » →
« regime_<nom> » (hélices nommées à pas fixe) ; « pas » → « pas_<nom> » (hélices à pas variable) ; J4 : « mode » →
« mode_<nom> » (machine à modes) ; « propulseur » → « propulseur_<nom> » (au moins ORDRE_COMMUN_PROPULSEURS
propulseurs). Les ordres en cours, le journal, l'accusé et le
rejeu ne portent donc, pour ces familles, que des ordres suffixés (`commandes_appliquees`). « drapeau_<nom> » n'a pas
d'ordre commun. Un navire sans pièce nommée garde « barre » et « regime » (0.4.0) ; un navire à un seul propulseur
n'a que « propulseur_<nom> » : ses trames sont celles de la 0.5.0, à l'octet près (ferry_hiroshima).

Bornage (`borner_ordres`, serveur réseau) : barres (« barre », « barre_<nom> ») à ±barre_max, régimes à [regime_min,
regime_max] (J4 : regime_min < 0 pour un navire qui a de l'arrière), pas de chaque ligne à [`borne_basse_pas`,
ORDRE_PAS_MAX] (J4 : −1, levier, pour une machine à modes ; sinon [[helices]] pas_arriere_max, pas inversé d'une
machine sans mode, 0 s'il n'est pas donné), propulseurs à ±ORDRE_PROPULSEUR_MAX ; un drapeau et un mode sont ramenés
à 0 ou 1 (bornés à [0, 1], puis 1 dès SEUIL_DRAPEAU). L'accusé rend les valeurs retenues après développement et
bornage.

Description (`description_navire`, `message_navires`) : l'entrée du message « navires » de l'exercice
(`NavireExercice.description`), dont la liste des commandes est remplacée par `commandes_navire`, complétée s'il y a
lieu des hélices nommées (« helices » : nom, y en m, dans l'ordre de [[helices]] ; hélice à pas variable, 0.6.0 :
type « CPP », P_D_max, regime en tr/s ; J4 : pas_min, pas arrière maximal, s'il y en a un : `pas_min_ligne`), des
safrans nommés (« safrans » : nom, y en m, dans l'ordre de [[safrans]], 0.6.0), des propulseurs commandables
(« propulseurs » : nom, x en m, poussée maximale en N ; 0.15.1 : « propulseurs_mode_requis », mode de la machine sans
lequel ils n'ont pas de puissance, s'il y en a un ; « tirants », tirants d'eau avant et arrière mesurés, toujours) et,
pour un navire à pas variable, du pas de chaque position
du transmetteur (« pas », fraction de P_D_max, si l'exercice ne l'y a pas déjà mis) et, J4, de l'air de lancement
(« air_lancement » : pressions maximale, minimale de lancement et d'alarme, converties en Pa, que publie le module
machine en bar dans ctx["machine"]["air"]). Un navire à pas fixe sans safran nommé ni pièce de la 0.6.0 ni air de
lancement a exactement la description de la 0.5.0 (mêmes champs, même ordre, mêmes octets), aux ajouts de J4, J12a et
J7 près (J7 : « feux », feux de navigation d'un navire à passerelle déclarée, et « sifflet » de tout navire :
`pytheas.serveur.feux_navire` ; J8 : « apparence », section [apparence] de navire.toml telle quelle, publiée seulement
quand elle existe : `apparence_navire`). J20 : « radars », antennes radar TX A et TX B de tout navire dont la fiche
est lisible pour le radar (`antennes_radar`).

Les fonctions qui prennent un `navire` lisent ses attributs `modele` (ModeleNavire), `commandes`, `barre_max`,
`regime_min`, `regime_max`, `donnees` (navire.toml lu) et sa méthode `description()` (NavireExercice).
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Any, Mapping, Sequence

from pytheas.commun.bibliotheque import ordonnee_safran
from pytheas.commun.nmea import texte_ais
from pytheas.commun.types import Commandes
from pytheas.serveur.feux_navire import feux_navire, genre_peche, noms_feux_navire, sifflet_navire
from pytheas.commun.protocole import (
    COMMANDE_BARRE, COMMANDE_CHOIX_PROPULSEURS, COMMANDE_EN_SERVICE, COMMANDE_MODE, COMMANDE_PAS, COMMANDE_PROPULSEUR, COMMANDE_REGIME, HELICE_PAS_VARIABLE, NAVIRES,
    ORDRE_PAS_MAX, ORDRE_PAS_MIN, ORDRE_PROPULSEUR_MAX, PREFIXE_BARRE, PREFIXE_DRAPEAU, PREFIXE_MODE, PREFIXE_PAS,
    PREFIXE_PROPULSEUR, PREFIXE_REGIME,
)

if TYPE_CHECKING:
    from pytheas.serveur.integrateur import ModeleNavire
    from pytheas.serveur.scenario.exercice import Exercice, NavireExercice

# Commande → module qui la lit (contrat des commandes du registre pytheas.serveur.physique), comme l'exercice.
MODULE_SAFRANS = "safrans"
MODULE_MACHINE = "machine"
MODULE_PROPULSEURS = "propulseurs_lateraux"
COMMANDES_MODULES = ((COMMANDE_BARRE, MODULE_SAFRANS), (COMMANDE_REGIME, MODULE_MACHINE))
# « propulseur » (ordre commun) n'existe qu'à partir de deux propulseurs commandables : avec un seul, il ne serait
# qu'un autre nom de « propulseur_<nom> », et la liste des commandes de la 0.5.0 (ferry_hiroshima) changerait.
ORDRE_COMMUN_PROPULSEURS = 2
# Drapeau ordonné : 0 (embrayée) ou 1 (débrayée, hélice en drapeau) ; une valeur reçue est bornée à [0, 1], puis
# vaut 1 dès SEUIL_DRAPEAU (arrondi au plus proche, 0,5 vers 1). Même règle pour le mode (J4) : 0 combiné, 1 manœuvre.
# Unité de la pression d'air publiée par le module machine (bar) → Pa du protocole.
PASCALS_PAR_BAR = 1.0e5
SEUIL_DRAPEAU = 0.5
FAMILLE_DRAPEAU = "drapeau"


def commande_regime(nom_helice: str) -> str:
    """« regime_<nom> » : régime ordonné de la ligne d'arbres <nom> (pas fixe)."""
    return PREFIXE_REGIME + nom_helice


def commande_pas(nom_helice: str) -> str:
    """« pas_<nom> » (0.6.0) : pas ordonné de la ligne d'arbres <nom> (pas variable), fraction de P_D_max."""
    return PREFIXE_PAS + nom_helice


def commande_drapeau(nom_helice: str) -> str:
    """« drapeau_<nom> » (0.6.0) : 1 pour la ligne d'arbres <nom> débrayée, hélice en drapeau ; 0 embrayée."""
    return PREFIXE_DRAPEAU + nom_helice


def commande_mode(nom_helice: str) -> str:
    """« mode_<nom> » (J4) : mode de la ligne à pas variable <nom> (MODE_COMBINE 0, MODE_MANOEUVRE 1)."""
    return PREFIXE_MODE + nom_helice


def commande_barre(nom_safran: str) -> str:
    """« barre_<nom> » (0.6.0) : barre ordonnée du safran <nom> (safrans séparés)."""
    return PREFIXE_BARRE + nom_safran


def commande_propulseur(nom_propulseur: str) -> str:
    """« propulseur_<nom> » : ordre du propulseur latéral <nom>."""
    return PREFIXE_PROPULSEUR + nom_propulseur


def propulseurs_commandables(modele: ModeleNavire) -> tuple[str, ...]:
    """Noms des propulseurs latéraux du navire ([[propulseurs]] nom) que lit un module propulseurs_lateraux du modèle ;
    () sans ce module (absent, ou désactivé par configuration)."""
    if not modele.noms_propulseurs or all(module.nom != MODULE_PROPULSEURS for module in modele.modules):
        return ()
    return tuple(modele.noms_propulseurs)


def lignes_pas_variable(modele: ModeleNavire) -> tuple[str, ...]:
    """Noms des lignes d'arbres à pas variable du modèle (0.6.0), dans l'ordre de [[helices]] ; () à pas fixe."""
    return tuple(getattr(modele, "noms_helices_pas_variable", ()))


def _commandes_machine(modele: ModeleNavire) -> frozenset[str]:
    """Commandes que déclare le module machine du modèle (attribut `commandes`) ; vide sans module machine."""
    for module in getattr(modele, "modules", ()):
        if module.nom == MODULE_MACHINE:
            return frozenset(getattr(module, "commandes", ()))
    return frozenset()


def lignes_mode(modele: ModeleNavire) -> tuple[str, ...]:
    """Lignes à pas variable dont la machine lit le mode « mode_<nom> » (J4, machine à modes : « pas_<nom> » y est le
    levier de la ligne), dans l'ordre de [[helices]]."""
    lues = _commandes_machine(modele)
    return tuple(nom for nom in lignes_pas_variable(modele) if commande_mode(nom) in lues)


def lignes_pas_fixe(modele: ModeleNavire) -> tuple[str, ...]:
    """Noms des lignes d'arbres nommées à pas fixe du modèle, dans l'ordre de [[helices]] ; () sans hélice nommée."""
    variables = set(lignes_pas_variable(modele))
    return tuple(nom for nom in getattr(modele, "noms_helices", ()) if nom not in variables)


def commandes_modele(modele: ModeleNavire) -> tuple[str, ...]:
    """Commandes lues par les modules du modèle (voir l'en-tête du module) : barre et barre_<nom> (safrans) ; regime et
    regime_<nom>, ou pas, pas_<nom>, drapeau_<nom>, mode et mode_<nom> (machine) ; propulseur et propulseur_<nom>
    (propulseurs)."""
    modules = {module.nom for module in modele.modules}
    commandes: list[str] = []
    if MODULE_SAFRANS in modules:
        commandes.append(COMMANDE_BARRE)
        commandes.extend(commande_barre(nom) for nom in getattr(modele, "noms_safrans", ()))
    if MODULE_MACHINE in modules:
        variables = lignes_pas_variable(modele)
        fixes = lignes_pas_fixe(modele)
        if fixes or not variables:
            commandes.append(COMMANDE_REGIME)
            commandes.extend(commande_regime(nom) for nom in fixes)
        if variables:
            commandes.append(COMMANDE_PAS)
            commandes.extend(commande_pas(nom) for nom in variables)
            commandes.extend(commande_drapeau(nom) for nom in variables)
            modes = lignes_mode(modele)
            if modes:
                commandes.append(COMMANDE_MODE)
                commandes.extend(commande_mode(nom) for nom in modes)
    propulseurs = propulseurs_commandables(modele)
    if len(propulseurs) >= ORDRE_COMMUN_PROPULSEURS:
        commandes.append(COMMANDE_PROPULSEUR)
    commandes.extend(commande_propulseur(nom) for nom in propulseurs)
    if len(propulseurs) >= ORDRE_COMMUN_PROPULSEURS:
        commandes.append(COMMANDE_CHOIX_PROPULSEURS)  # 0.15.1 : propulseurs en service, au choix (masque)
    return tuple(commandes)


def masque_tous(nombre: int) -> int:
    """Masque de `nombre` propulseurs tous en service (2^nombre − 1)."""
    return (1 << nombre) - 1


def masque_en_service(modele: ModeleNavire, ordres: Mapping[str, float]) -> int | None:
    """Propulseurs en service d'après les ordres en cours, en masque (bit i : propulseur i de [[propulseurs]]) :
    « propulseurs_choisis » (0.15.1), sinon les k premiers d'un ordre « propulseurs_en_service » (J6a, journaux
    anciens), sinon tous ; None pour un navire à moins de ORDRE_COMMUN_PROPULSEURS propulseurs."""
    propulseurs = propulseurs_commandables(modele)
    if len(propulseurs) < ORDRE_COMMUN_PROPULSEURS:
        return None
    tous = masque_tous(len(propulseurs))
    if COMMANDE_CHOIX_PROPULSEURS in ordres:
        return int(min(max(round(float(ordres[COMMANDE_CHOIX_PROPULSEURS])), 0), tous))
    if COMMANDE_EN_SERVICE in ordres:
        return masque_tous(int(min(max(round(float(ordres[COMMANDE_EN_SERVICE])), 1), len(propulseurs))))
    return tous


def nombre_en_service(modele: ModeleNavire, ordres: Mapping[str, float]) -> int | None:
    """Nombre de propulseurs en service d'après les ordres en cours (J6a ; 0.15.1 : bits du masque) : tous tant
    qu'aucun choix n'a été donné ; None pour un navire à moins de ORDRE_COMMUN_PROPULSEURS propulseurs."""
    masque = masque_en_service(modele, ordres)
    return None if masque is None else bin(masque).count("1")


def regrouper_propulseurs(modele: ModeleNavire, ordres: Mapping[str, float]) -> Mapping[str, float]:
    """Ordres en cours où les propulseurs suivent la commande commune (en-tête) : avec « propulseurs_choisis »
    (0.15.1), les propulseurs du masque reçoivent l'ordre commun (premier ordre non nul des propulseurs, 0 sinon), les
    autres 0 ; avec « propulseurs_en_service » k (J6a), les k premiers reçoivent l'ordre du premier, les autres 0 ;
    sans l'un ni l'autre, ou pour un navire à moins de ORDRE_COMMUN_PROPULSEURS propulseurs, les ordres tels quels
    (même objet)."""
    if COMMANDE_CHOIX_PROPULSEURS not in ordres and COMMANDE_EN_SERVICE not in ordres:
        return ordres
    propulseurs = propulseurs_commandables(modele)
    if len(propulseurs) < ORDRE_COMMUN_PROPULSEURS:
        return ordres
    commandes = [commande_propulseur(nom) for nom in propulseurs]
    masque = masque_en_service(modele, ordres)
    if COMMANDE_CHOIX_PROPULSEURS in ordres:
        commun = next((float(ordres[c]) for c in commandes if float(ordres.get(c, 0.0)) != 0.0), 0.0)
    else:                                   # J6a : règle de la 0.13.0, au bit près
        commun = float(ordres.get(commandes[0], 0.0))
    regroupes = dict(ordres)
    for indice, commande in enumerate(commandes):
        regroupes[commande] = commun if masque >> indice & 1 else 0.0
    return regroupes


def mode_requis_propulseurs(modele: ModeleNavire) -> str | None:
    """0.15.1 : mode de la machine sans lequel les propulseurs n'ont pas de puissance (module propulseurs_lateraux,
    [machine.dynamique] propulseurs_mode_requis ; E-Flexer : « manoeuvre ») ; None sans ce mode, sans le module, ou au
    rejeu d'une session antérieure à la 0.15.1 (`propulseurs_lateraux.ignorer_mode_requis`)."""
    return next((getattr(module, "mode_requis", None) for module in getattr(modele, "modules", ())
                 if module.nom == MODULE_PROPULSEURS), None)


def propulseurs_alimentables(modele: ModeleNavire, ordres: Mapping[str, float]) -> bool:
    """0.15.2 : vrai si, sous ces ordres, les propulseurs ont leur puissance : pas de mode requis, machine sans modes,
    ou une ligne à modes au moins dans le mode requis (ordre « mode_<nom> », à défaut « mode », puis mode_defaut :
    `machine.mode`, la règle du module propulseurs_lateraux, qui lit ce mode publié par la machine)."""
    requis = mode_requis_propulseurs(modele)
    if requis is None:
        return True
    machine = next((module for module in modele.modules if module.nom == MODULE_MACHINE), None)
    if machine is None or not hasattr(machine, "mode"):
        return True
    cmd = Commandes(dict(ordres))
    lignes = lignes_mode(modele)
    return not lignes or any(machine.mode(cmd, nom) == requis for nom in lignes)


def ordres_initiaux_propulseurs(modele: ModeleNavire) -> dict[str, float]:
    """0.15.2 : ordres en cours d'un navire au départ d'un exercice (`Monde.ajouter_navire`). Navire à mode requis et à
    choix des propulseurs (au moins ORDRE_COMMUN_PROPULSEURS) : aucun propulseur en service
    ({« propulseurs_choisis » : 0}) ; sinon rien (tous en service tant qu'aucun choix n'a été donné, 0.15.1)."""
    if mode_requis_propulseurs(modele) is None or len(propulseurs_commandables(modele)) < ORDRE_COMMUN_PROPULSEURS:
        return {}
    return {COMMANDE_CHOIX_PROPULSEURS: 0.0}


def regle_service_propulseurs(modele: ModeleNavire, ordres: Mapping[str, float]) -> Mapping[str, float]:
    """0.15.2 : ordres en cours sous la règle du service des propulseurs d'un navire à mode requis (générateurs attelés
    de l'E-Flexer, disponibles en mode manœuvre seulement) : hors du mode requis (`propulseurs_alimentables` faux),
    aucun propulseur ne reste ni ne se met en service : « propulseurs_choisis » ramené à 0 (« propulseurs_en_service »
    retiré) ; au retour dans le mode, ils restent arrêtés jusqu'à ce qu'on les remette en service. Le regroupement
    (`regrouper_propulseurs`) ramène ensuite leurs ordres à 0. Ordres tels quels (même objet) pour un navire sans mode
    requis ou à moins de ORDRE_COMMUN_PROPULSEURS propulseurs, dans le mode requis, ou sans propulseur en service."""
    if not ordres_initiaux_propulseurs(modele) or propulseurs_alimentables(modele, ordres):
        return ordres
    if COMMANDE_EN_SERVICE not in ordres and float(ordres.get(COMMANDE_CHOIX_PROPULSEURS, 1.0)) == 0.0:
        return ordres
    regles = {commande: valeur for commande, valeur in ordres.items() if commande != COMMANDE_EN_SERVICE}
    regles[COMMANDE_CHOIX_PROPULSEURS] = 0.0
    return regles


# 0.13.2 (décision d'ETDEL) : familles d'ordres remises à zéro quand l'instructeur libère un navire figé : barre et
# safrans, transmetteur (régime : Stop ; levier ou pas : 0), propulseurs. Propulseurs en service (nombre, ou choix de
# la 0.15.1), mode et drapeaux restent tels quels.
FAMILLES_REMISES_A_ZERO = (COMMANDE_BARRE, COMMANDE_REGIME, COMMANDE_PAS, COMMANDE_PROPULSEUR)


def ordres_a_zero(modele: ModeleNavire) -> dict[str, float]:
    """Ordres d'un navire libéré (0.13.2) : chaque commande appliquée du modèle des familles FAMILLES_REMISES_A_ZERO
    (ordres suffixés pour les familles de pièces nommées, comme le journal), à 0.0 ; ni drapeau, ni mode, ni nombre de
    propulseurs en service."""
    familles = familles_modele(modele)
    return {commande: 0.0 for commande in commandes_modele(modele)
            if commande not in familles and famille_commande(commande) in FAMILLES_REMISES_A_ZERO}


def familles_modele(modele: ModeleNavire) -> dict[str, tuple[str, ...]]:
    """Ordre sans suffixe → ordres suffixés en lesquels il se développe, pour chaque famille de pièces nommées du
    modèle (voir l'en-tête du module) ; une famille sans pièce nommée n'y figure pas. Tirée des noms de navire.toml
    gardés par le modèle (comme le développement de « regime » en 0.5.0) : le monde développe sans regarder quels
    modules sont actifs, et le serveur refuse ensuite ce qu'aucun module ne lit."""
    familles: dict[str, tuple[str, ...]] = {}
    safrans = tuple(getattr(modele, "noms_safrans", ()))
    if safrans:
        familles[COMMANDE_BARRE] = tuple(commande_barre(nom) for nom in safrans)
    fixes = lignes_pas_fixe(modele)
    if fixes:
        familles[COMMANDE_REGIME] = tuple(commande_regime(nom) for nom in fixes)
    variables = lignes_pas_variable(modele)
    if variables:
        familles[COMMANDE_PAS] = tuple(commande_pas(nom) for nom in variables)
    modes = lignes_mode(modele)
    if modes:
        familles[COMMANDE_MODE] = tuple(commande_mode(nom) for nom in modes)
    propulseurs = tuple(getattr(modele, "noms_propulseurs", ()))
    if len(propulseurs) >= ORDRE_COMMUN_PROPULSEURS:
        familles[COMMANDE_PROPULSEUR] = tuple(commande_propulseur(nom) for nom in propulseurs)
    return familles


def commandes_navire(navire: NavireExercice) -> tuple[str, ...]:
    """Commandes que le navire accepte dans un message ordres (liste « commandes » du message navires) : celles de
    l'exercice, puis celles de ses modules qui n'y sont pas, sans doublon."""
    return tuple(dict.fromkeys((*navire.commandes, *commandes_modele(navire.modele))))


def commandes_appliquees(navire: NavireExercice) -> tuple[str, ...]:
    """Commandes qui peuvent figurer dans les ordres en cours du navire (Commandes.ordres, journal, rejeu) : celles
    qu'il accepte, moins les ordres sans suffixe qui se développent toujours (`familles_modele`)."""
    familles = familles_modele(navire.modele)
    return tuple(commande for commande in commandes_navire(navire) if commande not in familles)


def developper(ordres: Mapping[str, float],
               familles: Mapping[str, Sequence[str]] | Sequence[str] = ()) -> dict[str, float]:
    """Ordres où chaque ordre sans suffixe d'une famille de `familles` (ordre sans suffixe → ordres suffixés,
    `familles_modele`) est remplacé, à sa place, par ses ordres suffixés, de même valeur, sauf ceux que le message
    donne lui-même (ils l'emportent). Sans ordre à développer, une copie des ordres.

    Forme de la 0.5.0, gardée : `familles` donné comme la suite des noms des hélices nommées (à pas fixe), qui
    développe « regime » en « regime_<nom> »."""
    if not isinstance(familles, Mapping):
        familles = {COMMANDE_REGIME: tuple(commande_regime(nom) for nom in familles)}
    if not any(familles.get(commande) for commande in ordres):
        return dict(ordres)
    developpes: dict[str, float] = {}
    for commande, valeur in ordres.items():
        cles = familles.get(commande)
        if not cles:
            developpes[commande] = valeur
            continue
        for cle in cles:
            if cle not in ordres:
                developpes[cle] = valeur
    return developpes


def famille_commande(commande: str) -> str | None:
    """Famille d'une commande (« barre », « regime », « pas », « drapeau », « mode », « propulseur »), qui fixe ses
    bornes ; None pour une commande d'une autre famille."""
    if commande in (COMMANDE_EN_SERVICE, COMMANDE_CHOIX_PROPULSEURS):
        return commande
    for famille, prefixe in ((COMMANDE_BARRE, PREFIXE_BARRE), (COMMANDE_REGIME, PREFIXE_REGIME),
                             (COMMANDE_PAS, PREFIXE_PAS), (COMMANDE_PROPULSEUR, PREFIXE_PROPULSEUR),
                             (COMMANDE_MODE, PREFIXE_MODE)):
        if commande == famille or commande.startswith(prefixe):
            return famille
    return FAMILLE_DRAPEAU if commande.startswith(PREFIXE_DRAPEAU) else None


def pas_min_ligne(modele: ModeleNavire, donnees: Mapping[str, Any], nom: str) -> float | None:
    """Pas arrière maximal de la ligne à pas variable <nom> (fraction de P_D_max, < 0), publié aux postes
    (navires.helices[].pas_min, J4) : machine à modes, pas au levier −1 en mode manœuvre ([machine.dynamique]
    pas_arriere_levier) ; sinon [[helices]] pas_arriere_max ; None sans pas inversé. `donnees` : navire.toml lu."""
    if nom in lignes_mode(modele):
        dynamique = donnees.get("machine", {}).get("dynamique", {})
        if "pas_arriere_levier" in dynamique:
            return float(dynamique["pas_arriere_levier"])
    for helice in donnees.get("helices", ()):
        if helice.get("nom") == nom and "pas_arriere_max" in helice:
            return float(helice["pas_arriere_max"])
    return None


def borne_basse_pas(modele: ModeleNavire, donnees: Mapping[str, Any], nom: str) -> float:
    """Borne basse de l'ordre « pas_<nom> » (J4) : ORDRE_PAS_MIN (−1, levier) pour une ligne d'une machine à modes ;
    sinon le pas arrière maximal de la ligne ([[helices]] pas_arriere_max), 0 sans pas inversé (0.6.0)."""
    if nom in lignes_mode(modele):
        return ORDRE_PAS_MIN
    for helice in donnees.get("helices", ()):
        if helice.get("nom") == nom:
            return float(helice.get("pas_arriere_max", 0.0))
    return 0.0


def bornes_commandes(navire: NavireExercice) -> dict[str, tuple[float, float]]:
    """Intervalle permis de chaque commande que le navire accepte (SI). Une commande d'une autre famille que barre,
    regime, pas, drapeau, mode et propulseur n'a pas de bornes connues : elle n'y figure pas, et borner_ordres
    la refuse comme inconnue. Pas : [`borne_basse_pas` de la ligne, ORDRE_PAS_MAX] (J4) ; « pas » sans suffixe, qui se
    développe toujours, a les bornes de l'interface [ORDRE_PAS_MIN, ORDRE_PAS_MAX]."""
    par_famille = {
        COMMANDE_BARRE: (-navire.barre_max, navire.barre_max),
        COMMANDE_REGIME: (navire.regime_min, navire.regime_max),
        COMMANDE_PAS: (ORDRE_PAS_MIN, ORDRE_PAS_MAX),
        FAMILLE_DRAPEAU: (0.0, 1.0),
        COMMANDE_MODE: (0.0, 1.0),
        COMMANDE_PROPULSEUR: (-ORDRE_PROPULSEUR_MAX, ORDRE_PROPULSEUR_MAX),
        COMMANDE_EN_SERVICE: (1.0, float(max(1, len(propulseurs_commandables(navire.modele))))),
        COMMANDE_CHOIX_PROPULSEURS: (0.0, float(masque_tous(len(propulseurs_commandables(navire.modele))))),
    }
    bornes: dict[str, tuple[float, float]] = {}
    for commande in commandes_navire(navire):
        famille = famille_commande(commande)
        if famille == COMMANDE_PAS and commande.startswith(PREFIXE_PAS):
            bornes[commande] = (borne_basse_pas(navire.modele, navire.donnees, commande[len(PREFIXE_PAS):]),
                                ORDRE_PAS_MAX)
        elif famille is not None:
            bornes[commande] = par_famille[famille]
    return bornes


def borner_ordres(navire: NavireExercice, ordres: Mapping[str, float]) -> dict[str, float]:
    """Ordres développés (`developper`, familles du modèle), puis ramenés dans leurs bornes (`bornes_commandes`) ; un
    drapeau et un mode (J4) ramenés à 0 ou 1.

    KeyError (argument : nom de la commande) pour une commande que le navire n'a pas ; ValueError pour une valeur
    qui n'est pas un nombre fini. Rien n'est retenu si un seul ordre est refusé.
    """
    bornes = bornes_commandes(navire)
    retenus: dict[str, float] = {}
    for commande, valeur in developper(ordres, familles_modele(navire.modele)).items():
        if commande not in bornes:
            raise KeyError(commande)
        valeur = float(valeur)
        if not math.isfinite(valeur):
            raise ValueError(f"ordre « {commande} » : {valeur} n'est pas un nombre fini")
        bas, haut = bornes[commande]
        valeur = min(max(valeur, bas), haut)
        if commande.startswith((PREFIXE_DRAPEAU, PREFIXE_MODE)):
            valeur = 1.0 if valeur >= SEUIL_DRAPEAU else 0.0
        elif commande in (COMMANDE_EN_SERVICE, COMMANDE_CHOIX_PROPULSEURS):
            valeur = float(round(valeur))            # J6a : nombre entier ; 0.15.1 : masque entier
        retenus[commande] = valeur
    return retenus


def description_navire(navire: NavireExercice) -> dict[str, Any]:
    """Entrée du message « navires » (SI) : description de l'exercice, liste complète des commandes, hélices nommées,
    safrans nommés, propulseurs commandables et pas des positions du transmetteur s'il y a lieu (voir l'en-tête du
    module)."""
    description = navire.description()
    description["commandes"] = list(commandes_navire(navire))      # même place dans l'objet
    modele, donnees = navire.modele, navire.donnees
    variables = set(lignes_pas_variable(modele))
    if modele.noms_helices:
        helices = []
        for helice in donnees["helices"]:
            entree: dict[str, Any] = {"nom": str(helice["nom"]), "y": float(helice["y_P"])}
            if entree["nom"] in variables:
                entree.update(type=HELICE_PAS_VARIABLE, P_D_max=float(helice["P_D_max"]),
                              regime=float(helice["regime_tr_min"]) / 60.0)
                pas_min = pas_min_ligne(modele, donnees, entree["nom"])
                if pas_min is not None:          # J4 : pas inversé
                    entree["pas_min"] = pas_min
            helices.append(entree)
        description["helices"] = helices
    safrans = tuple(getattr(modele, "noms_safrans", ()))
    if safrans:
        description["safrans"] = [{"nom": nom, "y": ordonnee_safran(donnees, indice)}
                                  for indice, nom in enumerate(safrans)]
    propulseurs = propulseurs_commandables(modele)
    if propulseurs:
        Lpp = float(donnees["dimensions"]["Lpp"])
        par_nom = {propulseur["nom"]: propulseur for propulseur in donnees.get("propulseurs", [])}
        description["propulseurs"] = [{"nom": nom, "x": float(par_nom[nom]["x_prime"]) * Lpp,
                                       "poussee_max": float(par_nom[nom]["poussee_max_N"])}
                                      for nom in propulseurs]
        mode_requis = mode_requis_propulseurs(modele)
        if mode_requis:                  # 0.15.1 : propulseurs sans puissance hors de ce mode de la machine
            description["propulseurs_mode_requis"] = str(mode_requis)
    if variables and "transmetteur" in donnees:
        pas = {position["position"]: float(position["pas"])
               for position in donnees["transmetteur"]["positions"] if "pas" in position}
        for position in description["transmetteur"]:
            if "pas" not in position and position.get("position") in pas:
                position["pas"] = pas[position["position"]]
    air = air_lancement(navire)
    if air is not None:                  # J4 : air de lancement
        description["air_lancement"] = air
    passerelle = navire.passerelle()
    if passerelle is not None:           # J12a : passerelle et silhouette (vue 3D)
        description["passerelle"] = passerelle
    # J7 : feux de navigation (navire à passerelle déclarée) et sifflet (annexes I et III du RIPAM, `feux_navire`).
    # 0.18.0 : feux de pêche d'un navire de pêche ([identite] peche), à la fin de la liste.
    vue = donnees.get("postes_de_vue", {})
    feux = feux_navire(passerelle, float(donnees["dimensions"]["B"]), genre_peche(donnees), vue.get("z_feu_cote"), vue.get("x_feu_cote"))
    if feux:
        description["feux"] = feux
    description["sifflet"] = sifflet_navire(longueur_navire(navire))
    puissance = puissance_max_ligne(donnees)
    if puissance is not None:            # J7 : jauge de charge du conning
        description["puissance_max"] = puissance
    description["tirants"] = tirants_eau(donnees)    # 0.15.1 : capteurs de tirant d'eau (sondeur)
    radars = antennes_radar(description["nom"], donnees)
    if radars is not None:               # J20 : antennes radar, réglage d'installation de l'ARPA (MSC.192(79) § 5.9)
        description["radars"] = radars
    apparence = apparence_navire(donnees)
    # 0.18.0 : livrée nommée appliquée, résolue par le serveur ; seule sa table est publiée dans apparence.livrees (les
    # autres alourdiraient le message navires de 1,4 à 2,6 ko par navire : TAILLE_MAX_LIGNE).
    livree = str(getattr(navire, "livree", "") or "")
    livrees = apparence.pop("livrees", {})
    if livree and livree in livrees:
        apparence["livrees"] = {livree: livrees[livree]}
    if apparence:                        # J8 : livrée du modèle 3D ([apparence] de navire.toml), en fin de description
        description["apparence"] = apparence
    if livree and livree in livrees:
        description["livree"] = livree
    description["nom_ais"] = texte_ais(str(apparence.get("nom") or donnees["identite"]["nom"]))     # comme `flux._charge_statique`
    return description


def tirants_eau(donnees: Mapping[str, Any]) -> list[float]:
    """Tirants d'eau avant et arrière mesurés par les capteurs de tirant d'eau du navire (m, 0.15.1, demande d'ETDEL :
    « les tirants d'eau sont connus par le bateau lui-même ») : le tirant d'eau `d` de navire.toml aux deux, le navire
    étant sans assiette ni chargement variable (assiette et chargement plus tard ; 4DDL). Squat non compris : une
    échelle de tirant d'eau ou un capteur de pression se lit au port, navire stoppé ; en route, le sondeur sous la
    surface sous-estime donc la profondeur du squat, comme à bord avec le tirant d'eau statique. Constants pendant un
    exercice : publiés dans le message « navires » (TCP), rien dans l'état."""
    d = float(donnees["dimensions"]["d"])
    return [d, d]


def antennes_radar(nom: str, donnees: Mapping[str, Any]) -> list[dict[str, Any]] | None:
    """J20 : antennes radar du navire, TX A puis TX B ({bande, x, y, hauteur}, m, repère navire depuis O, hauteur
    au-dessus de la flottaison au repos), celles du processus radar (`antennes_du_navire` : `[[radars]]` ou positions
    ESTIME) ; None, signalé dans la console, si la fiche est illisible pour le radar. Constantes pendant un exercice."""
    from pytheas.serveur.capteurs.radar.antenne import antennes_du_navire

    try:
        antennes = antennes_du_navire(donnees)
    except (ValueError, KeyError, TypeError) as panne:
        print(f"radar : fiche de « {nom} » : {panne} : antennes non publiées (message navires)", flush=True)
        return None
    # Au centimètre : sans effet sur l'ARPA, message navires plus court (TAILLE_MAX_LIGNE).
    return [{"bande": a.bande, "x": round(a.x, 2), "y": round(a.y, 2), "hauteur": round(a.hauteur, 2)}
            for a in antennes]


def apparence_navire(donnees: Mapping[str, Any]) -> dict[str, str | float]:
    """J8 : section [apparence] de navire.toml, publiée telle quelle dans navires[].apparence (gabarit, livrée, nom
    peint, compagnie… ; clés lues par phileas/navires3d/livree.gd) : seules les chaînes et les nombres finis sont
    publiés (le protocole n'en accepte pas d'autres) ; {} sans section."""
    section = donnees.get("apparence")
    if not isinstance(section, Mapping):
        return {}
    apparence = _table_apparence(section)
    # 0.18.0 (J10) : livrées nommées ([apparence.livrees.<nom>], tables de chaînes et de nombres).
    livrees = section.get("livrees")
    if isinstance(livrees, Mapping):
        apparence["livrees"] = {str(nom): _table_apparence(table) for nom, table in livrees.items()
                                if isinstance(table, Mapping)}
    return apparence


def _table_apparence(section: Mapping[str, Any]) -> dict[str, Any]:
    apparence: dict[str, Any] = {}
    for cle, valeur in section.items():
        if isinstance(valeur, str):
            apparence[str(cle)] = valeur
        elif isinstance(valeur, (int, float)) and not isinstance(valeur, bool) and math.isfinite(valeur):
            apparence[str(cle)] = float(valeur)
    return apparence


def noms_livrees(donnees: Mapping[str, Any]) -> list[str]:
    """0.18.0 : noms des livrées nommées du navire ([apparence.livrees.<nom>]), dans l'ordre de navire.toml."""
    section = donnees.get("apparence")
    livrees = section.get("livrees") if isinstance(section, Mapping) else None
    return [str(nom) for nom, table in livrees.items() if isinstance(table, Mapping)] if isinstance(
        livrees, Mapping) else []


def puissance_max_ligne(donnees: Mapping[str, Any]) -> float | None:
    """J7 : puissance maximale d'une ligne d'arbres (kW), de [machine.dynamique] (puissance_max_kW, sinon
    puissance_MCR_kW) ; None si navire.toml ne la donne pas."""
    dynamique = donnees.get("machine", {}).get("dynamique", {}) if isinstance(donnees.get("machine"), Mapping) else {}
    for cle in ("puissance_max_kW", "puissance_MCR_kW"):
        if isinstance(dynamique, Mapping) and cle in dynamique:
            return float(dynamique[cle])
    return None


def noms_feux(navire: NavireExercice) -> tuple[str, ...]:
    """J7 : noms des feux de navigation du navire, dans l'ordre des bits de l'état ; () sans passerelle déclarée.
    0.18.0 : ceux de la description (`feux_navire`) : FEUX pour un navire de 50 m ou plus, liste du petit navire, feux
    de pêche à la fin."""
    return noms_feux_navire(navire.passerelle(), float(navire.donnees["dimensions"]["B"]), genre_peche(navire.donnees))


def longueur_navire(navire: NavireExercice) -> float:
    """J7 : longueur hors tout ([silhouette] L_OA), sinon Lpp (m) : classe du sifflet (annexe III du RIPAM)."""
    silhouette = navire.donnees.get("silhouette")
    if isinstance(silhouette, Mapping) and "L_OA" in silhouette:
        return float(silhouette["L_OA"])
    return float(navire.donnees["dimensions"]["Lpp"])


def air_lancement(navire: NavireExercice) -> dict[str, float] | None:
    """Pressions de l'air de lancement du navire (Pa) : {pression_max, pression_min, pression_alarme}, tirées de
    ctx["machine"]["air"] que publie le module machine (bar : pression_max_bar, pression_min_bar, alarme_bar ;
    registre, J4), évalué une fois sur l'état initial du modèle ; None sans air de lancement (ou si l'évaluation
    échoue)."""
    from pytheas.serveur.integrateur import evaluer
    from pytheas.commun.types import Commandes, EnvironnementLocal

    modele = navire.modele
    if not any(module.nom == MODULE_MACHINE for module in modele.modules):
        return None
    try:
        _, ctx = evaluer(modele, modele.etat_initial(), Commandes(),
                         EnvironnementLocal(masse_volumique_eau=float(navire.donnees["masse"]["masse_volumique_eau"])))
    except Exception:       # une évaluation impossible ne doit pas empêcher la description du navire
        return None
    air = ctx.get("machine", {}).get("air") if isinstance(ctx.get("machine"), dict) else None
    if not isinstance(air, Mapping):
        return None
    try:
        return {cle: float(air[source]) * PASCALS_PAR_BAR for cle, source in (
            ("pression_max", "pression_max_bar"), ("pression_min", "pression_min_bar"),
            ("pression_alarme", "alarme_bar"))}
    except (KeyError, TypeError, ValueError):
        return None


def message_navires(exercice: Exercice) -> dict[str, Any]:
    """Message « navires » complet : un navire par entrée, dans l'ordre du scénario."""
    return {"type": NAVIRES, "navires": [description_navire(navire) for navire in exercice.navires.values()]}

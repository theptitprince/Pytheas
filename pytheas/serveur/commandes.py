# ETDEL © 2026 — commandes des navires de l'exercice : noms, développement des ordres sans suffixe, bornage, description
"""Commandes qu'un poste peut donner à un navire de l'exercice, et description du navire pour les postes (0.6.0).

Noms des commandes (`Commandes.ordres`, SI ; contrat du registre `pytheas.serveur.physique` ; protocole § 5), dans
l'ordre de la liste d'un navire (`commandes_modele`) :
- module safrans : « barre » (rad, > 0 à tribord) ; navire à safrans nommés ([[safrans]] nom, 0.6.0 :
  `ModeleNavire.noms_safrans`) : puis « barre_<nom> » par safran, dans l'ordre de [[safrans]] ;
- module machine, hélices à pas fixe : « regime » (tr/s) ; hélices nommées ([[helices]] nom, 0.5.0 :
  `ModeleNavire.noms_helices`) : puis « regime_<nom> » par ligne d'arbres, dans l'ordre de [[helices]] ;
- module machine, hélices à pas variable (0.6.0, `ModeleNavire.noms_helices_pas_variable`, toujours nommées) :
  « pas » (fraction du pas maximal en avant P_D_max), puis « pas_<nom> » par ligne d'arbres, puis « drapeau_<nom> »
  par ligne (0 ou 1 ; 1 : ligne débrayée, hélice en drapeau) ; pas de « regime » : chaque ligne embrayée tourne à
  son régime constant (navire.toml) ;
- module propulseurs_lateraux : « propulseur » (0.6.0) dès qu'il y a au moins ORDRE_COMMUN_PROPULSEURS propulseurs
  commandables, puis « propulseur_<nom> » par propulseur ([[propulseurs]] nom : `propulseurs_commandables`), fraction
  du régime maximal du propulseur ; > 0 : poussée vers tribord (l'avant abat sur tribord pour un propulseur d'étrave).
La liste d'un navire de l'exercice (`commandes_navire`) est celle de l'exercice (`NavireExercice.commandes`),
complétée de celles que ses modules lisent (`commandes_modele`).

Développement, règle générale (0.6.0 ; « regime » seul en 0.5.0) : un ordre sans suffixe vaut pour toutes les pièces
nommées de sa famille (`familles_modele`) ; dès la réception (serveur réseau et `Monde.recevoir`), `developper` le
remplace, à sa place, par un ordre suffixé par pièce, de même valeur ; un ordre suffixé présent dans le même message
l'emporte sur ce développement. Familles : « barre » → « barre_<nom> » (safrans nommés) ; « regime » →
« regime_<nom> » (hélices nommées à pas fixe) ; « pas » → « pas_<nom> » (hélices à pas variable) ; « propulseur » →
« propulseur_<nom> » (au moins ORDRE_COMMUN_PROPULSEURS propulseurs). Les ordres en cours, le journal, l'accusé et le
rejeu ne portent donc, pour ces familles, que des ordres suffixés (`commandes_appliquees`). « drapeau_<nom> » n'a pas
d'ordre commun. Un navire sans pièce nommée garde « barre » et « regime » (0.4.0) ; un navire à un seul propulseur
n'a que « propulseur_<nom> » : ses trames sont celles de la 0.5.0, à l'octet près (ferry_hiroshima).

Bornage (`borner_ordres`, serveur réseau) : barres (« barre », « barre_<nom> ») à ±barre_max, régimes à
[regime_min, regime_max], pas à [ORDRE_PAS_MIN, ORDRE_PAS_MAX] (pas inversé : J4), propulseurs à
±ORDRE_PROPULSEUR_MAX ; un drapeau est ramené à 0 ou 1 (borné à [0, 1], puis 1 dès SEUIL_DRAPEAU). L'accusé rend les
valeurs retenues après développement et bornage.

Description (`description_navire`, `message_navires`) : l'entrée du message « navires » de l'exercice
(`NavireExercice.description`), dont la liste des commandes est remplacée par `commandes_navire`, complétée s'il y a
lieu des hélices nommées (« helices » : nom, y en m, dans l'ordre de [[helices]] ; hélice à pas variable, 0.6.0 :
type « CPP », P_D_max, regime en tr/s), des safrans nommés (« safrans » : nom, y en m, dans l'ordre de [[safrans]],
0.6.0), des propulseurs commandables (« propulseurs » : nom, x en m, poussée maximale en N) et, pour un navire à pas
variable, du pas de chaque position du transmetteur (« pas », fraction de P_D_max, si l'exercice ne l'y a pas déjà
mis). Un navire à pas fixe sans safran nommé ni pièce de la 0.6.0 a exactement la description de la 0.5.0 (mêmes
champs, même ordre, mêmes octets).

Les fonctions qui prennent un `navire` lisent ses attributs `modele` (ModeleNavire), `commandes`, `barre_max`,
`regime_min`, `regime_max`, `donnees` (navire.toml lu) et sa méthode `description()` (NavireExercice).
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Any, Mapping, Sequence

from pytheas.commun.bibliotheque import ordonnee_safran
from pytheas.commun.protocole import (
    COMMANDE_BARRE, COMMANDE_PAS, COMMANDE_PROPULSEUR, COMMANDE_REGIME, HELICE_PAS_VARIABLE, NAVIRES, ORDRE_PAS_MAX,
    ORDRE_PAS_MIN, ORDRE_PROPULSEUR_MAX, PREFIXE_BARRE, PREFIXE_DRAPEAU, PREFIXE_PAS, PREFIXE_PROPULSEUR,
    PREFIXE_REGIME,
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
# vaut 1 dès SEUIL_DRAPEAU (arrondi au plus proche, 0,5 vers 1).
SEUIL_DRAPEAU = 0.5


def commande_regime(nom_helice: str) -> str:
    """« regime_<nom> » : régime ordonné de la ligne d'arbres <nom> (pas fixe)."""
    return PREFIXE_REGIME + nom_helice


def commande_pas(nom_helice: str) -> str:
    """« pas_<nom> » (0.6.0) : pas ordonné de la ligne d'arbres <nom> (pas variable), fraction de P_D_max."""
    return PREFIXE_PAS + nom_helice


def commande_drapeau(nom_helice: str) -> str:
    """« drapeau_<nom> » (0.6.0) : 1 pour la ligne d'arbres <nom> débrayée, hélice en drapeau ; 0 embrayée."""
    return PREFIXE_DRAPEAU + nom_helice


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


def lignes_pas_fixe(modele: ModeleNavire) -> tuple[str, ...]:
    """Noms des lignes d'arbres nommées à pas fixe du modèle, dans l'ordre de [[helices]] ; () sans hélice nommée."""
    variables = set(lignes_pas_variable(modele))
    return tuple(nom for nom in getattr(modele, "noms_helices", ()) if nom not in variables)


def commandes_modele(modele: ModeleNavire) -> tuple[str, ...]:
    """Commandes lues par les modules du modèle (voir l'en-tête du module) : barre et barre_<nom> (safrans) ; regime et
    regime_<nom>, ou pas, pas_<nom> et drapeau_<nom> (machine) ; propulseur et propulseur_<nom> (propulseurs)."""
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
    propulseurs = propulseurs_commandables(modele)
    if len(propulseurs) >= ORDRE_COMMUN_PROPULSEURS:
        commandes.append(COMMANDE_PROPULSEUR)
    commandes.extend(commande_propulseur(nom) for nom in propulseurs)
    return tuple(commandes)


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
    """Famille d'une commande (« barre », « regime », « pas », « drapeau », « propulseur »), qui fixe ses bornes ;
    None pour une commande d'une autre famille."""
    for famille, prefixe in ((COMMANDE_BARRE, PREFIXE_BARRE), (COMMANDE_REGIME, PREFIXE_REGIME),
                             (COMMANDE_PAS, PREFIXE_PAS), (COMMANDE_PROPULSEUR, PREFIXE_PROPULSEUR)):
        if commande == famille or commande.startswith(prefixe):
            return famille
    return "drapeau" if commande.startswith(PREFIXE_DRAPEAU) else None


def bornes_commandes(navire: NavireExercice) -> dict[str, tuple[float, float]]:
    """Intervalle permis de chaque commande que le navire accepte (SI). Une commande d'une autre famille que barre,
    regime, pas, drapeau et propulseur n'a pas de bornes connues : elle n'y figure pas, et borner_ordres la refuse
    comme inconnue (aucune n'existe en 0.6.0)."""
    par_famille = {
        COMMANDE_BARRE: (-navire.barre_max, navire.barre_max),
        COMMANDE_REGIME: (navire.regime_min, navire.regime_max),
        COMMANDE_PAS: (ORDRE_PAS_MIN, ORDRE_PAS_MAX),
        "drapeau": (0.0, 1.0),
        COMMANDE_PROPULSEUR: (-ORDRE_PROPULSEUR_MAX, ORDRE_PROPULSEUR_MAX),
    }
    bornes: dict[str, tuple[float, float]] = {}
    for commande in commandes_navire(navire):
        famille = famille_commande(commande)
        if famille is not None:
            bornes[commande] = par_famille[famille]
    return bornes


def borner_ordres(navire: NavireExercice, ordres: Mapping[str, float]) -> dict[str, float]:
    """Ordres développés (`developper`, familles du modèle), puis ramenés dans leurs bornes (`bornes_commandes`) ; un
    drapeau ramené à 0 ou 1.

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
        if commande.startswith(PREFIXE_DRAPEAU):
            valeur = 1.0 if valeur >= SEUIL_DRAPEAU else 0.0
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
    if variables and "transmetteur" in donnees:
        pas = {position["position"]: float(position["pas"])
               for position in donnees["transmetteur"]["positions"] if "pas" in position}
        for position in description["transmetteur"]:
            if "pas" not in position and position.get("position") in pas:
                position["pas"] = pas[position["position"]]
    return description


def message_navires(exercice: Exercice) -> dict[str, Any]:
    """Message « navires » complet : un navire par entrée, dans l'ordre du scénario."""
    return {"type": NAVIRES, "navires": [description_navire(navire) for navire in exercice.navires.values()]}

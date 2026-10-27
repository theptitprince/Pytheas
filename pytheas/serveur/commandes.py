# ETDEL © 2026 — commandes des navires de l'exercice : noms, développement de « regime », bornage, description
"""Commandes qu'un poste peut donner à un navire de l'exercice, et description du navire pour les postes (0.5.0).

Noms des commandes (`Commandes.ordres`, SI ; contrat du registre `pytheas.serveur.physique` ; protocole § 5) :
- « barre » (rad) si le navire a un module safrans ; « regime » (tr/s) s'il a un module machine ;
- navire à hélices nommées ([[helices]] nom de navire.toml : `ModeleNavire.noms_helices`) avec un module machine :
  « regime_<nom> » pour chaque ligne d'arbres, dans l'ordre de [[helices]] ;
- navire avec un module propulseurs_lateraux : « propulseur_<nom> » pour chaque [[propulseurs]]
  (`ModeleNavire.noms_propulseurs` : `propulseurs_commandables`), fraction du régime maximal du propulseur, de −1 à
  +1 ; > 0 : poussée vers tribord (l'avant abat sur tribord pour un propulseur d'étrave).
La liste d'un navire de l'exercice (`commandes_navire`) est celle de l'exercice (`NavireExercice.commandes`),
complétée de celles que ses modules lisent (`commandes_modele`).

Développement (`developper`) : pour un navire à hélices nommées, « regime » est remplacé dès la réception (serveur
réseau et `Monde.recevoir`) par un « regime_<nom> » par hélice, de même valeur ; un « regime_<nom> » présent dans le
même message l'emporte sur ce développement. Les ordres en cours, le journal, l'accusé et le rejeu ne portent donc
que des « regime_<nom> » (`commandes_appliquees`). Un navire sans hélice nommée garde « regime » (0.4.0).

Bornage (`borner_ordres`, serveur réseau) : barre à ±barre_max, régimes (« regime » et « regime_<nom> ») à
[regime_min, regime_max], propulseurs à [−ORDRE_PROPULSEUR_MAX, ORDRE_PROPULSEUR_MAX] ; l'accusé rend les valeurs
retenues après développement et bornage.

Description (`description_navire`, `message_navires`) : l'entrée du message « navires » de l'exercice
(`NavireExercice.description`), dont la liste des commandes est remplacée par `commandes_navire`, complétée s'il y a
lieu des hélices nommées (« helices » : nom, y en m, dans l'ordre de [[helices]]) et des propulseurs commandables
(« propulseurs » : nom, x en m, poussée maximale en N). Un navire sans hélice nommée ni propulseur a exactement la
description de la 0.4.0 (mêmes champs, même ordre, mêmes octets).

Les fonctions qui prennent un `navire` lisent ses attributs `modele` (ModeleNavire), `commandes`, `barre_max`,
`regime_min`, `regime_max`, `donnees` (navire.toml lu) et sa méthode `description()` (NavireExercice).
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Any, Mapping, Sequence

from pytheas.commun.protocole import (
    COMMANDE_BARRE, COMMANDE_REGIME, NAVIRES, ORDRE_PROPULSEUR_MAX, PREFIXE_PROPULSEUR, PREFIXE_REGIME,
)

if TYPE_CHECKING:
    from pytheas.serveur.integrateur import ModeleNavire
    from pytheas.serveur.scenario.exercice import Exercice, NavireExercice

# Commande → module qui la lit (contrat des commandes du registre pytheas.serveur.physique), comme l'exercice.
COMMANDES_MODULES = ((COMMANDE_BARRE, "safrans"), (COMMANDE_REGIME, "machine"))
MODULE_PROPULSEURS = "propulseurs_lateraux"


def commande_regime(nom_helice: str) -> str:
    """« regime_<nom> » : régime ordonné de la ligne d'arbres <nom>."""
    return PREFIXE_REGIME + nom_helice


def commande_propulseur(nom_propulseur: str) -> str:
    """« propulseur_<nom> » : ordre du propulseur latéral <nom>."""
    return PREFIXE_PROPULSEUR + nom_propulseur


def propulseurs_commandables(modele: ModeleNavire) -> tuple[str, ...]:
    """Noms des propulseurs latéraux du navire ([[propulseurs]]) que lit un module propulseurs_lateraux du modèle ;
    () sans ce module (absent, ou désactivé par configuration)."""
    if not modele.noms_propulseurs or all(module.nom != MODULE_PROPULSEURS for module in modele.modules):
        return ()
    return tuple(modele.noms_propulseurs)


def commandes_modele(modele: ModeleNavire) -> tuple[str, ...]:
    """Commandes lues par les modules du modèle : barre, regime, regime_<nom> de chaque hélice nommée (machine),
    propulseur_<nom> de chaque propulseur (module propulseurs_lateraux)."""
    modules = {module.nom for module in modele.modules}
    commandes = [commande for commande, module in COMMANDES_MODULES if module in modules]
    if COMMANDE_REGIME in commandes:
        commandes.extend(commande_regime(nom) for nom in modele.noms_helices)
    commandes.extend(commande_propulseur(nom) for nom in propulseurs_commandables(modele))
    return tuple(commandes)


def commandes_navire(navire: NavireExercice) -> tuple[str, ...]:
    """Commandes que le navire accepte dans un message ordres (liste « commandes » du message navires) : celles de
    l'exercice, puis celles de ses modules qui n'y sont pas, sans doublon."""
    return tuple(dict.fromkeys((*navire.commandes, *commandes_modele(navire.modele))))


def commandes_appliquees(navire: NavireExercice) -> tuple[str, ...]:
    """Commandes qui peuvent figurer dans les ordres en cours du navire (Commandes.ordres, journal, rejeu) : celles
    qu'il accepte, moins « regime » pour un navire à hélices nommées (toujours développé)."""
    commandes = commandes_navire(navire)
    if navire.modele.noms_helices:
        commandes = tuple(commande for commande in commandes if commande != COMMANDE_REGIME)
    return commandes


def developper(ordres: Mapping[str, float], noms_helices: Sequence[str]) -> dict[str, float]:
    """Ordres où « regime » est remplacé par un « regime_<nom> » par hélice nommée, à sa place, sauf ceux que le
    message donne lui-même (ils l'emportent). Sans hélice nommée, ou sans « regime », une copie des ordres."""
    if not noms_helices or COMMANDE_REGIME not in ordres:
        return dict(ordres)
    developpes: dict[str, float] = {}
    for commande, valeur in ordres.items():
        if commande != COMMANDE_REGIME:
            developpes[commande] = valeur
            continue
        for nom in noms_helices:
            cle = commande_regime(nom)
            if cle not in ordres:
                developpes[cle] = valeur
    return developpes


def bornes_commandes(navire: NavireExercice) -> dict[str, tuple[float, float]]:
    """Intervalle permis de chaque commande que le navire accepte (SI). Une commande d'une autre famille que barre,
    regime, regime_<nom> et propulseur_<nom> n'a pas de bornes connues : elle n'y figure pas, et borner_ordres la
    refuse comme inconnue (aucune n'existe en 0.5.0)."""
    regimes = (navire.regime_min, navire.regime_max)
    propulseurs = (-ORDRE_PROPULSEUR_MAX, ORDRE_PROPULSEUR_MAX)
    bornes: dict[str, tuple[float, float]] = {}
    for commande in commandes_navire(navire):
        if commande == COMMANDE_BARRE:
            bornes[commande] = (-navire.barre_max, navire.barre_max)
        elif commande == COMMANDE_REGIME or commande.startswith(PREFIXE_REGIME):
            bornes[commande] = regimes
        elif commande.startswith(PREFIXE_PROPULSEUR):
            bornes[commande] = propulseurs
    return bornes


def borner_ordres(navire: NavireExercice, ordres: Mapping[str, float]) -> dict[str, float]:
    """Ordres développés (`developper`), puis ramenés dans leurs bornes (`bornes_commandes`).

    KeyError (argument : nom de la commande) pour une commande que le navire n'a pas ; ValueError pour une valeur
    qui n'est pas un nombre fini. Rien n'est retenu si un seul ordre est refusé.
    """
    bornes = bornes_commandes(navire)
    retenus: dict[str, float] = {}
    for commande, valeur in developper(ordres, navire.modele.noms_helices).items():
        if commande not in bornes:
            raise KeyError(commande)
        valeur = float(valeur)
        if not math.isfinite(valeur):
            raise ValueError(f"ordre « {commande} » : {valeur} n'est pas un nombre fini")
        bas, haut = bornes[commande]
        retenus[commande] = min(max(valeur, bas), haut)
    return retenus


def description_navire(navire: NavireExercice) -> dict[str, Any]:
    """Entrée du message « navires » (SI) : description de l'exercice, liste complète des commandes, hélices nommées
    et propulseurs commandables s'il y en a (voir l'en-tête du module)."""
    description = navire.description()
    description["commandes"] = list(commandes_navire(navire))      # même place dans l'objet
    modele, donnees = navire.modele, navire.donnees
    if modele.noms_helices:
        description["helices"] = [{"nom": str(helice["nom"]), "y": float(helice["y_P"])}
                                  for helice in donnees["helices"]]
    propulseurs = propulseurs_commandables(modele)
    if propulseurs:
        Lpp = float(donnees["dimensions"]["Lpp"])
        par_nom = {propulseur["nom"]: propulseur for propulseur in donnees.get("propulseurs", [])}
        description["propulseurs"] = [{"nom": nom, "x": float(par_nom[nom]["x_prime"]) * Lpp,
                                       "poussee_max": float(par_nom[nom]["poussee_max_N"])}
                                      for nom in propulseurs]
    return description


def message_navires(exercice: Exercice) -> dict[str, Any]:
    """Message « navires » complet : un navire par entrée, dans l'ordre du scénario."""
    return {"type": NAVIRES, "navires": [description_navire(navire) for navire in exercice.navires.values()]}

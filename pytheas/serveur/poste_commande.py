# ETDEL © 2026 — poste aux commandes par groupe d'organes : qui tient machines, safrans et propulseurs
"""Poste aux commandes d'un navire (décision d'ETDEL du 07/11/2026 : on prend la commande levier par levier).

Tenu par le serveur, par navire et par groupe d'organes, pour que tous les postes voient la même chose : plusieurs postes
peuvent se partager un navire ; un poste (identifiant de fenêtre aujourd'hui, chaîne opaque ici) tient les groupes qu'il a
pris, et allume ses voyants d'après l'état publié.

Groupes (`groupes_navire`) : machines (leviers ou régime, pas, mode, drapeaux), un groupe par safran commandé un à un
(safran_<nom>, navires à au moins deux safrans) ou barre (barre commune), propulseurs (ordre commun et choix).

Prise (`appuyer`), règles réunies ici pour rester faciles à changer :
- un groupe : le poste le prend ;
- `GROUPE_SAFRANS` : tous les safrans (bouton synchro du conning, touche TAKE OVER du pilote automatique) ;
- sans groupe : tout ce que le poste peut tenir ;
- prendre ce qu'on tient déjà ne change rien : rien ne bascule, la commande ne se rend pas, elle se perd seulement quand un
  autre poste la prend, ou quand le poste part (groupe vacant).

Au départ, tout est vacant (`PREMIER_POSTE_PREND_TOUT` faux : on ne prend la commande que par les boutons) ; la tout-en-un,
exclusive sur son navire, tient tout.

La synchro n'est pas ici (ETDEL, 07/11/2026, « fonctionnement à bord ») : elle est locale au poste, qui donne simplement la
même valeur à ses deux safrans, chacun par son ordre ; le serveur ne voit que des ordres de safrans.

Rien ici ne touche au monde : les changements de poste sont des événements sans effet (journal des cabines).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Iterable

from pytheas.commun.protocole import (
    COMMANDE_BARRE, COMMANDE_CHOIX_PROPULSEURS, COMMANDE_EN_SERVICE, COMMANDE_MODE, COMMANDE_PAS, COMMANDE_PROPULSEUR,
    COMMANDE_REGIME, GROUPE_BARRE, GROUPE_MACHINES, GROUPE_PROPULSEURS, GROUPE_SAFRANS, PREFIXE_BARRE,
    PREFIXE_GROUPE_SAFRAN,
)
from pytheas.serveur.commandes import FAMILLE_DRAPEAU, commandes_navire, famille_commande

if TYPE_CHECKING:
    from pytheas.serveur.scenario.exercice import NavireExercice

# Choix d'ETDEL (07/11/2026, « uniquement de cette façon ») : personne n'a la commande avant d'avoir pressé un bouton.
# Vrai : la première fenêtre liée au navire prend tout, comme avant (les essais écrits avant la commande par groupe
# s'en servent : tests/conftest.py).
PREMIER_POSTE_PREND_TOUT = False

_FAMILLES_MACHINES = (COMMANDE_REGIME, COMMANDE_PAS, COMMANDE_MODE, FAMILLE_DRAPEAU)
_FAMILLES_PROPULSEURS = (COMMANDE_PROPULSEUR, COMMANDE_EN_SERVICE, COMMANDE_CHOIX_PROPULSEURS)


def groupe_safran(nom: str) -> str:
    """« safran_<nom> » : groupe du safran <nom> (safrans commandés un à un)."""
    return PREFIXE_GROUPE_SAFRAN + nom


@dataclass
class PosteCommande:
    """Poste aux commandes d'un navire : groupe → poste qui le tient ("" : vacant)."""
    groupes: dict[str, str] = field(default_factory=dict)

    def safrans(self) -> tuple[str, ...]:
        """Groupes des safrans du navire, dans son ordre : un par safran commandé un à un, ou la barre commune."""
        return tuple(groupe for groupe in self.groupes
                     if groupe == GROUPE_BARRE or groupe.startswith(PREFIXE_GROUPE_SAFRAN))

    def tenus_par(self, poste: str) -> list[str]:
        """Groupes tenus par ce poste, dans l'ordre du navire."""
        return [groupe for groupe, tenu_par in self.groupes.items() if poste and tenu_par == poste]

    def vacant(self) -> bool:
        return not any(self.groupes.values())

    def copie(self) -> PosteCommande:
        return PosteCommande(dict(self.groupes))


def groupes_navire(navire: NavireExercice) -> tuple[str, ...]:
    """Groupes d'organes du navire d'après ses commandes : machines, puis ses safrans (un groupe par safran commandé un à
    un s'il en a au moins deux, sinon barre), puis propulseurs ; seulement ceux qu'il a."""
    familles = {famille_commande(commande) for commande in commandes_navire(navire)}
    groupes: list[str] = []
    if familles.intersection(_FAMILLES_MACHINES):
        groupes.append(GROUPE_MACHINES)
    safrans = tuple(getattr(navire.modele, "noms_safrans", ()))
    if len(safrans) >= 2:
        groupes.extend(groupe_safran(nom) for nom in safrans)
    elif COMMANDE_BARRE in familles:
        groupes.append(GROUPE_BARRE)
    if familles.intersection(_FAMILLES_PROPULSEURS):
        groupes.append(GROUPE_PROPULSEURS)
    return tuple(groupes)


def poste_commande_navire(navire: NavireExercice, ancien: PosteCommande | None = None) -> PosteCommande:
    """Poste aux commandes du navire ; `ancien` (même nom, modèle peut-être changé à la préparation) : les groupes qui
    existent encore gardent leur poste."""
    anciens = ancien.groupes if ancien is not None else {}
    return PosteCommande({groupe: anciens.get(groupe, "") for groupe in groupes_navire(navire)})


def boutons_admis(etat: PosteCommande) -> tuple[str, ...]:
    """Ce qu'on peut prendre sur ce navire : ses groupes, et tous ses safrans s'il en a."""
    return (*etat.groupes, *((GROUPE_SAFRANS,) if etat.safrans() else ()))


def appuyer(etat: PosteCommande, bouton: str, poste: str) -> None:
    """Le poste prend `bouton` (voir l'en-tête du module) ; "" : tout ce qu'il y a à tenir. ValueError pour ce que le navire
    n'a pas."""
    if not bouton:
        groupes: Iterable[str] = tuple(etat.groupes)
    elif bouton not in boutons_admis(etat):
        raise ValueError(bouton)
    elif bouton == GROUPE_SAFRANS:
        groupes = etat.safrans()
    else:
        groupes = (bouton,)
    for groupe in groupes:
        etat.groupes[groupe] = poste


def liberer(etat: PosteCommande, poste: str) -> bool:
    """Le poste part : ses groupes deviennent vacants ; vrai si quelque chose a changé."""
    tenus = etat.tenus_par(poste)
    for groupe in tenus:
        etat.groupes[groupe] = ""
    return bool(tenus)


def groupes_requis(etat: PosteCommande, ordres: Iterable[str]) -> list[str]:
    """Groupes que le poste doit tenir pour donner ces ordres (commandes telles que reçues, avant développement), sans
    doublon. Une commande sans groupe sur ce navire n'en demande aucun : le bornage des ordres la refusera comme inconnue."""
    safrans = etat.safrans()
    requis: dict[str, None] = {}
    for commande in ordres:
        famille = famille_commande(commande)
        groupes: tuple[str, ...] = ()
        if famille in _FAMILLES_MACHINES:
            groupes = (GROUPE_MACHINES,)
        elif famille in _FAMILLES_PROPULSEURS:
            groupes = (GROUPE_PROPULSEURS,)
        elif famille == COMMANDE_BARRE:
            groupes = safrans if commande == COMMANDE_BARRE or GROUPE_BARRE in etat.groupes \
                else (groupe_safran(commande[len(PREFIXE_BARRE):]),)
        requis.update((groupe, None) for groupe in groupes if groupe in etat.groupes)
    return list(requis)

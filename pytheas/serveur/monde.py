# ETDEL © 2026 — monde simulé : navires, environnement local, commandes journalisées, pas de simulation
"""Le monde fait avancer tous les navires d'un pas fixe.

Ordre d'un pas (§ 4.8) :
1. les commandes reçues depuis le pas précédent sont appliquées et journalisées avec le numéro du pas ;
2. l'environnement local de chaque navire est calculé (il peut faire avancer les générateurs du navire) ;
3. chaque navire est intégré par RK4, puis ses modules mettent à jour leurs états discrets.

L'heure de simulation vaut numero_pas × dt : elle ne dérive pas par accumulation d'arrondis.
Contacts entre navires, trafic et vectorisation multi-navires viendront avec leurs jalons.
"""

from __future__ import annotations

import copy
from dataclasses import dataclass, field
from typing import Callable, Mapping

from pytheas.commun.types import Commandes, EnvironnementLocal, EtatNavire
from pytheas.serveur.integrateur import ModeleNavire, pas_rk4

PAS_NOMINAL = 0.02  # s : pas fixe de 20 ms (§ 4.8)

FournisseurEnvironnement = Callable[[str, EtatNavire, int], tuple[EnvironnementLocal, dict]]
"""(nom du navire, état, numéro du pas) → (environnement local, nouvel état des générateurs du navire)."""


def environnement_calme(nom: str, etat: EtatNavire, numero_pas: int) -> tuple[EnvironnementLocal, dict]:
    """Eau profonde, sans vent ni courant ; ne consomme aucun aléa."""
    return EnvironnementLocal(), etat.aleas


@dataclass
class EntreeJournal:
    numero_pas: int
    navire: str
    ordres: Mapping[str, float]


@dataclass
class Monde:
    dt: float = PAS_NOMINAL
    environnement: FournisseurEnvironnement = environnement_calme
    modeles: dict[str, ModeleNavire] = field(default_factory=dict)
    etats: dict[str, EtatNavire] = field(default_factory=dict)
    commandes: dict[str, Commandes] = field(default_factory=dict)
    numero_pas: int = 0
    journal: list[EntreeJournal] = field(default_factory=list)
    _en_attente: list[tuple[str, dict]] = field(default_factory=list, repr=False)

    @property
    def heure(self) -> float:
        """Heure de simulation (s) depuis le début de l'exercice."""
        return self.numero_pas * self.dt

    def ajouter_navire(self, nom: str, modele: ModeleNavire, etat: EtatNavire) -> None:
        if nom in self.modeles:
            raise ValueError(f"navire « {nom} » déjà présent")
        self.modeles[nom] = modele
        self.etats[nom] = etat
        self.commandes[nom] = Commandes()

    def recevoir(self, navire: str, ordres: Mapping[str, float]) -> None:
        """Ordres reçus : appliqués au début du prochain pas."""
        if navire not in self.modeles:
            raise KeyError(f"navire inconnu : {navire}")
        self._en_attente.append((navire, dict(ordres)))

    def avancer(self) -> None:
        """Un pas de simulation pour tous les navires."""
        for navire, ordres in self._en_attente:
            self.commandes[navire] = self.commandes[navire].avec(ordres)
            self.journal.append(EntreeJournal(self.numero_pas, navire, ordres))
        self._en_attente.clear()

        for nom, modele in self.modeles.items():
            etat = self.etats[nom]
            env, aleas = self.environnement(nom, etat, self.numero_pas)
            if aleas is not etat.aleas:
                etat = EtatNavire(etat.eta, etat.nu, etat.actionneurs, etat.discrets, aleas)
            self.etats[nom] = pas_rk4(modele, etat, self.commandes[nom], env, self.dt)
        self.numero_pas += 1

    # --- Sauvegarde et restauration (retour arrière, prédicteur) ------------------------------
    def instantane(self) -> dict:
        """Copie indépendante de tout ce qui évolue : suffit pour repartir au bit près."""
        return {
            "numero_pas": self.numero_pas,
            "etats": {nom: etat.copie() for nom, etat in self.etats.items()},
            "commandes": dict(self.commandes),
            "en_attente": copy.deepcopy(self._en_attente),
        }

    def restaurer(self, instantane: dict) -> None:
        self.numero_pas = instantane["numero_pas"]
        self.etats = {nom: etat.copie() for nom, etat in instantane["etats"].items()}
        self.commandes = dict(instantane["commandes"])
        self._en_attente = copy.deepcopy(instantane["en_attente"])
        self.journal = [entree for entree in self.journal if entree.numero_pas < self.numero_pas]

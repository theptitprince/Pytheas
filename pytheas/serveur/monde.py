# ETDEL © 2026 — monde simulé : navires, environnement local, commandes et réglages journalisés, pas de simulation
"""Le monde fait avancer tous les navires d'un pas fixe.

Ordre d'un pas (§ 4.8) :
1. les commandes reçues depuis le pas précédent sont appliquées et journalisées avec le numéro du pas (`journal`) ;
   de même les réglages d'environnement déposés (`journal_environnement`), dans l'ordre de leur dépôt ;
2. l'environnement local de chaque navire est calculé par le fournisseur d'environnement, avec les réglages en
   vigueur (il peut faire avancer les générateurs du navire) ;
3. chaque navire est intégré par RK4, puis ses modules mettent à jour leurs états discrets.

Réglages d'environnement (J1b, § 11.1) : vent et courant uniformes de l'exercice (`ReglagesEnvironnement`, convention
marine, directions vraies). Les réglages initiaux sont donnés à la construction (scénario) ; chaque réglage déposé
par `regler_environnement` s'applique au début du pas suivant, comme une commande, et entre dans
`journal_environnement` avec le numéro de ce pas : un rejeu qui redépose chaque réglage juste avant son pas retrouve
la trajectoire au bit près. `regler_environnement` peut être appelée depuis un autre thread que celui qui fait
avancer le monde (le serveur réseau, pendant que la boucle physique tourne) : le dépôt est protégé par un verrou.

Ordres d'un navire à hélices nommées (0.5.0, `pytheas.serveur.commandes`) : `recevoir` y développe « regime » en un
« regime_<nom> » par hélice (`ModeleNavire.noms_helices`), un « regime_<nom> » du même dépôt l'emportant ; les ordres
en cours, le journal et donc le rejeu ne portent que des « regime_<nom> ». Un navire sans hélice nommée garde
« regime ». Le monde ne borne pas les ordres : c'est le serveur réseau qui le fait, avant de les déposer.

L'heure de simulation vaut numero_pas × dt : elle ne dérive pas par accumulation d'arrondis.
Contacts entre navires, trafic et vectorisation multi-navires viendront avec leurs jalons.
"""

from __future__ import annotations

import copy
import threading
from dataclasses import dataclass, field
from typing import Callable, Mapping

from pytheas.commun.types import Commandes, EnvironnementLocal, EtatNavire, ReglagesEnvironnement
from pytheas.serveur.commandes import developper
from pytheas.serveur.integrateur import ModeleNavire, pas_rk4

PAS_NOMINAL = 0.02  # s : pas fixe de 20 ms (§ 4.8)

FournisseurEnvironnement = Callable[[str, EtatNavire, int, ReglagesEnvironnement], tuple[EnvironnementLocal, dict]]
"""(nom du navire, état, numéro du pas, réglages en vigueur) → (environnement local, nouvel état des générateurs du
navire). Vecteurs d'EnvironnementLocal dans le repère de calcul, sens « vers où va le fluide » ; la conversion des
directions vraies des réglages vers le repère de calcul se fait par la convergence γ à la position du navire
(ψ_g = ψ − γ, § 4.7). Fonction pure (§ 4.5) : le monde, la publication et le prédicteur l'appellent chacun de leur
côté."""


def environnement_calme(nom: str, etat: EtatNavire, numero_pas: int,
                        reglages: ReglagesEnvironnement) -> tuple[EnvironnementLocal, dict]:
    """Eau profonde, sans vent ni courant quels que soient les réglages ; ne consomme aucun aléa."""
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
    # Réglages d'environnement en vigueur (réglages initiaux : ceux du scénario) et journal de leurs changements.
    reglages_environnement: ReglagesEnvironnement = field(default_factory=ReglagesEnvironnement)
    journal_environnement: list[tuple[int, ReglagesEnvironnement]] = field(default_factory=list)
    _en_attente: list[tuple[str, dict]] = field(default_factory=list, repr=False)
    _environnement_en_attente: list[ReglagesEnvironnement] = field(default_factory=list, repr=False)
    _verrou_environnement: threading.Lock = field(default_factory=threading.Lock, repr=False, compare=False)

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
        """Ordres reçus : appliqués au début du prochain pas ; « regime » développé par hélice nommée."""
        if navire not in self.modeles:
            raise KeyError(f"navire inconnu : {navire}")
        self._en_attente.append((navire, developper(ordres, getattr(self.modeles[navire], "noms_helices", ()))))

    def regler_environnement(self, reglages: ReglagesEnvironnement) -> None:
        """Réglages d'environnement déposés : appliqués au début du prochain pas et journalisés avec son numéro.

        Appelable depuis un autre thread que celui qui fait avancer le monde.
        """
        if not isinstance(reglages, ReglagesEnvironnement):
            raise TypeError(f"ReglagesEnvironnement attendu, reçu {type(reglages).__name__}")
        with self._verrou_environnement:
            self._environnement_en_attente.append(reglages)

    def avancer(self) -> None:
        """Un pas de simulation pour tous les navires."""
        for navire, ordres in self._en_attente:
            self.commandes[navire] = self.commandes[navire].avec(ordres)
            self.journal.append(EntreeJournal(self.numero_pas, navire, ordres))
        self._en_attente.clear()
        with self._verrou_environnement:
            deposes, self._environnement_en_attente = self._environnement_en_attente, []
        for reglages in deposes:
            self.reglages_environnement = reglages
            self.journal_environnement.append((self.numero_pas, reglages))

        reglages = self.reglages_environnement
        for nom, modele in self.modeles.items():
            etat = self.etats[nom]
            env, aleas = self.environnement(nom, etat, self.numero_pas, reglages)
            if aleas is not etat.aleas:
                etat = EtatNavire(etat.eta, etat.nu, etat.actionneurs, etat.discrets, aleas)
            self.etats[nom] = pas_rk4(modele, etat, self.commandes[nom], env, self.dt)
        self.numero_pas += 1

    # --- Sauvegarde et restauration (retour arrière, prédicteur) ------------------------------
    def instantane(self) -> dict:
        """Copie indépendante de tout ce qui évolue : suffit pour repartir au bit près."""
        with self._verrou_environnement:
            environnement_en_attente = list(self._environnement_en_attente)
        return {
            "numero_pas": self.numero_pas,
            "etats": {nom: etat.copie() for nom, etat in self.etats.items()},
            "commandes": dict(self.commandes),
            "en_attente": copy.deepcopy(self._en_attente),
            "reglages_environnement": self.reglages_environnement,       # immuable
            "environnement_en_attente": environnement_en_attente,
        }

    def restaurer(self, instantane: dict) -> None:
        self.numero_pas = instantane["numero_pas"]
        self.etats = {nom: etat.copie() for nom, etat in instantane["etats"].items()}
        self.commandes = dict(instantane["commandes"])
        self._en_attente = copy.deepcopy(instantane["en_attente"])
        self.reglages_environnement = instantane["reglages_environnement"]
        with self._verrou_environnement:
            self._environnement_en_attente = list(instantane["environnement_en_attente"])
        self.journal = [entree for entree in self.journal if entree.numero_pas < self.numero_pas]
        self.journal_environnement = [entree for entree in self.journal_environnement
                                      if entree[0] < self.numero_pas]

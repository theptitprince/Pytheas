# ETDEL © 2026 — boucle physique temps réel : thread dédié, pas fixe, accumulateur et rattrapage (§ 4.8)
"""Boucle temps réel du serveur.

Thread dédié, hors asyncio (asyncio ne sert qu'au réseau) ; cadence par `time.sleep` et `time.perf_counter`.
Sous Windows, Python 3.11 et plus utilise une minuterie haute résolution pour `time.sleep`.

Le nombre de pas dû est calculé à partir du temps écoulé (multiplié par l'accélération, nul en pause) ; la
boucle ne saute ni ne réordonne aucun pas : l'heure de simulation (numero_pas × dt) ne dérive pas. Un tour de
rattrapage dure au plus DUREE_TOUR s d'horloge (plus un pas), puis la boucle relit horloge, pause et accélération ;
en surcharge ordinaire le temps dû non rattrapé reste dû (retard gardé et publié).
Le retard est en revanche ABANDONNÉ, pas rattrapé (décision d'ETDEL, 01/12/2026), dans trois cas : quand l'instructeur
baisse l'accélération (sinon ×1 continuerait d'avancer à la vitesse maximale de la machine), à la sortie de pause
(le temps dû est rabattu sur numero_pas × dt) et après un gel de la machine (un saut d'horloge de plus de SEUIL_GEL s
entre deux tours n'est pas compté en temps dû). Il s'ajoute au cumul `retard_abandonne` (s de simulation depuis le
début de l'exercice), publié et affiché : jamais masqué. En pause, aucun pas n'est calculé.
Un retard persistant (machine trop lente) est mesuré et publié, jamais masqué : `retard_actuel` compte le temps dû à
l'instant où on le lit, temps de rattrapage compris (référence posée par la boucle en début de tour), et
`acceleration_effective` donne l'accélération tenue sur FENETRE_CADENCE s d'horloge. Aucune de ces mesures d'horloge
n'entre dans le monde : elles ne changent ni l'ordre ni le nombre des pas, seulement le temps dû.
Les commandes déposées par le réseau sont transmises au monde avant chaque pas, donc appliquées au début du
pas suivant et journalisées avec son numéro.
"""

from __future__ import annotations

import collections
import queue
import threading
import time
from dataclasses import dataclass
from typing import Callable, Mapping

from pytheas.serveur.monde import Monde

ACCELERATION_MAX = 20.0   # ×1 à ×20 en temps réel (§ 3)
# ESTIME : fenêtre de l'accélération effective, en s d'horloge hors pause. Méthode : l'heure atteinte avance par pas
# entiers de 20 ms, d'où une erreur de quantification de dt / fenêtre (0,4 % sur 5 s, 2 % sur la durée minimale de
# 1 s), sous le seuil de 5 % du poste instructeur ; 5 s laissent voir une baisse de cadence en quelques secondes.
FENETRE_CADENCE = 5.0
DUREE_CADENCE_MIN = 1.0   # ESTIME : même méthode ; en deçà (départ, reprise, accélération changée), pas de valeur
# ESTIME : durée d'horloge d'un tour de rattrapage, au plus (plus un pas). Méthode : période des états publiés
# (PERIODE_ETATS, 0,1 s) ; un ordre de pause ou d'accélération prend effet en moins d'une période, quelle que soit la
# surcharge.
DUREE_TOUR = 0.1
# ESTIME : saut d'horloge entre deux tours au-delà duquel on parle de gel (le retard est abandonné). Méthode : 10 fois
# DUREE_TOUR ; un tour normal dure au plus DUREE_TOUR plus un pas et un pas lent, un ralentissement ordinaire, quelques
# dizaines de ms : 1 s est nettement au-delà de tout cela et bien en deçà d'un gel du PC.
SEUIL_GEL = 1.0


@dataclass
class Statistiques:
    pas_effectues: int = 0
    duree_pas_moyenne: float = 0.0   # s, durée de calcul d'un pas
    duree_pas_max: float = 0.0       # s
    retard: float = 0.0              # s de simulation en retard sur l'horloge (0 en temps réel tenu)
    retard_max: float = 0.0          # aux fins de tour


class BouclePhysique(threading.Thread):
    """Fait avancer un `Monde` en temps réel (ou accéléré) dans son propre thread."""

    def __init__(self, monde: Monde, acceleration: float = 1.0,
                 apres_pas: Callable[[Monde], None] | None = None) -> None:
        super().__init__(name="boucle-physique", daemon=True)
        self.monde = monde
        self._acceleration = self._borner(acceleration)
        self._en_pause = False
        self._arret = threading.Event()
        self._commandes: queue.SimpleQueue[tuple[str, dict]] = queue.SimpleQueue()
        self._verrou = threading.Lock()
        self._apres_pas = apres_pas
        self.stats = Statistiques()
        # (horloge, temps dû, taux) posé en début de tour : base de `retard_actuel`, lisible de tout thread.
        self._reference = (time.perf_counter(), monde.numero_pas * monde.dt, 0.0)
        self._cadence: collections.deque[tuple[float, int]] = collections.deque()
        self._acceleration_cadence = self._acceleration
        self._retard_abandonne = 0.0       # s de simulation abandonnées depuis le début (écrit par la boucle seule)

    # --- Réglages, appelables depuis un autre thread -------------------------------------
    @staticmethod
    def _borner(acceleration: float) -> float:
        if not 0.0 < acceleration <= ACCELERATION_MAX:
            raise ValueError(f"accélération hors de ]0, {ACCELERATION_MAX}] : {acceleration}")
        return float(acceleration)

    @property
    def acceleration(self) -> float:
        """Accélération en vigueur (lecture depuis un autre thread : état publié par le réseau)."""
        with self._verrou:
            return self._acceleration

    @property
    def en_pause(self) -> bool:
        """Vrai si la boucle est en pause (lecture depuis un autre thread)."""
        with self._verrou:
            return self._en_pause

    def regler_acceleration(self, acceleration: float) -> None:
        with self._verrou:
            self._acceleration = self._borner(acceleration)

    def pause(self, en_pause: bool = True) -> None:
        with self._verrou:
            self._en_pause = en_pause

    def retard_actuel(self) -> float:
        """s de simulation dues par l'horloge et pas encore calculées, à l'instant de l'appel (tout thread) : le
        temps passé à rattraper y entre ; nul en temps réel tenu, à un pas près."""
        horloge, temps_du, taux = self._reference
        return max(0.0, temps_du + (time.perf_counter() - horloge) * taux - self.monde.numero_pas * self.monde.dt)

    def retard_abandonne(self) -> float:
        """Cumul, en s de simulation, du retard abandonné (sortie de pause, gel) ; mesure d'horloge, hors du monde."""
        return self._retard_abandonne

    def acceleration_effective(self) -> float | None:
        """Heure de simulation gagnée / temps d'horloge écoulé, sur les FENETRE_CADENCE dernières s d'horloge ; None
        en pause et tant que la fenêtre (vidée en pause et à chaque changement d'accélération) couvre moins de
        DUREE_CADENCE_MIN s. Un échantillon par appel : un seul lecteur (la publication)."""
        horloge = time.perf_counter()
        acceleration, en_pause = self.acceleration, self.en_pause
        echantillons = self._cadence
        if en_pause or acceleration != self._acceleration_cadence:
            echantillons.clear()
            self._acceleration_cadence = acceleration
        if en_pause:
            return None
        echantillons.append((horloge, self.monde.numero_pas))
        while horloge - echantillons[0][0] > FENETRE_CADENCE:
            echantillons.popleft()
        duree = horloge - echantillons[0][0]
        if duree < DUREE_CADENCE_MIN:
            return None
        return (echantillons[-1][1] - echantillons[0][1]) * self.monde.dt / duree

    def envoyer(self, navire: str, ordres: Mapping[str, float]) -> None:
        """Dépose des ordres ; ils seront appliqués au début du prochain pas."""
        self._commandes.put((navire, dict(ordres)))

    def arreter(self, attente: float | None = 5.0) -> None:
        self._arret.set()
        if self.is_alive():
            self.join(attente)

    # --- Boucle -------------------------------------------------------------------------
    def run(self) -> None:
        dt = self.monde.dt
        precedent = time.perf_counter()
        temps_du = self.monde.numero_pas * dt      # temps de simulation que l'horloge réclame
        cumul_calcul = 0.0
        etait_en_pause = False
        taux = self._acceleration
        while not self._arret.is_set():
            maintenant = time.perf_counter()
            with self._verrou:
                acceleration, en_pause = self._acceleration, self._en_pause
            if not en_pause:
                if etait_en_pause or acceleration < taux:     # sortie de pause, ralentissement : retard abandonné
                    ecart = temps_du - self.monde.numero_pas * dt
                    if ecart >= dt:              # moins d'un pas : reste de quantification, pas un retard
                        self._retard_abandonne += ecart
                    temps_du = self.monde.numero_pas * dt
                elif maintenant - precedent > SEUIL_GEL:     # gel : ce saut d'horloge n'est pas du temps dû
                    self._retard_abandonne += (maintenant - precedent) * acceleration
                else:
                    temps_du += (maintenant - precedent) * acceleration
            etait_en_pause, taux = en_pause, acceleration
            precedent = maintenant
            self._reference = (maintenant, temps_du, 0.0 if en_pause else acceleration)

            pas_dus = self.monde.numero_pas if en_pause else int(temps_du / dt + 1e-9)
            while self.monde.numero_pas < pas_dus and not self._arret.is_set() \
                    and time.perf_counter() - maintenant < DUREE_TOUR:
                while True:
                    try:
                        navire, ordres = self._commandes.get_nowait()
                    except queue.Empty:
                        break
                    self.monde.recevoir(navire, ordres)
                debut = time.perf_counter()
                self.monde.avancer()
                duree = time.perf_counter() - debut
                cumul_calcul += duree
                s = self.stats
                s.pas_effectues += 1
                s.duree_pas_moyenne = cumul_calcul / s.pas_effectues
                s.duree_pas_max = max(s.duree_pas_max, duree)
                if self._apres_pas is not None:
                    self._apres_pas(self.monde)

            retard = self.retard_actuel()          # relu après le rattrapage : son temps y entre
            self.stats.retard = retard
            self.stats.retard_max = max(self.stats.retard_max, retard)
            # Attente jusqu'au prochain pas dû, en temps d'horloge.
            prochain = (self.monde.numero_pas + 1) * dt - temps_du
            attente = dt if en_pause else max(0.0, prochain / acceleration)
            if attente > 0.0:
                time.sleep(min(attente, dt))

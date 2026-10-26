# ETDEL © 2026 — boucle physique temps réel : thread dédié, pas fixe, accumulateur et rattrapage (§ 4.8)
"""Boucle temps réel du serveur.

Thread dédié, hors asyncio (asyncio ne sert qu'au réseau) ; cadence par `time.sleep` et `time.perf_counter`.
Sous Windows, Python 3.11 et plus utilise une minuterie haute résolution pour `time.sleep`.

Le nombre de pas dû est calculé à partir du temps écoulé (multiplié par l'accélération, nul en pause) ; la
boucle rattrape tout pas en retard, sans en sauter : l'heure de simulation (numero_pas × dt) ne dérive pas.
Un retard persistant (machine trop lente) est mesuré et publié dans les statistiques, jamais masqué.
Les commandes déposées par le réseau sont transmises au monde avant chaque pas, donc appliquées au début du
pas suivant et journalisées avec son numéro.
"""

from __future__ import annotations

import queue
import threading
import time
from dataclasses import dataclass
from typing import Callable, Mapping

from pytheas.serveur.monde import Monde

ACCELERATION_MAX = 20.0   # ×1 à ×20 en temps réel (§ 3)


@dataclass
class Statistiques:
    pas_effectues: int = 0
    duree_pas_moyenne: float = 0.0   # s, durée de calcul d'un pas
    duree_pas_max: float = 0.0       # s
    retard: float = 0.0              # s de simulation en retard sur l'horloge (0 en temps réel tenu)
    retard_max: float = 0.0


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
        while not self._arret.is_set():
            maintenant = time.perf_counter()
            with self._verrou:
                acceleration, en_pause = self._acceleration, self._en_pause
            if not en_pause:
                temps_du += (maintenant - precedent) * acceleration
            precedent = maintenant

            pas_dus = int(temps_du / dt + 1e-9)
            while self.monde.numero_pas < pas_dus and not self._arret.is_set():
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

            retard = max(0.0, temps_du - self.monde.numero_pas * dt)
            self.stats.retard = retard
            self.stats.retard_max = max(self.stats.retard_max, retard)
            # Attente jusqu'au prochain pas dû, en temps d'horloge.
            prochain = (self.monde.numero_pas + 1) * dt - temps_du
            attente = dt if en_pause else max(0.0, prochain / acceleration)
            if attente > 0.0:
                time.sleep(min(attente, dt))

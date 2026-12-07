# ETDEL © 2026 — poste instructeur ouvert par le serveur (J6a) : démarrage, relais des sorties, fermeture
"""Poste instructeur ouvert par le serveur lui-même (J6a, décision d'ETDEL du 28/10/2026).

Sans clé depuis le 17/11/2026 (décision d'ETDEL) : le poste ouvert ici n'a aucun privilège sur un poste lancé seul ;
le premier connecté a le rôle (`pytheas.serveur.reseau`).

Programme : `Pytheas-Instructeur.exe` exporté à côté de Pytheas.exe (_SIMU_ESSAI\\Pytheas), sinon Godot avec le projet
phileas/ et la scène du poste instructeur (`pytheas.lanceur.trouver_instructeur`). Ses sorties sont relayées dans le
journal du serveur, préfixées « [instructeur] ». 0.13.2 (décision d'ETDEL) : sa fermeture n'arrête plus le serveur ;
le point d'entrée du serveur (`pytheas.serveur.__main__`, gardien du poste) le dit dans la console et le rouvre sur
Entrée. Un seul poste instructeur est connecté à la fois.
"""

from __future__ import annotations

import subprocess
import threading
from typing import Callable


class _JournalRelais:
    """Adaptateur du journal du serveur pour les fonctions du lanceur qui relaient et ferment un poste."""

    def __init__(self, ecrire: Callable[[str], None]) -> None:
        self._ecrire = ecrire

    def poste(self, texte: str, erreur: bool = False) -> None:
        self._ecrire(f"[instructeur]{' [erreurs]' if erreur else ''} {texte}")

    def lanceur(self, texte: str) -> None:
        self._ecrire(texte)

    def erreur(self, texte: str) -> None:
        self._ecrire(f"poste instructeur : {texte}")


class PosteInstructeur:
    """Processus du poste instructeur démarré par le serveur."""

    def __init__(self, commande: list[str], ecrire: Callable[[str], None]) -> None:
        self.commande = commande
        self._journal = _JournalRelais(ecrire)
        self.processus: subprocess.Popen | None = None
        self._relais: list[threading.Thread] = []

    def demarrer(self) -> None:
        """OSError si le programme ne démarre pas."""
        from pytheas.lanceur import demarrer_poste, relayer_poste

        self.processus = demarrer_poste(self.commande)
        self._relais = relayer_poste(self.processus, self._journal)

    def code(self) -> int | None:
        """Code de sortie, None tant qu'il tourne (ou s'il n'a pas démarré)."""
        return None if self.processus is None else self.processus.poll()

    def fermer(self) -> None:
        """Ferme sa fenêtre (puis arrêt forcé au-delà du délai du lanceur) ; dernières lignes relayées."""
        from pytheas.lanceur import DELAI_FIN_RELAIS, fermer_poste

        if self.processus is None:
            return
        fermer_poste(self.processus, self._journal)
        for relais in self._relais:
            relais.join(DELAI_FIN_RELAIS)


def commande_instructeur(godot: str | None, rendu: str, adresse: str, port_tcp: int, port_udp: int,
                         supplements: list[str] | None = None) -> list[str]:
    """Ligne de commande du poste instructeur (PosteIntrouvable si aucun programme ne convient)."""
    from dataclasses import replace

    from pytheas.commun import chemins
    from pytheas.commun.config import lire_config_locale
    from pytheas.lanceur import trouver_instructeur

    config = lire_config_locale()
    poste = trouver_instructeur(godot, config.godot, chemins.RACINE)
    if rendu:
        poste = replace(poste, rendu=rendu)
    return poste.commande(adresse, port_tcp, port_udp, supplements or [])


__all__ = ["PosteInstructeur", "commande_instructeur"]

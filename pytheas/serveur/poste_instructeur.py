# ETDEL © 2026 — poste instructeur ouvert par le serveur (J6a) : clé secrète, démarrage, relais des sorties, fermeture
"""Poste instructeur ouvert par le serveur lui-même (J6a, décision d'ETDEL du 28/10/2026).

Seul le poste que le serveur ouvre a le rôle d'instructeur : le serveur tire au démarrage une clé secrète
(`secrets.token_hex(16)`, 128 bits), l'écrit dans un fichier local (option --cle-fichier, sinon un dossier temporaire
privé créé par `tempfile.mkdtemp`, lisible par le seul utilisateur, supprimé à l'arrêt), et démarre le poste avec
`--cle-fichier <chemin>`. Le poste lit la clé et la présente dans son bonjour, sur la connexion locale ; elle ne
circule jamais ailleurs. Aucune fenêtre Phileas ne peut prendre ce rôle : elle n'a pas la clé.

Programme : `Pytheas-Instructeur.exe` exporté à côté de Pytheas.exe (_SIMU_ESSAI\\Pytheas), sinon Godot avec le projet
phileas/ et la scène du poste instructeur (`pytheas.lanceur.trouver_instructeur`). Ses sorties sont relayées dans le
journal du serveur, préfixées « [instructeur] ». 0.13.2 (décision d'ETDEL) : sa fermeture n'arrête plus le serveur ;
le point d'entrée du serveur (`pytheas.serveur.__main__`, gardien du poste) le dit dans la console et le rouvre sur
Entrée, avec une nouvelle clé (nouveau fichier de clé). Un seul poste instructeur est connecté à la fois.
"""

from __future__ import annotations

import os
import secrets
import shutil
import subprocess
import tempfile
import threading
from pathlib import Path
from typing import Callable

from pytheas.commun.protocole import LONGUEUR_CLE

NOM_FICHIER_CLE = "cle_instructeur.txt"


def tirer_cle() -> str:
    """Clé secrète du poste instructeur : 32 chiffres hexadécimaux (128 bits)."""
    cle = secrets.token_hex(LONGUEUR_CLE // 2)
    assert len(cle) == LONGUEUR_CLE
    return cle


class FichierCle:
    """Fichier local qui porte la clé du poste instructeur ; supprimé par `supprimer` (arrêt du serveur)."""

    def __init__(self, cle: str, chemin: str | Path | None = None) -> None:
        self._dossier: Path | None = None
        if chemin is None:
            self._dossier = Path(tempfile.mkdtemp(prefix="pytheas_cle_"))   # droits du seul utilisateur
            chemin = self._dossier / NOM_FICHIER_CLE
        self.chemin = Path(chemin).resolve()
        self.chemin.parent.mkdir(parents=True, exist_ok=True)
        descripteur = os.open(self.chemin, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(descripteur, "w", encoding="ascii", newline="\n") as fichier:
            fichier.write(cle + "\n")

    def supprimer(self) -> None:
        try:
            self.chemin.unlink(missing_ok=True)
        except OSError:
            pass
        if self._dossier is not None:
            shutil.rmtree(self._dossier, ignore_errors=True)
            self._dossier = None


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
                         fichier_cle: Path, supplements: list[str] | None = None) -> list[str]:
    """Ligne de commande du poste instructeur (PosteIntrouvable si aucun programme ne convient)."""
    from dataclasses import replace

    from pytheas.commun import chemins
    from pytheas.commun.config import lire_config_locale
    from pytheas.lanceur import trouver_instructeur

    config = lire_config_locale()
    poste = trouver_instructeur(godot, config.godot, chemins.RACINE)
    if rendu:
        poste = replace(poste, rendu=rendu)
    return poste.commande(adresse, port_tcp, port_udp, ["--cle-fichier", str(fichier_cle), *(supplements or [])])


def lire_cle(chemin: str | Path) -> str:
    """Clé lue dans un fichier de clé (première ligne) ; ValueError si elle n'a pas la forme attendue."""
    with open(chemin, encoding="ascii") as fichier:
        cle = fichier.readline().strip()
    if len(cle) != LONGUEUR_CLE or any(c not in "0123456789abcdefABCDEF" for c in cle):
        raise ValueError(f"{chemin} : clé de {LONGUEUR_CLE} chiffres hexadécimaux attendue")
    return cle


__all__ = ["FichierCle", "PosteInstructeur", "commande_instructeur", "lire_cle", "tirer_cle"]

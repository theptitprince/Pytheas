# ETDEL © 2026 — lanceur : démarre le serveur de simulation, qui ouvre le poste instructeur (et une cabine en essai)
r"""Lanceur de Pytheas : un double-clic pour démarrer le serveur et son poste instructeur.

    python -m pytheas.lanceur [--scenario NOM] [--cabine] [--sans-instructeur] [--godot CHEMIN]
                              [--attente 120] [--port-tcp N] [--port-udp N] [--liste] [--sans-journaux]
                              [--rendu compatibilite|standard|eleve] [--ecoute ADRESSE]
    python -m pytheas [options]          même chose (point d'entrée unique)
    lancer_pytheas.bat [options]         double-clic, à la racine du dépôt
    Pytheas.exe [options]                exécutable construit (installation/construire.bat), dans _SIMU_ESSAI\Pytheas

J6a (0.13.0, séparation de Pytheas et de Phileas, décision d'ETDEL du 28/10/2026) : le lanceur démarre le serveur
**en préparation** (`--preparation`), et c'est le serveur lui-même qui ouvre le **poste instructeur** avec sa clé
secrète (`--instructeur`, `pytheas.serveur.poste_instructeur`) : l'instructeur choisit la zone, place et attribue les
navires, règle l'environnement et l'heure de début, puis lance l'exercice. Les cabines (dossier _SIMU_ESSAI\Phileas,
éventuellement sur d'autres PC ; 0.16.0 : Phileas-Vue.exe et Phileas-Instruments.exe) se lancent à part et se
connectent au serveur. 0.13.2 (décision
d'ETDEL) : fermer le poste instructeur n'arrête plus le serveur ; l'exercice continue et la console affiche « Poste
instructeur fermé : Entrée pour le rouvrir, Ctrl+C pour arrêter le serveur » (le serveur hérite de la console du
lanceur et y lit Entrée ; voir `pytheas.serveur.__main__`) ; le bouton « Arrêter le serveur » du poste instructeur
arrête le serveur, et le lanceur avec lui. `--scenario` ne lance plus rien : il donne la préparation de
départ (le scénario de la bibliothèque, chargé sans être lancé) ; sans lui, préparation vide de la zone d'essai.
`--cabine` (essais sur un seul PC) ouvre en plus une cabine Phileas tout-en-un : c'est le « poste » des étapes
ci-dessous, et sa fermeture arrête le serveur comme avant. 0.13.2 : un scénario enregistré par l'instructeur
(`<enregistrements>/scenarios`) se donne à `--scenario` par son nom, comme ceux de la bibliothèque (`--liste` montre
les deux ; un nom en double désigne celui de la bibliothèque). `--sans-instructeur` (ou `--sans-poste`) : serveur seul,
jusqu'à Ctrl+C.
0.16.0 (J9a : deux applications de cabine, Phileas Vue et Phileas Instruments) : la cabine d'essai de `--cabine` est la
tout-en-un, outil d'essai de Phileas Vue : `Phileas-Vue.exe` exporté (_SIMU_ESSAI\Phileas), sinon Godot avec le projet du
dépôt voisin `..\Phileas` (toutes les applications en une) ; elle reçoit `--role tout_en_un --fenetre`
(ARGUMENTS_CABINE_ESSAI : Phileas Vue démarre sinon en plein écran, dans son rôle vue3d). Plus de `Phileas.exe`.

Déroulement :
1. lit la configuration locale (`config_locale.toml` à la racine ; absent : valeurs par défaut) ;
2. vérifie le scénario et cherche le poste avant de démarrer quoi que ce soit : `Phileas-Vue.exe` exporté (dossier
   Phileas voisin de celui de `Pytheas.exe` une fois construit), sinon Godot ouvrant le projet du dépôt voisin
   `..\Phileas` (`projet_phileas`, `trouver_godot`) ;
3. démarre le serveur dans un nouveau groupe de processus — `python -m pytheas.serveur` en développement,
   `Pytheas.exe serveur` une fois figé par PyInstaller — et relaie sa sortie ligne à ligne (« [serveur] ») ;
4. attend sa ligne `PRET tcp=<port> udp=<port>` (--attente secondes au plus), puis démarre le poste sur ces ports ;
5. quand le poste se ferme, arrête le serveur par Ctrl+Break (CTRL_BREAK_EVENT, traité par le serveur comme
   Ctrl+C), puis le termine de force au-delà de DELAI_ARRET secondes. Si le serveur s'arrête de lui-même, le
   lanceur le dit, ferme le poste et s'arrête. 0.15.1 : une cabine qui se relance elle-même (niveau de rendu choisi
   par son bouton « Réglages », code de sortie CODE_POSTE_RELANCE) n'arrête pas le serveur : le lanceur suit la
   nouvelle fenêtre (numéro de processus lu dans la ligne RELANCE_POSTE de sa sortie) et arrête le serveur à sa
   fermeture ; sans ce numéro, il attend l'arrêt du serveur (Ctrl+C).

Serveur et poste ont chacun leur groupe de processus : le Ctrl+C de la console n'atteint que le lanceur, qui ferme le
poste (demande de fermeture de sa fenêtre, puis arrêt forcé) et arrête le serveur, dans cet ordre. Un second Ctrl+C
pendant ces arrêts les force aussitôt. (Le Ctrl+Break du clavier, lui, atteint tous les processus de la console,
quel que soit leur groupe : le serveur s'arrête alors de lui-même, en même temps que le lanceur.)

Sous Windows, le lanceur se place de plus dans un objet tâche qui termine, à sa fermeture, tout ce qu'il a démarré
(`lier_les_enfants_au_lanceur`) : ni le serveur ni le poste ne lui survivent, même s'il est tué sans avoir pu les
arrêter (fenêtre de la console fermée, erreur imprévue). Démarré seul dans sa fenêtre (double-clic sur
Pytheas.exe), il attend une touche avant de la fermer quand il s'arrête en erreur, pour laisser lire le message.

Les ports viennent de la configuration locale (où 0 vaut le port par défaut du protocole) ; les options --port-tcp
et --port-udp les remplacent, et 0 y demande un port libre choisi par le système (essais). Le poste reçoit les ports
réellement ouverts, lus sur la ligne PRET.

Écoute (0.15.1, demande d'ETDEL) : le serveur démarré par le lanceur écoute sur toutes les interfaces (0.0.0.0,
ECOUTE_DEFAUT), pour que les cabines des autres PC s'y connectent ; `--ecoute 127.0.0.1` (ou `[serveur] ecoute` de
config_locale.toml) le garde sur ce PC seulement. La console donne les adresses des cabines (« Cabines :
192.168.1.10 — port 47300 », `pytheas.serveur.adresses`), affichées aussi dans le bandeau du poste instructeur ; au
premier lancement en écoute non locale, elle prévient que Windows peut demander d'autoriser Pytheas dans son
pare-feu (repère FICHIER_PARE_FEU dans le dossier des enregistrements). Le poste instructeur et la cabine d'essai de ce
PC se connectent par la boucle locale (127.0.0.1) quand l'écoute est générale.

Journaux : le serveur crée un dossier de session et l'annonce avant PRET (ligne « SESSION dossier=<chemin> »,
`pytheas.serveur.journaux`). Le lanceur y écrit, par un thread à part (une écriture lente ne retient jamais le relais
des sorties) :
- `lanceur.log` : tout ce qu'il affiche (ses messages, la sortie relayée du serveur, celle du poste), chaque ligne
  précédée de l'heure d'horloge ; les lignes d'avant l'annonce y sont reprises. Une trace Python imprévue du lanceur
  y est ajoutée ;
- `poste.log` : sortie standard et sortie d'erreur du poste, qu'il relaie aussi dans la console (« [poste] »). Les
  messages de Godot et de ses scripts y sont : print, push_error, erreurs du moteur, et erreurs de script d'un poste
  lancé par l'éditeur (godot --path ..\Phileas) ou exporté par installation/construire.ps1. Vérifié sur une
  construction de brouillon (modèles d'export de Godot 4.7.2) : la cabine exportée écrit bien sur ses sorties
  redirigées, rien à reprendre de user://logs/godot.log. Un export de publication (--export-release) ne signale pas
  du tout les erreurs de script GDScript, nulle part (ni sorties, ni godot.log) : construire.ps1 exporte donc en
  débogage (--export-debug), qui les écrit sur la sortie d'erreur avec leur pile d'appels (« [erreurs] SCRIPT
  ERROR … » dans poste.log).
Sans annonce (serveur --sans-journaux, option --sans-journaux du lanceur), rien n'est écrit sur disque.

Codes de sortie : SORTIE_NORMALE, SORTIE_SERVEUR, SORTIE_OPTIONS, SORTIE_POSTE, SORTIE_DELAI (ci-dessous).
"""

from __future__ import annotations

import argparse
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import threading
import time
import traceback
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import IO, Callable, Mapping, Sequence, TextIO

import pytheas
from pytheas.commun import chemins
from pytheas.commun.bibliotheque import (
    ErreurBibliotheque, dossier_scenarios_enregistres, lire_scenario, lister_scenarios,
)
from pytheas.commun.config import ConfigLocale, ErreurConfig, lire_config_locale
from pytheas.serveur.adresses import acces_cabines, adresse_de_connexion, texte_cabines
from pytheas.serveur.journaux import DELAI_FERMETURE, LIGNE_SESSION, Ecrivain, horodatage

# --- Codes de sortie ------------------------------------------------------------------------------
SORTIE_NORMALE = 0     # poste fermé, ou arrêt demandé (Ctrl+C) ; serveur arrêté proprement ; --liste
SORTIE_SERVEUR = 1     # serveur impossible à démarrer, arrêté de lui-même ou en erreur, ou qu'il a fallu forcer
SORTIE_OPTIONS = 2     # options, configuration locale ou scénario inconnu
SORTIE_POSTE = 3       # poste introuvable, impossible à démarrer, ou fermé en erreur
SORTIE_DELAI = 4       # pas de ligne PRET dans le délai --attente
# 0.15.1 : code de sortie d'une cabine Phileas qui s'est relancée elle-même avec un autre moteur de rendu (bouton
# « Réglages » de la cabine ; Phileas/socle/rendu.gd, Rendu.CODE_SORTIE_RELANCE) : le serveur reste ouvert.
CODE_POSTE_RELANCE = 75
# Ligne écrite par la cabine qui se relance (Phileas/socle/rendu.gd, _lancer) : numéro du nouveau processus.
RELANCE_POSTE = re.compile(r"^PHILEAS rendu \S+ : relance avec le moteur \S+ \(processus (\d+)\)")

# --- Réglages -------------------------------------------------------------------------------------
ATTENTE_DEFAUT = 120.0           # s : chargement de l'exercice (point d'autopropulsion compris) et ouverture des sockets
DELAI_ARRET = 10.0               # s laissées au serveur pour s'arrêter proprement après Ctrl+Break
DELAI_FERMETURE_POSTE = 5.0      # s laissées au poste pour fermer sa fenêtre avant l'arrêt forcé
DELAI_FIN_RELAIS = 2.0           # s pour relayer les dernières lignes du serveur après sa fin
PERIODE_SURVEILLANCE = 0.1       # s entre deux coups d'œil sur le serveur et le poste
ECOUTE_SERVEUR = "127.0.0.1"     # adresse d'écoute par défaut de `python -m pytheas.serveur` lancé seul
ECOUTE_DEFAUT = "0.0.0.0"        # 0.15.1 : écoute du serveur du lanceur (toutes les interfaces ; option --ecoute)
# 0.15.1 : repère du premier lancement en écoute non locale (message du pare-feu), dans le dossier des enregistrements.
FICHIER_PARE_FEU = ".pare_feu_signale"
VARIABLE_GODOT = "GODOT_PYTHEAS"            # posée par installation/installer_godot.ps1 (exécutable console)
# J12a : moteurs de rendu du poste (option --rendu) et nom de chacun pour l'option --rendering-method de Godot.
# J8 : trois niveaux de rendu de la vue 3D, mêmes noms que Phileas (Phileas/socle/rendu.gd, Rendu.NIVEAUX) :
# compatibilite (défaut, moteur Compatibility, OpenGL 3.3), standard et eleve (moteur Forward+) ; « forward_plus »
# (J12a) reste accepté et vaut « standard ». Le niveau passe aussi à Phileas (--rendu après « -- ») : la cabine ne
# se relance pas et règle sa vue 3D sur ce niveau.
RENDU_COMPATIBILITE = "compatibilite"
RENDU_STANDARD = "standard"
RENDU_ELEVE = "eleve"
NIVEAUX_RENDU = (RENDU_COMPATIBILITE, RENDU_STANDARD, RENDU_ELEVE)
RENDU_DEFAUT = RENDU_COMPATIBILITE
METHODES_RENDU = {RENDU_COMPATIBILITE: "gl_compatibility", RENDU_STANDARD: "forward_plus", RENDU_ELEVE: "forward_plus",
                  "forward_plus": "forward_plus"}


def niveau_rendu(rendu: str) -> str:
    """Niveau de rendu de Phileas d'une valeur de --rendu (« forward_plus » de J12a : « standard »)."""
    return RENDU_STANDARD if rendu == "forward_plus" else rendu
# 0.16.0 : deux applications de cabine exportées dans _SIMU_ESSAI\Phileas ; la cabine d'essai (--cabine) est la tout-en-un de
# Phileas Vue, en fenêtre (ARGUMENTS_CABINE_ESSAI).
PHILEAS_EXPORTE = "Phileas-Vue.exe"         # vue 3D et tout-en-un (préréglage « Windows Desktop », fonction « vue »)
PHILEAS_INSTRUMENTS_EXPORTE = "Phileas-Instruments.exe"   # conning et instruments, sans 3D (fonction « instruments »)
ARGUMENTS_CABINE_ESSAI = ("--role", "tout_en_un", "--fenetre")
# J6a : poste instructeur, exporté à côté de Pytheas.exe (_SIMU_ESSAI\Pytheas), ou scène du projet Phileas ouverte par Godot.
INSTRUCTEUR_EXPORTE = "Pytheas-Instructeur.exe"
SCENE_INSTRUCTEUR = "res://instructeur/instructeur.tscn"
PROJET_PHILEAS = "Phileas"                  # dossier du projet Godot, dépôt voisin du dépôt Pytheas
AIDE_INSTALLER_GODOT = r"installation\installer_godot.bat"
LANCEUR_LOG = "lanceur.log"                 # dans le dossier de session annoncé par le serveur
POSTE_LOG = "poste.log"
LIGNES_AVANT_SESSION = 1000                 # lignes gardées en attendant l'annonce du dossier de session

_WINDOWS = sys.platform == "win32"
# Ligne écrite par le serveur quand l'exercice est chargé et ses deux sockets ouvertes (contrat J1b, § 3.4).
_MOTIF_PRET = re.compile(r"PRET tcp=(\d{1,5}) udp=(\d{1,5})")
# Séquences de couleur des consoles (ESC [ … m), que Godot peut écrire : retirées des lignes relayées du poste.
_COULEURS = re.compile(r"\x1b\[[0-9;]*m")
# Objets tâches de Windows (winnt.h) : classe d'information et limite « terminer les processus à la fermeture ».
_INFORMATION_LIMITES_ETENDUES = 9            # JobObjectExtendedLimitInformation
_LIMITE_TERMINER_A_LA_FERMETURE = 0x2000     # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
# Code de fin d'un processus Windows emporté par l'action par défaut de Ctrl+C ou Ctrl+Break (ntstatus.h).
_STATUS_CONTROL_C_EXIT = 0xC000013A


# --- Lignes de commande ---------------------------------------------------------------------------
def est_fige() -> bool:
    """Vrai dans l'exécutable construit par PyInstaller (Pytheas.exe)."""
    return bool(getattr(sys, "frozen", False))


def commande_serveur(scenario: str | None, port_tcp: int, port_udp: int, adresse: str = ECOUTE_DEFAUT,
                     executable: str | None = None, fige: bool | None = None, sans_journaux: bool = False,
                     instructeur: bool = True, godot: str | None = None, rendu: str = "") -> list[str]:
    """Ligne de commande du serveur : `python -m pytheas.serveur ...`, ou `Pytheas.exe serveur ...` une fois figé.

    J6a : exercice en préparation (`--preparation [scenario]`), poste instructeur ouvert par le serveur
    (`--instructeur`, avec `--godot` et `--rendu` s'ils sont donnés) sauf `instructeur` faux.
    `adresse` : adresse d'écoute (0.15.1 : ECOUTE_DEFAUT, toutes les interfaces) ; le serveur n'en reçoit l'option
    --ecoute que si elle diffère de son adresse d'écoute par défaut (ECOUTE_SERVEUR, 127.0.0.1).
    """
    executable = sys.executable if executable is None else executable
    fige = est_fige() if fige is None else fige
    debut = [executable, "serveur"] if fige else [executable, "-m", "pytheas.serveur"]
    commande = [*debut, "--preparation", *([scenario] if scenario else []), "--port-tcp", str(port_tcp),
                "--port-udp", str(port_udp)]
    if instructeur:
        commande.append("--instructeur")
        if godot:
            commande += ["--godot", godot]
        if rendu:
            commande += ["--rendu", rendu]
    if adresse != ECOUTE_SERVEUR:
        commande += ["--ecoute", adresse]
    if sans_journaux:
        commande.append("--sans-journaux")
    return commande


def lire_ligne_pret(ligne: str) -> tuple[int, int] | None:
    """(port TCP, port UDP) si `ligne` est la ligne `PRET tcp=<port> udp=<port>` du serveur, None sinon."""
    trouve = _MOTIF_PRET.fullmatch(ligne.strip())
    if trouve is None:
        return None
    port_tcp, port_udp = int(trouve.group(1)), int(trouve.group(2))
    if not (1 <= port_tcp <= 65535 and 1 <= port_udp <= 65535):
        return None
    return port_tcp, port_udp


def lire_ligne_session(ligne: str) -> Path | None:
    """Dossier de session si `ligne` est l'annonce `SESSION dossier=<chemin absolu>` du serveur et que ce dossier
    existe, None sinon."""
    texte = ligne.strip()
    if not texte.startswith(LIGNE_SESSION):
        return None
    dossier = Path(texte[len(LIGNE_SESSION):])
    return dossier if dossier.is_absolute() and dossier.is_dir() else None


def ligne_de_commande(commande: Sequence[str]) -> str:
    """Commande lisible et recopiable dans la console du système."""
    return subprocess.list2cmdline(commande) if _WINDOWS else shlex.join(commande)


# --- Recherche du poste ---------------------------------------------------------------------------
class PosteIntrouvable(RuntimeError):
    """Ni Phileas-Vue.exe exporté ni Godot avec le projet Phileas : le message dit quoi faire."""


@dataclass(frozen=True)
class Poste:
    """Programme du poste : cabine ou poste instructeur exportés (projet None), ou Godot qui ouvre le projet Phileas."""

    executable: Path
    projet: Path | None
    origine: str            # d'où vient l'exécutable (« Phileas-Vue.exe exporté », « variable GODOT_PYTHEAS »…)
    # J12a : moteur de rendu de Godot ; "" : celui du projet (Compatibility depuis la 0.15.0), RENDU_COMPATIBILITE :
    # compatibilité (OpenGL 3.3) ; J8 : niveau de rendu (NIVEAUX_RENDU), passé aussi à Phileas par --rendu
    rendu: str = field(default="", kw_only=True)
    # J6a : scène ouverte par Godot avec le projet (poste instructeur : SCENE_INSTRUCTEUR) ; "" : scène principale.
    scene: str = field(default="", kw_only=True)
    # 0.16.0 : arguments de Phileas propres à ce poste (cabine d'essai : ARGUMENTS_CABINE_ESSAI), après les siens.
    supplements: tuple[str, ...] = field(default=(), kw_only=True)

    def commande(self, adresse: str, port_tcp: int, port_udp: int, supplements: Sequence[str] = ()) -> list[str]:
        """Ligne de commande ; les arguments de Phileas suivent « -- » (OS.get_cmdline_user_args) ; l'option de Godot
        --rendering-method, avant « -- », choisit le moteur de rendu (J12a) ; `supplements` : arguments ajoutés
        après les siens (J6a : --cle-fichier du poste instructeur, --role d'une cabine)."""
        arguments = ["--", "--serveur", adresse, "--port-tcp", str(port_tcp), "--port-udp", str(port_udp),
                     *self.supplements, *supplements]
        rendu = ["--rendering-method", METHODES_RENDU[self.rendu]] if self.rendu else []
        if self.rendu:
            arguments += ["--rendu", niveau_rendu(self.rendu)]
        if self.projet is None:
            return [str(self.executable), *rendu, *arguments]
        scene = [self.scene] if self.scene else []
        return [str(self.executable), "--path", str(self.projet), *rendu, *scene, *arguments]

    def description(self) -> str:
        if self.projet is None:
            return f"{self.executable} ({self.origine})"
        return f"Godot {self.executable} ({self.origine}), projet {self.projet}"


def variables_godot() -> dict[str, str]:
    """Variable GODOT_PYTHEAS du processus ; à défaut, sous Windows, celle de l'utilisateur dans le registre.

    L'installation de Godot pose la variable d'utilisateur : une console ouverte avant ne la voit pas encore.
    """
    valeur = os.environ.get(VARIABLE_GODOT, "")
    if not valeur and _WINDOWS:
        valeur = _variable_utilisateur_windows(VARIABLE_GODOT)
    return {VARIABLE_GODOT: valeur} if valeur else {}


def _variable_utilisateur_windows(nom: str) -> str:
    """Valeur d'une variable d'environnement de l'utilisateur (HKCU\\Environment), "" si absente ; lecture seule."""
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as cle:
            valeur, genre = winreg.QueryValueEx(cle, nom)
    except OSError:
        return ""
    if not isinstance(valeur, str):
        return ""
    return winreg.ExpandEnvironmentStrings(valeur) if genre == winreg.REG_EXPAND_SZ else valeur


def resoudre_executable(valeur: str, racine: Path, chercher: Callable[[str], str | None] = shutil.which) -> Path | None:
    """Fichier exécutable désigné par `valeur`, None s'il n'existe pas.

    Un nom seul (« godot ») est cherché dans le PATH ; un chemin peut contenir des variables (%LOCALAPPDATA%) ;
    relatif, il se résout depuis la racine de l'installation, comme les autres chemins de la configuration locale.
    """
    texte = os.path.expandvars(os.path.expanduser(valeur.strip().strip('"')))
    if not texte:
        return None
    chemin = Path(texte)
    if chemin.parent == Path("."):
        trouve = chercher(texte)
        return Path(trouve) if trouve else None
    if not chemin.is_absolute():
        chemin = racine / chemin
    return chemin if chemin.is_file() else None


def trouver_godot(explicite: str | None, config_godot: str, racine: Path,
                  variables: Mapping[str, str] | None = None,
                  chercher: Callable[[str], str | None] = shutil.which,
                  aide_chemin: str = "option --godot, ou [chemins] godot dans config_locale.toml. "
                                     "Serveur seul : --sans-poste") -> tuple[Path, str]:
    """(exécutable de Godot, origine), dans l'ordre : option --godot, [chemins] godot de la configuration locale,
    variable GODOT_PYTHEAS, commande « godot » du PATH.

    L'option et la configuration sont des choix explicites : s'ils ne mènent à rien, c'est une erreur, sans repli.
    Une variable GODOT_PYTHEAS qui pointe sur un fichier disparu laisse place à la commande du PATH.
    PosteIntrouvable si rien ne convient ; le message indique comment installer Godot, puis comment donner son
    chemin (`aide_chemin`, propre au programme qui cherche : lanceur par défaut).
    """
    if explicite:
        return _exiger(explicite, "option --godot", racine, chercher)
    if config_godot.strip():
        return _exiger(config_godot, "config_locale.toml, [chemins] godot", racine, chercher)

    variables = variables_godot() if variables is None else variables
    essais: list[str] = []
    valeur = variables.get(VARIABLE_GODOT, "").strip()
    if valeur:
        chemin = resoudre_executable(valeur, racine, chercher)
        if chemin is not None:
            return chemin, f"variable {VARIABLE_GODOT}"
        essais.append(f"variable {VARIABLE_GODOT} = {valeur} : fichier absent")
    else:
        essais.append(f"variable {VARIABLE_GODOT} non définie")
    trouve = chercher("godot")
    if trouve:
        return Path(trouve), "commande « godot » du PATH"
    essais.append("commande « godot » absente du PATH")
    raise PosteIntrouvable(
        f"Godot introuvable ({' ; '.join(essais)}). Pour l'installer : {AIDE_INSTALLER_GODOT} ; ou donner son "
        f"chemin : {aide_chemin}.")


def _exiger(valeur: str, origine: str, racine: Path, chercher: Callable[[str], str | None]) -> tuple[Path, str]:
    chemin = resoudre_executable(valeur, racine, chercher)
    if chemin is None:
        raise PosteIntrouvable(f"Godot introuvable : {valeur} ({origine}). Pour l'installer : {AIDE_INSTALLER_GODOT}.")
    return chemin, origine


def afficher_godot() -> int:
    """Écrit sur stdout le chemin de Godot que le lanceur prendrait sans option --godot ; sinon, le motif sur stderr.

    Sert à `installation/construire.ps1`, pour que l'export de Phileas cherche Godot exactement comme le lanceur :
        python -c "from pytheas.lanceur import afficher_godot; raise SystemExit(afficher_godot())"
    """
    _sorties_utf8()
    try:
        config = lire_config_locale()
        # La construction n'a ni option --godot ni serveur seul : seules ces deux voies valent pour elle.
        godot, _ = trouver_godot(None, config.godot, chemins.RACINE,
                                 aide_chemin=f"variable {VARIABLE_GODOT} ou [chemins] godot dans config_locale.toml")
    except (ErreurConfig, PosteIntrouvable) as erreur:
        print(erreur, file=sys.stderr)
        return SORTIE_POSTE
    print(godot)
    return SORTIE_NORMALE


def projet_phileas(racine: Path) -> Path | None:
    r"""Projet Godot Phileas : dépôt voisin de `racine` ; depuis un chantier (`_SIMU\chantiers\<nom>`, copie de travail
    de Pytheas), celui de `_SIMU`, deux niveaux au-dessus. None s'il n'est à aucun des deux endroits."""
    for dossier in (racine.parent, racine.parent.parent):
        if (dossier / PROJET_PHILEAS / "project.godot").is_file():
            return dossier / PROJET_PHILEAS
    return None


def trouver_poste(explicite: str | None, config_godot: str, racine: Path,
                  variables: Mapping[str, str] | None = None,
                  chercher: Callable[[str], str | None] = shutil.which) -> Poste:
    """Poste à démarrer : Phileas-Vue.exe exporté (0.16.0 ; sa tout-en-un est la cabine d'essai) s'il est dans `racine`
    (dossier de Pytheas.exe une fois construit) ou dans le dossier Phileas voisin (J6a), sinon Godot avec le projet
    Phileas (`projet_phileas`). Une option --godot explicite l'emporte sur Phileas-Vue.exe.
    """
    if not explicite:
        # J6a : construction en deux dossiers, la cabine est dans le dossier Phileas voisin de celui de Pytheas.exe.
        for exporte in (racine / PHILEAS_EXPORTE, racine.parent / "Phileas" / PHILEAS_EXPORTE):
            if exporte.is_file():
                return Poste(exporte, None, f"{PHILEAS_EXPORTE} exporté")
    projet = projet_phileas(racine)
    if projet is None:
        if explicite:
            raise PosteIntrouvable(
                f"option --godot : projet Godot {PROJET_PHILEAS} absent à côté de {racine}, rien à ouvrir ; sans "
                f"--godot, le poste exporté {PHILEAS_EXPORTE} est pris s'il est là. Serveur seul : --sans-poste.")
        raise PosteIntrouvable(
            f"ni {PHILEAS_EXPORTE} ni projet Godot {PROJET_PHILEAS} à côté de {racine}. Pour exporter Phileas : "
            rf"{AIDE_INSTALLER_GODOT} modeles, puis installation\construire.bat. Serveur seul : --sans-poste.")
    godot, origine = trouver_godot(explicite, config_godot, racine, variables, chercher)
    return Poste(godot, projet, origine)


def trouver_instructeur(explicite: str | None, config_godot: str, racine: Path,
                        variables: Mapping[str, str] | None = None,
                        chercher: Callable[[str], str | None] = shutil.which) -> Poste:
    """J6a : poste instructeur à ouvrir : Pytheas-Instructeur.exe exporté dans `racine` (dossier de Pytheas.exe une
    fois construit), sinon Godot avec le projet Phileas (`projet_phileas`) et la scène du poste instructeur. Une
    option --godot explicite l'emporte sur l'exécutable exporté. PosteIntrouvable si rien ne convient."""
    if not explicite:
        exporte = racine / INSTRUCTEUR_EXPORTE
        if exporte.is_file():
            return Poste(exporte, None, f"{INSTRUCTEUR_EXPORTE} exporté")
    projet = projet_phileas(racine)
    if projet is None:
        raise PosteIntrouvable(
            f"ni {INSTRUCTEUR_EXPORTE} ni projet Godot {PROJET_PHILEAS} à côté de {racine}. Pour l'exporter : "
            rf"{AIDE_INSTALLER_GODOT} modeles, puis installation\construire.bat. Serveur seul : --sans-instructeur.")
    godot, origine = trouver_godot(explicite, config_godot, racine, variables, chercher,
                                   aide_chemin="option --godot, ou [chemins] godot dans config_locale.toml. "
                                               "Serveur seul : --sans-instructeur")
    return Poste(godot, projet, origine, scene=SCENE_INSTRUCTEUR)


# --- Journal --------------------------------------------------------------------------------------
class Journal:
    """Messages du lanceur et sorties relayées du serveur et du poste, une ligne entière à la fois (verrou entre
    threads).

    Avec un dossier de session (`ouvrir_dossier`, sur l'annonce du serveur), chaque ligne affichée est aussi écrite,
    précédée de l'heure d'horloge, dans lanceur.log, et les sorties du poste dans poste.log ; les lignes d'avant
    l'annonce (LIGNES_AVANT_SESSION au plus) y sont reprises. Écritures par un thread à part (`Ecrivain`) : rien ici
    n'attend le disque. `oublier_avant` : aucune annonce ne viendra, les lignes gardées sont oubliées.
    """

    def __init__(self, sortie: TextIO | None = None, erreurs: TextIO | None = None) -> None:
        self._sortie = sortie
        self._erreurs = erreurs
        self._verrou = threading.Lock()
        self._ecrivain: Ecrivain | None = None
        self._avant: list[str] | None = []     # lignes de lanceur.log d'avant l'annonce ; None : plus gardées

    @property
    def dossier(self) -> Path | None:
        """Dossier de session où le journal écrit, None s'il n'y en a pas (encore)."""
        return None if self._ecrivain is None else self._ecrivain.dossier

    def _ecrire(self, texte: str, flux: TextIO | None) -> None:
        with self._verrou:
            try:
                print(texte, file=flux, flush=True)
            except (OSError, ValueError):
                pass   # console fermée : le relais doit continuer à vider la sortie du serveur
            self._consigner(LANCEUR_LOG, texte)

    def _consigner(self, fichier: str, texte: str) -> None:
        """Verrou pris : ligne horodatée pour `fichier`, déposée sans attente (ou gardée jusqu'à l'annonce)."""
        ligne = f"{horodatage()} {texte}\n"
        if self._ecrivain is not None:
            self._ecrivain.ecrire(fichier, ligne)
        elif self._avant is not None and fichier == LANCEUR_LOG and len(self._avant) < LIGNES_AVANT_SESSION:
            self._avant.append(ligne)

    def lanceur(self, message: str) -> None:
        self._ecrire(f"[lanceur] {message}", self._sortie or sys.stdout)

    def erreur(self, message: str) -> None:
        self._ecrire(f"[lanceur] ERREUR : {message}", self._erreurs or sys.stderr)

    def serveur(self, ligne: str) -> None:
        self._ecrire(f"[serveur] {ligne}", self._sortie or sys.stdout)

    def poste(self, ligne: str, erreur: bool = False) -> None:
        """Une ligne de la sortie standard (ou d'erreur) du poste : console et lanceur.log, et poste.log."""
        self._ecrire(f"[poste] {ligne}", (self._erreurs or sys.stderr) if erreur else (self._sortie or sys.stdout))
        with self._verrou:
            self._consigner(POSTE_LOG, f"[{'erreurs' if erreur else 'sortie'}] {ligne}")

    def trace(self, texte: str) -> None:
        """Trace Python imprévue du lanceur : lanceur.log seulement (l'interpréteur l'affiche déjà en s'arrêtant)."""
        with self._verrou:
            self._consigner(LANCEUR_LOG, f"[lanceur] TRACE IMPRÉVUE :\n{texte.rstrip()}")

    def ouvrir_dossier(self, dossier: Path) -> None:
        """Dossier de session annoncé : lanceur.log et poste.log y sont écrits désormais (sans effet ensuite)."""
        with self._verrou:
            if self._ecrivain is not None:
                return
            self._ecrivain = Ecrivain(Path(dossier), "journaux-lanceur", (LANCEUR_LOG, POSTE_LOG),
                                      signaler=self._signaler)
            for ligne in self._avant or ():
                self._ecrivain.ecrire(LANCEUR_LOG, ligne)
            self._avant = None

    def oublier_avant(self) -> None:
        """Aucun dossier de session ne sera annoncé : les lignes gardées sont oubliées."""
        with self._verrou:
            self._avant = None

    def fermer(self, delai: float = DELAI_FERMETURE) -> bool:
        """Fait écrire ce qui reste ; False si l'écriture n'a pas fini en `delai` s (abandonnée)."""
        with self._verrou:
            ecrivain, self._avant = self._ecrivain, None
        return True if ecrivain is None else ecrivain.fermer(delai)

    def _signaler(self, texte: str) -> None:
        """Écriture des journaux impossible (thread d'écriture) : dit sur la console seulement."""
        try:
            print(f"[lanceur] ERREUR : {texte}", file=self._erreurs or sys.stderr, flush=True)
        except (OSError, ValueError):
            pass


# --- Processus ------------------------------------------------------------------------------------
def _options_groupe() -> dict:
    """Options de Popen pour un nouveau groupe de processus, que le Ctrl+C de la console n'atteint pas."""
    if _WINDOWS:
        return {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
    return {"start_new_session": True}


# Objet tâche du lanceur (poignée Windows), ouvert une fois et gardé jusqu'à la fin du processus, qui le ferme.
_tache: int | None = None


def lier_les_enfants_au_lanceur() -> bool:
    """Windows : place le lanceur dans un objet tâche (« job ») qui termine tous ses processus à sa fermeture.

    Le serveur, le poste et leurs propres enfants (l'éditeur fenêtré que démarre l'enveloppe console de Godot)
    entrent dans l'objet tâche en naissant. Le système le ferme quand le lanceur se termine, de quelque façon que ce
    soit : rien ne lui survit, même s'il est tué sans avoir pu arrêter le poste et le serveur (fenêtre de sa console
    fermée, erreur imprévue). Ce n'est qu'un filet : les arrêts habituels restent ceux, propres, de
    `Lancement.nettoyer`. Rend False hors de Windows ou si le système refuse ; le lanceur marche alors sans filet.
    """
    global _tache
    if not _WINDOWS:
        return False
    if _tache is not None:
        return True
    import ctypes
    from ctypes import wintypes

    class Limites(ctypes.Structure):              # JOBOBJECT_BASIC_LIMIT_INFORMATION
        _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
                    ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                    ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                    ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD),
                    ("SchedulingClass", wintypes.DWORD)]

    class LimitesEtendues(ctypes.Structure):      # JOBOBJECT_EXTENDED_LIMIT_INFORMATION
        _fields_ = [("BasicLimitInformation", Limites), ("IoInfo", ctypes.c_uint64 * 6),   # IO_COUNTERS
                    ("ProcessMemoryLimit", ctypes.c_size_t), ("JobMemoryLimit", ctypes.c_size_t),
                    ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t)]

    noyau = ctypes.WinDLL("kernel32")       # instance propre au lanceur : ses prototypes sont sans effet ailleurs
    noyau.CreateJobObjectW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR]
    noyau.CreateJobObjectW.restype = wintypes.HANDLE
    noyau.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
    noyau.SetInformationJobObject.restype = wintypes.BOOL
    noyau.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
    noyau.AssignProcessToJobObject.restype = wintypes.BOOL
    noyau.GetCurrentProcess.restype = wintypes.HANDLE
    noyau.CloseHandle.argtypes = [wintypes.HANDLE]

    tache = noyau.CreateJobObjectW(None, None)
    if not tache:
        return False
    limites = LimitesEtendues()
    limites.BasicLimitInformation.LimitFlags = _LIMITE_TERMINER_A_LA_FERMETURE
    # Un processus déjà dans un objet tâche (celui d'un terminal, d'un environnement de développement) peut y entrer
    # aussi : les objets tâches s'imbriquent depuis Windows 8.
    if not (noyau.SetInformationJobObject(tache, _INFORMATION_LIMITES_ETENDUES, ctypes.byref(limites),
                                          ctypes.sizeof(limites))
            and noyau.AssignProcessToJobObject(tache, noyau.GetCurrentProcess())):
        noyau.CloseHandle(tache)
        return False
    _tache = tache
    return True


def console_propre() -> bool:
    """Vrai si ce processus est seul sur sa console : fenêtre ouverte pour lui par un double-clic (Pytheas.exe), qui
    disparaîtra avec lui. Démarré depuis une console, ou par lancer_pytheas.bat, il la partage avec cmd.exe."""
    if not _WINDOWS:
        return False
    import ctypes

    processus = (ctypes.c_uint32 * 2)()
    return ctypes.WinDLL("kernel32").GetConsoleProcessList(processus, len(processus)) == 1


def attendre_processus(processus: subprocess.Popen, delai: float) -> bool:
    """Attend la fin de `processus` au plus `delai` s ; False s'il tourne encore. Un Ctrl+C écourte l'attente."""
    limite = time.monotonic() + delai
    try:
        while processus.poll() is None:
            if time.monotonic() >= limite:
                return False
            time.sleep(min(PERIODE_SURVEILLANCE, max(0.0, limite - time.monotonic())))
    except KeyboardInterrupt:
        return processus.poll() is not None
    return True


class ServeurArrete(RuntimeError):
    """Le serveur s'est arrêté avant d'écrire sa ligne PRET."""

    def __init__(self, code: int | None) -> None:
        super().__init__(f"serveur arrêté (code {code})")
        self.code = code


class ProcessusServeur:
    """Serveur de simulation lancé dans son propre groupe de processus, sortie relayée ligne à ligne.

    Un thread lecteur relaie la sortie (stdout et stderr réunis) au journal et repère la ligne PRET ; il vide le
    tube jusqu'au bout, pour que le serveur ne soit jamais bloqué en écriture.
    """

    def __init__(self, commande: Sequence[str], journal: Journal) -> None:
        self.commande = list(commande)
        self._journal = journal
        self._processus: subprocess.Popen[bytes] | None = None
        self._lecteur: threading.Thread | None = None
        self._ports: tuple[int, int] | None = None
        self.dossier_session: Path | None = None     # annoncé par le serveur avant PRET (ligne SESSION)
        self._pret = threading.Event()
        self._fin_sortie = threading.Event()

    def demarrer(self) -> None:
        """Démarre le serveur ; OSError s'il ne peut pas l'être (exécutable absent…)."""
        # Sortie du serveur en UTF-8 et sans tampon : relayée au fil de l'eau. (Une fois figé, c'est
        # pytheas.__main__ qui règle ses sorties ; ces variables y sont sans effet et sans danger.)
        environnement = dict(os.environ, PYTHONUNBUFFERED="1", PYTHONIOENCODING="utf-8")
        # 0.13.2 : entrée standard héritée (la console du lanceur) : le serveur y lit Entrée pour rouvrir le poste
        # instructeur ; le lanceur ne lit pas sa console pendant ce temps.
        self._processus = subprocess.Popen(self.commande, stdin=None, stdout=subprocess.PIPE,
                                           stderr=subprocess.STDOUT, env=environnement, **_options_groupe())
        self._lecteur = threading.Thread(target=self._relayer, name="relais-serveur", daemon=True)
        self._lecteur.start()

    def _relayer(self) -> None:
        sortie = self._processus.stdout
        try:
            for brut in iter(sortie.readline, b""):
                ligne = brut.decode("utf-8", errors="replace").rstrip("\r\n")
                self._journal.serveur(ligne)
                if self._ports is None:
                    if self.dossier_session is None:
                        dossier = lire_ligne_session(ligne)
                        if dossier is not None:
                            self.dossier_session = dossier
                            self._journal.ouvrir_dossier(dossier)
                    ports = lire_ligne_pret(ligne)
                    if ports is not None:
                        if self.dossier_session is None:
                            self._journal.oublier_avant()     # serveur sans journaux : pas d'annonce à attendre
                        self._ports = ports
                        self._pret.set()
        finally:
            sortie.close()
            self._fin_sortie.set()

    @property
    def demarre(self) -> bool:
        return self._processus is not None

    @property
    def code(self) -> int | None:
        """Code de sortie du serveur, None tant qu'il tourne (ou s'il n'est pas démarré)."""
        return None if self._processus is None else self._processus.poll()

    def en_vie(self) -> bool:
        return self._processus is not None and self._processus.poll() is None

    def attendre_pret(self, delai: float) -> tuple[int, int]:
        """Ports (TCP, UDP) annoncés par la ligne PRET. ServeurArrete si le serveur s'arrête avant de l'écrire,
        TimeoutError s'il ne l'a pas écrite au bout de `delai` s."""
        limite = time.monotonic() + delai
        while not self._pret.wait(PERIODE_SURVEILLANCE):
            if self._processus.poll() is not None:
                # La ligne PRET a pu être écrite juste avant la fin : le relais finit de lire le tube d'abord.
                self._fin_sortie.wait(DELAI_FIN_RELAIS)
                if self._pret.is_set():
                    break
                raise ServeurArrete(self._processus.returncode)
            if time.monotonic() >= limite:
                raise TimeoutError(f"pas de ligne PRET en {delai:g} s")
        return self._ports

    def attendre_fin(self) -> int:
        """Attend que le serveur s'arrête de lui-même (Ctrl+C l'interrompt : KeyboardInterrupt) ; rend son code."""
        while self._processus.poll() is None:
            time.sleep(PERIODE_SURVEILLANCE)
        self._fin_relais()
        return self._processus.returncode

    def arreter(self, delai: float | None = None) -> int:
        """Arrête le serveur : Ctrl+Break (Windows) ou SIGINT, puis arrêt forcé au-delà de `delai` s (défaut :
        DELAI_ARRET). Rend son code de sortie ; une fin par l'action par défaut de Ctrl+Break, sans arrêt forcé,
        vaut 0."""
        delai = DELAI_ARRET if delai is None else delai
        processus = self._processus
        force = False
        if processus.poll() is None:
            try:
                processus.send_signal(signal.CTRL_BREAK_EVENT if _WINDOWS else signal.SIGINT)
            except OSError as erreur:
                # Pas de console commune (lanceur détaché) : aucun moyen de demander poliment.
                self._journal.erreur(f"Ctrl+Break impossible à envoyer au serveur ({erreur}) : arrêt forcé.")
                processus.kill()
                force = True
            else:
                if not attendre_processus(processus, delai):
                    self._journal.erreur(f"le serveur ne s'est pas arrêté à temps ({delai:g} s au plus) : arrêt forcé.")
                    processus.kill()
                    force = True
        code = processus.wait()
        self._fin_relais()
        if code == _STATUS_CONTROL_C_EXIT and not force:
            # Ctrl+Break reçu avant la pose de ses gestionnaires (rien d'ouvert) ou après leur retrait (arrêt
            # propre déjà fait) : l'action par défaut l'a emporté, c'est l'arrêt demandé.
            code = 0
        return code

    def tuer(self) -> None:
        """Arrêt forcé immédiat, sans attendre."""
        if self.en_vie():
            self._processus.kill()

    def _fin_relais(self) -> None:
        if self._lecteur is not None:
            self._lecteur.join(DELAI_FIN_RELAIS)


def demarrer_poste(commande: Sequence[str]) -> subprocess.Popen:
    """Démarre le poste dans son propre groupe de processus, sorties standard et d'erreur en tubes (`relayer_poste`
    les vide et les relaie)."""
    return subprocess.Popen(list(commande), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            **_options_groupe())


def relayer_poste(processus: subprocess.Popen, journal: Journal,
                  relances: list[int] | None = None) -> list[threading.Thread]:
    """Un thread par sortie du poste (si elle est en tube) : chaque ligne relayée au journal (console, lanceur.log,
    poste.log), tube vidé jusqu'au bout pour que le poste ne soit jamais bloqué en écriture ; 0.15.1 : numéro du
    processus de chaque ligne RELANCE_POSTE ajouté à `relances`."""
    threads = []
    for flux, erreur in ((processus.stdout, False), (processus.stderr, True)):
        if flux is None:
            continue
        thread = threading.Thread(target=_relayer_flux, args=(flux, journal, erreur, relances), daemon=True,
                                  name=f"relais-poste-{'erreurs' if erreur else 'sortie'}")
        thread.start()
        threads.append(thread)
    return threads


def _relayer_flux(flux: IO[bytes], journal: Journal, erreur: bool, relances: list[int] | None = None) -> None:
    try:
        for brut in iter(flux.readline, b""):
            ligne = _COULEURS.sub("", brut.decode("utf-8", errors="replace").rstrip("\r\n"))
            journal.poste(ligne, erreur)
            relance = RELANCE_POSTE.match(ligne) if relances is not None else None
            if relance:
                relances.append(int(relance.group(1)))
    except (OSError, ValueError):
        pass
    finally:
        flux.close()


def processus_en_vie(pid: int) -> bool:
    """0.15.1 : vrai si le processus `pid` (qui n'est pas forcément un enfant du lanceur) tourne encore."""
    if os.name != "nt":
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        except PermissionError:
            return True
        return True
    import ctypes
    noyau = ctypes.WinDLL("kernel32", use_last_error=True)
    noyau.OpenProcess.restype = ctypes.c_void_p
    noyau.WaitForSingleObject.argtypes = (ctypes.c_void_p, ctypes.c_uint32)
    noyau.CloseHandle.argtypes = (ctypes.c_void_p,)
    poignee = noyau.OpenProcess(0x00100000 | 0x1000, False, pid)   # SYNCHRONIZE | PROCESS_QUERY_LIMITED_INFORMATION
    if not poignee:
        return False
    try:
        return noyau.WaitForSingleObject(poignee, 0) == 0x102                 # WAIT_TIMEOUT : pas encore terminé
    finally:
        noyau.CloseHandle(poignee)


def fermer_poste(processus: subprocess.Popen, journal: Journal, delai: float | None = None) -> None:
    """Ferme le poste : demande de fermeture de sa fenêtre, puis arrêt forcé au-delà de `delai` s (défaut :
    DELAI_FERMETURE_POSTE).

    Sous Windows, taskkill /T vise toute l'arborescence : Godot_..._console.exe n'est qu'une enveloppe qui lance
    l'éditeur fenêtré, et godot.cmd passe par cmd.exe. Sans /F, taskkill envoie WM_CLOSE aux fenêtres : Godot
    quitte proprement.
    """
    delai = DELAI_FERMETURE_POSTE if delai is None else delai
    if processus.poll() is not None:
        return
    journal.lanceur("Fermeture du poste…")
    if _WINDOWS:
        _taskkill(processus, force=False)
        if not attendre_processus(processus, delai):
            journal.erreur(f"le poste ne s'est pas fermé en {delai:g} s : arrêt forcé.")
            _taskkill(processus, force=True)
    else:
        processus.terminate()
        if not attendre_processus(processus, delai):
            journal.erreur(f"le poste ne s'est pas fermé en {delai:g} s : arrêt forcé.")
            processus.kill()
    if not attendre_processus(processus, delai):
        processus.kill()
        processus.wait()


def _taskkill(processus: subprocess.Popen, force: bool) -> None:
    commande = ["taskkill", "/PID", str(processus.pid), "/T"] + (["/F"] if force else [])
    try:
        subprocess.run(commande, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                       timeout=DELAI_FERMETURE_POSTE)
    except (OSError, subprocess.TimeoutExpired):
        if force:
            processus.kill()


# --- Scénarios ------------------------------------------------------------------------------------
def verifier_scenario(scenario: str) -> str:
    """Valeur de --scenario prête pour le serveur : nom d'un scénario de la bibliothèque ou d'un scénario enregistré
    (0.13.2), ou chemin absolu d'un fichier .toml. ValueError, avec un message lisible, si le scénario n'existe pas."""
    if Path(scenario).suffix == ".toml":
        chemin = Path(scenario).expanduser()
        if not chemin.is_file():
            raise ValueError(f"fichier de scénario introuvable : {chemin}")
        return str(chemin.resolve())
    noms = lister_scenarios()
    if scenario not in noms:
        disponibles = ", ".join(noms) if noms else f"aucun dans {dossier_scenarios_enregistres()}"
        raise ValueError(f"scénario inconnu : « {scenario} » ; disponibles : {disponibles} (--liste)")
    return scenario


def afficher_scenarios(sortie: TextIO | None = None) -> int:
    """Liste des scénarios de la bibliothèque et des scénarios enregistrés par l'instructeur (0.13.2), avec leur titre
    et leur description (--liste)."""
    from pytheas.commun.bibliotheque import lister_scenarios_enregistres

    sortie = sortie or sys.stdout
    dossier = chemins.RACINE_BIBLIOTHEQUE / "scenarios"
    noms = lister_scenarios()
    if not noms:
        print(f"Aucun scénario dans {dossier_scenarios_enregistres()}.", file=sortie)
        return SORTIE_OPTIONS
    enregistres = set(lister_scenarios_enregistres())
    print(f"Scénarios installés et enregistrés ({dossier_scenarios_enregistres()}) :",
          file=sortie)
    for nom in noms:
        marque = ""
        if nom in enregistres:
            marque += ("   (enregistré ; masqué par celui de la bibliothèque, du même nom)"
                       if (dossier / f"{nom}.toml").is_file() else "   (enregistré)")
        try:
            identite = lire_scenario(nom)["identite"]
        except ErreurBibliotheque as erreur:
            print(f"  {nom}{marque}\n      illisible : {erreur}", file=sortie)
            continue
        print(f"  {nom} — {identite['nom']}{marque}", file=sortie)
        if identite.get("description"):
            print(f"      {identite['description']}", file=sortie)
    return SORTIE_NORMALE


# --- Déroulement ----------------------------------------------------------------------------------
class Lancement:
    """Un lancement : le serveur, puis le poste (sauf --sans-poste) ; `nettoyer` arrête ce qui tourne encore."""

    def __init__(self, scenario: str | None, config: ConfigLocale, port_tcp: int, port_udp: int,
                 poste: Poste | None, attente: float, journal: Journal, sans_journaux: bool = False,
                 instructeur: bool = True, godot: str | None = None, rendu: str = "",
                 ecoute: str | None = None) -> None:
        self.config = config
        self.poste = poste
        self.attente = attente
        self.journal = journal
        self.instructeur = instructeur
        # 0.15.1 : écoute du serveur (option --ecoute, sinon config_locale.toml) ; les postes de ce PC s'y
        # connectent par la boucle locale si l'écoute est générale.
        self.ecoute = config.ecoute if ecoute is None else ecoute
        self.adresse_locale = adresse_de_connexion(self.ecoute)
        self.serveur = ProcessusServeur(commande_serveur(scenario, port_tcp, port_udp, self.ecoute,
                                                         sans_journaux=sans_journaux, instructeur=instructeur,
                                                         godot=godot, rendu=rendu), journal)
        self.processus_poste: subprocess.Popen | None = None
        self._relais_poste: list[threading.Thread] = []
        self._relances_poste: list[int] = []       # 0.15.1 : processus des fenêtres relancées par la cabine

    def derouler(self) -> int:
        """Démarre le serveur, attend PRET, démarre le poste et attend la fin de l'un des deux ; rend le code de
        sortie. KeyboardInterrupt (Ctrl+C, Ctrl+Break) traverse : l'appelant appelle ensuite `nettoyer`."""
        j = self.journal
        j.lanceur(f"Démarrage du serveur : {ligne_de_commande(self.serveur.commande)}")
        try:
            self.serveur.demarrer()
        except OSError as erreur:
            j.erreur(f"serveur impossible à démarrer : {erreur}")
            return SORTIE_SERVEUR
        try:
            port_tcp, port_udp = self.serveur.attendre_pret(self.attente)
        except ServeurArrete as arret:
            j.erreur(f"le serveur s'est arrêté avant d'être prêt (code {arret.code}) : voir ses messages ci-dessus.")
            return SORTIE_SERVEUR
        except TimeoutError:
            j.erreur(f"le serveur n'a pas annoncé « PRET » en {self.attente:g} s : arrêt "
                     "(option --attente pour attendre plus longtemps).")
            return SORTIE_DELAI
        j.lanceur(f"Serveur prêt : TCP {port_tcp}, UDP {port_udp}.")
        if self.serveur.dossier_session is not None:
            j.lanceur(f"Journaux de session : {self.serveur.dossier_session}")
        self.annoncer_acces(port_tcp)

        if self.poste is None:
            if not self.instructeur:
                j.lanceur("Serveur seul (--sans-instructeur) : Ctrl+C pour l'arrêter.")
                code = self.serveur.attendre_fin()
                j.erreur(f"le serveur s'est arrêté de lui-même (code {code}).")
                return SORTIE_SERVEUR
            # J6a : le serveur a ouvert le poste instructeur ; 0.13.2 : le fermer n'arrête plus le serveur.
            j.lanceur("Poste instructeur ouvert par le serveur : le fermer n'arrête pas le serveur (Entrée dans "
                      "cette console le rouvre) ; Ctrl+C, ou le bouton « Arrêter le serveur » du poste instructeur, "
                      "arrête le serveur.")
            code = self.serveur.attendre_fin()
            if code == 0:
                j.lanceur("Serveur arrêté.")
                return SORTIE_NORMALE
            j.erreur(f"le serveur s'est arrêté en erreur (code {code}) : voir ses messages ci-dessus.")
            return SORTIE_SERVEUR

        commande = self.poste.commande(self.adresse_locale, port_tcp, port_udp)       # cabine d'essai (--cabine)
        j.lanceur(f"Démarrage du poste : {ligne_de_commande(commande)}")
        try:
            self.processus_poste = demarrer_poste(commande)
        except OSError as erreur:
            j.erreur(f"poste impossible à démarrer : {erreur}")
            return SORTIE_POSTE
        self._relais_poste = relayer_poste(self.processus_poste, j, self._relances_poste)
        while True:
            code_poste = self.processus_poste.poll()
            if code_poste == CODE_POSTE_RELANCE:
                return self._suivre_relance()
            if code_poste is not None:
                if code_poste != 0:
                    j.erreur(f"le poste s'est fermé en erreur (code {code_poste}).")
                    return SORTIE_POSTE
                j.lanceur("Poste fermé.")
                return SORTIE_NORMALE
            if not self.serveur.en_vie():
                j.erreur(f"le serveur s'est arrêté de lui-même (code {self.serveur.code}) : fermeture du poste.")
                return SORTIE_SERVEUR
            time.sleep(PERIODE_SURVEILLANCE)

    def annoncer_acces(self, port_tcp: int) -> None:
        """0.15.1 : adresses des cabines dans la console (« Cabines : 192.168.1.10 — port 47300 ») ; au premier
        lancement en écoute non locale, mention du pare-feu de Windows (repère FICHIER_PARE_FEU)."""
        j = self.journal
        acces = acces_cabines(self.ecoute, self.ecoute, port_tcp)
        j.lanceur(texte_cabines(acces) + (" (option --ecoute, ou [serveur] ecoute de config_locale.toml)"
                                          if acces["local"] else " (Phileas-Vue.exe et Phileas-Instruments.exe "
                                                                   "sur les PC des cabines)"))
        if acces["local"]:
            return
        repere = self.config.enregistrements / FICHIER_PARE_FEU
        if repere.exists():
            return
        j.lanceur("Premier lancement : Windows peut demander d'autoriser Pytheas dans son pare-feu ; l'accepter "
                  "(réseaux privés) pour que les cabines des autres PC se connectent.")
        try:
            repere.parent.mkdir(parents=True, exist_ok=True)
            repere.write_text(f"{horodatage()} : message du pare-feu affiché\n", encoding="utf-8", newline="\n")
        except OSError:
            pass                        # repère impossible : le message reviendra au prochain lancement

    def _suivre_relance(self) -> int:
        """0.15.1 : la cabine s'est relancée elle-même (CODE_POSTE_RELANCE) : la nouvelle fenêtre prend le relais,
        suivie jusqu'à sa fermeture ; rend le code de sortie du lanceur. Sous Godot en développement, l'enveloppe
        console ne rend la main qu'avec la nouvelle fenêtre fermée : le processus relancé est alors déjà terminé."""
        j = self.journal
        fin = time.monotonic() + DELAI_FIN_RELAIS
        while not self._relances_poste and time.monotonic() < fin:   # ligne RELANCE_POSTE pas encore relayée
            time.sleep(0.05)
        if not self._relances_poste:
            j.lanceur("La cabine s'est relancée elle-même (niveau de rendu choisi dans ses réglages) : le serveur "
                      "reste ouvert ; Ctrl+C l'arrête.")
            code = self.serveur.attendre_fin()
            if code == 0:
                j.lanceur("Serveur arrêté.")
                return SORTIE_NORMALE
            j.erreur(f"le serveur s'est arrêté en erreur (code {code}) : voir ses messages ci-dessus.")
            return SORTIE_SERVEUR
        pid = self._relances_poste[-1]
        if processus_en_vie(pid):
            j.lanceur(f"La cabine s'est relancée elle-même (niveau de rendu choisi dans ses réglages, processus "
                      f"{pid}) : le serveur reste ouvert jusqu'à sa fermeture.")
            while processus_en_vie(pid):
                if not self.serveur.en_vie():
                    j.erreur(f"le serveur s'est arrêté de lui-même (code {self.serveur.code}).")
                    return SORTIE_SERVEUR
                time.sleep(PERIODE_SURVEILLANCE)
        j.lanceur("Poste fermé.")
        return SORTIE_NORMALE

    def nettoyer(self) -> int | None:
        """Ferme le poste puis arrête le serveur s'ils tournent encore ; rend le code de sortie du serveur s'il a
        fallu l'arrêter, None sinon."""
        if self.processus_poste is not None:
            fermer_poste(self.processus_poste, self.journal)
            for relais in self._relais_poste:      # dernières lignes du poste
                relais.join(DELAI_FIN_RELAIS)
        if not self.serveur.demarre:
            return None
        if not self.serveur.en_vie():
            self.serveur.attendre_fin()   # déjà arrêté : relayer ses dernières lignes
            return None
        self.journal.lanceur("Arrêt du serveur…")
        code = self.serveur.arreter()
        if code == 0:
            self.journal.lanceur("Serveur arrêté.")
        else:
            self.journal.erreur(f"serveur arrêté avec le code {code}.")
        return code

    def forcer(self) -> None:
        """Arrêt forcé immédiat de tout ce qui tourne encore (Ctrl+C répété pendant `nettoyer`, erreur imprévue)."""
        poste = self.processus_poste
        if poste is not None and poste.poll() is None:
            if _WINDOWS:
                _taskkill(poste, force=True)
            poste.kill()
        self.serveur.tuer()


def executer(args: argparse.Namespace, journal: Journal) -> int:
    """Lancement complet selon les options déjà analysées ; rend le code de sortie."""
    if args.liste:
        return afficher_scenarios()
    try:
        config = lire_config_locale()
    except ErreurConfig as erreur:
        journal.erreur(f"configuration locale : {erreur}")
        return SORTIE_OPTIONS

    depart = f"préparation du scénario {args.scenario}" if args.scenario else "préparation vide"
    journal.lanceur(f"Pytheas {pytheas.__version__} — {depart}"
                    + (f", configuration {config.chemin}" if config.chemin else ""))
    scenario = None
    if args.scenario:
        try:
            scenario = verifier_scenario(args.scenario)
        except ValueError as erreur:
            journal.erreur(str(erreur))
            return SORTIE_OPTIONS
    instructeur = not args.sans_poste
    poste = None
    if args.cabine and instructeur:
        try:
            poste = trouver_poste(args.godot, config.godot, chemins.RACINE)
            # J8 : la cabine d'essai reçoit toujours un niveau (défaut : compatibilité) et ne se relance pas ; 0.16.0 :
            # c'est la tout-en-un de Phileas Vue, en fenêtre.
            poste = replace(poste, rendu=args.rendu or RENDU_DEFAUT, supplements=ARGUMENTS_CABINE_ESSAI)
        except PosteIntrouvable as erreur:
            journal.erreur(str(erreur))
            return SORTIE_POSTE
        journal.lanceur(f"Cabine d'essai : {poste.description()}")

    port_tcp = config.port_tcp if args.port_tcp is None else args.port_tcp
    port_udp = config.port_udp if args.port_udp is None else args.port_udp
    lancement = Lancement(scenario, config, port_tcp, port_udp, poste, args.attente, journal,
                          sans_journaux=args.sans_journaux, instructeur=instructeur, godot=args.godot,
                          rendu=args.rendu, ecoute=args.ecoute)
    try:
        code = lancement.derouler()
    except KeyboardInterrupt:
        journal.lanceur("Arrêt demandé.")
        code = SORTIE_NORMALE
    except BaseException:
        # Erreur imprévue du lanceur : ni poste ni serveur orphelins ; l'erreur suit ensuite son cours (`principal`
        # en écrit la trace dans lanceur.log).
        lancement.forcer()
        raise
    try:
        code_serveur = lancement.nettoyer()
    except KeyboardInterrupt:
        journal.erreur("arrêt forcé du poste et du serveur.")
        lancement.forcer()
        return SORTIE_SERVEUR
    if code == SORTIE_NORMALE and code_serveur not in (None, 0):
        code = SORTIE_SERVEUR
    return code


# --- Ligne de commande ----------------------------------------------------------------------------
def _duree(texte: str) -> float:
    valeur = float(texte)
    if not valeur > 0.0:
        raise argparse.ArgumentTypeError(f"durée strictement positive attendue : {texte}")
    return valeur


def _port(texte: str) -> int:
    valeur = int(texte)
    if not 0 <= valeur <= 65535:
        raise argparse.ArgumentTypeError(f"port de 0 à 65535 attendu : {texte}")
    return valeur


def analyser(arguments: Sequence[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="Pytheas.exe" if est_fige() else "python -m pytheas.lanceur",
        description="Lanceur Pytheas : démarre le serveur de simulation, qui ouvre le poste instructeur ; "
                    "fermer le poste instructeur n'arrête pas le serveur (Entrée dans la console le rouvre ; "
                    "Ctrl+C ou son bouton « Arrêter le serveur » arrête le serveur). Les cabines "
                    "(Phileas-Vue.exe, Phileas-Instruments.exe) se lancent à part.")
    p.add_argument("--scenario", default=None,
                   help="préparation de départ : scénario de la bibliothèque (nom) ou fichier .toml, chargé sans "
                        "être lancé (défaut : préparation vide)")
    p.add_argument("--sans-poste", "--sans-instructeur", dest="sans_poste", action="store_true",
                   help="serveur seul, sans poste instructeur, jusqu'à Ctrl+C")
    p.add_argument("--cabine", action="store_true",
                   help="essais sur un seul PC : ouvre aussi une cabine Phileas tout-en-un (outil d'essai de "
                        "Phileas Vue, en fenêtre) ; sa fermeture arrête "
                        "le serveur")
    p.add_argument("--godot", metavar="CHEMIN",
                   help="exécutable de Godot qui ouvre le projet Phileas, dépôt voisin (sinon : [chemins] godot "
                        f"de config_locale.toml, variable {VARIABLE_GODOT}, puis « godot » du PATH)")
    p.add_argument("--attente", type=_duree, default=ATTENTE_DEFAUT, metavar="S",
                   help="délai d'attente du serveur prêt, en secondes (défaut : %(default)g)")
    p.add_argument("--port-tcp", type=_port, metavar="N",
                   help="port TCP du serveur (défaut : configuration locale ; 0 : port libre choisi par le système)")
    p.add_argument("--port-udp", type=_port, metavar="N",
                   help="port UDP du serveur (défaut : configuration locale ; 0 : port libre choisi par le système)")
    p.add_argument("--rendu", choices=sorted(METHODES_RENDU), default="",
                   help="niveau de rendu des postes (J8) : compatibilite (défaut de la cabine d'essai, OpenGL 3.3, "
                        "tout PC), standard ou eleve (Forward+, Vulkan ou Direct3D 12 : ombres, reflets) ; "
                        "forward_plus vaut standard")
    p.add_argument("--ecoute", metavar="ADRESSE",
                   help="adresse d'écoute du serveur (défaut : [serveur] ecoute de config_locale.toml, sinon "
                        f"{ECOUTE_DEFAUT} : toutes les interfaces, cabines des autres PC ; 127.0.0.1 : ce PC "
                        "seulement)")
    p.add_argument("--liste", action="store_true", help="affiche les scénarios de la bibliothèque et s'arrête")
    p.add_argument("--sans-journaux", action="store_true",
                   help="sans dossier de session : ni le serveur ni le lanceur n'écrivent de journaux sur disque")
    p.add_argument("--version", action="version", version=f"Pytheas {pytheas.__version__}")
    return p.parse_args(arguments)


def _sorties_utf8() -> None:
    """Console Windows et tubes : UTF-8 (×, ψ, —), caractère remplacé plutôt qu'une erreur ; vidées à chaque ligne."""
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)


def _interrompre(numero: int, cadre: object) -> None:
    raise KeyboardInterrupt


def _attendre_entree() -> None:
    """Laisse lire les messages avant que la fenêtre ne se ferme avec le processus."""
    try:
        input("\nAppuyer sur Entrée pour fermer cette fenêtre.")
    except (EOFError, KeyboardInterrupt, OSError, RuntimeError):   # pas d'entrée (tube, DEVNULL), Ctrl+C
        pass


def principal(arguments: Sequence[str] | None = None) -> int:
    """Point d'entrée du lanceur (python -m pytheas.lanceur, python -m pytheas, Pytheas.exe) ; rend le code."""
    _sorties_utf8()
    args = analyser(arguments)
    if not args.liste:
        lier_les_enfants_au_lanceur()
    # Ctrl+Break (et SIGTERM hors Windows) arrêtent le lanceur comme Ctrl+C : poste fermé, serveur arrêté.
    # Python ne pose un gestionnaire de signal que depuis le thread principal.
    precedents: dict[int, object] = {}
    if threading.current_thread() is threading.main_thread():
        for nom in ("SIGBREAK", "SIGTERM"):
            numero = getattr(signal, nom, None)
            if numero is not None:
                precedents[numero] = signal.signal(numero, _interrompre)
    journal = Journal()
    try:
        code = executer(args, journal)
    except KeyboardInterrupt:      # Ctrl+C avant le démarrage du serveur : rien à arrêter
        code = SORTIE_NORMALE
    except Exception:              # erreur imprévue : sa trace aussi dans lanceur.log, puis elle suit son cours
        journal.trace(traceback.format_exc())
        raise
    finally:
        for numero, gestionnaire in precedents.items():
            signal.signal(numero, gestionnaire)
        journal.fermer()
    if code != SORTIE_NORMALE and console_propre():
        _attendre_entree()
    return code

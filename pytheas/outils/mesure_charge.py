# ETDEL © 2026 — mesure de la charge du serveur : cabines et fenêtres simulées, processeur, mémoire, trafic, latences
"""Mesure de la charge réseau et processeur du serveur de simulation (jalon J9b).

    python -m pytheas.outils.mesure_charge --cabines 2 --fenetres 5 --duree 30
    python -m pytheas.outils.mesure_charge --serie --duree 30            repos, 1×1, 1×5, 2×5, 4×5 : un tableau
    python -m pytheas.outils.mesure_charge --cabines 1 --fenetres 2 --duree 3 --json

Déroulement d'une mesure :
1. un scénario temporaire est écrit (dossier temporaire) : `--navires` navires joués (au moins 2, au moins un par
   cabine), E-Flexer et ferry de 100 m en alternance, à 10 nœuds au 000 en eau libre du quart Sud-Ouest de la zone
   d'essai, 800 m les uns des autres, chacun attribué à sa cabine (« Cabine k ») ; ou le scénario `--scenario` (nom de
   la bibliothèque ou chemin), dont les navires attribués à une cabine servent dans l'ordre ;
2. le serveur est lancé en sous-processus (`python -m pytheas.serveur --scenario … --port-tcp 0 --port-udp 0`, ports
   libres choisis par le système, lus sur la ligne PRET ; `--port-tcp`/`--port-udp` pour imposer des ports), avec une
   clé de poste instructeur (`--cle-fichier`) et, sauf `--sans-journaux`, un dossier d'enregistrements temporaire :
   les journaux de session font partie de la charge réelle et montrent ce qui est journalisé ; sans sortie NMEA vers
   les cabines (`--sans-nmea`, pour ne rien envoyer à un OpenCPN ouvert sur ce PC ; `--sortie-nmea` la garde) ;
3. N cabines × M fenêtres simulées s'y connectent : vrais clients du protocole 1 (bonjour avec `role` cabine, `navire`,
   `fenetre`, `poste`, `numero` ; abonnement UDP renouvelé chaque seconde), dans des rôles réalistes par cabine
   (ROLES_FENETRES : conning, vue3d, « sondeur,feux », vue3d, « gps,loch », puis d'autres) ; plus le poste instructeur
   (sauf `--sans-instructeur`), qui reçoit la vérité (état, et donc le champ `retard`) ;
4. après `--echauffement` s, pendant `--duree` s, chaque fenêtre lit et compte tout ce qui arrive (datagrammes etat,
   monde, instruments, NMEA, octets ; messages TCP par type) et les fenêtres échangent comme en exercice, par le
   serveur (ECHANGES) : ordres de barre du conning (4 par seconde), qui prend d'abord les safrans, point de vue de
   l'onglet Vue du conning (toutes les 2 s) relayé aux autres fenêtres, gestes des vues 3D (point de vue publié 4 fois
   par seconde pendant 1 s toutes les 5 s), sifflet (un son bref toutes les 10 s, relayé à toutes les cabines),
   acquittement de l'alarme du sondeur (toutes les 5 s), feux (éclairage des ponts basculé toutes les 10 s) ;
5. on mesure : processeur du serveur (% d'un cœur : moyenne, et pointe sur les fenêtres de 1 s), mémoire (ensemble de
   travail), octets et datagrammes émis par le serveur par seconde (UDP par flux, TCP), retard publié de la boucle
   physique (état reçu par le poste instructeur), latence aller-retour des ordres (envoi → accusé) et des autres
   messages, latence des relais entre fenêtres (envoi par une fenêtre → réception par les autres) ;
6. les fenêtres se retirent (au_revoir), le serveur est arrêté (Ctrl+Break sous Windows, SIGINT ailleurs ; à défaut,
   arrêt forcé de son arbre de processus) ; son bilan (calcul du pas, retard maximal, états publiés) et ce que ses
   journaux disent des échanges entre fenêtres (sortie du serveur, journal_ordres.jsonl) sont relevés.

Choix de la mesure du processeur : le serveur tourne dans **son propre processus**, comme en exploitation, et on lit
le temps processeur (noyau + utilisateur) de son arbre de processus : sous Windows, par l'API du système
(`GetProcessTimes`, `K32GetProcessMemoryInfo`, `CreateToolhelp32Snapshot` par ctypes : le python.exe d'un
environnement virtuel n'est qu'un lanceur qui démarre le vrai interpréteur en processus fils, et un radar en processus
séparé viendra plus tard) ; ailleurs, par /proc (Linux). Instrumenter le serveur dans le processus de l'outil
(`time.process_time`) mêlerait au serveur le travail des fenêtres simulées et leur partage du verrou global de Python.
Aucune dépendance hors de la bibliothèque standard (psutil n'est pas une dépendance du projet). Le pourcentage est
celui d'un cœur logique : 100 % = un cœur occupé en permanence.

Les fenêtres simulées tournent toutes dans le processus de l'outil (un thread, sélecteur de sockets) : sur le même PC,
elles prennent du processeur à côté du serveur, et les latences comprennent leur temps de réaction (au plus quelques
ms). Le trafic se compte à la réception : sur la boucle locale, il ne se perd rien en pratique, et ce qui est reçu est
ce que le serveur a émis.

Sortie texte, ou JSON (`--json` : sur la sortie standard ; `--json FICHIER` : dans un fichier, texte à l'écran).
Codes de sortie : 0 mesure faite ; 1 mesure incomplète (serveur arrêté, fenêtre refusée) ; 2 erreur d'options.
"""

from __future__ import annotations

import argparse
import heapq
import json
import math
import os
import platform
import re
import selectors
import shutil
import signal
import socket
import statistics
import subprocess
import sys
import tempfile
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

import pytheas
from pytheas.commun.protocole import (
    FENETRE_VUE3D, FENETRES_MONDE, FENETRES_VERITE, GROUPE_SAFRANS, PERIODE_ABONNEMENT, PROTOCOLE, SEPARATEUR_FENETRES,
    decoder, encoder_datagramme, encoder_ligne,
)

WINDOWS = sys.platform == "win32"

# Rôles des fenêtres d'une cabine, dans l'ordre d'ouverture : conning (poste aux commandes : il prend les safrans avant
# d'ordonner), deux vues 3D (fenêtres avant), un écran d'onglets sondeur et feux, un écran d'instruments GPS et loch ;
# au-delà de 5 fenêtres, d'autres regroupements d'onglets et des vues 3D.
ROLES_FENETRES = ("conning", "vue3d", "sondeur,feux", "vue3d", "gps,loch", "signaux,pilote", "gyro,anemometre",
                  "vue3d", "magnetique,clinometre", "vue3d")
SERIE = ((0, 0), (1, 1), (1, 5), (2, 5), (4, 5))   # (cabines, fenêtres par cabine) ; (0, 0) : serveur au repos
NAVIRES_SERIE = 4

# Échanges entre fenêtres (s d'horloge entre deux envois ; choix d'essai, de l'ordre de ce que fait un exercice actif).
PERIODE_ORDRES = 0.25          # ordres de barre du poste aux commandes
AMPLITUDE_BARRE = math.radians(2.0)
PERIODE_BARRE = 30.0           # s, période de l'oscillation de la barre ordonnée
PERIODE_VUE_CONNING = 2.0      # point de vue choisi à l'onglet Vue du conning
PERIODE_GESTE_VUE3D = 5.0      # geste à la souris d'une vue 3D…
DUREE_GESTE_VUE3D = 1.0        # … qui dure 1 s…
PERIODE_VUE3D = 0.25           # … pendant lequel la vue publie son point de vue (au plus 4 fois par seconde, § 5 vue)
PERIODE_SIGNAL = 10.0          # un son bref
PERIODE_ACQUITTEMENT = 5.0     # alarme du sondeur acquittée
PERIODE_FEUX = 10.0            # éclairage des ponts basculé
ALARME_SONDEUR = "sondeur:seuil"
FEU_ESSAI = "ponts"

ECHANTILLON = 1.0              # s, fenêtre de mesure du processeur
DELAI_PRET = 180.0             # s pour la ligne PRET (exercice de quatre E-Flexer : construction de plusieurs s)
DELAI_ARRET = 20.0             # s pour l'arrêt propre du serveur
DELAI_TCP = 30.0               # s, présentation d'une fenêtre
VITESSE_NOEUDS = 10.0
ECART_NAVIRES = 800.0          # m, entre deux navires (Est)
DEPART_N, DEPART_E = -6000.0, -7500.0   # m depuis le centre de la zone d'essai : eau libre du quart Sud-Ouest
MODELES = ("ferry_eflexer", "ferry_hiroshima")
EN_TETE_NMEA = b"UdPbC\0"
MOTIF_TYPE = re.compile(rb'^\{"type":"(\w+)"')
MOTIF_PRET = re.compile(r"^PRET tcp=(\d+) udp=(\d+)$")
MOTIF_SESSION = re.compile(r"^SESSION dossier=(.+)$")
MOTIF_BILAN_BOUCLE = re.compile(r"(\d+) pas, calcul moyen (\d+) µs, max (\d+) µs ; retard max ([\d.]+) ms")
MOTIF_BILAN_RESEAU = re.compile(r"Réseau : (\d+) session\(s\), (\d+) refus ; (\d+) ordres acceptés, (\d+) erreurs ; "
                                r"(?:(\d+) états publiés en (\d+) datagrammes \((\d+) sautés, (\d+) erreurs UDP\), "
                                r"construits et codés en (\d+) µs en moyenne \((\d+) µs au plus\))?")
# Lignes du journal du serveur qui rendent compte des échanges des fenêtres (pytheas.serveur.reseau).
JOURNAL_ECHANGES = (
    ("sessions ouvertes", re.compile(r"session \d+.* ouverte :|ouverte : version")),
    ("sessions fermées", re.compile(r" fermée")),
    ("abonnements UDP", re.compile(r"abonnement UDP depuis")),
    ("poste aux commandes", re.compile(r"poste aux commandes de")),
    ("signaux sonores", re.compile(r"signal sonore de")),
    ("acquittements", re.compile(r"alarme .* acquittée")),
    ("feux", re.compile(r"feux de « ")),
    ("erreurs", re.compile(r" : erreur : ")),
)
FLUX = ("etat", "monde", "instruments", "nmea")


# --- Processeur et mémoire d'un arbre de processus ------------------------------------------------------------------
class MesureProcessus:
    """Temps processeur (s, noyau + utilisateur) et mémoire (octets, ensemble de travail) d'un processus et de ses
    descendants. `disponible` faux : système sans méthode connue (les mesures valent None)."""

    def __init__(self, pid: int) -> None:
        self.pid = pid
        self.disponible = WINDOWS or Path(f"/proc/{pid}/stat").exists()
        self._fils: set[int] = set()

    def arbre(self) -> list[int]:
        """Le processus et ses descendants vivants."""
        parents = _parents_windows() if WINDOWS else _parents_proc()
        arbre, a_voir = [self.pid], [self.pid]
        while a_voir:
            pere = a_voir.pop()
            for pid, ppid in parents.items():
                if ppid == pere and pid not in arbre and pid != pere:
                    arbre.append(pid)
                    a_voir.append(pid)
        return arbre

    def echantillon(self) -> tuple[float | None, int | None]:
        if not self.disponible:
            return None, None
        processeur, memoire = 0.0, 0
        for pid in self.arbre():
            mesure = _mesure_windows(pid) if WINDOWS else _mesure_proc(pid)
            if mesure is not None:
                processeur += mesure[0]
                memoire += mesure[1]
        return processeur, memoire

    def threads(self) -> dict[str, float]:
        """Temps processeur (s) par thread de l'arbre, regroupé par nom de thread (`threading.Thread.name`, que
        Python donne au thread du système depuis la 3.14) : « boucle-physique », « journal »… ; un thread sans nom :
        « principal » s'il est le premier du processus (boucle asyncio du réseau), « sans nom » sinon. {} si le
        système ne le permet pas."""
        if not self.disponible:
            return {}
        groupes: dict[str, float] = {}
        for pid in self.arbre():
            for nom, secondes in (_threads_windows(pid) if WINDOWS else _threads_proc(pid)):
                groupes[nom] = groupes.get(nom, 0.0) + secondes
        return groupes

    def terminer_arbre(self) -> None:
        """Arrêt forcé de tout l'arbre (dernier recours)."""
        for pid in reversed(self.arbre()):
            try:
                if WINDOWS:
                    _terminer_windows(pid)
                else:
                    os.kill(pid, signal.SIGKILL)
            except OSError:
                pass


if WINDOWS:
    import ctypes
    from ctypes import wintypes

    _k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    _TH32CS_SNAPPROCESS = 0x00000002
    _TH32CS_SNAPTHREAD = 0x00000004
    _THREAD_QUERY_LIMITED_INFORMATION = 0x0800
    _PROCESS_TERMINATE = 0x0001
    _PROCESS_VM_READ = 0x0010
    _PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
    _INVALIDE = ctypes.c_void_p(-1).value

    class _Entree(ctypes.Structure):      # PROCESSENTRY32W
        _fields_ = [("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD), ("th32ProcessID", wintypes.DWORD),
                    ("th32DefaultHeapID", ctypes.c_size_t), ("th32ModuleID", wintypes.DWORD),
                    ("cntThreads", wintypes.DWORD), ("th32ParentProcessID", wintypes.DWORD),
                    ("pcPriClassBase", wintypes.LONG), ("dwFlags", wintypes.DWORD),
                    ("szExeFile", wintypes.WCHAR * 260)]

    class _EntreeThread(ctypes.Structure):    # THREADENTRY32
        _fields_ = [("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD), ("th32ThreadID", wintypes.DWORD),
                    ("th32OwnerProcessID", wintypes.DWORD), ("tpBasePri", wintypes.LONG),
                    ("tpDeltaPri", wintypes.LONG), ("dwFlags", wintypes.DWORD)]

    class _Memoire(ctypes.Structure):     # PROCESS_MEMORY_COUNTERS
        _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                    ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                    ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                    ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]

    _k32.CreateToolhelp32Snapshot.argtypes = (wintypes.DWORD, wintypes.DWORD)
    _k32.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    _k32.Process32FirstW.argtypes = (wintypes.HANDLE, ctypes.POINTER(_Entree))
    _k32.Process32FirstW.restype = wintypes.BOOL
    _k32.Process32NextW.argtypes = (wintypes.HANDLE, ctypes.POINTER(_Entree))
    _k32.Process32NextW.restype = wintypes.BOOL
    _k32.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
    _k32.OpenProcess.restype = wintypes.HANDLE
    _k32.CloseHandle.argtypes = (wintypes.HANDLE,)
    _k32.CloseHandle.restype = wintypes.BOOL
    _k32.GetProcessTimes.argtypes = (wintypes.HANDLE,) + (ctypes.POINTER(wintypes.FILETIME),) * 4
    _k32.GetProcessTimes.restype = wintypes.BOOL
    _k32.K32GetProcessMemoryInfo.argtypes = (wintypes.HANDLE, ctypes.POINTER(_Memoire), wintypes.DWORD)
    _k32.K32GetProcessMemoryInfo.restype = wintypes.BOOL
    _k32.TerminateProcess.argtypes = (wintypes.HANDLE, wintypes.UINT)
    _k32.TerminateProcess.restype = wintypes.BOOL
    _k32.Thread32First.argtypes = (wintypes.HANDLE, ctypes.POINTER(_EntreeThread))
    _k32.Thread32First.restype = wintypes.BOOL
    _k32.Thread32Next.argtypes = (wintypes.HANDLE, ctypes.POINTER(_EntreeThread))
    _k32.Thread32Next.restype = wintypes.BOOL
    _k32.OpenThread.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
    _k32.OpenThread.restype = wintypes.HANDLE
    _k32.GetThreadTimes.argtypes = (wintypes.HANDLE,) + (ctypes.POINTER(wintypes.FILETIME),) * 4
    _k32.GetThreadTimes.restype = wintypes.BOOL
    try:                                       # Windows 10 1607 et suivants
        _GetThreadDescription = _k32.GetThreadDescription
        _GetThreadDescription.argtypes = (wintypes.HANDLE, ctypes.POINTER(ctypes.c_wchar_p))
        _GetThreadDescription.restype = ctypes.c_long
        _k32.LocalFree.argtypes = (ctypes.c_void_p,)
        _k32.LocalFree.restype = ctypes.c_void_p
    except AttributeError:
        _GetThreadDescription = None

    def _threads_windows(pid: int) -> list[tuple[str, float]]:
        """(nom, s de processeur) des threads du processus `pid`."""
        cliche = _k32.CreateToolhelp32Snapshot(_TH32CS_SNAPTHREAD, 0)
        if not cliche or cliche == _INVALIDE:
            return []
        identifiants: list[int] = []
        try:
            entree = _EntreeThread()
            entree.dwSize = ctypes.sizeof(_EntreeThread)
            suite = _k32.Thread32First(cliche, ctypes.byref(entree))
            while suite:
                if int(entree.th32OwnerProcessID) == pid:
                    identifiants.append(int(entree.th32ThreadID))
                suite = _k32.Thread32Next(cliche, ctypes.byref(entree))
        finally:
            _k32.CloseHandle(cliche)
        threads: list[tuple[float, str, float]] = []      # (création, nom, s)
        for identifiant in identifiants:
            poignee = _k32.OpenThread(_THREAD_QUERY_LIMITED_INFORMATION, False, identifiant)
            if not poignee:
                continue
            try:
                creation, fin, noyau, utilisateur = (wintypes.FILETIME() for _ in range(4))
                if not _k32.GetThreadTimes(poignee, ctypes.byref(creation), ctypes.byref(fin), ctypes.byref(noyau),
                                           ctypes.byref(utilisateur)):
                    continue
                nom = ""
                if _GetThreadDescription is not None:
                    description = ctypes.c_wchar_p()
                    if _GetThreadDescription(poignee, ctypes.byref(description)) >= 0 and description.value:
                        nom = description.value
                    if description:
                        _k32.LocalFree(ctypes.cast(description, ctypes.c_void_p))
                threads.append((_secondes(creation), nom, _secondes(noyau) + _secondes(utilisateur)))
            finally:
                _k32.CloseHandle(poignee)
        return _nommer_threads(threads)

    def _parents_windows() -> dict[int, int]:
        cliche = _k32.CreateToolhelp32Snapshot(_TH32CS_SNAPPROCESS, 0)
        if not cliche or cliche == _INVALIDE:
            return {}
        parents: dict[int, int] = {}
        try:
            entree = _Entree()
            entree.dwSize = ctypes.sizeof(_Entree)
            suite = _k32.Process32FirstW(cliche, ctypes.byref(entree))
            while suite:
                parents[int(entree.th32ProcessID)] = int(entree.th32ParentProcessID)
                suite = _k32.Process32NextW(cliche, ctypes.byref(entree))
        finally:
            _k32.CloseHandle(cliche)
        return parents

    def _secondes(temps: wintypes.FILETIME) -> float:
        return ((temps.dwHighDateTime << 32) | temps.dwLowDateTime) * 1e-7      # unités de 100 ns

    def _mesure_windows(pid: int) -> tuple[float, int] | None:
        poignee = (_k32.OpenProcess(_PROCESS_QUERY_LIMITED_INFORMATION | _PROCESS_VM_READ, False, pid)
                   or _k32.OpenProcess(_PROCESS_QUERY_LIMITED_INFORMATION, False, pid))
        if not poignee:
            return None
        try:
            creation, fin, noyau, utilisateur = (wintypes.FILETIME() for _ in range(4))
            if not _k32.GetProcessTimes(poignee, ctypes.byref(creation), ctypes.byref(fin), ctypes.byref(noyau),
                                        ctypes.byref(utilisateur)):
                return None
            memoire = _Memoire()
            memoire.cb = ctypes.sizeof(_Memoire)
            octets = (int(memoire.WorkingSetSize)
                      if _k32.K32GetProcessMemoryInfo(poignee, ctypes.byref(memoire), memoire.cb) else 0)
            return _secondes(noyau) + _secondes(utilisateur), octets
        finally:
            _k32.CloseHandle(poignee)

    def _terminer_windows(pid: int) -> None:
        poignee = _k32.OpenProcess(_PROCESS_TERMINATE, False, pid)
        if poignee:
            try:
                _k32.TerminateProcess(poignee, 1)
            finally:
                _k32.CloseHandle(poignee)


def _parents_proc() -> dict[int, int]:
    parents: dict[int, int] = {}
    for dossier in Path("/proc").glob("[0-9]*"):
        try:
            champs = (dossier / "stat").read_text().rsplit(")", 1)[1].split()
            parents[int(dossier.name)] = int(champs[1])
        except (OSError, IndexError, ValueError):
            continue
    return parents


def _threads_proc(pid: int) -> list[tuple[str, float]]:
    threads: list[tuple[float, str, float]] = []
    tic = os.sysconf("SC_CLK_TCK")
    for dossier in Path(f"/proc/{pid}/task").glob("[0-9]*"):
        try:
            nom = (dossier / "comm").read_text().strip()
            champs = (dossier / "stat").read_text().rsplit(")", 1)[1].split()
            # Thread principal (tid = pid) : création 0 ; son nom est celui du programme, effacé.
            principal = int(dossier.name) == pid
            threads.append((0.0 if principal else float(champs[19]), "" if principal else nom,
                            (int(champs[11]) + int(champs[12])) / tic))
        except (OSError, IndexError, ValueError):
            continue
    return _nommer_threads(threads)


def _nommer_threads(threads: list[tuple[float, str, float]]) -> list[tuple[str, float]]:
    """Threads (création, nom, s) d'un processus → (nom, s) ; sans nom : « principal » pour le premier créé."""
    if not threads:
        return []
    premier = min(creation for creation, _, _ in threads)
    return [(nom or ("principal" if creation == premier else "sans nom"), secondes)
            for creation, nom, secondes in threads]


def _mesure_proc(pid: int) -> tuple[float, int] | None:
    try:
        champs = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
        tic = os.sysconf("SC_CLK_TCK")
        processeur = (int(champs[11]) + int(champs[12])) / tic
        memoire = 0
        for ligne in Path(f"/proc/{pid}/status").read_text().splitlines():
            if ligne.startswith("VmRSS:"):
                memoire = int(ligne.split()[1]) * 1024
        return processeur, memoire
    except (OSError, IndexError, ValueError):
        return None


def description_pc() -> dict[str, Any]:
    """Processeur, nombre de processeurs logiques, système, Python."""
    nom = platform.processor()
    if WINDOWS:
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as cle:
                nom = str(winreg.QueryValueEx(cle, "ProcessorNameString")[0]).strip()
        except OSError:
            pass
    else:
        try:
            for ligne in Path("/proc/cpuinfo").read_text().splitlines():
                if ligne.startswith("model name"):
                    nom = ligne.split(":", 1)[1].strip()
                    break
        except OSError:
            pass
    return {"processeur": nom, "processeurs_logiques": os.cpu_count(), "systeme": platform.platform(),
            "python": platform.python_version(), "pytheas": pytheas.__version__}


# --- Scénario d'essai ---------------------------------------------------------------------------------------------
def ecrire_scenario(dossier: Path, navires: int) -> Path:
    """Scénario temporaire : `navires` navires joués, E-Flexer et ferry de 100 m en alternance, à VITESSE_NOEUDS au
    000 grille, en eau libre du quart Sud-Ouest de la zone d'essai (départ de essai_libre, ECART_NAVIRES m vers l'Est
    de l'un à l'autre : positions d'essai), le k-ième attribué à la « Cabine k »."""
    from pytheas.commun.zone import charger_zone

    zone = charger_zone("essai")
    plan = zone.plan
    n0, e0 = 0.5 * (zone.n_min + zone.n_max), 0.5 * (zone.e_min + zone.e_max)   # centre de la zone dans le plan
    lignes = ["# ETDEL © 2026 — scénario temporaire de la mesure de charge (pytheas.outils.mesure_charge)",
              "[identite]", 'nom = "Mesure de charge"', "format = 1",
              f'description = "{navires} navires joués à {VITESSE_NOEUDS:g} nœuds en eau libre (mesure de charge)."',
              "", "[simulation]", 'zone = "essai"', "graine = 20261030", "acceleration = 1.0", "pause = false", "",
              "[environnement]", "vent_noeuds = 0.0", "vent_direction_deg = 0.0", "courant_noeuds = 0.0",
              "courant_direction_deg = 0.0"]
    for k in range(navires):
        lat, lon = plan.vers_wgs84(n0 + DEPART_N, e0 + DEPART_E + k * ECART_NAVIRES)
        lat, lon = float(lat), float(lon)
        cap_vrai = float(plan.cap_vrai(0.0, lat, lon)) % 360.0      # degrés
        lignes += ["", "[[navires]]", f'nom = "navire{k + 1}"', f'modele = "{MODELES[k % len(MODELES)]}"',
                   "joue = true", f'cabine = "Cabine {k + 1}"', f"lat = {lat:.7f}", f"lon = {lon:.7f}",
                   f"cap_vrai_deg = {cap_vrai:.3f}", f"vitesse_noeuds = {VITESSE_NOEUDS:g}",
                   'regime = "autopropulsion"']
    chemin = dossier / "mesure_charge.toml"
    chemin.write_text("\n".join(lignes) + "\n", encoding="utf-8", newline="\n")
    return chemin


# --- Serveur en sous-processus ------------------------------------------------------------------------------------
class ServeurMesure:
    """Serveur Pytheas lancé en sous-processus ; sa sortie est lue par un thread (lignes gardées)."""

    def __init__(self, scenario: Path | str, port_tcp: int, port_udp: int, cle: Path,
                 enregistrements: Path | None, sortie_nmea: bool) -> None:
        commande = [sys.executable, "-m", "pytheas.serveur", "--scenario", str(scenario), "--port-tcp", str(port_tcp),
                    "--port-udp", str(port_udp), "--cle-fichier", str(cle), "--ecoute", "127.0.0.1"]
        commande += ["--sans-journaux"] if enregistrements is None else ["--enregistrements", str(enregistrements)]
        if not sortie_nmea:
            commande.append("--sans-nmea")
        self.commande = commande
        self.cle = cle
        self.lignes: list[str] = []
        self.port_tcp = self.port_udp = 0
        self.dossier_session: Path | None = None
        self._pret = threading.Event()
        options: dict[str, Any] = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if WINDOWS else {}
        environnement = dict(os.environ, PYTHONIOENCODING="utf-8")
        self.processus = subprocess.Popen(commande, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                          stderr=subprocess.STDOUT, env=environnement, **options)
        self.mesure = MesureProcessus(self.processus.pid)
        self._lecteur = threading.Thread(target=self._lire, name="sortie du serveur", daemon=True)
        self._lecteur.start()

    def _lire(self) -> None:
        assert self.processus.stdout is not None
        for brut in self.processus.stdout:
            ligne = brut.decode("utf-8", errors="replace").rstrip("\r\n")
            self.lignes.append(ligne)
            if resultat := MOTIF_PRET.match(ligne):
                self.port_tcp, self.port_udp = int(resultat.group(1)), int(resultat.group(2))
                self._pret.set()
            elif resultat := MOTIF_SESSION.match(ligne):
                self.dossier_session = Path(resultat.group(1).strip())
        self._pret.set()

    def attendre_pret(self, delai: float = DELAI_PRET) -> bool:
        self._pret.wait(delai)
        return self.port_tcp > 0 and self.processus.poll() is None

    def lire_cle(self) -> str:
        return self.cle.read_text(encoding="ascii").split()[0]

    def arreter(self) -> dict[str, Any]:
        """Arrêt propre (Ctrl+Break sous Windows, SIGINT ailleurs), sinon forcé ; rend {code, force, arbre_vivant}."""
        force = False
        if self.processus.poll() is None:
            try:
                self.processus.send_signal(signal.CTRL_BREAK_EVENT if WINDOWS else signal.SIGINT)
            except (OSError, ValueError):
                pass
            try:
                self.processus.wait(DELAI_ARRET)
            except subprocess.TimeoutExpired:
                force = True
        if force or self.processus.poll() is None:
            force = True
            self.mesure.terminer_arbre()
            self.processus.kill()
            self.processus.wait(DELAI_ARRET)
        self._lecteur.join(DELAI_ARRET)
        fin = time.monotonic() + 5.0
        vivants = [pid for pid in self.mesure.arbre() if pid != self.processus.pid] if self.mesure.disponible else []
        while vivants and time.monotonic() < fin:     # le vrai interpréteur sort juste après le lanceur
            time.sleep(0.1)
            vivants = [pid for pid in self.mesure.arbre() if pid != self.processus.pid]
        return {"code": self.processus.returncode, "force": force, "arbre_vivant": vivants}


def lire_bilan(lignes: list[str]) -> dict[str, Any]:
    """Bilan écrit par le serveur à l'arrêt (pytheas.serveur.__main__._bilan)."""
    bilan: dict[str, Any] = {}
    for ligne in lignes:
        if resultat := MOTIF_BILAN_BOUCLE.search(ligne):
            pas, moyen, maximum, retard = resultat.groups()
            bilan.update(pas=int(pas), calcul_moyen_us=int(moyen), calcul_max_us=int(maximum),
                         retard_max_ms=float(retard))
        elif resultat := MOTIF_BILAN_RESEAU.search(ligne):
            valeurs = [None if valeur is None else int(valeur) for valeur in resultat.groups()]
            bilan.update(sessions=valeurs[0], refus=valeurs[1], ordres_acceptes=valeurs[2], erreurs=valeurs[3],
                         etats_publies=valeurs[4], datagrammes_etat=valeurs[5], envois_sautes=valeurs[6],
                         erreurs_udp=valeurs[7], publication_moyenne_us=valeurs[8], publication_max_us=valeurs[9])
    return bilan


def lire_journaux(lignes: list[str], dossier: Path | None) -> dict[str, Any]:
    """Ce que le serveur a journalisé des échanges : lignes de sa sortie par genre (avec un exemple), et genres de
    journal_ordres.jsonl du dossier de session."""
    sortie: dict[str, dict[str, Any]] = {}
    for nom, motif in JOURNAL_ECHANGES:
        trouvees = [ligne for ligne in lignes if motif.search(ligne)]
        sortie[nom] = {"lignes": len(trouvees), "exemple": trouvees[0][:200] if trouvees else ""}
    session: dict[str, Any] | None = None
    if dossier is not None:
        session = {"dossier": str(dossier), "genres": {}, "exemples": {}}
        chemin = dossier / "journal_ordres.jsonl"
        try:
            for ligne in chemin.read_text(encoding="utf-8").splitlines():
                try:
                    objet = json.loads(ligne)
                except ValueError:
                    continue
                genre = str(objet.get("genre", "?"))
                session["genres"][genre] = session["genres"].get(genre, 0) + 1
                session["exemples"].setdefault(genre, ligne[:200])
        except OSError as panne:
            session["erreur"] = str(panne)
    return {"sortie_serveur": sortie, "session": session}


# --- Fenêtres simulées --------------------------------------------------------------------------------------------
def flux_attendus(role: str, fenetre: str) -> tuple[str, ...]:
    """Flux UDP qu'une session doit recevoir (règle de PROTOCOLE_RESEAU.md § 7, `ServeurReseau.flux_session`)."""
    if role != "cabine":
        return ("etat",)
    roles = [nom for nom in fenetre.split(SEPARATEUR_FENETRES) if nom]
    if any(nom in FENETRES_VERITE for nom in roles):
        return ("etat",)
    flux: tuple[str, ...] = ("monde",) if any(nom in FENETRES_MONDE for nom in roles) else ()
    if any(nom != FENETRE_VUE3D for nom in roles):
        flux += ("instruments", "nmea")
    return flux


@dataclass
class Compteurs:
    """Ce qu'une fenêtre reçoit (pendant la mesure)."""

    udp: dict[str, list[int]] = field(default_factory=lambda: {nom: [0, 0] for nom in (*FLUX, "autre")})
    tcp_octets: int = 0
    tcp_messages: dict[str, int] = field(default_factory=dict)


class Fenetre:
    """Une session du protocole 1 : cabine (fenêtre de Phileas) ou poste instructeur."""

    def __init__(self, nom: str, role: str, fenetre: str, cabine: int, navire: str | None, poste: str,
                 numero: int) -> None:
        self.nom, self.role, self.fenetre, self.cabine = nom, role, fenetre, cabine
        self.navire_demande, self.poste, self.numero = navire, poste, numero
        self.navire = ""
        self.tcp: socket.socket | None = None
        self.udp: socket.socket | None = None
        self.tampon = b""
        self.jeton = ""
        self.port_udp = 0
        self.adresse = "127.0.0.1"
        self.bienvenue: dict[str, Any] = {}
        self.navires: dict[str, Any] = {}
        self.refus = ""
        self.ferme = False
        self.compteurs = Compteurs()
        self.presentation_octets = 0
        self.prochain_id = 1
        self.en_attente: dict[int, tuple[str, float]] = {}
        self.retards: list[float] = []

    @property
    def roles(self) -> list[str]:
        return [nom for nom in self.fenetre.split(SEPARATEUR_FENETRES) if nom]

    def ouvrir(self, adresse: str, port_tcp: int, cle: str | None = None) -> bool:
        self.adresse = adresse
        self.tcp = socket.create_connection((adresse, port_tcp), timeout=DELAI_TCP)
        self.tcp.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        bonjour: dict[str, Any] = {"type": "bonjour", "protocole": PROTOCOLE, "client": "mesure_charge",
                                   "version": pytheas.__version__, "role": self.role}
        if self.role == "instructeur":
            bonjour["cle"] = cle
        else:
            bonjour.update(navire=self.navire_demande, fenetre=self.fenetre, poste=self.poste, numero=self.numero)
        self.tcp.sendall(encoder_ligne(bonjour))
        self.bienvenue = self._ligne_bloquante()
        if self.bienvenue.get("type") != "bienvenue":
            self.refus = str(self.bienvenue.get("message", self.bienvenue))
            return False
        self.jeton = str(self.bienvenue["session"])
        self.port_udp = int(self.bienvenue["port_udp"])
        self.navire = str(self.bienvenue.get("navire_joue", ""))
        while True:                                   # zone, navires, salle (et ce qui s'intercale)
            message = self._ligne_bloquante()
            if message.get("type") == "navires":
                self.navires = {navire["nom"]: navire for navire in message.get("navires", [])}
            if message.get("type") == "salle":
                break
        self.udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.udp.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 1 << 20)
        self.udp.bind((adresse, 0))
        self.udp.setblocking(False)
        self.abonner()
        return True

    def _ligne_bloquante(self) -> dict[str, Any]:
        assert self.tcp is not None
        while b"\n" not in self.tampon:
            donnees = self.tcp.recv(65536)
            if not donnees:
                raise ConnectionError(f"{self.nom} : connexion fermée pendant la présentation")
            self.presentation_octets += len(donnees)
            self.tampon += donnees
        ligne, self.tampon = self.tampon.split(b"\n", 1)
        return decoder(ligne)

    def abonner(self) -> None:
        if self.udp is not None and not self.ferme:
            try:
                self.udp.sendto(encoder_datagramme({"type": "abonnement", "session": self.jeton}),
                                (self.adresse, self.port_udp))
            except OSError:
                pass

    def envoyer(self, message: dict[str, Any], genre: str | None = None) -> int | None:
        """Message TCP ; avec `genre`, un id est donné et la réponse attendue (latence)."""
        if self.tcp is None or self.ferme:
            return None
        identifiant = None
        if genre is not None:
            identifiant = self.prochain_id
            self.prochain_id += 1
            message = {**message, "id": identifiant}
            self.en_attente[identifiant] = (genre, time.perf_counter())
        try:
            self.tcp.sendall(encoder_ligne(message))
        except OSError:
            self.ferme = True
        return identifiant

    def fermer(self) -> None:
        if self.tcp is not None and not self.ferme:
            try:
                self.tcp.sendall(encoder_ligne({"type": "au_revoir"}))
            except OSError:
                pass
        self.ferme = True
        for prise in (self.tcp, self.udp):
            if prise is not None:
                try:
                    prise.close()
                except OSError:
                    pass


@dataclass
class Latences:
    """Latences (s) par genre ; résumé en ms."""

    valeurs: dict[str, list[float]] = field(default_factory=dict)

    def ajouter(self, genre: str, valeur: float) -> None:
        self.valeurs.setdefault(genre, []).append(valeur)

    def resume(self) -> dict[str, dict[str, float]]:
        return {genre: resumer_ms(valeurs) for genre, valeurs in sorted(self.valeurs.items())}


def resumer_ms(valeurs: list[float]) -> dict[str, float]:
    if not valeurs:
        return {"nombre": 0}
    ordonnees = sorted(valeurs)
    rang95 = min(len(ordonnees) - 1, math.ceil(0.95 * len(ordonnees)) - 1)
    return {"nombre": len(valeurs), "moyenne": statistics.fmean(valeurs) * 1e3,
            "mediane": statistics.median(valeurs) * 1e3, "p95": ordonnees[rang95] * 1e3, "max": ordonnees[-1] * 1e3}


class Exercice:
    """Fenêtres simulées, échanges entre elles par le serveur, compteurs."""

    def __init__(self, fenetres: list[Fenetre]) -> None:
        self.fenetres = fenetres
        self.selecteur = selectors.DefaultSelector()
        self.taches: list[tuple[float, int, Callable[[float], float | None]]] = []
        self._rang = 0
        self.mesure_active = False
        self.accuses = Latences()      # envoi → accusé (ordres, vue, signal, acquitter, feux)
        self.relais = Latences()       # envoi par une fenêtre → réception par une autre (vue, son, acquittements)
        self.envois: dict[str, int] = {}
        self.erreurs: dict[str, list[str]] = {}
        self._vues: dict[tuple[str, float], float] = {}
        self._sons: dict[str, float] = {}
        self._acquittements: dict[str, float] = {}
        for fenetre in fenetres:
            if fenetre.tcp is not None:
                self.selecteur.register(fenetre.tcp, selectors.EVENT_READ, (fenetre, "tcp"))
            if fenetre.udp is not None:
                self.selecteur.register(fenetre.udp, selectors.EVENT_READ, (fenetre, "udp"))

    # --- Planification ---------------------------------------------------------------------------------------
    def planifier(self, echeance: float, tache: Callable[[float], float | None]) -> None:
        """`tache(maintenant)` rend sa prochaine échéance (ou None : terminée)."""
        self._rang += 1
        heapq.heappush(self.taches, (echeance, self._rang, tache))

    def tourner(self, jusqu_a: float, echantillon: Callable[[float], None] | None = None) -> None:
        while True:
            maintenant = time.perf_counter()
            if maintenant >= jusqu_a:
                return
            while self.taches and self.taches[0][0] <= maintenant:
                _, _, tache = heapq.heappop(self.taches)
                suivante = tache(maintenant)
                if suivante is not None:
                    self.planifier(suivante, tache)
            attente = max(0.0, min(min(jusqu_a, self.taches[0][0] if self.taches else jusqu_a)
                                   - time.perf_counter(), 0.05))
            if not self.selecteur.get_map():      # serveur au repos : aucune socket (select de Windows : erreur)
                time.sleep(attente)
                continue
            for cle, _ in self.selecteur.select(attente):
                fenetre, genre = cle.data
                if genre == "udp":
                    self._lire_udp(fenetre)
                else:
                    self._lire_tcp(fenetre, cle.fileobj)

    # --- Réception -------------------------------------------------------------------------------------------
    def _lire_udp(self, fenetre: Fenetre) -> None:
        assert fenetre.udp is not None
        while True:
            try:
                donnees = fenetre.udp.recv(65536)
            except (BlockingIOError, InterruptedError):
                return
            except OSError:
                return
            if donnees.startswith(EN_TETE_NMEA):
                flux = "nmea"
            else:
                resultat = MOTIF_TYPE.match(donnees)
                flux = resultat.group(1).decode("ascii") if resultat else "autre"
                if flux not in FLUX:
                    flux = "autre"
                if flux == "etat" and self.mesure_active:
                    try:
                        retard = json.loads(donnees).get("retard")
                        if isinstance(retard, (int, float)):
                            fenetre.retards.append(float(retard))
                    except ValueError:
                        pass
            if self.mesure_active:
                compte = fenetre.compteurs.udp[flux]
                compte[0] += 1
                compte[1] += len(donnees)

    def _lire_tcp(self, fenetre: Fenetre, prise: Any) -> None:
        try:
            donnees = prise.recv(65536)
        except (BlockingIOError, InterruptedError, socket.timeout):
            return
        except OSError:
            donnees = b""
        if not donnees:
            fenetre.ferme = True
            try:
                self.selecteur.unregister(prise)
            except (KeyError, ValueError):
                pass
            return
        if self.mesure_active:
            fenetre.compteurs.tcp_octets += len(donnees)
        fenetre.tampon += donnees
        maintenant = time.perf_counter()
        while b"\n" in fenetre.tampon:
            ligne, fenetre.tampon = fenetre.tampon.split(b"\n", 1)
            try:
                message = decoder(ligne)
            except Exception:
                message = {"type": "illisible"}
            self._traiter(fenetre, message, maintenant)

    def _traiter(self, fenetre: Fenetre, message: dict[str, Any], maintenant: float) -> None:
        genre = str(message.get("type", "?"))
        if self.mesure_active:
            fenetre.compteurs.tcp_messages[genre] = fenetre.compteurs.tcp_messages.get(genre, 0) + 1
        identifiant = message.get("id")
        if genre in ("accuse", "erreur") and identifiant in fenetre.en_attente:
            envoi, debut = fenetre.en_attente.pop(identifiant)
            if self.mesure_active:
                if genre == "accuse":
                    self.accuses.ajouter(envoi, maintenant - debut)
                else:
                    textes = self.erreurs.setdefault(envoi, [])
                    textes.append(str(message.get("message", ""))[:200])
        elif genre == "navires":
            fenetre.navires = {navire["nom"]: navire for navire in message.get("navires", [])}
        elif not self.mesure_active:
            return
        elif genre == "vue" and identifiant is None:
            cle = (str(message.get("navire")), round(float(message.get("azimut") or 0.0), 6))
            if cle in self._vues:
                self.relais.ajouter("vue", maintenant - self._vues[cle])
        elif genre == "son" and message.get("navire") in self._sons:
            self.relais.ajouter("son", maintenant - self._sons[str(message["navire"])])
        elif genre == "etat_acquittements" and message.get("navire") in self._acquittements:
            self.relais.ajouter("acquittements", maintenant - self._acquittements[str(message["navire"])])

    # --- Échanges ----------------------------------------------------------------------------------------------
    def _compter_envoi(self, genre: str) -> None:
        if self.mesure_active:
            self.envois[genre] = self.envois.get(genre, 0) + 1

    def demarrer_echanges(self, debut: float) -> None:
        """Échanges de chaque cabine (décalés d'une cabine à l'autre)."""
        self.planifier(debut, self._abonner)
        for fenetre in self.fenetres:
            if fenetre.role != "cabine" or not fenetre.navire:
                continue
            decalage = 0.137 * fenetre.cabine + 0.011 * fenetre.numero
            roles = fenetre.roles
            if "conning" in roles:
                # Le serveur refuse les ordres d'un groupe que la fenêtre ne tient pas (§ 11.12).
                fenetre.envoyer({"type": "commande", "navire": fenetre.navire, "groupe": GROUPE_SAFRANS}, "commande")
                self.planifier(debut + decalage, self._ordres(fenetre, debut))
                self.planifier(debut + decalage + 0.5, self._vue_conning(fenetre))
                self.planifier(debut + decalage + 1.0, self._signal(fenetre))
            if FENETRE_VUE3D in roles:
                self.planifier(debut + decalage + 0.3 * fenetre.numero, self._geste_vue3d(fenetre))
            if "sondeur" in roles:
                self.planifier(debut + decalage + 2.0, self._acquitter(fenetre))
            if "feux" in roles and FEU_ESSAI in self._noms_feux(fenetre):
                self.planifier(debut + decalage + 3.0, self._feux(fenetre))

    def _abonner(self, maintenant: float) -> float:
        for fenetre in self.fenetres:
            fenetre.abonner()
        return maintenant + PERIODE_ABONNEMENT

    @staticmethod
    def _noms_feux(fenetre: Fenetre) -> set[str]:
        feux = fenetre.navires.get(fenetre.navire, {}).get("feux") or []
        return {str(feu.get("nom")) for feu in feux if isinstance(feu, dict)}

    def _ordres(self, fenetre: Fenetre, origine: float) -> Callable[[float], float]:
        commandes = set(fenetre.navires.get(fenetre.navire, {}).get("commandes") or ["barre"])
        cle = "barre" if "barre" in commandes else next((nom for nom in sorted(commandes)
                                                          if nom.startswith("barre")), "barre")

        def tache(maintenant: float) -> float:
            barre = AMPLITUDE_BARRE * math.sin(2.0 * math.pi * (maintenant - origine) / PERIODE_BARRE)
            fenetre.envoyer({"type": "ordres", "navire": fenetre.navire, "ordres": {cle: barre}}, "ordres")
            self._compter_envoi("ordres")
            return maintenant + PERIODE_ORDRES
        return tache

    def _envoyer_vue(self, fenetre: Fenetre, azimut: float, maintenant: float) -> None:
        azimut = round(azimut % (2.0 * math.pi), 6)
        self._vues[(fenetre.navire, azimut)] = maintenant
        fenetre.envoyer({"type": "vue", "navire": fenetre.navire, "poste": "timonerie", "azimut": azimut,
                         "site": 0.0}, "vue")
        self._compter_envoi("vue")

    def _vue_conning(self, fenetre: Fenetre) -> Callable[[float], float]:
        def tache(maintenant: float) -> float:
            self._envoyer_vue(fenetre, 0.1 + 0.37 * (maintenant % 17.0), maintenant)
            return maintenant + PERIODE_VUE_CONNING
        return tache

    def _geste_vue3d(self, fenetre: Fenetre) -> Callable[[float], float]:
        etat = {"debut": None}

        def tache(maintenant: float) -> float:
            if etat["debut"] is None:
                etat["debut"] = maintenant
            self._envoyer_vue(fenetre, 1.0 + 0.05 * fenetre.numero + 0.21 * (maintenant % 23.0), maintenant)
            if maintenant - etat["debut"] + PERIODE_VUE3D < DUREE_GESTE_VUE3D:
                return maintenant + PERIODE_VUE3D
            etat["debut"] = None
            return maintenant + PERIODE_GESTE_VUE3D - DUREE_GESTE_VUE3D + PERIODE_VUE3D
        return tache

    def _signal(self, fenetre: Fenetre) -> Callable[[float], float]:
        def tache(maintenant: float) -> float:
            self._sons[fenetre.navire] = maintenant
            fenetre.envoyer({"type": "signal", "navire": fenetre.navire, "action": "motif", "motif": [1.0]},
                            "signal")
            self._compter_envoi("signal")
            return maintenant + PERIODE_SIGNAL
        return tache

    def _acquitter(self, fenetre: Fenetre) -> Callable[[float], float]:
        def tache(maintenant: float) -> float:
            self._acquittements[fenetre.navire] = maintenant
            fenetre.envoyer({"type": "acquitter", "navire": fenetre.navire, "alarme": ALARME_SONDEUR}, "acquitter")
            self._compter_envoi("acquitter")
            return maintenant + PERIODE_ACQUITTEMENT
        return tache

    def _feux(self, fenetre: Fenetre) -> Callable[[float], float]:
        etat = {"allume": 0}

        def tache(maintenant: float) -> float:
            etat["allume"] = 1 - etat["allume"]
            fenetre.envoyer({"type": "feux", "navire": fenetre.navire, "feux": {FEU_ESSAI: etat["allume"]}}, "feux")
            self._compter_envoi("feux")
            return maintenant + PERIODE_FEUX
        return tache


# --- Mesure -------------------------------------------------------------------------------------------------------
@dataclass
class Configuration:
    cabines: int = 2
    fenetres: int = 5
    duree: float = 30.0
    echauffement: float = 3.0
    navires: int | None = None          # None : max(2, cabines)
    scenario: str | None = None         # None : scénario temporaire
    port_tcp: int = 0
    port_udp: int = 0
    instructeur: bool = True
    journaux: bool = True
    sortie_nmea: bool = False


def roles_cabine(fenetres: int) -> list[str]:
    return [ROLES_FENETRES[rang % len(ROLES_FENETRES)] if rang < len(ROLES_FENETRES) else FENETRE_VUE3D
            for rang in range(fenetres)]


def mesurer(config: Configuration, journal: Callable[[str], None] | None = None) -> dict[str, Any]:
    """Une mesure complète (serveur lancé puis arrêté) ; rend le résultat (dictionnaire sérialisable en JSON)."""
    dire = journal or (lambda texte: None)
    dossier = Path(tempfile.mkdtemp(prefix="pytheas_mesure_charge_"))
    resultat: dict[str, Any] = {"configuration": {**config.__dict__}, "pc": description_pc(), "complete": True,
                                "anomalies": []}
    serveur: ServeurMesure | None = None
    fenetres: list[Fenetre] = []
    try:
        navires = config.navires if config.navires is not None else max(2, config.cabines)
        if config.scenario is None:
            if navires < max(2, config.cabines):
                raise ValueError(f"{navires} navire(s) pour {config.cabines} cabine(s) : au moins 2, et un par cabine")
            scenario: Path | str = ecrire_scenario(dossier, navires)
        else:
            scenario = config.scenario
        resultat["configuration"]["navires"] = navires if config.scenario is None else None
        enregistrements = dossier / "enregistrements" if config.journaux else None
        dire(f"serveur : {scenario}")
        serveur = ServeurMesure(scenario, config.port_tcp, config.port_udp, dossier / "cle.txt", enregistrements,
                                config.sortie_nmea)
        if not serveur.attendre_pret():
            resultat["complete"] = False
            resultat["anomalies"].append("serveur non prêt : " + " | ".join(serveur.lignes[-5:]))
            return resultat
        resultat["serveur_ports"] = {"tcp": serveur.port_tcp, "udp": serveur.port_udp}

        # Fenêtres : poste instructeur, puis chaque cabine (navire attribué : « Cabine k » → k-ième navire).
        if config.instructeur and config.cabines > 0:
            instructeur = Fenetre("instructeur", "instructeur", "", 0, None, "instructeur", 1)
            if instructeur.ouvrir("127.0.0.1", serveur.port_tcp, serveur.lire_cle()):
                fenetres.append(instructeur)
            else:
                resultat["anomalies"].append(f"poste instructeur refusé : {instructeur.refus}")
        attribues: list[str] = []
        for cabine in range(1, config.cabines + 1):
            numeros: dict[str, int] = {}
            for rang, role_fenetre in enumerate(roles_cabine(config.fenetres), start=1):
                poste = f"cabine{cabine}-{'vue' if role_fenetre == FENETRE_VUE3D else 'instruments'}"
                numeros[poste] = numeros.get(poste, 0) + 1
                navire = (f"navire{cabine}" if config.scenario is None
                          else (attribues[cabine - 1] if len(attribues) >= cabine else None))
                fenetre = Fenetre(f"c{cabine}f{rang}", "cabine", role_fenetre, cabine, navire, poste, numeros[poste])
                if not fenetre.ouvrir("127.0.0.1", serveur.port_tcp):
                    resultat["complete"] = False
                    resultat["anomalies"].append(f"{fenetre.nom} ({role_fenetre}) refusée : {fenetre.refus}")
                    continue
                fenetres.append(fenetre)
                if config.scenario is not None and rang == 1 and cabine > len(attribues):
                    attribues.append(fenetre.navire)
        dire(f"{len(fenetres)} session(s) ouvertes ; échauffement {config.echauffement:g} s")

        exercice = Exercice(fenetres)
        debut = time.perf_counter()
        exercice.demarrer_echanges(debut)
        exercice.tourner(debut + config.echauffement)

        # Mesure.
        echantillons: list[tuple[float, float | None, int | None]] = []
        processeur, memoire = serveur.mesure.echantillon()
        threads_debut = serveur.mesure.threads()
        debut_mesure = time.perf_counter()
        echantillons.append((debut_mesure, processeur, memoire))
        exercice.mesure_active = True
        fin = debut_mesure + config.duree
        prochain = debut_mesure + ECHANTILLON
        dire(f"mesure pendant {config.duree:g} s")
        while prochain <= fin + 1e-9:
            exercice.tourner(prochain)
            processeur, memoire = serveur.mesure.echantillon()
            echantillons.append((time.perf_counter(), processeur, memoire))
            prochain += ECHANTILLON
        exercice.tourner(fin)
        threads_fin = serveur.mesure.threads()
        exercice.mesure_active = False
        duree = time.perf_counter() - debut_mesure
        if exercice.taches or fenetres:     # dernières réponses (accusés en vol)
            exercice.tourner(time.perf_counter() + 0.3)

        resultat["serveur"] = _resultat_processeur(echantillons)
        resultat["serveur"]["threads_pct"] = {
            nom: 100.0 * (threads_fin[nom] - threads_debut.get(nom, 0.0)) / duree
            for nom in sorted(threads_fin)}
        resultat["trafic"] = _resultat_trafic(fenetres, duree)
        resultat["fenetres"] = [_resultat_fenetre(fenetre, duree) for fenetre in fenetres]
        resultat["echanges"] = {"envois": dict(sorted(exercice.envois.items())),
                                "accuses": exercice.accuses.resume(), "relais": exercice.relais.resume(),
                                "erreurs": {genre: {"nombre": len(textes), "exemple": textes[0]}
                                            for genre, textes in exercice.erreurs.items()}}
        retards = [valeur for fenetre in fenetres for valeur in fenetre.retards]
        resultat["retard_publie"] = ({"nombre": len(retards), "moyenne_ms": statistics.fmean(retards) * 1e3,
                                      "max_ms": max(retards) * 1e3} if retards else None)
        resultat["duree_mesuree"] = duree
        for fenetre in fenetres:
            if fenetre.ferme:
                resultat["complete"] = False
                resultat["anomalies"].append(f"{fenetre.nom} : connexion fermée par le serveur pendant la mesure")
    finally:
        for fenetre in fenetres:
            fenetre.fermer()
        if serveur is not None:
            time.sleep(0.2)
            arret = serveur.arreter()
            resultat["arret"] = arret
            resultat["bilan"] = lire_bilan(serveur.lignes)
            resultat["journaux"] = lire_journaux(serveur.lignes, serveur.dossier_session)
            resultat["sortie_serveur_fin"] = serveur.lignes[-6:]
            if arret["arbre_vivant"]:
                resultat["complete"] = False
                resultat["anomalies"].append(f"processus du serveur encore vivants : {arret['arbre_vivant']}")
        shutil.rmtree(dossier, ignore_errors=True)
    return resultat


def _resultat_processeur(echantillons: list[tuple[float, float | None, int | None]]) -> dict[str, Any]:
    if len(echantillons) < 2 or echantillons[0][1] is None:
        return {"processeur_moyen_pct": None, "processeur_pointe_pct": None, "memoire_mo": None,
                "memoire_pointe_mo": None, "methode": "indisponible sur ce système"}
    taux = [100.0 * (b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(echantillons, echantillons[1:])
            if b[1] is not None and a[1] is not None and b[0] > a[0]]
    total = 100.0 * (echantillons[-1][1] - echantillons[0][1]) / (echantillons[-1][0] - echantillons[0][0])
    memoires = [m for _, _, m in echantillons if m]
    return {"processeur_moyen_pct": total, "processeur_pointe_pct": max(taux) if taux else None,
            "processeur_par_seconde_pct": taux,
            "memoire_mo": memoires[-1] / 2**20 if memoires else None,
            "memoire_pointe_mo": max(memoires) / 2**20 if memoires else None,
            "methode": "GetProcessTimes (arbre de processus)" if WINDOWS else "/proc (arbre de processus)"}


def _resultat_trafic(fenetres: list[Fenetre], duree: float) -> dict[str, Any]:
    udp = {flux: {"octets_s": 0.0, "datagrammes_s": 0.0} for flux in (*FLUX, "autre")}
    tcp_octets, tcp_messages = 0, 0
    for fenetre in fenetres:
        for flux, (nombre, octets) in fenetre.compteurs.udp.items():
            udp[flux]["octets_s"] += octets / duree
            udp[flux]["datagrammes_s"] += nombre / duree
        tcp_octets += fenetre.compteurs.tcp_octets
        tcp_messages += sum(fenetre.compteurs.tcp_messages.values())
    total_udp = sum(valeur["octets_s"] for valeur in udp.values())
    return {"udp": udp, "udp_octets_s": total_udp,
            "udp_datagrammes_s": sum(valeur["datagrammes_s"] for valeur in udp.values()),
            "tcp_octets_s": tcp_octets / duree, "tcp_messages_s": tcp_messages / duree,
            "total_octets_s": total_udp + tcp_octets / duree}


def _resultat_fenetre(fenetre: Fenetre, duree: float) -> dict[str, Any]:
    attendus = flux_attendus(fenetre.role, fenetre.fenetre)
    recus = {flux: {"datagrammes_s": nombre / duree, "octets_s": octets / duree}
             for flux, (nombre, octets) in fenetre.compteurs.udp.items() if nombre}
    return {"nom": fenetre.nom, "role": fenetre.role, "fenetre": fenetre.fenetre, "cabine": fenetre.cabine,
            "navire": fenetre.navire, "poste": fenetre.poste, "numero": fenetre.numero,
            "fenetre_id": fenetre.bienvenue.get("fenetre_id", ""), "flux_attendus": list(attendus),
            "flux_recus": recus, "conforme": set(recus) == set(attendus),
            "tcp_octets_s": fenetre.compteurs.tcp_octets / duree,
            "tcp_messages": dict(sorted(fenetre.compteurs.tcp_messages.items())),
            "presentation_octets": fenetre.presentation_octets, "fermee": fenetre.ferme}


# --- Sorties -------------------------------------------------------------------------------------------------------
def _nombre(valeur: Any, decimales: int = 1) -> str:
    if valeur is None:
        return "—"
    return f"{valeur:,.{decimales}f}".replace(",", " ").replace(".", ",")


def _nom_config(resultat: dict[str, Any]) -> str:
    config = resultat["configuration"]
    return "repos" if config["cabines"] == 0 else f"{config['cabines']}×{config['fenetres']}"


def texte_resultat(resultat: dict[str, Any]) -> str:
    config, pc = resultat["configuration"], resultat["pc"]
    lignes = [f"Mesure de charge : {_nom_config(resultat)} ({config['cabines']} cabine(s) × {config['fenetres']} "
              f"fenêtre(s)), {config.get('navires') or '?'} navire(s), {config['duree']:g} s"
              f"{' + poste instructeur' if config['instructeur'] and config['cabines'] else ''}"
              f"{'' if config['journaux'] else ', sans journaux'}",
              f"PC : {pc['processeur']}, {pc['processeurs_logiques']} processeurs logiques ; {pc['systeme']} ; "
              f"Python {pc['python']} ; Pytheas {pc['pytheas']}"]
    if "serveur" in resultat:
        s = resultat["serveur"]
        lignes.append(f"Serveur : processeur {_nombre(s['processeur_moyen_pct'])} % d'un cœur en moyenne, pointe "
                      f"{_nombre(s['processeur_pointe_pct'])} % (fenêtres de {ECHANTILLON:g} s) ; mémoire "
                      f"{_nombre(s['memoire_mo'], 0)} Mo (pointe {_nombre(s['memoire_pointe_mo'], 0)} Mo)")
        if s.get("threads_pct"):
            lignes.append("  par thread : " + " ; ".join(f"{nom} {_nombre(valeur)} %"
                                                         for nom, valeur in s["threads_pct"].items()))
    bilan = resultat.get("bilan") or {}
    if bilan:
        lignes.append(f"Boucle physique (toute la durée du serveur) : calcul du pas {bilan.get('calcul_moyen_us')} µs en "
                      f"moyenne, {bilan.get('calcul_max_us')} µs au plus ; retard max {bilan.get('retard_max_ms')} ms ; "
                      f"publication {bilan.get('publication_moyenne_us')} µs en moyenne "
                      f"({bilan.get('publication_max_us')} µs au plus), {bilan.get('envois_sautes')} envois sautés")
    retard = resultat.get("retard_publie")
    if retard:
        lignes.append(f"Retard publié (état reçu par le poste instructeur) : {_nombre(retard['moyenne_ms'], 2)} ms en "
                      f"moyenne, {_nombre(retard['max_ms'], 2)} ms au plus")
    trafic = resultat.get("trafic")
    if trafic:
        lignes.append("Émis par le serveur (reçu par les fenêtres) :")
        for flux in (*FLUX, "autre"):
            valeur = trafic["udp"][flux]
            if valeur["datagrammes_s"]:
                lignes.append(f"  UDP {flux:<12} {_nombre(valeur['octets_s'], 0):>12} o/s "
                              f"{_nombre(valeur['datagrammes_s']):>8} datagrammes/s")
        lignes.append(f"  TCP {'':<12} {_nombre(trafic['tcp_octets_s'], 0):>12} o/s "
                      f"{_nombre(trafic['tcp_messages_s']):>8} messages/s")
        lignes.append(f"  total {'':<10} {_nombre(trafic['total_octets_s'], 0):>12} o/s "
                      f"({_nombre(trafic['total_octets_s'] * 8 / 1e6, 2)} Mbit/s) ; "
                      f"{_nombre(trafic['udp_datagrammes_s'])} datagrammes/s")
    echanges = resultat.get("echanges")
    if echanges:
        envois = ", ".join(f"{genre} {nombre}" for genre, nombre in echanges["envois"].items())
        lignes.append(f"Échanges envoyés par les fenêtres : {envois or 'aucun'}")
        for titre, cle in (("Accusés (aller-retour)", "accuses"), ("Relais entre fenêtres", "relais")):
            for genre, valeur in echanges[cle].items():
                if valeur.get("nombre"):
                    lignes.append(f"  {titre}, {genre} : {valeur['nombre']} ; {_nombre(valeur['moyenne'], 2)} ms en "
                                  f"moyenne, médiane {_nombre(valeur['mediane'], 2)}, 95 % sous "
                                  f"{_nombre(valeur['p95'], 2)}, max {_nombre(valeur['max'], 2)} ms")
        for genre, valeur in echanges["erreurs"].items():
            lignes.append(f"  Erreurs, {genre} : {valeur['nombre']} (« {valeur['exemple']} »)")
    if resultat.get("fenetres"):
        lignes.append("Par fenêtre (reçu par seconde) :")
        for fenetre in resultat["fenetres"]:
            recus = " ; ".join(f"{flux} {_nombre(valeur['datagrammes_s'])} dgr {_nombre(valeur['octets_s'], 0)} o"
                               for flux, valeur in fenetre["flux_recus"].items())
            lignes.append(f"  {fenetre['nom']:<11} {fenetre['fenetre'] or fenetre['role']:<16} "
                          f"{fenetre['navire'] or '—':<9} {recus or 'rien'} ; TCP "
                          f"{_nombre(fenetre['tcp_octets_s'], 0)} o{'' if fenetre['conforme'] else ' (FLUX NON CONFORMES)'}")
    journaux = resultat.get("journaux")
    if journaux:
        sortie = ", ".join(f"{nom} {valeur['lignes']}" for nom, valeur in journaux["sortie_serveur"].items())
        lignes.append(f"Journal du serveur (lignes) : {sortie}")
        session = journaux.get("session")
        if session:
            genres = ", ".join(f"{genre} {nombre}" for genre, nombre in sorted(session["genres"].items()))
            lignes.append(f"journal_ordres.jsonl de la session : {genres or 'vide'}"
                          f"{' (' + session['erreur'] + ')' if session.get('erreur') else ''}")
    arret = resultat.get("arret")
    if arret:
        lignes.append(f"Arrêt du serveur : code {arret['code']}{', forcé' if arret['force'] else ''}"
                      f"{', processus encore vivants : ' + str(arret['arbre_vivant']) if arret['arbre_vivant'] else ''}")
    for anomalie in resultat.get("anomalies", []):
        lignes.append(f"ANOMALIE : {anomalie}")
    return "\n".join(lignes)


def texte_serie(resultats: list[dict[str, Any]]) -> str:
    """Tableau d'une série de mesures."""
    entete = ("| Config. | Sessions | Proc. moy. % | Pointe % | Thread physique % | Thread principal (réseau) % | Mémoire Mo | UDP etat o/s | UDP monde o/s | "
              "UDP instr. o/s | UDP NMEA o/s | TCP o/s | Total o/s | Datagr./s | Ordres : latence moy./max ms | "
              "Relais vue moy./max ms | Retard max ms |")
    lignes = [entete, "|" + "|".join("---" for _ in range(entete.count("|") - 1)) + "|"]
    for resultat in resultats:
        s = resultat.get("serveur") or {}
        trafic = resultat.get("trafic") or {"udp": {flux: {} for flux in FLUX}}
        ordres = (resultat.get("echanges") or {}).get("accuses", {}).get("ordres", {})
        vue = (resultat.get("echanges") or {}).get("relais", {}).get("vue", {})
        bilan = resultat.get("bilan") or {}
        cellules = [_nom_config(resultat), str(len(resultat.get("fenetres") or [])),
                    _nombre(s.get("processeur_moyen_pct")), _nombre(s.get("processeur_pointe_pct")),
                    _nombre((s.get("threads_pct") or {}).get("boucle-physique")),
                    _nombre((s.get("threads_pct") or {}).get("principal")), _nombre(s.get("memoire_mo"), 0)]
        cellules += [_nombre(trafic["udp"][flux].get("octets_s"), 0) for flux in FLUX]
        cellules += [_nombre(trafic.get("tcp_octets_s"), 0), _nombre(trafic.get("total_octets_s"), 0),
                     _nombre(trafic.get("udp_datagrammes_s"))]
        cellules.append(f"{_nombre(ordres.get('moyenne'), 2)} / {_nombre(ordres.get('max'), 2)}"
                        if ordres.get("nombre") else "—")
        cellules.append(f"{_nombre(vue.get('moyenne'), 2)} / {_nombre(vue.get('max'), 2)}"
                        if vue.get("nombre") else "—")
        cellules.append(_nombre(bilan.get("retard_max_ms")))
        lignes.append("| " + " | ".join(cellules) + " |")
    return "\n".join(lignes)


# --- Point d'entrée -----------------------------------------------------------------------------------------------
def _arguments(argv: list[str] | None) -> argparse.Namespace:
    analyseur = argparse.ArgumentParser(prog="python -m pytheas.outils.mesure_charge",
                                        description="Mesure de la charge réseau et processeur du serveur Pytheas.")
    analyseur.add_argument("--cabines", type=int, default=2, help="nombre de cabines (0 : serveur au repos ; défaut 2)")
    analyseur.add_argument("--fenetres", type=int, default=5, help="fenêtres par cabine (défaut 5)")
    analyseur.add_argument("--duree", type=float, default=30.0, help="durée de la mesure, s (défaut 30)")
    analyseur.add_argument("--echauffement", type=float, default=3.0,
                           help="s d'échanges avant la mesure, non comptées (défaut 3)")
    analyseur.add_argument("--navires", type=int,
                           help="navires du scénario temporaire (défaut : max(2, cabines) ; --serie : "
                                f"{NAVIRES_SERIE})")
    analyseur.add_argument("--scenario", help="scénario à servir (nom ou chemin) au lieu du scénario temporaire")
    analyseur.add_argument("--port-tcp", type=int, default=0, help="port TCP du serveur (0 : libre, défaut)")
    analyseur.add_argument("--port-udp", type=int, default=0, help="port UDP du serveur (0 : libre, défaut)")
    analyseur.add_argument("--sans-instructeur", action="store_true", help="sans session du poste instructeur")
    analyseur.add_argument("--sans-journaux", action="store_true", help="serveur sans journaux de session")
    analyseur.add_argument("--sortie-nmea", action="store_true",
                           help="garde la sortie NMEA des cabines ([nmea] de config_locale.toml)")
    analyseur.add_argument("--serie", action="store_true",
                           help="série repos, 1×1, 1×5, 2×5, 4×5 (même scénario), puis tableau")
    analyseur.add_argument("--json", nargs="?", const="-", metavar="FICHIER",
                           help="résultat en JSON : sur la sortie standard, ou dans FICHIER")
    return analyseur.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
    args = _arguments(argv)
    if args.cabines < 0 or args.fenetres < 0 or not args.duree >= 1.0 or args.echauffement < 0.0:
        print("cabines et fenêtres positives ou nulles, durée d'au moins 1 s attendues", file=sys.stderr)
        return 2
    if args.cabines and not args.fenetres:
        print("--fenetres : au moins 1 fenêtre par cabine", file=sys.stderr)
        return 2
    vers_json = args.json == "-"
    journal = (lambda texte: print(f"… {texte}", file=sys.stderr)) if vers_json else (lambda texte: print(f"… {texte}"))
    configurations = (SERIE if args.serie else ((args.cabines, args.fenetres),))
    resultats = []
    for cabines, fenetres in configurations:
        navires = args.navires if args.navires is not None else (NAVIRES_SERIE if args.serie else None)
        config = Configuration(cabines=cabines, fenetres=fenetres, duree=args.duree, echauffement=args.echauffement,
                               navires=navires, scenario=args.scenario, port_tcp=args.port_tcp,
                               port_udp=args.port_udp, instructeur=not args.sans_instructeur,
                               journaux=not args.sans_journaux, sortie_nmea=args.sortie_nmea)
        journal(f"configuration {cabines}×{fenetres}")
        try:
            resultat = mesurer(config, journal)
        except (ValueError, OSError) as panne:
            print(f"mesure impossible : {panne}", file=sys.stderr)
            return 2
        resultats.append(resultat)
        if not vers_json:
            print(texte_resultat(resultat))
            print()
    if args.serie and not vers_json:
        print(texte_serie(resultats))
    if args.json:
        donnees = json.dumps(resultats if args.serie else resultats[0], ensure_ascii=False, indent=1)
        if vers_json:
            print(donnees)
        else:
            Path(args.json).write_text(donnees + "\n", encoding="utf-8", newline="\n")
    return 0 if all(resultat.get("complete") for resultat in resultats) else 1


if __name__ == "__main__":
    sys.exit(main())

# ETDEL © 2026 — réglages du système propres à un processus : retrait du bridage d'exécution de Windows (EcoQoS)
"""Réglages du système d'exploitation propres à un processus de Pytheas (bibliothèque standard, sans affichage).

Bridage d'exécution de Windows (EcoQoS, « power throttling »)
-------------------------------------------------------------
Windows 10 (depuis la version 1709) et 11 classent d'eux-mêmes un processus d'arrière-plan, sans fenêtre au premier
plan, en exécution économe : cœurs lents et fréquence réduite (bit EXECUTION_SPEED) et, sous Windows 11, demandes de
résolution de minuterie ignorées (bit IGNORE_TIMER_RESOLUTION). Un processus reprend la main sur un mécanisme en
levant son bit dans ControlMask avec un StateMask nul (SetProcessInformation, classe ProcessPowerThrottling) : il
n'est plus bridé, quoi que décide le système. Le réglage est propre au processus : un sous-processus ne l'hérite pas.

- Serveur (`pytheas.serveur.__main__`, au démarrage) : BRIDAGE_SERVEUR, vitesse et minuterie.
- Ouvrier de la prédiction (`pytheas.serveur.predicteur`, dans son initialiseur) : BRIDAGE_VITESSE au moins ;
  bridé, un calcul de 600 s y passait de 128 à 350 ms environ à ×1 (revue 0.4.0).

Un Windows qui ne connaît pas un bit refuse tout le réglage (ERROR_INVALID_PARAMETER) : `soustraire_au_bridage`
réessaie alors avec BRIDAGE_VITESSE seul, puis renonce sans autre effet (Windows antérieur à 10 version 1709).

Mesures (serveur, PC de développement) : voir `soustraire_au_bridage`.
"""

from __future__ import annotations

import ctypes
import sys
from typing import Any

# PROCESS_INFORMATION_CLASS et PROCESS_POWER_THROTTLING_STATE de Windows (processthreadsapi.h).
CLASSE_BRIDAGE = 4              # ProcessPowerThrottling
VERSION_BRIDAGE = 1             # PROCESS_POWER_THROTTLING_CURRENT_VERSION
BRIDAGE_VITESSE = 0x1           # PROCESS_POWER_THROTTLING_EXECUTION_SPEED
BRIDAGE_MINUTERIE = 0x4         # PROCESS_POWER_THROTTLING_IGNORE_TIMER_RESOLUTION (Windows 11)
BRIDAGE_SERVEUR = BRIDAGE_VITESSE | BRIDAGE_MINUTERIE
_LECTURE_LIMITEE = 0x1000       # PROCESS_QUERY_LIMITED_INFORMATION


class _EtatBridage(ctypes.Structure):
    """PROCESS_POWER_THROTTLING_STATE."""

    _fields_ = [("Version", ctypes.c_ulong), ("ControlMask", ctypes.c_ulong), ("StateMask", ctypes.c_ulong)]


def _noyau_windows() -> Any:
    """kernel32 avec les signatures utiles ; None hors de Windows ou s'il n'a pas ces fonctions."""
    if sys.platform != "win32":
        return None
    try:
        noyau = ctypes.WinDLL("kernel32", use_last_error=True)
        for nom in ("GetProcessInformation", "SetProcessInformation"):
            fonction = getattr(noyau, nom)
            fonction.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_ulong]
            fonction.restype = ctypes.c_int
        noyau.GetCurrentProcess.restype = ctypes.c_void_p
        noyau.OpenProcess.argtypes = [ctypes.c_ulong, ctypes.c_int, ctypes.c_ulong]
        noyau.OpenProcess.restype = ctypes.c_void_p
        noyau.CloseHandle.argtypes = [ctypes.c_void_p]
        noyau.CloseHandle.restype = ctypes.c_int
    except (OSError, AttributeError):
        return None
    return noyau


def soustraire_au_bridage(controle: int = BRIDAGE_VITESSE) -> int:
    """Sous Windows, retire le processus courant du bridage d'exécution pour les mécanismes de `controle`
    (BRIDAGE_VITESSE, BRIDAGE_MINUTERIE, ou les deux) ; rend le ControlMask appliqué, 0 si rien ne l'a été
    (hors de Windows, ou Windows qui refuse même BRIDAGE_VITESSE seul), sans autre effet.

    Mesures du serveur (0.4.0 ; PC de développement : i7-14700K, Windows 11, secteur, mode d'alimentation
    « meilleures performances » ; serveur lancé sans fenêtre, KVLCC2 en route établie à 10 nœuds (`essai_libre` d'avant
    la 0.4.0), prédiction de 600 s en service, aucun client ; 10 s d'horloge, 3 essais par cas, plus petite et plus
    grande des 3 valeurs ; le retard maximal varie d'une séance à l'autre : pointes de réveil jusqu'à environ 13 ms
    observées à ×1 lors de la vérification).
    Coût d'un pas physique (`Monde.avancer`) moyen et maximal ; retard maximal de la boucle (statistiques du serveur,
    un pas à ×20 : 20 ms de simulation, 1 ms d'horloge) ; régularité : fin d'un pas après son échéance d'horloge
    (99e centile) et écart-type de l'intervalle entre deux pas (nominal : 20 ms à ×1, 1 ms à ×20).

        cas (ControlMask, StateMask)    acc.  pas moyen    pas max        retard max   échéance p99   écart σ
        laissé au système (0, 0)        ×1    705–957 µs   1,3–2,4 ms     1,9–2,8 ms   2,5–3,9 ms     0,32–0,55 ms
        BRIDAGE_SERVEUR retiré (5, 0)   ×1    662–873 µs   1,2–2,2 ms     1,9–3,7 ms   2,6–3,5 ms     0,35–0,55 ms
        bridage imposé (5, 5), repère   ×1    181–680 µs   0,4–1,7 ms     1,9–4,3 ms   1,2–3,0 ms     0,26–0,46 ms
        laissé au système (0, 0)        ×20   163–170 µs   0,73–0,85 ms   1 pas        1,31–1,36 ms   0,29 ms
        BRIDAGE_SERVEUR retiré (5, 0)   ×20   168–172 µs   0,78–1,16 ms   1 pas        1,35–1,37 ms   0,29–0,30 ms
        bridage imposé (5, 5), repère   ×20   149–179 µs   0,83–1,03 ms   1 pas        1,38–1,54 ms   0,29–0,31 ms

    Aucun écart mesurable : pendant ces essais, Windows ne bridait aucun processus (contrôle : l'ouvrier de la
    prédiction rendu au système calculait en 134 à 145 ms, contre 350 ms lors de la revue), et même le bridage imposé
    n'a pas ralenti le serveur dans ce mode d'alimentation. Le retrait ne coûte rien et tient le serveur à l'abri le
    jour où le système bride (ouvrier, revue 0.4.0 : 128 → 350 ms). Le coût d'un pas plus élevé à ×1 qu'à ×20 ne
    vient donc pas du bridage ; il tiendrait au réveil du cœur après 19 ms de repos sur 20 (non mesuré).
    """
    noyau = _noyau_windows()
    if noyau is None:
        return 0
    for masque in dict.fromkeys((controle, controle & BRIDAGE_VITESSE)):     # repli : vitesse seule
        if not masque:
            continue
        etat = _EtatBridage(VERSION_BRIDAGE, masque, 0)
        if noyau.SetProcessInformation(noyau.GetCurrentProcess(), CLASSE_BRIDAGE, ctypes.byref(etat),
                                       ctypes.sizeof(etat)):
            return masque
    return 0


def etat_bridage(pid: int | None = None) -> tuple[int, int] | None:
    """Sous Windows, (ControlMask, StateMask) du bridage d'exécution du processus courant, ou du processus `pid` :
    (BRIDAGE_VITESSE, 0) pour un processus retiré du bridage de vitesse, (0, 0) quand le système en décide ; None
    ailleurs, ou si le système ne le dit pas (processus inconnu, Windows ancien)."""
    noyau = _noyau_windows()
    if noyau is None:
        return None
    poignee = noyau.GetCurrentProcess() if pid is None else noyau.OpenProcess(_LECTURE_LIMITEE, False, pid)
    if not poignee:
        return None
    try:
        etat = _EtatBridage(VERSION_BRIDAGE, 0, 0)
        if not noyau.GetProcessInformation(poignee, CLASSE_BRIDAGE, ctypes.byref(etat), ctypes.sizeof(etat)):
            return None
        return etat.ControlMask, etat.StateMask
    finally:
        if pid is not None:
            noyau.CloseHandle(poignee)

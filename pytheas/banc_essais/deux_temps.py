# ETDEL © 2026 — banc d'essais : deux-temps réversible, temps de manœuvre par plage de régime (essai E4-17)
"""Essai E4-17 : consigne de régime d'un deux-temps réversible à hélice à pas fixe, plage par plage, d'après le tableau du
constructeur (WinGD, *Marine Installation Manual* RT-flex58T-E et RT-flex50DF, § 5.4.2, tableau 5-2 et figure 5-5 ; note
`docs/recherches/rtflex_manoeuvre.md`) et les décisions d'ETDEL du 17/11/2026 (`docs/10_physique.md`, question ouverte 8).
Valeurs attendues et tolérances : `references` (bloc E4-17).

Le navire est celui du jeu (`essais_j4.modele` : [machine.dynamique] à la place de [machine], comme l'exercice), libre ;
il n'est connu que par son interface : consigne de régime de la ligne 0, actionneur « consigne_0 » (tr/s, signée ; la
même valeur que `ctx["machine"]["lignes"][0]["regime_consigne"]`, lue par les postes), régime réel `n_P` de l'hélice.

Trois manœuvres :
- montée en avant, navire stoppé, machine en service sous Stop, ordre 100 % du régime MCR (`regime_MCR_tr_min`) ;
- descente en avant, depuis la route établie à la vitesse d'essai (`essais_j4.en_route_estime`), ordre « cran le plus
  lent » du transmetteur ;
- arrière, navire stoppé : En arrière toute, puis le cran arrière le plus lent après `references.E4_17_ARRIERE_TENUE_S`.

Temps d'une plage (bas, haut) : en montée, du dernier instant où la consigne est au plus au bas de la plage jusqu'au
premier où elle atteint le haut ; en descente, l'inverse. Les attentes hors plage (lancement, stabilisation de la séquence
MAN, maintien au régime minimal) n'entrent donc pas dans le temps d'une plage ; elles sont relevées à part.

Le constructeur ne dit rien du temps que met la ligne d'arbres à suivre la consigne (inertie, limiteur de couple : note,
« Ce que le manuel ne donne pas ») : le suivi du régime réel est relevé, sans critère.
"""

from __future__ import annotations

import functools

import numpy as np

from pytheas.banc_essais import arriere as ar
from pytheas.banc_essais import essais_j4 as j4
from pytheas.banc_essais import references as ref
from pytheas.banc_essais.essais_j4 import DefinitionEssai, Mesure, Trace, _n

TYPE_DEUX_TEMPS = "deux_temps_reversible"
CONSIGNE = "consigne_0"


def est_deux_temps(navire: str) -> bool:
    return j4.donnees(navire).get("machine", {}).get("dynamique", {}).get("type") == TYPE_DEUX_TEMPS


def regime_mcr(navire: str) -> float:
    """Régime MCR spécifié (tr/s) : référence des pourcentages (CMCR du manuel, défaut de la question 8)."""
    return float(j4.donnees(navire)["machine"]["dynamique"]["regime_MCR_tr_min"]) * j4.TR_MIN


def _premier(t: np.ndarray, condition: np.ndarray, depuis: float = 0.0) -> float | None:
    i = np.flatnonzero(condition & (t >= depuis))
    return float(t[i[0]]) if i.size else None


def temps_plage(t: np.ndarray, x: np.ndarray, bas: float, haut: float, montee: bool, depuis: float = 0.0) -> float | None:
    """Temps de traversée de la plage [bas, haut] par la série x (fraction du MCR, positive dans le sens de marche) après
    `depuis` : voir l'en-tête. None si la plage n'est pas traversée."""
    if montee:
        fin = _premier(t, x >= haut, depuis)
        avant = (t >= depuis) & (x <= bas)
    else:
        fin = _premier(t, x <= bas, depuis)
        avant = (t >= depuis) & (x >= haut)
    if fin is None:
        return None
    i = np.flatnonzero(avant & (t <= fin))
    return None if not i.size else fin - float(t[i[-1]])


@functools.cache
def manoeuvres(navire: str):
    """Les trois séries de l'essai (montée avant, descente avant, arrière), consigne et régime réel en fraction du MCR,
    positifs dans le sens de marche."""
    m, e = j4.modele(navire), j4.env(navire)
    mcr = regime_mcr(navire)
    t = j4.donnees(navire)["transmetteur"]
    lent_av = float(t["positions"][1]["regime_tr_min"]) * j4.TR_MIN
    lent_ar = float(t["positions_arriere"][0]["regime_tr_min"]) * j4.TR_MIN
    arriere_toute = float(t["regime_min_tr_min"]) * j4.TR_MIN

    def fractions(serie, signe):
        return signe * serie.rec.actionneur(CONSIGNE) / mcr, signe * serie.n_P[:, 0] / mcr

    _, repos = j4.deux_temps_au_repos(navire)
    montee = ar.simuler(m, repos, [(0.0, j4.ordres_fpp(navire, mcr))], ref.E4_17_MONTEE_DUREE_S, e,
                        essai="E4-17 montée")
    route = j4.en_route_estime(navire)
    descente = ar.simuler(m, route, [(0.0, j4.ordres_fpp(navire, lent_av))], ref.E4_17_DESCENTE_DUREE_S, e,
                          essai="E4-17 descente")
    arriere = ar.simuler(m, repos, [(0.0, j4.ordres_fpp(navire, arriere_toute)),
                                    (ref.E4_17_ARRIERE_TENUE_S, j4.ordres_fpp(navire, lent_ar))],
                         ref.E4_17_ARRIERE_TENUE_S + ref.E4_17_DESCENTE_DUREE_S, e, essai="E4-17 arrière")
    return ((montee, *fractions(montee, 1.0)), (descente, *fractions(descente, 1.0)),
            (arriere, *fractions(arriere, -1.0)))


def _duree(x: float | None) -> str:
    return "non traversée" if x is None else f"{_n(x, 1)} s"


def _plages(t, c, montee: bool, depuis: float, sens: str) -> list[Mesure]:
    """Critères du tableau 5-2 sur la consigne : plages sans attente, Half, 55–60 %, Full de manœuvre (temps divisés
    par deux en descente)."""
    k = 1.0 if montee else ref.E4_17_RAPPORT_DESCENTE
    mesures = []
    bas, haut = ref.E4_17_SANS_ATTENTE if montee else ref.E4_17_SANS_ATTENTE_DESCENTE
    d = temps_plage(t, c, bas, haut, montee, depuis)
    a, b = (bas, haut) if montee else (haut, bas)
    mesures.append(Mesure(f"{sens} : consigne {_n(100 * a, 0)} → {_n(100 * b, 0)} % (Dead slow, Slow)", _duree(d),
                          f"≤ {_n(ref.E4_17_SANS_ATTENTE_MAX_S, 0)} s", "0 au tableau, lu à 0,1 min près",
                          d is not None and d <= ref.E4_17_SANS_ATTENTE_MAX_S))
    for bas, haut, temps, source in ref.E4_17_PLAGES:
        cible = k * temps
        d = temps_plage(t, c, bas, haut, montee, depuis)
        a, b = (bas, haut) if montee else (haut, bas)
        mesures.append(Mesure(f"{sens} : consigne {_n(100 * a, 0)} → {_n(100 * b, 0)} % ({source})", _duree(d),
                              f"{_n(cible, 1)} s", j4._pc(ref.E4_17_TOLERANCE), j4.dans(d, cible, ref.E4_17_TOLERANCE)))
    return mesures


def _programme(t, c, montee: bool, sens: str) -> list[Mesure]:
    """Critères du programme de charge (RT-flex58T-E, décision d'ETDEL) : chaque cran sur la part que la manœuvre
    traverse (`references.E4_17_PROGRAMME_MESURE`), temps du cran au prorata (programme linéaire en régime dans un cran,
    ESTIME du banc), divisé par deux en descente."""
    k = 1.0 if montee else ref.E4_17_RAPPORT_DESCENTE
    mesures = []
    for (bas, haut, temps, nom), (a, b) in zip(ref.E4_17_PROGRAMME, ref.E4_17_PROGRAMME_MESURE[montee]):
        cible = k * temps * (b - a) / (haut - bas)
        d = temps_plage(t, c, a, b, montee)
        x, y = (a, b) if montee else (b, a)
        mesures.append(Mesure(f"{sens} : consigne {_n(100 * x, 1)} → {_n(100 * y, 1)} % (programme, {nom})",
                              "non traversée" if d is None else f"{_n(d / 60.0, 2)} min", f"{_n(cible / 60.0, 2)} min",
                              j4._pc(ref.E4_17_TOLERANCE), j4.dans(d, cible, ref.E4_17_TOLERANCE)))
    return mesures


def _suivi(t, c, n, montee: bool, depuis: float, sens: str) -> list[Mesure]:
    """Relevés du suivi de la consigne par le régime réel (aucune valeur du constructeur)."""
    mesures = []
    for niveau in ref.E4_17_NIVEAUX_SUIVI:
        if montee:
            tc, tn = _premier(t, c >= niveau, depuis), _premier(t, n >= niveau, depuis)
        else:
            tc, tn = _premier(t, c <= niveau, depuis), _premier(t, n <= niveau, depuis)
        retard = None if tc is None or tn is None else tn - tc
        mesures.append(Mesure(f"{sens} : retard du régime réel sur la consigne à {_n(100 * niveau, 0)} %",
                              "non atteint" if retard is None else f"{_n(retard, 1)} s"))
    plage = (t >= depuis) & (c >= ref.E4_17_PLAGES[0][0]) & (c <= ref.E4_17_PLAGES[-1][1])
    if plage.any():
        ecart = np.max(np.abs(c[plage] - n[plage]))
        mesures.append(Mesure(f"{sens} : écart maximal consigne − régime réel de 45 à 70 %",
                              f"{_n(100 * ecart, 1)} % du MCR"))
    return mesures


def essai_E4_17(navire: str):
    (sm, cm, nm), (sd, cd, nd), (sa, ca, na) = manoeuvres(navire)
    tm, td, ta = sm.t, sd.t, sa.t
    mesures = []
    # Montée en avant depuis l'arrêt.
    t45 = _premier(tm, cm >= ref.E4_17_SANS_ATTENTE[1])
    mesures.append(Mesure("avant, Stop → 100 % : de l'ordre à la consigne de 45 % (lancement, stabilisation)", _duree(t45)))
    mesures += _plages(tm, cm, True, 0.0, "avant, montée")
    mesures += _programme(tm, cm, True, "avant, montée")
    mesures += _suivi(tm, cm, nm, True, 0.0, "avant, montée")
    mesures.append(Mesure("avant, montée : consigne et régime réel à la fin",
                          f"{_n(100 * cm[-1], 1)} % et {_n(100 * nm[-1], 1)} % du MCR"))
    # Descente en avant depuis la route établie.
    mesures.append(Mesure("avant, descente : régime de départ (route établie à la vitesse d'essai)",
                          f"{_n(100 * cd[0], 1)} % du MCR"))
    t70 = _premier(td, cd <= ref.E4_17_DEBUT_PROGRAMME)
    mesures.append(Mesure("avant, descente : de l'ordre à la consigne de 70 %",
                          "non atteint" if t70 is None else f"{_n(t70 / 60.0, 1)} min"))
    mesures += _programme(td, cd, False, "avant, descente")
    mesures += _plages(td, cd, False, 0.0, "avant, descente")
    mesures += _suivi(td, cd, nd, False, 0.0, "avant, descente")
    mesures.append(Mesure("avant, descente : régime réel à la fin", f"{_n(100 * nd[-1], 1)} % du MCR"))
    # Arrière depuis l'arrêt, puis descente.
    mesures.append(Mesure("arrière, Stop → En arrière toute : de l'ordre à la consigne de 45 %",
                          _duree(_premier(ta, ca >= ref.E4_17_SANS_ATTENTE[1]))))
    mesures += _plages(ta, ca, True, 0.0, "arrière, montée")
    haut = float(np.max(ca))
    d = temps_plage(ta, ca, ref.E4_17_DEBUT_PROGRAMME, haut - ref.E4_17_ECART_FIN, True)
    mesures.append(Mesure(f"arrière, montée : consigne 70 → {_n(100 * (haut - ref.E4_17_ECART_FIN), 1)} %", _duree(d)))
    mesures += _suivi(ta, ca, na, True, 0.0, "arrière, montée")
    tenue = ref.E4_17_ARRIERE_TENUE_S
    mesures.append(Mesure("arrière : consigne et régime réel avant la descente",
                          f"{_n(100 * float(np.interp(tenue, ta, ca)), 1)} % et "
                          f"{_n(100 * float(np.interp(tenue, ta, na)), 1)} % du MCR"))
    d = _premier(ta, ca <= ref.E4_17_DEBUT_PROGRAMME, tenue)
    mesures.append(Mesure("arrière, descente : de l'ordre à la consigne de 70 %", _duree(None if d is None else d - tenue)))
    mesures += _plages(ta, ca, False, tenue, "arrière, descente")
    mesures += _suivi(ta, ca, na, False, tenue, "arrière, descente")
    return mesures, [Trace("deux_temps_montee", sm, "machine", f"{navire} : Stop → 100 % du MCR, navire libre"),
                     Trace("deux_temps_descente", sd, "machine", f"{navire} : route établie → cran le plus lent"),
                     Trace("deux_temps_arriere", sa, "machine", f"{navire} : Stop → En arrière toute → cran arrière le plus lent")]


SOURCE = ("WinGD, Marine Installation Manual RT-flex58T-E et RT-flex50DF, § 5.4.2, tableau 5-2 et figure 5-5 ; "
          "décisions d'ETDEL du 17/11/2026 (docs/10_physique.md, question ouverte 8)")


def definitions(navire: str) -> list[DefinitionEssai]:
    if not est_deux_temps(navire):
        return []
    return [DefinitionEssai(navire, "E4-17", "machine", "Deux-temps : temps de manœuvre par plage de régime, consigne et "
                            "régime réel", SOURCE, lambda: essai_E4_17(navire))]

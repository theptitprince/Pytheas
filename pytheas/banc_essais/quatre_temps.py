# ETDEL © 2026 — banc d'essais : quatre-temps à pas variable, programme de charge du mode combiné (essai E4-18)
"""Essai E4-18 : prise de charge d'un quatre-temps semi-rapide à pas variable en mode combiné, d'après le tableau du
constructeur (Caterpillar/MaK, *VM 43 C Project Guide – Propulsion*, 08.2012, § 2.4, combinateur) et la décision
d'ETDEL du 17/11/2026 (`docs/10_physique.md`, « À faire » 0.30.0 : le pas ne doit plus reculer sur un coup de fouet).
Valeurs attendues et tolérances : `references` (bloc E4-18).

Navire du jeu (`essais_j4.modele`), mode combiné ordonné sur chaque ligne (le défaut des fiches est le mode manœuvre).
Il n'est connu que par son interface : actionneurs `charge_admise_0` (enveloppe de la charge admise, fraction de la
puissance maximale, lue comme `consigne_0` pour E4-17), `pas_<ligne>` (fraction de P_D_max), puissance de l'hélice
(`ctx["helices"][i]["puissance"]`, W) rapportée à `[machine] puissance_max_kW`, poussée `T`.

Quatre manœuvres :
- coup de fouet Stop → En avant toute, navire libre puis navire tenu (cinématique), depuis le Stop établi ;
- descente : route établie à la vitesse d'essai sous En avant toute, levier à Stop (cinématique) ;
- urgence : même départ, levier En arrière toute, navire libre.

Critères sur l'enveloppe (le programme) et sur le pas ; la charge réelle et la poussée sont relevées sans critère.
"""

from __future__ import annotations

import functools

import numpy as np

from pytheas.banc_essais import arriere as ar
from pytheas.banc_essais import essais_j4 as j4
from pytheas.banc_essais import references as ref
from pytheas.banc_essais.deux_temps import _duree, _premier, temps_plage
from pytheas.banc_essais.essais_j4 import DefinitionEssai, Mesure, Trace, _n

TYPE_PAS_VARIABLE = "pas_variable_dynamique"
ENVELOPPE = "charge_admise_0"


def est_concerne(navire: str) -> bool:
    return j4.donnees(navire).get("machine", {}).get("dynamique", {}).get("type") == TYPE_PAS_VARIABLE


def _combine(navire: str, levier: float) -> dict:
    m = j4.modele(navire)
    return {**j4.ordres_levier(navire, levier), **ar.ordres_mode(m, j4.helices(navire), "combine")}


def _charge(navire: str, serie: ar.Serie) -> np.ndarray:
    """Charge réelle de la ligne 0 : |puissance de l'hélice| / puissance maximale."""
    pmax = float(j4.donnees(navire)["machine"]["puissance_max_kW"]) * 1e3
    return np.array([abs(x[0]["puissance"]) / pmax for x in serie.limiteur])


@functools.cache
def manoeuvres(navire: str):
    m, e = j4.modele(navire), j4.env(navire)
    stop, avant, arriere = _combine(navire, 0.0), _combine(navire, 1.0), _combine(navire, ref.EFLEXER_PAS_ARRIERE)
    repos = ar.preparer(m, m.etat_initial(), stop, 300.0, e)
    libre = ar.simuler(m, repos, [(0.0, avant)], ref.E4_18_DUREE_MONTEE_S, e, sonder_tous=5, essai="E4-18 libre")
    tenu = ar.simuler(m, repos, [(0.0, avant)], ref.E4_18_DUREE_MONTEE_S, e, cinematique=True, sonder_tous=5,
                      essai="E4-18 tenu")
    U = j4.vitesse_reference(navire)
    route = ar.preparer(m, m.etat_initial(nu=(U, 0, 0, 0, 0, 0)), avant, 300.0, e)
    descente = ar.simuler(m, route, [(0.0, stop)], ref.E4_18_DUREE_DESCENTE_S, e, cinematique=True,
                          essai="E4-18 descente")
    urgence = ar.simuler(m, route, [(0.0, arriere)], ref.E4_18_DUREE_URGENCE_S, e, sonder_tous=5,
                         essai="E4-18 urgence")
    return libre, tenu, descente, urgence


def _segment(t, x, a: float, b: float, duree_points: float, p_bas: float, p_haut: float, nom: str,
             montee: bool = True, depuis: float = 0.0) -> Mesure:
    """Temps de traversée de [a, b] contre le temps du constructeur au prorata ((b − a) / (p_haut − p_bas))."""
    cible = duree_points * abs(b - a) / (p_haut - p_bas)
    d = temps_plage(t, x, min(a, b), max(a, b), montee, depuis)
    return Mesure(nom, _duree(d), f"{_n(cible, 1)} s", j4._pc(ref.E4_18_TOLERANCE), j4.dans(d, cible, ref.E4_18_TOLERANCE))


def _recul(p: np.ndarray) -> float:
    return float(np.max(np.maximum.accumulate(p) - p))


def essai_E4_18(navire: str):
    libre, tenu, descente, urgence = manoeuvres(navire)
    p1, p2, p5 = ref.E4_18_POINTS
    (a1, b1), (a2, b2) = ref.E4_18_MESURE_MONTEE
    h0 = j4.helices(navire)[0]
    mesures = []
    # Montée normale (navire libre) : enveloppe, points 1 → 2 puis 2 → 5.
    t, env = libre.t, libre.rec.actionneur(ENVELOPPE)
    a1 = max(a1, float(env[0]) + 0.05)                    # départ du programme au-dessus du point 1 (voir references)
    mesures += [
        Mesure("Stop établi : enveloppe de charge à l'ordre", _n(float(env[0]), 3)),
        _segment(t, env, a1, b1, ref.E4_18_MONTEE_S[0], p1, p2,
                 f"montée normale : enveloppe {_n(100 * a1, 0)} → {_n(100 * b1, 0)} % (points 1 → 2, 50 s)"),
        _segment(t, env, a2, b2, ref.E4_18_MONTEE_S[1], p2, p5,
                 f"montée normale : enveloppe {_n(100 * a2, 0)} → {_n(100 * b2, 0)} % (points 2 → 5, 180 s)"),
    ]
    c = _charge(navire, libre)
    # Ordre au Stop en combinateur → point 2 : puissance réelle ≥ palier du programme (MaK VM 43 C 08.2012 § 2.4 p. 10,
    # combinateur 1 → 2 en 50, unité non imprimée, secondes supposées ; points 1 et 2 # ESTIME, lus sur la figure).
    d = _premier(t, c >= ref.E4_18_PALIER)
    mesures.append(Mesure(f"ordre au Stop → puissance ≥ {_n(100 * ref.E4_18_PALIER, 0)} % (point 2, 50 s ; bande à "
                          "confirmer par ETDEL)", _duree(d), f"{_n(ref.E4_18_PALIER_S, 1)} s",
                          j4._pc(ref.E4_18_TOLERANCE), j4.dans(d, ref.E4_18_PALIER_S, ref.E4_18_TOLERANCE)))
    d = temps_plage(t, c, a2, b2, True)
    mesures.append(Mesure(f"montée normale : charge réelle {_n(100 * a2, 0)} → {_n(100 * b2, 0)} %", _duree(d)))
    # Le pas ne recule pas (navire libre), relevé navire tenu.
    pl, pt = libre.rec.actionneur(f"pas_{h0}"), tenu.rec.actionneur(f"pas_{h0}")
    r = _recul(pl)
    mesures += [
        Mesure("coup de fouet Stop → En avant toute, navire libre : recul du pas sous son maximum", _n(r, 4),
               f"≤ {_n(ref.E4_18_RECUL_MAX, 2)}", "ESTIME du banc", r <= ref.E4_18_RECUL_MAX),
        Mesure("navire libre : pas à 5, 10, 15 et 30 s ; à la fin",
               " ; ".join(_n(float(np.interp(x, t, pl)), 3) for x in (5.0, 10.0, 15.0, 30.0)) + f" ; {_n(float(pl[-1]), 3)}"),
        Mesure("navire libre : vitesse à 60, 120 et 300 s",
               " / ".join(_n(float(np.interp(x, t, libre.rec.nu[:, 0])) / j4.NOEUD, 1) for x in (60.0, 120.0, 300.0))
               + " nœuds"),
    ]
    i = int(np.argmax(pt))
    T = tenu.T.sum(axis=1)
    mesures += [
        Mesure("navire tenu : pas maximal (instant), pas final ; recul sous le maximum",
               f"{_n(float(pt[i]), 3)} ({_n(float(tenu.t[i]), 0)} s), {_n(float(pt[-1]), 3)} ; {_n(_recul(pt), 3)}"),
        Mesure("navire tenu : 95 % de la poussée finale", _duree(_premier(tenu.t, T >= 0.95 * T[-1]))),
    ]
    # Descente normale 5 → 1, sur la course du pas.
    pd = descente.rec.actionneur(f"pas_{h0}")
    a, b = ref.E4_18_MESURE_DESCENTE
    a = min(a, float(pd[0]) - 0.02)
    mesures += [Mesure("route établie, En avant toute : pas de départ", _n(float(pd[0]), 3)),
                _segment(descente.t, pd, a, b, ref.E4_18_DESCENTE_S, 0.0, 1.0,
                         f"descente normale, levier à Stop : pas {_n(a, 2)} → {_n(b, 2)} (5 → 1, 30 s)", montee=False)]
    # Urgence 1 → 5, sur l'enveloppe en arrière, depuis son minimum.
    tu, eu = urgence.t, urgence.rec.actionneur(ENVELOPPE)
    k = int(np.argmin(eu))
    a, b = ref.E4_18_MESURE_URGENCE
    a = max(a, float(eu[k]) + 0.05)
    # Le programme ne se lit que tant qu'il borne la charge : passé la butée arrière du combinateur, le limiteur lâche et
    # l'enveloppe rejoint la charge réelle plus la marge de la fiche (relevé : Barfleur, 0,85 à 30 s, puis 0,97 au plus).
    lache = np.flatnonzero((tu > tu[k]) & ~np.array([x[0]["limite_charge"] for x in urgence.limiteur]))
    if lache.size:
        b = min(b, float(eu[lache[0]]) - 0.02)
    cu = np.where(urgence.rec.actionneur(f"pas_{h0}") < 0.0, _charge(navire, urgence), 0.0)   # en arrière seulement
    mesures += [Mesure("urgence, En avant toute → En arrière toute : enveloppe minimale (instant)",
                       f"{_n(float(eu[k]), 3)} ({_n(float(tu[k]), 1)} s)"),
                _segment(tu, eu, a, b, ref.E4_18_URGENCE_S, p1, p5,
                         f"urgence : enveloppe {_n(100 * a, 0)} → {_n(100 * b, 0)} % (1 → 5, 50 s)", depuis=float(tu[k])),
                Mesure("urgence : charge réelle maximale en arrière (instant)",
                       f"{_n(float(np.max(cu)), 3)} ({_n(float(tu[int(np.argmax(cu))]), 1)} s)")]
    return mesures, [Trace("charge_libre", libre, "machine", f"{navire} : mode combiné, Stop → En avant toute, navire libre"),
                     Trace("charge_tenu", tenu, "machine", f"{navire} : mode combiné, Stop → En avant toute, navire tenu"),
                     Trace("charge_urgence", urgence, "machine", f"{navire} : mode combiné, En avant toute → En arrière toute")]


SOURCE = ("Caterpillar/MaK, VM 43 C Project Guide – Propulsion, 08.2012, § 2.4 ; décision d'ETDEL du 17/11/2026 "
          "(docs/10_physique.md, À faire 0.30.0)")


def definitions(navire: str) -> list[DefinitionEssai]:
    if not est_concerne(navire):
        return []
    return [DefinitionEssai(navire, "E4-18", "machine", "Quatre-temps à pas variable : programme de charge du mode "
                            "combiné, recul du pas", SOURCE, lambda: essai_E4_18(navire))]

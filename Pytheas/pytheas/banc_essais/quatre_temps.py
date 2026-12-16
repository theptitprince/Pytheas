# ETDEL © 2026 — banc d'essais : quatre-temps à pas variable, programme de charge du mode combiné (E4-18), limiteur de charge à grand J (E4-19)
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
    stop, avant, arriere = _combine(navire, 0.0), _combine(navire, 1.0), _combine(navire, ref.COTE_D_OPALE_PAS_ARRIERE)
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


# --- E4-19 : limiteur de charge à grand J (baisse d'allure puis Stop, mode combiné) ---------------------------------
# Loi (§ 5.4) : à tout instant, le pas est borné pour que 2π·n·Q ne dépasse pas la puissance admise de la ligne ; le pas
# limite est le plus grand pas admis de [0, pas visé] (pas visé : le plus grand du pas réel et de la consigne de pas) ;
# aucun pas admis : pas de moindre couple, le pas réel au Stop. L'hélice n'est lue que par son interface : le module
# « helices » est réévalué sur une copie du contexte, pas réel et consigne posés à p, puissance admise levée ; la
# puissance publiée dit si p est admis. La forme de K_Q(J, pas) sert d'oracle, elle n'est pas jugée ici.
PUISSANCE_LEVEE = 1e30      # W : le limiteur n'agit pas sur la copie


def _helices_a_pas(m, etat, cmd, env, ctx: dict, pas: list[float]) -> list[dict]:
    module = next(x for x in m.modules if getattr(x, "nom", "") == "helices")
    c = {**ctx, "pas": list(pas), "pas_consigne": list(pas), "puissance_max": [PUISSANCE_LEVEE] * len(pas)}
    module.efforts(etat, env, cmd, c)
    for h, p in zip(c["helices"], pas):
        if abs(h["pas"] - p) > 1e-12:
            raise ar.InterfaceAbsente(f"pas publié {h['pas']} au lieu de {p} sans limite de puissance")
    return c["helices"]


def _sonde_limiteur(m, etat, cmd, env, ctx: dict) -> list[dict]:
    """Par ligne : régime, couple, pas visé, pas limite, pas réel, consigne, puissance admise, K_Q,max ; pas admis sur la
    grille du banc (seulement quand le pas visé n'est pas admis)."""
    nh = len(ctx["helices"])
    reel = [float(x) for x in ctx["pas"]]
    vise = [max(r, min(max(float(c), 0.0), 1.0)) for r, c in zip(reel, ctx["pas_consigne"])]
    pmax = [float(x) for x in ctx["puissance_max"]]
    a_vise = _helices_a_pas(m, etat, cmd, env, ctx, vise)
    rendu = []
    for i, h in enumerate(ctx["helices"]):
        P_v = abs(float(a_vise[i]["puissance"]))
        rendu.append({"n": float(h["n_P"]), "Q": float(h["Q"]), "vise": vise[i], "reel": reel[i],
                      "consigne": float(ctx["pas_consigne"][i]), "limite": float(h["pas_limite"]), "P_max": pmax[i],
                      "K_Q_max": float(a_vise[i]["K_Q"]) * pmax[i] / P_v if P_v > 0.0 else float("nan"),
                      "vise_admis": P_v <= pmax[i], "grille": None})
    if all(r["vise_admis"] for r in rendu):
        return rendu
    k_max = ref.E4_19_POINTS_GRILLE - 1
    grilles = [[] for _ in range(nh)]
    for k in range(k_max + 1):
        pas = [k * v / k_max for v in vise]
        for i, h in enumerate(_helices_a_pas(m, etat, cmd, env, ctx, pas)):
            grilles[i].append((pas[i], abs(float(h["puissance"])), float(h["K_Q"])))
    for r, g in zip(rendu, grilles):
        if not r["vise_admis"]:
            admis = [p for p, P, _ in g if P <= r["P_max"]]
            r["grille"] = {"admis_max": max(admis) if admis else None, "nul_admis": g[0][1] <= r["P_max"],
                           "moindre": min(g, key=lambda x: x[2])[0],
                           "K_Q_ecart": (g[-1][2] - min(x[2] for x in g)) / r["K_Q_max"]}   # K_Q(pas visé) − moindre
    return rendu


@functools.cache
def manoeuvre_E4_19(navire: str) -> ar.Serie:
    m, e = j4.modele(navire), j4.env(navire)
    crans = {x["position"]: float(x["pas"]) for x in j4.donnees(navire)["transmetteur"]["positions"]}
    stop = _combine(navire, crans["stop"])
    demi, au_stop, fin = ref.E4_19_INSTANTS_S
    repos = ar.preparer(m, m.etat_initial(), stop, 300.0, e)
    programme = [(0.0, _combine(navire, crans["avant_toute"])), (demi, _combine(navire, crans["demi_avant"])),
                 (au_stop, stop)]
    return ar.simuler(m, repos, programme, fin, e, essai="E4-19", sonde=_sonde_limiteur)


def _instants(xs: list[float]) -> str:
    return "—" if not xs else f"{_n(min(xs), 1)} à {_n(max(xs), 1)} s"


def essai_E4_19(navire: str):
    s = manoeuvre_E4_19(navire)
    t = s.t
    lignes = [(float(t[k]), x) for k, ech in enumerate(s.sondes) for x in ech]
    # 1. Un pas admis (p > 0) : pas limite jamais nul. Cas du défaut 5-a : pas visé et pas nul refusés, un pas admis entre.
    admis = [(h, x) for h, x in lignes if (x["vise_admis"] and x["vise"] > 0.0)
             or (x["grille"] is not None and (x["grille"]["admis_max"] or 0.0) > 0.0)]
    nuls = [h for h, x in admis if x["limite"] <= 0.0]
    cas = [x for _, x in lignes if x["grille"] is not None and not x["grille"]["nul_admis"]
           and (x["grille"]["admis_max"] or 0.0) > 0.0]
    ecart = max((x["grille"]["admis_max"] - x["limite"] for x in cas), default=float("nan"))
    # 2. Aucun pas admis : pas limite = pas réel (pas de moindre couple).
    aucun = [(h, x) for h, x in lignes if x["grille"] is not None and x["grille"]["admis_max"] is None and x["vise"] > 0.0]
    e2 = max((abs(x["limite"] - x["reel"]) for _, x in aucun), default=float("nan"))
    pas_grille = 1.0 / (ref.E4_19_POINTS_GRILLE - 1)
    hors = [x["grille"]["K_Q_ecart"] for _, x in aucun if abs(x["grille"]["moindre"] - x["reel"]) > x["vise"] * pas_grille]
    consigne_haute = sum(1 for _, x in aucun if x["consigne"] > x["reel"])
    # 3. Régime d'un pas de calcul au suivant, borné par l'équation d'arbre (§ 5.4) : 2π·I·|ṅ| ≤ Q_moteur + Q_frottement
    # + |Q_hélice|, Q_moteur ≤ Q_nominal (limiteur de couple min(1 ; …) de la fiche), Q_frottement = fraction × Q_nominal,
    # Q_nominal = puissance maximale / (2π·n nominal) ; |Q_hélice| : le plus grand couple publié pendant l'essai.
    dyn = j4.donnees(navire)["machine"]["dynamique"]
    q_nom = float(dyn["puissance_max_kW"]) * 1e3 / (2.0 * np.pi * float(dyn["regime_nominal_tr_min"]) / 60.0)
    q_h = max(abs(x["Q"]) for _, x in lignes)
    dt = float(t[1] - t[0])
    borne = dt * (q_nom * (1.0 + float(dyn["frottement_fraction"])) + q_h) / (2.0 * np.pi * float(dyn["inertie_kg_m2"]))
    n = np.array([[x["n"] for x in ech] for ech in s.sondes])
    dn = np.abs(np.diff(n, axis=0))
    k = np.unravel_index(int(np.argmax(dn)), dn.shape)
    d2 = float(np.max(np.abs(np.diff(n, 2, axis=0))))
    fin = s.sondes[-1][0]
    mesures = [
        Mesure(f"pas admis (p > 0) : échantillons à pas limite nul, sur {len(admis)} (lignes × pas de calcul)",
               f"{len(nuls)} ({_instants(nuls)})", "0", "—", len(nuls) == 0),
        Mesure("cas atteint : pas visé et pas nul refusés, un pas admis entre (échantillons)", str(len(cas)), "> 0", "—",
               len(cas) > 0),
        Mesure("ce cas : plus grand pas admis (grille du banc) − pas limite, maximum", _n(ecart, 4)),
        Mesure(f"aucun pas admis : |pas limite − pas réel| maximal, sur {len(aucun)} échantillons "
               f"({_instants([h for h, _ in aucun])})", _n(e2, 6) if aucun else "non atteint",
               f"≤ {ref.E4_19_EGALITE_PAS:g}", "—", bool(aucun) and e2 <= ref.E4_19_EGALITE_PAS),
        Mesure("aucun pas admis : moindre couple de la grille ailleurs qu'au pas réel (échantillons ; plus grand écart "
               "K_Q(pas réel) − K_Q minimal, en fraction de K_Q,max) ; consigne au-dessus du pas réel (échantillons)",
               f"{len(hors)} ; {_n(max(hors, default=0.0), 6)} ; {consigne_haute}"),
        Mesure("régime d'un pas de calcul au suivant, |Δn| maximal (instant)",
               f"{_n(float(dn[k]), 5)} tr/s ({_n(float(t[k[0] + 1]), 2)} s)", f"≤ {_n(borne, 4)} tr/s",
               "équation d'arbre", float(dn[k]) <= borne),
        Mesure("régime : |Δ²n| maximal d'un pas de calcul au suivant", f"{_n(d2, 6)} tr/s"),
        Mesure("fin : pas réel et pas limite ; vitesse à la baisse, au Stop et à la fin",
               f"{_n(fin['reel'], 3)} et {_n(fin['limite'], 3)} ; " + " / ".join(
                   _n(float(np.interp(x, t, s.rec.nu[:, 0])) / j4.NOEUD, 1) for x in ref.E4_19_INSTANTS_S) + " nœuds"),
    ]
    return mesures, [Trace("limiteur_grand_J", s, "machine",
                           f"{navire} : mode combiné, En avant toute, Demi en avant, Stop, navire libre")]


SOURCE = ("Caterpillar/MaK, VM 43 C Project Guide – Propulsion, 08.2012, § 2.4 ; décision d'ETDEL du 17/11/2026 "
          "(docs/10_physique.md, À faire 0.30.0)")


def definitions(navire: str) -> list[DefinitionEssai]:
    if not est_concerne(navire):
        return []
    d = [DefinitionEssai(navire, "E4-18", "machine", "Quatre-temps à pas variable : programme de charge du mode "
                         "combiné, recul du pas", SOURCE, lambda: essai_E4_18(navire))]
    if navire == j4.COTE_D_OPALE:      # crans du transmetteur du Côte d'Opale, séquence de la recette A1
        d.append(DefinitionEssai(navire, "E4-19", "machine", "Limiteur de charge à grand J : En avant toute, Demi en "
                                 "avant, Stop, navire libre", "§ 5.4 (limiteur de charge) ; recette A1 du 28/11/2026, "
                                 "point 5, défaut 5-a", lambda: essai_E4_19(navire)))
    return d

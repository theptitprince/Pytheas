# ETDEL © 2026 — relevé des temps de réponse des deux-temps réversibles (tâches deux_temps_releve et deux_temps_constructeur)
"""Temps de réponse de la machine deux-temps du jeu, navire libre en eau profonde, sans vent ni courant.

Modèle assemblé comme le serveur (scenario/exercice.py : avec_machine_dynamique, ddl_navire, aucun module écarté ;
machine mise en service par etablir_machine, puis etablir_actionneurs) ; pas fixe de 20 ms, RK4, par le Monde du
serveur (banc : manoeuvres._monde). Ordres du transmetteur par essais_j4.ordres_fpp (barre 0, propulseurs à 0).
Départ en route établie (partie 2) : fiches.vitesse_etablie (racine de u̇, machine du jeu en service).

    cd chantiers\\deux_temps
    .venv\\Scripts\\python.exe tests\\releve_deux_temps.py 1 2 3 4      (parties au choix)
"""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import math  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402

from pytheas.banc_essais import arriere as ar  # noqa: E402
from pytheas.banc_essais import essais_j4 as j4  # noqa: E402
from pytheas.banc_essais import fiches as fi  # noqa: E402
from pytheas.banc_essais.manoeuvres import NOEUD, NOM_NAVIRE, _monde, environnement_essai, etablir_actionneurs  # noqa: E402
from pytheas.commun.bibliotheque import lire_navire  # noqa: E402
from pytheas.commun.types import Commandes  # noqa: E402
from pytheas.serveur.commandes import developper, familles_modele  # noqa: E402
from pytheas.serveur.integrateur import evaluer  # noqa: E402
from pytheas.serveur.monde import PAS_NOMINAL  # noqa: E402
from pytheas.serveur.navire import ddl_navire, modele_depuis_navire  # noqa: E402
from pytheas.serveur.physique.machine import (  # noqa: E402
    PHASE_LANCEMENT, PHASE_MARCHE, avec_machine_dynamique,
)

TR_MIN = 1.0 / 60.0
SEUILS = (0.50, 0.63, 0.90, 0.95)
DUREE_MAX = 3600.0
KVLCC2 = "kvlcc2"
AUTRES = ("conteneurs_blandine_delmas", "conteneurs_cma_cgm_marco_polo", "conteneurs_elance", "petrolier_panamax",
          "petrolier_vlcc", "transporteur_voitures_k")
# Temps de consigne recommandés par cran, hélice à pas fixe (WinGD, MIM RT-flex58T-E, § 5.4.2, tableau 5-2 ;
# note docs/recherches/rtflex_manoeuvre.md), appliqués par la plage de régime de l'ordre (% du régime MCR).


def constructeur(n1: float, p) -> str:
    x = abs(n1) * TR_MIN / p.n_MCR
    if x <= 0.45:
        texte = "0"
    elif x <= 0.55:
        texte = "Half, 6 s"
    elif x <= 0.70:
        texte = "Full de manœuvre, 30 s"
    else:
        texte = "programme de charge" if n1 > 0 else "pente de Full prolongée"
    return f"{100 * x:.0f} % MCR : {texte}"
_CACHE: dict = {}


def navire(nom: str):
    """(modèle, données, env, module machine) comme le serveur (exercice.py, l. 707-708)."""
    if nom not in _CACHE:
        d = lire_navire(nom)
        m = modele_depuis_navire(avec_machine_dynamique(d), ddl_navire(d))
        _CACHE[nom] = (m, d, environnement_essai(d), next(x for x in m.modules if x.nom == "machine"))
    return _CACHE[nom]


def crans(nom: str) -> dict[str, float]:
    t = lire_navire(nom)["transmetteur"]
    return {p["position"]: float(p["regime_tr_min"]) for p in list(t["positions"]) + list(t.get("positions_arriere", []))}


def cmd(m, ordres: dict) -> Commandes:
    return Commandes(developper(dict(ordres), familles_modele(m)))


def depart_arrete(nom: str):
    """Erre nulle, machine stoppée, bouteilles à pression_max (etablir_machine), actionneurs établis (exercice.py)."""
    m, d, env, _ = navire(nom)
    ordres = j4.ordres_fpp(nom, 0.0)
    etat = ar.en_service(m, m.etat_initial(), ordres)
    return etablir_actionneurs(m, etat, cmd(m, ordres), env, PAS_NOMINAL)


def depart_en_route(nom: str, position: str):
    """Route droite établie au cran `position` (fiches.vitesse_etablie, machine du jeu)."""
    m, d, env, _ = navire(nom)
    n = crans(nom)[position]
    u0 = j4.vitesse_reference(nom) * n / crans(nom)["avant_toute"]
    route = fi.vitesse_etablie(m, j4.ordres_fpp(nom, n * TR_MIN), env, u0)
    return route.etat, route.u


def poussee_point_fixe(nom: str, n_tr_min: float) -> float:
    """Poussée (N) de l'hélice navire stoppé, machine en service au régime n (référence de la partie 3)."""
    m, d, env, _ = navire(nom)
    ordres = j4.ordres_fpp(nom, n_tr_min * TR_MIN)
    _, ctx = evaluer(m, ar.en_service(m, m.etat_initial(), ordres), cmd(m, ordres), env)
    return float(ctx["helices"][0]["T"])


def derouler(nom: str, etat, programme: list[tuple[float, float]], duree: float, fin=None, instants=()):
    """Programme ((instant, régime ordonné tr/min), …) ; à chaque pas : régime réel, consigne, phase, couple moteur et
    limite, état de la consigne (stabilisation, programme de charge), u ; poussée aux `instants`. `fin(t, n)` arrête."""
    m, d, env, mach = navire(nom)
    p = mach.p
    monde = _monde(m, etat, PAS_NOMINAL, env)
    familles = familles_modele(m)
    courantes, k = Commandes(), 0
    instants = sorted(instants)
    r = {c: [] for c in ("t", "n", "c", "phase", "Q", "Qlim", "u_reg", "stab", "prog", "u", "p")}
    poussees = {}
    for numero in range(int(round(duree / PAS_NOMINAL)) + 1):
        t = monde.heure
        e = monde.etats[NOM_NAVIRE]
        if any(abs(t - x) < 0.5 * PAS_NOMINAL for x in instants):
            _, ctx = evaluer(m, e, courantes, env)          # ordres en vigueur jusqu'ici ; T ne dépend que de n et u
            poussees[round(t, 2)] = (float(ctx["helices"][0]["T"]), float(e.actionneurs[m.variables.index("regime_reel_0")]))
        nouveaux = {}
        while k < len(programme) and programme[k][0] <= t + 1e-9:
            nouveaux = j4.ordres_fpp(nom, programme[k][1] * TR_MIN)
            k += 1
        if nouveaux:
            monde.recevoir(NOM_NAVIRE, nouveaux)
            courantes = courantes.avec(developper(nouveaux, familles))
        a = dict(zip(m.variables, (float(x) for x in e.actionneurs)))
        ligne = mach._discrets(e, a)["lignes"][0]
        Q_e, u_reg, _, cible = mach._couple_moteur(0, ligne, a, courantes, a["horloge_machine"])
        n, c, sens = a["regime_reel_0"], a["consigne_0"], ligne["sens"]
        marche = ligne["phase"] == PHASE_MARCHE
        stab = marche and a["horloge_machine"] - ligne["t0"] < p.duree_stabilisation
        # programme de charge : montée avant au-dessus de la dernière plage (machine.py, derivee_consigne)
        prog = marche and sens > 0 and c >= p.plages[-1][1] and cible > c
        for cle, v in (("t", t), ("n", n / TR_MIN), ("c", c / TR_MIN), ("phase", ligne["phase"]), ("Q", Q_e),
                       ("Qlim", p.couple_limite(n)), ("u_reg", u_reg), ("stab", stab), ("prog", prog),
                       ("u", float(e.nu[0])), ("p", a["pression_air"])):
            r[cle].append(v)
        if fin is not None and fin(t, n / TR_MIN):
            break
        monde.avancer()
    sortie = {c: np.array(v) for c, v in r.items()}
    sortie["poussees"] = poussees
    return sortie


def instant(t, y, seuil) -> float | None:
    """Premier instant où y ≥ seuil, interpolé entre deux pas."""
    i = np.flatnonzero(y >= seuil)
    if i.size == 0:
        return None
    i = int(i[0])
    if i == 0:
        return float(t[0])
    return float(t[i - 1] + (seuil - y[i - 1]) / (y[i] - y[i - 1]) * (t[i] - t[i - 1]))


def analyser(r, t0: float, n0: float, n1: float, nom: str) -> dict:
    """Temps (depuis l'ordre) aux seuils de la variation demandée, pour le régime et pour la consigne ; durée du
    lancement ; part du temps de montée passée dans chaque état ; u aux seuils."""
    mach = navire(nom)[3]
    s, ecart = (1.0 if n1 >= n0 else -1.0), abs(n1 - n0)
    apres = r["t"] >= t0 - 1e-9
    t = r["t"][apres] - t0
    yn, yc = s * (r["n"][apres] - n0), s * (r["c"][apres] - n0)
    marche = r["phase"][apres] == PHASE_MARCHE
    res = {"n0": n0, "n1": n1, "tn": {}, "tc": {}, "u": {}}
    for x in SEUILS:
        res["tn"][x] = instant(t, yn, x * ecart)
        res["tc"][x] = instant(t, np.where(marche, yc, -np.inf), x * ecart)
        res["u"][x] = None if res["tn"][x] is None else float(np.interp(res["tn"][x], t, r["u"][apres])) / NOEUD
    res["lancement"] = instant(t, marche.astype(float), 0.5) if r["phase"][apres][0] != PHASE_MARCHE else None
    # Part du temps jusqu'à 95 % (ou la fin) : lancement, attente, stabilisation, programme, plages ; limiteur saturé.
    fin95 = res["tn"][0.95] if res["tn"][0.95] is not None else t[-1]
    dans = t <= fin95
    ph = r["phase"][apres][dans]
    sens_ligne = np.where(n1 >= 0, 1.0, -1.0)
    sat = (ph == PHASE_MARCHE) & (sens_ligne * r["u_reg"][apres][dans] >= r["Qlim"][apres][dans])
    zero = (ph == PHASE_MARCHE) & (sens_ligne * r["u_reg"][apres][dans] <= 0.0)
    stab, prog = r["stab"][apres][dans], r["prog"][apres][dans]
    dt = PAS_NOMINAL
    res["parts"] = {
        "lancement": float(np.sum(ph == PHASE_LANCEMENT)) * dt,
        "arret": float(np.sum((ph != PHASE_LANCEMENT) & (ph != PHASE_MARCHE))) * dt,
        "stabilisation": float(np.sum(stab)) * dt,
        "programme": float(np.sum(prog & ~stab)) * dt,
        "programme_stab": float(np.sum(prog & stab)) * dt,
        "plages": float(np.sum((ph == PHASE_MARCHE) & ~stab & ~prog)) * dt,
        "limiteur": float(np.sum(sat)) * dt,
        "couple_nul": float(np.sum(zero)) * dt,
    }
    res["ecart_max"] = float(np.max(np.where(ph == PHASE_MARCHE, s * (r["c"][apres][dans] - r["n"][apres][dans]), -np.inf),
                                    initial=-np.inf))
    fin_stab = np.flatnonzero(r["stab"][apres])
    res["fin_stab"] = (None if fin_stab.size == 0 else
                       (float(t[fin_stab[-1]]), float(r["c"][apres][fin_stab[-1]]), float(r["n"][apres][fin_stab[-1]])))
    res["fin"] = (float(t[-1]), float(r["n"][-1]), float(r["u"][-1]) / NOEUD)
    res["pression_min"] = float(np.min(r["p"]))
    return res


def arret_apres_95(n0: float, n1: float, marge: float = 5.0):
    etat = {"t95": None}

    def fin(t, n):
        if etat["t95"] is None and (1.0 if n1 >= n0 else -1.0) * (n - n0) >= 0.95 * abs(n1 - n0):
            etat["t95"] = t
        return etat["t95"] is not None and t >= etat["t95"] + marge
    return fin


def f(x, d=1) -> str:
    return "—" if x is None or (isinstance(x, float) and not math.isfinite(x)) else f"{x:.{d}f}".replace(".", ",")


def libelle(nom, position):
    t = lire_navire(nom)["transmetteur"]
    return next(p["libelle"] for p in list(t["positions"]) + list(t.get("positions_arriere", [])) if p["position"] == position)


def ligne_seuils(res) -> str:
    return " | ".join(f"{f(res['tn'][x])} ({f(res['tc'][x])})" for x in SEUILS)


def parts(res) -> str:
    q = res["parts"]
    fs = res["fin_stab"]
    stab = "" if fs is None else f" ; fin de la stabilisation t = {f(fs[0])} s, consigne {f(fs[1])}, régime {f(fs[2])} tr/min"
    return (f"lanc. {f(q['lancement'])} ; att. {f(q['arret'])} ; stab. {f(q['stabilisation'])} (dont plafond du "
            f"programme actif {f(q['programme_stab'])}) ; plages {f(q['plages'])} ; prog. {f(q['programme'])} ; "
            f"lim. sat. {f(q['limiteur'])} ; couple nul {f(q['couple_nul'])}{stab}")


def partie_1():
    nom = KVLCC2
    p = navire(nom)[3].p
    print("\n## Partie 1 : KVLCC2, de Stop à chaque cran, départ arrêté (air à 30 bar)\n")
    print("Temps en s depuis l'ordre : régime réel (consigne entre parenthèses).\n")
    print("| Cran | Ordre tr/min | % nominal | Lancement s | 50 % | 63 % | 90 % | 95 % | Vitesse à 95 % nd | "
          "Constructeur (temps par cran, plage) |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    details = []
    for position, n1 in crans(nom).items():
        if n1 == 0.0:
            continue
        r = derouler(nom, depart_arrete(nom), [(0.0, n1)], DUREE_MAX, arret_apres_95(0.0, n1))
        res = analyser(r, 0.0, 0.0, n1, nom)
        print(f"| {libelle(nom, position)} | {f(n1, 2)} | {f(100 * abs(n1) / (p.n_nominal / TR_MIN), 0)} | "
              f"{f(res['lancement'])} | {ligne_seuils(res)} | {f(res['u'][0.95], 2)} | "
              f"{constructeur(n1, p)} |")
        details.append((libelle(nom, position), res))
    _details(details)


def _details(details):
    print("\nDécomposition du temps jusqu'à 95 % (s) et écart max consigne − régime (tr/min) :\n")
    for lib, res in details:
        print(f"- {lib} : {parts(res)} ; écart max {f(res['ecart_max'])} ; fin du relevé t = {f(res['fin'][0])} s, "
              f"{f(res['fin'][1])} tr/min, {f(res['fin'][2], 2)} nd ; pression min {f(res['pression_min'])} bar")


def partie_2():
    nom = KVLCC2
    c = crans(nom)
    paires = [("tres_lentement_avant", "lentement_avant"), ("lentement_avant", "demi_avant"),
              ("demi_avant", "avant_toute"), ("avant_toute", "demi_avant"), ("demi_avant", "lentement_avant"),
              ("lentement_avant", "tres_lentement_avant")]
    print("\n## Partie 2 : KVLCC2, d'un cran à l'autre, régime et route établis au cran de départ\n")
    print("Temps en s depuis l'ordre, seuils de la variation demandée : régime réel (consigne).\n")
    print("| De → à | tr/min | Vitesse au départ nd | 50 % | 63 % | 90 % | 95 % | Vitesse à 95 % nd | "
          "Constructeur (cran d'arrivée) |")
    print("|---|---|---|---|---|---|---|---|---|")
    details = []
    for a, b in paires:
        etat, u = depart_en_route(nom, a)
        r = derouler(nom, etat, [(0.0, c[b])], DUREE_MAX, arret_apres_95(c[a], c[b]))
        res = analyser(r, 0.0, c[a], c[b], nom)
        p = navire(nom)[3].p
        texte = constructeur(c[b], p) if c[b] > c[a] else "descente : moitié du temps"
        print(f"| {libelle(nom, a)} → {libelle(nom, b)} | {f(c[a], 2)} → {f(c[b], 2)} | {f(u / NOEUD, 2)} | "
              f"{ligne_seuils(res)} | {f(res['u'][0.95], 2)} | {texte} |")
        details.append((f"{libelle(nom, a)} → {libelle(nom, b)}", res))
    _details(details)


def partie_3():
    nom = KVLCC2
    c = crans(nom)
    print("\n## Partie 3 : KVLCC2, coup de fouet depuis l'arrêt (Stop → cran tenu, puis Stop)\n")
    print("| Ordre | Tenu s | Régime à la fin de l'ordre tr/min | % de l'écart demandé | Poussée kN | "
          "% de la poussée au point fixe au régime du cran | Vitesse nd | Régime max après tr/min |")
    print("|---|---|---|---|---|---|---|---|")
    references = []
    for position in ("demi_avant", "avant_toute"):
        n1 = c[position]
        T_ref = poussee_point_fixe(nom, n1)
        references.append(f"{f(T_ref / 1000, 0)} kN à {f(n1, 2)} tr/min")
        for tenu in (10.0, 15.0, 20.0, 30.0):
            r = derouler(nom, depart_arrete(nom), [(0.0, n1), (tenu, 0.0)], tenu + 30.0, instants=(tenu,))
            T, n_fin = r["poussees"][round(tenu, 2)]
            i = int(np.argmin(np.abs(r["t"] - tenu)))
            print(f"| Stop → {libelle(nom, position)} ({f(n1, 2)} tr/min) | {f(tenu, 0)} | {f(n_fin / TR_MIN)} | "
                  f"{f(100 * n_fin / TR_MIN / n1, 0)} | {f(T / 1000, 0)} | {f(100 * T / T_ref, 0)} | "
                  f"{f(r['u'][i] / NOEUD, 2)} | {f(float(np.max(r['n'])))} |")
    print(f"\nPoussée au point fixe, machine établie au régime du cran : {' ; '.join(references)}.")


def partie_4():
    print("\n## Partie 4 : les six autres deux-temps, Stop → Demi et Stop → En avant toute, départ arrêté\n")
    print("| Navire | Ordre | tr/min | % nominal | Lancement s | 63 % s | 95 % s | Vitesse à 95 % nd | Constructeur |")
    print("|---|---|---|---|---|---|---|---|---|")
    details = []
    for nom in (KVLCC2,) + AUTRES:
        p = navire(nom)[3].p
        for position in ("demi_avant", "avant_toute"):
            n1 = crans(nom)[position]
            r = derouler(nom, depart_arrete(nom), [(0.0, n1)], DUREE_MAX, arret_apres_95(0.0, n1))
            res = analyser(r, 0.0, 0.0, n1, nom)
            print(f"| {nom} | {libelle(nom, position)} | {f(n1, 2)} | {f(100 * n1 / (p.n_nominal / TR_MIN), 0)} | "
                  f"{f(res['lancement'])} | {f(res['tn'][0.63])} ({f(res['tc'][0.63])}) | "
                  f"{f(res['tn'][0.95])} ({f(res['tc'][0.95])}) | {f(res['u'][0.95], 2)} | "
                  f"{constructeur(n1, p)} |")
            details.append((f"{nom}, {libelle(nom, position)}", res))
    _details(details)


def partie_5():
    """Programme de charge et baisse d'allure : montées vers En avant toute, baisses depuis En avant toute, arrêt."""
    nom = KVLCC2
    c = crans(nom)
    toute, demi, arriere = c["avant_toute"], c["demi_avant"], c["arriere_toute"]
    print("\n## Partie 5 : KVLCC2, programme de charge et baisse d'allure\n")
    print("Temps en s depuis l'ordre : régime réel (consigne).\n")
    print("| Ordre | Départ | 50 % | 63 % | 90 % | 95 % | Vitesse à 95 % nd |")
    print("|---|---|---|---|---|---|---|")
    cas = [("Stop → En avant toute", None, 0.0, toute), ("Demi → En avant toute", "demi_avant", demi, toute),
           ("En avant toute → Demi", "avant_toute", toute, demi)]
    for titre, depart, n0, n1 in cas:
        if depart is None:
            etat, u = depart_arrete(nom), 0.0
        else:
            etat, u = depart_en_route(nom, depart)
        r = derouler(nom, etat, [(0.0, n1)], DUREE_MAX, arret_apres_95(n0, n1))
        res = analyser(r, 0.0, n0, n1, nom)
        print(f"| {titre} | {f(u / NOEUD, 2)} nd | {ligne_seuils(res)} | {f(res['u'][0.95], 2)} |")
    print("\nDepuis la route établie à En avant toute :\n")
    print("| Ordre | Combustible coupé à s | Marche arrière à s | Régime à 60 s tr/min | Régime à 300 s tr/min | "
          "Arrêt (u ≤ 0) à s | Distance parcourue m | Vitesse à 600 s nd |")
    print("|---|---|---|---|---|---|---|---|")
    for titre, n1 in (("En avant toute → Stop", 0.0), ("En avant toute → En arrière toute", arriere)):
        etat, _ = depart_en_route(nom, "avant_toute")
        r = derouler(nom, etat, [(0.0, n1)], 1800.0, lambda t, n: False)
        t = r["t"]
        arret = np.flatnonzero(r["phase"] != PHASE_MARCHE)
        arr = np.flatnonzero((r["phase"] == PHASE_MARCHE) & (r["n"] < 0.0))
        nul = np.flatnonzero(r["u"] <= 0.0)
        fin = int(nul[0]) if nul.size else len(t) - 1
        distance = float(np.sum(r["u"][:fin]) * PAS_NOMINAL)
        print(f"| {titre} | {f(float(t[arret[0]]) if arret.size else None)} | {f(float(t[arr[0]]) if arr.size else None)} | "
              f"{f(float(np.interp(60.0, t, r['n'])))} | {f(float(np.interp(300.0, t, r['n'])))} | "
              f"{f(float(t[nul[0]]) if nul.size else None)} | {f(distance, 0)} | "
              f"{f(float(np.interp(600.0, t, r['u'])) / NOEUD, 2)} |")


if __name__ == "__main__":
    debut = time.perf_counter()
    for partie in sys.argv[1:] or ["1", "2", "3", "4"]:
        {"1": partie_1, "2": partie_2, "3": partie_3, "4": partie_4, "5": partie_5}[partie]()
        sys.stdout.flush()
    print(f"\n(durée du calcul : {time.perf_counter() - debut:.0f} s)")

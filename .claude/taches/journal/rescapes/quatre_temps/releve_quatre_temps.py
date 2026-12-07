# ETDEL © 2026 — relevé des temps de réponse des quatre-temps (pas variable dynamique, loi d'inversion), tâche quatre_temps_releve
"""Temps de réponse de la machine du jeu des navires à quatre-temps, eau profonde, sans vent ni courant.

Modèle assemblé comme le serveur (scenario/exercice.py : avec_machine_dynamique, ddl_navire, aucun module écarté ;
machine mise en service par etablir_machine, puis etablir_actionneurs) ; pas fixe de 20 ms, RK4, par le Monde du
serveur (banc : manoeuvres._monde). Ordres : levier « pas_<ligne> » et « mode_<ligne> » (essais_j4.ordres_cpp,
arriere.ordres_mode), barre 0, propulseurs à 0 ; loi d'inversion : essais_j4.ordres_fpp.

Deux façons de dérouler un ordre :
- « tenu » : vitesse du navire tenue à celle du départ (modèle cinématique, seuls les actionneurs évoluent) ; c'est la
  réponse de la machine seule ; référence de chaque grandeur = sa valeur établie sous le nouvel ordre à cette vitesse ;
- « libre » : navire libre (coup de fouet, et comparaison de Stop → cran).

    cd chantiers\\quatre_temps
    .venv\\Scripts\\python.exe tests\\releve_quatre_temps.py 1 2 3 4 5      (parties au choix)
"""
from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import dataclasses  # noqa: E402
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
from pytheas.serveur.physique.machine import avec_machine_dynamique  # noqa: E402

TR_MIN = 1.0 / 60.0
SEUILS = (0.50, 0.63, 0.90, 0.95)
EFLEXER = "ferry_eflexer"
MODES = ("combine", "manoeuvre")
AUTRES_PAS_VARIABLE = ("ferry_barfleur", "ferry_cote_d_opale", "ferry_pride_of_kent", "roulier_coraggio")
LOI_INVERSION = ("ferry_hiroshima", "peche_chalutier", "peche_chalutier_20m", "peche_chalutier_use")
DUREE_MAX = 900.0
_CACHE: dict = {}


def navire(nom: str):
    """(modèle, données, env, module machine) comme le serveur (exercice.py)."""
    if nom not in _CACHE:
        d = lire_navire(nom)
        m = modele_depuis_navire(avec_machine_dynamique(d), ddl_navire(d))
        _CACHE[nom] = (m, d, environnement_essai(d), next(x for x in m.modules if x.nom == "machine"))
    return _CACHE[nom]


def cmd(m, ordres: dict) -> Commandes:
    return Commandes(developper(dict(ordres), familles_modele(m)))


def ordres(nom: str, levier: float, mode: str | None) -> dict:
    """mode None : machine à régime (loi d'inversion), `levier` est alors le régime en tr/min."""
    if mode is None:
        return j4.ordres_fpp(nom, levier * TR_MIN)
    m = navire(nom)[0]
    return {**j4.ordres_cpp(nom, levier), **ar.ordres_mode(m, j4.helices(nom), mode)}


def crans_levier(nom: str) -> list[tuple[str, float]]:
    """Crans avant du transmetteur (levier) ; en arrière, positions_arriere s'il y en a, sinon le miroir des crans
    avant (défaut du relevé : le transmetteur de ces navires n'a pas de cran arrière)."""
    t = lire_navire(nom)["transmetteur"]
    avant = [(p["libelle"], float(p["pas"])) for p in t["positions"] if float(p["pas"]) != 0.0]
    if t.get("positions_arriere"):
        arriere = [(p["libelle"], float(p["pas"])) for p in t["positions_arriere"]]
    else:
        arriere = [(lib.replace("avant", "arrière"), -x) for lib, x in avant]
    return avant + arriere


def crans_regime(nom: str) -> list[tuple[str, float]]:
    t = lire_navire(nom)["transmetteur"]
    avant = [(p["libelle"], float(p["regime_tr_min"])) for p in t["positions"] if float(p["regime_tr_min"]) != 0.0]
    if t.get("positions_arriere"):
        arriere = [(p["libelle"], float(p["regime_tr_min"])) for p in t["positions_arriere"]]
    else:   # ferry d'Hiroshima : mêmes régimes qu'en avant, arrière toute au régime minimal du transmetteur (note J4 § 4.3)
        arriere = [(lib.replace("avant", "arrière"), -x) for lib, x in avant[:-1]]
        arriere.append(("En arrière toute", float(t["regime_min_tr_min"])))
    return avant + arriere


def etat_etabli(nom: str, o: dict, u: float = 0.0, etat=None):
    """Machine en service sous `o`, actionneurs établis, vitesse u tenue (ou partant de `etat`, vitesses gardées)."""
    m, d, env, _ = navire(nom)
    if etat is None:
        etat = ar.en_service(m, m.etat_initial(nu=(u, 0.0, 0.0, 0.0, 0.0, 0.0)), o)
    return etablir_actionneurs(m, etat, cmd(m, o), env, 0.1, duree_max=3000.0)


def grandeurs(nom: str, etat, o: dict) -> dict:
    """Pas (fraction de P_D_max, ligne 0), régime (tr/min, ligne 0), poussée (kN, toutes lignes), charge (ligne 0)."""
    m, d, env, mach = navire(nom)
    _, ctx = evaluer(m, etat, cmd(m, o), env)
    a = dict(zip(m.variables, (float(x) for x in etat.actionneurs)))
    pas = next((v for k, v in a.items() if k.startswith("pas_")), math.nan)
    lig = ctx["machine"]["lignes"][0]
    return {"pas": pas, "n": a["regime_reel_0"] / TR_MIN, "T": sum(float(h["T"]) for h in ctx["helices"]) / 1000.0,
            "charge": float(lig.get("charge", math.nan)), "L": a.get("charge_admise_0", math.nan),
            "c": a.get("consigne_0", math.nan) / TR_MIN, "u": float(etat.nu[0]) / NOEUD}


def derouler(nom: str, etat, programme: list[tuple[float, dict]], duree: float, tenu: bool, fin=None):
    m, d, env, _ = navire(nom)
    mm = dataclasses.replace(m, dynamique=False) if tenu else m
    monde = _monde(mm, etat, PAS_NOMINAL, env)
    familles = familles_modele(mm)
    courantes, k = Commandes(), 0
    r = {c: [] for c in ("t", "pas", "n", "T", "charge", "L", "c", "u", "urgence")}
    for _ in range(int(round(duree / PAS_NOMINAL)) + 1):
        t = monde.heure
        nouveaux = {}
        while k < len(programme) and programme[k][0] <= t + 1e-9:
            nouveaux = programme[k][1]
            k += 1
        if nouveaux:
            monde.recevoir(NOM_NAVIRE, nouveaux)
            courantes = courantes.avec(developper(nouveaux, familles))
        e = monde.etats[NOM_NAVIRE]
        _, ctx = evaluer(mm, e, courantes, env)
        a = dict(zip(m.variables, (float(x) for x in e.actionneurs)))
        lig = ctx["machine"]["lignes"][0]
        for cle, v in (("t", t), ("pas", next((v for c, v in a.items() if c.startswith("pas_")), math.nan)),
                       ("n", a["regime_reel_0"] / TR_MIN), ("T", sum(float(h["T"]) for h in ctx["helices"]) / 1000.0),
                       ("charge", float(lig.get("charge", math.nan))), ("L", a.get("charge_admise_0", math.nan)),
                       ("c", a.get("consigne_0", math.nan) / TR_MIN), ("u", float(e.nu[0]) / NOEUD),
                       ("urgence", bool(lig.get("urgence", False)))):
            r[cle].append(v)
        if fin is not None and fin(r):
            break
        monde.avancer()
    return {c: np.array(v) for c, v in r.items()}


def instant(t, y, seuil) -> float | None:
    i = np.flatnonzero(y >= seuil)
    if i.size == 0:
        return None
    i = int(i[0])
    if i == 0:
        return float(t[0])
    return float(t[i - 1] + (seuil - y[i - 1]) / (y[i] - y[i - 1]) * (t[i] - t[i - 1]))


def temps(r, cle, x0, x1, seuil) -> float | None:
    ecart = x1 - x0
    if abs(ecart) < 1e-6 * max(abs(x0), abs(x1), 1.0):
        return None
    s = 1.0 if ecart > 0 else -1.0
    return instant(r["t"], s * (r[cle] - x0), seuil * abs(ecart))


def fin_a_95(depart, cible, cles=("pas", "n", "T"), marge=5.0):
    """Arrêt 5 s après que chaque grandeur ayant une variation à faire a passé 95 %."""
    def fin(r):
        t = r["t"][-1]
        for c in cles:
            x0, x1 = depart[c], cible[c]
            if abs(x1 - x0) < 1e-6 * max(abs(x0), abs(x1), 1.0):
                continue
            s = 1.0 if x1 > x0 else -1.0
            y = s * (np.array(r[c]) - x0)
            i = np.flatnonzero(y >= 0.95 * abs(x1 - x0))
            if i.size == 0 or t < r["t"][int(i[0])] + marge:
                return False
        return True
    return fin


def f(x, d=1) -> str:
    return "—" if x is None or (isinstance(x, float) and not math.isfinite(x)) else f"{x:.{d}f}".replace(".", ",")


def mesurer(nom, mode, lev0, lev1, u0=0.0, etat0=None, duree=DUREE_MAX):
    """Réponse tenue (vitesse u0) de lev0 à lev1 : départ établi, référence établie, déroulé ; temps aux seuils."""
    o0, o1 = ordres(nom, lev0, mode), ordres(nom, lev1, mode)
    e0 = etat_etabli(nom, o0, u0) if etat0 is None else etat_etabli(nom, o0, etat=etat0)
    g0 = grandeurs(nom, e0, o0)
    g1 = grandeurs(nom, etat_etabli(nom, o1, etat=e0), o1)
    r = derouler(nom, e0, [(0.0, o1)], duree, True, fin_a_95(g0, g1))
    res = {"g0": g0, "g1": g1, "r": r}
    for c in ("pas", "n", "T"):
        res[c] = {x: temps(r, c, g0[c], g1[c], x) for x in SEUILS}
    res["n_min"] = float(np.min(r["n"]))
    res["n_max"] = float(np.max(r["n"]))
    res["urgence"] = bool(np.any(r["urgence"]))
    return res


def colonnes(res, c) -> str:
    return " / ".join(f(res[c][x]) for x in SEUILS)


ENTETE = ("| De → à (levier) | Pas : départ → établi | Régime tr/min : départ → établi (extrêmes) | Poussée kN : départ → "
          "établie | Pas 50/63/90/95 % (s) | Régime 50/63/90/95 % (s) | Poussée 50/63/90/95 % (s) | Le plus lent |")


def ligne_table(titre, res) -> str:
    g0, g1 = res["g0"], res["g1"]
    t95 = {c: res[c][0.95] for c in ("pas", "n", "T")}
    connus = {c: v for c, v in t95.items() if v is not None}
    lent = max(connus, key=connus.get) if connus else "—"
    lent = {"pas": "pas", "n": "régime", "T": "poussée"}.get(lent, lent)
    urg = " (urgence)" if res["urgence"] else ""
    return (f"| {titre}{urg} | {f(g0['pas'], 3)} → {f(g1['pas'], 3)} | {f(g0['n'])} → {f(g1['n'])} "
            f"({f(res['n_min'])} ; {f(res['n_max'])}) | {f(g0['T'], 0)} → {f(g1['T'], 0)} | {colonnes(res, 'pas')} | "
            f"{colonnes(res, 'n')} | {colonnes(res, 'T')} | {lent} |")


def partie_1():
    print("\n## Partie 1 : E-Flexer, de Stop à chaque cran, navire tenu à l'arrêt\n")
    for mode in MODES:
        print(f"\n### Mode {mode}\n")
        print(ENTETE)
        print("|---|---|---|---|---|---|---|---|")
        for lib, lev in crans_levier(EFLEXER):
            res = mesurer(EFLEXER, mode, 0.0, lev)
            print(ligne_table(f"Stop → {lib} ({f(lev, 3)})", res))
            sys.stdout.flush()


def partie_1_libre():
    """Navire libre : Stop → Demi et Stop → En avant toute ; temps aux seuils du pas et du régime vers les mêmes
    références (établies navire tenu à l'arrêt) et vitesse."""
    print("\n## Partie 1 bis : E-Flexer libre, Stop → Demi et Stop → En avant toute\n")
    print("| Mode | Ordre | Pas 50/63/90/95 % (s) | Régime 50/63/90/95 % (s) | Poussée max kN (instant s) | "
          "Pas à 60 s | Pas à 300 s | Vitesse à 60 / 120 / 300 s (nd) |")
    print("|---|---|---|---|---|---|---|---|")
    for mode in MODES:
        for lib, lev in crans_levier(EFLEXER):
            if lev not in (0.381, 0.942):
                continue
            o0, o1 = ordres(EFLEXER, 0.0, mode), ordres(EFLEXER, lev, mode)
            e0 = etat_etabli(EFLEXER, o0)
            g0 = grandeurs(EFLEXER, e0, o0)
            g1 = grandeurs(EFLEXER, etat_etabli(EFLEXER, o1, etat=e0), o1)
            r = derouler(EFLEXER, e0, [(0.0, o1)], 300.0, False)
            i = int(np.argmax(r["T"]))
            v = [float(np.interp(x, r["t"], r["u"])) for x in (60.0, 120.0, 300.0)]
            print(f"| {mode} | Stop → {lib} | " + " / ".join(f(temps(r, 'pas', g0['pas'], g1['pas'], x)) for x in SEUILS)
                  + " | " + " / ".join(f(temps(r, 'n', g0['n'], g1['n'], x)) for x in SEUILS)
                  + f" | {f(r['T'][i], 0)} ({f(r['t'][i])}) | {f(float(np.interp(60.0, r['t'], r['pas'])), 3)} | "
                  f"{f(float(np.interp(300.0, r['t'], r['pas'])), 3)} | {' / '.join(f(x, 2) for x in v)} |")
            sys.stdout.flush()


def partie_2():
    print("\n## Partie 2 : E-Flexer, d'un cran à l'autre, navire tenu à la vitesse établie au cran de départ\n")
    c = dict((lib, lev) for lib, lev in crans_levier(EFLEXER))
    noms = [lib for lib, lev in crans_levier(EFLEXER) if lev > 0]
    paires = list(zip(noms, noms[1:])) + [(b, a) for a, b in reversed(list(zip(noms, noms[1:])))]
    for mode in MODES:
        print(f"\n### Mode {mode}\n")
        print("| Vitesse au départ (nd) " + ENTETE)
        print("|---|---|---|---|---|---|---|---|---|")
        for a, b in paires:
            route = fi.vitesse_etablie(navire(EFLEXER)[0], ordres(EFLEXER, c[a], mode), navire(EFLEXER)[2],
                                       j4.vitesse_reference(EFLEXER) * c[a] / 0.942)
            res = mesurer(EFLEXER, mode, c[a], c[b], etat0=route.etat)
            print(f"| {f(route.u / NOEUD, 2)} " + ligne_table(f"{a} → {b}", res))
            sys.stdout.flush()
        # inversions : navire arrêté (tenu), puis en route établie à En avant toute
        toute = c["En avant toute"]
        print("\nInversions :\n")
        print("| Vitesse au départ (nd) " + ENTETE)
        print("|---|---|---|---|---|---|---|---|---|")
        res = mesurer(EFLEXER, mode, toute, -toute)
        print(f"| 0,00 " + ligne_table(f"En avant toute → En arrière toute (navire tenu à l'arrêt)", res))
        res = mesurer(EFLEXER, mode, -toute, toute)
        print(f"| 0,00 " + ligne_table(f"En arrière toute → En avant toute (navire tenu à l'arrêt)", res))
        route = fi.vitesse_etablie(navire(EFLEXER)[0], ordres(EFLEXER, toute, mode), navire(EFLEXER)[2],
                                   j4.vitesse_reference(EFLEXER))
        res = mesurer(EFLEXER, mode, toute, -toute, etat0=route.etat)
        print(f"| {f(route.u / NOEUD, 2)} " + ligne_table("En avant toute → En arrière toute (en route)", res))
        demi = c["Demi en avant"]
        route = fi.vitesse_etablie(navire(EFLEXER)[0], ordres(EFLEXER, demi, mode), navire(EFLEXER)[2],
                                   j4.vitesse_reference(EFLEXER) * demi / 0.942)
        res = mesurer(EFLEXER, mode, demi, -demi, etat0=route.etat)
        print(f"| {f(route.u / NOEUD, 2)} " + ligne_table("Demi en avant → Demi en arrière (en route)", res))
        sys.stdout.flush()


def partie_3():
    print("\n## Partie 3 : E-Flexer, coup de fouet depuis l'arrêt, navire libre (ordre tenu, puis Stop)\n")
    print("| Mode | Ordre | Tenu (s) | Pas (% de l'écart) | Régime tr/min (% de l'écart) | Poussée kN (% de l'écart) | "
          "Vitesse (nd) | Référence établie, navire tenu à l'arrêt (pas ; tr/min ; kN) |")
    print("|---|---|---|---|---|---|---|---|")
    for mode in MODES:
        for lib, lev in crans_levier(EFLEXER):
            if lev not in (0.381, 0.942):
                continue
            o0, o1 = ordres(EFLEXER, 0.0, mode), ordres(EFLEXER, lev, mode)
            e0 = etat_etabli(EFLEXER, o0)
            g0 = grandeurs(EFLEXER, e0, o0)
            g1 = grandeurs(EFLEXER, etat_etabli(EFLEXER, o1, etat=e0), o1)
            for tenu in (5.0, 10.0, 15.0, 20.0):
                r = derouler(EFLEXER, e0, [(0.0, o1), (tenu, o0)], tenu, False)
                i = len(r["t"]) - 1      # dernier pas : instant de la fin de l'ordre (avant le Stop)

                def pc(c):
                    e = g1[c] - g0[c]
                    return "—" if abs(e) < 1e-9 else f(100.0 * (r[c][i] - g0[c]) / e, 0) + " %"
                print(f"| {mode} | Stop → {lib} | {f(tenu, 0)} | {f(r['pas'][i], 3)} ({pc('pas')}) | "
                      f"{f(r['n'][i])} ({pc('n')}) | {f(r['T'][i], 0)} ({pc('T')}) | {f(r['u'][i], 2)} | "
                      f"{f(g1['pas'], 3)} ; {f(g1['n'])} ; {f(g1['T'], 0)} |")
                sys.stdout.flush()


def partie_4():
    print("\n## Partie 4 : autres navires à pas variable, Stop → Demi et Stop → En avant toute, navire tenu à l'arrêt\n")
    print("| Navire | Mode | Ordre | Poussée établie kN | Poussée 63 % (s) | Poussée 95 % (s) | Pas 95 % (s) | "
          "Régime 95 % (s) |")
    print("|---|---|---|---|---|---|---|---|")
    for nom in (EFLEXER,) + AUTRES_PAS_VARIABLE:
        for mode in MODES:
            for lib, lev in crans_levier(nom):
                if lev not in (0.381, 0.942):
                    continue
                res = mesurer(nom, mode, 0.0, lev)
                print(f"| {nom} | {mode} | {lib} | {f(res['g1']['T'], 0)} | {f(res['T'][0.63])} | {f(res['T'][0.95])} | "
                      f"{f(res['pas'][0.95])} | {f(res['n'][0.95])} |")
                sys.stdout.flush()


def partie_5():
    print("\n## Partie 5 : loi d'inversion (régime imposé), navire tenu à l'arrêt\n")
    print("| Navire | De → à | tr/min | Délai (s) | Pente mesurée (tr/min par s) | 50 % (s) | 63 % (s) | 90 % (s) | "
          "95 % (s) |")
    print("|---|---|---|---|---|---|---|---|---|")
    for nom in LOI_INVERSION:
        cr = crans_regime(nom)
        toute = next(x for lib, x in cr if lib == "En avant toute")
        arr = cr[-1][1]
        cas = [("Stop", 0.0, lib, x) for lib, x in cr] + [("En avant toute", toute, cr[-1][0], arr),
                                                           (cr[-1][0], arr, "En avant toute", toute)]
        for a, n0, b, n1 in cas:
            o0, o1 = ordres(nom, n0, None), ordres(nom, n1, None)
            e0 = etat_etabli(nom, o0)
            r = derouler(nom, e0, [(0.0, o1)], 200.0, True,
                         lambda r: abs(r["n"][-1] - n1) < 1e-6 * max(abs(n1), 1.0) and r["t"][-1] > 1.0)
            bouge = np.flatnonzero(np.abs(r["n"] - n0) > 1e-9)
            delai = float(r["t"][bouge[0] - 1]) if bouge.size else None
            t10, t90 = (instant(r["t"], (1 if n1 > n0 else -1) * (r["n"] - n0), x * abs(n1 - n0)) for x in (0.1, 0.9))
            pente = 0.8 * abs(n1 - n0) / (t90 - t10) if t10 is not None and t90 is not None and t90 > t10 else None
            print(f"| {nom} | {a} → {b} | {f(n0)} → {f(n1)} | {f(delai, 2)} | {f(pente, 2)} | "
                  + " | ".join(f(instant(r['t'], (1 if n1 > n0 else -1) * (r['n'] - n0), x * abs(n1 - n0))) for x in SEUILS)
                  + " |")
            sys.stdout.flush()


if __name__ == "__main__":
    debut = time.perf_counter()
    for partie in sys.argv[1:] or ["1", "1b", "2", "3", "4", "5"]:
        {"1": partie_1, "1b": partie_1_libre, "2": partie_2, "3": partie_3, "4": partie_4, "5": partie_5}[partie]()
        sys.stdout.flush()
    print(f"\n(durée du calcul : {time.perf_counter() - debut:.0f} s)")

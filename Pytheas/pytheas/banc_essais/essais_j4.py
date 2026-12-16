# ETDEL © 2026 — banc d'essais : essais du jalon J4 mis en forme pour le rapport complet (mesures, verdicts, séries)
"""Essais E4-1 à E4-16 (§ 5.13 : continuité des efforts, non-régression J1, arrêts, marche arrière, machines, air de
lancement, pas variable, coque de basse vitesse), rendus sous forme de mesures (mesuré, référence, tolérance, verdict)
et de séries à tracer, pour le rapport complet du banc (`rapport_complet`).

Les manœuvres passent par `arriere` (simulation, mesure d'un arrêt, machine, balayages) et prennent leurs valeurs
attendues et tolérances dans `references` (bloc « Jalon J4 »), sans rien recalculer d'autre.

Écarts consignés (§ 5.13) : une mesure hors tolérance qui retrouve la valeur consignée (`references.ECARTS_CONSIGNES`,
valeur et bande) est rapportée « écart consigné », toute autre « NON CONFORME ».
"""

from __future__ import annotations

import copy
import dataclasses
import functools
import math
from collections.abc import Callable
from dataclasses import dataclass, field

import numpy as np

from pytheas.banc_essais import arriere as ar
from pytheas.banc_essais import empreintes
from pytheas.banc_essais import references as ref
from pytheas.banc_essais.campagne import MODULES_HORS_REFERENCE   # modèle des essais J1 (sans vent)
from pytheas.banc_essais.campagne import executer as campagne_j1
from pytheas.banc_essais.manoeuvres import (
    NOEUD, a_pas_variable, etablir_actionneurs, environnement_essai, noms_helices, noms_propulseurs, noms_safrans, ordres_barre,
    ordres_regime, point_autopropulsion, point_autopropulsion_pas, vitesse_essai,
)
from pytheas.commun.bibliotheque import lire_navire
from pytheas.commun.types import Commandes
from pytheas.serveur.commandes import ORDRE_COMMUN_PROPULSEURS, developper, familles_modele, masque_tous
from pytheas.serveur.monde import PAS_NOMINAL
from pytheas.serveur.navire import modele_depuis_navire
from pytheas.serveur.physique.machine import avec_machine_dynamique

KVLCC2, KVLCC2_L7 = "kvlcc2", "kvlcc2_l7"
FERRY, FERRY_MAQUETTE = "ferry_hiroshima", "ferry_hiroshima_maquette"
COTE_D_OPALE = "ferry_cote_d_opale"
PECHE = "peche_chalutier"        # 0.18.0 : chalutier côtier de 16 m (pas fixe, inverseur-réducteur)
TR_MIN = ar.TR_MIN
COQUE_SEULE = ar.sans_modules_sauf("coque")


# --- Résultats -------------------------------------------------------------------------------------------------------
@dataclass
class Mesure:
    """Une ligne du tableau de conformité : grandeur, valeur mesurée, référence, tolérance, verdict."""

    grandeur: str
    valeur: str                         # mise en forme, unité comprise
    reference: str = "—"
    tolerance: str = "—"
    verdict: bool | None = None         # None : relevé sans critère
    consigne: tuple | None = None       # (clé de references.ECARTS_CONSIGNES, valeur mesurée) : écart consigné possible
    essai: str = ""                     # repère de l'essai (E4-5, J1 annexe A, OMI…)

    @property
    def statut(self) -> str:
        return ref.statut(self.verdict, *(self.consigne or ()))


@dataclass
class Trace:
    """Série à tracer : suffixe du fichier, série, genre (« manoeuvre » : trajectoire et vitesses ; « machine » :
    régimes, pression d'air, pas), titre."""

    suffixe: str
    serie: ar.Serie
    genre: str
    titre: str


@dataclass
class ResultatEssai:
    navire: str
    cle: str                            # ex. « E4-5 »
    groupe: str                         # essai de --essais
    titre: str
    source: str
    mesures: list[Mesure] = field(default_factory=list)
    traces: list[Trace] = field(default_factory=list)
    erreur: str | None = None           # essai non obtenu (exception), message
    duree_s: float = 0.0


@dataclass(frozen=True)
class DefinitionEssai:
    navire: str
    cle: str
    groupe: str
    titre: str
    source: str
    fonction: Callable[[], tuple[list[Mesure], list[Trace]]]


# --- Mise en forme ----------------------------------------------------------------------------------------------------
def _n(x: float | None, decimales: int = 2) -> str:
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "—"
    return f"{x:.{decimales}f}".replace(".", ",").replace("-", "−")


def _s(x: float | None, decimales: int = 2) -> str:
    """Nombre signé (+ explicite)."""
    if x is None or not math.isfinite(x):
        return "—"
    return ("+" if x >= 0 else "") + _n(x, decimales)


def _pc(fraction: float) -> str:
    return f"±{_n(100.0 * fraction, 0)} %"


# --- Navires et modèles ----------------------------------------------------------------------------------------------
@functools.cache
def donnees(navire: str) -> dict:
    return lire_navire(navire)


def dimensions(navire: str) -> tuple[float, float]:
    d = donnees(navire)["dimensions"]
    return float(d["Lpp"]), float(d["d"])


def env(navire: str):
    return environnement_essai(donnees(navire))


@functools.cache
def modele(navire: str, impose: bool = False, desactives: tuple[str, ...] = ()):
    """`impose` : machine à régime imposé ([machine], celle du banc J1) ; sinon machine du navire ([machine.dynamique]
    à la place de [machine], comme l'exercice)."""
    d = ar.regime_impose(donnees(navire)) if impose else avec_machine_dynamique(donnees(navire))
    return modele_depuis_navire(d, desactives=desactives)


def helices(navire: str) -> tuple[str, ...]:
    return noms_helices(donnees(navire))


def safrans(navire: str) -> tuple[str, ...]:
    return noms_safrans(donnees(navire))


def propulseurs(navire: str) -> tuple[str, ...]:
    return noms_propulseurs(donnees(navire))


def propulseurs_en_service(m, ordre: float, navire: str = COTE_D_OPALE) -> dict:
    """0.15.2 (ETDEL : le mode manœuvre permet d'allumer les propulseurs, il ne les allume pas) : navire à pas variable
    (le Côte d'Opale par défaut) en mode manœuvre, ses propulseurs mis en service au début de l'essai (« propulseurs_choisis »,
    s'il a le choix), tous à `ordre`. Mêmes ordres de propulseurs qu'avant la 0.15.2 (mode manœuvre par défaut, tous en
    service) : résultats inchangés."""
    noms = propulseurs(navire)
    choix = {"propulseurs_choisis": float(masque_tous(len(noms)))} if len(noms) >= ORDRE_COMMUN_PROPULSEURS else {}
    return {**ar.ordres_mode(m, helices(navire), "manoeuvre"), **choix, **{f"propulseur_{p}": ordre for p in noms}}


def ordres_fpp(navire: str, regime: float, barre: float = 0.0) -> dict:
    o = {**ordres_barre(safrans(navire), barre), **ordres_regime(helices(navire), regime)}
    o.update({f"propulseur_{p}": 0.0 for p in propulseurs(navire)})
    return o


def ordres_cpp(navire: str, pas, barre: float = 0.0) -> dict:
    o = {**ordres_barre(safrans(navire), barre)}
    for nom in helices(navire):
        o[f"pas_{nom}"] = float(pas[nom] if isinstance(pas, dict) else pas)
        o[f"drapeau_{nom}"] = 0.0
    o.update({f"propulseur_{p}": 0.0 for p in propulseurs(navire)})
    return o


def levier(pas: float) -> float:
    """Levier du mode manœuvre (Côte d'Opale) pour un pas signé : le pas en avant, pas / |pas arrière maximal| en arrière."""
    return pas if pas >= 0.0 else pas / abs(ref.COTE_D_OPALE_PAS_ARRIERE)


def ordres_levier(navire: str, pas, barre: float = 0.0) -> dict:
    if isinstance(pas, dict):
        return ordres_cpp(navire, {k: levier(v) for k, v in pas.items()}, barre)
    return ordres_cpp(navire, levier(float(pas)), barre)


def arret_u_nul(etat, heure) -> bool:
    return heure > 1.0 and etat.nu[0] <= 0.0


def fini(serie: ar.Serie) -> bool:
    return bool(np.all(np.isfinite(serie.rec.eta)) and np.all(np.isfinite(serie.rec.nu)))


def dans(valeur: float | None, cible: float, tolerance: float) -> bool:
    return valeur is not None and abs(valeur - cible) <= tolerance * abs(cible)


def vitesse_reference(navire: str) -> float:
    conditions = ref.CONDITIONS_ESSAI.get(navire)
    return conditions.U0 if conditions is not None else vitesse_essai(donnees(navire))


@functools.cache
def point_impose(navire: str, U: float, desactives: tuple[str, ...] = ()):
    m = modele(navire, True, desactives)
    D_P = float(donnees(navire)["helices"][0]["D_P"])
    return point_autopropulsion(m, U, regime_depart=U / D_P, env=env(navire), helices=helices(navire),
                                safrans=safrans(navire))


@functools.cache
def point_pas(navire: str):
    """Point d'autopropulsion d'un navire à pas variable sur le pas (régime constant), puis machine du navire mise en service au
    levier du point et actionneurs établis, comme au départ d'un exercice."""
    p = point_autopropulsion_pas(modele(navire, True), vitesse_reference(navire), helices(navire),
                                 safrans(navire), env(navire), dt=PAS_NOMINAL)
    m = modele(navire)
    ordres = ordres_levier(navire, p.pas)
    depart = ar.en_service(m, m.etat_initial(eta=p.etat.eta, nu=p.etat.nu), ordres)
    cmd = Commandes(developper(ordres, familles_modele(m)))
    return dataclasses.replace(p, etat=etablir_actionneurs(m, depart, cmd, env(navire), PAS_NOMINAL))


def point_cote_d_opale():
    return point_pas(COTE_D_OPALE)


def _texte_arret(a: ar.Arret) -> str:
    return "pas d'arrêt" if not a.arrete else f"{_n(a.en_L(a.course))} L"


def _mesures_arret(a: ar.Arret, t_inv: float | None, fourchette, prefixe: str = "") -> list[Mesure]:
    """Relevés communs d'un arrêt au réel (sans critère)."""
    f = "—" if fourchette is None else f"{_n(fourchette[0], 1)} à {_n(fourchette[1], 1)} L"
    return [
        Mesure(f"{prefixe}avance x_s/L", _n(a.en_L(a.x_s))),
        Mesure(f"{prefixe}déviation y_s/L (> 0 sur tribord)", _s(a.en_L(a.y_s))),
        Mesure(f"{prefixe}temps d'arrêt t_s", f"{_n(None if a.t_s is None else a.t_s / 60.0, 1)} min"),
        Mesure(f"{prefixe}délai d'établissement de la poussée arrière (90 %)",
               "—" if t_inv is None else f"{_n(t_inv, 0)} s"),
        Mesure(f"{prefixe}course indicative MSC/Circ.1053, app. 3", f, "S/L = A·ln(1 + B) + C"),
    ]


# --- E4-3 : navire stoppé dans un courant de travers (KVLCC2) ---------------------------------------------------------
@functools.cache
def derive_courant(config: str, noeuds: float) -> ar.DeriveCourant:
    e = ar.environnement_courant(env(KVLCC2).masse_volumique_eau, noeuds * NOEUD)
    if config == "coque":
        m, ordres = modele(KVLCC2, False, COQUE_SEULE), {}
    elif config == "coque_xG0":
        d = copy.deepcopy(donnees(KVLCC2))
        d["masse"]["x_G"] = 0.0
        m, ordres = modele_depuis_navire(d, desactives=COQUE_SEULE), {}
    else:
        m, ordres = modele(KVLCC2), ordres_fpp(KVLCC2, 0.0)
    return ar.navire_stoppe_dans_courant(m, m.etat_initial(), ordres, e)


def essai_E4_3():
    mesures, traces = [], []
    coque = derive_courant("coque", 1.0)
    bas, haut = ref.E4_3_TAUX_COQUE_DEG_MIN
    mesures.append(Mesure("coque seule, 1 nœud de travers : |Δψ| en 10 min", f"{_s(coque.delta_psi_deg)}°",
                          f"< {_n(ref.E4_3_ECART_CAP_MAX_DEG, 0)}°", "—",
                          fini(coque.serie) and abs(coque.delta_psi_deg) < ref.E4_3_ECART_CAP_MAX_DEG))
    mesures.append(Mesure("coque seule, 1 nœud : taux moyen, en valeur absolue",
                          f"{_n(abs(coque.taux_moyen_deg_min), 3)} °/min",
                          f"{_n(bas)} à {_n(haut)} °/min (modèle unifié, indicatif)"))
    traces.append(Trace("courant_coque_1nd", coque.serie, "manoeuvre", "KVLCC2 stoppé, coque seule, 1 nœud de travers"))
    for noeuds in ref.E4_3_COURANTS_NOEUDS:
        sym = derive_courant("coque_xG0", noeuds)
        mesures.append(Mesure(f"coque seule, x_G = 0, {_n(noeuds, 0)} nœud(s) : |Δψ| en 10 min",
                              f"{abs(sym.delta_psi_deg):.1e}°", "0 (symétrie)", "10⁻⁶°",
                              fini(sym.serie) and abs(sym.delta_psi_deg) <= 1e-6))
    for noeuds in ref.E4_3_COURANTS_NOEUDS:
        c, k = derive_courant("complet", noeuds), derive_courant("coque", noeuds)
        borne = max(10.0 * k.r_max_deg_min, 1.0)
        mesures.append(Mesure(f"navire complet, {_n(noeuds, 0)} nœud(s) : r maximal (Δψ {_s(c.delta_psi_deg)}°)",
                              f"{_n(c.r_max_deg_min)} °/min", f"≤ {_n(borne)} °/min",
                              "10 × coque seule (ESTIME)", fini(c.serie) and c.r_max_deg_min <= borne))
    return mesures, traces


# --- E4-4 : arrêt en crash du ferry de 100 m (Okuda et al. 2019S) -----------------------------------------------------
@functools.cache
def arret_okuda(variante: str):
    navire = FERRY_MAQUETTE
    Lpp, _ = dimensions(navire)
    e = env(navire)
    depart = ordres_fpp(navire, ref.E4_4_REGIME_AVANT)
    if variante == "loi":
        m = modele(navire, True)
        etat = etablir_actionneurs(m, m.etat_initial(nu=(ref.E4_4_APPROCHE, 0, 0, 0, 0, 0)), Commandes(depart), e)
        serie = ar.simuler(m, etat, [(0.0, depart)], 60.0, e,
                           loi=lambda t: ordres_regime(helices(navire), ref.regime_okuda(t)),
                           arret=arret_u_nul, essai="arrêt Okuda, loi imposée", U0=ref.E4_4_APPROCHE, Lpp=Lpp)
    else:
        m = modele(navire)
        etat = ar.preparer(m, m.etat_initial(nu=(ref.E4_4_APPROCHE, 0, 0, 0, 0, 0)), depart, 30.0, e)
        serie = ar.simuler(m, etat, [(0.0, ordres_fpp(navire, ref.E4_4_REGIME_ARRIERE))], 60.0, e,
                           arret=arret_u_nul, essai="arrêt Okuda, machine", U0=ref.E4_4_APPROCHE, Lpp=Lpp)
    return serie, ar.mesurer_arret(serie.rec, Lpp)


def essai_E4_4(variante: str):
    serie, a = arret_okuda(variante)
    c, tol = ref.E4_4_CIBLES, ref.E4_4_TOLERANCE
    if not a.arrete:
        mesures = [Mesure("arrêt (u = 0) en 60 s", f"non (u final {_n(float(serie.rec.nu[-1, 0]), 3)} m/s)",
                          "arrêt", "—", False)]
    else:
        x, y = a.en_L(a.x_s), a.en_L(a.y_s)
        mesures = [
            Mesure("avance x_s/L", _n(x), _n(c["x_s/L"]), _pc(tol), dans(x, c["x_s/L"], tol)),
            Mesure(f"temps d'arrêt t_s (maquette, {'loi imposée' if variante == 'loi' else 'machine'})", f"{_n(a.t_s, 1)} s", f"{_n(c['t_s'], 1)} s", _pc(tol),
                   dans(a.t_s, c["t_s"], tol), ("E4-4 t_s", a.t_s)),
            Mesure(f"déviation y_s/L ({'loi imposée' if variante == 'loi' else 'machine'})", _s(y), _s(c["y_s/L"]), _pc(tol),
                   dans(y, c["y_s/L"], tol), ("E4-4 y_s/L", y)),
        ]
    if variante == "machine":
        attendu = np.array([ref.regime_okuda(t) for t in serie.t])
        ecart = float(np.max(np.abs(serie.n_P - attendu[:, None])))
        mesures.append(Mesure("régime réel contre loi de la Fig. 6, écart maximal (toutes lignes)",
                              f"{_n(ecart, 3)} tr/s", "loi de la Fig. 6", "≤ 0,75 tr/s (lecture ±0,3 s)",
                              ecart <= 0.3 * 2.5))
    titre = "loi de régime imposée" if variante == "loi" else "machine de la maquette"
    return mesures, [Trace(f"arret_okuda_{variante}", serie, "manoeuvre", f"Arrêt en crash du ferry, {titre}")]


def essai_E4_4_inversion_au_reel():
    m, e = modele(FERRY), env(FERRY)
    avant, arriere = 168.37 * TR_MIN, -ref.FERRY_ARRIERE_TOUTE_TR_MIN * TR_MIN
    etat = ar.preparer(m, m.etat_initial(nu=(15.6 * NOEUD, 0, 0, 0, 0, 0)), ordres_fpp(FERRY, avant), 300.0, e)
    serie = ar.simuler(m, etat, [(0.0, ordres_fpp(FERRY, arriere))], 150.0, e, cinematique=True)
    n = np.nanmean(serie.n_P, axis=1)
    delai = ar.instant_premier(serie.t, n <= 0.99 * n[0])
    fin = ar.instant_premier(serie.t, n <= 0.995 * arriere)
    attendu_fin = 4.0 + (1.0 + 0.8) / 0.023
    mesures = [
        Mesure("délai avant la rampe d'inversion", "—" if delai is None else f"{_n(delai, 1)} s", "4 s",
               "±35 % (pas de la figure)", dans(delai, 4.0, 0.10 + 0.25)),
        Mesure("−80 % (En arrière toute) atteint", "—" if fin is None else f"{_n(fin, 1)} s", f"{_n(attendu_fin, 0)} s",
               _pc(ref.E4_4_TOLERANCE), dans(fin, attendu_fin, ref.E4_4_TOLERANCE)),
    ]
    return mesures, [Trace("inversion_au_reel", serie, "machine",
                           "Ferry d'Hiroshima : En avant toute → En arrière toute, 15,6 nœuds tenus")]


# --- E4-5 : arrêt d'urgence du KVLCC2 au réel -------------------------------------------------------------------------
@functools.cache
def kvlcc2_en_route():
    """KVLCC2 complet établi à 15,5 nœuds : régime d'autopropulsion à régime imposé, puis machine et bouteilles amenées à
    ce régime en 45 min de cinématique."""
    U = ref.E4_5_VITESSE_NOEUDS * NOEUD
    p = point_impose(KVLCC2, U)
    m = modele(KVLCC2)
    etat = ar.preparer(m, m.etat_initial(nu=(U, 0, 0, 0, 0, 0)), ordres_fpp(KVLCC2, p.regime), 45 * 60.0, env(KVLCC2))
    return p.regime, etat


@functools.cache
def arret_kvlcc2():
    n_auto, etat = kvlcc2_en_route()
    m = modele(KVLCC2)
    Lpp, _ = dimensions(KVLCC2)
    arriere = -ref.KVLCC2_ARRIERE_TOUTE_TR_MIN * TR_MIN
    serie = ar.simuler(m, etat, [(0.0, ordres_fpp(KVLCC2, arriere))], 90 * 60.0, env(KVLCC2), arret=arret_u_nul,
                       sonder_tous=5, essai="arrêt d'urgence KVLCC2", U0=etat.nu[0], Lpp=Lpp)
    a = ar.mesurer_arret(serie.rec, Lpp)
    t = ar.delai_poussee_arriere(serie, arriere)
    fourchette = None if t is None else ref.fourchette_circ1053("vlcc", float(etat.nu[0]), t, Lpp)
    return serie, a, t, fourchette


def essai_E4_5():
    n_auto, etat = kvlcc2_en_route()
    s = ar.simuler(modele(KVLCC2), etat, [(0.0, ordres_fpp(KVLCC2, n_auto))], 1.0, env(KVLCC2), cinematique=True)
    n0 = float(s.n_P[0, 0])
    serie, a, t, fourchette = arret_kvlcc2()
    course = a.en_L(a.course)
    mesures = [
        Mesure("départ établi : régime réel après 45 min", f"{_n(n0 / TR_MIN, 2)} tr/min",
               f"{_n(n_auto / TR_MIN, 2)} tr/min", "±0,5 %", dans(n0, n_auto, 0.005)),
        Mesure("course d'arrêt (track reach)", _texte_arret(a), f"≤ {_n(ref.COURSE_ARRET_MAX_L, 0)} L",
               "MSC.137(76) § 5.2", a.arrete and course <= ref.COURSE_ARRET_MAX_L, ("E4-5 course", course)),
        Mesure("course d'arrêt, navire de grand déplacement", _texte_arret(a),
               f"≤ {_n(ref.COURSE_ARRET_MAX_GRAND_DEPLACEMENT_L, 0)} L", "MSC.137(76) § 5.2",
               a.arrete and course <= ref.COURSE_ARRET_MAX_GRAND_DEPLACEMENT_L),
        Mesure("abattée à l'arrêt Δψ (hélice à droite en arrière)",
               "—" if a.delta_psi is None else f"{_s(math.degrees(a.delta_psi), 1)}°", "> 0 (sur tribord)", "—",
               a.arrete and a.delta_psi > 0.0),
    ]
    mesures += _mesures_arret(a, t, fourchette)
    return mesures, [Trace("arret_urgence", serie, "manoeuvre", "KVLCC2 : arrêt d'urgence depuis 15,5 nœuds")]


# --- E4-6 : arrêt de la maquette du KVLCC2 (essai libre du NMRI) -------------------------------------------------------
def essai_E4_6():
    Lpp, _ = dimensions(KVLCC2_L7)
    k = math.sqrt(Lpp / ref.E4_6_LONGUEUR_ESSAI)
    U, n_ar = ref.E4_6_VITESSE_ESSAI * k, ref.E4_6_REGIME_ESSAI / k
    p = point_impose(KVLCC2_L7, U, MODULES_HORS_REFERENCE)
    m = modele(KVLCC2_L7, True, MODULES_HORS_REFERENCE)
    serie = ar.simuler(m, p.etat, [(0.0, ordres_fpp(KVLCC2_L7, n_ar))], 300.0, env(KVLCC2_L7), arret=arret_u_nul,
                       essai="arrêt maquette KVLCC2", U0=U, Lpp=Lpp)
    a = ar.mesurer_arret(serie.rec, Lpp)
    c, tol = ref.E4_6_CIBLES, ref.E4_6_TOLERANCE
    x, y = (a.en_L(a.x_s), a.en_L(a.y_s)) if a.arrete else (None, None)
    mesures = [
        Mesure("conditions transposées (Froude)", f"U = {_n(U, 3)} m/s, n = {_n(n_ar, 2)} tr/s"),
        Mesure("avance X/L", _n(x), _n(c["X/L"]), _pc(tol), dans(x, c["X/L"], tol), ("E4-6 X/L", x)),
        Mesure("déviation Y/L", _s(y), _s(c["Y/L"]), _pc(tol), dans(y, c["Y/L"], tol), ("E4-6 Y/L", y)),
        Mesure("temps d'arrêt t_s", "—" if a.t_s is None else f"{_n(a.t_s, 1)} s"),
    ]
    return mesures, [Trace("arret_maquette", serie, "manoeuvre", "Maquette L7 du KVLCC2 : arrêt hélice en arrière")]


# --- E4-7 : arrêt d'urgence du Côte d'Opale -------------------------------------------------------------------------------
@functools.cache
def arret_cote_d_opale():
    """Arrêt d'urgence du Côte d'Opale depuis 22,4 nœuds (pas tout en arrière) : série, arrêt, délai du pas arrière
    établi (90 %), course indicative de Circ.1053 (aussi repris par les fiches des navires)."""
    p = point_cote_d_opale()
    m = modele(COTE_D_OPALE)
    Lpp, _ = dimensions(COTE_D_OPALE)
    serie = ar.simuler(m, p.etat, [(0.0, ordres_levier(COTE_D_OPALE, ref.COTE_D_OPALE_PAS_ARRIERE))], 20 * 60.0, env(COTE_D_OPALE),
                       arret=arret_u_nul, sonder_tous=5, essai="arrêt d'urgence Côte d'Opale", U0=p.etat.nu[0], Lpp=Lpp)
    a = ar.mesurer_arret(serie.rec, Lpp)
    pas = np.mean([serie.rec.actionneur(f"pas_{h}") for h in helices(COTE_D_OPALE)], axis=0)
    t = ar.instant_premier(serie.t, pas <= ref.FRACTION_ARRIERE_ETABLIE * ref.COTE_D_OPALE_PAS_ARRIERE)
    fourchette = None if t is None else ref.fourchette_circ1053("ferry", float(p.etat.nu[0]), t, Lpp)
    return serie, a, t, fourchette


def essai_E4_7():
    serie, a, t, fourchette = arret_cote_d_opale()
    mesures = [
        Mesure("course d'arrêt (track reach)", _texte_arret(a), f"≤ {_n(ref.COURSE_ARRET_MAX_L, 0)} L",
               "MSC.137(76) § 5.2", a.arrete and a.en_L(a.course) <= ref.COURSE_ARRET_MAX_L),
        Mesure("déviation |y_s|/L", "—" if not a.arrete else _n(abs(a.en_L(a.y_s))),
               f"≤ {_n(ref.E4_7_Y_MAX, 1)}", "ESTIME du banc", a.arrete and abs(a.en_L(a.y_s)) <= ref.E4_7_Y_MAX),
    ]
    mesures += _mesures_arret(a, t, fourchette)
    return mesures, [Trace("arret_urgence", serie, "manoeuvre", "Côte d'Opale : arrêt d'urgence, pas tout en arrière")]


# --- E4-8 : machine du KVLCC2 (inversion, moulinet, air de lancement) --------------------------------------------------
def deux_temps_au_repos(navire: str, pression_bar: float | None = None):
    """Navire à deux-temps réversible, stoppé, machine en service sous Stop ; bouteilles à `pression_bar` si elle est donnée."""
    m = modele(navire)
    etat = ar.en_service(m, m.etat_initial(), ordres_fpp(navire, 0.0))
    if pression_bar is not None:
        etat = ar.avec_pression_air(m, etat, pression_bar * ar.BAR)
    return m, etat


def kvlcc2_au_repos(pression_bar: float | None = None):
    return deux_temps_au_repos(KVLCC2, pression_bar)


def essai_E4_8_moulinet():
    n_auto, etat = kvlcc2_en_route()
    serie = ar.simuler(modele(KVLCC2), etat, [(0.0, ordres_fpp(KVLCC2, 0.0))], 120.0, env(KVLCC2), cinematique=True)
    n = serie.n_P[:, 0]
    n_m = float(np.mean(n[serie.t >= 110.0]))
    t = ar.instant_premier(serie.t, n <= n_m + (1.0 - ref.E4_8_FRACTION_CHUTE) * (n[0] - n_m))
    tol = ref.E4_8_TOLERANCE
    mesures = [
        Mesure(f"90 % de la chute ({_n(n[0] / TR_MIN, 1)} → {_n(n_m / TR_MIN, 1)} tr/min)",
               "—" if t is None else f"{_n(t, 1)} s", f"{_n(ref.E4_8_CHUTE_MOULINET_S, 0)} s", _pc(tol),
               dans(t, ref.E4_8_CHUTE_MOULINET_S, tol), ("E4-8 moulinet", t)),
        Mesure("régime de moulinet à 15,5 nœuds", f"{_n(n_m / TR_MIN, 1)} tr/min",
               f"{_n(ref.E4_8_MOULINET_TR_MIN, 0)} tr/min", _pc(tol),
               dans(n_m / TR_MIN, ref.E4_8_MOULINET_TR_MIN, tol)),
    ]
    m, e = kvlcc2_au_repos()
    arriere = ar.simuler(m, e, [(0.0, ordres_fpp(KVLCC2, -ref.KVLCC2_ARRIERE_TOUTE_TR_MIN * TR_MIN))], 240.0,
                         env(KVLCC2), cinematique=True)
    n_fin = float(np.mean(arriere.n_P[arriere.t >= 200.0, 0])) / TR_MIN
    mesures.append(Mesure("au repos, En arrière toute : régime établi", f"{_n(n_fin, 1)} tr/min",
                          f"{_n(-ref.KVLCC2_ARRIERE_TOUTE_TR_MIN, 1)} à {_n(-ref.E4_8_ARRIERE_MIN_TR_MIN, 1)} tr/min",
                          "MAN 90 % MCR ; IACS UR M25 ≥ 70 %",
                          -ref.KVLCC2_ARRIERE_TOUTE_TR_MIN * 1.005 <= n_fin <= -ref.E4_8_ARRIERE_MIN_TR_MIN))
    return mesures, [Trace("moulinet", serie, "machine", "KVLCC2 : Stop à 15,5 nœuds tenus (moulinet)"),
                     Trace("arriere_toute_repos", arriere, "machine", "KVLCC2 au repos : En arrière toute")]


@functools.cache
def lancements(navire: str, pression_bar: float, cycles: int, periode: float = 45.0):
    """Lancements alternés avant et arrière d'un deux-temps, navire stoppé, au cran le plus lent du transmetteur : le
    premier depuis l'arrêt, chacun des suivants inversant la machine en marche. Chutes de pression (bar) des seuls
    lancements tentés, chacune jusqu'au minimum de sa période (un lancement dure plus de 10 s quand la pression baisse)."""
    m, etat = deux_temps_au_repos(navire, pression_bar)
    n_l = float(donnees(navire)["transmetteur"]["positions"][1]["regime_tr_min"]) * TR_MIN
    programme = [(k * periode, ordres_fpp(navire, n_l if k % 2 == 0 else -n_l)) for k in range(cycles)]
    serie = ar.simuler(m, etat, programme, cycles * periode, env(navire), cinematique=True)
    reussites, chutes = [], []
    for k in range(cycles):
        dans_periode = (serie.t >= k * periode) & (serie.t < (k + 1) * periode)
        signe = 1.0 if k % 2 == 0 else -1.0
        reussites.append(bool(np.any(signe * serie.n_P[dans_periode, 0] >= 0.5 * n_l)))
        p = np.asarray(serie.pression)[dans_periode] / ar.BAR
        if p.min() < p[0]:                     # période refusée : aucun air consommé, hors de la moyenne
            chutes.append(float(p[0] - p.min()))
    return serie, reussites, chutes


def lancements_kvlcc2(pression_bar: float, cycles: int, periode: float = 45.0):
    return lancements(KVLCC2, pression_bar, cycles, periode)


def essai_E4_8_air():
    mesures, traces = [], []
    serie, reussites, chutes = lancements_kvlcc2(ref.E4_8_PRESSION_MAX_BAR, ref.E4_8_LANCEMENTS_MIN)
    chute = float(np.mean(chutes)) if chutes else 0.0
    possibles = (ref.E4_8_PRESSION_MAX_BAR - ref.E4_8_PRESSION_MIN_BAR) / chute if chute > 0 else math.inf
    mesures.append(Mesure("lancements alternés réussis depuis 30 bar", f"{sum(reussites)}/{len(reussites)}",
                          f"{ref.E4_8_LANCEMENTS_MIN}/{ref.E4_8_LANCEMENTS_MIN}", "IACS UR M61 Rev.3",
                          all(reussites), ("E4-8 lancements", float(sum(reussites)))))
    mesures.append(Mesure("lancements possibles de 30 à 10 bar", f"{_n(possibles, 1)} ({_n(chute, 2)} bar chacun)",
                          f"≥ {ref.E4_8_LANCEMENTS_MIN}", "IACS UR M61 Rev.3",
                          chute > 0.0 and possibles >= ref.E4_8_LANCEMENTS_MIN, ("E4-8 possibles", possibles)))
    traces.append(Trace("lancements_30bar", serie, "machine", "KVLCC2 : 12 lancements alternés depuis 30 bar"))
    s17, _, _ = lancements_kvlcc2(17.0, 8)
    p = s17.pression / ar.BAR
    alarme = np.array([any(bool(v) for k, v in etats.items() if "alarme" in k.lower()) for etats in s17.machine])
    ok = (bool(np.any(p < ref.E4_8_ALARME_BAR)) and bool(np.any(alarme[p < ref.E4_8_ALARME_BAR - 0.1]))
          and not bool(np.any(alarme[p > ref.E4_8_ALARME_BAR + 0.5])))
    mesures.append(Mesure("alarme de basse pression (lancements depuis 17 bar)",
                          f"pression minimale {_n(float(p.min()), 1)} bar ; alarme {'publiée' if alarme.any() else 'absente'}",
                          f"active sous {_n(ref.E4_8_ALARME_BAR, 0)} bar, absente au-dessus de 15,5 bar",
                          "ESTIME (note J4)", ok))
    m, e = kvlcc2_au_repos(9.0)
    s9 = ar.simuler(m, e, [(0.0, ordres_fpp(KVLCC2, ref.E4_8_REGIME_LANCEMENT_TR_MIN * TR_MIN))], 60.0, env(KVLCC2),
                    cinematique=True)
    n_max = float(np.max(np.abs(s9.n_P[:, 0]))) / TR_MIN
    refus = any(any(bool(v) for k, v in etats.items() if "refus" in k.lower() or "echec" in k.lower())
                for etats in s9.machine)
    mesures.append(Mesure("lancement à 9 bar refusé", f"régime atteint {_n(n_max, 1)} tr/min ; refus "
                                                      f"{'publié' if refus else 'non publié'}",
                          "< 1 tr/min, refus publié", "ESTIME (note J4)", n_max < 1.0 and refus))
    m, e = kvlcc2_au_repos(15.0)
    recharge = ar.simuler(m, e, [(0.0, ordres_fpp(KVLCC2, 0.0))], 40 * 60.0, env(KVLCC2), cinematique=True,
                          sonder_tous=50)
    pr = recharge.pression / ar.BAR
    t = ar.instant_premier(recharge.t, pr >= ref.E4_8_PRESSION_MAX_BAR - 0.05)
    mesures.append(Mesure("recharge 15 → 30 bar (deux compresseurs)", "—" if t is None else f"{_n(t / 60, 1)} min",
                          f"{_n(ref.E4_8_RECHARGE_S[2] / 60, 0)} min", _pc(ref.E4_8_TOLERANCE),
                          dans(t, ref.E4_8_RECHARGE_S[2], ref.E4_8_TOLERANCE)))
    mesures.append(Mesure("pression maximale (arrêt des compresseurs)", f"{_n(float(pr.max()), 2)} bar",
                          f"≤ {_n(ref.E4_8_PRESSION_MAX_BAR + 0.05, 2)} bar", "—",
                          float(pr.max()) <= ref.E4_8_PRESSION_MAX_BAR + 0.05))
    traces.append(Trace("recharge_air", recharge, "machine", "KVLCC2 : recharge des bouteilles de 15 à 30 bar"))
    return mesures, traces


def essai_E4_8_montee():
    m = modele(KVLCC2)
    n_auto, _ = kvlcc2_en_route()
    n90, n100 = ref.KVLCC2_ARRIERE_TOUTE_TR_MIN * TR_MIN, ref.KVLCC2_REGIME_MCR_TR_MIN * TR_MIN
    U = ref.E4_5_VITESSE_NOEUDS * NOEUD * n90 / n_auto
    etat = ar.preparer(m, m.etat_initial(nu=(U, 0, 0, 0, 0, 0)), ordres_fpp(KVLCC2, n90), 15 * 60.0, env(KVLCC2))
    serie = ar.simuler(m, etat, [(0.0, ordres_fpp(KVLCC2, n100))], 45 * 60.0, env(KVLCC2), cinematique=True,
                       sonder_tous=50)
    n = serie.n_P[:, 0]
    t = ar.instant_premier(serie.t, n >= ref.E4_8_FRACTION_MONTEE * n100)
    mesures = [
        Mesure("départ à 90 % du régime MCR", f"{_n(n[0] / TR_MIN, 2)} tr/min", f"{_n(n90 / TR_MIN, 1)} tr/min", "±1 %",
               abs(n[0] - n90) <= 0.01 * n90),
        Mesure("90 → 100 % du régime MCR (99,5 % atteint)",
               f"non atteint en 45 min ({_n(n[-1] / TR_MIN, 1)} tr/min)" if t is None else f"{_n(t / 60, 1)} min",
               f"{_n(ref.E4_8_MONTEE_90_100_S / 60, 0)} min", _pc(ref.E4_8_TOLERANCE),
               dans(t, ref.E4_8_MONTEE_90_100_S, ref.E4_8_TOLERANCE), ("E4-8 montee", float(n[-1]) / TR_MIN)),
    ]
    return mesures, [Trace("montee_en_charge", serie, "machine", "KVLCC2 : montée en charge de 90 à 100 % du régime")]


# --- E4-9 : évitage sur place --------------------------------------------------------------------------------------------
@functools.cache
def evitage_propulseurs(navire: str) -> ar.EvitageJ4:
    """Évitage sur place, propulseurs à fond : pas fixe, hélices stoppées ; pas variable, pas nul établi, mode manœuvre et
    propulseurs mis en service au départ (aussi repris par les fiches des navires)."""
    m, e = modele(navire), env(navire)
    if a_pas_variable(donnees(navire)):
        etat = ar.preparer(m, m.etat_initial(), ordres_levier(navire, 0.0), 300.0, e)
        return ar.evitage(m, etat, {**ordres_levier(navire, 0.0), **propulseurs_en_service(m, 1.0, navire)}, 600.0, e)
    ordres = {**ordres_fpp(navire, 0.0), **{f"propulseur_{p}": 1.0 for p in propulseurs(navire)}}
    return ar.evitage(m, m.etat_initial(), ordres, 600.0, e)


@functools.cache
def evitage_cas(cas: str) -> tuple[ar.EvitageJ4, str]:
    """Évitage sur place E4-9 (« ferry_propulseur », « cote_d_opale_propulseurs », « cote_d_opale_helices_opposees ») et son titre."""
    if cas == "ferry_propulseur":
        return evitage_propulseurs(FERRY), "Ferry d'Hiroshima : évitage au propulseur d'étrave, hélices stoppées"
    if cas == "cote_d_opale_propulseurs":
        return (evitage_propulseurs(COTE_D_OPALE),
                "Côte d'Opale : évitage aux trois propulseurs mis en service en mode manœuvre, pas nul")
    m = modele(COTE_D_OPALE)
    etat = ar.preparer(m, m.etat_initial(), ordres_levier(COTE_D_OPALE, 0.0), 300.0, env(COTE_D_OPALE))
    ordres = {**ordres_levier(COTE_D_OPALE, {"babord": 0.3, "tribord": -0.3}), **propulseurs_en_service(m, 1.0)}
    return (ar.evitage(m, etat, ordres, 600.0, env(COTE_D_OPALE)),
            "Côte d'Opale : évitage aux propulseurs mis en service et hélices opposées (±0,3), mode manœuvre")


def essai_E4_9(cas: str):
    e, titre = evitage_cas(cas)
    mesures = [
        Mesure("états finis", "oui" if e.fini else "non", "finis", "—", e.fini),
        Mesure("vitesse de giration finale (abattée sur tribord)", f"{_s(e.r_fin_deg_min, 1)} °/min", "> 0", "—",
               e.r_fin_deg_min > 0.0),
        Mesure("variation de r sur la dernière minute", f"{_n(100 * e.variation_derniere_minute, 1)} %",
               f"≤ {_n(100 * ref.E4_9_STABILITE, 0)} %", "ESTIME du banc",
               e.variation_derniere_minute <= ref.E4_9_STABILITE),
        Mesure("cap 90° et 180° atteints", f"{'—' if e.temps_90 is None else _n(e.temps_90, 0)} s et "
                                           f"{'—' if e.temps_180 is None else _n(e.temps_180, 0)} s"),
        Mesure("point de pivot x = −v/r à la fin", "—" if e.x_pivot is None else f"{_n(e.x_pivot, 1)} m"),
        Mesure("vitesse maximale du milieu ; déplacement", f"{_n(e.vitesse_max, 2)} m/s ; {_n(e.deplacement, 0)} m"),
    ]
    return mesures, [Trace(f"evitage_{cas}", e.serie, "manoeuvre", titre)]


# --- E4-13 : crabe du Côte d'Opale en lignes opposées (0.13.1, observation ETDEL) ---------------------------------------
@dataclass(frozen=True)
class Crabe:
    """Relevé d'un essai de crabe : leviers (mode manœuvre), série, vitesses (nœuds) et taux de giration (°/min) à la
    fin, |u| maximal de E4_13_DEBUT_S à la fin (nœuds), poussées par ligne (kN) à la fin."""

    babord: float
    tribord: float
    serie: ar.Serie
    u: float
    v: float
    r: float
    u_max_etabli: float
    poussees: tuple[float, ...]


@functools.cache
def crabe(navire: str, babord: float, tribord: float) -> Crabe:
    """Navire à pas variable stoppé (pas nul établi, `pas_variable_au_repos`), leviers `babord` et `tribord` du mode manœuvre
    donnés à t = 0, barre 0, propulseurs à 0, tenus E4_13_DUREE_S (eau profonde, sans vent ni courant)."""
    etat, _ = pas_variable_au_repos(navire, None, 0.0)
    ordres = ordres_cpp(navire, {"babord": babord, "tribord": tribord})
    serie = ar.simuler(modele(navire), ar.avec_vitesses(etat, 0.0), [(0.0, ordres)], ref.E4_13_DUREE_S, env(navire),
                       sonder_tous=50, essai="crabe")
    nu = serie.rec.nu
    etabli = serie.t >= ref.E4_13_DEBUT_S
    return Crabe(babord, tribord, serie, float(nu[-1, 0]) / NOEUD, float(nu[-1, 1]) / NOEUD,
                 math.degrees(float(nu[-1, 5])) * 60.0, float(np.max(np.abs(nu[etabli, 0]))) / NOEUD,
                 tuple(float(x) / 1000.0 for x in serie.T[-1]))


def crabe_cote_d_opale(babord: float, tribord: float) -> Crabe:
    return crabe(COTE_D_OPALE, babord, tribord)


def essai_E4_13():
    mesures, traces = [], []
    seuil = ref.E4_13_U_MAX_NOEUDS
    for x in ref.E4_13_LEVIERS:
        for babord, tribord in ((x, -x), (-x, x)):
            c = crabe_cote_d_opale(babord, tribord)
            cas = f"bâbord {_s(100 * babord, 0)} %, tribord {_s(100 * tribord, 0)} %"
            mesures += [
                Mesure(f"{cas} : |u| maximal de {_n(ref.E4_13_DEBUT_S / 60, 0)} à {_n(ref.E4_13_DUREE_S / 60, 0)} min",
                       f"{_n(c.u_max_etabli)} nœud", f"< {_n(seuil, 1)} nœud", "observation ETDEL",
                       c.u_max_etabli < seuil),
                Mesure(f"{cas} : v ; r ; poussées à {_n(ref.E4_13_DUREE_S / 60, 0)} min",
                       f"{_s(c.v)} nœud ; {_s(c.r, 1)} °/min ; " + " / ".join(f"{_s(T, 0)}" for T in c.poussees)
                       + " kN"),
            ]
            if babord > 0.0:
                traces.append(Trace(f"crabe_{round(100 * x)}", c.serie, "manoeuvre",
                                    f"Côte d'Opale : crabe, bâbord +{round(100 * x)} %, tribord −{round(100 * x)} %"))
    seule = crabe_cote_d_opale(0.2, 0.0)
    mesures.append(Mesure("bâbord +20 % seul : u à la fin", f"{_s(seule.u)} nœuds",
                          f"> {_n(ref.E4_13_U_MIN_LIGNE_SEULE_NOEUDS, 1)} nœud", "observation ETDEL",
                          seule.u > ref.E4_13_U_MIN_LIGNE_SEULE_NOEUDS))
    return mesures, traces


# --- E4-10 : pas variable et modes du Côte d'Opale ---------------------------------------------------------------------
def p_d_max() -> float:
    return float(donnees(COTE_D_OPALE)["helices"][0]["P_D_max"])


def regime_nominal() -> float:
    return float(donnees(COTE_D_OPALE)["helices"][0]["regime_tr_min"]) * TR_MIN


@functools.cache
def pas_variable_au_repos(navire: str, mode: str | None, pas: float):
    """Navire à pas variable stoppé, machine établie sous ce levier (et ce mode, s'il est donné) : état et ordres."""
    m = modele(navire)
    ordres = ordres_levier(navire, pas)
    if mode is not None:
        ordres.update(ar.ordres_mode(m, helices(navire), mode))
    return ar.preparer(m, m.etat_initial(), ordres, 300.0, env(navire)), ordres


def duree_palier_combinateur() -> float:
    """Durée (s) d'un palier de levier en combiné : temps du programme de charge de la fiche de sa première fraction à
    1,0 (MaK VM 43 C Project Guide – Propulsion, 08.2012, § 2.4 p. 10 : combinateur 1 → 2 en 50 s, 2 → 5 en 180 s), plus
    une marge de 3 × tau_charge (ESTIME du banc : l'enveloppe, qui rejoint la charge en exponentielle de constante
    tau_charge, a fait 95 % de sa course 3 tau après la fin de la rampe). Essai mis en accord avec la loi sourcée :
    l'ancien palier de 90 s ne passait que parce que l'enveloppe partait 0,18 trop haut (0,265 au lieu de 0,085 au Stop)."""
    mach = donnees(COTE_D_OPALE)["machine"]["dynamique"]
    return float(sum(mach["programme_charge_durees_s"])) + 3.0 * float(mach["tau_charge_s"])


def cote_d_opale_au_repos(mode: str | None, pas: float):
    return pas_variable_au_repos(COTE_D_OPALE, mode, pas)


@functools.cache
def cote_d_opale_avant_toute(noeuds: float, mode: str | None = None):
    m = modele(COTE_D_OPALE)
    etat = m.etat_initial()
    etat.nu[0] = noeuds * NOEUD
    ordres = ordres_levier(COTE_D_OPALE, 1.0)
    if mode is not None:
        ordres.update(ar.ordres_mode(m, helices(COTE_D_OPALE), mode))
    return ar.preparer(m, etat, ordres, 300.0, env(COTE_D_OPALE)), ordres


def pas_reel(serie: ar.Serie, navire: str = COTE_D_OPALE) -> np.ndarray:
    return np.mean([serie.rec.actionneur(f"pas_{h}") for h in helices(navire)], axis=0)


def vitesses_pas_libres(t: np.ndarray, P: np.ndarray, lim: np.ndarray, borne: np.ndarray, ordre: float,
                        marge: float = ref.E4_10_MARGE_BORNE) -> tuple[np.ndarray, float]:
    """Vitesses du pas (|Δpas|/Δt, fraction de P_D_max par seconde) entre deux échantillons où il n'est ni borné par le
    limiteur de charge (`lim` vrai, `borne` plus restrictive que l'`ordre` et pas à moins de `marge` d'elle) ni à moins de
    `marge` de l'ordre ; et la durée couverte (s). P, lim, borne : (échantillons, lignes)."""
    signe = 1.0 if ordre > 0.0 else -1.0
    borne_vise = lim & (signe * (ordre - borne) > 0.0) & (np.abs(P - borne) <= marge)
    libre = ~borne_vise & (np.abs(P - ordre) > marge)
    deux = libre[:-1] & libre[1:]
    dt = np.diff(t)
    return (np.abs(np.diff(P, axis=0)) / dt[:, None])[deux], float(np.sum(dt[:, None] * deux) / P.shape[1])


def _sens_E4_10(serie: ar.Serie, debut: float, signe: float, sens: str):
    """Un sens d'E4-10 : ordre ±100 % (`signe`) donné à `debut` et tenu E4_10_ETABLISSEMENT_S. Rend les mesures et, pour
    la symétrie, (pas nul, |pas| ≥ FRACTION_BUTEE, |pas| extrême) ; instants en s depuis l'ordre, None si non atteint."""
    k = (serie.t >= debut - 1e-9) & (serie.t <= debut + ref.E4_10_ETABLISSEMENT_S + 1e-9)
    t = serie.t[k] - debut
    P = np.column_stack([serie.rec.actionneur(f"pas_{h}") for h in helices(COTE_D_OPALE)])[k]   # pas réel de chaque ligne
    sondes = [x for x, garder in zip(serie.limiteur, k) if garder]
    lim = np.array([[h["limite_charge"] for h in x] for x in sondes])
    haut = np.array([[h["pas_limite"] for h in x] for x in sondes])
    bas = np.array([[h["pas_limite_arriere"] for h in x] for x in sondes])
    ordre = ref.COTE_D_OPALE_PAS_ARRIERE if signe < 0 else 1.0     # § 5.4 : levier ±100 % → pas ±P_D_max
    v, libre = vitesses_pas_libres(t, P, lim, bas if signe < 0 else haut, ordre)
    v = v * p_d_max()                                         # P/D par seconde
    v_ref = ref.COTE_D_OPALE_VITESSE_PAS_P_D_S
    ecart = None if v.size == 0 else float(np.max(np.abs(v - v_ref))) / v_ref
    depasse = float(np.max(np.maximum(np.maximum(P - haut, bas - P), 0.0)))
    n = serie.n_P[k] / regime_nominal()
    n_min, n_max = float(np.min(n)), float(np.max(n))
    p = np.mean(P, axis=1)
    t_nul = ar.instant_premier(t, signe * p >= 0.0)
    t_butee = ar.instant_premier(t, signe * p >= ref.FRACTION_BUTEE * abs(ordre))
    i_ext = int(np.argmax(signe * p))
    u_fin = float(serie.rec.nu[k][-1, 0]) / NOEUD
    mesures = [
        Mesure(f"{sens} : vitesse du pas hors limiteur (sur {_n(libre, 1)} s)",
               "aucun instant libre" if v.size == 0 else f"{_n(float(np.min(v)), 4)} à {_n(float(np.max(v)), 4)} P/D/s",
               f"{_n(v_ref, 2)} P/D/s", _pc(ref.E4_10_TOLERANCE), ecart is not None and ecart <= ref.E4_10_TOLERANCE),
        Mesure(f"{sens} : pas réel au-delà de la borne du limiteur (au plus)", _n(depasse, 4)),
        Mesure(f"{sens} : régime de ligne minimal", f"{_n(100 * n_min, 1)} %",
               f"≥ {_n(100 * (1 - ref.E4_10_ECART_MANOEUVRE), 0)} %", "régime tenu", n_min >= 1.0 - ref.E4_10_ECART_MANOEUVRE),
        Mesure(f"{sens} : régime de ligne maximal", f"{_n(100 * n_max, 1)} %",
               f"≤ {_n(100 * (1 + ref.E4_10_ECART_MANOEUVRE), 0)} %", "régime tenu", n_max <= 1.0 + ref.E4_10_ECART_MANOEUVRE),
        Mesure(f"{sens} : pas le plus extrême atteint ; instant", f"{_s(float(p[i_ext]), 3)} ; {_n(float(t[i_ext]), 1)} s"),
        Mesure(f"{sens} : pas nul ; pas ≥ {_n(ref.FRACTION_BUTEE, 3)} en valeur absolue",
               f"{_n(t_nul, 1)} s ; " + (f"non atteint en {_n(ref.E4_10_ETABLISSEMENT_S, 0)} s" if t_butee is None
                                         else f"{_n(t_butee, 1)} s")),
        Mesure(f"{sens} : vitesse à {_n(ref.E4_10_ETABLISSEMENT_S, 0)} s", f"{_s(u_fin, 2)} nœuds"),
    ]
    return mesures, (t_nul, t_butee, abs(float(p[i_ext])))


def essai_E4_10_avant_arriere():
    """§ 5.13 : navire libre, mode manœuvre, depuis la vitesse d'essai : En avant toute établi → En arrière toute, puis En
    arrière toute établi → En avant toute, chaque marche tenue E4_10_ETABLISSEMENT_S. Le pas suit l'ordre à la vitesse de
    la fiche tant que le limiteur de charge (§ 5.4) ne le borne pas, régime tenu, mêmes temps et mêmes bornes dans les
    deux sens, ±P_D_max atteint en marche établie."""
    d = ref.E4_10_ETABLISSEMENT_S
    programme = [(0.0, ordres_levier(COTE_D_OPALE, 1.0)), (d, ordres_levier(COTE_D_OPALE, ref.COTE_D_OPALE_PAS_ARRIERE)),
                 (2 * d, ordres_levier(COTE_D_OPALE, 1.0))]
    serie = ar.simuler(modele(COTE_D_OPALE), point_cote_d_opale().etat, programme, 3 * d, env(COTE_D_OPALE), sonder_tous=5,
                       essai="E4-10")
    u = serie.rec.nu[:, 0] / NOEUD
    p = pas_reel(serie)
    mesures = [Mesure("états finis", "oui" if fini(serie) else "non", "finis", "—", fini(serie))]
    for debut, nom, butee in ((d, "En avant toute", 1.0), (2 * d, "En arrière toute", ref.COTE_D_OPALE_PAS_ARRIERE)):
        i = int(np.searchsorted(serie.t, debut - 1e-9))         # échantillon à l'ordre suivant, avant son effet
        minute = (serie.t >= debut - 60.0) & (serie.t < debut - 1e-9)
        mesures += [
            Mesure(f"{nom} établi : vitesse ; variation sur la dernière minute",
                   f"{_s(float(u[i]), 2)} nœuds ; {_n(float(np.ptp(u[minute])), 3)} nœud"),
            Mesure(f"{nom} établi : pas (fraction de P_D_max)", _s(float(p[i]), 3),
                   f"{'≥' if butee > 0 else '≤'} {_s(ref.FRACTION_BUTEE * butee, 3)}", "§ 5.13 et § 5.4",
                   butee * float(p[i]) >= ref.FRACTION_BUTEE),
        ]
    aller, (nul_1, butee_1, ext_1) = _sens_E4_10(serie, d, -1.0, "avant → arrière")
    retour, (nul_2, butee_2, ext_2) = _sens_E4_10(serie, 2 * d, 1.0, "arrière → avant")
    tol = ref.E4_10_SYMETRIE
    mesures += aller + retour + [
        Mesure("symétrie : pas nul (arrière → avant rapporté à avant → arrière)", f"{_n(nul_2, 1)} s",
               f"{_n(nul_1, 1)} s", _pc(tol), nul_1 is not None and dans(nul_2, nul_1, tol)),
        # Relevé seulement (décision d'ETDEL, 12/11/2026) : le limiteur ne laisse atteindre 0,98 qu'une fois le navire
        # lancé, et la coque ne reprend pas sa vitesse de même en avant et en arrière (§ 5.3, k_A).
        Mesure(f"symétrie : pas ≥ {_n(ref.FRACTION_BUTEE, 3)} en valeur absolue (relevé)",
               "non atteint" if butee_2 is None else f"{_n(butee_2, 1)} s", "non atteint" if butee_1 is None else f"{_n(butee_1, 1)} s",
               "—", None),
        Mesure("symétrie : pas le plus extrême atteint, en valeur absolue", _n(ext_2, 3), _n(ext_1, 3), _pc(tol), dans(ext_2, ext_1, tol)),
    ]
    return mesures, [Trace("avant_arriere", serie, "machine", "Côte d'Opale, navire libre, mode manœuvre : En avant toute "
                           "établi → En arrière toute établi → En avant toute")]


def essai_E4_10_modes():
    mesures, traces = [], []
    for mode in ("manoeuvre", "combine"):
        etat, ordres = cote_d_opale_au_repos(mode, 1.0)
        serie = ar.simuler(modele(COTE_D_OPALE), etat, [(0.0, ordres)], 120.0, env(COTE_D_OPALE), cinematique=True,
                           sonder_tous=25)
        n = serie.n_P / regime_nominal()
        p = pas_reel(serie)
        libelle = "manœuvre" if mode == "manoeuvre" else "combiné"
        mesures += [
            Mesure(f"point fixe, mode {libelle}, En avant toute : régime de ligne",
                   f"{_n(100 * float(np.min(n)), 1)} à {_n(100 * float(np.max(n)), 1)} %", "100 %", "±1 %",
                   float(np.max(np.abs(n - 1.0))) <= 0.01 and float(np.min(n)) >= ref.E4_10_REGIME_MIN_COMBINE),
            Mesure(f"point fixe, mode {libelle} : pas réduit par la régulation de charge", _n(float(p[-1]), 3),
                   "< 0,995", "—", float(p[-1]) < 0.995),
        ]
    # Combinateur : paliers de levier, régime minimal de 70 %.
    etat, ordres = cote_d_opale_au_repos("combine", 0.0)
    paliers = (0.0, 0.3, 0.6, 1.0, 0.0, -0.3, ref.COTE_D_OPALE_PAS_ARRIERE, 0.0)
    palier = duree_palier_combinateur()
    programme = [(palier * k, {**ordres, **ordres_levier(COTE_D_OPALE, p)}) for k, p in enumerate(paliers)]
    serie = ar.simuler(modele(COTE_D_OPALE), etat, programme, palier * len(paliers), env(COTE_D_OPALE), cinematique=True,
                       sonder_tous=5)
    n = np.min(serie.n_P, axis=1) / regime_nominal()
    fins = [float(n[np.flatnonzero(serie.t < palier * (k + 1))[-1]]) for k in range(len(paliers))]
    seuil = ref.E4_10_REGIME_MIN_COMBINE
    mesures += [
        Mesure("combinateur : régime en fin de palier (minimum)", f"{_n(100 * min(fins), 2)} %",
               f"≥ {_n(100 * seuil, 0)} %", "MaK VM 43 C § 4", min(fins) >= seuil - 1e-3),
        Mesure("combinateur : régime minimal transitoire", f"{_n(100 * float(np.min(n)), 2)} %",
               f"≥ {_n(100 * (seuil - ref.E4_10_ECART_TRANSITOIRE_COMBINE), 0)} %", "transitoire de 1 %",
               float(np.min(n)) >= seuil - ref.E4_10_ECART_TRANSITOIRE_COMBINE),
        Mesure("combinateur, En avant toute : régime en fin de palier", f"{_n(100 * fins[3], 2)} %", "≥ 99 %", "—",
               fins[3] >= 0.99),
    ]
    traces.append(Trace("combinateur", serie, "machine", "Côte d'Opale, mode combiné : paliers de levier au repos"))
    # Mode manœuvre : régime tenu quand le pas passe de 0 à 1.
    etat, ordres = cote_d_opale_au_repos("manoeuvre", 0.0)
    serie = ar.simuler(modele(COTE_D_OPALE), etat, [(0.0, {**ordres, **ordres_levier(COTE_D_OPALE, 1.0)})], 60.0, env(COTE_D_OPALE),
                       cinematique=True)
    n0 = regime_nominal()
    ecart = np.abs(serie.n_P - n0) / n0
    e_max = float(np.max(ecart))
    i_max = int(np.argmax(np.max(ecart, axis=1)))
    hors = np.flatnonzero(np.max(ecart[i_max:], axis=1) > 0.01)
    retour = 0.0 if hors.size == 0 else float(serie.t[i_max + int(hors[-1])] - serie.t[i_max])
    mesures += [
        Mesure("mode manœuvre, pas 0 → 1 : écart de régime maximal", f"{_n(100 * e_max, 1)} %",
               f"≤ {_n(100 * ref.E4_10_ECART_MANOEUVRE, 0)} %", "IACS UR M3 (cible)", e_max <= ref.E4_10_ECART_MANOEUVRE),
        Mesure("mode manœuvre : retour à ±1 %", f"{_n(retour, 1)} s", f"{_n(ref.E4_10_RETOUR_MANOEUVRE_S, 0)} s",
               f"+{_n(100 * ref.E4_10_TOLERANCE, 0)} %",
               retour <= ref.E4_10_RETOUR_MANOEUVRE_S * (1.0 + ref.E4_10_TOLERANCE)),
    ]
    traces.append(Trace("mode_manoeuvre", serie, "machine", "Côte d'Opale, mode manœuvre : pas de 0 à 1 au repos"))
    # Décharge normale (mode combiné seulement, § 5.4) : de la butée avant au pas nul.
    etat, ordres = cote_d_opale_avant_toute(ref.E4_10_VITESSE_EN_ROUTE_NOEUDS, "combine")
    serie = ar.simuler(modele(COTE_D_OPALE), etat, [(0.0, {**ordres, **ordres_levier(COTE_D_OPALE, 0.0)})], 60.0, env(COTE_D_OPALE),
                       cinematique=True)
    p = pas_reel(serie)
    t = ar.instant_premier(serie.t, np.abs(p) <= 0.005)
    mesures.append(Mesure(f"décharge normale, butée avant ({_n(float(p[0]), 3)}) → pas nul",
                          "—" if t is None else f"{_n(t, 1)} s", f"≥ {_n(ref.E4_10_DECHARGE_MIN_S, 0)} s",
                          f"−{_n(100 * ref.E4_10_TOLERANCE, 0)} %",
                          float(p[0]) >= 0.995 and t is not None
                          and t >= ref.E4_10_DECHARGE_MIN_S * (1.0 - ref.E4_10_TOLERANCE)))
    # Régulation de charge en giration (route libre, modèle dynamique).
    m = modele(COTE_D_OPALE)
    etat = m.etat_initial()
    etat.nu[0] = ref.E1_VITESSE_NOEUDS * NOEUD
    ordres = ordres_levier(COTE_D_OPALE, 0.942)
    etat = ar.preparer(m, etat, ordres, 300.0, env(COTE_D_OPALE))
    serie = ar.simuler(m, etat, [(0.0, ordres), (100.0, ordres_levier(COTE_D_OPALE, 0.942, barre=math.radians(35.0)))],
                       500.0, env(COTE_D_OPALE), sonder_tous=10)
    n = serie.n_P / regime_nominal()
    mesures.append(Mesure("giration 35° à 22,4 nœuds : régime de ligne minimal", f"{_n(100 * float(np.min(n)), 1)} %",
                          "≥ 98 %", "—", float(np.min(n)) >= 0.98))
    traces.append(Trace("giration_regulation", serie, "manoeuvre",
                        "Côte d'Opale : giration 35° à 22,4 nœuds, régulation de charge"))
    return mesures, traces


# --- E4-11 : marche arrière en route libre ----------------------------------------------------------------------------
def essai_E4_11(navire: str):
    m, e = modele(navire), env(navire)
    if navire == KVLCC2:
        etat = ar.en_service(m, m.etat_initial(), ordres_fpp(KVLCC2, 0.0))
        ordres, duree, texte = ordres_fpp(KVLCC2, -ref.KVLCC2_ARRIERE_TOUTE_TR_MIN * TR_MIN), 3600.0, "−68,7 tr/min"
    elif navire == FERRY:
        etat = ar.en_service(m, m.etat_initial(), ordres_fpp(FERRY, 0.0))
        ordres, duree, texte = ordres_fpp(FERRY, -ref.FERRY_ARRIERE_TOUTE_TR_MIN * TR_MIN), 1200.0, "−134,7 tr/min"
    elif navire == PECHE:
        etat = ar.en_service(m, m.etat_initial(), ordres_fpp(PECHE, 0.0))
        n = -chalutier_arriere_toute()
        ordres, duree, texte = ordres_fpp(PECHE, n * TR_MIN), 600.0, f"{_s(n, 1)} tr/min"
    else:
        etat = ar.preparer(m, m.etat_initial(), ordres_levier(COTE_D_OPALE, 0.0), 300.0, e)
        ordres, duree, texte = ordres_levier(COTE_D_OPALE, ref.COTE_D_OPALE_PAS_ARRIERE), 1200.0, "pas −1,0"
    s = ar.simuler(m, etat, [(0.0, ordres)], duree, e, sonder_tous=10, essai="marche arrière")
    rec = s.rec
    u = rec.nu[:, 0]
    i2 = int(np.searchsorted(rec.t, rec.t[-1] - 120.0))
    u_point = float((u[-1] - u[i2]) / (rec.t[-1] - rec.t[i2]))
    mesures = [
        Mesure("états finis", "oui" if fini(s) else "non", "finis", "—", fini(s)),
        Mesure("vitesse établie en arrière", f"{_s(float(u[-1]) / NOEUD, 2)} nœuds", "< 0", "—", float(u[-1]) < 0.0),
        Mesure("u̇ moyen sur les 2 dernières minutes", f"{u_point:+.1e} m/s²".replace("-", "−"), "≤ 10⁻⁴ m/s²",
               "ESTIME du banc", abs(u_point) <= 1e-4),
        Mesure("abattée Δψ ; r final", f"{_s(math.degrees(float(rec.psi[-1] - rec.psi[0])), 1)}° ; "
                                       f"{_s(math.degrees(float(rec.nu[-1, 5])) * 60, 2)} °/min"),
        Mesure("régime final", " / ".join(f"{_n(x / TR_MIN, 1)}" for x in s.n_P[-1]) + " tr/min"),
    ]
    if navire == COTE_D_OPALE:
        p_fin = float(pas_reel(s)[-1])
        mesures.append(Mesure("pas en marche arrière établie (fraction de P_D_max)", _s(p_fin, 3),
                              f"≤ {_s(ref.FRACTION_BUTEE * ref.COTE_D_OPALE_PAS_ARRIERE, 3)}", "§ 5.13 et § 5.4",
                              p_fin <= ref.FRACTION_BUTEE * ref.COTE_D_OPALE_PAS_ARRIERE))
    if navire == KVLCC2:
        quart = s.t >= 0.75 * s.t[-1]
        n_q = float(np.max(s.n_P[quart, 0])) / TR_MIN
        mesures.append(Mesure("régime arrière sur le dernier quart (au plus lent)", f"{_n(n_q, 1)} tr/min",
                              f"≤ {_n(-ref.E4_8_ARRIERE_MIN_TR_MIN, 1)} tr/min", "IACS UR M25 Rev.3",
                              n_q <= -ref.E4_8_ARRIERE_MIN_TR_MIN))
    return mesures, [Trace("marche_arriere", s, "manoeuvre", f"Marche arrière depuis l'arrêt, {texte}")]


# --- E4-14 : arrêt d'urgence du chalutier de 16 m (0.18.0) -------------------------------------------------------
def chalutier_arriere_toute() -> float:
    """Régime d'En arrière toute du chalutier (tr/min, > 0) : regime_min_tr_min de son transmetteur."""
    return -float(donnees(PECHE)["transmetteur"]["regime_min_tr_min"])


@functools.cache
def chalutier_en_route():
    """Chalutier établi à sa vitesse d'essai (9,5 nœuds, En avant toute), machine du navire : régime d'En avant toute
    du transmetteur, puis 2 min de cinématique (machine et barre établies)."""
    U = vitesse_reference(PECHE)
    n = float(donnees(PECHE)["transmetteur"]["regime_max_tr_min"]) * TR_MIN
    m = modele(PECHE)
    etat = ar.preparer(m, m.etat_initial(nu=(U, 0, 0, 0, 0, 0)), ordres_fpp(PECHE, n), 120.0, env(PECHE))
    return n, etat


@functools.cache
def arret_chalutier():
    _, etat = chalutier_en_route()
    Lpp, _ = dimensions(PECHE)
    arriere = -chalutier_arriere_toute() * TR_MIN
    serie = ar.simuler(modele(PECHE), etat, [(0.0, ordres_fpp(PECHE, arriere))], 600.0, env(PECHE),
                       arret=arret_u_nul, sonder_tous=5, essai="arrêt d'urgence du chalutier", U0=etat.nu[0], Lpp=Lpp)
    return serie, ar.mesurer_arret(serie.rec, Lpp), ar.delai_poussee_arriere(serie, arriere)


def essai_E4_14():
    """Arrêt d'urgence du chalutier (En avant toute → En arrière toute) : critère OMI de 15 L pris pour repère (navire
    de moins de 100 m, hors du champ de MSC.137(76)) ; course de 2 L au moins (ESTIME : un navire de 120 t à 9,5 nœuds
    ne s'arrête pas sur place)."""
    serie, a, t = arret_chalutier()
    course = a.en_L(a.course) if a.arrete else math.inf
    mesures = [
        Mesure("états finis", "oui" if fini(serie) else "non", "finis", "—", fini(serie)),
        Mesure("course d'arrêt (track reach)", _texte_arret(a), f"2 à {_n(ref.COURSE_ARRET_MAX_L, 0)} L",
               "repère MSC.137(76) § 5.2 ; ESTIME", a.arrete and 2.0 <= course <= ref.COURSE_ARRET_MAX_L),
        Mesure("poussée arrière établie (90 % du régime)", "—" if t is None else f"{_n(t, 0)} s", "≤ 30 s",
               "ESTIME (inverseur-réducteur)", t is not None and t <= 30.0),
    ]
    mesures += _mesures_arret(a, t, None)
    return mesures, [Trace("arret_urgence", serie, "manoeuvre", "Chalutier : arrêt d'urgence depuis 9,5 nœuds")]


# --- E4-12 : giration au repos amortie (KVLCC2, coque seule) ---------------------------------------------------------
@functools.cache
def giration_au_repos(x_G_nul: bool) -> ar.Serie:
    if x_G_nul:
        d = copy.deepcopy(donnees(KVLCC2))
        d["masse"]["x_G"] = 0.0
        m = modele_depuis_navire(d, desactives=COQUE_SEULE)
    else:
        m = modele(KVLCC2, False, COQUE_SEULE)
    r = math.radians(ref.E4_12_TAUX_DEG_MIN) / 60.0
    return ar.simuler(m, ar.avec_vitesses(m.etat_initial(), 0.0, 0.0, r), (), 40 * 60.0, env(KVLCC2), sonder_tous=50)


def essai_E4_12():
    m = modele(KVLCC2, False, COQUE_SEULE)
    r = math.radians(ref.E4_12_TAUX_DEG_MIN) / 60.0
    N = float(ar.torseur_plan(m, ar.avec_vitesses(m.etat_initial(), 0.0, 0.0, r), Commandes(), env(KVLCC2))[2])
    pur, reel = giration_au_repos(True), giration_au_repos(False)
    t_pur, t_reel = ar.demi_vie_giration(pur), ar.demi_vie_giration(reel)
    tol = ref.E4_12_TOLERANCE
    v_max = float(np.max(np.hypot(reel.rec.nu[:, 0], reel.rec.nu[:, 1])))
    mesures = [
        Mesure("moment de lacet au repos à 10 °/min (coque seule)", f"{_n(N / 1e6, 2)} MN·m",
               f"{_n(ref.E4_12_MOMENT / 1e6, 1)} MN·m", _pc(tol), dans(N, ref.E4_12_MOMENT, tol)),
        Mesure("x_G = 0 : lacet resté pur (|u|, |v| max)", f"{float(np.max(np.abs(pur.rec.nu[:, :2]))):.1e} m/s",
               "0", "10⁻⁹ m/s", float(np.max(np.abs(pur.rec.nu[:, :2]))) <= 1e-9),
        Mesure("x_G = 0 : demi-vie de la giration", "—" if t_pur is None else f"{_n(t_pur / 60, 1)} min",
               f"{_n(ref.E4_12_DEMI_VIE_S / 60, 0)} min", _pc(tol), dans(t_pur, ref.E4_12_DEMI_VIE_S, tol)),
        Mesure(f"x_G réel : demi-vie (dérive maximale {_n(v_max, 3)} m/s)",
               "—" if t_reel is None else f"{_n(t_reel / 60, 1)} min",
               "≤ 1,2 × lacet pur", "ESTIME du banc",
               t_reel is not None and (t_pur is None or t_reel <= 1.2 * t_pur)),
    ]
    return mesures, [Trace("giration_repos_xG0", pur, "manoeuvre", "KVLCC2 coque seule au repos, x_G = 0, 10 °/min"),
                     Trace("giration_repos", reel, "manoeuvre", "KVLCC2 coque seule au repos, x_G réel, 10 °/min")]


# --- E4-1 : continuité des efforts (note J4 § 7) ----------------------------------------------------------------------
CONTINUITE_INTERVALLES = 400     # intervalles d'un balayage avant bissection (convention du banc)


def essai_E4_1(navire: str):
    """Efforts (X, Y, N) de tous les modules, barre 0, eau profonde et calme, à régime imposé (pas variable : pas réel
    imposé, « n » est alors le pas en fraction de P_D_max), sur les balayages de la note J4 § 7 : n de +n₀ à −n₀ à u
    fixé, u de +U à −U à n fixé, β sur 360° à U fixé, U vers 0 (U = 0 compris). Aucun saut (`arriere.balayer`), aucun
    effort non fini. U : vitesse d'essai ; n₀ : régime d'autopropulsion à U (pas variable : butée avant)."""
    m, e = modele(navire, True), env(navire)
    Lpp, d = dimensions(navire)
    U = vitesse_reference(navire)
    cpp = a_pas_variable(donnees(navire))
    n0 = 1.0 if cpp else point_impose(navire, U).regime
    n_ar = ref.COTE_D_OPALE_PAS_ARRIERE if cpp else -n0
    taux = ref.E4_12_TAUX_DEG_MIN
    familles, repos = familles_modele(m), m.etat_initial()

    def torseur(n: float, u: float, v: float = 0.0, r: float = 0.0) -> np.ndarray:
        etat = ar.avec_vitesses(repos, u, v, r)
        if cpp:
            etat = ar.avec_actionneurs(m, etat, {f"pas_{h}": n for h in helices(navire)})
        ordres = ordres_cpp(navire, n) if cpp else ordres_fpp(navire, n)
        return ar.torseur_plan(m, etat, Commandes(developper(ordres, familles)), e)

    def derive(n: float, vitesse: float, beta_deg: float, r_deg_min: float = 0.0) -> np.ndarray:
        beta = math.radians(beta_deg)            # β = atan2(−v, u), convention du MMG
        return torseur(n, vitesse * math.cos(beta), -vitesse * math.sin(beta), math.radians(r_deg_min) / 60.0)

    balayages = (
        ("n de +n₀ à −n₀, u = +U", lambda x: torseur(x, U), n0, n_ar),
        ("n de +n₀ à −n₀, u = −U", lambda x: torseur(x, -U), n0, n_ar),
        ("u de +U à −U, n = +n₀", lambda x: torseur(n0, x), U, -U),
        ("u de +U à −U, n = −n₀", lambda x: torseur(n_ar, x), U, -U),
        ("β sur 360° à U, n = +n₀", lambda x: derive(n0, U, x), 0.0, 360.0),
        ("β sur 360° à U/10, n = +n₀", lambda x: derive(n0, 0.1 * U, x), 0.0, 360.0),
        ("U vers 0, β = 0, n = +n₀", lambda x: derive(n0, x, 0.0), U, 0.0),
        ("U vers 0, β = 90°, n = 0", lambda x: derive(0.0, x, 90.0), U, 0.0),
        (f"U vers 0, β = 30°, r = {_n(taux, 0)} °/min, n = −n₀", lambda x: derive(n_ar, x, 30.0, taux), U, 0.0),
    )
    echelles = ar.echelles_efforts(e.masse_volumique_eau, Lpp, d, U)
    mesures = []
    for nom, f, a, b in balayages:
        s = ar.balayer(nom, f, a, b, CONTINUITE_INTERVALLES, echelles)
        valeur = "aucun saut"
        if s.sauts:
            pire = max(s.sauts, key=lambda saut: saut.ecart)
            valeur = f"{len(s.sauts)} saut(s), le plus grand {pire.ecart:.1e} de l'échelle en x = {pire.x:.6g}"
        if s.non_finis:
            valeur += f" ; {len(s.non_finis)} point(s) non fini(s)"
        mesures.append(Mesure(nom, valeur, "continu et fini", "saut ≤ 10⁻⁶ de l'échelle",
                              not s.sauts and not s.non_finis))
    return mesures, []


# --- E4-2 : non-régression J1 au bit près (note J4 § 2.4, § 3.3 et § 7) -----------------------------------------------
def essai_E4_2(navire: str):
    """Essais J1 du navire tel qu'il est et du même navire sans les sections facultatives de J4 ([coque.basse_vitesse]
    et [helices.quatre_quadrants] ôtées : MMG de J1) : même empreinte au bit près (`empreintes`), le poids du MMG valant
    1 et J restant sous J_lim dans tous les essais J1."""
    j1 = copy.deepcopy(donnees(navire))
    j1["coque"].pop("basse_vitesse", None)
    for helice in j1["helices"]:
        helice.pop("quatre_quadrants", None)
    mesures = []
    for variante in ref.VARIANTES.get(navire, {None: None}):
        a, b = (empreintes.empreinte_trajectoires(campagne_j1(navire, ("giration", "zigzag"), journal=lambda _: None,
                                                              variante=variante, donnees=x)) for x in (None, j1))
        ecarts = [x.split(" : ")[0] for x in empreintes.differences(a, b)]
        mesures.append(Mesure("empreinte des essais J1" + ("" if variante is None else f" ({variante})")
                              + " : point d'autopropulsion, girations, zig-zag, tableau",
                              "identique" if not ecarts else f"différente ({', '.join(ecarts)})",
                              "celle du MMG de J1 (sections de J4 ôtées)", "au bit près", not ecarts))
    return mesures, []


# --- Catalogue -----------------------------------------------------------------------------------------------------------
_S_OMI = "OMI MSC.137(76) § 5.2 ; MSC/Circ.1053, appendice 3"
_S_NOTE = "note de construction J4 (§ 3 à 7)"

# --- Navires par estimation (0.26.0, [estimation] : pytheas.outils.estimer_navire) : à la machine du navire ------------
@functools.cache
def en_route_estime(navire: str):
    """État établi à la vitesse d'essai, comme au départ d'un exercice : pas variable, point d'autopropulsion sur le pas ; pas fixe, régime d'autopropulsion,
    puis machine amenée à ce régime par la cinématique (45 min pour un deux-temps et ses bouteilles, 2 min sinon)."""
    d = donnees(navire)
    if a_pas_variable(d):
        return point_pas(navire).etat
    U = vitesse_reference(navire)
    p = point_impose(navire, U)
    m = modele(navire)
    duree = 45 * 60.0 if d["machine"]["dynamique"]["type"] == "deux_temps_reversible" else 120.0
    return ar.preparer(m, m.etat_initial(nu=(U, 0, 0, 0, 0, 0)), ordres_fpp(navire, p.regime), duree, env(navire))


def ordres_arriere_toute(navire: str) -> dict:
    d = donnees(navire)
    if a_pas_variable(d):
        return ordres_levier(navire, ref.COTE_D_OPALE_PAS_ARRIERE)
    return ordres_fpp(navire, float(d["transmetteur"]["regime_min_tr_min"]) * TR_MIN)


@functools.cache
def arret_estime(navire: str):
    etat = en_route_estime(navire)
    Lpp, _ = dimensions(navire)
    serie = ar.simuler(modele(navire), etat, [(0.0, ordres_arriere_toute(navire))], 90 * 60.0, env(navire), arret=arret_u_nul, sonder_tous=5,
                       essai=f"arrêt d'urgence {navire}", U0=etat.nu[0], Lpp=Lpp)
    return serie, ar.mesurer_arret(serie.rec, Lpp)


def essai_arret_estime(navire: str):
    """Arrêt d'urgence (En avant toute → En arrière toute), critère OMI de 15 L, 20 L pour un navire de grand déplacement (MSC.137(76) § 5.2) ; repère pour un navire de moins de 100 m."""
    serie, a = arret_estime(navire)
    d = donnees(navire)["dimensions"]
    grand = float(d["deplacement_volume"]) * 1.025 > ref.GRAND_DEPLACEMENT_T
    limite = ref.COURSE_ARRET_MAX_GRAND_DEPLACEMENT_L if grand else ref.COURSE_ARRET_MAX_L
    course = a.en_L(a.course) if a.arrete else math.inf
    mesures = [Mesure("états finis", "oui" if fini(serie) else "non", "finis", "—", fini(serie)),
               Mesure("course d'arrêt (track reach)", _texte_arret(a), f"≤ {_n(limite, 0)} L", "MSC.137(76) § 5.2", a.arrete and course <= limite)]
    mesures += _mesures_arret(a, None, None)
    return mesures, [Trace("arret_urgence", serie, "manoeuvre", f"{navire} : arrêt d'urgence depuis la vitesse d'essai")]


def essai_arriere_estime(navire: str):
    """Marche arrière établie depuis l'arrêt, En arrière toute."""
    m, e = modele(navire), env(navire)
    d = donnees(navire)
    if a_pas_variable(d):
        etat = ar.preparer(m, m.etat_initial(), ordres_levier(navire, 0.0), 300.0, e)
    else:
        etat = ar.en_service(m, m.etat_initial(), ordres_fpp(navire, 0.0))
    s = ar.simuler(m, etat, [(0.0, ordres_arriere_toute(navire))], 3600.0, e, sonder_tous=10, essai="marche arrière")
    u = s.rec.nu[:, 0]
    return ([Mesure("états finis", "oui" if fini(s) else "non", "finis", "—", fini(s)),
             Mesure("vitesse établie en arrière", f"{_s(float(u[-1]) / NOEUD, 2)} nœuds", "< 0", "—", float(u[-1]) < 0.0),
             Mesure("régime final", " / ".join(f"{_n(x / TR_MIN, 1)}" for x in s.n_P[-1]) + " tr/min")],
            [Trace("marche_arriere", s, "manoeuvre", "Marche arrière depuis l'arrêt, En arrière toute")])


def definitions_estimees(navire: str) -> list[DefinitionEssai]:
    source = "Fiche par estimation, pytheas/outils/estimer_navire.py"
    return [DefinitionEssai(navire, "E4-15", "arret", "Arrêt d'urgence depuis la vitesse d'essai, machine du navire", f"{_S_OMI} ; {source}", lambda: essai_arret_estime(navire)),
            DefinitionEssai(navire, "E4-16", "marche_arriere", "Marche arrière établie (En arrière toute depuis l'arrêt)", source, lambda: essai_arriere_estime(navire))]


DEFINITIONS: tuple[DefinitionEssai, ...] = (
    DefinitionEssai(KVLCC2, "E4-5", "arret", "Arrêt d'urgence (crash stop) depuis 15,5 nœuds, machine du navire",
                    f"{_S_OMI} ; {_S_NOTE}", essai_E4_5),
    DefinitionEssai(KVLCC2, "E4-11", "marche_arriere", "Marche arrière établie (En arrière toute depuis l'arrêt)",
                    f"IACS UR M25 Rev.3 ; {_S_NOTE}", lambda: essai_E4_11(KVLCC2)),
    DefinitionEssai(KVLCC2, "E4-8", "machine", "Inversion, moulinet et En arrière toute au repos",
                    "Mournianakis 2015 ; MAN S80MC-C8.2 ; IACS UR M25 Rev.3 ; " + _S_NOTE, essai_E4_8_moulinet),
    DefinitionEssai(KVLCC2, "E4-8", "machine", "Air de lancement : 12 lancements, alarme, refus, recharge",
                    "IACS UR M61 Rev.3 ; MAN S80MC-C8.2 § 6.03 ; " + _S_NOTE, essai_E4_8_air),
    DefinitionEssai(KVLCC2, "E4-8", "machine", "Montée en charge de 90 à 100 % du régime MCR",
                    "MAN S80MC-C8.2, fig. 16.01.08a ; " + _S_NOTE, essai_E4_8_montee),
    DefinitionEssai(KVLCC2, "E4-3", "basse_vitesse", "Navire stoppé dans un courant de travers",
                    "Yoshimura et al. 2009 (modèle unifié) ; " + _S_NOTE, essai_E4_3),
    DefinitionEssai(KVLCC2, "E4-12", "basse_vitesse", "Giration au repos amortie (coque seule)",
                    "Yoshimura et al. 2009, éq. 10 ; " + _S_NOTE, essai_E4_12),
    DefinitionEssai(KVLCC2_L7, "E4-6", "arret", "Arrêt de la maquette (essai libre du NMRI, transposé en Froude)",
                    "Wang et al. 2018 (essai libre de Tsukada et al. 2017) ; " + _S_NOTE, essai_E4_6),
    DefinitionEssai(FERRY_MAQUETTE, "E4-4", "arret", "Arrêt en crash, loi de régime de la Fig. 6 imposée",
                    "Okuda et al. 2019S, Tableau 6 et Fig. 6", lambda: essai_E4_4("loi")),
    DefinitionEssai(FERRY_MAQUETTE, "E4-4", "arret", "Arrêt en crash, machine de la maquette (loi d'inversion)",
                    "Okuda et al. 2019S, Tableau 6 et Fig. 6", lambda: essai_E4_4("machine")),
    DefinitionEssai(FERRY, "E4-4", "machine", "Loi d'inversion au réel (similitude de Froude)",
                    "Okuda et al. 2019S, Fig. 6 ; " + _S_NOTE, essai_E4_4_inversion_au_reel),
    DefinitionEssai(FERRY, "E4-9", "evitage", "Évitage sur place au propulseur d'étrave",
                    _S_NOTE, lambda: essai_E4_9("ferry_propulseur")),
    DefinitionEssai(FERRY, "E4-11", "marche_arriere", "Marche arrière établie (En arrière toute depuis l'arrêt)",
                    _S_NOTE, lambda: essai_E4_11(FERRY)),
    DefinitionEssai(COTE_D_OPALE, "E4-7", "arret", "Arrêt d'urgence depuis 22,4 nœuds, pas tout en arrière",
                    _S_OMI + " ; " + _S_NOTE, essai_E4_7),
    DefinitionEssai(COTE_D_OPALE, "E4-11", "marche_arriere", "Marche arrière établie (pas −1,0 depuis l'arrêt)",
                    _S_NOTE, lambda: essai_E4_11(COTE_D_OPALE)),
    DefinitionEssai(COTE_D_OPALE, "E4-10", "modes", "Pas variable, navire libre : avant toute ⇄ arrière toute",
                    "§ 5.13 et § 5.4 (décision ETDEL du 11/11/2026) ; mesure ETDEL (pas arrière −1,0) ; " + _S_NOTE,
                    essai_E4_10_avant_arriere),
    DefinitionEssai(COTE_D_OPALE, "E4-10", "modes", "Modes combiné et manœuvre, régulation de charge, décharge",
                    "MaK VM 43 C § 4 ; MaK VM 43 C Propulsion 08.2012 § 2.4 ; IACS UR M3 ; " + _S_NOTE, essai_E4_10_modes),
    DefinitionEssai(COTE_D_OPALE, "E4-9", "evitage", "Évitage sur place aux trois propulseurs",
                    _S_NOTE, lambda: essai_E4_9("cote_d_opale_propulseurs")),
    DefinitionEssai(COTE_D_OPALE, "E4-9", "evitage", "Évitage sur place, propulseurs et hélices opposées",
                    _S_NOTE, lambda: essai_E4_9("cote_d_opale_helices_opposees")),
    DefinitionEssai(COTE_D_OPALE, "E4-13", "crabe", "Crabe en lignes opposées (±20, ±50, ±100 %), mode manœuvre",
                    "observation ETDEL du 28/10/2026 ; " + _S_NOTE, essai_E4_13),
    # 0.18.0 : chalutier côtier de 16 m (navire estimé, navires/peche_chalutier).
    DefinitionEssai(PECHE, "E4-14", "arret", "Arrêt d'urgence du chalutier depuis 9,5 nœuds, machine du navire",
                    _S_OMI + " (repère) ; ESTIME", essai_E4_14),
    DefinitionEssai(PECHE, "E4-11", "marche_arriere", "Marche arrière établie (En arrière toute depuis l'arrêt)",
                    _S_NOTE, lambda: essai_E4_11(PECHE)),
    *(DefinitionEssai(n, "E4-1", "continuite", "Continuité des efforts : balayages de n, u, β et U → 0",
                      _S_NOTE, functools.partial(essai_E4_1, n)) for n in (KVLCC2, FERRY, COTE_D_OPALE, PECHE)),
    *(DefinitionEssai(n, "E4-2", "non_regression", "Non-régression J1 au bit près",
                      _S_NOTE, functools.partial(essai_E4_2, n)) for n in (KVLCC2, KVLCC2_L7, FERRY_MAQUETTE)),
)
GROUPES = tuple(dict.fromkeys(d.groupe for d in DEFINITIONS))


def definitions(navire: str, groupes) -> list[DefinitionEssai]:
    from pytheas.banc_essais import deux_temps, quatre_temps      # E4-17 et E4-18 : importent ce module
    base = definitions_estimees(navire) if "estimation" in donnees(navire) else [d for d in DEFINITIONS if d.navire == navire]
    return [d for d in base + deux_temps.definitions(navire) + quatre_temps.definitions(navire) if d.groupe in groupes]


def executer(d: DefinitionEssai) -> ResultatEssai:
    """Exécute un essai ; une exception le rend « non obtenu » (message consigné), sans arrêter le rapport."""
    import time
    r = ResultatEssai(d.navire, d.cle, d.groupe, d.titre, d.source)
    debut = time.perf_counter()
    try:
        r.mesures, r.traces = d.fonction()
    except Exception as erreur:          # noqa: BLE001 — rapporté tel quel
        r.erreur = f"{type(erreur).__name__} : {erreur}"
    r.duree_s = time.perf_counter() - debut
    for m in r.mesures:
        m.essai = m.essai or d.cle
    return r

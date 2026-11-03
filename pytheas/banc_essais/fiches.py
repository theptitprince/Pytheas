# ETDEL © 2026 — banc d'essais : fiches des navires (jalon J5b), valeurs calculées par le simulateur
"""Fiches des navires joués (jalon J5b) : chaque valeur est calculée par le simulateur, à chaque génération, avec les
fonctions du banc d'essais ; aucune n'est tenue à la main. La mise en page PDF est dans `fiches_pdf`.

    python -m pytheas.banc_essais --fiches [--navire kvlcc2|ferry_hiroshima|ferry_eflexer|peche_chalutier|tous]
        --sortie DOSSIER

Esprit des documents de manœuvrabilité de l'OMI (Rés. A.601(15) : fiche du pilote, affiche de timonerie, livret de
manœuvre ; Rés. MSC.137(76) pour les définitions), sans en reprendre la mise en page. Contenu et conditions :

- identité, dimensions et silhouette : `navire.toml` (sections [dimensions], [masse], [postes_de_vue], [silhouette]) ;
  zone masquée sur l'avant calculée depuis la hauteur d'œil et le franc-bord à l'étrave (droite qui rase l'étrave) ;
- vitesses par position du transmetteur (KVLCC2 : crans) ou du levier (ferries : pourcentages ; E-Flexer : modes
  manœuvre et combiné) : route droite établie (u̇ = 0) du **navire du jeu** (machine du navire, résistance de l'air
  en air calme, 3DDL), actionneurs et machine établis à vitesse tenue (`etablir_actionneurs`) ; en arrière, route
  droite supposée (v = r = 0, les efforts déséquilibrés de l'hélice en arrière sont ignorés) ;
- temps de réponse et d'inversion de la machine : simulations du banc (`arriere.simuler`), machine du navire ;
- girations barre toute (35°, ou barre maximale d'un navire à pas variable) et zig-zags 10°/10° et 20°/20° à la vitesse
  de service : campagne J1 du banc (`campagne.executer`), mêmes valeurs que le rapport du banc ; girations à la vitesse
  de manœuvre : même modèle et même méthode (point d'autopropulsion à cette vitesse, régime ou pas constant) ;
- arrêt d'urgence (En avant toute → En arrière toute) et arrêt en erre (Stop) depuis la vitesse de service, machine du
  navire : essais J4 du banc (E4-5 du KVLCC2, E4-7 de l'E-Flexer) et même méthode pour le ferry d'Hiroshima et le
  chalutier de 16 m (0.18.0, navire à pas fixe : crans du transmetteur comme le KVLCC2, machine à loi d'inversion
  comme le ferry d'Hiroshima) ;
- petits fonds : régime (ou pas) de la vitesse de manœuvre gardé, vitesse établie et giration à h/T = 2 ; 1,5 ; 1,2
  (profondeur uniforme, modules de petits fonds du simulateur, comme les essais J5) ; squat de Barrass tel que calculé
  par le simulateur (`petits_fonds.grandeurs_fond`) selon la vitesse et h/T ;
- vent : non calculé (voir `VENT_NON_CALCULE` et docs/questions_en_attente.md).
"""

from __future__ import annotations

import dataclasses
import datetime as _dt
import math
import time
from dataclasses import dataclass, field

import numpy as np

from pytheas.banc_essais import arriere as ar
from pytheas.banc_essais import campagne as cp
from pytheas.banc_essais import essais_j4 as j4
from pytheas.banc_essais import essais_j5 as j5
from pytheas.banc_essais import references as ref
from pytheas.banc_essais.grandeurs import distance_parcourue, indices_giration
from pytheas.banc_essais.manoeuvres import (
    INDICE_U, NOEUD, PointAutopropulsion, etablir_actionneurs, point_autopropulsion, point_autopropulsion_pas,
    simuler_giration,
)
from pytheas.commun.types import POINTS_CARENE, Commandes
from pytheas.serveur.commandes import developper, familles_modele
from pytheas.serveur.integrateur import evaluer
from pytheas.serveur.navire import modele_depuis_navire
from pytheas.serveur.physique import petits_fonds as pf

KVLCC2, FERRY, EFLEXER = j4.KVLCC2, j4.FERRY, j4.EFLEXER
PECHE = "peche_chalutier"        # 0.18.0 : chalutier côtier de 16 m (navire estimé)
NAVIRES_FICHES = (KVLCC2, FERRY, EFLEXER, PECHE)   # navires joués (les maquettes du banc n'ont pas de fiche)
NAVIRES_ESTIMES = (EFLEXER, PECHE)                 # navires estimés dans leur ensemble
NAVIRES_CRANS = (KVLCC2, PECHE)                    # vitesses par cran du transmetteur (pas fixe)
PARTIES = ("vitesses", "machine", "girations", "zigzags", "arrets", "evitage", "petits_fonds", "squat")
MILLE = 1852.0                   # m, mille marin international (BIPM, brochure SI, 9e édition 2019, tableau 8)
TONNE = 1000.0                   # kg
H_T_FICHE = (2.0, 1.5, 1.2)
H_T_SQUAT = (1.1, 1.2, 1.3, 1.5, 2.0)
LEVIERS_FERRY = (1.00, 0.75, 0.50, 0.25, -0.50, -1.00)
LEVIERS_EFLEXER = (1.00, 0.75, 0.50, 0.25)
LEVIER_MANOEUVRE = 0.50          # vitesse de manœuvre des ferries : levier à 50 % (mode manœuvre pour l'E-Flexer)
POSITION_MANOEUVRE_KVLCC2 = "demi_avant"
SEUILS_ERRE = (0.50, 0.25)       # arrêt en erre : vitesse réduite à 50 % puis à 25 % de la vitesse initiale
DUREE_ERRE_S = {KVLCC2: 75 * 60.0, FERRY: 30 * 60.0, EFLEXER: 30 * 60.0, PECHE: 10 * 60.0}
# SOLAS chapitre V, règle 22.1.1 : la vue de la surface de la mer depuis le poste de conduite ne doit pas être masquée
# sur plus de deux longueurs de navire ou 500 m, la plus petite des deux, sur l'avant, de 10° de part et d'autre.
SOLAS_ZONE_MASQUEE = 500.0
MENTION = ("Valeurs du simulateur Pytheas (navire simulé, zone fictive) : ne pas utiliser pour la navigation.")
VENT_NON_CALCULE = (
    "Vent de travers limite (barre toute ne tenant plus le cap) : non calculé dans cette version. Le calcul demande la "
    "recherche, pour chaque vitesse, d'un équilibre en route droite à barre toute avec le vent comme inconnue ; ses "
    "résultats dépendraient surtout des surfaces au vent, toutes ESTIME. Question consignée pour ETDEL.")


# --- Données d'une fiche ----------------------------------------------------------------------------------------------
@dataclass
class Ligne:
    """Une ligne de tableau (libellé, valeur mise en forme) ; `estime` : valeur ESTIME (marquée sur la fiche)."""

    libelle: str
    valeur: str
    estime: bool = False


@dataclass
class LigneVitesse:
    mode: str                    # « » (crans), « manœuvre » ou « combiné » (E-Flexer)
    position: str                # « En avant toute », « 75 % »…
    ordre: str                   # ordre donné, mis en forme
    regime_tr_min: float         # régime réel établi (moyenne des lignes)
    pas: float | None            # pas réel établi (fraction de P_D_max), navire à pas variable
    vitesse_noeuds: float | None  # None : pas de route établie trouvée
    puissance_kW: float | None
    route_supposee: bool = False  # en arrière : route droite supposée


@dataclass
class Giration:
    titre: str
    vitesse: str                 # « service » ou « manœuvre »
    V0_noeuds: float
    barre_deg: float             # signée (> 0 : tribord)
    avance: float | None         # m
    transfert: float | None      # m
    diametre_tactique: float | None   # m
    t90: float | None            # s
    t180: float | None
    x: np.ndarray                # m le long de la route initiale
    y: np.ndarray                # m vers tribord de la route initiale
    h_T: float = math.inf

    @property
    def sens(self) -> int:
        return 1 if self.barre_deg > 0 else -1


@dataclass
class Arret:
    titre: str
    ordre: str
    V0_noeuds: float
    arrete: bool
    t_s: float | None            # s
    course: float | None         # m, distance parcourue sur la trajectoire (track reach)
    avance: float | None         # m, le long de la route initiale (head reach)
    ecart: float | None          # m, > 0 sur tribord
    delta_psi_deg: float | None
    t: np.ndarray
    x: np.ndarray
    y: np.ndarray
    vitesse_noeuds: np.ndarray
    seuils: list[tuple[str, float | None, float | None, float | None, float | None]] = field(default_factory=list)
    duree_simulee: float = 0.0


@dataclass
class ZigZag:
    angle_deg: int
    sens: int
    V0_noeuds: float
    d1: float | None             # °
    d2: float | None             # °
    t: np.ndarray
    cap_deg: np.ndarray          # écart de cap
    barre_deg: np.ndarray        # barre réelle


@dataclass
class PetitFond:
    h_T: float
    h: float                     # m
    vitesse_noeuds: float | None
    giration: Giration | None


@dataclass
class Fiche:
    navire: str
    nom: str
    type_navire: str
    estime: bool                 # navire estimé dans son ensemble (E-Flexer)
    version: str
    date: str
    parties: tuple[str, ...]
    identite: list[Ligne] = field(default_factory=list)
    dimensions: dict = field(default_factory=dict)        # grandeurs numériques (m, t)
    silhouette: dict = field(default_factory=dict)
    machine: list[Ligne] = field(default_factory=list)
    vitesses: list[LigneVitesse] = field(default_factory=list)
    temps_machine: list[Ligne] = field(default_factory=list)
    gouverne: list[Ligne] = field(default_factory=list)
    propulseurs: list[Ligne] = field(default_factory=list)
    girations: list[Giration] = field(default_factory=list)
    arrets: list[Arret] = field(default_factory=list)
    zigzags: list[ZigZag] = field(default_factory=list)
    petits_fonds: list[PetitFond] = field(default_factory=list)
    conditions_petits_fonds: str = ""
    squat: dict = field(default_factory=dict)
    vent: str = VENT_NON_CALCULE
    conditions: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    references: list[str] = field(default_factory=list)
    references_utiles: list[str] = field(default_factory=list)
    valeurs: dict[str, float] = field(default_factory=dict)  # valeurs chiffrées, pour les essais de concordance
    duree_s: float = 0.0


# --- Mise en forme -----------------------------------------------------------------------------------------------------
def nombre(x: float | None, decimales: int = 1) -> str:
    """Nombre à la française (virgule, signe moins typographique) ; « — » si absent."""
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "—"
    texte = f"{x:.{decimales}f}"
    if float(texte) == 0.0:
        texte = texte.lstrip("-")                   # pas de « −0 »
    return texte.replace(".", ",").replace("-", "−")


def metres(x: float | None) -> str:
    """Distance en mètres et en milles : « 1 135 m (0,61 M) » (0.15.2, décision d'ETDEL : plus d'encablures, des
    milles et décimales de mille)."""
    if x is None or not math.isfinite(x):
        return "—"
    m = f"{abs(x):,.0f}".replace(",", " ")
    return f"{'−' if round(x) < 0 else ''}{m} m ({nombre(abs(x) / MILLE, 2)} M)"


def duree(s: float | None) -> str:
    """Durée en « 6 min 49 s » (ou « 42 s »)."""
    if s is None or not math.isfinite(s):
        return "—"
    m, r = divmod(int(round(s)), 60)
    return f"{m} min {r:02d} s" if m else f"{r} s"


# --- Modèles ------------------------------------------------------------------------------------------------------------
def donnees(navire: str) -> dict:
    return j4.donnees(navire)


def modele_jeu(navire: str):
    """Navire du jeu : machine du navire ([machine.dynamique]), tous modules, 3DDL (`essais_j4.modele`)."""
    return j4.modele(navire)


def modele_banc(navire: str):
    """Modèle de la campagne J1 (`campagne.executer`) : régime (ou pas) imposé, sans les modules absents des valeurs
    publiées (sauf pour un navire essayé sur le modèle complet)."""
    if navire not in _CACHE_BANC:
        hors = () if navire in ref.MODELE_COMPLET else cp.MODULES_HORS_REFERENCE
        _CACHE_BANC[navire] = modele_depuis_navire(ar.regime_impose(donnees(navire)), desactives=hors)
    return _CACHE_BANC[navire]


_CACHE_BANC: dict = {}


def pas_variable(navire: str) -> bool:
    return any(h.get("type") == "CPP" for h in donnees(navire).get("helices", []))


def commandes(modele, ordres: dict) -> Commandes:
    return Commandes(developper(dict(ordres), familles_modele(modele)))


# --- Route droite établie ----------------------------------------------------------------------------------------------
@dataclass
class RouteEtablie:
    u: float                     # m/s (signé)
    etat: object
    ctx: dict
    residu: float                # u̇ (m/s²)


def vitesse_etablie(modele, ordres: dict, env, u_estime: float, en_service: bool = True, dt: float = 0.1,
                    duree_max: float = 2400.0, tolerance: float = 2e-4) -> RouteEtablie | None:
    """Vitesse u (m/s) de la route droite établie sous `ordres` (v = r = 0, barre nulle) : racine de u̇(u), chaque
    évaluation établissant actionneurs et machine à vitesse tenue (`etablir_actionneurs`, pas `dt`, au plus
    `duree_max` s, après mise en service de la machine si `en_service`). Racine cherchée du signe de `u_estime`
    (en arrière si négatif), encadrée puis resserrée par fausse position modifiée (« Illinois ») à `tolerance` près.
    None si aucune vitesse de ce signe n'est tenue (u̇ du mauvais signe dès 0,05 m/s)."""
    s = 1.0 if u_estime >= 0.0 else -1.0
    cmd = commandes(modele, ordres)
    cache: dict[float, tuple[float, object, dict]] = {}

    def g(a: float) -> float:
        if a not in cache:
            etat = modele.etat_initial(nu=(s * a, 0.0, 0.0, 0.0, 0.0, 0.0))
            if en_service:
                etat = ar.en_service(modele, etat, ordres)
            etat = etablir_actionneurs(modele, etat, cmd, env, dt, duree_max)
            derivee, ctx = evaluer(modele, etat, cmd, env)
            cache[a] = (s * float(derivee[INDICE_U]), etat, ctx)
        return cache[a][0]

    a = max(abs(u_estime), 0.3)
    if g(a) > 0.0:
        bas, haut = a, None
        b = a
        for _ in range(30):
            b *= 1.15
            if g(b) <= 0.0:
                haut = b
                break
            bas = b
        if haut is None:
            return None
    else:
        bas, haut = None, a
        b = a
        for _ in range(40):
            b *= 0.85
            if b < 0.05:
                return None
            if g(b) > 0.0:
                bas = b
                break
            haut = b
        if bas is None:
            return None
    f_bas, f_haut = g(bas), g(haut)
    cote = 0
    while haut - bas > tolerance:
        c = (bas * f_haut - haut * f_bas) / (f_haut - f_bas)
        f_c = g(c)
        if f_c == 0.0:
            bas = haut = c
            break
        if f_c > 0.0:
            bas, f_bas = c, f_c
            if cote == -1:
                f_haut *= 0.5
            cote = -1
        else:
            haut, f_haut = c, f_c
            if cote == +1:
                f_bas *= 0.5
            cote = +1
    a = bas if abs(g(bas)) <= abs(g(haut)) else haut
    residu, etat, ctx = cache[a]
    return RouteEtablie(s * a, etat, ctx, s * residu)


def _regime_pas_puissance(ctx: dict) -> tuple[float, float | None, float | None]:
    helices = ctx.get("helices", [])
    if not helices:
        return math.nan, None, None
    n = float(np.mean([h["n_P"] for h in helices]))
    pas = float(np.mean([h["pas"] for h in helices])) if all("pas" in h for h in helices) else None
    if all("puissance" in h for h in helices):
        p = sum(float(h["puissance"]) for h in helices)
    elif all("Q" in h for h in helices):
        p = sum(2.0 * math.pi * float(h["n_P"]) * float(h["Q"]) for h in helices)
    else:
        p = None
    return n, pas, None if p is None else p / 1000.0


# --- Positions de la machine ---------------------------------------------------------------------------------------------
def positions_machine(navire: str) -> list[tuple[str, str, str, dict, float]]:
    """(mode, position, ordre mis en forme, ordres, signe de la marche) de chaque ligne du tableau des vitesses."""
    d = donnees(navire)
    t = d["transmetteur"]
    sortie = []
    if navire in NAVIRES_CRANS:
        for p in list(t["positions"])[1:] + list(t.get("positions_arriere", [])):
            n = float(p["regime_tr_min"])
            sortie.append(("", p["libelle"], f"{nombre(n, 1)} tr/min", j4.ordres_fpp(navire, n * ar.TR_MIN),
                           1.0 if n > 0 else -1.0))
    elif navire == FERRY:
        avant, arriere = float(t["regime_max_tr_min"]), -float(t["regime_min_tr_min"])
        for levier in LEVIERS_FERRY:
            n = levier * (avant if levier > 0 else arriere)
            sortie.append(("", f"{nombre(100 * levier, 0)} %", f"{nombre(n, 1)} tr/min",
                           j4.ordres_fpp(navire, n * ar.TR_MIN), 1.0 if levier > 0 else -1.0))
    else:
        m = modele_jeu(navire)
        for mode, libelle in (("manoeuvre", "manœuvre"), ("combine", "combiné")):
            for levier in LEVIERS_EFLEXER:
                ordres = {**j4.ordres_cpp(navire, levier), **ar.ordres_mode(m, j4.helices(navire), mode)}
                sortie.append((libelle, f"{nombre(100 * levier, 0)} %", f"levier {nombre(100 * levier, 0)} %",
                               ordres, 1.0))
        ordres = {**j4.ordres_cpp(navire, -1.0), **ar.ordres_mode(m, j4.helices(navire), "manoeuvre")}
        sortie.append(("manœuvre", "−100 %", "levier −100 %", ordres, -1.0))
    return sortie


def calculer_vitesses(navire: str, journal=print) -> list[LigneVitesse]:
    m, e = modele_jeu(navire), j4.env(navire)
    lignes: list[LigneVitesse] = []
    estimation = {1.0: j4.vitesse_reference(navire), -1.0: -0.5 * j4.vitesse_reference(navire)}
    for mode, position, ordre, ordres, signe in positions_machine(navire):
        journal(f"    vitesse établie : {mode + ' ' if mode else ''}{position}…")
        route = vitesse_etablie(m, ordres, e, estimation[signe])
        if route is None:
            lignes.append(LigneVitesse(mode, position, ordre, math.nan, None, None, None, signe < 0))
            continue
        estimation[signe] = route.u
        n, pas, p = _regime_pas_puissance(route.ctx)
        lignes.append(LigneVitesse(mode, position, ordre, n / ar.TR_MIN, pas, route.u / NOEUD, p, signe < 0))
    return lignes


# --- Identité et silhouette ----------------------------------------------------------------------------------------------
def zone_masquee(hauteur_oeil: float, x_oeil: float, x_etrave: float, franc_bord_etrave: float) -> float:
    """Longueur (m) de la surface de la mer masquée sur l'avant de l'étrave, dans l'axe : la droite issue de l'œil qui
    rase le haut de l'étrave touche l'eau à D = d·h/(h − f) de l'œil (d : distance horizontale de l'œil à l'étrave)."""
    d = x_etrave - x_oeil
    if hauteur_oeil <= franc_bord_etrave:
        return math.inf
    return d * hauteur_oeil / (hauteur_oeil - franc_bord_etrave) - d


def calculer_identite(f: Fiche) -> None:
    d = donnees(f.navire)
    dim, masse = d["dimensions"], d["masse"]
    vue, sil = d.get("postes_de_vue", {}), d.get("silhouette", {})
    rho = float(masse["masse_volumique_eau"])
    Lpp, B, T = float(dim["Lpp"]), float(dim["B"]), float(dim["d"])
    volume = float(dim["deplacement_volume"])
    L_OA = float(sil.get("L_OA", d.get("vent", {}).get("L_OA", Lpp)))
    fb = float(sil.get("franc_bord", math.nan))
    h_oeil, x_oeil = float(vue.get("hauteur_oeil", math.nan)), float(vue.get("x", math.nan))
    x_etrave = 0.5 * L_OA            # milieu de L_OA au milieu de Lpp (hypothèse de [vent] et [silhouette])
    masque = zone_masquee(h_oeil, x_oeil, x_etrave, fb)
    limite = min(2.0 * L_OA, SOLAS_ZONE_MASQUEE)
    E = f.estime
    f.dimensions = {"Lpp": Lpp, "L_OA": L_OA, "B": B, "T": T, "volume": volume, "deplacement_t": rho * volume / TONNE,
                    "C_b": float(dim["C_b"]), "franc_bord": fb, "hauteur_oeil": h_oeil, "x_oeil": x_oeil,
                    "x_etrave": x_etrave, "zone_masquee": masque, "limite_solas": limite,
                    "GM": float(d.get("roulis", {}).get("GM", math.nan))}
    f.silhouette = {"L_OA": L_OA, "B": B, "T": T, "franc_bord": fb, "chateau_arriere": float(sil["chateau_arriere"]),
                    "chateau_avant": float(sil["chateau_avant"]), "chateau_hauteur": float(sil["chateau_hauteur"]),
                    "x_oeil": x_oeil, "hauteur_oeil": h_oeil, "y_aileron": float(vue.get("y_aileron", 0.5 * B)),
                    "C_b": float(dim["C_b"]), "helices_y": [float(h.get("y_P", 0.0)) for h in d.get("helices", [])],
                    "propulseurs_x": [float(p["x_prime"]) * Lpp for p in d.get("propulseurs", [])],
                    "mat_avant": f.navire == KVLCC2}
    f.valeurs.update({"Lpp": Lpp, "L_OA": L_OA, "B": B, "T": T, "deplacement_t": rho * volume / TONNE,
                      "zone_masquee_m": masque})
    f.identite = [
        Ligne("Longueur hors tout L_OA", f"{nombre(L_OA, 1)} m", E or f.navire == KVLCC2),
        Ligne("Longueur entre perpendiculaires Lpp", f"{nombre(Lpp, 1)} m", E),
        Ligne("Largeur B", f"{nombre(B, 2)} m", E),
        Ligne("Tirant d'eau (avant = arrière, sans assiette)", f"{nombre(T, 2)} m", E),
        Ligne("Déplacement", f"{nombre(rho * volume / TONNE, 0)} t ({nombre(volume, 0)} m³, ρ = {nombre(rho, 0)} kg/m³)",
              E),
        Ligne("Coefficient de bloc C_b", nombre(float(dim["C_b"]), 3), E),
        Ligne("Franc-bord (pont, à l'étrave)", f"{nombre(fb, 1)} m", True),
        Ligne("Hauteur d'œil (au-dessus de la flottaison)", f"{nombre(h_oeil, 1)} m", True),
        Ligne("Œil : distance à l'étrave", f"{nombre(x_etrave - x_oeil, 1)} m", True),
        Ligne("Zone masquée sur l'avant de l'étrave (dans l'axe)",
              f"{metres(masque)} — SOLAS V/22 : ≤ {nombre(limite, 0)} m", True),
    ]
    if math.isfinite(f.dimensions["GM"]):
        f.identite.append(Ligne("Hauteur métacentrique GM", f"{nombre(f.dimensions['GM'], 2)} m", E))


# --- Machine, gouverne, propulseurs --------------------------------------------------------------------------------------
def calculer_machine(f: Fiche, journal=print) -> None:
    navire = f.navire
    d = donnees(navire)
    dyn = d["machine"].get("dynamique", {})
    helices = d["helices"]
    E = f.estime
    if navire == KVLCC2:
        h = helices[0]
        q = h.get("quatre_quadrants", {})
        f.machine = [
            Ligne("Machine", f"diesel lent deux temps réversible, {nombre(dyn['puissance_MCR_kW'], 0)} kW à "
                             f"{nombre(dyn['regime_MCR_tr_min'], 1)} tr/min (MCR)", True),
            Ligne("Hélice", f"une, pas fixe, à droite, D = {nombre(h['D_P'], 2)} m, P/D = {nombre(q.get('P_D'), 3)}"),
            Ligne("Régime minimal ; En arrière toute", f"{nombre(dyn['regime_min_tr_min'], 0)} tr/min ; "
                                                      f"{nombre(-dyn['regime_arriere_max_tr_min'], 1)} tr/min", True),
        ]
    elif navire == PECHE:
        h = helices[0]
        q = h.get("quatre_quadrants", {})
        t = d["transmetteur"]
        f.machine = [
            Ligne("Machine", "diesel et inverseur-réducteur, loi d'inversion : délai "
                             f"{nombre(dyn['delai_s'], 1)} s, pente {nombre(100 * dyn['pente_fraction_s'], 0)} % "
                             "du régime maximal par seconde", True),
            Ligne("Hélice", f"une, pas fixe, à droite, en voûte, D = {nombre(h['D_P'], 2)} m, P/D = "
                            f"{nombre(q.get('P_D'), 3)}", True),
            Ligne("En avant toute ; En arrière toute", f"{nombre(t['regime_max_tr_min'], 0)} tr/min ; "
                                                      f"{nombre(t['regime_min_tr_min'], 1)} tr/min (arbre)", True),
        ]
    elif navire == FERRY:
        h = helices[0]
        f.machine = [
            Ligne("Machine", "deux lignes d'arbres, régime commandé par ligne (loi d'inversion publiée : délai "
                             f"{nombre(dyn['delai_s'], 1)} s, pente {nombre(100 * dyn['pente_fraction_s'], 2)} % "
                             "du régime par seconde)"),
            Ligne("Hélices", f"deux, pas fixe, tournant vers l'extérieur, D = {nombre(h['D_P'], 2)} m, "
                             f"entraxe {nombre(abs(helices[1]['y_P'] - helices[0]['y_P']), 1)} m"),
            Ligne("Levier 100 % ; −100 %", f"{nombre(d['transmetteur']['regime_max_tr_min'], 1)} tr/min ; "
                                          f"{nombre(d['transmetteur']['regime_min_tr_min'], 1)} tr/min", True),
        ]
    else:
        h = helices[0]
        f.machine = [
            Ligne("Machine", f"deux moteurs de {nombre(dyn['puissance_max_kW'], 0)} kW, un par ligne, régime nominal "
                             f"{nombre(dyn['regime_nominal_tr_min'], 2)} tr/min", True),
            Ligne("Hélices", f"deux, pas variable, tournant vers l'extérieur, D = {nombre(h['D_P'], 2)} m, "
                             f"P/D maximal {nombre(h['P_D_max'], 3)}, pas arrière maximal "
                             f"{nombre(100 * h['pas_arriere_max'], 0)} %", True),
            Ligne("Modes", "manœuvre : régime 100 %, levier = pas ; combiné : régime et pas par le combinateur "
                           "(régime 70 % jusqu'à 30 % de levier)", True),
        ]
    if "machine" not in f.parties:
        return
    m, e = modele_jeu(navire), j4.env(navire)
    journal("    temps de réponse de la machine…")
    if navire == KVLCC2:
        n_demi = next(float(p["regime_tr_min"]) for p in d["transmetteur"]["positions"]
                      if p["position"] == POSITION_MANOEUVRE_KVLCC2)
        etat = ar.en_service(m, m.etat_initial(), j4.ordres_fpp(navire, 0.0))
        s = ar.simuler(m, etat, [(0.0, j4.ordres_fpp(navire, n_demi * ar.TR_MIN))], 600.0, e, cinematique=True,
                       sonder_tous=5)
        t90 = ar.instant_premier(s.t, s.n_P[:, 0] >= 0.9 * n_demi * ar.TR_MIN)
        f.temps_machine.append(Ligne(f"Stop → Demi en avant ({nombre(n_demi, 0)} tr/min), navire stoppé : 90 % du "
                                     "régime", duree(t90), True))
        f.valeurs["t90_demi_s"] = math.nan if t90 is None else t90
        air = d["machine"]["dynamique"]["air_lancement"]
        serie, reussites, chutes = j4.lancements_kvlcc2(ref.E4_8_PRESSION_MAX_BAR, ref.E4_8_LANCEMENTS_MIN)
        chute = float(np.mean(chutes))
        possibles = (air["pression_max_bar"] - air["pression_min_bar"]) / chute if chute > 0 else math.inf
        f.temps_machine += [
            Ligne("Air de lancement", f"bouteilles à {nombre(air['pression_max_bar'], 0)} bar, alarme à "
                                      f"{nombre(air['alarme_bar'], 0)} bar, lancement refusé sous "
                                      f"{nombre(air['pression_min_bar'], 0)} bar", True),
            Ligne("Lancements alternés avant/arrière depuis 30 bar (machine stoppée)",
                  f"{nombre(possibles, 1)} possibles ({nombre(chute, 2)} bar chacun) ; "
                  f"{sum(reussites)}/{len(reussites)} réussis en 12 inversions de 45 s", True),
            Ligne("Recharge (deux compresseurs)", f"{nombre(air['recharge_bar_min_par_compresseur'] * 2, 2)} bar/min",
                  True),
        ]
        f.valeurs["lancements_possibles"] = possibles
    elif navire in (FERRY, PECHE):
        n = float(next(p["regime_tr_min"] for p in d["transmetteur"]["positions"] if p["position"] == "avant_toute"))
        etat = ar.en_service(m, m.etat_initial(), j4.ordres_fpp(navire, 0.0))
        s = ar.simuler(m, etat, [(0.0, j4.ordres_fpp(navire, n * ar.TR_MIN))], 120.0, e, cinematique=True)
        t90 = ar.instant_premier(s.t, np.nanmean(s.n_P, axis=1) >= 0.9 * n * ar.TR_MIN)
        f.temps_machine.append(Ligne(f"Stop → {nombre(n, 1)} tr/min (En avant toute), navire stoppé : 90 % du régime",
                                     duree(t90), navire == PECHE))
        f.valeurs["t90_avant_s"] = math.nan if t90 is None else t90
    else:
        etat, ordres = j4.eflexer_au_repos("manoeuvre", 0.0)
        s = ar.simuler(m, etat, [(0.0, {**ordres, **j4.ordres_cpp(navire, 1.0)})], 120.0, e, cinematique=True)
        p = j4.pas_reel(s)
        t90 = ar.instant_premier(s.t, p >= 0.9 * float(p[-1]))
        f.temps_machine.append(Ligne(f"Levier 0 → 100 % (mode manœuvre), navire stoppé : 90 % du pas final "
                                     f"({nombre(float(p[-1]), 3)})", duree(t90), True))
        f.valeurs["t90_pas_s"] = math.nan if t90 is None else t90


def calculer_gouverne(f: Fiche) -> None:
    d = donnees(f.navire)
    s = d["safrans"]
    vitesse, maxi = float(s[0]["vitesse_barre_deg_s"]), float(s[0]["barre_max_deg"])
    f.gouverne = [
        Ligne("Safrans", f"{len(s)}{' (à volet)' if s[0].get('volet_corde') else ''}, "
                         f"{nombre(float(s[0]['A_R']), 1)} m² chacun", f.estime),
        Ligne("Barre maximale", f"{nombre(maxi, 0)}° de chaque bord", f.estime),
        Ligne("Vitesse de barre", f"{nombre(vitesse, 2)} °/s ; {nombre(maxi, 0)}° d'un bord à 30° de l'autre en "
                                  f"{nombre((maxi + 30.0) / vitesse, 1)} s", f.estime),
    ]
    props = d.get("propulseurs", [])
    if not props:
        f.propulseurs = [Ligne("Propulseurs latéraux", "aucun")]
        return
    total = sum(float(p["poussee_max_N"]) for p in props)
    f.propulseurs = [
        Ligne("Propulseurs d'étrave", f"{len(props)} × {nombre(float(props[0]['poussee_max_N']) / 1000, 0)} kN "
                                      f"(total {nombre(total / 1000, 0)} kN), montée en "
                                      f"{nombre(float(props[0]['temps_montee_s']), 0)} s", True),
        # J6a (demande d'ETDEL) : commande commune des propulseurs d'étrave ; 0.15.1 (demande d'ETDEL) : propulseurs en
        # service choisis un à un au pupitre (boutons lumineux sur le plan de l'avant).
        Ligne("Commande", "ordre commun à tous les propulseurs en service, choisis un à un au pupitre"
              if len(props) > 1 else "un levier, de −100 à +100 %"),
    ]
    mode = ((d.get("machine") or {}).get("dynamique") or {}).get("propulseurs_mode_requis")
    if mode:            # 0.15.1, observation ETDEL : alimentation par les générateurs attelés (E-Flexer)
        # 0.15.2 (ETDEL) : le mode manœuvre permet de mettre les propulseurs en service, il ne les y met pas ; repasser
        # en mode combiné les déclenche.
        f.propulseurs.append(Ligne("Alimentation", "en mode manœuvre seulement (générateurs attelés) : mise en service "
                                   "un à un en mode manœuvre ; déclenchés au passage en mode combiné"
                                   if mode == "manoeuvre" else f"en mode {mode} seulement", True))
    f.propulseurs += [
        Ligne("Efficacité en route", "réduite à 25 % (effort latéral) dès Fn = 0,1, soit "
                                     f"{nombre(0.1 * math.sqrt(9.80665 * f.dimensions['Lpp']) / NOEUD, 1)} nœuds",
              f.estime),
    ]
    f.valeurs["poussee_propulseurs_kN"] = total / 1000.0


def calculer_evitage(f: Fiche, journal=print) -> None:
    cas = {FERRY: "ferry_propulseur", EFLEXER: "eflexer_propulseurs"}.get(f.navire)
    if cas is None:
        return
    journal("    évitage sur place aux propulseurs…")
    e, _ = j4.evitage_cas(cas)
    f.propulseurs.append(Ligne("Évitage sur place, propulseurs à fond, hélices stoppées"
                               + (" (mode manœuvre, propulseurs mis en service au départ)" if f.navire == EFLEXER
                                  else ""),
                               f"{nombre(e.r_fin_deg_min, 1)} °/min établis ; 90° en {duree(e.temps_90)}, 180° en "
                               f"{duree(e.temps_180)}", True))
    f.valeurs["evitage_r_deg_min"] = e.r_fin_deg_min
    if f.navire == EFLEXER:          # 0.13.1 : crabe en lignes opposées (E4-13, observation ETDEL)
        journal("    crabe en lignes opposées…")
        for x in (0.2, 1.0):
            c = j4.crabe_eflexer(x, -x)
            f.propulseurs.append(Ligne(f"Lignes opposées, bâbord +{nombre(100 * x, 0)} %, tribord "
                                       f"−{nombre(100 * x, 0)} %, propulseurs à 0",
                                       f"erre {nombre(c.u, 2)} nœud, {nombre(c.r, 1)} °/min à "
                                       f"{nombre(ref.E4_13_DUREE_S / 60, 0)} min", True))
            f.valeurs[f"crabe_{round(100 * x)}_u_noeuds"] = c.u


# --- Girations et zig-zags -----------------------------------------------------------------------------------------------
def _repere_route(n: np.ndarray, e: np.ndarray, psi0: float) -> tuple[np.ndarray, np.ndarray]:
    dn, de = n - n[0], e - e[0]
    return dn * math.cos(psi0) + de * math.sin(psi0), -dn * math.sin(psi0) + de * math.cos(psi0)


def giration_depuis(rec, titre: str, vitesse: str, V0: float, barre: float, h_T: float = math.inf) -> Giration:
    g = indices_giration(rec.t, rec.n, rec.e, rec.psi)
    x, y = _repere_route(rec.n, rec.e, float(rec.psi[0]))
    return Giration(titre, vitesse, V0 / NOEUD, math.degrees(barre), g.avance, g.transfert, g.diametre_tactique,
                    g.temps_90, g.temps_180, x, y, h_T)


def point_a_vitesse(navire: str, U: float) -> PointAutopropulsion:
    """Point d'autopropulsion du modèle du banc J1 à U (régime, ou pas au régime constant)."""
    d = donnees(navire)
    m, e = modele_banc(navire), cp.environnement_essai(d)
    helices, safrans = j4.helices(navire), j4.safrans(navire)
    if pas_variable(navire):
        return point_autopropulsion_pas(m, U, helices, safrans, e)
    return point_autopropulsion(m, U, regime_depart=U / float(d["helices"][0]["D_P"]), env=e, helices=helices,
                                safrans=safrans)


def vitesse_manoeuvre(f: Fiche) -> float:
    """Vitesse de manœuvre (m/s) : celle du tableau des vitesses à Demi en avant (KVLCC2) ou au levier à 50 % (mode
    manœuvre pour l'E-Flexer), ou recalculée si le tableau n'a pas été fait."""
    cible = "Demi en avant" if f.navire in NAVIRES_CRANS else f"{nombre(100 * LEVIER_MANOEUVRE, 0)} %"
    for v in f.vitesses:
        if v.position == cible and v.mode in ("", "manœuvre") and v.vitesse_noeuds is not None:
            return v.vitesse_noeuds * NOEUD
    for mode, position, _, ordres, signe in positions_machine(f.navire):
        if position == cible and mode in ("", "manœuvre"):
            r = vitesse_etablie(modele_jeu(f.navire), ordres, j4.env(f.navire), 0.6 * j4.vitesse_reference(f.navire))
            return r.u
    raise LookupError(cible)


def libelle_manoeuvre(navire: str) -> str:
    return "Demi en avant" if navire in NAVIRES_CRANS else f"levier {nombre(100 * LEVIER_MANOEUVRE, 0)} %"


def calculer_girations(f: Fiche, journal=print) -> tuple[cp.Campagne | None, PointAutopropulsion | None]:
    essais = ["autopropulsion"] + [p for p in ("giration", "zigzag") if p in f.parties or
                                   (p == "giration" and "girations" in f.parties)
                                   or (p == "zigzag" and "zigzags" in f.parties)]
    c = None
    if len(essais) > 1:
        journal("    campagne J1 à la vitesse de service (giration, zig-zag)…")
        c = cp.executer(f.navire, tuple(essais), journal=lambda texte: None)
        for sens in (+1, -1):
            if sens in c.girations:
                g = giration_depuis(c.girations[sens], f"Service, barre toute {'tribord' if sens > 0 else 'bâbord'}",
                                    "service", c.U0, sens * c.barre_giration)
                f.girations.append(g)
        for (angle, sens), rec in sorted(c.zigzags.items()):
            z = c.depassements[(angle, sens)]
            barre = np.where(np.isfinite(rec.barre_reelle), rec.barre_reelle, rec.barre_ordonnee)
            f.zigzags.append(ZigZag(angle, sens, c.U0 / NOEUD,
                                    None if z.depassement_1 is None else math.degrees(z.depassement_1),
                                    None if z.depassement_2 is None else math.degrees(z.depassement_2),
                                    rec.t, np.degrees(rec.psi - rec.psi[0]), np.degrees(barre)))
    point = None
    if "girations" in f.parties or "petits_fonds" in f.parties:
        U = vitesse_manoeuvre(f)
        journal(f"    point d'autopropulsion à la vitesse de manœuvre ({nombre(U / NOEUD, 2)} nœuds)…")
        point = point_a_vitesse(f.navire, U)
        if "girations" in f.parties:
            barre = (c.barre_giration if c is not None
                     else (math.radians(min(float(s["barre_max_deg"]) for s in donnees(f.navire)["safrans"]))
                           if pas_variable(f.navire) else cp.BARRE_GIRATION))
            for sens in (+1, -1):
                journal(f"    giration à la vitesse de manœuvre, barre {'tribord' if sens > 0 else 'bâbord'}…")
                rec = simuler_giration(modele_banc(f.navire), point, U, f.dimensions["Lpp"], sens * barre,
                                       env=cp.environnement_essai(donnees(f.navire)))
                f.girations.append(giration_depuis(
                    rec, f"Manœuvre, barre toute {'tribord' if sens > 0 else 'bâbord'}", "manœuvre", U, sens * barre))
    for g in f.girations:
        bord = "tribord" if g.sens > 0 else "babord"
        cle = f"giration_{g.vitesse.replace('œ', 'oe')}_{bord}"
        f.valeurs.update({f"{cle}_V0_noeuds": g.V0_noeuds, f"{cle}_avance_m": _f(g.avance),
                          f"{cle}_transfert_m": _f(g.transfert), f"{cle}_DT_m": _f(g.diametre_tactique)})
    for z in f.zigzags:
        cle = f"zigzag_{z.angle_deg}_{'tribord' if z.sens > 0 else 'babord'}"
        f.valeurs.update({f"{cle}_d1_deg": _f(z.d1), f"{cle}_d2_deg": _f(z.d2)})
    return c, point


def _f(x: float | None) -> float:
    return math.nan if x is None else float(x)


# --- Arrêts ---------------------------------------------------------------------------------------------------------------
def _arret_depuis(serie: ar.Serie, titre: str, ordre: str, Lpp: float) -> Arret:
    rec = serie.rec
    a = ar.mesurer_arret(rec, Lpp)
    x, y = _repere_route(rec.n, rec.e, float(rec.psi[0]))
    V = rec.nu[:, 0] / NOEUD                          # vitesse longitudinale u
    return Arret(titre, ordre, float(rec.nu[0, 0]) / NOEUD, a.arrete, a.t_s, a.course, a.x_s, a.y_s,
                 None if a.delta_psi is None else math.degrees(a.delta_psi), rec.t, x, y, V,
                 duree_simulee=float(rec.t[-1]))


def depart_en_route(navire: str):
    """État établi à la vitesse de service, machine du navire, et ordres qui la tiennent (ceux des essais J4)."""
    if navire == KVLCC2:
        n, etat = j4.kvlcc2_en_route()
        return etat, j4.ordres_fpp(navire, n), "En avant toute"
    if navire in (FERRY, PECHE):
        n = float(next(p["regime_tr_min"] for p in donnees(navire)["transmetteur"]["positions"]
                       if p["position"] == "avant_toute"))
        U = ref.CONDITIONS_ESSAI[navire].U0 if navire == FERRY else j4.vitesse_reference(navire)
        ordres = j4.ordres_fpp(navire, n * ar.TR_MIN)
        etat = _ferry_en_route(U, n, navire)
        return etat, ordres, "En avant toute"
    p = j4.point_eflexer()
    return p.etat, j4.ordres_levier(navire, p.pas), "En avant toute"


_CACHE_FERRY: dict = {}


def _ferry_en_route(U: float, n_tr_min: float, navire: str = FERRY):
    cle = (U, n_tr_min, navire)
    if cle not in _CACHE_FERRY:
        m = modele_jeu(navire)
        _CACHE_FERRY[cle] = ar.preparer(m, m.etat_initial(nu=(U, 0, 0, 0, 0, 0)),
                                        j4.ordres_fpp(navire, n_tr_min * ar.TR_MIN), 300.0, j4.env(navire))
    return _CACHE_FERRY[cle]


def arriere_toute_tr_min(navire: str) -> float:
    """Régime (tr/min, > 0) d'En arrière toute d'un navire à pas fixe : valeur des essais J4 du banc (KVLCC2, ferry
    d'Hiroshima), sinon celle du transmetteur (regime_min_tr_min ; 0.18.0, chalutier)."""
    if navire == KVLCC2:
        return ref.KVLCC2_ARRIERE_TOUTE_TR_MIN
    if navire == FERRY:
        return ref.FERRY_ARRIERE_TOUTE_TR_MIN
    return -float(donnees(navire)["transmetteur"]["regime_min_tr_min"])


def arret_urgence(navire: str) -> tuple[ar.Serie, float | None]:
    """Arrêt d'urgence (En avant toute → En arrière toute) depuis la vitesse de service : série et délai de la poussée
    (ou du pas) arrière établie à 90 %. KVLCC2 et E-Flexer : essais E4-5 et E4-7 du banc (mêmes séries)."""
    if navire == KVLCC2:
        serie, _, t, _ = j4.arret_kvlcc2()
        return serie, t
    if navire == EFLEXER:
        serie, _, t, _ = j4.arret_eflexer()
        return serie, t
    etat, _, _ = depart_en_route(navire)
    arriere = -arriere_toute_tr_min(navire) * ar.TR_MIN
    serie = ar.simuler(modele_jeu(navire), etat, [(0.0, j4.ordres_fpp(navire, arriere))], 20 * 60.0, j4.env(navire),
                       arret=j4.arret_u_nul, sonder_tous=5, essai="arrêt d'urgence",
                       U0=float(etat.nu[0]), Lpp=j4.dimensions(navire)[0])
    return serie, ar.delai_poussee_arriere(serie, arriere)


def arret_erre(navire: str) -> ar.Serie:
    """Arrêt en erre (Stop, levier à 0) depuis la vitesse de service, jusqu'à 25 % de la vitesse initiale."""
    etat, _, _ = depart_en_route(navire)
    u0 = float(etat.nu[0])
    stop = j4.ordres_levier(navire, 0.0) if navire == EFLEXER else j4.ordres_fpp(navire, 0.0)
    fin = min(SEUILS_ERRE) * u0
    return ar.simuler(modele_jeu(navire), etat, [(0.0, stop)], DUREE_ERRE_S[navire], j4.env(navire),
                      arret=lambda e, t: t > 1.0 and e.nu[0] <= fin, sonder_tous=10, essai="arrêt en erre",
                      U0=u0, Lpp=j4.dimensions(navire)[0])


def calculer_arrets(f: Fiche, journal=print) -> None:
    navire, Lpp = f.navire, f.dimensions["Lpp"]
    journal("    arrêt d'urgence (En avant toute → En arrière toute)…")
    serie, t_inv = arret_urgence(navire)
    ordre = (f"En arrière toute (levier −100 %, pas {nombre(100 * ref.EFLEXER_PAS_ARRIERE, 0)} %)" if navire == EFLEXER else
             f"En arrière toute ({nombre(-arriere_toute_tr_min(navire), 1)} tr/min)")
    a = _arret_depuis(serie, "Arrêt d'urgence (crash stop)", ordre, Lpp)
    f.arrets.append(a)
    libelle = "pas arrière établi (90 %)" if navire == EFLEXER else "poussée arrière établie (90 % du régime arrière)"
    if t_inv is not None:
        texte = duree(t_inv)
    elif navire == EFLEXER:
        texte = (f"non atteint avant l'arrêt (pas minimal {nombre(100 * float(np.min(j4.pas_reel(serie))), 1)} %, "
                 "régulation de charge)")
    else:
        texte = "non atteint avant l'arrêt"
    f.temps_machine.append(Ligne(f"En avant toute → En arrière toute à {nombre(a.V0_noeuds, 1)} nœuds : {libelle}",
                                 texte, f.estime or navire == KVLCC2))
    f.valeurs.update({"arret_urgence_course_m": _f(a.course), "arret_urgence_avance_m": _f(a.avance),
                      "arret_urgence_ecart_m": _f(a.ecart), "arret_urgence_t_s": _f(a.t_s),
                      "inversion_t_s": _f(t_inv)})
    journal("    arrêt en erre (Stop)…")
    serie = arret_erre(navire)
    e = _arret_depuis(serie, "Arrêt en erre (Stop)", "Stop" if navire != EFLEXER else "Stop (levier 0, pas nul)", Lpp)
    rec = serie.rec
    s = distance_parcourue(rec.n, rec.e)
    u = rec.nu[:, 0]
    for fraction in SEUILS_ERRE:
        i = np.flatnonzero(u <= fraction * u[0])
        libelle = f"{nombre(100 * fraction, 0)} % ({nombre(fraction * e.V0_noeuds, 1)} nœuds)"
        if i.size == 0:
            e.seuils.append((libelle, None, None, None, None))
            continue
        k = int(i[0])
        e.seuils.append((libelle, float(rec.t[k]), float(s[k]), float(e.x[k]), float(e.y[k])))
        cle = f"arret_erre_{int(round(100 * fraction))}"
        f.valeurs.update({f"{cle}_t_s": float(rec.t[k]), f"{cle}_course_m": float(s[k])})
    f.arrets.append(e)


# --- Petits fonds et squat -------------------------------------------------------------------------------------------------
def calculer_petits_fonds(f: Fiche, point: PointAutopropulsion, journal=print) -> None:
    navire = f.navire
    m, Lpp = modele_banc(navire), f.dimensions["Lpp"]
    ordres = point.ordres_propulsion
    barre = (math.radians(min(float(s["barre_max_deg"]) for s in donnees(navire)["safrans"]))
             if pas_variable(navire) else cp.BARRE_GIRATION)
    U0 = float(point.etat.nu[0])
    if point.pas is None:
        reglage = f"régime {nombre(point.regime / ar.TR_MIN, 1)} tr/min"
    else:
        reglage = f"pas {nombre(100 * point.pas, 1)} % à {nombre(point.regime / ar.TR_MIN, 1)} tr/min"
    f.conditions_petits_fonds = (f"{reglage} gardé (vitesse de manœuvre en eau profonde : {nombre(U0 / NOEUD, 2)} "
                                 f"nœuds), giration barre toute ({nombre(math.degrees(barre), 0)}°) sur tribord, "
                                 "profondeur uniforme")
    U = U0
    for h_T in H_T_FICHE:
        journal(f"    petits fonds h/T = {nombre(h_T, 1)} : vitesse établie et giration…")
        env = j5.environnement_fond(navire, h_T)
        route = vitesse_etablie(m, ordres, env, U, en_service=False, dt=0.1, duree_max=600.0)
        if route is None:
            f.petits_fonds.append(PetitFond(h_T, h_T * f.dimensions["T"], None, None))
            continue
        U = route.u
        p = dataclasses.replace(point, etat=route.etat, u_point=route.residu)
        rec = simuler_giration(m, p, U, Lpp, barre, cap_arret=2.0 * math.pi, duree_max_adim=200.0, env=env)
        g = giration_depuis(rec, f"h/T = {nombre(h_T, 1)}", "petits fonds", U, barre, h_T)
        f.petits_fonds.append(PetitFond(h_T, h_T * f.dimensions["T"], U / NOEUD, g))
        cle = f"petits_fonds_{nombre(h_T, 1).replace(',', '_')}"
        f.valeurs.update({f"{cle}_V_noeuds": U / NOEUD, f"{cle}_DT_m": _f(g.diametre_tactique),
                          f"{cle}_avance_m": _f(g.avance)})


def vitesses_squat(navire: str) -> list[float]:
    haut = math.ceil(j4.vitesse_reference(navire) / NOEUD / 2.0) * 2.0
    return [float(v) for v in np.arange(4.0, haut + 0.1, 2.0)]


def calculer_squat(f: Fiche) -> None:
    d = donnees(f.navire)
    T, C_b = float(d["dimensions"]["d"]), pf.coefficient_bloc(d)
    vitesses = vitesses_squat(f.navire)
    valeurs, fnh = [], []
    for h_T in H_T_SQUAT:
        ligne, lf = [], []
        for V in vitesses:
            g = pf.grandeurs_fond(np.full(len(POINTS_CARENE), h_T * T), V * NOEUD, 0.0, T, C_b)
            ligne.append(float(g["squat"]))
            lf.append(float(g["Fn_h"]))
        valeurs.append(ligne)
        fnh.append(lf)
    extremite = pf.squat_barrass(C_b, 10.0, 1.2 * T, T)["extremite"]
    f.squat = {"h_T": list(H_T_SQUAT), "vitesses": vitesses, "valeurs": valeurs, "Fn_h": fnh, "C_b": C_b,
               "extremite": {"avant": "à l'avant", "arriere": "à l'arrière"}.get(extremite, "égal avant et arrière"),
               "T": T}
    for i, h_T in enumerate(H_T_SQUAT):
        for j, V in enumerate(vitesses):
            f.valeurs[f"squat_{nombre(h_T, 1).replace(',', '_')}_{V:.0f}nd_m"] = valeurs[i][j]


# --- Notes et références -----------------------------------------------------------------------------------------------
def notes_et_references(f: Fiche) -> None:
    navire = f.navire
    d = donnees(navire)
    f.conditions = [
        "Eau profonde et calme, sans vent ni courant, au tirant d'eau de la fiche ; mouvements dans le plan (3 degrés "
        "de liberté : le roulis du simulateur n'est pas couplé à ces essais).",
        "Vitesses par position : navire tel qu'il est joué (machine du navire, résistance de l'air en air calme), route "
        "droite établie ; en arrière, route droite supposée (vitesse indicative).",
        "Girations et zig-zags : conditions des essais de manœuvrabilité (MSC.137(76)) et du banc d'essais, régime "
        "(ou pas) constant au point d'autopropulsion de la vitesse d'approche, ordre de barre à t = 0 ; grandeurs au "
        "milieu du navire" + ("." if navire in ref.MODELE_COMPLET else ", sans résistance de l'air (modèle des valeurs "
                              "publiées)."),
        "Arrêts : machine du navire (inversion, air, pas), depuis la vitesse de service tenue.",
    ]
    notes = []
    if navire == KVLCC2:
        notes += [
            "Arrêt d'urgence : écart consigné du banc (E4-5) — course d'arrêt au-delà de 15 L (critère OMI), sous "
            "20 L (navire de grand déplacement) ; l'air de freinage n'est admis que sous 30 % du régime (valeur par "
            "défaut d'une question en attente).",
            "Machine : écarts consignés du banc (E4-8) — 5 lancements alternés réussis sur 12 en inversant une "
            "machine qui tourne ; montée en charge au-dessus de 90 % du régime MCR plafonnée vers 72 tr/min (le "
            "tableau des vitesses donne le régime réellement atteint).",
            "Giration sur tribord : écart consigné à la clôture de J1 contre les valeurs calculées publiées (avance "
            "−3,1 %, diamètre tactique −4,5 %), limite de reproduction de la publication.",
            "Moteur, crans du transmetteur, superstructures, hauteur d'œil : ESTIME (navire d'étude sans plans "
            "publiés).",
        ]
    elif navire == PECHE:
        notes += [
            "Navire ESTIME dans son ensemble (chalutier coquillier de 16 m de la Manche) : dimensions, déplacement lège "
            "et puissance publiés pour un navire réel du type ; carène, hélice, safran, machine et superstructures "
            "estimés par des méthodes empiriques hors de leur domaine (coque très large : L/B 2,1).",
            "Résistance calée sur 9,5 nœuds en route libre au régime maximal (chalutier de la Manche de même époque) ; "
            "hélice dessinée pour le chalutage : en route libre, elle n'absorbe qu'environ 60 % de la puissance.",
            "Navire instable de route (comme les chalutiers essayés en mer par Kim et Lee, 2021) : grands dépassements "
            "aux zig-zags ; le barreur (ou le pilote) corrige sans cesse.",
            "Roulis non modélisé dans cette version (3 degrés de liberté) ; feux et marques de pêche (règle 26) au "
            "tableau des feux.",
        ]
    elif navire == FERRY:
        notes += [
            "Arrêt : la loi d'inversion publiée (maquette) donne un temps d'arrêt 15 % plus long que l'essai publié "
            "(écart consigné E4-4) ; la machine n'a ni moulinet ni air de lancement.",
            "Propulseur d'étrave de 100 kN : choix d'ETDEL ; superstructures et hauteur d'œil : ESTIME.",
        ]
    else:
        notes += [
            "Navire ESTIME dans son ensemble : carène, hélices, machine, safrans, propulseurs et superstructures "
            "reconstitués de données publiques partielles et de méthodes empiriques ; aucune valeur n'est celle d'un "
            "navire réel de la classe.",
        ]
    notes.append("Petits fonds : écart consigné du banc (E5-5) — à régime constant, la perte de vitesse calculée "
                 "(Lackenby) est trop forte sur la maquette du ferry d'Hiroshima ; les vitesses en petits fonds sont "
                 "probablement sous-estimées.")
    notes.append("Squat de Barrass (S_max = K·C_b·V²/100) : domaine de la formule 1,1 ≤ h/T ≤ 1,4 ; au-delà, le "
                 "simulateur l'atténue jusqu'à zéro à h/T = 3.")
    f.notes = notes
    sources = [str(v) for v in d.get("sources", {}).values()]
    f.references = sources + [
        "OMI — Résolution A.601(15), Provision and display of manoeuvring information on board ships (1987).",
        "OMI — Résolution MSC.137(76), Standards for ship manoeuvrability (2002), et MSC/Circ.1053 (2002).",
        "SOLAS, chapitre V, règle 22 (visibilité depuis la passerelle de navigation).",
        j5.S_BARRASS + ".",
    ]
    f.references_utiles = [
        "ITTC — Recommended Procedures 7.5-04-02-01, Full Scale Manoeuvring Trials.",
        "PIANC (2014). Harbour approach channels — Design guidelines, rapport WG 121 (squat).",
    ]


# --- Fiche complète ----------------------------------------------------------------------------------------------------------
def calculer(navire: str, parties: tuple[str, ...] = PARTIES, journal=print) -> Fiche:
    """Fiche du navire : toutes les valeurs calculées par le simulateur. `parties` : sous-ensemble de PARTIES (les
    autres sont laissées vides et marquées « non calculé » sur la fiche ; identité, gouverne et notes toujours)."""
    from pytheas import __version__

    if navire not in NAVIRES_FICHES:
        raise ValueError(f"pas de fiche pour « {navire} » (navires : {', '.join(NAVIRES_FICHES)})")
    inconnues = set(parties) - set(PARTIES)
    if inconnues:
        raise ValueError(f"parties inconnues : {sorted(inconnues)}")
    debut = time.perf_counter()
    d = donnees(navire)
    ident = d["identite"]
    f = Fiche(navire, str(ident["nom"]), str(ident.get("type", "")), navire in NAVIRES_ESTIMES, __version__,
              _dt.date.today().strftime("%d/%m/%Y"), tuple(parties))
    journal(f"[{navire}] fiche du navire…")
    calculer_identite(f)
    if "vitesses" in parties:
        f.vitesses = calculer_vitesses(navire, journal)
        for v in f.vitesses:
            cle = f"vitesse_{(v.mode + '_') if v.mode else ''}{v.position}".replace(" ", "_")
            f.valeurs[cle + "_noeuds"] = _f(v.vitesse_noeuds)
    calculer_machine(f, journal)
    calculer_gouverne(f)
    if "evitage" in parties:
        calculer_evitage(f, journal)
    _, point = calculer_girations(f, journal)
    if "arrets" in parties:
        calculer_arrets(f, journal)
    if "petits_fonds" in parties and point is not None:
        calculer_petits_fonds(f, point, journal)
    if "squat" in parties:
        calculer_squat(f)
    notes_et_references(f)
    f.duree_s = time.perf_counter() - debut
    journal(f"[{navire}] calculée en {f.duree_s:.0f} s")
    return f


def generer(navires: list[str], sortie, parties: tuple[str, ...] = PARTIES, journal=print, apercus=None) -> list:
    """Calcule et écrit la fiche PDF de chaque navire dans `sortie` ; rend [(navire, chemin, résultat de l'écriture)].
    `apercus` : dossier où écrire aussi chaque page en PNG (contrôle de la mise en page)."""
    from pathlib import Path

    from pytheas.banc_essais import fiches_pdf

    sortie = Path(sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    produits = []
    for navire in navires:
        f = calculer(navire, parties, journal)
        chemin = sortie / f"fiche_{navire}.pdf"
        resultat = fiches_pdf.ecrire(f, chemin, apercus=apercus)
        journal(f"fiche : {chemin} ({resultat.pages} pages)")
        produits.append((navire, chemin, resultat))
    return produits

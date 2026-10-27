# ETDEL © 2026 — banc d'essais : manœuvres scriptées (point d'autopropulsion, giration, zig-zag, coût d'un pas)
"""Manœuvres scriptées sans affichage, sur un navire vu comme une boîte noire (§ 5.13).

Le navire n'est connu que par l'interface de l'agent principal : `ModeleNavire` (`pytheas.serveur.navire`),
`evaluer` et `pas_rk4` (`pytheas.serveur.integrateur`), le monde (`pytheas.serveur.monde`) et le contrat des
commandes (`pytheas.serveur.physique`) : « barre » en rad, > 0 à tribord ; « regime » en tr/s.

Déroulement commun (conditions de Yasukawa & Yoshimura 2015, annexe A) : eau profonde, calme ; route droite
établie à U₀ (u = U₀, v = r = 0, barre nulle) ; régime d'hélice fixé au point d'autopropulsion puis constant ;
l'ordre de barre est donné au pas 0 (t = 0) et appliqué au début de ce pas par le monde (§ 4.8) ; l'appareil à
gouverner (module safrans) amène la barre réelle à la vitesse propre déclarée dans navire.toml.

Vitesse de barre : celle déclarée dans [[safrans]] du navire.toml de chaque navire, avec sa source (maquette L7 :
15,8 °/s relevés sur la fig. 14 de l'article, confirmés par les fig. 16 et 17).
"""

from __future__ import annotations

import dataclasses
import math
import time
from dataclasses import dataclass, field

import numpy as np

from pytheas.commun.types import Commandes, EnvironnementLocal, EtatNavire
from pytheas.serveur.integrateur import ModeleNavire, evaluer, pas_rk4
from pytheas.serveur.monde import PAS_NOMINAL, Monde

# Pesanteur normale (3e CGPM, 1901 ; ISO 80000-3) : sert à U₀ = Fn·√(g·Lpp) pour la maquette.
G_NORMALE = 9.80665          # m/s²
NOEUD = 1852.0 / 3600.0      # m/s, exact (mille marin international)
NOM_NAVIRE = "essai"
INDICE_U = 6                 # composante u̇ dans le vecteur dérivé (η̇[6], ν̇[6], ȧ)


# --- Conditions d'essai ---------------------------------------------------------------------------
def vitesse_essai(donnees: dict) -> float:
    """U₀ (m/s) d'après la section [essais] de navire.toml : vitesse en nœuds, ou nombre de Froude."""
    essais = donnees.get("essais", {})
    if "vitesse_essai_noeuds" in essais:
        return essais["vitesse_essai_noeuds"] * NOEUD
    if "nombre_de_Froude" in essais:
        return essais["nombre_de_Froude"] * math.sqrt(G_NORMALE * donnees["dimensions"]["Lpp"])
    raise ValueError("navire.toml : [essais] doit donner vitesse_essai_noeuds ou nombre_de_Froude")


def a_des_modules(modele: ModeleNavire) -> bool:
    return len(modele.modules) > 0


# --- Établissement des actionneurs ------------------------------------------------------------------
def etablir_actionneurs(modele: ModeleNavire, etat: EtatNavire, cmd: Commandes,
                        env: EnvironnementLocal | None = None, dt: float = PAS_NOMINAL,
                        duree_max: float = 600.0, tolerance: float = 1e-12) -> EtatNavire:
    """Actionneurs établis sous des commandes fixées, la vitesse étant tenue constante.

    Le modèle est intégré en cinématique seule (`dynamique=False` : ν imposé), jusqu'à ce que toutes les
    dérivées des actionneurs (barre réelle, régime réel éventuel…) soient négligeables. Le banc n'a ainsi pas à
    connaître la signification des actionneurs ; la position et le cap sont remis à leur valeur de départ.
    """
    if not modele.variables:
        return etat.copie()
    env = env or EnvironnementLocal()
    cinematique = dataclasses.replace(modele, dynamique=False)
    courant = etat.copie()
    for _ in range(int(math.ceil(duree_max / dt))):
        derivee, _ = evaluer(cinematique, courant, cmd, env)
        if np.max(np.abs(derivee[12:])) <= tolerance:
            break
        courant = pas_rk4(cinematique, courant, cmd, env, dt)
    return EtatNavire(etat.eta.copy(), etat.nu.copy(), courant.actionneurs.copy(),
                      dict(courant.discrets), courant.aleas)


# --- Point d'autopropulsion -------------------------------------------------------------------------
@dataclass(frozen=True)
class PointAutopropulsion:
    regime: float                 # tr/s
    u_point: float                # m/s², résidu de u̇ au régime trouvé
    v_point: float                # m/s², contrôle (nul par symétrie)
    r_point: float                # rad/s², contrôle
    iterations: int
    etat: EtatNavire              # route droite établie à U₀, actionneurs établis


def point_autopropulsion(modele: ModeleNavire, U0: float, regime_depart: float = 1.0,
                         env: EnvironnementLocal | None = None, dt: float = PAS_NOMINAL,
                         tolerance_regime: float = 1e-10, iterations_max: int = 200) -> PointAutopropulsion:
    """Régime n tel que u̇ = 0 à U₀, v = r = 0, barre nulle (effort total en cavalement nul).

    u̇ est lu directement sur `evaluer` (dérivée de l'état, tous modules), après établissement des actionneurs
    sous l'ordre (barre 0, regime n). La racine de f(n) = u̇(n) est d'abord encadrée (f(0) < 0 : résistance
    seule ; le régime haut est doublé jusqu'à f > 0, la poussée croissant avec n), puis resserrée par fausse
    position modifiée (méthode « Illinois ») jusqu'à un intervalle relatif inférieur à `tolerance_regime`.
    """
    env = env or EnvironnementLocal()
    depart = modele.etat_initial(nu=(U0, 0.0, 0.0, 0.0, 0.0, 0.0))

    precedent = [depart]             # départ à chaud : actionneurs établis au régime essayé précédemment

    def f(n: float) -> tuple[float, np.ndarray, EtatNavire]:
        cmd = Commandes({"barre": 0.0, "regime": n})
        etat = etablir_actionneurs(modele, precedent[0], cmd, env, dt)
        precedent[0] = etat
        derivee, _ = evaluer(modele, etat, cmd, env)
        return float(derivee[INDICE_U]), derivee, etat

    bas, haut = 0.0, max(regime_depart, 1e-6)
    f_bas, _, _ = f(bas)
    if f_bas >= 0.0:
        raise ValueError(f"u̇ = {f_bas:g} m/s² ≥ 0 sans hélice : pas de résistance à vaincre, point indéfini")
    f_haut, _, _ = f(haut)
    iterations = 2
    while f_haut <= 0.0:
        bas, f_bas = haut, f_haut
        haut *= 2.0
        f_haut, _, _ = f(haut)
        iterations += 1
        if iterations > iterations_max:
            raise RuntimeError("point d'autopropulsion non encadré : la poussée ne vainc pas la résistance")

    cote = 0
    n = haut
    while iterations < iterations_max and (haut - bas) > tolerance_regime * max(haut, 1e-12):
        n = (bas * f_haut - haut * f_bas) / (f_haut - f_bas)
        f_n, _, _ = f(n)
        iterations += 1
        if f_n == 0.0:
            bas = haut = n
            break
        if f_n < 0.0:
            bas, f_bas = n, f_n
            if cote == -1:
                f_haut *= 0.5
            cote = -1
        else:
            haut, f_haut = n, f_n
            if cote == +1:
                f_bas *= 0.5
            cote = +1
    regime = n                       # dernière estimation, dans l'intervalle resserré
    u_point, derivee, etat = f(regime)
    return PointAutopropulsion(regime, u_point, float(derivee[7]), float(derivee[11]), iterations, etat)


# --- Enregistrement d'une manœuvre ------------------------------------------------------------------
@dataclass
class Enregistrement:
    """Séries d'une manœuvre, un échantillon par pas (indice 0 : état au moment de l'ordre de barre)."""

    t: np.ndarray
    eta: np.ndarray              # (N, 6)
    nu: np.ndarray               # (N, 6)
    barre_ordonnee: np.ndarray   # rad
    barre_reelle: np.ndarray     # rad (NaN si le modèle n'a pas d'actionneur « barre_reelle_0 »)
    regime: float
    U0: float
    Lpp: float
    dt: float
    duree_calcul: float = 0.0    # s d'horloge
    info: dict = field(default_factory=dict)

    @property
    def n(self) -> np.ndarray:
        return self.eta[:, 0]

    @property
    def e(self) -> np.ndarray:
        return self.eta[:, 1]

    @property
    def psi(self) -> np.ndarray:
        return self.eta[:, 5]


class _Enregistreur:
    def __init__(self, modele: ModeleNavire) -> None:
        self.indice_barre = modele.variables.index("barre_reelle_0") if "barre_reelle_0" in modele.variables else None
        self.t: list[float] = []
        self.eta: list[np.ndarray] = []
        self.nu: list[np.ndarray] = []
        self.ordre: list[float] = []
        self.reelle: list[float] = []

    def noter(self, heure: float, etat: EtatNavire, ordre: float) -> None:
        self.t.append(heure)
        self.eta.append(etat.eta.copy())
        self.nu.append(etat.nu.copy())
        self.ordre.append(ordre)
        self.reelle.append(math.nan if self.indice_barre is None else float(etat.actionneurs[self.indice_barre]))

    def resultat(self, point: PointAutopropulsion, U0: float, Lpp: float, dt: float, duree: float,
                 info: dict) -> Enregistrement:
        return Enregistrement(np.array(self.t), np.array(self.eta), np.array(self.nu), np.array(self.ordre),
                              np.array(self.reelle), point.regime, U0, Lpp, dt, duree, info)


def environnement_essai(donnees: dict) -> EnvironnementLocal:
    """Eau profonde et calme, de la masse volumique déclarée dans [masse] du navire.

    La masse du navire est calculée avec [masse].masse_volumique_eau et les efforts des modules avec
    env.masse_volumique_eau : les deux doivent être égaux pour reproduire l'article (1000 kg/m³ pour la maquette
    L7, 1025 kg/m³ pour l'échelle réelle dans les navire.toml).
    """
    return EnvironnementLocal(masse_volumique_eau=float(donnees["masse"]["masse_volumique_eau"]))


def _monde(modele: ModeleNavire, etat: EtatNavire, dt: float, env: EnvironnementLocal | None) -> Monde:
    env = env or EnvironnementLocal()

    def fournisseur(nom: str, etat_navire: EtatNavire, numero_pas: int, reglages) -> tuple[EnvironnementLocal, dict]:
        return env, etat_navire.aleas            # environnement fixe (réglages du monde ignorés), aucun aléa consommé

    monde = Monde(dt=dt, environnement=fournisseur)
    monde.ajouter_navire(NOM_NAVIRE, modele, etat.copie())
    return monde


# --- Giration ----------------------------------------------------------------------------------------
def simuler_giration(modele: ModeleNavire, point: PointAutopropulsion, U0: float, Lpp: float, barre: float,
                     dt: float = PAS_NOMINAL, cap_arret: float = 2.0 * math.pi,
                     duree_max_adim: float = 80.0, env: EnvironnementLocal | None = None) -> Enregistrement:
    """Giration : barre `barre` (rad) ordonnée à t = 0, régime constant, jusqu'à |Δψ| ≥ cap_arret.

    Arrêt de sécurité à t·U₀/Lpp = duree_max_adim (la grandeur non atteinte est alors consignée comme telle).
    """
    monde = _monde(modele, point.etat, dt, env)
    rec = _Enregistreur(modele)
    rec.noter(monde.heure, monde.etats[NOM_NAVIRE], barre)
    monde.recevoir(NOM_NAVIRE, {"barre": barre, "regime": point.regime})
    psi0 = point.etat.eta[5]
    pas_max = int(math.ceil(duree_max_adim * Lpp / U0 / dt))
    debut = time.perf_counter()
    for _ in range(pas_max):
        monde.avancer()
        etat = monde.etats[NOM_NAVIRE]
        rec.noter(monde.heure, etat, barre)
        if abs(etat.eta[5] - psi0) >= cap_arret:
            break
    duree = time.perf_counter() - debut
    return rec.resultat(point, U0, Lpp, dt, duree, {"essai": "giration", "barre": barre, "pas": len(rec.t) - 1})


# --- Zig-zag -------------------------------------------------------------------------------------------
def simuler_zigzag(modele: ModeleNavire, point: PointAutopropulsion, U0: float, Lpp: float, barre: float,
                   angle_cap: float, sens: int, dt: float = PAS_NOMINAL, ordres_max: int = 4,
                   duree_max_adim: float = 80.0, env: EnvironnementLocal | None = None) -> Enregistrement:
    """Zig-zag ψ_c/δ : barre sens·δ à t = 0 ; quand l'écart de cap atteint ±ψ_c, barre de l'autre bord.

    L'écart de cap est observé à la fin de chaque pas ; l'ordre qui en découle est appliqué au début du pas
    suivant (§ 4.8), exactement comme un ordre reçu d'un poste. L'essai s'arrête au `ordres_max`-ième ordre de
    barre (le 4e suffit pour encadrer le 2e dépassement) ou à t·U₀/Lpp = duree_max_adim.
    """
    if sens not in (+1, -1):
        raise ValueError("sens = +1 (première barre à tribord) ou −1 (à bâbord)")
    monde = _monde(modele, point.etat, dt, env)
    rec = _Enregistreur(modele)
    ordre = sens * barre
    rec.noter(monde.heure, monde.etats[NOM_NAVIRE], ordre)
    monde.recevoir(NOM_NAVIRE, {"barre": ordre, "regime": point.regime})
    nombre_ordres = 1
    bord = sens                      # bord de la barre en cours
    psi0 = point.etat.eta[5]
    pas_max = int(math.ceil(duree_max_adim * Lpp / U0 / dt))
    instants_ordres = [0.0]
    debut = time.perf_counter()
    for _ in range(pas_max):
        monde.avancer()
        etat = monde.etats[NOM_NAVIRE]
        rec.noter(monde.heure, etat, ordre)
        if bord * (etat.eta[5] - psi0) >= angle_cap:
            nombre_ordres += 1
            instants_ordres.append(monde.heure)
            if nombre_ordres >= ordres_max:
                break
            bord = -bord
            ordre = bord * barre
            monde.recevoir(NOM_NAVIRE, {"barre": ordre})
    duree = time.perf_counter() - debut
    return rec.resultat(point, U0, Lpp, dt, duree, {
        "essai": "zigzag", "barre": barre, "angle_cap": angle_cap, "sens": sens,
        "instants_ordres": instants_ordres, "pas": len(rec.t) - 1})


# --- Coût d'un pas -----------------------------------------------------------------------------------
@dataclass(frozen=True)
class CoutPas:
    pas_s: float            # durée médiane d'un pas complet (4 évaluations RK4 + mise à jour discrète), s
    evaluation_s: float     # durée médiane d'une évaluation (tous modules), s
    nombre_pas: int
    dt: float

    @property
    def acceleration_possible(self) -> float:
        """Facteur d'accélération maximal pour un seul navire (dt / coût d'un pas)."""
        return self.dt / self.pas_s


def mesurer_cout_pas(modele: ModeleNavire, point: PointAutopropulsion, barre: float = math.radians(20.0),
                     dt: float = PAS_NOMINAL, nombre_pas: int = 500, series: int = 5,
                     env: EnvironnementLocal | None = None) -> CoutPas:
    """Coût d'un pas complet, mesuré par time.perf_counter sur un navire en évolution (barre `barre`).

    Médiane de `series` séries de `nombre_pas` pas, après un pas d'échauffement.
    """
    cmd = Commandes({"barre": barre, "regime": point.regime})
    env = env or EnvironnementLocal()
    etat = pas_rk4(modele, point.etat, cmd, env, dt)
    durees_pas, durees_eval = [], []
    for _ in range(series):
        debut = time.perf_counter()
        for _ in range(nombre_pas):
            etat = pas_rk4(modele, etat, cmd, env, dt)
        durees_pas.append((time.perf_counter() - debut) / nombre_pas)
        debut = time.perf_counter()
        for _ in range(nombre_pas):
            evaluer(modele, etat, cmd, env)
        durees_eval.append((time.perf_counter() - debut) / nombre_pas)
    return CoutPas(float(np.median(durees_pas)), float(np.median(durees_eval)), nombre_pas, dt)

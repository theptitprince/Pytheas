# ETDEL © 2026 — banc d'essais : manœuvres scriptées (point d'autopropulsion, giration, zig-zag, coût d'un pas)
"""Manœuvres scriptées sans affichage, sur un navire vu comme une boîte noire (§ 5.13).

Le navire n'est connu que par l'interface de l'agent principal : `ModeleNavire` (`pytheas.serveur.navire`),
`evaluer` et `pas_rk4` (`pytheas.serveur.integrateur`), le monde (`pytheas.serveur.monde`) et le contrat des
commandes (`pytheas.serveur.physique`) : « barre » en rad, > 0 à tribord ; « regime » en tr/s.

Navire à hélices nommées (contrat de l'étape bi-hélice, 0.5.0, § 2.1 et 2.2) : `[[helices]]` porte une clé `nom`
(« babord », « tribord ») et chaque ligne d'arbres a son ordre `regime_<nom>` (tr/s). Le banc donne alors
lui-même un ordre par ligne (`ordres_regime`), au monde comme aux évaluations directes (`evaluer`), sans
dépendre du développement de « regime » fait par le serveur à la réception. Pour un mono-hélice sans nom, seul
« regime » existe : ordres et résultats inchangés (banc J1 du KVLCC2 au bit près). Propulseur latéral :
ordre `propulseur_<nom>`, fraction de −1 à +1, > 0 pousse l'étrave sur tribord.

Navire à hélices à pas variable et à safrans séparés (contrat de l'étape « ferry classe E-Flexer », 0.6.0, § 2.1 et
2.2) : chaque ligne tourne à son régime constant, le pas est commandé par `pas_<nom>` (fraction du pas maximal
P_D_max, de 0 à 1 ; pas de valeur négative avant J4) et `drapeau_<nom>` (1 : ligne débrayée, hélice en drapeau) ;
des safrans nommés ([[safrans]] nom) reçoivent chacun `barre_<nom>` (rad). Le banc donne là aussi les ordres
développés lui-même (`ordres_pas`, `ordres_barre`) ; un navire à safrans sans nom garde « barre ». Le point
d'autopropulsion d'un tel navire se cherche sur le pas, au régime constant (`point_autopropulsion_pas`).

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
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

import numpy as np

from pytheas.commun.types import Commandes, Efforts, EnvironnementLocal, EtatNavire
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


# --- Lignes d'arbres et propulseurs latéraux (navires à hélices nommées) ---------------------------
def noms_helices(donnees: dict) -> tuple[str, ...]:
    """Noms des lignes d'arbres (clé `nom` de chaque [[helices]], contrat 0.5.0 § 2.1), dans l'ordre du fichier.

    Vide pour un navire dont les hélices n'ont pas de nom (mono-hélice : seul l'ordre « regime » existe). Un nom
    présent sur une partie des hélices seulement est refusé : le banc ne devine pas les ordres.
    """
    helices = donnees.get("helices", [])
    noms = [h.get("nom") for h in helices]
    if all(nom is None for nom in noms):
        return ()
    if any(nom is None for nom in noms):
        raise ValueError(f"[[helices]] : nom présent sur une partie des hélices seulement ({noms})")
    return tuple(noms)


def noms_propulseurs(donnees: dict) -> tuple[str, ...]:
    """Noms des propulseurs latéraux ([[propulseurs]] nom, contrat 0.5.0 § 2.1), dans l'ordre du fichier."""
    return tuple(p["nom"] for p in donnees.get("propulseurs", []))


def noms_safrans(donnees: dict) -> tuple[str, ...]:
    """Noms des safrans ([[safrans]] nom, contrat 0.6.0 § 2.1 : obligatoire quand ils ne sont pas équivalents), dans
    l'ordre du fichier ; vide pour des safrans sans nom (safran unique, ou safran unique équivalent : « barre »).
    Un nom présent sur une partie des safrans seulement est refusé."""
    noms = [s.get("nom") for s in donnees.get("safrans", [])]
    if all(nom is None for nom in noms):
        return ()
    if any(nom is None for nom in noms):
        raise ValueError(f"[[safrans]] : nom présent sur une partie des safrans seulement ({noms})")
    return tuple(noms)


def a_pas_variable(donnees: dict) -> bool:
    """Vrai si une hélice du navire est à pas variable ([[helices]] type = « CPP », contrat 0.6.0 § 2.1)."""
    return any(h.get("type") == "CPP" for h in donnees.get("helices", []))


def ordres_barre(safrans: Sequence[str], barre: float) -> dict[str, float]:
    """Ordre de barre (rad) : {"barre": δ} pour des safrans sans nom ; sinon un « barre_<nom> » par safran, du même
    angle (contrat 0.6.0 § 2.2 : développement fait ici par le banc, comme celui de « regime »)."""
    if not safrans:
        return {"barre": barre}
    return {f"barre_{nom}": barre for nom in safrans}


def ordres_pas(helices: Sequence[str], pas: float | Mapping[str, float],
               drapeaux: Mapping[str, bool] | None = None) -> dict[str, float]:
    """Ordres d'un navire à pas variable : « pas_<nom> » (fraction de P_D_max, de 0 à 1) et « drapeau_<nom> » (0 ou 1)
    pour chaque ligne d'arbres nommée (contrat 0.6.0 § 2.2). `pas` : un nombre (toutes les lignes) ou {nom: pas} ;
    `drapeaux` : {nom: vrai si la ligne est débrayée, hélice en drapeau} (lignes absentes : embrayées)."""
    if not helices:
        raise ValueError("ordres de pas pour un navire sans hélice nommée")
    drapeaux = dict(drapeaux or {})
    inconnus = (set(pas) if isinstance(pas, Mapping) else set()) | set(drapeaux)
    inconnus -= set(helices)
    if inconnus:
        raise ValueError(f"lignes d'arbres inconnues : {sorted(inconnus)} (connues : {list(helices)})")
    if isinstance(pas, Mapping) and set(helices) - set(pas):
        raise ValueError(f"pas par ligne : manquants {sorted(set(helices) - set(pas))}")
    ordres: dict[str, float] = {}
    for nom in helices:
        ordres[f"pas_{nom}"] = float(pas[nom] if isinstance(pas, Mapping) else pas)
    for nom in helices:
        ordres[f"drapeau_{nom}"] = 1.0 if drapeaux.get(nom, False) else 0.0
    return ordres


def ordres_regime(helices: Sequence[str], regime: float | Mapping[str, float]) -> dict[str, float]:
    """Ordres de régime (tr/s) : {"regime": n} sans hélice nommée ; sinon un ordre `regime_<nom>` par ligne.

    `regime` est un nombre (toutes les lignes) ou, pour un navire à hélices nommées, un dictionnaire {nom: n}
    qui doit couvrir toutes les lignes.
    """
    if not helices:
        if isinstance(regime, Mapping):
            raise ValueError("régime par ligne d'arbres demandé pour un navire sans hélice nommée")
        return {"regime": regime}
    if isinstance(regime, Mapping):
        manquants = set(helices) - set(regime)
        inconnus = set(regime) - set(helices)
        if manquants or inconnus:
            raise ValueError(f"régimes par ligne : manquants {sorted(manquants)}, inconnus {sorted(inconnus)}")
        return {f"regime_{nom}": float(regime[nom]) for nom in helices}
    return {f"regime_{nom}": regime for nom in helices}


def efforts_par_module(modele: ModeleNavire, etat: EtatNavire, cmd: Commandes,
                       env: EnvironnementLocal | None = None) -> tuple[dict[str, Efforts], dict]:
    """Efforts de chaque module (repère navire, origine O) et contexte, pour un état et des commandes donnés.

    Les modules sont appelés comme le fait `evaluer` (§ 4.5 : fonctions pures, ordre du registre, contexte
    initial nu_r, nu_c, actionneurs repris de `evaluer`) ; leur somme est comparée au torseur total de `evaluer`,
    ce qui contrôle au passage qu'aucun module ne garde d'état.
    """
    env = env or EnvironnementLocal()
    _, ctx_total = evaluer(modele, etat, cmd, env)
    ctx = {"nu_r": ctx_total["nu_r"], "nu_c": ctx_total["nu_c"],
           "actionneurs": dict(zip(modele.variables, etat.actionneurs.tolist()))}
    efforts: dict[str, Efforts] = {}
    somme = np.zeros(6)
    for module in modele.modules:
        e = Efforts(*module.efforts(etat, env, cmd, ctx))
        efforts[module.nom] = e
        somme += np.array(e)
    if not np.array_equal(somme, ctx_total["tau"], equal_nan=True):
        raise RuntimeError(f"somme des efforts par module {somme} ≠ torseur de evaluer {ctx_total['tau']}")
    return efforts, ctx


def transposer_etat(etat: EtatNavire, depuis: ModeleNavire, vers: ModeleNavire) -> EtatNavire:
    """État de `depuis` exprimé pour `vers` (même navire, modules différents) : position et vitesses reprises,
    actionneurs repris par leur nom, ceux que `depuis` n'a pas mis à zéro (ex. propulseur latéral au repos)."""
    if tuple(depuis.variables) == tuple(vers.variables):
        return etat
    valeurs = dict(zip(depuis.variables, etat.actionneurs.tolist()))
    actionneurs = np.array([valeurs.get(nom, 0.0) for nom in vers.variables], dtype=float)
    return EtatNavire(etat.eta.copy(), etat.nu.copy(), actionneurs, dict(etat.discrets), etat.aleas)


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
    regime: float                 # tr/s (pas variable : régime constant des lignes embrayées, lu dans le contexte)
    u_point: float                # m/s², résidu de u̇ au régime (ou au pas) trouvé
    v_point: float                # m/s², contrôle (nul par symétrie)
    r_point: float                # rad/s², contrôle
    iterations: int
    etat: EtatNavire              # route droite établie à U₀, actionneurs établis
    helices: tuple[str, ...] = ()  # noms des lignes d'arbres (vide : mono-hélice, ordre « regime »)
    # Navire à pas variable (contrat 0.6.0) : pas trouvé (fraction de P_D_max) et lignes en drapeau ; None : régime.
    pas: float | None = None
    drapeaux: tuple[str, ...] = ()  # lignes débrayées, hélice en drapeau
    safrans: tuple[str, ...] = ()   # safrans nommés (vide : ordre « barre »)

    @property
    def ordres_regime(self) -> dict[str, float]:
        """Ordres qui tiennent ce régime sur toutes les lignes d'arbres."""
        return ordres_regime(self.helices, self.regime)

    @property
    def ordres_propulsion(self) -> dict[str, float]:
        """Ordres de la machine qui tiennent ce point : régime (pas fixe), ou pas et drapeaux (pas variable : le pas
        trouvé sur les lignes embrayées, 0 sur celles en drapeau)."""
        if self.pas is None:
            return self.ordres_regime
        pas = {nom: (0.0 if nom in self.drapeaux else self.pas) for nom in self.helices}
        return ordres_pas(self.helices, pas, {nom: True for nom in self.drapeaux})

    def ordres_barre(self, barre: float) -> dict[str, float]:
        """Ordre de barre `barre` (rad) sur tous les safrans du navire de ce point."""
        return ordres_barre(self.safrans, barre)


def point_autopropulsion(modele: ModeleNavire, U0: float, regime_depart: float = 1.0,
                         env: EnvironnementLocal | None = None, dt: float = PAS_NOMINAL,
                         tolerance_regime: float = 1e-10, iterations_max: int = 200,
                         helices: Sequence[str] = (), safrans: Sequence[str] = ()) -> PointAutopropulsion:
    """Régime n tel que u̇ = 0 à U₀, v = r = 0, barre nulle (effort total en cavalement nul).

    u̇ est lu directement sur `evaluer` (dérivée de l'état, tous modules), après établissement des actionneurs
    sous l'ordre (barre 0, regime n). La racine de f(n) = u̇(n) est d'abord encadrée (f(0) < 0 : résistance
    seule ; le régime haut est doublé jusqu'à f > 0, la poussée croissant avec n), puis resserrée par fausse
    position modifiée (méthode « Illinois ») jusqu'à un intervalle relatif inférieur à `tolerance_regime`.
    Navire à hélices nommées (`helices`) : le même régime n est ordonné à chaque ligne d'arbres ; safrans nommés
    (`safrans`) : barre nulle ordonnée à chacun.
    """
    env = env or EnvironnementLocal()
    helices, safrans = tuple(helices), tuple(safrans)
    depart = modele.etat_initial(nu=(U0, 0.0, 0.0, 0.0, 0.0, 0.0))

    precedent = [depart]             # départ à chaud : actionneurs établis au régime essayé précédemment

    def f(n: float) -> tuple[float, np.ndarray, EtatNavire]:
        cmd = Commandes({**ordres_barre(safrans, 0.0), **ordres_regime(helices, n)})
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
    return PointAutopropulsion(regime, u_point, float(derivee[7]), float(derivee[11]), iterations, etat, helices,
                               safrans=safrans)


class PasInsuffisant(ValueError):
    """Le pas maximal ne suffit pas à tenir la vitesse demandée (u̇ < 0 au pas 1)."""


# Pas de temps de l'établissement des actionneurs d'un navire à pas variable (s). Le point établi ne dépend pas de ce
# pas (point fixe : dérivées des actionneurs nulles à 10⁻¹² près), seulement le chemin pour y aller ; 0,1 s reste stable
# pour toute constante de temps d'actionneur d'au moins 0,05 s (RK4 : h/τ < 2,785), le prédicteur en exigeant déjà
# 0,2 s au moins (contrat 0.5.0 ; navire.toml du ferry d'Hiroshima, temps_montee_s).
PAS_ETABLISSEMENT = 0.1


def point_autopropulsion_pas(modele: ModeleNavire, U0: float, helices: Sequence[str], safrans: Sequence[str] = (),
                             env: EnvironnementLocal | None = None, dt: float = PAS_ETABLISSEMENT,
                             drapeaux: Sequence[str] = (), tolerance_pas: float = 1e-10,
                             iterations_max: int = 200, depart: EtatNavire | None = None,
                             pas_estime: float | None = None) -> PointAutopropulsion:
    """Navire à pas variable (contrat 0.6.0 § 2.1) : pas p (fraction de P_D_max, le même sur les lignes embrayées)
    tel que u̇ = 0 à U₀, v = r = 0, barre nulle ; chaque ligne embrayée tourne à son régime constant (machine
    « regime_constant_pas_variable ») ; les lignes de `drapeaux` sont débrayées, hélice en drapeau, pas ordonné nul.

    Même méthode que `point_autopropulsion` : actionneurs (pas réel, barre réelle…) établis sous l'ordre à vitesse tenue
    constante (pas de temps `dt` de l'établissement : PAS_ETABLISSEMENT), u̇ lu sur `evaluer` ; racine encadrée dans
    [0, 1] (au pas nul la poussée est nulle ou négative, ESTIME du contrat : la résistance l'emporte ; au pas maximal
    elle doit l'emporter, sinon `PasInsuffisant`), puis resserrée par fausse position modifiée (« Illinois ») jusqu'à un
    intervalle inférieur à `tolerance_pas`. `pas_estime` : encadrement cherché d'abord autour de cette valeur (±0,02,
    élargi par doublement), pour gagner du temps ; `depart` : état de départ des actionneurs (départ à chaud). Le
    régime du point est la moyenne des régimes n_P publiés par le module hélices pour les lignes embrayées.
    """
    env = env or EnvironnementLocal()
    helices, safrans, drapeaux = tuple(helices), tuple(safrans), tuple(drapeaux)
    precedent = [depart if depart is not None else modele.etat_initial(nu=(U0, 0.0, 0.0, 0.0, 0.0, 0.0))]
    nu0 = np.array([U0, 0.0, 0.0, 0.0, 0.0, 0.0])

    def f(p: float) -> tuple[float, np.ndarray, EtatNavire, dict]:
        pas = {nom: (0.0 if nom in drapeaux else p) for nom in helices}
        cmd = Commandes({**ordres_barre(safrans, 0.0), **ordres_pas(helices, pas, {n: True for n in drapeaux})})
        base = EtatNavire(precedent[0].eta.copy(), nu0.copy(), precedent[0].actionneurs.copy(),
                          dict(precedent[0].discrets), precedent[0].aleas)
        etat = etablir_actionneurs(modele, base, cmd, env, dt)
        precedent[0] = etat
        derivee, ctx = evaluer(modele, etat, cmd, env)
        return float(derivee[INDICE_U]), derivee, etat, ctx

    iterations = 0
    bas, haut = 0.0, 1.0
    f_bas = f_haut = None
    if pas_estime is not None:
        demi = 0.02
        while True:
            a, b = max(0.0, pas_estime - demi), min(1.0, pas_estime + demi)
            fa, fb = f(a)[0], f(b)[0]
            iterations += 2
            if fa < 0.0 < fb:
                bas, haut, f_bas, f_haut = a, b, fa, fb
                break
            if a == 0.0 and b == 1.0:
                bas, haut, f_bas, f_haut = a, b, fa, fb
                break
            demi *= 2.0
    if f_bas is None:
        f_bas, f_haut = f(bas)[0], f(haut)[0]
        iterations += 2
    if f_bas >= 0.0:
        raise ValueError(f"u̇ = {f_bas:g} m/s² ≥ 0 au pas nul : pas de résistance à vaincre, point indéfini")
    if f_haut <= 0.0:
        raise PasInsuffisant(f"u̇ = {f_haut:g} m/s² < 0 au pas maximal : U₀ = {U0:.4f} m/s hors d'atteinte")
    cote, p = 0, haut
    while iterations < iterations_max and (haut - bas) > tolerance_pas:
        p = (bas * f_haut - haut * f_bas) / (f_haut - f_bas)
        f_p = f(p)[0]
        iterations += 1
        if f_p == 0.0:
            bas = haut = p
            break
        if f_p < 0.0:
            bas, f_bas = p, f_p
            if cote == -1:
                f_haut *= 0.5
            cote = -1
        else:
            haut, f_haut = p, f_p
            if cote == +1:
                f_bas *= 0.5
            cote = +1
    u_point, derivee, etat, ctx = f(p)
    actives = [i for i, nom in enumerate(helices) if nom not in drapeaux]
    regime = float(np.mean([ctx["helices"][i]["n_P"] for i in actives])) if actives else 0.0
    return PointAutopropulsion(regime, u_point, float(derivee[7]), float(derivee[11]), iterations, etat, helices,
                               pas=p, drapeaux=drapeaux, safrans=safrans)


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
    actionneurs: np.ndarray | None = None   # (N, nombre de variables), dans l'ordre de `variables`
    variables: tuple[str, ...] = ()         # noms des actionneurs du modèle

    def actionneur(self, nom: str) -> np.ndarray:
        """Série d'un actionneur par son nom (ex. « propulseur_etrave »)."""
        return self.actionneurs[:, self.variables.index(nom)]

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
        self.variables = tuple(modele.variables)
        self.actionneurs: list[np.ndarray] = []

    def noter(self, heure: float, etat: EtatNavire, ordre: float) -> None:
        self.t.append(heure)
        self.eta.append(etat.eta.copy())
        self.nu.append(etat.nu.copy())
        self.ordre.append(ordre)
        self.reelle.append(math.nan if self.indice_barre is None else float(etat.actionneurs[self.indice_barre]))
        self.actionneurs.append(etat.actionneurs.copy())

    def resultat(self, regime: float, U0: float, Lpp: float, dt: float, duree: float,
                 info: dict) -> Enregistrement:
        actionneurs = np.array(self.actionneurs).reshape(len(self.t), len(self.variables))
        return Enregistrement(np.array(self.t), np.array(self.eta), np.array(self.nu), np.array(self.ordre),
                              np.array(self.reelle), regime, U0, Lpp, dt, duree, info, actionneurs,
                              self.variables)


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
    monde.recevoir(NOM_NAVIRE, {**point.ordres_barre(barre), **point.ordres_propulsion})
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
    return rec.resultat(point.regime, U0, Lpp, dt, duree,
                        {"essai": "giration", "barre": barre, "pas": len(rec.t) - 1})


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
    monde.recevoir(NOM_NAVIRE, {**point.ordres_barre(ordre), **point.ordres_propulsion})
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
            monde.recevoir(NOM_NAVIRE, point.ordres_barre(ordre))
    duree = time.perf_counter() - debut
    return rec.resultat(point.regime, U0, Lpp, dt, duree, {
        "essai": "zigzag", "barre": barre, "angle_cap": angle_cap, "sens": sens,
        "instants_ordres": instants_ordres, "pas": len(rec.t) - 1})


# --- Programme d'ordres (lignes d'arbres, propulseurs) ----------------------------------------------------
def simuler_programme(modele: ModeleNavire, etat: EtatNavire, programme: Sequence[tuple[float, Mapping[str, float]]],
                      duree: float, dt: float = PAS_NOMINAL, env: EnvironnementLocal | None = None,
                      U0: float = 0.0, Lpp: float = 1.0, regime: float = math.nan,
                      essai: str = "programme") -> Enregistrement:
    """Ordres donnés à des instants fixés, depuis `etat`, puis enregistrement à chaque pas jusqu'à `duree` (s).

    `programme` : suite de (instant en s depuis le départ, ordres) ; chaque ordre est remis au monde avant le
    premier pas qui commence à cet instant ou après, donc appliqué au début de ce pas (§ 4.8), comme un ordre
    reçu d'un poste. Les ordres non donnés gardent leur valeur de départ (celle des commandes du monde, vides).
    La barre ordonnée enregistrée est le dernier ordre « barre » donné (0 avant le premier).
    """
    a_donner = sorted(((float(instant), dict(ordres)) for instant, ordres in programme), key=lambda x: x[0])
    monde = _monde(modele, etat, dt, env)
    rec = _Enregistreur(modele)
    barre = 0.0
    nombre_pas = int(math.ceil(duree / dt - 1e-9))
    debut = time.perf_counter()
    k = 0
    for numero in range(nombre_pas + 1):
        heure = monde.heure
        while k < len(a_donner) and a_donner[k][0] <= heure + 1e-9 * dt:
            ordres = a_donner[k][1]
            barre = ordres.get("barre", next((v for k, v in ordres.items() if k.startswith("barre_")), barre))
            monde.recevoir(NOM_NAVIRE, ordres)
            k += 1
        rec.noter(heure, monde.etats[NOM_NAVIRE], barre)
        if numero == nombre_pas:
            break
        monde.avancer()
    duree_calcul = time.perf_counter() - debut
    return rec.resultat(regime, U0, Lpp, dt, duree_calcul, {"essai": essai, "programme": a_donner,
                                                            "pas": len(rec.t) - 1})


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
    cmd = Commandes({**point.ordres_barre(barre), **point.ordres_propulsion})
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

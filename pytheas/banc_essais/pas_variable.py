# ETDEL © 2026 — banc d'essais : navires à hélices à pas variable (puissance, vitesse, une ligne en drapeau, série B)
"""Essais des navires à hélices à pas variable (contrat de l'étape « ferry classe E-Flexer », 0.6.0), le navire restant
une boîte noire.

Le navire n'est connu que par les interfaces du contrat (§ 2.1 et 2.2) : ordres `pas_<nom>` (fraction du pas maximal,
de 0 à 1), `drapeau_<nom>` (1 : ligne débrayée, hélice en drapeau) et `barre_<nom>` (safrans nommés) ; régime constant
de chaque ligne embrayée ; contexte publié par le module hélices, `ctx["helices"][i]` : n_P (tr/s), J_P, w_P, K_T, T
(N), et depuis 0.6.0 P_D (rapport pas/diamètre réel), K_Q, Q (N·m), puissance (W, SI), limite_charge (limiteur de
charge actif). Les valeurs attendues viennent des publications et de la fiche (`references`), jamais du code ni du
navire.toml testés ; le banc ne lit dans navire.toml que les clés d'interface du contrat (noms, Lpp, D_P, puissance
maximale déclarée…).

- **Puissance à une vitesse** (`puissance_a_vitesse`) : point d'autopropulsion sur le pas à U (route droite, barre
  nulle, régime constant), puis puissance de chaque ligne lue dans le contexte.
- **Vitesse à une puissance** (`vitesse_a_puissance`) : U tel que la puissance totale au point d'autopropulsion égale
  la puissance visée (essai de vitesse E1 : 85 à 90 % de la puissance maximale continue).
- **Route droite d'équilibre** (`equilibre_route_droite`) : u, v et barre tels que u̇ = v̇ = ṙ = 0 à r = 0, sous des
  ordres de machine fixés (essai E2 : une ligne au pas maximal, l'autre en drapeau ; la barre de route compense le
  moment de la ligne seule).
- **Sonde de la série B** (`SondeSerieB`) : K_T et K_Q publiés par le module hélices à J et P/D donnés, sur une copie du
  navire dont seules les clés d'interface de l'hélice changent (Z, AE_A0, P_D_max, puissance maximale portée hors
  d'atteinte pour que le limiteur de charge n'agisse pas) : contrôle de la série B de Wageningen contre des valeurs
  publiées (`references.SERIE_B_PUBLIEE`).
"""

from __future__ import annotations

import copy
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

import numpy as np

from pytheas.banc_essais.manoeuvres import (
    INDICE_U, NOEUD, PAS_ETABLISSEMENT, PasInsuffisant, PointAutopropulsion, etablir_actionneurs, ordres_barre,
    ordres_pas, point_autopropulsion_pas,
)
from pytheas.commun.types import Commandes, EnvironnementLocal, EtatNavire
from pytheas.serveur.integrateur import ModeleNavire, evaluer

GRANDEURS_HELICE = ("n_P", "J_P", "w_P", "P_D", "K_T", "K_Q", "T", "Q", "puissance", "limite_charge")


# --- Grandeurs des hélices -------------------------------------------------------------------------------
def grandeurs_helices(ctx: dict, helices: Sequence[str]) -> dict[str, dict[str, float]]:
    """Grandeurs publiées par le module hélices pour chaque ligne nommée ({nom: {grandeur: valeur}}).

    KeyError si une grandeur du contrat 0.6.0 (§ 2.2 : P_D, K_Q, Q, puissance, limite_charge) manque."""
    sortie = {}
    for i, nom in enumerate(helices):
        h = ctx["helices"][i]
        manquantes = [g for g in GRANDEURS_HELICE if g not in h]
        if manquantes:
            raise KeyError(f"ctx['helices'][{i}] ({nom}) : grandeurs absentes {manquantes} (contrat 0.6.0 § 2.2)")
        sortie[nom] = {g: (bool(h[g]) if g == "limite_charge" else float(h[g])) for g in GRANDEURS_HELICE}
    return sortie


@dataclass
class PointPuissance:
    """Route droite établie à U au point d'autopropulsion sur le pas, et grandeurs des hélices en ce point."""

    U: float                                    # m/s
    point: PointAutopropulsion
    helices: dict[str, dict[str, float]]        # grandeurs_helices au point

    @property
    def puissance_totale(self) -> float:
        """W, somme des lignes."""
        return sum(h["puissance"] for h in self.helices.values())

    @property
    def noeuds(self) -> float:
        return self.U / NOEUD


def puissance_a_vitesse(modele: ModeleNavire, U: float, helices: Sequence[str], safrans: Sequence[str] = (),
                        env: EnvironnementLocal | None = None, dt: float = PAS_ETABLISSEMENT,
                        drapeaux: Sequence[str] = (), depart: EtatNavire | None = None,
                        pas_estime: float | None = None) -> PointPuissance:
    """Point d'autopropulsion sur le pas à U (`point_autopropulsion_pas`, départ à chaud possible), puis puissance de
    chaque ligne."""
    env = env or EnvironnementLocal()
    point = point_autopropulsion_pas(modele, U, helices, safrans, env, dt, drapeaux, depart=depart,
                                     pas_estime=pas_estime)
    cmd = Commandes({**point.ordres_barre(0.0), **point.ordres_propulsion})
    _, ctx = evaluer(modele, point.etat, cmd, env)
    return PointPuissance(U, point, grandeurs_helices(ctx, helices))


def vitesse_a_puissance(modele: ModeleNavire, puissance: float, helices: Sequence[str], safrans: Sequence[str] = (),
                        env: EnvironnementLocal | None = None, dt: float = PAS_ETABLISSEMENT,
                        U_bas: float = 15 * NOEUD, U_haut: float = 25 * NOEUD, tolerance: float = 1e-6,
                        reference: PointPuissance | None = None) -> PointPuissance:
    """Vitesse (m/s) de route droite établie à laquelle la puissance totale au point d'autopropulsion vaut `puissance`
    (W), toutes lignes embrayées au même pas. Racine encadrée dans [U_bas, U_haut] (élargi si besoin ; une vitesse
    hors d'atteinte au pas maximal compte comme une puissance infinie), puis resserrée par fausse position modifiée
    jusqu'à un intervalle inférieur à `tolerance` (m/s). `reference` : point déjà calculé ; l'encadrement part alors
    de la vitesse que donne la loi P ∝ U³ depuis ce point (±2 %), et chaque calcul part à chaud du point le plus
    proche déjà calculé (même résultat, moins de calcul)."""
    env = env or EnvironnementLocal()
    cache: dict[float, PointPuissance | None] = {}
    if reference is not None:
        cache[reference.U] = reference
        U_estime = reference.U * (puissance / reference.puissance_totale) ** (1.0 / 3.0)
        U_bas, U_haut = 0.98 * U_estime, 1.02 * U_estime

    def P(U: float) -> float:
        if U not in cache:
            proches = sorted((abs(V - U), V) for V, q in cache.items() if q is not None)
            depart = cache[proches[0][1]].point if proches else None
            try:
                cache[U] = puissance_a_vitesse(modele, U, helices, safrans, env, dt,
                                               depart=None if depart is None else depart.etat,
                                               pas_estime=None if depart is None else depart.pas)
            except PasInsuffisant:
                cache[U] = None
        p = cache[U]
        return math.inf if p is None else p.puissance_totale

    for _ in range(20):
        if P(U_bas) < puissance:
            break
        U_bas *= 0.8
    else:
        raise RuntimeError("vitesse non encadrée par le bas")
    for _ in range(20):
        if P(U_haut) > puissance:
            break
        U_haut *= 1.2
    else:
        raise RuntimeError("vitesse non encadrée par le haut")
    bas, haut = U_bas, U_haut
    f_bas, f_haut = P(bas) - puissance, P(haut) - puissance
    cote = 0
    while haut - bas > tolerance:
        if math.isinf(f_haut):
            U = 0.5 * (bas + haut)              # pas maximal dépassé en haut : bissection
        else:
            U = (bas * f_haut - haut * f_bas) / (f_haut - f_bas)
        f_U = P(U) - puissance
        if f_U == 0.0:
            bas = haut = U
            break
        if f_U < 0.0:
            bas, f_bas = U, f_U
            if cote == -1 and not math.isinf(f_haut):
                f_haut *= 0.5                   # fausse position modifiée (« Illinois »)
            cote = -1
        else:
            haut, f_haut = U, f_U
            if cote == +1:
                f_bas *= 0.5
            cote = +1
    U = bas if abs(P(bas) - puissance) <= abs(P(haut) - puissance) else haut
    return cache[U]


# --- Route droite d'équilibre (une ligne en drapeau) ---------------------------------------------------------
@dataclass
class EquilibreRouteDroite:
    """Route droite établie (r = 0) sous des ordres de machine fixés : u, v, barre et résidus."""

    u: float                              # m/s
    v: float                              # m/s
    barre: float                          # rad, ordre de barre (le même sur tous les safrans)
    residus: tuple[float, float, float]   # u̇ (m/s²), v̇ (m/s²), ṙ (rad/s²)
    iterations: int
    etat: EtatNavire
    ordres: dict[str, float]
    helices: dict[str, dict[str, float]] = field(default_factory=dict)   # grandeurs_helices à l'équilibre
    safrans: list[dict] = field(default_factory=list)                     # ctx["safrans"] à l'équilibre

    @property
    def vitesse(self) -> float:
        return math.hypot(self.u, self.v)

    @property
    def derive(self) -> float:
        """Angle de dérive β = atan2(−v, u) (rad, convention du MMG : β > 0 quand v < 0)."""
        return math.atan2(-self.v, self.u)


def equilibre_route_droite(modele: ModeleNavire, ordres_machine: Mapping[str, float], helices: Sequence[str],
                           safrans: Sequence[str] = (), env: EnvironnementLocal | None = None,
                           dt: float = PAS_ETABLISSEMENT, u_depart: float = 18 * NOEUD,
                           barre_max: float = math.radians(35),
                           iterations_max: int = 60, tolerance: float = 1e-10) -> EquilibreRouteDroite:
    """(u, v, barre) tels que u̇ = v̇ = ṙ = 0 avec r = 0 (route droite tenue à la barre), sous `ordres_machine`.

    Newton sur trois inconnues, jacobienne par différences finies avant ; chaque évaluation établit les actionneurs
    (pas réel, barre réelle…) sous les ordres à vitesse tenue constante, puis lit les dérivées sur `evaluer`. Pas de
    Newton bornés (1 m/s, 0,5 m/s, 5°). Convergence : correction relative inférieure à `tolerance` et résidus
    inférieurs à 10⁻⁹ m/s² (ṙ·Lpp équivalent pris avec L = 1 m : ṙ < 10⁻⁹ rad/s²). RuntimeError sinon, ou si la barre
    d'équilibre dépasse `barre_max`."""
    env = env or EnvironnementLocal()
    ordres_machine = dict(ordres_machine)
    precedent = [modele.etat_initial(nu=(u_depart, 0.0, 0.0, 0.0, 0.0, 0.0))]

    def F(x: np.ndarray) -> tuple[np.ndarray, EtatNavire, Commandes]:
        u, v, barre = (float(c) for c in x)
        cmd = Commandes({**ordres_barre(safrans, barre), **ordres_machine})
        base = EtatNavire(precedent[0].eta.copy(), np.array([u, v, 0.0, 0.0, 0.0, 0.0]),
                          precedent[0].actionneurs.copy(), dict(precedent[0].discrets), precedent[0].aleas)
        etat = etablir_actionneurs(modele, base, cmd, env, dt)
        derivee, _ = evaluer(modele, etat, cmd, env)
        return np.array([derivee[INDICE_U], derivee[7], derivee[11]]), etat, cmd

    x = np.array([u_depart, 0.0, 0.0])
    r, etat, cmd = F(x)
    precedent[0] = etat
    bornes = np.array([1.0, 0.5, math.radians(5.0)])
    for iteration in range(1, iterations_max + 1):
        pas_fd = np.array([1e-5 * max(abs(x[0]), 1.0), 1e-5 * max(abs(x[0]), 1.0), 1e-6])
        jac = np.empty((3, 3))
        for k in range(3):
            xk = x.copy()
            xk[k] += pas_fd[k]
            jac[:, k] = (F(xk)[0] - r) / pas_fd[k]
        dx = np.linalg.solve(jac, -r)
        echelle = np.max(np.abs(dx) / bornes)
        if echelle > 1.0:
            dx /= echelle
        x = x + dx
        r, etat, cmd = F(x)
        precedent[0] = etat
        if abs(x[2]) > barre_max:
            raise RuntimeError(f"barre d'équilibre {math.degrees(x[2]):.2f}° au-delà de la barre maximale")
        if (np.max(np.abs(dx) / np.maximum(np.abs(x), [1.0, 1.0, 1.0])) < tolerance
                and np.max(np.abs(r)) < 1e-9):
            _, ctx = evaluer(modele, etat, cmd, env)
            return EquilibreRouteDroite(float(x[0]), float(x[1]), float(x[2]), tuple(float(c) for c in r), iteration,
                                        etat, dict(cmd.ordres), grandeurs_helices(ctx, helices),
                                        [dict(s) for s in ctx.get("safrans", [])])
    raise RuntimeError(f"équilibre non atteint en {iterations_max} itérations : x = {x}, résidus = {r}")


# --- Sonde de la série B de Wageningen ------------------------------------------------------------------------
def regler_partout(donnees: dict, cle: str, valeur) -> int:
    """Donne `valeur` à la clé `cle` dans toutes les tables du navire où elle figure (tables et listes de tables) ;
    renvoie le nombre de tables modifiées. Le banc ne crée aucune clé : ValueError si elle ne figure nulle part."""
    compte = 0

    def visiter(objet) -> None:
        nonlocal compte
        if isinstance(objet, dict):
            if cle in objet:
                objet[cle] = valeur
                compte += 1
            for sous in objet.values():
                visiter(sous)
        elif isinstance(objet, list):
            for sous in objet:
                visiter(sous)

    visiter(donnees)
    if compte == 0:
        raise ValueError(f"clé « {cle} » absente du navire (clé d'interface du contrat 0.6.0 § 2.1)")
    return compte


@dataclass(frozen=True)
class PointSerieB:
    J: float
    P_D: float
    K_T: float
    K_Q: float
    u: float               # m/s, vitesse d'avance du navire qui donne ce J


class SondeSerieB:
    """K_T et K_Q publiés par le module hélices pour une hélice B-Z-(AE/A0) au rapport P/D donné.

    Copie du navire où, dans chaque [[helices]], Z, AE_A0 et P_D_max prennent les valeurs voulues (le pas est ordonné à
    1, soit P/D = P_D_max exactement), et où la puissance maximale par ligne ([machine] puissance_max_kW) est portée à
    10¹² kW pour que le limiteur de charge n'agisse pas. Route droite, barre nulle, régime constant de la ligne ; la
    vitesse u qui donne J = u·(1 − w_P)/(n·D) est cherchée par la sécante sur le J_P publié. Le modèle est construit
    sans les modules vent et propulseurs_lateraux (sans effet sur les grandeurs de l'hélice).
    """

    def __init__(self, donnees: dict, Z: int, AE_A0: float, P_D: float, env: EnvironnementLocal | None = None,
                 dt: float = PAS_ETABLISSEMENT, indice: int = 0) -> None:
        from pytheas.banc_essais.manoeuvres import noms_helices, noms_safrans
        from pytheas.serveur.navire import modele_depuis_navire
        d = copy.deepcopy(donnees)
        for h in d["helices"]:
            for cle, valeur in (("Z", Z), ("AE_A0", AE_A0), ("P_D_max", P_D)):
                if cle not in h:
                    raise ValueError(f"[[helices]] : clé « {cle} » absente (contrat 0.6.0 § 2.1)")
                h[cle] = valeur
        regler_partout(d, "puissance_max_kW", 1e12)
        self.donnees = d
        self.Z, self.AE_A0, self.P_D = Z, AE_A0, P_D
        self.helices, self.safrans = noms_helices(d), noms_safrans(d)
        self.indice = indice
        self.D = float(d["helices"][indice]["D_P"])
        self.env = env or EnvironnementLocal(masse_volumique_eau=float(d["masse"]["masse_volumique_eau"]))
        self.dt = dt
        self.modele = modele_depuis_navire(d, desactives=("vent", "propulseurs_lateraux"))
        self.cmd = Commandes({**ordres_barre(self.safrans, 0.0), **ordres_pas(self.helices, 1.0)})
        self._etat = self.modele.etat_initial(nu=(1.0, 0.0, 0.0, 0.0, 0.0, 0.0))

    def _evaluer(self, u: float) -> dict:
        base = EtatNavire(self._etat.eta.copy(), np.array([u, 0.0, 0.0, 0.0, 0.0, 0.0]), self._etat.actionneurs.copy(),
                          dict(self._etat.discrets), self._etat.aleas)
        self._etat = etablir_actionneurs(self.modele, base, self.cmd, self.env, self.dt)
        _, ctx = evaluer(self.modele, self._etat, self.cmd, self.env)
        return ctx["helices"][self.indice]

    def __call__(self, J: float, tolerance: float = 1e-12) -> PointSerieB:
        h = self._evaluer(1.0)
        n, w = float(h["n_P"]), float(h["w_P"])
        if n <= 0.0:
            raise RuntimeError(f"régime nul sur l'hélice {self.indice} : ligne débrayée ?")
        u0 = J * n * self.D / (1.0 - w)
        h0 = self._evaluer(u0)
        if abs(h0["J_P"] - J) <= tolerance:
            return PointSerieB(float(h0["J_P"]), float(h0["P_D"]), float(h0["K_T"]), float(h0["K_Q"]), u0)
        u1 = u0 * (1.0 + 1e-3) + 1e-6
        h1 = self._evaluer(u1)
        for _ in range(20):
            if abs(h1["J_P"] - J) <= tolerance:
                return PointSerieB(float(h1["J_P"]), float(h1["P_D"]), float(h1["K_T"]), float(h1["K_Q"]), u1)
            pente = (h1["J_P"] - h0["J_P"]) / (u1 - u0)
            u0, h0 = u1, h1
            u1 = u1 + (J - h1["J_P"]) / pente
            h1 = self._evaluer(u1)
        raise RuntimeError(f"J = {J} non atteint (J_P publié {h1['J_P']})")

    def intersection(self, constante: float, puissance: int, J_bas: float, J_haut: float,
                     tolerance: float = 1e-9) -> PointSerieB:
        """J où K_T(J) = constante·J^puissance (bissection dans [J_bas, J_haut]) : point de fonctionnement d'une hélice
        dont la charge K_T/J² (diamètre donné) ou K_T/J⁴ (régime donné) est connue."""
        def g(J: float) -> float:
            return self(J).K_T - constante * J ** puissance
        g_bas, g_haut = g(J_bas), g(J_haut)
        if g_bas * g_haut > 0.0:
            raise ValueError("intersection non encadrée")
        while J_haut - J_bas > tolerance:
            milieu = 0.5 * (J_bas + J_haut)
            g_m = g(milieu)
            if g_bas * g_m <= 0.0:
                J_haut = milieu
            else:
                J_bas, g_bas = milieu, g_m
        return self(0.5 * (J_bas + J_haut))


def rendement_eau_libre(p: PointSerieB) -> float:
    """η₀ = J·K_T / (2π·K_Q)."""
    return p.J * p.K_T / (2.0 * math.pi * p.K_Q)


# --- Essais de vitesse et de puissance (E1, E2) -----------------------------------------------------------------
@dataclass
class EssaisVitesse:
    """E1 : deux lignes, puissance autour de la vitesse d'essai et vitesses aux fractions de la puissance maximale ;
    E2 : une ligne au pas maximal (limiteur de charge), l'autre en drapeau, route droite tenue à la barre."""

    puissance_max_totale: float                                       # W
    autour: dict[float, PointPuissance] = field(default_factory=dict)  # nœuds → point (V − tol, V, V + tol)
    a_puissance: dict[float, PointPuissance] = field(default_factory=dict)   # fraction → point
    une_ligne: dict[str, EquilibreRouteDroite] = field(default_factory=dict)  # ligne en drapeau → équilibre
    erreurs: dict[str, str] = field(default_factory=dict)             # essai → message (équilibre non trouvé…)


def essais_vitesse(modele: ModeleNavire, helices: Sequence[str], safrans: Sequence[str],
                   env: EnvironnementLocal | None, puissance_max_totale: float,
                   fractions: Sequence[float], vitesse_noeuds: float, tolerance_noeuds: float,
                   barre_max: float = math.radians(35.0), dt: float = PAS_ETABLISSEMENT) -> EssaisVitesse:
    """E1 et E2 (contrat 0.6.0 § 3) : voir EssaisVitesse. Navire à deux lignes nommées."""
    env = env or EnvironnementLocal()
    e = EssaisVitesse(puissance_max_totale)
    precedent: PointPuissance | None = None
    for V in (vitesse_noeuds, vitesse_noeuds - tolerance_noeuds, vitesse_noeuds + tolerance_noeuds):
        try:
            e.autour[V] = precedent = puissance_a_vitesse(
                modele, V * NOEUD, helices, safrans, env, dt,
                depart=None if precedent is None else precedent.point.etat,
                pas_estime=None if precedent is None else precedent.point.pas)
        except PasInsuffisant as erreur:
            e.erreurs[f"E1 {V:.1f} nœuds"] = str(erreur)
    e.autour = dict(sorted(e.autour.items()))
    for fraction in fractions:
        e.a_puissance[fraction] = vitesse_a_puissance(modele, fraction * puissance_max_totale, helices, safrans, env,
                                                      dt, reference=e.autour.get(vitesse_noeuds))
    for drapeau in helices:
        actives = [nom for nom in helices if nom != drapeau]
        ordres = ordres_pas(helices, {nom: (0.0 if nom == drapeau else 1.0) for nom in helices}, {drapeau: True})
        try:
            e.une_ligne[drapeau] = equilibre_route_droite(modele, ordres, helices, safrans, env, dt,
                                                          barre_max=barre_max)
        except (RuntimeError, np.linalg.LinAlgError) as erreur:
            e.erreurs[f"E2 ligne {drapeau} en drapeau ({', '.join(actives)} seule)"] = str(erreur)
    return e

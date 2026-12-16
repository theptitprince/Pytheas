# ETDEL © 2026 — banc d'essais : jalon J4 (arrêts, marche arrière, évitage, courant de travers, U → 0, air de lancement)
"""Manœuvres et mesures du jalon J4 (essais E4-1 à E4-12 de la note de construction du jalon, § 7), le navire restant
une boîte noire.

Le navire n'est connu que par les interfaces du registre (`pytheas.serveur.physique`) et du contrat J4 ; les valeurs
attendues viennent des publications et de la note (`references`, bloc « Jalon J4 »), jamais du code ni des navire.toml
testés. Interfaces dont se sert ce module :

- ordres « regime » / « regime_<nom> » en tr/s, **négatifs en arrière** (hélices à pas fixe) ; « pas_<nom> » en
  fraction de P_D_max, **négatif en pas inversé** jusqu'à −1,0 (Ferry 215 m, 0.13.1) ; « barre », « barre_<nom> »,
  « propulseur_<nom> » (registre 0.6.0) ; mode du ferry de 215 m : ordre « mode_<nom> » (registre J4 : 0 combiné,
  1 manœuvre, codes `protocole.MODE_COMBINE` et `MODE_MANOEUVRE`), cherché dans les commandes du modèle (`ordres_mode`) ;
- régime réel de chaque hélice : `ctx["helices"][i]["n_P"]` (tr/s, signé) ; poussée `T` ; pas réel : actionneur
  « pas_<nom> » (fraction de P_D_max) ; limiteur de charge : `pas_limite`, `pas_limite_arriere` (fractions de P_D_max)
  et `limite_charge` du même contexte ;
- pression des bouteilles d'air de lancement : actionneur « pression_air » du registre, **en bar** (registre J4 ;
  publiée en Pa aux postes) ; le banc la convertit et ne manipule que des Pa (`pression_air_pa`, `avec_pression_air`) ;
  alarmes et refus de lancement : clés des états discrets (`EtatNavire.discrets`) ou du contexte `ctx["machine"]`
  dont le nom contient « alarme », « refus » ou « echec » (`etats_machine` ; registre : ctx["machine"]["air"]
  alarme_basse_pression et lancement_refuse) ; interface absente : `InterfaceAbsente` (échec de l'essai) ;
- essais à **régime imposé** (balayages de continuité, non-régression J1, arrêt d'Okuda à loi de régime imposée, arrêt
  de la maquette du KVLCC2) : la section [machine] du navire reçoit type = "regime_constant" (`regime_impose`), type
  gardé par J4 pour le banc J1 et les essais publiés à régime imposé (note J4 § 4.1). Le régime réel est alors l'ordre ;
- essais à la **machine du navire** : [machine.dynamique] mise à la place de [machine] (`machine.avec_machine_dynamique`,
  registre J4, comme le fait l'exercice) ; au départ, machine mise en service sous les ordres de départ
  (`machine.etablir_machine` : moteur lancé, bouteilles pleines ; `en_service`) ; machine à modes (Ferry 215 m) : l'ordre
  « pas_<nom> » est la position du levier (−1 à +1 ; mode manœuvre : pas = levier en avant, levier × |pas arrière
  maximal| en arrière ; mode combiné : entrée du combinateur), le pas réel restant l'actionneur « pas_<nom> ».

Les essais à la machine du navire (arrêt d'urgence du KVLCC2 et du ferry de 215 m, machine, évitage, marche arrière) partent
d'un état établi par une intégration « cinématique » (vitesses imposées, `preparer`) d'une durée fixée, qui laisse la
machine, les bouteilles et le pas atteindre leur régime sous les ordres de départ sans que le navire bouge.
"""

from __future__ import annotations

import copy
import dataclasses
import math
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field

import numpy as np

from pytheas.banc_essais import references
from pytheas.banc_essais.grandeurs import distance_parcourue
from pytheas.banc_essais.manoeuvres import (
    NOEUD, NOM_NAVIRE, Enregistrement, _Enregistreur, _monde, a_pas_variable,
)
from pytheas.commun.bibliotheque import MACHINE_REGIME_CONSTANT
from pytheas.commun.protocole import MODE_COMBINE, MODE_MANOEUVRE
from pytheas.commun.types import Commandes, EnvironnementLocal, EtatNavire, POINTS_COURANT
from pytheas.serveur.commandes import commandes_modele, developper, familles_modele
from pytheas.serveur.integrateur import ModeleNavire, evaluer
from pytheas.serveur.physique.machine import etablir_machine
from pytheas.serveur.monde import PAS_NOMINAL

TR_MIN = 1.0 / 60.0          # tr/s par tr/min
BAR = 1.0e5                  # Pa
MODULES_NON_COQUE = ("machine", "helices", "safrans", "propulseurs_lateraux", "vent", "mouillage", "contacts",
                     "petits_fonds")


class InterfaceAbsente(LookupError):
    """Une grandeur ou une commande de l'interface J4 n'est pas (encore) publiée par le modèle."""


# --- Machine à régime imposé ------------------------------------------------------------------------------------
def regime_impose(donnees: dict) -> dict:
    """Copie de `donnees` dont la machine impose le régime ordonné (type « regime_constant ») : navires à pas fixe
    seulement ; un navire à pas variable, ou sans section [machine], est rendu tel quel (copie)."""
    donnees = copy.deepcopy(donnees)
    if not a_pas_variable(donnees) and isinstance(donnees.get("machine"), dict):
        donnees["machine"]["type"] = MACHINE_REGIME_CONSTANT
    return donnees


def sans_modules_sauf(*garder: str) -> tuple[str, ...]:
    """Modules à désactiver pour ne garder que `garder` (ex. la coque seule)."""
    return tuple(nom for nom in MODULES_NON_COQUE + ("coque",) if nom not in garder)


# --- Accès aux grandeurs de l'interface ---------------------------------------------------------------------------
ACTIONNEUR_PRESSION_AIR = "pression_air"   # registre J4 (pytheas.serveur.physique), en bar
UNITE_PRESSION_AIR = 1.0e5                  # Pa par unité de l'actionneur (bar)


def variable_pression_air(modele: ModeleNavire) -> str:
    """Nom de l'actionneur de pression des bouteilles d'air de lancement (voir l'en-tête)."""
    if ACTIONNEUR_PRESSION_AIR not in modele.variables:
        raise InterfaceAbsente(f"aucun actionneur « {ACTIONNEUR_PRESSION_AIR} » parmi {list(modele.variables)}")
    return ACTIONNEUR_PRESSION_AIR


def pression_air_pa(modele: ModeleNavire, etat: EtatNavire) -> float:
    """Pression des bouteilles d'air de lancement (Pa)."""
    return float(etat.actionneurs[modele.variables.index(variable_pression_air(modele))]) * UNITE_PRESSION_AIR


def avec_pression_air(modele: ModeleNavire, etat: EtatNavire, pression_pa: float) -> EtatNavire:
    """Copie de `etat` dont les bouteilles d'air de lancement sont à `pression_pa` (Pa)."""
    return avec_actionneurs(modele, etat, {variable_pression_air(modele): pression_pa / UNITE_PRESSION_AIR})


def avec_actionneurs(modele: ModeleNavire, etat: EtatNavire, valeurs: Mapping[str, float]) -> EtatNavire:
    """Copie de `etat` où les actionneurs nommés reçoivent les valeurs données."""
    a = etat.actionneurs.copy()
    for nom, valeur in valeurs.items():
        if nom not in modele.variables:
            raise InterfaceAbsente(f"actionneur « {nom} » absent ({list(modele.variables)})")
        a[modele.variables.index(nom)] = float(valeur)
    return EtatNavire(etat.eta.copy(), etat.nu.copy(), a, copy.deepcopy(etat.discrets), copy.deepcopy(etat.aleas))


def avec_vitesses(etat: EtatNavire, u: float, v: float = 0.0, r: float = 0.0) -> EtatNavire:
    nu = np.zeros(6)
    nu[0], nu[1], nu[5] = u, v, r
    return EtatNavire(etat.eta.copy(), nu, etat.actionneurs.copy(), copy.deepcopy(etat.discrets),
                      copy.deepcopy(etat.aleas))


def _cles_machine(source, chemin: str = "") -> dict[str, object]:
    sortie: dict[str, object] = {}
    if isinstance(source, Mapping):
        for cle, valeur in source.items():
            nom = f"{chemin}{cle}"
            if isinstance(valeur, (Mapping, list, tuple)):
                sortie.update(_cles_machine(valeur, nom + "."))
            elif isinstance(valeur, bool) and any(m in str(cle).lower() for m in ("alarme", "refus", "echec")):
                sortie[nom] = valeur        # drapeaux seulement (pas les seuils publiés à côté : alarme_bar…)
    elif isinstance(source, (list, tuple)):
        for i, valeur in enumerate(source):
            sortie.update(_cles_machine(valeur, f"{chemin}{i}."))
    return sortie


def etats_machine(etat: EtatNavire, ctx: Mapping | None = None) -> dict[str, object]:
    """Alarmes et refus de lancement publiés (états discrets, puis ctx["machine"]) : {chemin de la clé: booléen}."""
    sortie = _cles_machine(etat.discrets, "discrets.")
    if ctx is not None and "machine" in ctx:
        sortie.update(_cles_machine(ctx["machine"], "ctx.machine."))
    return sortie


CODES_MODE = {"combine": MODE_COMBINE, "manoeuvre": MODE_MANOEUVRE}   # registre J4 : 0 combiné, 1 manœuvre


def ordres_mode(modele: ModeleNavire, helices: Sequence[str], mode: str) -> dict[str, float]:
    """Ordre de mode du ferry de 215 m (« combine » ou « manoeuvre », contrat J4 § 5) en code du registre (0 ou 1),
    d'après les commandes du modèle : « mode_<ligne> » pour chaque ligne s'il existe, sinon « mode »."""
    if mode not in CODES_MODE:
        raise ValueError(f"mode « {mode} » : « combine » ou « manoeuvre » attendu")
    code = CODES_MODE[mode]
    noms = set(commandes_modele(modele))
    if helices and all(f"mode_{h}" in noms for h in helices):
        return {f"mode_{h}": code for h in helices}
    if "mode" in noms:
        return {"mode": code}
    raise InterfaceAbsente(f"aucune commande de mode parmi les commandes du modèle {sorted(noms)}")


# --- Simulation avec sondes ----------------------------------------------------------------------------------------
@dataclass
class Serie:
    """Enregistrement d'une manœuvre et grandeurs sondées dans le contexte (un échantillon tous les `sonder_tous` pas).

    n_P, T : (N, nombre d'hélices), tr/s et N ; pression : Pa (NaN sans air de lancement) ; machine : alarmes et refus
    (`etats_machine`) à chaque échantillon ; tau : torseur total (X, Y, N) ; limiteur : grandeurs `SONDES_LIMITEUR` de
    chaque hélice à chaque échantillon (absentes si l'hélice ne les publie pas)."""

    rec: Enregistrement
    n_P: np.ndarray
    T: np.ndarray
    pression: np.ndarray
    tau: np.ndarray
    machine: list[dict]
    ordres: list[tuple[float, dict]] = field(default_factory=list)
    limiteur: list[list[dict]] = field(default_factory=list)
    sondes: list = field(default_factory=list)      # rendus de `sonde` (simuler), un par échantillon

    @property
    def t(self) -> np.ndarray:
        return self.rec.t

    def regime_tr_min(self, i: int = 0) -> np.ndarray:
        return self.n_P[:, i] / TR_MIN


# Limiteur de charge du pas variable (§ 5.4) : bornes avant et arrière du pas (fractions de P_D_max), drapeau.
SONDES_LIMITEUR = ("pas_limite", "pas_limite_arriere", "limite_charge", "puissance")   # puissance (W) : E4-18


def simuler(modele: ModeleNavire, etat: EtatNavire, programme: Sequence[tuple[float, Mapping]] = (),
            duree: float = 60.0, env: EnvironnementLocal | None = None, dt: float = PAS_NOMINAL,
            loi: Callable[[float], Mapping | None] | None = None,
            arret: Callable[[EtatNavire, float], bool] | None = None, sonder_tous: int = 1,
            cinematique: bool = False, essai: str = "J4", U0: float = 0.0, Lpp: float = 1.0,
            sonde: Callable[[ModeleNavire, EtatNavire, Commandes, EnvironnementLocal, dict], object] | None = None
            ) -> Serie:
    """Manœuvre depuis `etat` : ordres du `programme` ((instant, ordres), appliqués au début du premier pas qui
    commence à cet instant ou après, comme un ordre reçu d'un poste, § 4.8), puis ordres de `loi(t)` à chaque pas (si
    elle rend des ordres), jusqu'à `duree` ou jusqu'à ce que `arret(etat, t)` soit vrai (testé après chaque pas).
    `cinematique` : vitesses imposées (celles de `etat`), seuls les actionneurs évoluent. Les grandeurs du contexte
    sont relevées avec les ordres en vigueur pendant le pas qui suit l'échantillon ; `sonde(modele, etat, ordres, env,
    ctx)`, si donnée, est appelée à chaque échantillon et son rendu gardé dans `Serie.sondes`."""
    env = env or EnvironnementLocal()
    m = dataclasses.replace(modele, dynamique=False) if cinematique else modele
    familles = familles_modele(m)
    monde = _monde(m, etat, dt, env)
    rec = _Enregistreur(m)
    try:
        nom_air = variable_pression_air(m)
    except InterfaceAbsente:
        nom_air = None
    a_donner = sorted(((float(i), dict(o)) for i, o in programme), key=lambda x: x[0])
    courantes = Commandes()
    n_P, T, pression, tau, machine, donnes, limiteur, sondes = [], [], [], [], [], [], [], []
    barre = 0.0
    nombre_pas = int(math.ceil(duree / dt - 1e-9))
    debut = time.perf_counter()
    k = 0
    for numero in range(nombre_pas + 1):
        heure = monde.heure
        nouveaux: dict = {}
        while k < len(a_donner) and a_donner[k][0] <= heure + 1e-9 * dt:
            nouveaux.update(a_donner[k][1])
            k += 1
        if loi is not None:
            ordres_loi = loi(heure)
            if ordres_loi:
                nouveaux.update(ordres_loi)
        if nouveaux:
            monde.recevoir(NOM_NAVIRE, nouveaux)
            courantes = courantes.avec(developper(nouveaux, familles))
            donnes.append((heure, dict(nouveaux)))
            barre = float(nouveaux.get("barre", next((v for c, v in nouveaux.items() if c.startswith("barre_")),
                                                     barre)))
        etat_courant = monde.etats[NOM_NAVIRE]
        dernier = numero == nombre_pas or (arret is not None and numero > 0 and arret(etat_courant, heure))
        if numero % sonder_tous == 0 or dernier:
            _, ctx = evaluer(m, etat_courant, courantes, env)
            rec.noter(heure, etat_courant, barre)
            helices = ctx.get("helices", [])
            n_P.append([float(h.get("n_P", math.nan)) for h in helices])
            T.append([float(h.get("T", math.nan)) for h in helices])
            pression.append(pression_air_pa(m, etat_courant) if nom_air else math.nan)
            tau.append(np.asarray(ctx["tau"], dtype=float)[[0, 1, 5]])
            machine.append(etats_machine(etat_courant, ctx))
            limiteur.append([{c: h[c] for c in SONDES_LIMITEUR if c in h} for h in helices])
            if sonde is not None:
                sondes.append(sonde(m, etat_courant, courantes, env, ctx))
        if dernier:
            break
        monde.avancer()
    rec_final = rec.resultat(math.nan, U0, Lpp, dt, time.perf_counter() - debut,
                             {"essai": essai, "pas": monde.numero_pas})
    nh = max((len(x) for x in n_P), default=0)
    return Serie(rec_final, np.array(n_P, dtype=float).reshape(len(n_P), nh),
                 np.array(T, dtype=float).reshape(len(T), nh), np.array(pression), np.array(tau), machine, donnes, limiteur, sondes)


def en_service(modele: ModeleNavire, etat: EtatNavire, ordres: Mapping) -> EtatNavire:
    """Copie de `etat` dont la machine (dynamique) est en service sous `ordres` (registre J4 : `etablir_machine` au
    départ d'un exercice ; moteur lancé, bouteilles d'air pleines) ; sans machine dynamique, copie inchangée."""
    return etablir_machine(modele, etat, Commandes(developper(dict(ordres), familles_modele(modele))))


def preparer(modele: ModeleNavire, etat: EtatNavire, ordres: Mapping, duree: float,
             env: EnvironnementLocal | None = None, dt: float = PAS_NOMINAL) -> EtatNavire:
    """État de départ établi : machine mise en service sous `ordres` (`en_service`), `ordres` donnés à t = 0, vitesses
    de `etat` imposées pendant `duree` (s) ; position et cap remis à ceux de `etat`, vitesses inchangées, actionneurs et
    états discrets ceux de la fin."""
    env = env or EnvironnementLocal()
    m = dataclasses.replace(modele, dynamique=False)
    etat = en_service(m, etat, ordres)
    monde = _monde(m, etat, dt, env)
    monde.recevoir(NOM_NAVIRE, ordres)
    for _ in range(int(math.ceil(duree / dt - 1e-9))):
        monde.avancer()
    fin = monde.etats[NOM_NAVIRE]
    return EtatNavire(etat.eta.copy(), etat.nu.copy(), fin.actionneurs.copy(), copy.deepcopy(fin.discrets),
                      copy.deepcopy(fin.aleas))


# --- Arrêt ------------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Arret:
    """Grandeurs d'un arrêt, mesurées depuis l'ordre (t = 0) dans le repère de la route initiale : x en avant, y sur
    tribord. Arrêt : premier instant où la vitesse longitudinale u s'annule (interpolée entre deux échantillons)."""

    arrete: bool
    t_s: float | None            # s
    x_s: float | None            # m, avance (head reach)
    y_s: float | None            # m, déviation latérale (> 0 sur tribord)
    course: float | None         # m, distance parcourue sur la trajectoire (track reach)
    delta_psi: float | None      # rad, changement de cap à l'arrêt (> 0 sur tribord)
    Lpp: float

    def en_L(self, x: float | None) -> float | None:
        return None if x is None else x / self.Lpp


def mesurer_arret(rec: Enregistrement, Lpp: float) -> Arret:
    t, n, e, psi, u = rec.t, rec.n, rec.e, rec.psi, rec.nu[:, 0]
    psi0 = psi[0]
    dn, de = n - n[0], e - e[0]
    x = dn * math.cos(psi0) + de * math.sin(psi0)
    y = -dn * math.sin(psi0) + de * math.cos(psi0)
    s = distance_parcourue(n, e)
    indices = np.flatnonzero(u[1:] <= 0.0)
    if indices.size == 0:
        return Arret(False, None, None, None, None, None, Lpp)
    i = int(indices[0]) + 1
    a, b = u[i - 1], u[i]
    f = 0.0 if a == b else a / (a - b)

    def interp(serie: np.ndarray) -> float:
        return float(serie[i - 1] + f * (serie[i] - serie[i - 1]))

    return Arret(True, interp(t), interp(x), interp(y), interp(s), interp(psi) - float(psi0), Lpp)


def instant_premier(t: np.ndarray, condition: np.ndarray) -> float | None:
    """Premier instant où `condition` est vraie (None si jamais)."""
    i = np.flatnonzero(condition)
    return None if i.size == 0 else float(t[int(i[0])])


def delai_poussee_arriere(serie: Serie, regime_ordonne: float,
                          fraction: float = references.FRACTION_ARRIERE_ETABLIE) -> float | None:
    """Délai t de la formule de Circ.1053 : premier instant où le régime réel moyen des hélices atteint `fraction` du
    régime arrière ordonné (tr/s, négatif)."""
    moyen = np.nanmean(serie.n_P, axis=1)
    return instant_premier(serie.t, moyen <= fraction * regime_ordonne)


# --- Continuité des efforts (E4-1) ---------------------------------------------------------------------------------
@dataclass(frozen=True)
class Saut:
    x: float                     # abscisse du saut (paramètre balayé)
    gauche: tuple[float, ...]    # (X, Y, N) de part et d'autre, après bissection
    droite: tuple[float, ...]
    ecart: float                 # écart rapporté aux échelles


@dataclass
class Balayage:
    nom: str
    x: np.ndarray
    valeurs: np.ndarray          # (N, 3) : X, Y, N
    sauts: list[Saut]
    non_finis: list[float]       # abscisses où un effort n'est pas fini
    echelles: tuple[float, float, float]
    evaluations: int = 0


def balayer(nom: str, f: Callable[[float], np.ndarray], a: float, b: float, n: int,
            echelles: Sequence[float], bissections: int = 40, tolerance: float = 1e-6) -> Balayage:
    """Balayage de f (efforts X, Y, N) sur [a, b] en n intervalles. Un saut est détecté par bissection : dans chaque
    intervalle où l'écart (rapporté aux `echelles`) dépasse `tolerance`, on garde la moitié où l'écart est le plus
    grand ; pour une fonction continue, l'écart décroît comme la largeur de l'intervalle (2⁻⁴⁰ après 40 bissections),
    alors qu'un saut garde sa hauteur. Critère de l'agent validation : saut entre deux pas fins borné par la pente
    locale ; ici, borné par `tolerance` après raffinement."""
    e = np.asarray(echelles, dtype=float)
    xs = np.linspace(a, b, n + 1)
    compte = [0]

    def g(x: float) -> np.ndarray:
        compte[0] += 1
        return np.asarray(f(float(x)), dtype=float)

    valeurs = np.array([g(x) for x in xs])
    non_finis = [float(x) for x, v in zip(xs, valeurs) if not np.all(np.isfinite(v))]
    sauts: list[Saut] = []

    def ecart(p: np.ndarray, q: np.ndarray) -> float:
        d = np.abs(q - p) / e
        return float(np.max(d)) if np.all(np.isfinite(d)) else math.inf

    for i in range(n):
        lo, hi, flo, fhi = xs[i], xs[i + 1], valeurs[i], valeurs[i + 1]
        if ecart(flo, fhi) <= tolerance:
            continue
        continu = False
        for _ in range(bissections):
            mid = 0.5 * (lo + hi)
            if mid in (lo, hi):
                break
            fm = g(mid)
            dl, dr = ecart(flo, fm), ecart(fm, fhi)
            if max(dl, dr) <= tolerance:
                continu = True
                break
            if dl >= dr:
                hi, fhi = mid, fm
            else:
                lo, flo = mid, fm
        reste = ecart(flo, fhi)
        if not continu and reste > tolerance:
            sauts.append(Saut(float(0.5 * (lo + hi)), tuple(flo.tolist()), tuple(fhi.tolist()), reste))
    return Balayage(nom, xs, valeurs, sauts, non_finis, tuple(e.tolist()), compte[0])


def torseur_plan(modele: ModeleNavire, etat: EtatNavire, cmd: Commandes,
                 env: EnvironnementLocal | None = None) -> np.ndarray:
    """(X, Y, N) total des modules (N, N·m) pour un état et des commandes donnés."""
    _, ctx = evaluer(modele, etat, cmd, env or EnvironnementLocal())
    return np.asarray(ctx["tau"], dtype=float)[[0, 1, 5]]


def echelles_efforts(rho: float, Lpp: float, d: float, U: float) -> tuple[float, float, float]:
    """Échelles des efforts : ½ρ·L·d·U² pour X et Y, ½ρ·L²·d·U² pour N."""
    F0 = 0.5 * rho * Lpp * d * U * U
    return F0, F0, F0 * Lpp


# --- Courant de travers (E4-3) --------------------------------------------------------------------------------------
def environnement_courant(rho: float, vitesse: float, direction: float = math.pi / 2.0) -> EnvironnementLocal:
    """Eau profonde, courant uniforme `vitesse` (m/s) portant vers `direction` (rad, repère de calcul, 0 = Nord grille ;
    π/2 : vers l'Est, soit de bâbord vers tribord pour un navire au cap 0)."""
    courant = np.zeros((len(POINTS_COURANT), 3))
    courant[:, 0] = vitesse * math.cos(direction)
    courant[:, 1] = vitesse * math.sin(direction)
    return EnvironnementLocal(courant=courant, masse_volumique_eau=rho)


@dataclass(frozen=True)
class DeriveCourant:
    serie: Serie
    delta_psi_deg: float         # changement de cap à la fin (°, > 0 sur tribord)
    taux_moyen_deg_min: float    # °/min, moyen sur l'essai
    r_max_deg_min: float         # °/min


def navire_stoppe_dans_courant(modele: ModeleNavire, etat: EtatNavire, ordres: Mapping, env: EnvironnementLocal,
                               duree: float = references.E4_3_DUREE_S, dt: float = PAS_NOMINAL) -> DeriveCourant:
    """Navire stoppé sur le fond (u = v = r = 0, cap 0) à t = 0 dans le courant de `env`, ordres fixes."""
    serie = simuler(modele, avec_vitesses(etat, 0.0), [(0.0, ordres)], duree, env, dt, sonder_tous=5,
                    essai="courant de travers")
    psi = serie.rec.psi
    dpsi = math.degrees(float(psi[-1] - psi[0]))
    r = np.degrees(serie.rec.nu[:, 5]) * 60.0
    return DeriveCourant(serie, dpsi, dpsi / (duree / 60.0), float(np.max(np.abs(r))))


# --- Évitage sur place (E4-9) ------------------------------------------------------------------------------------
@dataclass(frozen=True)
class EvitageJ4:
    serie: Serie
    r_fin_deg_min: float
    r_max_deg_min: float
    variation_derniere_minute: float      # |r(fin) − r(fin − 60 s)| / |r(fin)|
    vitesse_max: float                    # m/s, vitesse fond du milieu
    deplacement: float                    # m, du milieu depuis le départ
    temps_90: float | None
    temps_180: float | None
    x_pivot: float | None                 # m, −v/r à la fin

    @property
    def fini(self) -> bool:
        return bool(np.all(np.isfinite(self.serie.rec.eta)) and np.all(np.isfinite(self.serie.rec.nu)))


def evitage(modele: ModeleNavire, etat: EtatNavire, ordres: Mapping, duree: float,
            env: EnvironnementLocal | None = None, dt: float = PAS_NOMINAL) -> EvitageJ4:
    """Depuis `etat` au repos, `ordres` donnés à t = 0 et tenus pendant `duree` (s)."""
    serie = simuler(modele, avec_vitesses(etat, 0.0), [(0.0, ordres)], duree, env, dt, sonder_tous=5,
                    essai="évitage sur place")
    rec = serie.rec
    r = rec.nu[:, 5]
    t = rec.t
    i60 = int(np.searchsorted(t, t[-1] - 60.0))
    variation = abs(r[-1] - r[i60]) / abs(r[-1]) if r[-1] != 0.0 else math.inf
    ecart = np.abs(rec.psi - rec.psi[0])
    U = np.hypot(rec.nu[:, 0], rec.nu[:, 1])
    return EvitageJ4(serie, math.degrees(r[-1]) * 60.0, math.degrees(float(np.max(np.abs(r)))) * 60.0,
                     float(variation), float(np.max(U)),
                     float(math.hypot(rec.n[-1] - rec.n[0], rec.e[-1] - rec.e[0])),
                     instant_premier(t, ecart >= math.pi / 2), instant_premier(t, ecart >= math.pi),
                     None if r[-1] == 0.0 else float(-rec.nu[-1, 1] / r[-1]))


# --- Décroissance de la giration au repos (E4-12) ------------------------------------------------------------------
def demi_vie_giration(serie: Serie) -> float | None:
    """Instant où la vitesse de giration est tombée à la moitié de sa valeur initiale."""
    r = np.abs(serie.rec.nu[:, 5])
    return instant_premier(serie.t, r <= 0.5 * r[0])


def noeuds(U: float) -> float:
    return U / NOEUD


# --- Graphiques (rapport) -----------------------------------------------------------------------------------------
def tracer_serie(serie: Serie, chemin, titre: str, Lpp: float) -> None:
    """Trajectoire (en L), vitesses et régimes d'une manœuvre J4 (matplotlib, sans écran)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rec = serie.rec
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.5))
    psi0 = rec.psi[0]
    dn, de = rec.n - rec.n[0], rec.e - rec.e[0]
    x = (dn * math.cos(psi0) + de * math.sin(psi0)) / Lpp
    y = (-dn * math.sin(psi0) + de * math.cos(psi0)) / Lpp
    axes[0].plot(y, x)
    axes[0].set_xlabel("y/L (tribord)")
    axes[0].set_ylabel("x/L")
    axes[0].set_aspect("equal", adjustable="datalim")
    axes[0].grid(True)
    axes[1].plot(rec.t, rec.nu[:, 0], label="u (m/s)")
    axes[1].plot(rec.t, rec.nu[:, 1], label="v (m/s)")
    axes[1].plot(rec.t, np.degrees(rec.nu[:, 5]) * 60.0, label="r (°/min)")
    axes[1].set_xlabel("t (s)")
    axes[1].legend()
    axes[1].grid(True)
    for i in range(serie.n_P.shape[1]):
        axes[2].plot(rec.t, serie.n_P[:, i] / TR_MIN, label=f"n hélice {i} (tr/min)")
    axes[2].set_xlabel("t (s)")
    if serie.n_P.shape[1]:          # coque seule : aucune hélice
        axes[2].legend()
    axes[2].grid(True)
    fig.suptitle(titre)
    fig.tight_layout()
    fig.savefig(chemin, dpi=110)
    plt.close(fig)

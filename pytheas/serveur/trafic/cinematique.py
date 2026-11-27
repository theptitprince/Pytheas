# ETDEL © 2026 — PNJ cinématiques : route géométrique, vitesse et giration bornées, mouvements illustratifs
"""Navires sans cabine (PNJ) cinématiques (0.18.0, jalon J10 ; décision d'ETDEL du 02/11/2026 : alléger le processeur).

Un PNJ ne suit pas la physique : ni barre, ni hélice, ni modèle MMG, ni RK4. Il avance à la vitesse voulue (nœuds
donnés par l'instructeur ou le scénario), suit sa route par une géométrie simple (segments droits et arcs de cercle
tangents), prend et casse son erre à accélération bornée, et porte des mouvements de plateforme (roulis, tangage,
pilonnement) illustratifs. Il reste un objet du monde : position, cap et vitesses publiés (poste instructeur, vues
3D, AIS des cabines), contacts examinés par le monde (abordage avec un navire d'élève, échouage : il est alors figé et
ce module ne l'avance plus), feux et marques tenus par le serveur (`feux_navire.feux_pnj`).

**Cinématique pure** : ni le vent ni le courant ne déplacent un PNJ (la vitesse donnée est sa vitesse fond, dans
l'axe ; pas de dérive) ; le vent ne change que l'amplitude de ses mouvements illustratifs.

Contrat (§ 4.5, § 4.8) : fonctions pures. Tout ce qui évolue est dans `EtatNavire` : pose dans η (n, e, cap grille ;
pilonnement z, roulis φ, tangage θ illustratifs), vitesses dans ν (u = vitesse fond dans l'axe, v = 0, ẇ, p, q, r) ;
suivi de route dans `discrets["route"]` (JSON pur, la route canonique rangée telle quelle sous « route »), mouvements
dans `discrets["mouvements"]` (phases tirées une fois, hauteur de mer suivie). Les seules données hors état sont les
paramètres du navire (`ParametresCinematiques`, figés, tirés de navire.toml par `parametres_cinematiques`, sans
évaluation de module). Le monde (`pytheas.serveur.monde`) appelle `avancer_pnj` à chaque pas pour chaque PNJ non figé,
après les environnements locaux et l'examen des contacts : déterministe, rejoué au bit près sans journal propre (la
route et ses changements sont journalisés par le monde).

Route canonique (interfaces de J10 § 1, protocole) :
    {"points": [{"n", "e", "vitesse": m/s | None, "attente": s, "rayon": m | None, "barre": rad | None,
                 "statut" (facultatif)}, …],
     "vitesse": m/s, "depart": s | None, "fin": "stopper" | "boucler" | "disparaitre" | "mouiller"}

Statut de navigation (§ 9.3) : `discrets["statut"]` (absent : par défaut), posé à la création ; quand le navire
passe un point qui porte un `statut` (événement « point »), il le prend (événement « statut »). Feux, marques et
statut AIS en découlent (`feux_navire.STATUTS`). 0.31.0 : un navire « a_quai » (posé contre sa face par
`exercice.accoster`, `discrets["quai"]`) repasse « route » dès qu'il prend de l'erre (u > 0, événement « statut ») ;
`quai` est retiré au premier point de route passé ; ses mouvements illustratifs ne changent pas.

Vitesse
-------
u tend vers la vitesse voulue U_c, montée à ACCELERATION au plus, descente à DECELERATION au plus (constantes du
navire, `ParametresCinematiques`). U_c : vitesse du segment ; avant un point plus lent, décélération anticipée
U_c = min(U, √(U_s² + 2·a·s)) (s : distance restante jusqu'au début du virage du point, où la vitesse change ; U_s :
vitesse du segment suivant) ; avant un point d'arrêt (attente, fin « stopper » ou « mouiller »), U_c = min(U, √(2·a·s))
avec s la distance au point, qui amène u à zéro au point (profils suivis en temps discret : `_profil`) ; un arrêt
demandé trop court (route donnée tard) se fait à FACTEUR_URGENCE·a au plus, et le navire est posé au point s'il y
arrive encore en erre (seul cas d'arrêt brusque).
Augmentation de vitesse : au début du virage du point (comme une réduction), puis montée à ACCELERATION.
Chaque pas, le navire parcourt s = ½·(u₀ + u₁)·dt le long de sa trajectoire (arcs intégrés exactement : aucune
erreur de troncature sur le rayon).

Trajectoire
-----------
- Route droite : le cap est le relèvement du point visé (ligne droite exacte vers lui).
- Point tournant B (changement de route Δχ = α_sortie − α_entrée) : cercle de rayon R tangent aux deux segments ; le
  virage commence à t = R·tan(|Δχ|/2) avant B (point de tangence, « wheel-over » des manuels de pilotage), borné à la
  longueur du segment de sortie (à sa moitié si le point suivant tourne aussi) ; s'il ne tient pas, le rayon est
  ramené à t/tan(|Δχ|/2), sans descendre sous le rayon minimal du navire. Le point suivant devient le point visé
  (événement « point »), la vitesse du segment suivant s'applique, et le navire tourne au taux u/R jusqu'à ce que son
  cap soit le relèvement du point suivant : sur le cercle tangent, c'est exactement le point de tangence du segment de
  sortie (écart latéral nul, aux arrondis près).
- Hors point tournant (engagement d'une route, reprise après une attente, retour après un déplacement ou une
  libération), le navire vire au taux u/R(BARRE_REPRISE) vers le point visé jusqu'à le relever droit devant, puis va
  droit :
  trajectoire « arc puis droite » de Dubins (le cap final est la tangente au cercle menée du point). Point visé à
  l'intérieur du cercle de giration : le navire va droit jusqu'à ce qu'il en sorte. Point non atteignable passé par le
  travers à moins de MARGE_PASSAGE_L·L : réputé passé.
- Rayon R au point : `rayon` du point (au moins le rayon minimal) ; sinon `barre` du point : R(δ) ; sinon automatique
  R(BARRE_AUTO). R(δ) = max(L/(K′·δ), R_MIN_L·L, U·TEMPS_TAUX_MAX) : réponse établie du premier ordre de Nomoto
  (r′ = K′·δ, r′ = r·L/U, d'où R/L = 1/(K′·δ) ; Nomoto et al. 1957), K′ = K_NOMOTO, δ au plus BARRE_MAX ; borne de la
  giration la plus serrée R_MIN_L·L (diamètre de giration établie de 3·L, sous le diamètre tactique de 5·L de la norme
  de manœuvrabilité de l'OMI, MSC.137(76)) ; taux de giration borné à 1/TEMPS_TAUX_MAX (petits navires rapides). L :
  Lpp ; U : plus grande des vitesses des segments d'entrée et de sortie.

Chronologie et fins
-------------------
« depart » : avant l'heure `depart`, le navire casse son erre (DECELERATION) et attend, cap tenu ; « route » ;
« attente » : arrêté au point, il y attend `attente` s, puis repart (prend son erre en virant vers le point suivant) ;
« fin » : après le dernier point : « continuer » (défaut, § 9.2) : cap gardé, vitesse gardée, ou celle du dernier
point s'il en porte une, prise au point comme ailleurs (0 : arrêt au point, cap tenu ; 27/11/2026) ; « stopper » et
« mouiller » (J14 : mouillage ; en attendant, comme « stopper ») : arrêt au dernier point, cap tenu ; « boucler » :
le dernier point tourne vers le point 0 et la route recommence (`tours` ; une route d'un seul point n'a rien à
boucler : elle finit comme « stopper ») ; « disparaitre » : le navire passe le dernier point à sa vitesse et demande
son retrait au monde.
Sans route (route None) : cap et vitesse gardés (r = 0, u constante).
Événements (le monde y ajoute le pas et le navire) : {"genre": "route", "quoi": "depart" | "point" (champ "point") |
"attente" ("point", "duree") | "reprise" ("point") | "fin" ("fin") | "disparaitre" | "statut" ("point", "statut")}.
Phase publiée (`etat_public_route`) : celle de l'état, sauf « arret » (vitesse de segment nulle, navire arrêté, en
route ou après le dernier point), posée à la publication seulement.

Mouvements illustratifs
-----------------------
Ni houle physique ni réponse calculée (J13) : mouvements pour la vue, déterministes et rejoués (phases tirées une fois
de la graine de l'exercice et du nom du navire, rangées dans `discrets["mouvements"]`, avancées chaque pas).
- Mer du vent : celle de la vue 3D (`Phileas/poste/vue3d/etat_mer.gd`) : force de Beaufort continue v = 0,836·B^1,5
  (OMM) ; Hs = hauteur probable des vagues de la table de Beaufort de l'OMM, interpolée selon B (haute mer, mer
  établie ; sans l'abri du fetch que la vue applique au navire joué) ; période de pic Tp = 4·√Hs (DNV-RP-C205,
  § 3.5.5, ESTIME de la vue) ; la mer suit le vent en TAU_MER (comme la vue) ; vagues qui vont où va le vent
  (convergence des méridiens négligée : moins d'un degré dans une zone).
- Trois trains de vagues (pulsations FREQUENCES·ω_p, tirées à ±ALEA_FREQUENCE près, amplitudes a_i = Hs/4·√(2·w_i),
  poids POIDS : variance Hs²/16, soit la hauteur significative Hs), phases tirées ; rencontre ω_e = ω − k·U·cos μ
  (μ : direction des vagues sur le cap ; k = ω²/g, eau profonde).
- Pilonnement et tangage quasi statiques d'un caisson L × B × d (moyenne de l'élévation et de la pente sur la
  flottaison) : pilonnement a·sinc(k·cos μ·L/2)·sinc(k·sin μ·B/2), tangage a·k·cos μ·g₃(k·cos μ·L/2)·sinc(k·sin μ·B/2)
  avec g₃(x) = 3·(sin x − x·cos x)/x³, réduits par l'effet de Smith e^(−k·d) (pression qui décroît avec la
  profondeur) : forme simplifiée des expressions de Jensen, Mansour et Olsen (2004), sans amplification dynamique
  (ESTIME) ; un grand navire filtre les vagues courtes (amplitude décroissante avec la taille).
- Roulis : oscillateur du premier mode, pente de travers effective PENTE_EFFECTIVE·a·k·sin μ·sinc(k·cos μ·L/2)·
  g₃(k·sin μ·B/2)·e^(−k·d), réponse 1/√((1 − Λ²)² + (2·ζ·Λ)²), Λ = |ω_e|/ω_φ, déphasage atan2(2ζΛ, 1 − Λ²) ;
  période propre T_φ = 2π·k_xx/√(g·GM) ([roulis] GM et [masse] k_xx·B de navire.toml, inertie ajoutée J_xx/I_xx
  comprise), sinon formule de l'OMI T_φ = 2·C·B/√GM (Code IS 2008, partie A, 2.3.4) avec GM_SUR_B·B (ESTIME).
- Bornes (ESTIME, illustration) : somme des amplitudes ≤ ROULIS_MAX, TANGAGE_MAX.
Publiés comme `gite` et `p` (roulis) ; pilonnement et tangage sont dans η et ν (z, θ ; ẇ, q) pour la vue.

Valeurs : chaque constante est sourcée ou marquée ESTIME avec sa méthode (note docs/recherches/j10_pnj.md).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Mapping

import numpy as np

from pytheas.commun.aleas import creer_aleas, tirer_uniforme
from pytheas.commun.protocole import FIN_ROUTE_DEFAUT, FINS_ROUTE, PHASES_ROUTE, ROUTE_POINTS_MAX, STATUTS_TRAFIC
from pytheas.commun.types import EtatNavire

DEGRE = math.pi / 180.0
NOEUD = 1852.0 / 3600.0                       # m/s, exact (mille marin international)
G = 9.80665                                   # m/s², pesanteur normale (CGPM 1901)
DEUX_PI = 2.0 * math.pi

FIN_CONTINUER, FIN_STOPPER, FIN_BOUCLER, FIN_DISPARAITRE, FIN_MOUILLER = FINS_ROUTE
PHASE_DEPART, PHASE_ROUTE, PHASE_ATTENTE, PHASE_FIN, PHASE_ARRET = PHASES_ROUTE
GENRE_EVENEMENT = "route"
CLE_ETAT = "route"                            # EtatNavire.discrets["route"]
CLE_MOUVEMENTS = "mouvements"                 # EtatNavire.discrets["mouvements"]
CLE_STATUT = "statut"                         # EtatNavire.discrets["statut"] ; clé « statut » d'un point de route
CLE_QUAI = "quai"                             # 0.31.0 : EtatNavire.discrets["quai"], navire posé à quai
STATUT_ROUTE, STATUT_A_QUAI = STATUTS_TRAFIC[0], STATUTS_TRAFIC[-1]
SOUS_SYSTEME = "mouvements"                   # générateur des mouvements illustratifs de chaque PNJ (§ 4.8)

# --- Vitesse (ESTIME) ---------------------------------------------------------------------------------------------
# Accélération et décélération « douces » (machine manœuvrée sans urgence) : a = A_REFERENCE·(∇_REF/∇)^(1/3), bornées à
# A_MAX. Méthode : calées sur un ferry de 200 m (∇_REF = 21 617 m³, E-Flexer) qui passe de 0 à 20 nœuds en 7 min
# (0,025 m/s²) et de 20 nœuds à l'arrêt en 5 min (0,035 m/s², ordre de grandeur de l'arrêt « normal » du pilote de route
# physique de la 0.18.0 : 0,0345 m/s²) ; la racine cubique du déplacement (une longueur) fait décroître a avec la
# taille : KVLCC2 0,010 et 0,014 m/s² (15 nœuds cassés en 9 min, 1,1 mille), ferry de 100 m 0,042 et 0,058 m/s².
DEPLACEMENT_REFERENCE = 21617.3               # m³, ferry_eflexer [dimensions] deplacement_volume
ACCELERATION_REFERENCE = 0.025                # m/s²
DECELERATION_REFERENCE = 0.035                # m/s²
A_MAX = 0.15                                  # m/s² (≈ 0,015 g : petits navires)
C_B_DEFAUT = 0.7                              # coefficient de bloc d'un navire.toml sans deplacement_volume (ESTIME)
FACTEUR_URGENCE = 3.0                         # arrêt trop court : décélération jusqu'à 3·a (ESTIME)
# --- Giration (ESTIME, sauf mention) ------------------------------------------------------------------------------
K_NOMOTO = 2.0                                # K′ = K·L/U, sans dimension : milieu de la plage 1,5 à 3 des navires de
                                              # commerce (Nomoto et al. 1957 ; Fossen 2011, § 7.2)
BARRE_MAX = 35.0 * DEGRE                      # barre maximale usuelle (SOLAS II-1, règle 29 : 35° d'un bord)
BARRE_AUTO = 10.0 * DEGRE                     # rayon automatique : « barre dix » des ordres à la barre
# Virage hors point tournant (engagement, reprise après un arrêt) : giration franche (barre de la giration de reprise
# des ordres à la barre, ESTIME : une giration franche à 30° de barre).
BARRE_REPRISE = 30.0 * DEGRE
R_MIN_L = 1.5                                 # rayon minimal / Lpp : diamètre de giration établie de 3·L
TEMPS_TAUX_MAX = 20.0                         # s : taux de giration au plus 1/20 rad/s (2,9 °/s)
# --- Trajectoire (tolérances numériques et marges, ESTIME) ----------------------------------------------------------
TOLERANCE_CAP = 1e-7                          # rad : cap aligné sur le relèvement du point visé (1 mm à 10 km)
TOLERANCE_ANGLE = 1e-6                        # rad : changement de route nul (point de passage sans virage)
DEMI_ANGLE_MAX = 89.5 * DEGRE                 # demi-changement de route pris en compte (demi-tour : t borné)
MARGE_PASSAGE_L = 1.0                         # point par le travers ou en arrière à moins de L : réputé passé
MARGE_ARRET_L = 0.5                           # point d'arrêt par le travers ou en arrière à moins de L/2 : arrivé
DISTANCE_ARRIVEE = 1e-6                       # m : point atteint
DISTANCE_CAP = 1.0                            # m : plus près du point, le cap n'est plus recalé sur son relèvement
TOLERANCE_CAP_PRES = 1e-4                     # rad : cap aligné à moins de DISTANCE_CAP du point (arrondis)
ITERATIONS_MAX = 12                           # morceaux de trajectoire au plus dans un pas
# --- Mouvements illustratifs --------------------------------------------------------------------------------------
# Hauteur probable des vagues (m) pour les forces 0 à 12 (OMM, table de l'échelle de Beaufort, haute mer) : la table de
# la vue 3D (Phileas/poste/vue3d/etat_mer.gd).
HAUTEURS_PROBABLES = (0.0, 0.1, 0.2, 0.6, 1.0, 2.0, 3.0, 4.0, 5.5, 7.0, 9.0, 11.5, 14.0)
TAU_MER = 30.0                                # s : la mer suit le vent (constante de temps de la vue, ESTIME)
FREQUENCES = (0.8, 1.0, 1.25)                 # pulsations des trois trains / ω_p (spectre échantillonné, ESTIME)
POIDS = (0.25, 0.5, 0.25)                     # part de la variance de chaque train (ESTIME)
ALEA_FREQUENCE = 0.05                         # pulsations tirées à ±5 % (navires non synchrones, ESTIME)
AMORTISSEMENT_ROULIS = 0.1                    # ζ, amortissement réduit du roulis (commerce : 0,05 à 0,1 ; ESTIME)
PENTE_EFFECTIVE = 0.7                         # pente de vague effective en roulis (ordre du coefficient r du critère
                                              # météorologique, Code IS 2008, partie A, 2.3.4 ; ESTIME)
GM_SUR_B = 0.09                               # GM / B sans [roulis] GM : moyenne de nos trois navires (0,083 à 0,098)
K_XX_SUR_B = 0.4                              # k_xx / B sans [masse] k_xx (ESTIME, valeurs de nos navires 0,40 à 0,46)
ROULIS_MAX = 20.0 * DEGRE                     # somme des amplitudes (illustration, ESTIME)
TANGAGE_MAX = 8.0 * DEGRE


@dataclass(frozen=True)
class ParametresCinematiques:
    """Paramètres cinématiques d'un navire (figés, picklables ; `parametres_cinematiques`) : Lpp, B, d (m),
    déplacement (m³), accélération et décélération douces (m/s²), rayon minimal de giration (m), période propre de
    roulis (s)."""

    longueur: float
    largeur: float
    tirant_eau: float
    deplacement: float
    acceleration: float
    deceleration: float
    rayon_min: float
    periode_roulis: float


@dataclass(frozen=True)
class Pose:
    """Pose horizontale d'un PNJ au début du pas : position (m, plan de calcul), cap grille (rad, continu), vitesse
    fond dans l'axe (m/s)."""

    n: float
    e: float
    cap: float
    u: float


@dataclass(frozen=True)
class SortieCinematique:
    """Pose à la fin du pas, taux de giration moyen du pas (rad/s), nouvel état discrets["route"] (None : sans route),
    événements, navire à retirer (fin « disparaitre »)."""

    n: float
    e: float
    cap: float
    u: float
    r: float
    route: dict | None
    evenements: tuple[dict, ...]
    disparu: bool


# --- Paramètres d'un navire ---------------------------------------------------------------------------------------
def parametres_cinematiques(donnees: Mapping[str, Any]) -> ParametresCinematiques:
    """Paramètres du navire (navire.toml lu) : [dimensions] Lpp, B, d, deplacement_volume (à défaut C_b·L·B·d) ;
    période de roulis de [roulis] GM et [masse] k_xx (en-tête). Fonction pure, sans évaluation de module."""
    dimensions = donnees["dimensions"]
    longueur, largeur, tirant = (float(dimensions[cle]) for cle in ("Lpp", "B", "d"))
    deplacement = float(dimensions.get("deplacement_volume")
                        or float(dimensions.get("C_b", C_B_DEFAUT)) * longueur * largeur * tirant)
    rapport = (DEPLACEMENT_REFERENCE / max(deplacement, 1e-9)) ** (1.0 / 3.0)
    acceleration = min(ACCELERATION_REFERENCE * rapport, A_MAX)
    deceleration = min(DECELERATION_REFERENCE * rapport, A_MAX)
    roulis, masse = donnees.get("roulis") or {}, donnees.get("masse") or {}
    gm = float(roulis.get("GM") or GM_SUR_B * largeur)
    if "GM" in roulis and "k_xx" in masse:
        # k_xx : rayon de giration de roulis rapporté à B ; J_xx/I_xx : inertie ajoutée (0 si k_xx la comprend déjà).
        rayon = float(masse["k_xx"]) * largeur * math.sqrt(1.0 + float(roulis.get("J_xx_sur_I_xx", 0.0)))
        periode = DEUX_PI * rayon / math.sqrt(G * gm)
    else:
        # Code IS 2008, partie A, 2.3.4 : T = 2·C·B/√GM, C = 0,373 + 0,023·(B/d) − 0,043·(L_wl/100) (L_wl ≈ Lpp).
        c = 0.373 + 0.023 * largeur / tirant - 0.043 * longueur / 100.0
        periode = 2.0 * max(c, 0.2) * largeur / math.sqrt(gm) if "GM" in roulis else (
            DEUX_PI * K_XX_SUR_B * largeur / math.sqrt(G * gm))
    return ParametresCinematiques(longueur, largeur, tirant, deplacement, acceleration, deceleration,
                                  R_MIN_L * longueur, float(periode))


def rayon_barre(parametres: ParametresCinematiques, barre: float, vitesse: float) -> float:
    """Rayon de giration (m) sous la barre `barre` (rad, valeur absolue, au plus BARRE_MAX) à la vitesse `vitesse`
    (m/s) : max(L/(K′·δ), R_MIN_L·L, U·TEMPS_TAUX_MAX) (en-tête)."""
    barre = min(abs(float(barre)), BARRE_MAX)
    nomoto = parametres.longueur / (K_NOMOTO * barre) if barre > 0.0 else math.inf
    return max(nomoto, parametres.rayon_min, max(float(vitesse), 0.0) * TEMPS_TAUX_MAX)


def rayon_auto(parametres: ParametresCinematiques, vitesse: float) -> float:
    """Rayon automatique (m) : giration sous BARRE_AUTO à la vitesse `vitesse`."""
    return rayon_barre(parametres, BARRE_AUTO, vitesse)


def rayon_point(parametres: ParametresCinematiques, point: Mapping[str, Any], vitesse: float) -> float:
    """Rayon de giration au point (m) : `rayon` demandé (au moins le rayon minimal), `barre` demandée, sinon
    automatique."""
    if point.get("rayon") is not None:
        return max(float(point["rayon"]), parametres.rayon_min)
    if point.get("barre") is not None:
        return rayon_barre(parametres, float(point["barre"]), vitesse)
    return rayon_auto(parametres, vitesse)


# --- État de route --------------------------------------------------------------------------------------------------
def _json(valeur: Any) -> Any:
    """Copie en JSON pur (listes, dictionnaires, flottants Python)."""
    if isinstance(valeur, Mapping):
        return {str(cle): _json(v) for cle, v in valeur.items()}
    if isinstance(valeur, (list, tuple)):
        return [_json(v) for v in valeur]
    if isinstance(valeur, bool) or valeur is None or isinstance(valeur, str):
        return valeur
    if isinstance(valeur, (int, np.integer)):
        return int(valeur)
    return float(valeur)


def route_initiale(route: Mapping[str, Any]) -> dict:
    """État initial de discrets["route"] pour la route canonique `route` (rangée telle quelle, copie JSON pure).
    ValueError pour une route sans point, de plus de ROUTE_POINTS_MAX points, ou de fin inconnue."""
    route = _json(route)
    points = route.get("points") or []
    if not 1 <= len(points) <= ROUTE_POINTS_MAX:
        raise ValueError(f"route : de 1 à {ROUTE_POINTS_MAX} points attendus ({len(points)})")
    if route.get("fin", FIN_ROUTE_DEFAUT) not in FINS_ROUTE:
        raise ValueError(f"route : fin « {route.get('fin')} » inconnue ({', '.join(FINS_ROUTE)})")
    return {"route": route, "phase": PHASE_DEPART if route.get("depart") is not None else PHASE_ROUTE, "point": 0,
            "vitesse": max(float(route.get("vitesse") or 0.0), 0.0), "virage": False, "rayon": None,
            "heure_attente": None, "tours": 0, "disparu": False}


def etat_public_route(etat: Mapping[str, Any], u: float) -> dict:
    """Forme publiée (etat.navires[].route, vérité) : {"point": indice du point visé, "phase": phase} ; `u` : vitesse
    du navire (m/s). « arret » : en route (ou après le dernier point d'une route qui continue) à vitesse de segment
    nulle, navire arrêté ; posée ici seulement, le calcul ne la connaît pas (rejeu inchangé)."""
    phase = str(etat["phase"])
    sur_route = phase == PHASE_ROUTE or (phase == PHASE_FIN and _fin(etat["route"]) == FIN_CONTINUER)
    if sur_route and float(etat["vitesse"]) == 0.0 and u == 0.0:
        phase = PHASE_ARRET
    return {"point": int(etat["point"]), "phase": phase}


def _fin(route: Mapping) -> str:
    """Fin de la route ; « boucler » sur un seul point (rien à boucler) : « stopper »."""
    fin = str(route.get("fin", FIN_ROUTE_DEFAUT) or FIN_ROUTE_DEFAUT)
    return FIN_STOPPER if fin == FIN_BOUCLER and len(route["points"]) < 2 else fin


def _suivant(route: Mapping, k: int) -> int | None:
    """Indice du point après le point k (boucle : 0 après le dernier) ; None après le dernier."""
    if k + 1 < len(route["points"]):
        return k + 1
    return 0 if _fin(route) == FIN_BOUCLER else None


def _arret_au_point(route: Mapping, k: int) -> bool:
    """Le navire s'arrête au point k : attente, ou dernier point d'une route qui se termine à l'arrêt (ou qui
    continue à la vitesse 0 de ce point)."""
    if float(route["points"][k].get("attente") or 0.0) > 0.0:
        return True
    return _suivant(route, k) is None and (_fin(route) in (FIN_STOPPER, FIN_MOUILLER) or (
        _fin(route) == FIN_CONTINUER and route["points"][k].get("vitesse") == 0.0))


def _tourne(route: Mapping, k: int) -> bool:
    """Le point k est un point tournant (le navire y passe en virant vers le point suivant)."""
    return not _arret_au_point(route, k) and _suivant(route, k) is not None


def _vitesse_apres(route: Mapping, k: int, vitesse: float) -> float:
    """Vitesse du segment qui part du point k (celle du point, sinon la vitesse en cours)."""
    valeur = route["points"][k].get("vitesse")
    return vitesse if valeur is None else max(float(valeur), 0.0)


def _point(route: Mapping, k: int) -> tuple[float, float]:
    p = route["points"][k]
    return float(p["n"]), float(p["e"])


def _ecart(a: float, b: float) -> float:
    """a − b ramené dans ]−π, π]."""
    d = math.fmod(a - b, DEUX_PI)
    if d > math.pi:
        d -= DEUX_PI
    elif d <= -math.pi:
        d += DEUX_PI
    return d


def _virage(route: Mapping, k: int, j: int, parametres: ParametresCinematiques, cap_entree: float,
            vitesse: float) -> tuple[float, float, float]:
    """(distance du début du virage au point k, rayon voulu, demi-changement de route) au point tournant k vers j ;
    distance nulle sans changement de route (point de passage)."""
    pk, pj = _point(route, k), _point(route, j)
    longueur = math.hypot(pj[0] - pk[0], pj[1] - pk[1])
    if longueur < DISTANCE_ARRIVEE:
        return 0.0, 0.0, 0.0
    sortie = math.atan2(pj[1] - pk[1], pj[0] - pk[0])
    demi = min(0.5 * abs(_ecart(sortie, cap_entree)), DEMI_ANGLE_MAX)
    if demi < TOLERANCE_ANGLE:
        return 0.0, 0.0, 0.0
    suivante = _vitesse_apres(route, k, vitesse)
    rayon = rayon_point(parametres, route["points"][k], max(vitesse, suivante))
    disponible = longueur * (0.5 if _tourne(route, j) else 1.0)
    return min(rayon * math.tan(demi), disponible), rayon, demi


def _profil(u0: float, a: float, dt: float, distance: float, vitesse_finale: float) -> float:
    """Vitesse en fin de pas qui laisse, à décélération `a`, atteindre `vitesse_finale` au bout de `distance` comptée
    au début du pas : u₁² = U_f² + 2·a·(distance − ½·(u₀ + u₁)·dt) (profil √(U_f² + 2·a·s) suivi en temps discret :
    sur le profil, u₁ = u₀ − a·dt exactement) ; 0 si le point est atteint dans le pas."""
    c = vitesse_finale * vitesse_finale + 2.0 * a * distance - a * dt * u0
    if c <= 0.0:
        return 0.0
    return 0.5 * (-a * dt + math.sqrt(a * a * dt * dt + 4.0 * c))


def _approcher(u: float, cible: float, parametres: ParametresCinematiques, dt: float, urgence: bool) -> float:
    """Vitesse après un pas, vers `cible`, à accélération et décélération bornées (urgence : FACTEUR_URGENCE·a)."""
    if cible >= u:
        return min(u + parametres.acceleration * dt, cible)
    nouvelle = max(u - parametres.deceleration * dt, cible)
    if urgence and nouvelle > cible:
        nouvelle = max(u - FACTEUR_URGENCE * parametres.deceleration * dt, cible)
    return nouvelle


def _droit(n: float, e: float, cap: float, distance: float) -> tuple[float, float]:
    return n + distance * math.cos(cap), e + distance * math.sin(cap)


def _sortie_arret(nouveau: dict | None, parametres: ParametresCinematiques, pose: Pose, dt: float,
                  evenements: list[dict], disparu: bool = False) -> SortieCinematique:
    """Navire qui casse son erre (DECELERATION) et attend, cap tenu (départ attendu, attente, fin)."""
    u1 = max(pose.u - parametres.deceleration * dt, 0.0) if pose.u > 0.0 else min(
        pose.u + parametres.deceleration * dt, 0.0)
    n, e = _droit(pose.n, pose.e, pose.cap, 0.5 * (pose.u + u1) * dt)
    return SortieCinematique(n, e, pose.cap, u1 + 0.0, 0.0, nouveau, tuple(evenements), disparu)


def _sortie_libre(nouveau: dict | None, pose: Pose, dt: float, evenements: list[dict] | tuple) -> SortieCinematique:
    """Navire qui garde cap et vitesse (sans route, fin « continuer »)."""
    n, e = _droit(pose.n, pose.e, pose.cap, pose.u * dt)
    return SortieCinematique(n, e, pose.cap, pose.u, 0.0, nouveau, tuple(evenements), False)


def _sortie_continuer(nouveau: dict, parametres: ParametresCinematiques, pose: Pose, dt: float,
                      evenements: list[dict]) -> SortieCinematique:
    """Après le dernier point d'une route qui continue : cap tenu, vitesse vers celle du segment (celle du dernier
    point, sinon la vitesse qu'avait le navire en le passant : alors gardée telle quelle)."""
    u1 = _approcher(pose.u, float(nouveau["vitesse"]), parametres, dt, urgence=False)
    n, e = _droit(pose.n, pose.e, pose.cap, 0.5 * (pose.u + u1) * dt)
    return SortieCinematique(n, e, pose.cap, u1 + 0.0, 0.0, nouveau, tuple(evenements), False)


# --- Pas cinématique ----------------------------------------------------------------------------------------------
def pas_cinematique(etat: Mapping[str, Any] | None, parametres: ParametresCinematiques, pose: Pose, heure: float,
                    dt: float) -> SortieCinematique:
    """Un pas d'un PNJ (fonction pure ; en-tête) : `etat` : discrets["route"] (None : sans route, cap et vitesse
    gardés) ; `heure` : heure de l'exercice au début du pas (s)."""
    if etat is None:
        return _sortie_libre(None, pose, dt, ())
    nouveau = dict(etat)
    route = nouveau["route"]
    evenements: list[dict] = []
    if nouveau.get("disparu"):
        return SortieCinematique(pose.n, pose.e, pose.cap, pose.u, 0.0, nouveau, (), True)
    phase = nouveau["phase"]
    if phase == PHASE_DEPART:
        depart = route.get("depart")
        if depart is not None and heure < float(depart):
            return _sortie_arret(nouveau, parametres, pose, dt, evenements)
        nouveau["phase"] = phase = PHASE_ROUTE
        evenements.append({"genre": GENRE_EVENEMENT, "quoi": "depart"})
    if phase == PHASE_ATTENTE:
        k = int(nouveau["point"])
        attente = float(route["points"][k].get("attente") or 0.0)
        if heure - float(nouveau["heure_attente"]) < attente:
            return _sortie_arret(nouveau, parametres, pose, dt, evenements)
        evenements.append({"genre": GENRE_EVENEMENT, "quoi": "reprise", "point": k})
        nouveau["heure_attente"] = None
        j = _suivant(route, k)
        if j is None:
            return _terminer(nouveau, parametres, pose, dt, evenements, arrive=False)
        _passer(nouveau, route, k, j)
        nouveau.update(phase=PHASE_ROUTE, virage=False, rayon=None)
        phase = PHASE_ROUTE
    if phase == PHASE_FIN:
        if _fin(route) == FIN_CONTINUER:
            return _sortie_continuer(nouveau, parametres, pose, dt, evenements)
        return _sortie_arret(nouveau, parametres, pose, dt, evenements)
    return _en_route(nouveau, parametres, pose, heure, dt, evenements)


def _passer(nouveau: dict, route: Mapping, k: int, j: int) -> None:
    """Point k passé : le point j devient le point visé ; vitesse du segment qui part de k ; tours comptés."""
    if j <= k:
        nouveau["tours"] = int(nouveau["tours"]) + 1
    nouveau.update(point=j, vitesse=_vitesse_apres(route, k, float(nouveau["vitesse"])) + 0.0)


def _terminer(nouveau: dict, parametres: ParametresCinematiques, pose: Pose, dt: float, evenements: list[dict],
              arrive: bool) -> SortieCinematique:
    """Fin de route (stopper, mouiller : arrêté, cap tenu ; disparaître : retrait demandé ; continuer : cap et vitesse
    gardés)."""
    fin = _fin(nouveau["route"])
    evenements.append({"genre": GENRE_EVENEMENT, "quoi": "fin", "fin": fin})
    nouveau.update(phase=PHASE_FIN, virage=False, rayon=None)
    if fin == FIN_DISPARAITRE:
        evenements.append({"genre": GENRE_EVENEMENT, "quoi": "disparaitre"})
        nouveau["disparu"] = True
        return SortieCinematique(pose.n, pose.e, pose.cap, pose.u, 0.0, nouveau, tuple(evenements), True)
    if fin == FIN_CONTINUER:
        nouveau["vitesse"] = _vitesse_apres(nouveau["route"], int(nouveau["point"]), pose.u) + 0.0
        return _sortie_continuer(nouveau, parametres, pose, dt, evenements)
    return _sortie_arret(nouveau, parametres, pose, dt, evenements)


def _en_route(nouveau: dict, parametres: ParametresCinematiques, pose: Pose, heure: float, dt: float,
              evenements: list[dict]) -> SortieCinematique:
    route = nouveau["route"]
    fin = _fin(route)
    # Vitesse voulue, d'après la situation au début du pas.
    k = int(nouveau["point"])
    pk = _point(route, k)
    distance = math.hypot(pk[0] - pose.n, pk[1] - pose.e)
    releve = math.atan2(pk[1] - pose.e, pk[0] - pose.n) if distance > DISTANCE_ARRIVEE else pose.cap
    vitesse_segment = float(nouveau["vitesse"])
    j = _suivant(route, k)
    arret = _arret_au_point(route, k)
    if arret:
        cible = min(vitesse_segment, _profil(pose.u, parametres.deceleration, dt, distance, 0.0))
    elif j is not None:
        t, _, _ = _virage(route, k, j, parametres, releve, vitesse_segment)
        suivante = _vitesse_apres(route, k, vitesse_segment)
        cible = min(vitesse_segment, _profil(pose.u, parametres.deceleration, dt, max(distance - t, 0.0), suivante))
    else:
        # Dernier point sans arrêt : la vitesse plus lente d'une route qui continue est prise au point, comme ailleurs.
        suivante = _vitesse_apres(route, k, vitesse_segment) if fin == FIN_CONTINUER else vitesse_segment
        cible = vitesse_segment if suivante >= vitesse_segment else min(
            vitesse_segment, _profil(pose.u, parametres.deceleration, dt, distance, suivante))
    u1 = _approcher(pose.u, cible, parametres, dt, urgence=arret)
    reste = 0.5 * (pose.u + u1) * dt
    n, e, cap = pose.n, pose.e, pose.cap

    for _ in range(ITERATIONS_MAX):
        k = int(nouveau["point"])
        pk = _point(route, k)
        dn, de = pk[0] - n, pk[1] - e
        distance = math.hypot(dn, de)
        releve = math.atan2(de, dn) if distance > DISTANCE_ARRIVEE else cap
        erreur = _ecart(releve, cap)
        aligne = (abs(erreur) <= TOLERANCE_CAP or distance <= DISTANCE_ARRIVEE
                  or (distance <= DISTANCE_CAP and abs(erreur) <= TOLERANCE_CAP_PRES))
        j = _suivant(route, k)
        arret = _arret_au_point(route, k)
        disparition = j is None and fin == FIN_DISPARAITRE
        tournant = not arret and j is not None
        t = 0.0
        if tournant:
            t, rayon_k, demi = _virage(route, k, j, parametres, releve, float(nouveau["vitesse"]))
            if distance <= t + (reste if aligne else 0.0):
                # Début du virage du point k (ou point de passage atteint) : on y va, puis le point j est visé.
                if aligne and distance > t:
                    n, e = _droit(n, e, releve, distance - t)
                    if distance > DISTANCE_CAP:
                        cap = cap + erreur
                    reste -= distance - t
                    distance = t
                evenements.append({"genre": GENRE_EVENEMENT, "quoi": "point", "point": k})
                _passer(nouveau, route, k, j)
                if demi > 0.0:
                    rayon = max(min(rayon_k, distance / math.tan(demi)), parametres.rayon_min)
                    nouveau.update(virage=True, rayon=rayon + 0.0)
                else:
                    nouveau.update(virage=False, rayon=None)
                continue
            if (not aligne and not nouveau.get("virage") and abs(erreur) > 0.5 * math.pi
                    and distance <= MARGE_PASSAGE_L * parametres.longueur):
                evenements.append({"genre": GENRE_EVENEMENT, "quoi": "point", "point": k})
                _passer(nouveau, route, k, j)
                nouveau.update(virage=False, rayon=None)
                continue
        elif aligne and distance <= reste or (
                not aligne and abs(erreur) > 0.5 * math.pi and distance <= MARGE_ARRET_L * parametres.longueur):
            # Point d'arrêt atteint, ou dernier point d'une route qui disparaît (ou qui finit sans arrêt) passé.
            if aligne:
                n, e = pk
                if distance > DISTANCE_CAP:
                    cap = cap + erreur
                reste -= distance
            evenements.append({"genre": GENRE_EVENEMENT, "quoi": "point", "point": k})
            if arret:
                attente = float(route["points"][k].get("attente") or 0.0)
                pose_arret = Pose(n, e, cap, 0.0)
                if attente > 0.0:
                    evenements.append({"genre": GENRE_EVENEMENT, "quoi": "attente", "point": k, "duree": attente})
                    nouveau.update(phase=PHASE_ATTENTE, heure_attente=heure + dt, virage=False, rayon=None)
                    return SortieCinematique(n, e, cap, 0.0, (cap - pose.cap) / dt + 0.0, nouveau,
                                             tuple(evenements), False)
                sortie = _terminer(nouveau, parametres, pose_arret, dt, evenements, arrive=True)
                return SortieCinematique(n, e, cap, 0.0, (cap - pose.cap) / dt + 0.0, sortie.route,
                                         sortie.evenements, sortie.disparu)
            if disparition:
                evenements.append({"genre": GENRE_EVENEMENT, "quoi": "disparaitre"})
                nouveau.update(phase=PHASE_FIN, disparu=True, virage=False, rayon=None)
                return SortieCinematique(n, e, cap, u1 + 0.0, (cap - pose.cap) / dt + 0.0, nouveau,
                                         tuple(evenements), True)
            # Dernier point d'une route qui continue : cap gardé, vitesse du point (sinon celle du navire) ensuite.
            evenements.append({"genre": GENRE_EVENEMENT, "quoi": "fin", "fin": fin})
            nouveau.update(phase=PHASE_FIN, virage=False, rayon=None,
                           vitesse=_vitesse_apres(route, k, u1) + 0.0)
            break
        if reste <= 0.0:
            break
        # Mouvement libre vers le point visé : droit s'il est relevé droit devant, sinon virage au rayon en vigueur.
        if aligne:
            if distance > DISTANCE_CAP:
                cap = cap + erreur
            nouveau["virage"] = False
            nouveau["rayon"] = None
            limite = distance - t if tournant else (distance if (arret or disparition) else reste)
            morceau = min(reste, max(limite, 0.0))
            if morceau <= 0.0:
                morceau = reste
            n, e = _droit(n, e, cap, morceau)
            reste -= morceau
            continue
        rayon = float(nouveau["rayon"]) if nouveau.get("virage") and nouveau.get("rayon") else rayon_barre(
            parametres, BARRE_REPRISE, max(u1, float(nouveau["vitesse"])))
        sens = 1.0 if erreur > 0.0 else -1.0
        cn = n + rayon * math.cos(cap + sens * 0.5 * math.pi)
        ce = e + rayon * math.sin(cap + sens * 0.5 * math.pi)
        dcn, dce = pk[0] - cn, pk[1] - ce
        d_centre = math.hypot(dcn, dce)
        if d_centre <= rayon * (1.0 + 1e-9):
            # Point visé dans le cercle de giration : droit devant jusqu'à ce qu'il en sorte.
            n, e = _droit(n, e, cap, reste)
            reste = 0.0
            break
        cap_tangente = math.atan2(dce, dcn) + sens * math.asin(rayon / d_centre)
        angle = math.fmod(sens * (cap_tangente - cap), DEUX_PI)
        if angle < 0.0:
            angle += DEUX_PI
        if angle < TOLERANCE_ANGLE or angle > DEUX_PI - TOLERANCE_ANGLE:
            cap = cap + erreur                  # cap déjà tangent (aux arrondis près) : aligné, pas de tour complet
            continue
        complet = rayon * angle <= reste
        tourne = angle if complet else reste / rayon
        cap = cap + sens * tourne
        n = cn - rayon * math.cos(cap + sens * 0.5 * math.pi)
        e = ce - rayon * math.sin(cap + sens * 0.5 * math.pi)
        reste = reste - rayon * tourne if complet else 0.0
        if not complet:
            break
    return SortieCinematique(n + 0.0, e + 0.0, cap + 0.0, u1 + 0.0, (cap - pose.cap) / dt + 0.0, nouveau,
                             tuple(evenements), False)


# --- Mouvements illustratifs ----------------------------------------------------------------------------------------
def force_beaufort(vitesse: float) -> float:
    """Force de Beaufort continue d'un vent (m/s à 10 m) : v = 0,836·B^1,5 (OMM)."""
    return (max(float(vitesse), 0.0) / 0.836) ** (2.0 / 3.0)


def hauteur_significative(vitesse: float) -> float:
    """Hauteur significative (m) de la mer du vent établie : table de Beaufort de l'OMM interpolée selon B."""
    force = force_beaufort(vitesse)
    if force >= len(HAUTEURS_PROBABLES) - 1:
        return HAUTEURS_PROBABLES[-1]
    i = int(force)
    return HAUTEURS_PROBABLES[i] + (HAUTEURS_PROBABLES[i + 1] - HAUTEURS_PROBABLES[i]) * (force - i)


def periode_pic(hs: float) -> float:
    """Période de pic (s) : Tp = 4·√Hs, au moins 1 s (en-tête)."""
    return max(4.0 * math.sqrt(max(hs, 0.0)), 1.0)


def mouvements_initiaux(graine: int, nom: str, hs: float = 0.0) -> tuple[dict, dict]:
    """(discrets["mouvements"] d'un PNJ, état de son générateur « mouvements » pour `EtatNavire.aleas`) : phases et
    pulsations relatives des trois trains tirées une fois de ce générateur (graine de l'exercice, nom du navire,
    sous-système : § 4.8), hauteur de mer de départ `hs` (m, mer établie au vent du départ)."""
    u, aleas = tirer_uniforme(creer_aleas(int(graine), str(nom), (SOUS_SYSTEME,)), SOUS_SYSTEME, (2, len(FREQUENCES)))
    return {"phases": [float(DEUX_PI * x) for x in u[0]],
            "frequences": [float(f * (1.0 + ALEA_FREQUENCE * (2.0 * x - 1.0))) for f, x in zip(FREQUENCES, u[1])],
            "hs": float(hs)}, aleas


def _sinc(x: float) -> float:
    return 1.0 - x * x / 6.0 if abs(x) < 1e-4 else math.sin(x) / x


def _g3(x: float) -> float:
    """3·(sin x − x·cos x)/x³ : pente moyenne d'un caisson (1 en x = 0)."""
    if abs(x) < 1e-3:
        return 1.0 - x * x / 10.0
    return 3.0 * (math.sin(x) - x * math.cos(x)) / (x * x * x)


def _trains(mouvements: Mapping[str, Any], parametres: ParametresCinematiques, cap: float, u: float,
            direction: float) -> list[tuple[float, float, float, float, float]]:
    """Par train : (pulsation de rencontre, amplitude de pilonnement, de tangage, de roulis, déphasage du roulis)."""
    hs = float(mouvements["hs"])
    if hs <= 0.0:
        return []
    omega_p = DEUX_PI / periode_pic(hs)
    omega_roulis = DEUX_PI / parametres.periode_roulis
    mu = direction - cap
    cm, sm = math.cos(mu), math.sin(mu)
    demi_l, demi_b, d = 0.5 * parametres.longueur, 0.5 * parametres.largeur, parametres.tirant_eau
    trains = []
    for facteur, poids in zip(mouvements["frequences"], POIDS):
        omega = omega_p * float(facteur)
        k = omega * omega / G
        a = 0.25 * hs * math.sqrt(2.0 * poids)
        smith = math.exp(-k * d)
        rencontre = omega - k * u * cm
        x_l, y_b = k * cm * demi_l, k * sm * demi_b
        pilonnement = a * smith * _sinc(x_l) * _sinc(y_b)
        tangage = a * k * smith * cm * _g3(x_l) * _sinc(y_b)
        lam = abs(rencontre) / omega_roulis
        reponse = 1.0 / math.sqrt((1.0 - lam * lam) ** 2 + (2.0 * AMORTISSEMENT_ROULIS * lam) ** 2)
        roulis = PENTE_EFFECTIVE * a * k * smith * sm * _sinc(x_l) * _g3(y_b) * reponse
        retard = math.atan2(2.0 * AMORTISSEMENT_ROULIS * lam, 1.0 - lam * lam)
        trains.append((rencontre, pilonnement, tangage, roulis, retard))
    return trains


def _bornes(trains: list[tuple[float, float, float, float, float]]) -> tuple[float, float]:
    """Facteurs de réduction du tangage et du roulis (somme des amplitudes ≤ TANGAGE_MAX, ROULIS_MAX)."""
    tangage = sum(abs(t[2]) for t in trains)
    roulis = sum(abs(t[3]) for t in trains)
    return (min(1.0, TANGAGE_MAX / tangage) if tangage > 0.0 else 1.0,
            min(1.0, ROULIS_MAX / roulis) if roulis > 0.0 else 1.0)


def valeurs_mouvements(mouvements: Mapping[str, Any], parametres: ParametresCinematiques, cap: float, u: float,
                       direction: float) -> tuple[float, float, float, float, float, float]:
    """(z, φ, θ, ẇ, p, q) aux phases de `mouvements` : pilonnement (z, m, > 0 vers le bas), roulis φ (> 0 sur
    tribord), tangage θ (> 0 cabré) et leurs vitesses ; `direction` : direction vers où vont les vagues (rad,
    grille)."""
    trains = _trains(mouvements, parametres, cap, u, direction)
    if not trains:
        return 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
    f_tangage, f_roulis = _bornes(trains)
    z = phi = theta = w = p = q = 0.0
    for phase, (rencontre, pilonnement, tangage, roulis, retard) in zip(mouvements["phases"], trains):
        s, c = math.sin(phase), math.cos(phase)
        z -= pilonnement * s
        w -= pilonnement * rencontre * c
        theta += f_tangage * tangage * c
        q -= f_tangage * tangage * rencontre * s
        phi += f_roulis * roulis * math.cos(phase - retard)
        p -= f_roulis * roulis * rencontre * math.sin(phase - retard)
    return z + 0.0, phi + 0.0, theta + 0.0, w + 0.0, p + 0.0, q + 0.0


def avancer_mouvements(mouvements: Mapping[str, Any], parametres: ParametresCinematiques, cap: float, u: float,
                       vent: float, direction: float, dt: float) -> dict:
    """discrets["mouvements"] après un pas : hauteur de mer vers celle du vent `vent` (m/s) en TAU_MER, phases
    avancées de ω_e·dt (ramenées dans ]−2π, 2π[)."""
    cible = hauteur_significative(vent)
    hs = float(mouvements["hs"])
    hs = hs + (cible - hs) * min(dt / TAU_MER, 1.0)
    nouveau = {"phases": list(mouvements["phases"]), "frequences": list(mouvements["frequences"]), "hs": hs + 0.0}
    trains = _trains(nouveau, parametres, cap, u, direction)
    if trains:
        nouveau["phases"] = [math.fmod(float(phase) + train[0] * dt, DEUX_PI) + 0.0
                             for phase, train in zip(nouveau["phases"], trains)]
    return nouveau


# --- Un PNJ dans le monde ---------------------------------------------------------------------------------------------
def direction_vagues(vent_direction: float) -> float:
    """Direction vers où vont les vagues de la mer du vent (rad) : à l'opposé d'où vient le vent."""
    return math.fmod(float(vent_direction) + math.pi, DEUX_PI)


def etat_depart(nombre_actionneurs: int, n: float, e: float, cap_grille: float, vitesse: float,
                parametres: ParametresCinematiques, discrets: Mapping[str, Any] | None = None,
                vent_direction: float = 0.0, aleas: Mapping[str, Any] | None = None) -> EtatNavire:
    """État de départ d'un PNJ : milieu en (n, e), cap grille, vitesse fond `vitesse` dans l'axe, mouvements
    illustratifs à leur valeur de départ (discrets["mouvements"] s'il y est) ; actionneurs nuls (jamais lus) ;
    `aleas` : états des générateurs du navire (§ 4.8)."""
    discrets = dict(discrets or {})
    z = phi = theta = w = p = q = 0.0
    if CLE_MOUVEMENTS in discrets:
        z, phi, theta, w, p, q = valeurs_mouvements(discrets[CLE_MOUVEMENTS], parametres, cap_grille, vitesse,
                                                    direction_vagues(vent_direction))
    return EtatNavire(np.array([n, e, z, phi, theta, cap_grille], dtype=float),
                      np.array([vitesse, 0.0, w, p, q, 0.0], dtype=float), np.zeros(int(nombre_actionneurs)),
                      discrets, dict(aleas or {}))


def avancer_pnj(etat: EtatNavire, parametres: ParametresCinematiques, heure: float, dt: float, vent: float = 0.0,
                vent_direction: float = 0.0) -> tuple[EtatNavire, tuple[dict, ...], bool]:
    """Un pas d'un PNJ non figé (fonction pure) : (nouvel état, événements, retrait demandé). `vent` (m/s) et
    `vent_direction` (rad, d'où il vient) : vent effectif du pas, pour les mouvements illustratifs seulement."""
    pose = Pose(float(etat.eta[0]), float(etat.eta[1]), float(etat.eta[5]), float(etat.nu[0]))
    sortie = pas_cinematique(etat.discrets.get(CLE_ETAT), parametres, pose, heure, dt)
    discrets = dict(etat.discrets)
    evenements = list(sortie.evenements)
    if sortie.route is not None:
        discrets[CLE_ETAT] = sortie.route
        for evenement in sortie.evenements:          # statut pris au passage d'un point qui en porte un
            if evenement["quoi"] == "point":         # 0.31.0 : premier point passé, il n'est plus à quai
                discrets.pop(CLE_QUAI, None)
            statut = (sortie.route["route"]["points"][evenement["point"]].get(CLE_STATUT)
                      if evenement["quoi"] == "point" else None)
            if statut is not None and statut != discrets.get(CLE_STATUT):
                discrets[CLE_STATUT] = statut
                evenements.append({"genre": GENRE_EVENEMENT, "quoi": "statut", "point": evenement["point"],
                                   "statut": statut})
    if discrets.get(CLE_STATUT) == STATUT_A_QUAI and sortie.u > 0.0:     # 0.31.0 : à quai, il prend de l'erre
        discrets[CLE_STATUT] = STATUT_ROUTE
        point = {} if sortie.route is None else {"point": int(sortie.route["point"])}
        evenements.append({"genre": GENRE_EVENEMENT, "quoi": "statut", **point, "statut": STATUT_ROUTE})
    z = phi = theta = w = p = q = 0.0
    mouvements = discrets.get(CLE_MOUVEMENTS)
    if mouvements is not None:
        direction = direction_vagues(vent_direction)
        mouvements = avancer_mouvements(mouvements, parametres, sortie.cap, sortie.u, vent, direction, dt)
        discrets[CLE_MOUVEMENTS] = mouvements
        z, phi, theta, w, p, q = valeurs_mouvements(mouvements, parametres, sortie.cap, sortie.u, direction)
    eta = np.array([sortie.n, sortie.e, z, phi, theta, sortie.cap], dtype=float)
    nu = np.array([sortie.u, 0.0, w, p, q, sortie.r], dtype=float)
    return EtatNavire(eta, nu, etat.actionneurs, discrets, etat.aleas), tuple(evenements), sortie.disparu

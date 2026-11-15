# ETDEL © 2026 — pilote automatique : tenue de cap et changement de cap au plus court (fonctions pures)
"""Pilote automatique d'un navire (0.15.1, demande d'ETDEL : « on a oublié l'instrument pilote automatique ! » ; loi
revue en 0.16.0 après les essais d'ETDEL, note docs/recherches/j9a_pilote.md).

Principe : Python calcule, Godot affiche. Le pilote est un régulateur du serveur, sans état propre : tout ce qui
évolue est dans `EtatNavire.discrets["pilote"]` (dictionnaire de nombres, chaînes et booléens, compté par l'empreinte,
copié par l'instantané, retrouvé au rejeu), et les fonctions de ce module sont pures (contrat des modules, § 4.5).
Le monde (`pytheas.serveur.monde`) applique au début d'un pas les réglages déposés (message `pilote` d'une cabine,
journalisés avec le numéro du pas et redéposés par le rejeu), puis les ordres du pas, puis calcule la barre du pilote
(`pas_pilote`) à partir de l'état de début de pas et la pose comme ordre de barre du navire (développé par safran
nommé : E-Flexer à safrans séparés). Cette barre n'est pas journalisée : le rejeu la recalcule au bit près. Le module
est générique (paramètres du navire, mesures, pas de temps) : le pilote des navires PNJ (J10) le réutilisera.

Modes (MODES_PILOTE du protocole ; § 6.9 : pilote basique, ni suivi de route, ni barre par impulsions)
--------------------------------------------------------------------------------------------------------------------
- manuel : le pilote ne donne aucun ordre ; la barre est celle de la cabine (comme avant la 0.15.1) ;
- cap (AUTO) : tenue du cap à suivre ; un changement de cap se fait au plus court, selon la méthode de virage (taux
  ou rayon, plus bas).
Reprise en manuel : tout ordre de barre (« barre » ou « barre_<nom> ») donné par la fenêtre de conduite remet le
pilote en manuel, comme sur un vrai pupitre où la barre à main reprend la main (choix retenu : la reprise se fait
par l'ordre lui-même, sans sélecteur à basculer d'abord).

Source du cap (0.16.0, choix d'ETDEL ; 0.31.0 : deux gyrocompas) : le pilote tient le cap du gyrocompas 1 (« gyro1 »,
défaut), du gyrocompas 2 (« gyro2 ») ou du compas magnétique (« magnetique ») ; champ public `source` (SOURCES_CAP).
Les mesures passées au pilote (`Mesures.cap`) sont toujours celles de la source en vigueur : c'est le monde qui les
fournit (GYRO 1 et GYRO 2 donnent la même mesure jusqu'à J16). Au changement de source (`regler`, avec les mesures de
la NOUVELLE source), reprise sans à-coup : cap à suivre et cap de référence repartent du cap mesuré par la nouvelle
source, intégrale remise à zéro, pas de virage. Un état sans champ « source » (0.15.x) se lit comme GYRO 1. Le cap à
suivre n'est jamais arrondi (retenu, publié et journalisé tel qu'il est donné en radians).

Source absente (§ 6.9, § 6.10 ; sources absentes données par le monde : instrument hors service ; un afficheur
éteint ne retire pas la source, § 6.5) : le passage en mode cap et le passage à une source absente sont refusés
(`regler` : le reste du réglage s'applique) ;
la source en vigueur qui disparaît en mode cap remet le pilote en manuel (`surveiller_source`). Mode cap refusé ou
retour en manuel : alarme « source manquante » (champ « source_absente », code ALARME_PILOTE_SOURCE du protocole),
tombée quand la source en vigueur est présente (revenue, ou une autre choisie). Champ absent : pas d'alarme (état
inchangé au bit près tant qu'aucune source ne manque).

Lois du pilote (champ interne « loi » de l'état)
------------------------------------------------
L'état du pilote porte le numéro de sa loi : LOI_0160 (2, défaut depuis la 0.16.0) ; un état sans champ « loi » suit
LOI_0151 (1, loi de la 0.15.1 et de la 0.15.2), gardée telle quelle pour rejouer au bit près les sessions antérieures
(`pilote_initial(parametres, LOI_0151)` donne l'état initial de la 0.15.x, sans champ « loi » ni « source », et toute
la suite reste dans cette loi). Une session de la 0.15.x rejouée avec la loi 2 diverge dès que le pilote est engagé.

Loi 2 (0.16.0). Notations : ψ cap mesuré, r vitesse de giration, u vitesse longitudinale, L longueur du navire.
- Temps caractéristique, borné : T = L / max(|u|, U_min), U_min = FROUDE_ADAPTATION_MIN·√(g·L) ; T ne dépasse donc
  jamais √(L/g)/FROUDE_ADAPTATION_MIN (E-Flexer : 45 s ; KVLCC2 : 57 s ; ferry de 100 m : 32 s), quand la loi 1
  laissait T monter jusqu'à L/(2 m/s) (E-Flexer : 101 s, KVLCC2 : 160 s) : réglages adaptés à la vitesse
  (constante de Nomoto T' = T·U/L de l'ordre de l'unité, Nomoto 1957) sans exploser à basse vitesse.
- Générateur de consigne (cap de référence ψ_r, taux de référence r_r), recalé sur le navire : à l'engagement et à
  chaque nouveau cap à suivre, ψ_r part du cap MESURÉ et r_r du taux MESURÉ (borné à ±taux_max), puis va au cap à
  suivre par le plus court (à 180° pile, par tribord) : taux visé w = taux_max, accélération a = w/(2·T),
  r_r → sign(reste)·min(w, √(2·a·|reste|)) d'au plus a·dt par pas. Navire en avance sur ψ_r vers le cap à suivre (sans
  l'avoir atteint) : ψ_r repart du navire et r_r est ramené sous la courbe de freinage √(2·a·|reste|) (le pilote ne
  retient pas le navire pour attendre la consigne). Si la consigne arrive au cap à suivre trop vite pour s'y arrêter,
  elle le dépasse puis y revient (même loi) ; le virage finit quand ψ_r atteint le cap à suivre à un taux d'au plus
  ARRIVEE_TAUX·a·dt. (Loi 1 : consigne partie de l'ancien cap de référence à taux nul ; engagée pendant une giration,
  elle traînait derrière le navire, que le pilote poussait au-delà du cap à suivre : dépassement de 8° relevé par
  ETDEL le 29/10/2026.)
- Barre : e = ψ − ψ_r (dans ]−π, π]), ė = r − r_r, δ = −K_p·(e + T_d·ė) + I, bornée à ±limite ; K_p = gain
  (« RUDDER »), T_d = contre_barre·T (« COUNTER RUDDER »).
- Intégrale (« trim » : dérive du vent et du courant) : İ = −(K_p/T_i)·sat(e, ±ECART_INTEGRALE), T_i =
  FACTEUR_INTEGRALE·T, bornée à ±FRACTION_INTEGRALE·limite ; suspendue (anti-emballement) pendant un changement de cap
  (virage), quand la barre est en butée (limite), et tant que l'écart se résorbe de lui-même en moins de
  FACTEUR_RESORPTION·T (−e·ė·FACTEUR_RESORPTION·T ≥ e² : le navire revient au cap sous l'action proportionnelle et
  dérivée). Un écart qui ne se résorbe pas (vent établi, ou retour trop lent) est intégré, à vitesse bornée par la
  saturation : pas de blocage sous vent fort, pas d'emballement pendant un dépassement (loi 1 : intégrale de l'écart
  brut pendant tout le retour, T_i = 6·T jusqu'à 960 s pour le KVLCC2 : l'E-Flexer de la session d'ETDEL est resté
  plusieurs minutes à 2° sous la consigne, barre à zéro).
Loi 1 (0.15.1) : même structure, générateur parti de l'ancien cap de référence à taux nul et fini dès que ψ_r atteint
le cap à suivre, a = w/T, intégrale de −(K_p/(6·T))·e hors virage et hors butée seulement, T = L/max(|u|, 2 m/s),
gain 1,5 et contre-barre 4,5 par défaut.
Valeurs par défaut et constantes : ESTIME, méthode : banc du pilote (docs/recherches/j9a_pilote.md), sur les trois
navires joués, avec et sans vent fort, et rejeu de la session d'ETDEL du 29/10/2026 ; aucun coefficient
hydrodynamique retouché. Gain et contre-barre de départ propres à chaque navire : section [pilote] de sa fiche
(`parametres_fiche`), cherchés à sa création par le banc du pilote (`pytheas.banc_essais.essais_pilote`) ; le pilote
neuf les prend (`pilote_initial`), un message `pilote` peut toujours les changer.
Alarme d'écart de cap (les deux lois) : |e| > ecart_alarme (avec une hystérésis à 80 %), en tenue de cap comme en
changement de cap (l'écart est pris au cap de référence, pas au cap à suivre : un changement de cap commandé ne
déclenche pas l'alarme).

Méthode de virage (0.20.0, J11b : NAVIPILOT 4000, zone « méthode de virage » de son écran ; réglage simple et
réaliste fait ici, demande d'ETDEL) : champ `methode` (METHODES_VIRAGE) ; « taux » (RATE, défaut, seule méthode
jusqu'à la 0.19.0) : taux visé w = taux_max ; « rayon » (RADIUS) : w = |u| / rayon (giration d'un mobile à vitesse u
sur un cercle de rayon donné), borné aux bornes du taux limite (TAUX_BORNES). Le générateur de consigne est le même
(accélération a = w/(2·T)) ; changer de méthode pendant un virage change w dès le pas suivant, sans saut de r_r. Un
état sans champ `methode` (pilote jamais réglé, session antérieure) suit « taux » au bit près ; `rayon` vaut alors
RAYON_PILOTE_DEFAUT. La limite de barre (RUD LIM), le gain (RUDDER), la contre-barre (COUNTER RUDDER) et l'écart d'alarme
(OFF HDG) existaient déjà. Loi 1 : méthode ignorée (taux).

Mesures : le cap de la source en vigueur (cap vrai du gyrocompas, ou cap compas du magnétique), la vitesse de giration
r et la vitesse longitudinale u, prises à l'état de début de pas, fournies par le monde.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Mapping

from pytheas.commun.protocole import (
    METHODE_RAYON, METHODE_TAUX, METHODES_VIRAGE, MODE_PILOTE_CAP, MODE_PILOTE_MANUEL, MODES_PILOTE, RAYON_PILOTE_DEFAUT,
    RAYON_PILOTE_MAX, RAYON_PILOTE_MIN, ErreurProtocole, angle_0_2pi,
)

DEGRE = math.pi / 180.0
PAR_MINUTE = 1.0 / 60.0                       # (°/min → °/s)
GRAVITE = 9.80665                             # m/s², pesanteur normale (CGPM 1901)

# Lois du pilote (en-tête) : LOI_0151 pour rejouer les sessions de la 0.15.x, LOI_0160 depuis la 0.16.0.
LOI_0151 = 1
LOI_0160 = 2
LOIS_PILOTE = (LOI_0151, LOI_0160)
LOI_PILOTE = LOI_0160                         # loi des pilotes neufs
# Source du cap tenu (choix d'ETDEL, 0.16.0 ; 0.31.0 : GYRO 1 et GYRO 2) ; recopiée dans le protocole.
SOURCE_GYRO1 = "gyro1"
SOURCE_GYRO2 = "gyro2"
SOURCE_MAGNETIQUE = "magnetique"
SOURCES_CAP = (SOURCE_GYRO1, SOURCE_GYRO2, SOURCE_MAGNETIQUE)
SOURCE_DEFAUT = SOURCE_GYRO1

# Réglages par défaut de la loi 2 (ESTIME, méthode : banc du pilote sur les trois navires joués, avec et sans vent fort,
# et rejeu de la session d'ETDEL ; docs/recherches/j9a_pilote.md § 4). Loi 1 : 1,5 et 4,5 (constantes _0151).
# Gain et contre-barre : défauts d'un navire sans section [pilote] et des sessions enregistrées sans réglages de départ
# du pilote ; chaque navire reçoit les siens à sa création (banc du pilote, `python -m pytheas.banc_essais
# --regler-pilote`).
GAIN_DEFAUT = 3.0                             # degrés de barre par degré d'écart (banc : 1,5 laisse le KVLCC2 traîner)
CONTRE_BARRE_DEFAUT = 3.0                     # T_d / T (banc : 1,5 fait dépasser le KVLCC2 de 2 à 6° ; 4,5 rend lent)
LIMITE_DEFAUT = 20.0 * DEGRE                  # barre maximale du pilote (bornée à la barre maximale du navire)
# Taux de giration limite par défaut : TAUX_REFERENCE_DEFAUT pour un navire de LONGUEUR_REFERENCE ou moins, inversement
# proportionnel à la longueur au-delà (taux réduit r' = r·L/U du même ordre à vitesse égale ; ESTIME, méthode : banc du
# pilote, le KVLCC2 ne tient pas 30°/min sous 20° de barre).
TAUX_REFERENCE_DEFAUT = 30.0 * DEGRE * PAR_MINUTE
LONGUEUR_REFERENCE = 200.0                    # m
TAUX_MAX_DEFAUT = TAUX_REFERENCE_DEFAUT       # rad/s, navire de LONGUEUR_REFERENCE ou moins
ECART_ALARME_DEFAUT = 10.0 * DEGRE            # écart de cap qui déclenche l'alarme
HYSTERESIS_ALARME = 0.8                       # l'alarme cesse sous 80 % de l'écart d'alarme (les deux lois)
# Constantes de la loi 2 (0.16.0 ; ESTIME, méthode : banc du pilote, docs/recherches/j9a_pilote.md § 4).
# Nombre de Froude minimal de l'adaptation à la vitesse : U_min = FROUDE_ADAPTATION_MIN·√(g·L), soit T ≤ √(L/g)/0,1
# (E-Flexer 45 s, KVLCC2 57 s, ferry de 100 m 32 s) ; au-dessous de Fn = 0,1 (E-Flexer 8,7 nœuds, KVLCC2 10,9 nœuds),
# les réglages ne s'allongent plus (banc : session d'ETDEL, pilote engagé à 5,8 nœuds, T de 68 s ramené à 45 s).
FROUDE_ADAPTATION_MIN = 0.1
FACTEUR_ACCELERATION = 2.0                    # a = taux_max / (2·T) (banc : 1 fait dépasser le KVLCC2 de 2,9° sur bâbord)
FACTEUR_INTEGRALE = 4.0                       # T_i / T (banc : 6 laisse 2 à 3 min d'écart après un virage sous vent fort)
FRACTION_INTEGRALE = 0.5                      # |I| ≤ FRACTION_INTEGRALE · limite
# Écart intégré saturé à ±ECART_INTEGRALE (banc : sans saturation, un dépassement de quelques degrés emballe
# l'intégrale) ; intégrale suspendue tant que l'écart se résorbe en moins de FACTEUR_RESORPTION·T
# (|e| < −sign(e)·ė·FACTEUR_RESORPTION·T : le navire revient au cap de lui-même ; banc : avec 1·T, le KVLCC2, qui
# revient au cap en plusieurs minutes, emballait l'intégrale ; avec 10·T, les ferries gardent 2 à 3 min d'écart après
# un virage sous vent fort).
ECART_INTEGRALE = 1.0 * DEGRE
FACTEUR_RESORPTION = 3.0
# Fin d'un changement de cap : consigne au cap à suivre à un taux d'au plus ARRIVEE_TAUX·a·dt (le profil y arrive à
# ≈ 2·a·dt ; au-delà, la consigne dépasse et revient).
ARRIVEE_TAUX = 4.0
# Loi 1 (0.15.1), gardée pour le rejeu au bit près des sessions antérieures.
GAIN_DEFAUT_0151 = 1.5
CONTRE_BARRE_DEFAUT_0151 = 4.5
FACTEUR_INTEGRALE_0151 = 6.0
FRACTION_INTEGRALE_0151 = 0.5
VITESSE_ADAPTATION_MIN = 2.0                  # m/s : loi 1, T = L / max(|u|, 2 m/s)
# Bornes d'interface des réglages (choix du protocole, ramenés dans ces bornes par `borner_reglage`).
GAIN_BORNES = (0.1, 10.0)
CONTRE_BARRE_BORNES = (0.0, 10.0)
LIMITE_MIN = 1.0 * DEGRE
TAUX_BORNES = (1.0 * DEGRE * PAR_MINUTE, 300.0 * DEGRE * PAR_MINUTE)
ECART_ALARME_BORNES = (1.0 * DEGRE, 90.0 * DEGRE)
RAYON_BORNES = (RAYON_PILOTE_MIN, RAYON_PILOTE_MAX)    # m (protocole, 0.20.0)
# Champs publics (etat_pilote, accuse.pilote) ; les autres sont internes (loi, générateur de consigne, intégrale).
CHAMPS_PUBLICS = ("mode", "cap", "gain", "contre_barre", "limite", "taux_max", "ecart_alarme", "alarme", "virage",
                  "source", "source_absente", "methode", "rayon")
REGLAGES = ("gain", "contre_barre", "limite", "taux_max", "ecart_alarme", "methode", "rayon")


@dataclass(frozen=True)
class ParametresPilote:
    """Grandeurs du navire dont se sert le pilote : longueur (m, Lpp), barre maximale (rad), gain et contre-barre de
    départ (section [pilote] de la fiche, réglés à la création du navire ; défauts s'ils manquent)."""

    longueur: float
    barre_max: float
    gain: float = GAIN_DEFAUT
    contre_barre: float = CONTRE_BARRE_DEFAUT


def parametres_fiche(donnees: Mapping[str, Any], barre_max: float) -> ParametresPilote:
    """Paramètres du pilote d'un navire lu (`bibliotheque.lire_navire`) : Lpp, `barre_max` (rad), gain et contre-barre
    de sa section [pilote] ramenés dans leurs bornes (défauts s'ils manquent) ; ValueError pour une valeur non
    numérique."""
    fiche = donnees.get("pilote", {})
    return ParametresPilote(float(donnees["dimensions"]["Lpp"]), float(barre_max),
                            _borner(fiche.get("gain", GAIN_DEFAUT), GAIN_BORNES),
                            _borner(fiche.get("contre_barre", CONTRE_BARRE_DEFAUT), CONTRE_BARRE_BORNES))


@dataclass(frozen=True)
class Mesures:
    """Mesures du pilote au début du pas : cap de la source en vigueur (rad : cap vrai du gyrocompas ou cap compas du
    magnétique), vitesse de giration (rad/s, > 0 sur tribord), vitesse longitudinale (m/s), barre réelle moyenne des
    safrans (rad, > 0 à tribord ; pour l'affichage et les essais)."""

    cap: float
    r: float
    u: float
    barre: float


def ecart_angle(a: float, b: float) -> float:
    """a − b ramené dans ]−π, π]."""
    d = math.fmod(a - b, 2.0 * math.pi)
    if d > math.pi:
        d -= 2.0 * math.pi
    elif d <= -math.pi:
        d += 2.0 * math.pi
    return d


def loi(pilote: Mapping[str, Any]) -> int:
    """Loi suivie par un état de pilote (sans champ « loi » : LOI_0151, état de la 0.15.x)."""
    return int(pilote.get("loi", LOI_0151))


def source(pilote: Mapping[str, Any]) -> str:
    """Source du cap tenu par un état de pilote (sans champ « source » : GYRO 1, état de la 0.15.x)."""
    return str(pilote.get("source", SOURCE_DEFAUT))


def methode(pilote: Mapping[str, Any]) -> str:
    """0.20.0 : méthode de virage d'un état de pilote (sans champ « methode » : « taux »)."""
    return str(pilote.get("methode", METHODE_TAUX))


def rayon(pilote: Mapping[str, Any]) -> float:
    """0.20.0 : rayon des virages en méthode « rayon » (m ; sans champ « rayon » : RAYON_PILOTE_DEFAUT)."""
    return float(pilote.get("rayon", RAYON_PILOTE_DEFAUT))


def taux_vise(pilote: Mapping[str, Any], u: float) -> float:
    """0.20.0 : taux de giration visé par le générateur de consigne (rad/s) : taux_max en méthode « taux » ; |u| /
    rayon en méthode « rayon », borné à TAUX_BORNES."""
    if methode(pilote) == METHODE_RAYON:
        return min(max(abs(float(u)) / rayon(pilote), TAUX_BORNES[0]), TAUX_BORNES[1])
    return pilote["taux_max"]


def taux_defaut(parametres: ParametresPilote) -> float:
    """Taux de giration limite par défaut (rad/s) du navire : TAUX_REFERENCE_DEFAUT, réduit en LONGUEUR_REFERENCE / L
    au-delà de LONGUEUR_REFERENCE (en-tête des réglages)."""
    return TAUX_REFERENCE_DEFAUT * min(1.0, LONGUEUR_REFERENCE / max(parametres.longueur, 1.0))


def pilote_initial(parametres: ParametresPilote, loi_pilote: int = LOI_PILOTE) -> dict[str, Any]:
    """État d'un pilote jamais réglé : manuel, gain et contre-barre du navire (`parametres`), autres réglages par
    défaut (limite bornée à la barre du navire, taux limite selon sa longueur). `loi_pilote` = LOI_0151 : état de la
    0.15.x, au bit près (ni « loi » ni « source », réglages de la 0.15.x)."""
    if loi_pilote not in LOIS_PILOTE:
        raise ValueError(f"loi du pilote inconnue : {loi_pilote!r}")
    etat: dict[str, Any] = {
        "mode": MODE_PILOTE_MANUEL, "cap": 0.0,
        "gain": GAIN_DEFAUT_0151 if loi_pilote == LOI_0151 else parametres.gain,
        "contre_barre": CONTRE_BARRE_DEFAUT_0151 if loi_pilote == LOI_0151 else parametres.contre_barre,
        "limite": max(min(LIMITE_DEFAUT, parametres.barre_max), min(LIMITE_MIN, parametres.barre_max)),
        "taux_max": taux_defaut(parametres), "ecart_alarme": ECART_ALARME_DEFAUT, "alarme": False, "virage": False,
        "ref": 0.0, "r_ref": 0.0, "reste": 0.0, "integrale": 0.0,
    }
    if loi_pilote != LOI_0151:
        etat.update(loi=loi_pilote, source=SOURCE_DEFAUT)
    return etat


def _borner(valeur: float, bornes: tuple[float, float]) -> float:
    return min(max(float(valeur), bornes[0]), bornes[1]) + 0.0


def borner_reglage(reglage: Mapping[str, Any], parametres: ParametresPilote) -> dict[str, Any]:
    """Réglages retenus d'un message pilote (champs None : absents) : mode et source vérifiés (ErreurProtocole pour un
    mode ou une source inconnus), cap ramené dans [0, 2π[ sans arrondi, réglages dans leurs bornes (limite : au plus
    la barre maximale du navire)."""
    retenu: dict[str, Any] = {}
    for cle, valeur in reglage.items():
        if valeur is None:
            continue
        if cle == "mode":
            if valeur not in MODES_PILOTE:
                raise ErreurProtocole(f"pilote : mode « {str(valeur)[:40]} » inconnu ({', '.join(MODES_PILOTE)})")
            retenu[cle] = valeur
        elif cle == "methode":
            if valeur not in METHODES_VIRAGE:
                raise ErreurProtocole(f"pilote : méthode de virage « {str(valeur)[:40]} » inconnue "
                                      f"({', '.join(METHODES_VIRAGE)})")
            retenu[cle] = valeur
        elif cle == "rayon":
            retenu[cle] = _borner(valeur, RAYON_BORNES)
        elif cle == "source":
            if valeur not in SOURCES_CAP:
                raise ErreurProtocole(f"pilote : source « {str(valeur)[:40]} » inconnue ({', '.join(SOURCES_CAP)})")
            retenu[cle] = valeur
        elif cle == "cap":
            retenu[cle] = angle_0_2pi(float(valeur)) + 0.0
        elif cle == "taux_max":
            retenu[cle] = _borner(valeur, TAUX_BORNES)
        elif cle == "gain":
            retenu[cle] = _borner(valeur, GAIN_BORNES)
        elif cle == "contre_barre":
            retenu[cle] = _borner(valeur, CONTRE_BARRE_BORNES)
        elif cle == "limite":
            retenu[cle] = _borner(valeur, (min(LIMITE_MIN, parametres.barre_max), parametres.barre_max))
        elif cle == "ecart_alarme":
            retenu[cle] = _borner(valeur, ECART_ALARME_BORNES)
        else:
            raise ErreurProtocole(f"pilote : réglage « {str(cle)[:40]} » inconnu")
    return retenu


def regler(pilote: Mapping[str, Any], reglage: Mapping[str, Any], mesures: Mesures,
           absentes: tuple[str, ...] = ()) -> dict[str, Any]:
    """Nouvel état du pilote après un réglage retenu (`borner_reglage`), au début d'un pas (fonction pure). `mesures` :
    celles de la source en vigueur APRÈS le réglage (au changement de source, celles de la nouvelle, sauf si elle est
    absente : `source_retenue`). `absentes` : sources du cap absentes (en-tête : passage à l'une d'elles et passage
    en mode cap sur l'une d'elles refusés).

    Changement de source : cap à suivre et cap de référence = cap mesuré par la nouvelle source, taux de référence et
    intégrale nuls, pas de virage (puis un cap donné dans le même réglage s'applique comme ci-dessous).
    Passage en mode cap depuis manuel : consigne recalée sur le navire (loi 2 : cap et taux mesurés ; loi 1 : cap
    mesuré, taux nul), intégrale nulle ; cap à suivre = celui du réglage, sinon le cap mesuré. Un cap à suivre donné
    en mode cap relance le générateur de consigne par le plus court (loi 2 : depuis le cap et le taux mesurés ; loi 1 :
    depuis le cap de référence en cours) ; en manuel, il est seulement retenu."""
    refus = "source" in reglage and reglage["source"] != source(pilote) and reglage["source"] in absentes
    if refus:
        reglage = {cle: valeur for cle, valeur in reglage.items() if cle != "source"}
    if (reglage.get("mode") == MODE_PILOTE_CAP and pilote["mode"] != MODE_PILOTE_CAP
            and reglage.get("source", source(pilote)) in absentes):
        reglage = {cle: valeur for cle, valeur in reglage.items() if cle != "mode"}
        refus = True
    if refus:
        nouveau = regler(pilote, reglage, mesures)
        if source(nouveau) in absentes:                 # mode cap refusé : alarme ; source refusée seule : aucune
            nouveau["source_absente"] = True
        return nouveau
    if loi(pilote) == LOI_0151 and "source" not in reglage:
        return surveiller_source(_regler_0151(pilote, reglage, mesures), absentes)
    nouveau = dict(pilote)
    for cle in REGLAGES:
        if cle in reglage:
            nouveau[cle] = reglage[cle]
    mode_avant = pilote["mode"]
    mode = reglage.get("mode", mode_avant)
    if "source" in reglage and reglage["source"] != source(pilote):
        cap_mesure = angle_0_2pi(float(mesures.cap)) + 0.0
        nouveau.update(source=reglage["source"], cap=cap_mesure, ref=cap_mesure, r_ref=0.0, reste=0.0,
                       integrale=0.0, virage=False, alarme=False)
    if mode == MODE_PILOTE_CAP and mode_avant != MODE_PILOTE_CAP:
        nouveau.update(integrale=0.0, virage=False, alarme=False)
        _recaler(nouveau, mesures)
        nouveau["cap"] = reglage.get("cap", angle_0_2pi(float(mesures.cap)) + 0.0)
        _relancer(nouveau)
    elif mode == MODE_PILOTE_CAP:
        if "cap" in reglage:
            nouveau["cap"] = reglage["cap"]
            if loi(nouveau) != LOI_0151:
                _recaler(nouveau, mesures)
            _relancer(nouveau)
    else:
        if "cap" in reglage:
            nouveau["cap"] = reglage["cap"]
        nouveau.update(virage=False, alarme=False, r_ref=0.0, reste=0.0, integrale=0.0)
    nouveau["mode"] = mode
    return surveiller_source(nouveau, absentes)


def source_retenue(pilote: Mapping[str, Any], reglage: Mapping[str, Any], absentes: tuple[str, ...]) -> str:
    """Source du cap en vigueur après le réglage : celle du réglage, sauf si elle est absente (refusée)."""
    demandee = reglage.get("source", source(pilote))
    return source(pilote) if demandee in absentes else demandee


def surveiller_source(pilote: Mapping[str, Any], absentes: tuple[str, ...]) -> dict[str, Any]:
    """Source du cap en vigueur parmi `absentes` : pilote en mode cap remis en manuel, alarme « source_absente » ;
    source présente : alarme tombée (champ retiré). Rend une copie, inchangée sinon (fonction pure)."""
    absente = source(pilote) in absentes
    if absente and pilote["mode"] != MODE_PILOTE_MANUEL:
        return {**reprendre_manuel(pilote), "source_absente": True}
    if not absente and "source_absente" in pilote:
        return {cle: valeur for cle, valeur in pilote.items() if cle != "source_absente"}
    return dict(pilote)


def _recaler(pilote: dict[str, Any], mesures: Mesures) -> None:
    """Consigne recalée sur le navire : cap de référence = cap mesuré ; taux de référence = taux mesuré borné à
    ±taux visé (loi 2 : taux_max, ou |u|/rayon en méthode « rayon ») ou nul (loi 1)."""
    pilote["ref"] = float(mesures.cap)
    if loi(pilote) == LOI_0151:
        pilote["r_ref"] = 0.0
    else:
        w = taux_vise(pilote, mesures.u)
        pilote["r_ref"] = min(max(float(mesures.r), -w), w) + 0.0


def _relancer(pilote: dict[str, Any]) -> None:
    """Générateur de consigne relancé depuis le cap de référence vers le cap à suivre, par le plus court (à 180° pile :
    par tribord, `ecart_angle` rendant +π) ; sans écart (et, loi 2, sans taux de référence), pas de virage."""
    reste = ecart_angle(pilote["cap"], pilote["ref"])
    pilote["reste"] = reste
    pilote["virage"] = reste != 0.0 or (loi(pilote) != LOI_0151 and pilote["r_ref"] != 0.0)
    if not pilote["virage"]:
        pilote["ref"] = pilote["cap"]
        pilote["r_ref"] = 0.0


def reprendre_manuel(pilote: Mapping[str, Any]) -> dict[str, Any]:
    """Pilote remis en manuel par un ordre de barre de la fenêtre de conduite (réglages gardés)."""
    nouveau = dict(pilote)
    nouveau.update(mode=MODE_PILOTE_MANUEL, virage=False, alarme=False, r_ref=0.0, reste=0.0, integrale=0.0)
    return nouveau


def vitesse_adaptation_min(parametres: ParametresPilote, loi_pilote: int = LOI_PILOTE) -> float:
    """Vitesse (m/s) au-dessous de laquelle les réglages ne s'adaptent plus : FROUDE_ADAPTATION_MIN·√(g·L) (loi 2),
    VITESSE_ADAPTATION_MIN (loi 1)."""
    if loi_pilote == LOI_0151:
        return VITESSE_ADAPTATION_MIN
    return FROUDE_ADAPTATION_MIN * math.sqrt(GRAVITE * parametres.longueur)


def temps_caracteristique(parametres: ParametresPilote, u: float, loi_pilote: int = LOI_PILOTE) -> float:
    """T = L / max(|u|, U_min) (s) : adaptation des réglages à la vitesse, bornée (en-tête)."""
    return parametres.longueur / max(abs(float(u)), vitesse_adaptation_min(parametres, loi_pilote))


def pas_pilote(pilote: Mapping[str, Any], parametres: ParametresPilote, mesures: Mesures,
               dt: float) -> tuple[float | None, dict[str, Any]]:
    """(barre ordonnée en rad, ou None en manuel ; nouvel état du pilote) pour un pas de `dt` s (fonction pure)."""
    if pilote["mode"] != MODE_PILOTE_CAP:
        return None, dict(pilote)
    if loi(pilote) == LOI_0151:
        return _pas_0151(pilote, parametres, mesures, dt)
    nouveau = dict(pilote)
    T = temps_caracteristique(parametres, mesures.u, LOI_0160)
    # Générateur de consigne (changement de cap au plus court, taux et accélération limités, parti du navire).
    if pilote["virage"]:
        w = taux_vise(pilote, mesures.u)
        a = w / (FACTEUR_ACCELERATION * T)
        ref, reste, r_ref = pilote["ref"], pilote["reste"], pilote["r_ref"]
        # Navire en avance sur la consigne vers le cap à suivre (sans l'avoir atteint) : la consigne repart du navire,
        # son taux ramené sous la courbe de freinage (le pilote ne retient pas le navire pour l'attendre).
        avance_navire = ecart_angle(mesures.cap, ref)
        if avance_navire * reste > 0.0 and abs(avance_navire) < abs(reste):
            ref = float(mesures.cap)
            reste -= avance_navire
            plafond = math.sqrt(2.0 * a * abs(reste))
            if r_ref * reste > 0.0 and abs(r_ref) > plafond:
                r_ref = math.copysign(plafond, reste)
        r_vise = math.copysign(min(w, math.sqrt(2.0 * a * abs(reste))), reste)
        r_ref += min(max(r_vise - r_ref, -a * dt), a * dt)
        avance = r_ref * dt
        reste_suivant = reste - avance
        if reste_suivant * reste <= 0.0 and abs(r_ref) <= ARRIVEE_TAUX * a * dt:
            nouveau.update(ref=pilote["cap"], r_ref=0.0, reste=0.0, virage=False)
        else:
            nouveau.update(ref=angle_0_2pi(ref + avance), r_ref=r_ref, reste=reste_suivant)
    # Loi de barre (PID) et intégrale protégée de l'emballement.
    e = ecart_angle(mesures.cap, nouveau["ref"])
    de = mesures.r - nouveau["r_ref"]
    gain, limite = pilote["gain"], pilote["limite"]
    pd = -gain * (e + pilote["contre_barre"] * T * de)
    integrale = pilote["integrale"]
    if (not nouveau["virage"] and abs(pd + integrale) < limite
            and -e * de * FACTEUR_RESORPTION * T < e * e):
        borne = FRACTION_INTEGRALE * limite
        e_sat = min(max(e, -ECART_INTEGRALE), ECART_INTEGRALE)
        integrale = min(max(integrale - gain / (FACTEUR_INTEGRALE * T) * e_sat * dt, -borne), borne)
    nouveau["integrale"] = integrale
    barre = min(max(pd + integrale, -limite), limite)
    _alarme(nouveau, pilote, e)
    return barre, nouveau


def _alarme(nouveau: dict[str, Any], pilote: Mapping[str, Any], e: float) -> None:
    """Alarme d'écart de cap (hystérésis)."""
    ecart = abs(e)
    if ecart > pilote["ecart_alarme"]:
        nouveau["alarme"] = True
    elif ecart < HYSTERESIS_ALARME * pilote["ecart_alarme"]:
        nouveau["alarme"] = False


# --- Loi 1 (0.15.1 et 0.15.2), gardée au bit près pour le rejeu des sessions antérieures ----------------------------
def _regler_0151(pilote: Mapping[str, Any], reglage: Mapping[str, Any], mesures: Mesures) -> dict[str, Any]:
    """`regler` de la 0.15.1, inchangé."""
    nouveau = dict(pilote)
    for cle in REGLAGES:
        if cle in reglage:
            nouveau[cle] = reglage[cle]
    mode_avant = pilote["mode"]
    mode = reglage.get("mode", mode_avant)
    if mode == MODE_PILOTE_CAP and mode_avant != MODE_PILOTE_CAP:
        nouveau.update(ref=float(mesures.cap), r_ref=0.0, reste=0.0, integrale=0.0, virage=False, alarme=False)
        nouveau["cap"] = reglage.get("cap", angle_0_2pi(float(mesures.cap)) + 0.0)
        _relancer(nouveau)
    elif mode == MODE_PILOTE_CAP:
        if "cap" in reglage:
            nouveau["cap"] = reglage["cap"]
            _relancer(nouveau)
    else:
        if "cap" in reglage:
            nouveau["cap"] = reglage["cap"]
        nouveau.update(virage=False, alarme=False, r_ref=0.0, reste=0.0, integrale=0.0)
    nouveau["mode"] = mode
    return nouveau


def _pas_0151(pilote: Mapping[str, Any], parametres: ParametresPilote, mesures: Mesures,
              dt: float) -> tuple[float, dict[str, Any]]:
    """`pas_pilote` de la 0.15.1, inchangé (mode cap)."""
    nouveau = dict(pilote)
    T = temps_caracteristique(parametres, mesures.u, LOI_0151)
    if pilote["virage"]:
        w = pilote["taux_max"]
        a = w / T
        reste = pilote["reste"]
        r_vise = math.copysign(min(w, math.sqrt(2.0 * a * abs(reste))), reste)
        r_ref = pilote["r_ref"] + min(max(r_vise - pilote["r_ref"], -a * dt), a * dt)
        avance = r_ref * dt
        if avance * reste >= reste * reste or (r_ref * reste <= 0.0 and abs(reste) < a * dt * dt):
            nouveau.update(ref=pilote["cap"], r_ref=0.0, reste=0.0, virage=False)
        else:
            nouveau.update(ref=angle_0_2pi(pilote["ref"] + avance), r_ref=r_ref, reste=reste - avance)
    e = ecart_angle(mesures.cap, nouveau["ref"])
    gain, limite = pilote["gain"], pilote["limite"]
    pd = -gain * (e + pilote["contre_barre"] * T * (mesures.r - nouveau["r_ref"]))
    integrale = pilote["integrale"]
    if not nouveau["virage"] and abs(pd + integrale) < limite:
        borne = FRACTION_INTEGRALE_0151 * limite
        integrale = min(max(integrale - gain / (FACTEUR_INTEGRALE_0151 * T) * e * dt, -borne), borne)
    nouveau["integrale"] = integrale
    barre = min(max(pd + integrale, -limite), limite)
    _alarme(nouveau, pilote, e)
    return barre, nouveau


def etat_public(pilote: Mapping[str, Any]) -> dict[str, Any]:
    """Forme publiée de l'état du pilote (etat_pilote, accuse.pilote) : CHAMPS_PUBLICS, nombres en flottants sans
    arrondi ; source GYRO 1 pour un état sans source (0.15.x)."""
    public: dict[str, Any] = {}
    for cle in CHAMPS_PUBLICS:
        if cle == "source":
            valeur = source(pilote)
        elif cle == "methode":
            valeur = methode(pilote)
        elif cle == "rayon":
            valeur = rayon(pilote)
        elif cle == "source_absente":
            valeur = bool(pilote.get(cle, False))
        else:
            valeur = pilote[cle]
        public[cle] = valeur if isinstance(valeur, (str, bool)) else float(valeur) + 0.0
    return public

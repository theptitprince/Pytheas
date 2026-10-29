# ETDEL © 2026 — pilote automatique : tenue de cap et changement de cap au plus court (fonctions pures)
"""Pilote automatique d'un navire (0.15.1, demande d'ETDEL : « on a oublié l'instrument pilote automatique ! »).

Principe : Python calcule, Godot affiche. Le pilote est un régulateur du serveur, sans état propre : tout ce qui
évolue est dans `EtatNavire.discrets["pilote"]` (dictionnaire de nombres, chaînes et booléens, compté par l'empreinte,
copié par l'instantané, retrouvé au rejeu), et les fonctions de ce module sont pures (contrat des modules, § 4.5).
Le monde (`pytheas.serveur.monde`) applique au début d'un pas les réglages déposés (message `pilote` d'une cabine,
journalisés avec le numéro du pas et redéposés par le rejeu), puis les ordres du pas, puis calcule la barre du pilote
(`pas_pilote`) à partir de l'état de début de pas et la pose comme ordre de barre du navire (développé par safran
nommé : E-Flexer à safrans séparés). Cette barre n'est pas journalisée : le rejeu la recalcule au bit près. Le module
est générique (paramètres du navire, mesures, pas de temps) : le pilote des navires PNJ (J10) le réutilisera.

Modes (MODES_PILOTE du protocole ; décision d'ETDEL du 29/10/2026 : « on reste basique pour le pilote » : ni taux
fixe, ni rayon fixe, ni barre par impulsions, ni suivi de route)
--------------------------------------------------------------------------------------------------------------------
- manuel : le pilote ne donne aucun ordre ; la barre est celle de la cabine (comme avant la 0.15.1) ;
- cap (AUTO) : tenue du cap à suivre ; un changement de cap se fait au plus court, à taux de giration limité
  (`taux_max`).
Reprise en manuel : tout ordre de barre (« barre » ou « barre_<nom> ») donné par la fenêtre de conduite remet le
pilote en manuel, comme sur un vrai pupitre où la barre à main reprend la main (choix retenu : la reprise se fait
par l'ordre lui-même, sans sélecteur à basculer d'abord ; à confirmer par ETDEL, question C).

Tenue de cap et changement de cap
---------------------------------
Le pilote suit un cap de référence ψ_r et un taux de référence r_r, produits par un générateur de consigne : à un
changement de cap, ψ_r part du cap de référence en cours vers le cap à suivre, toujours par le plus court (décision
d'ETDEL du 29/10/2026 : pas de sens de giration imposé ; à 180° pile, par tribord, l'écart étant pris dans ]−π, π]),
avec un taux visé w = taux_max atteint et quitté avec une accélération angulaire limitée a = w/T (T = L/U,
ci-dessous) : r_r va vers sign(reste)·min(w, √(2·a·|reste|)) d'au plus a·dt par pas (profil trapézoïdal, arrivée sans
saut de taux). Loi de barre (régulateur PID, réglages de gouverne d'un pilote de cap) :
    e = ψ − ψ_r (ramené dans ]−π, π]),  δ = −K_p·(e + T_d·(r − r_r)) + I,  borné à ±limite,
    I : intégrale de −(K_p/T_i)·e·dt hors virage et hors saturation, bornée à ±limite/2 (correction de la dérive
    due au vent et au courant, « trim » des pilotes réels),
avec K_p = gain (degrés de barre par degré d'écart : réglage « RUDDER »), T_d = contre_barre·T (réglage « COUNTER
RUDDER »), T_i = FACTEUR_INTEGRALE·T, et T = L/max(|u|, VITESSE_ADAPTATION_MIN) le temps caractéristique de giration
du navire (adaptation des réglages à la vitesse, comme les pilotes à adaptation de vitesse ; ESTIME : la constante
de temps de Nomoto T' = T·U/L est de l'ordre de l'unité pour les navires de commerce, Nomoto 1957). Valeurs par défaut
(ESTIME, méthode : banc du pilote, tests/validation/test_pilote.py et docs/recherches/j7b_feux_pilote.md) : réglées
pour les trois navires joués sans retoucher aucun coefficient hydrodynamique.
Alarme d'écart de cap : |e| > ecart_alarme (avec une hystérésis à 80 %), en tenue de cap comme en changement de cap
(l'écart est pris au cap de référence, pas au cap à suivre : un changement de cap commandé ne déclenche pas l'alarme).

Mesures : le cap vrai (cap grille + convergence γ à la position du navire, comme le compas gyroscopique), la vitesse
de giration r et la vitesse longitudinale u (loch), prises à l'état de début de pas. Ce sont les valeurs vraies du
monde, en attendant les capteurs (J16) : le pilote les lira alors.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Mapping

from pytheas.commun.protocole import MODE_PILOTE_CAP, MODE_PILOTE_MANUEL, MODES_PILOTE, ErreurProtocole, angle_0_2pi

DEGRE = math.pi / 180.0
PAR_MINUTE = 1.0 / 60.0                       # (°/min → °/s)

# Réglages par défaut (ESTIME, méthode : banc du pilote sur les trois navires joués ; en-tête du module).
GAIN_DEFAUT = 1.5                             # degrés de barre par degré d'écart
CONTRE_BARRE_DEFAUT = 4.5                     # T_d / T (banc : 0,8 suffit aux ferries ; le KVLCC2 en veut 4,5 sur bâbord)
LIMITE_DEFAUT = 20.0 * DEGRE                  # barre maximale du pilote (bornée à la barre maximale du navire)
# Taux de giration limite par défaut : TAUX_REFERENCE_DEFAUT pour un navire de LONGUEUR_REFERENCE ou moins, inversement
# proportionnel à la longueur au-delà (taux réduit r' = r·L/U du même ordre à vitesse égale ; ESTIME, méthode : banc du
# pilote, le KVLCC2 ne tient pas 30°/min sous 20° de barre).
TAUX_REFERENCE_DEFAUT = 30.0 * DEGRE * PAR_MINUTE
LONGUEUR_REFERENCE = 200.0                    # m
TAUX_MAX_DEFAUT = TAUX_REFERENCE_DEFAUT       # rad/s, navire de LONGUEUR_REFERENCE ou moins
ECART_ALARME_DEFAUT = 10.0 * DEGRE            # écart de cap qui déclenche l'alarme
# Constantes de la loi (ESTIME, méthode : banc du pilote).
FACTEUR_INTEGRALE = 6.0                       # T_i / T
FRACTION_INTEGRALE = 0.5                      # |I| ≤ FRACTION_INTEGRALE · limite
VITESSE_ADAPTATION_MIN = 2.0                  # m/s : en dessous, T = L / 2 m/s (le safran ne gouverne plus guère)
HYSTERESIS_ALARME = 0.8                       # l'alarme cesse sous 80 % de l'écart d'alarme
# Bornes d'interface des réglages (choix du protocole, ramenés dans ces bornes par `borner_reglage`).
GAIN_BORNES = (0.1, 10.0)
CONTRE_BARRE_BORNES = (0.0, 10.0)
LIMITE_MIN = 1.0 * DEGRE
TAUX_BORNES = (1.0 * DEGRE * PAR_MINUTE, 300.0 * DEGRE * PAR_MINUTE)
ECART_ALARME_BORNES = (1.0 * DEGRE, 90.0 * DEGRE)
# Champs publics (etat_pilote, accuse.pilote) ; les autres sont internes (générateur de consigne, intégrale).
CHAMPS_PUBLICS = ("mode", "cap", "gain", "contre_barre", "limite", "taux_max", "ecart_alarme", "alarme", "virage")


@dataclass(frozen=True)
class ParametresPilote:
    """Grandeurs du navire dont se sert le pilote : longueur (m, Lpp), barre maximale (rad)."""

    longueur: float
    barre_max: float


@dataclass(frozen=True)
class Mesures:
    """Mesures du pilote au début du pas : cap vrai (rad), vitesse de giration (rad/s, > 0 sur tribord), vitesse
    longitudinale (m/s), barre réelle moyenne des safrans (rad, > 0 à tribord ; pour l'affichage et les essais)."""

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


def taux_defaut(parametres: ParametresPilote) -> float:
    """Taux de giration limite par défaut (rad/s) du navire : TAUX_REFERENCE_DEFAUT, réduit en LONGUEUR_REFERENCE / L
    au-delà de LONGUEUR_REFERENCE (en-tête des réglages)."""
    return TAUX_REFERENCE_DEFAUT * min(1.0, LONGUEUR_REFERENCE / max(parametres.longueur, 1.0))


def pilote_initial(parametres: ParametresPilote) -> dict[str, Any]:
    """État d'un pilote jamais réglé : manuel, réglages par défaut (limite bornée à la barre du navire, taux limite
    selon sa longueur)."""
    return {
        "mode": MODE_PILOTE_MANUEL, "cap": 0.0, "gain": GAIN_DEFAUT, "contre_barre": CONTRE_BARRE_DEFAUT,
        "limite": max(min(LIMITE_DEFAUT, parametres.barre_max), min(LIMITE_MIN, parametres.barre_max)),
        "taux_max": taux_defaut(parametres), "ecart_alarme": ECART_ALARME_DEFAUT, "alarme": False, "virage": False,
        "ref": 0.0, "r_ref": 0.0, "reste": 0.0, "integrale": 0.0,
    }


def _borner(valeur: float, bornes: tuple[float, float]) -> float:
    return min(max(float(valeur), bornes[0]), bornes[1]) + 0.0


def borner_reglage(reglage: Mapping[str, Any], parametres: ParametresPilote) -> dict[str, Any]:
    """Réglages retenus d'un message pilote (champs None : absents) : mode vérifié (ErreurProtocole pour un mode
    inconnu), cap ramené dans [0, 2π[, réglages dans leurs bornes (limite : au plus la barre maximale du navire)."""
    retenu: dict[str, Any] = {}
    for cle, valeur in reglage.items():
        if valeur is None:
            continue
        if cle == "mode":
            if valeur not in MODES_PILOTE:
                raise ErreurProtocole(f"pilote : mode « {str(valeur)[:40]} » inconnu ({', '.join(MODES_PILOTE)})")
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


def regler(pilote: Mapping[str, Any], reglage: Mapping[str, Any], mesures: Mesures) -> dict[str, Any]:
    """Nouvel état du pilote après un réglage retenu (`borner_reglage`), au début d'un pas (fonction pure).

    Passage en mode cap depuis manuel : cap de référence = cap mesuré, taux de référence nul, intégrale nulle ; cap à
    suivre = celui du réglage, sinon le cap mesuré. Un cap à suivre donné en mode cap relance le générateur de
    consigne depuis le cap de référence en cours, par le plus court ; en manuel, il est seulement retenu."""
    nouveau = dict(pilote)
    for cle in ("gain", "contre_barre", "limite", "taux_max", "ecart_alarme"):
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


def _relancer(pilote: dict[str, Any]) -> None:
    """Générateur de consigne relancé depuis le cap de référence vers le cap à suivre, par le plus court (à 180° pile :
    par tribord, `ecart_angle` rendant +π) ; sans écart, pas de virage."""
    reste = ecart_angle(pilote["cap"], pilote["ref"])
    pilote["reste"] = reste
    pilote["virage"] = reste != 0.0
    if not pilote["virage"]:
        pilote["ref"] = pilote["cap"]
        pilote["r_ref"] = 0.0


def reprendre_manuel(pilote: Mapping[str, Any]) -> dict[str, Any]:
    """Pilote remis en manuel par un ordre de barre de la fenêtre de conduite (réglages gardés)."""
    nouveau = dict(pilote)
    nouveau.update(mode=MODE_PILOTE_MANUEL, virage=False, alarme=False, r_ref=0.0, reste=0.0, integrale=0.0)
    return nouveau


def temps_caracteristique(parametres: ParametresPilote, u: float) -> float:
    """T = L / max(|u|, VITESSE_ADAPTATION_MIN) (s) : adaptation des réglages à la vitesse (en-tête)."""
    return parametres.longueur / max(abs(float(u)), VITESSE_ADAPTATION_MIN)


def pas_pilote(pilote: Mapping[str, Any], parametres: ParametresPilote, mesures: Mesures,
               dt: float) -> tuple[float | None, dict[str, Any]]:
    """(barre ordonnée en rad, ou None en manuel ; nouvel état du pilote) pour un pas de `dt` s (fonction pure)."""
    if pilote["mode"] != MODE_PILOTE_CAP:
        return None, dict(pilote)
    nouveau = dict(pilote)
    T = temps_caracteristique(parametres, mesures.u)
    # Générateur de consigne (changement de cap au plus court, taux limité).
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
    # Loi de barre (PID).
    e = ecart_angle(mesures.cap, nouveau["ref"])
    gain, limite = pilote["gain"], pilote["limite"]
    pd = -gain * (e + pilote["contre_barre"] * T * (mesures.r - nouveau["r_ref"]))
    integrale = pilote["integrale"]
    if not nouveau["virage"] and abs(pd + integrale) < limite:
        borne = FRACTION_INTEGRALE * limite
        integrale = min(max(integrale - gain / (FACTEUR_INTEGRALE * T) * e * dt, -borne), borne)
    nouveau["integrale"] = integrale
    barre = min(max(pd + integrale, -limite), limite)
    # Alarme d'écart de cap (hystérésis).
    ecart = abs(e)
    if ecart > pilote["ecart_alarme"]:
        nouveau["alarme"] = True
    elif ecart < HYSTERESIS_ALARME * pilote["ecart_alarme"]:
        nouveau["alarme"] = False
    return barre, nouveau


def etat_public(pilote: Mapping[str, Any]) -> dict[str, Any]:
    """Forme publiée de l'état du pilote (etat_pilote, accuse.pilote) : CHAMPS_PUBLICS, nombres en flottants."""
    public: dict[str, Any] = {}
    for cle in CHAMPS_PUBLICS:
        valeur = pilote[cle]
        public[cle] = valeur if isinstance(valeur, (str, bool)) else float(valeur) + 0.0
    return public

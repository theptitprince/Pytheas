# ETDEL © 2026 — module machine : régime de chaque ligne d'arbres, machines dynamiques (J4), pas variable et drapeau
"""Machine propulsive (§ 5.4).

J1 (`type = "regime_constant"`, section [machine] de navire.toml) : le régime de chaque hélice est celui de
l'ordre (tr/s), tenu constant, sans dynamique ni limitation de charge. C'est la condition des simulations de
Yasukawa & Yoshimura (2015), § 5.1 : « propeller revolution is assumed to be kept the revolution at U0
constant », et d'Okuda et al. (2021, Conf. Proc. JASNAOE 32:479–484, § 4.3 : essais libres à régime constant).

Ordres (contrat du registre, 0.5.0) :
- navire sans hélice nommée (KVLCC2) : l'ordre « regime », le même pour toutes les lignes d'arbres (0.4.0) ;
- navire à hélices nommées ([[helices]] nom, ferry bi-hélice) : ctx["n_P"][i] = ordre « regime_<nom i> ».
  Le serveur développe « regime » en un « regime_<nom> » par hélice dès la réception ; un « regime_<nom> » absent
  des ordres prend la valeur de l'ordre « regime » s'il y en a un (ordres donnés directement au modèle, sans le
  serveur : essais, banc), sinon 0.

Publie ctx["n_P"] : liste des régimes (tr/s), indexée comme [[helices]] de navire.toml.

Pas variable (`type = "regime_constant_pas_variable"`, § 5.4) — classe
MachinePasVariable ; toutes les hélices sont à pas variable (type « CPP ») et nommées :
- Régime : chaque ligne embrayée tourne à son régime constant ([[helices]] regime_tr_min, ESTIME dans le navire.toml)
  quel que soit le pas ; la ligne débrayée (ordre « drapeau_<nom> » = 1) ne tourne pas, hélice en drapeau
  (ctx["n_P"] = 0). Passage instantané d'un état à l'autre (ESTIME : ni embrayage progressif ni temps de mise en
  drapeau, inconnus ; la dynamique du moteur viendra avec J4, comme pour le régime des navires à pas fixe).
- Pas : actionneur « pas_<nom> » (pas réel, fraction de P_D_max de 0 à 1), intégré par le RK4 (§ 4.5), qui suit la
  consigne c = min(ordre borné à [0, 1], pas_limite) par une saturation de vitesse et une zone linéaire étroite, comme
  l'appareil à gouverner (`safrans.py`) :
      ṗ = sat_ω((c − p)/τ),  ω = vitesse_pas_P_D_s / P_D_max (fraction par seconde),  τ = Δ/ω
  Δ = zone_lineaire_pas ([[helices]], facultative, ZONE_LINEAIRE_PAS par défaut). Ordre « pas_<nom> », à défaut
  « pas » (ordres donnés au modèle sans le serveur), sinon 0 (`ordre_pas`).
- Limiteur de charge (ESTIME, méthode) : pas_limite, publié par le module hélices (ctx["helices"][i]["pas_limite"]),
  est le plus grand pas tel que la puissance absorbée 2π·n·Q ne dépasse pas puissance_max_kW ([machine], par ligne)
  au coefficient d'avance du moment (`pas_limite_charge`) ; l'hélice applique aussitôt min(pas réel, pas_limite)
  (pas effectif), et le servomoteur ramène le pas réel vers la même valeur. C'est la fonction d'un limiteur de charge
  de moteur entraînant une hélice à pas variable : réduire le pas quand la charge atteint le maximum ; sa loi réelle
  (temporisation, surcharge momentanée admise) n'est pas publiée pour ce navire : la puissance est ici bornée à tout
  instant.
- Publie ctx["n_P"], ctx["pas"] (pas réels, fractions), ctx["drapeaux"] (booléens) et ctx["puissance_max"] (W),
  indexés comme [[helices]] ; lus par le module hélices.
- J4 : avec [[helices]] pas_arriere_max, l'ordre « pas_<nom> » est borné à [pas_arriere_max, 1] (pas inversé) et la
  consigne aussi au pas_limite_arriere publié par le module hélices.

MACHINES DYNAMIQUES (J4, note `docs/recherches/j4_arriere_basse_vitesse.md` § 4 et § 5)
=====================================================================================
Le jeu emploie la machine réelle du navire, sous-table [machine.dynamique] de navire.toml : `avec_machine_dynamique`
remplace [machine] par elle (à appeler avant `modele_depuis_navire`). [machine] elle-même garde la machine à régime
imposé ci-dessus : banc J1, validation et outils sont inchangés au bit près. Au départ d'un exercice,
`etablir_machine(modele, etat, cmd)` met la machine en service sous les ordres (méthode `etablir` de chaque classe),
puis `etablir_actionneurs` converge le régulateur.

Actionneurs (tous intégrés par le RK4, § 4.5) et états discrets (EtatNavire.discrets["machine"]) :
    regime_reel_<i>      régime réel de la ligne i (tr/s, signé : > 0 pousse en avant), i : indice de [[helices]]
    consigne_<i>         consigne de régime du régulateur, filtrée (tr/s)            — deux-temps, pas variable
    charge_<i>           intégrale du régulateur PI, fraction du couple nominal       — deux-temps, pas variable
    pression_air         pression des bouteilles d'air de lancement (bar)             — deux-temps
    pas_<nom>            pas réel (fraction de P_D_max, de pas_arriere_max à 1)        — pas variable
    charge_admise_<i>    enveloppe du programme de charge (fraction de la puissance)  — pas variable
    horloge_machine      horloge des temporisations (s) : avance seulement pendant un délai, un lancement, une
                         stabilisation, une pause entre deux lancements, une mise en drapeau ou la fenêtre
                         d'urgence du pas variable ; arrêtée sinon (les
                         actionneurs s'établissent : `etablir_actionneurs` converge)
ctx["n_P"] = régimes réels ; ctx["machine"] (dict, publié par `efforts`) : type, lignes (par ligne : regime,
regime_consigne, regime_vise, et selon le type phase, sens, couple_moteur (N·m), charge, regime_ordonne,
attente_freinage, lancement_refuse, tentatives, delai_en_cours, mode, pas_consigne, charge_admise, embrayage,
urgence, levier) et, pour le deux-temps, air (pression_bar, compresseurs, alarme_basse_pression, lancement_refuse,
pression_min_bar, alarme_bar, pression_max_bar).

Équation d'arbre (Theotokatos 2008 ; Mournianakis 2015, éq. 6.2.1) :
    2π·I·ṅ = Q_moteur − Q_hélice − Q_frottement,   Q_frottement = f·Q_nominal·tanh(n/0,01 tr/s)
Q_hélice : couple quatre quadrants publié par le module hélices (ctx["helices"][i]["Q"]) : moulinet et freinage par
l'eau compris. Régulateur PI de régime (gains `regulateur_PI` : boucle fermée de pulsation et d'amortissement donnés,
ESTIME), sortie bornée à [0, limiteur de couple] dans le sens de marche, anti-emballement par recalcul.

Deux-temps lent réversible (type = "deux_temps_reversible", KVLCC2 ; séquence MAN, fig. 16.01.08a, LU) — ordre
« regime » (ou « regime_<nom> ») en tr/s, SIGNÉ (< 0 : arrière ; crans du transmetteur) :
- marche : combustible injecté ; stabilisation (duree_stabilisation_s) au régime minimal, puis régime visé (ordre
  borné à [regime_min, MCR] en avant, [regime_min, regime_arriere_max] en arrière) ; la consigne le rejoint à la
  pente de la plage de régime où elle se trouve (temps du constructeur, `plages_manoeuvre`, voir
  `ParametresDeuxTemps.derivee_consigne`) ; au-dessus, en avant, programme de charge (`programme_charge`), à la
  montée comme à la baisse ;
- ordre Stop ou de sens opposé : combustible coupé (phase arrêt) ; l'hélice part en moulinet ;
- départ dans le sens voulu : si l'arbre y tourne déjà au-delà du niveau combustible, combustible aussitôt
  (manœuvre regrettée) ; s'il tourne en sens opposé au-delà du niveau d'air de freinage, attente
  (attente_freinage) ; sinon, air admis (phase lancement, couple de l'air dans le sens voulu : il freine puis lance
  l'arbre) jusqu'au niveau combustible ; échec au-delà de duree_max_lancement_s, nouvelle tentative après une pause,
  refus après tentatives_max jusqu'à un nouvel ordre ; lancement refusé (non entrepris) sous pression_min_bar, repris
  de lui-même quand les compresseurs ont remonté la pression ; une tentative entreprise va jusqu'à son terme ;
- air : dp/dt = recharge (compresseurs en marche sous marche_compresseurs_bar, arrêtés à arret_compresseurs_bar) −
  consommation·p par ligne en lancement ; alarme sous alarme_bar.
Loi d'inversion (type = "loi_inversion", ferry d'Hiroshima) — ordre « regime_<nom> » signé : le régime réel rejoint
l'ordre (borné) à pente constante après un délai (donné machine établie ; pendant une rampe, la nouvelle cible est
prise aussitôt), zone linéaire de fin de rampe ; ni moulinet ni air : c'est la loi de l'essai publié.
Pas variable dynamique (type = "pas_variable_dynamique", E-Flexer) — ordres :
    « pas_<nom> »        POSITION DU LEVIER de la ligne, de −1 (arrière toute) à +1 (avant toute) ; à défaut « pas »
    « mode_<nom> »       0 : mode combiné (combinateur : régime et pas), 1 : mode manœuvre (régime constant, levier →
                         pas : x en avant, |pas_arriere_levier|·x en arrière) ; à défaut « mode », puis mode_defaut
    « drapeau_<nom> »    1 : mise en drapeau (pas à 0, ligne débrayée, duree_drapeau_s) ; 0 : sortie du drapeau
                         (duree_drapeau_s, puis embrayage)
  Pas, en mode combiné : programme normal de montée en avant (programme_pas_*), décharge en duree_decharge_min_s au
  moins, vitesse hydraulique seule en arrière et en urgence (levier passé de ≥ seuil_urgence_levier à ≤ −seuil en
  FENETRE_URGENCE_S au plus, en un ordre ou levier glissé ; levée quand il revient en avant ; instant du dernier
  levier ≥ seuil dans discrets « t_avant », l'horloge tourne pendant la fenêtre). En mode manœuvre : vitesse
  hydraulique seule dans les deux sens. Le mode lu à chaque pas règle la vitesse du pas : un changement de mode
  pendant une course change la pente, jamais le pas.
  Charge, en mode combiné : enveloppe charge_admise qui monte selon le programme (urgence : pente d'urgence) et
  redescend vers la charge réelle + marge, tant que le levier demande plus de pas ou de régime que le réel ; sans
  demande, elle revient à la charge réelle, d'où part l'ordre suivant ; la puissance admise (ctx["puissance_max"]) en découle, bornée par la
  régulation de charge ci-dessous. Load control (hors urgence) : tant que l'enveloppe borne plus que la régulation, le
  levier est retenu : pas visé borné au pas du combinateur au régime de consigne (`pas_combinateur_retenu`), consigne
  de régime en attente du pas ; régime et pas montent ensemble sur le combinateur et le pas ne recule pas quand le
  régime monte (coup de fouet Stop → En avant toute). En mode manœuvre (décision ETDEL du 15/11/2026) : ni programme ni pente
  d'urgence, la régulation de charge seule borne la puissance ; l'enveloppe suit la charge réelle + marge (constante
  de temps TAU_SUIVI_ENVELOPPE) pour qu'un passage en mode combiné reparte de la charge du moment. Le module hélices
  borne le pas à la puissance admise (en arrière : fraction_puissance_arriere). Publie aussi ctx["pas_consigne"].

  Régulation de charge (ESTIME, méthode ; note J4 § 5.1 : Berg, W46F, MAN 48/60CR réduisent le pas quand la charge
  dépasse la limite fonction du régime) : l'hélice ne peut absorber que le couple que le moteur peut donner,
      Q_disponible = Q_limiteur(n) − Q_frottement(n) − K_p·max(consigne − n, 0)        (≥ 0)
  (`couple_disponible`), d'où ctx["puissance_max"] = min(programme de charge, 2π·n·Q_disponible) ; le module hélices
  borne le pas à cette puissance au régime réel (pas_limite) et le servomoteur y ramène le pas réel. Le dernier terme,
  K_p du régulateur de régime, retire à l'hélice le couple que le régulateur demande pour rattraper un retard de
  régime : sous charge, le moteur garde ce surplus et revient à sa consigne, puis l'intégrale du régulateur (actionneur
  charge_<i>) annule l'écart : régime établi = consigne, moteur à son couple limite, pas réduit. Sans ce terme, le
  limiteur de puissance seul laissait l'hélice absorber P_max/(2π·n), plus que le couple du limiteur dès que le régime
  baissait : au point fixe, levier avant toute, le régime s'établissait à 51 % (28/10/2026). Fonction pure de l'état
  (régime réel et consigne, actionneurs) : déterministe. Pas de temporisation ni de surcharge momentanée admise (loi
  réelle non publiée pour ce navire) ; la ligne rend au plus 98 % de 12 600 kW à l'hélice (frottement de 2 %).
"""

from __future__ import annotations

import copy
import math
from dataclasses import dataclass
from typing import Callable

import numpy as np

from pytheas.commun.types import EFFORTS_NULS, Commandes, Contexte, Efforts, EnvironnementLocal, EtatNavire, ModuleBase

TYPE_REGIME_CONSTANT = "regime_constant"
TYPE_PAS_VARIABLE = "regime_constant_pas_variable"
TYPES_PRIS_EN_CHARGE = (TYPE_REGIME_CONSTANT, TYPE_PAS_VARIABLE)
COMMANDE_REGIME = "regime"
PREFIXE_REGIME = "regime_"
COMMANDE_PAS = "pas"
PREFIXE_PAS = "pas_"
PREFIXE_DRAPEAU = "drapeau_"
SEUIL_DRAPEAU = 0.5          # ordre « drapeau_<nom> » : 1 débrayée (≥ 0,5), 0 embrayée

# ESTIME : largeur de la zone linéaire du servomoteur de pas, en fraction du pas maximal. Aucune valeur publiée ;
# même choix que la montée des propulseurs latéraux (propulseurs_lateraux.ZONE_LINEAIRE) : le pas varie à vitesse
# constante sur 95 % de la course. Avec la vitesse de pas du ferry (0,10 P/D par seconde, P_D_max ≈ 1), τ ≈ 0,5 s.
ZONE_LINEAIRE_PAS = 0.05
# Dichotomie du limiteur de charge : 52 itérations ramènent l'intervalle sous 2⁻⁵² de la course de pas.
ITERATIONS_LIMITEUR = 52
# Grille du limiteur quand le pas nul surcharge (grand J) : 64 points sur [0, haut], pas de 0,016 au plus. Choix de
# calcul, sans effet sur la physique tant qu'aucun intervalle admis n'est plus étroit.
POINTS_LIMITEUR = 64


def ordre_pas(cmd: Commandes, nom: str) -> float:
    """Pas ordonné de la ligne <nom> (fraction de P_D_max, non borné) : « pas_<nom> », à défaut « pas », sinon 0."""
    return float(cmd.valeur(PREFIXE_PAS + nom, cmd.valeur(COMMANDE_PAS)))


def pas_limite_charge(K_Q_de_pas: Callable[[float], float], K_Q_max: float, haut: float) -> float:
    """Plus grand pas p de [0, haut] tel que K_Q(p) ≤ K_Q_max (limiteur de charge).

    `haut` si ce pas ne surcharge pas la machine (cas courant : aucune recherche). Sinon, si le pas nul est admis,
    la racine de K_Q(p) = K_Q_max sur [0, haut]. Si le pas nul surcharge aussi : à grand J, K_Q décroît du pas nul
    jusque vers P/D 0,6 puis croît (CourbesCPP.K_Q), et les pas admis forment un intervalle qui ne part pas de 0 ;
    une grille de POINTS_LIMITEUR pas parcourue de `haut` vers 0 donne le premier pas admis, la racine est cherchée
    juste au-dessus. Aucun pas admis : le pas de moindre couple de la grille (`haut` s'il l'est, 0 compris) ; réduire
    le pas là où K_Q croît quand le pas baisse chargerait la machine davantage, le limiteur ne fait que réduire la
    surcharge, le reste revient au limiteur de couple du régulateur de régime (§ 5.4).
    Racines par dichotomie (ITERATIONS_LIMITEUR itérations, nombre fixe : même suite d'opérations pour les mêmes
    entrées, résultat déterministe). Le bas de l'intervalle final est rendu : la puissance n'excède jamais le maximum.
    """
    K_haut = K_Q_de_pas(haut)
    if K_haut <= K_Q_max:
        return haut
    K_nul = K_Q_de_pas(0.0)
    if K_nul <= K_Q_max:
        return _racine_limiteur(K_Q_de_pas, K_Q_max, 0.0, haut)
    # Raccourci : un intervalle admis plus étroit que haut / POINTS_LIMITEUR échappe à la grille (non observé) ;
    # resserrer la grille si un tel cas apparaît.
    pas_grille = haut / POINTS_LIMITEUR
    moindre, K_moindre, dessus = haut, K_haut, haut
    for k in range(POINTS_LIMITEUR - 1, 0, -1):
        x = k * pas_grille
        K = K_Q_de_pas(x)
        if K <= K_Q_max:
            return _racine_limiteur(K_Q_de_pas, K_Q_max, x, dessus)
        if K < K_moindre:
            moindre, K_moindre = x, K
        dessus = x
    return 0.0 if K_nul < K_moindre else moindre


def _racine_limiteur(K_Q_de_pas: Callable[[float], float], K_Q_max: float, bas: float, haut: float) -> float:
    """Dichotomie de pas_limite_charge sur [bas, haut], bas admis et haut non admis : bas de l'intervalle final."""
    for _ in range(ITERATIONS_LIMITEUR):
        milieu = 0.5 * (bas + haut)
        if K_Q_de_pas(milieu) <= K_Q_max:
            bas = milieu
        else:
            haut = milieu
    return bas


class MachineRegimeConstant(ModuleBase):
    """Régime imposé par l'ordre « regime » (toutes les lignes) ou « regime_<nom> » (une ligne nommée)."""

    nom = "machine"
    variables: tuple[str, ...] = ()
    a_des_discrets = False

    def __init__(self, nombre_helices: int, noms_helices: tuple[str, ...] = ()) -> None:
        if nombre_helices < 1:
            raise ValueError("[machine] sans [[helices]] : aucune ligne d'arbres à entraîner")
        if noms_helices and len(noms_helices) != nombre_helices:
            raise ValueError(f"[machine] : {len(noms_helices)} noms pour {nombre_helices} hélices")
        self.nombre_helices = nombre_helices
        self.noms_helices = tuple(noms_helices)
        self.commandes = tuple(PREFIXE_REGIME + nom for nom in self.noms_helices)

    def efforts(self, etat: EtatNavire, env: EnvironnementLocal, cmd: Commandes, ctx: Contexte) -> Efforts:
        if not self.commandes:
            n_P = float(cmd.valeur(COMMANDE_REGIME))
            ctx["n_P"] = [n_P] * self.nombre_helices
            return EFFORTS_NULS
        commun = cmd.valeur(COMMANDE_REGIME)
        ctx["n_P"] = [float(cmd.valeur(commande, commun)) for commande in self.commandes]
        return EFFORTS_NULS


@dataclass(frozen=True)
class LignePasVariable:
    """Une ligne d'arbres à pas variable, en SI (régime en tr/s, vitesse de pas en fraction de P_D_max par s)."""

    nom: str
    regime: float            # tr/s, régime constant de la ligne embrayée
    P_D_max: float
    vitesse_pas: float       # ω, fraction de P_D_max par seconde
    tau: float               # constante de temps de la zone linéaire (s)
    puissance_max: float     # W
    pas_arriere: float = 0.0  # J4 : [[helices]] pas_arriere_max (fraction, < 0) ; 0 : pas ≥ 0 (0.6.0)

    @classmethod
    def depuis_toml(cls, helice: dict, puissance_max: float) -> LignePasVariable:
        manquantes = [cle for cle in ("nom", "regime_tr_min", "P_D_max", "vitesse_pas_P_D_s") if cle not in helice]
        if manquantes:
            raise ValueError(f"[[helices]] à pas variable : il manque {manquantes} (module machine)")
        regime = float(helice["regime_tr_min"]) / 60.0
        P_D_max, vitesse_P_D = float(helice["P_D_max"]), float(helice["vitesse_pas_P_D_s"])
        zone = float(helice.get("zone_lineaire_pas", ZONE_LINEAIRE_PAS))
        if not (regime > 0.0 and P_D_max > 0.0 and vitesse_P_D > 0.0 and 0.0 < zone <= 1.0):
            raise ValueError(f"[[helices]] {helice['nom']} : regime_tr_min, P_D_max, vitesse_pas_P_D_s > 0 et "
                             "zone_lineaire_pas dans ]0, 1] attendus")
        vitesse = vitesse_P_D / P_D_max
        return cls(nom=str(helice["nom"]), regime=regime, P_D_max=P_D_max, vitesse_pas=vitesse, tau=zone / vitesse,
                   puissance_max=puissance_max, pas_arriere=float(helice.get("pas_arriere_max", 0.0)))

    @property
    def variable(self) -> str:
        """Nom de l'ordre et de l'actionneur du pas : « pas_<nom> »."""
        return PREFIXE_PAS + self.nom

    @property
    def commande_drapeau(self) -> str:
        return PREFIXE_DRAPEAU + self.nom


def vitesse_pas(ligne: LignePasVariable, consigne: float, pas: float) -> float:
    """ṗ du servomoteur de pas : saturation de vitesse et zone linéaire étroite (voir l'en-tête)."""
    return min(max((consigne - pas) / ligne.tau, -ligne.vitesse_pas), ligne.vitesse_pas)


def en_drapeau(cmd: Commandes, ligne: LignePasVariable) -> bool:
    return float(cmd.valeur(ligne.commande_drapeau)) >= SEUIL_DRAPEAU


class MachinePasVariable(ModuleBase):
    """Lignes à régime constant et pas commandé ; actionneurs « pas_<nom> » (voir l'en-tête)."""

    nom = "machine"
    a_des_discrets = False

    def __init__(self, lignes: tuple[LignePasVariable, ...]) -> None:
        if not lignes:
            raise ValueError("[machine] sans [[helices]] : aucune ligne d'arbres à entraîner")
        noms = [ligne.nom for ligne in lignes]
        if len(set(noms)) != len(noms):
            raise ValueError(f"[[helices]] : noms en double {noms}")
        self.lignes = lignes
        self.noms_helices = tuple(noms)
        self.variables = tuple(ligne.variable for ligne in lignes)
        self.commandes = tuple(ligne.variable for ligne in lignes) + tuple(ligne.commande_drapeau for ligne in lignes)

    def efforts(self, etat: EtatNavire, env: EnvironnementLocal, cmd: Commandes, ctx: Contexte) -> Efforts:
        actionneurs = ctx["actionneurs"]
        drapeaux = [en_drapeau(cmd, ligne) for ligne in self.lignes]
        ctx["drapeaux"] = drapeaux
        ctx["n_P"] = [0.0 if drapeau else ligne.regime for ligne, drapeau in zip(self.lignes, drapeaux)]
        ctx["pas"] = [float(actionneurs[ligne.variable]) for ligne in self.lignes]
        ctx["puissance_max"] = [ligne.puissance_max for ligne in self.lignes]
        return EFFORTS_NULS

    def derivees(self, etat: EtatNavire, cmd: Commandes, ctx: Contexte) -> np.ndarray:
        actionneurs = ctx["actionneurs"]
        helices = ctx.get("helices")
        derivees = []
        for i, ligne in enumerate(self.lignes):
            consigne = min(max(ordre_pas(cmd, ligne.nom), ligne.pas_arriere), 1.0)
            if helices is not None:
                consigne = min(consigne, helices[i]["pas_limite"])
                if ligne.pas_arriere < 0.0:
                    consigne = max(consigne, helices[i]["pas_limite_arriere"])
            derivees.append(vitesse_pas(ligne, consigne, actionneurs[ligne.variable]))
        return np.array(derivees)


# =================================================================================================================
# MACHINES DYNAMIQUES (J4)
# =================================================================================================================
TYPE_DEUX_TEMPS = "deux_temps_reversible"
TYPE_LOI_INVERSION = "loi_inversion"
TYPE_PAS_VARIABLE_DYNAMIQUE = "pas_variable_dynamique"
TYPES_DYNAMIQUES = (TYPE_DEUX_TEMPS, TYPE_LOI_INVERSION, TYPE_PAS_VARIABLE_DYNAMIQUE)

PREFIXE_REGIME_REEL = "regime_reel_"        # actionneur : régime réel de la ligne i (tr/s, signé)
PREFIXE_CONSIGNE = "consigne_"              # actionneur : consigne de régime filtrée de la ligne i (tr/s)
PREFIXE_CHARGE = "charge_"                  # actionneur : intégrale du régulateur, fraction du couple nominal
PREFIXE_CHARGE_ADMISE = "charge_admise_"    # actionneur (pas variable) : enveloppe du programme de charge
VARIABLE_PRESSION_AIR = "pression_air"      # actionneur (deux-temps) : pression des bouteilles d'air (bar)
VARIABLE_HORLOGE = "horloge_machine"        # actionneur : horloge des temporisations (s), arrêtée hors transitoire
PREFIXE_MODE = "mode_"                      # ordre (pas variable) : 0 combiné, 1 manœuvre
COMMANDE_MODE = "mode"
SEUIL_MODE = 0.5
MODE_COMBINE = "combine"
MODE_MANOEUVRE = "manoeuvre"
CLE_DISCRETS = "machine"                    # EtatNavire.discrets["machine"]

# Phases (discrets["machine"]["lignes"][i]["phase"]).
PHASE_ARRET = "arret"                       # combustible coupé (moteur arrêté ou hélice en moulinet)
PHASE_LANCEMENT = "lancement"               # air de lancement (ou de freinage) admis dans le sens « sens »
PHASE_MARCHE = "marche"                     # combustible injecté, régulateur en service
EMBRAYE = "embraye"                         # pas variable : ligne embrayée
MISE_EN_DRAPEAU = "mise_en_drapeau"         # pas variable : pas ramené à 0, ligne débrayée, pales vers le drapeau
DRAPEAU = "drapeau"
SORTIE_DRAPEAU = "sortie_drapeau"           # pas variable : pales ramenées du drapeau, puis embrayage

# ESTIME : temps de suivi du régime réel par la consigne hors régulation (s), lissage du frottement (tr/s) et constante
# de temps de l'anti-emballement du régulateur (s) ; choisis grands devant le pas de 20 ms et petits devant les durées
# de la manœuvre ; sans effet sur les régimes établis.
TAU_SUIVI_CONSIGNE = 1.0
# ESTIME : zone linéaire de la consigne en marche (s) : elle rejoint l'ordre, et ralentit à l'entrée d'une plage plus
# lente, au premier ordre de cette constante. Le constructeur dit « 0 » (sans attente) sous Half ; méthode : la plus
# petite constante que le pas de 20 ms résout bien (5 pas) ; elle garde la pente continue d'une plage à l'autre.
TAU_CONSIGNE = 0.1
TAU_ANTI_EMBALLEMENT = 1.0
REGIME_LISSAGE_FROTTEMENT = 0.01            # tr/s (0,6 tr/min) : tanh(n/0,01), frottement de Coulomb lissé
INSTANT_LOINTAIN = -1.0e9                   # t0 d'une temporisation échue
# ESTIME : fenêtre de reconnaissance de l'urgence du pas variable en mode combiné (s), levier de ≥ +seuil à ≤ −seuil.
# Aucune valeur publiée (W46F, note J4 § 5 : « grand déplacement du levier » sans durée). Méthode : jeté à la main
# (levier de Gnomon, curseur du conning), le levier couvre cette demi-course en 1 à 2 s ; 5 s gardent une marge pour
# un geste en deux temps et restent courts devant une réduction ordinaire, qui marque le Stop et attend l'erre.
FENETRE_URGENCE_S = 5.0
# ESTIME : constante de temps du suivi de la charge réelle + marge par l'enveloppe charge_admise en mode manœuvre (s).
# Méthode : le retard de l'enveloppe vaut (vitesse de montée de la charge) × τ et doit rester sous la marge de charge
# (10 %) pour qu'un passage en mode combiné ne rogne pas la charge du moment ; la charge monte au plus de 15,4 % de la
# puissance par seconde (E-Flexer, point fixe, levier 0 → +100 %, pas à la vitesse hydraulique) : τ = 0,2 s donne 3 %,
# et reste 10 fois le pas de 20 ms (RK4 loin de sa limite de stabilité).
TAU_SUIVI_ENVELOPPE = 0.2
# ESTIME : retenue du levier par le load control en mode combiné (`pas_combinateur_retenu`). Méthode : bornes numériques
# et non réglages, petites devant les courses (pas de 0 à 1, régime de 70 à 100 %). Le pas visé est borné au pas du
# combinateur au régime de consigne + MARGE_RETENUE_REGIME (fraction du régime nominal : la consigne rejoint l'ordre
# au premier ordre de TAU_SUIVI_CONSIGNE et la borne doit lâcher avant, sans toucher un pas établi) ; la consigne de
# régime monte à pleine pente quand le pas atteint cette borne (ou le pas du levier, s'il est plus bas), ne monte plus
# à BANDE_RETENUE_PAS (fraction de P_D_max) en dessous, linéairement entre les deux (sans commutation au pas de 20 ms).
# La retenue lâche quand la capacité de la régulation de charge (couple du limiteur moins frottement, au régime réel)
# passe sous l'enveloppe, linéairement sur BANDE_RETENUE_PUISSANCE (fraction de la puissance maximale).
MARGE_RETENUE_REGIME = 0.005
BANDE_RETENUE_PAS = 0.02
BANDE_RETENUE_PUISSANCE = 0.02


def _sens(x: float) -> int:
    return 1 if x > 0.0 else (-1 if x < 0.0 else 0)


def regulateur_PI(inertie: float, pulsation: float, amortissement: float) -> tuple[float, float]:
    """(K_p, K_i) d'un régulateur PI de régime (N·m par tr/s, N·m par tr) qui donne à la boucle fermée de l'arbre,
    2π·I·ṅ = K_p·e + K_i·∫e, la pulsation propre et l'amortissement demandés : K_i = 2π·I·ω², K_p = 2π·I·2ζω."""
    return 2.0 * math.pi * inertie * 2.0 * amortissement * pulsation, 2.0 * math.pi * inertie * pulsation**2


def _nombre(section: dict, cle: str, lieu: str, bas: float | None = 0.0) -> float:
    if cle not in section:
        raise ValueError(f"{lieu} : il manque {cle}")
    valeur = float(section[cle])
    if not math.isfinite(valeur) or (bas is not None and valeur <= bas):
        raise ValueError(f"{lieu} {cle} = {section[cle]!r} : nombre fini > {bas} attendu")
    return valeur


def ordre_regime_ligne(cmd: Commandes, nom: str | None) -> float:
    """Régime ordonné (tr/s, signé) : « regime_<nom> », à défaut « regime », sinon 0 ; « regime » sans nom."""
    if nom is None:
        return float(cmd.valeur(COMMANDE_REGIME))
    return float(cmd.valeur(PREFIXE_REGIME + nom, cmd.valeur(COMMANDE_REGIME)))


# --- Deux-temps lent réversible (KVLCC2) ---------------------------------------------------------------------------
@dataclass(frozen=True)
class AirLancement:
    """Bouteilles d'air de lancement (pression commune des bouteilles en parallèle, bar) et compresseurs."""

    pression_max: float
    pression_min: float              # lancement refusé dessous
    alarme: float                    # alarme de basse pression
    marche_compresseurs: float       # compresseurs mis en marche sous cette pression
    arret_compresseurs: float        # et arrêtés à celle-ci
    recharge: float                  # bar/s, compresseurs en service
    consommation: float              # 1/s : dp/dt = −consommation·p vanne de lancement ouverte
    couple_fraction: float           # couple de l'air à pression_max, fraction du couple MCR
    duree_max_lancement: float       # s : échec du lancement au-delà
    pause_relance: float             # s entre deux tentatives
    tentatives_max: int

    @classmethod
    def depuis_toml(cls, s: dict) -> AirLancement:
        lieu = "[machine.dynamique.air_lancement]"
        p_max = _nombre(s, "pression_max_bar", lieu)
        recharge_compresseur = _nombre(s, "recharge_bar_min_par_compresseur", lieu) / 60.0
        nombre = int(s.get("compresseurs_en_service", 2))
        air = cls(
            pression_max=p_max, pression_min=_nombre(s, "pression_min_bar", lieu),
            alarme=_nombre(s, "alarme_bar", lieu), marche_compresseurs=_nombre(s, "marche_compresseurs_bar", lieu),
            arret_compresseurs=_nombre(s, "arret_compresseurs_bar", lieu),
            recharge=nombre * recharge_compresseur, consommation=_nombre(s, "consommation_par_s", lieu),
            couple_fraction=_nombre(s, "couple_air_fraction_MCR", lieu),
            duree_max_lancement=_nombre(s, "duree_max_lancement_s", lieu),
            pause_relance=_nombre(s, "pause_relance_s", lieu, bas=None),
            tentatives_max=int(s.get("tentatives_max", 3)),
        )
        if not (air.pression_min < air.alarme < air.marche_compresseurs < air.arret_compresseurs <= p_max):
            raise ValueError(f"{lieu} : pression_min < alarme < marche_compresseurs < arret_compresseurs ≤ "
                             "pression_max attendu")
        if nombre < 0 or air.tentatives_max < 1:
            raise ValueError(f"{lieu} : compresseurs_en_service ≥ 0 et tentatives_max ≥ 1 attendus")
        return air

    def couple(self, pression: float, couple_MCR: float) -> float:
        """Couple de l'air (N·m), proportionnel à la pression relative (p − 1) : ESTIME (voir navire.toml)."""
        return self.couple_fraction * couple_MCR * max(pression - 1.0, 0.0) / (self.pression_max - 1.0)


@dataclass(frozen=True)
class ParametresDeuxTemps:
    """Deux-temps lent réversible à prise directe ([machine.dynamique] type = "deux_temps_reversible"), SI (tr/s)."""

    n_MCR: float                 # régime MCR spécifié
    n_nominal: float             # régime MCR nominal (référence des pourcentages MAN)
    couple_MCR: float            # N·m
    n_min: float                 # régime minimal stable
    n_arriere_max: float
    n_frein: float               # air de freinage admis sous ce régime (sens opposé)
    n_combustible: float         # combustible injecté au-delà
    duree_stabilisation: float
    plages: tuple[tuple[float, float, float], ...]  # (début, haut en tr/s ; pente de montée tr/s par s, inf : sans
                                                    # attente), le début d'une plage étant le haut de la précédente
    programme: tuple[tuple[float, float, float], ...]  # programme de charge en avant, même forme, dernière ouverte
    fraction_descente: float     # descente : temps de la plage multiplié par cette fraction
    inertie: float               # kg·m²
    frottement: float            # fraction du couple MCR
    K_p: float
    K_i: float
    limiteur: tuple[float, float]   # Q_lim/Q_MCR = min(1, a + b·|n|/n_MCR)
    air: AirLancement

    @classmethod
    def depuis_toml(cls, s: dict) -> ParametresDeuxTemps:
        lieu = "[machine.dynamique]"
        par_min = 1.0 / 60.0
        n_MCR = _nombre(s, "regime_MCR_tr_min", lieu) * par_min
        n_nominal = _nombre(s, "regime_nominal_tr_min", lieu) * par_min
        puissance = _nombre(s, "puissance_MCR_kW", lieu) * 1000.0
        inertie = _nombre(s, "inertie_kg_m2", lieu)
        K_p, K_i = regulateur_PI(inertie, _nombre(s, "regulateur_pulsation_rad_s", lieu),
                                 _nombre(s, "regulateur_amortissement", lieu))
        # Lignes [bas, haut, temps (s)] du tableau du constructeur, en fraction du régime MCR : plages de manœuvre, puis
        # programme de charge ; pente (haut − bas)/temps, de la ligne précédente jusqu'à son haut ; temps 0 : sans
        # attente.
        manoeuvre, programme = ([tuple(float(x) for x in ligne) for ligne in s.get(cle, ())]
                                for cle in ("plages_manoeuvre", "programme_charge"))
        lignes = manoeuvre + programme
        hauts = [ligne[1] if len(ligne) == 3 else math.nan for ligne in lignes]
        if not manoeuvre or not programme or hauts != sorted(set(hauts)) \
                or not all(len(l) == 3 and 0.0 <= l[0] < l[1] <= 1.0 and l[2] >= 0.0 for l in lignes):
            raise ValueError(f"{lieu} plages_manoeuvre et programme_charge : lignes [bas, haut, temps ≥ 0], 0 ≤ bas < "
                             "haut ≤ 1, hauts croissants d'une liste à l'autre attendus")
        bandes = tuple((debut * n_MCR, haut * n_MCR, (haut - bas) * n_MCR / temps if temps > 0.0 else math.inf)
                       for debut, (bas, haut, temps) in zip([0.0] + hauts, lignes))
        plages = bandes[:len(manoeuvre)]
        debut, _, pente = bandes[-1]
        programme_avant = bandes[len(manoeuvre):-1] + ((debut, math.inf, pente),)   # dernière ligne ouverte
        fraction_descente = _nombre(s, "fraction_temps_descente", lieu)
        if fraction_descente > 1.0:
            raise ValueError(f"{lieu} fraction_temps_descente : ]0, 1] attendu")
        limiteur = tuple(float(x) for x in s.get("limiteur_couple", ()))
        if len(limiteur) != 2:
            raise ValueError(f"{lieu} limiteur_couple : [a, b] attendu")
        if "air_lancement" not in s:
            raise ValueError(f"{lieu} : il manque [machine.dynamique.air_lancement]")
        return cls(
            n_MCR=n_MCR, n_nominal=n_nominal, couple_MCR=puissance / (2.0 * math.pi * n_MCR),
            n_min=_nombre(s, "regime_min_tr_min", lieu) * par_min,
            n_arriere_max=_nombre(s, "regime_arriere_max_tr_min", lieu) * par_min,
            n_frein=_nombre(s, "fraction_air_freinage", lieu) * n_nominal,
            n_combustible=_nombre(s, "fraction_combustible", lieu) * n_nominal,
            duree_stabilisation=_nombre(s, "duree_stabilisation_s", lieu, bas=None),
            plages=plages, programme=programme_avant, fraction_descente=fraction_descente,
            inertie=inertie, frottement=_nombre(s, "frottement_fraction_MCR", lieu, bas=None), K_p=K_p, K_i=K_i,
            limiteur=limiteur, air=AirLancement.depuis_toml(s["air_lancement"]),
        )

    def couple_limite(self, n: float) -> float:
        a, b = self.limiteur
        return self.couple_MCR * min(1.0, a + b * abs(n) / self.n_MCR)

    def frottement_arbre(self, n: float) -> float:
        return self.frottement * self.couple_MCR * math.tanh(n / REGIME_LISSAGE_FROTTEMENT)

    def regime_vise(self, ordre: float, sens: int) -> float:
        """Régime visé en marche dans le sens « sens » (tr/s, signé), ordre borné au régime minimal et au maximal."""
        maximum = self.n_MCR if sens > 0 else self.n_arriere_max
        if _sens(ordre) != sens:
            return sens * self.n_min
        return sens * min(max(abs(ordre), self.n_min), maximum)

    def derivee_consigne(self, c: float, cible: float, sens: int) -> float:
        """dc/dt en marche : (cible − c)/TAU_CONSIGNE borné par la pente de la plage où est |c| ; au-dessus des plages
        de manœuvre, programme de charge en avant, pente de la dernière plage prolongée en arrière (ESTIME) ; en
        descente, pente divisée par fraction_descente (en avant, programme à l'envers). À l'approche d'une plage plus
        lente, la borne y descend au premier ordre (pente de la plage + distance/TAU_CONSIGNE) : borne continue."""
        a, ecart = sens * c, sens * (cible - c)
        _, haut_manoeuvre, pente_haute = self.plages[-1]
        bandes = self.plages + (self.programme if sens > 0 else ((haut_manoeuvre, math.inf, pente_haute),))
        montee = min(pente + max(debut - a, 0.0) / TAU_CONSIGNE for debut, haut, pente in bandes if haut > a)
        descente = min((pente / self.fraction_descente + max(a - haut, 0.0) / TAU_CONSIGNE
                        for debut, haut, pente in bandes if debut < a), default=math.inf)
        return sens * min(max(ecart / TAU_CONSIGNE, -descente), montee)


def _etat_ligne_deux_temps(n: float, p: ParametresDeuxTemps) -> dict:
    """État discret par défaut d'une ligne, déduit du régime réel (premier pas sans états discrets)."""
    en_marche = abs(n) >= p.n_combustible
    return {"phase": PHASE_MARCHE if en_marche else PHASE_ARRET, "sens": _sens(n) or 1, "t0": INSTANT_LOINTAIN,
            "tentatives": 0, "refus": False, "attente_freinage": False}


class MachineDeuxTemps(ModuleBase):
    """Deux-temps lent réversible à prise directe, une machine par ligne d'arbres à pas fixe (KVLCC2).

    Voir l'en-tête du module (§ « Deux-temps lent réversible ») : actionneurs regime_reel_<i>, consigne_<i>,
    charge_<i>, pression_air, horloge_machine ; états discrets discrets["machine"] ; ctx["n_P"] et ctx["machine"].
    """

    nom = "machine"
    a_des_discrets = True

    def __init__(self, p: ParametresDeuxTemps, noms_helices: tuple[str | None, ...]) -> None:
        self.p = p
        self.noms = tuple(noms_helices)
        self.nombre = len(noms_helices)
        lignes = range(self.nombre)
        self.variables = (tuple(f"{PREFIXE_REGIME_REEL}{i}" for i in lignes)
                          + tuple(f"{PREFIXE_CONSIGNE}{i}" for i in lignes)
                          + tuple(f"{PREFIXE_CHARGE}{i}" for i in lignes)
                          + (VARIABLE_PRESSION_AIR, VARIABLE_HORLOGE))

    # États discrets ---------------------------------------------------------------------------------------------
    def _discrets(self, etat: EtatNavire, actionneurs: dict) -> dict:
        d = etat.discrets.get(CLE_DISCRETS)
        if d is None:
            d = {"lignes": [_etat_ligne_deux_temps(actionneurs[f"{PREFIXE_REGIME_REEL}{i}"], self.p)
                            for i in range(self.nombre)],
                 "compresseurs": actionneurs[VARIABLE_PRESSION_AIR] < self.p.air.marche_compresseurs}
        return d

    def _couple_moteur(self, i: int, ligne: dict, actionneurs: dict, cmd: Commandes, horloge: float
                       ) -> tuple[float, float, float, float]:
        """(Q_e, u, e, cible) : couple sur l'arbre (N·m), sortie du régulateur, écart de régime, régime visé."""
        p = self.p
        n = actionneurs[f"{PREFIXE_REGIME_REEL}{i}"]
        phase, sens = ligne["phase"], ligne["sens"]
        if phase == PHASE_LANCEMENT:
            return sens * p.air.couple(actionneurs[VARIABLE_PRESSION_AIR], p.couple_MCR), 0.0, 0.0, n
        if phase != PHASE_MARCHE:
            return 0.0, 0.0, 0.0, n
        if horloge - ligne["t0"] < p.duree_stabilisation:
            cible = sens * p.n_min
        else:
            cible = p.regime_vise(ordre_regime_ligne(cmd, self.noms[i]), sens)
        c = actionneurs[f"{PREFIXE_CONSIGNE}{i}"]
        e = c - n
        u = p.K_p * e + actionneurs[f"{PREFIXE_CHARGE}{i}"] * p.couple_MCR
        Q_e = sens * min(max(sens * u, 0.0), p.couple_limite(n))
        return Q_e, u, e, cible

    def efforts(self, etat: EtatNavire, env: EnvironnementLocal, cmd: Commandes, ctx: Contexte) -> Efforts:
        actionneurs = ctx["actionneurs"]
        d = self._discrets(etat, actionneurs)
        horloge = actionneurs[VARIABLE_HORLOGE]
        pression = actionneurs[VARIABLE_PRESSION_AIR]
        ctx["n_P"] = [actionneurs[f"{PREFIXE_REGIME_REEL}{i}"] for i in range(self.nombre)]
        lignes = []
        for i, ligne in enumerate(d["lignes"]):
            Q_e, _, _, cible = self._couple_moteur(i, ligne, actionneurs, cmd, horloge)
            lignes.append({
                "regime": ctx["n_P"][i], "regime_consigne": actionneurs[f"{PREFIXE_CONSIGNE}{i}"],
                "regime_vise": cible, "regime_ordonne": ordre_regime_ligne(cmd, self.noms[i]),
                "phase": ligne["phase"], "sens": ligne["sens"], "couple_moteur": Q_e,
                "charge": Q_e / self.p.couple_MCR, "attente_freinage": ligne["attente_freinage"],
                "lancement_refuse": ligne["refus"], "tentatives": ligne["tentatives"],
            })
        air = self.p.air
        ctx["machine"] = {"type": TYPE_DEUX_TEMPS, "lignes": lignes, "air": {
            "pression_bar": pression, "compresseurs": d["compresseurs"],
            "alarme_basse_pression": pression < air.alarme,
            "lancement_refuse": any(ligne["refus"] for ligne in d["lignes"]),
            "pression_min_bar": air.pression_min, "alarme_bar": air.alarme, "pression_max_bar": air.pression_max,
        }}
        return EFFORTS_NULS

    def derivees(self, etat: EtatNavire, cmd: Commandes, ctx: Contexte) -> np.ndarray:
        p = self.p
        actionneurs = ctx["actionneurs"]
        d = self._discrets(etat, actionneurs)
        horloge = actionneurs[VARIABLE_HORLOGE]
        pression = actionneurs[VARIABLE_PRESSION_AIR]
        helices = ctx["helices"]
        dn, dc, dx = [], [], []
        dp = p.air.recharge if d["compresseurs"] else 0.0
        horloge_en_marche = False
        for i, ligne in enumerate(d["lignes"]):
            n = actionneurs[f"{PREFIXE_REGIME_REEL}{i}"]
            c = actionneurs[f"{PREFIXE_CONSIGNE}{i}"]
            x = actionneurs[f"{PREFIXE_CHARGE}{i}"]
            Q_e, u, e, cible = self._couple_moteur(i, ligne, actionneurs, cmd, horloge)
            phase, sens = ligne["phase"], ligne["sens"]
            if phase == PHASE_MARCHE:
                dc.append(p.derivee_consigne(c, cible, sens))
                dx.append((p.K_i * e + (Q_e - u) / TAU_ANTI_EMBALLEMENT) / p.couple_MCR)
                horloge_en_marche |= horloge - ligne["t0"] < p.duree_stabilisation
            else:
                dc.append((n - c) / TAU_SUIVI_CONSIGNE)
                dx.append(-x / TAU_ANTI_EMBALLEMENT)
                if phase == PHASE_LANCEMENT:
                    dp -= p.air.consommation * pression
                    horloge_en_marche = True
                elif ligne["tentatives"] > 0 and horloge - ligne["t0"] < p.air.pause_relance:
                    horloge_en_marche = True
            Q_P = helices[i]["Q"]
            dn.append((Q_e - Q_P - p.frottement_arbre(n)) / (2.0 * math.pi * p.inertie))
        return np.array(dn + dc + dx + [dp, 1.0 if horloge_en_marche else 0.0])

    def maj_discrete(self, etat: EtatNavire, cmd: Commandes, ctx: Contexte) -> dict:
        p = self.p
        air = p.air
        actionneurs = ctx["actionneurs"]
        ancien = self._discrets(etat, actionneurs)
        horloge = actionneurs[VARIABLE_HORLOGE]
        pression = actionneurs[VARIABLE_PRESSION_AIR]
        lignes = []
        for i, ancienne in enumerate(ancien["lignes"]):
            ligne = dict(ancienne)
            n = actionneurs[f"{PREFIXE_REGIME_REEL}{i}"]
            voulu = _sens(ordre_regime_ligne(cmd, self.noms[i]))
            phase = ligne["phase"]
            if voulu == 0 or voulu != ligne.get("sens_refus", voulu):
                ligne["tentatives"], ligne["refus"] = 0, False
                ligne.pop("sens_refus", None)
            if phase == PHASE_MARCHE:
                if voulu != ligne["sens"]:
                    ligne.update(phase=PHASE_ARRET, t0=horloge, tentatives=0)       # combustible coupé
            elif phase == PHASE_LANCEMENT:
                if voulu != ligne["sens"]:
                    ligne.update(phase=PHASE_ARRET, t0=horloge)
                elif ligne["sens"] * n >= p.n_combustible:
                    ligne.update(phase=PHASE_MARCHE, t0=horloge, tentatives=0, refus=False)
                elif horloge - ligne["t0"] > air.duree_max_lancement:             # échec : relance après une pause
                    tentatives = ligne["tentatives"] + 1
                    ligne.update(phase=PHASE_ARRET, t0=horloge, tentatives=tentatives)
                    if tentatives >= air.tentatives_max:
                        ligne.update(refus=True, sens_refus=voulu)
            else:   # arrêt : moteur arrêté ou hélice en moulinet
                ligne["attente_freinage"] = False
                if voulu == 0:
                    pass
                elif ligne["tentatives"] >= air.tentatives_max:
                    pass                                                          # refus jusqu'à un nouvel ordre
                elif ligne["tentatives"] > 0 and horloge - ligne["t0"] < air.pause_relance:
                    pass
                elif voulu * n >= p.n_combustible:                                # tourne déjà dans le bon sens
                    ligne.update(phase=PHASE_MARCHE, sens=voulu, t0=horloge, refus=False)
                elif abs(n) > p.n_frein and _sens(n) != voulu:                    # moulinet trop rapide
                    ligne["attente_freinage"] = True
                elif pression < air.pression_min:
                    ligne["refus"] = True                                         # lancement refusé (pression)
                else:
                    ligne.update(phase=PHASE_LANCEMENT, sens=voulu, t0=horloge, refus=False)
            lignes.append(ligne)
        compresseurs = ancien["compresseurs"]
        if pression < air.marche_compresseurs:
            compresseurs = True
        elif pression >= air.arret_compresseurs:
            compresseurs = False
        return {CLE_DISCRETS: {"lignes": lignes, "compresseurs": compresseurs}}

    def etablir(self, cmd: Commandes) -> tuple[dict[str, float], dict]:
        """(actionneurs, discrets) d'une machine en service sous les ordres `cmd` : régime au régime visé (0 si
        l'ordre est Stop : combustible coupé), stabilisation échue, bouteilles pleines, compresseurs arrêtés ;
        l'intégrale du régulateur part de 0 (`etablir_actionneurs` la converge)."""
        p = self.p
        valeurs: dict[str, float] = {VARIABLE_PRESSION_AIR: p.air.pression_max, VARIABLE_HORLOGE: 0.0}
        lignes = []
        for i in range(self.nombre):
            ordre = ordre_regime_ligne(cmd, self.noms[i])
            sens = _sens(ordre)
            n = p.regime_vise(ordre, sens) if sens else 0.0
            valeurs.update({f"{PREFIXE_REGIME_REEL}{i}": n, f"{PREFIXE_CONSIGNE}{i}": n, f"{PREFIXE_CHARGE}{i}": 0.0})
            lignes.append({"phase": PHASE_MARCHE if sens else PHASE_ARRET, "sens": sens or 1, "t0": INSTANT_LOINTAIN,
                           "tentatives": 0, "refus": False, "attente_freinage": False})
        return valeurs, {CLE_DISCRETS: {"lignes": lignes, "compresseurs": False}}


# --- Loi d'inversion imposée (ferry d'Hiroshima) -------------------------------------------------------------------
@dataclass(frozen=True)
class ParametresLoiInversion:
    """Régime imposé suivant la loi d'un essai publié : délai, puis pente constante ([machine.dynamique]
    type = "loi_inversion"), SI (tr/s)."""

    delai: float                 # s
    pente: float                 # tr/s par seconde
    zone: float                  # tr/s : zone linéaire de fin de rampe
    n_max: float
    n_arriere_max: float

    @classmethod
    def depuis_toml(cls, s: dict) -> ParametresLoiInversion:
        lieu = "[machine.dynamique]"
        reference = _nombre(s, "regime_reference_tr_min", lieu) / 60.0
        pente = _nombre(s, "pente_fraction_s", lieu) * reference
        return cls(delai=_nombre(s, "delai_s", lieu, bas=None), pente=pente,
                   zone=_nombre(s, "zone_lineaire_fraction", lieu) * reference,
                   n_max=_nombre(s, "regime_max_tr_min", lieu) / 60.0,
                   n_arriere_max=_nombre(s, "regime_arriere_max_tr_min", lieu) / 60.0)

    def borne(self, ordre: float) -> float:
        return min(max(ordre, -self.n_arriere_max), self.n_max)


class MachineLoiInversion(ModuleBase):
    """Régime de chaque ligne imposé par une loi d'essai (ferry d'Hiroshima, Okuda et al. 2019S, fig. 6) : après
    un délai, le régime réel rejoint l'ordre à pente constante, sans moulinet ni air (voir l'en-tête)."""

    nom = "machine"
    a_des_discrets = True

    def __init__(self, p: ParametresLoiInversion, noms_helices: tuple[str | None, ...]) -> None:
        self.p = p
        self.noms = tuple(noms_helices)
        self.nombre = len(noms_helices)
        self.variables = tuple(f"{PREFIXE_REGIME_REEL}{i}" for i in range(self.nombre)) + (VARIABLE_HORLOGE,)

    def _discrets(self, etat: EtatNavire, actionneurs: dict) -> dict:
        d = etat.discrets.get(CLE_DISCRETS)
        if d is None:
            d = {"lignes": [{"cible": actionneurs[f"{PREFIXE_REGIME_REEL}{i}"], "t0": INSTANT_LOINTAIN}
                            for i in range(self.nombre)]}
        return d

    def efforts(self, etat: EtatNavire, env: EnvironnementLocal, cmd: Commandes, ctx: Contexte) -> Efforts:
        actionneurs = ctx["actionneurs"]
        d = self._discrets(etat, actionneurs)
        horloge = actionneurs[VARIABLE_HORLOGE]
        ctx["n_P"] = [actionneurs[f"{PREFIXE_REGIME_REEL}{i}"] for i in range(self.nombre)]
        ctx["machine"] = {"type": TYPE_LOI_INVERSION, "lignes": [{
            "regime": ctx["n_P"][i], "regime_vise": ligne["cible"],
            "regime_ordonne": ordre_regime_ligne(cmd, self.noms[i]),
            "delai_en_cours": horloge - ligne["t0"] < self.p.delai,
        } for i, ligne in enumerate(d["lignes"])]}
        return EFFORTS_NULS

    def derivees(self, etat: EtatNavire, cmd: Commandes, ctx: Contexte) -> np.ndarray:
        p = self.p
        actionneurs = ctx["actionneurs"]
        d = self._discrets(etat, actionneurs)
        horloge = actionneurs[VARIABLE_HORLOGE]
        derivees = []
        delai_en_cours = False
        for i, ligne in enumerate(d["lignes"]):
            if horloge - ligne["t0"] < p.delai:
                derivees.append(0.0)
                delai_en_cours = True
                continue
            n = actionneurs[f"{PREFIXE_REGIME_REEL}{i}"]
            derivees.append(min(max((ligne["cible"] - n) * p.pente / p.zone, -p.pente), p.pente))
        return np.array(derivees + [1.0 if delai_en_cours else 0.0])

    def maj_discrete(self, etat: EtatNavire, cmd: Commandes, ctx: Contexte) -> dict:
        p = self.p
        actionneurs = ctx["actionneurs"]
        ancien = self._discrets(etat, actionneurs)
        horloge = actionneurs[VARIABLE_HORLOGE]
        lignes = []
        for i, ancienne in enumerate(ancien["lignes"]):
            ligne = dict(ancienne)
            ordre = p.borne(ordre_regime_ligne(cmd, self.noms[i]))
            if ordre != ligne["cible"]:
                n = actionneurs[f"{PREFIXE_REGIME_REEL}{i}"]
                au_repos = abs(n - ligne["cible"]) <= p.zone and horloge - ligne["t0"] >= p.delai
                # Délai à chaque nouvel ordre donné machine établie ; pendant une rampe, nouvelle cible aussitôt.
                ligne.update(cible=ordre, t0=horloge if au_repos else INSTANT_LOINTAIN)
            lignes.append(ligne)
        return {CLE_DISCRETS: {"lignes": lignes}}

    def etablir(self, cmd: Commandes) -> tuple[dict[str, float], dict]:
        """(actionneurs, discrets) : chaque ligne à son régime ordonné, aucun délai en cours."""
        valeurs: dict[str, float] = {VARIABLE_HORLOGE: 0.0}
        lignes = []
        for i in range(self.nombre):
            n = self.p.borne(ordre_regime_ligne(cmd, self.noms[i]))
            valeurs[f"{PREFIXE_REGIME_REEL}{i}"] = n
            lignes.append({"cible": n, "t0": INSTANT_LOINTAIN})
        return valeurs, {CLE_DISCRETS: {"lignes": lignes}}


# --- Pas variable, moteurs semi-rapides et réducteur (E-Flexer) ----------------------------------------------------
@dataclass(frozen=True)
class ParametresPasVariableDynamique:
    """Machine d'une ligne à pas variable ([machine.dynamique] type = "pas_variable_dynamique"), SI (tr/s d'arbre)."""

    n_nominal: float
    puissance_max: float          # W
    couple_nominal: float         # N·m à l'arbre
    inertie: float
    frottement: float             # fraction du couple nominal
    K_p: float
    K_i: float
    limiteur: tuple[float, float]
    pente_consigne: float         # tr/s par seconde (consigne de régime)
    regime_manoeuvre: float       # fraction de n_nominal en mode manœuvre
    mode_defaut: str
    levier: tuple[float, ...]     # combinateur : levier (−1 à 1), régime (fraction), pas (fraction de P_D_max)
    regime_combine: tuple[float, ...]
    pas_combine: tuple[float, ...]
    pas_arriere: float            # fraction (négative) de P_D_max au levier −1 en mode manœuvre
    programme_pas: tuple[float, ...]       # pas (fraction), croissant de 0 à 1
    programme_temps: tuple[float, ...]     # s
    duree_decharge: float         # s, de 100 % à 0 % de pas au moins
    duree_drapeau: float          # s, mise en drapeau ou sortie du drapeau
    tau_arbre_debraye: float      # s, arrêt de l'arbre débrayé
    programme_charge: tuple[tuple[float, float], ...]   # (charge jusqu'à laquelle, pente par s), normal
    pente_charge_urgence: float
    marge_charge: float
    tau_charge: float
    seuil_urgence: float          # levier : ≥ seuil puis ≤ −seuil en FENETRE_URGENCE_S au plus

    @classmethod
    def depuis_toml(cls, s: dict) -> ParametresPasVariableDynamique:
        lieu = "[machine.dynamique]"
        n_nominal = _nombre(s, "regime_nominal_tr_min", lieu) / 60.0
        puissance = _nombre(s, "puissance_max_kW", lieu) * 1000.0
        inertie = _nombre(s, "inertie_kg_m2", lieu)
        K_p, K_i = regulateur_PI(inertie, _nombre(s, "regulateur_pulsation_rad_s", lieu),
                                 _nombre(s, "regulateur_amortissement", lieu))
        levier = tuple(float(x) for x in s["combinateur_levier"])
        regime = tuple(float(x) for x in s["combinateur_regime"])
        pas = tuple(float(x) for x in s["combinateur_pas"])
        if not (len(levier) == len(regime) == len(pas) >= 2 and list(levier) == sorted(set(levier))
                and levier[0] == -1.0 and levier[-1] == 1.0):
            raise ValueError(f"{lieu} combinateur : listes de même longueur, levier strictement croissant de −1 à 1")
        programme_pas = tuple(float(x) for x in s["programme_pas_fractions"])
        programme_temps = tuple(float(x) for x in s["programme_pas_temps_s"])
        if not (len(programme_pas) == len(programme_temps) >= 2 and programme_pas[0] == 0.0
                and programme_pas[-1] == 1.0 and all(b > a for a, b in zip(programme_temps, programme_temps[1:]))):
            raise ValueError(f"{lieu} programme de pas : de 0 à 1, temps strictement croissants")
        charges = tuple(float(x) for x in s["programme_charge_fractions"])
        durees = tuple(float(x) for x in s["programme_charge_durees_s"])
        if len(charges) != len(durees) + 1:
            raise ValueError(f"{lieu} programme de charge : une durée par intervalle de charges")
        programme_charge = tuple((b, (b - a) / t) for a, b, t in zip(charges, charges[1:], durees))
        mode = s.get("mode_defaut", MODE_MANOEUVRE)
        if mode not in (MODE_COMBINE, MODE_MANOEUVRE):
            raise ValueError(f"{lieu} mode_defaut = {mode!r}")
        limiteur = tuple(float(x) for x in s["limiteur_couple"])
        return cls(
            n_nominal=n_nominal, puissance_max=puissance, couple_nominal=puissance / (2.0 * math.pi * n_nominal),
            inertie=inertie, frottement=_nombre(s, "frottement_fraction", lieu, bas=None), K_p=K_p, K_i=K_i,
            limiteur=limiteur, pente_consigne=_nombre(s, "pente_regime_fraction_s", lieu) * n_nominal,
            regime_manoeuvre=_nombre(s, "regime_manoeuvre_fraction", lieu), mode_defaut=mode,
            levier=levier, regime_combine=regime, pas_combine=pas,
            pas_arriere=float(s["pas_arriere_levier"]), programme_pas=programme_pas,
            programme_temps=programme_temps, duree_decharge=_nombre(s, "duree_decharge_min_s", lieu),
            duree_drapeau=_nombre(s, "duree_drapeau_s", lieu), tau_arbre_debraye=_nombre(s, "tau_arbre_debraye_s", lieu),
            programme_charge=programme_charge, pente_charge_urgence=_nombre(s, "pente_charge_urgence_s", lieu),
            marge_charge=_nombre(s, "marge_charge", lieu, bas=None), tau_charge=_nombre(s, "tau_charge_s", lieu),
            seuil_urgence=_nombre(s, "seuil_urgence_levier", lieu),
        )

    def consignes(self, levier: float, mode: str) -> tuple[float, float]:
        """(régime visé en tr/s, pas consigne en fraction de P_D_max) d'une position du levier dans un mode."""
        x = min(max(levier, -1.0), 1.0)
        if mode == MODE_MANOEUVRE:
            pas = x if x >= 0.0 else -self.pas_arriere * x
            return self.regime_manoeuvre * self.n_nominal, pas
        return (float(np.interp(x, self.levier, self.regime_combine)) * self.n_nominal,
                float(np.interp(x, self.levier, self.pas_combine)))

    def couple_limite(self, n: float) -> float:
        a, b = self.limiteur
        return self.couple_nominal * min(1.0, a + b * abs(n) / self.n_nominal)

    def frottement_arbre(self, n: float) -> float:
        return self.frottement * self.couple_nominal * math.tanh(n / REGIME_LISSAGE_FROTTEMENT)

    def couple_disponible(self, n: float, consigne: float) -> float:
        """Couple que l'hélice peut absorber sans surcharger le moteur (N·m, ≥ 0), régulation de charge : couple du
        limiteur au régime réel, moins le frottement de la ligne, moins K_p·(consigne − n) quand le régime est sous la
        consigne (voir l'en-tête, § « Régulation de charge »)."""
        retard = max(consigne - n, 0.0)
        return max(self.couple_limite(n) - self.frottement_arbre(n) - self.K_p * retard, 0.0)

    def vitesse_programme_pas(self, pas: float) -> float:
        """Pente (fraction de P_D_max par s) du programme normal de montée du pas en avant, au pas `pas`."""
        for (p0, t0), (p1, t1) in zip(zip(self.programme_pas, self.programme_temps),
                                      zip(self.programme_pas[1:], self.programme_temps[1:])):
            if pas < p1:
                return (p1 - p0) / (t1 - t0)
        return (self.programme_pas[-1] - self.programme_pas[-2]) / (self.programme_temps[-1] - self.programme_temps[-2])

    def pas_combinateur_retenu(self, regime: float) -> float:
        """Plus grand pas en avant que le combinateur donne à un régime au plus égal à `regime` (fraction de
        n_nominal ; borné en bas au régime minimal du combinateur) : pas du levier retenu par le load control."""
        avant = [(r, pas) for x, r, pas in zip(self.levier, self.regime_combine, self.pas_combine) if x >= 0.0]
        regime = max(regime, avant[0][0])
        retenu = avant[0][1]
        for (r0, p0), (r1, p1) in zip(avant, avant[1:]):
            if r1 <= regime:
                retenu = max(retenu, p1)
            elif r0 <= regime:
                retenu = max(retenu, p0 + (p1 - p0) * (regime - r0) / (r1 - r0))
        return retenu

    def pente_charge(self, charge_admise: float, urgence: bool) -> float:
        if charge_admise >= 1.0:
            return 0.0
        if urgence:
            return self.pente_charge_urgence
        for jusqua, pente in self.programme_charge:
            if charge_admise < jusqua:
                return pente
        return self.programme_charge[-1][1]


class MachinePasVariableDynamique(ModuleBase):
    """Lignes à pas variable entraînées chacune par un moteur semi-rapide à travers un réducteur (E-Flexer) : régime
    réel dynamique, combinateur et mode manœuvre, programmes de pas et de charge, urgence, drapeau et embrayage
    (voir l'en-tête du module)."""

    nom = "machine"
    a_des_discrets = True

    def __init__(self, p: ParametresPasVariableDynamique, lignes: tuple[LignePasVariable, ...]) -> None:
        self.p = p
        self.lignes = lignes
        self.noms_helices = tuple(ligne.nom for ligne in lignes)
        self.nombre = len(lignes)
        r = range(self.nombre)
        self.variables = (tuple(f"{PREFIXE_REGIME_REEL}{i}" for i in r) + tuple(f"{PREFIXE_CONSIGNE}{i}" for i in r)
                          + tuple(f"{PREFIXE_CHARGE}{i}" for i in r) + tuple(ligne.variable for ligne in lignes)
                          + tuple(f"{PREFIXE_CHARGE_ADMISE}{i}" for i in r) + (VARIABLE_HORLOGE,))
        self.commandes = (tuple(ligne.variable for ligne in lignes) + tuple(ligne.commande_drapeau for ligne in lignes)
                          + tuple(PREFIXE_MODE + ligne.nom for ligne in lignes))

    def mode(self, cmd: Commandes, nom: str) -> str:
        defaut = 1.0 if self.p.mode_defaut == MODE_MANOEUVRE else 0.0
        valeur = float(cmd.valeur(PREFIXE_MODE + nom, cmd.valeur(COMMANDE_MODE, defaut)))
        return MODE_MANOEUVRE if valeur >= SEUIL_MODE else MODE_COMBINE

    def _discrets(self, etat: EtatNavire, cmd: Commandes) -> dict:
        d = etat.discrets.get(CLE_DISCRETS)
        if d is None:
            d = {"lignes": [{"embrayage": DRAPEAU if en_drapeau(cmd, ligne) else EMBRAYE, "t0": INSTANT_LOINTAIN,
                             "urgence": False, "t_avant": INSTANT_LOINTAIN} for ligne in self.lignes]}
        return d

    def _ligne(self, i: int, ligne_d: dict, actionneurs: dict, cmd: Commandes) -> dict:
        """Grandeurs instantanées d'une ligne : mode, consignes, couple moteur."""
        p, ligne = self.p, self.lignes[i]
        mode = self.mode(cmd, ligne.nom)
        n = actionneurs[f"{PREFIXE_REGIME_REEL}{i}"]
        c = actionneurs[f"{PREFIXE_CONSIGNE}{i}"]
        embraye = ligne_d["embrayage"] == EMBRAYE
        regime_vise, pas_consigne = p.consignes(ordre_pas(cmd, ligne.nom), mode)
        if not embraye:
            pas_consigne = 0.0
        e = c - n
        u = p.K_p * e + actionneurs[f"{PREFIXE_CHARGE}{i}"] * p.couple_nominal
        Q_e = min(max(u, 0.0), p.couple_limite(n)) if embraye else 0.0
        return {"mode": mode, "regime_vise": regime_vise, "pas_consigne": pas_consigne, "e": e, "u": u, "Q_e": Q_e,
                "embraye": embraye}

    def efforts(self, etat: EtatNavire, env: EnvironnementLocal, cmd: Commandes, ctx: Contexte) -> Efforts:
        actionneurs = ctx["actionneurs"]
        d = self._discrets(etat, cmd)
        valeurs = [self._ligne(i, ligne_d, actionneurs, cmd) for i, ligne_d in enumerate(d["lignes"])]
        ctx["n_P"] = [actionneurs[f"{PREFIXE_REGIME_REEL}{i}"] for i in range(self.nombre)]
        ctx["drapeaux"] = [ligne_d["embrayage"] in (DRAPEAU, SORTIE_DRAPEAU) for ligne_d in d["lignes"]]
        ctx["pas"] = [actionneurs[ligne.variable] for ligne in self.lignes]
        ctx["pas_consigne"] = [v["pas_consigne"] for v in valeurs]
        # Puissance admise : régulation de charge (couple disponible), bornée en mode combiné par l'enveloppe du
        # programme de charge.
        puissance_max = []
        for i, v in enumerate(valeurs):
            n = max(actionneurs[f"{PREFIXE_REGIME_REEL}{i}"], 0.0)
            regulation = 2.0 * math.pi * n * self.p.couple_disponible(n, actionneurs[f"{PREFIXE_CONSIGNE}{i}"])
            if v["mode"] == MODE_COMBINE:
                programme = min(max(actionneurs[f"{PREFIXE_CHARGE_ADMISE}{i}"], 0.0), 1.0) * self.p.puissance_max
                regulation = min(programme, regulation)
            puissance_max.append(regulation)
        ctx["puissance_max"] = puissance_max
        ctx["machine"] = {"type": TYPE_PAS_VARIABLE_DYNAMIQUE, "lignes": [{
            "regime": ctx["n_P"][i], "regime_consigne": actionneurs[f"{PREFIXE_CONSIGNE}{i}"],
            "regime_vise": v["regime_vise"], "pas_consigne": v["pas_consigne"], "mode": v["mode"],
            "couple_moteur": v["Q_e"], "charge": v["Q_e"] / self.p.couple_nominal,
            "charge_admise": actionneurs[f"{PREFIXE_CHARGE_ADMISE}{i}"], "embrayage": ligne_d["embrayage"],
            "urgence": ligne_d["urgence"], "levier": ordre_pas(cmd, self.lignes[i].nom),
        } for i, (v, ligne_d) in enumerate(zip(valeurs, d["lignes"]))]}
        return EFFORTS_NULS

    def derivees(self, etat: EtatNavire, cmd: Commandes, ctx: Contexte) -> np.ndarray:
        p = self.p
        actionneurs = ctx["actionneurs"]
        d = self._discrets(etat, cmd)
        helices = ctx["helices"]
        horloge = actionneurs[VARIABLE_HORLOGE]
        dn, dc, dx, dpas, dL = [], [], [], [], []
        horloge_en_marche = False
        for i, (ligne, ligne_d) in enumerate(zip(self.lignes, d["lignes"])):
            v = self._ligne(i, ligne_d, actionneurs, cmd)
            n = actionneurs[f"{PREFIXE_REGIME_REEL}{i}"]
            c = actionneurs[f"{PREFIXE_CONSIGNE}{i}"]
            x = actionneurs[f"{PREFIXE_CHARGE}{i}"]
            pas = actionneurs[ligne.variable]
            h = helices[i]
            urgence = ligne_d["urgence"]
            # Load control (mode combiné, hors urgence) : le levier est retenu tant que l'enveloppe du programme de
            # charge borne la puissance plus que la régulation de charge : le pas visé ne dépasse pas le pas du
            # combinateur au régime de consigne, et la consigne de régime attend que le pas y soit (pas d'abord, puis
            # régime et pas ensemble sur le combinateur) ; le pas ne recule donc pas quand le régime monte.
            retenu = 1.0
            if v["mode"] == MODE_COMBINE and not urgence:
                retenu = p.pas_combinateur_retenu(c / p.n_nominal + MARGE_RETENUE_REGIME)
                n_pos = max(n, 0.0)
                programme = min(max(actionneurs[f"{PREFIXE_CHARGE_ADMISE}{i}"], 0.0), 1.0) * p.puissance_max
                # capacité de la régulation sans le terme de retard du régulateur (sinon la montée de la consigne,
                # en creusant le retard, lâcherait elle-même la retenue) ; lâchée sur BANDE_RETENUE_PUISSANCE
                capacite = 2.0 * math.pi * n_pos * p.couple_disponible(n_pos, n_pos)
                lache = min(max((programme - capacite) / (BANDE_RETENUE_PUISSANCE * p.puissance_max), 0.0), 1.0)
            # Régime : consigne à pente bornée, régulateur PI, arbre.
            if v["embraye"]:
                dc_i = min(max((v["regime_vise"] - c) / TAU_SUIVI_CONSIGNE, -p.pente_consigne), p.pente_consigne)
                if retenu < 1.0 and dc_i > 0.0:
                    cible = min(retenu, v["pas_consigne"])
                    suit = min(max((pas - cible + BANDE_RETENUE_PAS) / BANDE_RETENUE_PAS, 0.0), 1.0)
                    dc_i *= suit + (1.0 - suit) * lache
                dc.append(dc_i)
            else:   # ligne débrayée : la consigne suit l'arbre, qui reprend son régime à la pente de consigne
                dc.append((n - c) / TAU_SUIVI_CONSIGNE)
            if v["embraye"]:
                dx.append((p.K_i * v["e"] + (v["Q_e"] - v["u"]) / TAU_ANTI_EMBALLEMENT) / p.couple_nominal)
                dn.append((v["Q_e"] - h["Q"] - p.frottement_arbre(n)) / (2.0 * math.pi * p.inertie))
            else:
                dx.append(-x / TAU_ANTI_EMBALLEMENT)
                dn.append(-n / p.tau_arbre_debraye)
                horloge_en_marche |= ligne_d["embrayage"] in (MISE_EN_DRAPEAU, SORTIE_DRAPEAU)
            # Pas : consigne du levier bornée par le limiteur de charge ; programmes de pas en mode combiné seulement.
            consigne = min(max(v["pas_consigne"], h.get("pas_limite_arriere", ligne.pas_arriere)),
                           h.get("pas_limite", 1.0), retenu)
            hydraulique = ligne.vitesse_pas
            if urgence or v["mode"] == MODE_MANOEUVRE:
                montee = descente = hydraulique
            else:
                decharge = min(hydraulique, 1.0 / p.duree_decharge)
                if pas >= 0.0:
                    montee, descente = min(hydraulique, p.vitesse_programme_pas(pas)), decharge
                else:
                    montee, descente = decharge, hydraulique          # en arrière : « montée » = retour vers 0
            dpas.append(min(max((consigne - pas) / ligne.tau, -descente), montee))
            # Programme de charge (mode combiné) : enveloppe de la puissance admise (fraction de puissance_max). En mode
            # manœuvre, l'enveloppe suit la charge réelle + marge, sans borner la puissance.
            L_a = actionneurs[f"{PREFIXE_CHARGE_ADMISE}{i}"]
            charge = abs(h.get("puissance", 0.0)) / p.puissance_max
            if v["mode"] == MODE_MANOEUVRE:
                dL.append((min(charge + p.marge_charge, 1.0) - L_a) / TAU_SUIVI_ENVELOPPE)
            else:
                # Le programme ne tourne que sur une demande du levier (pas ou régime au-delà du réel, poids `demande`
                # linéaire sur BANDE_RETENUE_PAS) ; sans demande, l'enveloppe revient à la charge réelle, d'où part
                # l'ordre suivant (sans quoi elle se posait à charge + marge + pente·tau_charge, 0,18 au Stop).
                ecart = max(abs(v["pas_consigne"]) - abs(pas), (v["regime_vise"] - c) / p.n_nominal)
                demande = 1.0 if urgence else min(max(ecart / BANDE_RETENUE_PAS, 0.0), 1.0)
                programme = p.pente_charge(L_a, urgence) - max(L_a - charge - p.marge_charge, 0.0) / p.tau_charge
                dL.append(demande * programme + (1.0 - demande) * (charge - L_a) / p.tau_charge)
            # Fenêtre de reconnaissance de l'urgence : l'horloge tourne après le dernier levier ≥ seuil.
            horloge_en_marche |= (ordre_pas(cmd, ligne.nom) < p.seuil_urgence
                                  and horloge - ligne_d.get("t_avant", INSTANT_LOINTAIN) < FENETRE_URGENCE_S)
        return np.array(dn + dc + dx + dpas + dL + [1.0 if horloge_en_marche else 0.0])

    def maj_discrete(self, etat: EtatNavire, cmd: Commandes, ctx: Contexte) -> dict:
        p = self.p
        actionneurs = ctx["actionneurs"]
        ancien = self._discrets(etat, cmd)
        horloge = actionneurs[VARIABLE_HORLOGE]
        lignes = []
        for ligne, ancienne in zip(self.lignes, ancien["lignes"]):
            d = dict(ancienne)
            levier = ordre_pas(cmd, ligne.nom)
            if levier >= p.seuil_urgence:
                d["t_avant"] = horloge
            if levier <= -p.seuil_urgence and horloge - d.get("t_avant", INSTANT_LOINTAIN) < FENETRE_URGENCE_S:
                d["urgence"] = True          # grand déplacement du levier de l'avant vers l'arrière (W46F)
            elif levier >= 0.0:
                d["urgence"] = False
            drapeau = en_drapeau(cmd, ligne)
            phase = d["embrayage"]
            ecoule = horloge - d["t0"]
            if phase == EMBRAYE and drapeau:
                d.update(embrayage=MISE_EN_DRAPEAU, t0=horloge)
            elif phase == MISE_EN_DRAPEAU:
                if not drapeau:
                    d["embrayage"] = EMBRAYE
                elif ecoule >= p.duree_drapeau:
                    d["embrayage"] = DRAPEAU
            elif phase == DRAPEAU and not drapeau:
                d.update(embrayage=SORTIE_DRAPEAU, t0=horloge)
            elif phase == SORTIE_DRAPEAU:
                if drapeau:
                    d["embrayage"] = DRAPEAU
                elif ecoule >= p.duree_drapeau:
                    d["embrayage"] = EMBRAYE
            lignes.append(d)
        return {CLE_DISCRETS: {"lignes": lignes}}

    def etablir(self, cmd: Commandes) -> tuple[dict[str, float], dict]:
        """(actionneurs, discrets) : lignes embrayées (ou en drapeau selon l'ordre), régime et pas aux consignes du
        levier et du mode, enveloppe de charge pleine ; régulateur à 0 (`etablir_actionneurs` le converge)."""
        valeurs: dict[str, float] = {VARIABLE_HORLOGE: 0.0}
        lignes = []
        for i, ligne in enumerate(self.lignes):
            drapeau = en_drapeau(cmd, ligne)
            n, pas = self.p.consignes(ordre_pas(cmd, ligne.nom), self.mode(cmd, ligne.nom))
            if drapeau:
                n = pas = 0.0
            valeurs.update({f"{PREFIXE_REGIME_REEL}{i}": n, f"{PREFIXE_CONSIGNE}{i}": n, f"{PREFIXE_CHARGE}{i}": 0.0,
                            ligne.variable: pas, f"{PREFIXE_CHARGE_ADMISE}{i}": 1.0})
            avant = ordre_pas(cmd, ligne.nom) >= self.p.seuil_urgence     # levier tenu en avant à l'instant 0
            lignes.append({"embrayage": DRAPEAU if drapeau else EMBRAYE, "t0": INSTANT_LOINTAIN, "urgence": False,
                           "t_avant": 0.0 if avant else INSTANT_LOINTAIN})
        return valeurs, {CLE_DISCRETS: {"lignes": lignes}}


# --- Choix de la machine du jeu -----------------------------------------------------------------------------------
def avec_machine_dynamique(donnees: dict) -> dict:
    """Copie des données du navire où [machine] est remplacée par [machine.dynamique] s'il y en a une.

    [machine] garde, pour les essais publiés (banc J1, validation) et tous les outils, la machine à régime imposé de la
    0.6.0 ; le jeu (serveur, scénarios) appelle cette fonction avant `modele_depuis_navire` pour avoir la machine
    réelle (J4). Sans [machine.dynamique], les données sont rendues inchangées (copie)."""
    copie = copy.deepcopy(donnees)
    machine = copie.get("machine")
    if machine is not None and "dynamique" in machine:
        copie["machine"] = machine["dynamique"]
    return copie


def etablir_machine(modele, etat: EtatNavire, cmd: Commandes) -> EtatNavire:
    """Copie de `etat` où les actionneurs et les états discrets de la machine dynamique sont ceux d'une machine en
    service sous les ordres `cmd` (méthode `etablir` du module). À appeler avant `etablir_actionneurs` au départ d'un
    exercice (sinon : moteur arrêté, bouteilles vides). Sans machine dynamique : copie inchangée."""
    copie = etat.copie()
    for module in modele.modules:
        if module.nom == "machine" and hasattr(module, "etablir"):
            valeurs, discrets = module.etablir(cmd)
            for nom, valeur in valeurs.items():
                copie.actionneurs[modele.variables.index(nom)] = valeur
            copie.discrets.update(copy.deepcopy(discrets))
    return copie


def creer(donnees: dict):
    """Module machine du navire, ou None si navire.toml n'a pas de section [machine]."""
    machine = donnees.get("machine")
    if machine is None:
        return None
    type_machine = machine.get("type")
    helices = donnees.get("helices", [])
    if type_machine in TYPES_DYNAMIQUES:
        return _creer_dynamique(type_machine, machine, helices)
    if type_machine not in TYPES_PRIS_EN_CHARGE:
        raise ValueError(f"[machine] type « {type_machine} » non pris en charge (attendu : "
                         f"{TYPES_PRIS_EN_CHARGE + TYPES_DYNAMIQUES})")
    if type_machine == TYPE_PAS_VARIABLE:
        if not helices or any(h.get("type") != "CPP" for h in helices):
            raise ValueError(f"[machine] type « {TYPE_PAS_VARIABLE} » : toutes les [[helices]] doivent être de type "
                             "« CPP »")
        if "puissance_max_kW" not in machine:
            raise ValueError(f"[machine] type « {TYPE_PAS_VARIABLE} » : puissance_max_kW manquante")
        puissance_max = float(machine["puissance_max_kW"]) * 1000.0
        if not (puissance_max > 0.0 and math.isfinite(puissance_max)):
            raise ValueError(f"[machine] puissance_max_kW = {machine['puissance_max_kW']} : nombre > 0 attendu")
        return MachinePasVariable(tuple(LignePasVariable.depuis_toml(h, puissance_max) for h in helices))
    if any(h.get("type") == "CPP" for h in helices):
        raise ValueError(f"[machine] type « {TYPE_REGIME_CONSTANT} » avec des hélices à pas variable : "
                         f"« {TYPE_PAS_VARIABLE} » attendu")
    noms = tuple(h["nom"] for h in helices if "nom" in h)
    if noms and len(noms) != len(helices):
        raise ValueError("[[helices]] : toutes les hélices sont nommées, ou aucune")
    return MachineRegimeConstant(len(helices), noms)


def _creer_dynamique(type_machine: str, machine: dict, helices: list[dict]):
    """Machine dynamique (J4) d'après [machine.dynamique] mise à la place de [machine] (`avec_machine_dynamique`)."""
    if not helices:
        raise ValueError("[machine] sans [[helices]] : aucune ligne d'arbres à entraîner")
    cpp = [h.get("type") == "CPP" for h in helices]
    noms = tuple(h.get("nom") for h in helices)
    if len(helices) > 1 and any(nom is None for nom in noms):
        raise ValueError("[[helices]] : toutes les hélices sont nommées dès qu'il y en a plus d'une")
    if type_machine == TYPE_PAS_VARIABLE_DYNAMIQUE:
        if not all(cpp):
            raise ValueError(f"[machine] type « {type_machine} » : toutes les [[helices]] doivent être de type « CPP »")
        p = ParametresPasVariableDynamique.depuis_toml(machine)
        return MachinePasVariableDynamique(p, tuple(LignePasVariable.depuis_toml(h, p.puissance_max) for h in helices))
    if any(cpp):
        raise ValueError(f"[machine] type « {type_machine} » : hélices à pas fixe attendues")
    if type_machine == TYPE_DEUX_TEMPS:
        return MachineDeuxTemps(ParametresDeuxTemps.depuis_toml(machine), noms)
    return MachineLoiInversion(ParametresLoiInversion.depuis_toml(machine), noms)

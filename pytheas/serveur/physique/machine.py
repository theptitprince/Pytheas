# ETDEL © 2026 — module machine : régime de chaque ligne d'arbres ; pas variable, drapeau et limiteur de charge (CPP)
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

Pas variable (`type = "regime_constant_pas_variable"`, 0.6.0, contrat de l'étape « ferry E-Flexer » § 2.1) — classe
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
"""

from __future__ import annotations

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
# constante sur 95 % de la course. Avec la vitesse de pas du ferry (0,10 P/D par seconde, P_D_max ≈ 1), τ ≈ 0,5 s,
# au-dessus des 0,2 s qu'exige le prédicteur de manœuvre (pas de 0,5 s, `predicteur.verifier_stabilite`).
ZONE_LINEAIRE_PAS = 0.05
# Dichotomie du limiteur de charge : 52 itérations ramènent l'intervalle sous 2⁻⁵² de la course de pas.
ITERATIONS_LIMITEUR = 52


def ordre_pas(cmd: Commandes, nom: str) -> float:
    """Pas ordonné de la ligne <nom> (fraction de P_D_max, non borné) : « pas_<nom> », à défaut « pas », sinon 0."""
    return float(cmd.valeur(PREFIXE_PAS + nom, cmd.valeur(COMMANDE_PAS)))


def pas_limite_charge(K_Q_de_pas: Callable[[float], float], K_Q_max: float, haut: float) -> float:
    """Plus grand pas p de [0, haut] tel que K_Q(p) ≤ K_Q_max, K_Q étant croissant en p (limiteur de charge).

    `haut` si ce pas ne surcharge pas la machine (cas courant : aucune recherche) ; 0 si même le pas nul la
    surcharge ; sinon la racine de K_Q(p) = K_Q_max, par dichotomie (ITERATIONS_LIMITEUR itérations, nombre fixe :
    même suite d'opérations à chaque appel, résultat déterministe). Le bas de l'intervalle final est rendu : la
    puissance n'excède jamais le maximum.
    """
    if K_Q_de_pas(haut) <= K_Q_max:
        return haut
    if K_Q_de_pas(0.0) > K_Q_max:
        return 0.0
    bas = 0.0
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
                   puissance_max=puissance_max)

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
            consigne = min(max(ordre_pas(cmd, ligne.nom), 0.0), 1.0)
            if helices is not None:
                consigne = min(consigne, helices[i]["pas_limite"])
            derivees.append(vitesse_pas(ligne, consigne, actionneurs[ligne.variable]))
        return np.array(derivees)


def creer(donnees: dict) -> MachineRegimeConstant | MachinePasVariable | None:
    """Module machine du navire, ou None si navire.toml n'a pas de section [machine]."""
    machine = donnees.get("machine")
    if machine is None:
        return None
    type_machine = machine.get("type")
    if type_machine not in TYPES_PRIS_EN_CHARGE:
        raise ValueError(f"[machine] type « {type_machine} » non pris en charge (attendu : {TYPES_PRIS_EN_CHARGE})")
    helices = donnees.get("helices", [])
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

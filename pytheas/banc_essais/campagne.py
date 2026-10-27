# ETDEL © 2026 — banc d'essais : campagne J1 d'un navire (essais, grandeurs, conformité)
"""Enchaîne les essais du jalon J1 sur un navire de la bibliothèque et rassemble les résultats.

Essais : point d'autopropulsion ; giration ±35° ; zig-zag ±10/10 et ±20/20 ; giration initiale (barre 10°,
lue sur la première branche du zig-zag 10/10, identique à l'essai séparé jusqu'au 2e ordre de barre) ; coût d'un
pas. Les grandeurs sont comparées aux valeurs calculées publiées (annexe A) et, pour un navire de 100 m et plus,
aux critères OMI. Aucun écart n'est « corrigé » : il est consigné.

Navire à deux lignes d'arbres nommées et à propulseur latéral (étape bi-hélice, 0.5.0) : régime ordonné par ligne
d'arbres (`manoeuvres.ordres_regime`) ; essais « lignes » (une seule ligne en avant, moment des hélices N_P) et
« propulseur » (propulseur latéral à l'arrêt et en route), module `bihelice`. Conditions d'essai publiées
(`references.CONDITIONS_ESSAI`) imposées à la place de [essais] du navire.toml quand elles existent ; variantes
d'un calcul publié (`references.VARIANTES`, ex. Cal.(1) et Cal.(2) d'Okuda et al. 2021) forcées par une clé de
réglage du modèle, jamais par un coefficient.

Modèle comparé : les valeurs calculées publiées (Yasukawa & Yoshimura 2015) sont celles du MMG sans effort
aérodynamique. Les essais tournent donc sur le modèle du navire sans les modules MODULES_HORS_REFERENCE (§ 4.5 : tout
module peut être désactivé) : la résistance de l'air du navire en route (module vent, J1b) en changerait le point
d'autopropulsion (+0,95 % sur le régime du KVLCC2) et les girations (A′_D et D′_T de −0,4 % sur tribord). Le coût d'un
pas est mesuré sur le modèle complet, celui de l'exercice. Le module propulseurs_lateraux est écarté de même
(aucun propulseur dans le modèle d'Okuda et al. 2021 ; à ordre nul il ne doit rien donner) ; les essais du
propulseur se font sur le modèle complet.
"""

from __future__ import annotations

import copy
import dataclasses
import math
from dataclasses import dataclass, field

from pytheas.banc_essais import bihelice, grandeurs, references
from pytheas.banc_essais.manoeuvres import (
    CoutPas, Enregistrement, PointAutopropulsion, a_des_modules, environnement_essai, mesurer_cout_pas,
    noms_helices, noms_propulseurs, point_autopropulsion, transposer_etat,
    simuler_giration, simuler_zigzag, vitesse_essai,
)
from pytheas.commun.bibliotheque import lire_navire
from pytheas.serveur.monde import PAS_NOMINAL
from pytheas.serveur.navire import modele_depuis_navire

ESSAIS = ("autopropulsion", "giration", "zigzag", "lignes", "propulseur", "cout")
BARRE_GIRATION = math.radians(35.0)
MODULES_REQUIS = ("coque", "helices", "safrans")
# Absents du modèle des valeurs calculées publiées (voir l'en-tête).
MODULES_HORS_REFERENCE = ("vent", "propulseurs_lateraux")


class ModelesAbsents(RuntimeError):
    """Le navire n'a pas (encore) les modules physiques nécessaires aux essais."""


@dataclass
class Ligne:
    """Une ligne du tableau de conformité."""

    grandeur: str
    sens: int                                   # +1 : barre à tribord d'abord ; −1 : à bâbord
    valeur: float | None                        # Lpp ou degrés
    cible: references.Verdict | None = None     # valeurs calculées publiées (annexe A)
    critere_omi: float | None = None
    conforme_omi: bool | None = None
    essai_libre: float | None = None            # information seulement


@dataclass
class Campagne:
    navire: str
    Lpp: float
    U0: float
    dt: float
    masse_volumique: float = 1025.0
    desactives: tuple[str, ...] = ()            # modules du navire écartés du modèle comparé
    point: PointAutopropulsion | None = None
    girations: dict[int, Enregistrement] = field(default_factory=dict)
    indices: dict[int, grandeurs.IndicesGiration] = field(default_factory=dict)
    zigzags: dict[tuple[int, int], Enregistrement] = field(default_factory=dict)      # (δ en degrés, sens)
    depassements: dict[tuple[int, int], grandeurs.DepassementsZigzag] = field(default_factory=dict)
    initiales: dict[int, grandeurs.GirationInitiale] = field(default_factory=dict)
    cout: CoutPas | None = None
    lignes: list[Ligne] = field(default_factory=list)
    # Étape bi-hélice (0.5.0)
    variante: str | None = None                 # clé de references.VARIANTES[navire]
    libelle_variante: str = ""
    conditions: str = ""                        # source des conditions d'essai publiées, s'il y en a
    helices: tuple[str, ...] = ()               # lignes d'arbres nommées
    regime_publie: float | None = None          # tr/s, régime publié au point d'essai
    regime_recalcule: float | None = None       # tr/s, point d'autopropulsion recalculé sur les valeurs publiées
    lignes_seules: dict[str, bihelice.LigneSeule] = field(default_factory=dict)   # par ligne stoppée
    controles_NP: list[bihelice.ControleNP] = field(default_factory=list)
    propulseurs: list[bihelice.EssaiPropulseur] = field(default_factory=list)

    @property
    def cle(self) -> str:
        """Clé des valeurs cibles : le navire, ou « navire/variante »."""
        return self.navire if self.variante is None else f"{self.navire}/{self.variante}"

    @property
    def L_sur_V(self) -> float:
        return self.Lpp / self.U0

    @property
    def omi_applicable(self) -> bool:
        return self.Lpp >= references.LONGUEUR_MIN_OMI


def verifier_modules(modele) -> None:
    noms = {module.nom for module in modele.modules}
    if not a_des_modules(modele):
        raise ModelesAbsents("le modèle n'a aucun module physique (fichiers de pytheas/serveur/physique/ absents)")
    manquants = [nom for nom in MODULES_REQUIS if nom not in noms]
    if manquants:
        raise ModelesAbsents(f"modules physiques absents : {manquants}")


def appliquer_surcharges(donnees: dict, surcharges) -> dict:
    """Copie de `donnees` où chaque clé de `surcharges` ((clé, valeur), …) reçoit sa valeur.

    La clé est cherchée dans toutes les tables du navire.toml (tables et listes de tables) ; elle doit y être
    présente exactement une fois, sinon ValueError : le banc ne crée ni ne devine aucun réglage.
    """
    donnees = copy.deepcopy(donnees)
    for cle, valeur in surcharges:
        trouvees: list[dict] = []

        def chercher(objet) -> None:
            if isinstance(objet, dict):
                if cle in objet:
                    trouvees.append(objet)
                for sous in objet.values():
                    chercher(sous)
            elif isinstance(objet, list):
                for sous in objet:
                    chercher(sous)

        chercher(donnees)
        if len(trouvees) != 1:
            raise ValueError(f"clé « {cle} » trouvée {len(trouvees)} fois dans le navire (une attendue)")
        trouvees[0][cle] = valeur
    return donnees


def executer(navire: str, essais=ESSAIS, dt: float = PAS_NOMINAL, cap_giration: float = 2.0 * math.pi,
             journal=print, variante: str | None = None, donnees: dict | None = None) -> Campagne:
    """Campagne J1 sur `navire` (nom dans la bibliothèque). Lève ModelesAbsents si la physique manque.

    `variante` : clé de references.VARIANTES[navire] (réglage du modèle forcé, essais restreints à ceux de la
    variante). `donnees` : données du navire déjà lues (ex. copie de travail d'un navire.toml), à la place de
    celles de la bibliothèque ; `navire` reste le nom qui donne les références et les conditions d'essai.
    """
    donnees = lire_navire(navire) if donnees is None else copy.deepcopy(donnees)
    libelle = ""
    if variante is not None:
        v = references.VARIANTES[navire][variante]
        donnees = appliquer_surcharges(donnees, v.surcharges)
        essais = tuple(e for e in essais if e in v.essais)
        libelle = v.libelle
    complet = modele_depuis_navire(donnees)
    modele = modele_depuis_navire(donnees, desactives=MODULES_HORS_REFERENCE)
    verifier_modules(modele)
    conditions = references.CONDITIONS_ESSAI.get(navire)
    Lpp = donnees["dimensions"]["Lpp"]
    U0 = vitesse_essai(donnees) if conditions is None else conditions.U0
    env = environnement_essai(donnees)
    desactives = tuple(nom for nom in MODULES_HORS_REFERENCE
                       if nom in {module.nom for module in complet.modules})
    c = Campagne(navire, Lpp, U0, dt, env.masse_volumique_eau, desactives)
    c.variante, c.libelle_variante = variante, libelle
    c.conditions = "" if conditions is None else conditions.source
    c.helices = noms_helices(donnees)
    c.regime_publie = references.REGIME_PUBLIE.get(navire)
    if navire == "ferry_hiroshima_maquette":
        f = references.DONNEES_FERRY[navire]
        c.regime_recalcule = references.regime_equilibre_publie(U0, f.Lpp, f.d, f.D_P)

    journal(f"[{c.cle}] point d'autopropulsion à U₀ = {U0:.4f} m/s…")
    D_P = donnees.get("helices", [{}])[0].get("D_P", 1.0)
    c.point = point_autopropulsion(modele, U0, regime_depart=U0 / D_P, env=env, dt=dt, helices=c.helices)
    journal(f"[{c.cle}]   n = {c.point.regime:.6f} tr/s (u̇ résiduel {c.point.u_point:.2e} m/s²)")

    if "giration" in essais:
        for sens in (+1, -1):
            journal(f"[{navire}] giration δ = {sens * 35:+d}°…")
            rec = simuler_giration(modele, c.point, U0, Lpp, sens * BARRE_GIRATION, dt, cap_giration, env=env)
            c.girations[sens] = rec
            c.indices[sens] = grandeurs.indices_giration(rec.t, rec.n, rec.e, rec.psi)
    if "zigzag" in essais:
        for barre_deg in (10, 20):
            for sens in (+1, -1):
                journal(f"[{navire}] zig-zag {sens * barre_deg:+d}/{sens * barre_deg:+d}…")
                angle = math.radians(barre_deg)
                rec = simuler_zigzag(modele, c.point, U0, Lpp, angle, angle, sens, dt, env=env)
                c.zigzags[(barre_deg, sens)] = rec
                c.depassements[(barre_deg, sens)] = grandeurs.depassements_zigzag(rec.t, rec.psi, angle, sens)
                if barre_deg == 10:
                    c.initiales[sens] = grandeurs.giration_initiale(rec.t, rec.n, rec.e, rec.psi, angle)
    if "lignes" in essais and set(c.helices) == {"babord", "tribord"}:
        for stoppee in ("tribord", "babord"):
            journal(f"[{c.cle}] ligne {stoppee} stoppée, l'autre en avant…")
            c.lignes_seules[stoppee] = bihelice.essai_ligne_seule(modele, c.point, U0, Lpp, stoppee, dt, env)
        if navire in references.DONNEES_FERRY:
            n = c.point.regime
            for regimes in ({"babord": n, "tribord": 0.5 * n}, {"babord": 0.5 * n, "tribord": n}):
                c.controles_NP.append(bihelice.controle_N_P(modele, c.point, U0, regimes,
                                                            references.DONNEES_FERRY[navire], env))
    if "propulseur" in essais and navire in references.DONNEES_FERRY:
        for indice, nom in enumerate(noms_propulseurs(donnees)):
            journal(f"[{c.cle}] propulseur {nom} : à l'arrêt et en route…")
            c.propulseurs.append(bihelice.essai_propulseur(
                complet, c.helices, nom, indice, references.DONNEES_FERRY[navire], Lpp, env, dt,
                regime_par_vitesse=c.point.regime / U0))
    if "cout" in essais:
        journal(f"[{navire}] coût d'un pas…")
        point_complet = dataclasses.replace(c.point, etat=transposer_etat(c.point.etat, modele, complet))
        c.cout = mesurer_cout_pas(complet, point_complet, dt=dt, env=env)
    c.lignes = tableau_conformite(c)
    return c


def tableau_conformite(c: Campagne) -> list[Ligne]:
    """Lignes du tableau : valeur, cible publiée (s'il y en a), critère OMI (navire ≥ 100 m)."""
    cibles = references.VALEURS_CIBLES.get(c.cle, {})
    libres = references.ESSAIS_LIBRES.get(c.navire, {})
    lignes: list[Ligne] = []

    def ajouter(grandeur: str, sens: int, valeur: float | None) -> None:
        ligne = Ligne(grandeur, sens, valeur, essai_libre=libres.get((grandeur, sens)))
        if (grandeur, sens) in cibles:
            ligne.cible = references.comparer_a_la_cible(grandeur, valeur, cibles[(grandeur, sens)])
        if c.omi_applicable:
            ligne.critere_omi = references.critere_omi(grandeur, c.L_sur_V)
            ligne.conforme_omi = references.conforme_omi(grandeur, valeur, c.L_sur_V)
        lignes.append(ligne)

    def en_lpp(x: float | None) -> float | None:
        return None if x is None else x / c.Lpp

    def en_deg(x: float | None) -> float | None:
        return None if x is None else math.degrees(x)

    for sens, ind in c.indices.items():
        ajouter("avance", sens, en_lpp(ind.avance))
        ajouter("diametre_tactique", sens, en_lpp(ind.diametre_tactique))
    for sens, gi in c.initiales.items():
        ajouter("giration_initiale", sens, en_lpp(gi.distance))
    for (barre_deg, sens), dep in c.depassements.items():
        if barre_deg == 10:
            ajouter("zz10_1", sens, en_deg(dep.depassement_1))
            ajouter("zz10_2", sens, en_deg(dep.depassement_2))
        else:
            ajouter("zz20_1", sens, en_deg(dep.depassement_1))
    return lignes


def tout_conforme(c: Campagne) -> bool:
    """Vrai si toutes les comparaisons faites sont conformes (une grandeur non obtenue est non conforme)."""
    for ligne in c.lignes:
        if ligne.cible is not None and ligne.cible.conforme is not True:
            return False
        if ligne.critere_omi is not None and ligne.conforme_omi is not True:
            return False
    return True

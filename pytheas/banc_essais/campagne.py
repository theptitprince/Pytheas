# ETDEL © 2026 — banc d'essais : campagne J1 d'un navire (essais, grandeurs, conformité)
"""Enchaîne les essais du jalon J1 sur un navire de la bibliothèque et rassemble les résultats.

Essais : point d'autopropulsion ; giration ±35° ; zig-zag ±10/10 et ±20/20 ; giration initiale (barre 10°,
lue sur la première branche du zig-zag 10/10, identique à l'essai séparé jusqu'au 2e ordre de barre) ; coût d'un
pas. Les grandeurs sont comparées aux valeurs calculées publiées (annexe A) et, pour un navire de 100 m et plus,
aux critères OMI. Aucun écart n'est « corrigé » : il est consigné.

Modèle comparé : les valeurs calculées publiées (Yasukawa & Yoshimura 2015) sont celles du MMG sans effort
aérodynamique. Les essais tournent donc sur le modèle du navire sans les modules MODULES_HORS_REFERENCE (§ 4.5 : tout
module peut être désactivé) : la résistance de l'air du navire en route (module vent, J1b) en changerait le point
d'autopropulsion (+0,95 % sur le régime du KVLCC2) et les girations (A′_D et D′_T de −0,4 % sur tribord). Le coût d'un
pas est mesuré sur le modèle complet, celui de l'exercice.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from pytheas.banc_essais import grandeurs, references
from pytheas.banc_essais.manoeuvres import (
    CoutPas, Enregistrement, PointAutopropulsion, a_des_modules, environnement_essai, mesurer_cout_pas,
    point_autopropulsion,
    simuler_giration, simuler_zigzag, vitesse_essai,
)
from pytheas.commun.bibliotheque import lire_navire
from pytheas.serveur.monde import PAS_NOMINAL
from pytheas.serveur.navire import modele_depuis_navire

ESSAIS = ("autopropulsion", "giration", "zigzag", "cout")
BARRE_GIRATION = math.radians(35.0)
MODULES_REQUIS = ("coque", "helices", "safrans")
MODULES_HORS_REFERENCE = ("vent",)      # absents du modèle des valeurs calculées publiées (voir l'en-tête)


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


def executer(navire: str, essais=ESSAIS, dt: float = PAS_NOMINAL, cap_giration: float = 2.0 * math.pi,
             journal=print) -> Campagne:
    """Campagne J1 sur `navire` (nom dans la bibliothèque). Lève ModelesAbsents si la physique manque."""
    donnees = lire_navire(navire)
    complet = modele_depuis_navire(donnees)
    modele = modele_depuis_navire(donnees, desactives=MODULES_HORS_REFERENCE)
    verifier_modules(modele)
    Lpp, U0 = donnees["dimensions"]["Lpp"], vitesse_essai(donnees)
    env = environnement_essai(donnees)
    desactives = tuple(nom for nom in MODULES_HORS_REFERENCE
                       if nom in {module.nom for module in complet.modules})
    c = Campagne(navire, Lpp, U0, dt, env.masse_volumique_eau, desactives)

    journal(f"[{navire}] point d'autopropulsion à U₀ = {U0:.4f} m/s…")
    D_P = donnees.get("helices", [{}])[0].get("D_P", 1.0)
    c.point = point_autopropulsion(modele, U0, regime_depart=U0 / D_P, env=env, dt=dt)
    journal(f"[{navire}]   n = {c.point.regime:.6f} tr/s (u̇ résiduel {c.point.u_point:.2e} m/s²)")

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
    if "cout" in essais:
        journal(f"[{navire}] coût d'un pas…")
        c.cout = mesurer_cout_pas(complet, c.point, dt=dt, env=env)
    c.lignes = tableau_conformite(c)
    return c


def tableau_conformite(c: Campagne) -> list[Ligne]:
    """Lignes du tableau : valeur, cible publiée (s'il y en a), critère OMI (navire ≥ 100 m)."""
    cibles = references.VALEURS_CIBLES.get(c.navire, {})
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

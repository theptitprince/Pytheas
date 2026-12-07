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

from pytheas.banc_essais import bihelice, grandeurs, pas_variable, propulseurs, references
from pytheas.banc_essais.arriere import regime_impose
from pytheas.banc_essais.manoeuvres import (
    NOEUD, CoutPas, Enregistrement, PointAutopropulsion, a_des_modules, a_pas_variable, environnement_essai,
    mesurer_cout_pas, noms_helices, noms_propulseurs, noms_safrans, point_autopropulsion, point_autopropulsion_pas,
    transposer_etat, simuler_giration, simuler_zigzag, vitesse_essai,
)
from pytheas.commun.bibliotheque import lire_navire
from pytheas.serveur.monde import PAS_NOMINAL
from pytheas.serveur.navire import modele_depuis_navire

ESSAIS = ("autopropulsion", "giration", "zigzag", "lignes", "propulseur", "vitesse", "evitage", "cout")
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
    # Étape « ferry classe E-Flexer » (0.6.0) : pas variable, safrans nommés, plusieurs propulseurs latéraux
    safrans: tuple[str, ...] = ()               # safrans nommés (vide : ordre « barre »)
    pas_variable: bool = False                  # hélices à pas variable (point d'autopropulsion sur le pas)
    barre_giration: float = math.radians(35.0)  # rad, barre de la giration (barre maximale d'un navire à pas variable)
    vitesse: pas_variable.EssaisVitesse | None = None          # E1 et E2
    propulseurs_repos: propulseurs.EffortsPropulseurs | None = None   # tous les propulseurs à +1, navire stoppé
    reduction_propulseurs: list[propulseurs.EffortsPropulseurs] = field(default_factory=list)   # E8
    evitage: propulseurs.Evitage | None = None  # E7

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
             journal=print, variante: str | None = None, donnees: dict | None = None,
             regime_constant: bool = True) -> Campagne:
    """Campagne J1 sur `navire` (nom dans la bibliothèque). Lève ModelesAbsents si la physique manque.

    `variante` : clé de references.VARIANTES[navire] (réglage du modèle forcé, essais restreints à ceux de la
    variante). `donnees` : données du navire déjà lues (ex. copie de travail d'un navire.toml), à la place de
    celles de la bibliothèque ; `navire` reste le nom qui donne les références et les conditions d'essai.
    `regime_constant` (J4) : navire à pas fixe essayé à régime imposé ([machine] type = "regime_constant",
    `arriere.regime_impose`), condition des valeurs calculées publiées (régime d'hélice constant pendant la manœuvre)
    et du banc J1, gardée quand la machine du navire devient dynamique (note J4 § 4.1) ; sans effet à pas variable.
    """
    donnees = lire_navire(navire) if donnees is None else copy.deepcopy(donnees)
    if regime_constant:
        donnees = regime_impose(donnees)
    libelle = ""
    if variante is not None:
        v = references.VARIANTES[navire][variante]
        donnees = appliquer_surcharges(donnees, v.surcharges)
        essais = tuple(e for e in essais if e in v.essais)
        libelle = v.libelle
    complet = modele_depuis_navire(donnees)
    hors_reference = () if navire in references.MODELE_COMPLET else MODULES_HORS_REFERENCE
    modele = modele_depuis_navire(donnees, desactives=hors_reference)
    verifier_modules(modele)
    conditions = references.CONDITIONS_ESSAI.get(navire)
    Lpp = donnees["dimensions"]["Lpp"]
    U0 = vitesse_essai(donnees) if conditions is None else conditions.U0
    env = environnement_essai(donnees)
    desactives = tuple(nom for nom in hors_reference
                       if nom in {module.nom for module in complet.modules})
    c = Campagne(navire, Lpp, U0, dt, env.masse_volumique_eau, desactives)
    c.variante, c.libelle_variante = variante, libelle
    c.conditions = "" if conditions is None else conditions.source
    c.helices = noms_helices(donnees)
    c.safrans = noms_safrans(donnees)
    c.pas_variable = a_pas_variable(donnees)
    if c.pas_variable:
        # Giration à la barre maximale (MSC.137(76) : 35° ou la barre maximale permise à la vitesse d'essai).
        c.barre_giration = math.radians(min(float(s["barre_max_deg"]) for s in donnees["safrans"]))
    else:
        c.barre_giration = BARRE_GIRATION
    c.regime_publie = references.REGIME_PUBLIE.get(navire)
    if navire == "ferry_hiroshima_maquette":
        f = references.DONNEES_FERRY[navire]
        c.regime_recalcule = references.regime_equilibre_publie(U0, f.Lpp, f.d, f.D_P)

    journal(f"[{c.cle}] point d'autopropulsion à U₀ = {U0:.4f} m/s…")
    if c.pas_variable:
        c.point = point_autopropulsion_pas(modele, U0, c.helices, c.safrans, env)
        journal(f"[{c.cle}]   pas = {c.point.pas:.6f} de P_D_max, n = {c.point.regime:.6f} tr/s "
                f"(u̇ résiduel {c.point.u_point:.2e} m/s²)")
    else:
        D_P = donnees.get("helices", [{}])[0].get("D_P", 1.0)
        c.point = point_autopropulsion(modele, U0, regime_depart=U0 / D_P, env=env, dt=dt, helices=c.helices,
                                       safrans=c.safrans)
        journal(f"[{c.cle}]   n = {c.point.regime:.6f} tr/s (u̇ résiduel {c.point.u_point:.2e} m/s²)")

    if "giration" in essais:
        for sens in (+1, -1):
            journal(f"[{navire}] giration δ = {sens * math.degrees(c.barre_giration):+.0f}°…")
            rec = simuler_giration(modele, c.point, U0, Lpp, sens * c.barre_giration, dt, cap_giration, env=env)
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
    if "propulseur" in essais and c.pas_variable and noms_propulseurs(donnees):
        noms = noms_propulseurs(donnees)
        journal(f"[{c.cle}] propulseurs {', '.join(noms)} : au repos et en route…")
        c.propulseurs_repos = propulseurs.efforts_au_repos(complet, c.helices, c.safrans, noms, env=env)
        vitesses = [propulseurs.vitesse_de_Froude(references.E8_FROUDE, Lpp)]
        vitesses += [v * NOEUD for v in references.E8_VITESSES_NOEUDS]
        c.reduction_propulseurs = propulseurs.reduction_en_route(complet, c.helices, c.safrans, noms, Lpp,
                                                                 vitesses, env)
    if "evitage" in essais and c.pas_variable and noms_propulseurs(donnees):
        journal(f"[{c.cle}] évitage sur place aux propulseurs, lignes au pas nul…")
        c.evitage = propulseurs.evitage_sur_place(complet, c.helices, c.safrans, noms_propulseurs(donnees),
                                                  env=env, dt=dt)
    if "vitesse" in essais and c.pas_variable and navire == "ferry_eflexer":
        journal(f"[{c.cle}] vitesse et puissance (deux lignes, puis une ligne, l'autre en drapeau)…")
        c.vitesse = pas_variable.essais_vitesse(
            modele, c.helices, c.safrans, env, references.PUISSANCE_MAX_TOTALE_EFLEXER,
            references.E1_FRACTIONS_PUISSANCE, references.E1_VITESSE_NOEUDS, references.E1_TOLERANCE_NOEUDS,
            barre_max=c.barre_giration)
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


def statut_publie(c: Campagne, ligne: Ligne) -> str:
    """Verdict d'une ligne contre sa valeur publiée, écart consigné compris (`references.statut`) ; une grandeur non
    obtenue est non conforme."""
    return references.statut(ligne.cible.conforme is True, (c.cle, ligne.grandeur, ligne.sens), ligne.valeur)


def tout_conforme(c: Campagne) -> bool:
    """Vrai s'il ne reste aucune non-conformité (un écart consigné, dans sa bande, n'en est pas une)."""
    for ligne in c.lignes:
        if ligne.cible is not None and statut_publie(c, ligne) == "NON CONFORME":
            return False
        if ligne.critere_omi is not None and ligne.conforme_omi is not True:
            return False
    return all(verdict is True for _, verdict, _ in criteres_plausibilite(c))


def criteres_plausibilite(c: Campagne) -> list[tuple[str, bool | None, str]]:
    """Essais de plausibilité du ferry classe E-Flexer à critère chiffré (contrat 0.6.0 § 3) : (essai, verdict, détail).

    E1 : V(85 %) ≤ 22,4 + 0,3 nœuds et V(90 %) ≥ 22,4 − 0,3 nœuds (la puissance requise à 22,4 nœuds tombe dans 85–90 %
    de la puissance maximale, à la tolérance de vitesse près) ; E2 : 18 à 18,5 nœuds sur une ligne, l'autre en drapeau,
    puissance de la ligne ≤ 12 600 kW ; E8 : Y/Y₀ = 0,25 et N/N₀ = 0,55 à Fn = 0,1, à 0,01 près. Verdict None : essai
    non obtenu. Liste vide pour un autre navire, ou si ces essais n'ont pas été faits.
    """
    sortie: list[tuple[str, bool | None, str]] = []
    if c.navire != "ferry_eflexer":
        return sortie
    v = c.vitesse
    if v is not None:
        V0, tol = references.E1_VITESSE_NOEUDS, references.E1_TOLERANCE_NOEUDS
        f85, f90 = references.E1_FRACTIONS_PUISSANCE
        if f85 in v.a_puissance and f90 in v.a_puissance:
            V85, V90 = v.a_puissance[f85].noeuds, v.a_puissance[f90].noeuds
            sortie.append(("E1", V85 <= V0 + tol and V90 >= V0 - tol,
                           f"V(85 %) = {V85:.3f} nœuds ≤ {V0 + tol:.1f} et V(90 %) = {V90:.3f} nœuds ≥ {V0 - tol:.1f}"))
        else:
            sortie.append(("E1", None, "vitesses aux fractions de puissance non obtenues"))
        bas, haut = references.E2_VITESSE_NOEUDS
        for drapeau in c.helices:
            eq = v.une_ligne.get(drapeau)
            if eq is None:
                sortie.append((f"E2 ({drapeau} en drapeau)", None, "équilibre non obtenu"))
                continue
            P = max(h["puissance"] for h in eq.helices.values())
            V = eq.vitesse / NOEUD
            sortie.append((f"E2 ({drapeau} en drapeau)",
                           bas <= V <= haut and P <= references.PUISSANCE_MAX_LIGNE_EFLEXER * (1.0 + 1e-9),
                           f"{V:.3f} nœuds (attendu {bas}–{haut}), {P / 1e3:.0f} kW (≤ 12 600)"))
    if c.propulseurs_repos is not None and c.reduction_propulseurs:
        r = c.propulseurs_repos
        points = [e for e in c.reduction_propulseurs if abs(e.Fn - references.E8_FROUDE) < 1e-9]
        if points:
            e, tol = points[0], references.E8_TOLERANCE
            fy, fn = e.Y / r.Y, e.N / r.N
            sortie.append(("E8", abs(fy - 0.25) <= tol and abs(fn - 0.55) <= tol,
                           f"Y/Y₀ = {fy:.3f} (0,25 ± {tol}), N/N₀ = {fn:.3f} (0,55 ± {tol}) à Fn = 0,1"))
    return sortie

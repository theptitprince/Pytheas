# ETDEL © 2026 — banc d'essais : essais du jalon J5 (petits fonds, squat, chenal dragué) pour le rapport complet
"""Essais E5-1 à E5-4 du jalon J5 (petits fonds, note `docs/recherches/j5_petits_fonds_squat.md` § 5), rendus sous
forme de mesures et de séries pour le rapport complet (`rapport_complet`, groupe d'essais « petits_fonds ») :

- E5-1, giration 35° du KVLCC2 (échelle réelle, 3DDL comme le banc J1) dans les conditions des essais en petits fonds
  de SIMMAN 2014 et 2020 (Fn = 0,0647, soit 7,04 nœuds ; giration sur bâbord et sur tribord) à h/T = ∞, 2, 1,5 et
  1,2 (profondeur uniforme aux cinq points de carène) : avance et diamètre tactique. Aucune valeur numérique des
  essais libres n'a pu être lue (note § 5.1) : critère qualitatif de la littérature, diamètre tactique croissant
  quand h/T diminue (∞ → 1,5 → 1,2) ; h/T = 2 relevé ;
- E5-2, zig-zag 20°/5° du KVLCC2 (condition SIMMAN en petits fonds, Fn = 0,0647) à h/T = ∞, 1,5 et 1,2 : premier et
  second dépassements ; critère qualitatif : en très petits fonds (h/T = 1,2), le navire est plus stable de route, le
  premier dépassement est plus petit qu'en eau profonde ; h/T = 1,5 relevé ;
- E5-3, squat de Barrass pour les trois navires joués (KVLCC2, ferry d'Hiroshima, ferry classe E-Flexer) à h/T = 1,2
  et 1,4, à 5, 10 et 15 nœuds (Côte d'Opale aussi 20 nœuds) : valeur du module (`petits_fonds.grandeurs_fond`) comparée à
  la formule de Barrass recalculée ici (K·C_b·V²/100, K = 5,74·S^0,76 borné à [1, 2], S = T/(8·h)) à 10⁻¹² m près ;
  extrémité (avant si C_b > 0,7) ; ordre de grandeur comparé à la formule d'ICORELS (relevé, note § 3.3) ;
- E5-4, passage en chenal dans la zone d'essai : scénario `essai_chenal_petits_fonds` (KVLCC2 à 8 nœuds dans le chenal
  dragué à 30 m, h/T = 1,44), 10 min barre à zéro : le navire reste dans le chenal (écart à l'axe < demi-largeur au plafond),
  sonde de 30 m, squat publié égal à Barrass, hauteur sous quille positive, aucune alerte ; scénario
  `essai_cote_d_opale_petits_fonds` (Côte d'Opale à 12 nœuds vers la Basse de la Rade, 7,7 m) : plus petite hauteur sous quille
  et squat relevés, alerte d'échouage relevée ;
- E5-5, maquette du ferry d'Hiroshima (seul navire joué dont des essais en petits fonds sont publiés : Okuda et al.
  2021, § 4.2 et Fig. 8) à n_P = 9,9 tr/s, en eau profonde, à h/d = 1,5 et 1,2 : vitesse du point d'autopropulsion
  comparée aux points de maquette des essais captifs (0,713, 0,683 et 0,633 m/s, ±3 %) ; giration 35° sur tribord
  (Cal.(2), régime constant) : A_D/L et D_T/L comparés au calcul des auteurs (Cal.(2), modèle à coefficients
  identifiés à chaque profondeur, ±10 %) et relevés contre la mesure (Exp.). Les formules empiriques de Pytheas
  remplacent ici le jeu de coefficients publié à chaque profondeur (note § 5.2) : un écart se consigne, sans retouche.
"""

from __future__ import annotations

import functools
import math
from pathlib import Path

import numpy as np

from pytheas.banc_essais import arriere as ar
from pytheas.banc_essais.campagne import MODULES_HORS_REFERENCE
from pytheas.banc_essais.essais_j4 import DefinitionEssai, Mesure, Trace, _n, _s, donnees
from pytheas.banc_essais.grandeurs import depassements_zigzag, indices_giration
from pytheas.banc_essais.manoeuvres import (
    G_NORMALE, NOEUD, environnement_essai, point_autopropulsion, simuler_giration, simuler_zigzag,
)
from pytheas.commun.types import POINTS_CARENE, EnvironnementLocal
from pytheas.serveur.navire import modele_depuis_navire
from pytheas.serveur.physique import petits_fonds as pf

KVLCC2, FERRY, COTE_D_OPALE = "kvlcc2", "ferry_hiroshima", "ferry_cote_d_opale"
FERRY_MAQUETTE = "ferry_hiroshima_maquette"
GROUPE = "petits_fonds"
GROUPES = (GROUPE,)

# SIMMAN 2014 et 2020, cas du KVLCC2 en petits fonds : maquette au 1/75, Fn = 0,0647, h/T = 1,2 (giration 35° sur
# bâbord, zig-zag 20°/5°) ; Deng, Eloot, Van Hoydonck (2019), JH 2019, conditions des essais de Flanders Hydraulics et
# de MARIN (note § 5.1).
FN_SIMMAN_PETITS_FONDS = 0.0647
H_T_GIRATION = (math.inf, 2.0, 1.5, 1.2)
H_T_ZIGZAG = (math.inf, 1.5, 1.2)
BARRE_GIRATION = math.radians(35.0)
BARRE_ZIGZAG, CAP_ZIGZAG = math.radians(20.0), math.radians(5.0)
H_T_SQUAT = (1.2, 1.4)
VITESSES_SQUAT = {KVLCC2: (5.0, 10.0, 15.0), FERRY: (5.0, 10.0, 15.0), COTE_D_OPALE: (5.0, 10.0, 15.0, 20.0)}
TOLERANCE_SQUAT = 1e-12          # m : même formule, recalculée indépendamment
DUREE_CHENAL = 600.0             # s
# Okuda et al. (2021), § 4.2 (p. 481) : points de maquette des essais captifs à n_P = 9,9 tr/s (essais de vitesse à
# chaque profondeur) ; Fig. 8 (giration 35°, relue sur l'image de la page 483 ; D_T/L à h/d = 1,2 non publié).
REGIME_OKUDA_2021 = 9.9          # tr/s
VITESSES_OKUDA_2021 = {math.inf: 0.713, 1.5: 0.683, 1.2: 0.633}           # m/s
GIRATION_OKUDA_2021 = {         # h/d : ((A_D/L, D_T/L) Cal.(2), (A_D/L, D_T/L) Exp.)
    1.5: ((3.10, 4.24), (2.97, 3.90)),
    1.2: ((4.11, None), (4.06, None)),
}
TOLERANCE_VITESSE_OKUDA = 0.03
TOLERANCE_GIRATION_OKUDA = 0.10
S_OKUDA = "Okuda et al. 2021, § 4.2 et Fig. 8 (essais en eau peu profonde, h/d = 1,5 et 1,2)"
S_NOTE = "note j5_petits_fonds_squat (§ 5)"
S_METHODE = ("Kijima & Nakiri 1990 et Ankudinov et al. 1990 (Taimuri et al. 2020, tableau 7) ; Amin & Hasegawa "
             "2010")
S_BARRASS = "Barrass 2004, rapporté par Serban & Panaitescu 2016, éq. (2) et (3), tableau 1"


def _texte_h_T(h_T: float) -> str:
    return "∞" if math.isinf(h_T) else _n(h_T, 1)


def environnement_fond(navire: str, h_T: float) -> EnvironnementLocal:
    """Eau calme de la masse volumique du navire, profondeur uniforme h = (h/T)·d aux cinq points de carène."""
    env = environnement_essai(donnees(navire))
    if math.isfinite(h_T):
        env.hauteurs_eau = np.full(len(POINTS_CARENE), h_T * float(donnees(navire)["dimensions"]["d"]))
    return env


@functools.cache
def modele_kvlcc2():
    return modele_depuis_navire(ar.regime_impose(donnees(KVLCC2)), desactives=MODULES_HORS_REFERENCE)


def vitesse_simman() -> float:
    return FN_SIMMAN_PETITS_FONDS * math.sqrt(G_NORMALE * float(donnees(KVLCC2)["dimensions"]["Lpp"]))


@functools.cache
def point(h_T: float):
    """Point d'autopropulsion du KVLCC2 à la vitesse de SIMMAN en petits fonds, à h/T donné (même fond)."""
    U0 = vitesse_simman()
    env = environnement_fond(KVLCC2, h_T)
    return point_autopropulsion(modele_kvlcc2(), U0, regime_depart=U0 / donnees(KVLCC2)["helices"][0]["D_P"],
                                env=env), env, U0


@functools.cache
def giration(h_T: float, sens: int):
    p, env, U0 = point(h_T)
    Lpp = float(donnees(KVLCC2)["dimensions"]["Lpp"])
    return simuler_giration(modele_kvlcc2(), p, U0, Lpp, sens * BARRE_GIRATION, cap_arret=math.radians(200.0),
                            duree_max_adim=120.0, env=env)


@functools.cache
def zigzag(h_T: float, sens: int):
    p, env, U0 = point(h_T)
    Lpp = float(donnees(KVLCC2)["dimensions"]["Lpp"])
    return simuler_zigzag(modele_kvlcc2(), p, U0, Lpp, BARRE_ZIGZAG, CAP_ZIGZAG, sens, env=env,
                          duree_max_adim=120.0)


def diametres(sens: int) -> dict[float, tuple[float | None, float | None]]:
    """(avance, diamètre tactique) en Lpp de la giration à chaque h/T."""
    Lpp = float(donnees(KVLCC2)["dimensions"]["Lpp"])
    sortie = {}
    for h_T in H_T_GIRATION:
        rec = giration(h_T, sens)
        g = indices_giration(rec.t, rec.n, rec.e, rec.psi)
        sortie[h_T] = (None if g.avance is None else g.avance / Lpp,
                       None if g.diametre_tactique is None else g.diametre_tactique / Lpp)
    return sortie


def essai_E5_1():
    mesures, traces = [], []
    Lpp = float(donnees(KVLCC2)["dimensions"]["Lpp"])
    for sens in (-1, +1):
        bord = "bâbord" if sens < 0 else "tribord"
        valeurs = diametres(sens)
        for h_T, (avance, diametre) in valeurs.items():
            mesures.append(Mesure(f"giration 35° {bord}, h/T = {_texte_h_T(h_T)} : avance ; diamètre tactique (Lpp)",
                                  f"{_n(avance)} ; {_n(diametre)}"))
        suite = [valeurs[h][1] for h in (math.inf, 1.5, 1.2)]
        croissant = all(x is not None for x in suite) and suite[0] < suite[1] < suite[2]
        mesures.append(Mesure(f"giration 35° {bord} : diamètre tactique croissant quand h/T diminue (∞, 1,5, 1,2)",
                              " < ".join(_n(x) for x in suite), "croissant (littérature, note § 5.1)", "qualitatif",
                              croissant))
        if sens < 0:
            p, _, U0 = point(1.2)
            traces.append(Trace("j5_giration_hT12", giration(1.2, sens), "petits_fonds",
                                f"KVLCC2 : giration 35° bâbord, h/T = 1,2, {_n(U0 / NOEUD, 2)} nœuds"))
    p_inf, _, U0 = point(math.inf)
    p_12, _, _ = point(1.2)
    mesures.append(Mesure("régime du point d'autopropulsion à Fn = 0,0647 : h/T = ∞ ; 1,2 (tr/min)",
                          f"{_n(p_inf.regime * 60.0, 2)} ; {_n(p_12.regime * 60.0, 2)}",
                          "relevé : plus de régime en petits fonds (résistance de Lackenby, sillage et succion, "
                          "note § 2.5)"))
    return mesures, traces


def essai_E5_2():
    mesures, traces = [], []
    Lpp = float(donnees(KVLCC2)["dimensions"]["Lpp"])
    premiers = {}
    for h_T in H_T_ZIGZAG:
        for sens in (+1, -1):
            rec = zigzag(h_T, sens)
            z = depassements_zigzag(rec.t, rec.psi, CAP_ZIGZAG, sens)
            d1 = None if z.depassement_1 is None else math.degrees(z.depassement_1)
            d2 = None if z.depassement_2 is None else math.degrees(z.depassement_2)
            premiers[(h_T, sens)] = d1
            bord = "tribord" if sens > 0 else "bâbord"
            mesures.append(Mesure(f"zig-zag 20°/5° ({bord} d'abord), h/T = {_texte_h_T(h_T)} : 1er ; 2e dépassement",
                                  f"{_n(d1)}° ; {_n(d2)}°"))
    for sens in (+1, -1):
        profond, tres = premiers[(math.inf, sens)], premiers[(1.2, sens)]
        bord = "tribord" if sens > 0 else "bâbord"
        mesures.append(Mesure(f"zig-zag 20°/5° ({bord} d'abord) : 1er dépassement plus petit à h/T = 1,2 qu'en eau "
                              "profonde (stabilité de route accrue)", f"{_n(tres)}° < {_n(profond)}°",
                              "plus petit (littérature, note § 5.1)", "qualitatif",
                              profond is not None and tres is not None and tres < profond))
    _, _, U0 = point(1.2)
    traces.append(Trace("j5_zigzag_hT12", zigzag(1.2, +1), "petits_fonds",
                        f"KVLCC2 : zig-zag 20°/5°, h/T = 1,2, {_n(U0 / NOEUD, 2)} nœuds"))
    return mesures, traces


# --- E5-3 : squat ------------------------------------------------------------------------------------------------------
def barrass(C_b: float, V_noeuds: float, h: float, T: float) -> float:
    """Squat maximal de Barrass (m) recalculé ici (voir l'en-tête) ; hors domaine, de h/T = 1,4 à 3, atténué par
    S((3 − h/T)/1,6), S(x) = 3x² − 2x³ (§ 5.9, ESTIME ; note § 3)."""
    S = T / (8.0 * h)
    K = min(max(5.74 * S ** 0.76, 1.0), 2.0)
    x = min(max((3.0 - h / T) / 1.6, 0.0), 1.0)
    return K * C_b * V_noeuds ** 2 / 100.0 * (3.0 - 2.0 * x) * x * x


def icorels(navire: str, V_noeuds: float, h: float) -> float:
    """Squat à l'avant d'ICORELS (m) : 2,4·∇/Lpp²·Fn_h²/√(1 − Fn_h²) (Serban & Panaitescu 2016, éq. 1 ; PIANC)."""
    dim = donnees(navire)["dimensions"]
    Fnh = V_noeuds * NOEUD / math.sqrt(G_NORMALE * h)
    if Fnh >= 1.0:
        return math.nan              # écoulement supercritique : hors domaine
    return 2.4 * float(dim["deplacement_volume"]) / float(dim["Lpp"]) ** 2 * Fnh ** 2 / math.sqrt(1.0 - Fnh ** 2)


def essai_E5_3(navire: str):
    dim = donnees(navire)["dimensions"]
    T, C_b = float(dim["d"]), float(dim["C_b"])
    mesures = []
    for h_T in H_T_SQUAT:
        h = h_T * T
        for V in VITESSES_SQUAT[navire]:
            fond = pf.grandeurs_fond(np.full(len(POINTS_CARENE), h), V * NOEUD, 0.0, T, C_b)
            attendu = barrass(C_b, V, h, T)
            mesures.append(Mesure(f"h/T = {_n(h_T, 1)}, {_n(V, 0)} nœuds (Fn_h {_n(fond['Fn_h'])}) : squat (m) ; "
                                  "hauteur sous quille (m)",
                                  f"{_n(fond['squat'], 3)} ; {_n(fond['hsq'], 2)}",
                                  f"{_n(attendu, 3)} (Barrass) ; ICORELS {_n(icorels(navire, V, h), 3)}",
                                  "10⁻¹² m", abs(fond["squat"] - attendu) <= TOLERANCE_SQUAT))
    extremite = pf.squat_barrass(C_b, 10.0, 1.2 * T, T)["extremite"]
    attendue = "avant" if C_b > 0.7 else ("arriere" if C_b < 0.7 else "egal")
    mesures.append(Mesure(f"extrémité du squat maximal (C_b = {_n(C_b, 3)})", extremite, attendue, "Barrass",
                          extremite == attendue))
    return mesures, []


# --- E5-4 : passage en chenal dans la zone d'essai ------------------------------------------------------------------------
def chemin_scenario_banc(nom: str) -> str:
    """0.24.0 : les scénarios du banc suivent le banc (embarqués dans Pytheas.exe), hors des listes du poste."""
    return str(Path(__file__).resolve().parent / "scenarios" / f"{nom}.toml")


def _derouler(scenario: str, duree: float):
    """Relevés de l'état publié toutes les secondes ; 0.15.1 : la sonde au milieu et le squat ne sont plus publiés
    (sondeur à deux transducteurs, « sondes ») : ils sont ajoutés aux relevés tels que le serveur les calcule
    (`petits_fonds.grandeurs_fond`, même appel que la publication), au centimètre, clés « sonde » et « squat »."""
    from pytheas.serveur.publication import _vitesse_surface, message_etat, prendre_instantane
    from pytheas.serveur.scenario.exercice import charger_exercice

    exercice = charger_exercice(chemin_scenario_banc(scenario))
    monde = exercice.monde
    pas = int(round(duree / monde.dt))
    releves = []
    for k in range(pas):
        monde.avancer()
        if k % 50 == 49:
            instantane = prendre_instantane(monde)
            releve = dict(message_etat(exercice, instantane, False, 1.0, 0.0)["navires"][0])
            nom = releve["nom"]
            navire = exercice.navires[nom]
            etat = instantane.etats[nom]
            env, _ = monde.environnement(nom, etat, instantane.numero_pas, instantane.environnement)
            vitesse = _vitesse_surface(env, etat, navire.modele)
            fond = pf.grandeurs_fond(env.hauteurs_eau, vitesse, 0.0, float(navire.donnees["dimensions"]["d"]),
                                     pf.coefficient_bloc(navire.donnees))
            releve["sonde"] = round(fond["sonde"], 2)
            if round(fond["squat"], 2) != 0.0:
                releve["squat"] = round(fond["squat"], 2)
            releves.append(releve)
    return exercice, releves


def essai_E5_4():
    from pytheas.commun.bibliotheque import lister_navires

    exercice, releves = _derouler("essai_chenal_petits_fonds", DUREE_CHENAL)
    chenal = exercice.zone.bathymetrie.chenaux[0]
    demi_largeur = 0.5 * chenal.largeur
    # Écart à l'axe du chenal, mesuré perpendiculairement à l'axe (plan de calcul Lambert Manche : axe hors du Nord grille).
    un, ue = (chenal.n_fin - chenal.n_debut) / chenal.longueur, (chenal.e_fin - chenal.e_debut) / chenal.longueur
    n_max = max(abs((r["n"] - chenal.n_debut) * ue - (r["e"] - chenal.e_debut) * un) for r in releves)
    sondes = [r["sonde"] for r in releves]
    hsq_min = min(r["hsq"] for r in releves)
    alertes = sorted({a for r in releves for a in r["alertes"]})
    dernier = releves[-1]
    V = dernier["vitesse_surface"] / NOEUD
    T = float(exercice.navires["propre"].donnees["dimensions"]["d"])
    attendu = round(barrass(0.81, V, dernier["sonde"], T), 2)        # C_b 0,810 : annexe A
    mesures = [
        Mesure(f"KVLCC2 dans le chenal dragué, {_n(DUREE_CHENAL / 60.0, 0)} min barre à zéro : écart à l'axe maximal",
               f"{_n(n_max, 1)} m", f"< {_n(demi_largeur, 0)} m (demi-largeur au plafond)", "reste dans le chenal",
               n_max < demi_largeur),
        Mesure("sonde au milieu (min ; max)", f"{_n(min(sondes), 2)} ; {_n(max(sondes), 2)} m",
               f"{_n(chenal.cote, 1)} m (cote de dragage)", "±0,01 m",
               all(abs(s - chenal.cote) <= 0.01 for s in sondes)),
        Mesure(f"squat calculé par le serveur à {_n(V, 2)} nœuds", f"{_n(dernier.get('squat'), 2)} m", f"{_n(attendu, 2)} m (Barrass)",
               "au centimètre", dernier.get("squat") == attendu),
        Mesure("plus petite hauteur sous quille publiée", f"{_n(hsq_min, 2)} m", "> 0", "pas d'échouage",
               hsq_min > 0.0),
        Mesure("alertes", ", ".join(alertes) or "aucune", "aucune", "—", not alertes),
    ]
    if "ferry_cote_d_opale" not in lister_navires():      # 0.24.0 : les navires s'installent un par un
        return [*mesures, Mesure("Côte d'Opale vers la Basse de la Rade (7,7 m)", "navire non installé")], []
    _, releves_e = _derouler("essai_cote_d_opale_petits_fonds", DUREE_CHENAL)
    releves_e = [r for r in releves_e if "hsq" in r]          # publiés sous 4 tirants d'eau seulement
    hsq_e = [r["hsq"] for r in releves_e]
    k = int(np.argmin(hsq_e))
    mesures += [
        Mesure("Côte d'Opale vers la Basse de la Rade (7,7 m), 12 nœuds : plus petite hauteur sous quille ; squat ; sonde",
               f"{_n(hsq_e[k], 2)} m ; {_n(releves_e[k].get('squat'), 2)} m ; {_n(releves_e[k]['sonde'], 2)} m"),
        Mesure("Côte d'Opale : alertes rencontrées",
               ", ".join(sorted({a for r in releves_e for a in r["alertes"]})) or "aucune"),
    ]
    return mesures, []


# --- E5-5 : ferry d'Hiroshima (maquette) en petits fonds, Okuda et al. 2021 ---------------------------------------------
@functools.cache
def modele_maquette():
    return modele_depuis_navire(ar.regime_impose(donnees(FERRY_MAQUETTE)), desactives=MODULES_HORS_REFERENCE)


@functools.cache
def point_maquette(h_T: float):
    """Point d'autopropulsion à n_P = 9,9 tr/s (vitesse cherchée par la sécante sur U, régime par le banc J1)."""
    from pytheas.banc_essais.manoeuvres import noms_helices, noms_safrans
    d = donnees(FERRY_MAQUETTE)
    env = environnement_fond(FERRY_MAQUETTE, h_T)
    helices, safrans = noms_helices(d), noms_safrans(d)

    def regime(U: float):
        return point_autopropulsion(modele_maquette(), U, regime_depart=REGIME_OKUDA_2021, env=env,
                                    helices=helices, safrans=safrans)
    U0, U1 = 0.70, 0.60
    p0, p1 = regime(U0), regime(U1)
    for _ in range(30):
        U2 = U1 + (REGIME_OKUDA_2021 - p1.regime) * (U1 - U0) / (p1.regime - p0.regime)
        U0, p0, U1, p1 = U1, p1, U2, regime(U2)
        if abs(p1.regime - REGIME_OKUDA_2021) < 1e-9:
            break
    return p1, env, U1


@functools.cache
def giration_maquette(h_T: float):
    p, env, U = point_maquette(h_T)
    Lpp = float(donnees(FERRY_MAQUETTE)["dimensions"]["Lpp"])
    return simuler_giration(modele_maquette(), p, U, Lpp, BARRE_GIRATION, cap_arret=math.radians(200.0),
                            duree_max_adim=120.0, env=env)


def essai_E5_5():
    mesures, traces = [], []
    Lpp = float(donnees(FERRY_MAQUETTE)["dimensions"]["Lpp"])
    for h_T, attendue in VITESSES_OKUDA_2021.items():
        _, _, U = point_maquette(h_T)
        # Écart consigné (§ 5.13 ; note § 5.2) : perte de vitesse de Lackenby trop forte.
        consigne = None if math.isinf(h_T) else (f"E5-5 vitesse {_n(h_T, 1)}", U)
        mesures.append(Mesure(f"h/d = {_texte_h_T(h_T)} : vitesse du point d'autopropulsion à 9,9 tr/s",
                              f"{_n(U, 3)} m/s", f"{_n(attendue, 3)} m/s (point de maquette)",
                              f"±{_n(100 * TOLERANCE_VITESSE_OKUDA, 0)} %",
                              abs(U / attendue - 1.0) <= TOLERANCE_VITESSE_OKUDA, consigne))
    _, _, U_profond = point_maquette(math.inf)
    for h_T, (calcul, essai) in GIRATION_OKUDA_2021.items():
        rec = giration_maquette(h_T)
        g = indices_giration(rec.t, rec.n, rec.e, rec.psi)
        A = None if g.avance is None else g.avance / Lpp
        D = None if g.diametre_tactique is None else g.diametre_tactique / Lpp
        for nom, x, cal, exp in (("A_D/L", A, calcul[0], essai[0]), ("D_T/L", D, calcul[1], essai[1])):
            if cal is None:
                mesures.append(Mesure(f"h/d = {_n(h_T, 1)}, giration 35° tribord : {nom}", _n(x),
                                      "non publié (2021, Fig. 8)"))
                continue
            mesures.append(Mesure(f"h/d = {_n(h_T, 1)}, giration 35° tribord : {nom} (calcul des auteurs, Cal.(2))",
                                  _n(x), _n(cal), f"±{_n(100 * TOLERANCE_GIRATION_OKUDA, 0)} %",
                                  x is not None and abs(x / cal - 1.0) <= TOLERANCE_GIRATION_OKUDA))
            mesures.append(Mesure(f"h/d = {_n(h_T, 1)}, giration 35° tribord : {nom} (essai libre, Exp.)",
                                  _n(x), _n(exp)))
    traces.append(Trace("j5_maquette_giration_hd15", giration_maquette(1.5), "petits_fonds",
                        "ferry d'Hiroshima (maquette) : giration 35° tribord, h/d = 1,5, 9,9 tr/s"))
    return mesures, traces


# --- Catalogue -------------------------------------------------------------------------------------------------------
DEFINITIONS: tuple[DefinitionEssai, ...] = (
    DefinitionEssai(KVLCC2, "E5-1", GROUPE, "Giration 35° en petits fonds (Fn = 0,0647, h/T = ∞, 2, 1,5, 1,2)",
                    f"{S_METHODE} ; SIMMAN 2014 et 2020 (conditions) ; {S_NOTE}", essai_E5_1),
    DefinitionEssai(KVLCC2, "E5-2", GROUPE, "Zig-zag 20°/5° en petits fonds (Fn = 0,0647, h/T = ∞, 1,5, 1,2)",
                    f"{S_METHODE} ; SIMMAN 2014 et 2020 (conditions) ; {S_NOTE}", essai_E5_2),
    *(DefinitionEssai(n, "E5-3", GROUPE, "Squat de Barrass (h/T = 1,2 et 1,4)", f"{S_BARRASS} ; {S_NOTE}",
                      functools.partial(essai_E5_3, n)) for n in (KVLCC2, FERRY, COTE_D_OPALE)),
    DefinitionEssai(KVLCC2, "E5-4", GROUPE, "Passage en chenal dragué (zone d'essai)", f"{S_BARRASS} ; {S_NOTE}",
                    essai_E5_4),
    DefinitionEssai(FERRY_MAQUETTE, "E5-5", GROUPE, "Petits fonds publiés : vitesse à 9,9 tr/s et giration 35° "
                    "(h/d = 1,5 et 1,2)", f"{S_OKUDA} ; {S_METHODE} ; {S_NOTE}", essai_E5_5),
)


def definitions(navire: str, groupes) -> list[DefinitionEssai]:
    return [d for d in DEFINITIONS if d.navire == navire and d.groupe in groupes]


REFERENCES_J5 = (
    "Kijima K., Nakiri Y., Tsutsui Y., Matsunaga M. (1990). Prediction method of ship manoeuvrability in deep and "
    "shallow waters. MARSIM & ICSM 90, Tokyo (corrections des dérivées linéaires Y′_v et N′_r).",
    "Ankudinov V., Miller E., Jakobsen B., Daggett L. (1990). Manoeuvring performance of tug/barge assemblies in "
    "restricted waterways. MARSIM & ICSM 90, Tokyo (facteurs K0, K1, K2).",
    "Amin O. M., Hasegawa K. (2010). Generalised mathematical model for ship manoeuvrability considering shallow water "
    "effect. Conference Proceedings, JASNAOE 10 (sillage et succion en petits fonds).",
    "Taimuri G., Matusiak J., Mikkola T., Kujala P., Hirdaris S. (2020). A 6-DoF maneuvering model for the rapid "
    "estimation of hydrodynamic actions in deep and shallow waters. Ocean Engineering 218, 108103, tableau 7. "
    "https://doi.org/10.1016/j.oceaneng.2020.108103",
    "Okuda R., Yasukawa H., Sano M., Hirata N., Furukawa Y., Matsuda A. (2021). Shallow water maneuvering "
    "simulations of a twin-propeller and twin-rudder ship by an equivalent single-rudder model. Conf. Proc. JASNAOE "
    "32:479-484, § 4.2, tableau 3, Fig. 8. https://doi.org/10.14856/conf.32.0_479",
    "Barrass C. B. (2004). Ship Squat and Interaction for Masters ; formules rapportées par Serban P. S., "
    "Panaitescu V. N. (2016), Comparison between formulas of maximum ship squat, Scientific Bulletin of Naval Academy "
    "XIX(1):105-111, éq. (1) à (4), tableau 1. https://doi.org/10.21279/1454-864X-16-I1-018",
)
REFERENCES_J5_UTILES = (
    "Deng G., Eloot K., Van Hoydonck W. (2019). Simulation CFD de giration et de zig-zag du KVLCC2 en eau peu "
    "profonde (h/T = 1,2, Fn = 0,0647 ; essais de Flanders Hydraulics et de MARIN). 17es Journées de l'Hydrodynamique.",
    "Paulig N., Okhrin O. (2023). Robust path following on rivers using bootstrapped reinforcement learning. "
    "arXiv:2303.15178 (mêmes corrections, borne basse h/T = 1,2).",
    "PIANC (2014). Harbour approach channels — Design guidelines, rapport WG 121 (squat, blocage, largeur des chenaux).",
)

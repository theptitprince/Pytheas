# ETDEL © 2026 — banc d'essais : essais du jalon J3 (roulis 4DDL) pour le rapport complet (mesures, verdicts, séries)
"""Essais E3-1 à E3-3 du jalon J3 (roulis couplé, note `docs/recherches/j3_roulis.md` § 4), en 4DDL imposé
(le banc J1 et J4 reste en 3DDL), rendus sous forme de mesures et de séries pour le rapport complet
(`rapport_complet`, groupe d'essais « roulis ») :

- E3-1, extinction de roulis : navire stoppé, coque et roulis seuls (sans propulsion), gîte initiale de 5° lâchée ;
  période propre (passages par zéro) comparée à T_φ = 2π·√((I_xx + J_xx)/(m·g·GM)) à ±10 % et à la période du
  modèle couplé (embardée libre) T_c = 2π·√(I_eff/(m·g·GM)), I_eff = I_xx + J_xx + m·z_G² − c²/(m + m_y),
  c = m_y·α_z + m·z_G (DÉDUIT des éq. Y et K de 2019A, efforts et lacet négligés) à ±3 % ; coefficients d'extinction
  a, b (Δφ = a·φ_m + b·φ_m², φ en degrés) relevés par moindres carrés et comparés à ceux du navire ;
- E3-2, gîte en giration : barre ±35° à t = 0 depuis la route droite établie à la vitesse d'essai (régime constant au
  point d'autopropulsion, comme le banc J1 ; sans vent ni propulseur latéral), sur 540° ; transitoire initial vers
  l'intérieur (gîte du côté de la barre), gîte établie vers l'extérieur (moyenne de 360 à 540°), rapport à la formule
  φ ≈ −V²·(KG − d/2)/(g·R·GM) entre 0,5 et 1,5 (ordre de grandeur) ; maquette du ferry d'Hiroshima : gîte établie
  calculée par Okuda et al. 2019A (Fig. 7, −0,73°, ±0,10°), essai libre (−0,95°) relevé ;
- E3-3, gîte sous vent de travers établi (40 nœuds venant de bâbord, navire stoppé) : navire tenu (roulis seul libre)
  φ = asin(K_W/(m·g·GM)) à ±2 % ; navire libre (coque, vent, roulis), gîte relevée et comparée à
  asin((K_W + z_H·Y_W)/(m·g·GM)) (bras entre centre de fardage et centre de dérive) à ±10 %.

Références recalculées ici, d'après navire.toml ([roulis], [masse], [dimensions], [coque]) et les formules citées,
sans appel au code essayé. Exception, E3-3 : K_W et Y_W sont ceux que publie le module vent (méthode de Fujiwara et al.
2005, dont le tableau 3 n'est retranscrit ni dans la consigne ni dans le banc) ; l'essai juge l'équilibre du roulis
sous ce moment.
"""

from __future__ import annotations

import functools
import math

import numpy as np

from pytheas.banc_essais import arriere as ar
from pytheas.banc_essais.campagne import MODULES_HORS_REFERENCE
from pytheas.banc_essais.essais_j4 import DefinitionEssai, Mesure, Trace, _n, _s, donnees
from pytheas.banc_essais.manoeuvres import (
    G_NORMALE, NOEUD, a_pas_variable, environnement_essai, noms_helices, noms_safrans, point_autopropulsion,
    point_autopropulsion_pas, vitesse_essai,
)
from pytheas.commun.types import DDL_4, ROULIS, Commandes, EtatNavire
from pytheas.serveur.integrateur import evaluer
from pytheas.serveur.navire import modele_depuis_navire

KVLCC2, FERRY, FERRY_MAQUETTE, COTE_D_OPALE = "kvlcc2", "ferry_hiroshima", "ferry_hiroshima_maquette", "ferry_cote_d_opale"
GROUPE = "roulis"
GROUPES = (GROUPE,)

PHI_0 = math.radians(5.0)              # gîte initiale de l'extinction
TOLERANCE_PERIODE_GM = 0.10            # T mesurée / T_φ (période « cohérente avec GM »)
TOLERANCE_PERIODE_COUPLEE = 0.03       # T mesurée / T_c du modèle couplé
BARRE = math.radians(35.0)
RAPPORT_FORMULE = (0.5, 1.5)           # gîte établie / formule : ordre de grandeur
# Okuda et al. 2019A, Fig. 7 (giration de la maquette à +35°, 0,713 m/s), courbes lues dans le dessin vectoriel du
# PDF (note j3_roulis § 1 et § 6) : calcul (modèle à 4DDL des auteurs) et essai libre.
OKUDA_2019A_CALCUL_DEG = -0.73
OKUDA_2019A_ESSAI_DEG = -0.95
OKUDA_2019A_TOLERANCE_DEG = 0.10
OKUDA_2019A_CALCUL_INTERIEUR_DEG = 0.24    # transitoire vers l'intérieur, vers 1,5 s
OKUDA_2019A_CALCUL_POINTE_DEG = -1.04      # pointe vers l'extérieur, vers 10 s
VENT_NOEUDS = 40.0
TOLERANCE_VENT_TENU = 0.02
TOLERANCE_VENT_LIBRE = 0.10
S_NOTE = "note j3_roulis (§ 4)"
S_2019A = "Okuda et al. 2019A, éq. (5), (7), (8), tableaux 4 et 5"


# --- Grandeurs du navire ---------------------------------------------------------------------------------------------
@functools.cache
def grandeurs(navire: str) -> dict[str, float]:
    """m, I_xx, J_xx, m_y, GM, KG, d, B, z_G, α_z, z_H, a, b du navire, d'après navire.toml : m = ρ·∇ ;
    I_xx = m·(k_xx·B)² ; J_xx = (J_xx/I_xx)·I_xx (note j3_roulis § 3) ; m_y = m′_y·½ρ·Lpp²·d (adimensionnement du MMG,
    Yasukawa & Yoshimura 2015)."""
    d = donnees(navire)
    rl, dim, masse = d["roulis"], d["dimensions"], d["masse"]
    rho, tirant, B, Lpp = float(masse["masse_volumique_eau"]), float(dim["d"]), float(dim["B"]), float(dim["Lpp"])
    m = rho * float(dim["deplacement_volume"])
    I_xx = m * (float(masse["k_xx"]) * B) ** 2
    z_G = float(masse["z_G"])
    return {"m": m, "I_xx": I_xx, "J_xx": float(rl["J_xx_sur_I_xx"]) * I_xx,
            "m_y": float(d["coque"]["m_y_prime"]) * 0.5 * rho * Lpp ** 2 * tirant, "GM": float(rl["GM"]),
            "KG": tirant - z_G, "d": tirant, "B": B, "Lpp": Lpp, "z_G": z_G,
            "alpha_z": float(rl["alpha_z_sur_d"]) * tirant, "z_H": float(rl["z_H_sur_d"]) * tirant,
            "a": float(rl["a"]), "b": float(rl["b_par_deg"])}


def periode_gm(g: dict[str, float]) -> float:
    """T_φ = 2π·√((I_xx + J_xx)/(m·g·GM))."""
    return 2.0 * math.pi * math.sqrt((g["I_xx"] + g["J_xx"]) / (g["m"] * G_NORMALE * g["GM"]))


def periode_couplee(g: dict[str, float]) -> float:
    """T_c du modèle couplé, embardée libre (voir l'en-tête)."""
    c = g["m_y"] * g["alpha_z"] + g["m"] * g["z_G"]
    I_eff = g["I_xx"] + g["J_xx"] + g["m"] * g["z_G"] ** 2 - c * c / (g["m"] + g["m_y"])
    return 2.0 * math.pi * math.sqrt(I_eff / (g["m"] * G_NORMALE * g["GM"]))


def modele4(navire: str, desactives: tuple[str, ...] = (), ddl: tuple[int, ...] = DDL_4):
    """Modèle en 4DDL imposé (ou `ddl`), machine à régime imposé (celle du banc J1)."""
    return modele_depuis_navire(ar.regime_impose(donnees(navire)), ddl, desactives=desactives)


def _dans(x: float | None, cible: float, tolerance: float) -> bool:
    return x is not None and math.isfinite(x) and abs(x / cible - 1.0) <= tolerance


# --- E3-1 : extinction de roulis --------------------------------------------------------------------------------------
def analyser_extinction(t: np.ndarray, phi: np.ndarray) -> tuple[float | None, float | None, float | None]:
    """(période moyenne par les passages par zéro descendants, a, b) d'une extinction ; φ en rad.

    a, b : moindres carrés de Δφ = a·φ_m + b·φ_m² (degrés), Δφ décrément d'une demi-oscillation entre deux extrema
    successifs, φ_m leur moyenne ; extrema retenus au-dessus de 0,2°."""
    zeros = [t[i] - phi[i] * (t[i + 1] - t[i]) / (phi[i + 1] - phi[i])
             for i in range(len(phi) - 1) if phi[i] > 0.0 >= phi[i + 1]]
    periode = float(np.mean(np.diff(zeros))) if len(zeros) >= 2 else None
    deg = np.degrees(np.abs(phi))
    extrema = [deg[i] for i in range(1, len(deg) - 1)
               if deg[i] >= deg[i - 1] and deg[i] > deg[i + 1] and deg[i] > 0.2]
    if len(extrema) < 3:
        return periode, None, None
    x = np.array([(u + v) / 2.0 for u, v in zip(extrema, extrema[1:])])
    y = np.array([u - v for u, v in zip(extrema, extrema[1:])])
    a, b = np.linalg.lstsq(np.column_stack((x, x * x)), y, rcond=None)[0]
    return periode, float(a), float(b)


def essai_E3_1(navire: str):
    g = grandeurs(navire)
    T_gm, T_c = periode_gm(g), periode_couplee(g)
    m = modele4(navire, ar.sans_modules_sauf("coque", "roulis"))
    etat = m.etat_initial(eta=[0.0, 0.0, 0.0, PHI_0, 0.0, 0.0])
    serie = ar.simuler(m, etat, (), duree=8.0 * T_gm, env=environnement_essai(donnees(navire)), sonder_tous=1,
                       essai="E3-1", Lpp=g["Lpp"])
    T, a, b = analyser_extinction(serie.t, serie.rec.eta[:, ROULIS])
    mesures = [
        Mesure("période propre / T_φ = 2π·√((I_xx + J_xx)/(m·g·GM))", f"{_n(T)} s", f"{_n(T_gm)} s",
               f"±{_n(100 * TOLERANCE_PERIODE_GM, 0)} %", _dans(T, T_gm, TOLERANCE_PERIODE_GM)),
        Mesure("période propre / modèle couplé T_c (embardée libre)", f"{_n(T)} s", f"{_n(T_c)} s",
               f"±{_n(100 * TOLERANCE_PERIODE_COUPLEE, 0)} %", _dans(T, T_c, TOLERANCE_PERIODE_COUPLEE)),
        Mesure("coefficient d'extinction a (Δφ = a·φ_m + b·φ_m²)", _n(a, 3), f"{_n(g['a'], 3)} ([roulis])"),
        Mesure("coefficient d'extinction b (1/°)", _n(b, 4), f"{_n(g['b'], 4)} ([roulis])"),
    ]
    titre = f"{navire} : extinction de roulis depuis 5°, navire stoppé"
    return mesures, [Trace("j3_extinction", serie, "roulis", titre)]


# --- E3-2 : gîte en giration -----------------------------------------------------------------------------------------
@functools.cache
def point_giration(navire: str):
    d = ar.regime_impose(donnees(navire))
    m = modele4(navire, MODULES_HORS_REFERENCE)
    env = environnement_essai(d)
    U0 = vitesse_essai(d)
    if a_pas_variable(d):
        point = point_autopropulsion_pas(m, U0, noms_helices(d), noms_safrans(d), env)
    else:
        point = point_autopropulsion(m, U0, regime_depart=U0 / d["helices"][0]["D_P"], env=env,
                                     helices=noms_helices(d), safrans=noms_safrans(d))
    return m, point, env, U0


@functools.cache
def giration(navire: str, sens: int) -> ar.Serie:
    m, point, env, U0 = point_giration(navire)
    psi0 = float(point.etat.eta[5])
    ordres = {**point.ordres_barre(sens * BARRE), **point.ordres_propulsion}
    return ar.simuler(m, point.etat, [(0.0, ordres)], duree=200.0 * grandeurs(navire)["Lpp"] / U0, env=env,
                      arret=lambda e, t: abs(float(e.eta[5]) - psi0) >= 3.0 * math.pi, sonder_tous=5,
                      essai="E3-2", U0=U0, Lpp=grandeurs(navire)["Lpp"])


def analyser_giration(serie: ar.Serie, sens: int, g: dict[str, float]) -> dict[str, float]:
    """Transitoire vers l'intérieur (avant 90° de changement de cap), pointe vers l'extérieur et gîte établie (360 à
    540°), vitesse V et rayon R moyens, gîte de la formule (en degrés)."""
    rec = serie.rec
    phi = np.degrees(rec.eta[:, ROULIS])
    dpsi = np.abs(rec.psi - rec.psi[0])
    debut = dpsi < 0.5 * math.pi
    etabli = dpsi >= 2.0 * math.pi
    V = np.hypot(rec.nu[etabli, 0], rec.nu[etabli, 1])
    r = np.abs(rec.nu[etabli, 5])
    V_m, R_m = float(np.mean(V)), float(np.mean(V / r))
    formule = -sens * math.degrees(V_m ** 2 * (g["KG"] - g["d"] / 2.0) / (G_NORMALE * R_m * g["GM"]))
    return {"interieur": float(np.max(sens * phi[debut])), "exterieur": float(np.min(sens * phi)),
            "etabli": float(np.mean(phi[etabli])), "V": V_m, "R": R_m, "formule": formule,
            "t_interieur": float(rec.t[debut][int(np.argmax(sens * phi[debut]))])}


def essai_E3_2(navire: str):
    g = grandeurs(navire)
    mesures, traces = [], []
    for sens in (+1, -1):
        serie = giration(navire, sens)
        x = analyser_giration(serie, sens, g)
        bord = "tribord" if sens > 0 else "bâbord"
        rapport = x["etabli"] / x["formule"]
        mesures += [
            Mesure(f"barre 35° {bord} : transitoire initial vers l'intérieur (gîte du côté de la barre)",
                   f"{_n(x['interieur'])}° à {_n(x['t_interieur'], 1)} s", "> 0°", "côté",
                   x["interieur"] > 0.0),
            Mesure(f"barre 35° {bord} : gîte établie (360 à 540°), vers l'extérieur",
                   f"{_s(x['etabli'])}°", ("< 0°" if sens > 0 else "> 0°") + " (bâbord < 0)", "côté",
                   sens * x["etabli"] < 0.0),
            Mesure(f"barre 35° {bord} : gîte établie / formule V²·(KG − d/2)/(g·R·GM) "
                   f"(V {_n(x['V'] / NOEUD, 1)} nœuds, R {_n(x['R'] / g['Lpp'])} L)",
                   _n(rapport), f"{_s(x['formule'])}°",
                   f"{_n(RAPPORT_FORMULE[0], 1)} à {_n(RAPPORT_FORMULE[1], 1)}",
                   RAPPORT_FORMULE[0] <= rapport <= RAPPORT_FORMULE[1]),
            Mesure(f"barre 35° {bord} : pointe de gîte vers l'extérieur (valeur absolue)",
                   f"{_n(-x['exterieur'])}°"),
        ]
        if navire == FERRY_MAQUETTE and sens > 0:
            mesures += [
                Mesure("gîte établie, calcul publié (2019A, Fig. 7)", f"{_s(x['etabli'])}°",
                       f"{_s(OKUDA_2019A_CALCUL_DEG)}°", f"±{_n(OKUDA_2019A_TOLERANCE_DEG)}°",
                       abs(x["etabli"] - OKUDA_2019A_CALCUL_DEG) <= OKUDA_2019A_TOLERANCE_DEG),
                Mesure("gîte établie, essai libre (2019A, Fig. 7 ; le MMG la sous-estime)", f"{_s(x['etabli'])}°",
                       f"{_s(OKUDA_2019A_ESSAI_DEG)}°"),
                Mesure("transitoire vers l'intérieur et pointe vers l'extérieur, calcul publié (2019A, Fig. 7)",
                       f"{_s(x['interieur'])}° ; {_s(x['exterieur'])}°",
                       f"{_s(OKUDA_2019A_CALCUL_INTERIEUR_DEG)}° ; {_s(OKUDA_2019A_CALCUL_POINTE_DEG)}°"),
            ]
        traces.append(Trace(f"j3_giration_{'td' if sens > 0 else 'bd'}", serie, "roulis",
                            f"{navire} : giration 35° {bord}, gîte (vitesse d'essai)"))
    return mesures, traces


# --- E3-3 : gîte sous le vent ----------------------------------------------------------------------------------------
def environnement_vent(navire: str, noeuds: float = VENT_NOEUDS):
    """Vent de travers venant de bâbord (Ouest, navire cap au Nord grille) : il va vers l'Est (repère de calcul)."""
    env = environnement_essai(donnees(navire))
    env.vent_vrai_10m = np.array([0.0, noeuds * NOEUD])
    return env


def _moments_vent(m, etat, env) -> tuple[float, float]:
    _, ctx = evaluer(m, etat, Commandes(), env)
    return float(ctx["vent"]["K_W"]), float(ctx["vent"]["Y_W"])


def essai_E3_3(navire: str):
    g = grandeurs(navire)
    env = environnement_vent(navire)
    raideur = g["m"] * G_NORMALE * g["GM"]
    T = periode_gm(g)
    # Navire tenu : roulis seul libre (cavalement, embardée, lacet bloqués).
    tenu = modele4(navire, ar.sans_modules_sauf("coque", "vent", "roulis"), ddl=(ROULIS,))
    serie_tenu = ar.simuler(tenu, tenu.etat_initial(), (), duree=12.0 * T, env=env, sonder_tous=5, essai="E3-3",
                            Lpp=g["Lpp"])
    fin = serie_tenu.t >= serie_tenu.t[-1] - 2.0 * T
    phi_tenu = math.degrees(float(np.mean(serie_tenu.rec.eta[fin, ROULIS])))
    K_W, _ = _moments_vent(tenu, tenu.etat_initial(), env)
    attendu_tenu = math.degrees(math.asin(K_W / raideur))
    # Navire libre : coque, vent et roulis, sans propulsion.
    libre = modele4(navire, ar.sans_modules_sauf("coque", "vent", "roulis"))
    serie_libre = ar.simuler(libre, libre.etat_initial(), (), duree=max(600.0, 20.0 * T), env=env, sonder_tous=5,
                             essai="E3-3", Lpp=g["Lpp"])
    fin = serie_libre.t >= serie_libre.t[-1] - 2.0 * T
    phi_libre = math.degrees(float(np.mean(serie_libre.rec.eta[fin, ROULIS])))
    dernier = EtatNavire(serie_libre.rec.eta[-1].copy(), serie_libre.rec.nu[-1].copy(), np.zeros(0))
    K_W_l, Y_W_l = _moments_vent(libre, dernier, env)
    attendu_libre = math.degrees(math.asin((K_W_l + g["z_H"] * Y_W_l) / raideur))
    derive = float(np.hypot(*serie_libre.rec.nu[-1, 0:2]))
    cap = math.degrees(float(serie_libre.rec.psi[-1] - serie_libre.rec.psi[0]))
    mesures = [
        Mesure(f"vent de {_n(VENT_NOEUDS, 0)} nœuds par le travers bâbord, navire tenu : gîte établie",
               f"{_s(phi_tenu)}°", f"{_s(attendu_tenu)}° = asin(K_W/(m·g·GM)), K_W du module vent",
               f"±{_n(100 * TOLERANCE_VENT_TENU, 0)} %", _dans(phi_tenu, attendu_tenu, TOLERANCE_VENT_TENU)),
        Mesure(f"navire libre, après {_n(serie_libre.t[-1], 0)} s (dérive {_n(derive / NOEUD)} nœuds, "
               f"cap {_s(cap, 0)}°) : gîte établie", f"{_s(phi_libre)}°",
               f"{_s(attendu_libre)}° = asin((K_W + z_H·Y_W)/(m·g·GM)), K_W et Y_W du module vent",
               f"±{_n(100 * TOLERANCE_VENT_LIBRE, 0)} %", _dans(phi_libre, attendu_libre, TOLERANCE_VENT_LIBRE)),
    ]
    return mesures, [Trace("j3_vent_tenu", serie_tenu, "roulis", f"{navire} : vent de travers, navire tenu"),
                     Trace("j3_vent_libre", serie_libre, "roulis", f"{navire} : vent de travers, navire libre")]


# --- Catalogue -------------------------------------------------------------------------------------------------------
DEFINITIONS: tuple[DefinitionEssai, ...] = tuple(
    [DefinitionEssai(n, "E3-1", GROUPE, "Extinction de roulis (navire stoppé, 5°)", f"{S_2019A} ; {S_NOTE}",
                     functools.partial(essai_E3_1, n)) for n in (KVLCC2, FERRY, FERRY_MAQUETTE, COTE_D_OPALE)]
    + [DefinitionEssai(n, "E3-2", GROUPE, "Gîte en giration (barre ±35°, vitesse d'essai)",
                       f"{S_2019A}, Fig. 7 ; {S_NOTE}", functools.partial(essai_E3_2, n))
       for n in (KVLCC2, FERRY, FERRY_MAQUETTE, COTE_D_OPALE)]
    + [DefinitionEssai(n, "E3-3", GROUPE, f"Gîte sous vent de travers ({_n(VENT_NOEUDS, 0)} nœuds)",
                       f"Fujiwara et al. 2005, éq. (26) ; {S_NOTE}", functools.partial(essai_E3_3, n))
       for n in (KVLCC2, FERRY, COTE_D_OPALE)]
)


def definitions(navire: str, groupes) -> list[DefinitionEssai]:
    return [d for d in DEFINITIONS if d.navire == navire and d.groupe in groupes]


REFERENCES_J3 = (
    "Okuda R., Yasukawa H., Sano M., Hirata N., Matsuda A. (2019). Maneuvering simulations of a twin-propeller and "
    "twin-rudder ship by an equivalent single-rudder model. Conf. Proc. JASNAOE 29:477-482, éq. (5) à (9), tableaux 4 "
    "et 5, Fig. 7. https://doi.org/10.14856/conf.29.0_477",
    "SIMMAN 2008 — MOERI Tanker KVLCC2, Geometry and Conditions (GM, ixx/B). FORCE Technology. "
    "http://www.simman2008.dk/KVLCC/KVLCC2/kvlcc2_geometry.html",
)
REFERENCES_J3_UTILES = (
    "Yasukawa H., Sakuno R., Yoshimura Y. (2019). Practical maneuvering simulation method of ships considering the "
    "roll-coupling effect. J Mar Sci Technol 24:1280-1296. https://doi.org/10.1007/s00773-019-00625-4",
    "Himeno Y. (1981). Prediction of ship roll damping — state of the art. Univ. of Michigan, rapport 239.",
)

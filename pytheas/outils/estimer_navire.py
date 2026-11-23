# ETDEL © 2026 — outil : fiche physique complète d'un navire par estimation, pour qu'il soit jouable en cabine comme au trafic
"""Écrit dans un navire.toml toutes les sections de la physique à partir des grandeurs de sa section [estimation].

    python -m pytheas.outils.estimer_navire [noms...]        # sans nom : tous les navires à [estimation]

ETDEL, 07/11/2026 : chaque navire de la base peut être un navire de trafic ou une cabine ; plus de fiche réservée au trafic.
Méthodes, celles des fiches déjà construites et validées au banc (`docs/recherches/ferry_eflexer_estime.md`, `j10_pnj.md` § 10) :

- masses ajoutées et dérivées linéaires : Söding, Clarke (1983), Kijima et al. (1990), ramenés à un navire de référence par la
  méthode de Taimuri et al. (2020, éq. 24) : C = C_formule(navire) × C_publié(référence) / C_formule(référence) ;
- résistance : Holtrop & Mennen (1982, 1984, `pytheas.outils.holtrop`), puis calage nommé sur la vitesse de service à la puissance
  de service (ΔC_A, ou k_W sur la seule résistance de vagues pour la pêche) ;
- hélice : série B de Wageningen (`wageningen_b`), A_E/A_0 de Keller, sillage et succion de Holtrop & Mennen ;
- safran : surface de Det Norske Veritas ou rapport du navire de référence, f_α de Fujii ;
- fardage : surfaces mesurées sur le modèle 3D du navire s'il est installé, méthode de Fujiwara et al. (2005) ;
- machine, transmetteur, roulis, instruments : ceux de la référence, mis à l'échelle.

Familles ([estimation] famille) : « mono » (une hélice à pas fixe, deux-temps lent réversible, référence KVLCC2), « bi » (deux hélices à
pas variable, deux safrans, référence ferry d'Okuda et al. 2021 par la fiche de l'E-Flexer), « peche » (une hélice à pas fixe, inverseur-
réducteur, référence chalutier de Kim & Lee 2021 et fiche `peche_chalutier`), « copie » (physique d'un navire de la base, reprise telle quelle).

En fin de fiche, le pilote automatique des navires écrits est réglé : gain et contre-barre cherchés au banc du pilote,
écrits dans leur section [pilote] (§ 6.9, `pytheas.banc_essais.essais_pilote`, comme `python -m pytheas.banc_essais
--regler-pilote`).

Seules les sections de la physique, des capteurs et [sources] sont réécrites ; toute autre section ([identite], [estimation], [dimensions], [ais],
[postes_de_vue], [silhouette], [fiche], [apparence], [modele_3d]…) et les commentaires d'en-tête écrits à la main sont gardés.
Outil hors exécution : il ne tourne jamais dans le serveur. Le résultat ne dépend que des entrées.

Références : voir la section [sources] des fiches écrites, et Yasukawa & Yoshimura (2015), Okuda et al. (2021), Kim & Lee (2021), Taimuri et al. (2020).
"""

from __future__ import annotations

import argparse
import copy
import json
import math
import re
import sys
import tempfile
import tomllib
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

import numpy as np

from pytheas.commun.bibliotheque import chemin_navire, lire_navire, lister_navires
from pytheas.outils import holtrop as hm
from pytheas.outils.holtrop import Appendice, Carene
from pytheas.serveur.physique import quatre_quadrants as qq
from pytheas.serveur.physique.wageningen_b import AE_A0_MAX, AE_A0_MIN, K_Q, K_T

NOEUD = 1852.0 / 3600.0
RHO = 1025.0
# Sections réécrites par l'outil ; toute autre section de la fiche est gardée telle quelle (sous-tables comprises).
SECTIONS_ECRITES = ("sources", "masse", "coque", "machine", "transmetteur", "helices", "safrans", "safran_equivalent", "propulseurs", "vent", "roulis", "essais",
                    "sondeur", "loch", "compas")
ORDRE_FIN = ("ais", "postes_de_vue", "silhouette", "fiche", "apparence", "modele_3d")
# Réglages du navire de référence bi-hélice : rapports publié / formule sur le ferry d'Okuda et al. 2021 (fiche de l'E-Flexer, § 3.3 et 3.4).
RAPPORTS_OKUDA = {"m_x": 0.007 / 0.0152, "m_y": 0.134 / 0.177, "J_z": 0.008 / 0.0089,
                  "Y_v": 1.417, "Y_r": 0.995, "N_v": 1.320, "N_r": 1.538}
# Chalutier de 85 m de Kim & Lee 2021, tableau 5 : formule modifiée pour les chalutiers / Kijima (fiche `peche_chalutier`).
RAPPORTS_CHALUTIER = {"Y_v": 0.9607, "Y_r": 1.1745, "N_v": 0.9206, "N_r": 0.9633}
K_BORD_CHALUTIERS = 0.1487     # 2d/L au bord du domaine des chalutiers (Kim & Lee 2021, tableau 2), N′_r prolongé linéairement au-delà
# Anciennes clés d'une fiche réservée au trafic, retirées de [identite].
CLES_RETIREES = re.compile(r"^(fiche|gabarit_physique)\s*=")
FRACTIONS_REGIME_MONO = (26.0 / 76.3, 38.0 / 76.3, 52.0 / 76.3, 73.71 / 76.3)    # crans du KVLCC2 rapportés à son régime MCR
PUISSANCE_SERVICE_MONO = 0.90   # fraction du MCR à la vitesse de service, régime 0,966 du MCR (loi de l'hélice, marge de mer de 10 % ; comme le KVLCC2)
PUISSANCE_SERVICE_BI = 0.875    # milieu de 85-90 % du MCR à la vitesse de service (critère E1 de l'E-Flexer)
PAS_AVANT_TOUTE_BI = 0.942      # fraction de P_D_max de la position En avant toute de l'E-Flexer
P_D_SERVICE_BI = 1.074          # P/D de l'E-Flexer à cette position (0,942 × 1,1399)


class ErreurEstimation(ValueError):
    pass


# --- Formules de coefficients -------------------------------------------------------------------------------------

def kijima(L: float, B: float, d: float, Cb: float) -> dict[str, float]:
    """Kijima et al. (1990), lues dans Kim & Lee (2021, éq. 7), converties au MMG (β = −v′ ; fiche de l'E-Flexer, § 3.4)."""
    k = 2.0 * d / L
    x = d / B
    return {"Y_v": -(0.5 * math.pi * k + 1.4 * Cb * B / L),
            "Y_r_m": -1.5 * Cb * B / L,                     # Y′_r − m′ − m′_x
            "N_v": -k,
            "N_r": -0.54 * k + k * k,
            "Y_vvv": 2.5 * x * (1.0 - Cb) + 0.5,
            "Y_vvr": 5.95 * x * (1.0 - Cb),
            "Y_vrr": 1.5 * x * Cb - 0.65,
            "Y_rrr": 0.343 * x * Cb - 0.07,
            "N_vvr": -0.5 * x * Cb + 0.05,
            "N_vrr": -(57.5 * (Cb * B / L) ** 2 - 18.4 * Cb * B / L + 1.6),
            "N_rrr": 0.5 * Cb * B / L - 0.09}


def masses_formules(L: float, B: float, d: float, Cb: float, volume: float) -> dict[str, float]:
    """Söding (m′_x) et Clarke 1983 (m′_y, J′_z), adimensionnement du MMG (m′ par ½ρL²d, J′ par ½ρL⁴d) ; MSS `clarke83.m`."""
    s = math.pi * (d / L) ** 2
    return {"m_x": 5.4 * volume ** (5.0 / 3.0) / (L ** 4 * d),
            "m_y": s * (1.0 + 0.16 * Cb * B / d - 5.1 * (B / L) ** 2) * L / d,
            "J_z": s * (1.0 / 12.0 + 0.017 * Cb * B / d - 0.33 * B / L) * L / d}


def f_alpha_fujii(H_R: float, A_R: float) -> tuple[float, float]:
    """(f_α, Λ) : formule de Fujii, 6,13·Λ/(Λ + 2,25), Λ = H_R²/A_R (Yasukawa & Yoshimura 2015, éq. 38)."""
    lam = H_R * H_R / A_R
    return 6.13 * lam / (lam + 2.25), lam


def surface_dnv(L: float, B: float, d: float) -> float:
    """Surface de safran de Det Norske Veritas (Molland & Turnock 2007) : A_R = T·L/100·(1 + 25·(B/L)²)."""
    return d * L / 100.0 * (1.0 + 25.0 * (B / L) ** 2)


def C_D_transversal(B: float, d: float) -> float:
    """C_D de la traînée transversale en 2D : droite de Hoerner entre les deux navires de la base, B/(2d) = 1,394 (0,854) et 2,172 (0,64)."""
    return 0.854 + (0.64 - 0.854) * (B / (2.0 * d) - 1.394) / (2.172 - 1.394)


# --- Hélice -------------------------------------------------------------------------------------------------------

def pas_pour_KT(J: float, cible: float, AE: float, Z: int) -> float:
    """P/D donnant K_T(J, P/D) = cible, série B (K_T croît avec le pas à J donné dans ce domaine)."""
    bas, haut = 0.2, 2.2
    for _ in range(60):
        milieu = 0.5 * (bas + haut)
        if K_T(J, milieu, AE, Z) < cible:
            bas = milieu
        else:
            haut = milieu
    return 0.5 * (bas + haut)


def keller_borne(poussee: float, D: float, Z: int, immersion: float, K: float) -> float:
    return min(max(hm.keller(poussee, D, Z, immersion, K), AE_A0_MIN), AE_A0_MAX)


def polynomes_helice(P_D: float, AE: float, Z: int) -> dict[str, Any]:
    """K_T(J) et K_Q(J) du 2e degré ajustés sur la série B de J = 0 à 90 % du zéro de poussée."""
    J0 = 0.05
    while K_T(J0, P_D, AE, Z) > 0.0 and J0 < 2.0:
        J0 += 0.002
    J_lim = round(0.9 * J0, 3)
    J = np.linspace(0.0, J_lim, 60)
    kt = np.array([K_T(j, P_D, AE, Z) for j in J])
    kq = np.array([K_Q(j, P_D, AE, Z) for j in J])
    k2, k1, k0 = np.polyfit(J, kt, 2)
    q2, q1, q0 = np.polyfit(J, kq, 2)
    ecart = float(np.abs(k0 + k1 * J + k2 * J * J - kt).max())
    return {"J_lim": J_lim, "J0": J0, "k_0": float(k0), "k_1": float(k1), "k_2": float(k2), "K_Q": [float(q0), float(q1), float(q2)], "ecart_KT": ecart}


def quatre_quadrants_estimes(P_D: float, poly: dict) -> dict[str, Any]:
    """Méthode du ferry d'Hiroshima et du chalutier (note j4 § 2.3 à 2.6) : forme B4-70, ancres s_T(0) par continuité, ±180° au point fixe
    arrière K_T0r = 0,60·k_0 (KVLCC1, Kitagawa 2015), ±90° à la moyenne ; s_Q constant, rapport des K_Q au point fixe."""
    serie_P_D = min(max(P_D, 0.8), 1.0)
    serie = qq.SerieB4_70(serie_P_D)
    k0 = poly["k_0"]
    s0 = k0 / serie.K_T(0.0)
    s180 = 0.60 * k0 / abs(serie.C_T(math.pi) * qq.facteur_K(0.0))
    s90 = 0.5 * (s0 + s180)
    r = poly["K_Q"][0] / serie.K_Q(0.0)
    return {"serie_P_D": serie_P_D, "J_lim": poly["J_lim"], "ancres_beta_deg": [-180.0, -90.0, 90.0, 180.0],
            "ancres_s_T": [s180, s90, s90, s180], "K_Q": poly["K_Q"], "ancres_s_Q": [r, r, r, r], "succion": "takashina", "P_D": P_D,
            "main": "droite", "Y_etoile_arriere": -0.048, "N_etoile_arriere": 0.0166}     # moyennes de Kitagawa 2024 (§ 5.4)


# --- Carène -------------------------------------------------------------------------------------------------------

@dataclass
class Navire:
    nom: str
    est: dict
    dim: dict
    silhouette: dict
    postes: dict
    Lpp: float
    B: float
    d: float
    Cb: float
    volume: float
    L_OA: float
    V: float
    L_wl: float = 0.0
    lcb: float = 0.0
    x_G: float = 0.0
    notes: list[str] = field(default_factory=list)


def lcb_guldhammer(V: float, L: float) -> float:
    """lcb (% de L, > 0 sur l'avant de ½L) de Guldhammer & Harvald, 9,4 − 43,8·Fn (lu dans Chalfant et al., § IX-H)."""
    return 9.4 - 43.8 * V / math.sqrt(hm.G_NORMALE * L)


def carene_estimee(n: Navire, appendices: tuple[Appendice, ...]) -> Carene:
    """Carène de Holtrop & Mennen, formes comme la fiche de l'E-Flexer (holtrop.ferry_eflexer) : C_M de Kerlen, C_WP = 0,73·C_P + 0,29 ;
    bulbe et tableau dans les rapports de l'exemple de [HM82], s'ils sont annoncés dans [estimation]."""
    Cb_pp = n.Cb
    C_M = 1.006 - 0.0056 * Cb_pp ** -3.56
    C_P = n.volume / (n.L_wl * n.B * n.d) / C_M
    C_WP = min(0.73 * C_P + 0.29, 0.97)
    bulbe = bool(n.est.get("bulbe", True))
    tableau = bool(n.est.get("tableau", True))
    return Carene(L=n.L_wl, B=n.B, T_F=n.d, T_A=n.d, volume=n.volume, lcb=n.lcb, C_M=C_M, C_WP=C_WP,
                  A_BT=(20.0 / (32.0 * 10.0 * 0.98) * n.B * n.d * C_M) if bulbe else 0.0, h_B=0.40 * n.d if bulbe else 0.0,
                  A_T=(16.0 / (32.0 * 10.0 * 0.98) * n.B * n.d * C_M) if tableau else 0.0, C_stern=0.0, appendices=appendices,
                  rho=RHO, nu=1.188e-6, version_forme=1984, version_vagues=1984)


def vitesses_courbe(n: Navire, Vmax_noeuds: float) -> list[float]:
    """Vitesses de la courbe R′(U) : de 1 nœud à Vmax, par pas ronds, Fn ≤ 0,40 (limite de la formule de vagues programmée)."""
    plafond = 0.399 * math.sqrt(hm.G_NORMALE * n.L_wl) / NOEUD
    pas = 0.5 if Vmax_noeuds < 13.0 else 1.0
    depart = pas * math.ceil(1.0 / pas)
    sortie, u = [], depart
    while u <= min(Vmax_noeuds, plafond) + 1e-9:
        sortie.append(round(u, 2))
        u += pas
    if sortie[-1] < min(Vmax_noeuds, plafond) - 1e-3:
        sortie.append(round(min(Vmax_noeuds, plafond), 2))
    return sortie


def caler_resistance(c: Carene, V: float, n_ts: float, D: float, Z: int, w: float, t: float, eta_R: float, P_cible: float,
                     lignes: int, AE: float) -> tuple[float, float]:
    """(k_R, P/D) : facteur sur la résistance de la méthode et pas de l'hélice tels qu'à V, au régime n, l'équilibre poussée × (1 − t) = résistance
    absorbe la puissance P_cible par ligne (eau calme, sans vent). Dichotomie : la puissance croît avec k_R."""
    R_H = hm.resistance(c, V).R_total
    J = V * (1.0 - w) / (n_ts * D)

    def essai(k: float) -> tuple[float, float]:
        cible = k * R_H / (1.0 - t) / lignes / (RHO * n_ts ** 2 * D ** 4)
        P_D = pas_pour_KT(J, cible, AE, Z)
        return P_D, 2.0 * math.pi * RHO * n_ts ** 3 * D ** 5 * K_Q(J, P_D, AE, Z) / eta_R

    bas, haut = 0.2, 4.0
    for _ in range(60):
        k = 0.5 * (bas + haut)
        if essai(k)[1] < P_cible:
            bas = k
        else:
            haut = k
    k = 0.5 * (bas + haut)
    return k, essai(k)[0]


def table_resistance(c: Carene, Lpp: float, d: float, vitesses: list[float], k_W: float = 1.0) -> dict[str, list[float]]:
    """[coque.resistance] : R′(U) = R/(½ρ·Lpp·d·U²), `k_W` multipliant la seule résistance de vagues."""
    U, R = [], []
    for u, res, rp in hm.courbe_R_prime(c, Lpp, d, vitesses):
        U.append(u)
        R.append(rp if k_W == 1.0 else hm.R_prime(res.R_total + (k_W - 1.0) * res.R_W, c.rho, Lpp, d, res.V))
    return {"U_noeuds": U, "R_prime": R}


# --- Fardage ------------------------------------------------------------------------------------------------------

def fardage(n: Navire, H_BR: float) -> tuple[dict[str, float], str]:
    """Surfaces de Fujiwara et al. (2005) : mesurées en projection sur le modèle 3D installé dans le dossier du navire, sinon sur [silhouette]."""
    glb = chemin_navire(n.nom).parent / "modele_importe.glb"
    fb = float(n.silhouette["franc_bord"])
    if glb.is_file():
        from PIL import Image, ImageDraw

        from pytheas.outils.importer_modele import lire_modele
        scene = lire_modele(glb)
        objets = [o for o in scene.objets if "LOD0" in o.nom]
        ech = max(0.08, n.L_OA / 2500.0)
        haut_max = max(float(o.positions[:, 1].max()) for o in objets) + 1.0
        marge = 2.0
        cote = Image.new("1", (int((n.L_OA + 2 * marge) / ech), int(haut_max / ech)), 0)
        face = Image.new("1", (int((n.B * 1.8 + 2 * marge) / ech), int(haut_max / ech)), 0)
        dc, df = ImageDraw.Draw(cote), ImageDraw.Draw(face)
        for o in objets:
            tri = o.positions[o.triangles]
            tri = tri[tri[:, :, 1].max(axis=1) > 0.0]
            xs = (-tri[:, :, 2] + 0.5 * n.L_OA + marge) / ech          # x navire, depuis l'arrière de L_OA
            ys = (haut_max - np.maximum(tri[:, :, 1], 0.0)) / ech
            xf = (tri[:, :, 0] + 0.9 * n.B + marge) / ech
            for a, b, e in zip(xs, ys, xf):
                dc.polygon([(a[0], b[0]), (a[1], b[1]), (a[2], b[2])], fill=1)
                df.polygon([(e[0], b[0]), (e[1], b[1]), (e[2], b[2])], fill=1)
        c = np.asarray(cote, dtype=bool)
        f = np.asarray(face, dtype=bool)
        lignes, colonnes = np.nonzero(c)
        hauteurs = haut_max - (lignes + 0.5) * ech
        abscisses = (colonnes + 0.5) * ech - marge - 0.5 * n.L_OA
        A_L = float(c.sum()) * ech * ech
        return ({"A_F": float(f.sum()) * ech * ech, "A_L": A_L, "A_OD": float((hauteurs > fb).sum()) * ech * ech,
                 "C": float(abscisses.mean()), "H_C": float(hauteurs.mean()), "H_BR": H_BR},
                f"surfaces mesurées en projection sur le modèle 3D du navire (mailles de {ech:.2f} m) au-dessus de la flottaison")
    s = n.silhouette
    long_ch = float(s["chateau_avant"]) - float(s["chateau_arriere"])
    h_ch = float(s["chateau_hauteur"])
    A_coque = n.L_OA * fb
    A_ch = long_ch * h_ch
    A_L = A_coque + A_ch
    x_ch = 0.5 * (float(s["chateau_avant"]) + float(s["chateau_arriere"]))
    return ({"A_F": n.B * (fb + 0.8 * h_ch), "A_L": A_L, "A_OD": A_ch, "C": A_ch * x_ch / A_L, "H_C": (A_coque * 0.5 * fb + A_ch * (fb + 0.5 * h_ch)) / A_L, "H_BR": H_BR},
            "surfaces calculées sur [silhouette] (modèle 3D absent)")


def section_vent(n: Navire) -> tuple[dict, list[str]]:
    from pytheas.outils.importer_modele import HAUTEUR_YEUX, TOIT_TIMONERIE
    H_BR = float(n.postes["hauteur_oeil"]) - HAUTEUR_YEUX + TOIT_TIMONERIE     # toit de la timonerie
    surfaces, methode = fardage(n, H_BR)
    valeurs = {"methode": "fujiwara_2005", "L_OA": n.L_OA, **surfaces, "x_milieu_L_OA": 0.0}
    return valeurs, [f"ESTIME : méthode de Fujiwara, Ueno et Ikeda (2005) (pytheas/serveur/physique/vent.py) ; {methode} ; H_BR : toit de la timonerie, ",
                     "au-dessus de la flottaison. C : centre de A_L en avant du milieu de L_OA, H_C : sa hauteur au-dessus de la flottaison."]


# --- Sections communes ---------------------------------------------------------------------------------------------

def stabilite(n: Navire, c: Carene) -> tuple[float, float]:
    """(KM, z_G), ESTIME : KB = d·(5/6 − C_b/(3·C_WP)) (Normand), BM = C_I·B²/(C_b·d), C_I = 0,1216·C_WP − 0,041 (Murray) ; z_G = GM − KM + d."""
    KB = n.d * (5.0 / 6.0 - n.Cb / (3.0 * c.C_WP))
    BM = (0.1216 * c.C_WP - 0.041) * n.B * n.B / (n.Cb * n.d)
    KM = KB + BM
    return KM, float(n.est["GM"]) - KM + n.d


def sections_instruments(n: Navire, ref: dict) -> list[tuple[str, dict, list[str]]]:
    return [("sondeur", {"x_avant": 0.25 * n.Lpp, "x_arriere": -0.25 * n.Lpp}, ["ESTIME, faute du plan d'installation : au quart avant et au quart arrière de Lpp, comme les autres navires."]),
            ("loch", {"x_avant": 0.5 * n.Lpp, "x_arriere": -0.5 * n.Lpp}, ["ESTIME : aux perpendiculaires avant et arrière (±Lpp/2), comme les autres navires."]),
            ("compas", dict(ref["compas"]), ["ESTIME, faute de courbe de déviation : déviations résiduelles reprises du navire de référence."])]


def transmetteur_mono(n_MCR: float) -> dict[str, Any]:
    noms = (("tres_lentement", "Très lentement"), ("lentement", "Lentement"), ("demi", "Demi"), ("toute", "En"))
    avant = [{"position": "stop", "libelle": "Stop", "regime_tr_min": 0.0}]
    arriere = []
    for (cle, lib), f in zip(noms[:3], FRACTIONS_REGIME_MONO[:3]):
        avant.append({"position": f"{cle}_avant", "libelle": f"{lib} en avant", "regime_tr_min": round(f * n_MCR, 2)})
        arriere.append({"position": f"{cle}_arriere", "libelle": f"{lib} en arrière", "regime_tr_min": -round(f * n_MCR, 2)})
    avant.append({"position": "avant_toute", "libelle": "En avant toute", "regime_tr_min": round(FRACTIONS_REGIME_MONO[3] * n_MCR, 2)})
    arriere.append({"position": "arriere_toute", "libelle": "En arrière toute", "regime_tr_min": -round(0.9 * n_MCR, 2)})
    return {"positions": avant, "regime_max_tr_min": round(n_MCR, 2), "positions_arriere": arriere, "regime_min_tr_min": -round(0.9 * n_MCR, 2)}


def propulseurs_etrave(n: Navire, ref: dict | None) -> list[dict]:
    """[[propulseurs]] : puissances de [estimation] propulseurs (kW) ; poussée 0,12 kN/kW et D_B en √P comme l'E-Flexer (288 kN, 3,44 m pour 2 400 kW),
    courbes de réduction de Yasukawa et al. (2011), ferry bi-hélice."""
    sortie = []
    for i, kW in enumerate(n.est.get("propulseurs", [])):
        sortie.append({"nom": f"etrave_{i + 1}", "x_prime": 0.44 - 0.02 * i, "D_B": round(3.44 * math.sqrt(float(kW) / 2400.0), 2),
                       "poussee_max_N": round(120.0 * float(kW), -2), "temps_montee_s": 5.0, "Fn": [0.0, 0.1, 0.2], "f_X": [0.0, -0.5, -1.0],
                       "f_Y": [1.0, 0.25, 0.25], "f_N": [1.0, 0.55, 0.55]})
    return sortie


def coque_par_reference(n: Navire, cr: dict, dr: dict) -> dict[str, float]:
    """Une hélice : KVLCC2 pour référence (Yasukawa & Yoshimura 2015, tableaux 1 et 3)."""
    L, B, d, Cb = n.Lpp, n.B, n.d, n.Cb
    fn, fr = masses_formules(L, B, d, Cb, n.volume), masses_formules(dr["Lpp"], dr["B"], dr["d"], dr["C_b"], dr["deplacement_volume"])
    kn, kr = kijima(L, B, d, Cb), kijima(dr["Lpp"], dr["B"], dr["d"], dr["C_b"])
    m_x = fn["m_x"] * cr["m_x_prime"] / fr["m_x"]
    m = 2.0 * Cb * B / L
    mr = 2.0 * dr["C_b"] * dr["B"] / dr["Lpp"]
    Y_r = m + m_x + kn["Y_r_m"] * (cr["Y_r_prime"] - mr - cr["m_x_prime"]) / kr["Y_r_m"]
    sortie = {"modele": "MMG", "m_x_prime": m_x, "m_y_prime": fn["m_y"] * cr["m_y_prime"] / fr["m_y"], "J_z_prime": fn["J_z"] * cr["J_z_prime"] / fr["J_z"],
              "X_vv_prime": cr["X_vv_prime"], "X_vr_prime": cr["X_vr_prime"], "X_rr_prime": cr["X_rr_prime"], "X_vvvv_prime": cr["X_vvvv_prime"],
              "Y_v_prime": kn["Y_v"] * cr["Y_v_prime"] / kr["Y_v"], "Y_r_prime": Y_r,
              "N_v_prime": kn["N_v"] * cr["N_v_prime"] / kr["N_v"], "N_r_prime": kn["N_r"] * cr["N_r_prime"] / kr["N_r"],
              "N_vvv_prime": cr["N_vvv_prime"]}
    for cle in ("Y_vvv", "Y_vvr", "Y_vrr", "Y_rrr", "N_vvr", "N_vrr", "N_rrr"):
        sortie[f"{cle}_prime"] = cr[f"{cle}_prime"] * kn[cle] / kr[cle]
    return sortie


TEXTE_COQUE_MONO = [
    "ESTIME : masses ajoutées et dérivées, méthode de référence de Taimuri et al. (2020, éq. 24), C = C_formule(ce navire) × C_publié(KVLCC2)/C_formule(KVLCC2) :",
    "Söding (m′_x), Clarke 1983 (m′_y, J′_z), Kijima et al. 1990 lues dans Kim & Lee 2021, éq. 7 (dérivées linéaires ; Y′_r par son terme Y′_r − m′ − m′_x ; termes",
    "non linéaires par le rapport des termes de Kijima de même nature). X′ et N′_vvv : valeurs du KVLCC2 (Yasukawa & Yoshimura 2015, tableau 3).",
]


def coque_basse_vitesse(n: Navire, N_rrr: float, ref_bv: dict, N_rrr_ref: float, k_A: float) -> tuple[dict, list[str]]:
    C_rY = 0.520 * min(n.Lpp / n.B, 6.9) - 1.062
    C_rN = max(0.3, ref_bv["C_rN"] * abs(N_rrr / N_rrr_ref))
    return ({"modele": "yoshimura_2009", "C_D": round(C_D_transversal(n.B, n.d), 3), "C_rY": round(C_rY, 3), "C_rN": round(C_rN, 3), "k_A": k_A,
             "beta1_deg": ref_bv["beta1_deg"], "beta2_deg": ref_bv["beta2_deg"], "r1_prime": ref_bv["r1_prime"], "r2_prime": ref_bv["r2_prime"]},
            ["ESTIME : modèle de Yoshimura (2009). C_D : droite de Hoerner en B/(2d) entre le KVLCC2 et l'E-Flexer ; C_rY = 0,520·L/B − 1,062, L/B borné à 6,9 ;",
             "C_rN : celui du navire de référence, au rapport des N′_rrr, au moins 0,3 ; k_A et bornes du raccord : valeurs du navire de référence."])


# --- Familles ------------------------------------------------------------------------------------------------------

def famille_mono(n: Navire) -> list[tuple[str, Any, list[str]]]:
    ref = lire_navire("kvlcc2")
    e = n.est
    D, Z = float(e["D_P"]), int(e.get("Z", 4))
    MCR = float(e["puissance_kW"]) * 1e3
    N_MCR = float(e["regime_tr_min"])
    n_ts = FRACTIONS_REGIME_MONO[3] * N_MCR / 60.0
    A_R = surface_dnv(n.Lpp, n.B, n.d)
    H_R = max(1.05 * D, 0.76 * n.d)
    f_alpha, lam = f_alpha_fujii(H_R, A_R)
    c = carene_estimee(n, (Appendice("safran", 2.0 * A_R, 1.4),))
    res = hm.resistance(c, n.V)
    AE = 0.65
    w, t, eta_R = 0.3, 0.2, 1.0
    for _ in range(3):
        fp = hm.facteurs_une_helice(c, res, D, AE)
        w, t, eta_R = fp.w, fp.t, fp.eta_R
        AE = keller_borne(res.R_total / (1.0 - t), D, Z, n.d - 0.55 * D, 0.2)
    P_cible = PUISSANCE_SERVICE_MONO * MCR * 0.99        # η_S = 0,99 ([HM82] p. 169)
    k_R, P_D = caler_resistance(c, n.V, n_ts, D, Z, w, t, eta_R, P_cible, 1, AE)
    delta = hm.delta_C_A_pour(c, n.V, k_R * res.R_total)
    c2 = replace(c, delta_C_A=delta)
    poly = polynomes_helice(P_D, AE, Z)
    # Quatre quadrants : ancres et succion mesurées du KVLCC2 (Kitagawa & Tsukada 2024, KVLCC1), même type d'hélice et de machine.
    r4 = ref["helices"][0]["quatre_quadrants"]
    qq4 = quatre_quadrants_estimes(P_D, poly)
    qq4.update({cle: r4[cle] for cle in ("ancres_beta_deg", "ancres_s_T", "ancres_s_Q", "succion")})
    # Lancement à l'air en marche inverse : le couple de l'air doit vaincre celui de l'eau. ESTIME : tenté à 55 % de la vitesse de service ([estimation] vitesse_lancement_air), régime de moulinet à cette vitesse (J de couple nul de la série B).
    J_Q0 = 0.05
    while K_Q(J_Q0, P_D, AE, Z) > 0.0 and J_Q0 < 2.5:
        J_Q0 += 0.002
    vitesse_air = float(e.get("vitesse_lancement_air", 0.55))
    air_freinage = min(max(vitesse_air * n.V * (1.0 - w) / (J_Q0 * D) * 60.0 / N_MCR, 0.15), 0.35)
    bl = bool(hm.avertissements_domaine(c))
    n.notes.append(f"{n.nom} : k_R {k_R:.3f}, ΔC_A {delta:.6f}, P/D {P_D:.3f}, A_E/A_0 {AE:.3f}, w {w:.3f}, t {t:.3f}, A_R {A_R:.1f} m², H_R {H_R:.2f} m, Λ {lam:.2f}, J {n.V * (1 - w) / (n_ts * D):.3f}, x_G {n.x_G:.2f} m")
    cr, dr = ref["coque"], ref["dimensions"]
    coque = coque_par_reference(n, cr, dr)
    bv, tbv = coque_basse_vitesse(n, coque["N_rrr_prime"], cr["basse_vitesse"], cr["N_rrr_prime"], 1.316 if n.Cb >= 0.75 else 1.09)
    KM, z_G = stabilite(n, c)
    dyn = copy.deepcopy(ref["machine"]["dynamique"])
    # Limiteur de couple min(1 ; a + (1 − a)·n/n_MCR) : forme du KVLCC2, a relevé au vingtième s'il le faut pour garder 1,1 fois le couple
    # de l'hélice au point fixe de 10 à 60 % du régime MCR (contrôle du § 5.4).
    q0 = poly["K_Q"][0] * RHO * (N_MCR / 60.0) ** 2 * D ** 5 * 2.0 * math.pi * (N_MCR / 60.0) / MCR
    a_lim = max(dyn["limiteur_couple"][0], *(math.ceil(20.0 * (1.1 * q0 * f * f - f) / (1.0 - f) - 1e-9) / 20.0 for f in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6)))
    dyn.update({"puissance_MCR_kW": MCR / 1e3, "limiteur_couple": [a_lim, round(1.0 - a_lim, 2)], "regime_MCR_tr_min": N_MCR, "regime_nominal_tr_min": round(N_MCR * 78.0 / 76.3, 2),
                "regime_min_tr_min": round(N_MCR * 18.0 / 76.3, 2), "regime_arriere_max_tr_min": round(0.9 * N_MCR, 2), "fraction_air_freinage": round(air_freinage, 3),
                "inertie_kg_m2": float(f"{3.0e6 * (D / 9.86) ** 5:.3g}")})
    roul = dict(ref["roulis"])
    roul.update({"GM": float(e["GM"]), "KM": round(KM, 2)})
    s0 = ref["safrans"][0]
    safran = dict(s0)
    safran.update({"H_R": round(H_R, 2), "A_R": round(A_R, 2), "t_R": round(1.0 - (0.28 * n.Cb + 0.55), 3), "f_alpha": round(f_alpha, 3),
                   "vitesse_barre_deg_s": float(e.get("vitesse_barre_deg_s", 2.34))})
    hel = {"type": "FPP", "D_P": D, "x_P_prime": -0.48, "y_P": 0.0, "t_P": round(t, 3), "w_P0": round(w, 3), "k_0": poly["k_0"], "k_1": poly["k_1"], "k_2": poly["k_2"],
           "C_1": 2.0, "C_2_beta_P_positif": 1.6, "C_2_beta_P_negatif": 1.1, "quatre_quadrants": qq4}
    propulseurs = propulseurs_etrave(n, None)
    sortie = [
        ("masse", {"masse_volumique_eau": RHO, "x_G": round(n.x_G, 2), "y_G": 0.0, "z_G": round(z_G, 2), "k_xx": float(e.get("k_xx", 0.40)), "k_zz": 0.25},
         [f"ESTIME : x_G au centre de carène de Guldhammer & Harvald, lcb = 9,4 − 43,8·Fn = {n.lcb:.2f} % de L ; z_G = GM − KM + d, voir [roulis] ; k_xx (rapporté à B) : [estimation] ; k_zz/Lpp = 0,25 (Okuda et al. 2021)."]),
        ("coque", coque, TEXTE_COQUE_MONO),
        ("coque.resistance", table_resistance(c2, n.Lpp, n.d, vitesses_courbe(n, n.V / NOEUD * 1.15)),
         [f"ESTIME : Holtrop & Mennen (1982, 1984, pytheas/outils/holtrop.py). Calage nommé : ΔC_A = {delta:.6f} (facteur {k_R:.3f} sur la résistance à {n.V / NOEUD:.1f} nœuds), pour tenir la vitesse de service à {PUISSANCE_SERVICE_MONO:.0%} du MCR.",
          f"L_WL {n.L_wl:.1f} m, C_M {c.C_M:.3f}, C_P {c.C_P:.3f}, C_WP {c.C_WP:.3f}, lcb {n.lcb:.2f} %, safran {2 * A_R:.0f} m² (1 + k2 = 1,4)." + (" Hors du domaine de la méthode : " + " ; ".join(hm.avertissements_domaine(c)) if bl else "")]),
        ("coque.basse_vitesse", bv, tbv),
        ("machine", {"type": "regime_constant"}, ["Banc J1 : régime d'hélice imposé par l'ordre « regime »."]),
        ("machine.dynamique", {k: v for k, v in dyn.items() if k != "air_lancement"},
         [f"Machine du jeu : deux-temps lent réversible à prise directe. Puissance et régime : [estimation] ; le reste : KVLCC2 (machine.py, séquence MAN ; consigne en manœuvre et programme de charge en fraction du MCR, WinGD, MIM RT-flex58T-E, tableau 5-2, LU), inertie en D⁵, régimes au prorata du MCR, ESTIME. Limiteur de couple : forme du KVLCC2, au moins 1,1 fois le couple de l'hélice au point fixe sous 60 % du régime (§ 5.4). Air de freinage admis sous {air_freinage:.0%} du MCR : régime de moulinet à {vitesse_air:.0%} de la vitesse de service (J {J_Q0:.2f} de couple nul), ESTIME."]),
        ("machine.dynamique.air_lancement", dyn["air_lancement"], ["Air de lancement : KVLCC2, ESTIME."]),
        ("transmetteur", transmetteur_mono(N_MCR), ["ESTIME : crans du KVLCC2 au prorata du régime MCR ; En avant toute à 0,966 du MCR (vitesse de service, loi de l'hélice), En arrière toute à 0,9 du MCR."]),
        ("[helices]", {k: v for k, v in hel.items() if k != "quatre_quadrants"},
         [f"ESTIME : une hélice à pas fixe, série B Z = {Z}, A_E/A_0 = {AE:.3f} (Keller, K = 0,2), P/D = {P_D:.3f} pour absorber {PUISSANCE_SERVICE_MONO:.0%} du MCR à {FRACTIONS_REGIME_MONO[3] * N_MCR:.1f} tr/min et {n.V / NOEUD:.1f} nœuds. "
          f"K_T(J) : 2e degré sur la série B de J = 0 à {poly['J_lim']:.3f} (écart maxi {poly['ecart_KT']:.4f}).",
          f"Sillage et succion : Holtrop & Mennen 1982, w = {w:.3f}, t = {t:.3f}, η_R = {eta_R:.3f}. D_P : [estimation]. Correction de giration, x′_P : KVLCC2."]),
        ("helices.quatre_quadrants", qq4, ["ESTIME : quatre quadrants, forme B4-70 et ancres mesurées du KVLCC2 (note j4 § 2.3 à 2.6 ; Kitagawa & Tsukada 2024). Efforts déséquilibrés en arrière : moyennes de Kitagawa et Tsukada 2024, hélice à droite."]),
        ("[safrans]", safran, [f"ESTIME : surface DNV (Molland & Turnock 2007), {A_R:.1f} m² ; H_R = max(1,05·D, 0,76·d), Λ = {lam:.2f}, f_α de Fujii ; 1 − t_R = 0,28·C_b + 0,55 (Kijima) ; interactions du KVLCC2 (a_H, x′_H, γ_R, ℓ′_R, ε, κ) ; appareil à gouverner à 2,34 °/s (SOLAS II-1/29) sauf [estimation]."]),
    ]
    for p in propulseurs:
        sortie.append(("[propulseurs]", p, ["ESTIME : puissance de [estimation] ; poussée 0,12 kN/kW et diamètre comme l'E-Flexer ; réduction avec la vitesse de Yasukawa et al. (2011) ; près de l'étrave."]))
    vent, tv = section_vent(n)
    sortie.append(("vent", vent, tv))
    sortie.append(("essais", {"vitesse_essai_noeuds": round(n.V / NOEUD, 2)}, ["Vitesse de service de [estimation]."]))
    sortie.append(("roulis", roul, [f"ESTIME : GM de [estimation] ; KM = {KM:.2f} m (Normand, Murray) ; bras et extinction du KVLCC2."]))
    sortie.extend(sections_instruments(n, ref))
    return sortie


def famille_bi(n: Navire) -> list[tuple[str, Any, list[str]]]:
    ref = lire_navire("ferry_eflexer")
    e = n.est
    D, Z = float(e["D_P"]), int(e.get("Z", 4))
    MCR = float(e["puissance_kW"]) * 1e3      # par ligne
    A_R = n.Lpp * n.d / 78.0                  # par safran, ESTIME : A_R/(L·d) = 1/78 comme l'E-Flexer et le FSB
    H_R = 1.08 * D
    f_alpha, lam = f_alpha_fujii(H_R, A_R)
    y_P = round(0.18 * n.B, 2)
    # Appendices bi-hélice, proportions de la fiche de l'E-Flexer.
    appendices = (Appendice("safrans", 2 * 2 * A_R, hm.UN_PLUS_K2["safrans compenses bi-helice"][0]),
                  Appendice("chaises d'arbres", 2 * 2 * 2 * (0.75 * D) * (0.2 * D), hm.UN_PLUS_K2["chaises d'arbres"][0]),
                  Appendice("arbres", 2 * math.pi * (0.15 * D) * (3.0 * D), sum(hm.UN_PLUS_K2["arbres"]) / 2.0))
    c = carene_estimee(n, appendices)
    res = hm.resistance(c, n.V)
    h0 = ref["helices"][0]
    t = float(h0["t_P"])
    w = float(h0["w_P_max"]) * math.exp(float(h0["C_0"]) * float(h0["beta_P_max"]) ** 2)
    K = 0.0 if n.V / NOEUD > 20.0 else 0.1
    AE = keller_borne(res.R_total / (1.0 - t) / 2.0, D, Z, n.d - 0.55 * D, K)
    eta_R = 0.9737 + 0.111 * (c.C_P - 0.0225 * c.lcb) - 0.06325 * 1.05
    if "regime_tr_min" in e:
        regime = float(e["regime_tr_min"])
    else:
        # Régime non publié, ESTIME : celui qui donne à la vitesse de service le même pas que l'E-Flexer (P/D 1,074) : le pas baisse quand le régime monte.
        bas, haut = 60.0, 400.0
        for _ in range(40):
            regime = 0.5 * (bas + haut)
            if caler_resistance(c, n.V, regime / 60.0, D, Z, w, t, eta_R, PUISSANCE_SERVICE_BI * MCR, 2, AE)[1] > P_D_SERVICE_BI:
                bas = regime
            else:
                haut = regime
        regime = round(regime, 1)
    n_ts = regime / 60.0
    k_R, P_D = caler_resistance(c, n.V, n_ts, D, Z, w, t, eta_R, PUISSANCE_SERVICE_BI * MCR, 2, AE)
    delta = hm.delta_C_A_pour(c, n.V, k_R * res.R_total)
    c2 = replace(c, delta_C_A=delta)
    P_D_max = P_D / PAS_AVANT_TOUTE_BI
    n.notes.append(f"{n.nom} : k_R {k_R:.3f}, ΔC_A {delta:.6f}, P/D {P_D:.3f}, P_D_max {P_D_max:.3f}, A_E/A_0 {AE:.3f}, A_R {A_R:.1f} m², H_R {H_R:.2f} m, Λ {lam:.2f}, x_G {n.x_G:.2f} m")
    cr = ref["coque"]
    L, B, d, Cb = n.Lpp, n.B, n.d, n.Cb
    fn = masses_formules(L, B, d, Cb, n.volume)
    kn = kijima(L, B, d, Cb)
    m_x = fn["m_x"] * RAPPORTS_OKUDA["m_x"]
    m = 2.0 * Cb * B / L
    coque = {"modele": "MMG", "m_x_prime": m_x, "m_y_prime": fn["m_y"] * RAPPORTS_OKUDA["m_y"], "J_z_prime": fn["J_z"] * RAPPORTS_OKUDA["J_z"],
             "Y_v_prime": kn["Y_v"] * RAPPORTS_OKUDA["Y_v"], "Y_r_prime": m + m_x + kn["Y_r_m"] * RAPPORTS_OKUDA["Y_r"],
             "N_v_prime": kn["N_v"] * RAPPORTS_OKUDA["N_v"], "N_r_prime": kn["N_r"] * RAPPORTS_OKUDA["N_r"]}
    for cle in ("X_vv", "X_vr", "X_rr", "X_vvvv", "Y_vvv", "Y_vvr", "Y_vrr", "Y_rrr", "N_vvv", "N_vvr", "N_vrr", "N_rrr"):
        coque[f"{cle}_prime"] = cr[f"{cle}_prime"]
    bv, tbv = coque_basse_vitesse(n, coque["N_rrr_prime"], cr["basse_vitesse"], cr["N_rrr_prime"], 1.09)
    KM, z_G = stabilite(n, c)
    dyn = copy.deepcopy(ref["machine"]["dynamique"])
    dyn.pop("propulseurs_mode_requis", None)
    dyn.update({"puissance_max_kW": MCR / 1e3, "regime_nominal_tr_min": regime, "inertie_kg_m2": float(f"{55000.0 * (D / 4.6) ** 5:.3g}")})
    tr = copy.deepcopy(ref["transmetteur"])
    tr.update({"regime_tr_min": regime, "regime_max_tr_min": regime})
    helices = []
    for h in ref["helices"]:
        nouvelle = dict(h)
        signe = -1.0 if h["y_P"] < 0.0 else 1.0
        nouvelle.update({"D_P": D, "Z": Z, "AE_A0": round(AE, 3), "P_D_max": round(P_D_max, 4), "regime_tr_min": regime, "eta_R": round(eta_R, 3), "y_P": signe * y_P})
        helices.append(nouvelle)
    safrans = []
    for s in ref["safrans"]:
        nouveau = {k: v for k, v in s.items() if not k.startswith("volet_")}
        nouveau.update({"A_R": round(A_R, 2), "H_R": round(H_R, 2), "f_alpha": round(f_alpha, 3), "alpha_decrochage_deg": 35.0, "barre_max_deg": float(e.get("barre_max_deg", 35.0)),
                        "vitesse_barre_deg_s": float(e.get("vitesse_barre_deg_s", 2.32))})
        safrans.append(nouveau)
    roul = dict(ref["roulis"])
    roul.update({"GM": float(e["GM"]), "KM": round(KM, 2)})
    sortie = [
        ("masse", {"masse_volumique_eau": RHO, "x_G": round(n.x_G, 2), "y_G": 0.0, "z_G": round(z_G, 2), "k_xx": float(e.get("k_xx", 0.458)), "k_zz": 0.25},
         [f"ESTIME : x_G au centre de carène de Guldhammer & Harvald, lcb = {n.lcb:.2f} % de L ; z_G = GM − KM + d ; k_xx rapporté à B : [estimation] ; k_zz/Lpp = 0,25 (Okuda et al. 2021)."]),
        ("coque", coque, ["ESTIME : méthode de référence de Taimuri et al. (2020, éq. 24), ferry bi-hélice d'Okuda et al. (2021) pour référence : Söding, Clarke 1983 et Kijima 1990 × publié/formule (fiche de l'E-Flexer, § 3.3, 3.4).",
                          "Termes non linéaires et X′ : ferry d'Okuda et al. (2021, tableau 3, profond), repris tels quels (Kijima n'est pas transposable : forme quadratique, le MMG est cubique)."]),
        ("coque.resistance", table_resistance(c2, n.Lpp, n.d, vitesses_courbe(n, n.V / NOEUD * 1.15)),
         [f"ESTIME : Holtrop & Mennen (1982, 1984), appendices bi-hélice. Calage nommé : ΔC_A = {delta:.6f} (facteur {k_R:.3f} sur la résistance à {n.V / NOEUD:.1f} nœuds), pour tenir la vitesse de service à {PUISSANCE_SERVICE_BI:.1%} de la puissance.",
          f"L_WL {n.L_wl:.1f} m, C_M {c.C_M:.3f}, C_P {c.C_P:.3f}, C_WP {c.C_WP:.3f}, lcb {n.lcb:.2f} %."]),
        ("coque.basse_vitesse", bv, tbv),
        ("machine", {"type": "regime_constant_pas_variable", "puissance_max_kW": MCR / 1e3}, ["Banc J1 : régime constant, pas commandé. Puissance par ligne : [estimation]."]),
        ("machine.dynamique", dyn, ["Machine du jeu : pas variable à modes (machine.py), tables et durées de l'E-Flexer ; puissance et régime de [estimation] ; inertie en D⁵, ESTIME. Propulseurs indépendants du mode.",
                                  "Programme de charge du mode combiné, pente d'urgence et décharge : MaK VM 43 C Propulsion 08.2012 § 2.4, LU ; palier 0,5 ESTIME (fiche E-Flexer)."]),
        ("transmetteur", tr, ["Positions de l'E-Flexer, en fraction de P_D_max (ESTIME : mêmes vitesses relatives pour une même forme de courbe)."]),
    ]
    for h in helices:
        sortie.append(("[helices]", h, [f"ESTIME : pas variable, série B Z = {Z}, A_E/A_0 = {AE:.3f} (Keller, K = {K:g}), P/D {P_D:.3f} à la vitesse de service, P_D_max = P/D / {PAS_AVANT_TOUTE_BI}. y_P = 0,18·B. Sillage, succion, efforts en arrière : ferry d'Okuda et al. (2021), fiche de l'E-Flexer."]))
    for s in safrans:
        sortie.append(("[safrans]", s, [f"ESTIME : safran classique dans l'axe de sa ligne ; A_R/(L·d) = 1/78, H_R = 1,08·D, Λ = {lam:.2f}, f_α de Fujii ; décrochage à 35° ; interactions du ferry d'Okuda et al. (2021)."]))
    for p in propulseurs_etrave(n, None):
        sortie.append(("[propulseurs]", p, ["ESTIME : puissance de [estimation] ; poussée 0,12 kN/kW et diamètre comme l'E-Flexer ; réduction avec la vitesse de Yasukawa et al. (2011)."]))
    vent, tv = section_vent(n)
    sortie.append(("vent", vent, tv))
    sortie.append(("essais", {"vitesse_essai_noeuds": round(n.V / NOEUD, 2)}, ["Vitesse de service de [estimation]."]))
    sortie.append(("roulis", roul, [f"ESTIME : GM de [estimation] ; KM = {KM:.2f} m (Normand, Murray) ; bras et extinction de l'E-Flexer."]))
    sortie.extend(sections_instruments(n, ref))
    return sortie


def famille_peche(n: Navire) -> list[tuple[str, Any, list[str]]]:
    ref = lire_navire("peche_chalutier")
    kv = lire_navire("kvlcc2")
    e = n.est
    L, B, d, Cb = n.Lpp, n.B, n.d, n.Cb
    D, Z = float(e["D_P"]), int(e.get("Z", 4))
    MCR = float(e["puissance_kW"]) * 1e3
    P_h = 0.95 * MCR                        # inverseur-réducteur et ligne d'arbres
    V_traine = float(e.get("vitesse_chalutage_noeuds", 3.5)) * NOEUD
    P_D = float(e.get("P_D", 0.65))
    AE = 0.55
    # Carène : formes de la fiche `peche_chalutier`.
    A_R = surface_dnv(L, B, d)
    H_R = max(1.05 * D, 0.76 * d)
    f_alpha, lam = f_alpha_fujii(H_R, A_R)
    C_M = 0.70
    C_P = n.volume / (n.L_wl * B * d) / C_M
    c = Carene(L=n.L_wl, B=B, T_F=0.77 * d, T_A=1.23 * d, volume=n.volume, lcb=n.lcb, C_M=C_M, C_WP=0.73 * C_P + 0.29, appendices=(Appendice("safran", 2.0 * A_R, 1.75),),
               rho=RHO, nu=1.188e-6, version_forme=1984, version_vagues=1984)
    res = hm.resistance(c, n.V)
    # Sillage et succion de Holtrop & Mennen, hors domaine en L/B.
    fp = hm.facteurs_une_helice(c, res, D, AE)
    w, t, eta_R = fp.w, fp.t, fp.eta_R

    def puissance(n_ts: float, V: float) -> float:
        return 2.0 * math.pi * RHO * n_ts ** 3 * D ** 5 * K_Q(V * (1.0 - w) / (n_ts * D), P_D, AE, Z) / eta_R

    bas, haut = 0.5, 20.0
    for _ in range(60):
        milieu = 0.5 * (bas + haut)
        if puissance(milieu, V_traine) < P_h:
            bas = milieu
        else:
            haut = milieu
    n_max = 0.5 * (bas + haut)
    regime_max = round(n_max * 60.0, 1)
    # Calage k_W : équilibre au régime maximal à la vitesse de route libre.
    T_V = RHO * n_max ** 2 * D ** 4 * K_T(n.V * (1.0 - w) / (n_max * D), P_D, AE, Z) * (1.0 - t)
    k_W = (T_V - (res.R_total - res.R_W)) / res.R_W

    def regime_pour(V: float) -> float:
        R = hm.resistance(c, V)
        R_c = R.R_total + (k_W - 1.0) * R.R_W
        b, h = 0.05, n_max * 1.2
        for _ in range(60):
            m_ = 0.5 * (b + h)
            if RHO * m_ ** 2 * D ** 4 * K_T(V * (1.0 - w) / (m_ * D), P_D, AE, Z) * (1.0 - t) < R_c:
                b = m_
            else:
                h = m_
        return 60.0 * 0.5 * (b + h)

    poly = polynomes_helice(P_D, AE, Z)
    qq4 = quatre_quadrants_estimes(P_D, poly)
    n.notes.append(f"{n.nom} : k_W {k_W:.3f}, régime maxi {regime_max:.0f} tr/min, P/D {P_D:.3f}, w {w:.3f}, t {t:.3f}, A_R {A_R:.2f} m², H_R {H_R:.2f} m, Λ {lam:.2f}, x_G {n.x_G:.2f} m")
    # Coque : référence chalutier de 85 m pour les dérivées linéaires, KVLCC2 pour le reste (méthode de la fiche `peche_chalutier`).
    cr, dr = kv["coque"], kv["dimensions"]
    fn, fr = masses_formules(L, B, d, Cb, n.volume), masses_formules(dr["Lpp"], dr["B"], dr["d"], dr["C_b"], dr["deplacement_volume"])
    kn, kr = kijima(L, B, d, Cb), kijima(dr["Lpp"], dr["B"], dr["d"], dr["C_b"])
    m_x = fn["m_x"] * cr["m_x_prime"] / fr["m_x"]
    m = 2.0 * Cb * B / L
    k = 2.0 * d / L
    N_r = (-0.54 * K_BORD_CHALUTIERS + K_BORD_CHALUTIERS ** 2) * k / K_BORD_CHALUTIERS * RAPPORTS_CHALUTIER["N_r"] if k > K_BORD_CHALUTIERS else kn["N_r"] * RAPPORTS_CHALUTIER["N_r"]
    # Calage nommé (ETDEL, question 187 : pêche beaucoup moins vive aux petits angles) : amortissement de lacet multiplié pour tenir la même réponse sans dimension que les autres navires de la base.
    k_N_r = float(e.get("k_N_r", 1.0))
    N_r *= k_N_r
    coque = {"modele": "MMG", "m_x_prime": m_x, "m_y_prime": math.pi * d / L * cr["m_y_prime"] / (math.pi * dr["d"] / dr["Lpp"]),
             "J_z_prime": math.pi * d / (12.0 * L) * cr["J_z_prime"] / (math.pi * dr["d"] / (12.0 * dr["Lpp"])),
             "X_vv_prime": cr["X_vv_prime"], "X_vr_prime": cr["X_vr_prime"], "X_rr_prime": cr["X_rr_prime"], "X_vvvv_prime": cr["X_vvvv_prime"],
             "Y_v_prime": kn["Y_v"] * RAPPORTS_CHALUTIER["Y_v"], "Y_r_prime": m + m_x + kn["Y_r_m"] * RAPPORTS_CHALUTIER["Y_r"],
             "N_v_prime": kn["N_v"] * RAPPORTS_CHALUTIER["N_v"], "N_r_prime": N_r, "N_vvv_prime": cr["N_vvv_prime"]}
    for cle in ("Y_vvv", "Y_vvr", "Y_vrr", "Y_rrr", "N_vvr", "N_vrr", "N_rrr"):
        coque[f"{cle}_prime"] = cr[f"{cle}_prime"] * kn[cle] / kr[cle]
    bv = dict(ref["coque"]["basse_vitesse"])
    bv["C_D"] = round(C_D_transversal(B, d), 3)
    dyn = dict(ref["machine"]["dynamique"])
    dyn.update({"regime_reference_tr_min": regime_max, "regime_max_tr_min": regime_max, "regime_arriere_max_tr_min": round(0.8 * regime_max, 1)})
    crans = ((3.0, "tres_lentement", "Très lentement"), (5.0, "lentement", "Lentement"), (7.0, "demi", "Demi"))
    avant = [{"position": "stop", "libelle": "Stop (point mort)", "regime_tr_min": 0.0}]
    arriere = []
    for u, cle, lib in crans:
        r = round(regime_pour(u * NOEUD), 1)
        avant.append({"position": f"{cle}_avant", "libelle": f"{lib} en avant", "regime_tr_min": r})
        arriere.append({"position": f"{cle}_arriere", "libelle": f"{lib} en arrière", "regime_tr_min": -r})
    avant.append({"position": "avant_toute", "libelle": "En avant toute", "regime_tr_min": regime_max})
    arriere.append({"position": "arriere_toute", "libelle": "En arrière toute", "regime_tr_min": -round(0.8 * regime_max, 1)})
    s0 = dict(ref["safrans"][0])
    s0.update({"H_R": round(H_R, 2), "A_R": round(A_R, 2), "t_R": round(1.0 - (0.28 * Cb + 0.55), 3), "f_alpha": round(f_alpha, 3)})
    hel = {"type": "FPP", "D_P": D, "x_P_prime": -0.48, "y_P": 0.0, "t_P": round(t, 3), "w_P0": round(w, 3), "k_0": poly["k_0"], "k_1": poly["k_1"], "k_2": poly["k_2"],
           "C_1": 2.0, "C_2_beta_P_positif": 1.6, "C_2_beta_P_negatif": 1.1}
    sortie = [
        ("masse", {"masse_volumique_eau": RHO, "x_G": round(n.x_G, 2), "y_G": 0.0, "k_zz": 0.25},
         ["ESTIME : lcb −2 % comme la fiche `peche_chalutier`, G à son aplomb ; k_zz/Lpp = 0,25. Roulis non modélisé (3DDL), comme elle."]),
        ("coque", coque, ["ESTIME : méthode de la fiche `peche_chalutier`. Masses : Söding ; m′_y = π·d/L et J′_z = π·d/(12·L), rapportés au KVLCC2. Dérivées linéaires : Kijima 1990, rapportées au chalutier de 85 m de Kim & Lee 2021 (tableau 5) ;",
                          f"N′_r prolongé linéairement au-delà du bord du domaine (k = 0,1487), puis calage nommé k_N_r = {k_N_r:g} (ETDEL, question 187 : moins vive aux petits angles). Termes non linéaires : KVLCC2 × rapport des termes de Kijima. Hors domaine en L/B."]),
        ("coque.resistance", table_resistance(c, L, d, vitesses_courbe(n, n.V / NOEUD * 1.05), k_W),
         [f"ESTIME : Holtrop & Mennen, hors domaine en L/B. Calage nommé : k_W = {k_W:.3f} sur la résistance de vagues, pour {n.V / NOEUD:.1f} nœuds en route libre au régime maximal.",
          f"L_WL {n.L_wl:.1f} m, T_F {0.77 * d:.2f} m, T_A {1.23 * d:.2f} m, C_M 0,70, C_P {C_P:.3f}, lcb {n.lcb:.1f} %, sans bulbe."]),
        ("coque.basse_vitesse", bv, ["ESTIME : valeurs de la fiche `peche_chalutier` ; C_D : droite de Hoerner en B/(2d)."]),
        ("machine", {"type": "regime_constant"}, ["Banc J1 : régime d'hélice imposé."]),
        ("machine.dynamique", dyn, [f"Machine du jeu : diesel et inverseur-réducteur, loi à délai et pente de la fiche `peche_chalutier`, ESTIME. Régime maximal : {regime_max:.0f} tr/min d'arbre, 95 % de la puissance de [estimation] absorbés à {V_traine / NOEUD:.1f} nœuds (hélice dessinée pour le chalutage)."]),
        ("transmetteur", {"positions": avant, "regime_max_tr_min": regime_max, "positions_arriere": arriere, "regime_min_tr_min": -round(0.8 * regime_max, 1)},
         ["ESTIME : régimes calculés à 3, 5 et 7 nœuds (équilibre poussée de la série B × (1 − t) = résistance calée), En avant toute au régime maximal ; crans arrière symétriques, En arrière toute à −80 %."]),
        ("[helices]", hel, [f"ESTIME : une hélice à pas fixe, série B Z = {Z}, A_E/A_0 = {AE}, P/D = {P_D}. Sillage et succion : Holtrop & Mennen, w = {w:.3f}, t = {t:.3f}, hors domaine."]),
        ("helices.quatre_quadrants", qq4, ["ESTIME : quatre quadrants, méthode du ferry d'Hiroshima (note j4 § 2.3 à 2.6)."]),
        ("[safrans]", s0, [f"ESTIME : surface DNV, {A_R:.2f} m² ; H_R = max(1,05·D, 0,76·d), Λ = {lam:.2f}, f_α de Fujii ; 1 − t_R = 0,28·C_b + 0,55 ; le reste : fiche `peche_chalutier`."]),
    ]
    vent, tv = section_vent(n)
    sortie.append(("vent", vent, tv))
    sortie.append(("essais", {"vitesse_essai_noeuds": round(n.V / NOEUD, 2)}, ["Vitesse de route libre de [estimation]."]))
    sortie.extend(sections_instruments(n, ref))
    return sortie


def famille_copie(n: Navire) -> list[tuple[str, Any, list[str]]]:
    """Physique d'un navire de la base, reprise telle quelle, ses commentaires restant dans sa fiche."""
    nom_ref = str(n.est["copie_de"])
    ref = lire_navire(nom_ref)
    origine = [f"Repris tel quel de navires/{nom_ref}/navire.toml, où chaque valeur porte sa source ou sa méthode."]
    sortie: list[tuple[str, Any, list[str]]] = [("masse", ref["masse"], origine)]
    coque = {k: v for k, v in ref["coque"].items() if k not in ("resistance", "basse_vitesse")}
    sortie.append(("coque", coque, origine))
    sortie.append(("coque.resistance", ref["coque"]["resistance"], origine))
    sortie.append(("coque.basse_vitesse", ref["coque"]["basse_vitesse"], origine))
    sortie.append(("machine", {k: v for k, v in ref["machine"].items() if k != "dynamique"}, origine))
    sortie.append(("machine.dynamique", ref["machine"]["dynamique"], origine))
    sortie.append(("transmetteur", ref["transmetteur"], origine))
    for h in ref["helices"]:
        sortie.append(("[helices]", h, origine))
    for s in ref["safrans"]:
        sortie.append(("[safrans]", s, origine))
    for p in ref.get("propulseurs", []):
        sortie.append(("[propulseurs]", p, origine))
    vent, tv = section_vent(n)
    sortie.append(("vent", vent, tv))
    sortie.append(("essais", ref["essais"], origine))
    if "roulis" in ref:
        sortie.append(("roulis", ref["roulis"], origine))
    for section in ("sondeur", "loch", "compas"):
        sortie.append((section, ref[section], origine))
    return sortie


FAMILLES = {"mono": famille_mono, "bi": famille_bi, "peche": famille_peche, "copie": famille_copie}
SOURCES = {
    "mono": {"manoeuvre": "Yasukawa & Yoshimura (2015), J Mar Sci Technol 20:37-52 (KVLCC2) ; Kijima et al. (1990), J. SNAJ 168:141-148, lu dans Kim & Lee (2021), J. Mar. Sci. Eng. 9:854 ; Clarke et al. (1983) ; Taimuri et al. (2020)"},
    "bi": {"manoeuvre": "Okuda et al. (2021), Conf. Proc. JASNAOE 32 (ferry bi-hélice de référence) ; Kijima et al. (1990) ; Clarke et al. (1983) ; Taimuri et al. (2020)"},
    "peche": {"manoeuvre": "Kijima et al. (1990), lu dans Kim & Lee (2021), J. Mar. Sci. Eng. 9:854 ; Yasukawa & Yoshimura (2015) (KVLCC2)"},
    "copie": {},
}
SOURCES_COMMUNES = {"propulsion": "Holtrop & Mennen (1982), ISP 29:166-170 ; Holtrop (1984), ISP 31:272-276 ; série B (Oosterveld & van Oossanen 1975, ISP 22:251-262)",
                    "safran_vent": "Molland & Turnock (2007), Marine Rudders and Control Surfaces ; Fujiwara, Ueno & Ikeda (2005), JJASNAOE 2:243-255"}


# --- Écriture ------------------------------------------------------------------------------------------------------

def _nombre(v: float) -> str:
    t = f"{v:.7g}"
    if "e" not in t and "." not in t:
        t += ".0"
    return t


def valeur_toml(v: Any) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, (float, np.floating)):
        return _nombre(float(v))
    if isinstance(v, str):
        return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list):
        if v and isinstance(v[0], dict):
            return "[\n" + "".join(f"    {table_en_ligne(x)},\n" for x in v) + "]"
        return "[" + ", ".join(valeur_toml(x) for x in v) + "]"
    if isinstance(v, dict):
        return table_en_ligne(v)
    raise ErreurEstimation(f"valeur non écrivable : {v!r}")


def table_en_ligne(table: dict) -> str:
    return "{ " + ", ".join(f"{k} = {valeur_toml(x)}" for k, x in table.items()) + " }"


def bloc_section(nom: str, valeurs: dict, commentaires: list[str]) -> str:
    entete = f"[[{nom[1:-1]}]]" if nom.startswith("[") else f"[{nom}]"
    lignes = [entete]
    lignes.extend(f"# {c}" for c in commentaires)
    lignes.extend(f"{cle} = {valeur_toml(v)}" for cle, v in valeurs.items())
    return "\n".join(lignes) + "\n"


def decouper(texte: str) -> tuple[str, dict[str, str]]:
    """(lignes avant la première section, {section : son texte}) ; une sous-table reste avec sa section (« apparence.livrees.x »)."""
    debut: list[str] = []
    blocs: dict[str, list[str]] = {}
    courant: list[str] | None = None
    for ligne in texte.splitlines():
        m = re.match(r"^\[\[?([A-Za-z0-9_.]+)\]\]?\s*(#.*)?$", ligne)
        if m:
            racine = m.group(1).split(".")[0]
            courant = blocs.setdefault(racine, [])
        (debut if courant is None else courant).append(ligne)
    return "\n".join(debut), {k: "\n".join(v).rstrip() + "\n" for k, v in blocs.items()}


def estimer(nom: str) -> tuple[str, list[str]]:
    """(texte du nouveau navire.toml, notes de calcul)."""
    chemin = chemin_navire(nom)
    texte = chemin.read_text(encoding="utf-8")
    donnees = tomllib.loads(texte)
    if "estimation" not in donnees:
        raise ErreurEstimation(f"{nom} : pas de section [estimation]")
    est = donnees["estimation"]
    famille = str(est.get("famille", ""))
    if famille not in FAMILLES:
        raise ErreurEstimation(f"{nom} : [estimation] famille = {famille!r}, l'une de {sorted(FAMILLES)} attendue")
    dim = donnees["dimensions"]
    s = donnees["silhouette"]
    Lpp, V = float(dim["Lpp"]), float(est.get("vitesse_noeuds", 0.0)) * NOEUD
    facteur_wl = {"peche": 1.04}.get(famille, float(est.get("L_wl_sur_Lpp", 1.025)))
    L_wl = facteur_wl * Lpp
    n = Navire(nom=nom, est=est, dim=dim, silhouette=s, postes=donnees["postes_de_vue"], Lpp=Lpp, B=float(dim["B"]), d=float(dim["d"]), Cb=float(dim["C_b"]),
               volume=float(dim["deplacement_volume"]), L_OA=float(s["L_OA"]), V=V, L_wl=L_wl)
    if famille == "peche":
        n.lcb = -2.0
    elif V > 0.0:
        n.lcb = lcb_guldhammer(V, L_wl)
    n.x_G = n.lcb / 100.0 * L_wl - 0.5 * (L_wl - Lpp)
    sections = FAMILLES[famille](n)
    tete, blocs = decouper(texte)
    identite = "\n".join(l for l in blocs["identite"].splitlines() if not CLES_RETIREES.match(l)) + "\n"
    titre = f"# ETDEL © 2026 — {donnees['identite']['nom']} : navire simulable, cabine ou trafic, fiche construite par estimation\n" \
            "# Écrite par pytheas/outils/estimer_navire.py : à la main, seulement [identite], [estimation], [dimensions], [ais], [postes_de_vue], [silhouette],\n" \
            "# [apparence], [modele_3d] ; le reste se réécrit (python -m pytheas.outils.estimer_navire <nom>). Positions dans le repère O du navire, angles en degrés.\n"
    src = {**SOURCES[famille], **({} if famille == "copie" else SOURCES_COMMUNES)}
    if "source_navire" in est:
        src = {"navire_type": str(est["source_navire"]), **src}
    # Commentaires d'en-tête écrits à la main (« # LICENCE NC : … ») : gardés sous le titre.
    titre += "".join(l + "\n" for l in tete.splitlines() if l.strip() and not l.startswith("# ETDEL ©") and l not in titre.splitlines())
    morceaux = [titre, identite, blocs["estimation"]]
    if src:
        morceaux.append(bloc_section("sources", src, []))
    morceaux.append(blocs["dimensions"])
    morceaux.extend(bloc_section(a, b, c) for a, b, c in sections)
    placees = ("identite", "estimation", "dimensions", *SECTIONS_ECRITES, *ORDRE_FIN)
    morceaux.extend(blocs[k] for k in (*ORDRE_FIN, *(k for k in blocs if k not in placees)) if k in blocs)
    return "\n".join(morceaux), n.notes


def noms_a_estimer() -> list[str]:
    noms = []
    for nom in lister_navires():
        try:
            if "estimation" in tomllib.loads(chemin_navire(nom).read_text(encoding="utf-8")):
                noms.append(nom)
        except (OSError, ValueError):
            continue
    return noms


def principal(arguments: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    a = argparse.ArgumentParser(prog="python -m pytheas.outils.estimer_navire", description="Fiche physique complète d'un navire, par estimation.")
    a.add_argument("noms", nargs="*", help="navires à [estimation] ; tous sans nom")
    args = a.parse_args(arguments)
    echecs, ecrits = 0, []
    for nom in args.noms or noms_a_estimer():
        try:
            texte, notes = estimer(nom)
            # Relue avant d'être écrite : une fiche refusée par la bibliothèque ne remplace pas la fiche en place.
            with tempfile.TemporaryDirectory() as dossier:
                essai = Path(dossier) / "navire.toml"
                essai.write_text(texte, encoding="utf-8", newline="\n")
                lire_navire(essai)
            chemin_navire(nom).write_text(texte, encoding="utf-8", newline="\n")
            ecrits.append(nom)
            print("\n".join(notes) if notes else f"{nom} : physique reprise", flush=True)
        except (ErreurEstimation, ValueError, KeyError, OSError, TypeError, ZeroDivisionError) as e:
            echecs += 1
            print(f"{nom} : ÉCHEC {type(e).__name__} {e}", flush=True)
    if ecrits:      # pilote réglé en fin de fiche, sur la physique écrite (§ 6.9)
        from pytheas.banc_essais import essais_pilote

        hors = essais_pilote.regler(ecrits, journal=lambda texte: print(texte, flush=True))
        if hors:
            print(f"pilote hors critères du § 6.9, meilleur réglage écrit : {', '.join(hors)}", flush=True)
    return 1 if echecs else 0


if __name__ == "__main__":
    raise SystemExit(principal())

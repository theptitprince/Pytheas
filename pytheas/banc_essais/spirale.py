# ETDEL © 2026 — banc d'essais : spirales directe et inverse (OMI MSC/Circ.1053, appendice 4)
"""Spirales directe (Dieudonné) et inverse (Bech) de chaque navire joué (§ 5.13, groupe d'essais « spirale »).

Méthode, d'après MSC/Circ.1053 (explanatory notes to the standards for ship manoeuvrability), appendice 4 :
- § 1.1 : les Standards (MSC.137(76)) admettent des essais additionnels pour étudier une instabilité de route que
  révèlent les manœuvres réglementaires ; § 1.2 : spirale directe ou inverse ;
- spirale directe (§ 2.1.6) : route et vitesse établies, barre à 15° tenue jusqu'à ce que la vitesse de giration reste
  constante environ une minute, puis barre diminuée par pas d'environ 5°, chaque pas tenu jusqu'à giration établie,
  depuis les grands angles des deux bords ; une instabilité donne la boucle (§ 2.1.5, fig. A4-3) ;
- spirale inverse (§ 2.2.1) : le navire est gouverné pour tenir une vitesse de giration constante, la barre moyenne
  qu'il faut pour la tenir est relevée ; points pris dans n'importe quel ordre ; elle donne aussi la branche instable ;
- largeur de boucle admise (§ 2.3.1) : 0° si L/V < 9 s, −3 + (L/V)/3 de 9 à 45 s, 12° au-delà (L = Lpp, V = vitesse
  d'essai). Elle sert de critère aux deux spirales (largeur de la boucle mesurée ≤ largeur admise) ; critère des
  navires de 100 m et plus (MSC.137(76), application), repère en dessous (§ 5.13).

Conditions : celles du banc J1 (`campagne.executer`, eau profonde et calme, route droite établie à la vitesse d'essai,
régime ou pas constant au point d'autopropulsion pendant tout l'essai, 3DDL). Les pas de barre de la spirale directe
sont resserrés à 0,5° de −3 à +3° pour lire une boucle étroite : ESTIME du banc (« environ 5° » de la
Circ.1053 laisse passer une boucle de moins de 5°) ; le changement de signe de la giration est placé par
interpolation linéaire entre les deux paliers qui l'encadrent, à 0,5° près. Giration sans dimension r′ = r·L/U, U
vitesse du palier (courbure de la trajectoire, Circ.1053 annexe § 1.2.2.7).
"""

from __future__ import annotations

import collections
import functools
import math
from dataclasses import dataclass

import numpy as np

from pytheas.banc_essais import campagne as cp
from pytheas.banc_essais import references as ref
from pytheas.banc_essais.arriere import regime_impose
from pytheas.banc_essais.essais_j4 import DefinitionEssai, Mesure, Trace, _n, _s, donnees
from pytheas.banc_essais.manoeuvres import NOM_NAVIRE, _monde, environnement_essai
from pytheas.commun.bibliotheque import navire_joue
from pytheas.serveur.monde import PAS_NOMINAL
from pytheas.serveur.navire import modele_depuis_navire

GROUPE = "spirale"
GROUPES = (GROUPE,)

# Spirale directe : 15° d'abord (§ 2.1.6 .3), puis vers l'autre bord et retour (§ 2.1.6 .5).
_DESCENTE_DEG = (15.0, 10.0, 5.0, 4.0, 3.0, 2.5, 2.0, 1.5, 1.0, 0.5, 0.0, -0.5, -1.0, -1.5, -2.0, -2.5, -3.0, -4.0, -5.0,
                 -10.0, -15.0)
BARRES_DIRECTE_DEG = _DESCENTE_DEG + tuple(-b for b in _DESCENTE_DEG[1:])
RESOLUTION_DEG = 0.5
FENETRE_S = 60.0                     # § 2.1.6 .3 : giration constante « environ une minute »
# ESTIME du banc : giration « constante » si elle varie de moins de 0,1 °/min sur la fenêtre (le dixième de la
# résolution d'un indicateur de giration gradué en °/min) ; palier abandonné, signalé « non établi », après 30 min.
SEUIL_ETABLI = math.radians(0.1) / 60.0
PALIER_MAX_S = 30 * 60.0
# Spirale inverse : vitesses de giration visées, en fraction de la plus petite des deux giration établies à 15° de
# la spirale directe, resserrées près du zéro où passe la branche instable (ESTIME du banc).
FRACTIONS_INVERSE = (-1.0, -0.7, -0.5, -0.3, -0.2, -0.1, -0.05, 0.0, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 1.0)
# Gouverne de la spirale inverse (ESTIME du banc, « conventional autopilot » admis au § 2.2.2) : PI sur r,
# δ = K_P·(r_c − r)·L/V + ∫, temps d'intégration T_I·L/V ; chaque visée tenue max(20·L/V, 4 min), moyennes sur la
# dernière minute.
K_P = 2.0
T_I = 2.0
DUREE_INVERSE_ADIM, DUREE_INVERSE_MIN_S = 20.0, 240.0
DECIMATION = 25                      # un échantillon tracé toutes les 0,5 s


def largeur_admise_deg(L_sur_V: float) -> float:
    """Largeur de boucle admise, MSC/Circ.1053, appendice 4, § 2.3.1 (L/V en secondes)."""
    if L_sur_V < 9.0:
        return 0.0
    if L_sur_V > 45.0:
        return 12.0
    return -3.0 + L_sur_V / 3.0


def largeur_directe_deg(barres_deg, r) -> float | None:
    """Largeur de la boucle d'une spirale directe : écart entre les barres où la giration change de signe à la montée et
    à la descente (interpolation linéaire entre les deux paliers qui encadrent le changement), nulle si la montée change
    avant la descente ; None si un changement manque. `barres_deg` et `r` dans l'ordre des paliers, descente d'abord."""
    b, r = np.asarray(barres_deg, float), np.asarray(r, float)
    k = int(np.argmin(b))                  # dernier palier de la descente

    def bascule(bs, rs, signe):
        i = np.flatnonzero(signe * rs > 0.0)
        if i.size == 0 or i[0] == 0:
            return None
        b0, b1, r0, r1 = bs[i[0] - 1], bs[i[0]], rs[i[0] - 1], rs[i[0]]
        return b0 + (b1 - b0) * r0 / (r0 - r1)

    descente, montee = bascule(b[:k + 1], r[:k + 1], -1.0), bascule(b[k:], r[k:], +1.0)
    return None if descente is None or montee is None else max(0.0, montee - descente)


def largeur_inverse_deg(barres_deg, r) -> float:
    """Largeur de la boucle d'une spirale inverse : plus grande baisse de la barre quand la giration croît (branche à
    pente négative, fig. A4-3), nulle pour une courbe croissante (navire stable)."""
    ordre = np.argsort(np.asarray(r, float))
    b = np.asarray(barres_deg, float)[ordre]
    return float(max(0.0, max(b[i] - np.min(b[i + 1:]) for i in range(len(b) - 1))))


# --- Simulation ------------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Palier:
    barre: float          # rad : ordonnée (directe) ou moyenne réelle (inverse)
    r: float              # rad/s, moyenne de la dernière minute
    U: float              # m/s, moyenne de la dernière minute
    etabli: bool
    duree: float          # s


@dataclass
class Spirale:
    """Relevé d'une spirale : paliers, et série décimée (t, x, y, r, barre ordonnée) pour le tracé."""

    sorte: str
    Lpp: float
    U0: float
    paliers: list[Palier]
    t: list[float]
    x: list[float]
    y: list[float]
    r: list[float]
    barre: list[float]


@functools.cache
def conditions(navire: str):
    """Campagne J1 réduite au point d'autopropulsion, et le modèle des essais J1 (mêmes données, mêmes modules)."""
    c = cp.executer(navire, ("autopropulsion",), journal=lambda texte: None)
    d = regime_impose(donnees(navire))
    hors_reference = () if navire in ref.MODELE_COMPLET else cp.MODULES_HORS_REFERENCE
    return c, modele_depuis_navire(d, desactives=hors_reference), environnement_essai(d)


class _Essai:
    def __init__(self, navire: str, sorte: str):
        self.c, modele, env = conditions(navire)
        self.monde = _monde(modele, self.c.point.etat, PAS_NOMINAL, env)
        self.monde.recevoir(NOM_NAVIRE, {**self.c.point.ordres_barre(0.0), **self.c.point.ordres_propulsion})
        self.indice_barre = modele.variables.index("barre_reelle_0") if "barre_reelle_0" in modele.variables else None
        self.ordre = 0.0
        self.s = Spirale(sorte, self.c.Lpp, self.c.U0, [], [], [], [], [], [])
        self.n = 0

    def avancer(self, ordre: float):
        if ordre != self.ordre:
            self.ordre = ordre
            self.monde.recevoir(NOM_NAVIRE, self.c.point.ordres_barre(ordre))
        self.monde.avancer()
        etat = self.monde.etats[NOM_NAVIRE]
        self.n += 1
        if self.n % DECIMATION == 0:
            for liste, valeur in ((self.s.t, self.monde.heure), (self.s.x, etat.eta[0]), (self.s.y, etat.eta[1]),
                                  (self.s.r, etat.nu[5]), (self.s.barre, ordre)):
                liste.append(float(valeur))
        reelle = ordre if self.indice_barre is None else float(etat.actionneurs[self.indice_barre])
        return etat, reelle


def _fenetre():
    return collections.deque(maxlen=int(round(FENETRE_S / PAS_NOMINAL)))


@functools.cache
def spirale_directe(navire: str) -> Spirale:
    e = _Essai(navire, "directe")
    for barre_deg in BARRES_DIRECTE_DEG:
        barre = math.radians(barre_deg)
        r, U = _fenetre(), _fenetre()
        etabli, k = False, 0
        for k in range(1, int(PALIER_MAX_S / PAS_NOMINAL) + 1):
            etat, _ = e.avancer(barre)
            r.append(float(etat.nu[5]))
            U.append(math.hypot(etat.nu[0], etat.nu[1]))
            if len(r) == r.maxlen and k % 50 == 0 and np.ptp(r) <= SEUIL_ETABLI:
                etabli = True
                break
        e.s.paliers.append(Palier(barre, float(np.mean(r)), float(np.mean(U)), etabli, k * PAS_NOMINAL))
    return e.s


def r_reference(navire: str) -> float:
    """Plus petite des deux girations établies à ±15° de la spirale directe (rad/s)."""
    s = spirale_directe(navire)
    return min(abs(p.r) for p in s.paliers if abs(abs(math.degrees(p.barre)) - 15.0) < 1e-9)


@functools.cache
def spirale_inverse(navire: str) -> Spirale:
    e = _Essai(navire, "inverse")
    L_V = e.c.Lpp / e.c.U0
    barre_max = e.c.barre_giration
    duree = max(DUREE_INVERSE_ADIM * L_V, DUREE_INVERSE_MIN_S)
    integrale, r_etat = 0.0, 0.0
    for fraction in FRACTIONS_INVERSE:
        r_c = fraction * r_reference(navire)
        r, U, b = _fenetre(), _fenetre(), _fenetre()
        for _ in range(int(round(duree / PAS_NOMINAL))):
            ecart = (r_c - r_etat) * L_V
            ordre = K_P * ecart + integrale
            if abs(ordre) < barre_max:          # intégrale gelée en butée de barre
                integrale += K_P * ecart * PAS_NOMINAL / (T_I * L_V)
            ordre = max(-barre_max, min(barre_max, ordre))
            etat, reelle = e.avancer(ordre)
            r_etat = float(etat.nu[5])
            r.append(r_etat)
            U.append(math.hypot(etat.nu[0], etat.nu[1]))
            b.append(reelle)
        etabli = abs(float(np.mean(r)) - r_c) <= SEUIL_ETABLI and np.ptp(r) <= 10.0 * SEUIL_ETABLI
        e.s.paliers.append(Palier(float(np.mean(b)), float(np.mean(r)), float(np.mean(U)), etabli, duree))
    return e.s


# --- Mesures ---------------------------------------------------------------------------------------------------------
def _mesures(navire: str, s: Spirale, largeur: float | None) -> list[Mesure]:
    L_V = s.Lpp / s.U0
    admise = largeur_admise_deg(L_V)
    applicable = s.Lpp >= ref.LONGUEUR_MIN_OMI
    non_etablis = [p for p in s.paliers if not p.etabli]
    points = " ; ".join(f"{_s(math.degrees(p.barre) + 0.0, 1)}° → {_s(p.r * s.Lpp / p.U, 3)}"
                        + ("" if p.etabli else " (non établi)")
                        for p in s.paliers)
    return [
        Mesure("L/V (vitesse d'essai) ; largeur de boucle admise", f"{_n(L_V, 1)} s ; {_n(admise, 1)}°",
               "−3 + (L/V)/3, bornée à [0 ; 12°]", "MSC/Circ.1053 app. 4 § 2.3.1"),
        Mesure("largeur de la boucle d'instabilité", "boucle non fermée" if largeur is None else f"{_n(largeur, 1)}°",
               f"≤ {_n(admise, 1)}°" + ("" if applicable else " (repère, Lpp < 100 m)"),
               f"résolution {_n(RESOLUTION_DEG, 1)}°" if s.sorte == "directe" else "—",
               (largeur is not None and largeur <= admise + 1e-9) if applicable else None),
        Mesure("paliers établis", f"{len(s.paliers) - len(non_etablis)} sur {len(s.paliers)}"),
        Mesure("points barre → r′ = r·L/U (U vitesse du palier)", points),
    ]


def essai_directe(navire: str):
    s = spirale_directe(navire)
    largeur = largeur_directe_deg([math.degrees(p.barre) for p in s.paliers], [p.r for p in s.paliers])
    zero = [p for p in s.paliers if p.barre == 0.0]
    mesures = _mesures(navire, s, largeur)
    mesures.insert(2, Mesure("giration résiduelle barre 0, descente / montée (hauteur de boucle)",
                             " / ".join(f"{_s(math.degrees(p.r) * 60.0, 2)} °/min" for p in zero)))
    return mesures, [Trace("spirale_directe", s, GROUPE, f"{navire} : spirale directe (MSC/Circ.1053 app. 4 § 2.1)")]


def essai_inverse(navire: str):
    s = spirale_inverse(navire)
    largeur = largeur_inverse_deg([math.degrees(p.barre) for p in s.paliers], [p.r for p in s.paliers])
    zero = min(s.paliers, key=lambda p: abs(p.r))
    mesures = _mesures(navire, s, largeur)
    mesures.insert(2, Mesure("barre moyenne de la route droite (r = 0)", f"{_s(math.degrees(zero.barre) + 0.0, 2)}°"))
    return mesures, [Trace("spirale_inverse", s, GROUPE, f"{navire} : spirale inverse (MSC/Circ.1053 app. 4 § 2.2)")]


def tracer(trace: Trace, chemin) -> None:
    """r′ en fonction de la barre (fig. A4-2 et A4-3 de la Circ.1053), et barre et giration en fonction du temps."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    s = trace.serie
    fig, (ax_s, ax_t) = plt.subplots(1, 2, figsize=(12, 5))
    b = [math.degrees(p.barre) for p in s.paliers]
    r = [p.r * s.Lpp / p.U for p in s.paliers]
    ax_s.plot(b, r, "-o", linewidth=1.0, markersize=4, color="#2a6fdb")
    for p, x, y in zip(s.paliers, b, r):
        if not p.etabli:
            ax_s.plot(x, y, "x", color="#d62728", markersize=8)
    ax_s.axhline(0.0, color="#888888", linewidth=0.8)
    ax_s.axvline(0.0, color="#888888", linewidth=0.8)
    ax_s.set_xlabel("barre δ (°, > 0 tribord)")
    ax_s.set_ylabel("r′ = r·L/U")
    ax_s.set_title(trace.titre, loc="left", fontsize=10)
    ax_t.plot(s.t, np.degrees(s.barre), linewidth=1.0, label="barre ordonnée (°)")
    ax_t.plot(s.t, np.degrees(s.r) * 60.0, linewidth=1.2, label="r (°/min)")
    ax_t.set_xlabel("t (s)")
    ax_t.legend(frameon=False, fontsize=8)
    for ax in (ax_s, ax_t):
        ax.grid(True)
    fig.tight_layout()
    fig.savefig(chemin, dpi=110)
    plt.close(fig)


def definitions(navire: str, groupes) -> list[DefinitionEssai]:
    if GROUPE not in groupes or not navire_joue(donnees(navire)):
        return []
    source = "OMI MSC/Circ.1053, appendice 4 ; MSC.137(76)"
    return [DefinitionEssai(navire, "spirale", GROUPE, "Spirale directe (Dieudonné)", source + ", § 2.1",
                            functools.partial(essai_directe, navire)),
            DefinitionEssai(navire, "spirale", GROUPE, "Spirale inverse (Bech)", source + ", § 2.2",
                            functools.partial(essai_inverse, navire))]


REFERENCES = (
    "OMI — MSC/Circ.1053 (16/12/2002), Explanatory notes to the standards for ship manoeuvrability, appendice 4 "
    "(additional manoeuvres : § 2.1 spirale directe, § 2.2 spirale inverse, § 2.3.1 largeur de boucle admise). "
    "https://www.traficom.fi/files/media/regulation/22701-MSC_1-Circ_1053_-_tulkinta_ship_manoeuvrability.pdf",
    "OMI — Résolution MSC.137(76) (04/12/2002), Standards for ship manoeuvrability (essais additionnels en cas "
    "d'instabilité de route, renvoi aux notes explicatives).",
)
REFERENCES_UTILES = (
    "ISO 13643-3 (2017), Ships and marine technology — Manoeuvring of ships — Part 3: Yaw stability and steering "
    "(§ 7 spirale directe, § 8 spirale inverse).",
)

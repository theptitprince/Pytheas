# ETDEL © 2026 — générateur de la zone d'essai synthétique : monde/essai/zone.toml
"""Zone d'essai synthétique « essai » : géographie fictive pensée pour l'entraînement à la manœuvre d'un VLCC.

    python -m pytheas.outils.zone_essai [--sortie CHEMIN]

La géographie est décrite ici en mètres dans un plan local propre au générateur (transverse de Mercator centrée
sur la zone, `PlanLocal` : n vers le Nord grille local, e vers l'Est, origine au centre ; le moteur, lui, calcule en
Lambert Manche, § 4.7), convertie en WGS84 par `PlanLocal.vers_wgs84` et écrite dans zone.toml (format de
`pytheas.commun.bibliotheque`), positions arrondies à 1e-7 degré (≈ 1 cm). Le générateur et le fichier produit
sont versionnés tous les deux : on ne retouche pas le fichier, on modifie le générateur et on le relance.
Le résultat ne dépend que de ce fichier (aucun aléa, aucune date) : deux exécutions donnent le même texte.

Centre au large dans le golfe de Gascogne, 46°00'N 006°00'W, par grands fonds : l'eau profonde partout de J1b
y est cohérente. Emprise ±12 km. Aucune donnée tierce : côte, îles, roches et noms de lieux sont inventés.

Dimensionnement pour un VLCC (KVLCC2 : Lpp 320 m, B 58 m, diamètre tactique ≈ 3,5 Lpp ≈ 1,1 km, jusqu'à
15,5 nœuds) :
- « Passe de la Rade », orientée au 090 grille : 800 m entre bouées latérales (près de 14 B) et 6 km de long
  (près de 19 Lpp), cinq portes espacées de 1 500 m ; balisage latéral AISM région A, rouge à bâbord en entrant
  (sens conventionnel : du large vers la rade, donc vers l'Est) ; bouées numérotées depuis le large, numéros
  pairs à bâbord et impairs à tribord ;
- bouée d'eaux saines « Atterrissage » dans l'axe, 4 km en amont de l'entrée ;
- au Nord de la passe, l'Île du Large ; au Sud, le Plateau de la Passe (roches), entouré de quatre cardinales ;
- à l'Est, la rade : plus de 5 km d'eau libre entre la sortie de la passe et la Côte Est, plus de trois
  diamètres tactiques ; marque spéciale « Émissaire » (bout d'un émissaire en mer) au Sud de la rade ;
- Côte Est en limite d'emprise, avec l'anse de la rade et la Pointe du Nord ; Île Plate au Nord-Est ;
- au Sud, la Roche du Sud, danger isolé (tourelle bâtie sur la roche) ;
- quart Sud-Ouest en eau libre (environ 9 × 11 km) pour la giration et le zig-zag.
Clairances de conception : couloir de la passe et rade libres de terre, balises à
flot (sauf la tourelle du danger isolé, sur sa roche), cardinales du bon côté du plateau.

Bathymétrie (J5, § 7.5 ; section [bathymetrie], `pytheas.commun.bathymetrie`), entièrement synthétique, cotes au zéro
hydrographique, marée nulle ; toutes les valeurs ci-dessous sont ESTIME (choix de conception de la zone d'essai, pour
les trois navires joués : KVLCC2 d = 20,8 m, ferry classe E-Flexer 6,4 m, ferry d'Hiroshima 4,85 m) :
- fond du large 100 m (KVLCC2 h/T = 4,8 : eau profonde pour les corrections, le large et le quart Sud-Ouest restent
  ceux de la 0.9.0) ; talus côtier de 3 % vers toutes les terres (30 m à 1 km du rivage) ;
- seuil de la passe à 18 m, chenal dragué « Chenal de la Rade » à 30 m dans l'axe de la passe (700 m au plafond,
  talus à 1/4 : arête à environ 400 m de l'axe, au droit des bouées latérales), du large jusqu'à 1 km dans la rade ;
  KVLCC2 h/T = 1,44 dans le chenal (hauteur sous quille 9,2 m sans squat) ; il échoue hors du chenal sur le seuil ;
- rade à 32 m (KVLCC2 h/T = 1,54) ;
- petits fonds : KVLCC2 h/T ≈ 1,2, 1,5, 2 (25, 31, 42 m) dans le large ; ferries dans la rade : 7,7 m (E-Flexer 1,2,
  Hiroshima 1,59), 9,6 m (1,5 et 1,98), 12,8 m (2,0 et 2,64), 5,8 m (Hiroshima 1,2 ; l'E-Flexer y échoue) ; plateau
  rocheux de la passe à 4 m et basse de la Roche du Sud à 6 m.

Port de la Rade et décor de la passerelle 3D (J12a, 0.11.0), entièrement fictifs, toutes valeurs ESTIME (choix de
conception, aucune donnée réelle ; justification des rythmes : note docs/recherches/j12a_passerelle_3d.md) :
- au fond de l'anse de la Côte Est, à plus de 3,5 km du départ des scénarios « arrêt » dans la rade (rien à
  terre à moins de 3,5 km), un port à bassin unique creusé dans la côte : terre-plein en U, jetées
  Nord et Sud, entrée de 250 m ouverte à l'Ouest ; bassin de 450 m × 650 m dragué à 10 m (« Bassin du Port », chenal
  dragué de la section [bathymetrie] prolongé de 500 m vers l'Ouest), assez grand pour l'E-Flexer (214,5 m, T 6,4 m :
  h/T 1,56 ; cercle d'évitage de plus de deux longueurs) et le ferry d'Hiroshima (100 m) ; poste à quai « Poste 1 » de
  380 m sur la face sud du terre-plein nord, « Quai du Fond » de 450 m au fond du bassin, défenses tous les 20 et
  25 m ; le chenal de la Rade et ses bouées sont inchangés ;
- alignement lumineux d'entrée au 090 grille (n = −300 m) : feu avant Iso 4s sur le terre-plein est (14 m), feu
  arrière Oc 4s sur la Côte Est 610 m derrière (32 m), secteur de visibilité de ±6° autour de l'axe ; feux de musoir
  Fl(2) R 6s (jetée Nord, à bâbord en entrant) et Fl(2) G 6s (jetée Sud), AISM région A ;
- phare de l'Île du Large, Fl(3) 15s, 55 m, 20 milles, face à l'atterrissage ;
- feux des bouées selon l'AISM (région A) : latérales Fl R 4s et Fl G 4s, cardinales Q, Q(3) 10s, Q(6)+LFl 15s,
  Q(9) 15s, danger isolé Fl(2) 5s, eaux saines LFl 10s, spéciale Fl Y 5s ;
- amers : château d'eau, clocher, cheminée de centrale, deux grues ; bâtiments simples du port et du bourg ;
- relief simple : altitude de chaque terre (Côte Est 10 m, Île du Large 30 m, Île Plate 6 m, roches 1,5 et 2 m,
  terre-plein 5 m, jetées 6 m) ; « Hauteurs de l'Est » (45 m), à l'intérieur de la Côte Est derrière le port.
Accostage (J6a), toutes valeurs ESTIME (note docs/recherches/j6a_contacts_accostage.md) : défenses physiques (fiche
energie_kJ et ecrasement_m de chaque défense : 400 kJ aux quais, pour l'E-Flexer ; 150 kJ au Poste 2, pour le ferry de
100 m ; écrasement nominal 0,7 m) ; « Poste 2 » sur ducs-d'Albe le long du côté sud du bassin (deux ducs-d'Albe
d'accostage de 6 m avec défense, deux d'amarrage de 5 m sans défense, en retrait) ; bassin d'évitage de 500 m dragué à
10 m dans l'avant-port, devant l'entrée (chenal dragué « Bassin d'évitage ») : seuls changent les fonds de l'avant-port
(plus profonds), les terres, la passe et les bouées étant inchangées.
Le port ajoute trois terres et une encoche à la Côte Est (talus côtier de la bathymétrie autour d'elles) et le bassin
dragué : seuls changent les fonds à moins de 1,5 km du port, loin des départs des scénarios et des petits fonds de
conception.
"""

from __future__ import annotations

import argparse
import math
import sys
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import tomli_w

from pytheas.commun.bibliotheque import FORMAT_ZONE, PROFONDEUR_BATHYMETRIE, chemin_zone
from pytheas.commun.geo import _forme, _normaliser_longitude

# --- Plan local du générateur : transverse de Mercator (ancien `geo.PlanCalcul`, gardé ici seulement pour que
# zone.toml reste le même octet pour octet ; série de Krüger à l'ordre 6, Karney 2011) ---------------------
# GRS80 (Moritz 1980, Geodetic Reference System 1980).
DEMI_GRAND_AXE_GRS80 = 6378137.0
APLATISSEMENT_GRS80 = 1.0 / 298.257222101


def _coefficients(f: float) -> tuple[float, np.ndarray, np.ndarray]:
    """Rayon rectifiant A, coefficients α (direct) et β (inverse) de la série de Krüger à l'ordre 6.

    Karney C. F. F. (2011), Transverse Mercator with an accuracy of a few nanometers,
    J. Geodesy 85 (série de Krüger étendue à l'ordre 6).
    """
    n = f / (2.0 - f)
    n2, n3, n4, n5, n6 = n**2, n**3, n**4, n**5, n**6
    A_sur_a = (1.0 + n2 / 4.0 + n4 / 64.0 + n6 / 256.0) / (1.0 + n)
    alpha = np.array([
        n / 2 - 2 * n2 / 3 + 5 * n3 / 16 + 41 * n4 / 180 - 127 * n5 / 288 + 7891 * n6 / 37800,
        13 * n2 / 48 - 3 * n3 / 5 + 557 * n4 / 1440 + 281 * n5 / 630 - 1983433 * n6 / 1935360,
        61 * n3 / 240 - 103 * n4 / 140 + 15061 * n5 / 26880 + 167603 * n6 / 181440,
        49561 * n4 / 161280 - 179 * n5 / 168 + 6601661 * n6 / 7257600,
        34729 * n5 / 80640 - 3418889 * n6 / 1995840,
        212378941 * n6 / 319334400,
    ])
    beta = np.array([
        n / 2 - 2 * n2 / 3 + 37 * n3 / 96 - n4 / 360 - 81 * n5 / 512 + 96199 * n6 / 604800,
        n2 / 48 + n3 / 15 - 437 * n4 / 1440 + 46 * n5 / 105 - 1118711 * n6 / 3870720,
        17 * n3 / 480 - 37 * n4 / 840 - 209 * n5 / 4480 + 5569 * n6 / 90720,
        4397 * n4 / 161280 - 11 * n5 / 504 - 830251 * n6 / 7257600,
        4583 * n5 / 161280 - 108847 * n6 / 3991680,
        20648693 * n6 / 638668800,
    ])
    return A_sur_a, alpha, beta


_J = np.arange(1, 7)[:, None]   # j = 1…6, en colonne pour la diffusion sur des tableaux de points


@dataclass(frozen=True)
class PlanLocal:
    """Transverse de Mercator locale centrée en (lat0, lon0) degrés WGS84, plan de dessin de ce générateur seul
    (retirée du moteur : `pytheas.commun.geo`, Lambert Manche) ; facteur d'échelle 1, ellipsoïde GRS80, sans fausse
    origine."""

    lat0: float
    lon0: float
    a: float = DEMI_GRAND_AXE_GRS80
    f: float = APLATISSEMENT_GRS80
    _A: float = field(init=False, repr=False)
    _alpha: np.ndarray = field(init=False, repr=False)
    _beta: np.ndarray = field(init=False, repr=False)
    _e: float = field(init=False, repr=False)
    _ordonnee0: float = field(init=False, repr=False)

    def __post_init__(self) -> None:
        A_sur_a, alpha, beta = _coefficients(self.f)
        object.__setattr__(self, "_A", self.a * A_sur_a)
        object.__setattr__(self, "_alpha", alpha)
        object.__setattr__(self, "_beta", beta)
        object.__setattr__(self, "_e", math.sqrt(self.f * (2.0 - self.f)))
        ordonnee0, _, _ = self._direct(np.atleast_1d(math.radians(self.lat0)), np.zeros(1))
        object.__setattr__(self, "_ordonnee0", float(ordonnee0[0]))

    # --- Latitude conforme ------------------------------------------------------------------
    def _tau_conforme(self, tau: np.ndarray) -> np.ndarray:
        """τ′ = tan de la latitude conforme, à partir de τ = tan φ (Karney 2011)."""
        e = self._e
        sigma = np.sinh(e * np.arctanh(e * tau / np.hypot(1.0, tau)))
        return tau * np.hypot(1.0, sigma) - sigma * np.hypot(1.0, tau)

    def _tau_geodesique(self, tau_p: np.ndarray) -> np.ndarray:
        """Inverse de `_tau_conforme` par la méthode de Newton (Karney 2011)."""
        e2 = self._e ** 2
        tau = tau_p / (1.0 - e2)
        for _ in range(6):
            tau_p_i = self._tau_conforme(tau)
            d_tau = ((tau_p - tau_p_i) / np.hypot(1.0, tau_p_i)
                     * (1.0 + (1.0 - e2) * tau**2) / ((1.0 - e2) * np.hypot(1.0, tau)))
            tau = tau + d_tau
        return tau

    # --- Projection -------------------------------------------------------------------------
    def _direct(self, phi: np.ndarray, dlambda: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """(ordonnée y depuis l'équateur, abscisse x, convergence γ) en m, m, rad (Karney 2011)."""
        tau_p = self._tau_conforme(np.tan(phi))
        xi_p = np.arctan2(tau_p, np.cos(dlambda))
        eta_p = np.arcsinh(np.sin(dlambda) / np.hypot(tau_p, np.cos(dlambda)))
        deux_j = 2.0 * _J
        a = self._alpha[:, None]
        xi = xi_p + np.sum(a * np.sin(deux_j * xi_p) * np.cosh(deux_j * eta_p), axis=0)
        eta = eta_p + np.sum(a * np.cos(deux_j * xi_p) * np.sinh(deux_j * eta_p), axis=0)
        # Convergence : γ′ de la sphère conforme, puis l'argument de la dérivée de la série.
        p = 1.0 + np.sum(deux_j * a * np.cos(deux_j * xi_p) * np.cosh(deux_j * eta_p), axis=0)
        q = np.sum(deux_j * a * np.sin(deux_j * xi_p) * np.sinh(deux_j * eta_p), axis=0)
        gamma = np.arctan2(tau_p * np.tan(dlambda), np.hypot(1.0, tau_p)) + np.arctan2(q, p)
        return self._A * xi, self._A * eta, gamma

    def vers_wgs84(self, n, e) -> tuple[np.ndarray, np.ndarray]:
        """(n, e) du plan de calcul (m) → latitude, longitude WGS84 (degrés)."""
        n = np.asarray(n, dtype=float)
        xi = np.atleast_1d((n + self._ordonnee0) / self._A)
        eta = np.atleast_1d(np.asarray(e, dtype=float) / self._A)
        deux_j = 2.0 * _J
        b = self._beta[:, None]
        xi_p = xi - np.sum(b * np.sin(deux_j * xi) * np.cosh(deux_j * eta), axis=0)
        eta_p = eta - np.sum(b * np.cos(deux_j * xi) * np.sinh(deux_j * eta), axis=0)
        tau_p = np.sin(xi_p) / np.hypot(np.sinh(eta_p), np.cos(xi_p))
        dlambda = np.arctan2(np.sinh(eta_p), np.cos(xi_p))
        phi = np.arctan(self._tau_geodesique(tau_p))
        lat = np.degrees(phi)
        lon = _normaliser_longitude(np.degrees(dlambda) + self.lon0)
        return _forme(lat, n), _forme(lon, n)


NOM_ZONE = "essai"
CENTRE_LAT = 46.0                 # degrés WGS84 : origine du plan local du générateur ([centre])
CENTRE_LON = -6.0
EMPRISE = {"n_min": -12000.0, "n_max": 12000.0, "e_min": -12000.0, "e_max": 12000.0}   # m
# ESTIME : masse volumique usuelle de l'eau de mer (~35 g/kg, ~15 °C), même valeur que [masse] du KVLCC2.
MASSE_VOLUMIQUE_EAU = 1025.0      # kg/m³
# 0.16.0 (J9a, compas magnétique) : déclinaison magnétique de la zone (degrés, > 0 Est), année de référence et variation
# annuelle (°/an). ESTIME, méthode : ordre de grandeur du modèle magnétique mondial WMM2025 (NOAA NCEI et BGS) au large
# de la Bretagne et dans le golfe de Gascogne pour 2026 (déclinaison de l'ordre de 1 à 2° Ouest, qui diminue d'environ
# 0,15 à 0,2° par an) ; zone fictive, valeurs à remplacer par celles de la carte SHOM pour une zone réelle.
DECLINAISON = {"declinaison": -1.7, "annee": 2026.0, "variation_annuelle": 0.17}
DECIMALES_DEGRES = 7              # 1e-7 degré ≈ 1,1 cm en latitude

TITRE = "Zone d'essai"
DESCRIPTION = ("Zone fictive au large, dans le golfe de Gascogne, pour l'entraînement à la manœuvre d'un VLCC : "
               "passe balisée de 800 m, rade, îles, plateau rocheux marqué par des cardinales, danger isolé ; "
               "port à bassin dragué pour les ferries, alignement lumineux, phare et amers. Aucune donnée réelle.")
ATTRIBUTIONS = ("Zone fictive (ETDEL) : ne pas utiliser pour la navigation",)

# --- Passe de la Rade -----------------------------------------------------------------------------
ENTREE_PASSE = (0.0, -2500.0)     # (n, e) m : milieu de la première porte
CAP_GRILLE_PASSE = 90.0           # degrés : sens d'entrée, du large vers la rade
LONGUEUR_PASSE = 6000.0           # m, de la première à la dernière porte
LARGEUR_PASSE = 800.0             # m, entre bouées latérales d'une même porte
NOMBRE_PORTES = 5
DISTANCE_ATTERRISSAGE = 4000.0    # m, bouée d'eaux saines dans l'axe, en amont de l'entrée

# --- Plateau de la Passe et ses cardinales ----------------------------------------------------------
CENTRE_PLATEAU = (-1750.0, 1300.0)   # (n, e) m ; plateau allongé du Nord-Ouest au Sud-Est (grand axe au 120)
DISTANCE_CARDINALES = 300.0          # m, de l'extrémité du plateau à la cardinale, vers l'eau saine

# Préfixe des bouées latérales : « Passe 1 » (tribord, verte), « Passe 2 » (bâbord, rouge), …
PREFIXE_LATERALES = "Passe"

# --- Autres marques -------------------------------------------------------------------------------
ROCHE_DU_SUD = (-6500.0, 3000.0)     # (n, e) m : roche et tourelle de danger isolé bâtie dessus
EMISSAIRE = (-3300.0, 7900.0)        # (n, e) m : bout de l'émissaire, marque spéciale

# --- Port de la Rade et décor (J12a) : ESTIME, voir l'en-tête ; positions (n, e) en m ---------------------------------
AXE_PORT = -300.0                  # n de l'alignement d'entrée (090 grille)
# Encoche du port dans la Côte Est : de n = PORT_SUD à PORT_NORD, du rivage jusqu'à e = PORT_FOND (terre-plein).
PORT_NORD = 50.0
PORT_SUD = -650.0
PORT_FOND = 10780.0
# Altitudes des terres (m au-dessus du ZH), par nom ; défaut ALTITUDE_TERRE.
ALTITUDE_TERRE = 10.0
ALTITUDES = {"Hauteurs de l'Est": 45.0, "Île du Large": 30.0, "Île Plate": 6.0, "Plateau de la Passe": 1.5,
             "Roche du Sud": 2.0, "Terre-plein du Port": 5.0, "Jetée Nord": 6.0, "Jetée Sud": 6.0}
GENRES_TERRES = {"Hauteurs de l'Est": "colline", "Côte Est": "cote", "Île du Large": "ile", "Île Plate": "ile",
                 "Plateau de la Passe": "roche", "Roche du Sud": "roche", "Terre-plein du Port": "terre_plein", "Jetée Nord": "jetee",
                 "Jetée Sud": "jetee"}
# Bassin : n de −600 à −150, de l'entrée (e ≈ 10 000) au Quai du Fond (e = 10 650) ; terre-plein en U autour.
TERRES_PORT = (
    ("Terre-plein du Port", ((PORT_NORD, 10260.0), (PORT_NORD, PORT_FOND), (PORT_SUD, PORT_FOND), (PORT_SUD, 10130.0),
                             (-600.0, 10130.0), (-600.0, 10650.0), (-150.0, 10650.0), (-150.0, 10260.0))),
    ("Jetée Nord", ((-100.0, 9990.0), (-100.0, 10270.0), (-150.0, 10270.0), (-150.0, 9990.0))),
    ("Jetée Sud", ((-600.0, 10150.0), (-650.0, 10150.0), (-440.0, 9985.0), (-400.0, 10015.0))),
)
COTE_QUAI = 5.0                    # m au-dessus du ZH : arête des quais (altitude du terre-plein)
# Feux des balises selon leur genre (AISM, région A) : (caractère, couleur, phases en s, hauteur du foyer en m, portée
# nominale en milles). Durées des éclats : ESTIME (0,3 s pour les feux rapides, 0,5 s pour les éclats, 2 s pour l'éclat
# long, durée minimale de la recommandation AISM E-110) ; rythmes : ceux que l'AISM prescrit à chaque genre.
_Q = [0.3, 0.7]
FEUX_BALISES = {
    "laterale_babord": ("Fl R 4s", "rouge", [0.5, 3.5], 4.0, 3.0),
    "laterale_tribord": ("Fl G 4s", "vert", [0.5, 3.5], 4.0, 3.0),
    "cardinale_nord": ("Q", "blanc", list(_Q), 5.0, 5.0),
    "cardinale_est": ("Q(3) 10s", "blanc", _Q * 2 + [0.3, 7.7], 5.0, 5.0),
    "cardinale_sud": ("Q(6)+LFl 15s", "blanc", _Q * 6 + [2.0, 7.0], 5.0, 5.0),
    "cardinale_ouest": ("Q(9) 15s", "blanc", _Q * 8 + [0.3, 6.7], 5.0, 5.0),
    "danger_isole": ("Fl(2) 5s", "blanc", [0.5, 1.0, 0.5, 3.0], 8.0, 5.0),
    "eaux_saines": ("LFl 10s", "blanc", [2.0, 8.0], 5.0, 5.0),
    "speciale": ("Fl Y 5s", "jaune", [0.5, 4.5], 4.0, 3.0),
}
# Feux à terre : (nom, (n, e), support, caractère, couleur, phases, hauteur, portée en milles, secteurs en degrés).
SECTEUR_ALIGNEMENT = 6.0          # degrés de part et d'autre de l'axe
FEUX = (
    ("Phare de l'Île du Large", (2200.0, -1200.0), "phare", "Fl(3) 15s", "blanc",
     [0.5, 1.5, 0.5, 1.5, 0.5, 10.5], 55.0, 20.0, ()),
    ("Musoir Nord", (-125.0, 10000.0), "tourelle", "Fl(2) R 6s", "rouge", [0.5, 1.0, 0.5, 4.0], 12.0, 6.0, ()),
    ("Musoir Sud", (-420.0, 10000.0), "tourelle", "Fl(2) G 6s", "vert", [0.5, 1.0, 0.5, 4.0], 12.0, 6.0, ()),
    ("Alignement du Port, feu avant", (AXE_PORT, 10690.0), "mat", "Iso 4s", "blanc", [2.0, 2.0], 14.0, 10.0,
     ((90.0 - SECTEUR_ALIGNEMENT, 90.0 + SECTEUR_ALIGNEMENT, "blanc"),)),
    ("Alignement du Port, feu arrière", (AXE_PORT, 11300.0), "tourelle", "Oc 4s", "blanc", [3.0, 1.0], 32.0, 12.0,
     ((90.0 - SECTEUR_ALIGNEMENT, 90.0 + SECTEUR_ALIGNEMENT, "blanc"),)),
)
ALIGNEMENTS = (("Alignement du Port", "Alignement du Port, feu avant", "Alignement du Port, feu arrière"),)
# Amers : (nom, genre, (n, e), base, hauteur).
AMERS = (
    ("Château d'eau de la Pointe", "chateau_eau", (2500.0, 10300.0), ALTITUDE_TERRE, 40.0),
    ("Clocher du Bourg", "clocher", (-1500.0, 10900.0), ALTITUDE_TERRE, 45.0),
    ("Cheminée de la Centrale", "cheminee", (-2600.0, 10700.0), ALTITUDE_TERRE, 90.0),
    ("Grue 1", "grue", (-560.0, 10668.0), COTE_QUAI, 40.0),
    ("Grue 2", "grue", (-470.0, 10668.0), COTE_QUAI, 40.0),
)
# Bâtiments : (nom, genre, base, hauteur, (n_min, n_max, e_min, e_max)).
BATIMENTS = (
    ("Gare maritime", "terminal", COTE_QUAI, 14.0, (-90.0, -30.0, 10300.0, 10400.0)),
    ("Capitainerie", "bureau", COTE_QUAI, 16.0, (10.0, 40.0, 10280.0, 10310.0)),
    ("Hangar Nord", "hangar", COTE_QUAI, 12.0, (-100.0, -20.0, 10450.0, 10600.0)),
    ("Hangar Est", "hangar", COTE_QUAI, 12.0, (-560.0, -420.0, 10700.0, 10760.0)),
    ("Halle du Bourg", "bourg", ALTITUDE_TERRE, 8.0, (-1460.0, -1420.0, 10840.0, 10900.0)),
    ("Maisons du Bourg", "bourg", ALTITUDE_TERRE, 7.0, (-1580.0, -1540.0, 10860.0, 10950.0)),
    ("Centrale", "industrie", ALTITUDE_TERRE, 25.0, (-2660.0, -2560.0, 10760.0, 10900.0)),
)
# Quais (arêtes) et défenses : (nom, points (n, e)).
QUAIS = (
    ("Poste 1", ((-150.0, 10270.0), (-150.0, 10650.0))),
    ("Quai du Fond", ((-150.0, 10650.0), (-600.0, 10650.0))),
)
DEFENSES = (           # (quai, abscisses le long de la face, n ou e fixe de la face, côté de l'eau)
    ("Poste 1", tuple(range(10290, 10650, 20)), "n", -150.0, -1.0),
    ("Quai du Fond", tuple(range(-175, -600, -25)), "e", 10650.0, -1.0),
)
DEFENSE_LONGUEUR = 3.0           # m, le long du quai
DEFENSE_LARGEUR = 1.0            # m, saillie vers l'eau
DEFENSE_BASE = 1.0               # m au-dessus du ZH
DEFENSE_HAUTEUR = 3.5            # m
# J6a : fiche physique des défenses (zone.toml energie_kJ, ecrasement_m ; ESTIME, PIANC 2002, note
# docs/recherches/j6a_contacts_accostage.md) : quais du port dimensionnés pour l'E-Flexer (énergie normale ≈ 180 kJ à
# 0,15 m/s, facteur d'accostage anormal 2 des ferries : 400 kJ) ; ducs-d'Albe du Poste 2 pour le ferry de 100 m
# (≈ 43 kJ, × 2 : 150 kJ) ; écrasement nominal 70 % de la saillie (défenses à cône ou à cellule).
DEFENSE_ENERGIE_QUAI_KJ = 400.0
DEFENSE_ENERGIE_DUC_KJ = 150.0
DEFENSE_ECRASEMENT = 0.7         # m
# J6a : Poste 2, sur ducs-d'Albe, le long du côté sud du bassin (ferry de 100 m) : deux ducs-d'Albe d'accostage
# (6 × 6 m, une défense sur la face nord) espacés de 40 m (≈ 0,37 L_OA du ferry de 100 m), et deux ducs-d'Albe
# d'amarrage sans défense (5 × 5 m), 10 m en retrait de la ligne d'accostage. (nom, (n, e) du centre, côté, défense).
DUCS_D_ALBE = (
    ("Poste 2, duc-d'Albe d'accostage Ouest", (-570.0, 10380.0), 6.0, True),
    ("Poste 2, duc-d'Albe d'accostage Est", (-570.0, 10420.0), 6.0, True),
    ("Poste 2, duc-d'Albe d'amarrage Ouest", (-580.0, 10320.0), 5.0, False),
    ("Poste 2, duc-d'Albe d'amarrage Est", (-580.0, 10480.0), 5.0, False),
)
DUC_D_ALBE_HAUTEUR = 6.0         # m au-dessus du ZH (tête du duc-d'Albe)

# --- Bathymétrie (J5) : cotes au ZH en m, positives vers le bas ; ESTIME, voir l'en-tête -----------------------
FOND_LARGE = 100.0
PENTE_COTIERE = 0.03              # m/m
PAS_GRILLE_MESSAGE = 300.0        # m, grille publiée aux postes
ISOBATHES = (5.0, 10.0, 20.0, 30.0, 50.0)
# (nom, (n, e) du centre, demi-axe, demi-largeur, orientation en degrés (cap grille local de l'axe, écrit tel quel
# comme cap vrai : écart d'au plus la convergence du plan local, 0,1° à 12 km), cote, talus)
PLATEAUX = (
    ("Seuil de la Passe", (0.0, -500.0), 4000.0, 1500.0, 90.0, 18.0, 1500.0),
    ("Fond de la Rade", (-500.0, 6500.0), 6000.0, 3000.0, 0.0, 32.0, 2000.0),
    ("Plateau rocheux de la Passe", CENTRE_PLATEAU, 1250.0, 650.0, 120.0, 4.0, 600.0),
    ("Banc du Nord-Ouest", (7000.0, -7000.0), 2000.0, 1200.0, 60.0, 25.0, 1500.0),
    ("Plateau de l'Ouest", (8500.0, -1500.0), 1500.0, 1000.0, 90.0, 31.0, 1500.0),
    ("Banc du Large", (10000.0, -10500.0), 1000.0, 800.0, 45.0, 42.0, 1000.0),
    ("Basse de la Rade", (2500.0, 6300.0), 700.0, 500.0, 30.0, 7.7, 800.0),
    ("Haut-fond de l'Émissaire", (-3800.0, 6200.0), 600.0, 600.0, 0.0, 9.6, 800.0),
    ("Banc de l'Île Plate", (5800.0, 6000.0), 600.0, 600.0, 0.0, 12.8, 800.0),
    ("Banc des Caboteurs", (1200.0, 7600.0), 500.0, 400.0, 0.0, 5.8, 700.0),
    ("Basse de la Roche du Sud", ROCHE_DU_SUD, 300.0, 300.0, 0.0, 6.0, 900.0),
)
# (nom, (n, e) début, (n, e) fin, largeur au plafond, cote de dragage, pente du talus)
CHENAUX = (
    ("Chenal de la Rade", (0.0, -6000.0), (0.0, 4500.0), 700.0, 30.0, 0.25),
    # J12a : avant-port et bassin du Port de la Rade, dragués à 10 m (E-Flexer h/T 1,56).
    ("Bassin du Port", (-375.0, 9500.0), (-375.0, 10650.0), 450.0, 10.0, 0.25),
    # J6a : bassin d'évitage de l'avant-port, devant l'entrée, dragué à 10 m : carré de 500 m (plus de deux longueurs
    # hors tout de l'E-Flexer, 2 × 214,5 m : règle usuelle d'évitage sans remorqueur ; ESTIME).
    ("Bassin d'évitage", (-375.0, 9400.0), (-375.0, 9900.0), 500.0, 10.0, 0.25),
)


EN_TETE = """\
# ETDEL © 2026 — zone d'essai synthétique : passe balisée, rade, îles et dangers fictifs pour un VLCC
# FICHIER PRODUIT par pytheas/outils/zone_essai.py (python -m pytheas.outils.zone_essai) : ne pas le retoucher,
# modifier le générateur et le relancer. Format : pytheas/commun/bibliotheque.py (zone.toml, version 1).
# Positions WGS84 en degrés décimaux, arrondies à 1e-7 degré (≈ 1 cm). Géographie entièrement fictive, sans
# donnée tierce ; emprise et plan de calcul en mètres (n vers le Nord grille, e vers l'Est).
"""


# --- Géométrie dans le plan de calcul ---------------------------------------------------------------
def direction(cap_deg: float) -> np.ndarray:
    """Vecteur unitaire (n, e) du cap grille `cap_deg` (degrés, sens horaire depuis le Nord grille)."""
    cap = math.radians(cap_deg)
    return np.array([math.cos(cap), math.sin(cap)])


def point_axe_passe(distance: float) -> np.ndarray:
    """Point (n, e) de l'axe de la passe à `distance` m de l'entrée (négative : en amont, côté large)."""
    return np.array(ENTREE_PASSE) + distance * direction(CAP_GRILLE_PASSE)


def portes_passe() -> list[tuple[np.ndarray, np.ndarray]]:
    """(bouée bâbord, bouée tribord) de chaque porte, de l'entrée vers la rade, positions (n, e)."""
    babord = direction(CAP_GRILLE_PASSE - 90.0)        # à gauche en entrant
    portes = []
    for k in range(NOMBRE_PORTES):
        milieu = point_axe_passe(k * LONGUEUR_PASSE / (NOMBRE_PORTES - 1))
        portes.append((milieu + 0.5 * LARGEUR_PASSE * babord, milieu - 0.5 * LARGEUR_PASSE * babord))
    return portes


def contour(centre: tuple[float, float], demi_axe_n: float, demi_axe_e: float, rotation_deg: float,
            harmoniques: tuple[tuple[int, float, float], ...], nombre_points: int) -> np.ndarray:
    """Contour (k, 2) en (n, e) d'une île ou d'une roche : ellipse déformée par quelques harmoniques.

    Rayon multiplié par 1 + Σ a·cos(k·θ + φ) pour chaque harmonique (k, a, φ) ; avec Σ|a| < 1 le contour est
    étoilé autour du centre, donc simple. La rotation tourne l'ellipse dans le sens horaire (comme un cap).
    """
    theta = np.linspace(0.0, 2.0 * math.pi, nombre_points, endpoint=False)
    rayon = np.ones_like(theta)
    for k, amplitude, phase in harmoniques:
        rayon += amplitude * np.cos(k * theta + phase)
    n_local = demi_axe_n * rayon * np.cos(theta)
    e_local = demi_axe_e * rayon * np.sin(theta)
    rotation = math.radians(rotation_deg)
    n = centre[0] + n_local * math.cos(rotation) - e_local * math.sin(rotation)
    e = centre[1] + n_local * math.sin(rotation) + e_local * math.cos(rotation)
    return np.column_stack((n, e))


def rivage_cote_est(n: np.ndarray) -> np.ndarray:
    """Abscisse e (m) du rivage de la Côte Est à la cote n : anse de la rade, Pointe du Nord, découpures."""
    anse = 900.0 * np.exp(-((n + 800.0) / 2200.0) ** 2)
    pointe = 1900.0 * np.exp(-((n - 6800.0) / 1700.0) ** 2)
    decoupures = 160.0 * np.sin(n / 700.0 + 0.4) + 90.0 * np.sin(n / 260.0 + 1.3)
    return 9400.0 + anse - pointe + decoupures


def hauteurs_est() -> np.ndarray:
    """Relief de l'arrière-pays (J12a) : polygone à l'intérieur de la Côte Est (sans effet sur la bathymétrie ni sur le
    test « à terre »), toile de fond des amers et de l'alignement vu du large."""
    n = np.arange(-4500.0, 4501.0, 500.0)
    ouest = np.column_stack((n, 11500.0 + 150.0 * np.sin(n / 900.0)))
    return np.vstack((ouest, [[4500.0, 11900.0], [-4500.0, 11900.0]]))


def cote_est() -> np.ndarray:
    """Polygone de la Côte Est : rivage du Nord au Sud, puis le bord Est de l'emprise ; J12a : encoche du Port de la
    Rade (de PORT_NORD à PORT_SUD, du rivage à PORT_FOND), occupée par le terre-plein et le bassin."""
    n = np.arange(EMPRISE["n_max"], EMPRISE["n_min"] - 1.0, -250.0)
    nord, sud = n[n > PORT_NORD], n[n < PORT_SUD]
    encoche = np.array([[PORT_NORD, float(rivage_cote_est(np.array([PORT_NORD]))[0])], [PORT_NORD, PORT_FOND],
                        [PORT_SUD, PORT_FOND], [PORT_SUD, float(rivage_cote_est(np.array([PORT_SUD]))[0])]])
    rivage = np.vstack((np.column_stack((nord, rivage_cote_est(nord))), encoche,
                        np.column_stack((sud, rivage_cote_est(sud)))))
    bord = np.array([[EMPRISE["n_min"], EMPRISE["e_max"]], [EMPRISE["n_max"], EMPRISE["e_max"]]])
    return np.vstack((rivage, bord))


def cardinales_plateau(plateau: np.ndarray) -> list[tuple[str, str, float, float]]:
    """Les quatre cardinales du Plateau de la Passe (polygone (k, 2) en (n, e)), (nom, genre, n, e).

    Chacune est à DISTANCE_CARDINALES de l'extrémité du plateau de son côté, dans l'alignement du centre :
    l'eau saine est du côté que nomme la marque (cardinale Nord : passer au Nord).
    """
    n0, e0 = CENTRE_PLATEAU
    (n_min, e_min), (n_max, e_max) = plateau.min(axis=0), plateau.max(axis=0)
    return [
        ("Plateau Nord", "cardinale_nord", n_max + DISTANCE_CARDINALES, e0),
        ("Plateau Est", "cardinale_est", n0, e_max + DISTANCE_CARDINALES),
        ("Plateau Sud", "cardinale_sud", n_min - DISTANCE_CARDINALES, e0),
        ("Plateau Ouest", "cardinale_ouest", n0, e_min - DISTANCE_CARDINALES),
    ]


def geographie() -> tuple[list[tuple[str, np.ndarray]], list[tuple[str, str, float, float]]]:
    """(terres, balises) dans le plan de calcul : [(nom, points (k, 2) en (n, e))], [(nom, genre, n, e)]."""
    plateau = contour(CENTRE_PLATEAU, 330.0, 950.0, 30.0,
                      ((2, 0.08, 0.4), (3, 0.10, 2.1), (4, 0.05, 1.0), (6, 0.04, 0.7), (9, 0.02, 1.7)), 48)
    terres = [
        ("Côte Est", cote_est()),
        ("Île du Large", contour((3000.0, 700.0), 1650.0, 2650.0, 12.0,
                                 ((2, 0.07, 0.6), (3, 0.08, 1.9), (5, 0.04, 0.3), (7, 0.02, 2.2)), 64)),
        ("Île Plate", contour((8300.0, 3700.0), 550.0, 900.0, -25.0,
                              ((2, 0.06, 1.1), (3, 0.07, 0.2), (5, 0.03, 2.6)), 40)),
        ("Plateau de la Passe", plateau),
        ("Roche du Sud", contour(ROCHE_DU_SUD, 45.0, 55.0, 30.0, ((3, 0.12, 0.5),), 12)),
    ]
    terres.extend((nom, np.array(points, dtype=float)) for nom, points in TERRES_PORT)
    terres.append(("Hauteurs de l'Est", hauteurs_est()))

    balises: list[tuple[str, str, float, float]] = []
    for k, (babord, tribord) in enumerate(portes_passe()):
        balises.append((f"{PREFIXE_LATERALES} {2 * k + 1}", "laterale_tribord", *tribord))
        balises.append((f"{PREFIXE_LATERALES} {2 * k + 2}", "laterale_babord", *babord))
    balises.append(("Atterrissage", "eaux_saines", *point_axe_passe(-DISTANCE_ATTERRISSAGE)))
    balises.extend(cardinales_plateau(plateau))
    balises.append(("Roche du Sud", "danger_isole", *ROCHE_DU_SUD))
    balises.append(("Émissaire", "speciale", *EMISSAIRE))
    return terres, [(nom, genre, float(n), float(e)) for nom, genre, n, e in balises]


# --- Données et texte du fichier ----------------------------------------------------------------------
def plan_local() -> PlanLocal:
    return PlanLocal(CENTRE_LAT, CENTRE_LON)


def _degres(valeur: float) -> float:
    return round(float(valeur), DECIMALES_DEGRES)


def _point(plan: PlanLocal, n: float, e: float) -> list[float]:
    lat, lon = plan.vers_wgs84(n, e)
    return [_degres(lat), _degres(lon)]


def donnees_bathymetrie(plan: PlanLocal) -> dict:
    """Section [bathymetrie] (positions WGS84 arrondies)."""
    plateaux = []
    for nom, (n, e), demi_axe, demi_largeur, orientation, cote, talus in PLATEAUX:
        lat, lon = _point(plan, n, e)
        plateaux.append({"nom": nom, "lat": lat, "lon": lon, "demi_axe": demi_axe, "demi_largeur": demi_largeur,
                         "orientation_deg": orientation, "cote": cote, "talus": talus})
    chenaux = [{"nom": nom, "debut": _point(plan, *debut), "fin": _point(plan, *fin), "largeur": largeur,
                "cote": cote, "pente_talus": pente} for nom, debut, fin, largeur, cote, pente in CHENAUX]
    return {"fond": FOND_LARGE, "pente_cotiere": PENTE_COTIERE, "pas_grille_message": PAS_GRILLE_MESSAGE,
            "isobathes": list(ISOBATHES), "plateaux": plateaux, "chenaux": chenaux}


def donnees_zone() -> dict:
    """Contenu du zone.toml (positions WGS84 arrondies), tel que tomllib le relira."""
    plan = plan_local()
    terres, balises = geographie()
    donnees_terres = []
    for nom, points in terres:
        latitudes, longitudes = plan.vers_wgs84(points[:, 0], points[:, 1])
        donnees_terres.append({"nom": nom, "points": [[_degres(lat), _degres(lon)]
                                                       for lat, lon in zip(latitudes, longitudes)]})
    donnees_balises = []
    for nom, genre, n, e in balises:
        lat, lon = plan.vers_wgs84(n, e)
        donnees_balises.append({"nom": nom, "genre": genre, "lat": _degres(lat), "lon": _degres(lon)})
    for terre in donnees_terres:
        terre["genre"] = GENRES_TERRES[terre["nom"]]
        terre["altitude"] = ALTITUDES.get(terre["nom"], ALTITUDE_TERRE)
    for balise in donnees_balises:
        caractere, couleur, phases, hauteur, portee = FEUX_BALISES[balise["genre"]]
        balise["feu"] = {"hauteur": hauteur, "caractere": caractere, "couleur": couleur, "phases": list(phases),
                         "portee_milles": portee}
    return {
        "identite": {"nom": TITRE, "format": FORMAT_ZONE, "synthetique": True, "description": DESCRIPTION},
        "centre": {"lat": _degres(CENTRE_LAT), "lon": _degres(CENTRE_LON)},
        "emprise": dict(EMPRISE),
        "eau": {"profondeur": PROFONDEUR_BATHYMETRIE, "masse_volumique": MASSE_VOLUMIQUE_EAU},
        "magnetisme": dict(DECLINAISON),
        "bathymetrie": donnees_bathymetrie(plan),
        "attributions": {"liste": list(ATTRIBUTIONS)},
        "terres": donnees_terres,
        "balises": donnees_balises,
        **donnees_decor(plan),
    }


def _rectangle(n_min: float, n_max: float, e_min: float, e_max: float) -> tuple[tuple[float, float], ...]:
    return ((n_min, e_min), (n_min, e_max), (n_max, e_max), (n_max, e_min))


def ouvrages_port() -> list[tuple[str, str, float, float, float, tuple[tuple[float, float], ...], dict]]:
    """Quais (arêtes), défenses et ducs-d'Albe du port : (nom, genre, base, hauteur, largeur, points (n, e), fiche
    physique d'une défense : {energie_kJ, ecrasement_m} ; {} pour un autre ouvrage). Un duc-d'Albe est un contour
    fermé (premier point répété)."""
    fiche_quai = {"energie_kJ": DEFENSE_ENERGIE_QUAI_KJ, "ecrasement_m": DEFENSE_ECRASEMENT}
    ouvrages = [(nom, "quai", COTE_QUAI - 0.3, 0.3, 1.0, points, {}) for nom, points in QUAIS]
    for quai, abscisses, axe, face, cote_eau in DEFENSES:
        for numero, s in enumerate(abscisses, start=1):
            decalage = face + cote_eau * 0.5 * DEFENSE_LARGEUR
            a, b = s - 0.5 * DEFENSE_LONGUEUR, s + 0.5 * DEFENSE_LONGUEUR
            points = ((decalage, a), (decalage, b)) if axe == "n" else ((a, decalage), (b, decalage))
            ouvrages.append((f"{quai}, défense {numero}", "defense", DEFENSE_BASE, DEFENSE_HAUTEUR, DEFENSE_LARGEUR,
                             points, dict(fiche_quai)))
    for nom, (n, e), cote, avec_defense in DUCS_D_ALBE:
        h = 0.5 * cote
        contour = ((n - h, e - h), (n - h, e + h), (n + h, e + h), (n + h, e - h), (n - h, e - h))
        ouvrages.append((nom, "duc_d_albe", 0.0, DUC_D_ALBE_HAUTEUR, 1.0, contour, {}))
        if avec_defense:            # défense sur la face nord (côté du bassin), saillie vers le Nord
            axe = n + h + 0.5 * DEFENSE_LARGEUR
            ouvrages.append((f"{nom}, défense", "defense", DEFENSE_BASE, DEFENSE_HAUTEUR, DEFENSE_LARGEUR,
                             ((axe, e - 0.5 * DEFENSE_LONGUEUR), (axe, e + 0.5 * DEFENSE_LONGUEUR)),
                             {"energie_kJ": DEFENSE_ENERGIE_DUC_KJ, "ecrasement_m": DEFENSE_ECRASEMENT}))
    return ouvrages


def donnees_decor(plan: PlanLocal) -> dict:
    """Sections du décor (J12a) : [[feux]], [[amers]], [[batiments]], [[ouvrages]], [[alignements]]."""
    feux = []
    for nom, (n, e), support, caractere, couleur, phases, hauteur, portee, secteurs in FEUX:
        lat, lon = _point(plan, n, e)
        feu = {"nom": nom, "lat": lat, "lon": lon, "support": support, "hauteur": hauteur, "caractere": caractere,
               "couleur": couleur, "phases": list(phases), "portee_milles": portee}
        if secteurs:
            feu["secteurs"] = [{"debut_deg": debut, "fin_deg": fin, "couleur": c} for debut, fin, c in secteurs]
        feux.append(feu)
    amers = []
    for nom, genre, (n, e), base, hauteur in AMERS:
        lat, lon = _point(plan, n, e)
        amers.append({"nom": nom, "genre": genre, "lat": lat, "lon": lon, "base": base, "hauteur": hauteur})
    batiments = [{"nom": nom, "genre": genre, "base": base, "hauteur": hauteur,
                  "points": [_point(plan, n, e) for n, e in _rectangle(*cadre)]}
                 for nom, genre, base, hauteur, cadre in BATIMENTS]
    ouvrages = [{"nom": nom, "genre": genre, "base": base, "hauteur": hauteur, "largeur": largeur,
                 "points": [_point(plan, n, e) for n, e in points], **fiche}
                for nom, genre, base, hauteur, largeur, points, fiche in ouvrages_port()]
    alignements = [{"nom": nom, "avant": avant, "arriere": arriere} for nom, avant, arriere in ALIGNEMENTS]
    return {"feux": feux, "amers": amers, "batiments": batiments, "ouvrages": ouvrages, "alignements": alignements}


def _valeur(cle: str, valeur) -> str:
    """Ligne « cle = valeur » mise en forme par tomli-w (échappement des chaînes, booléens, listes)."""
    return tomli_w.dumps({cle: valeur})


def _degres_texte(valeur: float) -> str:
    return f"{valeur:.{DECIMALES_DEGRES}f}"


def _valeur_ligne(cle: str, valeur) -> str:
    """« cle = valeur » sur une ligne, sans fin de ligne : listes de nombres écrites « [0.5, 3.5] », le reste par
    tomli-w."""
    if isinstance(valeur, list) and all(isinstance(x, float) for x in valeur):
        return f"{cle} = [" + ", ".join(repr(x) for x in valeur) + "]"
    return _valeur(cle, valeur).rstrip("\n")


def _table_en_ligne(table: dict) -> str:
    """Table TOML en ligne « { cle = valeur, … } »."""
    return "{ " + ", ".join(_valeur_ligne(cle, valeur) for cle, valeur in table.items()) + " }"


def texte_zone() -> str:
    """Texte complet du zone.toml : en-tête de commentaires, sections, un point [lat, lon] par ligne.

    Valeurs écrites par tomli-w ; les degrés en notation fixe à 7 décimales, alignés. Le texte est relu par
    tomllib et comparé aux données avant d'être rendu.
    """
    donnees = donnees_zone()
    morceaux = [EN_TETE]
    identite = donnees["identite"]
    morceaux.append("\n[identite]\n" + "".join(_valeur(cle, identite[cle]) for cle in identite))
    morceaux.append(
        "\n[centre]\n"
        "# Centre de la zone (le plan de calcul est le Lambert Manche, § 4.7).\n"
        f"lat = {_degres_texte(donnees['centre']['lat'])}\n"
        f"lon = {_degres_texte(donnees['centre']['lon'])}\n")
    morceaux.append(
        "\n[emprise]\n"
        "# Rectangle du plan de calcul couvert par la zone (m), compté depuis la projection du centre.\n"
        + "".join(_valeur(cle, valeur) for cle, valeur in donnees["emprise"].items()))
    morceaux.append(
        "\n[eau]\n"
        "# J5 : cotes de la section [bathymetrie] (avant J5 : eau profonde partout).\n"
        + _valeur("profondeur", donnees["eau"]["profondeur"])
        + "# ESTIME : masse volumique usuelle de l'eau de mer (~35 g/kg, ~15 °C), en kg/m³.\n"
        + _valeur("masse_volumique", donnees["eau"]["masse_volumique"]))
    morceaux.append(
        "\n[magnetisme]\n"
        "# 0.16.0 : déclinaison magnétique (degrés, > 0 Est) à l'année de référence, variation annuelle (°/an) ;\n"
        "# compas magnétique des navires (capteurs du serveur). ESTIME : ordre de grandeur WMM2025 du golfe de\n"
        "# Gascogne en 2026.\n"
        + "".join(_valeur(cle, valeur) for cle, valeur in donnees["magnetisme"].items()))
    bathymetrie = donnees["bathymetrie"]
    morceaux.append(
        "\n[bathymetrie]\n"
        "# J5 : bathymétrie synthétique (ESTIME, choix de conception : pytheas/outils/zone_essai.py), cotes au zéro\n"
        "# hydrographique en m, positives vers le bas, marée nulle ; pentes en m/m, distances en m.\n"
        + "".join(_valeur(cle, bathymetrie[cle]) for cle in ("fond", "pente_cotiere", "pas_grille_message"))
        + "isobathes = [" + ", ".join(repr(float(x)) for x in bathymetrie["isobathes"]) + "]\n")
    for plateau in bathymetrie["plateaux"]:
        morceaux.append(
            "\n[[bathymetrie.plateaux]]\n" + _valeur("nom", plateau["nom"])
            + f"lat = {_degres_texte(plateau['lat'])}\nlon = {_degres_texte(plateau['lon'])}\n"
            + "".join(_valeur(cle, plateau[cle]) for cle in ("demi_axe", "demi_largeur", "orientation_deg", "cote",
                                                              "talus")))
    for chenal in bathymetrie["chenaux"]:
        morceaux.append(
            "\n[[bathymetrie.chenaux]]\n" + _valeur("nom", chenal["nom"])
            + "".join(f"{bout} = [{_degres_texte(chenal[bout][0])}, {_degres_texte(chenal[bout][1])}]\n"
                      for bout in ("debut", "fin"))
            + "".join(_valeur(cle, chenal[cle]) for cle in ("largeur", "cote", "pente_talus")))
    morceaux.append("\n[attributions]\n" + _valeur("liste", donnees["attributions"]["liste"]))
    for terre in donnees["terres"]:
        lignes = "".join(f"    [{_degres_texte(lat)}, {_degres_texte(lon)}],\n" for lat, lon in terre["points"])
        morceaux.append("\n[[terres]]\n" + _valeur("nom", terre["nom"]) + _valeur("genre", terre["genre"])
                        + _valeur("altitude", terre["altitude"]) + "points = [\n" + lignes + "]\n")
    for balise in donnees["balises"]:
        morceaux.append(
            "\n[[balises]]\n" + _valeur("nom", balise["nom"]) + _valeur("genre", balise["genre"])
            + f"lat = {_degres_texte(balise['lat'])}\nlon = {_degres_texte(balise['lon'])}\n"
            + "feu = " + _table_en_ligne(balise["feu"]) + "\n")
    morceaux.append(
        "\n# J12a : décor de la passerelle 3D et de la carte (feux à terre, amers, bâtiments, ouvrages,\n"
        "# alignements) ;\n"
        "# hauteurs en m au-dessus du zéro hydrographique ; phases des feux en s (lumière, obscurité, …).\n")
    for feu in donnees["feux"]:
        morceaux.append(
            "\n[[feux]]\n" + _valeur("nom", feu["nom"])
            + f"lat = {_degres_texte(feu['lat'])}\nlon = {_degres_texte(feu['lon'])}\n"
            + "".join(_valeur_ligne(cle, feu[cle]) + "\n" for cle in ("support", "hauteur", "caractere", "couleur",
                                                                      "phases", "portee_milles"))
            + ("secteurs = [" + ", ".join(_table_en_ligne(s) for s in feu["secteurs"]) + "]\n"
               if "secteurs" in feu else ""))
    for amer in donnees["amers"]:
        morceaux.append(
            "\n[[amers]]\n" + _valeur("nom", amer["nom"]) + _valeur("genre", amer["genre"])
            + f"lat = {_degres_texte(amer['lat'])}\nlon = {_degres_texte(amer['lon'])}\n"
            + _valeur("base", amer["base"]) + _valeur("hauteur", amer["hauteur"]))
    for section in ("batiments", "ouvrages"):
        for objet in donnees[section]:
            cles = ("nom", "genre", "base", "hauteur") + (("largeur",) if section == "ouvrages" else ())
            cles += tuple(cle for cle in ("energie_kJ", "ecrasement_m", "frottement") if cle in objet)
            points = ", ".join(f"[{_degres_texte(lat)}, {_degres_texte(lon)}]" for lat, lon in objet["points"])
            morceaux.append(f"\n[[{section}]]\n" + "".join(_valeur(cle, objet[cle]) for cle in cles)
                            + f"points = [{points}]\n")
    for alignement in donnees["alignements"]:
        morceaux.append("\n[[alignements]]\n" + "".join(_valeur(cle, alignement[cle])
                                                         for cle in ("nom", "avant", "arriere")))
    texte = "".join(morceaux)
    if tomllib.loads(texte) != donnees:
        raise RuntimeError("zone.toml produit : la relecture par tomllib ne rend pas les données écrites")
    return texte


def ecrire_zone(chemin: Path) -> Path:
    """Écrit le zone.toml (UTF-8, fins de ligne LF) ; crée le dossier au besoin."""
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with chemin.open("w", encoding="utf-8", newline="\n") as fichier:
        fichier.write(texte_zone())
    return chemin


def main(arguments: list[str] | None = None) -> int:
    analyseur = argparse.ArgumentParser(prog="python -m pytheas.outils.zone_essai",
                                        description="Écrit le zone.toml de la zone d'essai synthétique.")
    analyseur.add_argument("--sortie", type=Path, default=chemin_zone(NOM_ZONE),
                           help="fichier à écrire (défaut : monde/essai/zone.toml)")
    args = analyseur.parse_args(arguments)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # console Windows (cp1252)
    chemin = ecrire_zone(args.sortie)
    terres, balises = geographie()
    print(f"Zone d'essai écrite : {chemin} ({len(terres)} terres, {len(balises)} balises)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

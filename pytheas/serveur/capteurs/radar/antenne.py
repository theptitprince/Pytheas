# ETDEL © 2026 — radar : antenne et émetteur-récepteur, propagation, équation radar, seuil de détection (§ 6.3)
"""Antenne et émetteur-récepteur du radar provisoire (J20), fonctions pures.

Antenne lue dans `[[radars]]` de navire.toml quand la fiche en a une (section à poser par l'agent `navires`), sinon
valeurs d'un radar de passerelle bande X publiées (Furuno FAR-2127, antenne XN24AF de 8 pieds) et position ESTIME
d'après `[postes_de_vue]` et `[silhouette]`.

Équation radar (Skolnik, *Introduction to Radar Systems*, 3e éd., 2001, chap. 2) :
    S/N = Pt·G²·λ²·σ·F⁴ / ((4π)³·R⁴·k·T0·Fn·B·L)
F : facteur de propagation des deux trajets (direct et réfléchi sur une mer calme), sur terre sphérique au rayon
effectif 4/3 R (Blake L. V., *Radar Range-Performance Analysis*, 1986, chap. 6 : point de réflexion, hauteurs
effectives) ; coefficient de réflexion −1 (mer calme, polarisation horizontale, incidence rasante) ; facteur de
divergence pris à 1 : avec lui, les cibles basses et hautes du tableau de MSC.192(79) s'écartent de 10 % entre elles,
sans lui de 3 % (calage dans le rapport de la tâche radar_provisoire).

Seuil de détection : probabilité de détection 0,8 et de fausse alarme 10⁻⁴ (MSC.192(79), § 5.3.1.1), rapport
signal/bruit par impulsion requis pour n impulsions intégrées par l'équation d'Albersheim (Albersheim W. J., 1981,
*A closed-form approximation to Robertson's detection characteristics*, Proc. IEEE 69 (7) ; Skolnik, Radar Handbook,
3e éd., 2008, chap. 2), n = impulsions dans l'ouverture horizontale.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

MILLE = 1852.0                       # m
VITESSE_LUMIERE = 299_792_458.0      # m/s
BOLTZMANN = 1.380649e-23             # J/K (SI 2019)
T0 = 290.0                           # K, température de référence du facteur de bruit (IEEE Std 145)
# Rayon terrestre effectif 4/3 R (atmosphère standard ; Skolnik 2001, § 8.2). R : rayon moyen de l'IUGG, 6 371 km.
RAYON_EFFECTIF = 4.0 / 3.0 * 6_371_000.0

# --- Radar de passerelle de référence : Furuno FAR-2117/2127/2137S, fiche technique (« Specifications », brochure
# Furuno, lue le 14/11/2026 ; https://downloads.psl.noaa.gov/psd3/cruises/SPURS2_2016_2017/Xband/
# radar_manuals_and_background/FAR2117-specs.pdf), FAR-2127 (bande X, 25 kW) et antenne XN24AF (8 pieds).
FREQUENCE = 9410e6                   # Hz, bande X : 9 410 MHz ± 30 MHz
PUISSANCE_CRETE = 25e3               # W, FAR-2127
OUVERTURE_H = math.radians(0.95)     # XN24AF, ouverture horizontale à −3 dB
OUVERTURE_V = math.radians(20.0)     # XN24AF, ouverture verticale
LOBES_PROCHES_DB = -28.0             # XN24AF, lobes secondaires à moins de 10° de l'axe (aller)
LOBES_LOINTAINS_DB = -32.0           # XN24AF, au-delà de 10°
ANGLE_LOBES_PROCHES = math.radians(10.0)
ROTATION_TR_MIN = 24                 # tr/min, FAR-2117/2127 (24 ou 42 tr/min ; 24 : navire de commerce)
# Impulsions (µs) et fréquences de répétition (Hz) du FAR-2127 (même fiche) ; bande passante du récepteur : courte
# 40 MHz, moyenne 10 MHz, longue 3 MHz (fiche Furuno FAR-21x7, d'après la recherche du 14/11/2026 ; rangement des six
# impulsions dans les trois bandes : ESTIME, la fiche ne nomme que « short, middle, long »).
IMPULSIONS = {             # durée (s) : (fréquence de répétition (Hz), bande passante (Hz))
    0.07e-6: (3000.0, 40e6),
    0.15e-6: (3000.0, 40e6),
    0.3e-6: (1500.0, 10e6),
    0.5e-6: (1000.0, 10e6),
    0.7e-6: (1000.0, 3e6),
    1.2e-6: (600.0, 3e6),
}
# Gain de l'antenne : G ≈ 26 000 / (θ_H·θ_V), ouvertures en degrés (formule des antennes pratiques, Skolnik 2001,
# § 9.2) : 31,4 dB pour la XN24AF (la fiche ne donne pas le gain).
GAIN_ANTENNE = 26_000.0 / (math.degrees(OUVERTURE_H) * math.degrees(OUVERTURE_V))
FACTEUR_BRUIT_DB = 6.0               # ESTIME : valeur courante des récepteurs bande X de navire (fiche muette)
# Affaiblissements du système (lignes, balayage, traitement…), CALÉ sur le tableau 2 de MSC.192(79) (détection sans
# fouillis, antenne à 15 m) : la valeur qui met les cibles ponctuelles du tableau (petit navire avec réflecteur,
# bouées avec et sans réflecteur, navire de 10 m, marque de chenal de la note 3) à leur distance à ±7 %, avec
# l'impulsion longue (1,2 µs). Le radar simulé est ainsi au minimum réglementaire (un radar réel a de la marge).
# Méthode et résultats : rapport de la tâche radar_provisoire.
AFFAIBLISSEMENTS_DB = 31.4
# Réflectivité des faces de terre (σ par m² de face vue de face, γ) : ESTIME 0 dB (paroi rugueuse vue sous incidence
# normale), retenue parce qu'elle met les côtes de 60, 6 et 3 m du tableau 2 de MSC.192(79) à leur distance (rapport) ;
# bâti : +6 dB, ESTIME (dièdres façade-sol des ports et des villes ; Nathanson F. E., *Radar Design Principles*, 1991,
# chap. 7 : le bâti renvoie nettement plus que la campagne).
GAMMA_TERRE_DB = 0.0
GAMMA_BATI_DB = 6.0

# Portées de MSC.192(79), § 5.10.1 (milles).
PORTEES_MILLES = (0.25, 0.5, 0.75, 1.5, 3.0, 6.0, 12.0, 24.0)
# Impulsion choisie par l'émetteur selon la portée (ESTIME : les six impulsions du FAR-2127 réparties sur les huit
# portées, de la plus courte à la plus longue).
IMPULSION_AUTO = {0.25: 0.07e-6, 0.5: 0.07e-6, 0.75: 0.07e-6, 1.5: 0.15e-6, 3.0: 0.3e-6, 6.0: 0.7e-6,
                  12.0: 1.2e-6, 24.0: 1.2e-6}
NOMBRE_CASES = 1024                  # cases par rayon
RAYONS_PAR_TOUR = 2048               # rayons par tour (gisement en 1/2048 de tour)

# Détection (MSC.192(79), § 5.3.1.1).
PROBABILITE_DETECTION = 0.8
PROBABILITE_FAUSSE_ALARME = 1e-4


@dataclass(frozen=True)
class Antenne:
    """Antenne et émetteur-récepteur d'un radar, dans le repère du navire (§ 4.7)."""

    nom: str = "X"
    x: float = 0.0                    # m, en avant du milieu de Lpp
    y: float = 0.0                    # m, sur tribord
    hauteur: float = 15.0             # m au-dessus de la flottaison
    rotation_tr_min: int = ROTATION_TR_MIN
    frequence: float = FREQUENCE
    puissance: float = PUISSANCE_CRETE
    ouverture_h: float = OUVERTURE_H
    ouverture_v: float = OUVERTURE_V
    lobes_proches_db: float = LOBES_PROCHES_DB
    lobes_lointains_db: float = LOBES_LOINTAINS_DB
    facteur_bruit_db: float = FACTEUR_BRUIT_DB
    affaiblissements_db: float = AFFAIBLISSEMENTS_DB
    portees_milles: tuple[float, ...] = field(default=PORTEES_MILLES)

    @property
    def longueur_onde(self) -> float:
        return VITESSE_LUMIERE / self.frequence

    @property
    def gain(self) -> float:
        return 26_000.0 / (math.degrees(self.ouverture_h) * math.degrees(self.ouverture_v))


def antenne_du_navire(donnees: dict) -> Antenne:
    """Antenne du navire depuis sa fiche lue (navire.toml) : premier `[[radars]]` s'il existe, sinon ESTIME :
    - position : au droit des yeux de la timonerie (`[postes_de_vue] x`), dans l'axe ; à défaut au milieu ;
    - hauteur : toit de la timonerie (`[silhouette] franc_bord + chateau_hauteur`) + 5 m de mât radar (ordre de
      grandeur des mâts radar au-dessus des timoneries) ; sans silhouette, `hauteur_oeil` + 6 m ; sans rien, 15 m
      (hauteur de référence de MSC.192(79))."""
    radars = donnees.get("radars") or []
    if radars:
        r = radars[0]
        return Antenne(nom=str(r.get("nom", "X")), x=float(r["x"]), y=float(r.get("y", 0.0)),
                       hauteur=float(r["hauteur"]),
                       rotation_tr_min=int(r.get("rotation_tr_min", ROTATION_TR_MIN)),
                       ouverture_h=math.radians(float(r.get("ouverture_h_deg", math.degrees(OUVERTURE_H)))),
                       ouverture_v=math.radians(float(r.get("ouverture_v_deg", math.degrees(OUVERTURE_V)))),
                       puissance=float(r.get("puissance_kW", PUISSANCE_CRETE / 1e3)) * 1e3,
                       portees_milles=tuple(float(p) for p in r.get("portees_milles", PORTEES_MILLES)))
    vue, silhouette = donnees.get("postes_de_vue"), donnees.get("silhouette")
    x = float(vue["x"]) if vue else 0.0
    if silhouette:
        hauteur = float(silhouette["franc_bord"]) + float(silhouette["chateau_hauteur"]) + 5.0
    elif vue:
        hauteur = float(vue["hauteur_oeil"]) + 6.0
    else:
        hauteur = 15.0
    return Antenne(x=x, hauteur=hauteur)


def impulsion_choisie(portee_milles: float, impulsion: float | None) -> float:
    """Durée d'impulsion (s) : celle demandée, sinon celle de la portée (`IMPULSION_AUTO`, portée la plus proche)."""
    if impulsion is not None:
        return impulsion
    plus_proche = min(IMPULSION_AUTO, key=lambda p: abs(p - portee_milles))
    return IMPULSION_AUTO[plus_proche]


def impulsions_dans_ouverture(antenne: Antenne, impulsion: float) -> float:
    """Nombre d'impulsions reçues d'une cible ponctuelle pendant que l'ouverture horizontale la balaie."""
    frequence_repetition = IMPULSIONS[impulsion][0]
    vitesse = antenne.rotation_tr_min * 2.0 * math.pi / 60.0
    return frequence_repetition * antenne.ouverture_h / vitesse


def snr_requis(n: float, pd: float = PROBABILITE_DETECTION, pfa: float = PROBABILITE_FAUSSE_ALARME) -> float:
    """S/N par impulsion requis (rapport, pas en dB) pour n impulsions intégrées sans cohérence (Albersheim 1981)."""
    a = math.log(0.62 / pfa)
    b = math.log(pd / (1.0 - pd))
    db = -5.0 * math.log10(n) + (6.2 + 4.54 / math.sqrt(n + 0.44)) * math.log10(a + 0.12 * a * b + 1.7 * b)
    return 10.0 ** (db / 10.0)


def constante_radar(antenne: Antenne, impulsion: float) -> float:
    """K tel que S/N par impulsion = K·σ·F⁴/R⁴ (σ en m², R en m) : Pt·G²·λ² / ((4π)³·k·T0·Fn·B·L)."""
    bande = IMPULSIONS[impulsion][1]
    lam = antenne.longueur_onde
    bruit = BOLTZMANN * T0 * 10.0 ** (antenne.facteur_bruit_db / 10.0) * bande
    return (antenne.puissance * antenne.gain ** 2 * lam ** 2
            / ((4.0 * math.pi) ** 3 * bruit * 10.0 ** (antenne.affaiblissements_db / 10.0)))


def diagramme_aller_retour(antenne: Antenne, ecart: np.ndarray) -> np.ndarray:
    """Gain d'antenne relatif aller et retour (g², puissance) pour un écart angulaire au faisceau (rad, quelconque) :
    lobe principal gaussien à −3 dB à ±θ_H/2 (approximation usuelle, Skolnik 2001, § 9.2), plancher des lobes
    secondaires de la fiche (−28 dB à moins de 10°, −32 dB au-delà)."""
    ecart = np.abs((np.asarray(ecart, dtype=float) + math.pi) % (2.0 * math.pi) - math.pi)
    principal = np.exp(-4.0 * math.log(2.0) * (ecart / antenne.ouverture_h) ** 2)
    plancher = np.where(ecart < ANGLE_LOBES_PROCHES, 10.0 ** (antenne.lobes_proches_db / 10.0),
                        10.0 ** (antenne.lobes_lointains_db / 10.0))
    aller = np.maximum(principal, plancher)
    return aller * aller


def diagramme_vertical(antenne: Antenne, site: np.ndarray) -> np.ndarray:
    """Gain relatif aller et retour selon le site (rad, au-dessus de l'horizontale de l'antenne) : gaussien à −3 dB à
    ±θ_V/2 (antenne de navire pointée à l'horizontale)."""
    aller = np.exp(-4.0 * math.log(2.0) * (np.asarray(site) / antenne.ouverture_v) ** 2)
    return aller * aller


def propagation4(h1: float, h2: np.ndarray, d: np.ndarray, longueur_onde: float) -> np.ndarray:
    """F⁴ des deux trajets entre une antenne à h1 et un point à h2 (m au-dessus de l'eau), distance horizontale d (m),
    sur terre sphérique au rayon effectif (Blake 1986, chap. 6 ; voir l'en-tête). 0 au-delà de l'horizon commun."""
    h2 = np.asarray(h2, dtype=float)
    d = np.maximum(np.asarray(d, dtype=float), 1.0)
    haut = np.maximum(h1, h2)
    bas = np.maximum(np.minimum(h1, h2), 0.0)
    p = 2.0 / math.sqrt(3.0) * np.sqrt(RAYON_EFFECTIF * (haut + bas) + d * d / 4.0)
    phi = np.arccos(np.clip(2.0 * RAYON_EFFECTIF * (haut - bas) * d / p ** 3, -1.0, 1.0))
    d1 = d / 2.0 + p * np.cos((phi + math.pi) / 3.0)          # distance du point de réflexion au plus haut
    d2 = d - d1
    h1e = haut - d1 * d1 / (2.0 * RAYON_EFFECTIF)
    h2e = bas - d2 * d2 / (2.0 * RAYON_EFFECTIF)
    difference = 2.0 * np.maximum(h1e, 0.0) * np.maximum(h2e, 0.0) / d
    s = np.sin(math.pi * difference / longueur_onde)
    return np.where((h1e > 0.0) & (h2e > 0.0), 16.0 * s ** 4, 0.0)


def propagation4_moyenne(h1: float, bas: np.ndarray, haut: np.ndarray, d: np.ndarray, longueur_onde: float,
                         points: int = 4) -> np.ndarray:
    """F⁴ moyen sur une hauteur répartie uniformément de `bas` à `haut` (milieux de `points` tranches)."""
    bas = np.asarray(bas, dtype=float)
    haut = np.asarray(haut, dtype=float)
    total = np.zeros(np.broadcast(bas, haut, d).shape)
    for k in range(points):
        total = total + propagation4(h1, bas + (haut - bas) * (k + 0.5) / points, d, longueur_onde)
    return total / points

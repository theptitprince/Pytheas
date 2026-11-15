# ETDEL © 2026 — radar : antenne et émetteur-récepteur, propagation, équation radar, seuil de détection (§ 6.3)
"""Antennes et émetteurs-récepteurs du radar (J20), fonctions pures.

Deux émetteurs-récepteurs par navire (SOLAS V/19.2.7.1) : TX A et TX B, lus dans `[[radars]]` de navire.toml quand la
fiche en a une (bande, position, hauteur, antenne connue de `ANTENNES`), sinon bande X puis bande S aux positions
ESTIME d'après `[postes_de_vue]` et `[silhouette]` (`antennes_du_navire`). Valeurs publiées de radars de passerelle :
Furuno FAR-2127 et antenne XN24AF (8 pieds) en bande X, FAR-2137S et antenne SN36AF (12 pieds) en bande S.

Diagramme horizontal : lobe principal gaussien, puis lobes secondaires selon le masque moyen de l'UIT-R M.1851-2,
plafonnés par les maxima de la fiche de l'antenne (`diagramme_aller_retour`).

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
from dataclasses import dataclass, field, replace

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

# --- Bande S : Furuno FAR-2137S et antenne SN36AF (12 pieds), même fiche « Specifications » que la bande X.
FREQUENCE_S = 3050e6                 # Hz, bande S : 3 050 MHz ± 30 MHz
PUISSANCE_CRETE_S = 30e3             # W, FAR-2137S
OUVERTURE_H_S = math.radians(1.8)    # SN36AF
OUVERTURE_V_S = math.radians(25.0)   # SN36AF
LOBES_PROCHES_DB_S = -24.0           # SN36AF, à moins de 10° de l'axe
LOBES_LOINTAINS_DB_S = -30.0         # SN36AF, au-delà de 10°
# FAR-2137S : 21 tr/min sur un réseau de 50 Hz, 26 sur 60 Hz (même fiche, ligne FAR-2837SW ; le chiffre à 60 Hz manque
# à la ligne FAR-2137S de la copie lue). ESTIME : réseau de bord à 60 Hz, le plus courant sur les navires de commerce.
ROTATION_TR_MIN_S = 26
# Impulsions, fréquences de répétition et bandes passantes : tableau commun de la fiche FAR-2117/2127/2137S
# (`IMPULSIONS`). Affaiblissements CALÉS sur la colonne bande S du tableau 2 de MSC.192(79) comme en bande X (même
# méthode, antenne à 15 m, impulsion longue, σ des notes 1 à 4 en bande S) : la valeur qui met les quatre cibles
# ponctuelles du corps du tableau au plus près (±8 % ; le tableau lui-même donne 3,7 et 3,0 NM à deux cibles de 0,5 m²
# à 4 et 3,5 m) ; la marque de chenal de la note 3 (0,1 m², 1 m, 1 NM) sort plus loin (rapport de la tâche
# radar_bandes, question ouverte).
AFFAIBLISSEMENTS_DB_S = 21.0

# Lobes secondaires : masque moyen de l'UIT-R M.1851-2 (12/2023), tableau 6, ouverture rectangulaire à distribution
# COS² sans piédestal (tableau 4 : premier lobe à −32 dB ; la distribution la moins effilée du tableau 4 qui tient le
# maximum de la fiche, −28 dB en X, −24 dB en S ; COS, à −23 dB, ne le tient pas) : masque de crête
# −26,882·ln(1,962·θ/θ3) dB au-delà du point de rupture, moyenne = crête − 4,6 dB (« approximates the integral value
# of the theoretical pattern », l'énergie renvoyée par une cible), plancher −60 dB (lobes lointains et arrière) ;
# θ3 : ouverture à −3 dB. Plafonné par les maxima de la fiche (−28/−32 dB en X, −24/−30 dB en S).
MASQUE_COS2 = (26.882, 1.962, -4.6, -60.0)    # (a, b, crête → moyenne, plancher), dB

# --- Accord du récepteur (BridgeMaster E, UG 3.16 : TUNE, AFC/MAN). Réponse de la chaîne FI au désaccord Δf entre
# l'oscillateur local et le magnétron, ESTIME par la méthode suivante : filtre gaussien (forme vers laquelle tend une
# FI à plusieurs étages accordés) de bande passante B à −3 dB, celle de l'impulsion (`IMPULSIONS`, fiche Furuno) :
# puissance reçue × exp(−4·ln 2·(Δf/B)²), −3 dB à Δf = B/2 ; le bruit, à large bande, ne change pas.
# Magnétron à sa fréquence nominale : aucune dérive à la chauffe chiffrée par les fiches lues (dérive nulle).
# PLAGE_ACCORD ESTIME : la commande fine (0 à 1, 0,5 au milieu) couvre la tolérance de fréquence de la fiche, ±30 MHz
# (l'accord grossier, fait à l'installation, met le magnétron au milieu de la plage, UG 3.16).
PLAGE_ACCORD = 30e6                  # Hz, de part et d'autre du milieu
# AFC : désaccord ramené à zéro linéairement en TEMPS_AFC. ESTIME (notice muette) : un tour d'antenne à 24 tr/min.
TEMPS_AFC = 2.5                      # s simulées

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

    nom: str = "XN24AF"               # antenne (clé de `ANTENNES`)
    bande: str = "X"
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


# Antennes connues (clé `antenne` de `[[radars]]`) et antenne de chaque bande à défaut.
ANTENNES = {
    "XN24AF": Antenne(),
    "SN36AF": Antenne(nom="SN36AF", bande="S", rotation_tr_min=ROTATION_TR_MIN_S, frequence=FREQUENCE_S,
                      puissance=PUISSANCE_CRETE_S, ouverture_h=OUVERTURE_H_S, ouverture_v=OUVERTURE_V_S,
                      lobes_proches_db=LOBES_PROCHES_DB_S, lobes_lointains_db=LOBES_LOINTAINS_DB_S,
                      affaiblissements_db=AFFAIBLISSEMENTS_DB_S),
}
ANTENNE_DE_LA_BANDE = {"X": "XN24AF", "S": "SN36AF"}
# Mât de l'antenne bande S sans `[[radars]]`, ESTIME : plateforme basse du même mât que l'antenne X, 3 m sous elle
# (l'antenne S, plus lourde et plus large, est d'ordinaire montée plus bas que l'antenne X ; aucune disposition
# publiée de l'E-Flexer lue). Question ouverte du rapport.
ECART_MAT_S = 3.0


def antennes_du_navire(donnees: dict) -> tuple[Antenne, ...]:
    """Émetteurs-récepteurs du navire (TX A, TX B…) depuis sa fiche lue (navire.toml) : `[[radars]]` s'il existe
    (`bande` « X » ou « S », `x`, `y`, `hauteur` en m, `antenne` facultative, sinon celle de la bande), ValueError si
    une valeur est inconnue ; sinon X puis S, ESTIME :
    - position : au droit des yeux de la timonerie (`[postes_de_vue] x`), dans l'axe ; à défaut au milieu ;
    - hauteur X : toit de la timonerie (`[silhouette] franc_bord + chateau_hauteur`) + 5 m de mât radar (ordre de
      grandeur des mâts radar au-dessus des timoneries) ; sans silhouette, `hauteur_oeil` + 6 m ; sans rien, 15 m
      (hauteur de référence de MSC.192(79)) ; hauteur S : ECART_MAT_S plus bas."""
    radars = donnees.get("radars") or []
    if radars:
        antennes = []
        for r in radars:
            bande = str(r["bande"])
            nom = str(r.get("antenne", ANTENNE_DE_LA_BANDE.get(bande, "")))
            if bande not in ANTENNE_DE_LA_BANDE or nom not in ANTENNES or ANTENNES[nom].bande != bande:
                raise ValueError(f"[[radars]] : bande {bande!r} ou antenne {nom!r} inconnue "
                                 f"(antennes : {', '.join(f'{a} ({v.bande})' for a, v in ANTENNES.items())})")
            antennes.append(replace(ANTENNES[nom], x=float(r["x"]), y=float(r.get("y", 0.0)),
                                    hauteur=float(r["hauteur"])))
        return tuple(antennes)
    vue, silhouette = donnees.get("postes_de_vue"), donnees.get("silhouette")
    x = float(vue["x"]) if vue else 0.0
    if silhouette:
        hauteur = float(silhouette["franc_bord"]) + float(silhouette["chateau_hauteur"]) + 5.0
    elif vue:
        hauteur = float(vue["hauteur_oeil"]) + 6.0
    else:
        hauteur = 15.0
    return (replace(ANTENNES["XN24AF"], x=x, hauteur=hauteur),
            replace(ANTENNES["SN36AF"], x=x, hauteur=hauteur - ECART_MAT_S))


def perte_desaccord(antenne: Antenne, impulsion: float, ecart: float) -> float:
    """Puissance reçue relative (0 à 1) pour un désaccord `ecart` (Hz) de l'oscillateur local (voir PLAGE_ACCORD)."""
    if ecart == 0.0:
        return 1.0
    return math.exp(-4.0 * math.log(2.0) * (ecart / IMPULSIONS[impulsion][1]) ** 2)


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
    lobe principal gaussien à −3 dB à ±θ_H/2 (approximation usuelle, Skolnik 2001, § 9.2), lobes secondaires au
    masque moyen COS² de l'UIT-R M.1851-2 (`MASQUE_COS2`), plafonnés par les maxima de la fiche (X : −28 dB à moins de
    10°, −32 dB au-delà)."""
    ecart = np.abs((np.asarray(ecart, dtype=float) + math.pi) % (2.0 * math.pi) - math.pi)
    principal = np.exp(-4.0 * math.log(2.0) * (ecart / antenne.ouverture_h) ** 2)
    fiche_db = np.where(ecart < ANGLE_LOBES_PROCHES, antenne.lobes_proches_db, antenne.lobes_lointains_db)
    a, b, moyenne, plancher_db = MASQUE_COS2
    with np.errstate(divide="ignore"):
        masque_db = np.maximum(-a * np.log(b * ecart / antenne.ouverture_h) + moyenne, plancher_db)
    aller = np.maximum(principal, 10.0 ** (np.minimum(masque_db, fiche_db) / 10.0))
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

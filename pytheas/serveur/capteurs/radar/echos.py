# ETDEL © 2026 — radar : calcul des échos depuis l'antenne, sur le monde (§ 6.3), fonctions pures
"""Échos d'un lot de rayons, calculés depuis l'antenne sur l'instantané du monde (jamais sur une liste de cibles).

Pour chaque rayon (gisement depuis l'avant, 1/2048 de tour) et chaque case de distance (1 024 cases jusqu'à la portée) :

1. **Terre, ouvrages, bâtiments, amers** : la grille 2,5D (`grille.py`) est lue au centre des cases le long de rayons
   élémentaires (un par gisement, plus les voisins couverts par le lobe principal) ; les coques des autres navires y
   ajoutent leur hauteur pleine (masquage). Horizon courant (bridge_command.md, a) : pente vue de l'antenne
   s = (H − r²/(2·k·R) − h_a)/r, chute de courbure au rayon effectif 4/3 R ; une case de terre plus haute que l'horizon
   des cases d'avant renvoie un écho, de la face vue au-dessus de cet horizon, puis le relève (ombre derrière). σ d'une
   face : γ·largeur·∫F⁴ dh (γ : `GAMMA_TERRE_DB`, `GAMMA_BATI_DB` ; largeur r·Δφ du rayon élémentaire ; F⁴ moyen sur la
   hauteur vue). Les rayons élémentaires sont ensuite étalés en gisement par le lobe principal aller et retour.
2. **Navires et balises** : diffuseurs ponctuels. Navire : points répartis sur l'axe de la coque (espacés d'un tiers
   d'ouverture à leur distance), σ du navire partagée, hauteur répartie de 0 au sommet ; balise : point à sa hauteur.
   Chacun est caché par l'horizon le long de son propre gisement (terre et autres coques ; une balise ne masque rien),
   puis pèse sur chaque rayon par le diagramme aller et retour complet (lobe principal et lobes secondaires).
3. Somme des puissances en 1/R⁴, étalement en distance par l'impulsion (case touchée et suivantes sur cτ/2), S/N par
   impulsion = K·Σ σ·F⁴·g²/R⁴ (`antenne.constante_radar`), bruit du récepteur (bruit gaussien complexe de puissance 1
   ajouté au signal : enveloppe de Rice), amplificateur logarithmique : dB au-dessus du bruit, quantifié sur 8 bits
   (`DB_ZERO`, `DB_PAS`). C'est la **vidéo brute** : gain, STC, FTC et rémanence sont faits par le client radar.
4. **Fouillis de mer et de pluie** (`fouillis.py`) : puissance moyenne par case (mer : cases d'eau vues de l'antenne,
   cachées derrière la terre et les coques comme le reste ; pluie : tout le champ), étalée par l'impulsion, tirée en
   loi de Rayleigh avec le bruit (mer : × texture gamma, loi K) ; atténuation par la pluie de tous les échos.

Hors de ce calcul (liste du rapport) : RACON, SART, échos indirects et multitrajets, secteurs d'ombre des
superstructures, aspect des navires (σ médiane), lobes secondaires de la terre.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from pytheas.serveur.capteurs.radar.antenne import (
    GAMMA_BATI_DB, GAMMA_TERRE_DB, NOMBRE_CASES, RAYON_EFFECTIF, RAYONS_PAR_TOUR, Antenne,
    constante_radar, diagramme_aller_retour, diagramme_vertical, propagation4_moyenne,
)
from pytheas.serveur.capteurs.radar.fouillis import (
    Meteo, attenuation_pluie, facteur_vent, longueur_impulsion, ouverture_integree, rasance, reflectivite_mer,
    reflectivite_pluie, volume_vertical,
)
from pytheas.serveur.capteurs.radar.grille import CLASSE_BATI, CLASSE_EAU, CLASSE_TERRE, Grille

# Amplificateur logarithmique : code 0 à DB_ZERO dB au-dessus du bruit, DB_PAS dB par code, 255 au plus (85,6 dB).
# ESTIME : dynamique d'environ 95 dB, du creux du bruit à la saturation des échos proches.
DB_ZERO = -10.0
DB_PAS = 0.375
PAS_ANGULAIRE = 2.0 * math.pi / RAYONS_PAR_TOUR
# Rayons élémentaires voisins pris de chaque côté pour l'étalement de la terre : lobe principal jusqu'au plancher des
# lobes proches (−28 dB aller : 1,52·θ_H ; 8,2 rayons pour 0,95°), arrondi au-dessus.
MARGE_MAX = 32


@dataclass(frozen=True)
class Coques:
    """Coques des autres navires (masquage) : centre (n, e), cap grille, demi-longueur, demi-largeur, sommet (m)."""

    n: np.ndarray
    e: np.ndarray
    cap: np.ndarray
    demi_longueur: np.ndarray
    demi_largeur: np.ndarray
    sommet: np.ndarray


@dataclass(frozen=True)
class Diffuseurs:
    """Cibles ponctuelles : position, σ (m²), hauteur répartie de `bas` à `haut` (m au-dessus de l'eau), coque
    propriétaire (indice dans `Coques`, −1 pour une balise : non masquée par elle-même)."""

    n: np.ndarray
    e: np.ndarray
    sigma: np.ndarray
    bas: np.ndarray
    haut: np.ndarray
    proprietaire: np.ndarray


def marge_lobe(antenne: Antenne) -> int:
    """Rayons voisins couverts par le lobe principal jusqu'au plancher des lobes proches."""
    rapport = math.sqrt(-antenne.lobes_proches_db / 10.0 * math.log(10.0) / (4.0 * math.log(2.0)))
    return min(MARGE_MAX, int(math.ceil(rapport * antenne.ouverture_h / PAS_ANGULAIRE)))


def distances_cases(portee: float) -> np.ndarray:
    """Distance du centre de chaque case (m)."""
    return (np.arange(NOMBRE_CASES) + 0.5) * (portee / NOMBRE_CASES)


def _hauteurs_rayons(grille: Grille | None, n_a: float, e_a: float, azimuts: np.ndarray, r: np.ndarray
                     ) -> tuple[np.ndarray, np.ndarray]:
    """Hauteur et classe de la grille au centre des cases le long de chaque azimut grille (rad)."""
    if grille is None:
        forme = (len(azimuts), len(r))
        return np.zeros(forme, np.float32), np.zeros(forme, np.uint8)
    n = n_a + np.cos(azimuts)[:, None] * r[None, :]
    e = e_a + np.sin(azimuts)[:, None] * r[None, :]
    return grille.echantillonner(n, e)


def _masquer_coques(hauteur: np.ndarray, coques: Coques, n_a: float, e_a: float, azimuts: np.ndarray, r: np.ndarray,
                    pas: float, exclue: np.ndarray | None = None) -> None:
    """Hauteur pleine des coques traversées par chaque rayon (cases dont l'intervalle de distance recoupe la coque),
    sauf la coque `exclue[k]` pour le rayon k. Méthode des dalles dans le repère de chaque coque."""
    un, ue = np.cos(azimuts), np.sin(azimuts)
    for c in range(len(coques.n)):
        ca, sa = math.cos(coques.cap[c]), math.sin(coques.cap[c])
        ox = (n_a - coques.n[c]) * ca + (e_a - coques.e[c]) * sa
        oy = -(n_a - coques.n[c]) * sa + (e_a - coques.e[c]) * ca
        dx = un * ca + ue * sa
        dy = -un * sa + ue * ca
        with np.errstate(divide="ignore", invalid="ignore"):
            tx1, tx2 = (-coques.demi_longueur[c] - ox) / dx, (coques.demi_longueur[c] - ox) / dx
            ty1, ty2 = (-coques.demi_largeur[c] - oy) / dy, (coques.demi_largeur[c] - oy) / dy
        entree = np.maximum(np.fmin(tx1, tx2), np.fmin(ty1, ty2))
        sortie = np.minimum(np.fmax(tx1, tx2), np.fmax(ty1, ty2))
        touche = (sortie >= np.maximum(entree, 0.0)) & np.isfinite(entree) & np.isfinite(sortie)
        if exclue is not None:
            touche &= exclue != c
        if not touche.any():
            continue
        k = np.nonzero(touche)[0]
        dans = (r[None, :] + pas / 2.0 >= entree[k, None]) & (r[None, :] - pas / 2.0 <= sortie[k, None])
        hauteur[k] = np.where(dans, np.maximum(hauteur[k], coques.sommet[c]), hauteur[k])


def _pentes(hauteur: np.ndarray, r: np.ndarray, h_a: float) -> tuple[np.ndarray, np.ndarray]:
    """Pente vue de l'antenne de chaque case et horizon des cases d'avant (−inf pour la première)."""
    pente = (hauteur - r * r / (2.0 * RAYON_EFFECTIF) - h_a) / r
    horizon = np.maximum.accumulate(pente, axis=1)
    avant = np.empty_like(horizon)
    avant[:, 0] = -np.inf
    avant[:, 1:] = horizon[:, :-1]
    return pente, avant


def snr_rayons(grille: Grille | None, antenne: Antenne, portee: float, impulsion: float,
               n_a: float, e_a: float, cap_grille: float, coques: Coques, diffuseurs: Diffuseurs,
               rayons: np.ndarray, meteo: Meteo | None = None, texture: np.ndarray | None = None
               ) -> tuple[np.ndarray, np.ndarray | None]:
    """S/N par impulsion des échos fixes, sans bruit ((len(rayons), NOMBRE_CASES), rapport) des rayons consécutifs
    `rayons` (numéros de gisement en 1/2048 de tour depuis l'avant, croissants, éventuellement au-delà de 2047),
    antenne en (n_a, e_a) à la hauteur de l'antenne, navire au cap grille `cap_grille` ; et rapport moyen
    fouillis/bruit (mer et pluie, même forme ; None sans fouillis), à tirer en loi de Rayleigh avec le bruit
    (`video`). `texture` : texture de la mer par case (`fouillis.forme_texture`), 1 si None. Les deux sont atténués
    par la pluie."""
    lam = antenne.longueur_onde
    h_a = antenne.hauteur
    pas = portee / NOMBRE_CASES
    r = distances_cases(portee)
    marge = marge_lobe(antenne)
    nombre = len(rayons)
    elementaires = np.arange(int(rayons[0]) - marge, int(rayons[-1]) + marge + 1)
    azimuts = cap_grille + elementaires * PAS_ANGULAIRE

    # 1. Terre : grille, coques, horizon courant, faces vues.
    hauteur, classe = _hauteurs_rayons(grille, n_a, e_a, azimuts, r)
    _masquer_coques(hauteur, coques, n_a, e_a, azimuts, r, pas)
    pente, avant = _pentes(hauteur, r, h_a)
    vue = (classe >= CLASSE_TERRE) & (pente > avant)
    k, i = np.nonzero(vue)
    terre = np.zeros((len(elementaires), NOMBRE_CASES))
    if len(k):
        haut = hauteur[k, i].astype(float)
        cache = np.where(np.isfinite(avant[k, i]), haut - (pente[k, i] - avant[k, i]) * r[i], 0.0)
        bas = np.clip(cache, 0.0, haut)
        gamma = np.where(classe[k, i] == CLASSE_BATI, 10.0 ** (GAMMA_BATI_DB / 10.0), 10.0 ** (GAMMA_TERRE_DB / 10.0))
        f4 = propagation4_moyenne(h_a, bas, haut, r[i], lam)
        site = np.arctan(((bas + haut) / 2.0 - h_a - r[i] ** 2 / (2.0 * RAYON_EFFECTIF)) / r[i])
        sigma = gamma * (haut - bas) * r[i] * PAS_ANGULAIRE * f4 * diagramme_vertical(antenne, site)
        terre[k, i] = sigma / r[i] ** 4
    poids = diagramme_aller_retour(antenne, np.arange(-marge, marge + 1) * PAS_ANGULAIRE)
    puissance = np.zeros((nombre, NOMBRE_CASES))
    for decalage, w in enumerate(poids):
        puissance += w * terre[decalage:decalage + nombre]

    # 2. Navires et balises.
    if len(diffuseurs.n):
        dn, de = diffuseurs.n - n_a, diffuseurs.e - e_a
        distance = np.hypot(dn, de)
        case = np.floor(distance / pas).astype(np.int64)
        utiles = (case < NOMBRE_CASES) & (distance > 1.0)
        if utiles.any():
            dn, de, distance, case = dn[utiles], de[utiles], distance[utiles], case[utiles]
            azimut = np.arctan2(de, dn)
            sigma, bas, haut = diffuseurs.sigma[utiles], diffuseurs.bas[utiles], diffuseurs.haut[utiles]
            proprietaire = diffuseurs.proprietaire[utiles]
            h_cible, _ = _hauteurs_rayons(grille, n_a, e_a, azimut, r)
            _masquer_coques(h_cible, coques, n_a, e_a, azimut, r, pas, exclue=proprietaire)
            _, avant_cible = _pentes(h_cible, r, h_a)
            horizon = avant_cible[np.arange(len(case)), case]
            ligne = np.where(np.isfinite(horizon), h_a + horizon * distance + distance ** 2 / (2.0 * RAYON_EFFECTIF),
                             -np.inf)
            bas_vu = np.maximum(bas, ligne)
            etendue = haut - bas
            vu = np.where(etendue > 0.0, np.clip((haut - bas_vu) / np.where(etendue > 0.0, etendue, 1.0), 0.0, 1.0),
                          (haut >= ligne).astype(float))
            bas_vu = np.minimum(bas_vu, haut)
            f4 = propagation4_moyenne(h_a, bas_vu, haut, distance, lam)
            site = np.arctan(((bas_vu + haut) / 2.0 - h_a - distance ** 2 / (2.0 * RAYON_EFFECTIF)) / distance)
            p = sigma * vu * f4 * diagramme_vertical(antenne, site) / distance ** 4
            gisements = cap_grille + rayons.astype(float) * PAS_ANGULAIRE
            contributions = diagramme_aller_retour(antenne, azimut[None, :] - gisements[:, None]) * p[None, :]
            lignes = np.repeat(np.arange(nombre), len(case))
            np.add.at(puissance, (lignes, np.tile(case, nombre)), contributions.ravel())

    # 3. Fouillis de mer et de pluie (`fouillis.py`), puissance par case avant l'étalement par l'impulsion.
    diffus = None
    if meteo is not None and not meteo.nulle:
        diffus = np.zeros((nombre, NOMBRE_CASES))
        ouverture = ouverture_integree(antenne)
        if meteo.etat_mer > 0.0:
            centre = slice(marge, marge + nombre)
            mer = (classe[centre] == CLASSE_EAU) & (hauteur[centre] <= 0.0) & (pente[centre] > avant[centre])
            psi = rasance(h_a, r)
            site = np.arctan((-h_a - r * r / (2.0 * RAYON_EFFECTIF)) / r)
            par_case = (reflectivite_mer(psi, antenne.frequence, meteo.etat_mer) * ouverture * pas
                        * diagramme_vertical(antenne, site) / r ** 3)
            cos_phi = np.cos(cap_grille + rayons.astype(float) * PAS_ANGULAIRE - meteo.vent_grille)
            mer_cases = np.where(mer, par_case[None, :] * facteur_vent(cos_phi[:, None], psi[None, :], lam), 0.0)
            diffus += mer_cases if texture is None else mer_cases * texture
        if meteo.pluie > 0.0:
            diffus += (reflectivite_pluie(meteo.pluie, lam) * ouverture * pas * volume_vertical(antenne, portee)
                       / r ** 2)[None, :]

    # 4. Impulsion, atténuation par la pluie, récepteur.
    longueur = longueur_impulsion(impulsion, pas)
    k_radar = constante_radar(antenne, impulsion)
    resultats = []
    for p in (puissance, diffus):
        if p is not None:
            if longueur > 1:
                cumul = np.cumsum(p, axis=1)
                p = cumul.copy()
                p[:, longueur:] -= cumul[:, :-longueur]
            p = k_radar * p
            if meteo is not None and meteo.pluie > 0.0:
                p = p * 10.0 ** (-2.0 * attenuation_pluie(meteo.pluie, antenne.frequence) * r / 1e4)
        resultats.append(p)
    return resultats[0], resultats[1]


def video(snr: np.ndarray, bruit: np.ndarray, fouillis: np.ndarray | None = None) -> np.ndarray:
    """Vidéo brute uint8 : bruit du récepteur ajouté (`bruit` : (…, NOMBRE_CASES, 2) tirages normaux réduits),
    fouillis de puissance moyenne `fouillis` (rapport au bruit) ajouté au bruit en loi de Rayleigh, amplificateur
    logarithmique, quantification."""
    ecart = math.sqrt(0.5) if fouillis is None else math.sqrt(0.5) * np.sqrt(1.0 + fouillis)
    amplitude = np.sqrt(snr) + bruit[..., 0] * ecart
    reception = amplitude * amplitude + (bruit[..., 1] * ecart) ** 2
    db = 10.0 * np.log10(np.maximum(reception, 1e-30))
    return np.clip(np.rint((db - DB_ZERO) / DB_PAS), 0, 255).astype(np.uint8)


def niveau_db(code: np.ndarray) -> np.ndarray:
    """dB au-dessus du bruit d'un code de la vidéo brute (inverse de la quantification)."""
    return DB_ZERO + np.asarray(code, dtype=float) * DB_PAS


def calculer_rayons(grille: Grille | None, antenne: Antenne, portee: float, impulsion: float,
                    n_a: float, e_a: float, cap_grille: float, coques: Coques, diffuseurs: Diffuseurs,
                    rayons: np.ndarray, bruit: np.ndarray, meteo: Meteo | None = None,
                    texture: np.ndarray | None = None) -> np.ndarray:
    """Vidéo brute (uint8, (len(rayons), NOMBRE_CASES)) des rayons (voir `snr_rayons` et `video`)."""
    snr, fouillis = snr_rayons(grille, antenne, portee, impulsion, n_a, e_a, cap_grille, coques, diffuseurs, rayons,
                               meteo, texture)
    return video(snr, bruit, fouillis)

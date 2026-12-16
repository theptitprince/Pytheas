# ETDEL © 2026 — radar : monde vu par le radar, grille de hauteurs 2,5D de la zone (§ 6.3 ; bridge_command.md, e)
"""Grille de hauteurs 2,5D lue par le radar, fabriquée au chargement dans le processus radar.

`monde_radar(zone)` (processus du serveur, à l'installation d'un exercice) ne fait que rassembler ce que le radar lit
de la zone, en tableaux légers : terres (polygones, trous, altitude), bâtiments (polygone, base + hauteur), amers
(point, base + hauteur), ouvrages (ligne, base + hauteur, largeur), balises (points), marée, emprise, plan.
`construire_grille` (processus radar) en fait une grille régulière du plan de calcul : hauteur du sommet au-dessus de
l'eau (m, float16 : 6 cm près à 100 m) et classe (0 eau, 1 terre, 2 bâti). Une case est remplie quand son centre est
dans l'objet (règle pair-impair, comme `Terre.contient`). Hauteurs : cotes de zone.toml au-dessus du zéro
hydrographique moins la marée de la zone (§ 4.7 : hauteur au-dessus de l'eau). Zone du monde (0.28.0) : relief posé
d'abord depuis la grille des fonds (`relief`, cotes au ZH positives vers le bas : terre où −cote − marée > 0, à cette
hauteur), puis bâti et amers des cellules par-dessus (le plus haut du sol et du sommet).

Marée d'un monde (0.29.0, `environnement.maree_monde`, zone sans `maree_m`) : la grille garde les cotes signées
au-dessus du ZH (plancher FOND) et la classe de la matière ; le processus radar recalcule à chaque balayage le niveau
de l'eau à l'instant de son pas (`processus.grille_au_pas`) et `echantillonner` le retranche : case à hauteur nulle ou
négative = eau. Estran, bancs et ouvrages submersibles découvrent et couvrent avec la marée. Marée fixe : inchangé.

Pas de la grille : 5 m, agrandi pour tenir dans CASES_MAX cases (zone d'essai, 24 km : 5 m ; monde manche : 36 m).
Au-delà de 5 m, le processus radar ajoute des fenêtres fines autour du navire, 5 m sur 3 M et 20 m sur 6 M
(`processus.FENETRES`), lues là où elles couvrent, la plus fine d'abord, la grille grossière ailleurs (`Superposee`
emboîtées). La grille du monde (Monde, § 7.9.4, tuiles avec
classe radar de la banque) la remplacera.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

import numpy as np

PAS_MIN = 5.0                 # m
CASES_MAX = 24_000_000        # ≈ 72 Mo (float16 + uint8)
CLASSE_EAU, CLASSE_TERRE, CLASSE_BATI = 0, 1, 2
LIGNES_BLOC = 256             # lignes de la grille calculées ensemble (relief d'une zone du monde)
RAYON_AMER = 5.0              # m, ESTIME : emprise d'un amer ponctuel (tour, château d'eau, clocher)
FOND = -1000.0                # m au-dessus du ZH : case jamais découverte (marée d'un monde), en float16 sans perte


def monde_radar(zone, environnement=None) -> dict:
    """Ce que le radar lit de la zone (`pytheas.commun.zone.Zone`), en types simples et tableaux numpy ;
    `environnement` (fournisseur de l'exercice) : sa marée d'un monde (`maree_monde.MareeMonde`, fonction pure du
    temps, picklable) et ce qu'il faut pour l'instant d'un pas (`instant` : début + pas × dt), s'il en a une."""
    decor = zone.decor or {}
    maree_monde = getattr(environnement, "monde", None)
    return {
        "maree_monde": None if maree_monde is None else (maree_monde, float(environnement.debut_unix + environnement.decalage),
                                                         float(environnement.dt)),
        "nom": zone.nom,
        "plan": zone.plan,
        "emprise": (float(zone.n_min), float(zone.n_max), float(zone.e_min), float(zone.e_max)),
        "maree": float(zone.maree),
        "terres": [(np.asarray(t.points, float), tuple(np.asarray(a, float) for a in t.trous), float(t.altitude))
                   for t in zone.terres],
        "batiments": [(np.asarray(b["points"], float), float(b["base"]) + float(b["hauteur"]))
                      for b in decor.get("batiments", [])],
        "amers": [(float(a["n"]), float(a["e"]), float(a["base"]) + float(a["hauteur"]))
                  for a in decor.get("amers", [])],
        # sans sommet au-dessus du zéro (faces de quai d'une zone du monde, sans hauteur livrée) : le relief les porte
        "ouvrages": [(np.asarray(o.points, float), float(o.base) + float(o.hauteur), float(o.largeur))
                     for o in zone.ouvrages if float(o.base) + float(o.hauteur) > 0.0],
        "balises": [(b.nom, b.genre, float(b.n), float(b.e)) for b in zone.balises],
        # 0.28.0 : zone du monde : relief terre-mer par la grille des fonds (cotes au ZH, MNT des tuiles)
        "relief": zone.bathymetrie if zone.cote_terre is not None else None,
    }


@dataclass(frozen=True, eq=False)
class Grille:
    """Grille 2,5D : case (i, j) de centre (n0 + (i + ½)·pas, e0 + (j + ½)·pas)."""

    n0: float
    e0: float
    pas: float
    hauteur: np.ndarray           # (ni, nj) float16, m au-dessus de l'eau (marée d'un monde : cote au-dessus du ZH)
    classe: np.ndarray            # (ni, nj) uint8 (marée d'un monde : matière, l'eau se décide à l'échantillonnage)
    # Marée d'un monde : niveau de l'eau au-dessus du ZH au balayage, fonction (n, e) → m, posée par `au_niveau`.
    niveau: object = None

    def au_niveau(self, niveau) -> Grille:
        """La même grille (tableaux partagés) vue avec l'eau au niveau `niveau(n, e)` (m au-dessus du ZH)."""
        return replace(self, niveau=niveau)

    def echantillonner(self, n: np.ndarray, e: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Hauteur (float32) et classe aux points (n, e) ; eau hors de la grille."""
        i = np.floor((n - self.n0) / self.pas).astype(np.int64)
        j = np.floor((e - self.e0) / self.pas).astype(np.int64)
        ni, nj = self.hauteur.shape
        dedans = (i >= 0) & (i < ni) & (j >= 0) & (j < nj)
        i = np.where(dedans, i, 0)
        j = np.where(dedans, j, 0)
        hauteur = np.where(dedans, self.hauteur[i, j].astype(np.float32), np.float32(0.0))
        classe = np.where(dedans, self.classe[i, j], np.uint8(CLASSE_EAU))
        if self.niveau is not None:       # marée d'un monde : au-dessus de l'eau du balayage, sinon eau (hauteur 0)
            hauteur = hauteur - np.asarray(self.niveau(n, e), dtype=np.float32)
            classe = np.where(hauteur > 0.0, classe, np.uint8(CLASSE_EAU))
            hauteur = np.maximum(hauteur, np.float32(0.0))
        return hauteur, classe


@dataclass(frozen=True, eq=False)
class Superposee:
    """Fenêtre fine lue là où elle couvre (sa case d'`echantillonner`), grille grossière ailleurs ; la grossière peut
    être elle-même une `Superposee` (deux fenêtres : la plus fine qui couvre)."""

    fine: Grille
    grossiere: Grille | Superposee

    def echantillonner(self, n: np.ndarray, e: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        f = self.fine
        ni, nj = f.hauteur.shape
        i = np.floor((n - f.n0) / f.pas)
        j = np.floor((e - f.e0) / f.pas)
        dans = (i >= 0) & (i < ni) & (j >= 0) & (j < nj)
        hauteur = np.empty(n.shape, np.float32)
        classe = np.empty(n.shape, np.uint8)
        if dans.any():
            hauteur[dans], classe[dans] = f.echantillonner(n[dans], e[dans])
        if not dans.all():
            hors = ~dans
            hauteur[hors], classe[hors] = self.grossiere.echantillonner(n[hors], e[hors])
        return hauteur, classe


def _remplir_anneaux(masque: np.ndarray, anneaux: list[np.ndarray], n0: float, e0: float, pas: float) -> tuple | None:
    """Cases dont le centre est dans les anneaux (règle pair-impair sur tous les anneaux ensemble) mises à vrai.
    Croisements des côtés avec chaque ligne de centres, triés par ligne, réunis deux à deux (un nombre pair par ligne
    pour des anneaux fermés), puis remplissage par différences cumulées sur la boîte englobante, rendue
    (i0, i1, j0, j1), ou None si rien n'est touché."""
    ni, nj = masque.shape
    n1 = np.concatenate([a[:, 0] for a in anneaux])
    e1 = np.concatenate([a[:, 1] for a in anneaux])
    n2 = np.concatenate([np.roll(a[:, 0], -1) for a in anneaux])
    e2 = np.concatenate([np.roll(a[:, 1], -1) for a in anneaux])
    bas, haut = np.minimum(n1, n2), np.maximum(n1, n2)
    # Lignes i dont le centre c = n0 + (i + ½)·pas vérifie bas ≤ c < haut (demi-ouvert : sommets comptés une fois).
    i_debut = np.ceil((bas - n0) / pas - 0.5).astype(np.int64)
    i_fin = np.ceil((haut - n0) / pas - 0.5).astype(np.int64)          # exclu
    i_debut = np.clip(i_debut, 0, ni)
    i_fin = np.clip(i_fin, 0, ni)
    nombre = np.maximum(i_fin - i_debut, 0)
    if nombre.sum() == 0:
        return None
    cote = np.repeat(np.arange(len(n1)), nombre)
    rang = np.arange(nombre.sum()) - np.repeat(np.cumsum(nombre) - nombre, nombre)
    ligne = i_debut[cote] + rang
    c = n0 + (ligne + 0.5) * pas
    t = (c - n1[cote]) / (n2[cote] - n1[cote])
    x = e1[cote] + t * (e2[cote] - e1[cote])
    ordre = np.lexsort((x, ligne))
    ligne, x = ligne[ordre], x[ordre]
    l_a, x_a, x_b = ligne[0::2], x[0::2], x[1::2]
    j_a = np.clip(np.ceil((x_a - e0) / pas - 0.5).astype(np.int64), 0, nj)
    j_b = np.clip(np.ceil((x_b - e0) / pas - 0.5).astype(np.int64), 0, nj)
    i_min, i_max = int(l_a.min()), int(l_a.max()) + 1
    j_min, j_max = int(j_a.min()), int(j_b.max())          # colonnes remplies : [j_a, j_b[
    difference = np.zeros((i_max - i_min, j_max - j_min + 1), dtype=np.int32)
    np.add.at(difference, (l_a - i_min, j_a - j_min), 1)
    np.add.at(difference, (l_a - i_min, j_b - j_min), -1)
    masque[i_min:i_max, j_min:j_max] |= np.cumsum(difference, axis=1)[:, :j_max - j_min] > 0
    return i_min, i_max, j_min, j_max


def construire_grille(monde: dict, pas: float | None = None) -> Grille:
    """Grille 2,5D de la zone décrite par `monde_radar`, sur son emprise ; `pas` imposé (fenêtre fine) ou, None, le
    plus fin qui tienne dans CASES_MAX cases."""
    n_min, n_max, e_min, e_max = monde["emprise"]
    surface = (n_max - n_min) * (e_max - e_min)
    pas = pas or max(PAS_MIN, math.sqrt(surface / CASES_MAX))
    ni = max(1, int(math.ceil((n_max - n_min) / pas)))
    nj = max(1, int(math.ceil((e_max - e_min) / pas)))
    # Marée d'un monde : cotes signées au-dessus du ZH (plancher FOND : jamais découvert), l'eau retranchée au balayage.
    plancher = FOND if monde.get("maree_monde") is not None else 0.0
    maree = 0.0 if monde.get("maree_monde") is not None else monde["maree"]
    hauteur = np.full((ni, nj), plancher, dtype=np.float32)
    classe = np.zeros((ni, nj), dtype=np.uint8)
    masque = np.zeros((ni, nj), dtype=bool)
    if monde.get("relief") is not None:      # terre : −cote − marée > 0 au centre de la case, par blocs de lignes
        axe_e = e_min + (np.arange(nj) + 0.5) * pas
        for i0 in range(0, ni, LIGNES_BLOC):
            axe_n = n_min + (np.arange(i0, min(ni, i0 + LIGNES_BLOC)) + 0.5) * pas
            h = -monde["relief"].cotes(axe_n[:, None], axe_e[None, :]) - maree
            hauteur[i0:i0 + len(axe_n)] = np.maximum(h, plancher)
            classe[i0:i0 + len(axe_n)] = np.where(h > plancher, CLASSE_TERRE, CLASSE_EAU)

    def poser(fenetre: tuple | None, sommet: float, genre: int) -> None:
        if fenetre is None:
            return
        i0, i1, j0, j1 = fenetre
        m = masque[i0:i1, j0:j1]
        h = max(sommet - maree, plancher)
        np.maximum(hauteur[i0:i1, j0:j1], np.where(m, h, plancher), out=hauteur[i0:i1, j0:j1])
        np.maximum(classe[i0:i1, j0:j1], np.where(m, genre, 0).astype(np.uint8), out=classe[i0:i1, j0:j1])
        m[:] = False

    for points, trous, altitude in monde["terres"]:
        poser(_remplir_anneaux(masque, [points, *trous], n_min, e_min, pas), altitude, CLASSE_TERRE)
    for points, sommet in monde["batiments"]:
        fenetre = _remplir_anneaux(masque, [points], n_min, e_min, pas)
        if fenetre is None or not masque[fenetre[0]:fenetre[1], fenetre[2]:fenetre[3]].any():
            # bâtiment plus étroit qu'une case (aucun centre dedans) : sa hauteur va dans la case de son centroïde
            i, j = math.floor((points[:, 0].mean() - n_min) / pas), math.floor((points[:, 1].mean() - e_min) / pas)
            fenetre = (i, i + 1, j, j + 1) if 0 <= i < ni and 0 <= j < nj else None
            if fenetre is not None:
                masque[i, j] = True
        poser(fenetre, sommet, CLASSE_BATI)
    for n, e, sommet in monde["amers"]:
        poser(_disque(masque, n, e, max(RAYON_AMER, pas / 2.0), n_min, e_min, pas), sommet, CLASSE_BATI)
    for points, sommet, largeur in monde["ouvrages"]:
        poser(_ligne(masque, points, max(largeur / 2.0, pas / 2.0), n_min, e_min, pas), sommet, CLASSE_BATI)
    return Grille(n_min, e_min, pas, hauteur.astype(np.float16), classe)


def _disque(masque: np.ndarray, n: float, e: float, rayon: float, n0: float, e0: float, pas: float) -> tuple | None:
    """Cases dont le centre est à moins de `rayon` de (n, e) ; rend la fenêtre touchée (i0, i1, j0, j1) ou None."""
    ni, nj = masque.shape
    i0, i1 = max(0, math.floor((n - rayon - n0) / pas)), min(ni, math.floor((n + rayon - n0) / pas) + 1)
    j0, j1 = max(0, math.floor((e - rayon - e0) / pas)), min(nj, math.floor((e + rayon - e0) / pas) + 1)
    if i0 >= i1 or j0 >= j1:
        return None
    cn = n0 + (np.arange(i0, i1) + 0.5) * pas
    ce = e0 + (np.arange(j0, j1) + 0.5) * pas
    masque[i0:i1, j0:j1] |= (cn[:, None] - n) ** 2 + (ce[None, :] - e) ** 2 <= rayon * rayon
    return i0, i1, j0, j1


def _ligne(masque: np.ndarray, points: np.ndarray, demi_largeur: float, n0: float, e0: float, pas: float
           ) -> tuple | None:
    """Cases à moins de `demi_largeur` de la ligne brisée, par disques espacés d'un demi-pas ; fenêtre touchée."""
    fenetres = []
    for (na, ea), (nb, eb) in zip(points[:-1], points[1:]):
        longueur = math.hypot(nb - na, eb - ea)
        k = max(1, int(math.ceil(longueur / (pas / 2.0))))
        for t in np.linspace(0.0, 1.0, k + 1):
            fenetre = _disque(masque, na + t * (nb - na), ea + t * (eb - ea), demi_largeur, n0, e0, pas)
            if fenetre is not None:
                fenetres.append(fenetre)
    if not fenetres:
        return None
    f = np.array(fenetres)
    return int(f[:, 0].min()), int(f[:, 1].max()), int(f[:, 2].min()), int(f[:, 3].max())

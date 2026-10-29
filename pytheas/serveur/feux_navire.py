# ETDEL © 2026 — feux de navigation et sifflet d'un navire joué : description publiée, état des feux, son relayé
"""Feux de navigation et sifflet du navire propre (J7, 0.14.0) : aucune physique, un état publié et des événements.

Feux (`feux_navire`, `appliquer_feux`)
--------------------------------------
Un navire à propulsion mécanique de 50 m ou plus porte, selon le RIPAM (COLREG 1972, règles 21 à 30 et annexe I), des
feux que l'élève allume et éteint au tableau des feux (onglet Feux du conning) :
- feux de route : feu de mât avant et feu de mât arrière (blancs, 225°, 6 milles), feux de côté (rouge à bâbord,
  vert à tribord, 112,5°, 3 milles), feu de poupe (blanc, 135°, 3 milles) : règles 21, 22 et 23 ;
- feux de mouillage : avant et arrière (blancs, tout l'horizon, 3 milles), règle 30 a ; éclairage des ponts
  (« projecteur »), règle 30 c (navire de 100 m ou plus au mouillage) ;
- colonne de feux de signalisation sur le mât de la passerelle, de haut en bas : rouge 1, blanc 2, rouge 3, rouge 4
  (tout l'horizon, 3 milles) : non maître de sa manœuvre (règle 27 a : deux rouges, 1 et 3), capacité de manœuvre
  restreinte (règle 27 b : rouge, blanc, rouge, 1 à 3), handicapé par son tirant d'eau (règle 28 : trois rouges, 1, 3
  et 4), échoué (règle 30 d : deux rouges, 1 et 3, et les feux de mouillage) ;
- feu de manœuvre (règle 34 b : blanc, tout l'horizon, 5 milles), couplé au sifflet : son interrupteur le met en
  service, il s'allume avec chaque son (vue 3D, J8).
L'état des feux est un entier publié (`etat.navires[].feux`) : le bit i vaut 1 quand le feu i de la description
(`navires[].feux`, ordre de FEUX) est allumé. Il vit dans `EtatNavire.discrets["feux"]` (absent : 0, tous éteints) :
le monde l'y écrit au début du pas suivant l'ordre (message `feux`), le journalise avec le numéro de ce pas
(`Monde.journal_feux`), et le rejeu le redépose (rejeu au bit près, l'empreinte de l'état le compte).

Positions (m, repère navire : x avant depuis le milieu de Lpp, y tribord, z au-dessus de la flottaison), ESTIME,
méthode : règles de position de l'annexe I appliquées à la silhouette de navire.toml ([postes_de_vue], [silhouette],
J12a ; coque hors tout centrée sur Lpp, comme la vue 3D) :
- feu de mât avant au moins à B (6 à 12 m) au-dessus de la coque (annexe I 2 a i), à moins du quart de la longueur de
  l'étrave (3 a) ; navire à passerelle avant (château qui finit sur l'avant du milieu, ferries) : sur le mât de la
  timonerie, 4 m au-dessus du sommet du château ; passerelle arrière (pétrolier) : sur le mât avant, à 8 % de L_OA de
  l'étrave ; dans les deux cas assez haut pour que les feux de côté, sur les ailerons, restent sous les trois quarts de
  sa hauteur au-dessus de la coque (2 g ; 1 m de marge) ;
- feu de mât arrière au moins 4,5 m plus haut que l'avant (2 a ii), à au moins L/2 (100 m au plus) en arrière de
  lui (3 a) ; passerelle arrière : sur le mât de la timonerie, 5 m au-dessus du château ;
- feux de côté aux ailerons (±y_aileron), à la hauteur des yeux de la timonerie (sous les trois quarts de la hauteur
  du feu de mât avant au-dessus de la coque, 2 g) ;
- feu de poupe à 1 m du tableau, 1,5 m au-dessus du pont arrière ;
- feu de mouillage avant à 3 m de l'étrave, 6,5 m au-dessus de la coque (au moins 6 m, 2 k) et au moins 1 m au-dessus
  du pont avant ; arrière à 3 m du tableau, 4,5 m plus bas (2 k), au moins 1 m au-dessus du pont arrière (l'avant est
  remonté d'autant s'il le faut) ;
- ponts avant et arrière (J8, 0.15.0) : ceux des plages de manœuvre déclarées, 1,80 m sous leurs yeux (dunette et
  gaillard du pétrolier, 2,8 m au-dessus de la coque), sinon la coque (franc-bord) ; avant la 0.15.0, le feu de poupe
  et le feu de mouillage arrière du KVLCC2 tombaient sous sa dunette (question 79) ;
- colonne de signalisation sur le mât de la timonerie, 2 m en arrière des yeux : le plus bas à 4 m au-dessus du sommet
  du château (au moins 4 m au-dessus de la coque, 2 i ii), 2 m d'écart (2 i ii) ;
- feu de manœuvre 2 m au-dessus du feu de mât avant (annexe I 12) ;
- éclairage des ponts au milieu, 8 m au-dessus du pont.
Un navire sans [postes_de_vue] ni [silhouette] (maquettes, navires d'essai) n'a pas de feux décrits (`[]`) : son
tableau des feux est vide, et un ordre de feux pour lui est refusé.

Sifflet (`sifflet_navire`)
--------------------------
Annexe III du RIPAM : fréquence fondamentale et portée d'audibilité selon la longueur (L_OA, sinon Lpp) : 200 m ou
plus, 70 à 200 Hz, 2 milles ; 75 à 200 m, 130 à 350 Hz, 1,5 mille ; 20 à 75 m, 250 à 700 Hz, 1 mille ; moins de 20 m,
0,5 mille. Fréquence retenue, ESTIME : moyenne géométrique de la plage (118, 213 et 418 Hz), à revoir avec le sifflet
d'un navire réel. Le serveur relaie chaque signal (message `son`) à toutes les cabines avec la position du navire au
dernier état publié, sa fréquence et sa portée ; chaque fenêtre le joue atténué selon sa distance (poste).
"""

from __future__ import annotations

import math
from typing import Any, Mapping

MILLE = 1852.0                 # m
HAUTEUR_YEUX = 1.8             # m au-dessus du pont (OMI MSC/Circ.982), comme la vue 3D (passerelle_3d.gd)

# Feux, dans l'ordre des bits de l'état : (nom, libellé, couleur, secteur relatif (degrés, de début à fin dans le
# sens des aiguilles d'une montre ; None : tout l'horizon), portée (milles)). Règles 21 et 22 b (navire de 50 m ou
# plus), 27, 28, 30, 34 b.
FEUX = (
    ("mat_avant", "Feu de mât avant", "blanc", (-112.5, 112.5), 6.0),
    ("mat_arriere", "Feu de mât arrière", "blanc", (-112.5, 112.5), 6.0),
    ("cote_babord", "Feu de côté bâbord", "rouge", (-112.5, 0.0), 3.0),
    ("cote_tribord", "Feu de côté tribord", "vert", (0.0, 112.5), 3.0),
    ("poupe", "Feu de poupe", "blanc", (112.5, 247.5), 3.0),
    ("mouillage_avant", "Feu de mouillage avant", "blanc", None, 3.0),
    ("mouillage_arriere", "Feu de mouillage arrière", "blanc", None, 3.0),
    ("rouge_1", "Rouge 1 (haut)", "rouge", None, 3.0),
    ("blanc_2", "Blanc 2", "blanc", None, 3.0),
    ("rouge_3", "Rouge 3", "rouge", None, 3.0),
    ("rouge_4", "Rouge 4 (bas)", "rouge", None, 3.0),
    ("manoeuvre", "Feu de manœuvre (couplé au sifflet)", "blanc", None, 5.0),
    ("ponts", "Éclairage des ponts", "projecteur", None, 0.0),
)
NOMS_FEUX = tuple(feu[0] for feu in FEUX)


def feux_navire(passerelle: Mapping[str, Any] | None, B: float) -> list[dict[str, Any]]:
    """Description des feux d'un navire (`navires[].feux`), dans l'ordre de FEUX ; [] sans passerelle déclarée.
    Positions ESTIME (méthode : en-tête du module)."""
    if passerelle is None:
        return []
    L_OA, franc_bord = float(passerelle["L_OA"]), float(passerelle["franc_bord"])
    chateau_avant = float(passerelle["chateau_avant"])
    sommet = franc_bord + float(passerelle["chateau_hauteur"])
    x_oeil, y_aileron, oeil = float(passerelle["x"]), float(passerelle["y_aileron"]), float(passerelle["hauteur_oeil"])
    etrave, tableau = 0.5 * L_OA, -0.5 * L_OA
    # Annexe I 2 a i (au moins B, de 6 à 12 m, au-dessus de la coque) et 2 g (feux de côté, aux yeux de la timonerie,
    # sous les trois quarts de la hauteur du feu de mât avant au-dessus de la coque ; 1 m de marge).
    hauteur_mini = max(franc_bord + min(max(B, 6.0), 12.0), franc_bord + (oeil - franc_bord) / 0.75 + 1.0)
    if chateau_avant > 0.0:                                             # passerelle sur l'avant (ferries)
        mat_avant = (chateau_avant - 3.0, max(sommet + 4.0, hauteur_mini))
        mat_arriere = (mat_avant[0] - min(0.5 * L_OA, 100.0), mat_avant[1] + 4.5)
    else:                                                               # passerelle arrière (pétrolier)
        mat_avant = (etrave - 0.08 * L_OA, hauteur_mini)
        mat_arriere = (chateau_avant - 3.0, max(sommet + 5.0, hauteur_mini + 4.5))
    # J8 : ponts des plages de manœuvre (yeux à HAUTEUR_YEUX au-dessus du pont), sinon la coque.
    pont_avant, pont_arriere = (_pont_plage(passerelle.get("plage_avant"), franc_bord),
                                _pont_plage(passerelle.get("plage_arriere"), franc_bord))
    mouillage_avant = max(franc_bord + 6.5, pont_avant + 1.0, pont_arriere + 1.0 + 4.5)
    colonne = sommet + 4.0
    positions = {
        "mat_avant": (mat_avant[0], 0.0, mat_avant[1]),
        "mat_arriere": (mat_arriere[0], 0.0, mat_arriere[1]),
        "cote_babord": (x_oeil, -y_aileron, oeil),
        "cote_tribord": (x_oeil, y_aileron, oeil),
        "poupe": (tableau + 1.0, 0.0, pont_arriere + 1.5),
        "mouillage_avant": (etrave - 3.0, 0.0, mouillage_avant),
        "mouillage_arriere": (tableau + 3.0, 0.0, max(mouillage_avant - 4.5, pont_arriere + 1.0)),
        "rouge_1": (x_oeil - 2.0, 0.0, colonne + 6.0),
        "blanc_2": (x_oeil - 2.0, 0.0, colonne + 4.0),
        "rouge_3": (x_oeil - 2.0, 0.0, colonne + 2.0),
        "rouge_4": (x_oeil - 2.0, 0.0, colonne),
        "manoeuvre": (mat_avant[0], 0.0, mat_avant[1] + 2.0),
        "ponts": (0.0, 0.0, franc_bord + 8.0),
    }
    description = []
    for nom, libelle, couleur, secteur, portee in FEUX:
        x, y, z = positions[nom]
        debut, fin = (0.0, 0.0) if secteur is None else (math.radians(secteur[0] % 360.0),
                                                         math.radians(secteur[1] % 360.0))
        description.append({"nom": nom, "libelle": libelle, "couleur": couleur, "x": round(x, 2), "y": round(y, 2),
                            "z": round(z, 2), "debut": debut, "fin": debut if secteur is None else fin,
                            "portee": portee * MILLE})
    return description


def _pont_plage(plage: Mapping[str, Any] | None, franc_bord: float) -> float:
    """J8 : hauteur (m au-dessus de la flottaison) du pont d'une plage de manœuvre déclarée (yeux HAUTEUR_YEUX
    au-dessus), au moins le franc-bord ; le franc-bord sans plage déclarée."""
    if not isinstance(plage, Mapping):
        return franc_bord
    return max(float(plage["hauteur_oeil"]) - HAUTEUR_YEUX, franc_bord)


def appliquer_feux(masque: int, feux: Mapping[str, float], noms: tuple[str, ...]) -> int:
    """Nouvel état des feux (entier, bit i : feu noms[i]) : `masque` où chaque feu nommé dans `feux` prend sa valeur
    (≥ 0,5 : allumé). KeyError (argument : le nom) pour un feu que le navire n'a pas."""
    for nom, valeur in feux.items():
        if nom not in noms:
            raise KeyError(nom)
        bit = 1 << noms.index(nom)
        masque = (masque | bit) if valeur >= 0.5 else (masque & ~bit)
    return masque


def sifflet_navire(longueur: float) -> dict[str, float]:
    """Fréquence fondamentale (Hz) et portée d'audibilité (m) du sifflet d'un navire de longueur `longueur` (m) :
    annexe III du RIPAM, fréquence ESTIME (moyenne géométrique de la plage ; en-tête du module)."""
    if longueur >= 200.0:
        bas, haut, portee = 70.0, 200.0, 2.0
    elif longueur >= 75.0:
        bas, haut, portee = 130.0, 350.0, 1.5
    elif longueur >= 20.0:
        bas, haut, portee = 250.0, 700.0, 1.0
    else:
        bas, haut, portee = 250.0, 700.0, 0.5
    return {"frequence": float(round(math.sqrt(bas * haut))), "portee": portee * MILLE}

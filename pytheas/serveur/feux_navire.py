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
- feu de manœuvre (règle 34 b : blanc, tout l'horizon, 5 milles), couplé au sifflet : il s'allume avec chaque son,
  sans interrupteur, même après ALL OFF (vue 3D).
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
  sa hauteur au-dessus de la coque (2 g ; 1 m de marge), comptés au moins à REPERE_COTE (1,8 m) au-dessus du plancher
  de la passerelle ;
- feu de mât arrière au moins 4,5 m plus haut que l'avant (2 a ii), à au moins L/2 (100 m au plus) en arrière de
  lui (3 a) ; passerelle arrière : sur le mât de la timonerie, 5 m au-dessus du château ;
- feux de côté sortis des ailerons (0.26.0, ETDEL) : aileron ouvert, sur le pavois de son bout (y_aileron + 0,5 m,
  COTE_SUR_PLANCHER, 1,4 m, au-dessus du plancher, lui-même HAUTEUR_YEUX sous les yeux) ; aileron fermé, sur son toit
  ([postes_de_vue] z_feu_cote) ; sous les trois quarts de la hauteur du feu de mât avant au-dessus de la coque (2 g) ;
- feu de poupe à 1 m du tableau, 1,5 m au-dessus du pont arrière ;
- feu de mouillage avant à 3 m de l'étrave, 6,5 m au-dessus de la coque (au moins 6 m, 2 k) et au moins 1 m au-dessus
  du pont avant ; arrière à 3 m du tableau, 4,5 m plus bas (2 k), au moins 1 m au-dessus du pont arrière (l'avant est
  remonté d'autant s'il le faut) ;
- ponts avant et arrière (J8, 0.15.0) : ceux des plages de manœuvre déclarées, HAUTEUR_YEUX sous leurs yeux (dunette et
  gaillard du pétrolier, 2,8 m au-dessus de la coque), sinon la coque (franc-bord) ; avant la 0.15.0, le feu de poupe
  et le feu de mouillage arrière du KVLCC2 tombaient sous sa dunette (question 79) ;
- colonne de signalisation sur le mât de la timonerie, 2 m en arrière des yeux : le plus bas à 4 m au-dessus du sommet
  du château (au moins 4 m au-dessus de la coque, 2 i ii), 2 m d'écart (2 i ii) ;
- feu de manœuvre 2 m au-dessus du feu de mât avant (annexe I 12) ;
- éclairage des ponts au milieu, 8 m au-dessus du pont.
Un navire sans [postes_de_vue] ni [silhouette] (maquettes, navires d'essai) n'a pas de feux décrits (`[]`) : son
tableau des feux est vide, et un ordre de feux pour lui est refusé.

Petit navire (0.18.0, L_OA < 50 m : navire de pêche de 10 à 20 m) : feux et positions de l'annexe I pour un navire de
moins de 50 m (et de 12 à 20 m), portées de la règle 22 c ; la liste des navires de 50 m et plus est inchangée (ordre
des bits publié). Liste (FEUX_PETIT, sous-liste de FEUX dans le même ordre) : un seul feu de mât (règle 23 a ii : le
feu de mât arrière n'est pas exigé sous 50 m), feux de côté, feu de poupe, un seul feu de mouillage (règle 30 b), la
colonne rouge 1, blanc 2, rouge 3 (non maître de sa manœuvre, capacité restreinte ; rouge 4 de la règle 28 sans objet),
éclairage du pont de travail ; ni feu de manœuvre (règle 34 b : facultatif) ni feu de mouillage arrière. Positions,
ESTIME (méthode : règles de l'annexe I appliquées à la silhouette de navire.toml, mât unique sur le toit de la
timonerie, au milieu de sa longueur, x_oeil − 0,6 m ; sommet = franc_bord + chateau_hauteur, toit de la timonerie) :
- feu de mât au sommet du mât, sommet + 3,3 m : au moins 2,5 m au-dessus du plat-bord (annexe I 2 a iii, navire de 12
  à 20 m) et au-dessus de tous les autres feux (2 f) ;
- feux de côté sur des planches écartées de 0,5 m des flancs de la timonerie (y = ±(y_aileron + 0,9) : y_aileron est,
  pour un petit navire, le poste de vue contre la vitre latérale, 0,4 m en dedans du flanc), au droit du mât (3 b : pas
  en avant du feu de mât),
  sommet − 0,6 m : sous les trois quarts de la hauteur du feu de mât au-dessus de la coque (2 g) ; feux séparés
  (règle 21 b : un fanal combiné serait admis sous 20 m) ;
- feu de poupe sur le mât de feux de la traverse du portique arrière (traverse à franc_bord + 4,5 m), au plus près de
  l'arrière (règle 21 c) : à 0,7 m du tableau, franc_bord + 4,9 m ;
- feu de mouillage sur l'avant du mât, sommet + 0,7 m (« là où on le voit le mieux », règle 30 b) ;
- colonne rouge 1, blanc 2, rouge 3 sur un bras 0,5 m en arrière du mât : rouge 3 à sommet + 1,0 m (le plus bas, au
  moins 2 m au-dessus du plat-bord, 2 i ii), écart de 1 m (2 i ii, navire de moins de 20 m) ;
- éclairage du pont de travail en haut du même mât, franc_bord + 5,6 m.
Feux de pêche (règle 26, `genre_peche` : [identite] peche = "chalut" ou "filet" de navire.toml), à la fin de la liste
(FEUX_PECHE) : deux feux tout horizon superposés, vert sur blanc pour un chalutier (26 b i), rouge sur blanc pour un
autre navire de pêche, fileyeur (26 c i), 2 milles (règle 22 c) ; sur le mât, blanc à sommet + 1,5 m, vert (rouge) à
sommet + 2,5 m : écart de 1 m (2 i ii), le plus bas à au moins 2 fois cet écart au-dessus des feux de côté (2 j : 2,1 m),
sous le feu de mât. Le feu de mât « en arrière du feu vert et plus haut que lui » (26 b ii) n'est pas exigé sous 50 m :
le feu de mât unique, au sommet du même mât, sert en route et, chalutier en pêche, de feu de mât (PNJ : feux_pnj).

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

from pytheas.commun.protocole import STATUTS_TRAFIC

MILLE = 1852.0                 # m
HAUTEUR_YEUX = 1.7             # m, yeux au-dessus du plancher ou du pont, ESTIME (décision d'ETDEL du 12/11/2026), comme la vue 3D
COTE_SUR_PLANCHER = 1.4        # m, ESTIME : feu de côté d'un aileron ouvert au-dessus de son plancher (pavois de 1,1 m)
REPERE_COTE = 1.8              # m au-dessus du plancher de la passerelle, ESTIME : repère des feux de côté pour 2 g (marge)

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

# 0.18.0 : petit navire (L_OA < LONGUEUR_PETIT_NAVIRE) : feux portés (sous-liste de FEUX, même ordre) et portées de la
# règle 22 c (navire de 12 à 50 m : feu de mât 5 milles, 3 sous 20 m ; feux de côté, de poupe et tout horizon 2 milles).
LONGUEUR_PETIT_NAVIRE = 50.0     # m (règles 22 c et 23 a ii)
LONGUEUR_NAVIRE_20M = 20.0       # m (règle 22 c, annexe I 2 a iii et 2 i ii)
FEUX_PETIT = ("mat_avant", "cote_babord", "cote_tribord", "poupe", "mouillage_avant", "rouge_1", "blanc_2", "rouge_3",
              "ponts")
# Feux de pêche (règle 26), à la fin de la liste : genre ([identite] peche) → feux (nom, libellé, couleur), de haut en
# bas ; tout l'horizon, 2 milles (règle 22 c).
PECHE_CHALUT, PECHE_FILET = "chalut", "filet"
FEUX_PECHE = {
    PECHE_CHALUT: (("peche_vert", "Pêche au chalut : vert (haut)", "vert"),
                   ("peche_blanc", "Pêche : blanc (bas)", "blanc")),
    PECHE_FILET: (("peche_rouge", "Pêche, autre que chalut : rouge (haut)", "rouge"),
                  ("peche_blanc", "Pêche : blanc (bas)", "blanc")),
}
NOMS_FEUX_PECHE = ("peche_vert", "peche_rouge", "peche_blanc")


def genre_peche(donnees: Mapping[str, Any]) -> str:
    """Genre de pêche d'un navire lu ([identite] peche de navire.toml : "chalut", "filet") ; "" s'il n'en a pas ou si la
    valeur est inconnue."""
    identite = donnees.get("identite", {})
    genre = str(identite.get("peche", "")) if isinstance(identite, Mapping) else ""
    return genre if genre in FEUX_PECHE else ""


def portee_petit_navire(nom: str, L_OA: float) -> float:
    """Portée (milles) d'un feu d'un navire de 12 à 50 m (règle 22 c) ; 0 pour l'éclairage des ponts."""
    if nom == "ponts":
        return 0.0
    if nom == "mat_avant":
        return 3.0 if L_OA < LONGUEUR_NAVIRE_20M else 5.0
    return 2.0


def feux_navire(passerelle: Mapping[str, Any] | None, B: float, peche: str = "", z_feu_cote: float | None = None,
                x_feu_cote: float | None = None) -> list[dict[str, Any]]:
    """Description des feux d'un navire (`navires[].feux`), dans l'ordre de FEUX (FEUX_PETIT pour un navire de moins de
    50 m), puis les feux de pêche de `peche` (genre_peche) ; [] sans passerelle déclarée. Positions ESTIME (méthode :
    en-tête du module). `z_feu_cote` : [postes_de_vue] z_feu_cote, feux de côté sur le toit d'un aileron fermé.
    `x_feu_cote` : [postes_de_vue] x_feu_cote, feux de côté ailleurs qu'à l'abscisse des yeux (annexe I 3 b : pas en avant du
    feu de mât avant, quand la timonerie est en avant du mât)."""
    if passerelle is None:
        return []
    if float(passerelle["L_OA"]) < LONGUEUR_PETIT_NAVIRE:
        return _feux_petit_navire(passerelle, peche, x_feu_cote)
    description = _feux_grand_navire(passerelle, B, z_feu_cote, x_feu_cote)
    return description + _decrire(_positions_peche(passerelle, peche), peche, float(passerelle["L_OA"]))


def noms_feux_navire(passerelle: Mapping[str, Any] | None, B: float, peche: str = "") -> tuple[str, ...]:
    """Noms des feux d'un navire, dans l'ordre des bits de l'état (feux_navire) ; () sans passerelle déclarée."""
    return tuple(feu["nom"] for feu in feux_navire(passerelle, B, peche))


def _positions_peche(passerelle: Mapping[str, Any], peche: str) -> dict[str, tuple[float, float, float]]:
    """Feux de pêche sur le mât de la timonerie (en-tête du module) ; {} sans genre de pêche."""
    if peche not in FEUX_PECHE:
        return {}
    sommet = float(passerelle["franc_bord"]) + float(passerelle["chateau_hauteur"])
    x_mat = float(passerelle["x"]) - 0.6
    (haut, _, _), (bas, _, _) = FEUX_PECHE[peche]
    return {haut: (x_mat, 0.0, sommet + 2.5), bas: (x_mat, 0.0, sommet + 1.5)}


def _decrire(positions: Mapping[str, tuple[float, float, float]], peche: str, L_OA: float) -> list[dict[str, Any]]:
    """Description des feux de pêche (tout l'horizon, 2 milles), dans l'ordre de FEUX_PECHE."""
    description = []
    for nom, libelle, couleur in FEUX_PECHE.get(peche, ()):
        if nom in positions:
            x, y, z = positions[nom]
            description.append({"nom": nom, "libelle": libelle, "couleur": couleur, "x": round(x, 2),
                                "y": round(y, 2), "z": round(z, 2), "debut": 0.0, "fin": 0.0, "portee": 2.0 * MILLE})
    return description


def _feux_petit_navire(passerelle: Mapping[str, Any], peche: str, x_feu_cote: float | None = None) -> list[dict[str, Any]]:
    """Feux d'un navire de moins de 50 m (FEUX_PETIT, puis les feux de pêche) : positions de l'en-tête du module."""
    L_OA, franc_bord = float(passerelle["L_OA"]), float(passerelle["franc_bord"])
    sommet = franc_bord + float(passerelle["chateau_hauteur"])
    x_mat = float(passerelle["x"]) - 0.6
    x_cote = x_mat if x_feu_cote is None else float(x_feu_cote)
    y_cote = float(passerelle["y_aileron"]) + 0.9
    tableau = -0.5 * L_OA
    x_portique = tableau + 0.7
    positions = {
        "mat_avant": (x_mat, 0.0, sommet + 3.3),
        "cote_babord": (x_cote, -y_cote, sommet - 0.6),
        "cote_tribord": (x_cote, y_cote, sommet - 0.6),
        "poupe": (x_portique, 0.0, franc_bord + 4.9),
        "mouillage_avant": (x_mat + 0.5, 0.0, sommet + 0.7),
        "rouge_1": (x_mat - 0.5, 0.0, sommet + 3.0),
        "blanc_2": (x_mat - 0.5, 0.0, sommet + 2.0),
        "rouge_3": (x_mat - 0.5, 0.0, sommet + 1.0),
        "ponts": (x_portique, 0.0, franc_bord + 5.6),
    }
    secteurs = {feu[0]: feu for feu in FEUX}
    description = []
    for nom in FEUX_PETIT:
        _, libelle, couleur, secteur, _ = secteurs[nom]
        libelle = "Feu de mât" if nom == "mat_avant" else libelle           # un seul feu de mât
        x, y, z = positions[nom]
        debut, fin = (0.0, 0.0) if secteur is None else (math.radians(secteur[0] % 360.0),
                                                         math.radians(secteur[1] % 360.0))
        description.append({"nom": nom, "libelle": libelle, "couleur": couleur, "x": round(x, 2), "y": round(y, 2),
                            "z": round(z, 2), "debut": debut, "fin": debut if secteur is None else fin,
                            "portee": portee_petit_navire(nom, L_OA) * MILLE})
    return description + _decrire(_positions_peche(passerelle, peche), peche, L_OA)


def _feux_grand_navire(passerelle: Mapping[str, Any], B: float, z_feu_cote: float | None = None,
                       x_feu_cote: float | None = None) -> list[dict[str, Any]]:
    """Feux d'un navire de 50 m ou plus, dans l'ordre de FEUX (en-tête du module)."""
    L_OA, franc_bord = float(passerelle["L_OA"]), float(passerelle["franc_bord"])
    chateau_avant = float(passerelle["chateau_avant"])
    sommet = franc_bord + float(passerelle["chateau_hauteur"])
    x_oeil, y_aileron, oeil = float(passerelle["x"]), float(passerelle["y_aileron"]), float(passerelle["hauteur_oeil"])
    x_cote = x_oeil if x_feu_cote is None else float(x_feu_cote)
    etrave, tableau = 0.5 * L_OA, -0.5 * L_OA
    plancher = oeil - HAUTEUR_YEUX
    y_cote, z_cote = ((y_aileron + 0.5, plancher + COTE_SUR_PLANCHER) if z_feu_cote is None
                      else (y_aileron, float(z_feu_cote)))
    # Annexe I 2 a i (au moins B, de 6 à 12 m, au-dessus de la coque) et 2 g (feux de côté, au plus haut à REPERE_COTE
    # au-dessus du plancher de la passerelle, sous les trois quarts de la hauteur du feu de mât avant au-dessus de la
    # coque ; 1 m de marge).
    hauteur_mini = max(franc_bord + min(max(B, 6.0), 12.0),
                       franc_bord + (max(plancher + REPERE_COTE, z_cote) - franc_bord) / 0.75 + 1.0)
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
        "cote_babord": (x_cote, -y_cote, z_cote),
        "cote_tribord": (x_cote, y_cote, z_cote),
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


# --- Feux, marques et statut AIS du trafic, tenus par le serveur (§ 9.3) ----------------------------------------------
# Un navire de trafic allume ses feux du coucher au lever du soleil et par visibilité réduite (règle 20 b), éteints
# sinon ; ses marques restent hissées jour et nuit (seule la vue les montre selon la lumière). Feux, marques et statut
# AIS (ITU-R M.1371-5, message 1, état de navigation) découlent de son statut (protocole.STATUTS_TRAFIC), donné à sa
# création et changé au passage d'un point de route ; figé par un contact, il prend celui de sa situation : échoué
# (échouage), non maître de sa manœuvre sans erre (abordage, défense, ouvrage). « En erre » : vitesse non nulle (un
# navire de trafic stoppé l'est exactement) ; une règle qui ne dépend que de l'erre dans l'eau est appliquée à la
# vitesse fond, le trafic n'ayant pas de dérive (§ 9.1).
# Nuit : soleil sous l'horizon, hauteur du centre sous HAUTEUR_COUCHER (coucher et lever au sens des éphémérides :
# bord supérieur à l'horizon, réfraction comprise ; Meeus 1998, ch. 15). Visibilité réduite : sous VISIBILITE_REDUITE.
HAUTEUR_COUCHER = math.radians(-0.8333)         # rad (Meeus 1998, ch. 15 : −0°50′)
# ESTIME : visibilité réduite sous 2 milles (le RIPAM ne la chiffre pas ; seuil courant des consignes de passerelle
# pour allumer les feux et commencer les signaux de brume), à confirmer par ETDEL.
VISIBILITE_REDUITE = 2.0 * MILLE                # m
(STATUT_ROUTE, STATUT_MOUILLAGE, STATUT_NON_MAITRE, STATUT_MANOEUVRE_RESTREINTE, STATUT_TIRANT_EAU, STATUT_PECHE,
 STATUT_ECHOUE) = STATUTS_TRAFIC
_ROUTE = ("mat_avant", "mat_arriere", "cote_babord", "cote_tribord", "poupe")
_COTES_POUPE = ("cote_babord", "cote_tribord", "poupe")
# Statut → (feux, feux de plus en erre, marques de haut en bas, état de navigation AIS). Un feu que le navire n'a pas
# est ignoré (sous 50 m : un seul feu de mât, un seul feu de mouillage, pas de rouge 4).
STATUTS = {
    STATUT_ROUTE: (_ROUTE, (), "", 0),                                          # r. 23 a ; AIS 0 au moteur
    STATUT_MOUILLAGE: (("mouillage_avant", "mouillage_arriere", "ponts"), (), "B", 1),       # r. 30 a à c
    STATUT_NON_MAITRE: (("rouge_1", "rouge_3"), _COTES_POUPE, "BB", 2),                     # r. 27 a
    STATUT_MANOEUVRE_RESTREINTE: (("rouge_1", "blanc_2", "rouge_3"), _ROUTE, "BLB", 3),     # r. 27 b
    STATUT_TIRANT_EAU: (_ROUTE + ("rouge_1", "rouge_3", "rouge_4"), (), "C", 4),            # r. 28
    # r. 26 : vert sur blanc (chalut) ou rouge sur blanc ; deux cônes réunis par la pointe (un panier serait admis
    # sous 20 m, non représenté) ; chalutier : feu de mât (26 b ii, facultatif sous 50 m ; § 9.3), ajouté par feux_pnj.
    STATUT_PECHE: (NOMS_FEUX_PECHE, _COTES_POUPE, "VH", 7),
    STATUT_ECHOUE: (("rouge_1", "rouge_3", "mouillage_avant", "mouillage_arriere"), (), "BBB", 6),   # r. 30 d
}


def est_de_peche(noms: tuple[str, ...]) -> bool:
    """Vrai si les feux `noms` d'un navire comprennent des feux de pêche (navire de pêche, [identite] peche)."""
    return any(nom in NOMS_FEUX_PECHE for nom in noms)


def situation_pnj(fige: Mapping[str, Any] | None, statut: str, noms: tuple[str, ...]) -> str:
    """Statut appliqué d'un navire de trafic : celui de sa situation s'il est figé (EtatNavire.discrets["fige"]),
    sinon `statut` ("" : par défaut, pêche pour un navire de feux `noms` de pêche, en route sinon)."""
    if fige is not None:
        return STATUT_ECHOUE if fige.get("cause") == "echouage" else STATUT_NON_MAITRE
    return statut or (STATUT_PECHE if est_de_peche(noms) else STATUT_ROUTE)


def feux_pnj(noms: tuple[str, ...], situation: str, erre: bool, nuit: bool, visibilite: float) -> int:
    """État des feux (entier, bit i : feu noms[i]) d'un navire de trafic dans sa situation (`situation_pnj`), en erre
    ou non, de nuit ou par visibilité réduite ; 0 de jour par bonne visibilité."""
    if not (nuit or visibilite < VISIBILITE_REDUITE):
        return 0
    feux, en_erre, _, _ = STATUTS[situation]
    allumes = feux + (en_erre if erre else ()) + (("mat_avant",) if situation == STATUT_PECHE
                                                     and "peche_vert" in noms else ())
    masque = 0
    for nom in allumes:
        if nom in noms:
            masque |= 1 << noms.index(nom)
    return masque


def marques_pnj(situation: str) -> str:
    """Marques de jour d'un navire de trafic dans sa situation (lettres de haut en bas, "" : aucune)."""
    return STATUTS[situation][2]


def statut_ais(situation: str) -> int:
    """État de navigation du message AIS 1 d'un navire de trafic dans sa situation."""
    return STATUTS[situation][3]

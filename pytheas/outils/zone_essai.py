# ETDEL © 2026 — générateur de la zone d'essai synthétique : bibliotheque/zones/essai/zone.toml
"""Zone d'essai synthétique « essai » : géographie fictive pensée pour l'entraînement à la manœuvre d'un VLCC.

    python -m pytheas.outils.zone_essai [--sortie CHEMIN]

La géographie est décrite ici en mètres dans le plan de calcul de la zone (n vers le Nord grille, e vers l'Est,
origine au centre, § 4.7), convertie en WGS84 par `PlanCalcul.vers_wgs84` et écrite dans zone.toml (format de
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
Ces clairances sont vérifiées par les essais de la zone : couloir de la passe et rade libres de terre, balises à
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
"""

from __future__ import annotations

import argparse
import math
import sys
import tomllib
from pathlib import Path

import numpy as np
import tomli_w

from pytheas.commun.bibliotheque import FORMAT_ZONE, PROFONDEUR_BATHYMETRIE, chemin_zone
from pytheas.commun.geo import PlanCalcul

NOM_ZONE = "essai"
CENTRE_LAT = 46.0                 # degrés WGS84 : origine du plan de calcul
CENTRE_LON = -6.0
EMPRISE = {"n_min": -12000.0, "n_max": 12000.0, "e_min": -12000.0, "e_max": 12000.0}   # m
# ESTIME : masse volumique usuelle de l'eau de mer (~35 g/kg, ~15 °C), même valeur que [masse] du KVLCC2.
MASSE_VOLUMIQUE_EAU = 1025.0      # kg/m³
DECIMALES_DEGRES = 7              # 1e-7 degré ≈ 1,1 cm en latitude

TITRE = "Zone d'essai"
DESCRIPTION = ("Zone fictive au large, dans le golfe de Gascogne, pour l'entraînement à la manœuvre d'un VLCC : "
               "passe balisée de 800 m, rade, îles, plateau rocheux marqué par des cardinales, danger isolé. "
               "Aucune donnée réelle.")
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

# --- Bathymétrie (J5) : cotes au ZH en m, positives vers le bas ; ESTIME, voir l'en-tête -----------------------
FOND_LARGE = 100.0
PENTE_COTIERE = 0.03              # m/m
PAS_GRILLE_MESSAGE = 300.0        # m, grille publiée aux postes
ISOBATHES = (5.0, 10.0, 20.0, 30.0, 50.0)
# (nom, (n, e) du centre, demi-axe, demi-largeur, orientation en degrés (cap grille de l'axe), cote, talus)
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


def cote_est() -> np.ndarray:
    """Polygone de la Côte Est : rivage du Nord au Sud, puis le bord Est de l'emprise."""
    n = np.arange(EMPRISE["n_max"], EMPRISE["n_min"] - 1.0, -250.0)
    rivage = np.column_stack((n, rivage_cote_est(n)))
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
def plan_calcul() -> PlanCalcul:
    return PlanCalcul(CENTRE_LAT, CENTRE_LON)


def _degres(valeur: float) -> float:
    return round(float(valeur), DECIMALES_DEGRES)


def _point(plan: PlanCalcul, n: float, e: float) -> list[float]:
    lat, lon = plan.vers_wgs84(n, e)
    return [_degres(lat), _degres(lon)]


def donnees_bathymetrie(plan: PlanCalcul) -> dict:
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
    plan = plan_calcul()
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
    return {
        "identite": {"nom": TITRE, "format": FORMAT_ZONE, "synthetique": True, "description": DESCRIPTION},
        "centre": {"lat": _degres(CENTRE_LAT), "lon": _degres(CENTRE_LON)},
        "emprise": dict(EMPRISE),
        "eau": {"profondeur": PROFONDEUR_BATHYMETRIE, "masse_volumique": MASSE_VOLUMIQUE_EAU},
        "bathymetrie": donnees_bathymetrie(plan),
        "attributions": {"liste": list(ATTRIBUTIONS)},
        "terres": donnees_terres,
        "balises": donnees_balises,
    }


def _valeur(cle: str, valeur) -> str:
    """Ligne « cle = valeur » mise en forme par tomli-w (échappement des chaînes, booléens, listes)."""
    return tomli_w.dumps({cle: valeur})


def _degres_texte(valeur: float) -> str:
    return f"{valeur:.{DECIMALES_DEGRES}f}"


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
        "# Origine du plan de calcul de la zone (transverse de Mercator locale, § 4.7).\n"
        f"lat = {_degres_texte(donnees['centre']['lat'])}\n"
        f"lon = {_degres_texte(donnees['centre']['lon'])}\n")
    morceaux.append(
        "\n[emprise]\n"
        "# Rectangle du plan de calcul couvert par la zone (m).\n"
        + "".join(_valeur(cle, valeur) for cle, valeur in donnees["emprise"].items()))
    morceaux.append(
        "\n[eau]\n"
        "# J5 : cotes de la section [bathymetrie] (avant J5 : eau profonde partout).\n"
        + _valeur("profondeur", donnees["eau"]["profondeur"])
        + "# ESTIME : masse volumique usuelle de l'eau de mer (~35 g/kg, ~15 °C), en kg/m³.\n"
        + _valeur("masse_volumique", donnees["eau"]["masse_volumique"]))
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
        morceaux.append("\n[[terres]]\n" + _valeur("nom", terre["nom"]) + "points = [\n" + lignes + "]\n")
    for balise in donnees["balises"]:
        morceaux.append(
            "\n[[balises]]\n" + _valeur("nom", balise["nom"]) + _valeur("genre", balise["genre"])
            + f"lat = {_degres_texte(balise['lat'])}\nlon = {_degres_texte(balise['lon'])}\n")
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
                           help="fichier à écrire (défaut : bibliotheque/zones/essai/zone.toml)")
    args = analyseur.parse_args(arguments)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # console Windows (cp1252)
    chemin = ecrire_zone(args.sortie)
    terres, balises = geographie()
    print(f"Zone d'essai écrite : {chemin} ({len(terres)} terres, {len(balises)} balises)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

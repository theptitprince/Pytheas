# ETDEL © 2026 — zone de navigation : plan de calcul, emprise, terres, balises ; test « à terre » ; message zone
"""Zone de navigation chargée depuis son zone.toml (§ 7 ; format dans `pytheas.commun.bibliotheque`).

Le fichier donne les positions en WGS84 (degrés décimaux) ; la zone les projette une fois pour toutes dans son
plan de calcul (`PlanCalcul` centré sur [centre], § 4.7) : n vers le Nord grille, e vers l'Est (m). Le serveur
calcule dans ce plan ; les clients reçoivent les deux (message « zone » du protocole v0).

Terres : polygones simples, fermés implicitement, de sens quelconque. Un point est à terre s'il est dans l'un
d'eux, selon la règle pair-impair (nombre de côtés coupés par une demi-droite issue du point vers l'Est), calculée
avec numpy sur tous les côtés d'un polygone à la fois après un tri par boîte englobante. Un point exactement sur
le contour peut être compté dedans ou dehors : sans conséquence pour une alerte. Profondeur : eau profonde partout,
valeur unique, ou (J5) bathymétrie paramétrique de la section [bathymetrie] (`pytheas.commun.bathymetrie`) : cotes au
zéro hydrographique, marée nulle (hauteur d'eau = cote) ; la marée viendra avec les zones réelles.

Décor (J12a, 0.11.0) : genre et altitude des terres (relief simple de la vue 3D), feux (des balises et à terre :
caractère, couleur, phases, portée nominale, secteurs), amers, bâtiments, ouvrages (défenses, quais) et alignements,
projetés dans le plan et publiés dans le message « zone » (`decor`) pour la vue 3D et la carte. Sans effet sur la
physique : seules les terres comptent pour le test « à terre » et le talus côtier de la bathymétrie.

Ouvrages physiques (J6a) : les [[ouvrages]] (défenses, quais, ducs-d'Albe) sont aussi gardés, projetés sans arrondi,
dans `Zone.ouvrages`, avec la fiche physique facultative des défenses (energie_kJ, ecrasement_m, frottement) : ce sont
les obstacles des contacts (`pytheas.serveur.physique.contact`, `pytheas.serveur.contacts`).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from pytheas.commun.bathymetrie import Bathymetrie, Chenal, Plateau
from pytheas.commun.bibliotheque import (
    PROFONDEUR_BATHYMETRIE, PROFONDEUR_INFINIE, ErreurBibliotheque, chemin_zone, lire_zone,
)
from pytheas.commun.geo import PlanCalcul
from pytheas.commun.protocole import ALTITUDE_TERRE_DEFAUT, ZONE, ErreurProtocole, angle_0_2pi, encoder_ligne

# Positions n, e du message « zone » arrondies au centimètre : la donnée source (1e-7 degré) n'est pas plus fine,
# et le message tient dans une ligne TCP (TAILLE_MAX_LIGNE du protocole).
DECIMALES_MESSAGE = 2


@dataclass(frozen=True, eq=False)
class Terre:
    """Polygone de terre dans le plan de calcul : points (k, 2), colonnes (n, e) en m, lecture seule."""

    nom: str
    points: np.ndarray
    genre: str = ""               # J12a : « cote », « ile », « jetee »…
    altitude: float = ALTITUDE_TERRE_DEFAUT   # J12a : m au-dessus du zéro hydrographique (relief de la vue 3D)
    _boite: tuple[float, float, float, float] = field(init=False, repr=False)   # n_min, n_max, e_min, e_max
    _cotes: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        points = np.array(self.points, dtype=float)
        if points.ndim != 2 or points.shape[1] != 2 or points.shape[0] < 3:
            raise ValueError(f"terre « {self.nom} » : tableau (k ≥ 3, 2) de points (n, e) attendu")
        points.setflags(write=False)
        n1, e1 = points[:, 0], points[:, 1]
        n2, e2 = np.roll(n1, -1), np.roll(e1, -1)
        object.__setattr__(self, "points", points)
        object.__setattr__(self, "_boite", (float(n1.min()), float(n1.max()), float(e1.min()), float(e1.max())))
        object.__setattr__(self, "_cotes", (n1, e1, n2, e2))

    def contient(self, n: float, e: float) -> bool:
        """Point (n, e) dans le polygone, règle pair-impair."""
        n_min, n_max, e_min, e_max = self._boite
        if not (n_min <= n <= n_max and e_min <= e <= e_max):
            return False
        n1, e1, n2, e2 = self._cotes
        coupes = (n1 > n) != (n2 > n)            # côtés qui traversent la droite de cote n (jamais horizontaux)
        if not coupes.any():
            return False
        n1, e1, n2, e2 = n1[coupes], e1[coupes], n2[coupes], e2[coupes]
        e_croisement = e1 + (n - n1) * (e2 - e1) / (n2 - n1)
        return bool(np.count_nonzero(e < e_croisement) % 2)


@dataclass(frozen=True)
class Balise:
    """Marque de balisage AISM (région A) : genre parmi protocole.GENRES_BALISES ; position plan et WGS84."""

    nom: str
    genre: str
    n: float
    e: float
    lat: float
    lon: float


def _message_feu(feu: dict, n: float, e: float, nom: str, balise: str = "", support: str = "") -> dict:
    """Feu du message « zone » (J12a) depuis une table de feu lue par lire_zone : angles en radians, portée en m."""
    return {
        "nom": nom, "n": round(n, DECIMALES_MESSAGE), "e": round(e, DECIMALES_MESSAGE),
        "hauteur": float(feu["hauteur"]), "caractere": feu["caractere"], "couleur": feu["couleur"],
        "phases": [float(x) for x in feu["phases"]], "portee": float(feu["portee_milles"]) * 1852.0,
        "secteurs": [{"debut": math.radians(float(s["debut_deg"])), "fin": math.radians(float(s["fin_deg"])),
                      "couleur": s["couleur"]} for s in feu["secteurs"]],
        "support": support, "balise": balise,
    }


@dataclass(frozen=True, eq=False)
class Ouvrage:
    """Ouvrage du port (J6a : défense, quai, duc-d'Albe), dans le plan de calcul : points (k, 2) en (n, e), non
    arrondis ; largeur (m) ; fiche physique d'une défense (énergie nominale en J, écrasement nominal en m, frottement),
    None quand zone.toml ne la donne pas (défauts ESTIME de `pytheas.serveur.physique.contact`)."""

    nom: str
    genre: str
    points: np.ndarray
    largeur: float
    base: float = 0.0
    hauteur: float = 0.0
    energie: float | None = None
    ecrasement: float | None = None
    frottement: float | None = None


@dataclass(frozen=True, eq=False)
class Zone:
    """Zone de navigation : plan de calcul, emprise, eau, terres, balises et mentions d'attribution."""

    nom: str                      # nom de dossier dans bibliotheque/zones (« essai »)
    titre: str
    synthetique: bool
    plan: PlanCalcul
    n_min: float                  # emprise : rectangle du plan de calcul couvert par la zone (m)
    n_max: float
    e_min: float
    e_max: float
    profondeur: float | None      # m ; None : eau profonde partout, ou bathymétrie (J5)
    masse_volumique_eau: float    # kg/m³
    terres: tuple[Terre, ...] = field(repr=False)      # hors de repr : des centaines de points
    balises: tuple[Balise, ...] = field(repr=False)
    attributions: tuple[str, ...]
    bathymetrie: Bathymetrie | None = field(default=None, repr=False)   # J5 : cotes au ZH, marée nulle
    # J12a : décor du message « zone » (feux, amers, bâtiments, ouvrages, alignements), positions (n, e) ; None : aucun.
    decor: dict | None = field(default=None, repr=False)
    # J6a : ouvrages physiques (défenses, quais, ducs-d'Albe) pour les contacts (`pytheas.serveur.contacts`).
    ouvrages: tuple[Ouvrage, ...] = field(default=(), repr=False)
    # 0.16.0 : section [magnetisme] de zone.toml (déclinaison magnétique, degrés, > 0 Est ; année de référence ;
    # variation annuelle, °/an), lue par `capteurs.declinaison_zone` ; vide : déclinaison nulle.
    magnetisme: dict = field(default_factory=dict, repr=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "ouvrages", tuple(self.ouvrages))
        object.__setattr__(self, "terres", tuple(self.terres))
        object.__setattr__(self, "balises", tuple(self.balises))
        object.__setattr__(self, "attributions", tuple(self.attributions))

    def dans_emprise(self, n: float, e: float) -> bool:
        """Point (n, e) dans le rectangle de l'emprise, bords compris."""
        return self.n_min <= n <= self.n_max and self.e_min <= e <= self.e_max

    def a_terre(self, n: float, e: float) -> bool:
        """Point (n, e) dans l'un des polygones de terre."""
        return any(terre.contient(n, e) for terre in self.terres)

    @property
    def eau_profonde(self) -> bool:
        """Vrai sans profondeur ni bathymétrie : hauteurs d'eau infinies partout (comportement d'avant J5)."""
        return self.bathymetrie is None and self.profondeur is None

    def hauteurs_eau(self, n, e) -> np.ndarray:
        """Hauteur d'eau (m) aux points (n, e) : cote de la bathymétrie (marée nulle, J5 ; au moins 0), sinon la
        profondeur unique de la zone, sinon l'infini (eau profonde)."""
        n = np.asarray(n, dtype=float)
        if self.bathymetrie is not None:
            return np.maximum(self.bathymetrie.cotes(n, e), 0.0)
        return np.full(n.shape, math.inf if self.profondeur is None else self.profondeur)

    def message_zone(self) -> dict:
        """Message « zone » complet du protocole v0 (avec "type"), positions n, e arrondies au centimètre."""
        return {
            "type": ZONE,
            "nom": self.nom,
            "titre": self.titre,
            "synthetique": self.synthetique,
            "centre": {"lat": float(self.plan.lat0), "lon": float(self.plan.lon0)},
            "emprise": {"n_min": self.n_min, "n_max": self.n_max, "e_min": self.e_min, "e_max": self.e_max},
            "profondeur": self.profondeur,
            **({} if self.bathymetrie is None else {"bathymetrie": self.bathymetrie.message()}),
            "terres": [{"nom": terre.nom, "points": np.round(terre.points, DECIMALES_MESSAGE).tolist(),
                        "genre": terre.genre, "altitude": terre.altitude} for terre in self.terres],
            "balises": [{"nom": b.nom, "genre": b.genre, "n": round(b.n, DECIMALES_MESSAGE),
                         "e": round(b.e, DECIMALES_MESSAGE), "lat": b.lat, "lon": b.lon} for b in self.balises],
            "attributions": list(self.attributions),
            **({} if self.decor is None else {"decor": self.decor}),
        }


def charger_zone(nom_ou_chemin: str | Path) -> Zone:
    """Zone par son nom dans la bibliothèque ou par le chemin de son zone.toml ; ErreurBibliotheque sinon.

    Le nom de la zone est celui de son dossier. Le message « zone » est codé une fois au chargement : une zone
    trop détaillée pour une ligne du protocole est refusée ici plutôt qu'à la connexion d'un poste.
    """
    chemin = Path(nom_ou_chemin)
    if chemin.suffix != ".toml":
        chemin = chemin_zone(str(nom_ou_chemin))
    donnees = lire_zone(chemin)
    plan = PlanCalcul(float(donnees["centre"]["lat"]), float(donnees["centre"]["lon"]))

    terres = []
    for terre in donnees["terres"]:
        latitudes, longitudes = np.array(terre["points"], dtype=float).T
        n, e = plan.vers_plan(latitudes, longitudes)
        terres.append(Terre(terre["nom"], np.column_stack((n, e)), terre["genre"], float(terre["altitude"])))
    balises = []
    feux_balises = []
    for balise in donnees["balises"]:
        lat, lon = float(balise["lat"]), float(balise["lon"])
        n, e = plan.vers_plan(lat, lon)
        balises.append(Balise(balise["nom"], balise["genre"], n, e, lat, lon))
        if "feu" in balise:
            feux_balises.append(_message_feu(balise["feu"], float(n), float(e), balise["nom"], balise=balise["nom"],
                                             support="balise"))
    decor = _decor(donnees, plan, feux_balises)

    emprise, eau = donnees["emprise"], donnees["eau"]
    profondeur = (None if eau["profondeur"] in (PROFONDEUR_INFINIE, PROFONDEUR_BATHYMETRIE)
                  else float(eau["profondeur"]))
    bathymetrie = None
    if eau["profondeur"] == PROFONDEUR_BATHYMETRIE:
        bathymetrie = _bathymetrie(donnees["bathymetrie"], plan, terres, emprise)
    zone = Zone(
        nom=chemin.absolute().parent.name,     # absolu : « zone.toml » relatif a pour dossier « . », sans nom
        titre=donnees["identite"]["nom"],
        synthetique=donnees["identite"]["synthetique"],
        plan=plan,
        n_min=float(emprise["n_min"]), n_max=float(emprise["n_max"]),
        e_min=float(emprise["e_min"]), e_max=float(emprise["e_max"]),
        profondeur=profondeur,
        masse_volumique_eau=float(eau["masse_volumique"]),
        terres=tuple(terres),
        balises=tuple(balises),
        attributions=tuple(donnees["attributions"]["liste"]),
        bathymetrie=bathymetrie,
        decor=decor,
        ouvrages=tuple(_ouvrage(o, plan) for o in donnees["ouvrages"]),
        magnetisme=dict(donnees.get("magnetisme", {})),
    )
    try:
        encoder_ligne(zone.message_zone())
    except ErreurProtocole as erreur:
        raise ErreurBibliotheque(f"{chemin} : zone trop détaillée pour le message « zone » du protocole ({erreur})"
                                 ) from erreur
    return zone


def _ouvrage(ouvrage: dict, plan: PlanCalcul) -> Ouvrage:
    """Ouvrage physique (J6a) d'une table [[ouvrages]] lue par lire_zone : points projetés sans arrondi."""
    latitudes, longitudes = np.array(ouvrage["points"], dtype=float).T
    n, e = plan.vers_plan(latitudes, longitudes)
    energie = ouvrage.get("energie_kJ")
    return Ouvrage(ouvrage["nom"], ouvrage["genre"], np.column_stack((np.atleast_1d(n), np.atleast_1d(e))),
                   float(ouvrage["largeur"]), float(ouvrage["base"]), float(ouvrage["hauteur"]),
                   None if energie is None else float(energie) * 1000.0,
                   None if ouvrage.get("ecrasement_m") is None else float(ouvrage["ecrasement_m"]),
                   None if ouvrage.get("frottement") is None else float(ouvrage["frottement"]))


def _points_plan(plan: PlanCalcul, points: list) -> list[list[float]]:
    latitudes, longitudes = np.array(points, dtype=float).T
    n, e = plan.vers_plan(latitudes, longitudes)
    return np.round(np.column_stack((n, e)), DECIMALES_MESSAGE).tolist()


def _decor(donnees: dict, plan: PlanCalcul, feux_balises: list[dict]) -> dict | None:
    """Partie « decor » du message zone (J12a) ; None si la zone n'a ni feu, ni amer, ni bâtiment, ni ouvrage."""
    feux = list(feux_balises)
    positions: dict[str, tuple[float, float]] = {}
    for feu in donnees["feux"]:
        n, e = plan.vers_plan(float(feu["lat"]), float(feu["lon"]))
        positions[feu["nom"]] = (float(n), float(e))
        feux.append(_message_feu(feu, float(n), float(e), feu["nom"], support=feu["support"]))
    amers = []
    for amer in donnees["amers"]:
        n, e = plan.vers_plan(float(amer["lat"]), float(amer["lon"]))
        amers.append({"nom": amer["nom"], "genre": amer["genre"], "n": round(float(n), DECIMALES_MESSAGE),
                      "e": round(float(e), DECIMALES_MESSAGE), "base": float(amer["base"]),
                      "hauteur": float(amer["hauteur"])})
    batiments = [{"nom": b["nom"], "genre": b["genre"], "base": float(b["base"]), "hauteur": float(b["hauteur"]),
                  "points": _points_plan(plan, b["points"])} for b in donnees["batiments"]]
    ouvrages = [{"nom": o["nom"], "genre": o["genre"], "base": float(o["base"]), "hauteur": float(o["hauteur"]),
                 "largeur": float(o["largeur"]), "points": _points_plan(plan, o["points"])}
                for o in donnees["ouvrages"]]
    alignements = []
    for alignement in donnees["alignements"]:
        (n1, e1), (n2, e2) = positions[alignement["avant"]], positions[alignement["arriere"]]
        lat, lon = plan.vers_wgs84(n1, e1)
        gamma = math.radians(float(plan.convergence(lat, lon)))
        # Relèvement vrai de l'arrière depuis l'avant (= route dans l'alignement en allant vers les feux) :
        # relèvement grille + γ (ψ = ψ_g + γ, § 4.7).
        direction = angle_0_2pi(math.atan2(e2 - e1, n2 - n1) + gamma)
        alignements.append({"nom": alignement["nom"], "avant": alignement["avant"], "arriere": alignement["arriere"],
                            "direction": direction})
    if not (feux or amers or batiments or ouvrages):
        return None
    return {"feux": feux, "amers": amers, "batiments": batiments, "ouvrages": ouvrages, "alignements": alignements}


def _bathymetrie(section: dict, plan: PlanCalcul, terres: list[Terre], emprise: dict) -> Bathymetrie:
    """Bathymétrie de la section [bathymetrie] lue par lire_zone : positions WGS84 projetées dans le plan."""
    plateaux = []
    for plateau in section["plateaux"]:
        n, e = plan.vers_plan(float(plateau["lat"]), float(plateau["lon"]))
        plateaux.append(Plateau(plateau["nom"], float(n), float(e), float(plateau["demi_axe"]),
                                float(plateau["demi_largeur"]), math.radians(float(plateau["orientation_deg"])),
                                float(plateau["cote"]), float(plateau["talus"])))
    chenaux = []
    for chenal in section["chenaux"]:
        n1, e1 = plan.vers_plan(*(float(x) for x in chenal["debut"]))
        n2, e2 = plan.vers_plan(*(float(x) for x in chenal["fin"]))
        chenaux.append(Chenal(chenal["nom"], float(n1), float(e1), float(n2), float(e2), float(chenal["largeur"]),
                              float(chenal["cote"]), float(chenal["pente_talus"])))
    return Bathymetrie(
        fond=float(section["fond"]), pente_cotiere=float(section["pente_cotiere"]), plateaux=tuple(plateaux),
        chenaux=tuple(chenaux), terres=tuple(terre.points for terre in terres),
        n_min=float(emprise["n_min"]), n_max=float(emprise["n_max"]),
        e_min=float(emprise["e_min"]), e_max=float(emprise["e_max"]),
        pas_grille_message=float(section["pas_grille_message"]), isobathes=tuple(section["isobathes"]))

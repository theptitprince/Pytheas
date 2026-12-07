# ETDEL © 2026 — chaîne d'import des modèles 3D tiers : scène aplatie, géométrie (boîtes, lancer de rayons, décimation)
"""Scène 3D aplatie commune aux lecteurs glTF et Collada (`modele3d_gltf`, `modele3d_collada`) et à l'outil
`python -m pytheas.outils.importer_modele`.

Une scène lue est **aplatie** : chaque instance de maillage (nœud × primitive) devient un `Objet` dont les sommets
sont déjà dans le repère de la scène (transformations des nœuds appliquées, normales par l'inverse transposée,
triangles retournés sous une transformation miroir). Repère : celui du fichier une fois ramené à Y vers le haut
(glTF l'est par construction ; Collada est converti selon son `up_axis`). Couleurs en **linéaire** (convention de
glTF 2.0 : `baseColorFactor` et `COLOR_0` sont linéaires).

Géométrie (numpy seul, règle 11) :
- `boite` : boîte englobante ;
- `lancer_vertical` : hauteurs où une verticale coupe une soupe de triangles (repérage des feux) ;
- `decimer` : réduction de polygones par regroupement des sommets sur une grille, chaque groupe placé au point qui
  minimise la somme des carrés des distances aux plans de ses triangles (quadriques d'erreur de Garland et Heckbert
  1997, regroupement de Rossignac et Borrel 1993, combinaison « out-of-core » de Lindstrom 2000). Méthode robuste et
  rapide sur une soupe de triangles quelconque (modèles SketchUp non manifold) ; les pièces plus fines qu'une maille
  disparaissent, ce qui convient aux niveaux de détail lointains.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


@dataclass
class Materiau:
    nom: str
    couleur: tuple[float, float, float, float] = (0.8, 0.8, 0.8, 1.0)    # linéaire, alpha
    texture: int | None = None                                            # indice dans Scene3D.images
    rugosite: float = 0.8
    metal: float = 0.0
    alpha: str = "OPAQUE"                                                 # OPAQUE, MASK, BLEND (glTF 2.0)
    seuil_alpha: float = 0.5
    double_face: bool = False


@dataclass
class Image3D:
    nom: str
    octets: bytes
    type_mime: str                                                        # image/png, image/jpeg


@dataclass
class Objet:
    """Instance de maillage aplatie (repère de la scène)."""
    nom: str                       # chemin du nœud (« Navire/Coque »)
    nom_maillage: str
    positions: np.ndarray          # (n, 3) float64
    triangles: np.ndarray          # (m, 3) int64
    materiau: int                  # indice dans Scene3D.materiaux
    normales: np.ndarray | None = None     # (n, 3)
    uv: np.ndarray | None = None           # (n, 2)
    couleurs: np.ndarray | None = None     # (n, 4), linéaire


@dataclass
class Scene3D:
    objets: list[Objet] = field(default_factory=list)
    materiaux: list[Materiau] = field(default_factory=list)
    images: list[Image3D] = field(default_factory=list)
    cameras: int = 0               # caméras trouvées (écartées)
    lumieres: int = 0              # lumières trouvées (écartées)
    format: str = ""               # « glTF 2.0 », « Collada 1.4.1 »…
    unite: float = 1.0             # m par unité du fichier (Collada <unit meter>) ; déjà appliquée
    haut_fichier: str = "Y"        # axe vertical déclaré par le fichier (Y, Z, X)
    remarques: list[str] = field(default_factory=list)

    def triangles(self) -> int:
        return int(sum(len(o.triangles) for o in self.objets))


def materiau_defaut(scene: Scene3D) -> int:
    """Indice d'un matériau gris neutre (ajouté au besoin)."""
    for i, m in enumerate(scene.materiaux):
        if m.nom == "__defaut__":
            return i
    scene.materiaux.append(Materiau("__defaut__"))
    return len(scene.materiaux) - 1


# --- Transformations ------------------------------------------------------------------------------------------------

def appliquer(objet: Objet, matrice: np.ndarray) -> None:
    """Applique la matrice 4×4 `matrice` aux sommets (et normales) de `objet`, sur place ; triangles retournés si la
    transformation est un miroir (déterminant négatif)."""
    m3 = matrice[:3, :3]
    objet.positions = objet.positions @ m3.T + matrice[:3, 3]
    if objet.normales is not None:
        inv_t = np.linalg.inv(m3).T if abs(np.linalg.det(m3)) > 1e-30 else m3
        n = objet.normales @ inv_t.T
        objet.normales = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    if np.linalg.det(m3) < 0.0:
        objet.triangles = objet.triangles[:, ::-1].copy()


def matrice_echelle(kx: float, ky: float, kz: float) -> np.ndarray:
    m = np.eye(4)
    m[0, 0], m[1, 1], m[2, 2] = kx, ky, kz
    return m


def matrice_translation(t) -> np.ndarray:
    m = np.eye(4)
    m[:3, 3] = t
    return m


def matrice_lacet(angle: float) -> np.ndarray:
    """Rotation de `angle` (rad) autour de +Y (sens direct : +X vers −Z)."""
    c, s = np.cos(angle), np.sin(angle)
    m = np.eye(4)
    m[0, 0], m[0, 2], m[2, 0], m[2, 2] = c, s, -s, c
    return m


def boite(points: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    if len(points) == 0:
        return np.zeros(3), np.zeros(3)
    return points.min(axis=0), points.max(axis=0)


def boite_scene(objets: list[Objet]) -> tuple[np.ndarray, np.ndarray]:
    pts = [o.positions[np.unique(o.triangles)] for o in objets if len(o.triangles)]
    if not pts:
        return np.zeros(3), np.zeros(3)
    return boite(np.concatenate(pts))


def sommets_utiles(objets: list[Objet]) -> np.ndarray:
    """Sommets employés par au moins un triangle (tous objets)."""
    pts = [o.positions[np.unique(o.triangles)] for o in objets if len(o.triangles)]
    return np.concatenate(pts) if pts else np.zeros((0, 3))


# --- Soupe de triangles ---------------------------------------------------------------------------------------------

@dataclass
class Soupe:
    """Triangles indépendants (trois coins chacun) et leurs attributs par coin : forme commune de la décimation et de
    l'écriture. `groupe` : indice du lot de sortie (matériau) de chaque triangle."""
    positions: np.ndarray          # (m, 3, 3)
    normales: np.ndarray           # (m, 3, 3)
    uv: np.ndarray                 # (m, 3, 2)
    couleurs: np.ndarray           # (m, 3, 4)
    groupe: np.ndarray             # (m,)

    def __len__(self) -> int:
        return len(self.groupe)

    def extraire(self, masque: np.ndarray) -> "Soupe":
        return Soupe(self.positions[masque], self.normales[masque], self.uv[masque], self.couleurs[masque],
                     self.groupe[masque])


def normales_faces(p: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Normales unitaires et aires des triangles (m, 3, 3)."""
    c = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    double_aire = np.linalg.norm(c, axis=1)
    return c / np.maximum(double_aire, 1e-30)[:, None], 0.5 * double_aire


def soupe_objet(objet: Objet, groupe: int, couleur: tuple[float, float, float, float]) -> Soupe:
    """Soupe d'un objet ; couleur des coins = couleur des sommets × `couleur` (couleur du matériau cuite dans les
    sommets quand on fusionne les matériaux unis)."""
    t = objet.triangles
    p = objet.positions[t]
    if objet.normales is not None:
        n = objet.normales[t]
    else:
        nf, _ = normales_faces(p)
        n = np.repeat(nf[:, None, :], 3, axis=1)
    uv = objet.uv[t] if objet.uv is not None else np.zeros((len(t), 3, 2))
    c = objet.couleurs[t] if objet.couleurs is not None else np.ones((len(t), 3, 4))
    c = c * np.asarray(couleur, dtype=np.float64)
    return Soupe(p, n, uv, c, np.full(len(t), groupe, dtype=np.int64))


def concatener(soupes: list[Soupe]) -> Soupe:
    if not soupes:
        return Soupe(np.zeros((0, 3, 3)), np.zeros((0, 3, 3)), np.zeros((0, 3, 2)), np.zeros((0, 3, 4)),
                     np.zeros(0, dtype=np.int64))
    return Soupe(*(np.concatenate([getattr(s, nom) for s in soupes]) for nom in
                   ("positions", "normales", "uv", "couleurs", "groupe")))


def normales_accordees(s: Soupe) -> Soupe:
    """Soupe dont les normales des coins sont du côté de la face. Un Collada de SketchUp en a à l'envers sur des moitiés entières de modèle (un tiers de la surface de la Blandine
    Delmas et du Coraggio) : éclairées du mauvais côté, elles sortent sombres. Les trois coins à l'envers : retournés ; un ou deux seulement : normale de la face à ces coins."""
    nf, _ = normales_faces(s.positions)
    envers = np.einsum("ijk,ik->ij", s.normales, nf) < 0.0
    tous = envers.all(axis=1)
    n = s.normales.copy()
    n[tous] = -n[tous]
    partiels = envers & ~tous[:, None]
    n[partiels] = np.repeat(nf[:, None, :], 3, axis=1)[partiels]
    return Soupe(s.positions, n, s.uv, s.couleurs, s.groupe)


def sans_degeneres(s: Soupe, aire_min: float = 1e-10) -> Soupe:
    _, aire = normales_faces(s.positions)
    return s.extraire(aire > aire_min)


# --- Lancer de rayons vertical --------------------------------------------------------------------------------------

def lancer_vertical(p: np.ndarray, x: float, z: float) -> np.ndarray:
    """Hauteurs (Y) où la verticale (x, ·, z) coupe les triangles `p` (m, 3, 3) du repère Y haut, triées."""
    if len(p) == 0:
        return np.zeros(0)
    a, b, c = p[:, 0], p[:, 1], p[:, 2]
    # Coordonnées barycentriques dans le plan horizontal (x, z).
    v0x, v0z = b[:, 0] - a[:, 0], b[:, 2] - a[:, 2]
    v1x, v1z = c[:, 0] - a[:, 0], c[:, 2] - a[:, 2]
    v2x, v2z = x - a[:, 0], z - a[:, 2]
    den = v0x * v1z - v1x * v0z
    ok = np.abs(den) > 1e-12
    den = np.where(ok, den, 1.0)
    u = (v2x * v1z - v1x * v2z) / den
    v = (v0x * v2z - v2x * v0z) / den
    dedans = ok & (u >= 0.0) & (v >= 0.0) & (u + v <= 1.0)
    y = a[:, 1] + u * (b[:, 1] - a[:, 1]) + v * (c[:, 1] - a[:, 1])
    return np.sort(y[dedans])


def _distance_segments(point: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    ab = b - a
    t = np.clip(np.einsum("ij,ij->i", point - a, ab) / np.maximum(np.einsum("ij,ij->i", ab, ab), 1e-30), 0.0, 1.0)
    return np.linalg.norm(a + t[:, None] * ab - point, axis=1)


def distance_min(p: np.ndarray, point: np.ndarray) -> float:
    """Distance (m) du point à la plus proche des faces `p` (m, 3, 3) : au plan quand le pied de la perpendiculaire
    tombe dans le triangle, sinon au plus proche de ses trois côtés."""
    if len(p) == 0:
        return float("inf")
    point = np.asarray(point, dtype=np.float64)
    a, b, c = p[:, 0], p[:, 1], p[:, 2]
    n, _ = normales_faces(p)
    h = np.einsum("ij,ij->i", point - a, n)
    pied = point - h[:, None] * n
    # Pied dans le triangle : mêmes signes des trois produits mixtes.
    s0 = np.einsum("ij,ij->i", np.cross(b - a, pied - a), n)
    s1 = np.einsum("ij,ij->i", np.cross(c - b, pied - b), n)
    s2 = np.einsum("ij,ij->i", np.cross(a - c, pied - c), n)
    dedans = (s0 >= 0) & (s1 >= 0) & (s2 >= 0) & (np.linalg.norm(n, axis=1) > 0.5)
    d = np.minimum(np.minimum(_distance_segments(point, a, b), _distance_segments(point, b, c)),
                   _distance_segments(point, c, a))
    d = np.where(dedans, np.abs(h), d)
    return float(d.min())


# --- Décimation ------------------------------------------------------------------------------------------------------

def _regrouper(p: np.ndarray, groupe: np.ndarray, origine: np.ndarray, maille: float):
    """Groupes de sommets (grille de pas `maille`) et triangles gardés (trois groupes distincts, sans doublon)."""
    cles = np.floor((p.reshape(-1, 3) - origine) / maille).astype(np.int64)
    _, inverse = np.unique(cles, axis=0, return_inverse=True)
    inverse = inverse.reshape(-1, 3)
    distincts = (inverse[:, 0] != inverse[:, 1]) & (inverse[:, 1] != inverse[:, 2]) & (inverse[:, 0] != inverse[:, 2])
    garde = np.flatnonzero(distincts)
    if len(garde):
        tries = np.sort(inverse[garde], axis=1)
        cle_tri = np.concatenate([tries, groupe[garde, None]], axis=1)
        _, premiers = np.unique(cle_tri, axis=0, return_index=True)
        garde = garde[np.sort(premiers)]
    return inverse, garde


def decimer(s: Soupe, cible: int, lots_couleurs: set[int] | None = None) -> tuple[Soupe, float]:
    """Soupe réduite à `cible` triangles au plus (regroupement sur une grille, point de chaque groupe par les
    quadriques d'erreur) et pas de la grille retenue (m ; 0 : rien à réduire). `lots_couleurs` : lots dont la couleur
    est portée par les sommets (None : tous)."""
    if len(s) <= cible or len(s) == 0:
        return s, 0.0
    lo, hi = boite(s.positions.reshape(-1, 3))
    etendue = float(np.max(hi - lo))
    origine = lo - 1e-6 * etendue
    # Recherche du pas par dichotomie (en logarithme) : le plus fin qui tient dans la cible.
    bas, haut = etendue * 1e-5, etendue * 0.5
    meilleur = None
    for _ in range(18):
        maille = float(np.sqrt(bas * haut))
        inverse, garde = _regrouper(s.positions, s.groupe, origine, maille)
        if len(garde) <= cible:
            meilleur = (maille, inverse, garde)
            haut = maille
        else:
            bas = maille
        if haut / bas < 1.03:
            break
    if meilleur is None:
        maille = haut
        inverse, garde = _regrouper(s.positions, s.groupe, origine, maille)
        meilleur = (maille, inverse, garde)
    maille, inverse, garde = meilleur
    nombre = int(inverse.max()) + 1
    # Quadriques : chaque triangle (pondéré par son aire) ajoute n nᵀ et n d à ses trois groupes.
    nf, aire = normales_faces(s.positions)
    d = -np.einsum("ij,ij->i", nf, s.positions[:, 0])
    w = aire + 1e-12
    A = np.zeros((nombre, 3, 3))
    b = np.zeros((nombre, 3))
    somme = np.zeros((nombre, 3))
    compte = np.zeros(nombre)
    nnt = w[:, None, None] * nf[:, :, None] * nf[:, None, :]
    nd = (w * d)[:, None] * nf
    for k in range(3):
        np.add.at(A, inverse[:, k], nnt)
        np.add.at(b, inverse[:, k], nd)
        np.add.at(somme, inverse[:, k], s.positions[:, k])
        np.add.at(compte, inverse[:, k], 1.0)
    moyenne = somme / np.maximum(compte, 1.0)[:, None]
    # Régularisation vers la moyenne du groupe (plans presque parallèles : système mal conditionné).
    trace = np.trace(A, axis1=1, axis2=2)
    eps = 1e-3 * trace + 1e-12
    A_reg = A + eps[:, None, None] * np.eye(3)
    rhs = -b + eps[:, None] * moyenne
    point = np.linalg.solve(A_reg, rhs[:, :, None])[:, :, 0]
    # Le point reste dans sa maille (élargie d'une demi-maille) : pas de pointe aberrante.
    cle = np.floor((moyenne - origine) / maille)
    point = np.clip(point, origine + (cle - 0.5) * maille, origine + (cle + 1.5) * maille)
    r = s.extraire(garde)
    r.positions = point[inverse[garde]]
    # Couleur de chaque coin déplacé : celle du coin d'origine du même triangle le plus proche de sa nouvelle place
    # (un coin de carène remonté au-dessus de la flottaison prend la couleur du coin du haut ; une face unie le reste),
    # pour les lots à couleurs cuites ; les lots texturés gardent les couleurs et les UV de leurs coins.
    origine_coins = s.positions[garde]
    d2 = np.linalg.norm(r.positions[:, :, None, :] - origine_coins[:, None, :, :], axis=3)
    plus_proche = np.argmin(d2, axis=2)
    nouvelles = np.take_along_axis(s.couleurs[garde], plus_proche[:, :, None], axis=1)
    cuites = np.ones(len(r), dtype=bool) if lots_couleurs is None else np.isin(r.groupe, list(lots_couleurs))
    r.couleurs = np.where(cuites[:, None, None], nouvelles, r.couleurs)
    # Normales : celles d'origine si elles restent à moins de 60° de la nouvelle face, sinon celle de la face.
    nf2, _ = normales_faces(r.positions)
    n = r.normales / np.maximum(np.linalg.norm(r.normales, axis=2, keepdims=True), 1e-12)
    accord = np.einsum("ijk,ik->ij", n, nf2) > 0.5
    r.normales = np.where(accord[:, :, None], n, nf2[:, None, :])
    return sans_degeneres(r), maille


def souder(s: Soupe) -> tuple[np.ndarray, ...]:
    """Sommets uniques (positions, normales, uv, couleurs float32) et indices (m, 3) d'une soupe d'un seul lot."""
    sommets = np.concatenate([s.positions.reshape(-1, 3), s.normales.reshape(-1, 3), s.uv.reshape(-1, 2),
                              s.couleurs.reshape(-1, 4)], axis=1).astype(np.float32)
    uniques, inverse = np.unique(sommets, axis=0, return_inverse=True)
    return (uniques[:, 0:3], uniques[:, 3:6], uniques[:, 6:8], uniques[:, 8:12],
            inverse.reshape(-1, 3).astype(np.uint32))

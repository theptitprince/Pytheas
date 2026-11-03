# ETDEL © 2026 — chaîne d'import des modèles 3D tiers vers Phileas Vue : nettoyage, échelle, orientation, LOD, feux, passerelle
"""Import d'un modèle 3D téléchargé (3D Warehouse, Sketchfab…) pour un navire de la bibliothèque.

    python -m pytheas.outils.importer_modele <navire> [<fichier>] [options]
    python -m pytheas.outils.importer_modele --fiche <navire> [--sortie fiche.json]
    python -m pytheas.outils.importer_modele --aide

`<navire>` est le nom d'un modèle physique de `bibliotheque/navires/` (kvlcc2, ferry_eflexer, ferry_hiroshima…) ;
`<fichier>` le modèle reçu : glTF 2.0 (.glb, .gltf) ou Collada (.dae, ou dans un .kmz ou un .zip). Sans `<fichier>`,
la clé `fichier` de `modeles_tiers/<navire>/source.toml` le désigne. Sortie (dossier hors dépôt) :
`modeles_tiers/<navire>/modele_importe.glb` et `manifeste.json`, que Phileas Vue charge à l'exécution
(`phileas/navires3d/modele_tiers.gd`) ; nos modèles générés restent le secours.

Étapes (dans l'ordre) :
1. **lecture** de la scène, aplatie (transformations des nœuds appliquées) ; Collada ramené en mètres et Y vers le haut
   (`asset/unit`, `asset/up_axis`) ; caméras et lumières écartées ;
2. **nettoyage** : objets parasites retirés, par leur nom (mots entiers : eau, water, sea, ocean, socle, base, ground,
   plane, terrain, shadow…, options `--retirer` et `--garder`, `--seulement`), puis par leur forme : grand plan mince
   qui déborde le navire dans les deux sens (plan d'eau ou de sol), bloc entièrement sous le navire (socle), objet
   loin du navire ;
3. **orientation** : axe vertical du fichier (option `--haut`), axe long par analyse en composantes principales des
   triangles (ramené sur un axe s'il en est à moins de 2°), étrave reconnue à son extrémité la plus fine et à la
   carène qui s'y prolonge (bulbe, brion) quand l'arrière a sa voûte (options `--etrave`, `--lacet`) ; étrave vers −Z,
   Y vers le haut, X vers tribord (repère des modèles de Phileas, docs/00 § 4.7) ;
4. **mise à l'échelle** sur L_OA ([silhouette], sinon Lpp) et B de navire.toml : longueur hors tout du modèle sur
   L_OA ; largeur de coque au milieu (tiers inférieur du modèle) sur B, à part si l'écart dépasse 2 % (option
   `--echelle`) ; le modèle est centré sur le milieu de Lpp (L_OA centrée sur Lpp, comme feux_navire.py) ;
5. **flottaison** au tirant d'eau `d` : quille (point le plus bas de la tranche du milieu) à −d (options
   `--sans-carene` pour un modèle coupé à la flottaison, `--decalage-vertical`) ;
6. **remplacement de la passerelle** (navire à [postes_de_vue], option `--passerelle garder` pour s'en passer) : le
   volume de la timonerie et des ailerons aux cotes de Phileas (gabarits.gd, `timonerie` : plancher 1,80 m sous les
   yeux, toit 2,80 m au-dessus du plancher, façade 1,2 m devant les yeux, fond 5,0 m derrière, ailerons jusqu'aux feux
   de côté), élargi d'une marge, est vidé des triangles du modèle (centre dedans) ; Phileas y pose la sienne ;
7. **matériaux** : les matériaux unis opaques sont fusionnés en un seul, leur couleur cuite dans les couleurs des
   sommets (un appel de dessin au lieu de dizaines) ; les matériaux à texture et les transparents sont gardés, avec
   leurs images d'origine (PNG, JPEG) intégrées telles quelles au .glb : aucune image n'est recalculée (pas de
   bibliothèque d'images, règle 11 ; atlas et cuisson d'occlusion : atelier Blender, ressources_libres.md § 12.2) ;
8. **réduction de polygones et niveaux de détail** : LOD0 ramené au budget (`--triangles`, défaut 60 000), LOD1 et LOD2
   (`--lod`, défaut 10 000 et 2 000) par regroupement des sommets sur une grille et quadriques d'erreur
   (`modele3d_scene.decimer`) ; distances de passage proportionnelles à L_OA (même taille apparente) ;
9. **points des feux et des marques** : un nœud vide `feu_<nom>` par feu de `pytheas/serveur/feux_navire.py`, à la
   position publiée par le serveur ; un feu pris dans une superstructure du modèle (verticale dedans sur plus de
   1,5 m autour) est remonté 1,3 m au-dessus de son toit, comme navire_3d.gd ; la surface sous chaque feu est notée
   (poteau dessiné par Phileas si le feu ne tient à rien) ; nœud `marques` : drisse des marques de jour, 1 m sur
   tribord du feu de mât avant, assez haut pour quatre marques ;
10. **écriture** du .glb (nœuds LOD0, LOD1, LOD2, Points) et du manifeste JSON (source, transformations, nettoyage,
    passerelle, LOD, points, statistiques).

Limites : pas de découpe des triangles à la frontière de la passerelle retirée (un grand triangle qui la traverse
reste) ; pas de détection des intérieurs cachés ; la décimation fait disparaître les pièces plus fines qu'une maille
(batayoles, antennes) aux LOD lointains et déforme un peu les textures aux coutures ; fenêtres éclairées la nuit
seulement sur nos modèles générés. Python seul (numpy et bibliothèque standard, règle 11).
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
import time
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np

import pytheas
from pytheas.commun.bibliotheque import ErreurBibliotheque, lire_navire
from pytheas.commun.chemins import RACINE
from pytheas.outils import modele3d_scene as sc
from pytheas.outils.modele3d_collada import lire_collada
from pytheas.outils.modele3d_gltf import Lot, NoeudEcrit, ecrire_glb, lire_gltf
from pytheas.outils.modele3d_scene import Materiau, Objet, Scene3D, Soupe

DOSSIER_MODELES = "modeles_tiers"
FICHIER_GLB = "modele_importe.glb"
FICHIER_MANIFESTE = "manifeste.json"
FICHIER_SOURCE = "source.toml"
FORMAT_MANIFESTE = 1
FORMATS = (".glb", ".gltf", ".dae", ".kmz", ".zip")

# Mots qui désignent un objet parasite (mots entiers du nom de l'objet, de son maillage ou de son matériau, en
# minuscules, chiffres ôtés) : eau, sol, socle, plans, ciel, ombres, caméras et lumières exportées comme maillages.
MOTS_PARASITES = ("eau", "water", "sea", "ocean", "mer", "vagues", "waves", "socle", "base", "stand", "pedestal",
                  "plinth", "ground", "sol", "floor", "terrain", "grid", "grille", "plane", "plan", "shadow",
                  "ombre", "sky", "ciel", "skybox", "backdrop", "camera", "light", "lumiere", "lamp", "sun")

# Choix d'import (ESTIME, méthode à côté de chacun).
TRIANGLES_LOD0 = 60000          # ressources_libres.md § 12.2 étape 4 : 20 à 60 k triangles pour un PNJ vu de près
TRIANGLES_LOD = (10000, 2000)   # idem : 2 à 5 k pour le lointain ; LOD1 intermédiaire
DISTANCES_LOD = (6.0, 25.0)     # × L_OA : passage LOD0 → LOD1 → LOD2 (même taille apparente : à 6 L_OA, un navire
                                # occupe environ 1/6 rad ≈ 10° ; à 25 L_OA, environ 2,3°, une centaine de pixels)
MARGE_PASSERELLE = 0.5          # m autour du volume de notre timonerie et de nos ailerons (gabarits.gd)
ECART_LARGEUR = 0.02            # au-delà, largeur mise à l'échelle à part (option --echelle auto)
RELEVE_FEU = 1.3                # m au-dessus du toit d'une superstructure (navire_3d.gd, _poser_lanternes)
RAYON_SUPERSTRUCTURE = 1.5      # m : verticales d'essai autour d'un feu pour distinguer superstructure et mât
TENUE_FEU = 1.5                 # m : feu à moins de cette distance du modèle : il y tient (sinon poteau)
DECALAGE_DRISSE = 1.0           # m sur tribord du feu de mât avant (ESTIME, drisse au bout d'une vergue courte)
HAUTEUR_QUATRE_MARQUES = 4 * 0.6 + 3 * 1.5   # m : quatre marques de 0,6 m espacées de 1,5 m (RIPAM, annexe I § 6)
# Timonerie de Phileas (gabarits.gd, `timonerie`, même source que la timonerie intérieure de la vue 3D).
HAUTEUR_YEUX = 1.8
TOIT_TIMONERIE = 2.8
FACADE_TIMONERIE = 1.2 + 0.39 + 0.7     # façade 1,2 m devant les yeux, haut des vitres (15°) et visière
FOND_TIMONERIE = 5.0 + 0.3


class ErreurImport(ValueError):
    pass


@dataclass
class Options:
    retirer: tuple[str, ...] = ()
    garder: tuple[str, ...] = ()
    seulement: tuple[str, ...] = ()
    haut: str = "auto"              # auto (celui du fichier), +X, -X, +Y, -Y, +Z, -Z
    etrave: str = "auto"            # auto, +X, -X, +Z, -Z (repère du fichier, Y haut)
    lacet: float = 0.0              # degrés ajoutés après l'orientation (correction à la main)
    echelle: str = "auto"           # auto, uniforme, LB
    sans_carene: bool = False
    decalage_vertical: float = 0.0
    passerelle: str = "auto"        # auto (remplacer si [postes_de_vue]), remplacer, garder
    triangles: int = TRIANGLES_LOD0
    lod: tuple[int, ...] = TRIANGLES_LOD
    sortie: Path | None = None


@dataclass
class Rapport:
    etapes: list[str] = field(default_factory=list)
    alertes: list[str] = field(default_factory=list)

    def dire(self, texte: str) -> None:
        self.etapes.append(texte)

    def alerter(self, texte: str) -> None:
        self.alertes.append(texte)


# --- Fiche du navire ------------------------------------------------------------------------------------------------

def passerelle_navire(donnees: dict) -> dict | None:
    """Passerelle et silhouette du navire comme le serveur les publie (`NavireExercice.passerelle`)."""
    from pytheas.serveur.scenario.exercice import NavireExercice
    return NavireExercice.passerelle(SimpleNamespace(donnees=donnees))


def fiche_navire(nom: str) -> dict[str, Any]:
    """Ce que la chaîne et l'exporteur Godot savent du navire : dimensions, passerelle, feux, apparence."""
    from pytheas.serveur.feux_navire import feux_navire
    donnees = lire_navire(nom)
    dim = donnees["dimensions"]
    passerelle = passerelle_navire(donnees)
    return {"modele": nom, "titre": str(donnees["identite"].get("nom", nom)),
            "type": str(donnees["identite"].get("type", "")), "Lpp": float(dim["Lpp"]), "B": float(dim["B"]),
            "d": float(dim["d"]), "L_OA": float(passerelle["L_OA"]) if passerelle else float(dim["Lpp"]),
            "passerelle": passerelle, "feux": feux_navire(passerelle, float(dim["B"])),
            "apparence": donnees.get("apparence", {})}


def lire_source(dossier: Path) -> dict[str, Any]:
    chemin = dossier / FICHIER_SOURCE
    if not chemin.exists():
        return {}
    with open(chemin, "rb") as f:
        return tomllib.load(f)


# --- Lecture --------------------------------------------------------------------------------------------------------

def lire_modele(chemin: Path) -> Scene3D:
    suffixe = chemin.suffix.lower()
    if suffixe in (".glb", ".gltf"):
        return lire_gltf(chemin)
    if suffixe in (".dae", ".kmz", ".zip"):
        return lire_collada(chemin)
    raise ErreurImport(f"{chemin.name} : format non lu ({', '.join(FORMATS)})")


# --- Nettoyage ------------------------------------------------------------------------------------------------------

def _mots(texte: str) -> set[str]:
    texte = re.sub(r"([a-z])([A-Z])", r"\1 \2", texte)
    return {m for m in re.split(r"[^a-zàâçéèêëîïôûùüÿœ]+", texte.lower()) if m}


def _correspond(objet: Objet, scene: Scene3D, motifs: tuple[str, ...]) -> str | None:
    """Premier motif qui désigne l'objet : mot entier de son nom, de son maillage ou de son matériau, ou sous-chaîne
    pour un motif de l'utilisateur écrit avec « * »."""
    noms = (objet.nom, objet.nom_maillage, scene.materiaux[objet.materiau].nom)
    mots = set().union(*(_mots(n) for n in noms))
    for motif in motifs:
        m = motif.lower()
        if "*" in m:
            regle = re.compile(re.escape(m).replace(r"\*", ".*"))
            if any(regle.fullmatch(n.lower()) or regle.search(n.lower()) for n in noms):
                return motif
        elif m in mots:
            return motif
    return None


def nettoyer(scene: Scene3D, options: Options, rapport: Rapport) -> list[dict]:
    """Retire les objets parasites de la scène (repère Y haut) ; rend la liste des retraits {nom, raison,
    triangles}."""
    retires: list[dict] = []

    def retirer(objet: Objet, raison: str) -> None:
        retires.append({"nom": objet.nom, "raison": raison, "triangles": int(len(objet.triangles))})

    if scene.cameras or scene.lumieres:
        rapport.dire(f"nettoyage : {scene.cameras} caméra(s) et {scene.lumieres} lumière(s) écartées")
    gardes: list[Objet] = []
    for o in scene.objets:
        if len(o.triangles) == 0:
            continue
        if options.seulement and _correspond(o, scene, options.seulement) is None:
            retirer(o, "hors de --seulement")
            continue
        protege = _correspond(o, scene, options.garder) is not None
        motif = None if protege else _correspond(o, scene, tuple(options.retirer) + MOTS_PARASITES)
        if motif is not None:
            retirer(o, f"nom (« {motif} »)")
            continue
        gardes.append(o)
    # Par la forme.
    def bornes(o: Objet):
        return sc.boite(o.positions[np.unique(o.triangles)])

    infos = {id(o): bornes(o) for o in gardes}
    proteges = {id(o) for o in gardes if _correspond(o, scene, options.garder) is not None}
    # Cœur du navire : l'objet le plus riche, puis tout ce dont la boîte touche la boîte du cœur (croissance).
    if gardes:
        def plat_et_large(o: Objet) -> bool:
            lo, hi = infos[id(o)]
            e = hi - lo
            return e[1] < 0.01 * max(e[0], e[2])

        candidats = [o for o in gardes if not plat_et_large(o)] or gardes
        coeur = max(candidats, key=lambda o: len(o.triangles))
        lo, hi = (v.copy() for v in infos[id(coeur)])
        changement = True
        membres = {id(coeur)}
        while changement:
            changement = False
            for o in candidats:
                if id(o) in membres:
                    continue
                a, b = infos[id(o)]
                if np.all(a <= hi + 1e-6) and np.all(b >= lo - 1e-6):
                    membres.add(id(o))
                    lo, hi = np.minimum(lo, a), np.maximum(hi, b)
                    changement = True
        etendue = hi - lo
        longueur = float(max(etendue[0], etendue[2]))
        restants = []
        for o in gardes:
            a, b = infos[id(o)]
            e = b - a
            if id(o) in proteges:
                restants.append(o)
                continue
            # Plan d'eau ou de sol : mince, débordant la boîte du navire dans les deux directions horizontales.
            if e[1] < 0.01 * max(e[0], e[2]) and e[0] > 1.1 * etendue[0] and e[2] > 1.1 * etendue[2] and \
                    id(o) not in membres:
                retirer(o, "forme : plan mince qui déborde le navire (eau, sol)")
                continue
            # Objet loin du navire.
            centre = 0.5 * (a + b)
            if np.any(centre < lo - 0.5 * longueur) or np.any(centre > hi + 0.5 * longueur):
                retirer(o, "forme : objet loin du navire")
                continue
            restants.append(o)
        # Socle : bloc entièrement sous tout le reste, d'une épaisseur sensible, plus court que la coque (l'objet le
        # plus long, qui n'est jamais pris pour un socle).
        def long_h(o: Objet) -> float:
            a, b = infos[id(o)]
            return float(max(b[0] - a[0], b[2] - a[2]))

        if len(restants) > 1:
            plus_long = max(long_h(o) for o in restants)
            for o in list(restants):
                if id(o) in proteges or long_h(o) >= 0.9 * plus_long:
                    continue
                a, b = infos[id(o)]
                bas_autres = min(infos[id(x)][0][1] for x in restants if x is not o)
                tol = 0.005 * longueur
                if b[1] <= bas_autres + tol and (b[1] - a[1]) > 0.005 * longueur and \
                        (bas_autres - a[1]) > 0.01 * longueur:
                    retirer(o, "forme : bloc sous le navire (socle)")
                    restants.remove(o)
        gardes = restants
    scene.objets = gardes
    for r in retires:
        rapport.dire(f"nettoyage : « {r['nom']} » retiré ({r['raison']}, {r['triangles']} triangles)")
    return retires


# --- Orientation ----------------------------------------------------------------------------------------------------

_AXES = {"+X": np.array([1.0, 0, 0]), "-X": np.array([-1.0, 0, 0]), "+Y": np.array([0, 1.0, 0]),
         "-Y": np.array([0, -1.0, 0]), "+Z": np.array([0, 0, 1.0]), "-Z": np.array([0, 0, -1.0])}


def _matrice_haut(haut: str) -> np.ndarray:
    """Rotation qui amène l'axe `haut` du fichier sur +Y."""
    v = _AXES[haut]
    cible = np.array([0.0, 1.0, 0.0])
    m = np.eye(4)
    if np.allclose(v, cible):
        return m
    if np.allclose(v, -cible):
        m[:3, :3] = np.diag([1.0, -1.0, -1.0])
        return m
    axe = np.cross(v, cible)
    axe /= np.linalg.norm(axe)
    x, y, z = axe
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    m[:3, :3] = np.eye(3) + k + k @ k               # rotation de 90° (sin = 1, 1 − cos = 1)
    return m


def _transformer(scene: Scene3D, m: np.ndarray) -> None:
    for o in scene.objets:
        sc.appliquer(o, m)


def _centres_ponderes(scene: Scene3D) -> tuple[np.ndarray, np.ndarray]:
    centres, aires = [], []
    for o in scene.objets:
        p = o.positions[o.triangles]
        _, aire = sc.normales_faces(p)
        centres.append(p.mean(axis=1))
        aires.append(aire)
    return np.concatenate(centres), np.concatenate(aires)


def indices_etrave(points: np.ndarray) -> dict[str, float]:
    """Indices de l'étrave d'un modèle dont l'axe long est Z (Y haut) : score > 0 si l'étrave est du côté +Z.
    a : finesse des extrémités (demi-largeur des sommets à moins de 5 % de L de chaque bout) ; b : carène qui se
    prolonge jusqu'au bout (bulbe, brion) quand l'arrière a sa voûte (écart entre le bout et le bout des sommets du
    fond)."""
    lo, hi = sc.boite(points)
    L = float(hi[2] - lo[2])
    H = float(hi[1] - lo[1])
    xc = 0.5 * (lo[0] + hi[0])
    def demi(masque):
        return float(np.max(np.abs(points[masque, 0] - xc))) if np.any(masque) else 0.0
    w_plus = demi(points[:, 2] > hi[2] - 0.05 * L)
    w_moins = demi(points[:, 2] < lo[2] + 0.05 * L)
    fond = points[points[:, 1] < lo[1] + 0.08 * H]
    ecart_plus = float(hi[2] - fond[:, 2].max()) if len(fond) else 0.0
    ecart_moins = float(fond[:, 2].min() - lo[2]) if len(fond) else 0.0
    a = math.log(max(w_moins, 1e-6) / max(w_plus, 1e-6))
    b = 10.0 * (ecart_moins - ecart_plus) / max(L, 1e-9)
    return {"finesse": a, "carene": b, "score": a + b, "demi_largeur_plus": w_plus, "demi_largeur_moins": w_moins,
            "ecart_fond_plus": ecart_plus, "ecart_fond_moins": ecart_moins}


def orienter(scene: Scene3D, options: Options, rapport: Rapport) -> dict[str, Any]:
    """Tourne la scène : Y haut, étrave vers −Z ; rend le compte rendu de l'orientation."""
    resultat: dict[str, Any] = {"haut_fichier": scene.haut_fichier}
    total = np.eye(4)
    if options.haut != "auto":
        m = _matrice_haut(options.haut)
        _transformer(scene, m)
        total = m @ total
        resultat["haut_force"] = options.haut
    centres, aires = _centres_ponderes(scene)
    if options.etrave == "auto":
        # Axe long : composante principale (pondérée par les aires) dans le plan horizontal.
        xz = centres[:, [0, 2]]
        moy = np.average(xz, axis=0, weights=aires)
        cov = np.cov((xz - moy).T, aweights=aires)
        valeurs, vecteurs = np.linalg.eigh(cov)
        axe = vecteurs[:, int(np.argmax(valeurs))]
        angle = math.atan2(axe[0], axe[1])          # angle de l'axe long depuis +Z, vers +X
        quart = round(angle / (math.pi / 2)) * (math.pi / 2)
        if abs(angle - quart) < math.radians(2.0):
            angle = quart
        m = sc.matrice_lacet(-angle)                # axe long sur Z
        _transformer(scene, m)
        total = m @ total
        pts = sc.sommets_utiles(scene.objets)
        indices = indices_etrave(pts)
        resultat["indices_etrave"] = indices
        etrave_plus = indices["score"] > 0.0
        if abs(indices["score"]) < 0.1 or (indices["finesse"] * indices["carene"] < 0.0
                                           and min(abs(indices["finesse"]), abs(indices["carene"])) > 0.1):
            rapport.alerter("orientation : étrave mal reconnue (indices "
                            f"{indices['finesse']:+.2f} et {indices['carene']:+.2f}) : vérifier, option --etrave")
        if etrave_plus:
            m = sc.matrice_lacet(math.pi)
            _transformer(scene, m)
            total = m @ total
        lacet_auto = math.degrees(-angle) + (180.0 if etrave_plus else 0.0)
        resultat["lacet_auto"] = (lacet_auto + 180.0) % 360.0 - 180.0
        avant = total[:3, :3].T @ np.array([0.0, 0.0, -1.0])     # étrave dans le repère du fichier
        resultat["etrave_fichier"] = [round(float(v), 4) for v in avant]
        rapport.dire(f"orientation : étrave reconnue vers ({avant[0]:+.2f}, {avant[1]:+.2f}, {avant[2]:+.2f}) du "
                     f"fichier, amenée vers −Z (indices de finesse {indices['finesse']:+.2f} et de carène "
                     f"{indices['carene']:+.2f})")
    else:
        # Étrave donnée : on l'amène sur −Z.
        v = _AXES[options.etrave]
        angle = math.atan2(v[0], v[2])               # depuis +Z vers +X
        m = sc.matrice_lacet(math.pi - angle)
        _transformer(scene, m)
        total = m @ total
        resultat["etrave_forcee"] = options.etrave
        rapport.dire(f"orientation : étrave donnée ({options.etrave}) amenée vers −Z")
    if options.lacet:
        m = sc.matrice_lacet(math.radians(options.lacet))
        _transformer(scene, m)
        total = m @ total
        resultat["lacet_manuel"] = options.lacet
    resultat["matrice"] = total
    return resultat


# --- Échelle et flottaison ------------------------------------------------------------------------------------------

def mettre_a_l_echelle(scene: Scene3D, fiche: dict, options: Options, rapport: Rapport) -> dict[str, Any]:
    pts = sc.sommets_utiles(scene.objets)
    lo, hi = sc.boite(pts)
    L_modele = float(hi[2] - lo[2])
    if L_modele <= 0.0:
        raise ErreurImport("modèle vide après nettoyage")
    # Centrage : milieu de la longueur hors tout sur le milieu de Lpp, plan diamétral au milieu de la largeur.
    centre = np.array([0.5 * (lo[0] + hi[0]), 0.0, 0.5 * (lo[2] + hi[2])])
    _transformer(scene, sc.matrice_translation(-centre))
    pts = pts - centre
    H = float(hi[1] - lo[1])
    tranche = (np.abs(pts[:, 2]) < 0.15 * L_modele) & (pts[:, 1] < lo[1] + H / 3.0)
    B_modele = 2.0 * float(np.max(np.abs(pts[tranche, 0]))) if np.any(tranche) else float(hi[0] - lo[0])
    k = fiche["L_OA"] / L_modele
    kB = fiche["B"] / max(B_modele, 1e-9)
    mode = options.echelle
    if mode == "auto":
        mode = "LB" if abs(kB / k - 1.0) > ECART_LARGEUR else "uniforme"
    kx = kB if mode == "LB" else k
    _transformer(scene, sc.matrice_echelle(kx, k, k))
    unite = {0.0254: "pouces", 0.01: "centimètres", 0.001: "millimètres", 1.0: "mètres"}
    proche = min(unite, key=lambda u: abs(math.log(max(k * scene.unite, 1e-12) / u)))
    rapport.dire(f"échelle : L_OA du modèle {L_modele:.3f} unités → {fiche['L_OA']:.1f} m (× {k:.5g}) ; largeur de "
                 f"coque au milieu {B_modele * k:.2f} m pour B = {fiche['B']:.2f} m ({100 * (k / kB - 1):+.1f} %) ; "
                 f"mode {mode}" + (f" ; unités du fichier proches des {unite[proche]}"
                                   if abs(math.log(k * scene.unite / proche)) < 0.15 else ""))
    if abs(kB / k - 1.0) > 0.10:
        rapport.alerter(f"échelle : largeur du modèle éloignée de B de {100 * (k / kB - 1):+.0f} % : bon navire ?")
    return {"L_modele": L_modele, "B_modele": B_modele, "facteurs": [kx, k, k], "mode": mode,
            "centre_source": [float(v) for v in centre]}


def flotter(scene: Scene3D, fiche: dict, options: Options, rapport: Rapport) -> dict[str, Any]:
    pts = sc.sommets_utiles(scene.objets)
    lo, hi = sc.boite(pts)
    L = float(hi[2] - lo[2])
    if options.sans_carene:
        bas = float(lo[1])
        dy = -bas
        texte = f"flottaison : modèle sans carène, bas du modèle ({bas:.2f} m) à la flottaison"
    else:
        tranche = np.abs(pts[:, 2]) < 0.3 * L
        quille = float(np.min(pts[tranche, 1])) if np.any(tranche) else float(lo[1])
        dy = -fiche["d"] - quille
        texte = f"flottaison : quille au milieu à −{fiche['d']:.2f} m (tirant d'eau de navire.toml)"
    dy += options.decalage_vertical
    _transformer(scene, sc.matrice_translation([0.0, dy, 0.0]))
    pts[:, 1] += dy
    cote = (np.abs(pts[:, 2]) < 0.1 * L) & (np.abs(pts[:, 0]) > 0.45 * fiche["B"])
    haut_bord = float(np.max(pts[cote, 1])) if np.any(cote) else float("nan")
    fb = fiche["passerelle"]["franc_bord"] if fiche.get("passerelle") else float("nan")
    rapport.dire(texte + f" ; haut du flanc au milieu {haut_bord:.1f} m (franc-bord de navire.toml {fb:.1f} m ; "
                 "superstructures à fleur de bordé comprises)")
    return {"decalage": dy, "sans_carene": options.sans_carene, "haut_flanc_milieu": haut_bord}


# --- Passerelle -----------------------------------------------------------------------------------------------------

def boite_passerelle(passerelle: dict) -> dict[str, float]:
    """Volume de notre timonerie et de nos ailerons (repère navire : x avant, y tribord, z haut), élargi de
    MARGE_PASSERELLE (gabarits.gd, `timonerie` et `_ailerons_fermes`)."""
    plancher = passerelle["hauteur_oeil"] - HAUTEUR_YEUX
    x = passerelle["x"]
    m = MARGE_PASSERELLE
    return {"x0": x - FOND_TIMONERIE - m, "x1": x + FACADE_TIMONERIE + m, "y": passerelle["y_aileron"] + 0.6 + m,
            "z0": plancher - 0.3 - 0.2, "z1": plancher + TOIT_TIMONERIE + 0.25 + m, "plancher": plancher,
            "toit": plancher + TOIT_TIMONERIE}


def retirer_passerelle(scene: Scene3D, boite: dict, rapport: Rapport) -> int:
    """Retire les triangles dont le centre tombe dans le volume `boite` (repère du modèle : X tribord, Y haut, Z vers
    l'arrière) ; rend leur nombre."""
    retires = 0
    for o in scene.objets:
        c = o.positions[o.triangles].mean(axis=1)
        x_nav = -c[:, 2]
        dedans = ((x_nav >= boite["x0"]) & (x_nav <= boite["x1"]) & (np.abs(c[:, 0]) <= boite["y"])
                  & (c[:, 1] >= boite["z0"]) & (c[:, 1] <= boite["z1"]))
        retires += int(dedans.sum())
        o.triangles = o.triangles[~dedans]
    scene.objets = [o for o in scene.objets if len(o.triangles)]
    rapport.dire(f"passerelle : {retires} triangles retirés du volume de la timonerie et des ailerons "
                 f"(x {boite['x0']:.1f} à {boite['x1']:.1f} m, |y| ≤ {boite['y']:.1f} m, "
                 f"z {boite['z0']:.1f} à {boite['z1']:.1f} m) ; la passerelle de Phileas y sera posée")
    return retires


# --- Matériaux et lots ----------------------------------------------------------------------------------------------

def lots_sortie(scene: Scene3D, rapport: Rapport) -> tuple[Soupe, list[Materiau], dict[str, int]]:
    """Soupe de tous les triangles et matériaux de sortie : unis opaques fusionnés (couleur cuite dans les sommets,
    simple et double face), texturés et transparents gardés."""
    materiaux = [Materiau("couleurs", (1.0, 1.0, 1.0, 1.0), rugosite=0.8, metal=0.0),
                 Materiau("couleurs_double_face", (1.0, 1.0, 1.0, 1.0), rugosite=0.8, metal=0.0, double_face=True)]
    gardes: dict[int, int] = {}
    soupes = []
    fusionnes = set()
    for o in scene.objets:
        m = scene.materiaux[o.materiau]
        if m.texture is None and m.alpha == "OPAQUE":
            groupe = 1 if m.double_face else 0
            fusionnes.add(o.materiau)
            soupes.append(sc.soupe_objet(o, groupe, m.couleur))
        else:
            if o.materiau not in gardes:
                gardes[o.materiau] = len(materiaux)
                materiaux.append(Materiau(m.nom, m.couleur, m.texture, m.rugosite, m.metal, m.alpha, m.seuil_alpha,
                                          m.double_face))
            soupes.append(sc.soupe_objet(o, gardes[o.materiau], (1.0, 1.0, 1.0, 1.0)))
    soupe = sc.sans_degeneres(sc.concatener(soupes))
    stats = {"materiaux_source": len({o.materiau for o in scene.objets}), "materiaux_fusionnes": len(fusionnes),
             "materiaux_gardes": len(gardes), "textures": len({materiaux[i].texture for i in gardes.values()
                                                             if materiaux[i].texture is not None})}
    rapport.dire(f"matériaux : {stats['materiaux_fusionnes']} unis fusionnés (couleur dans les sommets), "
                 f"{stats['materiaux_gardes']} gardés (texture ou transparence), {stats['textures']} texture(s) "
                 "intégrée(s) telles quelles")
    return soupe, materiaux, stats


def lots_glb(soupe: Soupe, materiaux: list[Materiau]) -> list[Lot]:
    lots = []
    for g in np.unique(soupe.groupe):
        partie = soupe.extraire(soupe.groupe == g)
        pos, nrm, uv, coul, idx = sc.souder(partie)
        texture = materiaux[int(g)].texture is not None
        lots.append(Lot(pos, nrm, uv if texture else None, coul, idx, int(g)))
    return lots


# --- Points des feux et des marques ---------------------------------------------------------------------------------

def reperer_points(soupe: Soupe, fiche: dict, passerelle_remplacee: dict | None, rapport: Rapport) -> dict:
    """Points des feux (feux_navire.py) et de la drisse des marques sur le modèle (repère navire, m)."""
    p = soupe.positions
    feux = []
    toit = None
    if passerelle_remplacee is not None:
        b = passerelle_remplacee
        toit = (b["x0"] + MARGE_PASSERELLE, b["x1"] - MARGE_PASSERELLE, b["y"] - MARGE_PASSERELLE, b["toit"] + 0.25)

    def verticale(x: float, y: float) -> np.ndarray:
        return sc.lancer_vertical(p, y, -x)          # modèle : X = y navire, Z = −x navire

    def dedans(x: float, y: float, z: float) -> bool:
        hits = verticale(x, y)
        return int(np.sum(hits > z)) % 2 == 1

    def sous(x: float, y: float, z: float) -> float | None:
        hits = verticale(x, y)
        bas = hits[hits < z - 0.05]
        surface = float(bas.max()) if len(bas) else None
        if toit is not None and toit[0] <= x <= toit[1] and abs(y) <= toit[2] and z > toit[3]:
            surface = max(surface if surface is not None else -1e9, toit[3])
        return surface

    for feu in fiche["feux"]:
        x, y, z = float(feu["x"]), float(feu["y"]), float(feu["z"])
        releve = False
        if not feu["nom"].startswith("cote_") and dedans(x, y, z):
            r = RAYON_SUPERSTRUCTURE
            if all(dedans(x + dx, y + dy, z) for dx, dy in ((r, 0), (-r, 0), (0, r), (0, -r))):
                hits = verticale(x, y)
                dessus = hits[hits > z]
                toit_feu = float(dessus[0])
                toit_feu = float(dessus[dessus <= toit_feu + 1.0].max())     # épaisseur du toit
                z = toit_feu + RELEVE_FEU
                releve = True
        point = np.array([y, z, -x])
        distance = sc.distance_min(p, point)
        s = sous(x, y, z)
        feux.append({"nom": feu["nom"], "x": round(x, 3), "y": round(y, 3), "z": round(z, 3),
                     "z_publie": float(feu["z"]), "releve": releve, "tient": bool(distance <= TENUE_FEU),
                     "sous": None if s is None else round(s, 3)})
        if releve:
            rapport.dire(f"feux : {feu['nom']} pris dans une superstructure du modèle, dessiné à {z:.1f} m "
                         f"(publié {feu['z']:.1f} m)")
    marques = None
    mat = next((f for f in feux if f["nom"] == "mat_avant"), None)
    if mat is not None:
        x, y = mat["x"], mat["y"] + DECALAGE_DRISSE
        haut = mat["z"] - 1.0
        s = sous(x, y, haut)
        if s is not None:
            haut = max(haut, s + 0.3 + HAUTEUR_QUATRE_MARQUES)
        marques = {"x": round(x, 3), "y": round(y, 3), "haut": round(haut, 3), "z_vergue": round(haut + 0.4, 3),
                   "sous": None if s is None else round(s, 3)}
    seuls = [f["nom"] for f in feux if not f["tient"]]
    rapport.dire(f"feux : {len(feux)} points repérés ; {len(seuls)} ne tiennent à rien du modèle (poteau ou bras "
                 f"dessiné par Phileas) : {', '.join(seuls) if seuls else 'aucun'}")
    return {"feux": feux, "marques": marques}


# --- Import complet -------------------------------------------------------------------------------------------------

def importer(navire: str, fichier: Path | None = None, options: Options | None = None) -> dict[str, Any]:
    """Chaîne complète ; rend le manifeste écrit (et ses chemins sous « fichiers »)."""
    options = options or Options()
    debut = time.perf_counter()
    rapport = Rapport()
    try:
        fiche = fiche_navire(navire)
    except (ErreurBibliotheque, FileNotFoundError, OSError) as e:
        raise ErreurImport(f"navire {navire} : {e}") from e
    dossier = Path(options.sortie) if options.sortie else RACINE / DOSSIER_MODELES / navire
    source = lire_source(dossier)
    if fichier is None:
        if "fichier" not in source:
            raise ErreurImport(f"aucun fichier donné, et pas de clé « fichier » dans {dossier / FICHIER_SOURCE}")
        fichier = dossier / str(source["fichier"])
    fichier = Path(fichier)
    if not fichier.exists():
        raise ErreurImport(f"{fichier} introuvable")
    if fichier.resolve() == (dossier / FICHIER_GLB).resolve():
        raise ErreurImport(f"le fichier reçu ne peut pas s'appeler {FICHIER_GLB} (nom de la sortie)")
    if not source:
        rapport.alerter(f"{FICHIER_SOURCE} absent dans {dossier} : titre, auteur, lien, licence à noter")
    elif not source.get("licence"):
        rapport.alerter(f"{FICHIER_SOURCE} : licence non notée")
    scene = lire_modele(fichier)
    t_lecture = time.perf_counter() - debut
    triangles_source = scene.triangles()
    rapport.dire(f"lecture : {fichier.name} ({scene.format}), {len(scene.objets)} objets, {triangles_source} "
                 f"triangles, {len(scene.materiaux)} matériaux, {len(scene.images)} images ; axe vertical du fichier "
                 f"{scene.haut_fichier}, {scene.unite:g} m par unité")
    for r in scene.remarques:
        rapport.alerter(f"lecture : {r}")
    retires = nettoyer(scene, options, rapport)
    if not scene.objets:
        raise ErreurImport("plus rien après le nettoyage (options --garder, --seulement)")
    triangles_nettoyes = scene.triangles()
    orientation = orienter(scene, options, rapport)
    echelle = mettre_a_l_echelle(scene, fiche, options, rapport)
    flottaison = flotter(scene, fiche, options, rapport)
    passerelle = fiche.get("passerelle")
    remplacer = options.passerelle == "remplacer" or (options.passerelle == "auto" and passerelle is not None)
    if remplacer and passerelle is None:
        raise ErreurImport(f"{navire} : pas de [postes_de_vue] dans navire.toml, passerelle impossible à remplacer")
    boite = None
    retires_passerelle = 0
    if remplacer:
        boite = boite_passerelle(passerelle)
        retires_passerelle = retirer_passerelle(scene, boite, rapport)
    soupe, materiaux, stats_mat = lots_sortie(scene, rapport)
    # Niveaux de détail.
    t0 = time.perf_counter()
    unis = {0, 1}                                   # lots à couleurs cuites (lots_sortie)
    lod0, maille0 = sc.decimer(soupe, options.triangles, unis) if options.triangles > 0 else (soupe, 0.0)
    niveaux = [(lod0, maille0)]
    for cible in options.lod:
        if len(niveaux[-1][0]) * 0.7 < cible:
            break                                   # niveau sans gain sensible : le précédent sert jusqu'à l'infini
        niveaux.append(sc.decimer(niveaux[-1][0], cible, unis))
    t_lod = time.perf_counter() - t0
    L = fiche["L_OA"]
    distances = list(DISTANCES_LOD) + [DISTANCES_LOD[-1] * 4.0 ** k for k in range(1, len(niveaux))]
    bornes = [0.0] + [k * L for k in distances[:len(niveaux) - 1]] + [0.0]
    lod = []
    for i, (s, maille) in enumerate(niveaux):
        lod.append({"noeud": f"LOD{i}", "triangles": len(s), "maille": round(maille, 4), "debut": round(bornes[i], 1),
                    "fin": round(bornes[i + 1], 1)})
    rapport.dire("niveaux de détail : " + " ; ".join(
        f"{d['noeud']} {d['triangles']} triangles" + (f" (maille {d['maille']:.2f} m)" if d["maille"] else "")
        + f", {d['debut']:.0f} à {('%.0f m' % d['fin']) if d['fin'] else '∞'}" for d in lod)
        + f" ({t_lod:.1f} s)")
    points = reperer_points(lod0, fiche, boite, rapport)
    # Écriture.
    dossier.mkdir(parents=True, exist_ok=True)
    noeud_points = NoeudEcrit("Points", enfants=[NoeudEcrit(f"feu_{f['nom']}", translation=(f["y"], f["z"], -f["x"]))
                                                 for f in points["feux"]])
    if points["marques"]:
        m = points["marques"]
        noeud_points.enfants.append(NoeudEcrit("marques", translation=(m["y"], m["haut"], -m["x"])))
    racine = NoeudEcrit("ModeleTiers", enfants=[NoeudEcrit(d["noeud"], lots=lots_glb(s, materiaux))
                                                for d, (s, _) in zip(lod, niveaux)] + [noeud_points])
    images = scene.images
    taille = ecrire_glb(dossier / FICHIER_GLB, racine, materiaux, images, generateur=f"Pytheas {pytheas.__version__}")
    duree = time.perf_counter() - debut
    matrice = orientation.pop("matrice")
    manifeste = {
        "format": FORMAT_MANIFESTE,
        "modele": navire,
        "fichier": FICHIER_GLB,
        "date": time.strftime("%Y-%m-%d %H:%M:%S"),
        "version": pytheas.__version__,
        "source": {"fichier": fichier.name, **{k: v for k, v in source.items()
                                               if k in ("titre", "auteur", "lien", "licence", "date", "notes")}},
        "navire": {k: fiche[k] for k in ("L_OA", "Lpp", "B", "d")},
        "repere": "X tribord, Y haut, Z arrière (étrave vers −Z) ; origine au milieu de Lpp, plan diamétral, flottaison",
        "transformations": {"format_source": scene.format, "unite_source": scene.unite, **orientation,
                            "rotation_orientation": [[round(float(v), 9) for v in ligne] for ligne in matrice[:3, :3]],
                            "echelle": echelle, "flottaison": flottaison},
        "nettoyage": {"retires": retires, "cameras": scene.cameras, "lumieres": scene.lumieres},
        "passerelle": {"remplacee": bool(remplacer), "boite": boite, "triangles_retires": retires_passerelle},
        "materiaux": stats_mat,
        "lod": lod,
        "points": points,
        "statistiques": {"triangles_source": triangles_source, "triangles_apres_nettoyage": triangles_nettoyes,
                         "triangles_lod0": len(lod0), "octets_glb": taille, "lecture_s": round(t_lecture, 3),
                         "lod_s": round(t_lod, 3), "total_s": round(duree, 3)},
        "etapes": rapport.etapes,
        "alertes": rapport.alertes,
    }
    texte = json.dumps(_json(manifeste), ensure_ascii=False, indent=1)
    (dossier / FICHIER_MANIFESTE).write_text(texte + "\n", encoding="utf-8", newline="\n")
    manifeste["fichiers"] = {"glb": str(dossier / FICHIER_GLB), "manifeste": str(dossier / FICHIER_MANIFESTE)}
    return manifeste


def _json(v):
    if isinstance(v, dict):
        return {str(k): _json(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_json(x) for x in v]
    if isinstance(v, (np.floating, float)):
        f = float(v)
        return None if not math.isfinite(f) else round(f, 6)
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.bool_,)):
        return bool(v)
    return v


# --- Ligne de commande ----------------------------------------------------------------------------------------------

class _Aide(argparse.RawDescriptionHelpFormatter):
    """Aide en français (en-tête « utilisation »)."""

    def add_usage(self, usage, actions, groups, prefix=None):
        super().add_usage(usage, actions, groups, prefix="utilisation : ")


def _analyseur() -> argparse.ArgumentParser:
    a = argparse.ArgumentParser(
        prog="python -m pytheas.outils.importer_modele", add_help=False,
        usage="%(prog)s <navire> [<fichier>] [options]\n"
              "       %(prog)s --fiche <navire> [--sortie fiche.json]",
        description="Import d'un modèle 3D tiers (glTF .glb/.gltf, Collada .dae/.kmz/.zip) pour un navire de la "
                    "bibliothèque : nettoyage, orientation (étrave vers −Z), échelle sur L_OA et B, flottaison au "
                    "tirant d'eau, passerelle de Phileas, niveaux de détail, points des feux. Sortie : "
                    f"{DOSSIER_MODELES}/<navire>/{FICHIER_GLB} et {FICHIER_MANIFESTE}.",
        epilog="Exemples :\n"
               "  python -m pytheas.outils.importer_modele ferry_eflexer telechargements/knossos.zip\n"
               "  python -m pytheas.outils.importer_modele kvlcc2 --etrave +X --retirer Ocean\n"
               "  python -m pytheas.outils.importer_modele --fiche kvlcc2 --sortie kvlcc2.json\n"
               "Le dossier modeles_tiers/<navire>/ porte aussi source.toml (titre, auteur, lien, licence, date, notes ;"
               " exemple : bibliotheque/modeles_tiers_exemple/source.toml).",
        formatter_class=_Aide)
    a._positionals.title = "arguments"
    a._optionals.title = "options"
    a.add_argument("-h", "--aide", action="help", help="cette aide")
    a.add_argument("navire", nargs="?", help="modèle physique de bibliotheque/navires (kvlcc2, ferry_eflexer…)")
    a.add_argument("fichier", nargs="?", help="modèle reçu (défaut : clé « fichier » de source.toml)")
    a.add_argument("--fiche", metavar="NAVIRE", help="écrire la fiche du navire (JSON : dimensions, passerelle, feux, "
                                                     "apparence) pour l'exporteur de Phileas, puis quitter")
    a.add_argument("--sortie", metavar="CHEMIN", help=f"dossier de sortie (défaut : {DOSSIER_MODELES}/<navire>) ; "
                                                      "avec --fiche : fichier JSON (défaut : sortie standard)")
    a.add_argument("--retirer", action="append", default=[], metavar="MOTIF",
                   help="retirer aussi les objets dont le nom (objet, maillage ou matériau) contient ce mot ; « * » "
                        "pour un motif libre (« Plane* ») ; répétable")
    a.add_argument("--garder", action="append", default=[], metavar="MOTIF",
                   help="ne jamais retirer les objets désignés (prime sur le nettoyage) ; répétable")
    a.add_argument("--seulement", action="append", default=[], metavar="MOTIF",
                   help="ne garder que les objets désignés (navire extrait d'une scène) ; répétable")
    a.add_argument("--haut", default="auto", choices=["auto", "+X", "-X", "+Y", "-Y", "+Z", "-Z"],
                   help="axe vertical du fichier (défaut : celui qu'il déclare ; glTF : +Y)")
    a.add_argument("--etrave", default="auto", choices=["auto", "+X", "-X", "+Z", "-Z"],
                   help="côté de l'étrave dans le fichier, Y vers le haut (défaut : reconnue)")
    a.add_argument("--lacet", type=float, default=0.0, metavar="DEGRES",
                   help="rotation ajoutée autour de la verticale après l'orientation (degrés)")
    a.add_argument("--echelle", default="auto", choices=["auto", "uniforme", "LB"],
                   help="uniforme : sur L_OA seule ; LB : longueur sur L_OA, largeur sur B ; auto : LB si l'écart de "
                        "largeur dépasse 2 %%")
    a.add_argument("--sans-carene", action="store_true", help="modèle coupé à la flottaison (sans œuvres vives)")
    a.add_argument("--decalage-vertical", type=float, default=0.0, metavar="M",
                   help="m ajoutés à la hauteur après la flottaison")
    a.add_argument("--passerelle", default="auto", choices=["auto", "remplacer", "garder"],
                   help="remplacer la passerelle du modèle par celle de Phileas (défaut : si navire.toml a "
                        "[postes_de_vue])")
    a.add_argument("--triangles", type=int, default=TRIANGLES_LOD0,
                   help="budget du LOD0 (défaut %(default)s ; 0 : LOD0 gardé tel quel)")
    a.add_argument("--lod", default=",".join(str(n) for n in TRIANGLES_LOD), metavar="N1,N2",
                   help="budgets des LOD suivants (défaut %(default)s ; vide : aucun)")
    return a


def main(argv: list[str] | None = None) -> int:
    args = _analyseur().parse_args(argv)
    if args.fiche:
        try:
            texte = json.dumps(_json(fiche_navire(args.fiche)), ensure_ascii=False, indent=1)
        except (ErreurBibliotheque, FileNotFoundError, OSError) as e:
            print(f"importer_modele : {e}", file=sys.stderr)
            return 2
        if args.sortie:
            Path(args.sortie).write_text(texte + "\n", encoding="utf-8", newline="\n")
        else:
            print(texte)
        return 0
    if not args.navire:
        _analyseur().print_help()
        return 2
    options = Options(retirer=tuple(args.retirer), garder=tuple(args.garder), seulement=tuple(args.seulement),
                      haut=args.haut, etrave=args.etrave, lacet=args.lacet, echelle=args.echelle,
                      sans_carene=args.sans_carene, decalage_vertical=args.decalage_vertical,
                      passerelle=args.passerelle, triangles=args.triangles,
                      lod=tuple(int(n) for n in args.lod.split(",") if n.strip()),
                      sortie=Path(args.sortie) if args.sortie else None)
    try:
        manifeste = importer(args.navire, Path(args.fichier) if args.fichier else None, options)
    except (ErreurImport, ValueError, OSError) as e:
        print(f"importer_modele : {e}", file=sys.stderr)
        return 1
    for e in manifeste["etapes"]:
        print("  " + e)
    for a in manifeste["alertes"]:
        print("  ATTENTION : " + a)
    s = manifeste["statistiques"]
    print(f"importer_modele : {manifeste['fichiers']['glb']} ({s['octets_glb'] / 1e6:.1f} Mo, "
          f"{s['triangles_source']} → {s['triangles_lod0']} triangles au LOD0, {s['total_s']:.1f} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

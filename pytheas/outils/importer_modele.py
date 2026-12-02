# ETDEL © 2026 — chaîne d'import des modèles 3D tiers vers Phileas Vue : nettoyage, échelle, orientation, LOD, feux, passerelle
"""Import d'un modèle 3D téléchargé (3D Warehouse, Sketchfab…) pour un navire de la bibliothèque.

    python -m pytheas.outils.importer_modele --fiches [<navire>...]             # tous les navires à [modele_3d], ou ceux nommés
    python -m pytheas.outils.importer_modele <navire> [<fichier>] [options]     # un navire, rapport d'import affiché
    python -m pytheas.outils.importer_modele --consoles                         # consoles de la timonerie
    python -m pytheas.outils.importer_modele --fiche <navire> [--sortie fiche.json]
    python -m pytheas.outils.importer_modele --aide

`<navire>` est un navire de `navires/` dont la fiche porte la recette d'import `[modele_3d]` (docs/40_navires.md § 8.5). Sa clé
`source` nomme le dossier du modèle reçu, `modeles_tiers/navires_recus/<source>/` (fichier reçu et `source.toml`, jamais
versionnés) ; sa clé `fichier`, le fichier : glTF 2.0 (.glb, .gltf) ou Collada (.dae, ou dans un .kmz ou un .zip). `<fichier>`
en désigne un autre ; une option remplace, pour cet import, la clé de même nom de la recette. Sortie :
`navires/<navire>/modele_importe.glb` et `manifeste.json`, que Phileas charge à l'exécution (dépôt voisin,
`Phileas/navires3d/modele_tiers.gd`) ; nos modèles générés restent le secours.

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
   `--echelle`) ; le modèle est centré sur le milieu de Lpp (L_OA centrée sur Lpp, comme feux_navire.py) et sur le
   milieu de son bordage, qu'une rampe d'un seul bord ne décale pas ; les fiches [modele_3d] gardent les proportions du
   modèle (échelle uniforme) ;
5. **flottaison** au tirant d'eau `d` : quille (point le plus bas de la tranche du milieu) à −d (options
   `--sans-carene` pour un modèle coupé à la flottaison, `--decalage-vertical`) ; fiches [modele_3d] : clé `flottaison`, le
   trait de peinture du modèle compté de son point le plus bas ;
6. **remplacement de la passerelle** (navire à [postes_de_vue], option `--passerelle garder` pour s'en passer) : le
   volume de la timonerie et des ailerons aux cotes de Phileas (gabarits.gd, `timonerie` : plancher 1,70 m sous les
   yeux, toit 2,80 m au-dessus du plancher, façade 1,2 m devant les yeux, fond 5,0 m derrière, ailerons jusqu'aux feux
   de côté), élargi d'une marge, est vidé des triangles du modèle (centre dedans) ; Phileas y pose la sienne ; fiches
   [modele_3d] (`--passerelle separer`) : ces triangles, coupés aux faces du volume, vont à part dans le LOD0 (nœud
   `PasserelleModele`), montrés au trafic, retirés sur le navire conduit (`passerelle_du_modele`) ;
7. **matériaux** : les matériaux unis opaques sont fusionnés en un seul, leur couleur cuite dans les couleurs des
   sommets (un appel de dessin au lieu de dizaines) ; les matériaux à texture et les vitres sont gardés, avec leurs
   images d'origine (PNG, JPEG) intégrées telles quelles au .glb : aucune image n'est recalculée (pas de bibliothèque
   d'images, règle 11 ; atlas et cuisson d'occlusion : atelier Blender, ressources_libres.md § 12.2) ; vitres rendues
   opaques ; texture PNG à canal alpha d'un Collada (rambardes, grillages) : découpée, pas de transparence à calculer ;
8. **réduction de polygones et niveaux de détail** : LOD0 ramené au budget (`--triangles`), LOD suivants
   (`--lod`) par regroupement des sommets sur une grille et quadriques d'erreur
   (`modele3d_scene.decimer`) ; distances de passage proportionnelles à L_OA (même taille apparente) ; fiches [modele_3d] : le
   LOD0 reste le modèle d'origine, coque entière, les LOD réduits ne servent qu'au loin (ETDEL, 06/11/2026) ;
   faces qu'un Collada de SketchUp n'écrit que d'un côté, souvent retournées : dessinées des deux ;
9. **points des feux et des marques** : un nœud vide `feu_<nom>` par feu de `pytheas/serveur/feux_navire.py`, à la
   position publiée par le serveur ; un feu pris dans une superstructure du modèle (verticale dedans sur plus de
   1,5 m autour) est remonté 1,3 m au-dessus de son toit, comme navire_3d.gd ; la surface sous chaque feu est notée
   (poteau dessiné par Phileas si le feu ne tient à rien) ; nœud `marques` : drisse des marques de jour, 1 m sur
   tribord du feu de mât avant, assez haut pour quatre marques ; fiches [modele_3d] : clé `mats`, les têtes de mât du
   modèle portent les feux et la drisse (feux_sur_mats) ; feux de mât et feux de côté mis en conformité avec l'annexe I
   du RIPAM, sur un mât ou un bras ajouté au LOD0 quand le modèle n'en offre pas au bon endroit, jamais devant les vitres
   de la timonerie (tetes_annexe_1, poser_cote, support) ; feux de poupe et de mouillage posés
   sur un pont assez haut, au besoin plus vers le milieu ; mouillage avant à 6 m au moins au-dessus de la coque, l'arrière
   4,5 m plus bas (annexe I 2 k) ; feu des ponts pris dans la coque ou une superstructure : au-dessus de son toit ;
10. **écriture** du .glb (nœuds LOD0, LOD1, LOD2, Points) et du manifeste JSON (source, transformations, nettoyage,
    passerelle, LOD, points, statistiques).

Limites : hors `--passerelle separer`, pas de découpe des triangles à la frontière de la passerelle retirée (un grand
triangle qui la traverse reste) ; pas de détection des intérieurs cachés ; la décimation fait disparaître les pièces plus fines qu'une maille
(batayoles, antennes) aux LOD lointains et déforme un peu les textures aux coutures. Python seul (numpy et bibliothèque
standard, règle 11).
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
from pytheas.commun.bibliotheque import ErreurBibliotheque, chemin_navire, lire_navire, lister_navires
from pytheas.commun.chemins import RACINE
from pytheas.outils import modele3d_scene as sc
from pytheas.outils.modele3d_collada import lire_collada
from pytheas.outils.modele3d_gltf import Lot, NoeudEcrit, ecrire_glb, ecrire_fichier, lire_gltf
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
POTEAU_MAX = 1.5                # m, ESTIME : sur un modèle à mâts, plus haut poteau de feu ajouté (ETDEL, 06/11/2026 : mâts de signaux démesurés)
POTEAU_MOUILLAGE = 6.0          # m, ESTIME : sauf le poteau du feu de mouillage avant, jusqu'à 6 m pour tenir l'écart avec l'arrière
HAUTEUR_MOUILLAGE_AVANT = 6.0   # m au-dessus de la coque, au moins, navire de 50 m et plus (RIPAM, annexe I 2 k)
ECART_MOUILLAGES = 4.5          # m : mouillage arrière au moins autant plus bas que l'avant (annexe I 2 k)
HAUTEUR_MOUILLAGE_ARRIERE = 1.0 # m au-dessus du pont arrière (feux_navire.py, au moins 1 m)
PONT_MINI = 0.5                 # × franc-bord, ESTIME : plus bas, une rampe, une voûte ou un creux du modèle, pas un pont où poser un feu
FLANC_MINI = 1.5                # m, ESTIME : au-dessus du bord, un flanc de superstructure ; en dessous, le bouge du pont, un pavois
PRES_DU_BORDE = 1.0             # m, ESTIME : feu de côté « au bordé ou près de lui » (annexe I 3 b, qui ne chiffre pas)
BRAS_FEU_COTE = 0.1             # × B, ESTIME : plus long bras ajouté pour porter un feu de côté au bordé ; au-delà, le feu se pose au livet du pont
COTE_BRAS = 0.2                 # m, ESTIME : côté de la section d'un bras ajouté
DEGAGEMENT_MAT = 2.0            # m, ESTIME : rien du modèle plus haut que le pied d'un mât ajouté à moins de cette distance de son axe (hors d'une cheminée, d'un rouf)
CAMBRURE_PONT = 1.0             # m, ESTIME : en deçà, le bouge ou la pente du pont autour du pied, pas un volume
DEGAGEMENT_FEU = 0.5            # m, ESTIME (hauteur d'une lanterne) : feu de mât arrière au-dessus du volume qui le précède (RIPAM, annexe I 2 f i)
ELANCEMENT_MAT = 30.0           # ESTIME : hauteur / côté de la section d'un mât ajouté, côté de 0,15 à 0,6 m (mât tubulaire de feux)
COULEUR_SUPPORT = (0.8, 0.8, 0.8, 1.0)   # linéaire, ESTIME : mât ou bras ajouté peint en blanc
TRIANGLES_LOD_TRAFIC = (30000, 6000, 1500)  # LOD lointains ; le LOD0 reste le modèle d'origine (ETDEL, 06/11/2026)
DISTANCES_LOD_TRAFIC = (15.0, 40.0, 100.0)  # × L_OA, ESTIME : à 15 L_OA un navire occupe une centaine de pixels ; maille des LOD sous le pixel
# Timonerie de Phileas (gabarits.gd, `timonerie`, même source que la timonerie intérieure de la vue 3D).
NOEUD_PASSERELLE = "PasserelleModele"      # 0.26.0 : passerelle du modèle, à part dans le LOD0 (modele_tiers.gd)
HAUTEUR_YEUX = 1.7                      # yeux au-dessus du plancher, ESTIME (décision d'ETDEL du 12/11/2026 ; postes_vue.gd)
TOIT_TIMONERIE = 2.8
FACADE_OEIL = 1.2                       # façade devant les yeux
FACADE_TIMONERIE = FACADE_OEIL + 0.39 + 0.7     # façade, haut des vitres (15°) et visière
FOND_TIMONERIE = 5.0 + 0.3


class ErreurImport(ValueError):
    pass


@dataclass
class Options:
    retirer: tuple[str, ...] = ()
    garder: tuple[str, ...] = ()
    seulement: tuple[str, ...] = ()
    # 0.26.0 : boîtes [x0, x1, y0, y1, z0, z1, taille] du fichier : petits objets (plus grande cote < taille), de centre dedans, passés à la matière
    # `repeindre_matiere` (lettres peintes, encastrées dans la coque : les retirer y laisserait leur trou).
    repeindre_boites: tuple[tuple[float, ...], ...] = ()
    repeindre_matiere: str = ""
    haut: str = "auto"              # auto (celui du fichier), +X, -X, +Y, -Y, +Z, -Z
    etrave: str = "auto"            # auto, +X, -X, +Z, -Z (repère du fichier, Y haut)
    lacet: float = 0.0              # degrés ajoutés après l'orientation (correction à la main)
    echelle: str = "auto"           # auto, uniforme, LB
    sans_carene: bool = False
    decalage_vertical: float = 0.0
    # auto (remplacer si [postes_de_vue]), remplacer, garder ; 0.26.0, separer : gardée, à part dans le LOD0 (nœud PasserelleModele) : Phileas la retire sur le navire conduit,
    # où il pose la sienne, et la montre sur un navire de trafic : le même modèle sert aux deux.
    passerelle: str = "auto"
    details: str = "garder"         # 0.26.0 : garder, simplifier (simplifier_details)
    conteneurs: dict | None = None  # 0.26.0 : conteneurs en couleurs unies variées (repeindre_conteneurs)
    haut_passerelle: float | None = None   # 0.26.0 : m au-dessus de la flottaison : haut de la passerelle du modèle quand son toit dépasse le nôtre (fiche : haut_passerelle)
    triangles: int = TRIANGLES_LOD0
    lod: tuple[int, ...] = TRIANGLES_LOD
    sortie: Path | None = None
    # 0.26.0 (fiches [modele_3d]) : peinture de certains matériaux, dossier du modèle reçu ; sens de l'axe long une fois vu en images (étrave vers +Z après l'analyse en composantes
    # principales : le score de indices_etrave, proche de zéro sur plusieurs modèles, ne décide plus).
    recolorer: tuple[dict, ...] = ()
    etrave_plus: bool | None = None
    dossier_source: Path | None = None
    # 0.26.0 (ETDEL, 06/11/2026 : modèles d'origine) : flottaison peinte du modèle, en m au-dessus de son point le plus bas, échelle faite ;
    # têtes de mât du modèle [x, z] (repère navire, de l'avant vers l'arrière), où porter les feux ; distances de passage des LOD, × L_OA.
    flottaison: float | None = None
    mats: tuple[tuple[float, float], ...] = ()
    distances_lod: tuple[float, ...] = ()
    faces_retournees: bool = False
    repeindre_zones: tuple[dict, ...] = ()
    # 0.28.0 (ETDEL, 18/11/2026 : batayole du chalutier de 20 m) : pièces (triangles soudés) entièrement dans une boîte [x0, x1, y0, y1, z0, z1]
    # du repère navire (x avant, y tribord, z au-dessus de la flottaison) et toutes de la matière `retirer_pieces_matiere` : retirées
    # (une pièce d'un objet qui en porte d'autres, que `retirer` ne sépare pas).
    retirer_pieces: tuple[tuple[float, ...], ...] = ()
    retirer_pieces_matiere: str = ""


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
    from pytheas.serveur.feux_navire import feux_navire, genre_peche
    donnees = lire_navire(nom)
    dim = donnees["dimensions"]
    passerelle = passerelle_navire(donnees)
    return {"modele": nom, "titre": str(donnees["identite"].get("nom", nom)),
            "type": str(donnees["identite"].get("type", "")), "Lpp": float(dim["Lpp"]), "B": float(dim["B"]),
            "d": float(dim["d"]), "L_OA": float(passerelle["L_OA"]) if passerelle else float(dim["Lpp"]),
            "passerelle": passerelle, "feux": feux_navire(passerelle, float(dim["B"]), genre_peche(donnees), donnees.get("postes_de_vue", {}).get("z_feu_cote"), donnees.get("postes_de_vue", {}).get("x_feu_cote")),
            "apparence": donnees.get("apparence", {}), "modele_3d": donnees.get("modele_3d")}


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
    if suffixe == ".zip":
        import tempfile
        import zipfile
        with zipfile.ZipFile(chemin) as archive:
            gltf = [n for n in archive.namelist() if n.lower().endswith((".gltf", ".glb"))]
            if gltf and not any(n.lower().endswith(".dae") for n in archive.namelist()):
                with tempfile.TemporaryDirectory() as dossier:      # 0.26.0 : archive Sketchfab, glTF et ses fichiers
                    archive.extractall(dossier)
                    return lire_gltf(Path(dossier) / gltf[0])
    if suffixe in (".dae", ".kmz", ".zip"):
        return lire_collada(chemin)
    raise ErreurImport(f"{chemin.name} : format non lu ({', '.join(FORMATS)})")


# --- Nettoyage ------------------------------------------------------------------------------------------------------

def _indice_matiere(scene: Scene3D, nom: str) -> int:
    """Indice de la matière `nom`, nommée par une recette."""
    for k, m in enumerate(scene.materiaux):
        if m.nom == nom:
            return k
    raise ErreurImport(f"matière « {nom} » absente du modèle")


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
        if options.repeindre_boites and not protege:
            lo, hi = sc.boite(o.positions[np.unique(o.triangles)])
            c = 0.5 * (lo + hi)
            if any(x0 <= c[0] <= x1 and y0 <= c[1] <= y1 and z0 <= c[2] <= z1 and float((hi - lo).max()) < taille
                   for x0, x1, y0, y1, z0, z1, taille in options.repeindre_boites):
                o.materiau = _indice_matiere(scene, options.repeindre_matiere)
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
        etrave_plus = indices["score"] > 0.0 if options.etrave_plus is None else options.etrave_plus
        if options.etrave_plus is None and (abs(indices["score"]) < 0.1 or (indices["finesse"] * indices["carene"] < 0.0
                                            and min(abs(indices["finesse"]), abs(indices["carene"])) > 0.1)):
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

def axe_du_bordage(scene: Scene3D, lo: np.ndarray, hi: np.ndarray) -> float | None:
    """Abscisse X du plan diamétral d'après le bordage (faces transversales au milieu de la longueur, dans le bas du modèle) : une rampe, une aile ou un canot qui déborde
    d'un seul côté décale le milieu de la boîte, pas celui de la coque. Rend None s'il n'y a pas de bordage lisible des deux côtés."""
    xc, zc, L = 0.5 * (lo[0] + hi[0]), 0.5 * (lo[2] + hi[2]), float(hi[2] - lo[2])
    plafond = lo[1] + 0.35 * (hi[1] - lo[1])
    x, aires = [], []
    for o in scene.objets:
        t = o.positions[o.triangles]
        c = t.mean(axis=1)
        n, a = sc.normales_faces(t)
        ok = (np.abs(c[:, 2] - zc) < 0.25 * L) & (c[:, 1] < plafond) & (np.abs(n[:, 0]) > 0.9)
        x.append(c[ok, 0])
        aires.append(a[ok])
    x, aires = np.concatenate(x), np.concatenate(aires)

    def bord(masque: np.ndarray, signe: float) -> float | None:
        if aires[masque].sum() <= 0.0:
            return None
        v, a = x[masque], aires[masque]
        ordre = np.argsort(signe * v)
        return float(v[ordre][np.searchsorted(np.cumsum(a[ordre]) / a.sum(), 0.97)])

    droite, gauche = bord(x > xc, 1.0), bord(x < xc, -1.0)
    return None if droite is None or gauche is None else 0.5 * (droite + gauche)


def mettre_a_l_echelle(scene: Scene3D, fiche: dict, options: Options, rapport: Rapport) -> dict[str, Any]:
    pts = sc.sommets_utiles(scene.objets)
    lo, hi = sc.boite(pts)
    L_modele = float(hi[2] - lo[2])
    if L_modele <= 0.0:
        raise ErreurImport("modèle vide après nettoyage")
    # Centrage : milieu de la longueur hors tout sur le milieu de Lpp, plan diamétral au milieu de la coque, sinon de la largeur.
    centre = np.array([0.5 * (lo[0] + hi[0]), 0.0, 0.5 * (lo[2] + hi[2])])
    axe = axe_du_bordage(scene, lo, hi)
    if axe is not None and abs(axe - centre[0]) > 0.01 * float(hi[0] - lo[0]):
        rapport.dire(f"échelle : plan diamétral pris au milieu du bordage, à {axe - centre[0]:+.3f} unités du milieu de la boîte")
        centre[0] = axe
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
    if options.flottaison is not None:
        dy = -float(lo[1]) - options.flottaison
        texte = f"flottaison : trait de peinture du modèle, {options.flottaison:.2f} m au-dessus de son point le plus bas"
    elif options.sans_carene:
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


def faces_sans_jumelle(scene: Scene3D, rapport: Rapport) -> int:
    """SketchUp peint les deux côtés d'une face : Collada l'écrit deux fois, une par côté. Une face écrite une seule fois, souvent retournée vers l'intérieur, disparaît au rendu
    (cheminée, pans de coque) : on la dessine des deux côtés. Rend le nombre de triangles concernés."""
    if not scene.format.startswith("Collada"):
        return 0
    cles = []
    for o in scene.objets:
        t = np.round(o.positions[o.triangles] * 1000.0).astype(np.int64)
        cles.append(np.sort(t[:, :, 0] * 73856093 ^ t[:, :, 1] * 19349663 ^ t[:, :, 2] * 83492791, axis=1))
    _, inverse, nombres = np.unique(np.concatenate(cles), axis=0, return_inverse=True, return_counts=True)
    seules = nombres[np.ravel(inverse)] == 1
    from dataclasses import replace
    doubles: dict[int, int] = {}
    sortie, debut, total = [], 0, 0
    for o in scene.objets:
        fin = debut + len(o.triangles)
        masque = seules[debut:fin]
        debut = fin
        if masque.any():
            total += int(masque.sum())
            if not scene.materiaux[o.materiau].double_face:
                if o.materiau not in doubles:
                    scene.materiaux.append(replace(scene.materiaux[o.materiau], double_face=True))
                    doubles[o.materiau] = len(scene.materiaux) - 1
                sortie.append(replace(o, triangles=o.triangles[masque], materiau=doubles[o.materiau]))
                o.triangles = o.triangles[~masque]
        if len(o.triangles):
            sortie.append(o)
    scene.objets = sortie
    rapport.dire(f"faces : {total} triangles écrits d'un seul côté, dessinés des deux")
    return total


def _cles_triangles(p: np.ndarray) -> np.ndarray:
    """Clé de chaque triangle de `p` (n, 3, 3), la même pour ses deux côtés : ses trois sommets au mm, sans ordre."""
    t = np.round(p * 1000.0).astype(np.int64)
    s = np.sort(t[:, :, 0] * 73856093 ^ t[:, :, 1] * 19349663 ^ t[:, :, 2] * 83492791, axis=1)
    return s[:, 0] * 1000003 ^ s[:, 1] * 10007 ^ s[:, 2]


def _dans_la_zone(p: np.ndarray, zone: dict) -> np.ndarray:
    """Triangles de `p` (n, 3, 3, repère du modèle) dont le centre est dans [x], [z] et du bord `cote` de la zone, chacun facultatif ; `horizontal` : faces à plat seulement."""
    c = p.mean(axis=1)
    m = np.ones(len(p), dtype=bool)
    if "x" in zone:
        m &= (-c[:, 2] >= zone["x"][0]) & (-c[:, 2] <= zone["x"][1])
    if "z" in zone:
        m &= (c[:, 1] >= zone["z"][0]) & (c[:, 1] <= zone["z"][1])
    if zone.get("cote") == "tribord":
        m &= c[:, 0] > 0.0
    elif zone.get("cote") == "babord":
        m &= c[:, 0] < 0.0
    if zone.get("horizontal"):
        n, _ = sc.normales_faces(p)
        m &= np.abs(n[:, 1]) > 0.9
    return m


def repeindre_zones(scene: Scene3D, zones: tuple[dict, ...], rapport: Rapport) -> None:
    """Pans repeints après la flottaison (repère navire : x avant, z au-dessus de l'eau) : triangles de la matière `matiere` dans la zone (`_dans_la_zone`), passés à la matière `vers`.
    Pour un pan du modèle reçu qui montre l'envers de sa face d'un seul bord. `jumelles_de` à la place de `matiere` et `vers` : SketchUp écrit une face deux fois, une par côté ; là où
    cette matière est tournée vers l'intérieur (moitié du modèle retournée), l'autre côté de chacune de ses faces de la zone lui est repeint."""
    from dataclasses import replace
    for zone in zones:
        peinte = zone.get("jumelles_de", zone.get("vers"))
        cible = _indice_matiere(scene, peinte)
        origine = None
        if "jumelles_de" in zone:
            meme = [o.positions[o.triangles] for o in scene.objets if scene.materiaux[o.materiau].nom == peinte]
            p = np.concatenate(meme) if meme else np.zeros((0, 3, 3))
            cles = _cles_triangles(p[_dans_la_zone(p, zone)])
        else:
            origine = [k for k, m in enumerate(scene.materiaux) if m.nom == zone["matiere"]]
        cible_double = None
        nouveaux, n = [], 0
        for o in scene.objets:
            p = o.positions[o.triangles]
            if origine is not None:
                if o.materiau not in origine:
                    continue
                m = _dans_la_zone(p, zone)
            else:
                if scene.materiaux[o.materiau].nom == peinte or not len(cles):
                    continue
                m = np.isin(_cles_triangles(p), cles)
            if m.any():
                n += int(m.sum())
                vers = cible
                if scene.materiaux[o.materiau].double_face and not scene.materiaux[cible].double_face:      # un pan dessiné des deux côtés le reste
                    if cible_double is None:
                        scene.materiaux.append(replace(scene.materiaux[cible], double_face=True))
                        cible_double = len(scene.materiaux) - 1
                    vers = cible_double
                nouveaux.append(replace(o, triangles=o.triangles[m], materiau=vers))
                o.triangles = o.triangles[~m]
        scene.objets = [o for o in scene.objets if len(o.triangles)] + nouveaux
        rapport.dire(f"matériaux : {n} triangles {('de ' + zone['matiere']) if origine is not None else 'de l’autre côté'} repeints en {peinte}")


VITRE_OPAQUE = (0.035, 0.05, 0.065, 1.0)      # linéaire, ESTIME : vitre sombre, sans transparence à calculer (ETDEL, 05/11/2026)


def image_ajouree(octets: bytes) -> bool:
    """Image PNG à canal alpha ou à couleur transparente, d'après ses en-têtes : rien n'est décodé (règle 11)."""
    if octets[:8] != b"\x89PNG\r\n\x1a\n" or len(octets) < 33:
        return False
    if octets[25] in (4, 6):                   # type de couleur de l'en-tête IHDR : gris ou RVB, avec alpha
        return True
    k = 8
    while k + 8 <= len(octets):
        genre = octets[k + 4:k + 8]
        if genre == b"tRNS":
            return True
        if genre == b"IDAT":
            return False
        k += 12 + int.from_bytes(octets[k:k + 4], "big")
    return False


# 0.26.0 (ETDEL, 07/11/2026 : des couleurs unies variées, pas seulement des conteneurs bleus). Couleurs courantes des armateurs, patinées, sRGB, ESTIME ; plusieurs bleus : les plus nombreux.
COULEURS_CONTENEURS = ("#2b3f6e", "#2b3f6e", "#47688f", "#202e4f", "#7d3531", "#9c4e36", "#a8703a", "#a58d45", "#3b6450", "#5a7a6b", "#767c80", "#a3a6a7", "#64493a", "#6b3a55")


def repeindre_conteneurs(scene: Scene3D, recette: dict, rapport: Rapport) -> None:
    """Conteneurs d'un modèle aux faces séparées, sur une grille : chacun d'une couleur unie, la même sur toutes ses faces, tirée de sa place sur la grille (même résultat à chaque import).
    `recette` : matieres (noms de matériaux), pas et origine [x navire, y, z] de la grille, en m. Le centre d'une face est ramené d'un demi-pas vers l'intérieur de son conteneur, d'après sa normale."""
    from dataclasses import replace

    pas = np.array([float(recette["pas"][1]), float(recette["pas"][2]), float(recette["pas"][0])])          # repère du modèle : X = y, Y = z, Z = −x
    origine = np.array([float(recette["origine"][1]), float(recette["origine"][2]), -float(recette["origine"][0])])
    palette = np.array([[(int(c[k:k + 2], 16) / 255.0) for k in (1, 3, 5)] for c in COULEURS_CONTENEURS])
    palette = np.where(palette <= 0.04045, palette / 12.92, ((palette + 0.055) / 1.055) ** 2.4)
    matieres = {str(n) for n in recette["matieres"]}
    indices = [i for i, m in enumerate(scene.materiaux) if m.nom in matieres]
    if not indices:
        raise ErreurImport(f"[modele_3d] conteneurs : matériaux absents du modèle ({sorted(matieres)})")
    for i in indices:
        scene.materiaux[i] = replace(scene.materiaux[i], couleur=(1.0, 1.0, 1.0, 1.0), texture=None, alpha="OPAQUE")
    cases: set[tuple[int, int, int]] = set()
    for o in scene.objets:
        if o.materiau not in indices or not len(o.triangles):
            continue
        p = o.positions[o.triangles]
        c = p.mean(axis=1)
        n, _ = sc.normales_faces(p)
        axe = np.argmax(np.abs(n), axis=1)
        lignes = np.arange(len(p))
        c[lignes, axe] -= np.sign(n[lignes, axe]) * 0.5 * pas[axe]
        case = np.floor((c - origine) / pas).astype(np.int64)
        tirage = (case[:, 0] * 73856093 ^ case[:, 1] * 19349663 ^ case[:, 2] * 83492791) % len(palette)
        cases.update(map(tuple, case.tolist()))
        couleurs = np.column_stack([palette[tirage], np.ones(len(p))])
        o.positions = p.reshape(-1, 3)
        o.normales = None if o.normales is None else o.normales[o.triangles].reshape(-1, 3)
        o.uv = None if o.uv is None else o.uv[o.triangles].reshape(-1, 2)
        o.couleurs = np.repeat(couleurs, 3, axis=0)
        o.triangles = np.arange(3 * len(p)).reshape(-1, 3)
    rapport.dire(f"conteneurs : {len(cases)} repeints en couleurs unies")


def preparer_materiaux(scene: Scene3D, options: Options, rapport: Rapport) -> None:
    """Matériaux après coup : peinture choisie ([modele_3d] recolorer : motif du nom du matériau, couleur « #rrggbb ») ; texture à alpha d'un Collada (rambarde, grillage)
    découpée (SketchUp n'en déclare souvent rien, et sa transparence n'est pas celle de l'image) ; vitres opaques."""
    from dataclasses import replace

    def lineaire(texte: str) -> tuple[float, float, float, float]:
        c = [int(texte[k:k + 2], 16) / 255.0 for k in (1, 3, 5)]
        return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c) + (1.0,)

    repeints, opacifies, decoupes = 0, 0, 0
    collada = scene.format.startswith("Collada")
    for i, m in enumerate(scene.materiaux):
        for regle in options.recolorer:
            if re.search(str(regle["motif"]), m.nom, re.IGNORECASE):
                m = replace(m, couleur=lineaire(str(regle["couleur"])), texture=None, alpha="OPAQUE")
                repeints += 1
                break
        if collada and m.texture is not None and image_ajouree(scene.images[m.texture].octets):
            m = replace(m, alpha="MASK", couleur=(*m.couleur[:3], 1.0))
            decoupes += 1
        elif m.alpha == "BLEND":
            m = replace(m, alpha="OPAQUE", couleur=VITRE_OPAQUE if m.texture is None else m.couleur, rugosite=0.15, metal=0.3)
            opacifies += 1
        scene.materiaux[i] = m
    rapport.dire(f"matériaux : {repeints} repeints, {opacifies} transparents rendus opaques, {decoupes} textures ajourées découpées")


# --- Passerelle -----------------------------------------------------------------------------------------------------

def boite_passerelle(passerelle: dict) -> dict[str, float]:
    """Volume de notre timonerie et de nos ailerons (repère navire : x avant, y tribord, z haut), élargi de
    MARGE_PASSERELLE (gabarits.gd, `timonerie` et `_ailerons_fermes`)."""
    plancher = passerelle["hauteur_oeil"] - HAUTEUR_YEUX
    x = passerelle["x"]
    m = MARGE_PASSERELLE
    return {"x0": x - FOND_TIMONERIE - m, "x1": x + FACADE_TIMONERIE + m, "x_oeil": x, "y": passerelle["y_aileron"] + 0.6 + m,
            "z0": plancher - 0.3 - 0.2, "z1": plancher + TOIT_TIMONERIE + 0.25 + m, "plancher": plancher,
            "toit": plancher + TOIT_TIMONERIE}


def dans_la_boite(soupe: Soupe, boite: dict) -> np.ndarray:
    """Triangles de la soupe dont le centre tombe dans le volume `boite` (repère du modèle : X tribord, Y haut, Z vers l'arrière)."""
    c = soupe.positions.mean(axis=1)
    x_nav = -c[:, 2]
    return ((x_nav >= boite["x0"]) & (x_nav <= boite["x1"]) & (np.abs(c[:, 0]) <= boite["y"])
            & (c[:, 1] >= boite["z0"]) & (c[:, 1] <= boite["z1"]))


def _couper(s: Soupe, axe: int, valeur: float, candidats: np.ndarray) -> Soupe:
    """Triangles `candidats` à cheval sur le plan (coordonnée `axe` = valeur) coupés en trois, attributs interpolés, sens gardé."""
    return _couper_selon(s, s.positions[:, :, axe] - valeur, candidats)


def _couper_selon(s: Soupe, d: np.ndarray, candidats: np.ndarray) -> Soupe:
    """Triangles `candidats` à cheval sur un plan quelconque (`d` : distance signée de chaque coin, (m, 3)) coupés en trois, attributs interpolés, sens gardé."""
    positifs = d > 0.0
    a_cheval = candidats & positifs.any(axis=1) & ~positifs.all(axis=1) & (np.abs(d).max(axis=1) > 1e-6)
    if not a_cheval.any():
        return s
    idx = np.nonzero(a_cheval)[0]
    # Le sommet seul de son côté en premier, ordre circulaire gardé.
    seul = np.where(positifs[idx].sum(axis=1) == 1, np.argmax(positifs[idx], axis=1), np.argmin(positifs[idx], axis=1))
    ordre = (np.column_stack([seul, seul + 1, seul + 2]) % 3)
    lignes = np.arange(len(idx))[:, None]

    def rangs(a: np.ndarray) -> np.ndarray:
        return a[idx][lignes, ordre]

    dd = rangs(d)
    t1 = (dd[:, 0] / (dd[:, 0] - dd[:, 1]))[:, None]
    t2 = (dd[:, 0] / (dd[:, 0] - dd[:, 2]))[:, None]
    nouveaux = []
    for a in (s.positions, s.normales, s.uv, s.couleurs):
        v = rangs(a)
        p = v[:, 0] + t1 * (v[:, 1] - v[:, 0])
        q = v[:, 0] + t2 * (v[:, 2] - v[:, 0])
        nouveaux.append(np.concatenate([np.stack([v[:, 0], p, q], axis=1), np.stack([p, v[:, 1], v[:, 2]], axis=1), np.stack([p, v[:, 2], q], axis=1)]))
    groupe = np.tile(s.groupe[idx], 3)
    reste = s.extraire(~a_cheval)
    return Soupe(np.concatenate([reste.positions, nouveaux[0]]), np.concatenate([reste.normales, nouveaux[1]]), np.concatenate([reste.uv, nouveaux[2]]),
                 np.concatenate([reste.couleurs, nouveaux[3]]), np.concatenate([reste.groupe, groupe]))


def decouper_boite(s: Soupe, boite: dict) -> Soupe:
    """Soupe dont aucun triangle ne traverse les faces du volume `boite` : un grand triangle qui le traverse y est coupé, seule sa part dedans suit la passerelle."""
    plans = [(2, -boite["x1"]), (2, -boite["x0"]), (0, -boite["y"]), (0, boite["y"]), (1, boite["z0"]), (1, boite["z1"])]
    if "z0_avant" in boite:
        plans += [(1, boite["z0_avant"]), (2, -boite["x_facade"]), (0, -boite["y_mur"]), (0, boite["y_mur"])]
    for axe, valeur in plans:
        mini, maxi = s.positions.min(axis=1), s.positions.max(axis=1)
        pres = ((maxi[:, 2] >= -boite["x1"]) & (mini[:, 2] <= -boite["x0"]) & (maxi[:, 0] >= -boite["y"]) & (mini[:, 0] <= boite["y"])
                & (maxi[:, 1] >= boite["z0"]) & (mini[:, 1] <= boite["z1"]))
        s = _couper(s, axe, valeur, pres)
    return s


def passerelle_du_modele(s: Soupe, boite: dict, x_oeil: float) -> np.ndarray:
    """Triangles que le navire conduit ne montre pas : le volume de notre passerelle ; ce qui resterait à flotter au-dessus de sa partie en avant des yeux ;
    et, sur la longueur de la timonerie, ce qui en dépasse la largeur à hauteur des vitres (un toit évasé, un cadre).
    Petit navire (`z0_avant`) : le pont, le pavois et la main courante restent, vus par les vitres. Une pièce qui va plus loin que le volume sur l'avant (coque, pavois, main
    courante) ne part que derrière la façade et entre nos murs (`y_mur`), jamais entaillée. Une pièce qui s'arrête dans le volume (superstructure, ailerons, façade inclinée,
    visière, mât) part toute, même ce qui en dépasse la largeur ; en avant de la façade, seulement au-dessus du pont."""
    c = s.positions.mean(axis=1)
    x_nav = -c[:, 2]
    y = np.abs(c[:, 0])
    z = c[:, 1]
    dessus = (x_nav >= x_oeil) & (x_nav <= boite["x1"]) & (y <= boite["y"]) & (z > boite["z1"])
    if "z0_avant" in boite:
        pieces = composantes_soupe(s.positions)
        bout = np.full(int(pieces.max()) + 1, -np.inf)
        np.maximum.at(bout, pieces, -s.positions[:, :, 2].min(axis=1))
        longue = bout[pieces] > boite["x1"]
        derriere = x_nav <= boite["x_facade"]
        volume = (x_nav >= boite["x0"]) & (z >= boite["z0"]) & (z <= boite["z1"])
        return dessus | (volume & ((longue & derriere & (y <= boite["y_mur"])) | (~longue & (derriere | (z >= boite["z0_avant"])))))
    au_bord = (x_nav >= boite["x0"]) & (x_nav <= boite["x1"]) & (y > boite["y"]) & (z >= boite["plancher"] + 1.2) & (z <= boite["z1"])
    return dans_la_boite(s, boite) | dessus | au_bord


# --- Petits détails -------------------------------------------------------------------------------------------------
# 0.26.0 (ETDEL, 07/11/2026 : limiter les petits détails, ou les simplifier ; par exemple les mâts sur la passerelle du porte-conteneurs CMA). Pièce par pièce (triangles
# soudés au mm), dimensions lues sur ses axes principaux : retirées, les très petites pièces (ni vitre, ni pièce plate, hublot ou inscription) et les fines verticales ou
# obliques (antennes, haubans, montants), sauf le mât qui porte un feu ; ramenées à un prisme de quatre faces, les fines horizontales assez longues (mains courantes,
# tuyaux), les barreaux courts étant retirés ; retirée aussi, la petite pièce très dense (27 000 triangles pour 16 cm sur le chalutier de 20 m). Seuils proportionnels à la
# longueur du navire, ESTIME, réglés sur les planches du 07/11/2026.
DETAIL_PETIT = (0.0025, 0.15, 1.0)      # dimension la plus longue sous : fraction de L_OA, bornes en m
DETAIL_FIN = (0.001, 0.05, 0.35)        # dimension moyenne sous : fraction de L_OA, bornes en m
DETAIL_LONG_MINI = 1.5                  # m : fine horizontale plus courte : retirée (barreau, poignée)
DETAIL_PLAT = 0.1                       # épaisseur / largeur sous laquelle une petite pièce est plate
DETAIL_TETE_MAT = (1.5, 2.0)            # m : distances (horizontale, verticale) de son sommet à une tête de `mats` : mât qui porte un feu
DETAIL_DENSE = (1000, 2.0)              # triangles au-delà desquels une pièce est dense ; dimension la plus longue sous ce multiple de DETAIL_PETIT : retirée


def composantes_soupe(p: np.ndarray) -> np.ndarray:
    """Numéro de pièce de chaque triangle de `p` (m, 3, 3) : triangles reliés par des sommets confondus au mm."""
    _, ids = np.unique(np.round(p.reshape(-1, 3), 3), axis=0, return_inverse=True)
    t = np.asarray(ids).reshape(len(p), 3)
    etiquette = np.arange(int(t.max()) + 1 if len(t) else 0)
    a = np.concatenate([t[:, 0], t[:, 1]])
    b = np.concatenate([t[:, 1], t[:, 2]])
    while True:
        plus_petit = np.minimum(etiquette[a], etiquette[b])
        nouvelle = etiquette.copy()
        np.minimum.at(nouvelle, a, plus_petit)
        np.minimum.at(nouvelle, b, plus_petit)
        nouvelle = nouvelle[nouvelle]
        if np.array_equal(nouvelle, etiquette):
            return etiquette[t[:, 0]]
        etiquette = nouvelle


def _prisme(centre: np.ndarray, axes: np.ndarray, bas: np.ndarray, haut: np.ndarray, groupe: int, uv: np.ndarray, couleur: np.ndarray) -> Soupe:
    """Quatre faces latérales (huit triangles) du pavé [bas, haut] sur les axes `axes` (colonnes : petit, moyen, grand) ; sans bouts : on ne les voit pas sur une pièce fine."""
    positions, normales = [], []
    coins = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for k in range(4):
        i0, j0 = coins[k]
        i1, j1 = coins[(k + 1) % 4]
        pts = []
        for (i, j), g in (((i0, j0), 0), ((i1, j1), 0), ((i1, j1), 1), ((i0, j0), 1)):
            q = np.array([haut[0] if i else bas[0], haut[1] if j else bas[1], haut[2] if g else bas[2]])
            pts.append(centre + axes @ q)
        n = np.cross(pts[1] - pts[0], pts[2] - pts[0])
        milieu = 0.5 * (bas[:2] + haut[:2])
        dehors = axes[:, 0] * ((bas[0] if not i0 and not i1 else haut[0] if i0 and i1 else milieu[0]) - milieu[0]) + axes[:, 1] * ((bas[1] if not j0 and not j1 else haut[1] if j0 and j1 else milieu[1]) - milieu[1])
        if np.dot(n, dehors) < 0.0:
            pts = [pts[1], pts[0], pts[3], pts[2]]
            n = -n
        n = n / max(float(np.linalg.norm(n)), 1e-30)
        positions.extend(([pts[0], pts[1], pts[2]], [pts[0], pts[2], pts[3]]))
        normales.extend(([n, n, n], [n, n, n]))
    m = len(positions)
    return Soupe(np.array(positions), np.array(normales), np.tile(uv, (m, 3, 1)), np.tile(couleur, (m, 3, 1)), np.full(m, groupe, dtype=np.asarray(0).dtype))


def retirer_pieces(soupe: Soupe, materiaux: list[Materiau], boites, matiere: str, rapport: Rapport) -> Soupe:
    """Soupe sans les pièces entièrement dans une des `boites` (repère navire) et toutes de la matière `matiere` (Options.retirer_pieces)."""
    numeros = composantes_soupe(soupe.positions)
    ordre = np.argsort(numeros, kind="stable")
    bornes = np.concatenate([[0], np.cumsum(np.unique(numeros, return_counts=True)[1])])
    garder = np.ones(len(soupe), dtype=bool)
    de_la_matiere = np.array([m.nom == matiere for m in materiaux], dtype=bool)[soupe.groupe]
    for k in range(len(bornes) - 1):
        idx = ordre[bornes[k]:bornes[k + 1]]
        if not de_la_matiere[idx].all():
            continue
        v = soupe.positions[idx].reshape(-1, 3)
        lo = np.array([(-v[:, 2]).min(), v[:, 0].min(), v[:, 1].min()])
        hi = np.array([(-v[:, 2]).max(), v[:, 0].max(), v[:, 1].max()])
        if any(np.all(lo >= b[0::2]) and np.all(hi <= b[1::2]) for b in np.asarray(boites, dtype=float)):
            garder[idx] = False
            rapport.dire(f"pièce retirée ({matiere}, retirer_pieces) : {len(idx)} triangles, x {lo[0]:.2f} à {hi[0]:.2f} m, "
                         f"y {lo[1]:.2f} à {hi[1]:.2f} m, z {lo[2]:.2f} à {hi[2]:.2f} m")
    return soupe.extraire(garder)


def simplifier_details(soupe: Soupe, fiche: dict, materiaux: list[Materiau], mats: tuple[tuple[float, float], ...], rapport: Rapport) -> Soupe:
    """Soupe sans ses petits détails (voir plus haut). Repère du modèle : X tribord, Y haut, Z vers l'arrière."""
    L = float(fiche["L_OA"])
    petit = float(np.clip(DETAIL_PETIT[0] * L, DETAIL_PETIT[1], DETAIL_PETIT[2]))
    fin = float(np.clip(DETAIL_FIN[0] * L, DETAIL_FIN[1], DETAIL_FIN[2]))
    numeros = composantes_soupe(soupe.positions)
    ordre = np.argsort(numeros, kind="stable")
    _, nombres = np.unique(numeros, return_counts=True)
    bornes = np.concatenate([[0], np.cumsum(nombres)])
    fenetres = np.array([_est_fenetre(m) for m in materiaux], dtype=bool)
    garder = np.ones(len(soupe), dtype=bool)
    prismes: list[Soupe] = []
    compte = {"petites": 0, "fines": 0, "prismes": 0}
    for k in range(len(nombres)):
        idx = ordre[bornes[k]:bornes[k + 1]]
        v = soupe.positions[idx].reshape(-1, 3)
        centre = v.mean(axis=0)
        _, axes = np.linalg.eigh(np.cov((v - centre).T) + 1e-12 * np.eye(3))    # colonnes : du plus petit au plus grand
        proj = (v - centre) @ axes
        bas, haut = proj.min(axis=0), proj.max(axis=0)
        e3, e2, e1 = haut - bas
        dense = len(idx) > DETAIL_DENSE[0] and e1 < DETAIL_DENSE[1] * petit
        if e1 >= petit and e2 >= fin and not dense:
            continue
        if fenetres[soupe.groupe[idx]].any():
            continue
        if e1 < petit or dense:
            if dense or e3 > DETAIL_PLAT * e2:
                garder[idx] = False
                compte["petites"] += 1
            continue
        sommet = v[int(np.argmax(v[:, 1]))]
        porte_feu = any(math.hypot(-sommet[2] - xm, sommet[0]) < DETAIL_TETE_MAT[0] and abs(sommet[1] - zm) < DETAIL_TETE_MAT[1] for xm, zm in mats)
        if (abs(axes[1, 2]) >= 0.5 and not porte_feu) or (abs(axes[1, 2]) < 0.5 and e1 < DETAIL_LONG_MINI):
            garder[idx] = False
            compte["fines"] += 1
        elif len(idx) > 8:
            garder[idx] = False
            groupes, n = np.unique(soupe.groupe[idx], return_counts=True)
            prismes.append(_prisme(centre, axes, bas, haut, int(groupes[int(np.argmax(n))]), soupe.uv[idx].reshape(-1, 2).mean(axis=0), soupe.couleurs[idx].reshape(-1, 4).mean(axis=0)))
            compte["prismes"] += 1
    reste = soupe.extraire(garder)
    if prismes:
        tout = [reste, *prismes]
        reste = Soupe(np.concatenate([s.positions for s in tout]), np.concatenate([s.normales for s in tout]), np.concatenate([s.uv for s in tout]),
                      np.concatenate([s.couleurs for s in tout]), np.concatenate([s.groupe for s in tout]))
    rapport.dire(f"petits détails (sous {petit:.2f} m, fins sous {fin:.2f} m) : {compte['petites']} petites pièces et {compte['fines']} pièces fines retirées, {compte['prismes']} ramenées à un prisme ; "
                 f"{len(soupe)} → {len(reste)} triangles")
    return reste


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

# 0.26.0 : matériaux de fenêtres, jamais fusionnés : Phileas les éclaire la nuit par leur nom (modele_tiers.gd, MOTS_FENETRE).
MOTS_FENETRE = ("window", "glass", "vitr", "fenetre", "sabord", "hublot")


def _est_fenetre(materiau: Materiau) -> bool:
    return any(mot in materiau.nom.lower() for mot in MOTS_FENETRE)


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
        if m.texture is None and m.alpha == "OPAQUE" and not _est_fenetre(m):
            groupe = 1 if m.double_face else 0
            fusionnes.add(o.materiau)
            soupes.append(sc.soupe_objet(o, groupe, m.couleur))
        else:
            if o.materiau not in gardes:
                gardes[o.materiau] = len(materiaux)
                materiaux.append(Materiau(m.nom, m.couleur, m.texture, m.rugosite, m.metal, m.alpha, m.seuil_alpha,
                                          m.double_face))
            soupes.append(sc.soupe_objet(o, gardes[o.materiau], (1.0, 1.0, 1.0, 1.0)))
    soupe = sc.normales_accordees(sc.sans_degeneres(sc.concatener(soupes)))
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

def diametre_marque(L_OA: float) -> float:
    """m, diamètre d'une marque : même règle que navire_3d.gd, diametre_marque."""
    return 0.6 * min(L_OA / 20.0, 1.0) + 0.4 * min(max((L_OA - 20.0) / 80.0, 0.0), 1.0)


def hauteur_marques(L_OA: float, n: int) -> float:
    """m de drisse pour `n` marques rondes, 1,5 m entre elles (RIPAM, annexe I § 6 ; à l'échelle sous 20 m, comme modele_tiers.gd)."""
    return n * diametre_marque(L_OA) + (n - 1) * 1.5 * min(L_OA / 20.0, 1.0)


def tetes_annexe_1(fiche: dict, mats: tuple[tuple[float, float], ...], rapport: Rapport) -> tuple[tuple[float, float], ...]:
    """Places [x, z] des feux de mât, d'après les têtes de mât du modèle (`mats`), mises en conformité avec l'annexe I du RIPAM ; une tête qui change demande un mât
    ajouté ou prolongé (reperer_points). Le feu de mât avant qui doit monter ou avancer passe sur le toit de la timonerie, à l'aplomb des yeux : rien n'est ajouté
    devant les vitres, et le navire conduit ne le montre pas (passerelle_du_modele) ; le feu de mât arrière recule du reste."""
    L, B, passerelle = fiche["L_OA"], fiche["B"], fiche["passerelle"]
    coque, etrave, x_oeil = float(passerelle["franc_bord"]), 0.5 * L, float(passerelle["x"])
    grand = L >= 50.0
    (x_av, z_av), (x_ar, z_ar) = mats[0], mats[-1]
    # Annexe I 2 a i : 20 m et plus, 6 m au moins au-dessus de la coque, ou la largeur si elle passe 6 m, sans devoir passer 12 m ; 2 a iii : 2,5 m au-dessus du plat-bord sous 20 m.
    z_av = max(z_av, coque + (max(6.0, min(B, 12.0)) if L >= 20.0 else 2.5))
    # Annexe I 2 i ii : feu le plus bas de la colonne (feux_sur_mats : 4 ou 3 feux sous la tête) à 4 m au moins au-dessus de la coque ; 2 m au-dessus du plat-bord sous 20 m.
    colonne = coque + (4.0 if L >= 20.0 else 2.0) + ((2.0 * 4) if grand else (1.0 * 3))
    if not grand or len(mats) < 2:
        return ((x_av, max(z_av, colonne)),)
    ecart = min(0.5 * L, 100.0)                                         # annexe I 3 a : entre les feux de mât, la moitié de la longueur, 100 m au plus exigés
    if z_av > mats[0][1] or etrave - x_av > 0.25 * L or (x_av - x_ar < ecart and x_av < x_oeil):
        if etrave - x_oeil <= 0.25 * L:                                 # annexe I 3 a : feu avant à un quart de la longueur de l'étrave au plus
            x_av = x_oeil
        else:
            x_av = max(x_av, etrave - 0.25 * L)
            rapport.alerter("feux : feu de mât avant monté ou avancé sur l'avant de la timonerie, dans le champ des vitres")
    x_ar = min(x_ar, x_av - ecart)
    return ((x_av, z_av), (x_ar, max(z_ar, z_av + 4.5, colonne)))      # annexe I 2 a ii : feu de mât arrière 4,5 m au moins plus haut que l'avant


def support(pied: tuple[float, float, float], bout: tuple[float, float, float], cote: float) -> Soupe:
    """Mât (vertical) ou bras (transversal) ajouté au modèle, de `pied` à `bout` (repère navire, m), de section carrée de côté `cote`."""
    axe = 2 if abs(bout[2] - pied[2]) >= abs(bout[1] - pied[1]) else 1
    a, b = (pied, bout) if bout[axe] >= pied[axe] else (bout, pied)
    axes = np.eye(3)[:, [0, 2, 1]] if axe == 2 else np.eye(3)[:, [1, 2, 0]]     # colonnes : les deux petits axes, puis le grand (modèle : X = y navire, Y = z, Z = −x)
    demi = 0.5 * cote
    return _prisme(np.array([a[1], a[2], -a[0]]), axes, np.array([-demi, -demi, 0.0]), np.array([demi, demi, b[axe] - a[axe]]), 0, np.zeros(2), np.array(COULEUR_SUPPORT))


def feux_sur_mats(fiche: dict, mats: tuple[tuple[float, float], ...]) -> dict[str, tuple[float, float, float]]:
    """0.26.0 : feux portés par les mâts du modèle reçu (places [x, z] de tetes_annexe_1, de l'avant vers l'arrière), à la place des positions publiées, faites pour
    notre gabarit : feux de mât aux têtes ; colonne de signalisation et feux de pêche descendant du grand mât, de part et d'autre (écart de 2 m ; 1 m sous
    50 m, ESTIME : l'annexe I 2 i ii en demande 2 dès 20 m, le mât de ces modèles n'a pas la place)."""
    avant, grand = mats[0], mats[-1]
    pas = 2.0 if fiche["L_OA"] >= 50.0 else 1.0
    cote = 0.5 if fiche["L_OA"] >= 50.0 else 0.25
    places = {"mat_avant": (avant[0], 0.0, avant[1])}
    if len(mats) > 1:
        places["mat_arriere"] = (grand[0], 0.0, grand[1])
    for k, nom in enumerate(("rouge_1", "blanc_2", "rouge_3", "rouge_4")):
        places[nom] = (grand[0], cote, grand[1] - pas * (k + 1))
    for nom in ("peche_vert", "peche_rouge"):
        places[nom] = (grand[0], -cote, grand[1] - pas)
    places["peche_blanc"] = (grand[0], -cote, grand[1] - 2.0 * pas)
    return places


def reperer_points(soupe: Soupe, fiche: dict, passerelle_remplacee: dict | None, rapport: Rapport,
                   mats: tuple[tuple[float, float], ...] = ()) -> tuple[dict, list[Soupe]]:
    """Points des feux (feux_navire.py) et de la drisse des marques sur le modèle (repère navire, m), et mâts et bras ajoutés pour les porter (soupes, dans l'ordre
    de « supports »). `mats` : têtes de mât du modèle, qui portent les feux (tetes_annexe_1, feux_sur_mats) ; un feu qui ne tient à rien en est rapproché : jamais
    plus de POTEAU_MAX de poteau sous lui."""
    p = soupe.positions
    feux = []
    supports: list[dict] = []
    soupes: list[Soupe] = []
    tetes = tetes_annexe_1(fiche, mats, rapport) if mats else ()
    passerelle = fiche.get("passerelle")
    franc_bord = float(passerelle["franc_bord"]) if passerelle else 0.0
    pont_mini = PONT_MINI * franc_bord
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

    def ajouter(feu: str, pied: tuple[float, float, float], bout: tuple[float, float, float], cote: float) -> None:
        nonlocal p
        soupes.append(support(pied, bout, cote))
        supports.append({"feu": feu, "pied": [round(v, 3) for v in pied], "bout": [round(v, 3) for v in bout], "cote": round(cote, 3)})
        p = np.concatenate([p, soupes[-1].positions])                  # le feu tient à son support, la colonne à son mât

    def sommet(x: float) -> float:
        """Plus haut point du modèle sur les verticales à DEGAGEMENT_MAT au plus de l'axe (x, 0), au pas de 1 m."""
        pas = np.arange(-DEGAGEMENT_MAT, DEGAGEMENT_MAT + 0.5, 1.0)
        return max((float(h.max()) for dx in pas for dy in pas if len(h := verticale(x + dx, dy))), default=-math.inf)

    # Mât arrière ajouté : reculé hors de tout volume (cheminée, rouf), puis son feu monté au-dessus du volume contigu qui le précède (annexe I 2 f i : au-dessus
    # et dégagé de toute obstruction) ; reculer garde 3 a, monter garde 2 a ii.
    if len(tetes) > 1 and tuple(tetes[-1]) != tuple(mats[-1]):
        x, z = tetes[-1]
        pied = sous(x, 0.0, z)
        while pied is not None and sommet(x) > pied + CAMBRURE_PONT and x > -0.5 * fiche["L_OA"]:
            x -= 0.5
            pied = sous(x, 0.0, z)
        if x != tetes[-1][0] and pied is not None:
            haut, xk = -math.inf, x + 0.5
            while (s := sommet(xk)) > pied + CAMBRURE_PONT:
                haut, xk = max(haut, s), xk + 0.5
            z = max(z, haut + DEGAGEMENT_FEU)
            rapport.dire(f"feux : mat_arriere reculé de {tetes[-1][0]:.1f} à {x:.1f} m, hors du volume du modèle (sommet {haut:.1f} m) ; feu à z = {z:.1f} m (annexe I 2 f i)")
            tetes = (*tetes[:-1], (x, z))
    sur_mats = feux_sur_mats(fiche, tetes) if mats else {}

    # Mât prolongé (tête montée) ou ajouté (tête déplacée, du pont au-dessous) pour un feu de mât que l'annexe I met ailleurs qu'à la tête du modèle.
    for nom, (xm, zm), (x, z) in zip(("mat_avant", "mat_arriere"), (mats[0], mats[-1]) if mats else (), tetes):
        if (x, z) != (xm, zm):
            pied = zm if x == xm else sous(x, 0.0, z)
            if pied is None:
                rapport.alerter(f"feux : {nom} à {x:.1f} m, rien du modèle au-dessous : mât ajouté depuis la coque")
                pied = franc_bord
            ajouter(nom, (x, 0.0, pied), (x, 0.0, z), min(max((z - pied) / ELANCEMENT_MAT, 0.15), 0.6))
            rapport.dire(f"feux : {nom} à x = {x:.1f} m, z = {z:.1f} m (tête du modèle : {xm:.1f} m, {zm:.1f} m), mât de {z - pied:.1f} m ajouté (annexe I 2 a, 2 i, 3 a)")

    def poser_cote(x: float, y: float, z: float) -> tuple[float, float, tuple[float, float] | None, float | None]:
        """Feu de côté sur le modèle (RIPAM, annexe I : 3 b, au bord ou près du bord ; 2 g, aux trois quarts au plus de la hauteur du feu de mât avant au-dessus de la coque) : de l'extérieur vers l'axe,
        sur les trois cinquièmes extérieurs de chaque bord, contre le premier flanc qui monte jusqu'à lui ; s'il n'y a pas de flanc, seulement un pont, plus ou moins bombé : au bord du pont, 0,3 m au-dessus.
        Flanc à plus de PRES_DU_BORDE en dedans du bord : feu au bord, sur un bras ajouté depuis ce que le modèle offre à sa hauteur, sinon au bord du pont. Rend y, z, le pied du bras (y, z) et la demi-largeur du modèle à cette abscisse."""
        z = min(z, franc_bord + 0.75 * (tetes[0][1] - franc_bord))
        debut = max(abs(y), 0.5 * fiche["B"] + 0.5)
        tranche = []
        for k in range(int((debut - 0.2 * fiche["B"]) / 0.25) + 1):
            yk = debut - 0.25 * k
            hits = verticale(x, math.copysign(yk, y))
            if len(hits) and hits[-1] > 0.0:
                tranche.append((yk, float(hits[-1])))
        if not tranche:
            return y, z, None, None
        y_bord = tranche[0][0]
        h_bord = max(h for _, h in tranche[:2])                        # le livet, pas une saillie mince au premier échantillon
        h_max = max(h for _, h in tranche)
        if h_max < h_bord + FLANC_MINI:
            return math.copysign(y_bord, y), min(z, h_bord + 0.3), None, y_bord
        hauteur = min(z, h_max)
        montent = [yk for yk, h in tranche if h >= hauteur - 0.3]

        def enferme(yk: float) -> bool:                                 # dans un volume à cette hauteur : un vrai flanc ; sinon, le dessous d'un aileron en surplomb
            hits = np.unique(np.round(verticale(x, math.copysign(yk, y)), 2))
            return int(np.sum(hits > hauteur)) % 2 == 1

        y_flanc = next((yk for yk in montent if enferme(yk)), montent[0])
        if y_bord - y_flanc <= PRES_DU_BORDE:
            return math.copysign(y_flanc + 0.25, y), hauteur, None, y_bord      # la verticale d'avant : contre le flanc, jamais dedans
        # Annexe I 3 b : flanc loin du bord. Bras au niveau du plancher de la passerelle quand le feu est plus haut (Phileas l'y pose sur un chandelier), sinon juste sous le feu.
        z_bras = min(hauteur - 0.4, float(passerelle["hauteur_oeil"]) - HAUTEUR_YEUX - 0.15)
        portees = []
        for dx in (-0.5, 0.0, 0.5):                                     # ESTIME : un aileron dont le bord tombe à l'abscisse du feu
            h = sc.lancer_vertical(p[:, :, [1, 0, 2]], z_bras, -(x + dx))     # transversale : ordonnées (y navire) où elle coupe le modèle
            h = np.abs(h[h * y > 0.0])
            portees.extend(float(v) for v in h[h <= y_bord + 0.5])
        if portees and 0.3 <= y_bord - max(portees) <= BRAS_FEU_COTE * fiche["B"] and z_bras > h_bord + 0.5:
            return math.copysign(y_bord, y), hauteur, (math.copysign(max(portees), y), z_bras), y_bord
        return math.copysign(y_bord, y), min(z, h_bord + 0.3), None, y_bord

    def pont_a(x: float, y: float, z: float) -> float | None:
        """Pont à l'abscisse x : le plus haut sous le feu s'il est assez haut (ni rampe, ni voûte, ni creux au ras de l'eau) ; sinon, juste au-dessus de lui, à moins de POTEAU_MOUILLAGE, épaisseur comprise."""
        hits = verticale(x, y)
        bas = hits[hits < z - 0.05]
        if len(bas) and float(bas.max()) >= pont_mini:
            return float(bas.max())
        haut = hits[(hits >= max(z - 0.05, pont_mini)) & (hits <= z + POTEAU_MOUILLAGE)]
        return float(haut[haut <= haut[0] + 1.5].max()) if len(haut) else None

    def poser_sur_le_pont(x: float, y: float, z: float) -> tuple[float, float | None]:
        """Feu de poupe ou de mouillage : le pont le plus proche de sa place publiée, vers le milieu d'abord (un quart de la longueur au plus) ; jamais dans le vide, en avant de l'étrave ou en arrière
        du tableau. Le feu y serait enfermé (dunette, roof) : à sa hauteur, contre la face du volume, côté extérieur. Rend (x, pont), pont None si le feu ne se pose sur rien."""
        sens = -math.copysign(0.5, x)

        def enferme(xk: float) -> bool:
            hits = np.unique(np.round(verticale(xk, y), 2))         # SketchUp écrit une face deux fois, une par côté
            return int(np.sum(hits > z)) % 2 == 1

        for k in range(int(0.5 * fiche["L_OA"]) + 1):
            for xk in ((x + sens * k, x - sens * k) if k else (x,)):
                s = pont_a(xk, y, z)
                if s is None:
                    continue
                if s <= z and enferme(xk):
                    while enferme(xk) and abs(xk) < 0.5 * fiche["L_OA"] + 1.0:
                        xk -= sens
                    return xk, None
                return xk, s
        return x, None

    # Feux de poupe et de mouillage d'un modèle à mâts : (x, z, posé sur un pont) ; mouillage arrière au plus bas ; avant au moins ECART_MOUILLAGES plus haut tant que son poteau
    # ne passe pas POTEAU_MOUILLAGE, et toujours à HAUTEUR_MOUILLAGE_AVANT au moins au-dessus de la coque (deux feux de mouillage : navire de 50 m et plus).
    sur_pont: dict[str, tuple[float, float, bool]] = {}
    if mats:
        publies = {f["nom"]: f for f in fiche["feux"]}
        poses = {nom: (*poser_sur_le_pont(float(publies[nom]["x"]), float(publies[nom]["y"]), float(publies[nom]["z"])), float(publies[nom]["z"]))
                 for nom in ("poupe", "mouillage_avant", "mouillage_arriere") if nom in publies}
        for nom, (xp, s, zp) in poses.items():
            hauteur = HAUTEUR_MOUILLAGE_ARRIERE if nom == "mouillage_arriere" else POTEAU_MAX
            # Un pont au-dessus de la place publiée : sur ce pont.
            sur_pont[nom] = (xp, zp, False) if s is None else (xp, s + hauteur if s > zp else min(zp, s + hauteur), True)
        if "mouillage_avant" in poses and "mouillage_arriere" in poses and poses["mouillage_avant"][1] is not None:
            xp, s, _ = poses["mouillage_avant"]
            voulu = max(sur_pont["mouillage_avant"][1], sur_pont["mouillage_arriere"][1] + ECART_MOUILLAGES)
            sur_pont["mouillage_avant"] = (xp, max(min(voulu, s + POTEAU_MOUILLAGE), franc_bord + HAUTEUR_MOUILLAGE_AVANT), True)
            if sur_pont["mouillage_avant"][1] - sur_pont["mouillage_arriere"][1] < ECART_MOUILLAGES - 1e-6:
                rapport.alerter(f"feux : mouillage avant à moins de {ECART_MOUILLAGES:g} m au-dessus de l'arrière, faute de place sur le modèle")

    for feu in fiche["feux"]:
        x, y, z = (float(v) for v in sur_mats.get(feu["nom"], (feu["x"], feu["y"], feu["z"])))
        borde = None
        pris = False                            # dans la coque ou une superstructure : remonté au-dessus de son toit
        sur_un_pont = False
        if mats and feu["nom"].startswith("cote_"):
            y, z, bras, borde = poser_cote(x, y, z)
            if bras is not None:
                ajouter(feu["nom"], (x, bras[0], bras[1]), (x, y, bras[1]), COTE_BRAS)
                rapport.dire(f"feux : {feu['nom']} au bordé, y = {y:.2f} m, sur un bras de {abs(y - bras[0]):.1f} m ajouté (annexe I 3 b)")
        elif feu["nom"] in sur_pont:
            x, z, sur_un_pont = sur_pont[feu["nom"]]
        elif mats and feu["nom"] not in sur_mats:
            s = sous(x, y, z)                   # ponts : posé sur ce qu'il y a dessous, si c'est un pont ou si rien du modèle ne le couvre
            pris = (s is None or s < pont_mini) and bool(np.any(verticale(x, y) > z))
            if not pris:
                if s is not None and z - s > POTEAU_MAX:
                    z = s + POTEAU_MAX
                sur_un_pont = True
        if not mats and not feu["nom"].startswith("cote_") and dedans(x, y, z):
            r = RAYON_SUPERSTRUCTURE
            pris = all(dedans(x + dx, y + dy, z) for dx, dy in ((r, 0), (-r, 0), (0, r), (0, -r)))
        if pris:
            hits = verticale(x, y)
            dessus = hits[hits > z]
            toit_feu = float(dessus[0])
            toit_feu = float(dessus[dessus <= toit_feu + 1.0].max())     # épaisseur du toit
            z = toit_feu + RELEVE_FEU
        point = np.array([y, z, -x])
        distance = sc.distance_min(p, point)
        s = sous(x, y, z)
        tient = bool(distance <= TENUE_FEU) and not sur_un_pont         # un feu posé sur un pont, même tout près d'un sommet, a son poteau (Phileas) : il ne flotte pas au-dessus
        if mats and feu["nom"].startswith("cote_") and s is not None and z - s > POTEAU_MAX:
            tient = True                                                # jamais de grand poteau sous un feu de côté
        entree = {"nom": feu["nom"], "x": round(x, 3), "y": round(y, 3), "z": round(z, 3),
                  "z_publie": float(feu["z"]), "releve": pris, "tient": tient,
                  "sous": None if s is None else round(s, 3)}
        if mats:
            entree.update(x_modele=round(x, 3), y_modele=round(y, 3))
        if borde is not None:
            entree["borde"] = round(borde, 3)                           # annexe I 3 b : demi-largeur du modèle à l'abscisse du feu de côté
        feux.append(entree)
        if pris:
            rapport.dire(f"feux : {feu['nom']} pris dans une superstructure du modèle, dessiné à {z:.1f} m "
                         f"(publié {feu['z']:.1f} m)")
    marques = None
    mat = next((f for f in feux if f["nom"] == "mat_avant"), None)
    if mat is not None:
        decalage = DECALAGE_DRISSE if not mats or fiche["L_OA"] >= 50.0 else 0.5
        x, y = mat["x"], mat["y"] + decalage
        haut = mat["z"] - 1.0
        s = sous(x, y, haut)
        if mats:                                # sous la tête d'un mât du modèle, à tribord, sinon à bâbord, plus ou moins loin : le mât avant, sinon le grand mât, là où trois marques (échoué) tiennent ; sinon, là où il y a le plus de place

            def libre(place: tuple[float, float, float]) -> float:
                surface = sous(place[0], place[2], place[1] - 1.0)
                return place[1] - 1.0 - (surface if surface is not None else 0.0)

            places = [(xm, zm, signe * k * decalage) for xm, zm in mats for k in (1, 2, 3) for signe in (1.0, -1.0) if k * decalage <= 0.25 * fiche["B"]]
            x, z_tete, y = next((p for p in places if libre(p) >= hauteur_marques(fiche["L_OA"], 3)), max(places, key=libre))
            haut = z_tete - 1.0
            s = sous(x, y, haut)
        elif s is not None:
            haut = max(haut, s + 0.3 + hauteur_marques(fiche["L_OA"], 4))
        marques = {"x": round(x, 3), "y": round(y, 3), "haut": round(haut, 3), "z_vergue": round(haut + 0.4, 3),
                   "sous": None if s is None else round(s, 3), "y_mat": round(mat["y"], 3)}
    seuls = [f["nom"] for f in feux if not f["tient"]]
    rapport.dire(f"feux : {len(feux)} points repérés ; {len(seuls)} ne tiennent à rien du modèle (poteau ou bras "
                 f"dessiné par Phileas) : {', '.join(seuls) if seuls else 'aucun'}")
    return {"feux": feux, "marques": marques, "supports": supports}, soupes


# --- Import complet -------------------------------------------------------------------------------------------------

def importer(navire: str, fichier: Path, options: Options) -> dict[str, Any]:
    """Chaîne complète, aux options de la recette du navire (options_recette) ; rend le manifeste écrit (et ses chemins sous « fichiers »)."""
    debut = time.perf_counter()
    rapport = Rapport()
    try:
        fiche = fiche_navire(navire)
    except (ErreurBibliotheque, FileNotFoundError, OSError) as e:
        raise ErreurImport(f"navire {navire} : {e}") from e
    dossier = Path(options.sortie)
    source = lire_source(Path(options.dossier_source))
    fichier = Path(fichier)
    if not fichier.exists():
        raise ErreurImport(f"{fichier} introuvable")
    if fichier.resolve() == (dossier / FICHIER_GLB).resolve():
        raise ErreurImport(f"le fichier reçu ne peut pas s'appeler {FICHIER_GLB} (nom de la sortie)")
    if not source:
        rapport.alerter(f"{FICHIER_SOURCE} absent dans {options.dossier_source} : titre, auteur, lien, licence à noter")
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
    if options.faces_retournees:
        faces_sans_jumelle(scene, rapport)
    if options.repeindre_zones:
        repeindre_zones(scene, options.repeindre_zones, rapport)
    if options.conteneurs:
        repeindre_conteneurs(scene, options.conteneurs, rapport)
    preparer_materiaux(scene, options, rapport)
    passerelle = fiche.get("passerelle")
    remplacer = options.passerelle == "remplacer" or (options.passerelle == "auto" and passerelle is not None)
    if remplacer and passerelle is None:
        raise ErreurImport(f"{navire} : pas de [postes_de_vue] dans navire.toml, passerelle impossible à remplacer")
    separer = options.passerelle == "separer" and passerelle is not None
    boite = None
    retires_passerelle = 0
    if remplacer or separer:
        boite = boite_passerelle(passerelle)
        if options.haut_passerelle is not None:
            boite["z1"] = float(options.haut_passerelle)
        if separer and fiche["L_OA"] < 50.0:
            boite["z0_avant"] = boite["plancher"] + 0.5        # petit navire : le pont avant, juste sous l'allège, reste ; on le voit par les vitres
            boite["x_facade"] = passerelle["x"] + FACADE_OEIL
            boite["y_mur"] = passerelle["y_aileron"] + 0.6
    if remplacer:
        retires_passerelle = retirer_passerelle(scene, boite, rapport)
    soupe, materiaux, stats_mat = lots_sortie(scene, rapport)
    if options.retirer_pieces:
        soupe = retirer_pieces(soupe, materiaux, options.retirer_pieces, options.retirer_pieces_matiere, rapport)
    if options.details == "simplifier":
        soupe = simplifier_details(soupe, fiche, materiaux, options.mats, rapport)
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
    base_lod = options.distances_lod or DISTANCES_LOD
    distances = list(base_lod) + [base_lod[-1] * 4.0 ** k for k in range(1, len(niveaux))]
    bornes = [0.0] + [k * L for k in distances[:len(niveaux) - 1]] + [0.0]
    lod = []
    for i, (s, maille) in enumerate(niveaux):
        lod.append({"noeud": f"LOD{i}", "triangles": len(s), "maille": round(maille, 4), "debut": round(bornes[i], 1),
                    "fin": round(bornes[i + 1], 1)})
    rapport.dire("niveaux de détail : " + " ; ".join(
        f"{d['noeud']} {d['triangles']} triangles" + (f" (maille {d['maille']:.2f} m)" if d["maille"] else "")
        + f", {d['debut']:.0f} à {('%.0f m' % d['fin']) if d['fin'] else '∞'}" for d in lod)
        + f" ({t_lod:.1f} s)")
    points, soupes_supports = reperer_points(lod0, fiche, boite if remplacer else None, rapport, options.mats)
    # Mâts et bras ajoutés : au LOD0 seul. Sur la passerelle (dans la longueur de notre timonerie, au-dessus de son plancher), ils partent avec elle sur le navire conduit.
    # shortcut: les LOD lointains n'ont pas ces supports (invisibles au-delà de 15 L_OA) ; les ajouter avant la décimation si un LOD proche est demandé.
    for s in points["supports"]:
        s["passerelle"] = bool(separer and boite["x0"] <= s["pied"][0] <= boite["x1"] and s["pied"][2] >= boite["z0"])
    supports_passerelle = [s for s, d in zip(soupes_supports, points["supports"]) if d["passerelle"]]
    supports_modele = [s for s, d in zip(soupes_supports, points["supports"]) if not d["passerelle"]]
    # Écriture.
    dossier.mkdir(parents=True, exist_ok=True)
    noeud_points = NoeudEcrit("Points", enfants=[NoeudEcrit(f"feu_{f['nom']}", translation=(f["y"], f["z"], -f["x"]))
                                                 for f in points["feux"]])
    if points["marques"]:
        m = points["marques"]
        noeud_points.enfants.append(NoeudEcrit("marques", translation=(m["y"], m["haut"], -m["x"])))
    noeuds_lod = [NoeudEcrit(d["noeud"], lots=lots_glb(s, materiaux)) for d, (s, _) in zip(lod[1:], niveaux[1:])]
    if separer:
        lod0 = decouper_boite(lod0, boite)
        dedans = passerelle_du_modele(lod0, boite, float(passerelle["x"]))
        retires_passerelle = int(dedans.sum())
        rapport.dire(f"passerelle : {retires_passerelle} triangles à part dans le LOD0 (nœud {NOEUD_PASSERELLE}), montrés au trafic, retirés sur le navire conduit")
        noeuds_lod.insert(0, NoeudEcrit(lod[0]["noeud"], lots=lots_glb(sc.concatener([lod0.extraire(~dedans), *supports_modele]), materiaux),
                                        enfants=[NoeudEcrit(NOEUD_PASSERELLE, lots=lots_glb(sc.concatener([lod0.extraire(dedans), *supports_passerelle]), materiaux))]))
    else:
        noeuds_lod.insert(0, NoeudEcrit(lod[0]["noeud"], lots=lots_glb(sc.concatener([lod0, *supports_modele]), materiaux)))
    racine = NoeudEcrit("ModeleTiers", enfants=noeuds_lod + [noeud_points])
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
        # B = largeur mesurée du modèle posé (B_modele x facteur en X), pas celle de la fiche : Phileas étire le modèle de B_fiche / B_manifeste (modele_tiers.gd).
        "navire": {**{k: fiche[k] for k in ("L_OA", "Lpp", "d")}, "B": echelle["B_modele"] * echelle["facteurs"][0]},
        "repere": "X tribord, Y haut, Z arrière (étrave vers −Z) ; origine au milieu de Lpp, plan diamétral, flottaison",
        "transformations": {"format_source": scene.format, "unite_source": scene.unite, **orientation,
                            "rotation_orientation": [[round(float(v), 9) for v in ligne] for ligne in matrice[:3, :3]],
                            "echelle": echelle, "flottaison": flottaison},
        "nettoyage": {"retires": retires, "cameras": scene.cameras, "lumieres": scene.lumieres},
        "passerelle": {"remplacee": bool(remplacer), "separee": bool(separer), "boite": boite, "triangles_retires": retires_passerelle},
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
    ecrire_fichier(dossier / FICHIER_MANIFESTE, (texte + "\n").encode("utf-8"))
    manifeste["fichiers"] = {"glb": str(dossier / FICHIER_GLB), "manifeste": str(dossier / FICHIER_MANIFESTE)}
    return manifeste


# 0.26.0 : consoles de passerelle (modeles_tiers/passerelles/<nom>/<nom>.zip → console.glb). Repère de sortie : X tribord, Y haut, façade côté
# vitres à Z = 0, officier vers +Z, plancher à Y = 0, axe au milieu de la largeur. Écrans éteints (règle 4 : aucune image inventée), jamais nos instruments.
# `vers_vitres` : axe du fichier tourné vers les vitres ; `sol` : m au-dessus du bas du fichier, tout objet plus bas est retiré (tapis, platines) ;
# `garder_x`, `garder_z` : bornes du centre des objets, en m du fichier (`garder_z` : depuis la façade), hors desquelles un objet est retiré ;
# `retirer_boites` : (x min, x max, z min, z max) du centre des objets à retirer (sièges des ailes) ;
# `ecrans` : images d'origine des écrans et afficheurs (captures d'écran, cadrans figés), remplacées par ECRAN_ETEINT ;
# `source` : console d'origine, si ce n'est pas `<nom>` ; `troncons_z` : (z min, z max) du fichier, en m : pupitre coupé à ces tronçons, mis bout à bout (garder_troncons) ;
# `retirer_pieces` : boîtes (x0, x1, y0, y1, z0, z1) du repère navire autour de la console posée (x avant = −Z, y = X, z = Y), en m : pièces unies (lot `couleurs`) retirées (retirer_pieces).
ECRANS_INS = ("texture.png", "texture_0.png", "texture_1.png", "texture_2.png", "texture_3.png", "texture_4.png", "texture_5.png", "texture_6.png",
              "NavionicsChart.jpg", "Navionics_20Platinum_201_small.jpg")
# Écran éteint : verre noir, un peu brillant, sans émission, simple face (sens de la face d'origine, comme le boîtier dessous) ; « vitre » dans le nom le garde hors de la fusion des unis. ESTIME : à l'œil.
ECRAN_ETEINT = Materiau("vitre_ecran", (0.01, 0.01, 0.012, 1.0), rugosite=0.15, metal=0.0)
# Souris de l'INS (3 600 triangles chacune, ses deux côtés : gris Color_003 dehors, blanc Color_000 ou material_0 dedans) : la décimation à 30 000 triangles en croise les côtés,
# le blanc de l'intérieur ressort en éclat. Retirées. Boîtes : boîte de chaque souris dans la console importée, à 5 mm près.
SOURIS_INS = tuple((-0.83, -0.725, y0, y1, 0.49, 0.535) for y0, y1 in ((1.27, 1.345), (1.955, 2.03), (-0.745, -0.675), (-1.575, -1.505)))
# Tasses de SDS2 (mug_quarter, __Ivory_1, quatre quarts fermés, 96 triangles, et leur anse, 30 ou 60 triangles) : la décimation les ouvre (30 arêtes de bord), le blanc paraît en croissant
# sur le plateau (capture d'ETDEL du 27/11/2026). Retirées, comme les souris. Boîtes : boîte de chaque tasse dans la console importée, à 5 mm près.
TASSES_SDS2 = tuple((-z1, -z0, x0, x1, 1.025, 1.135) for x0, x1, z0, z1 in
                    ((0.545, 0.665, 0.895, 0.985), (-0.385, -0.27, 1.325, 1.415), (-5.79, -5.675, 1.845, 1.935), (-3.185, -3.065, 1.205, 1.295)))
SOURIS_INS_COURT = tuple((-0.83, -0.725, y0, y1, 0.49, 0.535) for y0, y1 in ((-0.905, -0.835), (-0.065, 0.005), (0.595, 0.665), (1.285, 1.355)))
CONSOLES = {
    # Le pupitre seul (ETDEL, 07/11/2026 : on ne garde que le pupitre de commande avant) : retirés, tous les sièges, petit pupitre arrière, bibliothèque.
    "ships_driving_systems_2": {"vers_vitres": "+Z", "sol": 0.06, "garder_z": (-2.9, 0.0),
                                "retirer_boites": ((33.2, 35.6, -5.6, -4.1), (24.7, 27.0, -5.6, -4.1), (28.55, 29.45, -4.95, -3.9), (30.6, 31.55, -4.95, -3.9)),
                                # Matière par défaut de SketchUp (blanche) sur les joues du pupitre central : même sombre que le reste.
                                "recolorer": ({"motif": "material_2", "couleur": "#12161c"},),
                                # Cadrans du compte-tours (Beige_2, Redwood_1) : afficheurs rétroéclairés, figés sur une valeur.
                                "ecrans": ("texture.png", "texture_0.png", "_0011_1_.png", "EnginePanelSI_1_.png", "_20100623023551_AIS_Manche_Est_1_.png",
                                           "scu-image_1_.jpg", "radar-screen-small_1_.jpg", "boats-colour-radar-systems-104628_1_.jpg", "controls-small_1_.jpg",
                                           "__DarkGoldenrod_1.JPG", "__Beige_2.jpg", "__Redwood_1.jpg"),
                                "retirer_pieces": TASSES_SDS2},
    # Le pupitre seul : sièges (x > 2,05 m du fichier) et tapis retirés.
    "integrated_navigation_system": {"vers_vitres": "-X", "sol": 0.02, "garder_x": (-0.5, 2.05), "ecrans": ECRANS_INS,
                                     # Cinquième souris : sur l'aile bâbord du pupitre, plus en arrière que les autres (x −2,87 à −2,80 m, z 0,95 à 1,03 m de la console).
                                     "retirer_pieces": SOURIS_INS + ((-1.04, -0.945, -2.875, -2.795, 0.49, 0.535),)},
    # ETDEL, 07/11/2026 : sur un petit navire, la timonerie reste à sa taille et c'est le pupitre qu'on coupe : ses deux parties droites, sans les ailes ni l'avancée du milieu (3,4 m de large).
    "integrated_navigation_system_court": {"source": "integrated_navigation_system", "vers_vitres": "-X", "sol": 0.02, "garder_x": (-0.5, 2.05), "troncons_z": ((-7.65, -5.95), (-4.6, -2.9)), "ecrans": ECRANS_INS,
                                           "retirer_pieces": SOURIS_INS_COURT},
}
TRIANGLES_CONSOLE = 30000


def tranche_objet(o: Objet, axe: int, mini: float, maxi: float) -> Objet | None:
    """Objet réduit à la tranche mini ≤ coordonnée ≤ maxi de l'axe `axe` : triangles à cheval coupés aux plans, attributs interpolés. None s'il n'en reste rien."""
    from dataclasses import replace
    attributs = [a for a in (o.positions, o.normales, o.uv, o.couleurs) if a is not None]
    m = np.hstack(attributs)
    c = o.positions[o.triangles][:, :, axe]
    entiers = ((c >= mini) & (c <= maxi)).all(axis=1)
    a_cheval = ~entiers & ~((c < mini).all(axis=1) | (c > maxi).all(axis=1))
    triangles = [o.triangles[entiers]]
    ajouts: list[np.ndarray] = []
    for tri in o.triangles[a_cheval]:
        poly = [m[i] for i in tri]
        for signe, borne in ((1.0, mini), (-1.0, maxi)):
            sortie = []
            for k, p in enumerate(poly):
                q = poly[(k + 1) % len(poly)]
                dp, dq = signe * (p[axe] - borne), signe * (q[axe] - borne)
                if dp >= 0.0:
                    sortie.append(p)
                if dp * dq < 0.0:
                    sortie.append(p + (q - p) * dp / (dp - dq))
            poly = sortie
            if not poly:
                break
        depart = len(m) + len(ajouts)
        ajouts.extend(poly)
        if len(poly) >= 3:
            triangles.append(np.array([[depart, depart + k, depart + k + 1] for k in range(1, len(poly) - 1)], dtype=np.int64))
    triangles = np.concatenate(triangles)
    if not len(triangles):
        return None
    m = np.vstack([m, np.array(ajouts)]) if ajouts else m
    morceaux = np.split(m, np.cumsum([a.shape[1] for a in attributs])[:-1], axis=1)
    noms = [n for n, a in (("positions", o.positions), ("normales", o.normales), ("uv", o.uv), ("couleurs", o.couleurs)) if a is not None]
    return replace(o, triangles=triangles, **dict(zip(noms, morceaux)))


def _enveloppe(points: np.ndarray) -> np.ndarray:
    """Enveloppe convexe de points du plan, dans l'ordre (chaîne monotone)."""
    p = sorted({(round(float(a), 5), round(float(b), 5)) for a, b in points})

    def moitie(suite: list) -> list:
        h: list = []
        for q in suite:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 0.0:
                h.pop()
            h.append(q)
        return h[:-1]

    return np.array(moitie(p) + moitie(p[::-1]))


def garder_troncons(scene: Scene3D, troncons: tuple[tuple[float, float], ...]) -> float:
    """Pupitre droit raccourci (axe Z du fichier le long de sa largeur) : seuls les `troncons` sont gardés, mis bout à bout à partir du premier ; ses deux bouts sont fermés par une joue, à la forme de la coupe. Rend sa largeur."""
    objets = []
    debut = position = troncons[0][0]
    for mini, maxi in troncons:
        for o in scene.objets:
            morceau = tranche_objet(o, 2, mini, maxi) if len(o.triangles) else None
            if morceau is not None:
                morceau.positions = morceau.positions + np.array([0.0, 0.0, position - mini])
                objets.append(morceau)
        position += maxi - mini
    scene.materiaux.append(Materiau("joue_pupitre", (0.012, 0.015, 0.019, 1.0), rugosite=0.6, double_face=True))
    for plan in (debut, position):
        coupe = sc.sommets_utiles(objets)
        contour = _enveloppe(coupe[np.abs(coupe[:, 2] - plan) < 1e-6][:, :2])
        positions = np.column_stack([contour, np.full(len(contour), plan)])
        triangles = np.array([[0, k, k + 1] for k in range(1, len(contour) - 1)], dtype=np.int64)
        objets.append(Objet(nom="joue", nom_maillage="joue", positions=positions, triangles=triangles, materiau=len(scene.materiaux) - 1))
    scene.objets = objets
    return position - debut


# Même plan : normales à 0,8° (cos 0,9999) et 1 mm ; mêmes sommets : au mm. ESTIME : précision des sommets d'un modèle SketchUp (mm), écarts mesurés nuls sur les images posées sur le boîtier.
def _du_plan(s: Soupe, n: np.ndarray, distance: float) -> np.ndarray:
    nf, _ = sc.normales_faces(s.positions)
    return (nf @ n > 0.9999) & (np.abs(s.positions.mean(axis=1) @ n - distance) < 1e-3)


def _dedans(points: np.ndarray, tri: np.ndarray) -> np.ndarray:
    """Points (k, 3) dans un au moins des triangles coplanaires `tri` (e, 3, 3)."""
    a, v0, v1 = tri[:, 0], tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    d00, d01, d11 = (np.einsum("ij,ij->i", u, w) for u, w in ((v0, v0), (v0, v1), (v1, v1)))
    w = points[:, None, :] - a[None]
    d20, d21 = np.einsum("kej,ej->ke", w, v0), np.einsum("kej,ej->ke", w, v1)
    den = d00 * d11 - d01 ** 2
    bv, bw = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
    return ((bv > -1e-9) & (bw > -1e-9) & (bv + bw < 1 + 1e-9)).any(axis=1)


def ecrans_vers_l_officier(s: Soupe, ecran: int, rapport: Rapport) -> Soupe:
    """Écrans écrits seulement de dos (normale vers les vitres ou le bas, sans écran du sens contraire sur eux) retournés vers l'officier : en simple face,
    ils seraient invisibles (deux afficheurs de l'aile bâbord de l'INS)."""
    p = s.positions
    nf, _ = sc.normales_faces(p)
    c = p.mean(axis=1)
    e = np.flatnonzero(s.groupe == ecran)
    retourner = []
    for i in e[nf[e] @ np.array([0.0, math.sqrt(0.5), math.sqrt(0.5)]) < 0.0]:      # vers l'officier : +Y (haut) et +Z (arrière)
        recto = e[(nf[e] @ nf[i] < -0.9999) & (np.abs(c[e] @ nf[i] - c[i] @ nf[i]) < 1e-3)]
        if not len(recto) or not _dedans(c[i:i + 1], p[recto])[0]:
            retourner.append(i)
    if retourner:
        r = np.array(retourner)
        for a in (s.positions, s.normales, s.uv, s.couleurs):
            a[r] = a[r][:, ::-1]
        s.normales[r] = -s.normales[r]
    rapport.dire(f"écrans : {len(retourner)} triangles d'écran écrits seulement de dos, retournés vers l'officier")
    return s


def sous_les_ecrans(s: Soupe, ecran: int, rapport: Rapport) -> tuple[Soupe, Soupe]:
    """Faces d'une autre matière dans le plan d'un écran (lot `ecran`) et du même sens, découpées au bord de l'écran, leur part dessous retirée : l'image d'écran
    est posée sur la face du boîtier dans le modèle reçu, les deux se battaient au rendu. Rend (le reste, les faces des plans d'écran dans les deux sens) : ces
    dernières restent hors de la décimation, qui en tirait les découpes en pointes hors du plan et rendait au boîtier le cadre des écrans."""
    nf, _ = sc.normales_faces(s.positions)
    e = s.groupe == ecran
    plans = np.unique(np.round(np.column_stack([nf[e], np.einsum("ij,ij->i", nf[e], s.positions[e, 0])]), 3), axis=0)
    aire0, retire = sc.normales_faces(s.positions)[1].sum(), 0
    for plan in plans:
        n = plan[:3] / np.linalg.norm(plan[:3])
        dans = _du_plan(s, n, plan[3])
        ecr = s.positions[dans & e]
        if not ecr.size or not (dans & ~e).any():
            continue
        part, s = s.extraire(dans & ~e), s.extraire(~(dans & ~e))
        e = s.groupe == ecran
        # Bords de l'écran : arêtes d'un seul de ses triangles.
        q = np.round(np.stack([ecr, np.roll(ecr, -1, axis=1)], axis=2) * 1000.0).astype(np.int64)
        h = np.sort(q[..., 0] * 73856093 ^ q[..., 1] * 19349663 ^ q[..., 2] * 83492791, axis=2).reshape(-1, 2)
        _, inv, nb = np.unique(h, axis=0, return_inverse=True, return_counts=True)
        for k in np.flatnonzero(nb[np.ravel(inv)] == 1):
            t, i = divmod(int(k), 3)
            a, b = ecr[t, i], ecr[t, (i + 1) % 3]
            m = np.cross(n, b - a)
            m /= np.linalg.norm(m)
            lo, hi = ecr[t].min(axis=0) - 1e-3, ecr[t].max(axis=0) + 1e-3
            pres = np.all(part.positions.max(axis=1) >= lo, axis=1) & np.all(part.positions.min(axis=1) <= hi, axis=1)
            part = _couper_selon(part, part.positions @ m - m @ a, pres)
        dessous = _dedans(part.positions.mean(axis=1), ecr)
        retire += int(dessous.sum())
        s = sc.concatener([s, part.extraire(~dessous)])
        e = s.groupe == ecran
    rapport.dire(f"écrans : {retire} morceaux de face sous une image d'écran retirés "
                 f"({aire0 - sc.normales_faces(s.positions)[1].sum():.3f} m²), {len(plans)} plans d'écran")
    s = sc.sans_degeneres(s)
    nf, _ = sc.normales_faces(s.positions)
    c = s.positions.mean(axis=1)
    dans = np.zeros(len(s), dtype=bool)
    for plan in plans:
        n = plan[:3] / np.linalg.norm(plan[:3])
        dans |= (np.abs(nf @ n) > 0.9999) & (np.abs(c @ n - plan[3]) < 1e-3)
    return s.extraire(~dans), s.extraire(dans)


def sans_doublons(s: Soupe, rapport: Rapport) -> Soupe:
    """Soupe sans triangles en double (mêmes sommets au mm, même sens) : le premier est gardé."""
    q = np.round(s.positions * 1000.0).astype(np.int64)
    # Rotation circulaire à partir du plus petit coin (x, y, z) : la clé garde le sens.
    k = np.argmin(q[:, :, 0] * 10**12 + q[:, :, 1] * 10**6 + q[:, :, 2], axis=1)
    rot = q[np.arange(len(q))[:, None], (k[:, None] + np.arange(3)) % 3].reshape(len(q), 9)
    _, premier = np.unique(rot, axis=0, return_index=True)
    rapport.dire(f"doublons : {len(s) - len(premier)} triangles en double retirés")
    return s.extraire(np.sort(premier))


def importer_console(nom: str) -> dict[str, Any]:
    recette = CONSOLES[nom]
    source = recette.get("source", nom)
    dossier = RACINE / DOSSIER_MODELES / "passerelles" / nom
    dossier.mkdir(parents=True, exist_ok=True)
    scene = lire_modele(RACINE / DOSSIER_MODELES / "passerelles" / source / f"{source}.zip")
    rapport = Rapport()
    bas, haut = sc.boite(sc.sommets_utiles(scene.objets))
    gardes = []
    for o in scene.objets:
        if not len(o.triangles):
            continue
        lo, hi = sc.boite(o.positions[np.unique(o.triangles)])
        c = 0.5 * (lo + hi)
        if hi[1] - bas[1] < recette.get("sol", 0.0):
            continue
        if "garder_x" in recette and not recette["garder_x"][0] <= c[0] <= recette["garder_x"][1]:
            continue
        if "garder_z" in recette and not recette["garder_z"][0] <= c[2] - haut[2] <= recette["garder_z"][1]:
            continue
        if any(x0 <= c[0] <= x1 and z0 <= c[2] <= z1 for x0, x1, z0, z1 in recette.get("retirer_boites", ())):
            continue
        gardes.append(o)
    scene.objets = gardes
    if "troncons_z" in recette:
        garder_troncons(scene, recette["troncons_z"])
    # Façade vers −Z du navire (les vitres), à Z = 0 ; officier vers +Z.
    angle = {"+Z": math.pi, "-Z": 0.0, "+X": math.pi / 2, "-X": -math.pi / 2}[recette["vers_vitres"]]
    _transformer(scene, sc.matrice_lacet(angle))
    lo, hi = sc.boite(sc.sommets_utiles(scene.objets))
    _transformer(scene, sc.matrice_translation([-0.5 * (lo[0] + hi[0]), -lo[1], -lo[2]]))
    preparer_materiaux(scene, Options(recolorer=recette.get("recolorer", ())), rapport)
    ecrans = {k for k, m in enumerate(scene.materiaux) if m.texture is not None and scene.images[m.texture].nom in recette["ecrans"]}
    scene.materiaux.append(ECRAN_ETEINT)
    for o in scene.objets:
        if o.materiau in ecrans:
            o.materiau = len(scene.materiaux) - 1
    soupe, materiaux, stats = lots_sortie(scene, rapport)
    ecran = next((k for k, m in enumerate(materiaux) if m == ECRAN_ETEINT), -1)
    # Écrans en tête : un doublon écran/boîtier garde l'écran, et les écrans en double sont rendus uniques avant d'y chercher leurs bords.
    soupe = ecrans_vers_l_officier(sans_doublons(soupe.extraire(np.argsort(soupe.groupe != ecran, kind="stable")), rapport), ecran, rapport)
    soupe, plans_ecrans = sous_les_ecrans(soupe, ecran, rapport)
    if "retirer_pieces" in recette:
        soupe = retirer_pieces(soupe, materiaux, recette["retirer_pieces"], "couleurs", rapport)
    s0, _ = sc.decimer(soupe, TRIANGLES_CONSOLE - len(plans_ecrans), {0, 1})
    s0 = sans_doublons(sc.concatener([s0, plans_ecrans]), rapport)                   # la décimation en refait en rabattant des triangles voisins
    racine = NoeudEcrit("ModeleTiers", enfants=[NoeudEcrit("LOD0", lots=lots_glb(s0, materiaux))])
    taille = ecrire_glb(dossier / "console.glb", racine, materiaux, scene.images, generateur=f"Pytheas {pytheas.__version__}")
    lo, hi = sc.boite(sc.sommets_utiles(scene.objets))
    return {"nom": nom, "triangles": len(s0), "octets": taille, "dimensions": [round(float(v), 2) for v in hi - lo], "materiaux": stats}


def options_recette(recette: dict, sortie: Path) -> tuple[Path, Options]:
    """[modele_3d] d'un navire.toml : (fichier reçu, options). `source` : dossier de modeles_tiers/navires_recus."""
    dossier = RACINE / DOSSIER_MODELES / "navires_recus" / str(recette["source"])
    options = Options(retirer=tuple(recette.get("retirer", ())), garder=tuple(recette.get("garder", ())), seulement=tuple(recette.get("seulement", ())),
                      repeindre_boites=tuple(tuple(float(v) for v in b) for b in recette.get("repeindre_boites", ())),
                      repeindre_matiere=str(recette.get("repeindre_matiere", "")),
                      retirer_pieces=tuple(tuple(float(v) for v in b) for b in recette.get("retirer_pieces", ())),
                      retirer_pieces_matiere=str(recette.get("retirer_pieces_matiere", "")),
                      haut=str(recette.get("haut", "auto")), etrave=str(recette.get("etrave", "auto")), lacet=float(recette.get("lacet", 0.0)),
                      echelle=str(recette.get("echelle", "uniforme")), sans_carene=bool(recette.get("sans_carene", False)),
                      decalage_vertical=float(recette.get("decalage_vertical", 0.0)), passerelle=str(recette.get("passerelle", "separer")), details=str(recette.get("details", "simplifier")),
                      haut_passerelle=float(recette["haut_passerelle"]) if "haut_passerelle" in recette else None,
                      conteneurs=recette.get("conteneurs"),
                      triangles=int(recette.get("triangles", 0)), lod=tuple(int(n) for n in recette.get("lod", TRIANGLES_LOD_TRAFIC)), sortie=sortie,
                      recolorer=tuple(recette.get("recolorer", ())), dossier_source=dossier, etrave_plus=recette.get("etrave_plus"),
                      flottaison=float(recette["flottaison"]) if "flottaison" in recette else None,
                      mats=tuple((float(x), float(z)) for x, z in recette.get("mats", ())),
                      distances_lod=tuple(float(k) for k in recette.get("distances_lod", DISTANCES_LOD_TRAFIC)),
                      faces_retournees=bool(recette.get("faces_retournees", True)), repeindre_zones=tuple(recette.get("repeindre_zones", ())))
    return dossier / str(recette["fichier"]), options


def importer_fiches(noms: list[str] | None = None) -> int:
    """Importe le modèle de chaque navire à [modele_3d], dans le dossier du navire. Rend le nombre d'échecs."""
    echecs = 0
    for nom in noms or lister_navires():
        try:
            recette = lire_navire(nom).get("modele_3d")
            if not recette:
                continue
            fichier, options = options_recette(recette, chemin_navire(nom).parent)
            m = importer(nom, fichier, options)
            e = m["transformations"]["echelle"]
            print(f"{nom} : {m['statistiques']['triangles_source']} → {m['statistiques']['triangles_lod0']} triangles, "
                  f"{m['statistiques']['octets_glb'] // 1024} Ko, échelles {e['facteurs'][0]:.4g} {e['facteurs'][1]:.4g} {e['facteurs'][2]:.4g}", flush=True)
            for a in m["alertes"]:
                print(f"   alerte : {a}", flush=True)
        except (ErreurImport, ErreurBibliotheque, ValueError, KeyError, OSError, re.error) as e:
            echecs += 1
            print(f"{nom} : ÉCHEC {e}", flush=True)
    return echecs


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


# Options de l'import d'un navire : chacune remplace, pour cet import, la clé de même nom de sa recette [modele_3d].
REGLAGES = ("retirer", "garder", "seulement", "haut", "etrave", "lacet", "echelle", "sans_carene", "decalage_vertical", "passerelle", "triangles", "lod")


def _analyseur() -> argparse.ArgumentParser:
    a = argparse.ArgumentParser(
        prog="python -m pytheas.outils.importer_modele", add_help=False,
        usage="%(prog)s --fiches [NAVIRE ...]\n"
              "       %(prog)s <navire> [<fichier>] [options]\n"
              "       %(prog)s --consoles\n"
              "       %(prog)s --fiche <navire> [--sortie fiche.json]",
        description="Import du modèle 3D reçu d'un navire de la bibliothèque (glTF .glb/.gltf, Collada .dae/.kmz/.zip), d'après la "
                    "recette [modele_3d] de sa fiche : nettoyage, orientation (étrave vers −Z), échelle sur L_OA, flottaison, "
                    "passerelle, niveaux de détail, points des feux. Modèle reçu et source.toml : "
                    f"{DOSSIER_MODELES}/navires_recus/<source>/. Sortie : navires/<navire>/{FICHIER_GLB} et {FICHIER_MANIFESTE}. "
                    "--fiches importe tous les navires à [modele_3d], ou ceux nommés ; <navire> en importe un et affiche le "
                    f"rapport de l'import ; --consoles prépare les consoles de la timonerie ({DOSSIER_MODELES}/passerelles).",
        epilog="Exemples :\n"
               "  python -m pytheas.outils.importer_modele --fiches\n"
               "  python -m pytheas.outils.importer_modele --fiches ferry_barfleur roulier_coraggio\n"
               "  python -m pytheas.outils.importer_modele ferry_barfleur --lacet 0.5 --sortie essai_barfleur\n"
               "  python -m pytheas.outils.importer_modele --consoles\n"
               "  python -m pytheas.outils.importer_modele --fiche kvlcc2 --sortie kvlcc2.json\n"
               "Une option d'import remplace, pour cet import, la clé de même nom de la recette [modele_3d] ; sans option, "
               "l'import d'un navire est celui de --fiches.",
        formatter_class=_Aide)
    a._positionals.title = "arguments"
    a._optionals.title = "options"
    a.add_argument("-h", "--aide", "--help", action="help", help="cette aide")
    a.add_argument("navire", nargs="?", help="navire de navires/ dont la fiche porte la recette [modele_3d]")
    a.add_argument("fichier", nargs="?", help="modèle reçu (défaut : clé « fichier » de la recette, dans le dossier du modèle reçu)")
    a.add_argument("--fiches", nargs="*", metavar="NAVIRE", help="importe les navires à [modele_3d], dans leur dossier (tous sans nom)")
    a.add_argument("--consoles", action="store_true", help=f"prépare les consoles de {DOSSIER_MODELES}/passerelles (console.glb)")
    a.add_argument("--fiche", metavar="NAVIRE", help="écrire la fiche du navire (JSON : dimensions, passerelle, feux, "
                                                     "apparence) pour l'exporteur de Phileas, puis quitter")
    a.add_argument("--sortie", metavar="CHEMIN", help="dossier de sortie de l'import d'un navire (défaut : navires/<navire>) ; "
                                                      "avec --fiche : fichier JSON (défaut : sortie standard)")
    r = a.add_argument_group("options d'import d'un navire (défaut : la recette [modele_3d])", argument_default=argparse.SUPPRESS)
    r.add_argument("--retirer", action="append", metavar="MOTIF",
                   help="objets à retirer en plus du nettoyage : nom (objet, maillage ou matériau) qui contient ce mot ; « * » "
                        "pour un motif libre (« Plane* ») ; répétable")
    r.add_argument("--garder", action="append", metavar="MOTIF",
                   help="objets à ne jamais retirer (prime sur le nettoyage) ; répétable")
    r.add_argument("--seulement", action="append", metavar="MOTIF",
                   help="seuls objets à garder (navire extrait d'une scène) ; répétable")
    r.add_argument("--haut", choices=["auto", "+X", "-X", "+Y", "-Y", "+Z", "-Z"],
                   help="axe vertical du fichier (auto : celui qu'il déclare ; glTF : +Y)")
    r.add_argument("--etrave", choices=["auto", "+X", "-X", "+Z", "-Z"],
                   help="côté de l'étrave dans le fichier, Y vers le haut (auto : reconnue)")
    r.add_argument("--lacet", type=float, metavar="DEGRES",
                   help="rotation ajoutée autour de la verticale après l'orientation (degrés)")
    r.add_argument("--echelle", choices=["auto", "uniforme", "LB"],
                   help="uniforme : sur L_OA seule ; LB : longueur sur L_OA, largeur sur B ; auto : LB si l'écart de "
                        "largeur dépasse 2 %%")
    r.add_argument("--sans-carene", action="store_true", help="modèle coupé à la flottaison (sans œuvres vives)")
    r.add_argument("--decalage-vertical", type=float, metavar="M", help="m ajoutés à la hauteur après la flottaison")
    r.add_argument("--passerelle", choices=["auto", "remplacer", "separer", "garder"],
                   help="passerelle du modèle : separer (à part dans le LOD0, retirée sur le navire conduit), remplacer (retirée), "
                        "garder ; auto : remplacer si navire.toml a [postes_de_vue]")
    r.add_argument("--triangles", type=int, help="budget du LOD0 (0 : LOD0 gardé tel quel)")
    r.add_argument("--lod", type=lambda s: [int(n) for n in s.split(",") if n.strip()], metavar="N1,N2",
                   help="budgets des LOD suivants (vide : aucun)")
    return a


def main(argv: list[str] | None = None) -> int:
    args = _analyseur().parse_args(argv)
    if args.fiches is not None:
        return 1 if importer_fiches(args.fiches) else 0
    if args.consoles:
        for nom in CONSOLES:
            print(importer_console(nom), flush=True)
        return 0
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
    try:
        recette = lire_navire(args.navire).get("modele_3d")
        if not recette:
            raise ErreurImport(f"{args.navire} : pas de recette [modele_3d] dans navire.toml")
        recette = {**recette, **{k: getattr(args, k) for k in REGLAGES if hasattr(args, k)}}
        recu, options = options_recette(recette, Path(args.sortie) if args.sortie else chemin_navire(args.navire).parent)
        manifeste = importer(args.navire, Path(args.fichier) if args.fichier else recu, options)
    except (ValueError, KeyError, OSError, re.error) as e:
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

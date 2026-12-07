# ETDEL © 2026 — banque 3D, balisage : modèles construits par Blender en arrière-plan, puis planche de contrôle
"""Second temps de outils/monde_3d/banque_balisage.py, qui le lance et dont il prend la table :

    blender --background --factory-startup --python-exit-code 1 --python banque_balisage_blender.py

Un .glb par modèle dans banque/balisage/, puis la planche de contrôle, rendue depuis les .glb relus, et la vue à part
des modèles à coque (bateau-feu), trop grands pour la planche.
Repères (docs/30_monde.md, § 7.3.3) : ici X, Y horizontaux et Z = haut, en mètres ; l'export glTF « +Y up » en fait
X, Y = haut, −Z. Les lignes « >> identifiant triangles » sont reprises par banque_balisage.py.
"""

import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from outils.monde_3d import banque_balisage as table   # noqa: E402

ARETE_VIVE = math.radians(40.0)   # ESTIME (rendu) : au-delà, l'arête reste vive ; en deçà, la surface est lissée.
                                  # Entre deux facettes d'un tour (15°) et deux tranches de sphère (30°) : lissé
# Planche. ESTIME (lisibilité) : tout ce qui suit n'est que mise en page.
PAS, PAS_VOYANT = 5.0, 3.0        # m entre deux supports, entre deux voyants
PLONGEE = math.radians(8.0)       # vue orthographique un peu plongeante, pour lire les volumes
ENCRE, PAPIER, MER = (0.02, 0.02, 0.02, 1.0), (0.9, 0.9, 0.9, 1.0), (0.20, 0.35, 0.45, 0.45)
SOLEIL, CIEL = 2.5, 0.5           # éclairement du soleil et du ciel : une face au soleil rend à peu près sa couleur


def materiau(nom: str, couleur=None):
    """Matériau uni, partagé par son nom ; couleur de la palette (sRGB sur 255) si elle n'est pas donnée."""
    m = bpy.data.materials.get(nom)
    if m is None:
        m = bpy.data.materials.new(nom)
        m.use_backface_culling = True   # solides fermés : une seule face à rendre, « doubleSided » absent du glTF
        if couleur is None:   # sRGB vers linéaire (CEI 61966-2-1) : c'est ce que glTF et Blender attendent
            couleur = (*(((c / 255 + 0.055) / 1.055) ** 2.4 if c > 10 else c / 255 / 12.92
                         for c in table.PALETTE[nom.removeprefix("balisage_")]), 1.0)
        surface = m.node_tree.nodes["Principled BSDF"].inputs
        surface["Base Color"].default_value, surface["Alpha"].default_value = couleur, couleur[3]
    return m


def revolution(bm, troncs: list[tuple], couleurs: list, pans: int) -> None:
    """Ajoute à bm le solide de révolution de troncs empilés (rayon bas, rayon haut, cote basse, cote haute,
    couleur) : il est fermé, par un disque à chaque bout et une couronne là où le rayon saute."""
    profil = [(0.0, troncs[0][2], troncs[0][4])]   # (rayon, cote, couleur de la surface qui mène à ce point)
    for r_bas, r_haut, z_bas, z_haut, couleur in troncs:
        profil += [(r_bas, z_bas, profil[-1][2]), (r_haut, z_haut, couleur)]
    profil.append((0.0, profil[-1][1], profil[-1][2]))
    anneaux = []   # (sommets, couleur) : un seul sommet sur l'axe
    for (r, z, couleur), precedent in zip(profil, [None, *profil]):
        if precedent is None or (r, z) != precedent[:2]:
            anneaux.append(([bm.verts.new((r * math.cos(2 * math.pi * k / pans), r * math.sin(2 * math.pi * k / pans),
                                           z)) for k in range(pans if r else 1)], couleur))
    for (bas, _), (haut, couleur) in zip(anneaux, anneaux[1:]):
        for k in range(pans):
            coins = list(dict.fromkeys([bas[k % len(bas)], bas[(k + 1) % len(bas)],
                                        haut[(k + 1) % len(haut)], haut[k % len(haut)]]))
            if len(coins) > 2:
                face = bm.faces.new(coins)
                # un couple de couleurs : six bandes verticales alternées
                face.material_index = couleurs.index(couleur if isinstance(couleur, (str, type(None)))
                                                     else couleur[k * 6 // pans % 2])


def objet(nom: str, bm, materiaux: list):
    """Objet à maillage tiré de bm, normales vers l'extérieur, lissé hors arêtes vives ; rend l'objet et son nombre
    de triangles."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for face in bm.faces:
        face.smooth = True
    for arete in bm.edges:
        arete.smooth = arete.calc_face_angle(math.pi) < ARETE_VIVE
    maillage = bpy.data.meshes.new(nom)
    bm.to_mesh(maillage)
    triangles = sum(len(face.verts) - 2 for face in bm.faces)
    bm.free()
    for m in materiaux:
        maillage.materials.append(m)
    cree = bpy.data.objects.new(nom, maillage)
    bpy.context.scene.collection.objects.link(cree)
    return cree, triangles


def construire(identifiant: str, modele: dict) -> int:
    """Écrit le .glb d'un modèle : « corps », « collision-colonly » et nœuds vides d'un support ; rend le nombre de
    triangles du corps."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    couleurs = list(dict.fromkeys(([modele["coque"][4]] if modele["coque"] else [])   # la coque au matériau 0
                                  + [c for tronc in modele["troncs"]
                                     for c in ([tronc[4]] if isinstance(tronc[4], str) else tronc[4])]))
    bm = bmesh.new()
    revolution(bm, modele["troncs"], couleurs, table.PANS)
    if modele["coque"]:   # boîte de la quille au pont, longueur sur Y (Z du .glb), au matériau 0
        longueur, largeur, tirant, franc_bord, _ = modele["coque"]
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0.0, 0.0, (franc_bord - tirant) / 2))
                              @ Matrix.Diagonal((largeur, longueur, franc_bord + tirant, 1.0)))
    if modele["croix"]:   # deux plans verticaux croisés, deux bras à 45° dans chacun
        z_bas, cote, bras, tole = modele["croix"]
        for plan in (0.0, math.pi / 2):
            for pente in (math.pi / 4, -math.pi / 4):
                bmesh.ops.create_cube(bm, size=1.0, matrix=(
                    Matrix.Translation((0.0, 0.0, z_bas + cote / 2)) @ Matrix.Rotation(plan, 4, "Z")
                    @ Matrix.Rotation(pente, 4, "Y") @ Matrix.Diagonal((cote * math.sqrt(2) - bras, tole, bras, 1.0))))
    _, triangles = objet("corps", bm, [materiau("balisage_" + c) for c in couleurs])
    fiche = modele["catalogue"]
    if fiche["collision"]:
        d, bm = fiche["dimensions"], bmesh.new()
        if modele["coque"]:   # la boîte du modèle
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(
                (0.0, 0.0, (d["hauteur"] - d["enfoncement"]) / 2))
                @ Matrix.Diagonal((d["largeur"], d["longueur"], d["hauteur"] + d["enfoncement"], 1.0)))
        else:
            revolution(bm, [(d["largeur"] / 2, d["largeur"] / 2, -d["enfoncement"], d["hauteur"], None)], [None],
                       table.PANS_COLLISION)
        objet(fiche["collision"], bm, [])
    for nom, hauteur in fiche["noeuds"].items():
        vide = bpy.data.objects.new(nom, None)
        vide.location = (0.0, 0.0, hauteur)
        bpy.context.scene.collection.objects.link(vide)
    bpy.ops.export_scene.gltf(filepath=str(table.DOSSIER / (identifiant + ".glb")), export_format="GLB",
                              export_yup=True, export_texcoords=False, export_animations=False, export_skins=False,
                              export_morph=False)
    return triangles


def eclairer(scene, largeur: float, hauteur: float, cible: Vector, regard: Vector, fichier) -> None:
    """Soleil de face et ciel uni, caméra orthographique de `largeur` m sur `hauteur` m visant `cible` dans la
    direction `regard`, rendu dans `fichier`."""
    scene.render.engine = "BLENDER_EEVEE"
    scene.view_settings.view_transform = "Standard"   # couleurs de la palette sans courbe de rendu
    scene.world = bpy.data.worlds.new("ciel")
    ciel = scene.world.node_tree.nodes["Background"].inputs
    ciel["Color"].default_value, ciel["Strength"].default_value = (0.75, 0.80, 0.85, 1.0), CIEL
    soleil = bpy.data.objects.new("soleil", bpy.data.lights.new("soleil", "SUN"))
    soleil.data.energy = SOLEIL
    # il éclaire de face, d'en haut et de la gauche
    soleil.rotation_euler = Vector((0.5, 0.7, -0.5)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(soleil)
    optique = bpy.data.cameras.new("planche")
    optique.type, optique.ortho_scale, optique.clip_start, optique.clip_end = "ORTHO", largeur, 1.0, 1000.0
    camera = bpy.data.objects.new("planche", optique)
    scene.collection.objects.link(camera)
    camera.location = cible - 200.0 * regard.normalized()
    camera.rotation_euler = regard.to_track_quat("-Z", "Y").to_euler()
    scene.camera, scene.render.filepath = camera, str(fichier)
    scene.render.resolution_x = 4000
    scene.render.resolution_y = round(4000 * hauteur / largeur)
    bpy.ops.render.render(write_still=True)


def vue_coque(identifiant: str, modele: dict) -> None:
    """Vue d'un modèle à coque, de trois quarts avant, un peu plongeante, sur une mer à sa flottaison ; mire graduée au
    mètre à 2 m sur le travers."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene, d = bpy.context.scene, modele["catalogue"]["dimensions"]
    bpy.ops.import_scene.gltf(filepath=str(table.DOSSIER / (identifiant + ".glb")))
    for o in bpy.context.selected_objects:
        o.hide_render = o.name.endswith("-colonly")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0.0, 0.0, -0.005))
                          @ Matrix.Diagonal((3 * d["longueur"], 3 * d["longueur"], 0.01, 1.0)))
    for k in range(math.ceil(d["hauteur"])):   # mire : un mètre blanc, un mètre noir, du zéro à la flottaison
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((-d["largeur"] / 2 - 2.0, 0.0, k + 0.5))
                              @ Matrix.Diagonal((0.3, 0.3, 1.0, 1.0)))
    maillage = bpy.data.meshes.new("decor")
    bm.to_mesh(maillage)
    bm.free()
    for k, face in enumerate(maillage.polygons):   # 6 faces par boîte : la mer, puis les mètres
        face.material_index = 0 if k < 6 else 1 + (k // 6 - 1) % 2
    for nom, couleur in (("mer", MER), ("papier", PAPIER), ("encre", ENCRE)):
        maillage.materials.append(materiau(nom, couleur))
    scene.collection.objects.link(bpy.data.objects.new("decor", maillage))
    regard = Vector((math.cos(math.radians(35.0)), math.sin(math.radians(35.0)), -math.tan(PLONGEE)))   # par bâbord
    cadre = max(1.15 * d["longueur"], 3.0 * d["hauteur"])   # large pour la coque, haut pour la tour : le modèle entier
    eclairer(scene, cadre, 0.52 * cadre, Vector((0.0, 0.0, d["hauteur"] / 3)), regard,
             table.VUE_COQUE.with_name(identifiant + ".png"))   # une vue par modèle à coque


def planche(modeles: dict) -> None:
    """Planche de contrôle, rendue depuis les .glb : les supports seuls (bouées, puis marques fixes), les mêmes avec
    le voyant que l'AISM leur donne, posé à leur nœud « voyant », et les voyants seuls ; même échelle partout, mire
    graduée au mètre."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    def importer(identifiant: str, position: Vector) -> dict:
        bpy.ops.import_scene.gltf(filepath=str(table.DOSSIER / (identifiant + ".glb")))
        noeuds = {o.name.split(".")[0]: o for o in bpy.context.selected_objects}
        for nom, o in noeuds.items():
            o.location += position
            o.hide_render = nom.endswith("-colonly")
        return noeuds

    def boite(nom: str, x: float, z_bas: float, largeur: float, hauteur: float, profondeur: float, couleur) -> None:
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x, 0.0, z_bas + hauteur / 2))
                              @ Matrix.Diagonal((largeur, profondeur, hauteur, 1.0)))
        maillage = bpy.data.meshes.new(nom)
        bm.to_mesh(maillage)
        bm.free()
        maillage.materials.append(materiau(nom, couleur))
        scene.collection.objects.link(bpy.data.objects.new(nom, maillage))

    def texte(contenu: str, x: float, z: float, taille: float, centre: bool = True) -> None:
        courbe = bpy.data.curves.new("texte", "FONT")
        courbe.body, courbe.size, courbe.align_y = contenu, taille, "TOP"
        courbe.align_x = "CENTER" if centre else "LEFT"
        courbe.materials.append(materiau("encre", ENCRE))
        ecrit = bpy.data.objects.new("texte", courbe)
        ecrit.location, ecrit.rotation_euler = (x, 0.0, z), (math.pi / 2, 0.0, 0.0)   # debout, face à la vue
        scene.collection.objects.link(ecrit)

    def dimension(identifiant: str, nom: str) -> float:
        return modeles[identifiant]["catalogue"]["dimensions"][nom]

    supports = [i for i, m in modeles.items() if m["voyant"]]
    voyants = [i for i, m in modeles.items() if i not in supports and not m["coque"]]   # coque : vue à part
    bouees = [i for i in supports if modeles[i]["catalogue"]["placement"] == "niveau_eau"]
    fixes = [i for i in supports if i not in bouees]
    haut_voyant = max(dimension(i, "hauteur") for i in voyants)
    # (titre, cote du zéro du rang, modèles, pas, voyant monté, du fond au sommet du rang)
    rangs, z = [], 0.0
    for titre, identifiants, pas, monte in (
            ("Bouées seules", bouees, PAS, False), ("Marques fixes seules", fixes, PAS, False),
            ("Bouées avec le voyant de leur marque, posé au nœud « voyant »", bouees, PAS, True),
            ("Marques fixes avec le voyant de leur marque, posé au nœud « voyant »", fixes, PAS, True),
            ("Voyants seuls", voyants, PAS_VOYANT, False)):
        bas = min(-dimension(i, "enfoncement") for i in identifiants)
        sommet = max(dimension(i, "hauteur") for i in identifiants) + monte * haut_voyant
        z -= sommet + 2.0
        rangs.append((titre, z, identifiants, pas, monte, bas, sommet))
        z += bas - 3.0   # place des étiquettes, trois lignes
    hauteur = 1.0 - z
    for titre, z, identifiants, pas, monte, bas, sommet in rangs:
        texte(titre + " — mire graduée au mètre, zéro à la flottaison d'une bouée, au pied d'une marque fixe ou "
              "d'une hampe", -3.0, z + sommet + 1.6, 0.6, centre=False)
        for k in range(math.floor(bas), math.ceil(sommet)):   # mire : un mètre noir, un mètre blanc
            boite("encre" if k % 2 else "papier", -2.0, z + k, 0.3, 1.0, 0.3, ENCRE if k % 2 else PAPIER)
            if k % 5 == 0:
                texte(str(k), -3.0, z + k + 0.25, 0.5)
        for k, identifiant in enumerate(identifiants):
            position = Vector(((k + 0.5) * pas, 0.0, z))
            noeuds = importer(identifiant, position)
            if monte:
                importer(modeles[identifiant]["voyant"], noeuds["voyant"].location.copy())
            if modeles[identifiant]["catalogue"]["placement"] == "niveau_eau":
                boite("mer", position.x, z - 0.01, pas - 0.4, 0.01, pas - 0.4, MER)
            texte(identifiant.removeprefix("bouee_").replace("_", "\n"), position.x, z + bas - 0.4, 0.42)

    # Rendu des matériaux des .glb eux-mêmes, sous un soleil de face et un ciel uni.
    largeur = max(len(bouees), len(fixes)) * PAS + 6.0
    eclairer(scene, largeur, hauteur * math.cos(PLONGEE), Vector((largeur / 2 - 4.0, 0.0, -hauteur / 2 + 0.5)),
             Vector((0.0, math.cos(PLONGEE), -math.sin(PLONGEE))), table.PLANCHE)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    modeles = table.modeles()
    for identifiant, modele in modeles.items():
        print(f">> {identifiant} {construire(identifiant, modele)}")
    planche(modeles)
    for identifiant, modele in modeles.items():
        if modele["coque"]:
            vue_coque(identifiant, modele)


main()

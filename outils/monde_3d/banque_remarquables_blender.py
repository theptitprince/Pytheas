# ETDEL © 2026 — banque 3D, remarquables : planche de contrôle rendue par Blender en arrière-plan
"""Second temps de outils/monde_3d/banque_remarquables.py, qui le lance :

    blender --background --factory-startup --python-exit-code 1 --python banque_remarquables_blender.py -- <planche.json>

planche.json : {"sortie": image, "rangs": [[modèle]]}, un modèle = {fichier (.glb à la charte), cap (degrés vrais de
sa façade), nom, titre} ; en option « pixels », « marge » et « texte », qui remplacent PIXELS, MARGE et TEXTE (planche
du bâti, outils/monde_3d/banque_bati.py). Chaque rang montre ses modèles côte à côte, à la même échelle, origine sur la même ligne,
tournés à leur cap et vus du large : l'œil regarde vers le relèvement VUE, en vue orthographique un peu plongeante.
Chacun est sur un sol à la cote de son origine, épais de ce que les modèles du rang ont dessous : il cache la jupe,
comme le sol du monde. Mire graduée tous les 10 m.
Repères (docs/30_monde.md, § 7.3.3) : ici X, Y horizontaux et Z = haut ; la façade d'un modèle à la charte (−Z du
glTF) regarde vers +Y. Les lignes « >> » (images de chaque modèle) sont reprises par banque_remarquables.py.
"""

import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

# ESTIME (lisibilité) : tout ce qui suit n'est que mise en page.
VUE = 90.0                        # degrés : relèvement vrai vers lequel regarde l'œil ; les amers du Havre se voient
                                  # du chenal et de la passe, à l'Ouest
PLONGEE = math.radians(8.0)       # comme la planche du balisage
PIXELS = 4.0                      # pixels par mètre
MARGE, TEXTE = 12.0, 4.5          # m : entre deux modèles ; hauteur d'une ligne de texte
ENCRE, PAPIER, SOL = (0.02, 0.02, 0.02, 1.0), (0.9, 0.9, 0.9, 1.0), (0.42, 0.45, 0.42, 1.0)
SOLEIL, CIEL = 2.5, 0.5           # éclairement du soleil et du ciel, comme la planche du balisage


def materiau(nom: str, couleur):
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = couleur
    return m


def boite(nom: str, x: float, y: float, z_bas: float, largeur: float, profondeur: float, hauteur: float, couleur):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x, y, z_bas + hauteur / 2))
                          @ Matrix.Diagonal((largeur, profondeur, hauteur, 1.0)))
    maillage = bpy.data.meshes.new(nom)
    bm.to_mesh(maillage)
    bm.free()
    maillage.materials.append(materiau(nom, couleur))
    cree = bpy.data.objects.new(nom, maillage)
    cree.visible_shadow = nom != "sol"   # le sol d'un rang ne fait pas d'ombre sur le rang du dessous
    bpy.context.scene.collection.objects.link(cree)


def texte(contenu: str, x: float, z: float, centre: bool = True):
    courbe = bpy.data.curves.new("texte", "FONT")
    courbe.body, courbe.size, courbe.align_y = contenu, TEXTE, "TOP"
    courbe.align_x = "CENTER" if centre else "LEFT"
    courbe.materials.append(materiau("encre", ENCRE))
    ecrit = bpy.data.objects.new("texte", courbe)
    ecrit.location, ecrit.rotation_euler = (x, -1.0, z), (math.pi / 2, 0.0, 0.0)   # debout, face à la vue
    bpy.context.scene.collection.objects.link(ecrit)
    return ecrit


def importer(modele: dict) -> tuple[list, Vector, Vector]:
    """Importe un .glb, tourné à son cap pour l'œil ; rend ses objets et les bornes de leur boîte. Dit ses images."""
    avant = set(bpy.data.images)
    bpy.ops.import_scene.gltf(filepath=modele["fichier"])
    objets = list(bpy.context.selected_objects)
    for o in objets:
        o.rotation_mode = "XYZ"
        o.rotation_euler.z = math.radians(VUE - modele["cap"])   # relèvement VUE vers +Y, le fond de la vue
        o.hide_render = o.name.split(".")[0].endswith("-colonly")
    bpy.context.view_layer.update()
    coins = [o.matrix_world @ Vector(c) for o in objets if o.type == "MESH" and not o.hide_render
             for c in o.bound_box]
    images = []
    for image in sorted(set(bpy.data.images) - avant, key=lambda i: (-i.size[0] * i.size[1], i.name)):
        pixels = np.array(image.pixels[:]).reshape(-1, image.channels)[:, :3]
        images.append(f"{image.name.split('.')[0]} {image.size[0]}x{image.size[1]} étendue "
                      f"{round(255 * float((pixels.max(0) - pixels.min(0)).max()))}")
    if images:
        print(f">> {modele['nom']} : " + " ; ".join(images))
    return objets, Vector(map(min, zip(*coins))), Vector(map(max, zip(*coins)))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    global PIXELS, MARGE, TEXTE
    planche = json.loads(Path(sys.argv[sys.argv.index("--") + 1]).read_text(encoding="utf-8"))
    # une planche peut fixer son échelle (bâti : immeubles de 10 m, et non amers de 100 m)
    PIXELS, MARGE, TEXTE = planche.get("pixels", PIXELS), planche.get("marge", MARGE), planche.get("texte", TEXTE)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    largeur, v = 0.0, 0.0   # v : ordonnée dans l'image (m), du haut de la planche vers le bas
    for rang in planche["rangs"]:
        poses, x = [], 2 * MARGE
        for modele in rang:
            objets, mini, maxi = importer(modele)
            titre = texte(modele["titre"], 0.0, 0.0)
            bpy.context.view_layer.update()
            place = max(maxi.x - mini.x, titre.dimensions.x)
            poses.append((modele, objets, mini, maxi, titre, x + place / 2))
            x += place + MARGE
        # hauteur du rang dans l'image : le plus haut modèle, et sa profondeur vue en plongée ; dessous : sa jupe
        haut = max(maxi.z * math.cos(PLONGEE) + (maxi.y - mini.y) * math.sin(PLONGEE) for _, _, mini, maxi, _, _ in poses)
        sous = max(0.2, *(-mini.z for _, _, mini, _, _, _ in poses))
        v -= haut + MARGE
        z = v / math.cos(PLONGEE)   # origine des modèles du rang, à y = 0
        for modele, objets, mini, maxi, titre, milieu in poses:
            for o in objets:   # le devant de la boîte à y = 0, le milieu au milieu de sa place
                o.location += Vector((milieu - (mini.x + maxi.x) / 2, -mini.y, z))
            # sol autour du modèle, dessus à la cote de son origine, débordant de 1 m : la jupe est dedans
            boite("sol", milieu, (maxi.y - mini.y) / 2, z - sous, maxi.x - mini.x + 2.0, maxi.y - mini.y + 2.0, sous, SOL)
            titre.location = (milieu, -2.0, z - sous - 2.0)
        for k in range(math.ceil(haut / 10.0)):   # mire : dix mètres noirs, dix mètres blancs
            boite("encre" if k % 2 else "papier", MARGE, 0.0, z + 10.0 * k, 2.0, 2.0, 10.0, ENCRE if k % 2 else PAPIER)
            if k % 5 == 0:
                texte(str(10 * k), MARGE / 2, z + 10.0 * k + TEXTE)
        v -= sous + 4 * TEXTE + MARGE   # place du sol et des titres, trois lignes
        largeur = max(largeur, x)

    scene.render.engine = "BLENDER_EEVEE"
    scene.view_settings.view_transform = "Standard"   # couleurs des modèles sans courbe de rendu
    scene.world = bpy.data.worlds.new("ciel")
    ciel = scene.world.node_tree.nodes["Background"].inputs
    ciel["Color"].default_value, ciel["Strength"].default_value = (0.75, 0.80, 0.85, 1.0), CIEL
    soleil = bpy.data.objects.new("soleil", bpy.data.lights.new("soleil", "SUN"))
    soleil.data.energy = SOLEIL
    soleil.rotation_euler = Vector((0.5, 0.7, -0.5)).to_track_quat("-Z", "Y").to_euler()   # de face, d'en haut, de gauche
    scene.collection.objects.link(soleil)
    optique = bpy.data.cameras.new("planche")
    optique.type, optique.ortho_scale, optique.clip_start, optique.clip_end = "ORTHO", largeur, 1.0, 20000.0
    optique.sensor_fit = "HORIZONTAL"   # l'échelle est celle de la largeur, même pour une planche plus haute que large
    camera = bpy.data.objects.new("planche", optique)
    scene.collection.objects.link(camera)
    # axe vertical de l'image et direction de l'œil, qui regarde vers +Y en plongeant ; visée : le milieu de la planche
    montant, recul = Vector((0.0, math.sin(PLONGEE), math.cos(PLONGEE))), Vector((0.0, -math.cos(PLONGEE), math.sin(PLONGEE)))
    camera.location = Vector((largeur / 2, 0.0, 0.0)) + (v / 2) * montant + 5000.0 * recul
    camera.rotation_euler = (-recul).to_track_quat("-Z", "Y").to_euler()
    scene.camera, scene.render.filepath = camera, planche["sortie"]
    scene.render.resolution_x, scene.render.resolution_y = round(largeur * PIXELS), round(-v * PIXELS)
    bpy.ops.render.render(write_still=True)


main()

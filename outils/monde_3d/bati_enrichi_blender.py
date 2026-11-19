# ETDEL © 2026 — bâti enrichi : vues de l'eau à hauteur de passerelle, rendues par Blender en arrière-plan
"""Second temps de outils/monde_3d/bati_enrichi.py (--planches), qui le lance :

    blender --background --factory-startup --python-exit-code 1 --python bati_enrichi_blender.py -- <vues.json>

vues.json : {"champ_deg", "largeur", "hauteur", "marge", "batiments": [{"nom", "sortie", "sol" (.glb du terrain),
"versions": {nom: .glb}, "vues": [{"nom", "oeil", "cible"}]}]} ; coordonnées en m depuis le coin du bâtiment, Est, Nord,
cote NM. Chaque vue est rendue pour chaque version, en perspective au champ vertical de la vue normale de Phileas sur
une image de largeur × hauteur pixels, recadrée sur la boîte des versions vue de l'œil (marge en pixels) : les pixels
sont ceux de l'écran. Sortie : <sortie>/<nom>_<vue>_<version>.png.
"""

import json
import math
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

# ESTIME (mise en scène seulement) : ciel clair, soleil du Sud-Ouest à 35° de haut, mer gris-vert
CIEL, SOLEIL, MER = (0.62, 0.71, 0.80, 1.0), 3.0, (0.16, 0.24, 0.27, 1.0)


def importer(chemin: str) -> list:
    bpy.ops.import_scene.gltf(filepath=chemin)
    return list(bpy.context.selected_objects)


def scene_vide():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.new("ciel")
    fond = scene.world.node_tree.nodes["Background"].inputs
    fond["Color"].default_value, fond["Strength"].default_value = CIEL, 1.0
    soleil = bpy.data.objects.new("soleil", bpy.data.lights.new("soleil", "SUN"))
    soleil.data.energy = SOLEIL
    hauteur, azimut = math.radians(35.0), math.radians(225.0)   # direction d'où vient la lumière
    vers = Vector((math.sin(azimut) * math.cos(hauteur), math.cos(azimut) * math.cos(hauteur), math.sin(hauteur)))
    soleil.rotation_euler = (-vers).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(soleil)
    bpy.ops.mesh.primitive_plane_add(size=8000.0, location=(0.0, 0.0, 0.0))
    mer = bpy.context.active_object
    matiere = bpy.data.materials.new("mer")
    matiere.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = MER
    mer.data.materials.append(matiere)
    return scene


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    travail = json.loads(Path(sys.argv[sys.argv.index("--") + 1]).read_text(encoding="utf-8"))
    for b in travail["batiments"]:
        scene = scene_vide()
        scene.render.resolution_x, scene.render.resolution_y = travail["largeur"], travail["hauteur"]
        importer(b["sol"])
        versions = {v: importer(p) for v, p in b["versions"].items()}
        optique = bpy.data.cameras.new("oeil")
        optique.sensor_fit, optique.angle = "VERTICAL", math.radians(travail["champ_deg"])
        optique.clip_start, optique.clip_end = 1.0, 20000.0
        camera = bpy.data.objects.new("oeil", optique)
        scene.collection.objects.link(camera)
        scene.camera = camera
        for vue in b["vues"]:
            camera.location = Vector(vue["oeil"])
            camera.rotation_euler = (Vector(vue["cible"]) - Vector(vue["oeil"])).to_track_quat("-Z", "Y").to_euler()
            bpy.context.view_layer.update()
            coins = [world_to_camera_view(scene, camera, o.matrix_world @ Vector(c))
                     for objets in versions.values() for o in objets if o.type == "MESH" for c in o.bound_box]
            mx, my = travail["marge"] / travail["largeur"], travail["marge"] / travail["hauteur"]
            scene.render.use_border, scene.render.use_crop_to_border = True, True
            scene.render.border_min_x = max(0.0, min(c.x for c in coins) - mx)
            scene.render.border_max_x = min(1.0, max(c.x for c in coins) + mx)
            scene.render.border_min_y = max(0.0, min(c.y for c in coins) - my)
            scene.render.border_max_y = min(1.0, max(c.y for c in coins) + my)
            for v in versions:
                for w, objets in versions.items():
                    for o in objets:
                        o.hide_render = w != v
                scene.render.filepath = str(Path(b["sortie"]) / f"{b['nom']}_{vue['nom']}_{v}.png")
                bpy.ops.render.render(write_still=True)


main()

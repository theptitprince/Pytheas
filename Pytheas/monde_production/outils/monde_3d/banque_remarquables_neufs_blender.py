# ETDEL © 2026 — banque 3D, remarquables neufs : planches de contrôle rendues par Blender en arrière-plan
"""Second temps de outils/monde_3d/banque_remarquables_neufs.py, qui le lance :

    blender --background --factory-startup --python-exit-code 1 --python banque_remarquables_neufs_blender.py -- <planche.json>

planche.json : {"dossier": .glb, "sortie": dossier des images, "modeles": [{nom, titre, cap_grille, pied (m NM),
hauteur, emprise (anneaux de la BD TOPO, en mètres depuis l'origine, Est et Nord grille)}]}. Par modèle, cinq images :
  <nom>_jumelles_1000m_oeil20m_7deg.png  œil à 20 m au-dessus du niveau moyen, à 1 000 m sur la normale de la façade
                                         principale (côté eau), champ horizontal de 7° (jumelles) ;
  <nom>_vue_eau_300m_oeil20m_75deg.png   même œil à 300 m (à la longueur du modèle, arrondie à 100 m, s'il est plus
                                         long), champ de 75° (vue de passerelle) ;
  <nom>_trois_quarts_cote_eau.png        de trois quarts, à 35° de la façade principale, un peu plongeant ;
  <nom>_trois_quarts_cote_terre.png      de même, du côté opposé ;
  <nom>_dessus_emprise_bdtopo.png        de dessus, Nord grille en haut, contour de la BD TOPO en rouge par-dessus.
Le modèle est posé tourné à son cap grille, pied à sa cote ; mer au niveau moyen (cote 0), terre-plein carré à la cote
du pied, qui cache la jupe et s'arrête devant la façade principale. Repères : X Est, Y Nord, Z haut ; la façade d'un modèle à la charte (−Z du glTF) regarde
vers +Y de Blender avant rotation.
"""

import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

# ESTIME (lisibilité) : tout ce qui suit n'est que mise en page.
MER, TERRE, TRAIT = (0.10, 0.16, 0.20, 1.0), (0.42, 0.43, 0.41, 1.0), (1.0, 0.0, 0.0, 1.0)
SOLEIL, CIEL = 2.5, 0.6   # comme la planche des remarquables
TERRE_COTE = 260.0        # m : côté du terre-plein autour du modèle (au moins)
TERRE_QUAI = 20.0         # m : bord du terre-plein devant la façade principale


def materiau(nom: str, couleur, emission: bool = False):
    m = bpy.data.materials.new(nom)
    noeud = m.node_tree.nodes["Principled BSDF"]
    noeud.inputs["Base Color"].default_value = couleur
    if emission:
        noeud.inputs["Emission Color"].default_value = couleur
        noeud.inputs["Emission Strength"].default_value = 2.0
    return m


def boite(nom: str, centre, taille, couleur, rotation_z: float = 0.0, emission: bool = False):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(centre) @ Matrix.Rotation(rotation_z, 4, "Z")
                          @ Matrix.Diagonal((*taille, 1.0)))
    maillage = bpy.data.meshes.new(nom)
    bm.to_mesh(maillage)
    bm.free()
    maillage.materials.append(materiau(nom, couleur, emission))
    objet = bpy.data.objects.new(nom, maillage)
    bpy.context.scene.collection.objects.link(objet)
    return objet


def camera(nom: str, position, cible, champ: float | None, ortho: float | None = None):
    optique = bpy.data.cameras.new(nom)
    optique.sensor_fit, optique.clip_start, optique.clip_end = "HORIZONTAL", 0.5, 20000.0
    if ortho:
        optique.type, optique.ortho_scale = "ORTHO", ortho
    else:
        optique.angle = math.radians(champ)
    objet = bpy.data.objects.new(nom, optique)
    objet.location = position
    objet.rotation_euler = (Vector(cible) - Vector(position)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(objet)
    return objet


def rendre(objet, chemin: Path, largeur: int, hauteur: int) -> None:
    scene = bpy.context.scene
    scene.camera, scene.render.filepath = objet, str(chemin)
    scene.render.resolution_x, scene.render.resolution_y = largeur, hauteur
    bpy.ops.render.render(write_still=True)
    print(f">> {chemin}")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    planche = json.loads(Path(sys.argv[sys.argv.index("--") + 1]).read_text(encoding="utf-8"))
    sortie = Path(planche["sortie"])
    for m in planche["modeles"]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        scene.render.engine = "BLENDER_EEVEE"
        scene.view_settings.view_transform = "Standard"
        scene.world = bpy.data.worlds.new("ciel")
        fond = scene.world.node_tree.nodes["Background"].inputs
        fond["Color"].default_value, fond["Strength"].default_value = (0.75, 0.80, 0.85, 1.0), CIEL
        soleil = bpy.data.objects.new("soleil", bpy.data.lights.new("soleil", "SUN"))
        soleil.data.energy = SOLEIL
        soleil.rotation_euler = Vector((0.4, 0.8, -0.6)).to_track_quat("-Z", "Y").to_euler()   # du Sud-Sud-Ouest, haut
        scene.collection.objects.link(soleil)
        pied, hauteur, cap = m["pied"], m["hauteur"], math.radians(m["cap_grille"])
        boite("mer", (0.0, 0.0, -1.0), (8000.0, 8000.0, 2.0), MER)
        # terre-plein à la mesure du modèle, son bord côté eau à TERRE_QUAI devant la façade principale : l'œil des vues
        # depuis l'eau reste au-dessus de la mer
        face = Vector((math.sin(cap), math.cos(cap), 0.0))
        avant = max(p[0] * face.x + p[1] * face.y for anneau in m["emprise"] for p in anneau) + TERRE_QUAI
        large = max(TERRE_COTE, 2.2 * max(abs(c) for anneau in m["emprise"] for p in anneau for c in p))
        boite("terre", (*(face * (avant - large / 2)).xy, (pied - 3.0) / 2), (large, large, pied + 3.0 - 0.02), TERRE,
              -cap)
        bpy.ops.import_scene.gltf(filepath=str(Path(planche["dossier"]) / f"{m['nom']}.glb"))
        for o in list(bpy.context.selected_objects):
            o.rotation_mode = "XYZ"
            o.rotation_euler.z = -cap   # façade (+Y) vers le relèvement grille du cap
            o.location.z = pied
            o.hide_render = o.name.split(".")[0].endswith("-colonly")
        points = [p for anneau in m["emprise"] for p in anneau]
        xs, ys = [p[0] for p in points], [p[1] for p in points]
        centre = Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, pied + hauteur / 2))
        etendue = max(max(xs) - min(xs), max(ys) - min(ys), hauteur)   # une tour étroite reste dans le cadre
        cible = (0.0, 0.0, pied + hauteur / 2)
        # 1 et 2. depuis l'eau, œil à 20 m au-dessus du niveau moyen : aux jumelles à 1 000 m (champ de 7°), puis à
        # 300 m au champ de passerelle (75°), plus loin pour un modèle plus long que 300 m (il tient dans le champ)
        for distance, champ in ((1000.0, 7.0), (max(300.0, round(etendue, -2)), 75.0)):
            oeil = Vector((0.0, 0.0, 20.0)) + distance * face
            nom = "jumelles" if champ < 10 else "vue_eau"
            rendre(camera(nom, oeil, cible, champ),
                   sortie / f"{m['nom']}_{nom}_{distance:.0f}m_oeil20m_{champ:.0f}deg.png", 1920, 1080)
        # 3 et 4. trois quarts, côté eau (façade principale) et côté opposé
        d = 2.4 * etendue
        for cote, biais in (("cote_eau", cap + math.radians(35.0)), ("cote_terre", cap + math.radians(215.0))):
            oeil = centre + Vector((d * math.sin(biais), d * math.cos(biais), d * math.tan(math.radians(18.0))))
            rendre(camera(cote, oeil, centre, 45.0), sortie / f"{m['nom']}_trois_quarts_{cote}.png", 1600, 1000)
        # 5. dessus, contour de la BD TOPO par-dessus le modèle
        z = pied + hauteur + 2.0
        for k, anneau in enumerate(m["emprise"]):
            for a, b in zip(anneau[:-1], anneau[1:]):
                longueur = math.hypot(b[0] - a[0], b[1] - a[1])
                if longueur > 1e-3:
                    boite(f"trait_{k}", ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z), (longueur + 0.3, 0.3, 0.1), TRAIT,
                          math.atan2(b[1] - a[1], b[0] - a[0]), emission=True)
        rendre(camera("dessus", (centre.x, centre.y, z + 300.0), (centre.x, centre.y, 0.0), None, 1.25 * etendue),
               sortie / f"{m['nom']}_dessus_emprise_bdtopo.png", 1200, 1200)


main()

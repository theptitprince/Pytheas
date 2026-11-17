# ETDEL © 2026 — construction 3D des tuiles d'une zone dans Blender en arrière-plan, puis vues de contrôle
"""Second temps du générateur 3D (docs/30_monde.md, § 7.8.4), lancé par outils/monde_3d/generer.py :

    blender --background --factory-startup --python-exit-code 1 --python construire_blender.py -- <zone.json>

Pour chaque tuile décrite par zone.json : `terrain.glb` depuis les nœuds du terrain (sol.bin, maillage adaptatif),
`ouvrages.glb` et `flottants.glb` (pontons, cotés depuis leur flottaison) depuis les pièces de maitre.geojson. Puis
les vues de contrôle, rendues depuis les .glb relus. Avec `--balisage` après <zone.json> (donnees_moteur.py) : les
vues seulement, refaites avec les modèles de la banque posés d'après le balisage.json livré. Lancé par monde.py
(pyramide de tuiles) : chaque tuile porte son nom, sa sortie, son pas, ses nœuds et son masque ; pas de vues.
Deux tuiles voisines ont au bord commun les mêmes sommets et les mêmes normales : ni jour ni couture d'éclairage.
Repères (§ 7.3.3) : ici X = Est, Y = Nord, Z = haut, en mètres depuis le coin sud-ouest de la tuile, cotes sur le
niveau moyen ; l'export glTF « +Y up » en fait X = Est, Y = haut, −Z = Nord.
Maquette grise : aucune texture. Habillage (outils/monde_3d/sol.py), quand la tuile a son image du sol (sol.png) : le
matériau « terrain_emerge » la porte, sans répétition, coordonnées de 0 à 1 d'après la position dans la tuile ; il
habille le terrain émergé et le dessus des ouvrages ; les autres matériaux prennent les couleurs de zone.json. Monde
en pyramide : l'image couvre le carré `cadre` de la tuile (coordonnées depuis son coin), et seul terrain.glb l'embarque.
Ce script ne lit que la bibliothèque standard, numpy et Blender ; les lignes « >> » sont reprises par generer.py.
"""

import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

# ESTIME, à fixer par mesure sur la machine de référence (budgets de rendu, § 7.3.8) :
TOLERANCE = 0.10   # m : écart vertical admis entre le terrain simplifié et chaque nœud du MNT ; c'est la résolution
                   # des sondes S-57 (SOMF = 10, § 7.3.5), sous l'erreur propre d'un MNT à 5 m sur une pente de 3 %
PAVE = 8           # nœuds : à chaque passe, le terrain reçoit au plus un nœud par pavé de PAVE × PAVE (le pire)
PANS_PIEU = 12     # pans du cylindre d'un pieu
# Matériaux unis de la maquette grise, un par catégorie ; « mer » ne sert qu'aux vues de contrôle. ESTIME (lisibilité).
COULEURS = {"terrain_emerge": (0.55, 0.55, 0.55, 1.0), "fond": (0.30, 0.30, 0.30, 1.0),
            "ouvrage": (0.75, 0.75, 0.75, 1.0), "tablier": (0.75, 0.75, 0.75, 1.0), "bati": (0.92, 0.92, 0.92, 1.0),
            "flottant": (0.65, 0.60, 0.50, 1.0), "mer": (0.20, 0.35, 0.45, 0.6)}
SOL, COTE = None, 1000.0   # image du sol de la tuile en cours (None : maquette grise) et côté de la tuile, fixés par main
# monde.py : position du coin du carré de l'image ajoutée aux sommets pour leurs coordonnées (COTE : son côté), et
# image embarquée ou non (ouvrages.glb : coordonnées seules, Phileas prend l'image de terrain.glb)
DECALE, IMAGE = None, True
SOLEIL, CIEL = 2.5, 0.5   # vues de contrôle : éclairement du soleil et du ciel, comme la planche du balisage. ESTIME


def materiau(nom: str):
    m = bpy.data.materials.get(nom)
    if m is None:
        m = bpy.data.materials.new(nom)
        couleur = COULEURS.get(nom, COULEURS["ouvrage"])
        m.diffuse_color = couleur   # affichage des vues de contrôle
        surface = m.node_tree.nodes["Principled BSDF"].inputs   # ce que l'export glTF écrit
        surface["Base Color"].default_value, surface["Roughness"].default_value = couleur, 1.0
        if SOL and IMAGE and nom == "terrain_emerge":   # image du sol, sans répétition : l'export en recopie les octets
            image = m.node_tree.nodes.new("ShaderNodeTexImage")
            image.image, image.extension = bpy.data.images.load(str(SOL)), "EXTEND"
            m.node_tree.links.new(image.outputs["Color"], surface["Base Color"])
    return m


def objet(nom: str, sommets, faces, materiaux, rangs=None):
    """Objet à maillage, sans transformation, dans la scène courante ; `rangs` : matériau de chaque face. Quand la
    tuile a son image du sol, chaque sommet en reçoit les coordonnées : sa position dans la tuile, de 0 à 1."""
    maillage = bpy.data.meshes.new(nom)
    maillage.from_pydata(sommets, [], faces)
    for m in materiaux:
        maillage.materials.append(materiau(m))
    if rangs:
        maillage.polygons.foreach_set("material_index", rangs)
    if SOL:
        coins = np.empty(len(maillage.loops), "int32")
        maillage.loops.foreach_get("vertex_index", coins)
        uv = np.array(sommets, float)[coins, :2]
        if DECALE is not None:
            uv = uv + DECALE
        maillage.uv_layers.new(name="sol").data.foreach_set("uv", (uv / COTE).ravel())
    cree = bpy.data.objects.new(nom, maillage)
    bpy.context.scene.collection.objects.link(cree)
    return cree


def exporter(chemin: Path) -> None:
    bpy.ops.export_scene.gltf(filepath=str(chemin), export_format="GLB", export_yup=True, export_texcoords=bool(SOL),
                              export_animations=False, export_skins=False, export_morph=False)


def vers_le_haut(points, faces):
    """Faces tournées dans le sens trigonométrique vu de dessus : normale vers le haut."""
    def aire(f):
        (ax, ay), (bx, by), (cx, cy) = (points[k][:2] for k in f)
        return (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
    return [tuple(f) if aire(f) > 0 else tuple(f)[::-1] for f in faces]


def retenir_bord(z, garde, a: int, b: int) -> None:
    """Nœuds gardés sur un bord de tuile, entre a et b déjà gardés : le plus écarté de la corde, tant qu'il dépasse
    la tolérance. La règle ne lit que le profil du bord : deux tuiles voisines gardent les mêmes nœuds."""
    if b - a > 1:
        ecarts = np.abs(z[a:b + 1] - np.linspace(z[a], z[b], b - a + 1))
        k = a + int(ecarts.argmax())
        if ecarts[k - a] > TOLERANCE:
            garde[k] = True
            retenir_bord(z, garde, a, k)
            retenir_bord(z, garde, k, b)


def terrain(marge: np.ndarray, pas: float, zh: float, masque=None, origine=(0.0, 0.0)) -> tuple[float, int]:
    """Crée l'objet « terrain » depuis les nœuds de la tuile (ligne 0 au Sud, entourés d'un rang de nœuds des
    voisines) en maillage adaptatif, par insertion gloutonne : triangulation de Delaunay des nœuds gardés, mesure de
    son écart à tous les nœuds, ajout des pires, jusqu'à tenir la tolérance partout. Les bords, fixés d'avance, ne
    reçoivent rien. Rend l'écart maximal restant et le nombre de nœuds gardés.
    Monde en pyramide (monde.py) : `masque` (lignes - 1 × colonnes - 1 des nœuds) dit les mailles entre nœuds à
    construire ; tout nœud au bord du masque est gardé, ce sont ceux de la voisine (une arête de maille entre deux
    nœuds gardés est de Delaunay : rien ne la traverse) ; seules les faces dont le centre de gravité tombe sur une
    maille du masque restent ; `origine` : place du nœud (0, 0) dans le repère de la tuile."""
    z = marge[1:-1, 1:-1]
    n = len(z)
    garde = np.zeros(z.shape, bool)
    if masque is None:
        for cotes, retenus in ((z[0], garde[0]), (z[-1], garde[-1]), (z[:, 0], garde[:, 0]), (z[:, -1], garde[:, -1])):
            retenus[[0, -1]] = True
            retenir_bord(cotes, retenus, 0, n - 1)
        mesures = np.zeros(z.shape, bool)
        mesures[1:-1, 1:-1] = True
    else:
        q = np.pad(masque, 1)
        autour = np.stack([q[:-1, :-1], q[1:, :-1], q[:-1, 1:], q[1:, 1:]])   # les quatre mailles de chaque nœud
        mesures = autour.all(axis=0)
        garde = autour.any(axis=0) & ~mesures
    interieur = [(c * pas, l * pas, 1000.0) for l, c in np.argwhere(mesures).tolist()]   # au-dessus de tout
    m = [-(-k // PAVE) * PAVE for k in z.shape]
    while True:
        l, c = np.nonzero(garde)
        plan = delaunay_2d_cdt([Vector(p) for p in zip((c * pas).tolist(), (l * pas).tolist())], [], [], 0, 1e-6)
        sommets = [(p.x, p.y, float(z[round(p.y / pas), round(p.x / pas)])) for p in plan[0]]
        triangles = vers_le_haut(sommets, plan[2])
        arbre = BVHTree.FromPolygons(sommets, triangles)
        touches = [arbre.ray_cast(depart, (0.0, 0.0, -1.0))[0] for depart in interieur]
        erreur = np.zeros(m)
        erreur[:z.shape[0], :z.shape[1]][mesures] = np.abs(np.array([t.z if t else np.nan for t in touches]) - z[mesures])
        erreur[np.isnan(erreur)] = 0.0   # rayon passé entre deux triangles : nœud non mesuré à cette passe
        paves = erreur.reshape(m[0] // PAVE, PAVE, m[1] // PAVE, PAVE).transpose(0, 2, 1, 3).reshape(
            m[0] // PAVE, m[1] // PAVE, -1)
        pire = paves.argmax(axis=2)
        l, c = np.nonzero(paves.max(axis=2) > TOLERANCE)
        if not len(l):
            break
        garde[l * PAVE + pire[l, c] // PAVE, c * PAVE + pire[l, c] % PAVE] = True
    if masque is not None:   # maille d'une face : centre de gravité, en indices de nœuds entiers (sans arrondi)
        noeud = [(round(p.y / pas), round(p.x / pas)) for p in plan[0]]
        triangles = [f for f in triangles if masque[sum(noeud[k][0] for k in f) // 3, sum(noeud[k][1] for k in f) // 3]]
    # fond : sous le zéro hydrographique, toujours immergé ; terrain émergé : le reste, estran compris. Le maillage
    # est recoupé à cette cote pour que la limite des deux matériaux soit la laisse de plus basse mer.
    maillage = objet("terrain", sommets, triangles, ["terrain_emerge", "fond"]).data
    coupe = bmesh.new()
    coupe.from_mesh(maillage)
    bmesh.ops.bisect_plane(coupe, geom=[*coupe.verts, *coupe.edges, *coupe.faces], plane_co=(0.0, 0.0, zh),
                           plane_no=(0.0, 0.0, 1.0))
    for face in coupe.faces:
        face.material_index, face.smooth = face.calc_center_median().z < zh, True
    coupe.to_mesh(maillage)
    coupe.free()
    # Normales tirées des pentes du MNT, nœuds des voisines compris, et interpolées au sommet : les mêmes des deux
    # côtés d'un bord de tuile, donc pas de couture d'éclairage.
    # Pente inconnue (nœud voisin hors du monde, NaN) : nulle.
    pentes = [np.nan_to_num(g) for g in ((marge[1:-1, 2:] - marge[1:-1, :-2]) / (2 * pas),
                                         (marge[2:, 1:-1] - marge[:-2, 1:-1]) / (2 * pas))]
    x, y = np.array([s.co[:2] for s in maillage.vertices]).T / pas
    c, l = np.minimum(x.astype(int), z.shape[1] - 2), np.minimum(y.astype(int), z.shape[0] - 2)
    u, v = x - c, y - l
    px, py = (g[l, c] * (1 - u) * (1 - v) + g[l, c + 1] * u * (1 - v) + g[l + 1, c] * (1 - u) * v
              + g[l + 1, c + 1] * u * v for g in pentes)
    normales = np.column_stack([-px, -py, np.ones(len(px))])
    maillage.normals_split_custom_set_from_vertices(
        (normales / np.linalg.norm(normales, axis=1, keepdims=True)).tolist())
    if masque is not None:
        maillage.transform(Matrix.Translation((*origine, 0.0)))
    return float(erreur.max()), len(sommets)


def formes(geometrie: dict, proprietes: dict) -> list[tuple]:
    """(type, coordonnées) à construire pour une pièce : une surface, une ligne, ou pour un point le contour du pieu
    en surface et en ligne, parcouru matière à droite."""
    if geometrie["type"] != "Point":
        return [(geometrie["type"], geometrie["coordinates"])]
    (x, y), r = geometrie["coordinates"], proprietes["rayon"]
    contour = [[x + r * math.cos(2 * math.pi * k / PANS_PIEU), y - r * math.sin(2 * math.pi * k / PANS_PIEU)]
               for k in range(PANS_PIEU)]
    return [("Polygon", [contour + contour[:1]]), ("LineString", contour + contour[:1])]


def ouvrages(entites: list[dict]) -> None:
    """Un objet par id_monde (§ 7.3.7), aux arêtes exactes des pièces : dalle à plat à la cote « haut » pour une
    surface, parement vertical de « haut » à « bas » le long d'une ligne ; un sommet à trois composantes (cale en
    plan incliné) porte sa propre cote de dessus, à la place de « haut ». Chaque objet a pour enfant sa collision,
    de suffixe -colonly, qui partage son maillage : il est déjà réduit aux arêtes du maître. Habillage : le dessus
    d'un ouvrage en surface porte l'image du sol, le reste la couleur de son matériau (« materiau » de la pièce)."""
    par_id = {}
    for entite in entites:
        par_id.setdefault(entite["properties"]["id_monde"], []).append(entite)
    for id_monde, pieces in par_id.items():
        sommets, faces, categorie = [], [], pieces[0]["properties"]["categorie"]
        dessine = 0   # nombre de faces qui portent l'image du sol : les premières
        for piece in sorted(pieces, key=lambda p: not (SOL and categorie == "ouvrage"
                                                       and p["geometry"]["type"] == "Polygon")):
            haut, bas = piece["properties"]["haut"], piece["properties"]["bas"]
            for forme, coordonnees in formes(piece["geometry"], piece["properties"]):
                if forme == "Polygon":
                    anneaux = [anneau[:-1] for anneau in coordonnees]   # GeoJSON referme chaque anneau
                    plats = [point for anneau in anneaux for point in anneau]
                    dessus = vers_le_haut(plats, tessellate_polygon(anneaux))
                    faces += [tuple(len(sommets) + k for k in f) for f in dessus]
                    sommets += [(*p[:2], [*p, haut][2]) for p in plats]
                    if SOL and categorie == "ouvrage" and piece["geometry"]["type"] == "Polygon":
                        dessine = len(faces)
                    if categorie == "tablier":   # en l'air : son dessous, tourné vers le bas
                        faces += [tuple(len(sommets) + k for k in f[::-1]) for f in dessus]
                        sommets += [(*p[:2], bas) for p in plats]
                else:   # face tournée vers la gauche du parcours
                    for a, b in zip(coordonnees, coordonnees[1:]):
                        faces.append(tuple(range(len(sommets), len(sommets) + 4)))
                        sommets += [(*a[:2], [*a, haut][2]), (*b[:2], [*b, haut][2]), (*b[:2], bas), (*a[:2], bas)]
        visible = objet(id_monde, sommets, faces, ["terrain_emerge", pieces[0]["properties"].get("materiau", categorie)]
                        [not dessine:], [0] * dessine + [1] * (len(faces) - dessine) if dessine else None)
        collision = bpy.data.objects.new(id_monde + "-colonly", visible.data)
        collision.parent = visible
        bpy.context.scene.collection.objects.link(collision)


def vues(zone: dict, balisage: bool) -> None:
    """Vues de contrôle de la zone assemblée, rendues depuis les .glb produits : dessus (orthographique, Nord en
    haut) et oblique (depuis le large vers les ouvrages), avec un plan d'eau au niveau moyen, où flottent pontons et
    bouées, et chaque remarquable de mobilier.json à son modèle livré. `balisage` : chaque bouée, balise et voyant
    du balisage.json livré, au modèle de la banque livrée."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene, cote = bpy.context.scene, zone["cote_m"]
    x_min, y_min, x_max, y_max = zone["emprise"]
    largeur, hauteur = x_max - x_min, y_max - y_min

    def importer(fichier: Path, position: Vector, cap: float = 0.0) -> None:
        bpy.ops.import_scene.gltf(filepath=str(fichier))
        for importe in bpy.context.selected_objects:
            if importe.parent is None:
                importe.location += position
                importe.rotation_mode = "XYZ"
                importe.rotation_euler.z = -math.radians(cap)   # façade (+Y ici) au cap grille, compté vers l'Est
            importe.hide_render = "-colonly" in importe.name

    livre = Path(zone["sortie"]).parents[1]   # build/godot
    for tuile in zone["tuiles"]:
        dossier, coin = Path(zone["sortie"]) / f"{tuile['i']}_{tuile['j']}", Vector((
            tuile["i"] * cote - x_min, tuile["j"] * cote - y_min, 0.0))
        for fichier in sorted(dossier.glob("*.glb")):
            importer(fichier, coin)
        if (dossier / "mobilier.json").exists():   # remarquables : leur modèle livré, posé comme le dit le contrat
            for p in json.loads((dossier / "mobilier.json").read_text(encoding="utf-8"))["placements"]:
                importer(livre / p["fichier"], coin + Vector((*p["position"], p["cote"])), p["rotation_deg"])
    if balisage:
        objets = json.loads((livre / "balisage.json").read_text(encoding="utf-8"))["objets"]
        modeles = json.loads((livre / "banque" / "catalogue.json").read_text(encoding="utf-8"))["modeles"]

        def pied(e: dict) -> Vector:
            """Pied d'un objet : au nœud « voyant » du modèle de son support, sinon à sa place, sur l'eau ou à sa
            cote."""
            porteur = objets.get(e["support"])
            if porteur and porteur["modele"]:
                return pied(porteur) + Vector((0.0, 0.0, modeles[porteur["modele"]]["noeuds"]["voyant"]))
            return Vector((e["x"] - x_min, e["y"] - y_min, 0.0 if e["flottant"] else e["cote"]))

        for e in objets.values():
            if e["modele"]:
                importer(livre / "banque" / modeles[e["modele"]]["chemin"], pied(e))
    eau = objet("mer", [(0, 0, 0), (largeur, 0, 0), (largeur, hauteur, 0), (0, hauteur, 0)], [(0, 1, 2, 3)],
                ["mer"]).data.materials[0]
    eau.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = COULEURS["mer"][3]
    eau.surface_render_method = "BLENDED"   # le fond se voit sous l'eau
    # Rendu des matériaux des .glb eux-mêmes, images et découpes des remarquables comprises (le rendu « Workbench »
    # ne découpe pas un matériau à masque : garde-corps, cages et fenêtres de nuit y sortent en aplats noirs), sous
    # un soleil au Sud-Ouest, qui éclaire les faces vues du large, et un ciel uni.
    scene.render.engine = "BLENDER_EEVEE"
    scene.view_settings.view_transform = "Standard"   # couleurs des matériaux sans courbe de rendu
    scene.world = bpy.data.worlds.new("ciel")
    ciel = scene.world.node_tree.nodes["Background"].inputs
    ciel["Color"].default_value, ciel["Strength"].default_value = (0.75, 0.80, 0.85, 1.0), CIEL
    soleil = bpy.data.objects.new("soleil", bpy.data.lights.new("soleil", "SUN"))
    soleil.data.energy = SOLEIL
    soleil.rotation_euler = Vector((0.5, 0.7, -0.5)).to_track_quat("-Z", "Y").to_euler()   # rayons vers le Nord-Est
    scene.collection.objects.link(soleil)

    def prendre(nom: str, position, visee, resolution, ortho=None) -> None:
        optique = bpy.data.cameras.new(nom)
        optique.clip_start, optique.clip_end = 1.0, 1e5
        if ortho:
            optique.type, optique.ortho_scale = "ORTHO", ortho
        camera = bpy.data.objects.new(nom, optique)
        scene.collection.objects.link(camera)
        camera.location = position
        camera.rotation_euler = (Vector(visee) - Vector(position)).to_track_quat("-Z", "Y").to_euler()
        scene.camera, scene.render.filepath = camera, str(Path(zone["apercus"]) / f"{nom}.png")
        scene.render.resolution_x, scene.render.resolution_y = resolution
        bpy.ops.render.render(write_still=True)

    centre = (largeur / 2, hauteur / 2)
    prendre("dessus", (*centre, 5000.0), (*centre, 0.0), (1600, round(1600 * hauteur / largeur)),
            ortho=max(largeur, hauteur))
    vue = zone["vue"]
    cible = Vector((vue["cible"][0] - x_min, vue["cible"][1] - y_min, 0.0))
    # ESTIME (cadrage) : œil élevé du cinquième du recul, soit une plongée de 11°
    oeil = cible + Vector((*vue["large"], 0.2)) * vue["recul"]
    prendre("oblique", oeil, cible, (1600, 900))
    for nom, (ox, oy, oz, cx, cy, cz) in zone["vues"].items():   # vues de la fiche, en coordonnées du monde
        prendre(nom, (ox - x_min, oy - y_min, oz), (cx - x_min, cy - y_min, cz), (1600, 900))


def main() -> None:
    global SOL, COTE, DECALE, IMAGE
    sys.stdout.reconfigure(encoding="utf-8")
    description, *options = sys.argv[sys.argv.index("--") + 1:]
    zone = json.loads(Path(description).read_text(encoding="utf-8"))
    COTE = zone.get("cote_m")
    COULEURS.update({nom: tuple(c) for nom, c in zone.get("couleurs", {}).items()})
    entree = Path(description).parent
    for tuile in () if options else zone["tuiles"]:
        # monde.py : chaque tuile dit son nom, sa sortie, son pas, la forme de ses nœuds et son origine
        nom = tuile["nom"] if "nom" in tuile else f"{tuile['i']}_{tuile['j']}"
        sortie = Path(tuile["sortie"]) if "sortie" in tuile else Path(zone["sortie"]) / nom
        pas = tuile["pas_m"] if "pas_m" in tuile else zone["pas_m"]
        forme = tuile.get("forme", [round(zone.get("cote_m", 0) / pas) + 3] * 2)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        SOL = entree / nom / "sol.png" if (entree / nom / "sol.png").exists() else None
        marge = np.fromfile(entree / nom / "sol.bin", "<f4").reshape(forme)
        masque = (np.fromfile(entree / nom / "masque.bin", "u1").reshape(forme[0] - 3, forme[1] - 3).astype(bool)
                  if "forme" in tuile else None)
        cadre = tuile.get("cadre")   # monde.py : carré [x, y, côté] de l'image du sol dans le repère de la tuile
        if cadre:
            COTE, DECALE, IMAGE = cadre[2], np.subtract(tuile["origine"], cadre[:2]), True
        ecart, gardes = terrain(marge, pas, zone["zh"], masque, tuile.get("origine", (0.0, 0.0)))
        exporter(sortie / "terrain.glb")
        if cadre:
            DECALE, IMAGE = -np.array(cadre[:2], float), False
        entites = json.loads((entree / nom / "maitre.geojson").read_text(encoding="utf-8"))["features"]
        for fichier, flottant in (("ouvrages.glb", False), ("flottants.glb", True)):
            pieces = [e for e in entites if (e["properties"]["categorie"] == "flottant") == flottant]
            if pieces:
                bpy.ops.wm.read_factory_settings(use_empty=True)
                ouvrages(pieces)
                exporter(sortie / fichier)
        print(f">> {nom} : terrain sur {gardes} nœuds gardés de {(forme[0] - 2) * (forme[1] - 2)}, écart max "
              f"{ecart:.3f} m ; {len({e['properties']['id_monde'] for e in entites})} ouvrages")
    SOL = None
    if "apercus" in zone:   # monde.py : pas de vues
        vues(zone, "--balisage" in options)
        print(f">> vues de contrôle : {zone['apercus']}")


main()

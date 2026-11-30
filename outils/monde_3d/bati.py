# ETDEL © 2026 — bâti collé d'une zone : volumes en peu de polygones depuis les emprises du maître, un .glb par tuile
"""Bâti d'une zone (docs/30_monde.md, § 7.9.3 « Bâti ressemblant », § 7.8.4), appelé par outils/monde_3d/generer.py.

Chaque bâtiment (BUISGL_A) et réservoir (SILTNK_A) du maître devient un volume : son emprise simplifiée, des murs
verticaux du sol à l'égout (`x3d_hauteur`), un toit jusqu'au faîtage (`HEIGHT` + PM du coefficient 95). Le détail des
façades est porté par l'image de son style de murs (`x3d_gabarit` = « murs/toit »), dessinée et répétée ; le toit est
d'une couleur unie, mesurée (palette : banque/bati/, outils/monde_3d/banque_bati.py). Les volumes d'une tuile sont
collés dans un seul .glb, nœud « corps », une primitive par style de murs (« mur_<style> ») et une par couleur de toit
(« toit_<classe> ») : sommets en mètres depuis le coin sud-ouest de la tuile, Y = cote au-dessus du niveau moyen
(§ 7.3.3). Un bâtiment va dans la tuile de son centre et peut en déborder. Un style de murs à `variantes` (palette)
donne à sa primitive « mur_<style> » une couleur de sommets (COLOR_0, octets normalisés RGBA, multiplicateur linéaire
de l'image ≤ 1) : la teinte de chaque bâtiment, choisie d'après son id_monde (CRC-32), la même dans « corps » et
« detail » ; sommets, triangles, matériaux et registre n'en dépendent pas. Un lecteur qui ignore COLOR_0 montre
l'image seule, à la teinte la plus claire du style.

Nœuds du .glb d'une tuile (contrat du monde, décision de l'orchestrateur du 18/11/2026 ; écrits aussi dans monde.json,
clé « bati », par donnees_moteur.py ; lus par Phileas d'après leur nom, index et anneaux inchangés) :
    corps   tous les bâtiments de la tuile, chacun une fois : murs, rez-de-chaussée dessiné des bâtiments vus de l'eau à
            moins de 300 m, toit tiré du LiDAR HD de ceux vus à moins de 1 km (bati_enrichi.py). Affiché à tout
            l'anneau « moyen » (§ 7.5.3) : DISTANCES["corps"] = None.
    detail  ce qui sort de l'emprise des bâtiments vus à moins de 300 m : corniches, débords des toits à deux pans
            (dessus, sous-face, chant). Rien sur un plan du corps : il s'ajoute au corps, ne le remplace jamais ; une
            lecture qui l'ignore ou l'affiche toujours reste juste. Absent d'une tuile qui n'en a pas. Caché au-delà de
            DISTANCES["detail"].
    simple  pas fait (version allégée du lointain) : dans le même .glb, chargé en entier, il ajouterait octets et
            temps de lecture (au Havre et à Port 2000 : 29 018 triangles, environ 2,1 Mo) pour en ôter environ 9 800 au
            loin ; au-delà de 1 km un bâtiment est celui de bati.py dans « corps ». Phileas ne doit pas l'attendre.
Distance d'un nœud : de la caméra au quadrilatère `coins` de la tuile z/x/y que nomme le fichier, comme les anneaux
(§ 7.5.3, tuiles/index.json) ; un bâtiment déborde au plus de sa demi-taille. Si Phileas emploie
GeometryInstance3D.visibility_range_end de Godot, vérifier d'où Godot mesure (centre de la boîte du nœud, non vérifié
ici) et y ajouter alors la demi-diagonale de cette boîte (environ 560 m au 15, 2,3 km au 13).
Forme du toit, d'après l'écart h du faîtage à l'égout :
    plat    h ≤ PANS_MIN, et tout réservoir (cylindre uni) : murs montés jusqu'au faîtage, toit à plat ;
    pans    PANS_MIN < h ≤ TOUR_MIN : l'emprise en retrait de RETRAIT_PANS fois son rayon inscrit est portée au faîtage,
            les pans vont de l'égout à ce retrait ; une aile plus étroite que le retrait reste à plat à l'égout ; un
            pan plus raide que PENTE_MAX (emprise étroite, faîtage faux) abaisse le faîtage construit jusqu'à elle ;
    etage   h > TOUR_MIN (tour sur corps bas), ou toit-terrasse à h > PANS_MIN (étage en retrait, édicule) : toit à
            plat à l'égout, et un second volume à murs verticaux sur l'emprise en retrait de RETRAIT_ETAGE fois son
            rayon inscrit, à plat au faîtage.
Un retrait qui échoue (vide, ou triangulation qui ne couvre pas la surface) retombe en toit plat, et il est compté.
Image d'un mur : un nombre entier de travées par pan et d'étages du sol à son sommet, comme les immeubles Perret de
la bibliothèque d'ETDEL ; v = 0 en haut du mur. Un pan de moins d'une demi-travée de long, ou un mur de moins d'un
demi-étage de haut, est aveugle : mur nu, sans fenêtre.

Faîtage construit, contrat que la recette applique bâtiment par bâtiment (décision de l'orchestrateur du 19/11/2026 :
le maître porte la mesure, la pente bornée est une règle de construction 3D) :
    - registre de construire et, dans chaque .glb, `extras.abaisse` du nœud « corps » : {id_monde: {"m": a, "motif":
      "pente bornée à 60°"}} pour chaque bâtiment de la tuile dont un pan dépassait PENTE_MAX ; a > 0, en m, au cm ;
    - bâtiment inscrit : plus haut sommet de ses faces = HEIGHT + PM du coefficient 95 − a ; les autres : = HEIGHT + PM
      du coefficient 95 (tolérance de la recette dans les deux cas) ; égout et emprise inchangés (hors `pose_sol`,
      ci-dessous : faîtage et égout y sont ceux de la pose) ;
    - tout bâtiment : triangles de toit (matériaux « toit_* », dessus du cône « mur_reservoir ») de plus de AIRE_PENTE
      m² en plan à PENTE_MAX au plus, à 0,1° près (sommets en simple précision).
Bâtiment posé sur le sol 3D (décision d'ETDEL du 19/11/2026 : « On crée les bâtiments et on les pose sur notre sol
3D ») : un bâtiment dont le faîtage du maître n'est pas au-dessus du sol 3D le long de ses murs (son plus bas) est posé
au plus bas du sol affiché le long de ses murs (`sol_pose`, monde.py : le terrain des grilles, nœuds de terrain.glb,
dessus des dalles compris), avec sa hauteur propre : faîtage (et égout) du maître moins le sol de sa source (`sol_source`, fourni par
monde.py : `altitude_minimale_sol` de la BD TOPO − nm_ign69, à défaut médiane du MNT de [sources].bati sur l'emprise,
comme outils/monde_s57/bati.py). Il n'est pas enrichi (le LiDAR HD le mesure en cotes absolues, pas posé). Contrat :
    - registre de construire, entrée `pose_sol`, et dans chaque .glb `extras.pose_sol` du nœud « corps », à côté de
      `abaisse` : {id_monde: {"base": cote du pied en m NM, "hauteur": hauteur propre (faîtage − sol de la source) en
      m, "motif": MOTIF_POSE}}, l'une et l'autre au cm ;
    - bâtiment inscrit : plus haut sommet de ses faces = base + hauteur (− a s'il est aussi dans `abaisse`).
Cuve dessinée d'après le MNS (bati_enrichi.cuve, toit fixe ou flottant), contrat de la recette (orchestrateur, 20/11/2026) :
    - registre de construire, entrée `cuves`, et dans chaque .glb `extras.cuves` du nœud « corps » : {id_monde: {"forme":
      "flottant" | "fixe", "robe": cote du haut de la robe, "pont": cote du pont ou None, "sommet": cote du plus haut
      point construit}}, au cm ;
    - sommet = HEIGHT + PM du coefficient 95 ; flottant : robe = sommet, pont < robe ; fixe : robe < sommet (pointe du
      cône au faîtage du maître, robe et flèche d'après le MNS) ; une cuve ni fixe ni flottante n'est pas inscrite.
Sans `sol_source` (generer.py, banque_bati.py, bati_enrichi --identite), un tel bâtiment n'est pas construit (motif
« faîtage sous le sol du monde »), comme avant.
"""

import json
import struct
import zlib

import numpy as np
import shapely

from outils.chemins import BANQUE
from outils.monde_s57 import gabarit

PALETTE = BANQUE / "bati" / "palette.json"
PANS_MIN = 1.0     # m : en deçà, toit plat (consigne de la tâche du 13/11/2026)
TOUR_MIN = 10.0    # m : au-delà, tour sur corps bas et non toit en pente (journal du maître : 103 bâtiments)
# ESTIME (choix de construction, à juger sur les vues ; aucune source ne donne la forme d'un toit) :
SEUIL_EMPRISE = 5.0    # m² : en deçà un bâtiment n'est pas construit ; un carré de cette aire a 2,2 m de côté, moins
                       # qu'une travée de la palette : ni fenêtre à dessiner, ni silhouette vue de l'eau
TOLERANCE = 0.5        # m : simplification de l'emprise (Douglas-Peucker) ; un décrochement de façade plus petit
                       # (pilastre, balcon) ne se voit pas à 200 m, et c'est le sixième d'une travée
RETRAIT_PANS = 0.9     # du rayon du plus grand cercle inscrit : à 1, le faîte serait une arête ; 0,9 laisse un plat
                       # étroit au faîtage, qui ne se voit pas d'en bas, et garde un retrait non dégénéré
RETRAIT_ETAGE = 0.5    # du même rayon : le volume haut au milieu de l'emprise, faute de savoir où il est
PENTE_MAX = 60.0       # degrés : pente d'un pan au plus. Toits d'ardoise les plus raides du bâti courant du Havre, 45 à
                       # 60° (vues de l'eau) ; un brisis de mansarde plus raide est court. Au-delà, la pente vient d'une
                       # emprise étroite ou d'un faîtage faux (LHV-BUISGL-2358 : 80°, faîtage de la tour voisine) : le
                       # faîtage construit est abaissé jusqu'à elle (pans bas, registre `abaisse`), celui du maître ne
                       # change pas
AIRE_PENTE = 0.05      # m² en plan : triangle de toit plus petit ignoré pour la pente (moins d'un carré de 0,22 m de côté,
                       # sous le pixel au-delà de 350 m ; éclats de la triangulation aux angles)
PAS_PIED = 1.0         # m : pas des points où le sol est lu le long des murs (comme generer.PAS_PIED)
RUGOSITE = 0.85        # celle des façades des modèles de la bibliothèque d'ETDEL (perret_front_sud.glb)
AVEUGLE = 0.125        # abscisse de l'image prise pour un pan aveugle : du mur nu dans toutes les images de la palette
                       # (banque_bati.STYLES : entre le bandeau de gauche et la fenêtre)
# Distance (m) au-delà de laquelle Phileas cache chaque nœud (en tête du fichier) ; None : jamais. ESTIME, d'après la
# taille d'une fenêtre à l'écran : vue de Phileas de 40° sur 1 080 pixels (socle/postes_vue.gd), un pixel couvre
# 0,65 mrad ; à 600 m une fenêtre (0,87 m de large, palette « reconstruction ») fait 2 pixels, la corniche et le débord
# (0,3 à 0,4 m) un seul : au-delà, le détail ne se voit plus.
DISTANCES = {"corps": None, "detail": 600.0}
# Part du pied (points tous les PAS_PIED) sous le niveau moyen (sol <= 0) au-delà de laquelle le bâtiment reste posé au
# plus bas de tout son pied, fond compris ; en deçà il est posé au plus bas de sa seule partie à terre. # ESTIME :
# vues de RPJ-BUISGL-3239 (emprise débordant sur l'eau, mur jusqu'au fond), PDM-BUISGL-15769 (99 % du pied en eau,
# suspendu au-dessus de l'eau si posé à terre), 15846 et LHV-BUISGL-8544 (captures monde_tuiles, étude du 30/11/2026).
PART_EAU_MAX = 0.5
MOTIF_POSE = "faîtage sous le sol 3D, posé sur le sol 3D (décision d'ETDEL du 19/11/2026)"   # lu par la recette


def forme(toit: str, h: float, reservoir: bool) -> str:
    """Forme du toit (en tête du fichier) pour un écart h du faîtage à l'égout."""
    if reservoir or h <= PANS_MIN:
        return "plat"
    return "etage" if h > TOUR_MIN or toit == "terrasse" else "pans"


def murs(surface, bas: float, sol: float, haut: float, travee: float, etage: float) -> tuple:
    """Murs verticaux de `bas` à `haut` le long des anneaux d'une surface, quatre sommets par pan : positions (Est,
    Nord, cote), normales vers le dehors, (u, v) de l'image, triangles. `sol` : cote d'où se comptent les étages."""
    c = [shapely.get_coordinates(a) for p in shapely.get_parts(shapely.orient_polygons(surface))
         for a in (p.exterior, *p.interiors)]   # matière à gauche du parcours : le dehors est à droite
    a, b = np.concatenate([r[:-1] for r in c]), np.concatenate([r[1:] for r in c])
    garde = np.hypot(*(b - a).T) > 1e-3   # un pan plus court ne tient pas dans les sommets en simple précision
    a, b = a[garde], b[garde]
    d, l = b - a, np.hypot(*(b - a).T)
    etages = round((haut - sol) / etage)
    # moins d'une demi-travée de long, ou d'un demi-étage de haut : pan aveugle, une colonne de mur nu de l'image
    u, v = np.rint(l / travee) * (etages >= 1), (haut - bas) / ((haut - sol) / etages if etages >= 1 else etage)
    u0, u1 = np.where(u == 0, AVEUGLE, 0.0), np.where(u == 0, AVEUGLE, u)
    k, zero = len(a), np.zeros(len(a))
    p = np.stack([np.column_stack([a, zero + bas]), np.column_stack([b, zero + bas]),
                  np.column_stack([b, zero + haut]), np.column_stack([a, zero + haut])], axis=1).reshape(-1, 3)
    n = np.repeat(np.column_stack([d[:, 1] / l, -d[:, 0] / l, zero]), 4, axis=0)
    uv = np.stack([np.column_stack([u0, zero + v]), np.column_stack([u1, zero + v]),
                   np.column_stack([u1, zero]), np.column_stack([u0, zero])], axis=1).reshape(-1, 2)
    t = (4 * np.arange(k)[:, None] + (0, 1, 2, 0, 2, 3)).reshape(-1, 3)
    return p, n, uv, t


def faces(surface, cote) -> tuple | None:
    """Toit d'une surface, sur ses seuls sommets (triangulation de Delaunay contrainte) : positions, normales,
    (u, v) nuls, triangles. `cote` : cote de tous les sommets, ou fonction (x, y) → cotes, et alors trois sommets
    par triangle, à sa normale. None si les triangles ne couvrent pas la surface."""
    xy = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(surface))).reshape(-1, 4, 2)
    xy = xy[:, :3]
    (ux, uy), (vx, vy) = (xy[:, 1] - xy[:, 0]).T, (xy[:, 2] - xy[:, 0]).T
    aire = (ux * vy - uy * vx) / 2
    if not len(xy) or abs(np.abs(aire).sum() - surface.area) > 1e-6 * surface.area:
        return None
    xy[aire < 0] = xy[aire < 0][:, ::-1]   # sens trigonométrique vu de dessus : normale vers le haut
    xy = xy[np.abs(aire) > 1e-6].reshape(-1, 2)
    if not callable(cote):   # à plat : sommets partagés par les triangles, une seule normale
        uniques, rangs = np.unique(xy, axis=0, return_inverse=True)
        return (np.column_stack([uniques, np.full(len(uniques), cote)]), np.tile((0.0, 0.0, 1.0), (len(uniques), 1)),
                np.zeros((len(uniques), 2)), rangs.reshape(-1, 3))
    p = np.column_stack([xy, cote(xy)])
    n = np.cross(p[1::3] - p[0::3], p[2::3] - p[0::3])
    n = np.repeat(n / np.linalg.norm(n, axis=1, keepdims=True), 3, axis=0)
    return p, n, np.zeros((len(p), 2)), np.arange(len(p)).reshape(-1, 3)


def pente(partie: tuple) -> float:
    """Tangente de la plus forte pente des triangles d'une partie de toit (bati.faces) de plus de AIRE_PENTE en plan."""
    p, t = partie[0], partie[3]
    tri = p[t]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    garde = np.abs(n[:, 2]) / 2 > AIRE_PENTE
    return float((np.hypot(n[garde, 0], n[garde, 1]) / np.abs(n[garde, 2])).max(initial=0.0))


def volume(emprise, bas: float, sol: float, egout: float, faitage: float, genre: str, travee: float,
           etage: float) -> tuple:
    """Volume d'un bâtiment sur son emprise (simplifiée, en mètres depuis le coin de sa tuile), murs depuis `bas` :
    (parties des murs, parties du toit, forme construite) ; une partie = (positions, normales, uv, triangles). Pans plus
    raides que PENTE_MAX : faîtage construit abaissé jusqu'à elle."""
    if genre != "plat":
        recul = (RETRAIT_PANS if genre == "pans" else RETRAIT_ETAGE) * shapely.maximum_inscribed_circle(emprise).length
        # angles vifs, qui gardent les arêtes d'un toit ; à un angle rentrant ils rongent plus que le recul et peuvent
        # ne rien laisser : angles arrondis alors, en un seul segment
        retrait = next((r for r in (shapely.buffer(emprise, -recul, join_style="mitre"),
                                    shapely.buffer(emprise, -recul, quad_segs=1)) if not r.is_empty), shapely.Polygon())
        bande = shapely.difference(emprise, retrait)
        if not retrait.is_empty and shapely.is_valid(bande) and not bande.is_empty:
            en_pente = genre == "pans"   # bande en pente de l'égout au retrait, ou à plat à l'égout
            couvrir = lambda haut: [faces(bande, (lambda xy: np.where(shapely.distance(shapely.points(xy), retrait)
                                                                      < 1e-6, haut, egout)) if en_pente else egout),
                                    faces(retrait, haut)]
            toits = couvrir(faitage)
            if en_pente and None not in toits and pente(toits[0]) > np.tan(np.radians(PENTE_MAX)):
                # la pente d'un pan est proportionnelle à la hauteur du toit : faîtage ramené à PENTE_MAX
                faitage = egout + (faitage - egout) * np.tan(np.radians(PENTE_MAX)) / pente(toits[0])
                toits = couvrir(faitage)
            if None not in toits:
                hauts = [] if en_pente else [murs(retrait, egout, egout, faitage, travee, etage)]
                return [murs(emprise, bas, sol, egout, travee, etage), *hauts], toits, genre
    plat = faces(emprise, faitage)
    if plat is None:
        raise ValueError("emprise que sa triangulation ne couvre pas : à corriger au maître")
    return [murs(emprise, bas, sol, faitage, travee, etage)], [plat], "plat"


def lineaire(couleur) -> list[float]:
    """Couleur sRGB sur 255 en facteur linéaire de glTF (CEI 61966-2-1)."""
    c = np.asarray(couleur, float) / 255.0
    return [round(float(v), 4) for v in np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)]


def glb(parties: list[dict], generateur: str, detail: list[dict] = (), abaisse: dict | None = None,
        pose_sol: dict | None = None, cuves: dict | None = None) -> bytes:
    """.glb à un nœud « corps » et un maillage, une primitive par partie : {nom (du matériau), couleur (sRGB sur 255,
    ou None : blanc), image (octets PNG, ou None), positions (Est, Nord, cote), normales, uv, triangles} ; avec
    `detail`, un second nœud « detail » de même forme, matériaux (et images) partagés par nom. glTF est « +Y up » :
    X = Est, Y = haut, −Z = Nord (§ 7.3.3). Sans `detail`, les octets sont ceux d'avant les nœuds. `abaisse`,
    `pose_sol`, `cuves` : {id_monde: entrée du registre}, écrits dans `extras` du nœud « corps » (en tête du fichier)."""
    extras = {k: v for k, v in (("abaisse", abaisse), ("pose_sol", pose_sol), ("cuves", cuves)) if v}
    vues, accesseurs, tampon = [], [], bytearray()

    def acces(valeurs: np.ndarray, cible: int, bornes: bool = False) -> int:
        tampon.extend(b"\0" * (-len(tampon) % 4))
        vues.append({"buffer": 0, "byteOffset": len(tampon), "byteLength": valeurs.nbytes, "target": cible})
        tampon.extend(valeurs.tobytes())
        octet = valeurs.dtype == np.uint8   # couleur de sommets : octets normalisés
        accesseurs.append({"bufferView": len(vues) - 1, "count": len(valeurs),
                           "componentType": 5121 if octet else 5125 if valeurs.dtype.kind == "u" else 5126,
                           **({"normalized": True} if octet else {}),
                           "type": {1: "SCALAR", 2: "VEC2", 3: "VEC3", 4: "VEC4"}[valeurs.shape[1]],
                           **({"min": valeurs.min(0).tolist(), "max": valeurs.max(0).tolist()} if bornes else {})})
        return len(accesseurs) - 1

    def y_haut(v: np.ndarray) -> np.ndarray:
        return np.column_stack([v[:, 0], v[:, 2], -v[:, 1]]).astype("<f4")

    maillages, materiaux, images, rangs = [], [], [], {}
    for noeud, liste in (("corps", parties), ("detail", detail)):
        primitives = []
        for partie in liste:
            primitives.append({"attributes": {"POSITION": acces(y_haut(partie["positions"]), 34962, bornes=True),
                                              "NORMAL": acces(y_haut(partie["normales"]), 34962),
                                              **({"TEXCOORD_0": acces(partie["uv"].astype("<f4"), 34962)}
                                                 if partie["image"] else {}),   # sans image : couleur unie
                                              **({"COLOR_0": acces(partie["couleurs"], 34962)}
                                                 if partie.get("couleurs") is not None else {})},
                               "indices": acces(partie["triangles"].astype("<u4").reshape(-1, 1), 34963),
                               "material": rangs.setdefault(partie["nom"], len(materiaux))})
            if rangs[partie["nom"]] < len(materiaux):   # matériau déjà écrit (par le corps)
                continue
            surface = {"baseColorFactor": [*lineaire(partie["couleur"] or (255, 255, 255)), 1.0],
                       "metallicFactor": 0.0, "roughnessFactor": RUGOSITE}
            if partie["image"]:
                surface["baseColorTexture"] = {"index": len(images)}
                images.append(partie["image"])
            materiaux.append({"name": partie["nom"], "pbrMetallicRoughness": surface})
        if primitives:
            maillages.append({"name": noeud, "primitives": primitives})
    gltf = {"asset": {"version": "2.0", "generator": generateur}, "scene": 0,
            "scenes": [{"nodes": list(range(len(maillages)))}],
            "nodes": [{"name": m["name"], "mesh": k, **({"extras": extras} if extras and k == 0 else {})}
                      for k, m in enumerate(maillages)], "meshes": maillages,
            "materials": materiaux}
    if images:   # images répétées dans les deux sens, comme celles des modèles de la bibliothèque
        gltf |= {"samplers": [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}],
                 "textures": [{"source": k, "sampler": 0} for k in range(len(images))], "images": []}
        for image in images:
            tampon.extend(b"\0" * (-len(tampon) % 4))
            vues.append({"buffer": 0, "byteOffset": len(tampon), "byteLength": len(image)})
            gltf["images"].append({"mimeType": "image/png", "bufferView": len(vues) - 1})
            tampon.extend(image)
    tampon.extend(b"\0" * (-len(tampon) % 4))
    gltf |= {"accessors": accesseurs, "bufferViews": vues, "buffers": [{"byteLength": len(tampon)}]}
    texte = json.dumps(gltf, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    texte += b" " * (-len(texte) % 4)
    return (struct.pack("<4sII", b"glTF", 2, 28 + len(texte) + len(tampon))
            + struct.pack("<I4s", len(texte), b"JSON") + texte + struct.pack("<I4s", len(tampon), b"BIN\0") + tampon)


def parties(morceaux: dict, palette: dict, teintes: dict | None = None) -> list[dict]:
    """Parties d'un .glb (glb) depuis {matériau: [(positions, normales, uv, triangles)]}, dans l'ordre des noms :
    morceaux d'un même matériau collés, image et couleur prises à la palette. `teintes` : {matériau: [(sommets,
    variante)]}, dans l'ordre des morceaux (construire) : couleur de sommets, la variante de la palette de chacun."""
    sortie = []
    for nom, liste in sorted(morceaux.items()):
        genre, cle = nom.split("_", 1)
        entree = palette[{"mur": "murs", "toit": "toits"}.get(genre, genre)][cle]   # « rdc » : bati_enrichi.py
        rangs = np.cumsum([0, *(len(m[0]) for m in liste)])
        couleurs = None
        if teintes and nom in teintes:
            octets = np.rint(np.asarray(entree["variantes"]) * 255).astype(np.uint8)
            octets = np.column_stack([octets, np.full(len(octets), 255, np.uint8)])   # RGBA, alpha 1
            couleurs = np.concatenate([np.repeat(octets[[k]], n, axis=0) for n, k in teintes[nom]])
            assert len(couleurs) == rangs[-1], (nom, len(couleurs), rangs[-1])
        sortie.append({"nom": nom, "couleur": entree.get("couleur"), "couleurs": couleurs,
                       "image": entree.get("octets") or ((PALETTE.parent / entree["image"]).read_bytes()
                                                         if entree.get("image") else None),
                       "positions": np.concatenate([m[0] for m in liste]),
                       "normales": np.concatenate([m[1] for m in liste]), "uv": np.concatenate([m[2] for m in liste]),
                       "triangles": np.concatenate([m[3] + r for m, r in zip(liste, rangs)])})
    return sortie


def plus_bas_a_terre(z) -> float:
    """Plus bas des cotes `z` du sol le long du pied : sur la seule partie à terre (> 0 m NM) si l'eau couvre au plus
    PART_EAU_MAX du pied, sinon sur tout le pied."""
    z = np.asarray(z, float)
    terre = z > 0.0
    return float(z[terre].min() if terre.any() and 1.0 - terre.mean() <= PART_EAU_MAX else z.min())


def construire(maitre: dict, pm95: float | dict, sol, remarquables: list[tuple], cote: int, garde: float,
               enrichir=None, sol_source=None, sol_pose=None) -> tuple:
    """Bâti du maître par tuile : ({(i, j): octets du .glb}, registre). `enrichir` : étape facultative, sans elle les
    octets d'avant (outils/monde_3d/bati_enrichi.py, par défaut dans monde.py : toits du LiDAR HD, rez-de-chaussée,
    corniches, débords du nœud « detail » ; registre : `enrichi`, et `plages_detail` comme `plages` dans le nœud
    « detail »). `sol` : fonction (x, y) → cote du sol du monde,
    ou {id_monde: fonction} ; `remarquables` : (id_monde, modèle, emprise au sol) des remarquables posés ; `cote` :
    côté d'une tuile, ou fonction (x, y) → (clé de tuile, coin sud-ouest), (None, None) hors des tuiles écrites ;
    `pm95` : PM du coefficient 95, ou {id_monde: PM95 de son maître} ;
    `garde` : ce dont les murs descendent sous le sol le plus bas le long d'eux, pour que rien ne flotte.
    Registre, {id_monde: entrée} : pour un bâtiment construit, tuile, forme, forme voulue quand elle a échoué
    (`retombe`), sol (le plus bas le long des murs), bas des murs, `abaisse` ({"m": mètres dont le faîtage construit est
    sous celui du maître, "motif"} : pente bornée, en tête du fichier), et `plages`, {matériau: [premier sommet, sommets,
    premier triangle, triangles]} dans la primitive de ce matériau, et `mord` (part, id_monde, modèle) quand un
    remarquable couvre plus du dixième de son emprise sans en couvrir la moitié, et `pose_sol` (en tête du fichier) ;
    pour les autres, `motif` : couvert pour plus de la moitié par un remarquable, emprise sous SEUIL_EMPRISE, ou
    faîtage sous le sol du monde (sans `sol_source` : fonction objet du maître → sol de sa source, m NM). `sol_pose` :
    fonction (x, y) → cote du sol affiché, ou {id_monde: fonction}, d'où se prend la base d'un bâtiment posé (son plus
    bas le long des murs) ; sans elle, `sol`."""
    palette = json.loads(PALETTE.read_text(encoding="utf-8"))
    if enrichir:
        palette = enrichir.preparer(palette)
    arbre = shapely.STRtree([g for _, _, g in remarquables])
    morceaux, comptes, registre, teintes = {}, {}, {}, {}
    for o in (o for couche in gabarit.BATI for o in maitre[couche]):
        emprise, style = o["geometry"], (o["x3d_gabarit"] or "").split("/")
        if o["HEIGHT"] is None or len(style) != 2 or style[0] not in palette["murs"] or style[1] not in palette["toits"]:
            raise SystemExit(f"{o['id_monde']} : sans HEIGHT, ou style « {o['x3d_gabarit']} » hors de la palette du bâti "
                             f"({PALETTE}) : maître à compléter, ou palette (outils/monde_3d/banque_bati.py)")
        couvert = max(((emprise.intersection(remarquables[k][2]).area / emprise.area, *remarquables[k][:2])
                       for k in arbre.query(emprise, predicate="intersects")), default=(0.0,))
        if couvert[0] > 0.5:   # le modèle du remarquable le porte déjà (contrat de la tâche du 13/11/2026)
            registre[o["id_monde"]] = {"motif": f"couvert par {couvert[1]} ({couvert[2]})", "part": round(couvert[0], 2)}
            continue
        if emprise.area < SEUIL_EMPRISE:
            registre[o["id_monde"]] = {"motif": f"emprise de moins de {SEUIL_EMPRISE:g} m²"}
            continue
        centre = emprise.centroid
        if callable(cote):
            cle, coin = cote(centre.x, centre.y)
        else:
            cle = int(centre.x // cote), int(centre.y // cote)
            coin = (cle[0] * cote, cle[1] * cote)
        if cle is None:   # hors de toute tuile écrite (pyramide du monde)
            registre[o["id_monde"]] = {"motif": "hors des tuiles écrites"}
            continue
        simple = shapely.simplify(emprise, TOLERANCE, preserve_topology=True)
        pied = shapely.get_coordinates(shapely.segmentize(simple.boundary, PAS_PIED))
        faitage = o["HEIGHT"] + (pm95[o["id_monde"]] if isinstance(pm95, dict) else pm95)
        egout = faitage if o["x3d_hauteur"] is None else o["x3d_hauteur"]   # sans égout au maître : toit plat
        plus_bas = plus_bas_a_terre((sol[o["id_monde"]] if isinstance(sol, dict) else sol)(pied[:, 0], pied[:, 1]))
        pose = None
        if faitage <= plus_bas and sol_source is None:
            registre[o["id_monde"]] = {"motif": "faîtage sous le sol du monde", "faitage": faitage, "sol": plus_bas}
            continue
        if faitage <= plus_bas:   # posé au plus bas du sol 3D avec sa hauteur propre (en tête du fichier), au cm
            source = sol_source(o)
            affiche = (plus_bas if sol_pose is None else plus_bas_a_terre((sol_pose[o["id_monde"]] if isinstance(sol_pose, dict)
                                                                            else sol_pose)(pied[:, 0], pied[:, 1])))
            pose = {"base": round(affiche, 2), "hauteur": round(faitage - source, 2), "motif": MOTIF_POSE}
            if not pose["hauteur"] > 0:
                raise SystemExit(f"{o['id_monde']} : faîtage {faitage:.2f} m NM pas au-dessus du sol de sa source "
                                 f"({source:.2f} m NM) : maître à relire")
            faitage, egout = pose["base"] + pose["hauteur"], pose["base"] + (egout - source)
        mur = palette["murs"][style[0]]
        voulue = forme(style[1], faitage - egout, o["id_monde"].split("-")[1] == "SILTNK")
        bas = min(plus_bas, egout) - garde   # un égout sous le sol : le mur garde la hauteur de la garde
        # posé : pas enrichi, le LiDAR HD le mesure en cotes absolues, pas sur le sol 3D
        enrichi = enrichir(o, simple, coin, bas, garde, egout, faitage, voulue) if enrichir and not pose else None
        details = ()
        if enrichi:   # [(matériau, parties)] du corps, puis du détail, forme, note
            matieres, details, faite, note = enrichi
        else:
            pans, toits, faite = volume(shapely.transform(simple, lambda p: p - coin), bas, bas + garde,
                                        egout, faitage, voulue, mur.get("travee_m", 1.0), mur.get("etage_m", 1.0))
            # le toit d'un réservoir, uni, est du matériau de ses murs
            matieres = ((f"mur_{style[0]}", pans + (toits if style[0] == "reservoir" else [])),
                        (f"toit_{style[1]}", [] if style[0] == "reservoir" else toits))
        haut = max(float(m[0][:, 2].max(initial=-np.inf)) for _, liste in matieres for m in liste)   # faîtage construit
        entree = registre[o["id_monde"]] = {"tuile": list(cle), "forme": faite, "sol": plus_bas, "bas": bas, "plages": {},
                                            **({"abaisse": {"m": round(float(faitage - haut), 2), "motif": f"pente bornée à {PENTE_MAX:g}°"}}
                                               if haut < faitage - 1e-3 else {}),
                                            **({"plages_detail": {}} if any(l for _, l in details) else {}),
                                            **({"retombe": voulue} if faite != voulue and not enrichi else {}),
                                            **({"mord": [round(couvert[0], 2), *couvert[1:]]} if couvert[0] > 0.1 else {}),
                                            **({"pose_sol": pose} if pose else {}),
                                            **({"enrichi": note} if enrichi else {}),
                                            **({"cuves": note["cuve"] | {"sommet": round(haut, 2)}}
                                               if enrichi and "cuve" in note else {})}
        variantes = mur.get("variantes")
        # teinte du bâtiment : stable d'une production à l'autre (id_monde), sans le hash() de Python, qui varie
        variante = zlib.crc32(o["id_monde"].encode()) % len(variantes) if variantes else None
        for noeud, plages, liste_m in (("corps", "plages", matieres), ("detail", "plages_detail", details)):
            for nom, liste in liste_m:
                if liste and variante is not None and nom == f"mur_{style[0]}":
                    teintes.setdefault((*cle, noeud), {}).setdefault(nom, []).append(
                        (sum(len(m[0]) for m in liste), variante))
                if liste:
                    debut = comptes.setdefault((*cle, noeud, nom), [0, 0])   # déjà dans cette primitive de ce nœud
                    sommets, triangles = sum(len(m[0]) for m in liste), sum(len(m[3]) for m in liste)
                    entree[plages][nom] = [debut[0], sommets, debut[1], triangles]
                    debut[0] += sommets
                    debut[1] += triangles
                    morceaux.setdefault(cle, {}).setdefault(noeud, {}).setdefault(nom, []).extend(liste)
    generateur = "ETDEL, outils/monde_3d/bati.py"
    inscrits = {"abaisse": {}, "pose_sol": {}, "cuves": {}}
    for i, e in sorted(registre.items()):
        for cle, par_tuile in inscrits.items():
            if cle in e:
                par_tuile.setdefault(tuple(e["tuile"]), {})[i] = e[cle]
    return {tuile: glb(parties(m["corps"], palette, teintes.get((*tuile, "corps"))), generateur,
                       parties(m.get("detail", {}), palette, teintes.get((*tuile, "detail"))),
                       inscrits["abaisse"].get(tuile), inscrits["pose_sol"].get(tuile), inscrits["cuves"].get(tuile))
            for tuile, m in sorted(morceaux.items())}, registre

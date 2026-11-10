# ETDEL © 2026 — inventaire de l'ancienne bibliothèque 3D et de son écart à la charte de modélisation (lecture seule)
"""Ce que contient la bibliothèque d'amers et de bâtiments à remettre à la charte (docs/30_monde.md, § 7.9.3).

    python -m outils.monde_3d.inventaire_bibliotheque

Lit, sans rien y modifier, chaque modèle de `sources/bibliotheque_3d_ancienne` (un .glb et sa fiche .json par dossier)
et de `sources/sketchup` (modèles reçus) ; écrit `build/inventaire_bibliotheque.csv`, une ligne par modèle, et affiche
les décomptes : origine, famille, écart à la charte critère par critère, Le Havre et baie de Seine.
`sources/releves_amers` ne contient aucun modèle (photographies et mesures) : il est seulement compté.

Repère d'un glTF : Y vers le haut. L'ancienne bibliothèque pose en plus X à l'Est vrai et Z au Sud vrai, l'origine au
sol, et prolonge le modèle sous le sol par une jupe (`jupe_sous_le_pied` de la fiche).
"""

import csv
import hashlib
import json
import math
import re
import struct
import tomllib
from collections import Counter
from urllib.parse import unquote

import numpy as np
import shapely

from outils.chemins import BUILD, CONFIG, SOURCES

ORIGINES = {"bibliotheque_3d_ancienne": "*/*.glb", "sketchup/glb": "*.glb", "sketchup/extrait": "*/*.gltf"}

TOLERANCE_POSITION_M = 0.05  # concordance de position exigée en recette (§ 7.10.1), reprise pour le pied et le centre
TOLERANCE_ECHELLE = 0.02     # ESTIME : les fiches arrondissent les hauteurs au décimètre, soit 2 % d'un objet de 5 m
TOLERANCE_AXES_DEG = 0.5     # ESTIME : à 50 m de l'origine, 0,5° déplace un angle de bâtiment de 0,44 m, sous l'écart visuel de 1 m admis en recette (§ 7.10.2)
ALLONGEMENT_ROND = 1.16      # emprise ronde : un hexagone régulier tient dans un rectangle de rapport 2 / √3 = 1,155 ; octogone et disque : 1
REMPLISSAGE_ROND = 0.9       # ESTIME : entre l'octogone, qui remplit 0,83 de son rectangle minimal (disque 0,79, hexagone 0,75), et le rectangle (1)
# ESTIME : rectangle des amers du § 1 « Le Havre et Cap de la Hève » de releves_amers/le_havre/LISTE_AMERS.md (positions
# de leurs fiches : 49,4570 à 49,5556° N, 0,0689 à 0,1997° E), arrondi à la minute d'arc vers l'extérieur ; l'emprise
# exacte de la zone pilote est une question ouverte (docs/30_monde.md, Questions ouvertes 3).
LE_HAVRE = {"ouest": 4 / 60, "est": 12 / 60, "sud": 49 + 27 / 60, "nord": 49 + 34 / 60}
REGION = tomllib.loads((CONFIG / "region_manche.toml").read_text(encoding="utf-8"))
ZONES = (("le_havre", LE_HAVRE), ("baie_de_seine", REGION["fenetre_demarrage"]), ("region", REGION["emprise"]))

FAMILLES = (  # premier motif reconnu au début du nom du modèle : l'ordre compte (chateau_eau avant chateau, mat_signaux avant mat)
    ("hors_monde", r"non_identifie_console|systeme_navigation|.*trawler"),  # consoles de passerelle, navires
    ("maquette_port", r"Calais$"),
    ("bati_type", r"type_"),
    ("portuaire", r"bollard|defense|duc_d_albe|grue|portique|rampe|conteneur|lampadaire|mat_eclairage|mat_signaux|passerelle|pieu|semi_remorque|tetrapode|tour_radar_port"),
    ("balisage", r"balise|marque_alignement"),
    ("phare_feu", r"phare|feu|ancien_phare|tour_ancien_phare"),
    ("chateau_eau", r"chateau_eau|reservoir"),
    # zone_d_activite… : nom par défaut de clochers du balisage SHOM (fiches « flèche/église »)
    ("eglise", r"eglise|chapel|abba|basilique|cathedrale|collegiale|couvent|monastere|prieure|enclos|notre_dame|saint|sacre_coeur|fleche|perpetuel|la_salette|la_vieille_eglise|ancien_temple|harfleur|zone_d_activite"),
    ("industrie", r"cheminee|centrale|cimenterie|silo|usine|terminal|torchere|eolienne|sous_station"),
    ("tour_mat", r"tour|mat|pylone|radar|parabole|vigie|semaphore|poste|capitainerie|colonne_signaux|colonne_champignon|ancien_semaphore|ancienne_vigie|ancien_poste|la_tour"),
    ("moulin", r"moulin"),
    ("fort_chateau", r"chateau|fort|citadelle|batterie|martello|langdon"),
    ("monument", r"monument|statue|colonne|obelisque|pyramide|croix|calvaire|pain_de_sucre|dover_patrol|catene"),
    ("pont", r"pont|viaduc"),
    ("amer_anonyme", r"amer_"),
    ("bati", r"bati|hotel|immeuble|mairie|beffroi|kursaal|lycee|chu|gare|palais|villa|maison|royal_hotel|residence|mucem|volcan|calais_appartements|the_gateway"),
)
LICENCES = r"Licence Ouverte(?: \d\.\d)?|licence générale 3D Warehouse|CC[ -]BY(?:[- ][A-Z]{2})*(?:[- ]\d\.\d)?|CC0|ODbL|(?:source et )?licences? inconnues?"
CRITERES = ("echelle", "pied", "centre", "facade", "photoplacage", "materiaux", "collision", "glb", "nom")
CONFORME = ("oui", "axes", "rond")  # toute autre valeur d'un critère est un écart ; « verifier » : à juger à l'œil


def lire_gltf(chemin):
    """Bloc JSON et tampons binaires d'un .glb (glTF 2.0 binaire) ou d'un .gltf (texte, tampons dans des fichiers voisins)."""
    octets = chemin.read_bytes()
    if chemin.suffix == ".gltf":
        g = json.loads(octets)
        return g, [(chemin.parent / unquote(t["uri"])).read_bytes() for t in g["buffers"]]
    magie, version, longueur = struct.unpack_from("<4sII", octets)
    taille_json, type_json = struct.unpack_from("<I4s", octets, 12)
    assert (magie, version, longueur, type_json) == (b"glTF", 2, len(octets), b"JSON"), "en-tête glb inattendu"
    return json.loads(octets[20:20 + taille_json]), [octets[28 + taille_json:]]


def matrice(noeud):
    """Matrice 4 × 4 d'un nœud glTF : `matrix` (rangée par colonnes), sinon translation · rotation (quaternion x, y, z, w) · échelle."""
    if "matrix" in noeud:
        return np.array(noeud["matrix"], float).reshape(4, 4).T
    x, y, z, w = noeud.get("rotation", (0, 0, 0, 1))
    m = np.eye(4)
    m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                          [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                          [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * noeud.get("scale", (1, 1, 1))
    m[:3, 3] = noeud.get("translation", (0, 0, 0))
    return m


def maillages(g, i, m, sortie):
    """Ajoute à `sortie` les (maillage, matrice dans le repère du modèle) du nœud i et de ses enfants."""
    noeud = g["nodes"][i]
    m = m @ matrice(noeud)
    if "mesh" in noeud:
        sortie.append((noeud["mesh"], m))
    for enfant in noeud.get("children", ()):
        maillages(g, enfant, m, sortie)


def sommets(g, tampons, i):
    """Positions (n, 3) de l'accesseur i."""
    a = g["accessors"][i]
    vue = g["bufferViews"][a["bufferView"]]
    assert a["componentType"] == 5126 and a["type"] == "VEC3" and "sparse" not in a, "accesseur POSITION inattendu"
    debut = vue.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.ndarray((a["count"], 3), "<f4", tampons[vue["buffer"]], debut, (vue.get("byteStride", 12), 4)).astype(float)


def taille_image(octets):
    """Largeur et hauteur en pixels d'une image PNG (bloc IHDR) ou JPEG (premier segment SOF)."""
    if octets[:4] == b"\x89PNG":
        return struct.unpack_from(">II", octets, 16)
    i = 2
    while i < len(octets) - 9:
        marqueur, longueur = octets[i + 1], struct.unpack_from(">H", octets, i + 2)[0]
        if marqueur in (0xC0, 0xC1, 0xC2):
            return struct.unpack_from(">HH", octets, i + 5)[::-1]
        i += 2 + longueur
    raise ValueError("image ni PNG ni JPEG")


def mesurer(origine, chemin):
    """Ligne d'inventaire d'un modèle ; les clés en « _ » (empreintes des images, matériaux) servent aux décomptes, pas au CSV."""
    g, tampons = lire_gltf(chemin)
    nom = chemin.stem if chemin.suffix == ".glb" else chemin.parent.name
    fiche = json.loads(chemin.with_suffix(".json").read_text(encoding="utf-8")) if chemin.with_suffix(".json").is_file() else {}
    dims, position = fiche.get("dimensions_m", {}), fiche.get("position") or {}
    notice = chemin.with_name("license.txt")  # modèles Sketchfab de sketchup/extrait
    sources = fiche.get("sources") or ([l.strip() for l in notice.read_text(encoding="utf-8").splitlines() if l.strip()] if notice.is_file() else [])

    famille = next((f for f, motif in FAMILLES if re.match(motif, nom)), "autre")
    if dims.get("immeubles", 0) > 1:  # plusieurs immeubles cuits à leur position dans un seul maillage
        famille = "bati_agrege"
    generateur = g["asset"].get("generator", "")
    provenance = "tiers" if not generateur.startswith("ETDEL") else "tiers_adapte" if re.search("adapter_modele|nettoyer_modele", generateur) else "genere"
    lat, lon = position.get("lat"), position.get("lon")
    zone = "sans_position" if lat is None else next(
        (z for z, e in ZONES if e["sud"] <= lat <= e["nord"] and e["ouest"] <= lon <= e["est"]), "hors_region")

    # Géométrie dans le repère du modèle : triangles, boîte englobante, rectangle minimal de l'emprise au sol (plan X, Z).
    poses = []
    for racine in g["scenes"][g.get("scene", 0)]["nodes"]:
        maillages(g, racine, np.eye(4), poses)
    points, triangles = [], 0
    for maillage, m in poses:
        for primitive in g["meshes"][maillage]["primitives"]:
            p = sommets(g, tampons, primitive["attributes"]["POSITION"])
            points.append(p @ m[:3, :3].T + m[:3, 3])
            n = g["accessors"][primitive["indices"]]["count"] if "indices" in primitive else len(p)
            triangles += {4: n // 3, 5: n - 2, 6: n - 2}.get(primitive.get("mode", 4), 0)
    points = np.concatenate(points)
    mini, maxi = points.min(0), points.max(0)
    emprise = shapely.MultiPoint(points[:, [0, 2]])
    rectangle = np.array(shapely.oriented_envelope(emprise).exterior.coords)
    petit, grand = sorted((rectangle[1] - rectangle[0], rectangle[2] - rectangle[1]), key=np.linalg.norm)
    grand_axe = math.degrees(math.atan2(grand[0], -grand[1])) % 180  # compté de −Z vers +X : azimut vrai dans l'ancienne convention
    allongement = np.linalg.norm(grand) / np.linalg.norm(petit)
    remplissage = shapely.convex_hull(emprise).area / (np.linalg.norm(grand) * np.linalg.norm(petit))

    # Axe vertical et échelle apparents, d'après la plus grande hauteur de la fiche : Y (norme glTF) si la cote de son
    # sommet y colle, sinon l'axe qui y colle le mieux.
    hauteur = max((v for k, v in dims.items() if isinstance(v, (int, float)) and (k.startswith("hauteur") or k in ("sommet", "faitage", "egout"))), default=None)
    axe = None if not hauteur else 1 if abs(maxi[1] / hauteur - 1) <= TOLERANCE_ECHELLE else int(np.argmin(np.abs(maxi / hauteur - 1)))
    echelle = maxi[axe] / hauteur if hauteur else None

    images = []  # (nom, embarquée, octets)
    for image in g.get("images", ()):
        if "bufferView" in image:
            vue = g["bufferViews"][image["bufferView"]]
            debut = vue.get("byteOffset", 0)
            images.append((image.get("name", ""), True, tampons[vue["buffer"]][debut:debut + vue["byteLength"]]))
        else:
            images.append((image["uri"], False, (chemin.parent / unquote(image["uri"])).read_bytes()))
    tailles = [taille_image(o) for _, _, o in images]
    empreintes = [hashlib.sha1(o).hexdigest() for _, _, o in images]
    textures = ("aucune" if not images else "tiers" if provenance == "tiers" else "dessin" if provenance == "genere"
                else "refait" if all(n.startswith("fait_maison") for n, _, _ in images) else "garde")
    # Matériaux : nom sans le préfixe du modèle (le gabarit du générateur), et empreinte de l'image de couleur.
    materiaux = []
    for m in g.get("materials", ()):
        texture = m.get("pbrMetallicRoughness", {}).get("baseColorTexture")
        source = g["textures"][texture["index"]].get("source") if texture else None
        materiaux.append((m.get("name", "").removeprefix(nom + "_"), "" if source is None else empreintes[source]))
    taille =chemin.stat().st_size + sum(len(o) for _, embarquee, o in images if not embarquee)
    if chemin.suffix == ".gltf":  # tampons dans des fichiers voisins
        taille += sum(map(len, tampons))
    jupe = dims.get("jupe_sous_le_pied")
    azimut = next((v for v in fiche.get("orientation", {}).values() if isinstance(v, (int, float))), "")

    ligne = {
        "origine": origine, "nom": nom, "fichier": chemin.relative_to(SOURCES).as_posix(), "famille": famille,
        "nom_long": fiche.get("nom", ""), "generateur": generateur, "provenance": provenance,
        "lat": lat, "lon": lon, "zone": zone,
        "sources": " | ".join(sources), "licence": " ; ".join(sorted(set(re.findall(LICENCES, " ".join(sources))))),
        "taille_octets": taille, "triangles": triangles, "noeuds": len(g["nodes"]),
        "dim_x_m": round(maxi[0] - mini[0], 3), "dim_y_m": round(maxi[1] - mini[1], 3), "dim_z_m": round(maxi[2] - mini[2], 3),
        # Origine par rapport à la boîte : cote du dessous (0 : origine au pied) et centre de la boîte en plan (0, 0 : origine au centre).
        "pied_y_m": round(mini[1], 3), "centre_boite_x_m": round((mini[0] + maxi[0]) / 2, 3), "centre_boite_z_m": round((mini[2] + maxi[2]) / 2, 3),
        "jupe_m": jupe, "hauteur_fiche_m": hauteur,
        "axe_vertical": "XYZ"[axe] if hauteur else "", "echelle_apparente": round(echelle, 3) if hauteur else "",
        "grand_axe_deg": round(grand_axe, 1), "allongement": round(allongement, 3), "remplissage": round(remplissage, 3),
        "azimut_fiche_deg": azimut,
        "materiaux": len(materiaux), "materiaux_au_nom_du_modele": sum(m.get("name", "").startswith(nom + "_") for m in g.get("materials", ())),
        "images": len(images), "images_embarquees": sum(e for _, e, _ in images), "images_octets": sum(len(o) for _, _, o in images),
        "image_max_px": "x".join(map(str, max(tailles, key=lambda t: t[0] * t[1]))) if tailles else "",
        "images_partagees": 0, "textures": textures,
    }

    desaxe = min(grand_axe % 90, 90 - grand_axe % 90)  # écart du grand axe de l'emprise à l'axe X ou Z le plus proche
    criteres = {
        "echelle": "oui" if hauteur and axe == 1 and abs(echelle - 1) <= TOLERANCE_ECHELLE else "verifier",
        "pied": "oui" if min(abs(mini[1]), abs(mini[1] + (jupe or 0))) <= TOLERANCE_POSITION_M else "non",
        "centre": "oui" if math.hypot(ligne["centre_boite_x_m"], ligne["centre_boite_z_m"]) <= TOLERANCE_POSITION_M else "non",
        # « rond » : emprise ronde et fiche sans azimut, rien à tourner ; « axes » : emprise alignée sur X et Z, sans
        # qu'un maillage dise laquelle des quatre faces regarde −Z ; « tourne » : orientation géographique cuite.
        "facade": ("rond" if azimut == "" and allongement <= ALLONGEMENT_ROND and remplissage <= REMPLISSAGE_ROND
                   else "axes" if desaxe <= TOLERANCE_AXES_DEG else "tourne"),
        "photoplacage": {"tiers": "non", "garde": "verifier"}.get(textures, "oui"),
        "materiaux": "images" if images else "aplats",  # aucune palette commune n'existe : images propres au modèle, ou aplats de couleur
        "collision": "oui" if any(re.search(r"-(conv)?col(only)?$", o.get("name", "")) for o in g["nodes"] + g["meshes"]) else "non",
        "glb": "oui" if chemin.suffix == ".glb" else "non",
        "nom": "oui" if chemin.name.isascii() and " " not in chemin.name else "non",
    }
    ecarter = [motif for motif, vrai in (
        ("hors_monde", famille == "hors_monde"), ("maquette_port", famille == "maquette_port"),
        ("agregat_positionne", famille == "bati_agrege"), ("textures_tierces", textures == "tiers"),
        ("etape_de_nettoyage", origine != "bibliotheque_3d_ancienne" and provenance == "tiers_adapte")) if vrai]
    ecarts = [c + ("?" if criteres[c] == "verifier" else "") for c in CRITERES if criteres[c] not in CONFORME]
    if provenance == "tiers_adapte":
        ecarts.append("licence_tierce?")  # modèle tiers : source et licence à valider par ETDEL
    ligne |= {f"c_{c}": v for c, v in criteres.items()}
    return ligne | {"statut": "ecarter" if ecarter else "reprendre" if ecarts else "conforme", "motifs": " ".join(ecarter or ecarts),
                    "illisible": "", "_empreintes": empreintes, "_materiaux": materiaux}


def tableau(titre, lignes, cle_ligne, cle_colonne):
    """Affiche le nombre de lignes par (cle_ligne, cle_colonne), avec les totaux."""
    compte = Counter((l[cle_ligne], l[cle_colonne]) for l in lignes)
    colonnes = sorted({c for _, c in compte})
    print(f"\n{titre}\n{'':26}" + "".join(f"{c[:15]:>16}" for c in colonnes) + f"{'total':>8}")
    for r in sorted({r for r, _ in compte}) + [None]:
        valeurs = [sum(n for (r2, c2), n in compte.items() if c2 == c and r in (r2, None)) for c in colonnes]
        print(f"{r or 'total':26}" + "".join(f"{v or '':>16}" for v in valeurs) + f"{sum(valeurs):>8}")


def main() -> None:
    fichiers = [(origine, chemin) for origine, motif in ORIGINES.items() for chemin in sorted((SOURCES / origine).glob(motif))]
    lignes = []
    for origine, chemin in fichiers:
        try:
            lignes.append(mesurer(origine, chemin))
        except Exception as erreur:  # un fichier illisible reste dans l'inventaire, avec son erreur
            lignes.append({"origine": origine, "nom": chemin.stem, "fichier": chemin.relative_to(SOURCES).as_posix(), "illisible": repr(erreur)})
    lus = [l for l in lignes if not l["illisible"]]
    partage = Counter(e for l in lus for e in set(l["_empreintes"]))  # nombre de modèles qui portent chaque image
    for l in lus:
        l["images_partagees"] = sum(partage[e] > 1 for e in l["_empreintes"])

    BUILD.mkdir(exist_ok=True)
    sortie = BUILD / "inventaire_bibliotheque.csv"
    with sortie.open("w", encoding="utf-8-sig", newline="") as f:  # BOM et point-virgule : s'ouvre tel quel dans un tableur
        ecrivain = csv.DictWriter(f, [c for c in lus[0] if not c.startswith("_")], delimiter=";", restval="", extrasaction="ignore")
        ecrivain.writeheader()
        ecrivain.writerows(lignes)

    retenus = [l for l in lus if l["statut"] != "ecarter"]
    print(f"{len(fichiers)} modèles trouvés, {len(lus)} lus, {len(lignes) - len(lus)} illisibles ; inventaire : {sortie}")
    for origine in ORIGINES:
        du_dossier = [l for l in lus if l["origine"] == origine]
        print(f"  {origine:26}{len(du_dossier):5} modèles {sum(l['taille_octets'] for l in du_dossier) / 1e6:7.1f} Mo, dont images "
              f"{sum(l['images_octets'] for l in du_dossier) / 1e6:6.1f} Mo ; {sum(l['triangles'] for l in du_dossier):9} triangles ; "
              f"{sum(l['images'] for l in du_dossier):5} images")
    print(f"  images : {sum(l['images'] for l in lus)} dans les modèles, {len(partage)} distinctes, dont {sum(n > 1 for n in partage.values())} portées par plusieurs modèles ; "
          f"{sum(bool(l['jupe_m']) for l in lus)} modèles à jupe")
    tableau("Provenance par origine", lus, "origine", "provenance")
    tableau("Famille par origine", lus, "famille", "origine")
    tableau("Famille par zone", lus, "famille", "zone")
    tableau("Statut par famille", lus, "famille", "statut")
    tableau("Statut par zone", lus, "zone", "statut")
    print("\nModèles à écarter, par motif :", dict(Counter(l["motifs"] for l in lus if l["statut"] == "ecarter").most_common()))
    print(f"\nÉcart à la charte (§ 7.9.3) des {len(retenus)} modèles retenus, critère par critère :")
    for c in CRITERES:
        print(f"  {c:14}", dict(Counter(l[f"c_{c}"] for l in retenus).most_common()))
    tableau("Écarts par famille (modèles retenus ; ? : à vérifier à l'œil)",
            [{"famille": l["famille"], "ecart": e} for l in retenus for e in l["motifs"].split()], "famille", "ecart")
    print("\nCombinaisons d'écarts des modèles retenus :")
    for motifs, n in Counter(l["motifs"] for l in retenus).most_common():
        print(f"  {n:5}  {motifs}")
    tableau("Façade des modèles retenus, selon que la fiche donne un azimut",
            [{"facade": l["c_facade"], "fiche": "azimut" if l["azimut_fiche_deg"] != "" else "sans_azimut"} for l in retenus], "facade", "fiche")
    # Palette à constituer : les noms de matériaux que les générateurs répètent d'un modèle à l'autre, et leurs images.
    materiaux = Counter(m for l in retenus for m, _ in l["_materiaux"])
    repetes = [m for m, n in materiaux.most_common() if n >= 10]  # affichage : noms portés par 10 matériaux ou plus
    print(f"\nMatériaux des modèles retenus : {sum(materiaux.values())} sous {len(materiaux)} noms (préfixe du modèle ôté), dont "
          f"{sum(n == 1 for n in materiaux.values())} noms d'un seul modèle ; les {len(repetes)} noms portés 10 fois ou plus en couvrent "
          f"{sum(materiaux[m] for m in repetes) / sum(materiaux.values()):.0%} :")
    for m in repetes:
        print(f"  {m:22}{materiaux[m]:6} matériaux, {len({e for l in retenus for m2, e in l['_materiaux'] if m2 == m and e}):5} images distinctes")

    releves = SOURCES / "releves_amers"
    cites = set(re.findall(r"`([a-z][a-z0-9_]+)`", (releves / "le_havre" / "LISTE_AMERS.md").read_text(encoding="utf-8")))
    print(f"\nLISTE_AMERS.md du Havre : {len(cites)} modèles cités en toutes lettres, absents de la bibliothèque : "
          f"{sorted(cites - {l['nom'] for l in lus if l['origine'] == 'bibliotheque_3d_ancienne'})}")
    for zone, titre in (("le_havre", "Le Havre"), ("baie_de_seine", "Baie de Seine hors Le Havre")):
        de_la_zone = [l for l in lus if l["zone"] == zone or (zone == "le_havre" and l["zone"] == "sans_position"
                                                             and (l["nom"] in cites or re.search("havre|heve", l["nom"])))]
        print(f"\n{titre} : {len(de_la_zone)} modèles (position de la fiche ; sans position : cité par la liste, ou nom en havre ou heve ; L : cité par la liste)")
        for l in sorted(de_la_zone, key=lambda l: (l["famille"], l["nom"])):
            lieu = f"{l['lat']:.5f} {l['lon']:8.5f}" if l["lat"] is not None else f"{'sans position':17}"
            print(f"  {'L' if l['nom'] in cites else ' '} {l['famille']:13}{l['nom'][:47]:48}{lieu}{l['triangles']:7} tri  {l['origine'][:8]}  {l['statut']} : {l['motifs']}")

    print("\nreleves_amers (aucun modèle) :", {d.name: dict(Counter(p.suffix for p in d.rglob("*") if p.is_file())) for d in sorted(releves.iterdir())})
    print("  captures de Google Earth gardées dans les relevés :", sorted(p.relative_to(releves).as_posix() for p in releves.rglob("*earth*")))

    # Contrôles : tout modèle des trois dossiers est dans l'inventaire, et aucun fichier illisible n'est passé sous silence.
    for l in lignes:
        if l["illisible"]:
            print(f"ILLISIBLE {l['fichier']} : {l['illisible']}")
    tous = {p for d in ("bibliotheque_3d_ancienne", "sketchup", "releves_amers") for p in (SOURCES / d).rglob("*") if p.suffix.lower() in (".glb", ".gltf")}
    assert {chemin for _, chemin in fichiers} == tous, "modèle hors des motifs d'ORIGINES"
    assert len(lignes) == len(fichiers) == len(lus) + sum(bool(l["illisible"]) for l in lignes)
    dossiers = [d for d in (SOURCES / "bibliotheque_3d_ancienne").iterdir()]
    assert all((d / f"{d.name}.glb").is_file() and (d / f"{d.name}.json").is_file() for d in dossiers), "dossier sans son .glb ou sa fiche"
    assert len(dossiers) == sum(l["origine"] == "bibliotheque_3d_ancienne" for l in lignes)
    # Le lecteur de glb retrouve le nombre de triangles que chaque fiche déclare.
    fiches = {d.name: json.loads((d / f"{d.name}.json").read_text(encoding="utf-8"))["triangles"] for d in dossiers}
    faux = [l["nom"] for l in lus if l["origine"] == "bibliotheque_3d_ancienne" and l["triangles"] != fiches[l["nom"]]]
    assert not faux, f"triangles relus différents de la fiche : {faux}"
    assert not [l for l in lus if l["famille"] == "autre"], f"modèles sans famille : {[l['nom'] for l in lus if l['famille'] == 'autre']}"
    print(f"\ncontrôles passés : {len(lignes)} modèles inventoriés, {len(lus)} lus, {len(lignes) - len(lus)} illisibles signalés")


if __name__ == "__main__":
    main()

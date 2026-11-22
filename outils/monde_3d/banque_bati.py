# ETDEL © 2026 — banque 3D, bâti : palette des styles (images dessinées des murs, couleurs mesurées des toits), planche
"""Palette du bâti collé (docs/30_monde.md, § 7.9.3 « Bâti ressemblant ») :

    python -m outils.monde_3d.banque_bati --zone le_havre

1. Murs : une image par style de murs du maître (`x3d_gabarit` = « murs/toit », vocabulaire de
   outils/monde_s57/bati.py), dessinée ici, jamais photographiée : une travée sur un étage, fenêtre et bandeaux en
   aplats sur le fond du mur, répétable dans les deux sens (bandeaux en haut et à gauche seulement). Niveau de détail :
   celui de la façade des immeubles Perret de la bibliothèque d'ETDEL (perret_front_sud, image fen.jpg). Un réservoir
   n'a pas d'image : couleur unie.
2. Toits et réservoirs : couleur unie, médiane des pixels de la BD ORTHO ([sources].ortho de la fiche de zone, au pas
   de PAS_ORTHO) pris à plus de MARGE en dedans des emprises de la classe ; pour un toit, celles dont la classe vient
   de la BD TOPO et non des voisins ou d'un défaut (SORIND du maître), quand la classe en a. La BD ORTHO ne sert qu'à
   cette mesure : aucune image n'en est tirée.
3. Sortie : banque/bati/<style>.png et banque/bati/palette.json, que lit outils/monde_3d/bati.py :
       {"format": 1, "mesure": zone et source des couleurs mesurées,
        "murs": {style: {image, pixels, octets_video, travee_m, etage_m[, teintes, variantes]}
                 ou {couleur, pixels_mesures}},  teintes en sRGB ; variantes : multiplicateurs linéaires de l'image,
                                                 un par teinte (couleur de sommets, bati.construire)
        "toits": {classe: {couleur, pixels_mesures, emprises}}}      couleurs en sRGB sur 255
4. Planche (banque_remarquables_blender.py, Blender en arrière-plan) : build/apercus/<zone>/bati_palette.png, un rang
   par style de murs : son image (deux travées sur deux étages), puis un immeuble type par toit que le maître lui
   donne, construit par outils/monde_3d/bati.py aux dimensions médianes des bâtiments de ce style (aire et élancement
   de l'emprise, égout au-dessus du sol, faîtage au-dessus de l'égout).
"""

import argparse
import io
import json
import subprocess
import tomllib
from collections import Counter
from pathlib import Path

import numpy as np
import rasterio.features
import shapely
from PIL import Image, ImageDraw

from outils.chemins import BUILD, CONFIG, MAITRES, SOURCES
from outils.monde_3d import bati, generer
from outils.monde_3d.banque_remarquables import video
from outils.monde_s57 import gabarit, squelette

FORMAT = 1
PIXELS = 64       # côté d'une image de mur : 4,8 cm par pixel pour une travée de 3,1 m, soit un pixel d'écran à 130 m
                  # dans une vue de 40° sur 1 920 pixels ; ESTIME, à doubler si les façades sont floues de près
PAS_ORTHO = 1.0   # m : maille de la BD ORTHO du dossier (fiche de zone, [sources].ortho)
MARGE = 1.0       # m : retrait dans l'emprise pour la mesure d'une couleur (bords, murs, recalage). ESTIME
# Mesuré le 13/11/2026 sur l'image de façade des immeubles Perret de la bibliothèque d'ETDEL (perret_front_sud, fen.jpg,
# 128 × 128) : vitrage, cadre de la fenêtre, mur, ossature (bandeau du haut et de gauche), fenêtre de 0,375 à 0,656 en
# largeur et de 0,20 à 0,875 en hauteur. Le vitrage est repris pour tous les styles.
VITRAGE = (54, 63, 72)
# Styles de murs. `travee_m`, `etage_m` : largeur et hauteur que couvre l'image ; `fenetre` : (gauche, haut, droite,
# bas) en fractions de l'image, cadre compris ; `bandeau` : (couleur, épaisseur en pixels en haut, à gauche) ;
# `joints` : (couleur, nombre de joints verticaux par travée). Toute colonne de l'image entre le bandeau de gauche et
# 0,25 est du mur nu : c'est là qu'est pris un pan aveugle (bati.AVEUGLE).
# « reconstruction » : fenêtre mesurée sur l'image ci-dessus (couleurs : ESTIME, plus bas) ; travée et étage :
# médianes des pans de ses quatre modèles Perret (3,06 m et 3,1 m ; fiche : « hauteur d'étage 3,1 m »). « beton » : sa
# deuxième teinte est la couleur de l'image de façade de sa résidence de France (médiane), cadre et bandeau aussi (coin,
# haut) ; les autres teintes ESTIME (le mot est aussi le défaut des bâtiments qui ne sont pas des logements : 30 % du
# bâti vu de l'eau à moins de 1 km, vus surtout gris clair à blancs). Tout le reste est ESTIME, sans mesure (aucune source ouverte
# ne donne la couleur ni la trame d'une façade) : teinte usuelle du parement, travée et hauteur
# d'étage courantes du type de construction.
# `teintes` : variantes de couleur du mur nu (charte, § 7.9.3 : « quelques variantes de couleur par modèle pour casser
# la répétition ») ; l'image est dessinée à la plus claire, canal par canal (`mur`), et chaque bâtiment reçoit l'une
# d'elles, choisie par bati.construire d'après son id_monde, en couleur de sommets (multiplicateur ≤ 1 de l'image).
# Teintes ESTIME, sans mesure : teinte usuelle du matériau, famille vue de l'eau dans Google Earth le 20/11/2026
# (regard seulement, captures\monde_teintes_ville\google_earth : passe vers Sainte-Adresse, front sud, Hève et
# Sainte-Adresse, Port 2000 vers la ville, ville depuis le chenal). Vu : béton de la Reconstruction gris-blanc (non
# beige) ; enduits du front de mer et de Sainte-Adresse blancs, crème, ton pierre ou gris clair, mêlés ; brique
# apparente rare (aucune variante rouge ici : elle ne vient que du mot du maître) ; bâtiments du port bardés gris
# clair ou blancs, quelques-uns bleu-gris.
# « brique » dessinée enduite : le mot vient des gros murs des fichiers fonciers (Cerema, fiche DMATGM : matériau de la
# structure, non du parement), surtout des logements d'avant 1945 (89 % avant 1914), ou de voisins et défauts qui
# l'héritent ; aucune source ouverte n'y dit la brique apparente. Trame de la brique gardée ; enduits anciens en tons
# chauds. « agglomere » : enduits plus récents, blancs à gris clair. « brique_apparente » : mot du maître (parements
# de la fiche ou OSM building:material=brick), image de la brique d'avant la tâche des teintes (couleurs ESTIME).
# « reconstruction » : fenêtre et trame mesurées comme ci-dessus ; couleurs ESTIME, béton gris-blanc vu dans Google
# Earth (front sud), à la place de celles de fen.jpg (beige-jaune, modèles d'ETDEL, gardés tels quels).
STYLES = {
    "reconstruction": {"travee_m": 3.1, "etage_m": 3.1, "fenetre": (0.375, 0.20, 0.656, 0.875),
                       "teintes": [(202, 200, 192), (188, 187, 181), (198, 192, 180)],
                       "cadre": (232, 231, 226), "bandeau": ((216, 214, 207), 3, 3)},
    "beton": {"travee_m": 3.0, "etage_m": 2.8, "fenetre": (0.25, 0.28, 0.84, 0.74),
              "teintes": [(198, 199, 195), (171, 173, 169), (190, 186, 176)],
              "cadre": (215, 212, 207), "bandeau": ((206, 205, 200), 3, 0)},
    "brique": {"travee_m": 2.6, "etage_m": 3.0, "fenetre": (0.33, 0.22, 0.69, 0.82), "cadre": (242, 240, 234),
               "teintes": [(230, 222, 204), (214, 204, 184), (222, 206, 178), (220, 216, 204)]},
    "brique_apparente": {"travee_m": 2.6, "etage_m": 3.0, "mur": (158, 96, 76), "fenetre": (0.33, 0.22, 0.69, 0.82),
                         "cadre": (226, 216, 200), "bandeau": ((206, 190, 168), 2, 0)},
    "pierre": {"travee_m": 3.2, "etage_m": 3.4, "mur": (208, 198, 176), "fenetre": (0.35, 0.20, 0.67, 0.84),
               "cadre": (236, 229, 213), "bandeau": ((188, 178, 156), 2, 0)},
    "agglomere": {"travee_m": 3.0, "etage_m": 2.7, "fenetre": (0.30, 0.28, 0.72, 0.76), "cadre": (246, 245, 242),
                  "teintes": [(236, 234, 228), (206, 206, 202), (232, 226, 212)]},
    "bois": {"travee_m": 2.5, "etage_m": 2.7, "mur": (128, 98, 70), "fenetre": (0.30, 0.28, 0.70, 0.76),
             "cadre": (236, 230, 220)},
    "bardage": {"travee_m": 6.0, "etage_m": 4.0, "joints": ((138, 144, 148), 4),
                "teintes": [(196, 200, 202), (160, 166, 170), (150, 160, 174)]},
    "leger": {"travee_m": 3.0, "etage_m": 2.5, "mur": (176, 172, 162), "bandeau": ((148, 144, 136), 3, 0)},
}
for _style in STYLES.values():   # image à la teinte la plus claire, canal par canal : multiplicateurs ≤ 1
    if "teintes" in _style:
        _style["mur"] = tuple(max(c) for c in zip(*_style["teintes"]))
# ESTIME (lisibilité) : mise en page de la planche, à l'échelle d'un immeuble
PLANCHE = {"pixels": 16.0, "marge": 3.0, "texte": 1.0}


def dessiner(style: dict) -> bytes:
    """Image PNG d'un style de murs : une travée sur un étage, en aplats."""
    image = Image.new("RGB", (PIXELS, PIXELS), style["mur"])
    trait = ImageDraw.Draw(image)
    if "bandeau" in style:
        couleur, haut, gauche = style["bandeau"]
        trait.rectangle((0, 0, PIXELS - 1, haut - 1), fill=couleur)
        if gauche:
            trait.rectangle((0, 0, gauche - 1, PIXELS - 1), fill=couleur)
    if "joints" in style:
        couleur, nombre = style["joints"]
        for k in range(nombre):
            trait.line((k * PIXELS // nombre, 0, k * PIXELS // nombre, PIXELS - 1), fill=couleur)
    if "fenetre" in style:
        x0, y0, x1, y1 = (round(v * PIXELS) for v in style["fenetre"])
        trait.rectangle((x0, y0, x1 - 1, y1 - 1), fill=style["cadre"])
        trait.rectangle((x0 + 2, y0 + 2, x1 - 3, y1 - 3), fill=VITRAGE)   # cadre de 2 pixels, 10 cm
    nus = {style["mur"], *(c[0] for c in (style.get("bandeau"),) if c)}
    assert {image.getpixel((round(bati.AVEUGLE * PIXELS), y)) for y in range(PIXELS)} <= nus, "colonne aveugle non nue"
    octets = io.BytesIO()
    image.save(octets, "PNG", optimize=True)
    return octets.getvalue()


def mesurer(fiche: dict, objets: list[dict]) -> dict:
    """{mot du style: (couleur médiane, pixels mesurés, emprises)} sur la BD ORTHO, pour les toits et les réservoirs."""
    x0, y0, x1, y1 = shapely.total_bounds([o["geometry"] for o in objets])
    image, passage = squelette.mosaique(SOURCES / fiche["sources"]["ortho"], "ortho",
                                        (np.floor(x0), np.floor(y0), np.ceil(x1), np.ceil(y1)), PAS_ORTHO)
    classes, mesures = {}, {}   # un réservoir ne compte pas parmi les toits de sa classe
    for o in objets:
        murs, toit = o["x3d_gabarit"].split("/")
        classes.setdefault("reservoir" if murs == "reservoir" else toit, []).append(o)
    for mot, de_classe in sorted(classes.items()):
        choisis = [o for o in de_classe if "toit " not in o["SORIND"]] or de_classe   # toit dit par la BD TOPO
        dedans = [g for g in shapely.buffer([o["geometry"] for o in choisis], -MARGE) if not g.is_empty]
        pixels = image[:, rasterio.features.rasterize(dedans, out_shape=image.shape[1:], transform=passage).astype(bool)
                       & image.any(0)]   # noir : sans donnée
        if not pixels.size:
            raise SystemExit(f"{mot} : aucune maille de la BD ORTHO dans ses emprises, couleur non mesurée")
        mesures[mot] = ([int(v) for v in np.median(pixels, axis=1)], pixels.shape[1], len(choisis))
    return mesures


def type_de(objets: list[dict], sol, pm95: float) -> tuple:
    """Immeuble type d'un style : (emprise, égout, faîtage au-dessus du sol), aux médianes de ses bâtiments ; emprise
    en rectangle de même aire et de même élancement, grand côté à l'Est, ou en disque pour un réservoir."""
    formes = [o["geometry"] for o in objets]
    aire = float(np.median(shapely.area(formes)))
    pieds = [float(sol(*shapely.get_coordinates(g.boundary).T).min()) for g in formes]
    egout = float(np.median([o["x3d_hauteur"] - p for o, p in zip(objets, pieds)]))
    faitage = egout + float(np.median([o["HEIGHT"] + pm95 - o["x3d_hauteur"] for o in objets]))
    if objets[0]["id_monde"].split("-")[1] == "SILTNK":
        return shapely.Point(0, 0).buffer(np.sqrt(aire / np.pi)), egout, faitage
    cotes = [sorted(np.hypot(*np.diff(shapely.get_coordinates(shapely.oriented_envelope(g))[:3], axis=0).T))
             for g in formes]
    long = np.sqrt(aire * float(np.median([b / a for a, b in cotes if a > 0])))
    return shapely.box(-long / 2, 0.0, long / 2, aire / long), egout, faitage


def produire(zone: str) -> dict:
    """Écrit la palette et les modèles de la planche ; rend la description de la planche."""
    fiche = tomllib.loads((CONFIG / "zones" / f"{zone}.toml").read_text(encoding="utf-8"))
    maitre = generer.lire_maitre(MAITRES / zone / "maitre.gpkg")
    objets = [o for couche in gabarit.BATI for o in maitre[couche]]
    styles = Counter(o["x3d_gabarit"] for o in objets)
    inconnus = {s.split("/")[0] for s in styles} - {*STYLES, "reservoir"}
    if inconnus:
        raise SystemExit(f"mot de style de murs du maître inconnu de banque_bati.STYLES (à ajouter avec son image) : "
                         f"{sorted(inconnus)}")
    mesures = mesurer(fiche, objets)
    bati.PALETTE.parent.mkdir(parents=True, exist_ok=True)
    murs = {}
    for nom, style in STYLES.items():
        (bati.PALETTE.parent / f"{nom}.png").write_bytes(dessiner(style))
        murs[nom] = {"image": f"{nom}.png", "pixels": [PIXELS, PIXELS], "octets_video": video((PIXELS, PIXELS)),
                     "travee_m": style["travee_m"], "etage_m": style["etage_m"],
                     **({"teintes": [list(t) for t in style["teintes"]],   # multiplicateur linéaire de chaque teinte
                         "variantes": [[round(a / b, 4) for a, b in zip(bati.lineaire(t), bati.lineaire(style["mur"]))]
                                       for t in style["teintes"]]} if "teintes" in style else {})}
    murs["reservoir"] = {"couleur": mesures["reservoir"][0], "pixels_mesures": mesures["reservoir"][1]}
    palette = {"format": FORMAT,
               "mesure": f"zone {zone}, {fiche['sources']['ortho']} (IGN, BD ORTHO), médiane au pas de {PAS_ORTHO:g} m",
               "murs": murs, "toits": {mot: {"couleur": couleur, "pixels_mesures": pixels, "emprises": emprises}
                                       for mot, (couleur, pixels, emprises) in mesures.items() if mot != "reservoir"}}
    bati.PALETTE.write_text(json.dumps(palette, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Palette du bâti, {bati.PALETTE.parent} : {len(STYLES)} images de {PIXELS} × {PIXELS} pixels, "
          f"{sum(m.get('octets_video', 0) for m in murs.values())} octets en mémoire vidéo (RGBA 8 bits et ses niveaux "
          f"de réduction), {sum((bati.PALETTE.parent / m['image']).stat().st_size for m in murs.values() if 'image' in m)}"
          " octets sur le disque")
    for nom, m in murs.items():
        nombre = sum(n for s, n in styles.items() if s.split("/")[0] == nom)
        print(f"  mur {nom} ({nombre} au maître) : " + (
            f"{m['image']}, {(bati.PALETTE.parent / m['image']).stat().st_size} octets, travée {m['travee_m']:g} m, "
            f"étage {m['etage_m']:g} m, mur {STYLES[nom]['mur']}" if "image" in m else
            f"couleur unie {m['couleur']}, médiane de {m['pixels_mesures']} pixels de la BD ORTHO"))
    for mot, t in palette["toits"].items():
        print(f"  toit {mot} ({sum(n for s, n in styles.items() if s.split('/')[1] == mot)} au maître) : couleur "
              f"{t['couleur']}, médiane de {t['pixels_mesures']} pixels de la BD ORTHO sur {t['emprises']} emprises")

    # Planche : par style de murs, son image puis un immeuble type par toit ; modèles hors de la banque
    dossier, sol, rangs = BUILD / "planche_bati" / zone, generer.sol_zone(zone, maitre), []
    dossier.mkdir(parents=True, exist_ok=True)
    garde, pm95 = generer.ENFOUISSEMENT, fiche["niveaux"]["pm95"]

    def modele(nom: str, morceaux: dict, titre: str) -> dict:
        (dossier / f"{nom}.glb").write_bytes(bati.glb(bati.parties(morceaux, palette), "ETDEL, banque_bati.py"))
        # cap 90° : celui de l'œil de la planche, qui voit ainsi la face Sud du modèle, son grand côté
        return {"fichier": str(dossier / f"{nom}.glb"), "cap": 90.0, "nom": nom, "titre": titre}

    for mur in murs:
        m, rang = murs[mur], []
        travee, etage = m.get("travee_m", 1.0), m.get("etage_m", 1.0)
        if "image" in m:   # panneau mince : deux travées sur deux étages, vu de face
            rang.append(modele(f"image_{mur}", {f"mur_{mur}": [bati.murs(
                shapely.box(0.0, 0.0, 2 * travee, 0.2), 0.0, 0.0, 2 * etage, travee, etage)]},
                f"{m['image']}\n{PIXELS} × {PIXELS} pixels\n" + f"{travee:g} × {etage:g} m".replace(".", ",")))
        for style, nombre in sorted(styles.items()):
            if style.split("/")[0] == mur:
                toit = style.split("/")[1]
                emprise, egout, faitage = type_de([o for o in objets if o["x3d_gabarit"] == style], sol, pm95)
                pans, toits, faite = bati.volume(
                    shapely.simplify(emprise, bati.TOLERANCE), -garde, 0.0, egout, faitage,
                    bati.forme(toit, faitage - egout, mur == "reservoir"), travee, etage)
                uni = mur == "reservoir"   # comme bati.construire : le toit d'un réservoir est du matériau de ses murs
                rang.append(modele(style.replace("/", "_"), {f"mur_{mur}": pans + (toits if uni else []),
                                                             **({} if uni else {f"toit_{toit}": toits})},
                                   f"{style}\n{nombre} au maître\n{emprise.area:.0f} m², toit {faite}"))
        rangs.append(rang)
    return {"sortie": str(BUILD / "apercus" / zone / "bati_palette.png"), "rangs": rangs, **PLANCHE}


def main() -> None:
    arguments = argparse.ArgumentParser(description="Palette du bâti collé : images des murs, couleurs des toits.")
    arguments.add_argument("--zone", required=True, help="zone où les couleurs sont mesurées : config/zones/<zone>.toml")
    zone = arguments.parse_args().zone
    planche = produire(zone)
    description = BUILD / "planche_bati" / zone / "planche.json"
    description.write_text(json.dumps(planche, ensure_ascii=False, indent=1), encoding="utf-8")
    blender = subprocess.run(
        [str(generer.BLENDER), "--background", "--factory-startup", "--python-exit-code", "1", "--python",
         str(Path(__file__).with_name("banque_remarquables_blender.py")), "--", str(description)],
        capture_output=True, text=True, encoding="utf-8")
    if blender.returncode:
        raise SystemExit(blender.stdout + blender.stderr + "\nBlender a échoué")
    print(f"Planche : {planche['sortie']}")


if __name__ == "__main__":
    main()

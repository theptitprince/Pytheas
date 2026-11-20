# ETDEL © 2026 — preuve que la recette croisée sait échouer : défauts injectés dans des copies temporaires
"""Chaque défaut est injecté seul dans une copie temporaire de build/godot/ ou du maître, jamais dans le monde livré
ni dans le maître ; la recette doit le relever sur le bon contrôle, en nommant l'objet touché, par un écart que le
monde intact ne donne pas (docs/30_monde.md, § 7.10.1) :

    python -m outils.monde_recette.preuve --zone le_havre      # code de sortie 0 (tous détectés) ou 1
    python -m outils.monde_recette.preuve --monde              # le monde en pyramide, build/monde/ ; 0 ou 1
    python -m outils.monde_recette.preuve --monde --racine <monde> --bati   # un monde partiel : les défauts du bâti seuls

Au moins un défaut par contrôle de la recette. La cellule et les dérivés ne sont pas copiés : c'est le maître de la
copie qui s'en écarte. Un défaut sans objet dans la zone (pas de ponton, pas de pont) est dit et ne compte pas.
Avec --monde : une copie de build/monde/ en dossier temporaire reçoit d'un coup des défauts de contrôles différents
(un passage de la recette du monde dure plusieurs minutes) ; chacun doit être relevé par son contrôle, en nommant son
objet, par un écart que le monde intact ne donne pas.
"""

import argparse
import contextlib
import json
import re
import shutil
import sqlite3
import struct
import sys
import tempfile
import tomllib
from pathlib import Path

import numpy as np
import pyogrio
import rasterio
import shapely

from outils.chemins import BUILD, CONFIG, MAITRES
from outils.monde_recette import recette

DECALAGE = 0.10   # m : le double de la tolérance de 5 cm (§ 7.10.1)
DETAIL_LOIN = 4.0  # m : au-delà de la marge du nœud « detail » du bâti (recette.bati_et_mobilier, 2,55 m)


def retoucher(chemin: Path, retouche) -> None:
    contenu = json.loads(chemin.read_text(encoding="utf-8"))
    retouche(contenu)
    chemin.write_text(json.dumps(contenu), encoding="utf-8")


def sql(maitre: Path, requete: str, *valeurs) -> None:
    """Retouche la copie du maître. Les déclencheurs de l'index spatial d'un GeoPackage appellent des fonctions que
    sqlite3 n'a pas : ils sont retirés de la copie."""
    with contextlib.closing(sqlite3.connect(maitre)) as base:
        for (nom,) in base.execute("SELECT name FROM sqlite_master WHERE type = 'trigger'").fetchall():
            base.execute(f'DROP TRIGGER "{nom}"')
        base.execute(requete, valeurs)
        base.commit()


def defauts(zone: str):
    """(défaut, début du nom du contrôle qui doit échouer, objet qu'il doit nommer ou None si la zone n'en a pas,
    injection dans la copie du monde et dans celle du maître)."""
    godot, chemin = BUILD / "godot", MAITRES / zone / "maitre.gpkg"
    emprise = tomllib.loads((CONFIG / "zones" / f"{zone}.toml").read_text(encoding="utf-8"))["emprise"]
    objets = {o["id_monde"]: dict(o, couche=c) for c, _ in pyogrio.list_layers(chemin)
              if re.fullmatch(r"[A-Z_]{6}_[PLA]", c) for o in recette.lire_couche(chemin, c)}
    balisage = json.loads((godot / "balisage.json").read_text(encoding="utf-8"))["objets"]
    bouee = next(i for i, b in balisage.items() if b["classe"].startswith("BOY"))
    secteur = next((i for i, b in balisage.items() if "feu" in b and b["feu"]["secteur_grille"]), None)
    foyer = next(i for i, b in balisage.items() if "feu" in b and b["feu"]["cote_foyer"] is not None)
    obstacle = next(iter(json.loads((godot / "obstacles.json").read_text(encoding="utf-8"))["objets"]))
    index = json.loads((godot / "tuiles" / "index.json").read_text(encoding="utf-8"))["niveaux"][str(recette.COTE)]
    # nœuds d'une seule partie : leurs sommets sont une vue sur le fichier, qu'une retouche modifie (recette.lire_glb)
    noeuds = [(t, fichier, nom) for t in index for fichier in ("ouvrages.glb", "flottants.glb")
              if fichier in t["fichiers"]
              for nom, s in recette.lire_glb((godot / "tuiles" / t["dossier"] / fichier).read_bytes()).items()
              if not s.flags.owndata]
    mobilier, rang, pose = next((f"tuiles/{t['dossier']}/mobilier.json", k, p["id_monde"])
                                for t in index if "mobilier.json" in t["fichiers"] for k, p in enumerate(json.loads(
                                    (godot / "tuiles" / t["dossier"] / "mobilier.json").read_text(encoding="utf-8"))[
                                        "placements"]) if p["id_monde"] in objets)
    bati = min((godot / "remarquables").glob("bati_*.glb"), key=lambda f: f.stat().st_size, default=None)
    # un fichier du bâti a une partie par matériau : la retouche ne vise que celle d'un toit (le premier), sinon la
    # première (un fichier de réservoirs n'a que « mur_reservoir »)
    octets = bati.read_bytes() if bati else b""
    noms = [m["name"] for m in json.loads(octets[20:20 + int.from_bytes(octets[12:16], "little")])["materials"]
            ] if bati else []
    toit = next((n for n in noms if n.startswith("toit_")), noms[0] if noms else None)
    quais = max((godot / "remarquables").glob("mobilier_*.glb"), key=lambda f: f.stat().st_size, default=None)
    decor, rang_decor, pose_decor = next(
        ((f"tuiles/{t['dossier']}/mobilier.json", k, p) for t in index if "mobilier.json" in t["fichiers"]
         for k, p in enumerate(json.loads((godot / "tuiles" / t["dossier"] / "mobilier.json").read_text(
             encoding="utf-8"))["placements"]) if p["modele"] == "decor"), (None, None, None))
    portique, rang_portique, pose_portique = next(
        ((f"tuiles/{t['dossier']}/mobilier.json", k, p) for t in index if "mobilier.json" in t["fichiers"]
         for k, p in enumerate(json.loads((godot / "tuiles" / t["dossier"] / "mobilier.json").read_text(
             encoding="utf-8"))["placements"]) if p["id_monde"].startswith("portique_")), (None, None, None))
    quai = next(o["geom"].representative_point() for o in objets.values()
                if o["couche"] == "LNDARE_A" and o["x3d_hauteur"] is not None)
    grille = json.loads((godot / "bathy" / f"{zone}.json").read_text(encoding="utf-8"))
    drague = next((o["geom"].representative_point() for o in objets.values() if o["couche"] == "DRGARE_A"), None)
    porte = next(o for o in objets.values() if o["id_support"] in objets and o["couche"].startswith("BCN"))
    loin = max(objets.values(), key=lambda o: o["geom"].distance(porte["geom"]))
    marque = next(o for o in objets.values() if o["ecart"])
    dehors = next((o for o in objets.values() if o["couche"].endswith("_P") and "contour" in emprise
                   and not o["geom"].within(shapely.Polygon(emprise["contour"]))), None)

    def noeud(fichier, classe=None):
        """(tuile, nom) du premier nœud d'un fichier de tuile, d'une classe donnée s'il en faut une."""
        return next(((t, nom) for t, f, nom in noeuds if f == fichier and classe in (None, nom.split("-")[1])),
                    (None, None))

    def deplacer(fichier, tuile, nom, retouche=lambda s: s[:, 0].__iadd__(DECALAGE)):
        def injecter(copie, _):
            octets = bytearray((copie / "tuiles" / tuile["dossier"] / fichier).read_bytes())
            retouche(recette.lire_glb(octets)[nom])
            (copie / "tuiles" / tuile["dossier"] / fichier).write_bytes(octets)
        return injecter

    def refermer(s):   # tablier ramené sur son emprise du maître : le déplacement que mesure la recette, défait
        coin = np.array([pont[0]["i"], pont[0]["j"]]) * recette.COTE
        plan = coin + np.column_stack([s[:, 0], -s[:, 2]]).astype(float)
        angle, pivot, _ = recette.deplacement(shapely.get_coordinates(objets[pont[1]]["geom"].exterior)[:-1],
                                              np.unique(np.round(plan, 3), axis=0))
        ferme = recette.tourner(plan - pivot, *pivot, -angle) - coin
        s[:, 0], s[:, 2] = ferme[:, 0], -ferme[:, 1]

    def grille_physique(rang, ecart):   # une maille de la grille physique, relevée ou creusée
        def injecter(copie, _):
            octets = bytearray((copie / "bathy" / f"{zone}.bin").read_bytes())
            memoryview(octets).cast("f")[rang] += ecart
            (copie / "bathy" / f"{zone}.bin").write_bytes(octets)
        return injecter

    def colle(fichier, axe, ecart, matiere=None):   # fichier collé (bâti, mobilier) déplacé le long d'un axe du .glb
        def injecter(copie, _):
            octets = bytearray((copie / "remarquables" / fichier.name).read_bytes())
            corps = recette.lire_glb(octets, matiere=matiere)["corps"]
            assert not corps.flags.owndata, f"{fichier.name} : plusieurs parties, nommer un matériau"
            corps[:, axe] += ecart
            (copie / "remarquables" / fichier.name).write_bytes(octets)
        return injecter

    ouvrage, ponton, pont = noeud("ouvrages.glb"), noeud("flottants.glb"), noeud("ouvrages.glb", "BRIDGE")
    maille = drague and (int((drague.y - grille["origine"]["y"]) // grille["pas_m"]) * grille["colonnes"]
                         + int((drague.x - grille["origine"]["x"]) // grille["pas_m"]))
    return (
        ("support absent du maître", "Maître", porte["id_monde"], lambda c, m: sql(
            m, f'UPDATE "{porte["couche"]}" SET id_support = ? WHERE id_monde = ?', "XXX-ABSENT-0000",
            porte["id_monde"])),
        ("objet hors du patch que la fiche n'admet plus (source effacée)", "Maître", dehors and dehors["id_monde"],
         lambda c, m: sql(m, f'UPDATE "{dehors["couche"]}" SET SORIND = ? WHERE id_monde = ?', "source inconnue",
                          dehors["id_monde"])),
        ("fichier étranger déposé dans le monde", "Monde livré", "intrus.glb",
         lambda c, m: (c / "remarquables" / "intrus.glb").write_bytes(b"glTF")),
        ("bouée déplacée de 10 cm dans balisage.json", "Concordance maître ↔ balisage.json", bouee,
         lambda c, m: retoucher(c / "balisage.json",
                                lambda b: b["objets"][bouee].update(x=balisage[bouee]["x"] + DECALAGE))),
        ("secteur d'un feu tourné de 1° dans balisage.json", "Concordance maître ↔ balisage.json", secteur,
         lambda c, m: retoucher(c / "balisage.json", lambda b: b["objets"][secteur]["feu"][
             "secteur_grille"].__setitem__(0, b["objets"][secteur]["feu"]["secteur_grille"][0] + 1.0))),
        ("obstacle retiré d'obstacles.json", "Obstacles", obstacle,
         lambda c, m: retoucher(c / "obstacles.json", lambda o: o["objets"].pop(obstacle))),
        ("placement déplacé de 10 cm dans mobilier.json", "Concordance maître ↔ mobilier.json", pose,
         lambda c, m: retoucher(c / mobilier, lambda p: p["placements"][rang]["position"].__setitem__(
             0, p["placements"][rang]["position"][0] + DECALAGE))),
        ("remarquable tourné de 1° dans mobilier.json", "Concordance maître ↔ mobilier.json", pose,
         lambda c, m: retoucher(c / mobilier, lambda p: p["placements"][rang].update(
             rotation_deg=p["placements"][rang]["rotation_deg"] + 1.0))),
        ("ouvrage déplacé de 10 cm dans ouvrages.glb", "Concordance maître ↔ ouvrages.glb", ouvrage[1],
         deplacer("ouvrages.glb", *ouvrage)),
        ("ponton déplacé de 10 cm dans flottants.glb", "Concordance maître ↔ ouvrages.glb", ponton[1],
         deplacer("flottants.glb", *ponton)),
        ("pont tournant refermé dans ouvrages.glb", "Concordance maître ↔ ouvrages.glb", pont[1],
         deplacer("ouvrages.glb", *pont, refermer)),
        ("placement que ni le maître ni la fiche ne connaissent", "Concordance maître ↔ mobilier.json",
         decor and "decor_intrus", lambda c, m: retoucher(c / decor, lambda p: p["placements"].append(
             pose_decor | {"id_monde": "decor_intrus"}))),
        ("décor de la fiche déplacé de 10 cm dans mobilier.json", "Habillage", decor and pose_decor["id_monde"],
         lambda c, m: retoucher(c / decor, lambda p: p["placements"][rang_decor]["position"].__setitem__(
             0, p["placements"][rang_decor]["position"][0] + DECALAGE))),
        ("portique de la fiche déplacé de 10 cm dans mobilier.json", "Habillage",
         portique and pose_portique["id_monde"], lambda c, m: retoucher(c / portique, lambda p: p["placements"][
             rang_portique]["position"].__setitem__(0, p["placements"][rang_portique]["position"][0] + DECALAGE))),
        ("portique que ni le maître ni la fiche n'annoncent", "Concordance maître ↔ mobilier.json",
         portique and "portique_intrus", lambda c, m: retoucher(c / portique, lambda p: p["placements"].append(
             pose_portique | {"id_monde": "portique_intrus"}))),
        ("mobilier d'une tuile poussé de 2 m vers l'Est, bollards à l'eau", "Habillage", quais and quais.stem,
         quais and colle(quais, 0, 2.0, "mobilier_bollard")),
        ("un matériau du bâti d'une tuile relevé de 10 cm", "Bâti collé", bati and bati.stem,
         bati and colle(bati, 1, DECALAGE, toit)),
        ("FIDN d'une bouée changé dans la table ids du maître", "Concordance maître ↔ cellule", bouee,
         lambda c, m: sql(m, "UPDATE ids SET fidn = fidn + 100000 WHERE id_monde = ?", bouee)),
        ("hauteur d'un feu relevée de 1 m au maître", "Concordance maître ↔ cellule", foyer,
         lambda c, m: sql(m, "UPDATE LIGHTS_P SET HEIGHT = HEIGHT + 1 WHERE id_monde = ?", foyer)),
        ("grille physique creusée de 10 cm sur une maille", "Fonds : grilles", "bathy", grille_physique(0, -DECALAGE)),
        ("fond dragué relevé de 10 cm sur une maille de la grille physique", "Fonds : profondeur", drague and "DRVAL1",
         grille_physique(maille, DECALAGE)),
        ("bouée posée sur un terre-plein", "Bouées en eau", bouee,
         lambda c, m: retoucher(c / "balisage.json", lambda b: b["objets"][bouee].update(x=quai.x, y=quai.y))),
        ("marque rattachée à un support lointain", "Marques fixes", porte["id_monde"], lambda c, m: sql(
            m, f'UPDATE "{porte["couche"]}" SET id_support = ? WHERE id_monde = ?', loin["id_monde"],
            porte["id_monde"])),
        ("cote d'un obstacle relevée de 10 cm", "Cotes", obstacle,
         lambda c, m: retoucher(c / "obstacles.json", lambda o: o["objets"][obstacle].update(
             cote=o["objets"][obstacle]["cote"] + DECALAGE))),
        ("motif d'un écart effacé au maître", "Journal", marque["id_monde"], lambda c, m: sql(
            m, f'UPDATE "{marque["couche"]}" SET ecart_motif = NULL WHERE id_monde = ?', marque["id_monde"])),
    )


def glb_extras(octets, entrees: dict, cle: str = "abaisse") -> bytes:
    """Le .glb de bâti `octets`, `entrees` ajoutées à `extras.<cle>` de son nœud « corps » (bloc JSON réécrit)."""
    taille = struct.unpack_from("<I", octets, 12)[0]
    doc, noeud = recette.noeud_corps(octets)
    noeud.setdefault("extras", {}).setdefault(cle, {}).update(entrees)
    texte = json.dumps(doc, separators=(",", ":")).encode()
    texte += b" " * (-len(texte) % 4)
    reste = bytes(octets[20 + taille:])
    return bytes(octets[:8]) + struct.pack("<II", 20 + len(texte) + len(reste), len(texte)) + b"JSON" + texte + reste


def defauts_bati(racine: Path, fiche_monde: dict, fiches: dict, index: dict, objets: dict):
    """Défauts du faîtage et de la pente du bâti collé, sur des bâtiments que le monde porte tels quels (un bâtiment
    déjà inscrit à `abaisse` est laissé) : (défaut, contrôle, mot, injection) comme defauts_monde."""
    niveaux = json.loads((racine / "monde.json").read_text(encoding="utf-8"))["niveaux"]
    maitre_de = {o["id_monde"]: m for m in objets for o in objets[m] if o["couche"] in recette.BATI}
    batiments = {o["id_monde"]: o for m in objets for o in objets[m] if o["couche"] in recette.BATI}
    ids = list(batiments)
    arbre = shapely.STRtree([batiments[i]["geom"] for i in ids])
    inscrits, pris = recette.abaisses_du_monde(racine), set()

    def sommets(octets, p):   # {matériau: vue (n, 3) du nœud « corps »} ; plan (Est, Nord) et cote de chaque vue
        doc, _ = recette.noeud_corps(octets)
        vues = {m["name"]: recette.lire_glb(octets, matiere=m["name"]).get("corps") for m in doc["materials"]}
        return {n: v for n, v in vues.items() if v is not None}

    def au_faite(vues, p, b, haut):   # masques, par matériau, des sommets du bâtiment b à la cote `haut`
        masques = {}
        for n, v in vues.items():
            plan = shapely.points(v[:, 0] + p["x"], -v[:, 2] + p["y"])
            masques[n] = shapely.dwithin(plan, b["geom"], 0.01) & (np.abs(v[:, 1] - haut) < 0.01)
        return masques

    def candidats():
        for nom, p in sorted(index["placements"].items()):
            if p["modele"] != "bati" or not (racine / p["fichier"]).is_file():
                continue
            octets = bytearray((racine / p["fichier"]).read_bytes())
            vues = sommets(octets, p)
            tous = np.concatenate([v for v in vues.values()])
            plan = shapely.points(tous[:, 0] + p["x"], -tous[:, 2] + p["y"])
            for k in np.argsort(-tous[:, 1]):   # du plus haut au plus bas : le premier sommet d'un bâtiment est son faîte
                for i in [ids[j] for j in arbre.query(plan[k], predicate="within")]:
                    b = batiments[i]
                    voulu = b["HEIGHT"] + fiches[maitre_de[i]].get("niveaux", niveaux)["pm95"]
                    if i in inscrits or i in pris or not abs(tous[k, 1] - voulu) < recette.TOL:
                        continue
                    pris.add(i)
                    yield nom, p, i, b, float(tous[k, 1])
                    break
                if len(pris) >= 40:
                    return

    def modifier(nom, p, i, b, haut, abaisse=0.0, inscription=None, lever=0.0):
        """Injection : le faîte du bâtiment i baissé de `abaisse` (inscrit à `inscription` s'il y en a une), ou ses
        sommets hors de l'emprise réduite de 0,3 m levés de `lever`."""
        def injecter(copie):
            chemin = copie / p["fichier"]
            octets = bytearray(chemin.read_bytes())
            vues = sommets(octets, p)
            for n, masque in au_faite(vues, p, b, haut).items():
                if lever:
                    plan = shapely.points(vues[n][:, 0] + p["x"], -vues[n][:, 2] + p["y"])
                    masque &= shapely.distance(plan, b["geom"].exterior) > 0.3
                vues[n][masque, 1] += lever - abaisse
            chemin.write_bytes(glb_extras(octets, {i: inscription}) if inscription else bytes(octets))
        return injecter

    liste = list(candidats())
    interieurs = []
    for c in liste:
        octets = bytearray((racine / c[1]["fichier"]).read_bytes())
        avant = recette.pentes_toits(octets)[1]
        vues = sommets(octets, c[1])
        for n, masque in au_faite(vues, c[1], c[3], c[4]).items():
            plan = shapely.points(vues[n][:, 0] + c[1]["x"], -vues[n][:, 2] + c[1]["y"])
            vues[n][masque & (shapely.distance(plan, c[3]["geom"].exterior) > 0.3), 1] += 30.0
        if recette.pentes_toits(octets)[1] > avant:
            interieurs.append(c)
    defauts = []
    abaissable = [c for c in liste if c not in interieurs[:1]]
    if abaissable:
        c = abaissable[0]
        defauts.append(("faîtage construit abaissé de 50 cm sans inscription à `abaisse`",
                        f"{maitre_de[c[2]]} : Bâti collé", c[2], modifier(*c, abaisse=0.5)))
    if len(abaissable) > 1:
        c = abaissable[1]
        defauts.append(("faîtage abaissé de 50 cm, inscrit à `abaisse` pour 80 cm",
                        f"{maitre_de[c[2]]} : Bâti collé", c[2], modifier(
                            *c, abaisse=0.5, inscription={"m": 0.8, "motif": recette.MOTIF_ABAISSE})))
    if len(abaissable) > 2:
        c = abaissable[2]
        defauts.append(("faîtage abaissé de 50 cm, inscrit à `abaisse` avec un autre motif",
                        f"{maitre_de[c[2]]} : Bâti collé", c[2], modifier(
                            *c, abaisse=0.5, inscription={"m": 0.5, "motif": "autre"})))
    def poser(nom, p, i, b, haut, base, hauteur, motif=recette.MOTIF_POSE):
        """Injection : le bâtiment i, construit tel quel, inscrit à `pose_sol` (base, hauteur, motif)."""
        def injecter(copie):
            chemin = copie / p["fichier"]
            chemin.write_bytes(glb_extras(chemin.read_bytes(), {i: {"base": base, "hauteur": hauteur, "motif": motif}},
                                          "pose_sol"))
        return injecter

    # Le monde n'est pas encore produit avec `pose_sol` : les deux défauts inscrivent un bâtiment que le monde porte
    # tel quel (faîtage au-dessus du sol, donc inscription abusive), sommet construit `haut`.
    ordinaires = [c for c in liste if c not in abaissable[:3]]
    if ordinaires:
        c = ordinaires[0]
        defauts.append(("`pose_sol` inscrit sur un bâtiment dont le faîtage est au-dessus du sol",
                        f"{maitre_de[c[2]]} : Bâti collé", "abusive", poser(*c, base=c[4] - 5.0, hauteur=5.0)))
    if len(ordinaires) > 1:
        c = ordinaires[1]
        defauts.append(("hauteur posée faussée de 1 m dans `pose_sol`",
                        f"{maitre_de[c[2]]} : Bâti collé", "hauteur posée :", poser(*c, base=c[4] - 5.0, hauteur=6.0)))
    # Bâtiments que le monde pose sur le sol 3D (`pose_sol`) : sommets de l'un d'eux (ceux dont le plan est dans son emprise,
    # qu'aucun autre bâtiment ne touche) et sa `base` inscrite décalés ensemble de d : seule la mesure du sol relève le défaut.
    pris_pose = {c[2] for c in liste}
    posees = {i: (p, r) for i, r in recette.inscrits_du_monde(racine, "pose_sol").items() if i in batiments
              for p in index["placements"].values() if p["modele"] == "bati" and (racine / p["fichier"]).is_file()
              and i in recette.noeud_corps((racine / p["fichier"]).read_bytes())[1].get("extras", {}).get("pose_sol", {})}

    def decaler_pose(i, p, r, d):
        zone = batiments[i]["geom"].buffer(0.3)
        def injecter(copie):
            chemin = copie / p["fichier"]
            octets = bytearray(chemin.read_bytes())
            for v in sommets(octets, p).values():
                v[shapely.intersects(shapely.points(v[:, 0] + p["x"], -v[:, 2] + p["y"]), zone), 1] += d
            chemin.write_bytes(glb_extras(octets, {i: {**r, "base": r["base"] + d}}, "pose_sol"))
        return injecter
    seuls = [i for i in posees if i not in pris_pose and len(arbre.query(batiments[i]["geom"].buffer(0.3))) == 1]
    # un bâtiment par sens (deux décalages du même fichier se cumuleraient) ; le mot porte l'identifiant, que le défaut
    # d'une inscription abusive (autre bâtiment, même message) ne prête pas
    for i, d, sens in zip(seuls, (1.0, -1.0), ("haut", "bas")):
        defauts.append((f"base d'un bâtiment posé sur le sol 3D décalée de 1 m vers le {sens} (inscription comprise)",
                        f"{maitre_de[i]} : Bâti collé", f"{i} : base posée à", decaler_pose(i, *posees[i], d)))
    def inscrire(nom, p, i, b, haut, **inscription):
        """Injection : le bâtiment i, construit tel quel, inscrit à `cuves` (forme, robe, pont, sommet)."""
        def injecter(copie):
            chemin = copie / p["fichier"]
            chemin.write_bytes(glb_extras(chemin.read_bytes(), {i: inscription}, "cuves"))
        return injecter

    # Pas de cuve inscrite dans le monde produit : trois bâtiments que le monde porte tels quels (toit au niveau du
    # sommet, donc « couvercle » pour une cuve flottante) sont inscrits en cuves de défaut.
    cuvables = [c for c in ordinaires[2:5]]
    modeles = (("sommet d'une cuve flottante faussé de 1 m", "cuve : sommet inscrit", lambda h: dict(
                   forme="flottant", robe=h + 1.0, pont=h - 3.0, sommet=h + 1.0)),
               ("couvercle sur une cuve flottante", "couvercle", lambda h: dict(
                   forme="flottant", robe=h, pont=h - 3.0, sommet=h)),
               ("forme de cuve inconnue", "forme", lambda h: dict(forme="cylindre", robe=h, pont=None, sommet=h)))
    for c, (nom, mot, fabrique) in zip(cuvables, modeles):
        defauts.append((nom, f"{maitre_de[c[2]]} : Bâti collé", mot, inscrire(*c, **fabrique(c[4]))))
    if interieurs:
        c = interieurs[0]
        defauts.append(("faîte d'un bâtiment à pans levé : un pan à plus de 60°", "monde : Bâti collé et mobilier",
                        c[1]["fichier"].split("/")[-1].removesuffix(".glb"), modifier(*c, lever=30.0)))
    return tuple(defauts)


def defauts_monde(racine: Path):
    """(défaut, contrôle qui doit le relever (« <maître ou monde> : <début du nom> »), mot que l'écart doit contenir,
    injection dans la copie du monde)."""
    fiche_monde = tomllib.loads((CONFIG / "monde.toml").read_text(encoding="utf-8"))
    fiches = {m: tomllib.loads((CONFIG / "zones" / f"{m}.toml").read_text(encoding="utf-8"))
              for m in fiche_monde["maitres"]}
    codes = {f["zone"]["code"]: m for m, f in fiches.items()}

    def maitre(i):
        return codes[i.split("-")[0]]
    index = json.loads((racine / "tuiles" / "index.json").read_text(encoding="utf-8"))
    balisage = json.loads((racine / "balisage.json").read_text(encoding="utf-8"))["objets"]
    obstacle = next(iter(json.loads((racine / "obstacles.json").read_text(encoding="utf-8"))["objets"]))
    pose = next(i for i in index["placements"] if re.fullmatch(r"[A-Z]+-[A-Z_]{6}-\d+", i))
    bati = next(i for i in index["placements"] if i.startswith("bati_"))
    bouee = next(i for i, b in balisage.items() if b["classe"].startswith("BOY"))
    # placement qui n'est pas du décor lointain (§ 7.5.3) : un autre bâti collé que celui du défaut précédent
    sans_toujours = next(i for i in index["placements"] if i.startswith("bati_") and i != bati)
    # nœud d'une seule partie dans une tuile de 15 : ses sommets sont une vue sur le fichier (recette.lire_glb)
    tuile, noeud = next((t, nom) for t in index["tuiles"] if t["z"] == 15 and "ouvrages.glb" in t["fichiers"]
                        for nom, s in recette.lire_glb(recette.chemin_tuile(racine, t, "ouvrages.glb").read_bytes()
                                                       ).items() if not s.flags.owndata)
    # doublon écarté de balisage.json dont le gardé y est : réintroduit sous son identifiant
    objets = {m: recette.objets_maitre(m) for m in fiche_monde["maitres"]}
    paires = recette.doublons(objets, {m: shapely.Polygon(f["emprise"]["contour"]) for m, f in fiches.items()},
                              fiche_monde["maitres"])
    garde, ecarte = next((g, e) for g, e, _ in paires if g in balisage)
    # bâtiment construit d'un maître, sous le modèle posé d'un autre maître : le modèle le plus emprisé (hors `pose`, que
    # le défaut du placement déplacé touche) est reposé sur le centre du bâtiment (50 m² au moins, moitié de l'emprise
    # du modèle au plus) ; `couvre` est vide si le monde n'a pas un tel bâtiment
    emprises = {i: e for i, e in recette.emprises_remarquables(racine).items()
                if re.fullmatch(r"[A-Z]+-[A-Z_]{6}-\d+", i) and i != pose}
    modele = max(emprises, key=lambda i: emprises[i].area)
    centres, _, aires = recette.toits(racine)
    sous_toit = shapely.STRtree(shapely.points(centres))
    ecartes = {e for _, e, _ in paires}   # construits chez le maître qui les garde, non chez celui-ci
    couvre = next(((m, o["id_monde"], o["geom"]) for m in fiche_monde["maitres"] if m != maitre(modele)
                   for o in objets[m] if o["couche"] in recette.BATI and o["id_monde"] not in ecartes
                   and 50 <= o["geom"].area <= emprises[modele].area / 2
                   and not any(e.intersects(o["geom"]) for e in emprises.values())
                   and aires[sous_toit.query(o["geom"], predicate="contains")].sum() >= o["geom"].area / 2), None)
    def sondes(m):   # sondes de la cellule du maître m : x, y Lambert, profondeur
        cellule = next((racine / "ecdis" / "ENC_ROOT").glob(f"*{fiches[m]['s57']['cellule']}.000"))
        return np.vstack([np.column_stack((*recette.PROJ(c[:, 0], c[:, 1]), c[:, 2]))
                          for o in recette.lire_couche(cellule, "SOUNDG")
                          for c in [shapely.get_coordinates(o["geom"], include_z=True)]])
    # sonde de la cellule de Port 2000 sous une maille de 15 : la maille relevée à 10 cm au-dessus de la sonde
    contour = shapely.Polygon(fiches["port_2000"]["emprise"]["contour"])
    sx, sy, profondeur = next(s for s in sondes("port_2000") if contour.contains(shapely.Point(s[:2]))
                              and not np.isnan(recette.valeurs_niveau(racine, 15, [s[0]], [s[1]])[0]))
    zh = fiches["port_2000"]["niveaux"]["zh"]
    # sonde de la cellule de la base où ni le 15 ni le 13 ne répondent, hors des contours des maîtres fins : sa maille
    # de fonds_25 relevée à 10 cm au-dessus de la sonde (ZH du lieu au centre de la maille, comme la recette)
    base = fiche_monde["zones"][0]["base"][0]   # la première fenêtre de la base (la seule qui ait un rang : « base »)
    fins = shapely.union_all([shapely.Polygon(f["emprise"]["contour"]) for m, f in fiches.items() if m != base])
    bx, by, bp = next(s for s in sondes(base) if not fins.contains(shapely.Point(s[:2]))
                      and all(np.isnan(recette.valeurs_niveau(racine, z, [s[0]], [s[1]])[0]) for z in (15, 13))
                      and not np.isnan(recette.valeurs_niveau(racine, recette.FONDS_25, [s[0]], [s[1]])[0]))
    bx, by = (np.floor(bx / 25) + 0.5) * 25, (np.floor(by / 25) + 0.5) * 25   # centre de sa maille de 25 m
    sous_la_sonde_25 = next(t for t in index["tuiles"] if t["z"] == 9
                            and recette.contour_tuile(9, t["x"], t["y"])[0].contains(shapely.Point(bx, by)))
    zh_base = float(recette.surface("ZH", np.array([bx]), np.array([by]))[0])
    treize = next(t for t in index["tuiles"] if t["z"] == 13)
    # maille de 15 hors de tous les contours des maîtres fins prise dans le MNT d'un maître (ETDEL, 18/11/2026 : la base
    # fait foi hors des contours) : un point où le MNT s'écarte de plus de 1 cm du 15 livré ; sans objet si le monde
    # livré la porte déjà (ancienne règle : le 15 y est le MNT)
    maitre_mnt = next(m for m in fiche_monde["maitres"] if m != base)
    with rasterio.open(MAITRES / maitre_mnt / "mnt_maitre.tif") as raster:
        g, gx, gy = raster.read(1)[::-1][::40, ::40], raster.bounds.left, raster.bounds.bottom
    px, py = np.meshgrid(gx + 2.5 + 200 * np.arange(g.shape[1]), gy + 2.5 + 200 * np.arange(g.shape[0]))
    livre15 = recette.valeurs_niveau(racine, 15, px, py)
    k = np.flatnonzero(~shapely.contains_xy(fins, px.ravel(), py.ravel()) & ~np.isnan(livre15.ravel())
                       & (np.abs(g.ravel() - livre15.ravel()) > 0.01))
    hors_contour = None if not k.size else (px.ravel()[k[0]], py.ravel()[k[0]], g.ravel()[k[0]])

    def grille(t, x, y, valeur=None, ecart=0.0, nom="altitude"):
        """Retouche la maille de la grille nom.* de la tuile t qui contient (x, y) (premier point de la tuile s'il n'est
        pas donné)."""
        def injecter(copie):
            e = json.loads(recette.chemin_tuile(copie, t, f"{nom}.json").read_text(encoding="utf-8"))
            octets = bytearray(recette.chemin_tuile(copie, t, f"{nom}.bin").read_bytes())
            g = np.frombuffer(octets, "<f4").reshape(e["lignes"], e["colonnes"])
            if x is None:
                l, c = (k[0] for k in np.nonzero(~np.isnan(g)))
            else:
                l, c = int((y - e["origine"]["y"]) // e["pas_m"]), int((x - e["origine"]["x"]) // e["pas_m"])
            g[l, c] = g[l, c] + ecart if valeur is None else valeur
            recette.chemin_tuile(copie, t, f"{nom}.bin").write_bytes(octets)
        return injecter

    def deplacer_noeud(copie):
        octets = bytearray(recette.chemin_tuile(copie, tuile, "ouvrages.glb").read_bytes())
        recette.lire_glb(octets)[noeud][:, 0] += DECALAGE
        recette.chemin_tuile(copie, tuile, "ouvrages.glb").write_bytes(octets)

    def matiere_detail(chemin):   # premier matériau du nœud « detail » d'un .glb de bâti, None sans ce nœud
        octets = chemin.read_bytes()
        doc = json.loads(octets[20:20 + int.from_bytes(octets[12:16], "little")])
        n = next((n for n in doc["nodes"] if n.get("name") == "detail"), None)
        return n and doc["materials"][doc["meshes"][n["mesh"]]["primitives"][0]["material"]]["name"]

    # bâti collé à nœud « detail » (bati.py), s'il y en a : une partie déplacée de DETAIL_LOIN, hors de la marge du contrôle
    avec_detail = next(((i, nom) for i, q in index["placements"].items() if q["modele"] == "bati" and i != bati
                        and i != sans_toujours for nom in [matiere_detail(racine / q["fichier"])] if nom), None)

    def deplacer_detail(copie):
        i, nom = avec_detail
        chemin = copie / index["placements"][i]["fichier"]
        octets = bytearray(chemin.read_bytes())
        recette.lire_glb(octets, matiere=nom)["detail"][:, 0] += DETAIL_LOIN
        chemin.write_bytes(octets)

    if avec_detail is not None:
        detail_deplace = (("partie du nœud « detail » d'un bâti collé déplacée de 4 m",
                                 "monde : Bâti collé et mobilier", avec_detail[0], deplacer_detail),)
    else:
        detail_deplace = ()
    sous_la_sonde = next(t for t in index["tuiles"] if t["z"] == 15
                         and recette.contour_tuile(15, t["x"], t["y"])[0].contains(shapely.Point(sx, sy)))
    index_json = lambda c: c / "tuiles" / "index.json"
    prises_au_mnt = ()
    if hors_contour is not None:
        sous_le_point = next(t for t in index["tuiles"] if t["z"] == 15
                             and recette.contour_tuile(15, t["x"], t["y"])[0].contains(shapely.Point(*hors_contour[:2])))
        prises_au_mnt = (("maille de 15 hors des contours prise dans le MNT d'un maître", "monde : Fonds du monde",
                          f"tuile 15/{sous_le_point['x']}/{sous_le_point['y']}",
                          grille(sous_le_point, hors_contour[0], hors_contour[1], valeur=np.float32(hors_contour[2]))),)
    # nœud de la toile au contour des maîtres (§ 7.12.1) : maille de 15 hors des contours, à moins de 5 m de l'un, 1 m
    # sous la PM95, dans une tuile qu'aucun autre défaut ne touche, relevée de 10 cm ; la recette doit la dire « sur la
    # toile » ; sans objet si aucune
    autres = {(t["x"], t["y"]) for t in [sous_la_sonde] + ([sous_le_point] if prises_au_mnt else [])}
    pres, pm95 = fins.buffer(5.0), fiches[maitre_mnt]["niveaux"]["pm95"]
    noeud_toile = None
    for t in (t for t in index["tuiles"] if t["z"] == 15 and (t["x"], t["y"]) not in autres):
        e, g = recette.lire_grille(recette.chemin_tuile(racine, t, "altitude.json"))
        qx, qy = np.meshgrid(e["origine"]["x"] + e["pas_m"] * (np.arange(e["colonnes"]) + 0.5),
                             e["origine"]["y"] + e["pas_m"] * (np.arange(e["lignes"]) + 0.5))
        k = np.flatnonzero((g < pm95 - 1.0) & shapely.contains_xy(pres, qx, qy) & ~shapely.contains_xy(fins, qx, qy))
        if k.size:
            noeud_toile = (t, qx.flat[k[0]], qy.flat[k[0]])
            break
    if noeud_toile is not None:
        t, qx, qy = noeud_toile
        prises_au_mnt += (("nœud de la toile au contour des maîtres relevé de 10 cm", "monde : Fonds du monde",
                           f"tuile 15/{t['x']}/{t['y']} : 1 mailles hors de la règle des grilles (1 sur la toile)",
                           grille(t, qx, qy, ecart=DECALAGE)),)
    return prises_au_mnt + detail_deplace + (
        ("placement déplacé de 10 cm dans l'index", f"{maitre(pose)} : Concordance maître ↔ placements", pose,
         lambda c: retoucher(index_json(c), lambda p: p["placements"][pose].update(
             x=p["placements"][pose]["x"] + DECALAGE))),
        ("maille de 15 relevée sous une sonde de la carte", "port_2000 : Fonds : profondeur", "sondes",
         grille(sous_la_sonde, sx, sy, valeur=np.float32(zh - profondeur + DECALAGE))),
        ("maille de fonds_25 relevée sous une sonde de la carte de la base", f"{base} : Fonds : profondeur", "sondes",
         grille(sous_la_sonde_25, bx, by, valeur=np.float32(zh_base - bp + DECALAGE), nom="fonds_25")),
        ("obstacle retiré d'obstacles.json", f"{maitre(obstacle)} : Obstacles", obstacle,
         lambda c: retoucher(c / "obstacles.json", lambda o: o["objets"].pop(obstacle))),
        ("bouée déplacée de 10 cm dans balisage.json", f"{maitre(bouee)} : Concordance maître ↔ balisage.json", bouee,
         lambda c: retoucher(c / "balisage.json",
                             lambda b: b["objets"][bouee].update(x=balisage[bouee]["x"] + DECALAGE))),
        ("ouvrage déplacé de 10 cm dans ouvrages.glb", f"{maitre(noeud)} : Concordance maître ↔ ouvrages.glb", noeud,
         deplacer_noeud),
        # foyer admis à 5 cm au-dessus du sommet de son modèle (FOYERS_ADMIS) : relevé de 20 cm, il est refusé
        *(("foyer admis relevé de 20 cm dans balisage.json", f"{maitre(admis)} : Cotes", "au-dessus de",
           lambda c, admis=admis: retoucher(c / "balisage.json", lambda b: b["objets"][admis]["feu"].update(
               cote_foyer=balisage[admis]["feu"]["cote_foyer"] + 0.20)))
          for admis in recette.FOYERS_ADMIS if admis in balisage),
        ("doublon écarté réintroduit dans balisage.json", "monde : Rien ne se crée deux fois", ecarte,
         lambda c: retoucher(c / "balisage.json", lambda b: b["objets"].__setitem__(ecarte, b["objets"][garde]))),
        ("maille de 13 relevée de 10 cm", "monde : Fonds du monde", f"tuile 13/{treize['x']}/{treize['y']}",
         grille(treize, None, None, ecart=DECALAGE)),
        ("fichier étranger déposé dans le monde", "monde : Monde livré", "intrus.glb",
         lambda c: (c / "remarquables" / "intrus.glb").write_bytes(b"glTF")),
        ("anneau « toujours » posé sur un bâti collé, qui n'est pas du décor lointain", "monde : Monde livré",
         sans_toujours, lambda c: retoucher(index_json(c), lambda p: p["placements"][sans_toujours].update(
             anneau="toujours"))),
        ("modèle d'un autre maître reposé sur un bâtiment construit", f"{couvre[0]} : Bâti collé", couvre[1],
         lambda c: retoucher(index_json(c), lambda p: p["placements"][modele].update(
             x=p["placements"][modele]["x"] + couvre[2].centroid.x - emprises[modele].centroid.x,
             y=p["placements"][modele]["y"] + couvre[2].centroid.y - emprises[modele].centroid.y))),
        ("bâti collé d'une tuile déplacé de 10 cm dans l'index", "monde : Bâti collé", bati,
         lambda c: retoucher(index_json(c), lambda p: p["placements"][bati].update(
             x=p["placements"][bati]["x"] + DECALAGE))),
    ) + defauts_bati(racine, fiche_monde, fiches, index, objets)


def prouver_monde(racine: Path = BUILD / "monde", seulement_bati: bool = False) -> int:
    """Recette du monde intact, puis d'une copie qui porte tous les défauts : chacun doit être relevé. `seulement_bati` :
    ceux du faîtage et de la pente du bâti seuls (un monde partiel n'a pas de quoi porter les autres)."""
    intact = recette.controler_monde(racine)
    connus = {(f"{qui} : {n}", a) for qui, res in intact["resultats"].items() for n, _, _, an, *_ in res for a in an}
    if seulement_bati:
        fiche_monde = tomllib.loads((CONFIG / "monde.toml").read_text(encoding="utf-8"))
        fiches = {m: tomllib.loads((CONFIG / "zones" / f"{m}.toml").read_text(encoding="utf-8"))
                  for m in fiche_monde["maitres"]}
        liste = defauts_bati(racine, fiche_monde, fiches, json.loads((racine / "tuiles" / "index.json").read_text(
            encoding="utf-8")), intact["objets"])
    else:
        liste = defauts_monde(racine)
    with tempfile.TemporaryDirectory() as dossier:
        copie = Path(shutil.copytree(racine, Path(dossier) / "monde"))
        for _, _, _, injecter in liste:
            injecter(copie)
        bilan = recette.controler_monde(copie)
    neufs = {f"{qui} : {n}": [a for a in an if (f"{qui} : {n}", a) not in connus]
             for qui, res in bilan["resultats"].items() for n, _, _, an, *_ in res}
    manques = 0
    for defaut, attendu, mot, _ in liste:
        nom = next((n for n in neufs if n.startswith(attendu)), None)
        releve = next((a for a in neufs.get(nom, ()) if mot in a), None)
        manques += releve is None
        print(f"[{'DETECTE' if releve else 'MANQUE'}] {defaut} → {nom} : {releve}")
    print("Relevé aussi, dans la copie : " + " ; ".join(f"{n} ({len(a)})" for n, a in neufs.items() if a))
    print(f"Preuve {'INCOMPLETE' if manques else 'FAITE'} : {manques} défaut(s) non détecté(s) sur {len(liste)}")
    return 1 if manques else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    arguments = argparse.ArgumentParser(description="Preuve que la recette croisée détecte des défauts injectés")
    choix = arguments.add_mutually_exclusive_group(required=True)
    choix.add_argument("--zone")
    choix.add_argument("--monde", action="store_true")
    arguments.add_argument("--racine", type=Path, default=BUILD / "monde", help="avec --monde : le monde à contrôler")
    arguments.add_argument("--bati", action="store_true", help="avec --monde : les défauts du bâti seuls")
    lus = arguments.parse_args()
    if lus.monde:
        sys.exit(prouver_monde(lus.racine, lus.bati))
    zone = lus.zone
    intact = {(nom, a) for nom, _, _, anomalies, *_ in recette.controler(zone) for a in anomalies}
    manques, prouves = 0, set()
    for defaut, attendu, objet, injecter in defauts(zone):
        if objet is None:
            print(f"[SANS OBJET] {defaut} : rien de tel dans la zone")
            continue
        with tempfile.TemporaryDirectory() as dossier:
            copie = Path(shutil.copytree(BUILD / "godot", Path(dossier) / "godot"))
            maitre = Path(shutil.copy(MAITRES / zone / "maitre.gpkg", dossier))
            injecter(copie, maitre)
            neufs = {}
            for nom, _, _, anomalies, *_ in recette.controler(zone, copie, maitre):
                neufs[nom] = [a for a in anomalies if (nom, a) not in intact]
        nom = next(n for n in neufs if n.startswith(attendu))
        releve = next((a for a in neufs[nom] if objet in a), None)
        manques += releve is None
        prouves.add(nom)
        print(f"[{'DETECTE' if releve else 'MANQUE'}] {defaut} → {nom} : {releve}")
        print("    relevé aussi par : " + " ; ".join(n.split(" : ")[0] for n, a in neufs.items() if a and n != nom))
    sans = [n for n in neufs if n not in prouves]
    print(f"Contrôles sans défaut injecté : {', '.join(sans) or 'aucun'}")
    print(f"Preuve {'INCOMPLETE' if manques or sans else 'FAITE'} : {manques} défaut(s) non détecté(s)")
    sys.exit(1 if manques or sans else 0)

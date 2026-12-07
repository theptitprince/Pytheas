# ETDEL © 2026 — habillage 3D : décor non cartographié de la fiche de zone et mobilier des quais, écrits sans Blender
"""Décor et mobilier d'une zone (docs/30_monde.md, § 7.8.1 étape 10, § 7.9.1, § 7.9.3), appelé par
outils/monde_3d/generer.py quand la fiche de zone porte la table [habillage]. Rien ici n'est au maître ni ne déplace
un objet cartographié : ce sont des placements de plus, sans collision, livrés comme le bâti collé (§ 7.8.4).

Décor, [[habillage.decor]] de la fiche : un modèle par entrée, fait de pavés, livré dans remarquables/decor_<nom>.glb et
posé à son `origine` (placement « decor_<nom> », modèle « decor », cap 0, cote 0 : les sommets sont cotés sur le
niveau moyen). Pavé : `axe` [xa, ya, xb, yb] en mètres Lambert Manche, `largeur`, `dessus` et `dessous` [en a, en b]
en mètres au-dessus du niveau moyen, `matiere` : « acier » (gris de la banque portuaire) ou une classe du sol dessiné
(outils/monde_3d/sol.py), dont il prend la couleur mesurée.
Mobilier des quais, deux modèles de la banque portuaire (banque_portuaire.py), collés par tuile dans
remarquables/mobilier_<i>_<j>.glb (placement « mobilier_<i>_<j> », modèle « mobilier », au coin de la tuile) :
    bollard   tous les ESPACEMENT_BOLLARDS le long des quais d'accostage : lignes SLCONS de CATSLC 6 du maître (quai,
              « wharf ») et fronts d'accostage des postes de ferry de la fiche ; en retrait de RETRAIT_BOLLARD de
              l'arête, pied au sol du monde ;
    defense   aux postes de ferry, [[habillage.ferry]] de la fiche : tous les ESPACEMENT_DEFENSES le long de `front`
              (deux points d'une même ligne de quai du maître : le front est la ligne du maître entre eux), plaquée
              au parement, dessus à la cote du quai ; ou une par duc-d'Albe de
              `ducs`, sur sa face au cap grille `face` (côté du navire), dessus à la cote de sa tête.
Rien n'est posé ailleurs : là où ni la carte ni la fiche ne disent qu'un navire accoste, pas de mobilier. Clés de
[habillage] (Port 2000) : `accostage_m`, un quai de CATSLC 6 n'est d'accostage qu'à cette distance au plus d'un poste
(BERTHS) du maître ; `defenses_m`, une défense tous les tant de mètres le long de chaque quai d'accostage.
Portiques à conteneurs, [[habillage.portiques]] de la fiche (`portiques`) : modèle générique de la bibliothèque d'ETDEL
remis à la charte dans la banque (banque_remarquables.py), un placement par portique, `id_monde` « portique_<nom> »,
à `position`, façade (côté de l'eau) au cap grille `cap`, pied au sol du monde, sans collision ; rien au maître.
Modèles de la fiche d'un maître sans [habillage], [decor_lointain].poses (ponts de la Seine, vus de loin) : mêmes
placements que les portiques, avec les clés `cote` (m NM : pied à cette cote absolue, au lieu du sol du monde) et
`anneau` (anneau de chargement, « toujours » : vu de loin) ; la table [habillage] n'y est pas : elle
mettrait le sol dessiné, le mobilier et les défenses du maître au programme (monde.py).
Tuile d'un placement (`cote`) : côté d'une tuile carrée de l'ancien découpage (clé i, j), ou, pour le monde en pyramide
(outils/monde_3d/monde.py), fonction (x, y) → (clé de la tuile, coin sud-ouest), comme bati.construire ; clé None :
hors des tuiles écrites, mobilier non posé (monde.py le liste).
"""

import numpy as np
import shapely
import shapely.ops

from outils.monde_3d import banque_portuaire, bati

# ESTIME, sans mesure (usages courants d'un quai de commerce) :
ESPACEMENT_BOLLARDS = 25.0   # m : entre 15 et 30 m selon les ports
RETRAIT_BOLLARD = 1.0        # m : de l'arête du quai à l'axe du bollard
ESPACEMENT_DEFENSES = 12.0   # m : le long d'un front d'accostage
ACIER = banque_portuaire.MODELES["grue_a_fleche"]["couleur"]   # gris d'acier peint, ESTIME (banque portuaire)
POSE = {"rotation_deg": 0.0, "reference_cote": "absolue", "cote": 0.0, "collision": False, "radar": True,
        "epouse_terrain": False}


def pave(axe, largeur: float, dessus, dessous) -> tuple:
    """Pavé le long d'un axe : positions (Est, Nord, cote), normales, triangles ; quatre sommets par face."""
    a, b = np.array(axe[:2], float), np.array(axe[2:], float)
    n = np.array([b[1] - a[1], a[0] - b[0]]) / np.hypot(*(b - a)) * largeur / 2   # vers la droite de l'axe
    tour = (a - n, a + n, b + n, b - n)   # sens trigonométrique vu de dessus
    coins = np.array([[*p, z] for cotes in (dessous, dessus) for p, z in zip(tour, np.repeat(cotes, 2))])
    faces = coins[[[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]]
    normales = np.cross(faces[:, 1] - faces[:, 0], faces[:, 2] - faces[:, 0])
    return (faces.reshape(-1, 3), np.repeat(normales / np.linalg.norm(normales, axis=1, keepdims=True), 4, axis=0),
            (4 * np.arange(6)[:, None] + (0, 1, 2, 0, 2, 3)).reshape(-1, 3))


def exemplaire(modele: str, x: float, y: float, cote: float, cap: float) -> list[tuple]:
    """Boîtes d'un modèle de la banque portuaire posé en (x, y, cote), sa façade (+Y) au cap grille `cap`."""
    c, s = np.cos(np.radians(cap)), np.sin(np.radians(cap))
    tourne = np.array([[c, s, 0.0], [-s, c, 0.0], [0.0, 0.0, 1.0]])
    return [(p @ tourne.T + (x, y, cote), n @ tourne.T, t)
            for p, n, t in (banque_portuaire.boite(*b) for b in banque_portuaire.MODELES[modele]["boites"])]


def partie(nom: str, couleur, morceaux: list[tuple]) -> dict:
    """Partie d'un .glb (bati.glb) : morceaux (positions, normales, triangles) collés sous un matériau uni."""
    rangs = np.cumsum([0, *(len(m[0]) for m in morceaux)])
    return {"nom": nom, "couleur": couleur, "image": None, "positions": np.concatenate([m[0] for m in morceaux]),
            "normales": np.concatenate([m[1] for m in morceaux]),
            "triangles": np.concatenate([m[2] + r for m, r in zip(morceaux, rangs)])}


def mobilier(fiche: dict, maitre: dict, sol, ducs: dict, rayon: float) -> list[tuple]:
    """(modèle, x, y, cote du pied, cap grille de la façade) des bollards et des défenses de la zone. `sol` : fonction
    (x, y) → cote du sol du monde ; `ducs` : {id_monde: (x, y, cote de la tête)} ; `rayon` : celui d'un duc-d'Albe."""
    terres = shapely.union_all([o["geometry"] for o in maitre["LNDARE_A"]])
    haut = banque_portuaire.MODELES["defense"]["boites"][0][5]

    def le_long(ligne, pas: float):
        """(point de l'arête, normale unitaire vers l'eau, cap de cette normale) tous les `pas` le long d'un quai."""
        for d in np.arange(pas / 2, ligne.length, pas):
            (ax, ay), (bx, by) = (ligne.interpolate(d + e).coords[0] for e in (-0.1, 0.1))
            n = np.array([by - ay, ax - bx]) / np.hypot(bx - ax, by - ay)
            p = np.array(ligne.interpolate(d).coords[0])
            if shapely.contains_xy(terres, *(p + n)):
                n = -n
            yield p, n, float(np.degrees(np.arctan2(n[0], n[1])) % 360.0)

    def au_sol(x: float, y: float) -> float:
        return float(sol(np.array([x]), np.array([y]))[0])

    habillage, postes = fiche["habillage"], shapely.multipoints([o["geometry"] for o in maitre["BERTHS_P"]])
    poses, fronts = [], [o["geometry"] for o in maitre["SLCONS_L"] if o["CATSLC"] == 6 and (
        "accostage_m" not in habillage or shapely.distance(o["geometry"], postes) <= habillage["accostage_m"])]
    if "defenses_m" in habillage:   # défenses le long de tout quai d'accostage du maître
        epaisseur = banque_portuaire.MODELES["defense"]["boites"][0][3]
        for front in fronts:
            for p, n, cap in le_long(front, habillage["defenses_m"]):
                # en angle, au bout d'un quai, la normale peut tomber sur la terre : pas de défense tournée vers elle
                if not shapely.contains_xy(terres, *(p + epaisseur / 2 * n)):
                    poses.append(("defense", *p, au_sol(*(p - 0.5 * n)) - haut, cap))
    for poste in habillage.get("ferry", []):
        if "front" in poste:
            bouts = shapely.points(poste["front"])
            quai = min((o["geometry"] for o in maitre["SLCONS_L"]), key=lambda g: shapely.distance(bouts, g).max())
            if shapely.distance(bouts, quai).max() > 0.5:
                raise SystemExit(f"[[habillage.ferry]] {poste['poste']} : front hors d'une ligne de quai du maître")
            front = shapely.ops.substring(quai, *sorted(quai.project(bout) for bout in bouts))
            if not any(front.covered_by(g.buffer(0.5)) for g in fronts):   # déjà quai d'accostage au maître : une fois
                fronts.append(front)
            for p, n, cap in le_long(front, ESPACEMENT_DEFENSES):
                poses.append(("defense", *p, au_sol(*(p - 0.5 * n)) - haut, cap))
        for duc in poste.get("ducs", []):
            x, y, tete = ducs[duc]
            face = np.radians(poste["face"])
            poses.append(("defense", x + rayon * np.sin(face), y + rayon * np.cos(face), tete - haut, poste["face"]))
    for front in fronts:
        for p, n, cap in le_long(front, ESPACEMENT_BOLLARDS):
            x, y = p - RETRAIT_BOLLARD * n
            poses.append(("bollard", x, y, au_sol(x, y), cap))
    return poses


def _tuile(cote):
    """(x, y) → (clé de la tuile, coin sud-ouest) : `cote` lui-même s'il est une fonction, sinon tuile carrée (i, j)."""
    if callable(cote):
        return cote
    return lambda x, y: ((int(x // cote), int(y // cote)), (int(x // cote) * cote, int(y // cote) * cote))


def portiques(fiche: dict, sol, cote) -> list[tuple]:
    """(clé de la tuile…, placement) des portiques de [[habillage.portiques]] et des poses de [decor_lointain] (vide si la
    fiche n'a ni l'un ni l'autre). `sol` : fonction (x, y) → cote du sol."""
    tuile, poses = _tuile(cote), []
    for p in [*fiche.get("habillage", {}).get("portiques", []), *fiche.get("decor_lointain", {}).get("poses", [])]:
        x, y = p["position"]
        cle, coin = tuile(x, y)
        poses.append((*cle, {"id_monde": f"portique_{p['nom']}", "modele": p["modele"],
                             "fichier": f"remarquables/{p['modele']}.glb", "position": [x - coin[0], y - coin[1]],
                             "rotation_deg": float(p["cap"]),
                             "reference_cote": "sol" if "cote" not in p else "absolue",
                             "cote": float(sol(np.array([x]), np.array([y]))[0]) if "cote" not in p else float(p["cote"]),
                             "collision": False, "radar": True, "epouse_terrain": False,
                             **({"anneau": p["anneau"]} if "anneau" in p else {})}))
    return poses


def _livrer(sorties: list, registre: dict, cle, coin, nom: str, modele: str, origine, parties: list[dict],
            **note) -> None:
    sorties.append((*cle, {"id_monde": nom, "modele": modele, "fichier": f"remarquables/{nom}.glb",
                           "position": [origine[0] - coin[0], origine[1] - coin[1]], **POSE},
                    bati.glb(parties, "ETDEL, outils/monde_3d/decor.py")))
    registre[nom] = {"triangles": sum(len(p["triangles"]) for p in parties), **note}


def construire(fiche: dict, maitre: dict, sol, palette: dict, ducs: dict, rayon: float, cote) -> tuple:
    """Décor et mobilier de la zone : [(clé de la tuile…, placement, octets du .glb)] et registre de ce qui est
    construit, pour le contrôle : {id_monde du placement: {triangles, boite ou poses}}. `cote` : côté d'une tuile."""
    sorties, registre = modeles(fiche, palette, cote)
    colles, notes = coller(mobilier(fiche, maitre, sol, ducs, rayon), cote)
    return sorties + colles, registre | notes


def modeles(fiche: dict, palette: dict, cote) -> tuple:
    """Décor de [[habillage.decor]] : ([(clé de la tuile…, placement, octets)], registre), comme construire."""
    tuile, sorties, registre = _tuile(cote), [], {}
    for d in fiche["habillage"].get("decor", []):
        ox, oy = d["origine"]
        matieres = {}
        for p in d["paves"]:
            if p["matiere"] != "acier" and p["matiere"] not in palette:
                raise SystemExit(f"[[habillage.decor]] {d['nom']} : matière « {p['matiere']} » ni acier ni classe du sol")
            matieres.setdefault(p["matiere"], []).append(
                pave(np.subtract(p["axe"], (ox, oy, ox, oy)), p["largeur"], p["dessus"], p["dessous"]))
        parties = [partie(f"decor_{m}", ACIER if m == "acier" else palette[m]["couleur"], morceaux)
                   for m, morceaux in sorted(matieres.items())]
        tout = np.concatenate([p["positions"] for p in parties]) + (ox, oy, 0.0)
        _livrer(sorties, registre, *tuile(ox, oy), f"decor_{d['nom']}", "decor", (ox, oy), parties,
                boite=[*tout.min(0).tolist(), *tout.max(0).tolist()], paves=len(d["paves"]))
    return sorties, registre


def coller(poses: list[tuple], cote) -> tuple:
    """Mobilier (poses de `mobilier`) collé par tuile : ([(clé de la tuile…, placement, octets)], registre)."""
    tuile, sorties, registre, par_tuile = _tuile(cote), [], {}, {}
    for pose in poses:
        cle, coin = tuile(pose[1], pose[2])
        if cle is not None:
            par_tuile.setdefault((cle, coin), []).append(pose)
    for (cle, coin), ici in sorted(par_tuile.items()):
        parties = [partie(f"mobilier_{modele}", banque_portuaire.MODELES[modele]["couleur"],
                          [m for mo, x, y, z, cap in ici if mo == modele
                           for m in exemplaire(modele, x - coin[0], y - coin[1], z, cap)])
                   for modele in sorted({p[0] for p in ici})]
        _livrer(sorties, registre, cle, coin, "mobilier_" + "_".join(map(str, cle)), "mobilier", coin, parties,
                poses=[[m, float(x), float(y), float(z), float(cap)] for m, x, y, z, cap in ici])
    return sorties, registre

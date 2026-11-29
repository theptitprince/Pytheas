# ETDEL © 2026 — base, balisage flottant : bouées et bateaux-feux d'une fenêtre de la base, avec feux, voyants et RACON
"""Balisage flottant d'une fenêtre de la base (docs/30_monde.md, § 7.5.1 ; tâche monde_balisage_base), étape appelée en
dernier par outils/monde_socle/base_terre.py, avant l'écriture du maître : toute fenêtre de la base, présente ou
future, le reçoit sans réglage par fiche. Seul, pour refaire le balisage d'un maître déjà écrit, ou compter sans rien
écrire (toutes les fenêtres de la base de config/monde.toml qui ont un maître) :

    python -m outils.monde_s57.base_balisage --zone <fenêtre> | --toutes [--compter] | --essai

Flottants : BOYLAT, BOYCAR, BOYISD, BOYSAW, BOYSPP, LITFLT, LITVES, avec leurs feux (LIGHTS), voyants (TOPMAR), RACON
(RTPBCN), signaux de brume (FOGSIG) et réflecteurs radar (RADRFL, CONRAD 3 dans la cellule). Les marques fixes (BCN,
LNDMRK, MORFAC) viennent avec la zone fine de chaque port.
- SHOM Balisage maritime (révision du 17/06/2026) : positions et attributs ; esclaves rattachés par les champs lights,
  topmar, rtpbcn et fogsig de la bouée ; OpenSeaMap apparié (navigation.rapprocher) ne donne que l'attribut que le SHOM
  n'a pas, et le réflecteur radar ;
- OpenSeaMap (osm_overpass_manche, données du 20/11/2026 ; à l'est de son bord de 2,6° E, osm_overpass_etendue/
  zeebrugge_overpass.json, données du 07/11/2026) : un flottant n'est pris que si aucune bouée du SHOM n'est à moins de
  RAYON_OSM (décision Q1 du 25/11/2026) ;
- règle (g) (ETDEL, 27/11/2026 ; docs/30_monde.md, § 7.5.2) : un flotteur est gardé dès qu'il est dans l'eau de la
  base ; il n'est écarté que s'il tombe dans la terre (LNDARE_A) de la fenêtre ou d'une fenêtre de la base voisine,
  listé « eaux de port, hors zone fine » ; le doublon d'un maître fin est ôté par unir (donnees_moteur), pas ici.
  Aucune liste de ports, aucun rayon, aucune exception. Essai : --essai, sur le jeu étiqueté base_balisage_essai.csv ;
- source déclarée = source employée (§ 7.5.2, décision du 29/11/2026) : le SHOM n'est lu pour une fenêtre que si sa
  fiche nomme shom_balisage dans [mentions].registre, OpenSeaMap que si elle nomme osm_overpass_manche, chacune à part ;
  une fiche qui n'en nomme aucune ne reçoit aucun flotteur ;
- bateaux-feux : position d'OpenSeaMap, feux, RACON, corne et MMSI de la NGA Pub 114, 2026 August Edition (PUB114) ;
  écarts listés ;
- AIS AtoN : il n'a pas d'objet S-57 ; INFORM de la structure, « … aid to navigation, MMSI <n> » (UOC 4.4.0,
  § 12.14.1) ;
- valeur inconnue (S-57, partie 3, § 2.1 ; App. B.1, § 3.5.1) : un attribut obligatoire en texte que les sources ne
  donnent pas (CATSPM d'une spéciale, COLPAT) est écrit présent et vide ; un attribut obligatoire entier absent
  (BOYSHP, CATLAM, TOPSHP…) écarte l'objet, listé ; un feu sans période que rien ne donne aussi.
Un feu porté par un flottant n'a pas de hauteur (UOC 4.4.0, § 12.8.1 : « HEIGHT - prohibited for floating lights »).
Rythme sans groupe à la source (SHOM « ») : SIGGRP (1) pour Fl, LFl, Q, VQ, UQ, Iso, Oc (UOC 4.4.0, § 12.8.3,
tableau 12.4, p. A.107). La séquence d'un feu en Morse (SIGSEQ) n'est exigée ni par le maître ni par l'exporteur : sa
règle est dans outils/monde_3d/donnees_moteur.py (sequence).
Identifiants : <code>-<classe>-<numéro> dans l'ordre des clés de source triées ; base_terre récrit tout le maître, les
FIDN suivent ceux de la terre et de la côte.
"""

import argparse
import csv
import re
import tomllib
from pathlib import Path

import numpy as np
import pyogrio
import pyogrio.raw
import shapely

from outils.chemins import CONFIG, MAITRES
from outils.monde_3d import banque_choisir, pyramide
from outils.monde_s57 import gabarit
from outils.monde_s57.exporteur import _texte, manquants
from outils.monde_s57.fonds import lire
from outils.monde_s57.navigation import (CARDINALES, COULEURS, DATE_SHOM, FORMES, PERIODE_SCINTILLANT, RYTHMES, SHOM,
                                         TELECHARGEMENTS, VOYANTS, lire_osm, lire_shom, nul, rapprocher, selon_osm)
from outils.monde_socle.telecharger import _OUEST
from pytheas.commun import geo

TABLES = ("BOYLAT_P", "BOYCAR_P", "BOYISD_P", "BOYSAW_P", "BOYSPP_P", "LITFLT_P", "LITVES_P",
          "TOPMAR_P", "LIGHTS_P", "FOGSIG_P", "RTPBCN_P", "RADRFL_P")
FLOTTANTS = ("boylat", "boycar", "boyisd", "boysaw", "boyspp")                  # couches du SHOM
TYPES_OSM = {"buoy_lateral": "BOYLAT", "buoy_cardinal": "BOYCAR", "buoy_isolated_danger": "BOYISD",
             "buoy_safe_water": "BOYSAW", "buoy_special_purpose": "BOYSPP", "light_float": "LITFLT",
             "light_vessel": "LITVES"}   # wiki OSM « Seamarks », catalogue S-57
RAYON_OSM = 2 * 1852.0   # m : ESTIME, 2 M (étude, Q1, décision du 25/11/2026) ; au-delà, l'aide n'est pas au SHOM
ESSAI = Path(__file__).with_name("base_balisage_essai.csv")   # jeu étiqueté du 27/11/2026, selon (g) (« ; », UTF-8)
OSM_MANCHE = TELECHARGEMENTS / "osm_overpass_manche"
ZEEBRUGGE = TELECHARGEMENTS / "osm_overpass_etendue" / "zeebrugge_overpass.json"
EST_MANCHE = _OUEST[-1]   # ° E : bord Est des boîtes de osm_overpass_manche (telecharger.py)
DATE_PUB114 = "20260914"  # NGA Pub 114, 2026 August Edition : copie du 14/09/2026 (msi_nga/source.toml)
# OpenSeaMap → codes S-57, en plus de navigation.py : seules les valeurs rencontrées dans l'emprise (relevé du
# 26/11/2026), libellés du catalogue S-57 (s57expectedinput.csv de GDAL).
LATERALES = {"port": 1, "starboard": 2, "preferred_channel_starboard": 3, "preferred_channel_port": 4}       # CATLAM
SPECIALES = {"odas": "9", "recording": "10", "mooring": "14", "tss": "19", "warning": "27", "yachting": "46"}  # CATSPM
MOTIFS = {"horizontal": "1", "vertical": "2"}                                                                # COLPAT
RYTHMES_PLUS = RYTHMES | {"Mo": 12, "Q+LFl": 25, "VQ+LFl": 26}                                               # LITCHR
BRUMES = {"bell": 7, "whistle": 8, "horn": 10}                                                              # CATFOG
UN_GROUPE = (2, 3, 4, 5, 6, 7, 8)   # LITCHR dont le groupe unique s'écrit (1) (UOC 4.4.0, tableau 12.4)
# Cadence des feux scintillants, éclats par minute [min, max[ : AISM R0110 éd. 5.0, description générale des classes 5
# (Q, p. 10 : de 50 à moins de 80), 6 (VQ, p. 12 : de 80 à moins de 160) et 7 (UQ, p. 13 : de 160 à 300 compris).
CADENCES = {4: (50.0, 80.0), 5: (80.0, 160.0), 6: (160.0, 300.000001)}   # LITCHR S-57 : 4 Q, 5 VQ, 6 UQ
AIS = "Automatic Identification System (AIS) aid to navigation, MMSI {}"   # UOC 4.4.0, § 12.14.1 ; forme fixe
# Bateaux-feux, par nœud OSM : NGA Pub 114, 2026 August Edition, lue le 26/11/2026 (texte de la copie du disque).
# Classe : la publication prime sur la source de position (§ 7.10) ; un flottant que la Pub 114 dit « LIGHTSHIP »
# (designation) est un LITVES (catalogue S-57 : light vessel), quel que soit le seamark:type d'OSM (Sandettie et Varne
# y sont light_float) ; l'écart est listé.
# Coque : « Red hull, light tower amidships » (COLOUR 3). Le feu de mouillage F.W. de Greenwich (« F.W. riding light »)
# est repris, sans portée. RACON : « (3 & 10 cm) ». Corne : « Horn: 1bl. ev. 30s (bl. 3s, si. 27s) ».
PUB114 = {
    1445191917: {"numero": "1128 (A 0839)", "designation": "LIGHTSHIP", "nom": "Greenwich Lightvessel", "lat": 50 + 24.5 / 60, "lon": -0.1 / 60,
                 "mmsi": "992351032", "feux": [dict(LITCHR=2, SIGGRP="(1)", SIGPER=5.0, SIGSEQ="00.5+(04.5)",
                                                    COLOUR="1", VALNMR=15.0),
                                               dict(LITCHR=1, COLOUR="1")],
                 "racon": dict(CATRTB=2, SIGGRP="(M)", RADWAL="0.03-X,0.10-S"),
                 "brume": dict(CATFOG=10, SIGGRP="(1)", SIGPER=30.0, SIGSEQ="03.0+(27.0)")},
    1431611548: {"numero": "8932 (A 0994)", "designation": "LIGHTSHIP", "nom": "Sandettie", "lat": 51 + 9.4 / 60, "lon": 1 + 47.1 / 60,
                 "mmsi": "992357029", "feux": [dict(LITCHR=2, SIGGRP="(1)", SIGPER=5.0, SIGSEQ="00.5+(04.5)",
                                                    COLOUR="1", VALNMR=15.0)],
                 "racon": dict(CATRTB=2, SIGGRP="(T)", RADWAL="0.03-X,0.10-S"),
                 "brume": dict(CATFOG=10, SIGGRP="(1)", SIGPER=30.0, SIGSEQ="03.0+(27.0)")},
    # Varne : tuile 9/257/171, hors de l'emprise au 26/11/2026 ; corne « bl. 2s, si. 28s » ; portée non donnée.
    1543890465: {"numero": "1224 (A 0897.5)", "designation": "LIGHTSHIP", "nom": "Varne", "lat": 51 + 1.2 / 60, "lon": 1 + 24.0 / 60,
                 "mmsi": "992351038", "feux": [dict(LITCHR=2, SIGGRP="(1)", SIGPER=5.0, SIGSEQ="00.5+(04.5)",
                                                    COLOUR="3")],
                 "racon": dict(CATRTB=2, SIGGRP="(T)", RADWAL="0.03-X,0.10-S"),
                 "brume": dict(CATFOG=10, SIGGRP="(1)", SIGPER=30.0, SIGSEQ="02.0+(28.0)")},
}
CONVERSIONS = {"int32": lambda v: int(float(v)), "float64": float, "bool": bool, "object": str}


def accorder(v: dict) -> tuple[dict, str | None]:
    """Période et séquence d'un feu accordées (décision du 26/11/2026, tâche monde_balisage_base) : quand la somme de
    SIGSEQ ne fait pas SIGPER, la donnée est douteuse et le caractère (LITCHR) prime. Feu scintillant continu (groupe
    (1)) : si seule la somme de SIGSEQ donne une cadence dans la plage du caractère (CADENCES), SIGPER prend cette
    somme ; sinon SIGSEQ n'est pas reprise. Aucun feu n'est écarté. Rend (feu, écart à lister ou None)."""
    if nul(v.get("SIGSEQ")) or nul(v.get("SIGPER")):
        return v, None
    somme = round(sum(float(d) for d in re.findall(r"\d+(?:\.\d+)?", v["SIGSEQ"])), 6)
    if abs(somme - float(v["SIGPER"])) < 1e-6:
        return v, None
    ecart = f"SIGSEQ {v['SIGSEQ']} ({somme:g} s) ≠ SIGPER {float(v['SIGPER']):g} s"
    plage = CADENCES.get(v.get("LITCHR")) if v.get("SIGGRP") == "(1)" else None
    if (plage and somme > 0 and float(v["SIGPER"]) > 0 and plage[0] <= 60 / somme < plage[1]
            and not plage[0] <= 60 / float(v["SIGPER"]) < plage[1]):
        return {**v, "SIGPER": somme}, f"{ecart} ; retenu : SIGPER {somme:g} s, somme de SIGSEQ ({60 / somme:g} éclats/min)"
    return {k: x for k, x in v.items() if k != "SIGSEQ"}, f"{ecart} ; retenu : SIGPER, SIGSEQ non reprise"


# Essai de la règle sur le cas qui l'a fait naître (SHOM FR000003192900003 : VQ, SIGPER 1 s, SIGSEQ 0.30+(0.30)) :
# SIGSEQ seule tient la cadence d'un VQ, 100 éclats/min ; SIGPER vaut sa somme, la séquence est gardée.
assert accorder({"LITCHR": 5, "SIGGRP": "(1)", "SIGPER": 1.0, "SIGSEQ": "0.30+(0.30)"})[0] == {
    "LITCHR": 5, "SIGGRP": "(1)", "SIGPER": 0.6, "SIGSEQ": "0.30+(0.30)"}


def bases() -> list[str]:
    return sorted({b for z in pyramide.lire_monde()["zones"] for b in z["base"]})


def flottants_osm(large) -> list[dict]:
    """Flottants d'OpenSeaMap dans `large`, un par nœud, chacun avec la date de son extrait ; l'extrait de Zeebrugge
    seulement à l'est du bord des boîtes de osm_overpass_manche."""
    vus = {}
    for chemin in [*sorted(OSM_MANCHE.glob("seamark_*.json")), ZEEBRUGGE]:
        marques, _, date = lire_osm(chemin, large)
        for e in marques:
            if e["seamark:type"] not in TYPES_OSM or e["id"] in vus:
                continue
            if chemin == ZEEBRUGGE and geo.monde_vers_geo(*e["xy"])[1] < EST_MANCHE:
                continue
            vus[e["id"]] = e | {"date": date}
    return [vus[i] for i in sorted(vus)]


def terre_de_base(zone: str, emprise, terres: list):
    """Terre (LNDARE_A) de la fenêtre et des fenêtres de la base voisines, sur l'emprise de la fenêtre."""
    morceaux = [g for g in terres if g.intersects(emprise)]
    for voisine in bases():
        chemin = MAITRES / voisine / "maitre.gpkg"
        if voisine != zone and chemin.exists():
            _, _, wkb, _ = pyogrio.raw.read(chemin, layer="LNDARE_A", bbox=emprise.bounds)
            morceaux += [g for g in shapely.from_wkb(wkb) if g.intersects(emprise)] if wkb is not None else []
    return shapely.union_all(morceaux)


def dessiner(zone: str, fiche: dict, emprise, terres: list, fidn: int) -> tuple[dict, dict]:
    """Objets du balisage flottant par table (TABLES, et « ids » à partir du FIDN `fidn` + 1), et le rapport
    {"retenus": {classe: n}, "ecartes": [ligne], "remarques": [ligne]}."""
    code = fiche["zone"]["code"]
    large = emprise.buffer(RAYON_OSM + 1000.0)
    # Source déclarée = source employée : chaque source n'est lue que si [mentions].registre de la fiche la nomme.
    registre = set(fiche.get("mentions", {}).get("registre", []))
    shom = {c: m if "shom_balisage" in registre else [] for c, m in lire_shom(SHOM, large).items()}
    osm = flottants_osm(large) if "osm_overpass_manche" in registre else []
    du_shom = [(c.upper(), m) for c in FLOTTANTS for m in shom[c]]
    paires, _, _ = rapprocher({c: shom[c] for c in FLOTTANTS} | {"lndmrk": [], "morfac": [], "lights": shom["lights"],
                                                                "topmar": shom["topmar"]},
                              {"wrecks": [], "obstrn": []}, osm)
    apparies = {e["id"] for e in paires.values()}
    esclaves = {c: {m["inspireid"]: m for m in shom[c]} for c in ("topmar", "lights", "fogsig", "rtpbcn", "aisatn")}
    terre = terre_de_base(zone, emprise, terres)
    ecartes, remarques, aides, sorts = [], [], [], []

    def en_eau(nom: str, xy) -> bool:
        """Règle (g) : gardé dès qu'il est dans l'eau de la base ; écarté s'il tombe dans sa terre."""
        garde = not terre.contains(shapely.Point(xy))
        sorts.append((xy, "gardé" if garde else "écarté"))
        if not garde:
            ecartes.append(f"{nom} : eaux de port, hors zone fine (LNDARE de la base)")
        return garde

    def valeurs(couche: str, m: dict) -> dict:
        champs = gabarit.SCHEMA[couche][1]
        return {c.upper(): v for c, v in m.items() if c.upper() in champs and not nul(v)}

    def feu(v: dict, nom: str) -> dict | None:
        """Feu flottant : sans hauteur ; groupe (1) et période des scintillants quand la source ne les donne pas ;
        None (feu écarté, listé) s'il lui manque un attribut obligatoire."""
        v = {k: x for k, x in v.items() if k != "HEIGHT"}
        if v.get("LITCHR") in UN_GROUPE and nul(v.get("SIGGRP")):
            v["SIGGRP"] = "(1)"
        if (periode := PERIODE_SCINTILLANT.get(v.get("LITCHR"))) and nul(v.get("SIGPER")) and v["SIGGRP"] == "(1)":
            v["SIGPER"] = periode
        for limite in ("SECTR1", "SECTR2"):
            if v.get(limite) == 360:
                v[limite] = 0.0
        v, ecart = accorder(v)
        if ecart:
            remarques.append(f"{nom} : {ecart}")
        return v if obligatoires("LIGHTS", v, nom) else None

    def obligatoires(classe: str, v: dict, nom: str) -> bool:
        types = gabarit.SCHEMA[f"{classe}_P"][1]   # écrit comme dans la cellule : LITCHR 1.0 du SHOM y est « 1 »
        absents = manquants(classe, {k: "" if x == "" else _texte(x, types[k]) for k, x in v.items()})
        if absents:
            ecartes.append(f"{nom} : {classe} sans {', '.join(absents)} (attribut obligatoire, App. B.1, § 3.5.2)")
        return not absents

    # --- SHOM : bouées de la fenêtre dans l'eau de la base, et leurs esclaves.
    for classe, m in du_shom:
        nom = f"{m['objnam'] or '(sans nom)'} SHOM {m['inspireid']} {classe}"
        if not emprise.contains(shapely.Point(m["xy"])) or not en_eau(nom, m["xy"]):
            continue
        v, source, e = valeurs(f"{classe}_P", m), f"SHOM Balisage maritime {m['inspireid']}", paires.get(m["inspireid"])
        for (identifiant, champ), valeur in (e or {}).get("pris", {}).items():
            if identifiant == m["inspireid"]:
                v[champ.upper()] = valeur
                source += f" ; {champ.upper()} OSM node/{e['id']}"
        if classe == "BOYSPP" and "CATSPM" not in v:   # décision Q6 : catégorie d'OSM si appariée, sinon inconnue
            categorie = SPECIALES.get((e or {}).get("seamark:buoy_special_purpose:category"))
            v["CATSPM"] = categorie or ""
            if categorie:
                source += f" ; CATSPM OSM node/{e['id']}"
            else:
                remarques.append(f"{nom} : CATSPM inconnue (ni SHOM ni OSM apparié)")
        for identifiant in filter(None, (m.get("aisatn") or "").split(",")):
            v["INFORM"] = "; ".join(filter(None, (v.get("INFORM"), AIS.format(esclaves["aisatn"][identifiant]["mmsico"]))))
        if not obligatoires(classe, v, nom):
            continue
        suite = []
        for champ, table in (("topmar", "TOPMAR_P"), ("lights", "LIGHTS_P"), ("rtpbcn", "RTPBCN_P"),
                             ("fogsig", "FOGSIG_P")):
            for identifiant in filter(None, (m.get(champ) or "").split(",")):
                w = valeurs(table, esclaves[champ][identifiant])
                if table == "LIGHTS_P":
                    w = feu(w, f"{nom}, feu {identifiant}")
                elif not obligatoires(table[:6], w, f"{nom}, {table[:6]} {identifiant}"):
                    w = None
                if w is not None:
                    suite.append((table, f"SHOM Balisage maritime {identifiant}", DATE_SHOM, w))
        if e and e.get("seamark:radar_reflector") == "yes":
            suite.append(("RADRFL_P", f"OSM node/{e['id']}", e["date"], {}))
        aides.append((f"{classe}_P", m["xy"], source, DATE_SHOM, v, suite))

    # --- OpenSeaMap : flottants sans pendant au SHOM, à plus de RAYON_OSM de toute bouée du SHOM.
    reperes = shapely.STRtree([shapely.Point(m["xy"]) for _, m in du_shom])
    for e in osm:
        classe, nom = TYPES_OSM[e["seamark:type"]], f"{e.get('seamark:name') or '(sans nom)'} OSM node/{e['id']}"
        p = shapely.Point(e["xy"])
        if e["id"] in apparies or not emprise.contains(p):
            continue
        if PUB114.get(e["id"], {}).get("designation") == "LIGHTSHIP" and classe != "LITVES":
            remarques.append(f"{nom} : seamark:type {e['seamark:type']} ({classe}), Pub 114 « LIGHTSHIP » ; retenu : LITVES")
            classe = "LITVES"
        if len(reperes.query(p, predicate="dwithin", distance=RAYON_OSM)):
            ecartes.append(f"{nom} : bouée du SHOM à moins de {RAYON_OSM / 1852:.0f} M")
            continue
        if not en_eau(nom, e["xy"]):
            continue
        marque, voyant, lumiere = selon_osm(e)
        prefixe = f"seamark:{e['seamark:type']}:"
        v = {"OBJNAM": marque["objnam"], "COLOUR": marque["colour"], "BOYSHP": marque["boyshp"],
             "CATCAM": marque["catcam"], "CATLAM": LATERALES.get(e.get(prefixe + "category"))}
        if classe == "BOYSPP":
            v["CATSPM"] = SPECIALES.get(e.get(prefixe + "category"), "")
        if (motif := e.get(prefixe + "colour_pattern")) or "," in (v["COLOUR"] or ""):
            v["COLPAT"] = MOTIFS.get(motif, "")
        if e.get("seamark:radio_station:category") == "ais" and e.get("seamark:radio_station:mmsi"):
            v["INFORM"] = AIS.format(e["seamark:radio_station:mmsi"])
        v = {k: x for k, x in valeurs(f"{classe}_P", v).items()} | {k: "" for k, x in v.items() if x == ""}
        source = f"OSM node/{e['id']}"
        suite = []
        if voyant["topshp"] or voyant["colour"]:
            w = {"TOPSHP": voyant["topshp"], "COLOUR": voyant["colour"]}
            w = {k: x for k, x in w.items() if x is not None}
            if obligatoires("TOPMAR", w, f"{nom}, voyant"):
                suite.append(("TOPMAR_P", source, e["date"], w))
        if any(k.startswith("seamark:light:1:") for k in e):
            remarques.append(f"{nom} : feux multiples (seamark:light:1:…) non lus ; aucun feu créé")
        elif e.get("seamark:light:character"):
            caractere, groupe = e["seamark:light:character"], e.get("seamark:light:group")
            w = {"LITCHR": RYTHMES_PLUS.get(caractere), "COLOUR": lumiere["colour"], "SIGPER": lumiere["sigper"],
                 "VALNMR": lumiere["valnmr"], "SIGGRP": f"({groupe})(1)" if caractere.endswith("+LFl") and groupe
                 else f"({groupe})" if groupe else None}
            w = feu({k: x for k, x in w.items() if not nul(x)}, f"{nom}, feu {caractere}")
            if w is not None:
                suite.append(("LIGHTS_P", source, e["date"], w))
        if e.get("seamark:radar_transponder:category") == "racon":
            groupe = e.get("seamark:radar_transponder:group")
            suite.append(("RTPBCN_P", source, e["date"], {"CATRTB": 2} | ({"SIGGRP": f"({groupe})"} if groupe else {})))
        if (brume := BRUMES.get(e.get("seamark:fog_signal:category"))):
            w = {"CATFOG": brume, "SIGPER": e.get("seamark:fog_signal:period"),
                 "SIGGRP": e.get("seamark:fog_signal:group") and f"({e['seamark:fog_signal:group']})"}
            suite.append(("FOGSIG_P", source, e["date"], {k: x for k, x in w.items() if not nul(x)}))
        if e.get("seamark:radar_reflector") == "yes":
            suite.append(("RADRFL_P", source, e["date"], {}))
        if (pub := PUB114.get(e["id"])) is not None:   # bateau-feu : la Pub 114 prime, écarts listés
            ecart = np.hypot(*np.subtract(geo.geo_vers_monde(pub["lat"], pub["lon"]), e["xy"]))
            remarques.append(f"{nom} : Pub 114 n° {pub['numero']} ; position OSM gardée, à {ecart:.0f} m de celle de la "
                             f"Pub 114 (arrondie à 0,1')")
            portee = lumiere["valnmr"]
            if portee and float(portee) != pub["feux"][0].get("VALNMR", float(portee)):
                remarques.append(f"{nom} : portée OSM {portee} M, Pub 114 {pub['feux'][0]['VALNMR']:g} M ; retenue : Pub 114")
            if (mmsi := e.get("seamark:radio_station:mmsi")) and mmsi != pub["mmsi"]:
                remarques.append(f"{nom} : MMSI OSM {mmsi}, Pub 114 {pub['mmsi']} ; retenu : Pub 114")
            if lumiere["height"]:
                remarques.append(f"{nom} : hauteur du feu OSM {lumiere['height']} m non écrite (feu flottant)")
            v |= {"COLOUR": "3", "INFORM": AIS.format(pub["mmsi"])}
            source_pub = f"{source} ; NGA Pub 114 (2026) n° {pub['numero']}"
            suite = [s for s in suite if s[0] in ("TOPMAR_P", "RADRFL_P")]
            suite += [("LIGHTS_P", source_pub, DATE_PUB114, f) for f in pub["feux"]]
            suite += [("RTPBCN_P", source_pub, DATE_PUB114, pub["racon"]), ("FOGSIG_P", source_pub, DATE_PUB114, pub["brume"])]
            source = f"{source} ; COLOUR, INFORM NGA Pub 114 (2026) n° {pub['numero']}"
        if obligatoires(classe, v, nom):
            aides.append((f"{classe}_P", e["xy"], source, e["date"], v, suite))

    # --- Objets, dans l'ordre de leurs clés de source ; un esclave suit sa structure.
    objets = {table: [] for table in TABLES} | {"ids": []}
    numeros = {}

    def objet(couche: str, xy, source: str, date: str, attributs: dict, support: str | None = None) -> str:
        champs = gabarit.SCHEMA[couche][1]
        attributs = {c: "" if x == "" else CONVERSIONS[champs[c]](x) for c, x in attributs.items()}
        if couche[:6] in {entree["s57"]["classe"] for entree in banque_choisir.catalogue().values() if "s57" in entree}:
            try:
                attributs["x3d_modele"] = banque_choisir.choisir(couche[:6], attributs)
            except LookupError:
                pass   # le plus proche : outils/monde_3d/donnees_moteur.py, qui le liste
        numeros[couche] = numeros.get(couche, 0) + 1
        id_monde = f"{code}-{couche[:6]}-{numeros[couche]:04d}"
        objets[couche].append({"geometry": shapely.Point(xy), "id_monde": id_monde, "SORIND": source, "SORDAT": date,
                               "ecart": False, "id_support": support, **attributs})
        objets["ids"].append({"id_monde": id_monde, "fidn": fidn + len(objets["ids"]) + 1})
        return id_monde

    for couche, xy, source, date, v, suite in sorted(aides, key=lambda a: (a[0], a[2])):
        porteur = objet(couche, xy, source, date, v)
        for table, s, d, w in suite:
            objet(table, xy, s, d, w, porteur)
    retenus = {t[:6]: len(objets[t]) for t in TABLES if objets[t]}
    return objets, {"retenus": retenus, "ecartes": ecartes, "remarques": remarques, "sorts": sorts}


def rendre(rapport: dict, titre: str) -> None:
    print(f"  {titre} : " + (", ".join(f"{c} {n}" for c, n in rapport["retenus"].items()) or "aucun"))
    for cle, libelle in (("ecartes", "écartés"), ("remarques", "remarques")):
        if rapport[cle]:
            print(f"    {libelle} : {len(rapport[cle])}" + "".join(f"\n      {ligne}" for ligne in rapport[cle]))


def ajouter(zone: str, fiche: dict, emprise, objets: dict) -> dict:
    """Pour base_terre, avant l'écriture : les objets de la fenêtre (terre, côte, ids), plus le balisage flottant."""
    balisage, rapport = dessiner(zone, fiche, emprise, [o["geometry"] for o in objets["LNDARE_A"]],
                                 max((o["fidn"] for o in objets["ids"]), default=0))
    rendre(rapport, "balisage flottant")
    return objets | {t: v for t, v in balisage.items() if t != "ids"} | {"ids": objets["ids"] + balisage["ids"]}


def essai(sorts: dict[str, list]) -> None:
    """Classement de dessiner() noté contre le jeu étiqueté ESSAI : chaque bouée du jeu prend le sort du candidat de
    sa fenêtre le plus proche (à moins de 5 m, sinon introuvable). « garder » et « trancher » doivent être gardés,
    « ecarter » écarté (règle (g) : seules les bouées dans la terre de la base le sont)."""
    lignes = list(csv.DictReader(ESSAI.open(encoding="utf-8-sig"), delimiter=";"))
    notes = {}
    for ligne in lignes:
        x, y = geo.geo_vers_monde(float(ligne["lat_N"]), float(ligne["lon_E"]))
        candidats = sorted((np.hypot(cx - x, cy - y), sort) for (cx, cy), sort in sorts[ligne["fenetre"]])
        sort = candidats[0][1] if candidats and candidats[0][0] < 5.0 else "introuvable"
        attendu = "écarté" if ligne["attendu"] == "ecarter" else "gardé"
        note = "introuvable" if sort == "introuvable" else f"bien {sort}e" if sort == attendu else f"{sort}e à tort"
        notes.setdefault(note, []).append(f"{ligne['identifiant']} {ligne['nom'] or '(sans nom)'} ({ligne['fenetre']}, "
                                          f"{ligne['attendu']})")
    print(f"Essai sur {ESSAI.name} ({len(lignes)} bouées), règle (g) :")
    for note in sorted(notes):
        detail = "" if note.startswith("bien") else "".join(f"\n    {n}" for n in notes[note])
        print(f"  {note} : {len(notes[note])}{detail}")
    assert set(notes) <= {"bien gardée", "bien écartée"}, "essai : classement différent du jeu étiqueté"


def essai_sans_mentions(zone: str, fiche: dict, terres: list) -> None:
    """Fiche factice : celle de `zone` sans [mentions].registre ; elle ne doit recevoir aucun flotteur."""
    factice = fiche | {"mentions": {"registre": [], "autres": []}}
    objets, _ = dessiner(zone, factice, shapely.Polygon(fiche["emprise"]["contour"]), terres, 0)
    assert not any(objets[t] for t in TABLES), "essai : flotteurs posés sans source déclarée"
    print(f"Essai sans mentions sur la fiche factice de {zone} : aucun flotteur")


def main() -> None:
    arguments = argparse.ArgumentParser(description="Balisage flottant d'une fenêtre de la base")
    choix = arguments.add_mutually_exclusive_group(required=True)
    choix.add_argument("--zone", help="fiche config/zones/<zone>.toml d'une fenêtre de la base")
    choix.add_argument("--toutes", action="store_true", help="toutes les fenêtres de la base qui ont un maître")
    choix.add_argument("--essai", action="store_true", help="classement noté contre le jeu étiqueté (rien n'est écrit)")
    arguments.add_argument("--compter", action="store_true", help="comptes seulement, rien n'est écrit")
    a = arguments.parse_args()
    if a.essai:
        a.compter = True
        zones = sorted({ligne["fenetre"] for ligne in csv.DictReader(ESSAI.open(encoding="utf-8-sig"), delimiter=";")})
    else:
        zones = [a.zone] if a.zone else [z for z in bases() if (MAITRES / z / "maitre.gpkg").exists()]
    sorts = {}
    total = {}
    for zone in zones:
        fiche = tomllib.loads((CONFIG / "zones" / f"{zone}.toml").read_text(encoding="utf-8"))
        chemin = MAITRES / zone / "maitre.gpkg"
        presentes = set(pyogrio.list_layers(chemin)[:, 0])
        # Le maître tel qu'écrit, sans son balisage : nuls rendus à None (un réel nul revient en nan).
        tables = {t: [{k: None if isinstance(x, float) and x != x else x for k, x in o.items()} for o in lire(chemin, t)]
                  for t in gabarit.SCHEMA if t in presentes and t not in TABLES and t != "ids"}
        _, _, _, (identifiants, fidn) = pyogrio.raw.read(chemin, layer="ids")
        tables["ids"] = [{"id_monde": i, "fidn": int(f)} for i, f in zip(identifiants, fidn)
                         if i.split("-")[1] not in {t[:6] for t in TABLES}]
        print(f"{zone} ({fiche['zone']['code']})")
        if a.compter:
            _, rapport = dessiner(zone, fiche, shapely.Polygon(fiche["emprise"]["contour"]),
                                  [o["geometry"] for o in tables["LNDARE_A"]], 0)
            sorts[zone] = rapport["sorts"]
            if a.essai and zone == zones[0]:
                essai_sans_mentions(zone, fiche, [o["geometry"] for o in tables["LNDARE_A"]])
            if not a.essai:
                rendre(rapport, "balisage flottant (compté, rien n'est écrit)")
        else:
            date = fiche["sources"]["date_osm"]
            pyogrio.set_gdal_config_options({"OGR_CURRENT_DATE": f"{date[:4]}-{date[4:6]}-{date[6:]}T00:00:00.000Z"})
            objets = ajouter(zone, fiche, shapely.Polygon(fiche["emprise"]["contour"]), tables)
            gabarit.creer(chemin, objets)
            print(f"  maître récrit : {chemin}")
            rapport = {"retenus": {t[:6]: len(objets[t]) for t in TABLES if objets[t]}}
        for c, n in rapport["retenus"].items():
            total[c] = total.get(c, 0) + n
    if a.essai:
        essai(sorts)
    elif len(zones) > 1:
        print("Total : " + ", ".join(f"{c} {n}" for c, n in sorted(total.items())))


if __name__ == "__main__":
    main()

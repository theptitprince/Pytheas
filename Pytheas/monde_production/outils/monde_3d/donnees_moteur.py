# ETDEL © 2026 — données du monde hors tuiles, tirées des maîtres : balisage.json et sa banque, obstacles.json, monde.json
"""Données que le moteur et Godot lisent hors des tuiles (docs/30_monde.md, § 7.8.5, § 7.6.5, § 7.12.1) :

    python -m outils.monde_3d.donnees_moteur --monde [--controle]

Lit les maîtres de config/monde.toml (maitre.gpkg, mnt_maitre.tif) et leurs fiches config/zones/<zone>.toml, écrit à la
racine de build/monde/ l'union des maîtres, sans doublon (`unir`), puis refait le manifeste et la version du monde dans
monde.json (generer.sceller ; grilles et monde d'abord) ; deux exécutions donnent les mêmes octets.
Partout : x, y en mètres Lambert Manche, lat, lon en degrés WGS84, cotes en mètres au-dessus du niveau moyen.

balisage.json : {"format": 1, "objets": {id_monde: entrée}}, une entrée par bouée (BOY…), balise (BCN…), voyant
(TOPMAR) et feu (LIGHTS) du maître :
    classe, x, y, lat, lon
    flottant      vrai si l'objet ou son porteur est une bouée, un feu flottant (LITFLT) ou un bateau-feu (LITVES) : il
                  suit le niveau d'eau local (§ 7.6.6)
    cote          pied du modèle d'une balise ; null pour le reste. Le pied s'enfonce dans le support (son dessus :
                  x3d_hauteur, tête d'un duc-d'Albe, sinon MNT maître) jusqu'à ce que le sommet du modèle soit à sa
                  cote : sous le foyer du feu que porte la balise, pour que le nœud « feu » du modèle soit à
                  cote_foyer ; sans feu coté, à `hauteur` du support, ou à défaut à la hauteur « visible » du modèle.
                  Hors de la grille du MNT (aide que la fiche admet hors du patch, § 7.6.5) : pas de fond lu, pied
                  déduit de même du foyer, sans le contrôle « en l'air » ; l'outil liste ces aides
    support       id_support du maître : bouée, balise, amer ou ouvrage porteur, qui peut être hors de ce fichier
    cible_radar   vrai pour une bouée, une balise, un feu flottant ou un bateau-feu, cible ponctuelle du radar
    hauteur       sommet au-dessus du support (balise) ou de l'eau (bouée), si le maître la donne : VERLEN, sinon
                  HEIGHT ramené au dessus du support ; null sinon
    attributs     champs non nuls du maître, tels quels : codes S-57, listes en texte (« 6,2,6 »), x3d_…
    modele        bouée, balise ou voyant : identifiant du modèle de la banque qui le représente, choisi par ses
                  attributs S-57 (banque_choisir) ; une marque que la banque ne sait pas représenter prend le modèle
                  le plus proche de sa classe, et l'outil le dit ; null faute de modèle de sa classe, et pour un feu,
                  lumière posée au nœud « feu » de son support
    feu           pour un feu seulement :
        couleur          codes COLOUR, en liste
        caractere        code LITCHR
        categories       codes CATLIT, en liste : 1 directionnel, 4 d'alignement, 12 antérieur, 13 postérieur…
        exhibition       code EXCLIT : 2 feu de jour, 4 feu de nuit… ; null : allumé de nuit, sans autre précision
        groupe, periode, portee    SIGGRP, SIGPER (s), VALNMR (milles)
        cote_foyer       HEIGHT + PM du coefficient 95 ; null sur une bouée ou sans HEIGHT
        secteur_vrai     [SECTR1, SECTR2], relèvements vrais du feu pris du large (degrés), ou null
        secteur_grille   les mêmes en relèvements grille : vrai − convergence locale
        sequence         un caractère par pas de 0,1 s sur une période : « 1 » allumé, « 0 » éteint ; feu fixe : « 1 »

banque/catalogue.json : {"format": 1, "modeles": {identifiant: entrée}}, les entrées de banque/catalogue.json (§ 7.9.4)
des modèles employés par balisage.json, telles quelles ; banque/<chemin de l'entrée> : leurs .glb, copiés tels quels.
Le dossier banque/ livré est refait à chaque exécution.

obstacles.json : {"format": 1, "objets": {id_monde: entrée}}, une entrée par épave (WRECKS), roche (UWTROC) et
obstruction (OBSTRN) : classe, x, y, lat, lon, rayon (m), cote (ZH − VALSOU ; null sans VALSOU), decouvrant, attributs.
"""

import argparse
import contextlib
import json
import math
import re
import shutil
import tomllib
from pathlib import Path

import numpy as np
import pyogrio.raw
import rasterio
import shapely
from pytheas.commun import geo

from outils.chemins import BANQUE, BUILD, CONFIG, MAITRES, RACINE
from outils.monde_3d import banque_choisir, bati, generer
from outils.monde_3d.generer import ECART_MAX, balise, flottante, tetes_ducs
from outils.monde_s57 import gabarit

FORMAT = 1   # format des fichiers livrés (§ 7.12.1) : le numéro qu'écrit le générateur de tuiles dans les siens
OBSTACLES = ("WRECKS", "UWTROC", "OBSTRN")   # § 7.6.5
HORS_ATTRIBUTS = ("id_monde", "id_support", "ecart", "ecart_motif", "classe", "x", "y")
PAS = 0.1    # s : pas de la séquence d'un feu (§ 7.8.5)

# Rythme → séquence, quand le maître ne donne pas SIGSEQ. Codes LITCHR : catalogue OHI S-57 éd. 3.1 (table
# s57expectedinput.csv livrée avec GDAL). Durées en pas de 0,1 s, d'après AISM, recommandation R0110 éd. 5.0
# (juin 2021), table 2 : elle borne chaque classe et en donne un exemple, retenu ici. ESTIME pour un feu réel : ses
# durées sont dans le livre des feux, et se portent alors dans SIGSEQ.
# Éclat d'un feu à éclats (Fl, classe 4.1 : l = 1 s), éclat long (LFl, 4.2 : l = 2 s), occultation (Oc, 2.1 : d = 1 s).
ECLAT = {2: 10, 3: 20, 8: 10}
# Feux scintillants : (éclat, éclipse, éclat long). Q (classe 5) : 60 éclats par minute, l = d = 0,5 s. VQ (classe 6) :
# 120 par minute, l = d = 0,25 s dans la recommandation ; ESTIME 0,2 s et 0,3 s, le pas de 0,1 s ne portant pas 0,25 s
# (cadence et d ≥ l gardés). Q+LFl et VQ+LFl (5.2, 6.2) : éclat long l' = 2 s, après la même éclipse que les autres
# (table 3, cardinale Sud).
RAPIDE = {4: (5, 5, 0), 5: (2, 3, 0), 25: (5, 5, 20), 26: (2, 3, 20)}
# Feu Mo(lettre), LITCHR 12 (R0110, classe 8), pour toute période : point 0,5 s, intervalle 0,5 s, trait 1,5 s, lus dans
# R0110 éd. 5.0, p. 14 (point « about 0.5 s », trait « not less than three times » le point, d ≥ l ; exemple de Mo(A) :
# l = 0,5 s, d = 0,5 s, l' = 1,5 s) ; éclipse finale : le reste de la période. ESTIME : le trait pris au minimum, 3 l.
POINT, TRAIT, INTERVALLE = 5, 15, 5
# Lettres du code Morse international : UIT-R M.1677-1 (10/2009), annexe 1, § 1.1.1 (trait égal à trois points et
# intervalle dans une lettre égal à un point, § 2.1 et 2.2, comme ci-dessus).
MORSE = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", ".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. "
                                                "... - ..- ...- .-- -..- -.-- --..".split()))
ESSAI_MORSE = ({"id_monde": "essai", "LITCHR": 12, "SIGGRP": "(A)", "SIGPER": 12.0},
               "1" * 5 + "0" * 5 + "1" * 15 + "0" * 95)   # Mo(A) 12 s : 0,5 / 0,5 / 1,5 / 9,5 s
# WATLEV d'un obstacle qui émerge à un moment de la marée : 1 en partie immergé à pleine mer, 2 toujours à sec,
# 4 couvre et découvre, 5 à fleur d'eau (même table du catalogue).
EMERGE = (1, 2, 4, 5)


def texte(contenu: dict) -> bytes:
    return json.dumps(contenu, ensure_ascii=False, indent=1).encode("utf-8")


def modele(o: dict) -> tuple[str | None, bool]:
    """Modèle de la banque d'un objet du maître, et vrai si c'est le sien : à défaut, le plus proche de sa classe.
    Aucun pour une marque qui nomme un remarquable (`x3d_modele`, tour d'un feu de musoir) : generer.py pose ce
    modèle, la banque de balisage ne construit rien ; ses feux restent, à la cote de leur foyer."""
    if banque_choisir.catalogue().get(o.get("x3d_modele"), {}).get("categorie") == "remarquables":
        return None, True
    try:
        return banque_choisir.choisir(o["classe"], o), True
    except LookupError:
        return banque_choisir.proche(o["classe"], o), False


def groupes(o: dict) -> list[int]:
    """Nombres de SIGGRP : « (2) » → [2], « (2+1) » → [2, 1], « (6)(1) » → [6, 1] ; sans SIGGRP, [1]."""
    return [int(n) for n in re.findall(r"\d+", o.get("SIGGRP", ""))] or [1]


def lire_maitre(chemin: Path) -> dict[str, dict]:
    """{id_monde: objet} : champs non nuls du maître aux types du gabarit, `classe`, et `x`, `y` pour un point."""
    objets = {}
    for couche in generer.couches(chemin):   # un maître gelé n'a pas les dernières couches du gabarit : rien à lire
        types = gabarit.SCHEMA[couche][1]
        meta, _, wkb, colonnes = pyogrio.raw.read(chemin, layer=couche)
        for forme, *valeurs in zip(shapely.from_wkb(wkb), *colonnes):
            # une colonne entière qui contient des nuls revient en flottant, ses nuls en NaN
            o = {champ: int(v) if types[champ] == "int32" else v.item() if isinstance(v, np.generic) else v
                 for champ, v in zip(meta["fields"], valeurs) if v is not None and v == v}
            if couche.endswith("_P"):
                o |= {"x": forme.x, "y": forme.y}
            objets[o["id_monde"]] = o | {"classe": couche[:6]}
    return objets


def sequence(o: dict) -> str:
    """Séquence d'un feu sur une période, au pas de 0,1 s : « 1 » allumé, « 0 » éteint (§ 7.8.5)."""
    caractere, n = o.get("LITCHR"), round(o.get("SIGPER", 0.0) / PAS)
    if "SIGSEQ" in o:
        # S-57, attribut SIGSEQ : durées en secondes, lumière nue et éclipse entre parenthèses, « 00.8+(02.2) »
        seq = "".join(("0" if eclipse else "1") * round(float(duree) / PAS)
                      for eclipse, duree in re.findall(r"(\(?)(\d+(?:\.\d+)?)", o["SIGSEQ"]))
    elif caractere == 1:     # F
        seq, n = "1", 1
    elif caractere == 28:    # Al : toujours allumé, ce sont les couleurs qui alternent (R0110, classe 11)
        # shortcut: l'alternance n'est pas livrée (la séquence ne dit qu'allumé ou éteint : le poste montre la première
        # couleur), à ajouter au contrat du § 7.12.1 quand un feu alterné devra se voir alterner.
        n = max(n, 1)
        seq = "1" * n
    elif caractere == 12:    # Mo(lettre) ; deux lettres, l'exception de R0110, s'écrivent par SIGSEQ au maître
        lettre = re.fullmatch(r"\(([A-Z])\)", o.get("SIGGRP", ""))
        if not lettre:
            raise ValueError(f"{o['id_monde']} : Mo de SIGGRP {o.get('SIGGRP')!r}, une seule lettre attendue, sinon SIGSEQ")
        seq = ("0" * INTERVALLE).join("1" * {".": POINT, "-": TRAIT}[signe] for signe in MORSE[lettre[1]])
        if len(seq) >= n:
            raise ValueError(f"{o['id_monde']} : Mo({lettre[1]}) dure {len(seq) * PAS:g} s, SIGPER = {o.get('SIGPER')} "
                             "ne laisse pas d'éclipse finale")
        seq = seq.ljust(n, "0")
    elif caractere == 7:     # Iso : l = d (R0110, classe 3)
        seq = ("1" * (n // 2)).ljust(n, "0")
    elif caractere in RAPIDE:
        eclat, eclipse, long = RAPIDE[caractere]
        n = n or eclat + eclipse   # feu continu sans SIGPER
        seq = (("1" * eclat + "0" * eclipse) * groupes(o)[0] + "1" * long).ljust(n, "0")
    elif caractere in ECLAT:
        # R0110, classes 4.1 à 4.4 : éclipse dans un groupe d ≥ l, entre deux groupes d' ≥ 3 d, la dernière au moins
        # aussi longue. Avec d = l et d' = 3 l, la période borne l à p / (2 × éclats + 2 × groupes) ; le reste de
        # la période va à la dernière éclipse. Mêmes bornes pour Oc (2.1 à 2.3), lumière et obscurité échangées.
        # shortcut: Fl(2) 5s d'un danger isolé sort à l + d = 1,6 s pour 1,5 s au plus (table 3) ; à reprendre
        # (ou SIGSEQ) quand un maître en contient.
        l = max(1, min(ECLAT[caractere], n // (2 * sum(groupes(o)) + 2 * len(groupes(o)))))
        seq = ("0" * 3 * l).join(("0" * l).join(["1" * l] * g) for g in groupes(o)).ljust(n, "0")
        if caractere == 8:
            seq = seq.translate(str.maketrans("01", "10"))
    else:
        raise ValueError(f"{o['id_monde']} : rythme LITCHR {caractere} non traduit, à décrire par SIGSEQ au maître")
    if not seq or len(seq) != n or abs(n * PAS - o.get("SIGPER", n * PAS)) > 1e-6:
        raise ValueError(f"{o['id_monde']} : séquence de {len(seq)} pas de {PAS} s pour SIGPER = {o.get('SIGPER')}")
    return seq


def calculer(zone: str) -> tuple:
    """Balisage, obstacles et modèles de la banque d'un maître, calculés sans rien écrire ; appelée par `unir`.
    Rend aussi le MNT et son calage, et les trois
    listes de remarques (marques approchées, balises en l'air, aides hors du terrain)."""
    fiche = tomllib.loads((CONFIG / "zones" / f"{zone}.toml").read_text(encoding="utf-8"))
    # Fenêtre de la base : ni [niveaux] ni MNT lu ; elle ne porte que des aides flottantes (base_balisage), qui suivent
    # l'eau et n'ont besoin d'aucune cote. Un objet fixe, un obstacle ou un feu coté y arrête.
    niveaux = fiche.get("niveaux")
    zh, pm95 = (niveaux["zh"], niveaux["pm95"]) if niveaux else (None, None)
    # ESTIME : le maître ne donne pas d'étendue à un obstacle ponctuel ; rayon pris égal au pas de la grille physique
    # du patch, la plus petite forme que le fond porte.
    rayon = float(fiche["mnt"]["pas_m"])
    objets = lire_maitre(MAITRES / zone / "maitre.gpkg")

    def porteur(o: dict) -> dict:
        while "id_support" in o:
            o = objets[o["id_support"]]
        return o

    if not niveaux:
        fixes = sorted(i for i, o in objets.items() if o["classe"] in OBSTACLES or balise(o["classe"]) and (
            not flottante(porteur(o)["classe"]) or "HEIGHT" in o))
        if fixes:
            raise ValueError(f"{zone} : sans [niveaux] ni MNT, aides flottantes sans HEIGHT seulement : "
                             + ", ".join(fixes))
    catalogue = banque_choisir.catalogue()
    ducs = tetes_ducs([(i, o["x"], o["y"], o.get("CATMOR"), o.get("x3d_hauteur"))
                       for i, o in objets.items() if o["classe"] == "MORFAC"])
    foyers = {}   # {support: cote du plus haut foyer coté qu'il porte} ; un modèle n'a qu'un nœud « feu »
    for o in objets.values():
        if o["classe"] == "LIGHTS" and "HEIGHT" in o and "id_support" in o:
            foyers[o["id_support"]] = max(o["HEIGHT"] + pm95, foyers.get(o["id_support"], -math.inf))
    # (surface, cote du dessus) des dalles, pour les balises
    dalles = generer.plateformes(generer.lire_maitre(MAITRES / zone / "maitre.gpkg")) if niveaux else []
    balisage, obstacles, approches, en_l_air, hors_terrain = {}, {}, [], [], []
    with rasterio.open(MAITRES / zone / "mnt_maitre.tif") if niveaux else contextlib.nullcontext() as fichier:
        mnt, t = (fichier.read(1), fichier.transform) if fichier else (None, None)
        if fichier and ((t.a, t.b, t.d) != (-t.e, 0.0, 0.0) or not np.isfinite(mnt).all()):
            raise ValueError("MNT maître : mailles carrées, Nord en haut et sans trou attendus")
        for id_monde, o in sorted(objets.items()):
            classe = o["classe"]
            if not balise(classe) and classe not in OBSTACLES:
                continue
            lat, lon = geo.monde_vers_geo(o["x"], o["y"])
            entree = {"classe": classe, "x": o["x"], "y": o["y"], "lat": float(lat), "lon": float(lon)}
            attributs = {champ: v for champ, v in o.items() if champ not in HORS_ATTRIBUTS}
            if classe in OBSTACLES:
                valsou = o.get("VALSOU")   # sous le ZH ; nulle ou négative : l'obstacle atteint le ZH
                obstacles[id_monde] = entree | {
                    "rayon": rayon, "cote": None if valsou is None else zh - valsou,
                    "decouvrant": o.get("WATLEV") in EMERGE if valsou is None else valsou <= 0.0,
                    "attributs": attributs}
                continue
            flottant, cote, hauteur = flottante(porteur(o)["classe"]), None, o.get("VERLEN")
            choisi, sien = (None, True) if classe == "LIGHTS" else modele(o)
            if not sien:
                decrit = ", ".join(f"{a}={o[a]}" for a in ("BOYSHP", "BCNSHP", "TOPSHP", "CATLAM", "CATCAM", "COLOUR",
                                                           "COLPAT") if a in o)
                approches.append(f"{id_monde} {o.get('OBJNAM', '')} ({decrit}) : {choisi}")
            ligne, colonne = fichier.index(o["x"], o["y"]) if fichier else (0, 0)
            # sans grille (fenêtre de la base) : rien à lister hors du terrain
            dans_grille = not fichier or 0 <= ligne < mnt.shape[0] and 0 <= colonne < mnt.shape[1]
            if classe[:3] == "BCN":
                fond = float(mnt[ligne, colonne]) if dans_grille else None   # hors de la grille : pas de fond lu
                dessus = ducs.get(o.get("id_support"), objets.get(o.get("id_support"), {}).get("x3d_hauteur", fond))
                if dessus is None and id_monde not in foyers:
                    raise ValueError(f"{id_monde} : hors de la grille du MNT, sans support ni feu cotés : pas de pied")
                if hauteur is None and "HEIGHT" in o and dessus is not None:
                    hauteur = o["HEIGHT"] + pm95 - dessus   # HEIGHT : au-dessus de la PM du coefficient 95 (§ 7.3.4)
                cote = dessus
                if choisi:   # le sommet du modèle à sa cote, le pied enfoncé d'autant
                    d, noeud_feu = catalogue[choisi]["dimensions"], catalogue[choisi]["noeuds"]["feu"]
                    sommet = (foyers[id_monde] - (noeud_feu - d["hauteur"]) if id_monde in foyers
                              else dessus + (d["visible"] if hauteur is None else hauteur))
                    cote = sommet - d["hauteur"]
                    # En l'air : le pied dépasse de ce qui le cache, la tête du duc-d'Albe porteur, la dalle où est la
                    # balise, sinon le fond, ou les plus basses mers (une balise peut être à côté de son support).
                    sol = ducs.get(o.get("id_support"), max(
                        (h for surface, h in dalles if surface.covers(shapely.Point(o["x"], o["y"]))), default=fond))
                    if dans_grille and cote > max(sol, zh) + ECART_MAX:
                        en_l_air.append(f"{id_monde} : pied à {cote:.2f} m, sol à {sol:.2f} m : {choisi} trop court")
            if not dans_grille:
                hors_terrain.append(f"{id_monde} : feu de {o.get('id_support')}" if classe == "LIGHTS" else
                                    f"{id_monde} {o.get('OBJNAM', '')} : {choisi}, sans fond lu"
                                    + ("" if cote is None else f", pied à {cote:.2f} m"))
            balisage[id_monde] = entree | {
                "flottant": flottant, "cote": cote, "support": o.get("id_support"),
                "cible_radar": flottante(classe) or classe[:3] == "BCN", "hauteur": hauteur, "attributs": attributs,
                "modele": choisi}
            if classe == "LIGHTS":
                secteur = [o["SECTR1"], o["SECTR2"]] if "SECTR1" in o else None
                gamma = float(geo.convergence(o["x"], o["y"]))   # relèvement grille = relèvement vrai − γ (§ 4.7)
                balisage[id_monde]["feu"] = {
                    "couleur": [int(c) for c in re.findall(r"\d+", o.get("COLOUR", ""))],
                    "caractere": o.get("LITCHR"),
                    "categories": [int(c) for c in re.findall(r"\d+", o.get("CATLIT", ""))],
                    "exhibition": o.get("EXCLIT"), "groupe": o.get("SIGGRP"), "periode": o.get("SIGPER"),
                    "portee": o.get("VALNMR"),
                    "cote_foyer": o["HEIGHT"] + pm95 if "HEIGHT" in o and not flottant else None,
                    "secteur_vrai": secteur,
                    "secteur_grille": secteur and [(s - gamma) % 360.0 for s in secteur],
                    "sequence": sequence(o)}
    modeles = {m: catalogue[m] for m in sorted({e["modele"] for e in balisage.values()} - {None})}
    return balisage, obstacles, modeles, mnt, t, approches, en_l_air, hors_terrain


MONDE = BUILD / "monde"   # le monde en pyramide de tuiles (docs/30_monde.md, § 7.5.2, § 7.8.1 étape 8)


def _nombre(v: float):
    return int(v) if float(v).is_integer() else v


def _lire(chemin: Path):
    return json.loads(chemin.read_text(encoding="utf-8"))


def _fiche(nom: str) -> dict:
    return tomllib.loads((CONFIG / "zones" / f"{nom}.toml").read_text(encoding="utf-8"))


def _boite(entetes: list[dict]) -> dict:
    """Boîte des grilles d'après leurs en-têtes (coin Sud-Ouest, colonnes, lignes, pas)."""
    return {"x_min": min(h["origine"]["x"] for h in entetes),
            "x_max": max(h["origine"]["x"] + h["colonnes"] * h["pas_m"] for h in entetes),
            "y_min": min(h["origine"]["y"] for h in entetes),
            "y_max": max(h["origine"]["y"] + h["lignes"] * h["pas_m"] for h in entetes)}


MAREE_LIVREE = tuple(f"{n}.{e}" for n in ("VE", "ME", "ZH", "PM95") for e in ("json", "f32")) + ("ports.json",
                                                                                               "fleuves.json")


def maitres_du_monde() -> list[tuple[int, str]]:
    """[(rang, maître)] des maîtres des zones de config/monde.toml, du plus ancien au plus récent."""
    from outils.monde_3d import pyramide
    fiche = pyramide.lire_monde()
    return sorted((fiche["maitres"][m], m) for m in {m for z in fiche["zones"] for m in z["maitres"]})


def fenetres_de_base() -> list[tuple[int, str]]:
    """[(rang, fenêtre)] des fenêtres de la base des zones de config/monde.toml : leur balisage flottant entre dans
    l'union, à la priorité la plus basse (unir)."""
    from outils.monde_3d import pyramide
    fiche = pyramide.lire_monde()
    return sorted((fiche["maitres"][b], b) for b in {b for z in fiche["zones"] for b in z["base"]})


def cle_de_garde(nom: str, bases, contour, forme) -> tuple[bool, bool]:
    """Clé de choix entre deux exemplaires d'un même objet (la plus grande l'emporte ; à égalité, le maître du plus
    petit rang, qui n'y entre pas) : (maître fin, et non fenêtre de la base `bases` ; l'objet est dans le contour de son
    maître). Fonction pure, que unir() et monde_recette.recette.doublons() appellent toutes deux (tâche
    monde_balisage_base, décision du 25/11/2026)."""
    return nom not in bases, bool(contour.covers(forme))


def motif_de_garde(a: tuple[bool, bool], b: tuple[bool, bool]) -> str:
    """Ce qui a départagé deux clés de cle_de_garde : « base », « contour » ou « rang » (clés égales)."""
    return "base" if a[0] != b[0] else "contour" if a != b else "rang"


def unir(maitres: list[tuple[int, str]]) -> tuple[dict, dict, dict, list, list[str]]:
    """Union des maîtres (balisage, obstacles, modèles employés, doublons, remarques). Doublon : même classe et, au
    choix, même clé de source dans SORIND (`CLE` de monde.py) ou à moins de `DOUBLON` ; gardé celui du maître dont le
    contour contient l'objet, sinon celui du plus ancien. Une fenêtre de la base (liste `base` des zones de
    config/monde.toml) perd toujours face à un maître fin, quel que soit le rang (tâche monde_balisage_base, décision
    du 25/11/2026) : ses bouées ne restent que là où aucun maître fin ne les porte. Un maître illisible arrête : rien
    n'en disparaît sans bruit ; un maître fin sans balisage ni obstacle est dit."""
    from outils.monde_3d.monde import CLE, DOUBLON   # seules constantes prises à monde.py
    bases = {b for _, b in fenetres_de_base()}
    garde, doublons, remarques, modeles = {}, [], [], {}   # garde : {id: (maître, entrée, rang de garde)}
    for rang, nom in maitres:
        balisage, obstacles, ses_modeles, *_ = calculer(nom)
        if not balisage and not obstacles and nom not in bases:
            remarques.append(f"{nom} : aucun balisage ni obstacle au maître")
        for m, e in ses_modeles.items():
            if modeles.setdefault(m, e) != e:
                raise SystemExit(f"catalogue : modèle {m} différent d'un maître à l'autre ({nom})")
        contour = shapely.Polygon(_fiche(nom)["emprise"]["contour"])
        for id_monde, e in sorted((balisage | obstacles).items()):
            if id_monde in garde:
                raise SystemExit(f"{id_monde} : même identifiant dans deux maîtres")
            cles = set(CLE.findall(str(e["attributs"].get("SORIND", ""))))
            # Rang de garde : maître fin avant fenêtre de la base, puis dans son contour avant hors de lui ; à égalité,
            # le plus ancien.
            chez_lui = cle_de_garde(nom, bases, contour, shapely.Point(e["x"], e["y"]))
            autre = next((i for i, (n, a, _) in garde.items() if n != nom and a["classe"] == e["classe"] and (
                cles & set(CLE.findall(str(a["attributs"].get("SORIND", ""))))
                or math.dist((a["x"], a["y"]), (e["x"], e["y"])) <= DOUBLON)), None)
            raison = None if autre is None else motif_de_garde(chez_lui, garde[autre][2])
            if autre is None:
                garde[id_monde] = (nom, e, chez_lui)
            elif chez_lui > garde[autre][2]:   # le nouveau l'emporte : maître fin face à la base, ou dans son contour
                doublons.append((autre, id_monde, raison))
                del garde[autre]
                garde[id_monde] = (nom, e, chez_lui)
            else:
                doublons.append((id_monde, autre, raison))
    tout = {i: e for i, (_, e, _) in sorted(garde.items())}
    return ({i: e for i, e in tout.items() if e["classe"] not in OBSTACLES},
            {i: e for i, e in tout.items() if e["classe"] in OBSTACLES}, modeles, doublons, remarques)


def monde() -> None:
    """Écrit à la racine de build/monde/ : balisage.json, obstacles.json, banque/, monde.json, maree/, plans_eau.json,
    manifeste.json."""
    maitres = maitres_du_monde()
    balisage, obstacles, modeles, doublons, remarques = unir(sorted(maitres + fenetres_de_base()))
    modeles = {m: modeles[m] for m in sorted({e["modele"] for e in balisage.values()} - {None})}
    # un ZH et une PM95 de référence : les niveaux du maître le plus ancien (décision du 23/11/2026) ; chaque maître
    # garde les siens pour ses objets (calculer)
    niveaux = json.dumps(_fiche(maitres[0][1])["niveaux"], sort_keys=True)
    entetes = [_lire(f) for f in (MONDE / "tuiles").glob("*/*/*/altitude.json")]
    if not entetes:
        raise SystemExit(f"aucune grille sous {MONDE / 'tuiles'} : les tuiles d'abord")
    shutil.rmtree(MONDE / "banque", ignore_errors=True)
    (MONDE / "banque").mkdir()
    for entree in modeles.values():
        (MONDE / "banque" / entree["chemin"]).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(BANQUE / entree["chemin"], MONDE / "banque" / entree["chemin"])
    (MONDE / "banque" / "catalogue.json").write_bytes(texte({"format": FORMAT, "modeles": modeles}))
    (MONDE / "balisage.json").write_bytes(texte({"format": FORMAT, "objets": balisage}))
    (MONDE / "obstacles.json").write_bytes(texte({"format": FORMAT, "objets": obstacles}))
    (MONDE / "monde.json").write_bytes(texte({
        "format": FORMAT, "zone": "manche", "nom": "Manche", "version": "", "projection": generer.REGION["projection"],
        "emprise": {k: _nombre(v) for k, v in _boite(entetes).items()},
        "niveaux": {"reference": "niveau moyen", **json.loads(niveaux)},
        "tuiles": {"index": "tuiles/index.json"},
        # nœuds des .glb de bâti et distance (m) au-delà de laquelle chacun se cache, null : jamais (en tête de bati.py)
        "bati": {"noeuds": bati.DISTANCES}}))
    # Marée du monde (§ 7.12.1) : maree/ du dépôt telle quelle (outils/monde_socle/maree_*.py), plans d'eau à la racine.
    shutil.rmtree(MONDE / "maree", ignore_errors=True)
    (MONDE / "maree").mkdir()
    for nom in MAREE_LIVREE:
        shutil.copyfile(RACINE / "maree" / nom, MONDE / "maree" / nom)
    shutil.copyfile(RACINE / "maree" / "plans_eau.json", MONDE / "plans_eau.json")
    generer.sceller(MONDE)
    print(f"Écrit dans {MONDE} : balisage.json ({len(balisage)} objets, {len(modeles)} modèles de la banque), "
          f"obstacles.json ({len(obstacles)}), monde.json")
    for titre, lignes in (("doublons ôtés (ôté, gardé, raison)", [" ".join(d) for d in doublons]),
                          ("remarques sur les maîtres", remarques)):
        print(f"  {titre} : {len(lignes)}" + "".join("\n    " + ligne for ligne in lignes))


def controler_monde() -> None:
    """Relit build/monde/ et arrête à la première anomalie : union, banque, monde.json, manifeste, deux passes."""
    def ok(condition, libelle: str) -> None:
        if not condition:
            raise AssertionError(libelle)
        print("  ok :", libelle)

    ok(sequence(ESSAI_MORSE[0]) == ESSAI_MORSE[1], "règle Mo : Mo(A) à 12 s donne 0,5 / 0,5 / 1,5 / 9,5 s")
    maitres = maitres_du_monde()
    balisage, obstacles = _lire(MONDE / "balisage.json")["objets"], _lire(MONDE / "obstacles.json")["objets"]
    tous = sorted(maitres + fenetres_de_base())
    otes = {d[0] for d in unir(tous)[3]}
    sources = set()
    for _, nom in tous:
        sources |= set().union(*calculer(nom)[:2])
    ok(set(balisage) | set(obstacles) == sources - otes,
       f"le monde : les {len(sources)} objets des maîtres et des fenêtres de la base, moins les {len(otes)} doublons, "
       "et eux seuls")
    catalogue = _lire(MONDE / "banque" / "catalogue.json")["modeles"]
    ok(set(catalogue) == {e["modele"] for e in balisage.values()} - {None}
       and {f.relative_to(MONDE / "banque").as_posix() for f in (MONDE / "banque").rglob("*.glb")}
       == {m["chemin"] for m in catalogue.values()}
       and all((MONDE / "banque" / m["chemin"]).read_bytes() == (BANQUE / m["chemin"]).read_bytes()
               and m == banque_choisir.catalogue()[i] for i, m in catalogue.items()),
       f"banque : les {len(catalogue)} modèles nommés par balisage.json, aux octets de la banque, et eux seuls")
    fiche = _lire(MONDE / "monde.json")
    entetes = [_lire(f) for f in (MONDE / "tuiles").glob("*/*/*/altitude.json")]
    ok(fiche["emprise"] == {k: _nombre(v) for k, v in _boite(entetes).items()} and fiche["zone"] == "manche"
       and fiche["tuiles"] == {"index": "tuiles/index.json"} and fiche["bati"] == {"noeuds": bati.DISTANCES},
       f"monde.json : boîte des {len(entetes)} grilles recalculée, {fiche['emprise']}, sans contour")
    ok(all(fiche["niveaux"][k] == v for k, v in _fiche(maitres[0][1])["niveaux"].items()),
       f"niveaux de monde.json égaux à ceux du maître le plus ancien ({maitres[0][1]})")
    ok(sorted(f.name for f in (MONDE / "maree").iterdir()) == sorted(MAREE_LIVREE)
       and all((MONDE / "maree" / n).read_bytes() == (RACINE / "maree" / n).read_bytes() for n in MAREE_LIVREE)
       and (MONDE / "plans_eau.json").read_bytes() == (RACINE / "maree" / "plans_eau.json").read_bytes(),
       f"maree/ ({len(MAREE_LIVREE)} fichiers) et plans_eau.json aux octets de maree/ du dépôt")
    generer.controler_manifeste(MONDE, ok)
    avant = (MONDE / "manifeste.json").read_bytes(), (MONDE / "monde.json").read_bytes()
    monde()
    ok(avant == ((MONDE / "manifeste.json").read_bytes(), (MONDE / "monde.json").read_bytes()),
       "deuxième passe : mêmes octets, même version")


def main() -> None:
    arguments = argparse.ArgumentParser(description="racine de build/monde/ : balisage.json, obstacles.json, banque/…")
    arguments.add_argument("--monde", action="store_true", required=True, help="la racine de build/monde/, union des maîtres")
    arguments.add_argument("--controle", action="store_true", help="relit et contrôle")
    a = arguments.parse_args()
    monde()
    if a.controle:
        controler_monde()


if __name__ == "__main__":
    main()

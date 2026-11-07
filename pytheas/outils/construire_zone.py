# ETDEL © 2026 — atelier de zones (§ 7.3) : construit le paquet d'une zone depuis ses sources figées
"""Atelier de zones, première version (J11, 0.19.0).

    python -m pytheas.outils.construire_zone --zone calais [--parties physique,carte] [--forcer] [--date AAAAMMJJ]
                                             [--donnees DOSSIER] [--cartes DOSSIER] [--sans-opencpn]

Construit le paquet de la zone (`zones/<zone>/paquet/`, hors git, § 7.1) une fois pour toutes :

1. sources : chaque source de [atelier] (dossier de `donnees/telechargements/`) a son source.toml (titre, lien, licence,
   date, taille, empreinte SHA-256) ; l'empreinte des fichiers employés est vérifiée : l'extrait est figé, jamais mis à
   jour par l'atelier (un nouveau téléchargement est un geste à part, qui change l'empreinte) ;
2. partie physique (`physique/`) : grille des fonds au zéro hydrographique (`bathymetrie.npz` : MNT rééchantillonné
   dans le plan de calcul, `pytheas.outils.mnt` ; écart du niveau de référence du MNT au ZH lu dans les RAM et comparé
   à [verticale] de zone.toml) et éléments de la zone (`elements.json`, schéma de zone.toml : terres à trous, ouvrages,
   bâtiments, balisage, feux, amers, objets de la carte ; `pytheas.outils.osm_extrait`, pied des bâtiments et altitude
   des terres tirés du MNT) ; rapport de construction (`rapport.txt` : comptes, valeurs ESTIME employées, ce qui manque) ;
3. partie carte (`ecdis/`, `carte/`) : cellule S-57 (`ecdis/ENC_ROOT/<cellule>.000`, `pytheas.outils.carte_s57`) pour
   OpenCPN et le poste instructeur ; rendu de la cellule et des ENC ouvertes du dossier de cartes qui recoupent la
   zone (`carte/rendu_s57/<cellule>.json`, `pytheas.outils.rendu_s57`) ; carte complète des postes et décor 3D
   (`carte/zone_affichage.json` : message « zone » complet, grille au pas d'affichage, triangles des terres à trous) ;
   fragment de configuration d'OpenCPN de la cabine 1 (`pytheas.outils.opencpn`) ;
4. partie objets (`objets3d/`, 0.25.0) : constructions posées sur le terrain d'après `zones/<zone>/objets.toml` et la
   bibliothèque 3D (`pytheas.outils.objets_zone`), rapide, sans refaire les tuiles du décor ;
5. empreinte (`empreinte.toml`) : version, date, sources, clés d'entrée de chaque partie, taille et SHA-256 de chaque
   fichier, fichiers publiés aux postes (message « zone », champ paquet) et empreinte globale.

Reconstruction partielle : une partie n'est refaite que si sa clé d'entrée (sources, sections de zone.toml, version de
l'atelier ; pour la carte, les fichiers de la partie physique et le dossier de cartes) a changé, ou si ses fichiers
manquent ; `--parties` force les parties nommées, `--forcer` toutes. Zone synthétique (essai, sans [atelier]) : seule la
partie carte (cellule S-57 tirée de zone.toml et son rendu).

Le décor 3D simple n'a pas de fichier à lui : la vue 3D lit `carte/zone_affichage.json`, le même que la carte des
postes (terres en relief, quais, jetées, bâtiments extrudés, phares et amers, balisage et feux), tiré du même extrait :
carte et décor coïncident. Le dossier `decor3d/` est réservé au décor détaillé de J19.
"""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import math
import sys
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

import pytheas
from pytheas.commun.bathymetrie import BathymetrieGrille
from pytheas.commun.bibliotheque import FICHIER_OUVRAGES_SCENE, chemin_zone, dossier_paquet, lire_zone
from pytheas.commun.chemins import DOSSIER_CARTES, DOSSIER_TELECHARGEMENTS
from pytheas.commun.geo import PlanCalcul
from pytheas.commun.zone import ROLE_AFFICHAGE, ROLE_CARTE_S57, ROLE_OBJETS3D, charger_zone
from pytheas.outils import carte_s57, fonds_zone, objets_zone, ports_shom, rendu_s57, vectoriel_shom
from pytheas.outils.lecteur_s57 import chercher_cellules
from pytheas.outils.mnt import grille_plan, lire_fenetre
from pytheas.outils.osm_extrait import ConstructeurOSM, dans_anneau, lire_overpass
from pytheas.outils.triangulation import trianguler

VERSION_ATELIER = 1
PARTIES = ("physique", "carte", "decor", "maree", "objets")
ROLE_DECOR3D = "decor3d"         # J11c : decor3d/index.json (décor 3D en tuiles, pytheas.outils.decor3d_zone)
FICHIER_ELEMENTS = "physique/elements.json"
FICHIER_BATHYMETRIE = "physique/bathymetrie.npz"
FICHIER_AFFICHAGE = "carte/zone_affichage.json"
DOSSIER_RENDUS = "carte/rendu_s57"
TOLERANCE_RAM = 0.005            # m : écart admis entre [verticale] de zone.toml et le fichier RAM
MARGE_MNT_DEGRES = 0.01          # fenêtre du MNT lue au-delà de l'emprise
DISTANCE_ALTITUDE_TERRE = 300.0  # m : altitude d'une terre = médiane du MNT à moins de cette distance de sa côte


class ErreurAtelier(ValueError):
    """Source absente ou modifiée, paramètre invalide : le paquet n'est pas construit."""


@dataclass
class Resultat:
    zone: str
    parties_construites: list[str] = field(default_factory=list)
    fichiers: dict[str, dict] = field(default_factory=dict)
    rapport: list[str] = field(default_factory=list)


def sha256_fichier(chemin: Path) -> str:
    h = hashlib.sha256()
    with open(chemin, "rb") as fichier:
        for bloc in iter(lambda: fichier.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def _cle(*morceaux) -> str:
    return hashlib.sha256(json.dumps(morceaux, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()


# --- Sources ----------------------------------------------------------------------------------------------------
def lire_source(donnees: Path, nom: str) -> tuple[Path, dict]:
    dossier = Path(donnees) / nom
    fichier = dossier / "source.toml"
    if not fichier.is_file():
        raise ErreurAtelier(f"source « {nom} » absente : {fichier} (télécharger l'extrait, voir docs/recherches/"
                            f"j11_calais.md)")
    return dossier, tomllib.loads(fichier.read_text(encoding="utf-8"))


def verifier_fichier(dossier: Path, relatif: str, attendu: str, source: str) -> Path:
    chemin = dossier / relatif
    if not chemin.is_file():
        raise ErreurAtelier(f"source « {source} » : fichier absent {chemin}")
    lu = sha256_fichier(chemin)
    if lu != attendu:
        raise ErreurAtelier(f"source « {source} » : {chemin.name} modifié depuis son téléchargement (SHA-256 {lu} au "
                            f"lieu de {attendu}) : l'extrait est figé")
    return chemin


def lire_ram(chemin: Path, site: str) -> dict[str, float]:
    """Ligne d'un site du fichier RAM du SHOM (CSV, tabulations) : niveaux en m au-dessus du ZH, ZH_Ref (IGN69)."""
    with open(chemin, encoding="utf-8-sig", newline="") as fichier:
        for ligne in csv.DictReader(fichier, delimiter="\t"):
            if ligne.get("SITE", "").strip() == site:
                valeurs = {}
                for cle in ("PHMA", "PMVE", "PMME", "NM", "BMME", "BMVE", "PBMA", "ZH_Ref", "LATITUDE", "LONGITUDE"):
                    try:
                        valeurs[cle] = float(str(ligne.get(cle, "")).replace(",", "."))
                    except ValueError:
                        pass
                return valeurs
    raise ErreurAtelier(f"{chemin} : site « {site} » absent des Références Altimétriques Maritimes")


def verifier_verticale(verticale: dict, ram: dict[str, float]) -> None:
    for cle_zone, cle_ram in (("zh_ign69", "ZH_Ref"), ("phma", "PHMA"), ("pmve", "PMVE"), ("pmme", "PMME"),
                              ("nm", "NM"), ("bmme", "BMME"), ("bmve", "BMVE"), ("pbma", "PBMA")):
        if cle_zone in verticale and cle_ram in ram and abs(float(verticale[cle_zone]) - ram[cle_ram]) > TOLERANCE_RAM:
            raise ErreurAtelier(f"[verticale] {cle_zone} = {verticale[cle_zone]} ne concorde pas avec les RAM "
                                f"({cle_ram} = {ram[cle_ram]})")


# --- Partie physique --------------------------------------------------------------------------------------------
def construire_physique(brut: dict, paquet: Path, donnees: Path, journal) -> list[str]:
    atelier = brut["atelier"]
    centre, emprise = brut["centre"], brut["emprise"]
    plan = PlanCalcul(float(centre["lat"]), float(centre["lon"]))
    # Références verticales (RAM).
    dossier_ram, source_ram = lire_source(donnees, atelier["ram"])
    ram = lire_ram(verifier_fichier(dossier_ram, source_ram["tableau"], source_ram["sha256_tableau"], atelier["ram"]),
                   brut.get("verticale", {}).get("site", ""))
    verticale = brut.get("verticale", {})
    verifier_verticale(verticale, ram)
    ecart = float(verticale.get("pbma", ram.get("PBMA", 0.0)))
    pas = float(atelier.get("pas_grille_m", 20.0))
    (paquet / "physique").mkdir(parents=True, exist_ok=True)
    lignes_fonds: list[str] = []
    terre_seulement = None
    secteurs = None
    ecarts_zh: list[float] = []
    if "fonds" in atelier:
        # J11c : plusieurs MNT par priorité, plusieurs zéros hydrographiques (pytheas.outils.fonds_zone) ; les
        # secteurs pris dans les RAM (ram = true, défaut) y sont vérifiés comme [verticale].
        fichier_ram = verifier_fichier(dossier_ram, source_ram["tableau"], source_ram["sha256_tableau"], atelier["ram"])
        for secteur in verticale.get("secteurs", []):
            if secteur.get("ram", True):
                verifier_verticale({k: secteur[k] for k in ("zh_ign69", "pbma") if k in secteur},
                                   lire_ram(fichier_ram, str(secteur["site"])))
        try:
            resultat_fonds = fonds_zone.construire_fonds(brut, plan, donnees, journal)
        except fonds_zone.ErreurFonds as panne:
            raise ErreurAtelier(str(panne)) from panne
        cotes, n0, e0, remplies = resultat_fonds.cotes, resultat_fonds.n0, resultat_fonds.e0, resultat_fonds.remplies
        secteurs, ecarts_zh = resultat_fonds.secteurs, resultat_fonds.ecarts_zh
        lignes_fonds = resultat_fonds.lignes_rapport
        terre_seulement = resultat_fonds.terre_seulement
        source_mnt = {"titre": " ; ".join(f"{nom} ({s['reference']})" for nom, s in resultat_fonds.sources.items())}
    else:
        # Fonds : fenêtre du MNT couvrant l'emprise, rééchantillonnée dans le plan.
        dossier_mnt, source_mnt = lire_source(donnees, atelier["mnt"])
        fichier_mnt = verifier_fichier(dossier_mnt, source_mnt["grille"], source_mnt["sha256_grille"], atelier["mnt"])
        coins_n = np.array([emprise["n_min"], emprise["n_min"], emprise["n_max"], emprise["n_max"]], dtype=float)
        coins_e = np.array([emprise["e_min"], emprise["e_max"], emprise["e_min"], emprise["e_max"]], dtype=float)
        lat, lon = plan.vers_wgs84(coins_n, coins_e)
        journal(f"MNT : lecture de la fenêtre {lat.min():.4f}–{lat.max():.4f} N, {lon.min():.4f}–{lon.max():.4f} E")
        mnt = lire_fenetre(fichier_mnt, lat.min() - MARGE_MNT_DEGRES, lon.min() - MARGE_MNT_DEGRES,
                           lat.max() + MARGE_MNT_DEGRES, lon.max() + MARGE_MNT_DEGRES)
        cotes, n0, e0, remplies = grille_plan(mnt, plan, emprise, pas, ecart)
    _ecrire_fonds(paquet, cotes, n0, e0, pas, secteurs, ecarts_zh)
    journal(f"Fonds : grille {cotes.shape[0]} × {cotes.shape[1]} au pas de {pas:g} m, cotes de {cotes.min():.1f} à "
            f"{cotes.max():.1f} m (ZH), {remplies} case(s) sans donnée remplie(s)")
    fonds = _fonds(cotes, n0, e0, pas, emprise, secteurs, ecarts_zh)

    def altitude_terrain(lat_p: float, lon_p: float) -> float | None:
        n, e = plan.vers_plan(lat_p, lon_p)
        if not (fonds.n_min <= n <= fonds.n_max and fonds.e_min <= e <= fonds.e_max):
            return None
        return -fonds.cote(float(n), float(e))

    # Éléments : extrait OpenStreetMap / OpenSeaMap.
    dossier_osm, source_osm = lire_source(donnees, atelier["osm"])
    entree = next((f for f in source_osm.get("fichiers", []) if f["nom"] == atelier["osm_fichier"]), None)
    if entree is None:
        raise ErreurAtelier(f"source « {atelier['osm']} » : {atelier['osm_fichier']} absent de source.toml")
    fichier_osm = verifier_fichier(dossier_osm, entree["nom"], entree["sha256"], atelier["osm"])
    extrait = lire_overpass(fichier_osm)
    journal(f"OSM : {len(extrait.noeuds)} nœuds, {len(extrait.chemins)} chemins, {len(extrait.relations)} relations "
            f"(données du {extrait.date})")
    corrigees = 0
    lits = atelier.get("lits_fleuve", [])
    # 0.23.0 : corrections des ports et axes de chenaux (donnees/shom_extraits/, facultatif : pytheas.outils.ports_shom).
    nom_zone = Path(paquet).parent.name
    ports = ports_shom.charger(donnees, nom_zone)
    traces = ports_shom.traces(donnees, nom_zone)

    def corriger(constructeur: ConstructeurOSM) -> ConstructeurOSM:
        if ports is not None:
            constructeur.corriger_terres = lambda terres: ports_shom.corriger_terres(ports, terres, plan)
            constructeur.corriger_jetees = lambda terres: ports_shom.corriger_jetees(ports, terres, plan)
        return constructeur

    terre_grille = None
    if (terre_seulement is not None and terre_seulement.any()) or lits or ports is not None:
        # J11c : plans d'eau de la carte (bassins, fleuve) sans levé : la source d'altitudes du sol y donne la surface
        # de l'eau ; cote ESTIME de [atelier] (cote_eau_sans_leve_m).
        construit = corriger(ConstructeurOSM(extrait, plan, emprise, atelier, lambda _a, _b: None))
        terres_osm = construit.terres()
        anneaux = []
        for terre in terres_osm:
            anneaux.append(_plan_anneau(plan, terre["points"])[:, ::-1])
            anneaux += [_plan_anneau(plan, trou)[:, ::-1] for trou in terre.get("trous", [])]
        if anneaux:
            terre_grille = fonds_zone.masque_terre(anneaux, n0, e0, pas, cotes.shape[0], cotes.shape[1])
            if terre_seulement is not None and terre_seulement.any():
                corrigees = fonds_zone.corriger_eau_sans_leve(cotes, terre_seulement, terre_grille,
                                                              float(atelier.get("cote_eau_sans_leve_m", 3.0)))
                texte = (f"Plans d'eau sans levé (bassins, fleuve ; altitudes du sol seulement) : {corrigees} case(s) "
                         f"portée(s) à {float(atelier.get('cote_eau_sans_leve_m', 3.0)):g} m sous le ZH (ESTIME)")
                journal(texte)
                lignes_fonds.append(texte)
            if lits:
                # J12 (correction de la 0.21.0) : lit du fleuve reconstruit sur son axe là où aucun levé n'existe.
                lignes_fonds += fonds_zone.appliquer_lits_fleuve(lits, cotes, terre_grille, plan, n0, e0, pas,
                                                                 journal, traces)
                corrigees += 1
    # Dragages d'un plan publié : la carte en vigueur les remplace quand ses cotes sont relevées (0.23.0).
    dragues = [] if ports is not None else _appliquer_dragages(atelier.get("dragages", []), extrait, plan, cotes, n0, e0,
                                                               pas, journal)
    if atelier.get("chenaux_fleuve"):
        try:
            lignes_fonds += fonds_zone.appliquer_chenaux_fleuve(atelier["chenaux_fleuve"], extrait, plan, cotes, n0,
                                                                e0, pas, journal, traces)
        except fonds_zone.ErreurFonds as panne:
            raise ErreurAtelier(str(panne)) from panne
    finale = cotes
    if ports is not None and terre_grille is not None:
        finale, lignes_ports = ports_shom.appliquer_fonds(ports, cotes, terre_grille, plan, n0, e0, pas, journal)
        lignes_fonds += lignes_ports
    if dragues or atelier.get("chenaux_fleuve") or corrigees or ports is not None:
        _ecrire_fonds(paquet, finale, n0, e0, pas, secteurs, ecarts_zh)
        fonds = _fonds(cotes, n0, e0, pas, emprise, secteurs, ecarts_zh)     # `cotes` garde le sol sous les quais
    constructeur = corriger(ConstructeurOSM(extrait, plan, emprise, atelier, altitude_terrain))
    elements, rapport = constructeur.construire()
    if ports is not None:
        extraits = Path(donnees).parent / "shom_extraits" / "vectoriel"
        boites = vectoriel_shom.BOITES_PAR_ZONE.get(nom_zone, ())
        bilan = vectoriel_shom.appliquer_balisage(elements, extraits, boites)
        epaves = vectoriel_shom.appliquer_epaves(elements, extraits, boites)
        noms = ports_shom.objets_carte(ports, elements)
        (paquet / "physique" / "bilan_balisage.json").write_text(json.dumps(bilan, ensure_ascii=False, indent=1),
                                                                 encoding="utf-8", newline="\n")
        texte = (f"Balisage et épaves du SHOM dans les boîtes des ports : {sum(b['feux_shom'] for b in bilan.values())} feu(x), "
                 f"{sum(b['marques_shom'] for b in bilan.values())} marque(s), {epaves} épave(s) et obstruction(s), "
                 f"{noms} nom(s) de la carte")
        journal(texte)
        lignes_fonds.append(texte)
    elements["carte"]["surfaces"] += dragues
    for surface in dragues:
        rapport.compter("zones draguées (plan publié)")
    _altitudes_terres(elements, plan, fonds, atelier, rapport)
    elements["source"] = {"osm": source_osm.get("titre", ""), "date_osm": extrait.date,
                          "mnt": source_mnt.get("titre", ""), "ram": source_ram.get("titre", ""),
                          "ecart_mnt_zh": ecart}
    (paquet / FICHIER_ELEMENTS).write_text(json.dumps(elements, ensure_ascii=False, separators=(",", ":"),
                                                      sort_keys=True), encoding="utf-8", newline="\n")
    lignes = [f"Zone {brut['identite']['nom']} — rapport de l'atelier de zones (Pytheas {pytheas.__version__})",
              f"Extrait OSM du {extrait.date} ; MNT : écart PBMA − ZH = {ecart:g} m (RAM, {verticale.get('site', '')})",
              "", "Éléments construits :"]
    lignes += [f"  {sorte} : {nombre}" for sorte, nombre in sorted(rapport.comptes.items())]
    lignes += ["", "Valeurs ESTIME employées (absentes de l'extrait ; paramètres de [atelier]) :"]
    lignes += [f"  {sorte} : {nombre}" for sorte, nombre in sorted(rapport.estimes.items())] or ["  aucune"]
    lignes += ["", f"Fonds : {remplies} case(s) du MNT sans donnée, remplies par leurs voisines"]
    lignes += lignes_fonds
    lignes += ["", "Ce qui manque ou n'est pas utilisable dans l'extrait :"]
    lignes += [f"  - {texte}" for texte in rapport.manques] or ["  rien"]
    (paquet / "rapport.txt").write_text("\n".join(lignes) + "\n", encoding="utf-8", newline="\n")
    for ligne in lignes[3:]:
        journal(ligne)
    return lignes


def _ecrire_fonds(paquet: Path, cotes: np.ndarray, n0: float, e0: float, pas: float, secteurs, ecarts_zh) -> None:
    """Grille des fonds du paquet (float32) ; J11c : secteurs de zéro hydrographique et écarts au ZH de référence."""
    tableaux = {"cotes": cotes.astype(np.float32), "n0": np.float64(n0), "e0": np.float64(e0), "pas": np.float64(pas)}
    if secteurs is not None:
        tableaux["secteurs"] = secteurs.astype(np.uint8)
        tableaux["ecarts_zh"] = np.asarray(ecarts_zh, dtype=np.float64)
    np.savez_compressed(paquet / FICHIER_BATHYMETRIE, **tableaux)


def _fonds(cotes: np.ndarray, n0: float, e0: float, pas: float, emprise: dict, secteurs,
           ecarts_zh) -> BathymetrieGrille:
    return BathymetrieGrille(cotes.astype(np.float32), n0, e0, pas, float(emprise["n_min"]), float(emprise["n_max"]),
                             float(emprise["e_min"]), float(emprise["e_max"]), 300.0, (), secteurs=secteurs,
                             ecarts_zh=tuple(ecarts_zh))


def _appliquer_dragages(dragages: list, extrait, plan: PlanCalcul, cotes: np.ndarray, n0: float, e0: float, pas: float,
                        journal) -> list[dict]:
    """Zones draguées de [atelier] dragages (contour d'un chemin OSM fermé, cote d'un plan publié) : la grille y est
    approfondie jusqu'à la cote (jamais remblayée) ; rend les surfaces DRGARE de la carte."""
    surfaces = []
    for dragage in dragages:
        nature, _, identifiant = str(dragage["osm"]).partition("/")
        if nature != "way" or int(identifiant) not in extrait.chemins:
            raise ErreurAtelier(f"[atelier] dragages : {dragage['osm']} absent de l'extrait (chemin fermé attendu)")
        ids = extrait.chemins[int(identifiant)][0]
        latlon = np.array([extrait.noeuds[i] for i in ids if i in extrait.noeuds], dtype=float)
        n, e = plan.vers_plan(latlon[:, 0], latlon[:, 1])
        anneau = np.column_stack((e, n))
        axe_n = n0 + pas * np.arange(cotes.shape[0])
        axe_e = e0 + pas * np.arange(cotes.shape[1])
        lignes = np.nonzero((axe_n >= n.min()) & (axe_n <= n.max()))[0]
        colonnes = np.nonzero((axe_e >= e.min()) & (axe_e <= e.max()))[0]
        cote = float(dragage["cote"])
        changees = 0
        for i in lignes:
            for j in colonnes:
                if dans_anneau(float(axe_e[j]), float(axe_n[i]), anneau) and cotes[i, j] < cote:
                    cotes[i, j] = cote
                    changees += 1
        journal(f"Dragage {dragage.get('nom', '')} : {changees} case(s) portée(s) à {cote:g} m (ZH), "
                f"source : {dragage.get('source', '')}")
        surfaces.append({"classe": "DRGARE", "anneaux": [[[round(float(a), 7), round(float(b), 7)]
                                                          for a, b in latlon[:-1]]],
                         "attributs": {"OBJNAM": str(dragage.get("nom", "")), "DRVAL1": f"{cote:g}", "VERDAT": "23",
                                       "INFORM": str(dragage.get("source", ""))[:250]},
                         "source": str(dragage["osm"])})
    return surfaces


def _altitudes_terres(elements: dict, plan: PlanCalcul, fonds: BathymetrieGrille, atelier: dict, rapport) -> None:
    """Altitude (m au-dessus du ZH) de chaque terre : médiane des altitudes du MNT dans la terre à moins de
    DISTANCE_ALTITUDE_TERRE de son contour (quais, front de mer) ; à défaut, le paramètre ESTIME de [atelier]."""
    pas = fonds.pas
    for terre in elements["terres"]:
        latlon = np.array(terre["points"], dtype=float)
        n, e = plan.vers_plan(latlon[:, 0], latlon[:, 1])
        anneau = np.column_stack((e, n))
        e0, e1 = float(e.min()), float(e.max())
        n0, n1 = float(n.min()), float(n.max())
        xs = np.arange(math.floor(e0 / pas) * pas, e1 + pas, pas)
        ys = np.arange(math.floor(n0 / pas) * pas, n1 + pas, pas)
        if len(xs) * len(ys) > 400_000:
            facteur = math.ceil(math.sqrt(len(xs) * len(ys) / 400_000))
            xs, ys = xs[::facteur], ys[::facteur]
        valeurs = []
        cellule = DISTANCE_ALTITUDE_TERRE
        grille: dict[tuple[int, int], list[int]] = {}
        loin_du_bord = ((anneau[:, 0] - fonds.e_min > 1.0) & (fonds.e_max - anneau[:, 0] > 1.0)
                        & (anneau[:, 1] - fonds.n_min > 1.0) & (fonds.n_max - anneau[:, 1] > 1.0))
        cote = anneau[loin_du_bord]
        for k, (x, y) in enumerate(cote):
            grille.setdefault((int(x // cellule), int(y // cellule)), []).append(k)
        for y in ys:
            for x in xs:
                proches = [k for i in (-1, 0, 1) for j in (-1, 0, 1)
                           for k in grille.get((int(x // cellule) + i, int(y // cellule) + j), ())]
                if not proches or np.min(np.hypot(cote[proches, 0] - x, cote[proches, 1] - y)) > cellule:
                    continue
                if dans_anneau(float(x), float(y), anneau) and not any(
                        dans_anneau(float(x), float(y), _plan_anneau(plan, t)) for t in terre.get("trous", [])):
                    valeurs.append(-fonds.cote(float(y), float(x)))
        if len(valeurs) >= 5:
            terre["altitude"] = round(max(float(np.median(valeurs)), 0.5), 1)
        else:
            rapport.estimer(f"altitude des terres hors du MNT ({terre['genre']})")


def _plan_anneau(plan: PlanCalcul, points: list) -> np.ndarray:
    latlon = np.array(points, dtype=float)
    n, e = plan.vers_plan(latlon[:, 0], latlon[:, 1])
    return np.column_stack((e, n))


# --- Partie carte -----------------------------------------------------------------------------------------------
def construire_carte(chemin: Path, brut: dict, paquet: Path, date: str, cartes: Path | None, journal) -> list[dict]:
    """Cellule S-57, rendus S-57 et carte complète des postes ; rend les fichiers publiés aux postes."""
    zone = charger_zone(chemin)
    donnees = lire_zone(chemin)
    # J11c : plusieurs cellules ([[carte.cellules]] de zone.toml : côtière, approches, ports), une seule sinon.
    definitions = carte_s57.definitions_zone(chemin)
    ecrites = carte_s57.ecrire_cellules(zone, paquet / "ecdis", date, definitions, donnees)
    for fichier_cellule, cellule in ecrites:
        journal(f"Cellule S-57 : {fichier_cellule} ({fichier_cellule.stat().st_size} octets, {len(cellule.objets)} "
                f"objets)")
    noms_cellules = {f.name for f, _ in ecrites}
    dossier_rendus = paquet / DOSSIER_RENDUS
    if dossier_rendus.is_dir():
        for ancien in dossier_rendus.glob("*.json"):
            ancien.unlink()
    publies = []
    emprise = {"n_min": zone.n_min, "n_max": zone.n_max, "e_min": zone.e_min, "e_max": zone.e_max}
    a_convertir = [f for f, _ in ecrites]
    if cartes is not None:
        externes = [c for c in chercher_cellules(cartes) if c.name not in noms_cellules]
        a_convertir += externes
        if externes:
            journal(f"Dossier de cartes {cartes} : {len(externes)} cellule(s) ENC")
    for chemin_cellule in a_convertir:
        relatif = f"{DOSSIER_RENDUS}/{chemin_cellule.stem}.json"
        try:
            resume = rendu_s57.convertir(chemin_cellule, zone.plan, paquet / relatif, zone.nom, emprise)
        except (ValueError, OSError) as panne:
            journal(f"  {chemin_cellule.name} : illisible ({panne}), ignorée")
            continue
        if resume is None:
            journal(f"  {chemin_cellule.name} : hors de la zone, ignorée")
            continue
        for avertissement in resume["avertissements"]:
            journal(f"  {chemin_cellule.name} : {avertissement}")
        publies.append({"chemin": relatif, "role": ROLE_CARTE_S57, "titre": resume["titre"] or resume["nom"],
                        "echelle": int(resume["echelle"])})
        journal(f"Rendu S-57 : {relatif} ({resume['objets']} objets)")
    if "atelier" in brut:
        message = zone.message_zone(complet=True)
        if brut.get("carte", {}).get("tuiles"):
            # J11c : grande zone : détail en tuiles (carte/tuiles/, rôle carte_tuiles), vue d'ensemble allégée.
            from pytheas.outils import carte_tuiles
            dossier_tuiles = paquet / "carte" / "tuiles"
            if dossier_tuiles.is_dir():
                for ancien in dossier_tuiles.glob("*.json"):
                    ancien.unlink()
            publies += carte_tuiles.construire(zone, brut, paquet, journal)
            message = carte_tuiles.allegement_affichage(message, zone, brut)
        else:
            if zone.bathymetrie is not None:
                message["bathymetrie"] = zone.bathymetrie.message(
                    float(brut["atelier"].get("pas_grille_affichage_m", 60.0)))
            for terre in message["terres"]:             # dessus de chaque terre (trous compris), triangulé ici
                anneaux = [[(p[1], p[0]) for p in terre["points"]]] + [[(p[1], p[0]) for p in t]
                                                                       for t in terre.get("trous", [])]
                _, triangles = trianguler(anneaux)
                if triangles:
                    terre["triangles"] = triangles
        (paquet / "carte").mkdir(parents=True, exist_ok=True)
        (paquet / FICHIER_AFFICHAGE).write_text(json.dumps(message, ensure_ascii=False, separators=(",", ":")),
                                                encoding="utf-8", newline="\n")
        publies.insert(0, {"chemin": FICHIER_AFFICHAGE, "role": ROLE_AFFICHAGE, "titre": zone.titre, "echelle": 0})
        journal(f"Carte des postes et décor 3D : {FICHIER_AFFICHAGE} "
                f"({(paquet / FICHIER_AFFICHAGE).stat().st_size} octets)")
    return publies


def _signature_msfs() -> list:
    """J11c : noms, tailles et dates des scènes MSFS déposées par ETDEL (modeles_tiers/decor_msfs/) : un dépôt
    nouveau fait reconstruire la partie décor."""
    dossier = Path(__file__).resolve().parents[2] / "modeles_tiers" / "decor_msfs"
    if not dossier.is_dir():
        return []
    signature = []
    for chemin in sorted(dossier.iterdir()):
        if chemin.name.startswith((".", "_")):
            continue
        etat = chemin.stat()
        signature.append([chemin.name, etat.st_size if chemin.is_file() else 0, int(etat.st_mtime)])
    return signature


# --- Empreinte ----------------------------------------------------------------------------------------------------
def _toml(valeur) -> str:
    if isinstance(valeur, bool):
        return "true" if valeur else "false"
    if isinstance(valeur, (int, float)):
        return repr(valeur)
    return json.dumps(str(valeur), ensure_ascii=False)


def ecrire_empreinte(paquet: Path, zone: str, cles: dict[str, str], sources: dict[str, dict], publies: list[dict],
                     date: str) -> str:
    fichiers = []
    for chemin in sorted(p for p in paquet.rglob("*") if p.is_file() and p.name != "empreinte.toml"):
        relatif = chemin.relative_to(paquet).as_posix()
        fichiers.append({"chemin": relatif, "taille": chemin.stat().st_size, "sha256": sha256_fichier(chemin)})
    par_chemin = {f["chemin"]: f for f in fichiers}
    globale = hashlib.sha256("\n".join(f"{f['chemin']} {f['sha256']}" for f in fichiers).encode()).hexdigest()
    lignes = [f"# ETDEL © 2026 — empreinte du paquet de la zone « {zone} », écrite par l'atelier de zones",
              "# (python -m pytheas.outils.construire_zone) : ne pas retoucher.",
              f"zone = {_toml(zone)}", f"version_pytheas = {_toml(pytheas.__version__)}",
              f"version_atelier = {VERSION_ATELIER}", f"date = {_toml(date)}", f"empreinte = {_toml(globale)}", "",
              "[parties]"]
    lignes += [f"{partie} = {_toml(cle)}" for partie, cle in sorted(cles.items())]
    for nom, source in sorted(sources.items()):
        lignes += ["", f"[sources.{nom}]"] + [f"{cle} = {_toml(v)}" for cle, v in source.items()]
    for publie in publies:
        f = par_chemin.get(publie["chemin"])
        if f is None:
            continue
        lignes += ["", "[[publies]]"] + [f"{cle} = {_toml(v)}" for cle, v in
                                         {**publie, "taille": f["taille"], "sha256": f["sha256"]}.items()]
    for f in fichiers:
        lignes += ["", "[[fichiers]]"] + [f"{cle} = {_toml(v)}" for cle, v in f.items()]
    (paquet / "empreinte.toml").write_text("\n".join(lignes) + "\n", encoding="utf-8", newline="\n")
    return globale


# --- Atelier ------------------------------------------------------------------------------------------------------
def construire(nom_ou_chemin: str | Path, parties: list[str] | None = None, date: str | None = None,
               donnees: Path = DOSSIER_TELECHARGEMENTS, cartes: Path | None = DOSSIER_CARTES, forcer: bool = False,
               opencpn: bool = True, journal=print) -> Resultat:
    chemin = Path(nom_ou_chemin)
    if chemin.suffix != ".toml":
        chemin = chemin_zone(str(nom_ou_chemin))
    if not chemin.is_file():
        raise ErreurAtelier(f"zone introuvable : {chemin}")
    brut = tomllib.loads(chemin.read_text(encoding="utf-8"))
    nom = chemin.absolute().parent.name
    paquet = dossier_paquet(chemin)
    paquet.mkdir(parents=True, exist_ok=True)
    date = date or datetime.date.today().strftime("%Y%m%d")
    resultat = Resultat(nom)
    precedente = {}
    if (paquet / "empreinte.toml").is_file():
        precedente = tomllib.loads((paquet / "empreinte.toml").read_text(encoding="utf-8"))
    anciennes = precedente.get("parties", {})
    sources: dict[str, dict] = {}
    reelle = "atelier" in brut
    if reelle:
        atelier = brut["atelier"]
        noms_sources = [(cle, atelier.get(cle)) for cle in ("osm", "ram")]
        if "fonds" in atelier:
            noms_sources += [(f"fonds_{d['source']}", d["source"]) for d in atelier["fonds"]]
        else:
            noms_sources.append(("mnt", atelier.get("mnt")))
        for cle, nom_source in noms_sources:
            if nom_source is None:
                raise ErreurAtelier(f"{chemin} : [atelier] {cle} absent")
            _, source = lire_source(donnees, nom_source)
            sources[cle] = {"titre": source.get("titre", ""), "lien": source.get("lien", ""),
                            "licence": source.get("licence", ""),
                            "date_telechargement": source.get("date_telechargement", ""),
                            "sha256": ",".join(f["sha256"] for f in source.get("fichiers", []))}
        sources_cle = sources if "fonds" in atelier else {k: sources[k] for k in ("osm", "mnt", "ram")}
        extraits_ports = ports_shom.charger(donnees, nom)
        cle_physique = _cle(VERSION_ATELIER, pytheas.__version__,
                            {k: brut.get(k) for k in ("centre", "emprise", "atelier", "verticale")}, sources_cle,
                            extraits_ports.signature() if extraits_ports is not None else [])
        if forcer or (parties is not None and "physique" in parties) or (
                parties is None and (anciennes.get("physique") != cle_physique
                                     or not (paquet / FICHIER_ELEMENTS).is_file()
                                     or not (paquet / FICHIER_BATHYMETRIE).is_file())):
            journal(f"Zone {nom} : partie physique")
            resultat.rapport = construire_physique(brut, paquet, donnees, journal)
            resultat.parties_construites.append("physique")
        cles = {"physique": cle_physique}
    else:
        cles = {}
    enc_externes = []
    if cartes is not None:
        enc_externes = [(c.name, sha256_fichier(c)) for c in chercher_cellules(cartes)]
    entrees_carte = [hashlib.sha256(chemin.read_bytes()).hexdigest()]
    for relatif in (FICHIER_ELEMENTS, FICHIER_BATHYMETRIE, FICHIER_OUVRAGES_SCENE):
        if (paquet / relatif).is_file():
            entrees_carte.append(sha256_fichier(paquet / relatif))
    entrees_carte.append(json.dumps(brut.get("carte", {}), sort_keys=True, ensure_ascii=False))
    cle_carte = _cle(VERSION_ATELIER, pytheas.__version__, entrees_carte, enc_externes)
    publies_precedents = precedente.get("publies", [])
    publies = [p for p in publies_precedents if p.get("role") not in (ROLE_DECOR3D, ROLE_OBJETS3D)]
    publies_decor = [{k: v for k, v in p.items() if k not in ("taille", "sha256")}
                     for p in publies_precedents if p.get("role") == ROLE_DECOR3D]
    publies_objets = [{k: v for k, v in p.items() if k not in ("taille", "sha256")}
                      for p in publies_precedents if p.get("role") == ROLE_OBJETS3D]
    fichiers_carte = [p["chemin"] for p in publies]
    if forcer or (parties is not None and "carte" in parties) or (
            parties is None and (anciennes.get("carte") != cle_carte or not fichiers_carte
                                 or not all((paquet / f).is_file() for f in fichiers_carte)
                                 or "physique" in resultat.parties_construites)):
        journal(f"Zone {nom} : partie carte")
        publies = [{k: v for k, v in p.items() if k not in ("taille", "sha256")}
                   for p in construire_carte(chemin, brut, paquet, date, cartes, journal)]
        resultat.parties_construites.append("carte")
        if opencpn:
            from pytheas.outils import opencpn as outil_opencpn
            try:
                outil_opencpn.main(["--zone", nom])
            except SystemExit:
                pass
            except (OSError, ValueError) as panne:
                journal(f"OpenCPN : fragment non écrit ({panne})")
    else:
        publies = [{k: v for k, v in p.items() if k not in ("taille", "sha256")} for p in publies]
        journal(f"Zone {nom} : partie carte à jour")
    cles["carte"] = cle_carte
    if reelle and "decor" in brut:
        cle_decor = _cle(VERSION_ATELIER, pytheas.__version__, {k: brut.get(k) for k in ("centre", "emprise", "decor",
                                                                                       "verticale")},
                         sha256_fichier(paquet / FICHIER_ELEMENTS) if (paquet / FICHIER_ELEMENTS).is_file() else "",
                         _signature_msfs())
        fichiers_decor = [p["chemin"] for p in publies_decor]
        if forcer or (parties is not None and "decor" in parties) or (
                parties is None and (anciennes.get("decor") != cle_decor or not fichiers_decor
                                     or not all((paquet / f).is_file() for f in fichiers_decor))):
            journal(f"Zone {nom} : partie décor 3D")
            from pytheas.outils import decor3d_zone
            publies_decor = [{k: v for k, v in p.items() if k not in ("taille", "sha256")}
                             for p in decor3d_zone.construire(brut, chemin, paquet, donnees, journal)]
            resultat.parties_construites.append("decor")
        else:
            journal(f"Zone {nom} : partie décor 3D " + ("à jour" if anciennes.get("decor") == cle_decor else
                                                         "à refaire (non demandée : --parties decor)"))
        # Clé gardée seulement si la partie est faite (une partie sautée par --parties reste à refaire).
        cles["decor"] = cle_decor if ("decor" in resultat.parties_construites
                                      or anciennes.get("decor") == cle_decor) else anciennes.get("decor", "")
    # J12 (0.22.0) : marée (constantes harmoniques des ports, atlas des courants de marée) d'une zone à marée
    # harmonique ([maree] modele = "harmonique") : `pytheas.outils.maree_zone`, fichiers du paquet `maree/`.
    section_maree = brut.get("maree", {})
    if section_maree.get("modele") == "harmonique" and section_maree.get("ports"):
        sources_maree = sorted({str(p.get("source", "")) for p in section_maree.get("ports", [])}
                               | {str(a.get("source", "")) for a in section_maree.get("atlas", [])})
        empreintes = []
        for nom_source in sources_maree:
            try:
                _, source = lire_source(donnees, nom_source)
            except ErreurAtelier:
                source = {}
            empreintes.append([nom_source, [f.get("sha256", "") for f in source.get("fichiers", [])]])
        cle_maree = _cle(VERSION_ATELIER, pytheas.__version__, {k: brut.get(k) for k in ("centre", "emprise", "maree")},
                         empreintes)
        if forcer or (parties is not None and "maree" in parties) or (
                parties is None and (anciennes.get("maree") != cle_maree
                                     or not (paquet / "maree" / "constantes.json").is_file())):
            journal(f"Zone {nom} : partie marée")
            from pytheas.outils.maree_zone import construire_partie_maree
            construire_partie_maree(nom, section_maree, paquet, donnees, journal)
            resultat.parties_construites.append("maree")
        else:
            journal(f"Zone {nom} : partie marée à jour")
        cles["maree"] = cle_maree
    # 0.25.0 : constructions posées sur le terrain : partie à part du décor, refaite seule quand la liste ou un modèle change.
    entrees_objets = objets_zone.signature(chemin)
    if entrees_objets or publies_objets:
        cle_objets = _cle(VERSION_ATELIER, pytheas.__version__, {k: brut.get(k) for k in ("centre", "verticale")}, entrees_objets)
        if forcer or (parties is not None and "objets" in parties) or (
                parties is None and (anciennes.get("objets") != cle_objets or not all((paquet / p["chemin"]).is_file() for p in publies_objets))):
            journal(f"Zone {nom} : partie objets")
            try:
                publies_objets = objets_zone.construire(brut, chemin, paquet, journal=journal)
            except objets_zone.ErreurObjets as panne:
                raise ErreurAtelier(str(panne)) from panne
            resultat.parties_construites.append("objets")
        else:
            journal(f"Zone {nom} : partie objets " + ("à jour" if anciennes.get("objets") == cle_objets else
                                                       "à refaire (non demandée : --parties objets)"))
        cles["objets"] = cle_objets if ("objets" in resultat.parties_construites
                                        or anciennes.get("objets") == cle_objets) else anciennes.get("objets", "")
    publies = publies + publies_decor + publies_objets
    globale = ecrire_empreinte(paquet, nom, cles, sources, publies, datetime.datetime.now().isoformat(timespec="seconds"))
    journal(f"Empreinte du paquet : {globale}")
    resultat.fichiers = {p["chemin"]: p for p in publies}
    return resultat


def main(arguments: list[str] | None = None) -> int:
    analyseur = argparse.ArgumentParser(prog="python -m pytheas.outils.construire_zone",
                                        description="Construit le paquet d'une zone (atelier de zones, § 7.3).")
    analyseur.add_argument("--zone", required=True, help="zone de la bibliothèque (calais, essai) ou chemin de zone.toml")
    analyseur.add_argument("--parties", default=None, help=f"parties à refaire, séparées par des virgules ({', '.join(PARTIES)})")
    analyseur.add_argument("--forcer", action="store_true", help="tout reconstruire")
    analyseur.add_argument("--date", default=None, help="date d'édition de la cellule S-57, AAAAMMJJ (défaut : aujourd'hui)")
    analyseur.add_argument("--donnees", type=Path, default=DOSSIER_TELECHARGEMENTS,
                           help="dossier des sources téléchargées (défaut : donnees/telechargements)")
    analyseur.add_argument("--cartes", type=Path, default=DOSSIER_CARTES,
                           help="dossier de cartes ENC ouvertes à convertir aussi (défaut : donnees/cartes)")
    analyseur.add_argument("--sans-opencpn", action="store_true", help="ne pas écrire le fragment d'OpenCPN")
    args = analyseur.parse_args(arguments)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parties = None
    if args.parties:
        parties = [p.strip() for p in args.parties.split(",") if p.strip()]
        inconnues = [p for p in parties if p not in PARTIES]
        if inconnues:
            analyseur.error(f"parties inconnues : {inconnues} (parties : {', '.join(PARTIES)})")
    try:
        construire(args.zone, parties, args.date, args.donnees, args.cartes, args.forcer, not args.sans_opencpn)
    except ErreurAtelier as panne:
        print(f"Atelier de zones : {panne}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

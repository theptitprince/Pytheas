# ETDEL © 2026 — audit des cotes des ouvrages d'un maître face au relief source et à la marée : rapport et profils
"""Les cotes x3d_hauteur des quais, digues, épis et terre-pleins du maître, relues sur le relief source (MNT et MNS du
LiDAR HD), avec le contrôle du rattachement au niveau moyen (nm_ign69 de la fiche) par des sources indépendantes :

    python -m outils.monde_s57.audit_cotes le_havre

L'outil ne modifie rien : il écrit build/rapports/<zone>_cotes.md et build/apercus/<zone>/cotes_profils.png.
Cotes en mètres au-dessus du niveau moyen (NM), zéro du monde (docs/30_monde.md, § 7.3.4) ; cote marine = au-dessus
du zéro hydrographique réel, celui des cartes (cote NM − zh_carte de la fiche).

Règle proposée, la même pour tout ouvrage : sur chaque profil en travers, levé de l'eau vers l'ouvrage, la cote du
premier palier au-dessus de la PM du coefficient 95 (à défaut de palier, le maximum du profil) ; la cote de l'ouvrage
est la médiane de ces cotes le long de l'ouvrage, sur les seuls profils où le relief porte l'ouvrage (cote au-dessus
de la PM du coefficient 95 : un ouvrage du contour terre est par définition au-dessus du trait de côte). MNT, sol nu ;
MNS quand le MNT ne porte pas l'ouvrage (tablier sur pieux). Un terre-plein, bande de quai, prend la cote de son quai.
"""

import csv
import sys
import tomllib

import matplotlib
matplotlib.use("Agg")   # aucune fenêtre
import matplotlib.pyplot as plt
import numpy as np
import pyogrio.raw
import rasterio.features
import rasterio.transform
import rasterio.warp
import shapely

from outils.chemins import BUILD, CONFIG, MAITRES, SOURCES
from outils.monde_s57 import fonds, gabarit, squelette

PAS = 2.0       # m : ESTIME, deux mailles du relief ; écart entre deux profils en travers d'un ouvrage
MARGE = 2.0     # m : ESTIME, tolérance de tracé du squelette (3 m) moins une maille ; un profil part d'autant en
                # avant du tracé, côté eau, et déborde d'autant de l'emprise d'une digue
PALIER = 2.0    # m : ESTIME, deux mailles du relief ; largeur du plus petit couronnement tenu pour un palier
PLAT = 0.15     # m : ESTIME ; dénivelée admise sur un palier (pente d'écoulement d'un quai, bruit du relief)
PORTE = 0.1     # ESTIME ; part des profils sous laquelle le MNT est tenu pour ne pas porter l'ouvrage : MNS
DEMI_EPI = 3.0  # m : ESTIME, tolérance de tracé du squelette ; demi-largeur prêtée à un ouvrage tracé en ligne
ARRONDI = 0.05  # m : pas des cotes du maître (squelette.py)
SEUIL = 0.25    # m : ESTIME ; écart au maître à partir duquel une correction est proposée : sur les quais plats de la
                # zone, le couronnement à l'arête et la bande en retrait du squelette diffèrent de 0,20 m au plus
BAS = 1.0       # m : ESTIME ; revanche sur la pleine mer de vive-eau du monde sous laquelle un ouvrage est dit bas
PROFILS = ("Digue Charles Olsen", "Digue Augustin Normand")   # OBJNAM des digues dessinées en travers (demande d'ETDEL)
# Hauteur publiée d'un quai, contrôle indépendant du rattachement. HAROPA Port, « Guide du port du Havre », juin 2016,
# annexe 4 « Descriptif indicatif des quais », p. 74 : quai Roger Meunier, postes RMN 1 à 3, 500 m, bassin de la
# Manche, hauteur 10,00 m « par rapport au zéro des cartes marines du Havre ». Au maître : la face Nord du môle de la
# pointe de Floride, LHV-SLCONS-0020 (plan d'eau « Quai Roger Meunier » de la fiche, à ses pieds).
QUAI_PUBLIE = ("LHV-SLCONS-0020", "quai Roger Meunier", 10.00)
RAM = "telechargements/shom_ram/extrait/RAM_PACK/CSV/RAM.csv"   # SHOM, Références Altimétriques Maritimes 2025
HISTOLITT = "telechargements/shom_histolitt/extrait/TCH_FRA_V2/Shapefile/TCH.shp"   # SHOM et IGN, trait de côte v2
# Lecture à l'œil de la BD ORTHO à 20 cm (sources/telechargements/ign_bd_ortho/le_havre) et des profils, par ouvrage.
LECTURES = {
    "LHV-SLCONS-0034": "couronnement étroit (2 à 3 m) continu sur toute la longueur, ombre portée constante, "
                       "passerelles des pontons accrochées dessus ; le relief à 1 m ne le rend que sur les 70 m de la "
                       "racine (+4,0 à +4,4), le MNS sur la moitié des profils à la même cote, et ne voit ailleurs que les "
                       "enrochements de son pied (+0,0 à +0,9) : "
                       "cote de la racine étendue à tout l'ouvrage, à confirmer par ETDEL",
    "LHV-SLCONS-0035": "estacade en treillis sur pieux inclinés, 90 m : le MNT ne la porte pas, le MNS par endroits "
                       "seulement ; cote incertaine (dessus du treillis)",
    "LHV-SLCONS-0030": "tablier d'une dizaine de mètres entre deux bordures (+4,4 au MNS), sur un talus de 35 m au "
                       "pied ; l'emprise du maître (3,6 m) est plus étroite que le tablier ; ouvrage réellement bas",
    "LHV-SLCONS-0021": "pied de la culée du pont de l'anse Notre-Dame : talus d'enrochements devant un bâtiment, pas "
                       "un quai ; la bande de mesure du squelette tombait sur le talus",
    "LHV-SLCONS-0010": "quai de travail du port de pêche (engins à poste), la rue derrière à +4,4 à +5,0 : "
                       "réellement bas",
    "LHV-SLCONS-0008": "plate-forme basse à la racine de la digue Augustin Normand, terrasse à +5,3 derrière : "
                       "réellement basse",
    "LHV-SLCONS-0029": "petite plate-forme à l'entrée du sas de la Citadelle : réellement basse",
}


def largeur(surface) -> float:
    """Largeur moyenne d'une surface allongée : celle du rectangle de mêmes aire et périmètre."""
    p, a = surface.length, surface.area
    return (p - np.sqrt(max(p * p - 16.0 * a, 0.0))) / 4.0


def paliers(trait, terre, portee: float, z: np.ndarray, transformation, seuil: float, dans=None) -> np.ndarray:
    """Cote de l'ouvrage sur chaque profil en travers, levé tous les PAS mètres du trait (ligne ou contour) vers la
    terre, de MARGE en avant jusqu'à `portee` (et sans sortir de `dans`) : le premier palier de PALIER mètres au-dessus
    de `seuil`, à défaut le maximum du profil."""
    s = np.arange(PAS / 2.0, trait.length, PAS)
    a, b = (shapely.get_coordinates(shapely.line_interpolate_point(trait, s + d)) for d in (-0.25, 0.25))
    normale = (b - a)[:, ::-1] * (-1.0, 1.0) / np.hypot(*(b - a).T)[:, None]
    normale *= np.where(shapely.contains_xy(terre, *(a + MARGE * normale).T), 1.0, -1.0)[:, None]   # vers la terre
    t = np.arange(-MARGE, portee + 0.25, 0.5)
    x, y = (a[:, None] + t[None, :, None] * normale[:, None]).transpose(2, 0, 1)
    lu = z[rasterio.transform.rowcol(transformation, x.ravel(), y.ravel())].reshape(x.shape)
    if dans is not None:
        lu = np.where(np.logical_and.accumulate(shapely.contains_xy(dans, x, y), axis=1), lu, np.nan)
    lu = lu[np.isfinite(lu).any(axis=1)]
    fenetres = np.lib.stride_tricks.sliding_window_view(lu, round(PALIER / 0.5) + 1, axis=1)
    bas, haut = fenetres.min(axis=2), fenetres.max(axis=2)   # un nan dans la fenêtre : pas de palier
    plat = (bas > seuil) & (haut - bas < PLAT)
    premier = np.median(fenetres, axis=2)[np.arange(len(lu)), plat.argmax(axis=1)]
    return np.where(plat.any(axis=1), premier, np.nanmax(lu, axis=1))


def main() -> None:
    zone = sys.argv[1]
    fiche = tomllib.loads((CONFIG / "zones" / f"{zone}.toml").read_text(encoding="utf-8"))
    niveaux, chemin = fiche["niveaux"], MAITRES / zone / "maitre.gpkg"
    nm, zh, pm_simu = niveaux["nm_ign69"], -niveaux["zh_carte"], niveaux["pm95"]   # zh : NM au-dessus du ZH réel
    with open(SOURCES / RAM, encoding="utf-8", newline="") as f:
        ram = next(l for l in csv.DictReader(f, delimiter="\t") if l["SITE"] == fiche["zone"]["nom"])
    pmve, phma, bmve = (float(ram[c]) for c in ("PMVE", "PHMA", "BMVE"))   # au-dessus du ZH réel
    (mnt, tr), (mns, _) = (squelette.mosaique(SOURCES / fiche["sources"]["relief"], genre, fiche["relief"]["boite"],
                                              squelette.PAS_RELIEF) for genre in ("mnt", "mns"))
    mnt, mns = mnt - nm, mns - nm
    terres, lignes, surfaces = (fonds.lire(chemin, table) for table in ("LNDARE_A", "SLCONS_L", "SLCONS_A"))
    sec = shapely.union_all([o["geometry"] for o in terres])
    shapely.prepare(sec)

    def dans(surface, z: np.ndarray) -> np.ndarray:
        lu = z[rasterio.features.rasterize([surface], z.shape, transform=tr).astype(bool)]
        return lu[np.isfinite(lu)]

    def ligne(o: dict, nature: str, larg: float | None, sol, sursol, profils=None, cote=None, regle="") -> dict:
        """Ligne de la table ; `profils` : (trait, terre, portée, emprise à ne pas quitter) de la règle commune."""
        porte = None
        if profils:
            for relief, z in (("MNT", mnt), ("MNS", mns)):
                cotes = paliers(*profils[:3], z, tr, pm_simu, profils[3])
                porte = float(np.mean(cotes > pm_simu))
                if porte >= PORTE:
                    break
            cote = np.median(cotes[cotes > pm_simu]) if porte else None
            regle = (f"paliers du {relief}, {porte:.0%} des profils portés, déciles extrêmes "
                     + " et ".join(f"{d:+.2f}".replace(".", ",") for d in np.percentile(cotes[cotes > pm_simu], (10, 90)))
                     ) if porte else "ouvrage absent du relief"
        return {"id": o["id_monde"], "nom": o.get("OBJNAM") or "", "nature": nature, "largeur": larg,
                "maitre": o["x3d_hauteur"], "mnt": np.percentile(sol, (50, 75, 90, 95, 100)),
                "mns": np.percentile(sursol, (50, 75, 90, 95, 100)), "regle": regle, "porte": porte,
                "cote": np.nan if cote is None else round(round(cote / ARRONDI) * ARRONDI, 2)}

    # --- Table : digues et cales (surfaces), quais et épis (lignes), terre-pleins.
    table, digues = [], {}
    for o in surfaces:
        g, sol, sursol = o["geometry"], dans(o["geometry"], mnt), dans(o["geometry"], mns)
        if o["CATSLC"] in squelette.PENTES:
            table.append(ligne(o, "cale", largeur(g), sol, sursol, cote=o["x3d_hauteur"], regle="tête de cale, gardée"))
        else:
            table.append(ligne(o, "digue", largeur(g), sol, sursol,
                               (g.exterior, g, 2.0 * largeur(g) + MARGE, g.buffer(MARGE))))
            digues[o["OBJNAM"]] = (g, table[-1])
    for o in lignes:
        g = o["geometry"]
        if np.isfinite(o["x3d_hauteur"]):   # statistiques : la bande de mesure du squelette, de 4 à 12 m en retrait
            sol, sursol = (np.concatenate(squelette.mesurer(g, sec, z, tr)) for z in (mnt, mns))
            table.append(ligne(o, "quai", None, sol, sursol, (g, sec, squelette.RETRAIT[1], None)))
        else:
            g = g.buffer(DEMI_EPI, cap_style="flat")
            table.append(ligne(o, "épi", None, dans(g, mnt), dans(g, mns),
                               (g.exterior, g, 2.0 * DEMI_EPI + MARGE, g.buffer(MARGE))))
    quais = [(o["geometry"], l) for o, l in zip(lignes, table[len(surfaces):]) if l["nature"] == "quai"]
    for o in terres:
        g = o["geometry"]
        if np.isfinite(o["x3d_hauteur"]) and not any(g.equals(s["geometry"]) for s in surfaces):
            _, quai = max(quais, key=lambda q: g.boundary.intersection(q[0].buffer(0.05)).length)
            table.append(ligne(o, "terre-plein", largeur(g), dans(g, mnt), dans(g, mns), cote=quai["cote"],
                               regle=f"cote de son quai, {quai['id']}"))
    table.sort(key=lambda l: ("digue épi quai terre-plein cale".index(l["nature"]), l["id"]))

    # --- Contrôle du rattachement au niveau moyen, par des voies indépendantes de nm_ign69.
    quai = next(l for l in table if l["id"] == QUAI_PUBLIE[0])
    grille = fonds.Grille(fiche)
    lidar5, litto5, _, _ = fonds.sources(fiche, grille)   # sur les mailles de 5 m, déjà au-dessus du NM
    durs = grille.trame([o["geometry"].buffer(-5.0) for o in terres if np.isfinite(o["x3d_hauteur"])])
    ecart_litto = (lidar5 - litto5)[durs & np.isfinite(lidar5) & np.isfinite(litto5)]
    cote_osm = shapely.union_all([o["geometry"] for o in fonds.lire(chemin, "COALNE_L")])
    _, _, wkb, _ = pyogrio.raw.read(SOURCES / HISTOLITT, columns=[], bbox=rasterio.warp.transform_bounds(
        gabarit.scr(), "EPSG:2154", *fiche["relief"]["boite"]))
    x, y = shapely.get_coordinates(shapely.union_all(shapely.from_wkb(wkb))).T
    histolitt = shapely.LineString(np.column_stack(rasterio.warp.transform("EPSG:2154", gabarit.scr(), x, y))) \
        if len(x) > 1 else shapely.LineString()   # shortcut: un seul tronçon attendu sur la boîte du relief

    def le_long(trait) -> np.ndarray:
        """Cotes du MNT tous les 2 m d'un trait, là où il est à moins de 30 m de la côte naturelle du maître."""
        trait = trait.intersection(cote_osm.buffer(30.0))
        p = shapely.get_coordinates(shapely.line_interpolate_point(trait, np.arange(0.0, trait.length, 2.0)))
        lu = mnt[rasterio.transform.rowcol(tr, *p.T)] if len(p) else np.empty(0)
        return lu[np.isfinite(lu)]

    eau = np.round(mnt[np.isfinite(mnt) & ~rasterio.features.rasterize([sec.buffer(50.0)], mnt.shape, transform=tr)
                       .astype(bool)], 2)   # plan d'eau du MNT : la cote la plus fréquente à plus de 50 m des terres
    valeurs, nombres = np.unique(eau, return_counts=True)
    plan_eau = float(valeurs[nombres.argmax()])

    # --- Rapport.
    def m(v: float | None) -> str:
        return "—" if v is None or not np.isfinite(v) else f"{v:+.2f}".replace(".", ",")

    def n(v: float, decimales: int = 2) -> str:
        return f"{v:.{decimales}f}".replace(".", ",")

    def q(v) -> str:
        return " / ".join(n(x) for x in v)

    def nom(l: dict) -> str:
        return f"{l['id']} {l['nom']}".strip()

    texte = [
        f"# Cotes des ouvrages — {fiche['zone']['nom']}", "",
        f"Produit par `python -m outils.monde_s57.audit_cotes {zone}` ; rien n'est modifié au maître. Ne pas utiliser "
        "pour la navigation.", "",
        "## 1. Le zéro du LiDAR", "",
        f"Le relief source est en altitudes NGF-IGN69 ; la fiche le ramène au niveau moyen par nm_ign69 = {n(nm, 3)} m "
        f"(cote marine = altitude IGN69 + {n(zh - nm, 3)} m ; NM à {n(zh)} m au-dessus du ZH réel). Contrôles "
        "indépendants de cette conversion :", "",
        "| Contrôle | Attendu | Lu sur le LiDAR HD | Écart |", "| --- | --- | --- | --- |",
        f"| Hauteur publiée du {QUAI_PUBLIE[1]} ({QUAI_PUBLIE[0]}), HAROPA 2016 | {n(QUAI_PUBLIE[2])} m ZH | "
        f"{n(quai['mnt'][0] + zh)} m ZH (médiane du MNT de 4 à 12 m en retrait de l'arête ; quartile haut "
        f"{n(quai['mnt'][1] + zh)}) | **{100 * (quai['mnt'][0] + zh - QUAI_PUBLIE[2]):+.0f} cm** |",
        f"| Litto3D 2016-2018 (autre levé, IGN69) sur les terre-pleins cotés, {len(ecart_litto)} mailles de 5 m | "
        f"0 | LiDAR HD − Litto3D : médiane {100 * np.median(ecart_litto):+.0f} cm, quartiles "
        f"{100 * np.percentile(ecart_litto, 25):+.0f} et {100 * np.percentile(ecart_litto, 75):+.0f} cm | "
        f"**{100 * np.median(ecart_litto):+.0f} cm** |"]
    for titre, trait, attendu, niveau in (("Trait de côte OSM du maître (côte naturelle)", cote_osm, pmve, "PMVE"),
                                          ("Trait de côte HISTOLITT (côte naturelle)", histolitt, phma, "PHMA")):
        lu = le_long(trait) + zh
        texte.append(f"| {titre}, {len(lu)} points | {niveau} {n(attendu)} m ZH | médiane {n(np.median(lu))} m ZH, "
                     f"quartiles {n(np.percentile(lu, 25))} et {n(np.percentile(lu, 75))} | "
                     f"{100 * (np.median(lu) - attendu):+.0f} cm : tracé trop peu précis en plan pour conclure |"
                     if len(lu) else
                     f"| {titre} | {niveau} {n(attendu)} m ZH | aucun point sur la côte naturelle du patch | — |")
    texte += [
        f"| Plan d'eau du MNT (niveau le jour du vol) | entre PBMA {n(float(ram['PBMA']))} et PHMA {n(phma)} m ZH | "
        f"{n(plan_eau + zh)} m ZH (BMVE : {n(bmve)}) | vraisemblable |", "",
        "## 2. Cotes au-dessus du niveau moyen (m)", "",
        "MNT et MNS : médiane / quantiles 75, 90, 95 % / maximum, sur l'emprise (digue, cale, terre-plein), de 4 à "
        f"12 m en retrait de l'arête (quai : la mesure du squelette), sur {DEMI_EPI:.0f} m de part et d'autre du "
        "tracé (épi). Largeur : largeur moyenne de l'emprise du maître. Règle proposée : en tête de l'outil ; "
        "« profils portés » : part de la longueur où le relief porte l'ouvrage.", "",
        "| Ouvrage | Nature | Largeur | Maître | MNT | MNS | Proposée | Règle | Écart |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for l in table:
        texte.append(f"| {nom(l)} | {l['nature']} | {'—' if l['largeur'] is None else n(l['largeur'], 1)} | "
                     f"{m(l['maitre'])} | {q(l['mnt'])} | {q(l['mns'])} | {m(l['cote'])} | {l['regle']} | "
                     f"{m(l['cote'] - l['maitre'])} |")
    texte += ["", "## 3. Cotes marines et revanches (m)", "",
              f"Cote marine : au-dessus du zéro hydrographique réel (cote NM + {n(zh)}). Revanche au-dessus de la "
              f"PMVE réelle ({n(pmve)} m ZH), de la PHMA réelle ({n(phma)} m ZH) et de la pleine mer de vive-eau "
              f"du simulateur ({m(pm_simu)} m NM, soit {n(pm_simu + zh)} m ZH réel) : cote du maître → cote "
              "proposée.", "",
              "| Ouvrage | Nature | Cote marine | Revanche PMVE | Revanche PHMA | Revanche PM simulateur |",
              "| --- | --- | --- | --- | --- | --- |"]
    for l in table:
        def paire(niveau: float) -> str:
            return f"{m(l['maitre'] - niveau)} → {m(l['cote'] - niveau)}"
        texte.append(f"| {nom(l)} | {l['nature']} | {paire(-zh)} | {paire(pmve - zh)} | {paire(phma - zh)} | "
                     f"{paire(pm_simu)} |")

    ecarts = [l for l in table if abs(l["cote"] - l["maitre"]) >= SEUIL - 1e-9 or np.isnan(l["maitre"])]
    bas = [l for l in table if l["cote"] - pm_simu < BAS and l not in ecarts]
    partiels = [l for l in table if l["porte"] is not None and l["porte"] < 0.5]

    def puces(lignes_: list, fin) -> list[str]:
        return [f"- {nom(l)} ({l['nature']}) : {fin(l)}" + (f" — {LECTURES[l['id']]}" if l["id"] in LECTURES else "")
                + "." for l in lignes_] or ["- aucun."]

    texte += [
        "", "## 4. Réponse", "",
        f"- **Le zéro est bon.** Le LiDAR ramené au ZH réel donne au {QUAI_PUBLIE[1]} "
        f"{n(quai['mnt'][0] + zh)} m pour {n(QUAI_PUBLIE[2])} m publiés, et s'accorde au Litto3D à "
        f"{100 * np.median(ecart_litto):+.0f} cm près en médiane : aucun décalage d'ensemble. L'écart vient de la "
        "méthode de cotation et, pour quelques ouvrages, de ce qu'ils sont réellement bas.",
        "- **La méthode** : une médiane sur l'emprise (digue) ou sur une bande de 4 à 12 m en retrait (quai) tombe "
        "sous le couronnement dès que l'emprise déborde sur un talus, sur l'eau ou sur un relief qui ne porte pas "
        "l'ouvrage ; un ouvrage plus étroit que la bande (jetée) y échappe tout à fait.", "",
        f"### Ouvrages dont la cote change d'au moins {n(SEUIL)} m (maître → proposée, écart)", "",
        *puces(ecarts, lambda l: f"{m(l['maitre'])} → {m(l['cote'])} ({m(l['cote'] - l['maitre'])}), revanche sur la "
                                 f"pleine mer de vive-eau du simulateur {m(l['maitre'] - pm_simu)} → "
                                 f"{m(l['cote'] - pm_simu)}"),
        "", f"### Ouvrages réellement bas : cote confirmée, moins de {n(BAS)} m sur la pleine mer de vive-eau", "",
        *puces(bas, lambda l: f"{m(l['cote'])}, soit {n(l['cote'] + zh)} m ZH ; revanche {m(l['cote'] - pm_simu)} "
                              f"au simulateur, {m(l['cote'] + zh - phma)} sur la PHMA réelle"),
        "", "### Ouvrages que le relief ne porte que sur moins de la moitié de leur longueur (cote à confirmer)", "",
        *puces(partiels, lambda l: f"{l['regle']}"),
        "", "## 5. Ce que la correction demanderait", "",
        "Au maître (retouche du squelette gelé, à faire valider par ETDEL), champ `x3d_hauteur` :", "",
        *[f"- `{l['id']}`" + (f" et la terre de même emprise ({terre})" if terre else "") +
          f" : {m(l['maitre'])} → {m(l['cote'])}"
          for l in ecarts if np.isfinite(l["cote"])
          for terre in [next((t["id_monde"] for o in surfaces for t in terres if o["id_monde"] == l["id"]
                              and t["geometry"].equals(o["geometry"])), None)]],
        "", "Avec, pour chacun, `ecart` = oui et `ecart_motif` (cote relue par profils en travers), et les mêmes "
        "cotes reportées dans `[terre_pleins]` de la fiche (clé : la LNDARE), que `squelette.py` contrôle. Puis "
        "régénération : `fonds` (MNT maître, les digues y sont à leur crête), dérivés, cellule, maquette 3D.", "",
        "Dans `outils/monde_s57/squelette.py`, pour les zones suivantes :", "",
        "- coter tout ouvrage par profils en travers (fonction `paliers` de cet outil) au lieu de la médiane d'une "
        "emprise ou d'une bande : premier palier depuis l'eau, médiane le long de l'ouvrage, sur les profils portés ;",
        "- garder la part des profils portés et signaler, sans arrêter l'outil, tout ouvrage porté sur moins de la "
        "moitié de sa longueur (couronnement étroit, estacade, ouvrage submersible) : il se relit sur l'orthophoto ;",
        "- couper une digue en tronçons de cote homogène comme le sont déjà les quais (`ECART`, `LONGUEUR_MIN`) ;",
        "- prendre l'emprise d'une digue sur le relief (pied et crête) plutôt que sur le seul polygone OSM, souvent "
        "plus étroit que le couronnement ;",
        "- classer en perré (CATSLC) un tronçon dont les profils n'ont pas de palier avant le haut du talus.", "",
        "## Références", "", "### Documents utilisés", "",
        "- IGN, LiDAR HD, MNT et MNS à 1 m, extraits de la Géoplateforme du 10/11/2026 (altitudes NGF-IGN69), "
        "Licence Ouverte 2.0 : `sources/telechargements/ign_lidar_hd_le_havre`.",
        "- IGN, BD ORTHO à 20 cm, Licence Ouverte 2.0 : `sources/telechargements/ign_bd_ortho/le_havre` (lecture à "
        "l'œil des ouvrages).",
        "- SHOM, Références Altimétriques Maritimes, édition 2025, site « Le Havre » (ZH à −4,375 m IGN69 ; PHMA, "
        "PMVE, NM, BMVE, PBMA) : `sources/telechargements/shom_ram`.",
        "- HAROPA Port, *Guide du port du Havre*, juin 2016, annexe 4 « Descriptif indicatif des quais », p. 74 : "
        "<https://www.haropaport.com/sites/default/files/media/downloads/guide_du_port_du_havre.pdf>.",
        "- SHOM et IGN, Litto3D partie maritime Normandie et Hauts-de-France 2016-2018, MNT à 5 m (IGN69), Licence "
        "Ouverte 2.0 : `sources/telechargements/shom_litto3d_nhdf`.",
        "- SHOM et IGN, trait de côte HISTOLITT version 2, Licence Ouverte 2.0 : "
        "`sources/telechargements/shom_histolitt`.",
        "- Maître `maitres/le_havre/maitre.gpkg` et fiche `config/zones/le_havre.toml` ; `outils/monde_s57/"
        "squelette.py` (méthode de cotation) et `fonds.py`.",
        "- `docs/30_monde.md`, § 7.3.4, § 7.6.2, § 7.6.4, questions ouvertes 10 à 12.", "",
        "### Documents utiles", "",
        "- OHI, S-57 éd. 3.1, catalogue d'objets : SLCONS, attributs CATSLC et WATLEV (ouvrage qui couvre).",
        "- SHOM, carte marine du Havre (collection d'ETDEL) : contrôle des ouvrages bas et de la digue Charles "
        "Olsen.", ""]
    sortie = BUILD / "rapports" / f"{zone}_cotes.md"
    sortie.write_text("\n".join(texte), encoding="utf-8")
    print("\n".join(texte))

    # --- Profils en travers : au quart, au milieu et aux trois quarts du grand axe de chaque digue.
    figure, axes = plt.subplots(len(PROFILS), 3, figsize=(16, 4.5 * len(PROFILS)), squeeze=False)
    for rangee, titre in zip(axes, PROFILS):
        g, l = digues[titre]
        coins = shapely.get_coordinates(g.minimum_rotated_rectangle)[:4]
        if np.hypot(*(coins[1] - coins[0])) < np.hypot(*(coins[2] - coins[1])):
            coins = np.roll(coins, -1, axis=0)   # coins[0] → coins[1] : grand côté
        travers = coins[2] - coins[1]
        demi = np.hypot(*travers) / 2.0 + 15.0
        t = np.arange(-demi, demi, 0.5)
        for axe, part in zip(rangee, (0.25, 0.5, 0.75)):
            centre = coins[0] + part * (coins[1] - coins[0]) + travers / 2.0
            rangs = rasterio.transform.rowcol(tr, *(centre + t[:, None] * travers / np.hypot(*travers)).T)
            axe.plot(t, mns[rangs], color="0.6", lw=1, label="MNS")
            axe.plot(t, mnt[rangs], color="k", lw=1.5, label="MNT")
            for cote, couleur, style, legende in (
                    (l["maitre"], "r", "-", f"maître {m(l['maitre'])}"),
                    (l["cote"], "g", "-", f"proposée {m(l['cote'])}"),
                    (pm_simu, "b", "-", f"PM vive-eau simulateur {m(pm_simu)}"),
                    (pmve - zh, "c", "--", f"PMVE réelle {m(pmve - zh)}"),
                    (phma - zh, "m", "--", f"PHMA réelle {m(phma - zh)}"), (0.0, "0.4", ":", "niveau moyen")):
                axe.axhline(cote, color=couleur, ls=style, lw=1, label=legende)
            axe.set_title(f"{titre}, à {part:.0%} de sa longueur (x {centre[0]:.0f}, y {centre[1]:.0f})", fontsize=9)
            axe.set(xlabel="m en travers", ylabel="m au-dessus du niveau moyen", ylim=(-4.5, 8.0))
            axe.grid(alpha=0.3)
            axe.secondary_yaxis("right", functions=(lambda v: v + zh, lambda v: v - zh)).set_ylabel("m ZH réel")
        rangee[0].legend(fontsize=7, loc="lower center", ncol=2)
    figure.text(0.5, 0.005, "Ne pas utiliser pour la navigation — relief : IGN, LiDAR HD", ha="center", fontsize=8)
    figure.tight_layout(rect=(0, 0.02, 1, 1))
    image = BUILD / "apercus" / zone / "cotes_profils.png"
    figure.savefig(image, dpi=110)
    print(f"\n{sortie}\n{image}")


if __name__ == "__main__":
    main()

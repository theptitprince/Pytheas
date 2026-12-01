# ETDEL © 2026 — marée des cours d'eau et plans d'eau du monde : maree/fleuves.json (Seine) et maree/plans_eau.json
"""Cours d'eau à marée et plans d'eau à régime propre (docs/30_monde.md, § 7.5.2, § 7.6.6, § 7.7.1 et § 7.12.1 ;
docs/10_physique.md, § 5.8), au format lu par Pytheas (`pytheas/commun/maree.py`, `Fleuve.depuis_dict` ;
`pytheas/serveur/environnement/maree_monde.py`) :

    python -m outils.monde_socle.maree_cours_eau [--controle]

Sorties, dans maree/ : fleuves.json et plans_eau.json (ce dernier livré à la racine du monde par donnees_moteur --monde).
Deux passes donnent les mêmes octets. --controle : contrôles d'acceptation et images (captures\\maree_seine\\).

**Seine, partie simulée.** De l'embouchure jusqu'au bout de l'eau du fleuve dans les fenêtres de base de
config/monde.toml dont la fiche porte [eau].seine et ne classe pas la Seine en décor ([eau.classement.seine].regime ;
défaut « simule ») : une fenêtre neuve vers l'amont allonge la partie simulée sans changer l'outil. Aujourd'hui le bord
Est de base_seine_aval, 0,703125° E, bord Est de la tuile 9/256/174 (classement des cours d'eau, commentaire de
[eau.classement.seine] de base.toml, chantier/3D, 21/11/2026). Les autres cours d'eau classés simulés n'ont ni
marégraphe ni nœud : ils suivent la grille (autres_simules, listés à chaque lancement).
- Axe : waterway=river « La Seine » d'OSM (extrait Geofabrik de haute Normandie, [seine].osm), plus court chemin du bout
  aval (Honfleur) au barrage de Poses (OSM way/97872396, waterway=dam), prolongé en ligne droite jusqu'au premier nœud,
  en mer (EMBOUCHURE). Nœuds tous les PAS_NOEUD le long de l'axe et à chaque station, de l'embouchure à la limite ;
  un segment où la phase d'un terme saute de plus de PHASE_RAFFINEMENT, à un coefficient de 20 à 120, est recoupé
  (au raccord de la grille et du fleuve : le courant de la grille et celui de la continuité n'ont pas la même phase).
- Hauteur : sur chaque station Hub'Eau de HAROPA (maree_fleuve.HUBEAU, zéro = cote marine du Havre) et sur les deux
  journées de JOURNEES, moindres carrés sur deux cycles de 12 h 25 : constante, pente et onde de 24 h 50 (surcote lente,
  inégalité diurne, écartées) et les rangs 1 à 6. Origine des temps : chaque journée est calée sur la grille VE/ME au
  marégraphe de Le Havre embouchure (en mer, grille valable) : décalage qui met la phase de la fondamentale observée sur
  celle de la grille, au coefficient de la grille qui en redonne l'amplitude (ESTIME ; continuité du raccord à la mer).
  Rang 0 : niveau moyen de la station moins celui de Le Havre embouchure le même jour (surcote et zéro communs ôtés ;
  la grille vaut 0 m NM en mer). Les deux journées sont ramenées aux coefficients 45 et 95 par l'interpolation linéaire
  du § 7.7.2 sur les amplitudes complexes. Entre deux points de calage (premier nœud aux valeurs de la grille, stations
  ajustées), rang 0 linéaire, rangs suivants en amplitude et en phase à part, comme le moteur. La station ECARTEE n'entre
  pas dans l'ajustement : elle sert au contrôle. En amont de la dernière station (Duclair) jusqu'à Poses, hors du monde,
  pour le volume seulement : amplitudes décroissant linéairement jusqu'à 0 au barrage, phase prolongée à la pente du
  dernier intervalle (ESTIME).
- Courant le long de l'axe, par continuité (ESTIME) : débit à une section = variation du volume en amont de la section,
  jusqu'à Poses, moins le débit du fleuve (positif vers l'amont). Volume par bandes de BANDE le long de l'axe : dans le
  monde, mailles des fonds de 25 m (fonds_25 des tuiles de niveau 9 de build/monde) du couloir (eau OSM du fleuve, et à
  l'aval de la fermeture du trait de côte, LARGEUR_ESTUAIRE de part et d'autre de l'axe) sous la PM95 du lieu, mouillées
  selon le niveau (estran compris) ; hors du monde, surfaces d'eau OSM du fleuve (natural=water que l'axe traverse),
  berges verticales. Vitesse = débit / section mouillée, la section étant le volume d'eau de la bande du nœud divisé par
  sa longueur. Le premier nœud prend le courant de la grille, projeté sur l'axe.
- demi_largeur_m : distance de la maille du couloir la plus éloignée parmi celles dont le segment le plus proche
  touche le nœud (segments entre nœuds, comme le moteur), plus MARGE_COULOIR : toute l'eau du fleuve dans le couloir.

**Plans d'eau** (plans_eau.json, format 1, Lambert Manche) :
- [[plans_eau]] et [[portes]] des fiches des maîtres du monde : régime, niveau, zone (union du prolongement) ; écluse :
  `porte` = milieu de la porte mer la plus proche par le graphe des portes (porte_mer) ;
- [eau].biefs des fiches de base du monde (canal de Caen à la mer), hors ceux qui portent `plan` (tenus par le plan
  d'un maître : canal de Tancarville, HBF-PLANS-0001) : surfaces de base_terre.biefs_de unies d'une fiche à
  l'autre, niveau fixe = niveau_ign69 moins le niveau moyen en IGN69 au centre du bief (base_fonds.niveau_moyen, le même
  que pour le fond du bief) ;
- masques de courant (FACTEUR_MASQUE, bordure BORDURE_MASQUE) : eau des maîtres d'une zone fine qui est à terre dans
  les fenêtres de base de la zone (la base ignore les ports, § 7.5.2 : son trait de côte passe au large des ouvrages,
  et la grille de 1 500 m n'y porte que le courant du large prolongé), hors des plans d'eau et du couloir des cours
  d'eau simulés : bassins, avant-ports et darses à l'abri des digues (ESTIME) ;
- `portes` (clé facultative, lue par les moteurs récents) : portes des fiches, triées par id (id, nom, segment, entre, mats [x, y, z] (z : sommet du mât, m NM), mats_espacement (m) ;
  sur les écluses navigables : cabine, epaisseur en m, dessus en m NM, cote du bajoyer).
"""

import argparse
import heapq
import json
import tomllib

import numpy as np
import pyogrio.raw
import shapely

from maree import evaluation
from outils.chemins import BUILD, CONFIG, MAITRES, RACINE, SOURCES
from outils.monde_3d import pyramide
from outils.monde_socle import base_fonds, base_terre
from outils.monde_socle import maree_fleuve as mf
from pytheas.commun import geo

DOSSIER = RACINE / "maree"
PERIODE = 44700.0                       # s : 12 h 25 (§ 7.7.1)
OMEGA = 2 * np.pi / PERIODE
RANGS = np.arange(7)                    # rang 0 (niveau moyen, courant moyen) et rangs 1 à 6 (contrat maree_fleuves)
COEFFICIENTS = {"ME": 45.0, "VE": 95.0}
# Stations Hub'Eau de HAROPA (codes) : celles de maree_fleuve, et en amont jusqu'à Duclair (même téléchargement, #9).
STATIONS = mf.STATIONS | {"Heurteauville": "H510012001", "Le Mesnil-sous-Jumièges": "H510011001",
                          "Duclair": "H505104001"}
ECARTEE = "Aizier"                      # station de contrôle, hors de l'ajustement, entre Saint-Léonard et Vatteville
# Journées (début UTC de deux cycles, 24 h 50), choisies le 21/11/2026 dans la série Hub'Eau du 21/10 au 20/11/2026 :
# - coefficients du SHOM à Brest lus sur https://maree.info/82/coefficients?d=20261001 et ?d=20261101 (21/11/2026) :
#   les deux marées de la journée sont celles des PM de Le Havre embouchure qu'elle contient, PM de Brest 5 h plus tôt
#   (calage ci-dessous) : 26/10 : 95 et 98 (sommet de vives-eaux ; 27/10 : 99 et 100) ; 02/11 au soir 47, 03/11 48
#   (creux de mortes-eaux ; la journée du 02/11 après midi, 47 et 47, a une part lente de 27 cm à Le Havre embouchure,
#   contre 14 cm le 03/11) ;
# - débit du fleuve : source « hubeau_debit_vernon » du registre, Hub'Eau Hydrométrie, débit moyen journalier (QmnJ) de La Seine à Vernon (H3200001, station
#   débitmétrique H320000104), https://hubeau.eaufrance.fr/api/v2/hydrometrie/obs_elab?code_entite=H3200001&
#   grandeur_hydro_elab=QmnJ, lu le 21/11/2026 : 26/10 190,492 m³/s (bonne, pré-validée), 02/11 137,584 m³/s (non
#   qualifiée, corrigée), 03/11 139,498 m³/s (idem) ; La Seine à Poses (H3220110) n'a pas de débit au service. Les affluents entre Vernon et la
#   section (Eure, Andelle, Austreberthe…) ne sont pas comptés (ESTIME, quelques dizaines de m³/s).
JOURNEES = {"VE": {"debut": "2026-10-26T00:00:00", "shom": (95, 98), "debit": 190.492},
            "ME": {"debut": "2026-11-03T00:00:00", "shom": (47, 48), "debit": 139.498}}
# Une journée garde au moins la moitié des mesures de 5 min et aucun trou de plus de TROU_SERIE (Duclair le 26/10 :
# 175 mesures sur 298, trous d'une heure au plus ; le 02/11 avant midi, trou de 4 h 45 à toutes les stations, écarté).
TROU_SERIE = 2 * 3600.0
BARRAGE = (49.309116, 1.235401)          # ° : barrage de Poses, centre de OSM way/97872396 (extrait du 02/11/2026)
# Premier nœud, en mer : dernier point de la grille VE/ME le long du chenal où le courant est celui du produit
# Copernicus (fondamentale de 0,45 à 0,50 m/s de 603 à 606 km Est ; il tombe à 0 vers 613 km, terre prolongée,
# mesuré le 21/11/2026) ; Le Havre embouchure (604 659 / 465 671) est à 1,4 km. ESTIME.
EMBOUCHURE = (606000.0, 465800.0)
TROU = 3000.0                           # m : plus grand trou de l'axe OSM comblé en ligne droite (Rouen : 2,3 km)
PAS_NOEUD = 1000.0                      # m : ESTIME ; au plus 90° de phase entre nœuds (contrat), vérifié par raffiner
PHASE_RAFFINEMENT = np.radians(60.0)    # écart de phase visé entre nœuds voisins (contrat : 90° ; ESTIME, marge)
AMPLITUDE_PHASE = 0.01                  # m, m/s : seuil du contrat (pytheas/commun/maree.py, AMPLITUDE_PHASE)
COEFFICIENTS_CONTROLE = np.arange(20.0, 120.1, 1.0)   # § 7.7.2 : 20 à 120
BANDE = 250.0                           # m : bandes du volume le long de l'axe (ESTIME, dix mailles de 25 m)
LARGEUR_ESTUAIRE = 1500.0               # m : demi-largeur du couloir à l'aval de la fermeture du trait de côte (ESTIME :
#                                         la Seine endiguée et ses vasières, entre la digue Nord et la rive de Honfleur)
FERMETURE = 0.3642                      # ° E : le trait de côte OSM ferme le fleuve ([seine] de region_manche.toml)
MARGE_COULOIR = 50.0                    # m : ESTIME, deux mailles de 25 m
PAS_TAU = 60.0                          # s : échantillonnage du cycle pour le courant et les extrêmes
SECTION_MIN = 50.0                      # m² : plancher de la section mouillée (ESTIME ; jamais atteint au 21/11/2026)
NM_HUBEAU = 5.03                        # m : NM de Honfleur au-dessus du ZH (RAM 2025) : zéro Hub'Eau → NM, images seules
FACTEUR_MASQUE = 0.0                    # ESTIME : courant de marée éteint dans les bassins et derrière les digues
BORDURE_MASQUE = 100.0                  # m : ESTIME, raccord linéaire du masque
AIRE_MASQUE = 5000.0                    # m² : ESTIME, plus petit bassin masqué
CAPTURES = next(p for p in RACINE.parents if (p / "captures").is_dir()) / "captures" / "maree_seine"


# --- Lecture

def fiche(nom: str) -> dict:
    return tomllib.loads((CONFIG / "zones" / f"{nom}.toml").read_text(encoding="utf-8"))


def monde() -> dict:
    return pyramide.lire_monde()


def bases() -> list[str]:
    return sorted({b for z in monde()["zones"] for b in z["base"]})


def maitres() -> list[str]:
    m = monde()
    return sorted({n for z in m["zones"] for n in z["maitres"]}, key=lambda n: m["maitres"][n])


def lambert(lon, lat) -> np.ndarray:
    return np.column_stack(geo.geo_vers_monde(np.asarray(lat, float), np.asarray(lon, float)))


def osm(couche: str, ou: str, boite) -> list[tuple[dict, shapely.Geometry]]:
    seine = tomllib.loads((CONFIG / "region_manche.toml").read_text(encoding="utf-8"))["seine"]
    meta, _, wkb, valeurs = pyogrio.raw.read(SOURCES / seine["osm"], layer=couche, where=ou, bbox=boite)
    return [(dict(zip(meta["fields"], v)), shapely.from_wkb(w)) for w, *v in zip(wkb, *valeurs)]


def axe() -> tuple[shapely.LineString, float]:
    """Axe de la Seine en Lambert Manche, de EMBOUCHURE à Poses, et abscisse du barrage (m)."""
    morceaux = [g for _, g in osm("lines", "waterway = 'river' AND name = 'La Seine'", (0.1, 49.2, 1.3, 49.6))]
    reseau = [shapely.transform(g, lambda p: lambert(p[:, 0], p[:, 1]))
              for g in shapely.get_parts(shapely.line_merge(shapely.node(shapely.union_all(morceaux))))]
    voisins: dict = {}
    for k, ligne in enumerate(reseau):
        a, b = ligne.coords[0], ligne.coords[-1]
        voisins.setdefault(a, []).append((ligne.length, b, k, False))
        voisins.setdefault(b, []).append((ligne.length, a, k, True))
    # Trous de l'axe OSM (à Rouen, 2,3 km sans voie nommée « La Seine » dans l'extrait) : bouts à moins de TROU reliés
    # en ligne droite (k = None).
    bouts = list(voisins)
    for i, p in enumerate(bouts):
        for q in bouts[i + 1:]:
            d = float(np.hypot(p[0] - q[0], p[1] - q[1]))
            if 0 < d < TROU:
                voisins[p].append((d, q, None, False))
                voisins[q].append((d, p, None, False))
    depart = min(voisins, key=lambda p: p[0])                       # bout aval : le plus à l'ouest (Honfleur)
    barrage = lambert([BARRAGE[1]], [BARRAGE[0]])[0]
    arrivee = min(voisins, key=lambda p: (p[0] - barrage[0]) ** 2 + (p[1] - barrage[1]) ** 2)
    file, vus, rang = [(0.0, 0, depart, [])], set(), 0
    while file:                                                     # plus court chemin (Dijkstra) sur les morceaux
        d, _, p, chemin = heapq.heappop(file)
        if p == arrivee:
            break
        if p in vus:
            continue
        vus.add(p)
        for longueur, q, k, inverse in voisins[p]:
            if q not in vus:
                rang += 1
                heapq.heappush(file, (d + longueur, rang, q, chemin + [(k, inverse, q)]))
    assert p == arrivee, "axe de la Seine : pas de chemin jusqu'au barrage de Poses"
    coords = [depart]
    for k, inverse, q in chemin:
        c = [q] if k is None else list(reseau[k].coords)[::-1 if inverse else 1]
        coords += c[1:] if k is not None else c
    ligne = shapely.LineString(np.vstack([EMBOUCHURE, coords]))
    return ligne, ligne.project(shapely.Point(barrage))


def tangente(xy: np.ndarray) -> np.ndarray:
    """Tangente unitaire aux nœuds, comme le moteur (Fleuve) : moyenne des deux segments voisins."""
    seg = np.diff(xy, axis=0)
    seg /= np.hypot(*seg.T)[:, None]
    t = np.vstack([seg[:1], seg[:-1] + seg[1:], seg[-1:]])
    return t / np.hypot(*t.T)[:, None]


def limite_simulee(ligne) -> float:
    """Abscisse du bout amont de la partie simulée : dernier point de l'axe dans une fenêtre de base qui porte la Seine
    simulée ([eau].seine, [eau.classement.seine].regime ≠ « decor »)."""
    fenetres = [shapely.Polygon(f["emprise"]["contour"]) for f in map(fiche, bases())
                if f.get("eau", {}).get("seine")
                and f["eau"].get("classement", {}).get("seine", {}).get("regime", "simule") != "decor"]
    dedans = shapely.intersection(ligne, shapely.union_all(fenetres))
    return max(ligne.project(shapely.Point(p)) for p in shapely.get_coordinates(dedans))


def autres_simules() -> list[str]:
    """Cours d'eau autres que la Seine classés simulés ([eau.classement.<nom>].regime == « simule » des fiches de base du
    monde) : sans marégraphe ni nœud, ils suivent la grille ; listés au compte rendu de l'outil."""
    return sorted({nom for f in map(fiche, bases()) for nom, c in f.get("eau", {}).get("classement", {}).items()
                   if nom != "seine" and c.get("regime") == "simule"})


# --- Ajustement des stations

def ajuster(t: np.ndarray, h: np.ndarray, t0: float) -> tuple[np.ndarray, float, int, np.ndarray]:
    """Amplitudes B[k] (k = 0 à 6, origine t0) sur [t0, t0 + 2 cycles] : moindres carrés avec pente et onde de 24 h 50 ;
    résidu quadratique moyen (m), nombre de mesures et coefficients de la part lente écartée (lente())."""
    m = (t >= t0) & (t < t0 + 2 * PERIODE)
    tt, hh = t[m] - t0, h[m]
    trou = np.diff(np.concatenate([[0.0], tt, [2 * PERIODE]])).max()
    assert m.sum() > 0.5 * 2 * PERIODE / 300 and trou <= TROU_SERIE, f"journée incomplète ({m.sum()} mesures, trou de " \
                                                                     f"{trou / 3600:.1f} h)"
    colonnes = [np.ones_like(tt), tt / PERIODE - 1.0, np.cos(OMEGA * tt / 2), np.sin(OMEGA * tt / 2)]
    for k in RANGS[1:]:
        colonnes += [np.cos(k * OMEGA * tt), np.sin(k * OMEGA * tt)]
    a = np.column_stack(colonnes)
    c, *_ = np.linalg.lstsq(a, hh, rcond=None)
    b = np.array([c[0]] + [c[2 + 2 * k] - 1j * c[3 + 2 * k] for k in RANGS[1:]])
    return b, float(np.sqrt(np.mean((a @ c - hh) ** 2))), int(m.sum()), c[1:4]


def lente(c: np.ndarray, tt: np.ndarray) -> np.ndarray:
    """Part lente écartée par ajuster (pente et onde de 24 h 50 : surcote, inégalité diurne), tt depuis t0."""
    return c[0] * (tt / PERIODE - 1.0) + c[1] * np.cos(OMEGA * tt / 2) + c[2] * np.sin(OMEGA * tt / 2)


def synthese(b: np.ndarray, tau) -> np.ndarray:
    """Re Σ b_k exp(i k ω τ) ; b (..., 7), tau (n,) → (..., n)."""
    return np.real(np.asarray(b)[..., None, :] * np.exp(1j * OMEGA * np.outer(tau, RANGS))).sum(-1)


def grille_au_point(sc: dict, x: float, y: float, coefficient: float) -> np.ndarray:
    """Amplitudes (grandeur, rang 0 à 6) de la grille VE/ME en un point (rang 0 nul)."""
    a = evaluation.amplitudes(sc, np.array([x]), np.array([y]), coefficient)[:, :, 0]
    return np.concatenate([np.zeros((3, 1), complex), a], axis=1)


def calage(sc: dict) -> dict:
    """Par station et par régime (45, 95) : amplitudes de hauteur dans le temps du monde, et le détail des journées."""
    t_r, h_r, lat_r, lon_r = mf.serie(mf.REFERENCE)
    xr, yr = lambert([lon_r], [lat_r])[0]
    jours = {}
    for regime, j in JOURNEES.items():
        t0 = float(np.datetime64(j["debut"], "s").astype("int64"))
        b_r, residu, n, _ = ajuster(t_r, h_r, t0)
        c = np.arange(20.0, 120.001, 0.01)                         # coefficient de la grille qui redonne |B1|
        a1 = [grille_au_point(sc, xr, yr, 45.0)[0, 1], grille_au_point(sc, xr, yr, 95.0)[0, 1]]
        coefficient = float(c[np.argmin(np.abs(np.abs(a1[0] + (c - 45) / 50 * (a1[1] - a1[0])) - abs(b_r[1])))])
        a = grille_au_point(sc, xr, yr, coefficient)[0, 1]
        d = (np.angle(a) - np.angle(b_r[1])) % (2 * np.pi) / OMEGA  # t − t0 = τ + d
        jours[regime] = {"t0": t0, "d": float(d), "coefficient": coefficient, "b_ref": b_r, "residu_ref": residu,
                         "pm_brest": t0 + d}
    stations = {}
    for nom, code in STATIONS.items():
        t, h, lat, lon = mf.serie(code)
        par_jour = {}
        for regime, j in jours.items():
            b, residu, n, c_lente = ajuster(t, h, j["t0"])
            cb = b * np.exp(1j * RANGS * OMEGA * j["d"])
            cb[0] = b[0] - j["b_ref"][0]                           # niveau moyen relatif à Le Havre embouchure
            par_jour[regime] = {"b": cb, "residu": residu, "mesures": n, "brut": b, "lente": c_lente}
        c_me, c_ve = jours["ME"]["coefficient"], jours["VE"]["coefficient"]
        amp = {r: par_jour["ME"]["b"] + (c - c_me) / (c_ve - c_me) * (par_jour["VE"]["b"] - par_jour["ME"]["b"])
               for r, c in COEFFICIENTS.items()}
        stations[nom] = {"code": code, "xy": lambert([lon], [lat])[0], "jours": par_jour, "amplitudes": amp,
                         "t": t, "h": h}
    return {"jours": jours, "stations": stations}


# --- Interpolation le long de l'axe (comme le moteur : rang 0 linéaire, amplitude et phase à part)

def interpoler(s_points: np.ndarray, a_points: np.ndarray, s: np.ndarray, s_fin: float | None = None) -> np.ndarray:
    """a_points (points, 7) aux abscisses croissantes s_points → (len(s), 7). Au-delà du dernier point : vers s_fin,
    amplitude linéaire jusqu'à 0 et phase à la pente du dernier intervalle ; sans s_fin, valeur du dernier point."""
    s = np.asarray(s, float)
    i = np.clip(np.searchsorted(s_points, s, side="right") - 1, 0, len(s_points) - 2)
    f = np.clip((s - s_points[i]) / (s_points[i + 1] - s_points[i]), 0.0, None)[:, None]
    a0, a1 = a_points[i], a_points[i + 1]
    saut = np.angle(a1 / np.where(a0 == 0, 1, a0))
    module = np.where(f <= 1, (1 - f) * np.abs(a0) + f * np.abs(a1), np.abs(a1))
    if s_fin is not None:
        reste = np.clip((s_fin - s) / (s_fin - s_points[-1]), 0.0, 1.0)[:, None]
        module = np.where(f > 1, np.abs(a1) * reste, module)
    termes = module * np.exp(1j * (np.angle(a0) + f * saut))
    lin = np.where(f <= 1, (1 - f) * a0 + f * a1, a1)
    return np.where(RANGS == 0, lin, termes)


# --- Couloir et volumes

def fonds_25() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(x, y, cote m NM) de toutes les mailles de 25 m des tuiles de niveau 9 du monde (build/monde)."""
    xs, ys, zs = [], [], []
    for entete in sorted((BUILD / "monde" / "tuiles" / "9").glob("*/*/fonds_25.json")):
        e = json.loads(entete.read_text(encoding="utf-8"))
        z = np.fromfile(entete.with_name(e["fichier"]), "<f4").reshape(e["lignes"], e["colonnes"])
        j, i = np.nonzero(np.isfinite(z))
        xs.append(e["origine"]["x"] + (i + 0.5) * e["pas_m"])
        ys.append(e["origine"]["y"] + (j + 0.5) * e["pas_m"])
        zs.append(z[j, i])
    return np.concatenate(xs), np.concatenate(ys), np.concatenate(zs).astype(float)


def couloir(ligne, s_fermeture: float):
    """Mailles de 25 m du couloir dans le monde, sous la PM95 du lieu : (abscisse sur l'axe, cote, x, y)."""
    x, y, z = fonds_25()
    eau = shapely.union_all(list(mf.eau_seine().values()))
    zone = shapely.union_all([eau, shapely.buffer(_morceau(ligne, 0.0, s_fermeture), LARGEUR_ESTUAIRE)])
    pres = shapely.contains_xy(shapely.buffer(zone, 1.0).envelope, x, y)
    x, y, z = x[pres], y[pres], z[pres]
    dedans = shapely.contains_xy(zone, x, y)
    x, y, z = x[dedans], y[dedans], z[dedans]
    pm95 = evaluation.surface("PM95", x, y)
    garde = z < pm95
    x, y, z = x[garde], y[garde], z[garde]
    s = shapely.line_locate_point(ligne, shapely.points(x, y))
    devant = s > 1.0                                                # pas le bout du couloir en aval du premier nœud
    return s[devant], z[devant], x[devant], y[devant]


def _morceau(ligne, a: float, b: float) -> shapely.LineString:
    s = np.array([ligne.project(shapely.Point(p)) for p in ligne.coords])
    garde = (s > a) & (s < b)
    pts = [shapely.line_interpolate_point(ligne, a)] + [shapely.Point(p) for p in np.array(ligne.coords)[garde]] + \
          [shapely.line_interpolate_point(ligne, b)]
    return shapely.LineString(pts)


def surfaces_amont(ligne, s_monde: float, s_barrage: float) -> np.ndarray:
    """Aire d'eau OSM du fleuve par bande (m²), de s_monde au barrage : natural=water que l'axe traverse."""
    morceau = _morceau(ligne, s_monde, s_barrage)
    x0, y0, x1, y1 = shapely.buffer(morceau, 3000).bounds
    lat, lon = geo.monde_vers_geo(np.array([x0, x0, x1, x1]), np.array([y0, y1, y0, y1]))
    surfaces = [shapely.transform(g, lambda p: lambert(p[:, 0], p[:, 1]))
                for _, g in osm("multipolygons", "natural = 'water'", (lon.min(), lat.min(), lon.max(), lat.max()))]
    eau = shapely.union_all([g for g in surfaces if shapely.intersects(g, morceau)])
    eau = shapely.intersection(eau, shapely.buffer(morceau, LARGEUR_ESTUAIRE))
    pas = 25.0
    x0, y0, x1, y1 = eau.bounds
    aires = np.zeros(int(np.ceil(s_barrage / BANDE)) + 1)
    for ya in np.arange(y0, y1, 2000.0):                           # par rangées, pour la mémoire
        px, py = np.meshgrid(np.arange(x0, x1, pas) + pas / 2, np.arange(ya, min(ya + 2000.0, y1), pas) + pas / 2)
        px, py = px.ravel(), py.ravel()
        m = shapely.contains_xy(eau, px, py)
        if m.any():
            s = shapely.line_locate_point(ligne, shapely.points(px[m], py[m]))
            s = s[(s > s_monde) & (s < s_barrage)]
            np.add.at(aires, (s // BANDE).astype(int), pas * pas)
    return aires


# --- Seine

def seine(sc: dict, cal: dict | None = None) -> dict:
    """Nœuds de la Seine et tout ce qu'il faut aux contrôles."""
    cal = cal or calage(sc)
    ligne, s_barrage = axe()
    s_limite = limite_simulee(ligne)
    s_fermeture = ligne.project(shapely.Point(lambert([FERMETURE], [49.44])[0]))
    noms = [n for n in STATIONS if n != ECARTEE]
    s_st = np.array([ligne.project(shapely.Point(cal["stations"][n]["xy"])) for n in noms])
    assert np.all(np.diff(s_st) > 0), "stations hors d'ordre le long de l'axe"
    s_c, z_c, x_c, y_c = couloir(ligne, s_fermeture)
    s_monde = float(s_c.max())
    # Nœuds : tous les PAS_NOEUD et à chaque station ajustée (pas de coude adouci entre deux nœuds), jusqu'au bout de
    # l'eau du monde ou de la partie simulée.
    s_fin = max(s_limite, s_monde + 1.0)
    reguliers = np.arange(0.0, s_fin, PAS_NOEUD)
    s_dans = s_st[s_st < s_fin]
    reguliers = reguliers[np.min(np.abs(reguliers[:, None] - s_dans[None, :]), axis=1) > PAS_NOEUD / 5]
    s_noeuds = np.unique(np.concatenate([reguliers, s_dans, [s_fin]]))
    xy = shapely.get_coordinates(shapely.line_interpolate_point(ligne, s_noeuds))
    tan = tangente(xy)
    aires_amont = surfaces_amont(ligne, s_monde, s_barrage)
    nb = len(aires_amont)
    bande_c = (s_c // BANDE).astype(int)
    ordre = np.lexsort((z_c, bande_c))
    bande_c, z_tri, s_tri = bande_c[ordre], z_c[ordre], s_c[ordre]
    debuts = np.searchsorted(bande_c, np.arange(nb + 1))
    centres = (np.arange(nb) + 0.5) * BANDE
    tau = np.arange(0.0, PERIODE, PAS_TAU)
    resultat = {"ligne": ligne, "s_barrage": s_barrage, "s_limite": s_limite, "s_fermeture": s_fermeture,
                "s_stations": dict(zip(noms, s_st)), "s_noeuds": s_noeuds, "xy": xy, "tangente": tan,
                "s_monde": s_monde, "regimes": {}}
    for regime, coefficient in COEFFICIENTS.items():
        g0 = grille_au_point(sc, *EMBOUCHURE, coefficient)
        points_a = np.vstack([g0[0], [cal["stations"][n]["amplitudes"][regime] for n in noms]])
        points_s = np.concatenate([[0.0], s_st])
        h_noeuds = interpoler(points_s, points_a, s_noeuds)
        h_noeuds[0] = g0[0]
        h_bandes = interpoler(points_s, points_a, centres, s_barrage)
        eta = synthese(h_bandes, tau)                                # (bandes, τ)
        deta = np.real(h_bandes[:, None, :] * 1j * OMEGA * RANGS * np.exp(1j * OMEGA * np.outer(tau, RANGS))).sum(-1)
        aire = np.empty_like(eta)
        for b in range(nb):
            z = z_tri[debuts[b]:debuts[b + 1]]
            aire[b] = (np.searchsorted(z, eta[b]) * 625.0) if z.size else aires_amont[b]
        flux = aire * deta                                          # m³/s par bande
        cumul = np.cumsum(flux[::-1], axis=0)[::-1]                 # du barrage vers l'aval : bandes ≥ b
        debit = JOURNEES[regime]["debit"]
        c_noeuds = np.zeros((len(s_noeuds), 7), complex)
        for k, s in enumerate(s_noeuds):
            b = int(s // BANDE)
            fraction = 1.0 - (s - b * BANDE) / BANDE               # part de la bande du nœud en amont de lui
            dv = (cumul[b + 1] if b + 1 < nb else 0.0) + fraction * flux[b]
            e_n = synthese(h_noeuds[k], tau)
            m = (s_tri >= s - BANDE / 2) & (s_tri < s + BANDE / 2)
            longueur = min(s + BANDE / 2, s_monde) - max(s - BANDE / 2, 0.0)   # bande coupée aux bouts du couloir
            section = np.maximum(np.clip(e_n[:, None] - z_tri[m][None, :], 0, None).sum(1) * 625.0 / longueur,
                                 SECTION_MIN)
            u = (dv - debit) / section
            c_noeuds[k] = np.fft.fft(u)[:7] / len(tau) * np.where(RANGS == 0, 1, 2)
        g_u = g0[1] * tan[0, 0] + g0[2] * tan[0, 1]                 # courant de la grille projeté sur l'axe
        resultat["regimes"][regime] = {"hauteur": h_noeuds, "courant": c_noeuds}
        c_noeuds[0] = g_u
    raffiner(resultat)
    resultat["demi_largeur"] = demi_largeur(resultat["xy"], x_c[s_c <= s_fin], y_c[s_c <= s_fin])
    return resultat | {"calage": cal}


def demi_largeur(xy: np.ndarray, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Demi-largeur du couloir à chaque nœud : distance de la maille d'eau la plus éloignée parmi celles dont le segment
    le plus proche (entre nœuds, comme Fleuve.reperer) touche le nœud, plus MARGE_COULOIR ; au moins LARGEUR_ESTUAIRE
    au premier nœud."""
    x0, y0, dx, dy = xy[:-1, 0], xy[:-1, 1], np.diff(xy[:, 0]), np.diff(xy[:, 1])
    demi = np.zeros(len(xy))
    for k in range(0, len(x), 20000):                                # par paquets, pour la mémoire
        px, py = x[k:k + 20000, None], y[k:k + 20000, None]
        f = np.clip(((px - x0) * dx + (py - y0) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        d = np.hypot(px - (x0 + f * dx), py - (y0 + f * dy))
        s = np.argmin(d, axis=1)
        dmin = d[np.arange(len(s)), s]
        np.maximum.at(demi, s, dmin)
        np.maximum.at(demi, s + 1, dmin)
    demi += MARGE_COULOIR
    demi[0] = max(demi[0], LARGEUR_ESTUAIRE)
    return demi


def ecart_phase(resultat: dict) -> np.ndarray:
    """Par segment, le plus grand écart de phase (rad) entre nœuds voisins sur les termes de rang ≥ 1 de plus de 1 cm
    (cm/s) aux deux nœuds, pour tout coefficient de 20 à 120 : la règle que le moteur vérifie au coefficient de
    l'exercice (Fleuve.depuis_dict)."""
    pire = np.zeros(len(resultat["s_noeuds"]) - 1)
    for c in COEFFICIENTS_CONTROLE:
        w = (c - 45.0) / 50.0
        for g in ("hauteur", "courant"):
            a = resultat["regimes"]["ME"][g] + w * (resultat["regimes"]["VE"][g] - resultat["regimes"]["ME"][g])
            e = np.abs(np.angle(a[1:] / np.where(a[:-1] == 0, 1, a[:-1])))
            pese = (np.minimum(np.abs(a[1:]), np.abs(a[:-1])) > AMPLITUDE_PHASE) & (RANGS > 0)
            pire = np.maximum(pire, np.where(pese, e, 0.0).max(axis=1))
    return pire


def raffiner(resultat: dict) -> None:
    """Segments où l'écart de phase dépasse PHASE_RAFFINEMENT (au raccord de la grille et du fleuve) : nœuds ajoutés
    à pas égaux le long de l'axe, termes interpolés en amplitude et en phase entre les deux nœuds, régime par régime,
    comme le moteur ; jusqu'à ce que tout segment passe (assert)."""
    for _ in range(4):
        pire = ecart_phase(resultat)
        if pire.max() <= PHASE_RAFFINEMENT:
            return
        s_old = resultat["s_noeuds"]
        s_new = [s_old[0]]
        for k, e in enumerate(pire):
            n = max(1, int(np.ceil(e / PHASE_RAFFINEMENT)))
            s_new += list(s_old[k] + (s_old[k + 1] - s_old[k]) * np.arange(1, n + 1) / n)
        s_new = np.array(s_new)
        for regime in COEFFICIENTS:
            for g in ("hauteur", "courant"):
                resultat["regimes"][regime][g] = interpoler(s_old, resultat["regimes"][regime][g], s_new)
        resultat["s_noeuds"] = s_new
        resultat["xy"] = shapely.get_coordinates(shapely.line_interpolate_point(resultat["ligne"], s_new))
        resultat["tangente"] = tangente(resultat["xy"])
    assert ecart_phase(resultat).max() <= PHASE_RAFFINEMENT, "écart de phase entre nœuds : raffinement sans fin"


def doc_fleuves(r: dict) -> dict:
    def paire(z):
        return [[round(float(v.real), 5), round(float(v.imag), 5)] for v in z]
    noeuds = []
    for k, (x, y) in enumerate(r["xy"]):
        noeuds.append({"x": round(float(x), 2), "y": round(float(y), 2),
                       "demi_largeur_m": round(float(r["demi_largeur"][k]), 1),
                       **{reg: {"hauteur": paire(r["regimes"][reg]["hauteur"][k]),
                                "courant": paire(r["regimes"][reg]["courant"][k])} for reg in ("ME", "VE")}})
    return {"format": "maree_fleuves", "version": 1, "periode_s": int(PERIODE), "harmoniques": RANGS.tolist(),
            "coefficients": {"ME": 45, "VE": 95},
            "source": "outils/monde_socle/maree_cours_eau.py : hauteur d'après les marégraphes Hub'Eau de HAROPA, courant "
                      "par continuité jusqu'à Poses (ESTIME), premier nœud aux valeurs de la grille VE/ME",
            "fleuves": [{"nom": "La Seine", "noeuds": noeuds}]}


# --- Plans d'eau

def anneau(g: shapely.Polygon) -> list:
    return [[round(float(x), 2), round(float(y), 2)] for x, y in shapely.orient_polygons(g).exterior.coords[:-1]]


def porte_mer(plan: str, portes: dict[str, list], fleuve: set[str]) -> str:
    """Porte mer dont la cote est celle d'un plan « ecluse » (docs/10_physique.md, § 5.8, décision du 24/11/2026) : la mer
    atteinte en franchissant le moins de portes par le graphe des « entre » (plans = nœuds, portes = arêtes ; une porte
    mer de son plan compte 1) ; à égalité, la porte au plus petit identifiant ; une porte mer sur un fleuve (`fleuve`)
    ne sert que si aucune porte sur la mer n'est atteignable. `portes` : id → entre. Sans porte mer : ValueError."""
    vu, front, mers = {plan}, [plan], []
    for profondeur in range(1, len(portes) + 2):
        suivant = []
        for ident, entre in sorted(portes.items()):
            for a in entre:
                if a in front:
                    autre = next((x for x in entre if x != a), None)
                    if "mer" in entre:
                        mers.append((ident in fleuve, profondeur, ident))
                    elif autre not in vu:
                        vu.add(autre)
                        suivant.append(autre)
        front = suivant
        if not front:
            break
    if not mers:
        raise ValueError(f"plan {plan} : aucune porte mer atteignable par le graphe des portes")
    # ESTIME : les portes à égalité sont dans le même port, PM égales à quelques cm et secondes près.
    return min(mers)[2]


def mer_de_base(noms: list[str]) -> shapely.Geometry:
    """Mer des fenêtres de base : leurs contours moins leur terre (la base ignore les ports, § 7.5.2)."""
    return shapely.difference(shapely.union_all([shapely.Polygon(fiche(b)["emprise"]["contour"]) for b in noms]),
                              shapely.union_all([terre_maitre(b) for b in noms]))


def terre_maitre(nom: str) -> shapely.Geometry:
    """Terre d'un maître : LNDARE_A et ouvrages en surface (SLCONS_A)."""
    couches = {c for c, _ in pyogrio.list_layers(MAITRES / nom / "maitre.gpkg")}
    return shapely.union_all([g for c in ("LNDARE_A", "SLCONS_A") if c in couches
                              for g in shapely.from_wkb(pyogrio.raw.read(MAITRES / nom / "maitre.gpkg", layer=c)[2])])


def eau_maitre(nom: str) -> shapely.Geometry:
    return shapely.difference(shapely.Polygon(fiche(nom)["emprise"]["contour"]), terre_maitre(nom))


TOLERANCE_EMPRISE = 1.0   # m² : arrondi des sommets de la zone au bord de l'emprise (ESTIME)


def controle_zone(ident: str, nom: str, p: dict, emprise) -> None:
    """Refuse la zone d'un plan sortie de l'emprise de la fiche ; le prolongement seul peut sortir."""
    hors = shapely.difference(shapely.Polygon(p["zone"]), emprise).area
    assert hors <= TOLERANCE_EMPRISE, f"{ident} ({nom}) : zone hors de l'emprise de la fiche, {hors:.1f} m²"


def portes_livrees(portes: dict) -> list:
    """Portes des fiches pour le moteur : triées par id ; `mats` ([x, y, z], z en m NM), `mats_espacement`, `cabine`, `epaisseur` et `dessus` seulement s'ils sont
    dans la fiche."""
    return [{"id": p["id"], "nom": p["nom"], "segment": [[round(float(x), 2), round(float(y), 2)] for x, y in p["segment"]],
             "entre": p["entre"]} | {k: p[k] for k in ("mats", "mats_espacement", "cabine", "epaisseur", "dessus") if k in p}
            for _, p in sorted(portes.items())]


def plans_eau(couloirs: list[shapely.Geometry]) -> dict:
    plans, masques, notes = [], [], []
    eaux = {n: eau_maitre(n) for n in maitres()}
    fiches = {n: fiche(n) for n in maitres()}
    portes = {p["id"]: p for f in fiches.values() for p in f.get("portes", ())}
    ids = {p["id"] for f in fiches.values() for p in f.get("plans_eau", ())}
    for p in portes.values():
        assert all(a == "mer" or a in ids for a in p["entre"]), f"{p['id']} : plan inconnu dans {p['entre']}"
    milieu = {i: [round(float(c), 2) for c in np.mean(p["segment"], axis=0)] for i, p in portes.items()}
    couloir = shapely.union_all(couloirs)
    sur_fleuve = {i for i in portes if shapely.contains_xy(couloir, *milieu[i])}
    for nom, f in fiches.items():
        for p in f.get("plans_eau", ()):
            controle_zone(p["id"], nom, p, shapely.Polygon(f["emprise"]["contour"]))
            zone = shapely.Polygon(p["zone"])
            if "prolongement" in p:
                zone = shapely.union(zone, shapely.Polygon(p["prolongement"]))
            retenue = None
            if p["regime"] == "ecluse":
                retenue = porte_mer(p["id"], {i: q["entre"] for i, q in portes.items()}, sur_fleuve)
            for k, part in enumerate(shapely.get_parts(zone)):
                plan = {"id": p["id"] + (f"-{k}" if k else ""), "regime": p["regime"]}
                if p["regime"] == "niveau_fixe":
                    plan["niveau_m"] = round(float(p["niveau"]), 3)
                elif retenue:
                    plan["porte"] = milieu[retenue]
                plans.append(plan | {"contour": anneau(part)})
                notes.append(f"{plan['id']} ({nom}) : {p['regime']}, {part.area / 1e4:.2f} ha"
                             + (f", porte {retenue} ({'fleuve' if retenue in sur_fleuve else 'mer'}) {plan['porte']}"
                                if retenue else ""))
    biefs: dict = {}
    for nom in bases():
        f = fiche(nom)
        for cle, b in f.get("eau", {}).get("biefs", {}).items():
            if "plan" in b:   # bief tenu par un plan d'un maître (canal de Tancarville, HBF-PLANS-0001) : pas de plan à part
                continue
            surf = base_terre.biefs_de({**f, "eau": {**f["eau"], "biefs": {cle: b}}},
                                       shapely.Polygon(f["emprise"]["contour"]))
            if cle in surf:
                biefs.setdefault(cle, []).append((nom, f, b, surf[cle]))
    for cle, morceaux in sorted(biefs.items()):
        assert len({m[2]["niveau_ign69"] for m in morceaux}) == 1, f"{cle} : niveau différent d'une fiche à l'autre"
        tout = shapely.union_all([m[3] for m in morceaux])
        centre = shapely.point_on_surface(tout)
        nom, f, b, _ = next((m for m in morceaux if shapely.Polygon(m[1]["emprise"]["contour"]).covers(centre)),
                            morceaux[0])
        sites = base_fonds.sites_ram(f, shapely.Polygon(f["emprise"]["contour"]), True)
        nm = float(base_fonds.niveau_moyen(sites, np.array([centre.x]), np.array([centre.y]))[0])
        niveau = round(b["niveau_ign69"] - nm, 3)
        for k, part in enumerate(sorted(shapely.get_parts(tout), key=lambda p: -p.area)):
            ident = f"bief-{cle.replace('/', '-')}" + (f"-{k}" if k else "")
            plans.append({"id": ident, "regime": "niveau_fixe", "niveau_m": niveau, "contour": anneau(part)})
            notes.append(f"{ident} : niveau fixe {niveau:+.3f} m NM ({b['niveau_ign69']:.2f} m IGN69, NM à "
                         f"{nm:.3f} m IGN69 au centre, sites RAM de {nom}), {part.area / 1e4:.1f} ha")
    tous_plans = shapely.union_all([shapely.Polygon(p["contour"]) for p in plans]) if plans else shapely.Polygon()
    exclus = shapely.union_all([tous_plans, *couloirs])
    for z in monde()["zones"]:
        ms = [m for m in z["maitres"] if m in eaux]
        if not ms:
            continue
        abri = shapely.difference(shapely.union_all([eaux[m] for m in ms]), mer_de_base(z["base"]))
        abri = shapely.difference(abri, exclus)
        for part in sorted(shapely.get_parts(shapely.set_precision(abri, 0.01)),
                           key=lambda p: (round(p.centroid.x), round(p.centroid.y))):
            if part.area >= AIRE_MASQUE:
                masques.append({"id": f"masque-{len(masques) + 1:03d}", "facteur": FACTEUR_MASQUE,
                                "bordure_m": BORDURE_MASQUE, "contour": anneau(shapely.Polygon(part.exterior))})
    notes.append(f"{len(masques)} masques de courant (bassins et abri, {sum(shapely.Polygon(m['contour']).area for m in masques) / 1e4:.0f} ha)")
    return {"format": 1, "source": "outils/monde_socle/maree_cours_eau.py : [[plans_eau]] des fiches, [eau].biefs "
                                   "des fiches de base, masques ESTIME", "plans": plans, "masques": masques,
            "portes": portes_livrees(portes)}, notes


def ecrire(chemin, doc: dict) -> None:
    chemin.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def produire() -> dict:
    sc = evaluation.charger(DOSSIER)
    r = seine(sc)
    ecrire(DOSSIER / "fleuves.json", doc_fleuves(r))
    couloir_seine = shapely.union_all([shapely.buffer(shapely.LineString(r["xy"][k:k + 2]),
                                                      float(max(r["demi_largeur"][k:k + 2])))
                                       for k in range(len(r["xy"]) - 1)])
    doc, notes = plans_eau([couloir_seine])
    notes.append("cours d'eau simulés hors de la Seine, sans nœud (aucun marégraphe), à la grille : "
                 + (", ".join(autres_simules()) or "aucun dans les fiches"))
    ecrire(DOSSIER / "plans_eau.json", doc)
    r["notes_plans"] = notes
    return r


def main() -> None:
    a = argparse.ArgumentParser(description="maree/fleuves.json et maree/plans_eau.json")
    a.add_argument("--controle", action="store_true", help="contrôles d'acceptation et images")
    lu = a.parse_args()
    r = produire()
    octets = [(DOSSIER / n).read_bytes() for n in ("fleuves.json", "plans_eau.json")]
    if lu.controle:
        produire()                                                  # deuxième passe : mêmes octets
        assert octets == [(DOSSIER / n).read_bytes() for n in ("fleuves.json", "plans_eau.json")], "deux passes"
    print(f"écrit : maree/fleuves.json ({len(r['s_noeuds'])} nœuds), maree/plans_eau.json")
    for n in r["notes_plans"]:
        print("  " + n)
    if lu.controle:
        from outils.monde_socle import maree_cours_eau_controle
        maree_cours_eau_controle.controler(r, octets)


if __name__ == "__main__":
    main()

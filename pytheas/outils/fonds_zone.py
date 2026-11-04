# ETDEL © 2026 — atelier de zones (J11c) : grille des fonds de plusieurs MNT par priorité, secteurs de zéro hydrographique
"""Fonds d'une grande zone (J11c, 0.21.0) : plusieurs sources de MNT fusionnées par priorité, plusieurs zéros
hydrographiques, chenaux de fleuve à cote publiée.

Section [[atelier.fonds]] de zone.toml, dans l'ordre de priorité décroissante (la première source qui connaît une case
la donne) ; chaque source est un dossier de `donnees/telechargements/` avec son source.toml (empreintes vérifiées) :

    { source = "shom_tandem", format = "asc", cle = "grille", reference = "PBMA" }
    { source = "emodnet_bathymetrie", format = "geotiff", fichier = "emodnet_pas_de_calais.tif", reference = "LAT" }
    { source = "shom_litto3d_nhdf", format = "dalles_l93", reference = "IGN69" }
    { source = "ign_decor_baie_de_seine", format = "tuiles_bil", reference = "IGN69", sous_echantillonnage = 5 }

- format « asc » : grille ASCII ArcInfo WGS84 (fichier = source.toml[cle], empreinte source.toml[f"sha256_{cle}"]) ;
  « geotiff » : GeoTIFF WGS84 (fichier de la liste `fichiers` de source.toml) ; « dalles_l93 » : dalles ASCII
  Lambert-93 (`dalles` de source.toml : nom et sha256 de chaque dalle) ; « tuiles_bil » : tuiles d'altitude float32
  petit-boutiste en géographiques (entrées `fichiers` de genre « altitude_ign69_f32 », avec leur boîte et leur taille).
- reference : « PBMA » (altitudes au-dessus des plus basses mers astronomiques, SHOM TANDEM et HOMONIM), « LAT »
  (Lowest Astronomical Tide, EMODnet), « IGN69 » (altitudes NGF-IGN69, Litto3D, RGE ALTI).

Zéros hydrographiques : [verticale] (secteur principal, ZH de référence de la zone, où s'applique la marée) et
[[verticale.secteurs]] (autres ports : site, zh_ign69, pbma, lat, lon, source). Chaque case appartient au secteur du
port le plus proche (dans le plan : ESTIME, à défaut des limites officielles des zones de marée, documenté dans le
rapport). Cote au ZH local : PBMA ou LAT → −(altitude + pbma du secteur) ; IGN69 → zh_ign69 du secteur − altitude
(LAT assimilée aux PBMA, et au Chart Datum côté britannique, avec la hauteur des LAT au-dessus du Chart Datum du
secteur dans `pbma`). La grille rendue est au ZH local (sondes de la carte) ; les secteurs et les écarts
ZH_local − ZH_ref vont dans le paquet (`pytheas.commun.bathymetrie.BathymetrieGrille`).

Chenaux de fleuve ([[atelier.chenaux_fleuve]]) : bande de largeur `largeur` (m) le long d'une ligne d'OpenStreetMap
(waterway=river, par nom), entre deux longitudes, portée à la cote publiée `cote` (m sous le ZH local), talus de pente
`talus` (m/m) au-delà ; n'approfondit jamais (même règle que les dragages). Sert là où aucun levé ouvert n'existe (la
Seine en amont des dalles Litto3D) : le rapport le compte et le dit.
"""

from __future__ import annotations

import glob
import hashlib
import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from pytheas.commun.geo import PlanCalcul
from pytheas.outils.mnt import (
    GrilleGeographique, MosaiqueProjetee, lire_fenetre, lire_geotiff, remplir_trous_pyramide,
)

REFERENCES = ("PBMA", "LAT", "IGN69")
FORMATS = ("asc", "geotiff", "dalles_l93", "tuiles_bil")
BANDE_LIGNES = 256               # lignes de la grille traitées à la fois (mémoire bornée)
MARGE_DEGRES = 0.01


class ErreurFonds(ValueError):
    pass


@dataclass
class Secteur:
    site: str
    zh_ign69: float
    pbma: float
    lat: float
    lon: float
    source: str = ""
    n: float = 0.0
    e: float = 0.0


@dataclass
class ResultatFonds:
    cotes: np.ndarray                 # (lignes, colonnes) float32, cotes au ZH local (m, positives vers le bas)
    secteurs: np.ndarray              # (lignes, colonnes) uint8, indice du secteur
    ecarts_zh: list[float]            # ZH_local − ZH_ref de chaque secteur (m)
    noms_secteurs: list[str]
    n0: float
    e0: float
    pas: float
    remplies: int
    lignes_rapport: list[str] = field(default_factory=list)
    # J11c : cases dont la cote vient d'une source « terre_seulement » (altitudes du sol, qui donnent la surface de l'eau
    # sur les plans d'eau) : à corriger là où la carte met de l'eau (`corriger_eau_sans_leve`).
    terre_seulement: np.ndarray | None = None
    sources: dict[str, dict] = field(default_factory=dict)


def sha256_fichier(chemin: Path) -> str:
    h = hashlib.sha256()
    with open(chemin, "rb") as fichier:
        for bloc in iter(lambda: fichier.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def secteurs_zone(brut: dict, plan: PlanCalcul) -> list[Secteur]:
    """Secteur principal ([verticale]) puis [[verticale.secteurs]] : positions projetées dans le plan."""
    verticale = brut.get("verticale", {})
    principal = Secteur(str(verticale.get("site", "")), float(verticale["zh_ign69"]), float(verticale.get("pbma", 0.0)),
                        float(verticale.get("lat", brut["centre"]["lat"])),
                        float(verticale.get("lon", brut["centre"]["lon"])), str(verticale.get("source", "")))
    secteurs = [principal]
    for s in verticale.get("secteurs", []):
        secteurs.append(Secteur(str(s["site"]), float(s["zh_ign69"]), float(s.get("pbma", 0.0)), float(s["lat"]),
                                float(s["lon"]), str(s.get("source", ""))))
    if len(secteurs) > 255:
        raise ErreurFonds("plus de 255 secteurs de zéro hydrographique")
    for s in secteurs:
        n, e = plan.vers_plan(s.lat, s.lon)
        s.n, s.e = float(n), float(e)
    return secteurs


class _Source:
    """Une source de fonds : `echantillonner(lat, lon)` → altitudes (NaN sans donnée) dans sa référence."""

    def __init__(self, definition: dict, donnees: Path, boite: tuple[float, float, float, float], journal) -> None:
        import tomllib

        self.definition = definition
        self.nom = str(definition["source"])
        self.format = str(definition.get("format", "asc"))
        self.reference = str(definition.get("reference", "PBMA"))
        if self.format not in FORMATS:
            raise ErreurFonds(f"[[atelier.fonds]] {self.nom} : format « {self.format} » inconnu ({', '.join(FORMATS)})")
        if self.reference not in REFERENCES:
            raise ErreurFonds(f"[[atelier.fonds]] {self.nom} : référence « {self.reference} » inconnue "
                              f"({', '.join(REFERENCES)})")
        self.dossier = Path(donnees) / self.nom
        fichier_source = self.dossier / "source.toml"
        if not fichier_source.is_file():
            raise ErreurFonds(f"source « {self.nom} » absente : {fichier_source}")
        self.source = tomllib.loads(fichier_source.read_text(encoding="utf-8"))
        self.boite = boite
        lat_min, lon_min, lat_max, lon_max = boite
        self._grille = None
        self._tuiles: list[tuple[np.ndarray, tuple[float, float, float, float]]] = []
        if self.format == "asc":
            cle = str(definition.get("cle", "grille"))
            chemin = self._verifier(self.source[cle], self.source[f"sha256_{cle}"])
            journal(f"Fonds {self.nom} : fenêtre de {chemin.name}")
            self._grille = lire_fenetre(chemin, lat_min, lon_min, lat_max, lon_max)
        elif self.format == "geotiff":
            entree = self._entree(str(definition["fichier"]))
            chemin = self._verifier(entree["nom"], entree["sha256"])
            self._grille = lire_geotiff(chemin, lat_min, lon_min, lat_max, lon_max)
        elif self.format == "dalles_l93":
            chemins = []
            for dalle in self.source.get("dalles", []):
                chemins.append(self._verifier(dalle["nom"], dalle["sha256"]))
            if not chemins:
                raise ErreurFonds(f"source « {self.nom} » : aucune dalle dans source.toml")
            journal(f"Fonds {self.nom} : {len(chemins)} dalle(s) Lambert-93")
            self._grille = MosaiqueProjetee.depuis_dalles(chemins, int(definition.get("epsg", 2154)))
        else:
            facteur = max(1, int(definition.get("sous_echantillonnage", 5)))
            for entree in self.source.get("fichiers", []):
                if entree.get("genre") != "altitude_ign69_f32":
                    continue
                b = entree["boite"]
                if b[2] < lat_min or b[0] > lat_max or b[3] < lon_min or b[1] > lon_max:
                    continue
                chemin = self._verifier(entree["nom"], entree["sha256"])
                valeurs = np.fromfile(chemin, dtype="<f4").reshape(int(entree["hauteur"]), int(entree["largeur"]))
                valeurs = valeurs[::facteur, ::facteur].astype(float)
                # Sans donnée : −99999 en mer ; le service WMS rééchantillonne les bords entre la donnée et −99999
                # (valeurs de −99999 à 0 au bord de l'eau) : tout ce qui est sous `altitude_min` est écarté (aucune
                # terre de l'emprise n'est à plus de 20 m sous l'IGN69 ; ESTIME).
                valeurs[(valeurs < float(definition.get("altitude_min", -20.0))) | ~np.isfinite(valeurs)] = np.nan
                self._tuiles.append((valeurs, (float(b[0]), float(b[1]), float(b[2]), float(b[3]))))
            journal(f"Fonds {self.nom} : {len(self._tuiles)} tuile(s) d'altitude")

    def _entree(self, nom: str) -> dict:
        for entree in self.source.get("fichiers", []):
            if entree["nom"] == nom:
                return entree
        raise ErreurFonds(f"source « {self.nom} » : {nom} absent de source.toml")

    def _verifier(self, relatif: str, attendu: str) -> Path:
        chemin = self.dossier / relatif
        if not chemin.is_file():
            raise ErreurFonds(f"source « {self.nom} » : fichier absent {chemin}")
        lu = sha256_fichier(chemin)
        if lu != attendu:
            raise ErreurFonds(f"source « {self.nom} » : {chemin.name} modifié depuis son téléchargement (SHA-256 {lu} "
                              f"au lieu de {attendu}) : l'extrait est figé")
        return chemin

    def echantillonner(self, lat: np.ndarray, lon: np.ndarray) -> np.ndarray:
        if self._grille is not None:
            return self._grille.echantillonner(lat, lon)
        resultat = np.full(np.shape(lat), np.nan)
        for valeurs, (la0, lo0, la1, lo1) in self._tuiles:
            dedans = (lat >= la0) & (lat <= la1) & (lon >= lo0) & (lon <= lo1)
            if not dedans.any():
                continue
            lignes, colonnes = valeurs.shape
            # Lignes du fichier du Nord au Sud, cases « aire » : indices fractionnaires des centres, comptés du Sud
            # (GrilleGeographique attend le Sud en premier, en unités de cases).
            i_sud = (lat[dedans] - la0) / (la1 - la0) * lignes - 0.5
            j = (lon[dedans] - lo0) / (lo1 - lo0) * colonnes - 0.5
            grille_sn = GrilleGeographique(valeurs[::-1], 0.0, 0.0, 1.0)
            v = grille_sn.echantillonner(np.clip(i_sud, 0, lignes - 1), np.clip(j, 0, colonnes - 1))
            ancien = resultat[dedans]
            resultat[dedans] = np.where(np.isnan(ancien), v, ancien)
        return resultat

    def resume(self) -> dict:
        return {"titre": self.source.get("titre", ""), "lien": self.source.get("lien", ""),
                "licence": self.source.get("licence", ""),
                "date_telechargement": self.source.get("date_telechargement", ""),
                "reference": self.reference}


def construire_fonds(brut: dict, plan: PlanCalcul, donnees: Path, journal) -> ResultatFonds:
    """Grille des fonds au ZH local de chaque secteur, secteurs et écarts (voir l'en-tête du module)."""
    atelier, emprise = brut["atelier"], brut["emprise"]
    pas = float(atelier.get("pas_grille_m", 20.0))
    n0, e0 = float(emprise["n_min"]), float(emprise["e_min"])
    lignes = int(math.ceil((float(emprise["n_max"]) - n0) / pas)) + 1
    colonnes = int(math.ceil((float(emprise["e_max"]) - e0) / pas)) + 1
    coins_n = np.array([n0, n0, n0 + (lignes - 1) * pas, n0 + (lignes - 1) * pas])
    coins_e = np.array([e0, e0 + (colonnes - 1) * pas, e0, e0 + (colonnes - 1) * pas])
    lat_c, lon_c = plan.vers_wgs84(coins_n, coins_e)
    boite = (float(lat_c.min()) - MARGE_DEGRES, float(lon_c.min()) - MARGE_DEGRES,
             float(lat_c.max()) + MARGE_DEGRES, float(lon_c.max()) + MARGE_DEGRES)
    secteurs = secteurs_zone(brut, plan)
    ref = secteurs[0]
    zh = np.array([s.zh_ign69 for s in secteurs])
    pbma = np.array([s.pbma for s in secteurs])
    sources = [_Source(d, donnees, boite, journal) for d in atelier["fonds"]]
    cotes = np.full((lignes, colonnes), np.nan, dtype=np.float32)
    index = np.zeros((lignes, colonnes), dtype=np.uint8)
    terre_seulement = np.zeros((lignes, colonnes), dtype=bool)
    comptes = {s.nom: 0 for s in sources}
    pos_n = np.array([s.n for s in secteurs])
    pos_e = np.array([s.e for s in secteurs])
    axe_e = e0 + pas * np.arange(colonnes)
    journal(f"Fonds : grille {lignes} × {colonnes} au pas de {pas:g} m, {len(sources)} source(s), "
            f"{len(secteurs)} secteur(s) de zéro hydrographique")
    for debut in range(0, lignes, BANDE_LIGNES):
        fin = min(lignes, debut + BANDE_LIGNES)
        N, E = np.meshgrid(n0 + pas * np.arange(debut, fin), axe_e, indexing="ij")
        distances = (N[..., None] - pos_n) ** 2 + (E[..., None] - pos_e) ** 2
        k = np.argmin(distances, axis=-1)
        index[debut:fin] = k
        lat, lon = plan.vers_wgs84(N.ravel(), E.ravel())
        bande = np.full(N.size, np.nan)
        sol = np.zeros(N.size, dtype=bool)
        kk = k.ravel()
        for source in sources:
            manque = np.isnan(bande)
            if not manque.any():
                break
            altitudes = source.echantillonner(lat[manque], lon[manque])
            if source.reference == "IGN69":
                valeurs = zh[kk[manque]] - altitudes
            else:
                valeurs = -(altitudes + pbma[kk[manque]])
            connues = ~np.isnan(valeurs)
            comptes[source.nom] += int(np.count_nonzero(connues))
            sous = bande[manque]
            sous[connues] = valeurs[connues]
            bande[manque] = sous
            if source.definition.get("terre_seulement"):
                marque = sol[manque]
                marque[connues] = True
                sol[manque] = marque
        cotes[debut:fin] = bande.reshape(N.shape)
        terre_seulement[debut:fin] = sol.reshape(N.shape)
    remplie, remplies = remplir_trous_pyramide(cotes)
    cotes = remplie.astype(np.float32)
    ecarts = [float(s.zh_ign69 - ref.zh_ign69) for s in secteurs]
    total = lignes * colonnes
    lignes_rapport = [f"Fonds : grille {lignes} × {colonnes} au pas de {pas:g} m (ZH local de chaque secteur)"]
    for source in sources:
        lignes_rapport.append(f"  {source.nom} ({source.reference}) : {comptes[source.nom]} case(s) "
                              f"({100.0 * comptes[source.nom] / total:.1f} %)")
    lignes_rapport.append(f"  sans donnée, remplies par la pyramide des voisines : {remplies} case(s) "
                          f"({100.0 * remplies / total:.1f} %)")
    lignes_rapport.append("Secteurs de zéro hydrographique (case rattachée au port le plus proche, ESTIME) :")
    for numero, s in enumerate(secteurs):
        lignes_rapport.append(f"  {numero} {s.site} : ZH {s.zh_ign69:+.3f} m IGN69, PBMA/LAT {s.pbma:+.2f} m au-dessus "
                              f"du ZH, écart au ZH de référence {ecarts[numero]:+.3f} m, "
                              f"{int(np.count_nonzero(index == numero))} case(s) ; {s.source}")
    return ResultatFonds(cotes, index, ecarts, [s.site for s in secteurs], n0, e0, pas, remplies, lignes_rapport,
                         sources={s.nom: s.resume() for s in sources}, terre_seulement=terre_seulement)


def masque_terre(anneaux: list[np.ndarray], n0: float, e0: float, pas: float, lignes: int,
                 colonnes: int) -> np.ndarray:
    """Cases de la grille (centres n0 + i·pas, e0 + j·pas) à terre : règle pair-impair sur tous les anneaux (contours
    des terres et de leurs bassins, en (n, e)), ligne par ligne (balayage)."""
    n1 = np.concatenate([a[:, 0] for a in anneaux])
    e1 = np.concatenate([a[:, 1] for a in anneaux])
    n2 = np.concatenate([np.roll(a[:, 0], -1) for a in anneaux])
    e2 = np.concatenate([np.roll(a[:, 1], -1) for a in anneaux])
    masque = np.zeros((lignes, colonnes), dtype=bool)
    axe_e = e0 + pas * np.arange(colonnes)
    for i in range(lignes):
        n = n0 + pas * i
        coupe = (n1 > n) != (n2 > n)
        if not coupe.any():
            continue
        xs = np.sort(e1[coupe] + (n - n1[coupe]) * (e2[coupe] - e1[coupe]) / (n2[coupe] - n1[coupe]))
        compte = np.searchsorted(xs, axe_e)          # côtés coupés à l'Ouest de chaque case
        masque[i] = (compte % 2) == 1
    return masque


def corriger_eau_sans_leve(cotes: np.ndarray, terre_seulement: np.ndarray, terre: np.ndarray, cote: float) -> int:
    """Cases d'eau (hors des terres de la carte : bassins, fleuve) dont la cote ne vient que d'une source d'altitudes
    du sol (surface de l'eau au jour du levé, pas le fond) : portées à `cote` (paramètre ESTIME de [atelier]) ; rend
    leur nombre."""
    a_corriger = terre_seulement & ~terre
    cotes[a_corriger] = cote
    return int(np.count_nonzero(a_corriger))


def distance_aux_berges(terre: np.ndarray, pas: float, iterations: int) -> np.ndarray:
    """Distance (m) de chaque case à la case de terre la plus proche, par relaxations successives (distance de chanfrein
    à 8 voisins : pas, pas·√2 ; écart à la distance euclidienne de quelques % au plus) ; 0 à terre, infinie au-delà de
    `iterations` cases."""
    d = np.where(terre, 0.0, np.inf)
    diagonale = pas * math.sqrt(2.0)
    for _ in range(iterations):
        precedente = d
        d = d.copy()
        d[1:, :] = np.minimum(d[1:, :], precedente[:-1, :] + pas)
        d[:-1, :] = np.minimum(d[:-1, :], precedente[1:, :] + pas)
        d[:, 1:] = np.minimum(d[:, 1:], precedente[:, :-1] + pas)
        d[:, :-1] = np.minimum(d[:, :-1], precedente[:, 1:] + pas)
        d[1:, 1:] = np.minimum(d[1:, 1:], precedente[:-1, :-1] + diagonale)
        d[1:, :-1] = np.minimum(d[1:, :-1], precedente[:-1, 1:] + diagonale)
        d[:-1, 1:] = np.minimum(d[:-1, 1:], precedente[1:, :-1] + diagonale)
        d[:-1, :-1] = np.minimum(d[:-1, :-1], precedente[1:, 1:] + diagonale)
        if np.array_equal(d, precedente):
            break
    return d


def _maximum_glissant(valeurs: np.ndarray, rayon: int) -> np.ndarray:
    """Maximum sur un carré de (2·rayon + 1) cases centré sur chaque case (filtre séparable, par doublements)."""
    resultat = valeurs
    for axe in (0, 1):
        courant = resultat
        largeur = 1
        while largeur < 2 * rayon + 1:            # courant[k] = max(resultat[k .. k + largeur − 1])
            pas_decalage = min(largeur, 2 * rayon + 1 - largeur)
            decale = np.full_like(courant, -np.inf)
            tranche = [slice(None)] * 2
            source = [slice(None)] * 2
            tranche[axe] = slice(0, courant.shape[axe] - pas_decalage)
            source[axe] = slice(pas_decalage, None)
            decale[tuple(tranche)] = courant[tuple(source)]
            courant = np.maximum(courant, decale)
            largeur += pas_decalage
        centre = np.full_like(courant, -np.inf)       # recentrage : max(resultat[k − rayon .. k + rayon])
        tranche = [slice(None)] * 2
        source = [slice(None)] * 2
        tranche[axe] = slice(rayon, None)
        source[axe] = slice(0, courant.shape[axe] - rayon)
        centre[tuple(tranche)] = courant[tuple(source)]
        resultat = centre
    return resultat


RAYON_CRETE = 4                 # cases : voisinage où la crête de la distance aux berges domine (80 m au pas de 20 m)


def _cases_trace(trace: list, plan: PlanCalcul, N: np.ndarray, E: np.ndarray, pas: float) -> np.ndarray:
    """Cases d'une grille (N, E) sur la polyligne `trace` ([lat, lon], …)."""
    latlon = np.asarray(trace, dtype=float)
    n, e = plan.vers_plan(latlon[:, 0], latlon[:, 1])
    masque = np.zeros(N.shape, dtype=bool)
    n0, e0 = float(N[0, 0]), float(E[0, 0])
    for k in range(len(n) - 1):
        nombre = max(int(math.hypot(n[k + 1] - n[k], e[k + 1] - e[k]) / (0.5 * pas)), 1)
        t = np.linspace(0.0, 1.0, nombre + 1)
        i = np.round((n[k] + t * (n[k + 1] - n[k]) - n0) / pas).astype(int)
        j = np.round((e[k] + t * (e[k + 1] - e[k]) - e0) / pas).astype(int)
        ok = (i >= 0) & (i < N.shape[0]) & (j >= 0) & (j < N.shape[1])
        masque[i[ok], j[ok]] = True
    return masque


def appliquer_lits_fleuve(definitions: list, cotes: np.ndarray, terre: np.ndarray, plan: PlanCalcul, n0: float,
                          e0: float, pas: float, journal, traces: dict | None = None) -> list[str]:
    """[[atelier.lits_fleuve]] (J12, correction de la 0.21.0) : lit d'un fleuve sans levé ouvert, reconstruit entre deux
    longitudes sur toutes les cases d'eau de la carte (hors des terres) : chenal de largeur `largeur` (m) à la cote
    publiée `cote` (m sous le ZH local) **sur l'axe du lit** (ligne la plus éloignée des deux berges), talus de pente
    `talus` (m/m) de part et d'autre, jamais moins profond que `cote_bord` (m sous le ZH, ESTIME) jusqu'aux berges.
    L'axe est la crête de la distance aux berges (chanfrein) ; la distance à cette crête donne le profil en travers.
    Remplace les cotes des sources sur ces cases (altitudes de la surface de
    l'eau du RGE ALTI ou du Litto3D, interpolations du MNT de façade : bancs découvrants faux au milieu du fleuve)."""
    lignes_rapport = []
    lignes, colonnes = cotes.shape
    for d in definitions:
        lon_min, lon_max = float(d["lon_min"]), float(d["lon_max"])
        largeur, cote, talus = float(d["largeur"]), float(d["cote"]), float(d["talus"])
        cote_bord = float(d["cote_bord"])
        rayon = int(round(float(d.get("rayon_m", 600.0)) / pas))
        # Colonnes de la fenêtre de longitudes (longitude lue sur trois lignes de la grille ; marge d'une colonne).
        axe_e = e0 + pas * np.arange(colonnes)
        dedans_colonnes = np.zeros(colonnes, dtype=bool)
        for i in (0, lignes // 2, lignes - 1):
            _, lon = plan.vers_wgs84(np.full(colonnes, n0 + pas * i), axe_e)
            dedans_colonnes |= (np.asarray(lon) >= lon_min) & (np.asarray(lon) <= lon_max)
        if not dedans_colonnes.any():
            continue
        j0 = max(0, int(np.argmax(dedans_colonnes)) - rayon)
        j1 = min(colonnes, int(colonnes - np.argmax(dedans_colonnes[::-1])) + rayon)
        N, E = np.meshgrid(n0 + pas * np.arange(lignes), axe_e[j0:j1], indexing="ij")
        lon = plan.vers_wgs84(N.ravel(), E.ravel())[1].reshape(N.shape)
        fenetre = (np.asarray(lon) >= lon_min) & (np.asarray(lon) <= lon_max)
        terre_bloc = terre[:, j0:j1]
        distance = distance_aux_berges(terre_bloc, pas, rayon + 2)
        fini = np.where(np.isfinite(distance), distance, 0.0)
        # Axe du lit : crête de la distance aux berges (case qui domine ses voisines à RAYON_CRETE cases près, à une
        # demi-case près) ; les branches de la crête vers les angles des berges montent vers l'axe : elles n'en sont pas.
        crete = fini >= _maximum_glissant(fini, RAYON_CRETE) - 0.5 * pas
        axe_lit = crete & ~terre_bloc & (fini > 0.0)
        trace = traces.get(d.get("trace", "")) if traces else None
        if trace is not None:                  # 0.23.0 : axe relevé sur la carte (axe du lit sans relevé)
            axe_lit = _cases_trace(trace, plan, N, E, pas)
        portee = 0.5 * largeur + (cote - cote_bord) / max(talus, 1e-6)
        ecart_axe = distance_aux_berges(axe_lit, pas, int(math.ceil(portee / pas)) + 2)
        ecart_axe = np.where(np.isfinite(ecart_axe), ecart_axe, 2.0 * portee)
        profil = np.maximum(cote - talus * np.maximum(ecart_axe - 0.5 * largeur, 0.0), cote_bord)
        eau = fenetre & ~terre_bloc
        bloc = cotes[:, j0:j1]
        bloc[eau] = profil[eau].astype(cotes.dtype)
        axe = eau & (profil >= cote - 1e-6)
        texte = (f"Lit de fleuve {d.get('nom', '')} ({lon_min:g}° E à {lon_max:g}° E) : {int(np.count_nonzero(eau))} "
                 f"case(s) d'eau reconstruites (chenal de {largeur:g} m à {cote:g} m sous le ZH sur l'axe du lit, "
                 f"{int(np.count_nonzero(axe))} case(s) ; talus {talus:g} ; {cote_bord:g} m jusqu'aux berges, ESTIME) ; "
                 f"source : {d.get('source', '')}")
        journal(texte)
        lignes_rapport.append(texte)
    return lignes_rapport


def _ligne_fleuve(extrait, nom: str) -> list[np.ndarray]:
    """Chemins OSM waterway=river portant `nom` (name), en tableaux (lat, lon)."""
    morceaux = []
    for identifiant, (noeuds, etiquettes) in extrait.chemins.items():
        if etiquettes.get("waterway") != "river" or etiquettes.get("name") != nom:
            continue
        points = [extrait.noeuds[i] for i in noeuds if i in extrait.noeuds]
        if len(points) >= 2:
            morceaux.append(np.array(points, dtype=float))
    return morceaux


def appliquer_chenaux_fleuve(definitions: list, extrait, plan: PlanCalcul, cotes: np.ndarray, n0: float, e0: float,
                             pas: float, journal, traces: dict | None = None) -> list[str]:
    """[[atelier.chenaux_fleuve]] : bande approfondie le long de la ligne OSM du fleuve (voir l'en-tête) ; 0.23.0 : le
    long de l'axe relevé sur la carte (`trace`) quand il existe."""
    lignes_rapport = []
    for d in definitions:
        trace = traces.get(d.get("trace", "")) if traces else None
        if trace is not None:
            morceaux = [np.array(trace, dtype=float)]
        elif "osm" in d:              # lignes OSM citées (souilles le long des appontements : man_made=pier)
            morceaux = []
            for reference in d["osm"]:
                nature, _, identifiant = str(reference).partition("/")
                if nature != "way" or int(identifiant) not in extrait.chemins:
                    raise ErreurFonds(f"[[atelier.chenaux_fleuve]] : {reference} absent de l'extrait")
                points = [extrait.noeuds[i] for i in extrait.chemins[int(identifiant)][0] if i in extrait.noeuds]
                morceaux.append(np.array(points, dtype=float))
        else:
            morceaux = _ligne_fleuve(extrait, str(d["nom_osm"]))
        if not morceaux:
            raise ErreurFonds(f"[[atelier.chenaux_fleuve]] : aucune ligne waterway=river « {d.get('nom_osm')} » dans "
                              f"l'extrait")
        lon_min, lon_max = float(d["lon_min"]), float(d["lon_max"])
        largeur, cote, talus = float(d["largeur"]), float(d["cote"]), float(d["talus"])
        portee = 0.5 * largeur + cote / max(talus, 1e-6)
        changees = 0
        for latlon in morceaux:
            garde = (latlon[:, 1] >= lon_min) & (latlon[:, 1] <= lon_max)
            if np.count_nonzero(garde) < 2:
                continue
            # Segments dont au moins une extrémité est dans l'intervalle de longitudes.
            n, e = plan.vers_plan(latlon[:, 0], latlon[:, 1])
            for k in range(len(n) - 1):
                if not (garde[k] or garde[k + 1]):
                    continue
                a = np.array([n[k], e[k]])
                b = np.array([n[k + 1], e[k + 1]])
                i_min = max(0, int(math.floor((min(a[0], b[0]) - portee - n0) / pas)))
                i_max = min(cotes.shape[0] - 1, int(math.ceil((max(a[0], b[0]) + portee - n0) / pas)))
                j_min = max(0, int(math.floor((min(a[1], b[1]) - portee - e0) / pas)))
                j_max = min(cotes.shape[1] - 1, int(math.ceil((max(a[1], b[1]) + portee - e0) / pas)))
                if i_max < i_min or j_max < j_min:
                    continue
                N, E = np.meshgrid(n0 + pas * np.arange(i_min, i_max + 1), e0 + pas * np.arange(j_min, j_max + 1),
                                   indexing="ij")
                ab = b - a
                longueur2 = float(ab @ ab) or 1e-12
                t = np.clip(((N - a[0]) * ab[0] + (E - a[1]) * ab[1]) / longueur2, 0.0, 1.0)
                distance = np.hypot(N - (a[0] + t * ab[0]), E - (a[1] + t * ab[1]))
                profil = cote - talus * np.maximum(distance - 0.5 * largeur, 0.0)
                bloc = cotes[i_min:i_max + 1, j_min:j_max + 1]
                plus_profond = profil > bloc
                changees += int(np.count_nonzero(plus_profond))
                bloc[plus_profond] = profil[plus_profond].astype(cotes.dtype)
        texte = (f"Chenal de fleuve {d.get('nom', d.get('nom_osm', ''))} ({lon_min:g}° E à {lon_max:g}° E) : bande de "
                 f"{largeur:g} m portée à {cote:g} m sous le ZH, talus {talus:g} ; {changees} case(s) approfondie(s) ; "
                 f"source : {d.get('source', '')}")
        journal(texte)
        lignes_rapport.append(texte)
    return lignes_rapport

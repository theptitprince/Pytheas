# ETDEL © 2026 — environnement d'une zone (J12) : marée, courants de marée, zones de l'instructeur, rafales, berge
"""Fournisseur d'environnement d'un exercice J12 (`EnvironnementZone`) : le monde réel de la zone, en direct.

Fournisseur au sens du monde (`pytheas.serveur.monde.FournisseurEnvironnement`) : (nom du navire, état, numéro du pas,
réglages effectifs) → (EnvironnementLocal, état des générateurs du navire, rendu tel quel). Fonction pure du pas et de
l'état (§ 4.5) : le temps vaut t = début de l'exercice (UTC) + numéro du pas × dt ; aucun état ne change d'un appel à
l'autre, sinon des caches de valeurs déjà fonctions pures de t (un dictionnaire remplacé d'un bloc : sans effet sur le
résultat, quel que soit le thread qui appelle — monde, publication, capteurs).

Grandeurs (conventions du § 4.7 ; directions vraies des réglages ramenées au repère de calcul par la convergence γ à la
position du navire, comme `EnvironnementUniforme`) :

1. **Marée** (`ModeleMaree`) : niveau de la mer en IGN69 aux points voulus, tiré de la prédiction harmonique des ports
   de la zone (`pytheas.commun.maree.Predicteur`, constantes du paquet `maree/constantes.json`, rôle « hauteurs »),
   interpolée entre les ports par l'inverse du carré de la distance aux VOISINS ports les plus proches (ESTIME :
   aucune surface de marée ouverte entre les marégraphes ; poids calculés une fois sur une grille de PAS_POIDS m, puis
   interpolés bilinéairement), dans une référence commune (IGN69 : hauteur au-dessus du ZH du port + cote du ZH du
   port, RAM du SHOM). Hauteur d'eau = cote au ZH de référence de la zone (`BathymetrieGrille.cotes`) + niveau IGN69 −
   cote IGN69 du ZH de référence, au moins 0 : la physique et les sondeurs voient la vraie marée, la carte garde ses
   sondes au ZH local de chaque secteur. Marée synthétique de la zone d'essai ([maree] modele = "synthetique") :
   z0 + a·cos(2π·t/T − φ), la même partout. Marée fixe ([maree] modele absent ou « fixe », scénario `maree_m`) : la
   hauteur fixe de la zone, exactement comme avant J12.
2. **Courant** : courant de marée des atlas du SHOM (`ChampAtlas`, paquet `maree/champ_atlas.npz` : u Est vrai, v
   Nord vrai, repérés sur l'étale du port de référence et le coefficient ; nul hors des atlas) + courant réglé de
   l'exercice (uniforme, rampe du monde), remplacé dans une zone de l'instructeur qui règle le sien ; aux trois points
   POINTS_COURANT (l'intégrateur lit celui du milieu).
3. **Vent** : vent réglé (uniforme), remplacé dans une zone qui règle le sien, plus la **rafale** du navire
   (`rafales.Rafales`, graine propre au navire, facteur de rafale réglé ou de la zone) dans `EnvironnementLocal.rafale`.
4. **Zones de l'instructeur** (`ZoneEnvironnement`, réglages effectifs `zones`) : poids = intensité (rampe du monde) ×
   raccord linéaire sur la bordure intérieure ; composition dans l'ordre des zones, v ← v + w·(v_zone − v), sur les
   vecteurs (vent, courant), sur le coefficient d'extinction 1/V (visibilité, comme sa rampe) et sur le facteur de
   rafale. La position qui décide est le milieu du navire.
5. **Berge** : hauteurs d'eau aux points du profil du module berge (`physique.berge.points_profil`) dans
   `EnvironnementLocal.profil_berge` ; None sans fond.
6. **Masse volumique de l'eau** : celle de la zone, ou (section [[eau.masses_volumiques]] de zone.toml) interpolée par
   l'inverse du carré de la distance aux points déclarés et à l'eau de la zone, placée à RAYON_MASSE_VOLUMIQUE
   (Seine : eau douce à saumâtre). Bassins à flot ([[maree.bassins]]) : niveau entretenu au lieu de la marée.
   Ports rattachés de la Seine ([[maree.rattaches]], PortRattache) : marée de Fatouville décalée et déformée. Enfoncement en eau moins dense
   que l'eau de la zone (ESTIME, question 233) : ΔT = d·(C_b/C_wp)·(ρ_zone/ρ − 1), C_wp ≈ (1 + 2·C_b)/3
   (approximation usuelle du coefficient de flottaison, Schneekluth & Bertram 1998) ; compté comme une baisse de la
   hauteur d'eau sous le navire (hauteurs de carène et profil de berge), sans changer les coefficients hydrodynamiques.

Sans marée variable, sans atlas, sans zone, sans rafale et sans densité variable, le calcul est celui
d'`EnvironnementUniforme` au bit près (mêmes opérations), le profil de berge en plus.
"""

from __future__ import annotations

import json
import math
import zlib
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np

from pytheas.commun.maree import (
    ChampAtlas, ConstantesPort, Predicteur, etales_principales, extremes, hauteurs_serie, lire_champ_atlas,
    lire_constantes,
)
from pytheas.commun.types import (
    FACTEUR_RAFALE_NUL, POINTS_COURANT, EnvironnementLocal, EtatNavire, ReglagesEnvironnement, ZoneEnvironnement,
)
from pytheas.serveur.environnement.uniforme import (
    EnvironnementUniforme, convergence_navire, points_carene, vecteur_courant, vecteur_vent,
)

PAS_POIDS = 500.0           # m : grille des poids d'interpolation de la marée entre les ports (champ lisse)
VOISINS = 3                 # ports pris pour l'interpolation (ESTIME : les plus proches, inverse du carré)
MARGE_TABLE_AVANT = 86400.0          # s : étales de référence des atlas tabulées avant le début de l'exercice
DUREE_TABLE = 8 * 86400.0            # s : et après (au-delà, calcul direct, plus lent)
EXTINCTION = -math.log(0.05)         # Koschmieder : σ·V = −ln 0,05 (seuil de contraste de 5 %, OMM)
# ESTIME (aucune source) : distance (m) à laquelle l'eau de la zone pèse autant qu'un point de masse volumique déclaré
# ([[eau.masses_volumiques]], inverse du carré de la distance) : les points de la Seine n'adoucissent pas toute la baie.
RAYON_MASSE_VOLUMIQUE = 5000.0
MARGE_BASSIN = 1000.0       # m : au-delà de la boîte d'un bassin augmentée de cette marge, le bassin n'est pas cherché
GRAINE_RAFALES = 0x52414641          # « RAFA » : sous-système des rafales dans la graine de chaque navire (§ 4.8)


# --- Marée ---------------------------------------------------------------------------------------------------------
@dataclass(frozen=True, eq=False)
class PortRattache:
    """Port rattaché (J12, Seine en amont de Fatouville) : marée tirée de celle d'un port de référence à constantes
    harmoniques par la méthode des concordances (ports rattachés) : chaque pleine mer (basse mer) principale du port
    de référence, d'heure t et de hauteur h, donne celle du port rattaché à t + Δt et h + Δh, Δt et Δh interpolés
    linéairement entre la classe de morte-eau et celle de vive-eau selon le marnage du port de référence (de la BM qui
    précède à la PM, ou de la PM à la BM) ; entre deux étales, la courbe du port de référence est reprise à la même
    fraction du temps et de la hauteur entre ses deux étales (forme de l'onde conservée : tenue du plein comprise) ;
    retards de PM et de BM différents : l'onde se déforme (montée plus courte en amont). Hauteurs au-dessus du ZH du
    port rattaché ; les valeurs (zone.toml [[maree.rattaches]]) sont sourcées dans la note de recherche J12."""

    nom: str
    lat: float
    lon: float
    zh_ign69: float
    reference: int                      # indice du port de référence dans ModeleMaree.ports
    marnages: tuple[float, float]       # marnage du port de référence des classes (ME, VE), m
    retard_pm: tuple[float, float]      # s
    retard_bm: tuple[float, float]
    ecart_pm: tuple[float, float]       # m : hauteur du port rattaché − hauteur du port de référence, à la PM
    ecart_bm: tuple[float, float]
    t: np.ndarray = field(repr=False, default=None)        # étales du port de référence (s Unix), alternées
    h: np.ndarray = field(repr=False, default=None)        # leurs hauteurs
    t_r: np.ndarray = field(repr=False, default=None)      # étales du port rattaché
    h_r: np.ndarray = field(repr=False, default=None)

    @staticmethod
    def depuis_table(table: dict, reference: int, constantes: ConstantesPort, t0: float, t1: float) -> PortRattache:
        def couple(cle, facteur=1.0):
            me, ve = table[cle]
            return float(me) * facteur, float(ve) * facteur

        ref_pm, ref_bm = couple("reference_pm_m"), couple("reference_bm_m")
        h_pm, h_bm = couple("hauteur_pm_m"), couple("hauteur_bm_m")
        port = PortRattache(str(table["nom"]), float(table["lat"]), float(table["lon"]), float(table["zh_ign69"]),
                            reference, couple("marnages_reference_m"), couple("retard_pm_min", 60.0),
                            couple("retard_bm_min", 60.0), (h_pm[0] - ref_pm[0], h_pm[1] - ref_pm[1]),
                            (h_bm[0] - ref_bm[0], h_bm[1] - ref_bm[1]))
        return port._tabuler(constantes, t0, t1)

    def _tabuler(self, constantes: ConstantesPort, t0: float, t1: float) -> PortRattache:
        ext = extremes(constantes, t0, t1, pas=600.0)
        pm = etales_principales(ext, pleine=True, niveau_moyen=constantes.z0)
        bm = etales_principales(ext, pleine=False, niveau_moyen=constantes.z0)
        instants = np.concatenate((pm, bm))
        pleine = np.concatenate((np.ones(pm.size, bool), np.zeros(bm.size, bool)))
        ordre = np.argsort(instants)
        instants, pleine = instants[ordre], pleine[ordre]
        garde = np.concatenate(([True], pleine[1:] != pleine[:-1]))      # alternance PM / BM
        instants, pleine = instants[garde], pleine[garde]
        hauteurs = hauteurs_serie(constantes, instants)
        t_r, h_r = instants.copy(), hauteurs.copy()
        for k in range(instants.size):
            voisin = k - 1 if k > 0 else min(k + 1, instants.size - 1)
            marnage = abs(hauteurs[k] - hauteurs[voisin])
            w = (marnage - self.marnages[0]) / (self.marnages[1] - self.marnages[0])
            retard = self.retard_pm if pleine[k] else self.retard_bm
            ecart = self.ecart_pm if pleine[k] else self.ecart_bm
            t_r[k] = instants[k] + retard[0] + w * (retard[1] - retard[0])
            h_r[k] = hauteurs[k] + ecart[0] + w * (ecart[1] - ecart[0])
        object.__setattr__(self, "t", instants)
        object.__setattr__(self, "h", hauteurs)
        object.__setattr__(self, "t_r", t_r)
        object.__setattr__(self, "h_r", h_r)
        return self

    def hauteur(self, t_unix: float, hauteur_reference) -> float:
        """Hauteur au-dessus du ZH du port rattaché à t ; `hauteur_reference(τ)` : hauteur du port de référence."""
        k = int(np.searchsorted(self.t_r, t_unix, side="right")) - 1
        k = min(max(k, 0), self.t_r.size - 2)
        s = (t_unix - self.t_r[k]) / (self.t_r[k + 1] - self.t_r[k])
        tau = self.t[k] + s * (self.t[k + 1] - self.t[k])
        r = (hauteur_reference(tau) - self.h[k]) / (self.h[k + 1] - self.h[k])
        return float(self.h_r[k] + r * (self.h_r[k + 1] - self.h_r[k]))


@dataclass(frozen=True, eq=False)
class ModeleMaree:
    """Niveau de la mer (m IGN69) d'une zone réelle : ports à constantes harmoniques interpolés (voir l'en-tête)."""

    ports: tuple[ConstantesPort, ...]
    zh_ign69: tuple[float, ...]          # cote IGN69 du ZH de chaque port
    n_ports: np.ndarray                  # positions des ports dans le plan
    e_ports: np.ndarray
    predicteur: Predicteur
    n0: float
    e0: float
    pas: float
    poids: np.ndarray = field(repr=False)     # (lignes, colonnes, ports + rattachés)
    rattaches: tuple[PortRattache, ...] = ()

    @classmethod
    def construire(cls, ports: list[ConstantesPort], zh: list[float], plan, emprise: tuple[float, float, float, float],
                   t_ref: float, rattaches: list[dict] = ()) -> ModeleMaree:
        noms = [p.nom for p in ports]
        lies = tuple(PortRattache.depuis_table(table, noms.index(table["reference"]),
                                               ports[noms.index(table["reference"])],
                                               t_ref - MARGE_TABLE_AVANT - 2 * 86400.0,
                                               t_ref + DUREE_TABLE + 2 * 86400.0)
                     for table in rattaches if table.get("reference") in noms)
        positions = [(p.lat, p.lon) for p in ports] + [(r.lat, r.lon) for r in lies]
        n_p, e_p = plan.vers_plan(np.array([x[0] for x in positions]), np.array([x[1] for x in positions]))
        n_p, e_p = np.atleast_1d(n_p).astype(float), np.atleast_1d(e_p).astype(float)
        n_min, n_max, e_min, e_max = emprise
        lignes = int(math.ceil((n_max - n_min) / PAS_POIDS)) + 1
        colonnes = int(math.ceil((e_max - e_min) / PAS_POIDS)) + 1
        N, E = np.meshgrid(n_min + PAS_POIDS * np.arange(lignes), e_min + PAS_POIDS * np.arange(colonnes),
                           indexing="ij")
        d2 = (N[..., None] - n_p) ** 2 + (E[..., None] - e_p) ** 2
        d2 = np.maximum(d2, 1.0)
        voisins = min(VOISINS, len(positions))
        seuil = np.sort(d2, axis=-1)[..., voisins - 1:voisins]
        w = np.where(d2 <= seuil, 1.0 / d2, 0.0)
        w /= w.sum(axis=-1, keepdims=True)
        return cls(tuple(ports), tuple(float(z) for z in zh) + tuple(r.zh_ign69 for r in lies), n_p, e_p,
                   Predicteur(t_ref, ports), float(n_min), float(e_min), PAS_POIDS, w, lies)

    def niveaux_ports(self, t_unix: float) -> np.ndarray:
        """Niveau de la mer à chaque port, ports rattachés compris à la suite (m IGN69)."""
        hauteurs = self.predicteur.hauteurs(t_unix)
        if self.rattaches:
            supplement = [r.hauteur(t_unix, lambda tau, j=r.reference: float(self.predicteur.hauteurs(tau)[j]))
                          for r in self.rattaches]
            hauteurs = np.concatenate((hauteurs, supplement))
        return hauteurs + np.asarray(self.zh_ign69)

    def niveau_point(self, niveaux_ports: np.ndarray, n: float, e: float) -> float:
        """Comme `niveau` pour un seul point (milieu d'un navire, à chaque pas)."""
        lignes, colonnes = self.poids.shape[:2]
        fi = min(max((float(n) - self.n0) / self.pas, 0.0), lignes - 1.0)
        fj = min(max((float(e) - self.e0) / self.pas, 0.0), colonnes - 1.0)
        i = min(int(math.floor(fi)), lignes - 2)
        j = min(int(math.floor(fj)), colonnes - 2)
        di, dj = fi - i, fj - j
        w = ((1.0 - di) * ((1.0 - dj) * self.poids[i, j] + dj * self.poids[i, j + 1])
             + di * ((1.0 - dj) * self.poids[i + 1, j] + dj * self.poids[i + 1, j + 1]))
        return float(w @ niveaux_ports)

    def niveau(self, niveaux_ports: np.ndarray, n, e) -> np.ndarray:
        """Niveau (m IGN69) aux points (n, e), à partir des niveaux des ports à l'instant voulu."""
        n = np.asarray(n, dtype=float)
        e = np.asarray(e, dtype=float)
        lignes, colonnes = self.poids.shape[:2]
        fi = np.clip((n - self.n0) / self.pas, 0.0, lignes - 1.0)
        fj = np.clip((e - self.e0) / self.pas, 0.0, colonnes - 1.0)
        i = np.minimum(np.floor(fi).astype(np.intp), lignes - 2)
        j = np.minimum(np.floor(fj).astype(np.intp), colonnes - 2)
        di, dj = (fi - i)[..., None], (fj - j)[..., None]
        w = ((1.0 - di) * ((1.0 - dj) * self.poids[i, j] + dj * self.poids[i, j + 1])
             + di * ((1.0 - dj) * self.poids[i + 1, j] + dj * self.poids[i + 1, j + 1]))
        return w @ niveaux_ports


@dataclass(frozen=True)
class MareeSynthetique:
    """Marée synthétique uniforme de la zone d'essai ([maree] modele = "synthetique", sans donnée réelle) : hauteur
    au-dessus du ZH z0 + a·cos(2π·(t − t0)/T − φ), t0 = 1er janvier 2000 0 h UTC."""

    z0: float
    amplitude: float
    periode: float
    phase: float

    def hauteur(self, t_unix: float) -> float:
        return self.z0 + self.amplitude * math.cos(2.0 * math.pi * (t_unix - 946684800.0) / self.periode
                                                   - self.phase)


@dataclass(frozen=True)
class DonneesMaree:
    """Marée chargée d'un paquet de zone (constantes des ports, atlas des courants) : partagée entre exercices."""

    constantes: tuple[ConstantesPort, ...]
    document: dict
    chemin_atlas: Path | None


_CACHE_DONNEES: dict[str, tuple[tuple, DonneesMaree]] = {}


def donnees_maree(zone) -> DonneesMaree | None:
    """Constantes et atlas du paquet de la zone (`paquet/maree/`), ou None si l'atelier ne les a pas construits."""
    paquet = getattr(zone, "paquet", None)
    if not paquet:
        return None
    dossier = Path(paquet["dossier"]) / "maree"
    fichier = dossier / "constantes.json"
    try:
        signature = (fichier.stat().st_mtime_ns, fichier.stat().st_size)
    except OSError:
        return None
    cle = str(fichier)
    deja = _CACHE_DONNEES.get(cle)
    if deja is not None and deja[0] == signature:
        return deja[1]
    constantes, document = lire_constantes(fichier)
    atlas = document.get("champ_atlas")
    donnees = DonneesMaree(tuple(constantes), document,
                           (dossier / atlas) if atlas and (dossier / atlas).is_file() else None)
    _CACHE_DONNEES[cle] = (signature, donnees)
    return donnees


def mode_maree(zone) -> str:
    """« harmonique », « synthetique » ou « fixe » ([maree] modele de zone.toml ; « fixe » sans modèle)."""
    return str(getattr(zone, "maree_modele", {}).get("modele", "fixe"))


def zh_ports(zone, constantes: tuple[ConstantesPort, ...]) -> list[float]:
    """Cote IGN69 du ZH de chaque port ; à défaut ([maree.ports] zh_ign69 de zone.toml, puis ZH de référence)."""
    declares = {p.get("nom"): p for p in getattr(zone, "maree_modele", {}).get("ports", [])}
    reference = float(zone.verticale.get("zh_ign69", 0.0))
    cotes = []
    for c in constantes:
        if c.zh_ign69 is not None:
            cotes.append(float(c.zh_ign69))
        elif declares.get(c.nom, {}).get("zh_ign69") is not None:
            cotes.append(float(declares[c.nom]["zh_ign69"]))
        else:
            cotes.append(reference)
    return cotes


# --- Zones de l'instructeur ---------------------------------------------------------------------------------------------
@dataclass(frozen=True, eq=False)
class GeometrieZone:
    """Polygone d'une zone dans le plan de calcul (points (n, e), fermé implicitement)."""

    n: np.ndarray
    e: np.ndarray

    def poids(self, n: float, e: float, bordure: float) -> float:
        """0 dehors ; dedans, distance au contour / bordure, borné à 1 (raccord linéaire sur la bordure intérieure)."""
        n1, e1 = self.n, self.e
        n2, e2 = np.roll(n1, -1), np.roll(e1, -1)
        coupes = (n1 > n) != (n2 > n)
        with np.errstate(divide="ignore", invalid="ignore"):
            e_croisement = e1 + (n - n1) * (e2 - e1) / (n2 - n1)
        if int(np.count_nonzero(coupes & (e < e_croisement))) % 2 == 0:
            return 0.0
        if bordure <= 0.0:
            return 1.0
        dn, de = n2 - n1, e2 - e1
        longueur2 = np.maximum(dn * dn + de * de, 1e-12)
        t = np.clip(((n - n1) * dn + (e - e1) * de) / longueur2, 0.0, 1.0)
        distance = float(np.min(np.hypot(n - (n1 + t * dn), e - (e1 + t * de))))
        return min(distance / bordure, 1.0)


def poids_zone_points(geometrie: GeometrieZone, n: np.ndarray, e: np.ndarray, bordure: float) -> np.ndarray:
    """Comme `GeometrieZone.poids`, pour un tableau de points (grille des champs du poste instructeur)."""
    n = np.asarray(n, dtype=float)[:, None]
    e = np.asarray(e, dtype=float)[:, None]
    n1, e1 = geometrie.n[None, :], geometrie.e[None, :]
    n2, e2 = np.roll(geometrie.n, -1)[None, :], np.roll(geometrie.e, -1)[None, :]
    coupes = (n1 > n) != (n2 > n)
    with np.errstate(divide="ignore", invalid="ignore"):
        e_croisement = e1 + (n - n1) * (e2 - e1) / (n2 - n1)
    dedans = (np.count_nonzero(coupes & (e < e_croisement), axis=1) % 2).astype(bool)
    if bordure <= 0.0:
        return dedans.astype(float)
    dn, de = n2 - n1, e2 - e1
    longueur2 = np.maximum(dn * dn + de * de, 1e-12)
    t = np.clip(((n - n1) * dn + (e - e1) * de) / longueur2, 0.0, 1.0)
    distance = np.min(np.hypot(n - (n1 + t * dn), e - (e1 + t * de)), axis=1)
    return np.where(dedans, np.minimum(distance / bordure, 1.0), 0.0)


def _vecteur_vrai(vitesse: float, direction: float, vers: bool) -> tuple[float, float]:
    """(Nord vrai, Est vrai) d'un vent (d'où il vient : vers = False) ou d'un courant (vers où il porte)."""
    signe = 1.0 if vers else -1.0
    return signe * vitesse * math.cos(direction), signe * vitesse * math.sin(direction)


def _grille(nord: float, est: float, gamma: float) -> tuple[float, float]:
    """Composantes (n, e) du repère de calcul d'un vecteur (Nord vrai, Est vrai) : rotation de −γ."""
    c, s = math.cos(gamma), math.sin(gamma)
    return nord * c + est * s, est * c - nord * s


# --- Fournisseur -----------------------------------------------------------------------------------------------------
@dataclass(frozen=True, eq=False)
class EnvironnementZone(EnvironnementUniforme):
    """Fournisseur J12 (voir l'en-tête) ; les champs d'`EnvironnementUniforme`, plus ceux-ci."""

    debut_unix: float = 0.0
    dt: float = 0.02
    graine: int = 0
    mode: str = "fixe"
    maree: ModeleMaree | None = None
    synthetique: MareeSynthetique | None = None
    atlas: ChampAtlas | None = None
    rafales_actives: bool = True
    masses_volumiques: tuple = ()          # ((n, e, ρ), …) : [[eau.masses_volumiques]] de zone.toml
    zh_reference: float = 0.0              # cote IGN69 du ZH de référence de la zone
    # J12 (question 226) : bassins à flot à niveau entretenu ([[maree.bassins]]) : (contour, boîte, niveau IGN69).
    bassins: tuple = ()
    berges: dict = field(default_factory=dict)      # nom → (x, y) du profil de berge
    rafales: dict = field(default_factory=dict)     # nom → Rafales
    coques: dict = field(default_factory=dict)      # nom → (d, C_b) : enfoncement en eau douce
    _cache: dict = field(default_factory=dict, repr=False)

    # --- Construction -------------------------------------------------------------------------------------------
    @classmethod
    def depuis_zone_j12(cls, zone, debut: datetime, graine: int, dt: float = 0.02,
                        rafales_actives: bool = True) -> EnvironnementZone:
        from pytheas.serveur.physique.contact import IndexObstacles, obstacles_zone

        debut_unix = debut.replace(tzinfo=debut.tzinfo or timezone.utc).timestamp()
        mode = mode_maree(zone) if zone.maree_variable else "fixe"
        maree = atlas = synthetique = None
        modele = getattr(zone, "maree_modele", {})
        if mode == "harmonique":
            donnees = donnees_maree(zone)
            if donnees is None:
                mode = "fixe"            # paquet sans marée : marée fixe de la zone (rapport de l'atelier)
            else:
                hauteurs = [c for c, p in zip(donnees.constantes, donnees.document["ports"])
                            if p.get("role", "hauteurs") == "hauteurs"]
                maree = ModeleMaree.construire(hauteurs, zh_ports(zone, tuple(hauteurs)), zone.plan,
                                               (zone.n_min, zone.n_max, zone.e_min, zone.e_max), debut_unix,
                                               list(modele.get("rattaches", [])))
                if donnees.chemin_atlas is not None:
                    atlas = lire_champ_atlas(donnees.chemin_atlas, list(donnees.constantes),
                                             debut_unix - MARGE_TABLE_AVANT, debut_unix + DUREE_TABLE)
        elif mode == "synthetique":
            synthetique = MareeSynthetique(float(modele.get("z0_m", zone.maree)),
                                           float(modele.get("amplitude_m", 0.0)),
                                           float(modele.get("periode_h", 12.4206012)) * 3600.0,
                                           math.radians(float(modele.get("phase_deg", 0.0))))
        masses = []
        for point in getattr(zone, "masses_volumiques", ()):
            n, e = zone.plan.vers_plan(float(point["lat"]), float(point["lon"]))
            masses.append((float(n), float(e), float(point["masse_volumique"])))
        return cls(zone.plan, float(zone.masse_volumique_eau), zone, obstacles=IndexObstacles(obstacles_zone(zone)),
                   debut_unix=float(debut_unix), dt=float(dt), graine=int(graine), mode=mode, maree=maree,
                   synthetique=synthetique, atlas=atlas, rafales_actives=bool(rafales_actives),
                   masses_volumiques=tuple(masses), zh_reference=float(zone.verticale.get("zh_ign69", 0.0)),
                   bassins=bassins_zone(zone) if maree is not None else ())

    def declarer_navire(self, nom: str, Lpp: float, B: float, longueur_hors_tout: float | None = None,
                        d: float | None = None, C_b: float | None = None) -> None:
        """Dimensions du navire (points de carène, obstacles) ; J12 : profil de berge (tirant d'eau d), graine des
        rafales du navire (graine du scénario, nom du navire, sous-système), coque (enfoncement en eau douce)."""
        super().declarer_navire(nom, Lpp, B, longueur_hors_tout)
        from pytheas.serveur.environnement.rafales import Rafales
        from pytheas.serveur.physique.berge import points_profil

        if d is not None:
            self.berges[nom] = points_profil(float(Lpp), float(B), float(d))
            self.coques[nom] = (float(d), 0.8 if C_b is None else float(C_b))
        sequence = np.random.SeedSequence([int(self.graine) & 0xFFFFFFFF, zlib.crc32(nom.encode("utf-8")),
                                           GRAINE_RAFALES])
        self.rafales[nom] = Rafales.depuis_graine(int(sequence.generate_state(1, dtype=np.uint64)[0]))

    # --- Temps, marée --------------------------------------------------------------------------------------------
    def instant(self, numero_pas: int) -> float:
        """Instant UTC (s Unix) du pas : début de l'exercice + pas × dt (l'heure d'éclairage n'y entre pas)."""
        return self.debut_unix + numero_pas * self.dt

    def _au_pas(self, numero_pas: int) -> dict:
        """Grandeurs du pas communes à tous les navires (niveaux des ports, repérage des atlas), en cache."""
        cache = self._cache.get("pas")
        if cache is not None and cache["pas"] == numero_pas:
            return cache
        t = self.instant(numero_pas)
        cache = {"pas": numero_pas, "t": t,
                 "niveaux": None if self.maree is None else self.maree.niveaux_ports(t),
                 "atlas": None if self.atlas is None else self.atlas.poids(t)}
        self._cache["pas"] = cache
        return cache

    @property
    def maree_variable(self) -> bool:
        return self.maree is not None or self.synthetique is not None

    def surelevation(self, numero_pas: int, n, e) -> np.ndarray | float:
        """Hauteur de la marée au-dessus du ZH de référence de la zone (m) aux points (n, e) au pas ; la marée fixe
        de la zone sans marée variable."""
        if self.maree is not None:
            niveau = self.maree.niveau(self._au_pas(numero_pas)["niveaux"], n, e) - self.zh_reference
            return self._bassins(niveau, n, e) if self.bassins else niveau
        if self.synthetique is not None:
            return self.synthetique.hauteur(self.instant(numero_pas))
        return float(self.zone.maree) if self.zone is not None else 0.0

    def _bassins(self, niveau: np.ndarray, n, e) -> np.ndarray:
        """Bassins à flot (portes fermées) : niveau entretenu au lieu de la marée aux points qui y sont."""
        n = np.atleast_1d(np.asarray(n, dtype=float))
        e = np.atleast_1d(np.asarray(e, dtype=float))
        niveau = np.array(np.broadcast_to(niveau, n.shape), dtype=float)
        for geometrie, (n_min, n_max, e_min, e_max), cote in self.bassins:
            dans_boite = (n >= n_min) & (n <= n_max) & (e >= e_min) & (e <= e_max)
            if np.any(dans_boite):
                indices = np.flatnonzero(dans_boite)
                dedans = poids_zone_points(geometrie, n[indices], e[indices], 0.0) > 0.0
                niveau[indices[dedans]] = cote - self.zh_reference
        return niveau

    def hauteurs_points(self, numero_pas: int, n, e, centre: tuple[float, float] | None = None) -> np.ndarray:
        """Hauteurs d'eau (m, au moins 0) aux points (n, e) au pas (zone sans fond : infinies). `centre` (n, e) : la
        marée y est calculée une fois pour tous les points (points d'un même navire : la marée varie sur des dizaines
        de kilomètres, pas sur la longueur d'un navire ; les bassins à flot restent tranchés point par point)."""
        zone = self.zone
        n = np.asarray(n, dtype=float)
        if zone is None or zone.eau_profonde:
            return np.full(n.shape, math.inf)
        if not self.maree_variable:
            return zone.hauteurs_eau(n, e)
        if centre is not None and self.maree is not None:
            maree = self.maree.niveau_point(self._au_pas(numero_pas)["niveaux"], centre[0], centre[1]) \
                - self.zh_reference
            if self.bassins and any(boite[0] - MARGE_BASSIN <= centre[0] <= boite[1] + MARGE_BASSIN
                                    and boite[2] - MARGE_BASSIN <= centre[1] <= boite[3] + MARGE_BASSIN
                                    for _, boite, _ in self.bassins):
                maree = self._bassins(np.full(n.shape, maree), n, e)
        else:
            maree = self.surelevation(numero_pas, n, e)
        if zone.bathymetrie is not None:
            return np.maximum(zone.bathymetrie.cotes(n, e) + maree, 0.0)
        return np.full(n.shape, zone.profondeur) + maree

    def niveau_ign69(self, numero_pas: int, n: float, e: float) -> float:
        """Niveau de la mer (m IGN69) au point : décor 3D (quais, défenses) à la bonne hauteur relative."""
        return float(np.ravel(self.surelevation(numero_pas, np.array([n]), np.array([e])))[0]) + self.zh_reference

    def masse_volumique(self, n: float, e: float) -> float:
        if not self.masses_volumiques:
            return self.masse_volumique_eau
        points = np.array(self.masses_volumiques)
        d2 = np.maximum((points[:, 0] - n) ** 2 + (points[:, 1] - e) ** 2, 1.0)
        w = 1.0 / d2
        w_zone = 1.0 / RAYON_MASSE_VOLUMIQUE ** 2         # loin des points : l'eau de la zone
        return float((np.sum(w * points[:, 2]) + w_zone * self.masse_volumique_eau) / (np.sum(w) + w_zone))

    def _enfoncement(self, nom: str, rho: float) -> float:
        """Enfoncement supplémentaire (m) en eau moins dense que celle de la zone (voir l'en-tête), 0 sinon."""
        if rho >= self.masse_volumique_eau or nom not in self.coques:
            return 0.0
        d, C_b = self.coques[nom]
        return d * C_b / ((1.0 + 2.0 * C_b) / 3.0) * (self.masse_volumique_eau / rho - 1.0)

    # --- Courant et zones ------------------------------------------------------------------------------------------
    def courant_maree(self, numero_pas: int, n, e) -> tuple[np.ndarray, np.ndarray]:
        """Courant de marée (Nord vrai, Est vrai), m/s, aux points ; zéros sans atlas."""
        n = np.asarray(n, dtype=float)
        if self.atlas is None:
            return np.zeros(n.shape), np.zeros(n.shape)
        u, v = self.atlas.courant_poids(self._au_pas(numero_pas)["atlas"], n, np.asarray(e, dtype=float))
        return v, u

    def _geometrie(self, zone: ZoneEnvironnement) -> GeometrieZone:
        cles = self._cache.setdefault("zones", {})
        geometrie = cles.get(zone.points)
        if geometrie is None:
            points = np.array(zone.points, dtype=float).reshape(-1, 2)
            n, e = self.plan.vers_plan(points[:, 0], points[:, 1])
            geometrie = GeometrieZone(np.atleast_1d(n).astype(float), np.atleast_1d(e).astype(float))
            cles[zone.points] = geometrie
        return geometrie

    def reglages_locaux(self, reglages: ReglagesEnvironnement, n: float, e: float) -> dict[str, Any]:
        """Vent et courant réglés (Nord vrai, Est vrai), visibilité et facteur de rafale au point (n, e), zones de
        l'instructeur comprises (voir l'en-tête)."""
        vent = _vecteur_vrai(reglages.vent_vitesse, reglages.vent_direction, False)
        courant = _vecteur_vrai(reglages.courant_vitesse, reglages.courant_direction, True)
        extinction = EXTINCTION / reglages.visibilite
        facteur = reglages.facteur_rafale
        for zone in reglages.zones:
            if not (math.isfinite(n) and math.isfinite(e)):
                break
            w = zone.intensite * self._geometrie(zone).poids(n, e, zone.bordure)
            if w <= 0.0:
                continue
            if zone.vent_vitesse is not None:
                cible = _vecteur_vrai(zone.vent_vitesse, zone.vent_direction or 0.0, False)
                vent = (vent[0] + w * (cible[0] - vent[0]), vent[1] + w * (cible[1] - vent[1]))
            if zone.courant_vitesse is not None:
                cible = _vecteur_vrai(zone.courant_vitesse, zone.courant_direction or 0.0, True)
                courant = (courant[0] + w * (cible[0] - courant[0]), courant[1] + w * (cible[1] - courant[1]))
            if zone.visibilite is not None:
                extinction += w * (EXTINCTION / zone.visibilite - extinction)
            if zone.facteur_rafale is not None:
                facteur += w * (zone.facteur_rafale - facteur)
        return {"vent": vent, "courant": courant, "visibilite": EXTINCTION / extinction, "facteur_rafale": facteur}

    def reglages_grille(self, reglages: ReglagesEnvironnement, n: np.ndarray, e: np.ndarray) -> dict[str, np.ndarray]:
        """Comme `reglages_locaux`, sur un tableau de points : vent et courant réglés (Nord vrai, Est vrai : tableaux
        (points, 2)), visibilité (m)."""
        n = np.asarray(n, dtype=float)
        vent = np.tile(np.array(_vecteur_vrai(reglages.vent_vitesse, reglages.vent_direction, False)), (n.size, 1))
        courant = np.tile(np.array(_vecteur_vrai(reglages.courant_vitesse, reglages.courant_direction, True)),
                          (n.size, 1))
        extinction = np.full(n.size, EXTINCTION / reglages.visibilite)
        for zone in reglages.zones:
            w = zone.intensite * poids_zone_points(self._geometrie(zone), n, np.asarray(e, dtype=float), zone.bordure)
            if zone.vent_vitesse is not None:
                cible = np.array(_vecteur_vrai(zone.vent_vitesse, zone.vent_direction or 0.0, False))
                vent = vent + w[:, None] * (cible - vent)
            if zone.courant_vitesse is not None:
                cible = np.array(_vecteur_vrai(zone.courant_vitesse, zone.courant_direction or 0.0, True))
                courant = courant + w[:, None] * (cible - courant)
            if zone.visibilite is not None:
                extinction = extinction + w * (EXTINCTION / zone.visibilite - extinction)
        return {"vent": vent, "courant": courant, "visibilite": EXTINCTION / extinction}

    def visibilite_locale(self, reglages: ReglagesEnvironnement, n: float, e: float) -> float:
        """Visibilité météorologique (m) au point, zones comprises (vues : brume à la position de la caméra)."""
        if not reglages.zones:
            return float(reglages.visibilite)
        return float(self.reglages_locaux(reglages, n, e)["visibilite"])

    # --- Appel du monde ----------------------------------------------------------------------------------------------
    def __call__(self, nom: str, etat: EtatNavire, numero_pas: int,
                 reglages: ReglagesEnvironnement) -> tuple[EnvironnementLocal, dict]:
        # L'environnement ne dépend que du navire, du pas, de la position et du cap (eta) et des réglages : le dernier
        # résultat de chaque navire est gardé (la publication et le pas suivant demandent le même ; objet jamais
        # modifié par ceux qui le lisent).
        cle = (numero_pas, etat.eta.tobytes(), reglages)
        derniers = self._cache.setdefault("navires", {})
        dernier = derniers.get(nom)
        if dernier is not None and dernier[0] == cle:
            return dernier[1], etat.aleas
        env = self._calculer(nom, etat, numero_pas, reglages)
        derniers[nom] = (cle, env)
        return env, etat.aleas

    def _calculer(self, nom: str, etat: EtatNavire, numero_pas: int,
                  reglages: ReglagesEnvironnement) -> EnvironnementLocal:
        n, e, psi = float(etat.eta[0]), float(etat.eta[1]), float(etat.eta[5])
        fini = math.isfinite(n) and math.isfinite(e) and math.isfinite(psi)
        champs: dict[str, Any] = {}
        rho = self.masse_volumique(n, e) if fini else self.masse_volumique_eau
        enfoncement = self._enfoncement(nom, rho) if fini else 0.0
        zone = self.zone
        if zone is not None and not zone.eau_profonde and fini:
            Lpp, B = self.dimensions.get(nom, (0.0, 0.0))
            pn, pe = points_carene(n, e, psi, Lpp, B)
            berge = self.berges.get(nom)
            if berge is not None:                                   # profil de berge, évalué avec les carènes
                c, s = math.cos(psi), math.sin(psi)
                x, y = berge
                pn = np.concatenate((pn, n + x * c - y * s))
                pe = np.concatenate((pe, e + x * s + y * c))
            hauteurs = self.hauteurs_points(numero_pas, pn, pe, centre=(n, e))
            if enfoncement > 0.0:
                hauteurs = np.maximum(hauteurs - enfoncement, 0.0)
            champs["hauteurs_eau"] = hauteurs[:5]
            if berge is not None:
                champs["profil_berge"] = hauteurs[5:]
        obstacles = self.obstacles_proches(nom, etat)
        if obstacles:
            champs["obstacles"] = obstacles
        rafale = None
        if fini:
            locaux = self.reglages_locaux(reglages, n, e) if reglages.zones else None
            gamma = None
            # Courant : marée aux trois points + courant réglé (zones comprises).
            if self.atlas is not None or reglages.courant_vitesse != 0.0 or locaux is not None:
                gamma = convergence_navire(self.plan, n, e)
                if locaux is None:
                    courant = vecteur_courant(reglages, gamma)
                else:
                    cn, ce = _grille(*locaux["courant"], gamma)
                    courant = np.array([cn, ce, 0.0])
                courants = np.tile(courant, (len(POINTS_COURANT), 1))
                if self.atlas is not None:
                    # Courant de marée au milieu, le même aux trois points (l'intégrateur lit celui du milieu ; le
                    # champ de l'atlas, au pas de 250 à 500 m, ne varie guère sur la longueur d'un navire).
                    est, nord = self.atlas.courant_point(self._au_pas(numero_pas)["atlas"], n, e)
                    c, s = math.cos(gamma), math.sin(gamma)
                    courants = courants + np.array([nord * c + est * s, est * c - nord * s, 0.0])
                champs["courant"] = courants
            # Vent moyen (zones comprises) et rafale du navire.
            if reglages.vent_vitesse != 0.0 or locaux is not None:
                gamma = convergence_navire(self.plan, n, e) if gamma is None else gamma
                if locaux is None:
                    w_n, w_e = vecteur_vent(reglages, gamma).tolist()      # mêmes opérations que le fournisseur uniforme
                    facteur = reglages.facteur_rafale
                else:
                    w_n, w_e = _grille(*locaux["vent"], gamma)
                    facteur = locaux["facteur_rafale"]
                vent = np.array([w_n, w_e])
                if w_n != 0.0 or w_e != 0.0:
                    champs["vent_vrai_10m"] = vent
                    rafales = self.rafales.get(nom)
                    if self.rafales_actives and rafales is not None and facteur > FACTEUR_RAFALE_NUL:
                        rafale = rafales.rafale(self.instant(numero_pas), vent, facteur)
                        champs["rafale"] = rafale
        return EnvironnementLocal(masse_volumique_eau=rho, **champs)


def bassins_zone(zone) -> tuple:
    """J12 (question 226) : bassins à flot de [[maree.bassins]] (nom, lat, lon d'un point du bassin, niveau_m au-dessus
    du ZH du port, zh_ign69 de ce port, source) : contour = trou de la terre de la zone (plan d'eau enclos de l'extrait
    OSM) qui contient le point ; niveau entretenu publié (portes fermées : obstacles de la terre). Un point qui n'est
    dans aucun trou est ignoré (rapporté par les essais de la zone)."""
    bassins = []
    for table in getattr(zone, "maree_modele", {}).get("bassins", []):
        n, e = (float(x) for x in zone.plan.vers_plan(float(table["lat"]), float(table["lon"])))
        for terre in zone.terres:
            for trou in getattr(terre, "trous", ()):
                geometrie = GeometrieZone(np.asarray(trou[:, 0], dtype=float), np.asarray(trou[:, 1], dtype=float))
                if geometrie.poids(n, e, 0.0) > 0.0:
                    boite = (float(trou[:, 0].min()), float(trou[:, 0].max()), float(trou[:, 1].min()),
                             float(trou[:, 1].max()))
                    bassins.append((geometrie, boite, float(table["niveau_m"]) + float(table["zh_ign69"])))
    return tuple(bassins)


def fournisseur_j12(zone, debut: datetime, graine: int, dt: float = 0.02, rafales_actives: bool = True):
    """Fournisseur d'environnement d'un exercice à partir de la 0.22.0 (voir l'en-tête)."""
    return EnvironnementZone.depuis_zone_j12(zone, debut, graine, dt, rafales_actives)


def lire_json(chemin: Path) -> dict:
    with open(chemin, encoding="utf-8") as f:
        return json.load(f)

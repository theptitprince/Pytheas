# ETDEL © 2026 — marée et courant d'un monde : mer (VE et ME), cours d'eau, plans d'eau à régime propre, masques
"""Marée d'une zone livrée par le monde (0.29.0 ; docs/10_physique.md, § 5.8 ; docs/30_monde.md, § 7.7 et § 7.12.1).

Fichiers lus (rien d'autre) :
- `maree/VE` et `maree/ME` (format « maree_harmoniques ») : hauteur au-dessus du NM et courant (axes de la grille) ;
- `maree/ports.json` (« maree_ports ») : décalage de la PM d'un port sur celle de Brest, pour `maree_port` ;
- `maree/fleuves.json` (« maree_fleuves », facultatif) : nœuds sur l'axe de la partie simulée d'un cours d'eau
  (`pytheas.commun.maree.Fleuve`) ;
- `plans_eau.json` (format 1, facultatif) : plans d'eau à régime propre, masques d'atténuation du courant et, clé
  facultative `portes`, portes d'écluse (id, nom, segment, entre, mats).

Le dossier `maree/` est celui du monde ; à défaut, pour les essais seulement, celui que donne la variable
d'environnement VARIABLE_ESSAI (VE, ME, ports.json, et s'il y a lieu fleuves.json et plans_eau.json, tous dans ce
dossier). Jamais écrit dans un fichier versionné.

Réglages de l'exercice ([environnement] du scénario, journalisés et rejoués avec lui) : `maree_coefficient` (20 à
120 ; VE = 95, ME = 45 ; défaut 95), `maree_port` (port de `ports.json`, défaut Brest) et `maree_pm_h` (heure de la PM
de ce port, en heures depuis le début de l'exercice, défaut 0) : heure-marée τ = t − (début + maree_pm_h − décalage).

En un point, dans cet ordre :
1. mer : bilinéaire des amplitudes au coefficient (grille de 1 500 m ; aucun traitement du bord de l'eau : Monde a
   prolongé hauteur et courant vers la terre de proche en proche, sauf 997 nœuds à courant nul) ;
2. cours d'eau : dans son couloir, la loi de ses nœuds, raccordée à la mer sur le premier segment (poids linéaire, 0 au
   premier nœud, 1 au deuxième) ; courant le long de l'axe (tangente interpolée entre les nœuds) ;
3. masques : courant de marée multiplié par 1 − w·(1 − facteur), w poids du polygone (raccord linéaire sur
   `bordure_m`, comme une zone de l'instructeur) ;
4. plan d'eau à régime propre : niveau fixe (`niveau_m`, m NM) ou écluse (niveau de la marée à la porte, mais jamais
   sous la PM du cycle à la porte moins MARGE_ECLUSE), courant de marée nul.

État des portes (`portes_ouvertes`, § 5.8, décisions du 25/11/2026) : une porte est ouverte si tout plan tenu
(écluse) de ses côtés a sa marée libre, au point `porte` de ce plan, strictement au-dessus de sa cote ; un côté « mer »,
un plan `maree` ou `niveau_fixe` n'impose rien. Une porte vaut pour toutes les parties (`<id>-<k>`) de son plan.

Fonction pure du temps : coefficient, origine des temps et PM des écluses sont fixés à la construction.

Réglage par l'instructeur, avant ou pendant l'exercice (message environnement, `maree`) : coefficient, port et heure UTC
de la PM de ce port, convertie une fois en `maree_pm_h` (`reglage_instructeur`) ; le modèle n'est jamais modifié, un
nouveau est construit par la même fabrique qu'au chargement (`fournisseur_regle`, hors du fil de la physique), et le
fournisseur qui le porte remplace l'ancien au début d'un pas (`Monde.regler_maree`), journalisé et rejoué.
"""

from __future__ import annotations

import dataclasses
import json
import math
import os
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Mapping

import numpy as np

from pytheas.commun.maree import ErreurMaree, Fleuve, bilineaire, charger, decalage_pm, verifier_coefficient
from pytheas.commun.soleil import lire_date
from pytheas.serveur.environnement.champs import GeometrieZone, poids_zone_points

VARIABLE_ESSAI = "PYTHEAS_MAREE_ESSAI"
COEFFICIENT_DEFAUT = 95.0       # VE (docs/10_physique.md, § 5.8 : défaut de la tâche du 21/11/2026)
PORT_DEFAUT = "Brest"           # origine des temps des scénarios (§ 7.7.1)
PORT_REFERENCE = "Le Havre"     # port où l'instructeur fixe l'instant de la PM (zone pilote ; ETDEL, 16/12/2026)
PAS_RECHERCHE_PM = 120.0        # s : recherche de la PM du modèle à un port, sommet par parabole
# Écluse : ouverte tant que la marée est à moins de 50 cm sous la PM, bassin tenu à PM − 50 cm (§ 5.8, ETDEL).
MARGE_ECLUSE = 0.50
PAS_PM_ECLUSE = 60.0            # s : PM du cycle cherchée au pas d'une minute, comme ZH et PM95 chez Monde
REGIMES = ("maree", "niveau_fixe", "ecluse")

_CACHE: dict[str, tuple[tuple, dict]] = {}


@dataclass(frozen=True, eq=False)
class PlanEau:
    geometrie: GeometrieZone
    regime: str
    niveau: float                  # niveau fixe, ou plancher de l'écluse (PM − MARGE_ECLUSE), m NM
    porte: tuple[float, float] | None = None     # (n, e) : côté marée de l'écluse
    id: str = ""


@dataclass(frozen=True)
class Porte:
    id: str
    nom: str
    segment: tuple[tuple[float, float], tuple[float, float]]    # (n, e) de ses deux extrémités
    entre: tuple[str, ...]                                      # ids de plans (sans suffixe de partie) ou « mer »
    mats: tuple[tuple[float, float], ...] = ()                  # (n, e)
    cabine: bool = False                                        # visible en cabine (clé « cabine » de plans_eau.json)
    epaisseur: float | None = None                              # m (clé « epaisseur », facultative)


def _partie_de(plan_id: str, ref: str) -> bool:
    """Le plan `plan_id` est-il `ref` ou une de ses parties `ref-<k>` (les ids eux-mêmes portent des tirets) ?"""
    return plan_id == ref or (plan_id.startswith(ref + "-") and plan_id[len(ref) + 1:].isdigit())


@dataclass(frozen=True, eq=False)
class Masque:
    geometrie: GeometrieZone
    facteur: float
    bordure: float


@dataclass(frozen=True, eq=False)
class MareeMonde:
    coefficient: float
    origine: float                 # s Unix : PM de Brest, heure-marée 0
    periode: float
    rangs: np.ndarray              # rangs de la mer
    x0: float
    y0: float
    pas: float
    amplitudes: np.ndarray         # (3, rangs, ny, nx) complexes, au coefficient
    zh: float                      # ZH de la zone (m NM) : surélévation = niveau − zh
    fleuves: tuple[Fleuve, ...] = ()
    plans: tuple[PlanEau, ...] = ()
    masques: tuple[Masque, ...] = ()
    port: str = PORT_DEFAUT        # port de référence des réglages (`maree_port`)
    port_reference: str = PORT_DEFAUT      # PORT_REFERENCE, ou Brest si le monde ne l'a pas
    lon_reference: float = -4.494722       # longitude de ce port (degrés ; Brest : maree/ports.json)
    pm_reference: float = math.nan         # s Unix : une PM de ce port, celle que fixe l'instructeur
    portes: tuple[Porte, ...] = ()

    def _phase(self, t: float, rangs: np.ndarray) -> np.ndarray:
        return np.exp(2j * np.pi * rangs * (float(t) - self.origine) / self.periode)

    def reperes(self, n, e) -> tuple:
        """Ce qui, dans `evaluer`, ne dépend que de la position des points (n, e), par les mêmes calculs : par cours
        d'eau (dedans, s, f, w) de `Fleuve.reperer`, par plan d'eau l'appartenance, par masque son poids. À redonner
        à `evaluer(..., reperes=)` pour les mêmes points : mêmes valeurs au bit près, sans les recalculer."""
        n = np.atleast_1d(np.asarray(n, dtype=float)).ravel()
        e = np.atleast_1d(np.asarray(e, dtype=float)).ravel()
        return (tuple(fleuve.reperer(e, n) for fleuve in self.fleuves),
                tuple(poids_zone_points(plan.geometrie, n, e, 0.0) > 0.0 for plan in self.plans),
                tuple(poids_zone_points(masque.geometrie, n, e, masque.bordure) for masque in self.masques))

    def _eau_libre(self, t: float, x: np.ndarray, y: np.ndarray, reperes: tuple | None = None):
        """Mer et cours d'eau : hauteur (m NM), courant vers l'Est et vers le Nord grille (m/s)."""
        a = bilineaire(self.amplitudes, (x - self.x0) / self.pas, (y - self.y0) / self.pas)
        h, u, v = np.einsum("gkp,k->gp", a, self._phase(t, self.rangs)).real
        for k, fleuve in enumerate(self.fleuves):
            dedans, s, f, w = fleuve.reperer(x, y) if reperes is None else reperes[k]
            if dedans.any():
                hf, uf, vf = fleuve.valeurs(s[dedans], f[dedans], self._phase(t, fleuve.rangs))
                w = w[dedans]
                h[dedans] += w * (hf - h[dedans])
                u[dedans] += w * (uf - u[dedans])
                v[dedans] += w * (vf - v[dedans])
        return h, u, v

    def evaluer(self, t: float, n, e, reperes: tuple | None = None):
        """(hauteur au-dessus du NM, courant vers le Nord grille, courant vers l'Est grille) aux points (n, e) du plan
        de calcul (= (y, x) du Lambert Manche), à l'instant t (s Unix) ; tableaux de la forme de n. `reperes` :
        `self.reperes(n, e)` déjà calculé (processus radar : une fois par case), sinon calculé ici."""
        forme = np.shape(n)
        n = np.atleast_1d(np.asarray(n, dtype=float)).ravel()
        e = np.atleast_1d(np.asarray(e, dtype=float)).ravel()
        h, u, v = self._eau_libre(t, e, n, None if reperes is None else reperes[0])
        for k, masque in enumerate(self.masques):
            w = poids_zone_points(masque.geometrie, n, e, masque.bordure) if reperes is None else reperes[2][k]
            attenuation = 1.0 - w * (1.0 - masque.facteur)
            u, v = u * attenuation, v * attenuation
        for k, plan in enumerate(self.plans):
            dedans = poids_zone_points(plan.geometrie, n, e, 0.0) > 0.0 if reperes is None else reperes[1][k]
            if dedans.any():
                niveau = plan.niveau
                if plan.porte is not None:
                    pn, pe = plan.porte
                    niveau = max(float(self._eau_libre(t, np.array([pe]), np.array([pn]))[0][0]), niveau)
                h, u, v = np.where(dedans, niveau, h), np.where(dedans, 0.0, u), np.where(dedans, 0.0, v)
        return h.reshape(forme), v.reshape(forme), u.reshape(forme)

    def niveau(self, t: float, n, e, reperes: tuple | None = None):
        return self.evaluer(t, n, e, reperes)[0]

    def portes_ouvertes(self, t: float) -> dict[str, bool]:
        """{id : ouverte} à l'instant t (voir l'en-tête) ; même calcul que le niveau d'une écluse dans `evaluer`."""
        libre = {}
        for plan in self.plans:
            if plan.regime == "ecluse":
                pn, pe = plan.porte
                libre[plan.id] = float(self._eau_libre(t, np.array([pe]), np.array([pn]))[0][0]) > plan.niveau
        return {porte.id: all(ok for pid, ok in libre.items() for cote in porte.entre if _partie_de(pid, cote))
                for porte in self.portes}

    def portes_effectives(self, t: float, forcees=frozenset()) -> dict[str, bool]:
        """{id : ouverte} effectif : ouverte par la marée ET non forcée fermée par l'instructeur (§ 5.8, 25/11/2026) ;
        seul calcul de l'état d'une porte. Le forçage ne touche jamais les niveaux."""
        return {pid: ouverte and pid not in forcees for pid, ouverte in self.portes_ouvertes(t).items()}


def dossiers(zone) -> tuple[Path, Path] | None:
    """(dossier de la marée, fichier des plans d'eau) d'une zone du monde ; None sans marée livrée (voir l'en-tête)."""
    if getattr(zone, "cote_terre", None) is None or not getattr(zone, "paquet", None):
        return None
    racine = Path(zone.paquet["dossier"])
    if (racine / "maree" / "VE.json").is_file():
        return racine / "maree", racine / "plans_eau.json"
    essai = os.environ.get(VARIABLE_ESSAI)
    if essai and (Path(essai) / "VE.json").is_file():
        return Path(essai), Path(essai) / "plans_eau.json"
    return None


def _scenarios(dossier: Path) -> dict:
    """Scénarios ME et VE du dossier, gardés tant que leurs fichiers ne changent pas (partagés entre exercices)."""
    fichiers = [dossier / f"{r}.{s}" for r in ("ME", "VE") for s in ("json", "f32")]
    try:
        signature = tuple((f.stat().st_mtime_ns, f.stat().st_size) for f in fichiers)
    except OSError as panne:
        raise ErreurMaree(f"{dossier} : scénarios de marée incomplets ({panne})") from panne
    deja = _CACHE.get(str(dossier))
    if deja is None or deja[0] != signature:
        deja = (signature, charger(dossier))
        _CACHE[str(dossier)] = deja
    return deja[1]


def _lire(chemin: Path) -> dict:
    return json.loads(chemin.read_text(encoding="utf-8"))


def _geometrie(contour) -> GeometrieZone:
    points = np.array(contour, dtype=float).reshape(-1, 2)       # (x, y) Lambert Manche → (n, e) = (y, x)
    if len(points) < 3:
        raise ErreurMaree("plans_eau.json : contour de moins de trois points")
    return GeometrieZone(points[:, 1].copy(), points[:, 0].copy())


def maree_monde(zone, debut_unix: float, reglages: Mapping[str, Any] | None = None) -> MareeMonde | None:
    """Marée de l'exercice dans une zone du monde (voir l'en-tête), None si le monde n'en livre pas."""
    trouve = dossiers(zone)
    if trouve is None:
        return None
    try:
        return _construire(zone, debut_unix, reglages or {}, *trouve)
    except (OSError, KeyError, TypeError, IndexError) as panne:     # fichier absent ou incomplet : refus avec motif
        raise ErreurMaree(f"{trouve[0]} : marée du monde illisible ({type(panne).__name__} : {panne})") from panne


def _construire(zone, debut_unix: float, reglages: Mapping[str, Any], dossier: Path, chemin_plans: Path) -> MareeMonde:
    coefficient = verifier_coefficient(float(reglages.get("maree_coefficient", COEFFICIENT_DEFAUT)))
    sc = _scenarios(dossier)
    c_me, c_ve = sc["coefficients"]
    a = sc["amplitudes"]
    amplitudes = a[0] + np.complex64((coefficient - c_me) / (c_ve - c_me)) * (a[1] - a[0])
    ports = _lire(dossier / "ports.json") if (dossier / "ports.json").is_file() else {"reference": PORT_DEFAUT}
    reference = next((p for p in ports.get("ports", ()) if p["nom"] == PORT_REFERENCE), None)
    # Instant de PM (maree_pm) : au port de référence, sauf port nommé (ancien scénario converti) ; maree_pm_h : Brest.
    instant = reglages.get("maree_pm")
    recaler = instant is not None and "maree_port" not in reglages and reference is not None
    port = str(reglages.get("maree_port") or (PORT_REFERENCE if recaler else PORT_DEFAUT))
    decalage = 0.0 if port == PORT_DEFAUT else decalage_pm(ports, port, coefficient)
    pm = (float(debut_unix) + 3600.0 * float(reglages.get("maree_pm_h", 0.0)) if instant is None
          else lire_date(str(instant)).timestamp())
    fleuves = ()
    if (dossier / "fleuves.json").is_file():
        doc = _lire(dossier / "fleuves.json")
        if doc.get("format") != "maree_fleuves" or float(doc["periode_s"]) != float(sc["periode_s"]):
            raise ErreurMaree(f"{dossier / 'fleuves.json'} : format « maree_fleuves » et période des scénarios attendus")
        coefficients = (float(doc["coefficients"]["ME"]), float(doc["coefficients"]["VE"]))
        fleuves = tuple(Fleuve.depuis_dict(f, doc["harmoniques"], coefficients, coefficient) for f in doc["fleuves"])
    modele = MareeMonde(coefficient, pm - decalage,
                        float(sc["periode_s"]), np.asarray(sc["harmoniques"], dtype=int), float(sc["x0"]),
                        float(sc["y0"]), float(sc["pas"]), amplitudes, float(zone.verticale["zh"]), fleuves,
                        port=port)
    if recaler:      # décalage de PM connu en ME et VE seulement : l'origine est recalée, la PM tombe à l'instant fixé
        ecart = pm - pm_au_port(modele, float(reference["y"]), float(reference["x"]), pm)
        modele = dataclasses.replace(modele, origine=modele.origine + ecart)
    if reference is not None:
        modele = dataclasses.replace(
            modele, port_reference=PORT_REFERENCE, lon_reference=float(reference["longitude"]),
            pm_reference=pm if recaler else modele.origine + decalage_pm(ports, PORT_REFERENCE, coefficient))
    else:
        modele = dataclasses.replace(modele, pm_reference=modele.origine)
    if not chemin_plans.is_file():
        return modele
    doc = _lire(chemin_plans)
    if doc.get("format") != 1:
        raise ErreurMaree(f"{chemin_plans} : format {doc.get('format')!r} inconnu")
    plans, masques = [], []
    for p in doc.get("plans", ()):
        if p.get("regime") not in REGIMES:
            raise ErreurMaree(f"{chemin_plans} : plan {p.get('id')!r}, régime {p.get('regime')!r} (attendus : {REGIMES})")
        if p["regime"] == "niveau_fixe":
            plans.append(PlanEau(_geometrie(p["contour"]), "niveau_fixe", float(p["niveau_m"]), id=str(p["id"])))
        elif p["regime"] == "ecluse":
            px, py = (float(c) for c in p["porte"])
            tau = modele.origine + np.arange(0.0, modele.periode, PAS_PM_ECLUSE)
            pm = max(float(modele._eau_libre(t, np.array([px]), np.array([py]))[0][0]) for t in tau)
            plans.append(PlanEau(_geometrie(p["contour"]), "ecluse", pm - MARGE_ECLUSE, (py, px), str(p["id"])))
        # « maree » : suit la marée, comme hors de tout plan.
    for m in doc.get("masques", ()):
        facteur = float(m.get("facteur", 0.0))
        if not 0.0 <= facteur <= 1.0:
            raise ErreurMaree(f"{chemin_plans} : masque {m.get('id')!r}, facteur {facteur} hors de [0, 1]")
        masques.append(Masque(_geometrie(m["contour"]), facteur, float(m.get("bordure_m", 0.0))))
    ids = [str(p["id"]) for p in doc.get("plans", ())]
    portes = []
    for q in doc.get("portes", ()):
        entre = tuple(str(c) for c in q["entre"])
        for cote in entre:
            if cote != "mer" and not any(_partie_de(pid, cote) for pid in ids):
                raise ErreurMaree(f"{chemin_plans} : porte {q.get('id')!r}, plan {cote!r} absent")
        try:
            (x1, y1), (x2, y2) = q["segment"]
            if any(len(m) not in (2, 3) for m in q.get("mats", ())):
                raise ValueError("mât : [x, y] ou [x, y, z] attendu")
            # (x, y[, z]) Lambert → (n, e) ; z, cote du sommet du mât (m NM), est lu par les postes, pas ici
            mats = tuple((float(m[1]), float(m[0])) for m in q.get("mats", ()))
            portes.append(Porte(str(q["id"]), str(q.get("nom", "")), ((float(y1), float(x1)), (float(y2), float(x2))),
                                entre, mats, bool(q.get("cabine", False)),
                                None if q.get("epaisseur") is None else float(q["epaisseur"])))
        except ValueError as panne:
            raise ErreurMaree(f"{chemin_plans} : porte {q.get('id')!r} illisible ({panne})") from panne
    return dataclasses.replace(modele, plans=tuple(plans), masques=tuple(masques), portes=tuple(portes))


def pm_au_port(modele: MareeMonde, n: float, e: float, autour: float) -> float:
    """Instant (s Unix) de la PM du modèle au point (n, e) la plus proche de `autour` (à une demi-période près)."""
    t = autour + PAS_RECHERCHE_PM * np.arange(-math.ceil(0.5 * modele.periode / PAS_RECHERCHE_PM) - 1,
                                              math.ceil(0.5 * modele.periode / PAS_RECHERCHE_PM) + 2)
    h = np.array([float(modele._eau_libre(x, np.array([e]), np.array([n]))[0][0]) for x in t])
    k = 1 + int(np.argmax(h[1:-1]))
    a, b, c = h[k - 1], h[k], h[k + 1]
    courbure = a - 2.0 * b + c
    return float(t[k] + PAS_RECHERCHE_PM * (0.5 * (a - c) / courbure if courbure < 0.0 else 0.0))


def reglages_en_instant(reglages: Mapping[str, Any], debut: datetime) -> dict[str, Any]:
    """Réglages de marée d'un scénario avec l'instant de la PM (maree_pm) ; un scénario antérieur (maree_pm_h, heures
    depuis le début ; absente : PM au début ; port absent : Brest) garde la même marée : PM = `debut` + maree_pm_h."""
    if "maree_pm" in reglages:
        return dict(reglages)
    pm = debut + timedelta(hours=float(reglages.get("maree_pm_h", 0.0)))
    return {**{c: v for c, v in reglages.items() if c != "maree_pm_h"},
            "maree_port": str(reglages.get("maree_port", PORT_DEFAUT)), "maree_pm": pm.isoformat().replace("+00:00", "Z")}


def fournisseur_regle(fournisseur, reglages: Mapping[str, Any]):
    """Fournisseur de l'exercice (`champs.EnvironnementZone`) portant la marée de ces réglages (clés du scénario :
    maree_coefficient, maree_port, maree_pm ou maree_pm_h) : modèle neuf par la fabrique du chargement, caches neufs (le cache des
    navires n'est pas repéré par la marée). ErreurMaree avec son motif (l'ancienne marée reste) : exercice à marée
    fixe, port inconnu, coefficient hors bornes, cours d'eau trop espacés au nouveau coefficient (contrôle des 90°)."""
    if getattr(fournisseur, "monde", None) is None:
        raise ErreurMaree("marée fixe dans cet exercice (maree_m au scénario, ou zone sans marée du monde)")
    modele = maree_monde(fournisseur.zone, fournisseur.debut_unix, reglages)
    if modele is None:
        raise ErreurMaree("marée du monde introuvable")
    return dataclasses.replace(fournisseur, monde=modele, _cache={})


def reglage_instructeur(fournisseur, coefficient: float, pm: str):
    """(fournisseur neuf, réglages) du réglage de l'instructeur : coefficient et instant de la PM au port de référence
    (`pm`, ISO 8601 avec fuseau) ; ErreurMaree comme `fournisseur_regle`."""
    if getattr(fournisseur, "monde", None) is None:
        raise ErreurMaree("marée fixe dans cet exercice (maree_m au scénario, ou zone sans marée du monde)")
    try:
        lire_date(pm)
    except ValueError as panne:
        raise ErreurMaree(f"pleine mer « {pm} » : date et heure ISO 8601 avec fuseau attendues") from panne
    reglages = {"maree_coefficient": float(coefficient), "maree_pm": str(pm)}
    return fournisseur_regle(fournisseur, reglages), reglages

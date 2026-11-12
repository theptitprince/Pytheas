# ETDEL © 2026 — champs de l'environnement et courbes de marée pour le poste instructeur (J12, messages champs, marees)
"""Messages « champs » et « marees » du protocole (J12, 0.22.0), construits dans le thread réseau à partir du dernier
instantané, sans rien lire de ce qui évolue dans le monde (comme `publication`).

- **champs** (vérité, poste instructeur ; fenêtres de cabine en mode labo) : affichage façon Windy des champs de
  l'exercice sur une grille régulière du plan de calcul couvrant l'emprise (pas choisi pour tenir en
  CHAMPS_CASES_MAX cases, au moins CHAMPS_PAS_MIN m) : courant (marée des atlas + courant réglé, zones de
  l'instructeur comprises ; cm/s entiers, Nord vrai puis Est vrai, sens « vers où il porte »), vent moyen (dm/s
  entiers, Nord vrai puis Est vrai, sens « vers où va l'air »), marée (cm au-dessus du ZH de référence de la zone) ;
  hauteur de la marée aux ports (m au-dessus du ZH de chaque port, montante ou descendante), coefficient (échelle des
  atlas, 45 à 95 en marée moyenne) ; par navire : courant et vent au navire (vitesse m/s, direction vraie : courant
  vers où il porte, vent d'où il vient), vent instantané rafale comprise (m/s), marée au navire (m au-dessus du ZH de
  référence), visibilité locale (m), masse volumique de l'eau, efforts de chaque module (X, Y, N en N et N·m : mode
  labo) ; mentions de source.
- **marees** (poste instructeur, au lancement puis toutes les PERIODE_MAREES s de l'exercice) : courbe de marée de
  chaque port à hauteurs (rôle « hauteurs » des constantes du paquet), de MAREES_AVANT avant à MAREES_APRES après
  l'heure de l'exercice, au pas PAS_MAREES (cm au-dessus du ZH du port), pleines et basses mers, coefficients des PM
  du port du coefficient.
- **efforts** (mode labo, mêmes destinataires que champs, toutes les PERIODE_EFFORTS s) : efforts de chaque module
  par navire, pour les courbes en direct.

Sans fournisseur d'environnement J12 (rejeu d'une session antérieure, essais) : None.
"""

from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING, Any

import numpy as np

from pytheas.commun.maree import extremes
from pytheas.commun.protocole import (
    CHAMPS, CHAMPS_CASES_MAX, CHAMPS_PAS_MIN, EFFORTS, MAREES, MAREES_APRES, MAREES_AVANT, PAS_MAREES,
)
from pytheas.commun.types import Commandes
from pytheas.serveur.environnement.champs import EnvironnementZone, donnees_maree
from pytheas.serveur.environnement.uniforme import convergence_navire

if TYPE_CHECKING:
    from pytheas.serveur.publication import Instantane
    from pytheas.serveur.scenario.exercice import Exercice

MENTION_NAVIGATION = "Ne pas utiliser pour la navigation."


def _fournisseur(exercice: Exercice) -> EnvironnementZone | None:
    fournisseur = getattr(getattr(exercice, "monde", None), "environnement", None)
    return fournisseur if isinstance(fournisseur, EnvironnementZone) else None


def grille_champs(exercice: Exercice) -> dict[str, float]:
    """Grille des champs : n_min, e_min, pas (m, multiple de 100), lignes, colonnes (au plus CHAMPS_CASES_MAX)."""
    zone = exercice.zone
    hauteur, largeur = zone.n_max - zone.n_min, zone.e_max - zone.e_min
    pas = max(CHAMPS_PAS_MIN, math.sqrt(hauteur * largeur / CHAMPS_CASES_MAX))
    pas = 100.0 * math.ceil(pas / 100.0)
    while (int(hauteur // pas) + 1) * (int(largeur // pas) + 1) > CHAMPS_CASES_MAX:
        pas += 100.0
    return {"n_min": float(zone.n_min), "e_min": float(zone.e_min), "pas": pas,
            "lignes": int(hauteur // pas) + 1, "colonnes": int(largeur // pas) + 1}


def _vrai(vecteur_grille: np.ndarray, gamma: float) -> tuple[float, float]:
    """(Nord vrai, Est vrai) d'un vecteur (n, e) du repère de calcul : rotation de +γ."""
    n, e = float(vecteur_grille[0]), float(vecteur_grille[1])
    c, s = math.cos(gamma), math.sin(gamma)
    return n * c - e * s, e * c + n * s


def _vecteur(nord: float, est: float, vers: bool) -> dict[str, float] | None:
    vitesse = math.hypot(nord, est)
    if not math.isfinite(vitesse):
        return None
    direction = math.atan2(est, nord) if vers else math.atan2(-est, -nord)
    return {"vitesse": round(vitesse, 3), "direction": round(direction % (2.0 * math.pi), 4)}


def message_champs(exercice: Exercice, instantane: Instantane, efforts: bool = True) -> dict[str, Any] | None:
    """Message « champs » (voir l'en-tête), None sans fournisseur J12."""
    fournisseur = _fournisseur(exercice)
    if fournisseur is None:
        return None
    pas_simulation = int(instantane.numero_pas)
    reglages = instantane.environnement
    grille = grille_champs(exercice)
    lignes, colonnes, pas = grille["lignes"], grille["colonnes"], grille["pas"]
    N, E = np.meshgrid(grille["n_min"] + pas * np.arange(lignes), grille["e_min"] + pas * np.arange(colonnes),
                       indexing="ij")
    n, e = N.ravel(), E.ravel()
    locaux = fournisseur.reglages_grille(reglages, n, e)
    nord, est = fournisseur.courant_maree(pas_simulation, n, e)
    courant = locaux["courant"] + np.column_stack((nord, est))
    vent = locaux["vent"]
    maree = np.asarray(fournisseur.surelevation(pas_simulation, n, e), dtype=float) * np.ones(n.size)
    t = fournisseur.instant(pas_simulation)
    message: dict[str, Any] = {
        "type": CHAMPS, "pas": pas_simulation, "heure": float(instantane.heure),
        "utc": datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "grille": grille,
        "courant": [int(x) for x in np.round(courant * 100.0).astype(np.int64).ravel()],
        "vent": [int(x) for x in np.round(vent * 10.0).astype(np.int64).ravel()],
        "maree": [int(x) for x in np.round(maree * 100.0).astype(np.int64)] if fournisseur.maree_variable else [],
        "coefficient": None, "ports": [], "navires": [], "sources": []}
    if fournisseur.atlas is not None:
        message["coefficient"] = round(fournisseur.atlas.reperages[0].reperer(t).coefficient, 1)
    if fournisseur.maree is not None:
        hauteurs = fournisseur.maree.predicteur.hauteurs(t)
        apres = fournisseur.maree.predicteur.hauteurs(t + 60.0)
        for port, h, h2 in zip(fournisseur.maree.ports, hauteurs, apres):
            message["ports"].append({"nom": port.nom, "lat": port.lat, "lon": port.lon,
                                     "hauteur": round(float(h), 2), "montante": bool(h2 >= h)})
        donnees = donnees_maree(exercice.zone)
        if donnees is not None:
            message["sources"] = list(donnees.document.get("attributions", []))
    message["navires"] = [_navire(exercice, fournisseur, nom, instantane, efforts) for nom in exercice.navires
                          if nom in instantane.etats]
    return message


def message_efforts(exercice: Exercice, instantane: Instantane) -> dict[str, Any] | None:
    """Message « efforts » (mode labo) : efforts par module de chaque navire, comme dans « champs » ; None sans
    fournisseur J12."""
    fournisseur = _fournisseur(exercice)
    if fournisseur is None:
        return None
    navires = [_navire(exercice, fournisseur, nom, instantane, True) for nom in exercice.navires
               if nom in instantane.etats]
    return {"type": EFFORTS, "pas": int(instantane.numero_pas), "heure": float(instantane.heure),
            "navires": [{"nom": n["nom"], "efforts": n["efforts"]} for n in navires if "efforts" in n]}


def _navire(exercice: Exercice, fournisseur: EnvironnementZone, nom: str, instantane: Instantane,
            efforts: bool) -> dict[str, Any]:
    etat = instantane.etats[nom]
    n, e = float(etat.eta[0]), float(etat.eta[1])
    entree: dict[str, Any] = {"nom": nom}
    if not (math.isfinite(n) and math.isfinite(e)):
        return entree
    env, _ = fournisseur(nom, etat, instantane.numero_pas, instantane.environnement)
    gamma = convergence_navire(fournisseur.plan, n, e)
    entree["courant"] = _vecteur(*_vrai(env.courant_milieu, gamma), vers=True)
    entree["vent"] = _vecteur(*_vrai(env.vent_vrai_10m, gamma), vers=False)
    entree["rafale"] = round(float(np.hypot(*(env.vent_vrai_10m + env.rafale))), 2)
    if fournisseur.maree_variable:
        entree["maree"] = round(float(np.ravel(fournisseur.surelevation(instantane.numero_pas, np.array([n]),
                                                                         np.array([e])))[0]), 2)
    entree["visibilite"] = round(fournisseur.visibilite_locale(instantane.environnement, n, e), 0)
    entree["masse_volumique"] = round(float(env.masse_volumique_eau), 1)
    navire = exercice.navires.get(nom)
    est_cinematique = getattr(exercice.monde, "est_cinematique", None)
    if efforts and navire is not None and not (est_cinematique is not None and est_cinematique(nom)):
        from pytheas.serveur.integrateur import efforts_par_module

        try:
            par_module = efforts_par_module(navire.modele, etat, instantane.commandes.get(nom, Commandes()), env)
        except (ValueError, ArithmeticError):
            par_module = {}
        entree["efforts"] = {module: [round(x, 0) + 0.0 for x in (valeurs[0], valeurs[1], valeurs[5])]
                             for module, valeurs in par_module.items()
                             if all(math.isfinite(x) for x in valeurs)}
    return entree


def message_marees(exercice: Exercice, instantane: Instantane) -> dict[str, Any] | None:
    """Message « marees » (voir l'en-tête), None sans marée harmonique."""
    fournisseur = _fournisseur(exercice)
    if fournisseur is None or fournisseur.maree is None:
        return None
    heure = float(instantane.heure)
    debut = heure - MAREES_AVANT
    t0 = fournisseur.debut_unix + debut
    instants = t0 + PAS_MAREES * np.arange(int((MAREES_AVANT + MAREES_APRES) // PAS_MAREES) + 1)
    hauteurs = np.array([fournisseur.maree.predicteur.hauteurs(t) for t in instants])      # (instants, ports)
    ports = []
    for j, port in enumerate(fournisseur.maree.ports):
        ext = extremes(port, float(instants[0]), float(instants[-1]), pas=PAS_MAREES)
        ports.append({"nom": port.nom, "lat": port.lat, "lon": port.lon, "zh_ign69": fournisseur.maree.zh_ign69[j],
                      "hauteurs": [int(x) for x in np.round(hauteurs[:, j] * 100.0).astype(np.int64)],
                      "extremes": [{"heure": round(float(t) - fournisseur.debut_unix, 0), "hauteur": round(float(h), 2),
                                    "pleine": bool(p)} for t, h, p in zip(ext.t, ext.hauteurs, ext.pleine_mer)]})
    message: dict[str, Any] = {"type": MAREES, "heure_debut": debut, "pas": PAS_MAREES, "ports": ports,
                               "coefficients": [], "port_coefficient": "", "sources": []}
    if fournisseur.atlas is not None:
        reperage = fournisseur.atlas.reperages[0]
        tpm, coefficients = reperage.coefficients_du_port(
            extremes(reperage.port_coefficient, float(instants[0]) - 86400.0, float(instants[-1]) + 86400.0, 600.0))
        message["port_coefficient"] = reperage.port_coefficient.nom
        message["coefficients"] = [{"heure": round(float(t) - fournisseur.debut_unix, 0),
                                    "coefficient": round(float(c), 0)} for t, c in zip(tpm, coefficients)
                                   if instants[0] - 86400.0 <= t <= instants[-1] + 86400.0]
    donnees = donnees_maree(exercice.zone)
    if donnees is not None:
        message["sources"] = list(donnees.document.get("attributions", []))
    return message


def heure_utc(exercice: Exercice, heure: float) -> str:
    debut = getattr(exercice, "debut", None)
    if debut is None:
        return ""
    return (debut + timedelta(seconds=heure)).strftime("%Y-%m-%dT%H:%M:%SZ")

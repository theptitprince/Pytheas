# ETDEL © 2026 — bibliothèque : lecture des fichiers de navires (format navire.toml), zones et scénarios à venir
"""Lecture des fichiers de bibliothèque (TOML). Seul Python lit et écrit ces fichiers (§ 3).

Format `navire.toml` (version 1) — toutes les positions dans le repère O du navire (§ 4.7) :

    [identite]   nom, type, format = 1
    [sources]    publications et mesures utilisées (une clé par source)
    [dimensions] Lpp, B, d (m), C_b, deplacement_volume (m³)
    [masse]      masse_volumique_eau (kg/m³), x_G, y_G, z_G (m),
                 k_xx, k_yy, k_zz (rayons de giration rapportés respectivement à B, Lpp, Lpp)

Sections ajoutées par les agents à partir de J1 : [coque] (coefficients MMG et masses ajoutées, agent hydro),
[helices], [machine], [safrans], [propulseurs] (agent propulsion), [fardage], [mouillage], [postes_de_vue],
[capteurs], [feux]. Chaque valeur porte sa source en commentaire, ou la mention ESTIME avec sa méthode.
y_G vaut 0 par défaut (symétrie) ; z_G, k_xx et k_yy ne sont exigés qu'avec les degrés de liberté qui
en dépendent (roulis, tangage, pilonnement).
"""

from __future__ import annotations

import tomllib
from pathlib import Path

RACINE_BIBLIOTHEQUE = Path(__file__).resolve().parents[2] / "bibliotheque"
FORMAT_NAVIRE = 1

_OBLIGATOIRES = {
    "identite": ("nom", "format"),
    "dimensions": ("Lpp", "B", "d", "deplacement_volume"),
    "masse": ("masse_volumique_eau", "x_G", "k_zz"),
}


class ErreurBibliotheque(ValueError):
    """Fichier de bibliothèque absent, mal formé ou incomplet."""


def chemin_navire(nom: str) -> Path:
    return RACINE_BIBLIOTHEQUE / "navires" / nom / "navire.toml"


def lire_navire(nom_ou_chemin: str | Path) -> dict:
    """Données d'un navire, par son nom dans la bibliothèque ou par le chemin de son navire.toml."""
    chemin = Path(nom_ou_chemin)
    if chemin.suffix != ".toml":
        chemin = chemin_navire(str(nom_ou_chemin))
    try:
        with chemin.open("rb") as fichier:
            donnees = tomllib.load(fichier)
    except FileNotFoundError as erreur:
        raise ErreurBibliotheque(f"navire introuvable : {chemin}") from erreur
    except tomllib.TOMLDecodeError as erreur:
        raise ErreurBibliotheque(f"{chemin} : {erreur}") from erreur

    for section, cles in _OBLIGATOIRES.items():
        if section not in donnees:
            raise ErreurBibliotheque(f"{chemin} : section [{section}] absente")
        manquantes = [cle for cle in cles if cle not in donnees[section]]
        if manquantes:
            raise ErreurBibliotheque(f"{chemin} : [{section}] incomplète, il manque {manquantes}")
    if donnees["identite"]["format"] != FORMAT_NAVIRE:
        raise ErreurBibliotheque(
            f"{chemin} : format {donnees['identite']['format']} non pris en charge (attendu {FORMAT_NAVIRE})")
    return donnees

# ETDEL © 2026 — tests des navires : lecture des fiches, des manifestes, du document 40 et publication par le serveur
"""Outils communs des tests de la bibliothèque de navires (docs/40_navires.md § 8). Rien n'est écrit hors de `tmp_path`."""

from __future__ import annotations

import functools
import json
import re
import tomllib
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]            # dépôt Pytheas
NAVIRES = RACINE / "navires"
RECUS = RACINE / "modeles_tiers" / "navires_recus"
DOCS = RACINE.parent / "docs"                           # sinon deux niveaux au-dessus (copie : _SIMU\chantiers\<nom>)
if not DOCS.is_dir() and (RACINE.parent.parent / "docs").is_dir():
    DOCS = RACINE.parent.parent / "docs"
DOCUMENT = DOCS / "40_navires.md"

TOUS = sorted(d.name for d in NAVIRES.iterdir() if (d / "navire.toml").is_file())
MAQUETTES = ("ferry_hiroshima_maquette", "kvlcc2_l7")   # § 8.1 : maquettes du banc
JOUES = [n for n in TOUS if n not in MAQUETTES]

SCENARIO = """[identite]
nom = "essai"
format = 1

[simulation]
zone = "essai"
graine = 1

[[navires]]
nom = "{navire}"
modele = "{navire}"
joue = {joue}
lat = 45.9459783
lon = -6.0967260
cap_vrai_deg = 0.0
vitesse_noeuds = 5.0
regime = "autopropulsion"
"""


def texte_fiche(nom: str) -> str:
    return (NAVIRES / nom / "navire.toml").read_text(encoding="utf-8")


@functools.cache
def fiche(nom: str) -> dict:
    return tomllib.loads(texte_fiche(nom))


@functools.cache
def manifeste(nom: str) -> dict | None:
    chemin = NAVIRES / nom / "manifeste.json"
    return json.loads(chemin.read_text(encoding="utf-8")) if chemin.is_file() else None


A_MODELE_RECU = [n for n in TOUS if "modele_3d" in fiche(n)]
ESTIMES = [n for n in TOUS if "estimation" in fiche(n)]


def L_OA(nom: str) -> float:
    return float(fiche(nom)["silhouette"]["L_OA"])


def cas(noms, ecarts: dict[str, str] | None = None) -> list:
    """Paramètres d'un test par navire ; `ecarts` : navire → écart connu à la consigne (xfail strict)."""
    ecarts = ecarts or {}
    inconnus = set(ecarts) - set(noms)
    assert not inconnus, f"écarts sur des navires hors de la liste : {inconnus}"
    return [pytest.param(n, marks=pytest.mark.xfail(strict=True, reason=ecarts[n])) if n in ecarts else n for n in noms]


def nombre(s: str) -> float:
    """Nombre écrit à la française dans le document (« 157,65 »)."""
    return float(s.replace(" ", "").replace(" ", "").replace(",", "."))


@functools.cache
def document() -> str:
    if not DOCUMENT.is_file():
        pytest.skip(f"consigne absente : {DOCUMENT}")
    return DOCUMENT.read_text(encoding="utf-8")


@functools.cache
def palette() -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    """Tableaux du § 8.3, lus dans le document : (modèles générés, modèles reçus), dossier → cellules de sa ligne."""
    partie = document().split("### 8.3")[1].split("### 8.4")[0]
    generes: dict[str, list[str]] = {}
    recus: dict[str, list[str]] = {}
    for ligne in partie.splitlines():
        if not ligne.startswith("| `"):
            continue
        cellules = [c.strip() for c in ligne.strip().strip("|").split("|")]
        table = generes if len(cellules) == 5 else recus
        for dossier in re.findall(r"`(\w+)`", cellules[0]):
            table[dossier] = cellules
    return generes, recus


@pytest.fixture(scope="session")
def publier(tmp_path_factory):
    """Fonction (navire, joue) → exercice chargé comme au serveur, d'un scénario écrit dans le dossier temporaire."""
    from pytheas.serveur.scenario.exercice import charger_exercice

    dossier = tmp_path_factory.mktemp("scenarios")

    @functools.cache
    def charger(nom: str, joue: bool = True):
        scenario = dossier / f"{nom}_{'cabine' if joue else 'trafic'}.toml"
        scenario.write_text(SCENARIO.format(navire=nom, joue=str(joue).lower()), encoding="utf-8")
        return charger_exercice(scenario, apercu=True)
    return charger


@pytest.fixture(scope="session")
def publie(publier):
    """Fonction (navire, joue) → sa description dans le message « navires » du serveur."""
    from pytheas.serveur.commandes import message_navires

    def decrire(nom: str, joue: bool = True) -> dict:
        (navire,) = message_navires(publier(nom, joue))["navires"]
        return navire
    return decrire

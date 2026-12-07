# ETDEL © 2026 — tests du noyau : ce que les dépôts publient (en-têtes, mots interdits, numéro de version) (§ 3, § 4.7)
"""§ 3 (Copyright, Publication) et § 4.7 (scripts `.bat`, numéro de version), sur les fichiers suivis par git de
Pytheas et de Phileas, tels qu'ils sont dans le dossier de travail."""

from __future__ import annotations

import re
import subprocess
import unicodedata
from pathlib import Path

import pytest

import pytheas

from .conftest import PHILEAS, RACINE

DEPOTS = {"Pytheas": RACINE, "Phileas": PHILEAS}
# Code tiers versionné tel quel (§ 3, extensions Godot) : pas un fichier écrit à la main.
TIERS = ("addons/",)
ENTETE_DIESE = re.compile(r"^# ETDEL © 2026 — \S")
ENTETE_MARKDOWN = re.compile(r"^<!-- ETDEL © 2026 — \S.*-->")
ENTETE_BAT = re.compile(r"^(?:rem|::) ETDEL \(c\) 2026 - \S", re.MULTILINE)
VERSION = re.compile(r"\d+\.\d+\.\d+")
LF, CRLF = bytes([10]), bytes([13, 10])


def _suivis(depot: Path) -> list[Path]:
    """Fichiers suivis par git et présents dans le dossier de travail."""
    if not (depot / ".git").exists():
        pytest.skip(f"{depot} n'est pas un dépôt git")
    try:
        sortie = subprocess.run(["git", "-C", str(depot), "ls-files", "-z"], capture_output=True, check=True,
                                timeout=60).stdout
    except (OSError, subprocess.CalledProcessError) as erreur:
        pytest.skip(f"git indisponible : {erreur}")
    chemins = [depot / nom for nom in sortie.decode("utf-8").split(chr(0)) if nom]
    assert chemins
    return [chemin for chemin in chemins if chemin.is_file()]


def _a_la_main(depot: Path, *suffixes: str) -> list[Path]:
    return [f for f in _suivis(depot) if f.suffix in suffixes
            and not f.relative_to(depot).as_posix().startswith(TIERS)]


def _premiere_ligne(fichier: Path) -> str:
    with open(fichier, encoding="utf-8-sig") as f:
        return f.readline().rstrip()


@pytest.mark.parametrize("depot", DEPOTS)
def test_entete_des_fichiers_python_gdscript_et_toml(depot):
    """« ETDEL © 2026 — <rôle du fichier> » en première ligne, en commentaire du langage (#)."""
    fichiers = _a_la_main(DEPOTS[depot], ".py", ".gd", ".toml")
    assert fichiers
    fautifs = [f.relative_to(DEPOTS[depot]).as_posix() for f in fichiers if not ENTETE_DIESE.match(_premiere_ligne(f))]
    assert not fautifs


@pytest.mark.parametrize("depot", DEPOTS)
def test_entete_des_fichiers_markdown(depot):
    """En-tête en commentaire HTML, en première ligne."""
    fichiers = _a_la_main(DEPOTS[depot], ".md")
    fautifs = [f.relative_to(DEPOTS[depot]).as_posix() for f in fichiers
               if not ENTETE_MARKDOWN.match(_premiere_ligne(f))]
    assert not fautifs


def _scripts_bat() -> list[tuple[str, bytes]]:
    return [(f"{depot}/{f.relative_to(dossier).as_posix()}", f.read_bytes())
            for depot, dossier in DEPOTS.items() if dossier.is_dir() for f in _a_la_main(dossier, ".bat", ".cmd")]


def test_scripts_bat_ascii_crlf_et_entete():
    """§ 3 et § 4.7 : `.bat` en ASCII pur, fins de ligne CRLF, en-tête « ETDEL (c) 2026 - <rôle> » en commentaire dans
    les premières lignes."""
    scripts = _scripts_bat()
    assert scripts
    fautifs = []
    for nom, octets in scripts:
        if any(octet > 127 for octet in octets):
            fautifs.append(f"{nom} : hors ASCII")
        if octets.count(LF) != octets.count(CRLF) or LF not in octets:
            fautifs.append(f"{nom} : fins de ligne qui ne sont pas CRLF")
        if not any(ENTETE_BAT.match(ligne) for ligne in octets.decode("ascii", "replace").splitlines()[:3]):
            fautifs.append(f"{nom} : en-tête absent")
    assert not fautifs


def test_scripts_bat_commentaires_rem_et_setlocal():
    """§ 4.7 : commentaires `rem` (pas « :: »), `setlocal`."""
    fautifs = []
    for nom, octets in _scripts_bat():
        lignes = [ligne.strip().lower() for ligne in octets.decode("ascii", "replace").splitlines()]
        if any(ligne.startswith("::") for ligne in lignes):
            fautifs.append(f"{nom} : commentaires « :: »")
        if not any(ligne.startswith("setlocal") for ligne in lignes):
            fautifs.append(f"{nom} : setlocal absent")
    assert not fautifs


def _sans_accents(texte: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", texte) if not unicodedata.combining(c)).lower()


def _mots_interdits() -> list[str]:
    """Outil de développement et prénom de l'utilisateur ; le prénom est le nom du dossier de l'utilisateur, jamais
    écrit ici."""
    prenom = _sans_accents(Path.home().name)
    assert len(prenom) >= 3
    return ["claude", "anthropic", "co-authored", prenom]


@pytest.mark.parametrize("depot", DEPOTS)
def test_aucun_fichier_suivi_ne_nomme_l_outil_ni_le_prenom(depot):
    """§ 3, Publication : ni dans le nom des fichiers suivis, ni dans leur texte (casse et accents ignorés)."""
    mots = _mots_interdits()
    fautifs = []
    for fichier in _suivis(DEPOTS[depot]):
        nom = fichier.relative_to(DEPOTS[depot]).as_posix()
        octets = fichier.read_bytes()
        texte = _sans_accents(nom)
        if 0 not in octets[:8192]:                           # fichier de texte
            texte += " " + _sans_accents(octets.decode("utf-8", "replace"))
        fautifs += [f"{nom} : mot interdit n° {mots.index(mot) + 1}" for mot in mots if mot in texte]
    assert not fautifs


def test_numero_de_version_concordant(phileas, racine):
    """§ 4.7 : le numéro vit dans `pytheas/__init__.py` et est recopié dans `Phileas/project.godot`, les deux README
    (badge et annonce de la version) et `CHANGELOG.md` (dernière version livrée, première de la liste)."""
    version = pytheas.__version__
    assert VERSION.fullmatch(version)

    godot = re.search(r'^config/version="([^"]*)"', (phileas / "project.godot").read_text(encoding="utf-8"),
                      re.MULTILINE)
    assert godot and godot.group(1) == version

    for readme in ("README.md", "README.en.md"):
        texte = (racine / readme).read_text(encoding="utf-8")
        badges = re.findall(r"badge/version-(\d+\.\d+\.\d+)", texte)
        assert badges == [version], readme
        annonces = re.findall(r"(?:Version actuelle\s*:|Current version:)\s*(\d+\.\d+\.\d+)", texte)
        assert annonces == [version], readme

    livrees = re.findall(r"^## (\d+\.\d+\.\d+)\b", (racine / "CHANGELOG.md").read_text(encoding="utf-8"),
                         re.MULTILINE)
    assert livrees and livrees[0] == version
    assert livrees == sorted(livrees, key=lambda v: tuple(map(int, v.split("."))), reverse=True)

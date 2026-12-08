# ETDEL © 2026 — tests du noyau : ce que le dépôt unique publie (en-têtes, mots interdits, contenus interdits, numéro de version) (§ 3, § 4.7)
"""§ 3 (Copyright, Publication), § 4.7 (scripts `.bat`, numéro de version) et CLAUDE.md « GitHub », sur les fichiers
suivis par git du dépôt unique `_SIMU` (parent de `Pytheas` ; dans un chantier, le chantier), tels qu'ils sont dans le
dossier de travail.

Les documents d'organisation versionnés dans le dépôt privé par décision d'ETDEL du 07/12/2026 (`.claude/`,
`CLAUDE.md`, `docs/`, `LISEZMOI.md`, `REPRISE.md`, `README.md` racine, `chantier.py`, `nouveau_chantier.bat`) nomment
forcément les dossiers de l'outil de travail (`.claude`, `CLAUDE.md`, `D:\\CLAUDE_CODE`) : le contrôle des mots
interdits ne porte que sur ce qui construit ou fait marcher le programme, `Pytheas/` et `Phileas/` (§ 3, Publication).
Ce fichier énonce lui-même la règle, donc nomme les mots : il est exempté par son chemin."""

from __future__ import annotations

import functools
import re
import subprocess
import unicodedata
from pathlib import Path

import pytest

import pytheas

from .conftest import RACINE

DEPOT = RACINE.parent                                  # dépôt unique ; un chantier est une copie complète
TIERS = ("Phileas/addons/",)                           # code tiers versionné tel quel (§ 3, extensions Godot)
# Hors des en-têtes ETDEL, chacun pour sa raison :
SANS_ENTETE = (
    "Phileas/addons/",   # code tiers
    ".claude/",          # dossier de l'outil de travail : agents et mémoire à en-tête YAML imposé, tâches et journaux
    "CLAUDE.md",         # fichier de règles lu par l'outil, son format
)
CHAMP_MOTS = ("Pytheas/", "Phileas/")                  # ce qui construit ou fait marcher le programme
CE_FICHIER = "Pytheas/tests/noyau/test_depot.py"       # énonce la règle : exempté
# Exceptions aux mots interdits {chemin: raison} : hors du périmètre du chantier « menage », à corriger par leur
# chantier ; chacune doit encore contenir un mot interdit (test de péremption).
EXCEPTIONS_MOTS = {
    "Pytheas/monde_production/outils/monde_3d/banque_balisage.py": "cite `.claude/taches/journal/...` en commentaire",
    "Pytheas/monde_production/outils/monde_recette/recette.py": "cite `.claude/taches/journal/...` en commentaire",
    "Pytheas/monde_production/config/machine_reference.toml": "`D:\\CLAUDE_CODE` en commentaire",
    "Pytheas/monde/essai/paquet/ecdis/opencpn_cabine1.ini": "`D:\\\\CLAUDE_CODE` en dur : chemin absolu de ChartDir1",
}
# Exceptions aux contenus interdits {préfixe: raison}
EXCEPTIONS_CONTENUS = {
    "docs/essai_etdel/enregistrements/": "sessions et état versionnés par le commit b50e1bc du 07/12/2026 (données "
                                         "d'essai), contraires à la règle ; question posée à ETDEL, rien supprimé",
}
DOSSIERS_INTERDITS = {"enregistrements", "chantiers", "google_earth", "_sauvegarde_sources_simu", "sources_monde"}
EXTENSIONS_INTERDITES = {".keystore", ".jks"}

ENTETE_DIESE = re.compile(r"^# ETDEL © 2026 — \S")
ENTETE_MARKDOWN = re.compile(r"^<!-- ETDEL © 2026 — \S.*-->")
ENTETE_BAT = re.compile(r"^rem ETDEL \(c\) 2026 - \S", re.MULTILINE | re.IGNORECASE)
VERSION = re.compile(r"\d+\.\d+\.\d+")
LF, CRLF = bytes([10]), bytes([13, 10])


@functools.cache
def _suivis() -> tuple[Path, ...]:
    """Fichiers suivis par git du dépôt unique et présents dans le dossier de travail."""
    if not (DEPOT / ".git").exists():                  # dossier, ou fichier dans un chantier
        pytest.skip(f"{DEPOT} n'est pas un dépôt git")
    try:
        sortie = subprocess.run(["git", "-C", str(DEPOT), "ls-files", "-z"], capture_output=True, check=True,
                                timeout=180).stdout
    except (OSError, subprocess.CalledProcessError) as erreur:
        pytest.skip(f"git indisponible : {erreur}")
    chemins = [DEPOT / nom for nom in sortie.decode("utf-8").split(chr(0)) if nom]
    assert chemins
    return tuple(chemin for chemin in chemins if chemin.is_file())


def _nom(fichier: Path) -> str:
    return fichier.relative_to(DEPOT).as_posix()


def _a_la_main(*suffixes: str, sauf: tuple[str, ...] = SANS_ENTETE) -> list[Path]:
    return [f for f in _suivis() if f.suffix in suffixes and not _nom(f).startswith(sauf)]


def _premiere_ligne(fichier: Path) -> str:
    with open(fichier, encoding="utf-8-sig") as f:
        return f.readline().rstrip()


def test_entete_des_fichiers_python_gdscript_et_toml():
    """« ETDEL © 2026 — <rôle du fichier> » en première ligne, en commentaire du langage (#) ; un fichier vide est
    fautif."""
    fichiers = _a_la_main(".py", ".gd", ".toml")
    assert fichiers
    assert not [_nom(f) for f in fichiers if not ENTETE_DIESE.match(_premiere_ligne(f))]


def test_entete_des_fichiers_markdown():
    """En-tête en commentaire HTML, en première ligne."""
    fichiers = _a_la_main(".md")
    assert fichiers
    assert not [_nom(f) for f in fichiers if not ENTETE_MARKDOWN.match(_premiere_ligne(f))]


def _scripts_bat() -> list[tuple[str, bytes]]:
    return [(_nom(f), f.read_bytes()) for f in _a_la_main(".bat", ".cmd", sauf=TIERS)]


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


def _mots_interdits() -> dict[str, re.Pattern]:
    """Outil de développement (sous-chaîne) et prénom de l'utilisateur (mot entier, `_` compte comme lettre ; « saint-
    <prénom> », nom de lieu, n'est pas le prénom) ; le prénom est le nom du dossier de l'utilisateur, jamais écrit
    ici."""
    prenom = _sans_accents(Path.home().name)
    assert len(prenom) >= 3
    mots = {mot: re.compile(re.escape(mot)) for mot in ("claude", "anthropic", "co-authored")}
    mots["prénom"] = re.compile(r"(?<!saint[- ])\b" + re.escape(prenom) + r"\b")
    return mots


def _mots_trouves(texte: str) -> list[str]:
    """Mots interdits présents dans `texte` (casse et accents ignorés)."""
    texte = _sans_accents(texte)
    return [mot for mot, motif in _mots_interdits().items() if motif.search(texte)]


@functools.cache
def _trouvailles() -> dict[str, list[str]]:
    """{chemin: mots interdits} pour tous les fichiers suivis (nom et texte), hors ce fichier."""
    trouvees = {}
    for fichier in _suivis():
        nom = _nom(fichier)
        if nom == CE_FICHIER:
            continue
        mots = _mots_trouves(nom)
        octets = fichier.read_bytes()
        if 0 not in octets[:8192]:                           # fichier de texte
            mots += [m for m in _mots_trouves(octets.decode("utf-8", "replace")) if m not in mots]
        if mots:
            trouvees[nom] = mots
    return trouvees


def test_aucun_fichier_du_programme_ne_nomme_l_outil_ni_le_prenom():
    """§ 3, Publication : ni dans le nom des fichiers de `Pytheas/` et `Phileas/`, ni dans leur texte (casse et accents
    ignorés), sauf les exceptions nommées."""
    fautifs = {nom: mots for nom, mots in _trouvailles().items()
               if nom.startswith(CHAMP_MOTS) and nom not in EXCEPTIONS_MOTS}
    assert not fautifs


def test_exceptions_aux_mots_interdits_non_perimees():
    """Une exception ne survit pas à sa correction : le fichier est suivi et contient encore un mot interdit."""
    suivis = {_nom(f) for f in _suivis()}
    perimees = [nom for nom in EXCEPTIONS_MOTS if nom not in suivis or nom not in _trouvailles()]
    assert not perimees


def test_controle_des_mots_interdits():
    """Contre-épreuve : le contrôle voit l'outil et le prénom, pas un mot qui le contient ni un nom de lieu."""
    prenom = Path.home().name
    assert _mots_trouves("# a ajouté par Claude") == ["claude"]
    assert _mots_trouves("Co-Authored-By: x") == ["co-authored"]
    assert _mots_trouves(f"mesure de {prenom}") == ["prénom"]
    assert _mots_trouves(prenom.upper()) == ["prénom"]
    assert not _mots_trouves(f"saint-{prenom}-du-rouvray, Saint {prenom}, saint_{prenom}_honfleur")
    assert not _mots_trouves(f"re{prenom}nt")      # le prénom au milieu d'un mot


def _fautif_contenu(nom: str) -> bool:
    parties = nom.lower().split("/")
    dossiers = parties[:-1]
    return (bool(DOSSIERS_INTERDITS.intersection(dossiers))
            or ("captures" in dossiers and not nom.startswith("docs/captures/"))
            or dossiers[:1] == ["outils"]
            or Path(nom).suffix.lower() in EXTENSIONS_INTERDITES)


def test_aucun_contenu_interdit_n_est_versionne():
    """CLAUDE.md « GitHub » : ni enregistrements, chantiers, vues vers Google Earth, sources du monde, captures (hors
    `docs/captures/`) ni outils, ni magasin de clés (`.keystore`, `.jks`), sauf l'exception nommée."""
    fautifs = [n for n in map(_nom, _suivis()) if _fautif_contenu(n) and not n.startswith(tuple(EXCEPTIONS_CONTENUS))]
    assert not fautifs


def test_exceptions_aux_contenus_interdits_non_perimees():
    """L'exception est encore une infraction : un fichier suivi sous son préfixe est fautif."""
    noms = [_nom(f) for f in _suivis()]
    perimees = [p for p in EXCEPTIONS_CONTENUS if not any(n.startswith(p) and _fautif_contenu(n) for n in noms)]
    assert not perimees


def test_controle_des_contenus_interdits():
    """Contre-épreuve du contrôle."""
    assert _fautif_contenu("Pytheas/enregistrements/x.json") and _fautif_contenu("a/captures/x.png")
    assert _fautif_contenu("outils/blender/b.exe") and _fautif_contenu("Phileas/cle.keystore")
    assert not _fautif_contenu("docs/captures/x.png") and not _fautif_contenu("Pytheas/outils/x.py")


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

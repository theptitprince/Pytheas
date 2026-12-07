# ETDEL © 2026 — chantiers de Pytheas : une copie de travail par agent, sur sa branche, qui partage les données lourdes du dépôt principal
"""Plusieurs agents travaillent en même temps sur Pytheas sans se marcher dessus : chacun a son dossier `chantiers/<nom>` et sa branche
`chantier/<nom>` (git worktree). Tout ce que git ne suit pas (paquets de zone, modèles, enregistrements, environnement Python) reste au même endroit,
dans `Pytheas/`, et le chantier y accède par des liens : rien n'est copié, rien n'est en double.

    python chantier.py nouveau <nom>     crée le chantier (ou répare ses liens s'il existe déjà)
    python chantier.py liste             les chantiers et leur état
    python chantier.py retirer <nom>     retire le chantier ; la branche reste ; refusé s'il reste du travail non enregistré

Partagés entre les chantiers, donc écrits pour tous : paquets de zone, modèles importés et vues des navires, enregistrements. Les consignes sont dans _SIMU/docs, communes à tous.
Propres à chaque chantier : le code et les fiches suivis par git, sur leur branche.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

SIMU = Path(__file__).resolve().parent
DEPOT = SIMU / "Pytheas"
CHANTIERS = SIMU / "chantiers"
MEMOIRES = Path.home() / ".claude" / "projects"
MEMOIRE = MEMOIRES / "D--CLAUDE-CODE" / "memory"
# Dossiers que git ne suit pas, partagés par un lien (jonction NTFS, sans droits d'administrateur).
DOSSIERS = (".venv", "modeles_tiers", "enregistrements")
# Fichiers que git ne suit pas, partagés par un lien physique. CLAUDE.md n'en a pas besoin : il est dans _SIMU, et Claude Code lit les dossiers parents.
FICHIERS = ("config_locale.toml",)
# Ce que git ignore et qui se refait sans perte : le retrait d'un chantier peut l'emporter.
CACHES = {"__pycache__", ".pytest_cache", "build", "dist", ".godot"}


def _git(*args: str, cwd: Path = DEPOT) -> str:
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise SystemExit(f"git {' '.join(args)} : {r.stderr.strip()}")
    return r.stdout


def _est_jonction(p: Path) -> bool:
    try:
        return p.is_junction()
    except OSError:
        return False


def _jonction(lien: Path, cible: Path) -> None:
    if lien.exists() or _est_jonction(lien) or not cible.exists():
        return
    lien.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["cmd", "/c", "mklink", "/J", str(lien), str(cible)], check=True, capture_output=True)


def _lien_physique(lien: Path, cible: Path) -> None:
    if lien.exists() or not cible.is_file():
        return
    lien.parent.mkdir(parents=True, exist_ok=True)
    lien.hardlink_to(cible)


def _liens_dossiers(dossier: Path) -> list[tuple[Path, Path]]:
    liens = [(dossier / d, DEPOT / d) for d in DOSSIERS] + [(dossier / ".claude", SIMU / ".claude")]   # définitions d'agents communes
    liens += [(dossier / p.relative_to(DEPOT), p) for p in DEPOT.glob("monde/*/paquet") if p.is_dir()]
    return liens


def _liens_fichiers(dossier: Path) -> list[tuple[Path, Path]]:
    liens = [(dossier / f, DEPOT / f) for f in FICHIERS]
    for motif in ("navires/*/modele_importe.glb", "navires/*/manifeste.json", "navires/*/vue_*.png", "navires/*/vues.json"):
        liens += [(dossier / p.relative_to(DEPOT), p) for p in DEPOT.glob(motif)]
    return liens


def cle_memoire(dossier: Path) -> str:
    """Nom du dossier de projet de Claude Code pour un dossier de travail : tout ce qui n'est ni lettre ni chiffre devient un tiret."""
    return re.sub(r"[^A-Za-z0-9-]", "-", str(dossier))


def _memoire(dossier: Path) -> None:
    """Même mémoire de projet dans ce dossier que dans D:\\CLAUDE_CODE."""
    if MEMOIRE.is_dir():
        _jonction(MEMOIRES / cle_memoire(dossier) / "memory", MEMOIRE)


def nouveau(nom: str) -> None:
    if not re.fullmatch(r"[a-z0-9_-]+", nom):
        raise SystemExit("nom de chantier : lettres minuscules, chiffres, - et _")
    dossier = CHANTIERS / nom
    if dossier.exists() and not (dossier / ".git").is_file():   # une copie de travail (worktree) a un fichier .git
        raise SystemExit(f"{dossier} existe et n'est pas un chantier, rien n'est fait")
    if not dossier.exists():
        CHANTIERS.mkdir(exist_ok=True)
        branche = f"chantier/{nom}"
        existe = subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"refs/heads/{branche}"], cwd=DEPOT, capture_output=True).returncode == 0
        _git("worktree", "add", str(dossier), *([branche] if existe else ["-b", branche]))
    for lien, cible in _liens_dossiers(dossier):
        _jonction(lien, cible)
    for lien, cible in _liens_fichiers(dossier):
        _lien_physique(lien, cible)
    for d in (dossier, SIMU, DEPOT, SIMU / "Gnomon"):
        _memoire(d)
    print(f"chantier prêt : {dossier}\nbranche : {_git('branch', '--show-current', cwd=dossier).strip()}\nouvrir une session Claude Code dans ce dossier.")


def liste() -> None:
    for bloc in _git("worktree", "list", "--porcelain").strip().split("\n\n"):
        lignes = dict(l.split(" ", 1) for l in bloc.splitlines() if " " in l)
        chemin = Path(lignes.get("worktree", ""))
        etat = _git("status", "--short", cwd=chemin)
        print(f"{chemin}  [{lignes.get('branch', '').replace('refs/heads/', '')}]  {len(etat.splitlines())} fichier(s) non enregistré(s)")


def _ignores_a_perdre(dossier: Path) -> list[str]:
    """Ce que git ignore et que le retrait détruirait : ni lien (jonction, lien physique : la cible reste), ni cache."""
    perdus = []
    for ligne in _git("status", "--porcelain", "--ignored", "-z", cwd=dossier).split("\0"):
        chemin = ligne[3:]
        p = dossier / chemin
        if ligne.startswith("!! ") and not (_est_jonction(p) or CACHES.intersection(Path(chemin).parts) or p.is_file() and p.stat().st_nlink > 1):
            perdus.append(chemin)
    return perdus


def retirer(nom: str) -> None:
    dossier = CHANTIERS / nom
    if not dossier.is_dir():
        raise SystemExit(f"pas de chantier {nom}")
    etat = _git("status", "--short", cwd=dossier)
    if etat.strip():
        raise SystemExit(f"travail non enregistré dans {nom}, rien n'est retiré :\n{etat}")
    perdus = _ignores_a_perdre(dossier)
    if perdus:
        raise SystemExit(f"fichiers ignorés par git dans {nom}, que le retrait détruirait ; rien n'est retiré (les déplacer ou les supprimer d'abord) :\n" + "\n".join(perdus))
    # Les liens d'abord : seul le lien disparaît, jamais ce vers quoi il pointe (paquets, modèles, enregistrements).
    for lien, _ in _liens_dossiers(dossier):
        if _est_jonction(lien):
            lien.rmdir()
    restants = [p for p in dossier.rglob("*") if _est_jonction(p)]
    if restants:
        raise SystemExit(f"liens restants, rien n'est retiré : {restants}")
    _git("worktree", "remove", "--force", str(dossier))
    jonction = MEMOIRES / cle_memoire(dossier) / "memory"
    if _est_jonction(jonction):
        jonction.rmdir()
        if not any(jonction.parent.iterdir()):
            jonction.parent.rmdir()
    print(f"chantier {nom} retiré ; sa branche chantier/{nom} reste, à fusionner ou à supprimer.")


def main() -> int:
    if len(sys.argv) >= 2 and sys.argv[1] == "liste":
        liste()
    elif len(sys.argv) == 3 and sys.argv[1] == "nouveau":
        nouveau(sys.argv[2])
    elif len(sys.argv) == 3 and sys.argv[1] == "retirer":
        retirer(sys.argv[2])
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

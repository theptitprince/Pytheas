# ETDEL © 2026 — édition d'une zone : paquet de zone figé (cellules, monde 3D, données du moteur, recette, mentions)
"""Paquet de zone (docs/30_monde.md, § 7.8.1, étape 12 ; § 7.11.3), après les dérivés, la génération du monde et la
recette croisée ; les cellules sont réexportées ici, à l'édition et à la date de la table [s57] de la fiche :

    python -m outils.monde_s57.derives --zone le_havre
    python -m outils.monde_s57.paquet --zone le_havre

Sortie : build/paquet/<zone>/, refait en entier à chaque passe. Rien n'y est retouché et rien n'en sort : le paquet
n'entre dans le dossier monde/<zone> de Pytheas qu'une fois validé par ETDEL (§ 7.12.1).
- ecdis/ENC_ROOT/ : les cellules de la zone, une par bande (exporteur.py), et le CATALOG.031 de ces seules cellules ;
- monde/ : build/godot tel quel (§ 7.12.1), soit le monde 3D et son manifeste.json, et les données du moteur
  (monde.json, balisage.json, obstacles.json, bathy/) ;
- recette/ : rapport et journal des écarts de la recette croisée (build/recette/<zone>/), tels quels ;
- mentions.md : mentions de source, d'après la table [mentions] de la fiche et le registre des sources (§ 7.4.3) ;
- paquet.json : zone, édition et date des cellules, version du monde, verdict de la recette, puis chaque fichier du
  paquet, sa taille et son SHA-256.
Le paquet ne dépend que de ses entrées : deux passes donnent les mêmes octets.
La commande s'arrête à la première anomalie : cellule qui n'est pas à l'édition de la fiche, manifeste du monde
inexact, recette non conforme (§ 7.10 : une zone n'est livrée que si ses contrôles passent).
"""

import argparse
import csv
import hashlib
import json
import shutil
import tomllib
from pathlib import Path

from pytheas.outils import lecteur_s57

from outils.chemins import BUILD, CONFIG, REGISTRE
from outils.monde_s57.derives import bandes
from outils.monde_s57.exporteur import catalogue, dossier, exporter, nom_cellule


def _fichiers(racine: Path, sauf: str = "") -> dict[str, dict]:
    """{chemin relatif: taille et SHA-256} des fichiers d'un dossier, dans l'ordre des noms ; `sauf` : un nom écarté."""
    return {p.relative_to(racine).as_posix(): {"taille": p.stat().st_size,
                                               "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
            for p in sorted(racine.rglob("*")) if p.is_file() and p.name != sauf}


def mentions(zone: str, fiche: dict) -> str:
    """Mentions de source de la zone : attribution et licence, au registre, de chaque jeu que nomme la fiche (un jeu
    absent du registre arrête), puis les sources hors registre qu'elle nomme."""
    with open(REGISTRE, newline="", encoding="utf-8") as f:
        registre = {ligne["jeu"]: ligne for ligne in csv.DictReader(f)}
    lignes = sorted({(registre[jeu]["attribution"], registre[jeu]["licence"]) for jeu in fiche["mentions"]["registre"]})
    return "\n".join([
        f"<!-- ETDEL © 2026 — mentions de source de la zone {zone}, écrites par outils/monde_s57/paquet.py -->",
        f"# Mentions de source — {fiche['zone']['nom']}", "", "Ne pas utiliser pour la navigation.", "",
        "| Attribution | Licence |", "| --- | --- |", *(f"| {a} | {licence} |" for a, licence in lignes), "",
        "Sources hors du registre, non ouvertes ou seulement consultées :", "",
        *(f"- {autre}" for autre in fiche["mentions"].get("autres", [])), "",
        "## Références", "",
        f"- Documents utilisés : fiche de zone `config/zones/{zone}.toml` (table `[mentions]`) ; registre des sources "
        "`sources/registre.csv`.",
        "- Documents utiles : `docs/30_monde.md`, § 7.4 (sources) et § 7.8.1 (étape 12).", ""])


def empaqueter(zone: str) -> Path:
    def ok(condition, libelle: str) -> None:
        if not condition:
            raise AssertionError(libelle)
        print("  ok :", libelle)

    fiche = tomllib.loads((CONFIG / "zones" / f"{zone}.toml").read_text(encoding="utf-8"))
    s57, sortie = fiche["s57"], BUILD / "paquet" / zone
    shutil.rmtree(sortie, ignore_errors=True)

    # --- Cellules : réexportées et contrôlées ici (aucune cellule périmée ou arrêtée à un contrôle n'entre au paquet),
    # celles que nomme la fiche, à son édition (EDTN), sans mise à jour (UPDN 0), à sa date.
    exporter(zone)
    enc = sortie / "ecdis" / "ENC_ROOT"
    enc.mkdir(parents=True)
    attendu = (str(s57["edition"]), "0", s57["date"].strftime("%Y%m%d"))
    for bande in bandes(fiche):
        source = dossier(zone, fiche) / nom_cellule(zone, fiche, bande)
        cellule = lecteur_s57.lire(source)
        ok((str(cellule.edition), str(cellule.mise_a_jour), cellule.date) == attendu and cellule.usage == bande,
           f"{source.name} : bande {bande}, 1:{cellule.echelle}, édition {attendu[0]}, mise à jour 0, du {attendu[2]}, "
           f"{sum(cellule.compter().values())} objets")
        shutil.copyfile(source, enc / source.name)
    (enc / "CATALOG.031").write_bytes(catalogue(enc))

    # --- Monde 3D et données du moteur : build/godot tel quel, son manifeste recalculé.
    monde = sortie / "monde"
    shutil.copytree(BUILD / "godot", monde)
    manifeste = json.loads((monde / "manifeste.json").read_text(encoding="utf-8"))
    ok(_fichiers(monde, "manifeste.json") == manifeste["fichiers"] and manifeste["zone"] == fiche["zone"]["code"]
       and json.loads((monde / "monde.json").read_text(encoding="utf-8"))["version"] == manifeste["version"],
       f"monde {manifeste['version']} : {len(manifeste['fichiers'])} fichiers au manifeste, ceux du dossier et eux "
       "seuls, tailles et SHA-256 exacts")

    # --- Recette croisée : le rapport tel qu'il est, conforme.
    (sortie / "recette").mkdir()
    for nom in ("rapport.md", "journal_ecarts.csv"):
        shutil.copyfile(BUILD / "recette" / zone / nom, sortie / "recette" / nom)
    verdict = (sortie / "recette" / "rapport.md").read_text(encoding="utf-8").splitlines()[1].lstrip("# ")
    ok(verdict.endswith(": CONFORME"), verdict)

    (sortie / "mentions.md").write_text(mentions(zone, fiche), encoding="utf-8", newline="\n")
    fichiers = _fichiers(sortie)
    (sortie / "paquet.json").write_text(json.dumps({
        "format": 1, "zone": fiche["zone"]["code"], "nom": fiche["zone"]["nom"], "edition": s57["edition"],
        "date": s57["date"].isoformat(), "cellules": sorted(p.name for p in enc.glob("*.000")),
        "monde": manifeste["version"], "recette": verdict, "fichiers": fichiers}, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8", newline="\n")
    print(f"Paquet de la zone {zone} écrit dans {sortie} : édition {s57['edition']} du {s57['date'].isoformat()}, "
          f"monde {manifeste['version']}, {len(fichiers)} fichiers et paquet.json, "
          f"{sum(f['taille'] for f in fichiers.values())} octets")
    return sortie


if __name__ == "__main__":
    arguments = argparse.ArgumentParser(description="Paquet de zone figé (§ 7.8.1, étape 12)")
    arguments.add_argument("--zone", required=True, help="nom de la fiche de zone : config/zones/<zone>.toml")
    empaqueter(arguments.parse_args().zone)

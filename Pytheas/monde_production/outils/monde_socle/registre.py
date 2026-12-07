# ETDEL © 2026 — registre des sources du monde : empreintes des jeux de sources\telechargements (docs/30_monde.md, § 7.4.3)
"""Tient à jour sources/registre.csv, seul fichier versionné de sources\\ (§ 7.4.3, § 7.11.2).

    python -m outils.monde_socle.registre

Une ligne par jeu de données utile à la Manche. Colonnes tenues à la main : jeu, fichiers (motif des fichiers d'origine,
relatif à sources\\telechargements), source, adresse, version (date ou version), licence, attribution, script (de
téléchargement ; vide : jeu obtenu avant la procédure, sans script). L'outil recalcule nb_fichiers, octets et empreinte,
réécrit le fichier et dit quelles lignes ont changé.

Empreinte : SHA-256 du fichier ; pour un jeu de plusieurs fichiers, SHA-256 du manifeste, une ligne
« <sha256 du fichier>  <chemin relatif à sources\\telechargements> » par fichier, chemins triés, fins de ligne LF.
Seuls les fichiers d'origine comptent : ce qui en est extrait (extrait\\) et les fiches de l'ancienne méthode
(source.toml, catalogue.json, index.json) se refont.

Reprises (sources\\reprises) : entrées gardées d'anciennes copies de travail, inscrites aussi ; leur motif commence
par « ../reprises/ » (relatif à sources\\telechargements) et leur manifeste nomme les fichiers depuis sources\\.
"""

import csv
import hashlib

from outils.chemins import REGISTRE, SOURCES

TELECHARGEMENTS = SOURCES / "telechargements"
REPRISES = SOURCES / "reprises"


def base(motif: str):
    """(dossier de base, motif relatif à lui) : sources\\ pour un motif « ../ », sources\\telechargements sinon."""
    return (SOURCES, motif[3:]) if motif.startswith("../") else (TELECHARGEMENTS, motif)
CALCULEES = ("nb_fichiers", "octets", "empreinte")
# Dossiers laissés hors du registre : hors de la région Manche (§ 7.3.1). Dans les dossiers inscrits, les fichiers
# qu'aucun motif ne prend sont hors région eux aussi (extrait OSM de Provence, publications NGA de Méditerranée).
HORS_REGION = {"ign_decor_marseille", "shom_homonim_med", "shom_litto3d_paca", "shom_sondes_marseille"}


def empreinte(fichiers, dossier=TELECHARGEMENTS) -> str:
    sommes = []
    for chemin in fichiers:
        with chemin.open("rb") as f:
            sommes.append((hashlib.file_digest(f, "sha256").hexdigest(), chemin.relative_to(dossier).as_posix()))
    if len(sommes) == 1:
        return sommes[0][0]
    return hashlib.sha256("".join(f"{somme}  {nom}\n" for somme, nom in sommes).encode()).hexdigest()


def main() -> None:
    with REGISTRE.open(encoding="utf-8", newline="") as f:
        lecteur = csv.DictReader(f)
        colonnes, lignes = lecteur.fieldnames, list(lecteur)
    assert len({l["jeu"] for l in lignes}) == len(lignes), "jeu en double dans le registre"

    vus, changees = set(), []
    for l in lignes:
        dossier, motif = base(l["fichiers"])
        fichiers = sorted(p for p in dossier.glob(motif) if p.is_file())
        assert fichiers, f"{l['jeu']} : aucun fichier pour le motif {l['fichiers']}"
        assert vus.isdisjoint(fichiers), f"{l['jeu']} : fichiers déjà pris par une autre ligne"
        vus.update(fichiers)
        avant = l["empreinte"]
        l["nb_fichiers"], l["octets"] = len(fichiers), sum(p.stat().st_size for p in fichiers)
        l["empreinte"] = empreinte(fichiers, dossier)
        if avant != l["empreinte"]:
            changees.append(f"{l['jeu']} ({'nouveau' if not avant else 'modifié'})")

    for l in lignes:
        assert all(l[c] for c in colonnes if c != "script"), f"{l['jeu']} : colonne vide"
        assert len(l["empreinte"]) == 64

    with REGISTRE.open("w", encoding="utf-8", newline="") as f:
        ecrivain = csv.DictWriter(f, colonnes, lineterminator="\n")
        ecrivain.writeheader()
        ecrivain.writerows(sorted(lignes, key=lambda l: l["jeu"]))
    print(f"{len(lignes)} jeux, {len(vus)} fichiers, {sum(int(l['octets']) for l in lignes) / 1e9:.2f} Go ; "
          f"{len(HORS_REGION)} dossiers hors région ; lignes changées : {', '.join(changees) or 'aucune'}")

    # Contrôle, une fois le registre écrit : tout dossier de téléchargement y est, ou est écarté en connaissance de cause.
    inscrits = {p.relative_to(TELECHARGEMENTS).parts[0] for p in vus if p.is_relative_to(TELECHARGEMENTS)}
    presents = {p.name for p in TELECHARGEMENTS.iterdir() if p.is_dir()}
    assert not (inscrits & HORS_REGION), f"dossiers à la fois inscrits et écartés : {inscrits & HORS_REGION}"
    assert presents == inscrits | HORS_REGION, f"dossiers ni inscrits ni écartés : {sorted(presents - inscrits - HORS_REGION)} ; écartés absents : {sorted(HORS_REGION - presents)}"
    reprises = {p.relative_to(REPRISES).parts[0] for p in vus if p.is_relative_to(REPRISES)}
    assert reprises == {p.name for p in REPRISES.iterdir() if p.is_dir()}, f"reprises non inscrites : {reprises}"


if __name__ == "__main__":
    main()

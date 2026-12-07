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

Le monde en pyramide (§ 7.5.2, 7.11.3) : `python -m outils.monde_s57.paquet --monde [--controle]` écrit les cellules de
tous les maîtres de config/monde.toml dans un seul dossier, build/monde/ecdis/ENC_ROOT, avec le CATALOG.031 ; le FIDN de
chaque objet porte le rang de son maître (§ 7.3.7). Un maître dont les dérivés manquent est listé, avec son motif.
Il écrit aussi, à la racine de build/monde/ (§ 7.12.1, « Racine du monde ») : mentions.md (union des tables [mentions] des
maîtres ; un maître sans table, un jeu absent du registre arrêtent), puis, le manifeste scellé, paquet.json (format 2 :
monde, date, version du manifeste, verdict de la recette, cellules et éditions). Ordre de production : grilles, monde,
donnees_moteur --monde, puis paquet --monde en dernier (build/monde/monde.json d'abord, sinon arrêt).
"""

import argparse
import csv
import hashlib
import json
import shutil
import tomllib
from pathlib import Path

import pyogrio
from pytheas.outils import iso8211, lecteur_s57

from outils.chemins import BUILD, CONFIG, MAITRES, PYTHEAS, REGISTRE
from outils.monde_s57.derives import bandes, sortie_derives
from outils.monde_s57.exporteur import FIDN_RANG, catalogue, dossier, exporter, nom_cellule, raccords


def _fichiers(racine: Path, sauf: str = "") -> dict[str, dict]:
    """{chemin relatif: taille et SHA-256} des fichiers d'un dossier, dans l'ordre des noms ; `sauf` : un nom écarté."""
    return {p.relative_to(racine).as_posix(): {"taille": p.stat().st_size,
                                               "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
            for p in sorted(racine.rglob("*")) if p.is_file() and p.name != sauf}


def _registre() -> dict[str, dict]:
    """Registre des sources (§ 7.4.3) : {jeu: ligne}."""
    with open(REGISTRE, newline="", encoding="utf-8") as f:
        return {ligne["jeu"]: ligne for ligne in csv.DictReader(f)}


def mentions(zone: str, fiche: dict) -> str:
    """Mentions de source de la zone : attribution et licence, au registre, de chaque jeu que nomme la fiche (un jeu
    absent du registre arrête), puis les sources hors registre qu'elle nomme."""
    registre = _registre()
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


def _cellules_monde(enc: Path) -> tuple[list[dict], dict[str, str]]:
    """Cellules de chaque maître du monde, écrites dans `enc` ; ([{maitre, rang, bande, chemin}], {maître: motif de
    l'absence}). Un maître sans table [s57], sans maître ou sans dérivés d'une de ses bandes n'est pas exporté."""
    rangs = tomllib.loads((CONFIG / "monde.toml").read_text(encoding="utf-8"))["maitres"]
    enc.mkdir(parents=True, exist_ok=True)
    for ancien in (*enc.glob("*.000"), enc / "CATALOG.031"):
        ancien.unlink(missing_ok=True)
    cellules, absents = [], {}
    for maitre, rang in rangs.items():
        fiche = tomllib.loads((CONFIG / "zones" / f"{maitre}.toml").read_text(encoding="utf-8"))
        if "s57" not in fiche:
            absents[maitre] = "pas de table [s57] dans la fiche"
        elif not (MAITRES / maitre / "maitre.gpkg").exists():
            absents[maitre] = "maître absent de cette copie"
        elif manque := [sortie_derives(maitre, b) for b in bandes(fiche) if not sortie_derives(maitre, b).exists()]:
            absents[maitre] = "dérivés absents de cette copie : " + ", ".join(p.relative_to(BUILD.parent).as_posix()
                                                                              for p in manque)
        else:
            exporter(maitre, rang, enc)
            cellules += [{"maitre": maitre, "rang": rang, "bande": b, "chemin": enc / nom_cellule(maitre, fiche, b)}
                         for b in bandes(fiche)]
    (enc / "CATALOG.031").write_bytes(catalogue(enc))
    return cellules, absents


def _comparer_a_l_edition(cellule: dict) -> str:
    """Cellule du monde comparée enregistrement par enregistrement à celle de build/enc/ENC_ROOT (même nom) : tout est
    identique, sauf les FIDN (FOID et LNAM de FFPT), de rang × FIDN_RANG en plus. Rend un résumé ; assert sinon."""
    chemin, decalage = cellule["chemin"], cellule["rang"] * FIDN_RANG
    ancien = BUILD / "enc" / "ENC_ROOT" / chemin.name
    if not ancien.exists():
        return "pas de cellule de référence dans build/enc/ENC_ROOT"
    _, nouveaux = iso8211.lire(chemin.read_bytes())
    _, anciens = iso8211.lire(ancien.read_bytes())
    assert len(nouveaux) == len(anciens), f"{chemin.name} : {len(nouveaux)} enregistrements au lieu de {len(anciens)}"
    vecteurs = objets = 0
    for n, a in zip(nouveaux, anciens):
        assert [e for e, _ in n.champs] == [e for e, _ in a.champs], chemin.name
        vecteurs += n.champ("VRID") is not None and n.champ("FRID") is None
        objets += n.champ("FRID") is not None
        for (etiquette, lignes_n), (_, lignes_a) in zip(n.champs, a.champs):
            if etiquette == "FOID":
                lignes_a = [{**ligne, "FIDN": ligne["FIDN"] + decalage} for ligne in lignes_a]
            elif etiquette == "FFPT":
                lignes_a = [{**ligne, "LNAM": ligne["LNAM"][:2] + (int.from_bytes(ligne["LNAM"][2:6], "little")
                                                                    + decalage).to_bytes(4, "little")
                             + ligne["LNAM"][6:]} for ligne in lignes_a]
            assert lignes_n == lignes_a, f"{chemin.name} : champ {etiquette} différent hors des FIDN"
    return f"identique à l'édition, au FIDN près : {objets} objets, {vecteurs} vecteurs"


def _fiches_maitres() -> tuple[str, dict[str, dict]]:
    """(nom du monde, {maître: fiche}) de config/monde.toml, dans l'ordre des rangs."""
    monde = tomllib.loads((CONFIG / "monde.toml").read_text(encoding="utf-8"))
    return monde["monde"], {m: tomllib.loads((CONFIG / "zones" / f"{m}.toml").read_text(encoding="utf-8"))
                            for m, _ in sorted(monde["maitres"].items(), key=lambda mr: mr[1])}


def mentions_monde(monde: str, fiches: dict[str, dict]) -> str:
    """Mentions de source du monde : union des jeux du registre de tous les maîtres (attribution et licence, triées,
    sans doublon ; un jeu absent du registre arrête), puis de leurs sources hors registre, dans l'ordre des rangs. Un
    maître sans table [mentions] arrête."""
    sans = [m for m, fiche in fiches.items() if "mentions" not in fiche]
    if sans:
        raise SystemExit(f"maîtres sans table [mentions] : {', '.join(sans)}")
    registre = _registre()
    inconnus = sorted({jeu for fiche in fiches.values() for jeu in fiche["mentions"]["registre"]} - set(registre))
    if inconnus:
        raise SystemExit(f"jeux absents du registre des sources : {', '.join(inconnus)}")
    lignes = sorted({(registre[jeu]["attribution"], registre[jeu]["licence"])
                     for fiche in fiches.values() for jeu in fiche["mentions"]["registre"]})
    autres = list(dict.fromkeys(a for fiche in fiches.values() for a in fiche["mentions"].get("autres", [])))
    return "\n".join([
        f"<!-- ETDEL © 2026 — mentions de source du monde {monde}, écrites par outils/monde_s57/paquet.py -->",
        f"# Mentions de source — {monde.capitalize()}", "", "Ne pas utiliser pour la navigation.", "",
        "| Attribution | Licence |", "| --- | --- |", *(f"| {a} | {licence} |" for a, licence in lignes), "",
        "Sources hors du registre, non ouvertes ou seulement consultées :", "",
        *(f"- {autre}" for autre in autres), "",
        "## Références", "",
        "- Documents utilisés : fiches des maîtres " + ", ".join(f"`config/zones/{m}.toml`" for m in fiches)
        + " (table `[mentions]`) ; fiche du monde `config/monde.toml` ; registre des sources `sources/registre.csv`.",
        "- Documents utiles : `docs/30_monde.md`, § 7.4 (sources), § 7.8.1 (étape 12) et § 7.12.1 (racine du monde).", ""])


def _dossiers_sans_jeu(maitre: str, fiche: dict) -> list[str]:
    """Dossiers de sources/telechargements/ que nomme [sources] de la fiche et qu'aucun jeu de sa table [mentions]
    (colonne `fichiers` du registre) ni aucune de ses sources hors registre n'explique."""
    registre = _registre()

    def racine(motif: str) -> tuple[str, ...]:   # dossier d'un motif : avant le premier joker, ou parent d'un fichier nommé
        morceaux = motif.split("/")
        return next((tuple(morceaux[:i]) for i, m in enumerate(morceaux) if set("*?[") & set(m)), tuple(morceaux[:-1]))

    def chemins(valeur):
        if isinstance(valeur, str):
            yield valeur
        elif isinstance(valeur, list):
            for v in valeur:
                yield from chemins(v)
        elif isinstance(valeur, dict):
            for v in valeur.values():
                yield from chemins(v)

    racines = [racine(registre[jeu]["fichiers"]) for jeu in fiche["mentions"]["registre"]]
    autres = fiche["mentions"].get("autres", [])
    manque = []
    for chemin in dict.fromkeys(chemins(fiche.get("sources", {}))):
        if not chemin.startswith("telechargements/"):
            continue
        parties = tuple(chemin.split("/")[1:])
        if not any(r == parties[:len(r)] or parties == r[:len(parties)] for r in racines) \
                and not any(chemin.removeprefix("telechargements/") in a for a in autres):
            manque.append(f"{maitre} : {chemin}")
    return manque


def _ecrire_racine(cellules: list[dict]) -> None:
    """À la racine de build/monde/ : mentions.md, manifeste scellé (cellules et mentions dedans), puis paquet.json."""
    racine = BUILD / "monde"
    nom, fiches = _fiches_maitres()
    (racine / "mentions.md").write_text(mentions_monde(nom, fiches), encoding="utf-8", newline="\n")
    from outils.monde_3d import generer
    generer.sceller(racine)
    lues = {c["chemin"].stem: (c["maitre"], lecteur_s57.lire(c["chemin"])) for c in cellules}
    # shortcut: la recette du monde (tâche 9) n'existe pas encore : verdict null tant que build/recette/<monde>/rapport.md
    # manque ; à lever quand elle écrit ce rapport (même lecture que le paquet de zone).
    rapport = BUILD / "recette" / nom / "rapport.md"
    verdict = rapport.read_text(encoding="utf-8").splitlines()[1].lstrip("# ") if rapport.exists() else None
    date = max(c.date for _, c in lues.values())
    (racine / "paquet.json").write_text(json.dumps({
        "format": 2, "monde": nom, "date": f"{date[:4]}-{date[4:6]}-{date[6:]}",
        "version": json.loads((racine / "manifeste.json").read_text(encoding="utf-8"))["version"], "recette": verdict,
        "cellules": {n: {"maitre": m, "edition": int(c.edition)} for n, (m, c) in sorted(lues.items())}},
        ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def _produire(enc: Path) -> tuple[list[dict], dict[str, str]]:
    """Une passe : cellules, puis racine du monde (mentions, manifeste, paquet.json)."""
    cellules, absents = _cellules_monde(enc)
    _ecrire_racine(cellules)
    return cellules, absents


def _controler_racine(cellules: list[dict]) -> None:
    """mentions.md, paquet.json et manifeste de build/monde/ ; assert sinon."""
    def ok(condition, libelle: str) -> None:
        assert condition, libelle
        print("  ok :", libelle)

    from outils.monde_3d import generer
    racine = BUILD / "monde"
    nom, fiches = _fiches_maitres()
    registre = _registre()
    # Ancien chemin, mêmes octets : mentions de zone d'une fiche à l'ancien découpage, lues en place dans Pytheas.
    pytheas = PYTHEAS / "monde"
    for zone in ("le_havre", "port_2000"):
        if not (pytheas / zone).is_dir():   # ancien découpage retiré de Pytheas\monde : rien à comparer
            print(f"  non comparé : {pytheas / zone} absent (ancien découpage, plus livré)")
            continue
        fiche = tomllib.loads((CONFIG / "zones" / f"{zone}.toml").read_text(encoding="utf-8"))
        ok(mentions(zone, fiche).encode("utf-8") == (pytheas / zone / "mentions.md").read_bytes(),
           f"mentions({zone}) : mêmes octets que Pytheas\\monde\\{zone}\\mentions.md")
    # mentions.md : une ligne par jeu de chaque maître, et chaque dossier de téléchargement expliqué.
    texte = (racine / "mentions.md").read_text(encoding="utf-8")
    jeux = {jeu for fiche in fiches.values() for jeu in fiche["mentions"]["registre"]}
    ok(all(f"| {registre[j]['attribution']} | {registre[j]['licence']} |" in texte.splitlines() for j in jeux),
       f"mentions.md : attribution et licence du registre des {len(jeux)} jeux des {len(fiches)} maîtres")
    ok(all(a in texte for fiche in fiches.values() for a in fiche["mentions"].get("autres", [])),
       "mentions.md : les sources hors registre de chaque maître")
    manque = [d for m, fiche in fiches.items() for d in _dossiers_sans_jeu(m, fiche)]
    ok(not manque, "dossiers de sources/telechargements/ de chaque [sources] : un jeu de [mentions] ou `autres` les "
                   "explique" + (f" ; sans : {manque}" if manque else ""))
    # paquet.json : version, cellules, absent du manifeste.
    paquet = json.loads((racine / "paquet.json").read_text(encoding="utf-8"))
    version = json.loads((racine / "manifeste.json").read_text(encoding="utf-8"))["version"]
    ok(paquet["format"] == 2 and paquet["monde"] == nom and paquet["version"] == version
       == json.loads((racine / "monde.json").read_text(encoding="utf-8"))["version"],
       f"paquet.json : format 2, monde {nom}, version {version} = celle de manifeste.json et de monde.json")
    enc = racine / "ecdis" / "ENC_ROOT"
    relues = {p.stem: lecteur_s57.lire(p) for p in sorted(enc.glob("*.000"))}
    maitres = {c["chemin"].stem: c["maitre"] for c in cellules}
    ok(paquet["cellules"] == {n: {"maitre": maitres[n], "edition": int(c.edition)} for n, c in relues.items()},
       f"paquet.json : cellules = les .000 de ENC_ROOT et eux seuls ({len(relues)}), maître et édition relue de chacune")
    date = max(c.date for c in relues.values())
    ok(paquet["date"] == f"{date[:4]}-{date[4:6]}-{date[6:]}", f"paquet.json : date {paquet['date']} = la plus récente "
                                                              "des cellules")
    manifeste = json.loads((racine / "manifeste.json").read_text(encoding="utf-8"))["fichiers"]
    ok("paquet.json" not in manifeste and "mentions.md" in manifeste and "ecdis/ENC_ROOT/CATALOG.031" in manifeste
       and all(f"ecdis/ENC_ROOT/{n}.000" in manifeste for n in relues),
       "paquet.json absent du manifeste ; mentions.md et ecdis/ dedans")
    from outils.monde_3d.donnees_moteur import MAREE_LIVREE
    ok(all(f"maree/{n}" in manifeste for n in MAREE_LIVREE) and "plans_eau.json" in manifeste,
       f"maree/ ({len(MAREE_LIVREE)} fichiers) et plans_eau.json au manifeste (§ 7.12.1)")
    generer.controler_manifeste(racine, ok)


def monde(controle: bool = False) -> None:
    """Cellules du monde (config/monde.toml) dans build/monde/ecdis/ENC_ROOT, puis mentions.md, manifeste scellé et
    paquet.json à la racine ; `controle` : contrôles du monde."""
    racine = BUILD / "monde"
    if not (racine / "monde.json").exists():
        raise SystemExit("build/monde/monde.json absent : lancer d'abord `python -m outils.monde_3d.donnees_moteur "
                         "--monde` (grilles, monde, donnees_moteur --monde, puis paquet --monde)")
    enc = racine / "ecdis" / "ENC_ROOT"
    cellules, absents = _produire(enc)
    for maitre, motif in absents.items():
        print(f"Maître {maitre} : aucune cellule, {motif}")
    if controle:
        racine_fichiers = ("mentions.md", "paquet.json", "manifeste.json", "monde.json")
        octets = {c["chemin"].name: c["chemin"].read_bytes() for c in cellules} | {
            n: (racine / n).read_bytes() for n in racine_fichiers}
        deuxieme, _ = _produire(enc)
        assert octets == {c["chemin"].name: c["chemin"].read_bytes() for c in deuxieme} | {
            n: (racine / n).read_bytes() for n in racine_fichiers}, "deux passes, octets différents"
        print(f"  ok : deux passes, mêmes octets ({len(cellules)} cellules, {', '.join(racine_fichiers)})")
        # Relues par GDAL (les contrôles de l'exporteur, avec le rang, ont passé à l'export) et comparées à l'édition.
        lnam = {}
        for c in cellules:
            assert len(pyogrio.list_layers(c["chemin"])) > 1, c["chemin"].name
            cellule = lecteur_s57.lire(c["chemin"])
            assert not cellule.avertissements and all(
                o.identifiant[1] // FIDN_RANG == c["rang"] for o in cellule.objets), c["chemin"].name
            print(f"  ok : {c['chemin'].name} (maître {c['maitre']}, rang {c['rang']}, bande {c['bande']}) : "
                  f"{_comparer_a_l_edition(c)}")
            for o in cellule.objets:
                lnam.setdefault(o.identifiant, []).append(c)
        # Un même LNAM dans deux maîtres arrête ; dans deux bandes d'un maître, admis pour un objet du maître (FIDS 1).
        entre_maitres = {k: v for k, v in lnam.items() if len({c["maitre"] for c in v}) > 1}
        assert not entre_maitres, f"LNAM communs à deux maîtres : {sorted(entre_maitres)[:5]}"
        collisions = {k: v for k, v in lnam.items() if len(v) > 1 and k[2] != 1}
        print(f"  ok : LNAM uniques entre maîtres ; {len(collisions)} LNAM de dérivés (FIDS 2) communs à deux bandes "
              "d'un même maître, laissés (S-58, § 7.10.4)")
        try:
            raccords(enc)
        except AssertionError as ecart:
            print(f"  raccords : {ecart}")
        _controler_racine(cellules)
    print(f"Monde : {len(cellules)} cellules dans {enc} ; mentions.md, manifeste scellé et paquet.json écrits.")


if __name__ == "__main__":
    arguments = argparse.ArgumentParser(description="Paquet de zone figé (§ 7.8.1, étape 12) ou cellules du monde")
    groupe = arguments.add_mutually_exclusive_group(required=True)
    groupe.add_argument("--zone", help="nom de la fiche de zone : config/zones/<zone>.toml")
    groupe.add_argument("--monde", action="store_true", help="cellules du monde (config/monde.toml)")
    arguments.add_argument("--controle", action="store_true", help="avec --monde : contrôles du monde")
    lu = arguments.parse_args()
    monde(lu.controle) if lu.monde else empaqueter(lu.zone)

# ETDEL © 2026 — tests des modèles 3D reçus : source et licence notées, modèle importé et manifeste cohérents avec la fiche
"""docs/40_navires.md § 8.5."""

from __future__ import annotations

import json
import re
import struct
import tomllib

import pytest

from .conftest import A_MODELE_RECU, NAVIRES, RECUS, cas, document, fiche, manifeste


@pytest.mark.parametrize("nom", cas(A_MODELE_RECU, {
    "transporteur_voitures_k": "§ 8.5 : auteur et lien inconnus, licence supposée (question ouverte 1 du document 40)"}))
def test_source_et_licence_notees(nom):
    """§ 8.5, Sources (et règle 10) : dossier de la source avec le fichier reçu et un source.toml complet."""
    recette = fiche(nom)["modele_3d"]
    dossier = RECUS / recette["source"]
    origine = tomllib.loads((dossier / "source.toml").read_text(encoding="utf-8"))
    for cle in ("titre", "auteur", "lien", "licence"):
        assert str(origine.get(cle, "")).strip(), f"source.toml : {cle} vide"
    assert origine["lien"].startswith("https://")
    assert "inconnu" not in origine["auteur"] and "supposé" not in origine["licence"]
    assert (dossier / origine["fichier"]).is_file(), "fichier reçu absent"
    if "fichier" in recette:
        assert (dossier / recette["fichier"]).is_file(), "[modele_3d] fichier absent"


@pytest.mark.parametrize("nom", A_MODELE_RECU)
def test_recette_cles_du_document(nom):
    """§ 8.5, Clés de [modele_3d] : la recette n'emploie que les clés de la consigne."""
    liste = document().split("**Clés de `[modele_3d]`**")[1].split("\n")[0]
    permises = set(re.findall(r"`(\w+)`", liste))
    assert "source" in permises
    assert set(fiche(nom)["modele_3d"]) <= permises


@pytest.mark.parametrize("nom", A_MODELE_RECU)
def test_manifeste_coherent_avec_la_fiche(nom):
    """§ 8.5, Import : manifeste.json du navire, format 1, aux dimensions de la fiche et à la source de la recette."""
    m = manifeste(nom)
    assert m is not None, "manifeste.json absent"
    d = fiche(nom)
    assert m["format"] == 1 and m["modele"] == nom and m["fichier"] == "modele_importe.glb"
    # Échelle uniforme sur L_OA : B ne règle pas le modèle, la fiche peut porter un B publié différent (écart noté dans la fiche).
    cles = ("Lpp", "B", "d") if d["modele_3d"].get("echelle", "uniforme") != "uniforme" else ("Lpp", "d")
    attendu = {"L_OA": d["silhouette"]["L_OA"], **{k: d["dimensions"][k] for k in cles}}
    assert {k: m["navire"][k] for k in attendu} == pytest.approx(attendu)
    origine = tomllib.loads((RECUS / d["modele_3d"]["source"] / "source.toml").read_text(encoding="utf-8"))
    for cle in ("titre", "auteur", "lien", "licence"):
        assert m["source"][cle] == origine[cle]
    assert m["transformations"]["echelle"]["mode"] == d["modele_3d"].get("echelle", "uniforme")


@pytest.mark.parametrize("nom", A_MODELE_RECU)
def test_modele_importe_glb(nom):
    """§ 8.5, Chaîne 12 : modele_importe.glb en glTF 2.0 binaire, de la taille du manifeste, avec ses nœuds LOD et
    la passerelle du modèle à part."""
    m = manifeste(nom)
    chemin = NAVIRES / nom / "modele_importe.glb"
    with chemin.open("rb") as f:
        magie, version, longueur, taille_json, type_json = struct.unpack("<4sIIII", f.read(20))
        scene = json.loads(f.read(taille_json))
    assert (magie, version, type_json) == (b"glTF", 2, 0x4E4F534A)
    assert longueur == chemin.stat().st_size == m["statistiques"]["octets_glb"]
    noeuds = {n.get("name") for n in scene["nodes"]}
    assert {lod["noeud"] for lod in m["lod"]} <= noeuds and "LOD0" in noeuds
    if m["passerelle"]["separee"]:
        assert "PasserelleModele" in noeuds


@pytest.mark.parametrize("nom", A_MODELE_RECU)
def test_manifeste_feux_de_la_fiche(nom, publie):
    """§ 8.5, Chaîne 10 et § 8.7 : un point par feu publié par le serveur pour ce navire, et la drisse des marques."""
    m = manifeste(nom)
    assert [f["nom"] for f in m["points"]["feux"]] == [f["nom"] for f in publie(nom)["feux"]]
    assert m["points"]["marques"] is not None

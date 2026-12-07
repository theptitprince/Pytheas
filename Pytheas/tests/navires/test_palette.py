# ETDEL © 2026 — tests de la palette : le tableau des navires du document 40 correspond aux fiches, navire par navire
"""docs/40_navires.md § 8.3 : tableaux lus dans le document lui-même (conftest.palette)."""

from __future__ import annotations

import re
import tomllib

import pytest

from .conftest import MAQUETTES, RECUS, TOUS, cas, fiche, nombre, palette

GENERES = ("kvlcc2", "ferry_hiroshima", "ferry_eflexer", "peche_chalutier")
RECUS_PALETTE = [n for n in TOUS if n not in GENERES and n not in MAQUETTES]
# § 5.15 (docs/10_physique.md), tableau des familles : nombre d'hélices, type, nombre de safrans.
PROPULSION_FAMILLE = {"mono": (1, "FPP", 1), "bi": (2, "CPP", 2), "peche": (1, "FPP", 1)}


def dimensions(nom: str) -> dict[str, float]:
    d = fiche(nom)
    return {"L_OA": float(d["silhouette"]["L_OA"]), **{k: float(d["dimensions"][k]) for k in ("Lpp", "B", "d")}}


def test_palette_couvre_les_dossiers():
    """§ 8.3 : chaque dossier de navires/ a sa ligne, et chaque ligne son dossier."""
    generes, recus = palette()
    assert set(generes) == {*GENERES, *MAQUETTES}
    assert set(generes) | set(recus) == set(TOUS)
    assert not set(generes) & set(recus)


@pytest.mark.parametrize("nom", cas(GENERES, {
    "peche_chalutier": "§ 8.3 : le tableau donne 7,20 m (largeur hors tout), [dimensions] B = 7,0 m (flottaison, ESTIME)"}))
def test_modele_genere_dimensions(nom):
    """§ 8.3, colonne Caractéristiques : Lpp, B, d et L_OA écrits dans le tableau sont ceux de la fiche."""
    cellule = palette()[0][nom][2]
    lues = {cle: nombre(m.group(1)) for cle in ("Lpp", "B", "d", "L_OA")
            if (m := re.search(rf"(?<!\w){cle} ([\d,]+) m", cellule))}
    if m := re.match(r"([\d,]+) × ([\d,]+) m", cellule):
        lues.update(L_OA=nombre(m.group(1)), B=nombre(m.group(2)))
    assert len(lues) >= 2, f"tableau illisible : {cellule[:80]}"
    assert lues == pytest.approx({k: dimensions(nom)[k] for k in lues})


@pytest.mark.parametrize("nom", GENERES)
def test_modele_genere_propulsion(nom):
    """§ 8.3, colonne Propulsion : hélices (nombre, pas fixe ou variable), safrans et propulseurs d'étrave de la fiche."""
    cellule = palette()[0][nom][3]
    d = fiche(nom)

    def compte(motif: str) -> int:
        m = re.search(motif, cellule)
        return int(m.group(1)) if m else 0

    assert compte(r"(\d) hélices?") == len(d["helices"]) > 0
    attendu = "CPP" if "pas variable" in cellule else "FPP"
    assert "pas variable" in cellule or "pas fixe" in cellule
    assert {h["type"] for h in d["helices"]} == {attendu}
    assert compte(r"(\d) safrans?") == len(d["safrans"]) > 0
    assert compte(r"(\d) propulseurs? d'étrave") == len(d.get("propulseurs", []))
    assert ("safran équivalent" in cellule) == ("safran_equivalent" in d)


@pytest.mark.parametrize("nom", RECUS_PALETTE)
def test_modele_recu_dimensions_et_service(nom):
    """§ 8.3, colonnes L_OA × B et Service : celles de la fiche ([silhouette], [dimensions], [estimation])."""
    _, taille, _, service, _ = palette()[1][nom][1:]
    m = re.match(r"([\d,]+) × ([\d,]+) m(?:, ([\d,]+) kW)?", taille)
    assert m, f"tableau illisible : {taille}"
    assert (nombre(m.group(1)), nombre(m.group(2))) == pytest.approx((dimensions(nom)["L_OA"], dimensions(nom)["B"]))
    est = fiche(nom)["estimation"]
    if m.group(3):
        assert nombre(m.group(3)) == pytest.approx(est["puissance_kW"])
    if est["famille"] == "copie":
        assert "comme" in service
    else:
        assert nombre(re.match(r"([\d,]+) nœuds", service).group(1)) == pytest.approx(est["vitesse_noeuds"])


@pytest.mark.parametrize("nom", RECUS_PALETTE)
def test_modele_recu_famille_propulsion_propulseurs(nom):
    """§ 8.3, colonne Famille, propulsion (familles : § 8.2 et § 5.15) : famille, navire copié, propulseurs."""
    cellule = palette()[1][nom][3]
    d = fiche(nom)
    est = d["estimation"]
    famille = re.match(r"`(\w+)`", cellule).group(1)
    assert est["famille"] == famille
    if famille == "copie":
        copie = re.search(r"de `(\w+)`", cellule).group(1)
        assert est["copie_de"] == copie
        for section in ("helices", "safrans", "propulseurs"):
            assert d.get(section) == fiche(copie).get(section)
        return
    m = re.search(r"(\d) propulseurs?", cellule)
    propulseurs = int(m.group(1)) if m else 0
    assert len(d.get("propulseurs", [])) == propulseurs == len(est.get("propulseurs", []))
    helices, type_helice, safrans = PROPULSION_FAMILLE[famille]
    assert [h["type"] for h in d["helices"]] == [type_helice] * helices
    assert len(d["safrans"]) == safrans


@pytest.mark.parametrize("nom", RECUS_PALETTE)
def test_modele_recu_source_auteur_licence(nom):
    """§ 8.3, colonne Modèle reçu : dossier de la source, auteur et licence CC-BY de son source.toml."""
    cellule = palette()[1][nom][5]
    source, parenthese = re.match(r"`(\w+)` \(([^)]*)\)", cellule).groups()
    assert fiche(nom)["modele_3d"]["source"] == source
    origine = tomllib.loads((RECUS / source / "source.toml").read_text(encoding="utf-8"))
    auteur = parenthese.split(",")[0].strip()
    if auteur != "source inconnue":
        assert auteur in origine["auteur"]
    assert ("CC-BY 4.0" in parenthese) == ("CC-BY 4.0" in origine["licence"])

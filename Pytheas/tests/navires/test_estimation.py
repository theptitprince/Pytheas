# ETDEL © 2026 — tests de l'estimation : fiches estimées régénérées à l'identique, sections écrites à la main gardées
"""docs/40_navires.md § 8.2 (assistant de création, `pytheas/outils/estimer_navire.py`). Rien n'est écrit dans navires/."""

from __future__ import annotations

import shutil
import tomllib

import pytest

from pytheas.commun import chemins
from pytheas.commun.bibliotheque import lire_navire
from pytheas.outils import estimer_navire

from .conftest import A_MODELE_RECU, ESTIMES, NAVIRES, TOUS, fiche, texte_fiche

# § 8.2, point 1 (fiche à la main) et § 8.4 ([fiche]) : sections que l'estimation ne calcule pas.
A_LA_MAIN = ("identite", "estimation", "dimensions", "ais", "postes_de_vue", "silhouette", "apparence", "modele_3d", "fiche")
EN_TETE = "# LICENCE NC : source d'essai (commentaire d'en-tête à garder)"
FICHE = '\n[fiche]\n# commentaire de la section à garder\nestime = true\nmat_avant = true\nnotes = ["note d\'essai"]\n'


@pytest.mark.parametrize("nom", A_MODELE_RECU)
def test_modele_recu_physique_par_estimation(nom):
    """§ 8.3 : la physique d'un navire à modèle reçu est écrite par estimer_navire."""
    assert nom in ESTIMES


@pytest.mark.parametrize("nom", ESTIMES)
def test_estimation_cles(nom):
    """§ 8.2, tableau de [estimation] : famille connue, navire copié présent, source du navire donnée."""
    est = fiche(nom)["estimation"]
    assert est["famille"] in ("mono", "bi", "peche", "copie")
    if est["famille"] == "copie":               # physique reprise : aucune donnée publique propre dans [estimation]
        assert est["copie_de"] in TOUS
    else:
        assert str(est["source_navire"]).strip()
        assert est["vitesse_noeuds"] > 0 and est["puissance_kW"] > 0


@pytest.mark.parametrize("nom", ESTIMES)
def test_estimation_regeneree_a_l_identique(nom):
    """§ 8.2, point 3 : relancée sur une fiche estimée, l'estimation rend la même fiche (en mémoire)."""
    texte, _ = estimer_navire.estimer(nom)
    assert texte == texte_fiche(nom)


@pytest.fixture
def navires_copies(tmp_path, monkeypatch):
    """Bibliothèque de navires copiée dans tmp_path (fiches seules), vue par la bibliothèque à la place de navires/."""
    racine = tmp_path / "navires"
    for nom in TOUS:
        (racine / nom).mkdir(parents=True)
        shutil.copyfile(NAVIRES / nom / "navire.toml", racine / nom / "navire.toml")
    monkeypatch.setattr(chemins, "RACINE_NAVIRES", racine)
    return racine


@pytest.mark.parametrize("nom", ("conteneurs_elance", "ferry_barfleur", "peche_chalutier_20m", "ferry_cote_d_opale"),
                         ids=("mono", "bi", "peche", "copie"))
def test_estimation_garde_les_sections_a_la_main(nom, navires_copies):
    """§ 8.2, point 3 : l'estimation garde les sections du point 1, [fiche] (§ 8.4) et les commentaires d'en-tête
    (§ 8.1 : « # LICENCE NC : … »), et la fiche obtenue se relit."""
    chemin = navires_copies / nom / "navire.toml"
    lignes = chemin.read_text(encoding="utf-8").split("\n")
    assert "fiche" not in fiche(nom), "navire d'essai à changer : il a déjà une section [fiche]"
    avant = "\n".join([lignes[0], EN_TETE, *lignes[1:]]) + FICHE
    chemin.write_text(avant, encoding="utf-8", newline="\n")

    apres, _ = estimer_navire.estimer(nom)

    assert EN_TETE in apres.split("\n[")[0], "commentaire d'en-tête perdu"
    assert "# commentaire de la section à garder" in apres
    lu_avant, lu_apres = tomllib.loads(avant), tomllib.loads(apres)
    for section in A_LA_MAIN:
        assert lu_apres.get(section) == lu_avant.get(section), f"[{section}] changée"
    chemin.write_text(apres, encoding="utf-8", newline="\n")
    lire_navire(chemin)
    assert estimer_navire.estimer(nom)[0] == apres, "une seconde estimation change la fiche"


def test_estimation_garde_une_section_inconnue(navires_copies):
    """Toute section que l'outil ne produit pas est recopiée telle quelle."""
    nom = "conteneurs_elance"
    chemin = navires_copies / nom / "navire.toml"
    chemin.write_text(chemin.read_text(encoding="utf-8") + "\n[essai_inconnue]\na = 1\n", encoding="utf-8", newline="\n")
    apres, _ = estimer_navire.estimer(nom)
    assert tomllib.loads(apres)["essai_inconnue"] == {"a": 1}
    assert "[essai_inconnue]\na = 1\n" in apres

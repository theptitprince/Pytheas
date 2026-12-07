# ETDEL © 2026 — tests des fiches navire.toml : chargement comme au serveur, navires joués, maquettes, cabine ou trafic
"""docs/40_navires.md § 8 et § 8.1."""

from __future__ import annotations

import re
import warnings

import pytest

from pytheas.commun.bibliotheque import ErreurBibliotheque, lire_navire, lister_navires

from .conftest import JOUES, MAQUETTES, NAVIRES, TOUS, fiche


def test_dix_huit_dossiers_vus_par_la_bibliotheque():
    """§ 8.3 : dix-huit dossiers, seize navires joués et deux maquettes ; § 8.1 : le nom du navire est celui du dossier."""
    assert len(TOUS) == 18 and len(JOUES) == 16
    assert set(MAQUETTES) <= set(TOUS)
    assert set(TOUS) <= set(lister_navires())


@pytest.mark.parametrize("nom", TOUS)
def test_nom_du_dossier(nom):
    """§ 8.1 : minuscules sans accent, chiffres et « _ »."""
    assert re.fullmatch(r"[a-z0-9_]+", nom)


@pytest.mark.parametrize("nom", TOUS)
def test_fiche_chargee_comme_au_serveur(nom):
    """§ 8.1 : la fiche se lit et donne un modèle prêt à intégrer, sans erreur ni avertissement."""
    from pytheas.serveur.navire import modele_depuis_navire

    with warnings.catch_warnings():
        warnings.simplefilter("error")
        donnees = lire_navire(nom)
        modele_depuis_navire(nom)
    assert donnees["identite"]["format"] == 1
    assert donnees["identite"]["nom"].strip()


@pytest.mark.parametrize("nom", JOUES)
def test_navire_joue_sections_exigees(nom):
    """§ 8.1, navire joué : [machine.dynamique], [transmetteur], [[helices]], [[safrans]], [postes_de_vue], [silhouette]."""
    d = fiche(nom)
    manquantes = [s for s in ("transmetteur", "helices", "safrans", "postes_de_vue", "silhouette") if s not in d]
    if "dynamique" not in d.get("machine", {}):
        manquantes.append("machine.dynamique")
    assert not manquantes


@pytest.mark.parametrize("nom", JOUES)
@pytest.mark.parametrize("joue", (True, False), ids=("cabine", "trafic"))
def test_tout_navire_cabine_ou_trafic(nom, joue, publie):
    """§ 8 : chaque navire peut être conduit en cabine ou mis au trafic ; aucune fiche réservée au trafic."""
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        navire = publie(nom, joue)
    assert navire["joue"] is joue
    assert navire["feux"], "§ 8.1 : un navire joué a des feux décrits"
    assert navire["passerelle"], "§ 8 : passerelle à sa taille"


@pytest.mark.parametrize("nom", MAQUETTES)
def test_maquette_du_banc_pas_un_navire_joue(nom, publier, publie):
    """§ 8.1 : les maquettes du banc n'ont ni fiche, ni feux, ni cabine."""
    from pytheas.banc_essais import fiches

    d = fiche(nom)
    assert "postes_de_vue" not in d and "silhouette" not in d and "transmetteur" not in d
    assert not fiches.a_une_fiche(nom)
    assert not publie(nom, False).get("feux")
    with pytest.raises(ErreurBibliotheque):
        publier(nom, True)


@pytest.mark.parametrize("nom", [n for n in JOUES if n.startswith("peche_")])
def test_navire_de_peche_feux_de_la_regle_26(nom, publie):
    """§ 8.1 et § 8.7 : [identite] peche = "chalut" donne les feux de pêche (vert sur blanc)."""
    assert fiche(nom)["identite"].get("peche") == "chalut"
    assert {"peche_vert", "peche_blanc"} <= {f["nom"] for f in publie(nom)["feux"]}


def test_fichiers_des_modeles_jamais_versionnes():
    """§ 8.1 : modele_importe.glb, manifeste.json et les vues ne sont jamais versionnés."""
    import subprocess

    suivis = subprocess.run(["git", "ls-files", "navires"], cwd=NAVIRES.parent, capture_output=True, text=True, check=True)
    interdits = [f for f in suivis.stdout.splitlines() if not f.endswith("/navire.toml")]
    assert not interdits

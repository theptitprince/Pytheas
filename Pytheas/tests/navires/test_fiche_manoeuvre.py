# ETDEL © 2026 — tests de la fiche de manœuvre : une fiche PDF par navire joué, produite à la demande
"""docs/40_navires.md § 8.4."""

from __future__ import annotations

import pytest

from pytheas.banc_essais import fiches

from .conftest import JOUES, MAQUETTES


def test_une_fiche_par_navire_joue():
    """§ 8.4 : une fiche par navire joué, pas les maquettes du banc."""
    assert set(JOUES) <= set(fiches.navires_a_fiche())
    assert not set(MAQUETTES) & set(fiches.navires_a_fiche())
    with pytest.raises(ValueError):
        fiches.calculer(MAQUETTES[0], journal=lambda texte: None)


@pytest.mark.lent
def test_fiche_pdf_a_la_demande(tmp_path):
    """§ 8.4 : fiche_<id>.pdf, quatre pages, chaque page marquée de la version et de la mention du simulateur ;
    navire estimé : fiche marquée ESTIME."""
    from pytheas import __version__

    ((navire, chemin, resultat),) = fiches.generer(["peche_chalutier"], tmp_path, journal=lambda texte: None)
    assert navire == "peche_chalutier" and chemin == tmp_path / "fiche_peche_chalutier.pdf"
    assert chemin.read_bytes().startswith(b"%PDF")
    assert resultat.pages == 4 == len(resultat.textes)
    for numero, textes in enumerate(resultat.textes, start=1):
        page = "\n".join(textes)
        assert "ne pas utiliser pour la navigation" in page, f"page {numero} sans la mention"
        assert __version__ in page, f"page {numero} sans la version"
        assert "DÉBORDEMENT" not in page
    assert "ESTIME" in "\n".join(resultat.textes[0])
    tout = "\n".join(t for page in resultat.textes for t in page).lower()
    assert "vent de travers" in tout, "§ 8.4 : la fiche dit que le vent de travers limite n'est pas calculé"


@pytest.mark.lent
def test_lancements_alternes_du_kvlcc2():
    """§ 8.4, air de lancement (docs/10_physique.md, Questions ouvertes 5) : l'essai inverse une machine qui tourne, et
    les lancements possibles sans recharge ne comptent que l'air des lancements tentés : 12 possibles ou plus, alors
    les 12 réussissent (la recharge ne fait qu'en ajouter)."""
    f = fiches.calculer("kvlcc2", ("machine",), journal=lambda texte: None)
    (ligne,) = [l for l in f.temps_machine if l.libelle.startswith("Lancements alternés")]
    assert "inversant la machine en marche" in ligne.libelle and "machine stoppée" not in ligne.libelle
    assert f.valeurs["lancements_possibles"] < 12.0 or ligne.valeur.startswith("12/12"), ligne.valeur

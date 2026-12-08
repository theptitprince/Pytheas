# ETDEL © 2026 — tests du serveur : point de route à terre refusé sauf le dernier (accostage)
"""docs/50_postes.md § 9.2 : `controler_route` refuse un point tournant à terre, sauf le dernier point de la route ;
et aucun des scénarios livrés n'a de point tournant à terre."""

from __future__ import annotations

from pathlib import Path

import pytest

from pytheas.serveur.salle import ErreurPreparation, controler_route

import pytheas


class _Zone:
    """Zone factice : terre pour n > 0 ; sans `a_terre` utile quand `terre` est faux (zone d'essai)."""

    def __init__(self, terre=True):
        self.terre = terre

    def dans_emprise(self, n, e):
        return True

    def a_terre(self, n, e):
        return self.terre and n > 0.0


def _route(*ns):
    return {"vitesse": 3.0, "points": [{"n": n, "e": 0.0, "vitesse": None} for n in ns]}


def test_point_intermediaire_a_terre_refuse():
    with pytest.raises(ErreurPreparation, match=r"point tournant n° 2 à terre"):
        controler_route(_route(-100.0, 50.0, -100.0), _Zone(), "cible")


def test_dernier_point_a_terre_admis_et_route_en_eau():
    controler_route(_route(-100.0, 50.0), _Zone(), "cible")
    controler_route(_route(-100.0, -200.0), _Zone(), "cible")


def test_zone_sans_terre_inchangee():
    controler_route(_route(50.0, 60.0, 70.0), _Zone(terre=False), "cible")


def test_scenarios_livres_valides():
    from pytheas.commun.zone import charger_zone
    from pytheas.serveur.salle import preparation_depuis_scenario
    dossier = Path(pytheas.__file__).parent / "banc_essais" / "scenarios"
    fichiers = sorted(dossier.glob("*.toml"))
    assert len(fichiers) == 10
    for fichier in fichiers:
        preparation = preparation_depuis_scenario(fichier)
        zone = charger_zone(preparation["zone"])
        for navire in preparation["navires"]:
            if navire["route"] is not None:
                try:
                    controler_route(navire["route"], zone, navire["nom"])
                except ErreurPreparation as erreur:      # « hors de l'emprise » : écart antérieur (collision30), hors sujet
                    assert "à terre" not in str(erreur), (fichier.name, erreur)


def _scenario_modifie(tmp_path, remplacements, nom="fautif"):
    """Copie d'un scénario livré dont le texte est modifié (remplacements : liste (ancien, nouveau))."""
    source = Path(pytheas.__file__).parent / "banc_essais" / "scenarios" / "essai_radar_trafic.toml"
    texte = source.read_text(encoding="utf-8")
    for ancien, nouveau in remplacements:
        assert ancien in texte, ancien
        texte = texte.replace(ancien, nouveau, 1)
    chemin = tmp_path / f"{nom}.toml"
    chemin.write_text(texte, encoding="utf-8")
    return chemin


def test_scenario_livre_sans_motif():
    from pytheas.serveur.salle import preparation_depuis_scenario
    dossier = Path(pytheas.__file__).parent / "banc_essais" / "scenarios"
    for fichier in sorted(dossier.glob("*.toml")):
        assert [n["motif"] for n in preparation_depuis_scenario(fichier)["navires"] if n["motif"]] == [], fichier.name


def test_scenario_position_hors_emprise_charge_avec_motif(tmp_path):
    import re
    from pytheas.serveur.salle import preparation_depuis_scenario, navires_valides
    source = Path(pytheas.__file__).parent / "banc_essais" / "scenarios" / "essai_radar_trafic.toml"
    texte = source.read_text(encoding="utf-8")
    ancien = re.search(r"^lat = [\d.]+", texte, re.M).group(0)
    chemin = _scenario_modifie(tmp_path, [(ancien, "lat = 10.0")])
    preparation = preparation_depuis_scenario(chemin)
    assert "hors de l'emprise" in preparation["navires"][0]["motif"]
    assert len(navires_valides(preparation)) == len(preparation["navires"]) - 1


def test_scenario_point_intermediaire_a_terre_charge_avec_motif(tmp_path, monkeypatch):
    import pytheas.commun.zone as module
    from pytheas.serveur.salle import preparation_depuis_scenario, navires_valides
    source = Path(pytheas.__file__).parent / "banc_essais" / "scenarios" / "essai_radar_trafic.toml"
    texte = source.read_text(encoding="utf-8")
    bloc = "[[navires.route.points]]"
    debut = texte.index(bloc)
    fin = texte.index("[[navires]]", debut) if "[[navires]]" in texte[debut:] else len(texte)
    chemin = tmp_path / "a_terre.toml"
    chemin.write_text(texte[:debut] + texte[debut:fin] + texte[debut:fin] + texte[fin:], encoding="utf-8")
    vraie = module.charger_zone

    class Terre:                                   # zone d'essai dont tout point est à terre
        def __init__(self, zone):
            self._zone = zone

        def __getattr__(self, nom):
            return getattr(self._zone, nom)

        def a_terre(self, n, e):
            return True

    monkeypatch.setattr(module, "charger_zone", lambda nom: Terre(vraie(nom)))
    preparation = preparation_depuis_scenario(chemin)
    assert "point tournant n° 1 à terre" in preparation["navires"][1]["motif"]
    assert len(navires_valides(preparation)) == len(preparation["navires"]) - 1


def _servir(tmp_path, texte, nom="fautif"):
    """Serveur seul sur un scénario, 1 s de service (sous-processus) ; rend (code, sortie)."""
    import subprocess
    import sys
    chemin = tmp_path / f"{nom}.toml"
    chemin.write_text(texte, encoding="utf-8")
    racine = Path(pytheas.__file__).parent.parent
    fini = subprocess.run([sys.executable, "-m", "pytheas.serveur", "--scenario", str(chemin), "--sans-nmea",
                           "--port-tcp", "0", "--port-udp", "0", "--duree", "1",
                           "--enregistrements", str(tmp_path / "enr")],
                          cwd=racine, capture_output=True, encoding="utf-8", errors="replace", timeout=120)
    return fini.returncode, fini.stdout + fini.stderr


def test_serveur_scenario_fautif_navire_ecarte(tmp_path):
    source = Path(pytheas.__file__).parent / "banc_essais" / "scenarios" / "essai_radar_trafic.toml"
    texte = source.read_text(encoding="utf-8").replace("lon = -6.1447658", "lon = -9.0", 1)
    code, sortie = _servir(tmp_path, texte)
    assert code == 0, sortie
    assert sum("écarté" in ligne and "hors de l'emprise" in ligne for ligne in sortie.splitlines()) == 1, sortie
    assert "PRET" in sortie


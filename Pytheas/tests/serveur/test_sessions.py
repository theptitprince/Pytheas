# ETDEL © 2026 — tests du serveur : session archivée, journal, empreintes, rejeu au bit près
"""Sessions archivées (docs/50_postes.md § 10.3 ; docs/00_cadre.md § 4.2, § 4.8)."""

from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest

from .conftest import NAVIRE, RACINE

# Une session jouée puis close par le module (une quinzaine de secondes) : tout le fichier est lent.
pytestmark = pytest.mark.lent

ANCIENNE = "2020-01-01_000000_ancienne_session"


@pytest.fixture(scope="module")
def session(lancer_serveur, tmp_path_factory):
    """Session jouée puis close : prise de commande, ordres, pause et reprise ; rend (dossier des enregistrements,
    dossier de la session). Une session ancienne attend déjà dans le dossier quand le serveur démarre."""
    enregistrements = tmp_path_factory.mktemp("enregistrements")
    ancienne = enregistrements / "sessions" / ANCIENNE
    ancienne.mkdir(parents=True)
    (ancienne / "session.json").write_text("{}", encoding="utf-8")
    os.utime(ancienne, (0, 0))               # datée de 1970 : rien ne doit l'effacer d'office
    serveur = lancer_serveur("--enregistrements", str(enregistrements))
    conning, instructeur = serveur.cabine("conning"), serveur.instructeur()
    assert conning.envoyer("commande", navire=NAVIRE, groupe="")["type"] == "accuse"
    assert instructeur.temps_avance()
    assert conning.envoyer("ordres", navire=NAVIRE, ordres={"barre": 0.3, "pas": 0.7})["type"] == "accuse"
    while instructeur.pas() < 150:           # 3 s de simulation, barre et pas en mouvement
        pass
    assert instructeur.envoyer("simulation", pause=True)["type"] == "accuse"
    assert conning.envoyer("ordres", navire=NAVIRE, ordres={"barre_tribord": -0.2})["type"] == "accuse"
    assert instructeur.envoyer("simulation", pause=False)["type"] == "accuse"
    depart = instructeur.pas()
    while instructeur.pas() < depart + 100:
        pass
    dossier = serveur.dossier_session
    assert serveur.arreter() == 0
    return enregistrements, dossier


def _journal(dossier) -> list[dict]:
    lignes = (dossier / "journal_ordres.jsonl").read_text(encoding="utf-8").splitlines()
    return [json.loads(ligne) for ligne in lignes]


def test_session_archivee_dans_les_enregistrements(session):
    """§ 10.3 : le serveur archive le journal de chaque exercice dans `enregistrements/sessions`."""
    enregistrements, dossier = session
    assert dossier.parent == enregistrements / "sessions"
    assert (dossier / "journal_ordres.jsonl").stat().st_size > 0
    assert json.loads((dossier / "session.json").read_text(encoding="utf-8"))


def test_scenario_archive_avec_la_session(session):
    """§ 10.3 : le journal comprend le scénario de la préparation (de quoi rejouer sans l'original)."""
    _, dossier = session
    assert list(dossier.glob("*.toml"))


def test_ordres_journalises_avec_leur_pas(session):
    """§ 4.2, § 10.3 : chaque commande est journalisée avec le numéro du pas où elle s'applique, en pas croissants ;
    l'ordre donné en pause porte le pas de la reprise, postérieur aux premiers."""
    _, dossier = session
    journal = _journal(dossier)
    pas = [ligne["pas"] for ligne in journal]
    assert all(isinstance(p, int) and p >= 0 for p in pas) and pas == sorted(pas)
    barre = [l for l in journal if l["genre"] == "ordres" and l["ordres"].get("barre_babord") == 0.3]
    pause = [l for l in journal if l["genre"] == "ordres" and l["ordres"] == {"barre_tribord": -0.2}]
    assert len(barre) == 1 and len(pause) == 1
    assert barre[0]["navire"] == NAVIRE and barre[0]["ordres"]["pas_tribord"] == 0.7
    assert 0 < barre[0]["pas"] < 150 <= pause[0]["pas"]


def test_prise_de_commande_journalisee(session):
    """§ 10.3, § 11.12 : la prise de commande est au journal (événement sans effet sur le monde)."""
    _, dossier = session
    prise, *suite = [ligne for ligne in _journal(dossier) if ligne["genre"] == "commande"]
    assert all(not any(depart["groupes"].values()) for depart in suite)      # fermeture du poste : groupes vacants
    assert prise["navire"] == NAVIRE
    assert set(prise["groupes"]) == {"machines", "safran_babord", "safran_tribord", "propulseurs"}
    assert len(set(prise["groupes"].values())) == 1 and prise["fenetre"] in prise["groupes"].values()


def test_journal_note_l_empreinte_de_la_zone_et_des_navires(session):
    """§ 10.3 : le journal note l'empreinte de la zone et des navires (SHA-256 des fichiers servis)."""
    _, dossier = session
    notes = json.loads((dossier / "session.json").read_text(encoding="utf-8"))
    empreintes = [notes["zone"]["empreinte"], *(navire["empreinte"] for navire in notes["navires"])]
    assert len(notes["navires"]) == 1 and notes["navires"][0]["nom"] == NAVIRE
    for empreinte in empreintes:
        assert isinstance(empreinte, str) and len(empreinte) == 64 and int(empreinte, 16) >= 0


def test_journal_note_l_edition_de_la_zone(session):
    """§ 10.3 : le journal note l'édition de la zone, avec son empreinte."""
    _, dossier = session
    notes = json.loads((dossier / "session.json").read_text(encoding="utf-8"))
    assert any("edition" in champ for champ in notes["zone"])


def test_sessions_pas_effacees_d_office(session):
    """§ 10.3 : l'instructeur supprime les sessions quand il le souhaite : le serveur n'en efface aucune, même
    ancienne, ni à son démarrage ni à son arrêt."""
    enregistrements, dossier = session
    assert (enregistrements / "sessions" / ANCIENNE / "session.json").read_text(encoding="utf-8") == "{}"
    assert dossier.is_dir()


def test_session_rejouee_au_bit_pres(session):
    """§ 10.3, § 4.8 : une session archivée se rejoue identique au bit près (code 0 de l'outil de rejeu)."""
    _, dossier = session
    rejeu = subprocess.run([sys.executable, "-m", "pytheas.outils.rejouer", str(dossier), "--sans-trace-fine"],
                           cwd=RACINE, capture_output=True, encoding="utf-8", errors="replace", timeout=600)
    assert rejeu.returncode == 0, rejeu.stdout[-3000:] + rejeu.stderr[-3000:]

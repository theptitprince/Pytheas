# ETDEL © 2026 — tests du serveur : heure de l'exercice et marée changées à chaud, par le vrai réseau, et rejeu
"""Une seule horloge (ETDEL, 16/12/2026 ; docs/50_postes.md § 10.2) : le message `eclairage` change l'heure de l'exercice en
cours ; la marée la suit aussitôt, journalisée avec son pas, et la session se rejoue au bit près."""

from __future__ import annotations

import json
import subprocess
import sys

import pytest

from .conftest import RACINE

pytestmark = [pytest.mark.lent,
              pytest.mark.skipif(not (RACINE / "monde" / "manche").is_dir(), reason="monde manche absent de la copie")]

SCENARIO = "pytheas/banc_essais/scenarios/manche_ferry_215_maquette.toml"


def _hauteur(instructeur) -> tuple[str, float]:
    """(heure UTC, hauteur d'eau au port de référence) du deuxième message champs reçu (le premier peut précéder)."""
    instructeur.attendre("champs")
    champs = instructeur.attendre("champs")
    assert champs["ports"][0]["nom"] == "Le Havre"
    return champs["utc"], champs["ports"][0]["hauteur"]


def test_heure_et_maree_a_chaud_rejouees_au_bit_pres(lancer_serveur, tmp_path):
    serveur = lancer_serveur("--enregistrements", str(tmp_path), scenario=("--scenario", SCENARIO))
    instructeur = serveur.instructeur(champs=True)
    assert instructeur.temps_avance()
    _, avant = _hauteur(instructeur)
    assert instructeur.envoyer("eclairage", heure="2026-06-21T16:00:00Z", transition=5.0)["type"] == "accuse"
    utc, apres = _hauteur(instructeur)
    assert utc.startswith("2026-06-21T16:0") and abs(apres - avant) > 1.0      # six heures plus tard, à chaud
    reglage = {"coefficient": 60, "pm": "2026-06-21T16:00:00Z"}
    assert instructeur.envoyer("environnement", maree=reglage)["type"] == "accuse"
    _, pleine = _hauteur(instructeur)
    assert pleine > 6.0                                                       # pleine mer à l'heure de l'exercice
    assert instructeur.envoyer("environnement", maree={"coefficient": 60, "pm": "midi"})["type"] == "erreur"
    depart = instructeur.pas()
    while instructeur.pas() < depart + 100:
        pass
    dossier = serveur.dossier_session
    assert serveur.arreter() == 0
    journal = [json.loads(x) for x in (dossier / "journal_ordres.jsonl").read_text(encoding="utf-8").splitlines()]
    heure = next(x for x in journal if x["genre"] == "eclairage")
    maree = next(x for x in journal if x["genre"] == "maree")
    assert heure["horloge"] is True and 0 < heure["pas"] < maree["pas"]
    assert maree["reglages"] == {"maree_coefficient": 60.0, "maree_pm": "2026-06-21T16:00:00Z"}
    rejeu = subprocess.run([sys.executable, "-m", "pytheas.outils.rejouer", str(dossier), "--sans-trace-fine"],
                           cwd=RACINE, capture_output=True, encoding="utf-8", errors="replace", timeout=600)
    assert rejeu.returncode == 0, rejeu.stdout[-3000:] + rejeu.stderr[-3000:]

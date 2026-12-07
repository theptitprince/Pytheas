Tâche : conformer le trafic et la lecture des scénarios de Pytheas aux § 9 et § 10.1. Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans le rapport.

Lis d'abord en entier `.claude/taches/brief_corrections.md` (décisions d'ETDEL : `docs/` est la référence et le code s'y conforme ; règles de travail ; ce que tu rends). Consigne : `docs/50_postes.md` § 9 et § 10.1.

Périmètre (`D:\CLAUDE_CODE\_SIMU\Pytheas`) : `pytheas/outils/rejouer.py`, `pytheas/commun/bibliotheque.py` (`lire_scenario` seulement), `pytheas/serveur/trafic/`, `pytheas/serveur/scenario/`, `tests/scenarios/` (retirer les marques d'échec attendu que ta correction fait passer, rien d'autre).

Écarts établis par les tests de `tests/scenarios/` (échecs attendus stricts) :
1. § 10.1 : `lire_scenario` accepte une section inconnue à la racine (`[mission]`, `[objectifs]`, `[[declencheurs]]`, `[[evenements]]`) ; les clés inconnues des sections connues sont déjà refusées et nommées : fais de même à la racine.
2. § 9.2 : fin de route par défaut « stopper » au lieu de ce que dit le §.
3. § 9.3 : feu de mât avant du navire de pêche éteint, contre ce que dit le §.
4. Docstring de `pytheas/serveur/scenario/__init__.py` : annonce « déclencheurs, actions et pannes » à venir, contraire au § 10.1.

5. Les générateurs aléatoires viennent d'être conformés au § 4.8 : `trafic/cinematique.py` `mouvements_initiaux` rend maintenant (mouvements, aleas) et `etat_depart` reçoit `aleas`. Sept tests de `tests/scenarios/test_cinematique.py` appellent encore l'ancienne forme (TypeError « tuple indices must be integers »). Adapte ces appels à la nouvelle signature, sans rien changer à ce que chaque test exige.
6. `pytheas/outils/rejouer.py` : un serveur lancé avec `--sans-module <module>` note `modules_desactives` dans `session.json` ; avant `charger_exercice`, le rejeu doit appeler `regler_modules_desactives(d.get("modules_desactives", ()))` (`pytheas/serveur/scenario/exercice.py`), sinon la session ne se rejoue pas. Vérifie par un serveur réel lancé avec `--sans-module vent` puis le rejeu : identique au bit près.

Vérification : `.venv/Scripts/python.exe -m pytest tests/scenarios tests/environnement -q` ; les 18 fiches de navires et le scénario d'essai `pytheas/banc_essais/scenarios/essai_eflexer_petits_fonds.toml` se chargent ; une session enregistrée par un serveur réel avec un navire de trafic sur route se rejoue identique (`python -m pytheas.outils.rejouer <session> --sans-trace-fine` ; serveur sur ports libres `--port-tcp 0 --port-udp 0 --sans-nmea --enregistrements <dossier temporaire>`).

À la fin, écris ton rapport (ce que la tâche demande de rendre) dans `.claude/taches/journal/scenarios_conformite.md`, et rends-le aussi en réponse.

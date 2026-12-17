<!-- ETDEL © 2026 — journal : scénarios tous supprimables, puis explorateur d'exercices (essai du 17/12/2026) -->
# essai_17_12_scenarios (17/12/2026)

## État pour une reprise
- Branche `chantier/scenarios`, copie `chantiers\scenarios`. Étape 1 (suppression de tous les scénarios) : commitée, fusionnable seule.
- Étape 2 (fenêtre « Exercices ») : en cours.
- Essais à rejouer par l'orchestrateur (ils ouvrent des ports) : `tests/serveur/test_instructeur_cabines.py -k scenario`.

## Étape 1 — tous les scénarios se suppriment
- Serveur (`pytheas/serveur/salle.py`, `Salle.supprimer`) : plus de refus pour un scénario livré. Le nom doit figurer dans la liste (`lister_scenarios`, noms tirés des fichiers présents : aucun chemin forgé) ; c'est le fichier servi sous ce nom (`chemin_scenario`) qui est effacé. Un scénario enregistré du même nom, masqué jusque-là par le livré, revient dans la liste (cas rare : l'enregistrement refuse un nom livré). Un fichier qui ne s'efface pas (lecture seule, ouvert) rend une `erreur` au lieu de faire tomber la réponse.
- Poste instructeur (`Phileas/instructeur/instructeur.gd`) : confirmation « Supprimer le scénario « nom » ? » (sans « enregistré ») ; `supprimer_scenarios(noms)` envoie un `supprimer` par nom et garde son id ; « Scénario « nom » supprimé » n'est notifié qu'à l'accusé, le refus du serveur sinon (notification « Refusé par le serveur : … » déjà en place).
- `PROTOCOLE_RESEAU.md` : paragraphe de l'action `supprimer` accordé.

## Références
Documents utilisés : `.claude/taches/essai_17_12_scenarios.md` ; `docs/50_postes.md` § 10.1, § 10.2 ; `Pytheas/pytheas/commun/PROTOCOLE_RESEAU.md` ; `Pytheas/pytheas/serveur/salle.py`, `reseau.py` ; `Pytheas/pytheas/commun/bibliotheque.py` ; `Pytheas/installation/construire.ps1` ; `Phileas/instructeur/instructeur.gd`.
Documents utiles : `docs/90_organisation.md` § 14 ; `Pytheas/CHANGELOG.md`.

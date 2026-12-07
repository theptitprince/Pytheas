<!-- ETDEL © 2026 — tâche : préparer un exercice sans cabine, étape 1 : étude avant de coder (lecture seule) -->
Tu tournes sans personne pour te répondre : en cas de doute, prends le défaut le plus simple, note-le et continue. **Lecture seule** : tu ne modifies aucun fichier, hors ton compte rendu.

Lis d'abord `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, `docs/00_cadre.md` (§ 4.2, § 4.4), `docs/90_organisation.md` (§ 14.1, § 14.2) et, dans `docs/50_postes.md`, les § 10.1, 10.2, 11.8, 11.11 et l'« À faire » 0.31.0 (deuxième remarque d'ETDEL du 16/11/2026).

## Besoin (ETDEL, 16/11/2026)
On prépare d'abord l'exercice (navires, positions, environnement), on attribue les cabines ensuite. Aujourd'hui un navire ajouté sans cabine libre part au trafic (« un navire sans cabine est un PNJ », `pytheas/serveur/salle.py`). Voulu : il reste un **navire joué en attente de cabine** ; l'exercice s'enregistre ainsi ; au lancement, un navire joué sans cabine est signalé à l'instructeur (défaut, à confirmer par ETDEL).

## Ce que je te demande
Dans `main` de `D:\CLAUDE_CODE\_SIMU\Pytheas` et de `D:\CLAUDE_CODE\_SIMU\Phileas` (ne lis pas `chantiers\`) :
1. Où se décide aujourd'hui qu'un navire est joué ou de trafic : préparation (`salle.py`), exercice et scénario enregistré (`pytheas/serveur/scenario/`), protocole (`pytheas/commun/protocole.py`, `PROTOCOLE_RESEAU.md`, `exemples_protocole/`, miroir `Phileas/reseau/protocole.gd`), poste instructeur (`Phileas/instructeur/`). Fichier et ligne pour chaque endroit.
2. **Le plus petit changement** qui donne le besoin, sans rien casser : les scénarios déjà enregistrés par ETDEL (`enregistrements/scenarios/`) doivent se relire ; la version du protocole ne monte que si un message existant ne se relit plus (§ 4.4) ; le rejeu au bit près reste. Cherche d'abord si une information déjà portée suffit (modèle physique du navire, champ existant) avant de proposer un champ nouveau ; compare au plus deux solutions et retiens-en une.
3. Ce que fait au lancement un navire joué sans cabine : état des lieux du code pour un navire joué dont la cabine n'a aucune fenêtre présente (c'est le cas le plus proche) ; dis ce qui en découle sans rien inventer.
4. Découpe en étapes petites, chacune avec son agent (§ 14.1 : principal pour `salle.py`, le protocole et `scenario/` hors trafic ; `scenarios` ; `interface` pour `Phileas/reseau/` ; `instructeur` pour `Phileas/instructeur/`), ses fichiers, son essai court, et l'ordre ; dis lesquelles peuvent tourner ensemble (fichiers disjoints).
5. Les questions qui reviennent à ETDEL, chacune avec son défaut.

## Compte rendu
Court (deux pages au plus), dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\exercice_sans_cabine_etude.md`, terminé par une liste de références (documents utilisés, puis utiles). Ta réponse finale en reprend l'essentiel : solution retenue, fichiers et lignes, étapes, questions.

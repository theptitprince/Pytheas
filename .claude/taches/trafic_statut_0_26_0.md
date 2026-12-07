Tâche (agent scenarios, part serveur et protocole) : statut de navigation et livrée du trafic (`docs/50_postes.md`, À faire 0.26.0). Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans le rapport. Lis d'abord `CLAUDE.md`, `.claude/taches/brief_corrections.md`, `docs/50_postes.md` § 9.3 et § 10, `docs/40_navires.md` § 8.7 et § 8.8, `docs/20_instruments.md` § 6.6 (statut AIS), et `pytheas/commun/PROTOCOLE_RESEAU.md`.

Périmètre : `D:\CLAUDE_CODE\_SIMU\Pytheas\` : `pytheas/serveur/` hors `physique/` (scénario, trafic, `feux_navire.py`, AIS), les ajouts de protocole (`pytheas/commun/protocole.py`, `PROTOCOLE_RESEAU.md`, trames d'exemple ; compatibles, version 1 gardée) et les tests du serveur. Ni Phileas (une tâche de l'agent instructeur suivra, d'après ton rapport), ni la physique, ni les fiches navire.

1. **Statut de navigation** d'un navire de trafic : défini à sa création (scénario et ajout en direct par l'instructeur), modifiable à un point de route (le statut change quand le navire y passe) ; journalisé et rejoué au bit près.
2. **Feux et marques** qui en découlent (RIPAM, § 9.3), jour et nuit, publiés comme ceux du navire joué ; statut AIS (message 1) accordé.
3. **Livrée modifiable en place** : l'instructeur change la livrée d'un navire de trafic sans le retirer ni le recréer.
4. Liste, pour l'agent instructeur, de ce que le poste instructeur doit montrer et envoyer (messages, champs).

Vérification, depuis `D:\CLAUDE_CODE\_SIMU\Pytheas` : tests du serveur (nouveaux pour chaque exigence) ; serveur réel sur ports libres, session avec un statut changé à un point de route, rejeu identique.

Rapport (fichiers, messages ajoutés, choix, liste pour l'instructeur) dans `.claude/taches/journal/trafic_statut_0_26_0.md`, rendu aussi en réponse. Aucun commit.

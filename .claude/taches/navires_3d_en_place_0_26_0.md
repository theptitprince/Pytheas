Tâche (agent rendu3d) : la vue 3D met à jour les navires en place à chaque message `navires`, au lieu de tout reconstruire (`docs/50_postes.md` § 9.4 : livrée modifiable en place). Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans le rapport. Lis d'abord `CLAUDE.md`, `.claude/taches/brief_corrections.md`, `docs/50_postes.md` § 9.4 et § 11.2, puis `.claude/taches/journal/trafic_instructeur_0_26_0.md` (« Hors de mon périmètre », point 1).

Constat : `Phileas/poste/passerelle_3d.gd`, `afficher_navires`, libère et reconstruit tous les navires, navire joué et timonerie compris, à chaque message `navires`. Depuis 0.26.0 le serveur en envoie un après chaque changement du trafic en direct (ajout, retrait, livrée) : la passerelle serait refaite à chaque fois.

Périmètre : `D:\CLAUDE_CODE\_SIMU\Phileas\poste\passerelle_3d.gd` (et la carte 2D ou les autres vues seulement si elles reconstruisent de même, à rapporter). `navires3d/navire_3d.gd` a déjà `Navire3D.repeindre(modele, description)` : réutilise-la. Ni Pytheas, ni `navires3d/gabarits.gd`, `atelier.gd`, `socle/postes_vue.gd` (une autre tâche y travaille).

1. Navire joué : gardé tel quel (modèle, timonerie, poste et regard) si son nom et son modèle n'ont pas changé ; repeint en place si seule sa livrée a changé ; reconstruit sinon.
2. Autres navires : même règle par nom ; les nouveaux sont construits, les absents libérés.
3. Aucun à-coup visible au changement du trafic en direct.

Vérification : `godot --headless --path D:\CLAUDE_CODE\_SIMU\Phileas --import` sans erreur ; serveur réel sur ports libres (depuis `D:\CLAUDE_CODE\_SIMU\Pytheas`), cabine `vue3d` sans écran contre lui : 0 « SCRIPT ERROR » ; script d'essai temporaire : ajout d'un navire de trafic en direct, changement de livrée, retrait, en vérifiant que le nœud du navire joué et de sa timonerie est le même objet avant et après, et qu'un navire repeint garde son nœud ; captures avant/après la livrée dans `D:\CLAUDE_CODE\_SIMU\captures\trafic_0_26_0\` (fenêtre qui se ferme seule), regardées.

Rapport (fichiers, choix, vérifications) dans `.claude/taches/journal/navires_3d_en_place_0_26_0.md`, rendu aussi en réponse. Aucun commit.

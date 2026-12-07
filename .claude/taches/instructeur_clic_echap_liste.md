<!-- ETDEL © 2026 — tâche : poste instructeur, clic en cours, Échap avec un champ au focus, liste du trafic qui suit le navire choisi -->
Tu tournes sans personne pour te répondre. Écriture permise : la copie Phileas `D:\CLAUDE_CODE\_SIMU\chantiers\defauts_instructeur_phileas` (branche `chantier/defauts_instructeur`), fichiers de `instructeur/` seulement ; ton rapport `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\instructeur_clic_echap_liste.md`. Pas de commit (l'orchestrateur relit et commite). Compte rendu court.

Lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, `docs\50_postes.md` § 10.2, et les points 2, 4 et 5 du relevé `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\trafic_controle.md` (preuves, fichiers, lignes).

Trois défauts, chacun corrigé à la racine, au plus petit, sans cas particulier, rien d'autre :
1. **Clic sur la carte en cours d'exercice, sans mode armé** : il déplace le navire choisi (valeurs du panneau « Déplacer » de la page Général, même invisible). Attendu, comme en préparation (déjà corrigé) : un clic choisit, ne déplace jamais ; le déplacement ne se fait que par le geste prévu pour cela (glissé, ou « Appliquer sur place » du panneau Général). Cause relevée : `instructeur.gd` l. 553, 1354-1356, 1452-1478. Regarde comment la préparation a été corrigée et reprends le même chemin.
2. **Échap avec un champ numérique au focus** ne désarme pas « Placer » (il en faut deux, un clic carte entre les deux ajoute un navire). Attendu : un Échap désarme, quel que soit le focus (le texte tapé reste appliqué, comme pour les autres boutons).
3. **Liste du trafic** au-delà de 12 navires : le navire choisi doit rester visible (défilement jusqu'à lui) ; `panneau_pnj.gd` l. 584-585.

Contrôles : `godot --headless --path <copie> --import` si besoin, lancement headless sans SCRIPT ERROR ni erreur de parse ; si possible un pilote `--script` court par défaut (comme le relevé, scratchpad, ports 47972/47973, fenêtre hors écran `--position -6000,-6000 --audio-driver Dummy`, serveur depuis `D:\CLAUDE_CODE\_SIMU\chantiers\defauts_instructeur` par `.venv\Scripts\python.exe -m pytheas.serveur …`, jamais `python` nu), avant/après. Un seul Godot à la fois ; arrête tout ce que tu lances, par PID.

Rapport : cause, correctif (fichiers, lignes), preuve avant/après, non vérifié ; puis Références (documents utilisés, puis utiles).

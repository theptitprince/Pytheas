Tâche (agent navires) : fardage de l'E-Flexer, yeux des modèles générés, hauteur d'œil, cohérence géométrique (`docs/10_physique.md` et `docs/40_navires.md`, À faire 0.26.0). Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans le rapport. Lis d'abord `CLAUDE.md`, `.claude/taches/brief_corrections.md`, `docs/40_navires.md` § 8.2, § 8.5 et § 8.6, `docs/10_physique.md` (vent sur le navire) et § 5.15.

Périmètre : `D:\CLAUDE_CODE\_SIMU\Pytheas\` : `navires/ferry_eflexer/navire.toml` (`[vent]`, `[silhouette]`), `[postes_de_vue]` de `kvlcc2`, `ferry_hiroshima` et `peche_chalutier`, `pytheas/outils/importer_modele.py` ; Phileas : `navires3d/` (`gabarits.gd`, `atelier.gd`) et `socle/postes_vue.gd`. Ni la physique, ni le banc, ni `Phileas/poste/vue3d/`.

1. **Fardage de l'E-Flexer** : H_BR et surfaces de `[vent]` mesurées sur le modèle importé, cohérentes avec les yeux à 25,5 m ; écart chiffré au banc (giration, dérive au vent) et signalé (règle 1).
2. **Yeux et plages** du KVLCC2, du ferry de 100 m et du chalutier de 16 m relevés dans le volume de leur timonerie, comme sur les modèles reçus (§ 8.6).
3. **Hauteur d'œil** : une seule règle, 1,70 m au-dessus du plancher (ESTIME), accordée partout : `HAUTEUR_YEUX` de `gabarits.gd` et de `postes_vue.gd`, relevé `hauteur_oeil` d'`importer_modele.py`, cotes de la timonerie.
4. **Essai de cohérence géométrique** des modèles générés (§ 8.5), sur le registre des pièces d'`atelier.gd` : outil d'essai lançable, non publié.

Vérification : banc de l'E-Flexer (`.venv/Scripts/python.exe -m pytheas.banc_essais --navire ferry_eflexer --complet --rapport --sortie %TEMP%\banc_navires_0_26`) comparé à `%TEMP%\banc_pas_manoeuvre` ; tests des navires ; `godot --headless --path D:\CLAUDE_CODE\_SIMU\Phileas --import` sans erreur ; vues de la vitrine refaites pour les trois modèles générés (`res://navires3d/vitrine.tscn -- --vues`) ; captures de passerelle dans `D:\CLAUDE_CODE\_SIMU\captures\yeux_0_26_0\` (dézoom maximal, 75°), regardées.

Rapport (fichiers, valeurs avant/après, écarts au banc, captures) dans `.claude/taches/journal/navires_0_26_0.md`, rendu aussi en réponse. Aucun commit.

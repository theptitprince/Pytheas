Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, branche `chantier/3D` (451014c). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie. Lis le compte rendu `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_manche_inventaire.md`, § 2, tableau « Téléchargements », et `docs/30_monde.md` § 7.4.3 (registre et provenance).

## But
ETDEL a accordé le 20/11/2026 les téléchargements de cette liste, pour la base de la Manche (niveaux 9 et 11) et la Seine aval. Fais-les, inscris-les au registre, et vérifie chaque fichier reçu.

1. **#1** OSM Geofabrik Bretagne.
2. **#2** RGE ALTI, en deux parties :
   - à 25 m pour les quelque 200 dalles hors de la Seine (la base n'a besoin que de 50 m) ; adapte `telecharger` s'il le faut ;
   - à 5 m pour les 8 dalles de la Seine aval (fenêtre T3 et maîtres à venir).
   Pas de doublon avec les 216 dalles déjà là.
3. **#3** OS Terrain 50. Vérifie la licence OGL v3 sur la page de l'OS avant le téléchargement ; si ce n'est pas une licence ouverte sans compte, ne télécharge pas et dis-le.
4. **#4** Copernicus DEM GLO-30, les 5 dalles nommées. Vérifie leurs noms dans le registre AWS.
5. **#5** EMODnet, fonds à l'ouest de 6° O.
6. **#6** Overpass, `seamark:type` sur l'emprise, côte et phares de Scilly, découpé en requêtes raisonnables, avec une pause entre elles.
7. **#7** LiDAR HD MNT et MNS à 1 m sur le couloir de la Seine aval, de 0°18' à 0°34' E. N'en reprends pas ce que `chantiers\seine` a déjà pris sur Honfleur ; lis son registre.
8. **#8** BD ORTHO à 20 cm sur le même couloir.
9. **#9** Hub'Eau Hydrométrie, les 11 marégraphes de HAROPA de Honfleur à Duclair : le dernier mois disponible.
10. **#10** CurviSeine : **non**, sauté, comme proposé à ETDEL (licence non commerciale, compte non vérifié).

**Règles** :
- Aucun compte créé, aucune connexion.
- Une URL qui demande un compte ou un formulaire : ne la contourne pas, note-la.
- Chaque jeu va dans son propre dossier neuf sous `D:\CLAUDE_CODE\_SIMU\Monde\sources\telechargements\`. N'exécute rien de ce qui est téléchargé ; lis les données avec `python -I`.
- Taille réelle, empreinte et licence de chaque jeu au registre.
- Si un jeu dépasse sa taille annoncée de plus du double, arrête ce jeu et dis-le.
- Lance en avant-plan, par lots si c'est long.
- N'arrête que tes propres processus.
- Ne lance aucune production du monde.

**Contrôles** :
- Chaque fichier s'ouvre : GDAL ou la bibliothèque déjà en place.
- L'emprise couvre la demande ; liste les trous.
- Les altitudes et les profondeurs sont plausibles ; le zéro de chaque jeu est noté (ODN, EGM2008, LAT…), car il faudra le ramener au niveau moyen.

**Commit** sur `chantier/3D` du registre et de l'outil modifié, quand les contrôles passent :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — sources de la base de la Manche » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ;
- en-tête ETDEL sur tout fichier neuf ;
- aucune donnée téléchargée dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_manche_telechargements.md`, 15 lignes au plus : par jeu, la taille, l'emprise, le zéro vertical et ce qui manque ; puis le commit. Réponse finale : cinq lignes.

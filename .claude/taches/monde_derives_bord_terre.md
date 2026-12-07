<!-- ETDEL © 2026 — tâche monde_derives_bord_terre (agent monde_s57) -->
# Dérivés : un centre posé sur le bord d'une terre est à terre (R1, toutes zones)

Tu tournes sans personne pour te répondre : ne pose aucune question. Ponytail ultra.

## Cadre
- **Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine`, branche `chantier/fusion_seine`, tête du moment.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **Une preuve tourne sur `build\`** : n'écris rien dans `build\` ni dans `maitres\`. Tes passes de `derives` écrivent dans un dossier temporaire. Si l'outil ne le permet pas, monkeypatche `sortie_derives` dans un script de brouillon, sans toucher au code livré.
- **Diagnostic de départ** : `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_seine_aval_estrans.md`.

## Décision (orchestrateur général, 27/11/2026)
Le remède s'applique sans clé, à toutes les zones. Les maîtres et les gels ne changent pas ; seules les cellules, dérivées par script, changent.

## À faire
1. Dans `outils/monde_s57/derives.py` :
   - aux l. 324 et 326 (classement terre ou mer des centres), le bord compte dans la terre : `contains_xy | dwithin(g.boundary, points, GRILLE)`, ou l'équivalent le plus court ;
   - à la l. 459 : `dedans &= ~terre`.
   Vérifie ces numéros de ligne sur la tête du moment. Ajoute un petit test : un centre posé exactement sur une arête de LNDARE est à terre.
2. **Mesure, zone par zone**, sur toutes les zones qui ont des dérivés, zones fines et bases (liste : `config/monde.toml` et `config/zones/*.toml` qui ont [s57]) :
   - repasse `derives` dans un dossier temporaire avec le nouveau code ;
   - compare à `build\derives\<zone>\` par lecture des couches.
   Pour chaque zone qui change, donne :
   - la surface d'estran (DEPARE à DRVAL1 < 0) retirée et ajoutée, en m² ;
   - le plus grand écart de DRVAL1, en m ;
   - les DEPCNT et SOUNDG qui changent, en nombre.
   **Si une zone change autrement que par des morceaux au bord d'une terre ou d'une cale, arrête-toi** et dis laquelle, où, et de combien.
3. Seine aval n'est pas dans cette copie : ne la rejoue pas. Seine aval l'a déjà rejouée de son côté.
4. **Commit** sur `chantier/fusion_seine` :
   - `git add` de tes fichiers seuls ;
   - identité `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, la même pour le committer ;
   - message commençant par « Monde, travail en cours vers 0.29.0 — » ;
   - aucune mention d'outil, aucun Co-Authored-By, pas de push.

## Compte rendu
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_derives_bord_terre.md`, 20 lignes au plus, références à la fin. Il donne :
- le changement, avec `fichier:ligne` ;
- la table par zone (surfaces d'estran ajoutées et retirées, écart maximal de DRVAL1, DEPCNT et SOUNDG changés), les zones inchangées en une ligne ;
- le commit.

Réponse finale en trois lignes.

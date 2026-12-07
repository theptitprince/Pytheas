<!-- ETDEL © 2026 — tâche monde_q59_code (agent monde_3d) -->
# Question 59 : coder le contour de l'estran dans monde.py (sans lancer la chaîne)

Tu tournes sans personne pour te répondre : ne pose aucune question. Ponytail ultra.

## Cadre
- **Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine`, branche `chantier/fusion_seine`, sur la tête du moment.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **N'écris rien dans `build\`** et ne lance pas `monde --controle` complet : l'orchestrateur lance la chaîne demain.
- Un autre agent travaille dans la même copie sur `outils/monde_socle/base_tuile.py` et `outils/monde_3d/pyramide.py` : n'y touche pas. Avant de commiter, ne prends que tes fichiers (`git add <fichiers>`, jamais `-A`).
- **Heure limite** : rien de long après 22 h 15. Travail commité (même partiel, et dit tel) et rapport écrit à 22 h 40 (vérifie l'heure avec `date`).
- **Étude, à suivre à la lettre** : `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_q59_contour_estran.md`. Elle est accordée telle quelle par l'orchestrateur général (26/11/2026, décision d'ETDEL : « on garde le zéro hydro défini, le SHOM sert au contour »).

## À faire, dans `outils/monde_3d/monde.py` seul
1. **`preparer`** : lit, par rang, les polygones d'estran (DEPARE_A à DRVAL1 < 0) et de terre (LNDARE_A, plus SLCONS_A pour un maître fin) des dérivés du maître qui répond (`build\derives\<m>\derives.gpkg`, ou `derives_u3.gpkg` pour une base). Raccords selon la règle de `grilles.preparer`. Les bases sans [s57] (auge, risle, saint_lo, douve) n'ont que de la terre.
2. **`image_sol`** : avant l'interpolation, les nœuds sont corrigés :
   - nœud dans la terre : `max(N, pm95)` ;
   - nœud dans l'estran de la carte : `min(N, juste sous pm95)` ;
   - autre nœud : inchangé.
   Plus **une assertion** : aucun pixel peint en estran ou en estran bas à plus d'un pas à l'intérieur de la terre du maître qui répond.
3. **`construire`**, tuile d'eau : un nœud au-dessus du ZH du monde ne compte que s'il est dans la terre ou dans l'estran de la carte.
4. **Coupe des matériaux** : inchangée (ZH du monde). Ne touche ni `construire_blender.py`, ni `sol.py`, ni `grilles.py`.
5. **Côté anglais** : le contour des bases sans carte du SHOM (base_hastings, base_beachy_head, et toute base anglaise) est tiré de leur MNT et du ZH du lieu. Ce n'est pas une carte : écris-le en commentaire `# ESTIME` avec sa méthode, à l'endroit du code qui le lit.
6. **Vérification légère, sans écrire dans `build\`** : `monde --tuile` avec sortie dans un dossier temporaire (ou l'équivalent) sur trois tuiles :
   - 9/255/172 : la tuile d'eau, plus de terrain.glb ;
   - une tuile à 3,15 m dont le contour ne change pas : terrain.glb aux mêmes octets que dans `build\` ;
   - 11/1024/687 (l'Ouse).
   Si l'outil ne sait pas sortir ailleurs que dans `build\`, ne lance rien et dis-le.
7. **Commit** sur `chantier/fusion_seine` :
   - identité `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, la même pour le committer ;
   - message commençant par « Monde, travail en cours vers 0.29.0 — » ;
   - aucune mention d'outil, aucun Co-Authored-By, pas de push.

## Compte rendu
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_q59_code.md`, 15 lignes au plus, références à la fin. Il donne :
- les fonctions touchées, avec `fichier:ligne` ;
- les trois vérifications et leur résultat ;
- le commit ;
- ce qui reste.

Réponse finale en trois lignes.

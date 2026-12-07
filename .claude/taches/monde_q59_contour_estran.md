<!-- ETDEL © 2026 — tâche monde_q59_contour_estran (étude avant code, lecture seule) -->
# Question 59 : le sol suit le contour de l'estran, pas un seuil d'altitude (étude à soumettre avant code)

Tu tournes sans personne pour te répondre : ne pose aucune question. **Lecture seule** : tu n'écris que ton rapport et des brouillons dans le dossier temporaire de ta session. N'écris rien dans `build\` et ne lance aucun outil qui y écrit. Ponytail ultra.

## Cadre
- **Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine`, tête 0ce33c9 (= chantier/3D) ; `build\` = monde 4bf48600e5cc.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **Consigne** : `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md`, question 59 (texte complet), § 7.12.1 (contrat des grilles), § 7.5.1 (base).

## La décision (ETDEL, 25/11/2026)
- Le zéro hydrographique du monde ne change pas.
- Le **contour de l'estran** suit le SHOM, c'est-à-dire ce que la carte montre en estran, au lieu d'un seuil d'altitude.
- Une terre basse derrière le trait de côte (polder, marais, vallée) n'est jamais peinte en estran.
- Une seule tâche sur `outils/monde_3d/monde.py`, soumise avant code avec la source du contour (côté anglais compris) et les tuiles qui changent.

## Questions
1. **Où sont les seuils fixes aujourd'hui ?** Dans `monde.py`, donne `fichier:ligne` pour chacun :
   - `image_sol`, la PM95 fixe à 3,15 m ;
   - la « tuile d'eau », jugée au ZH du monde (−4,79 m) ;
   - la coupe des matériaux.
2. **Quelle source pour le contour de l'estran, par maître (fins et bases, français et anglais) ?** Par exemple :
   - DEPARE à DRVAL1 < 0 ;
   - LNDARE et COALNE du maître ;
   - dérivés `build\derives\<zone>\` ;
   - cellules.
   Pour chacune, dis si elle couvre tout le monde, ce qu'elle donne côté anglais (bases hors SHOM) et ce qui se passe aux raccords entre maîtres (rang).
3. **Quelle règle proposes-tu, la plus petite ?** Par exemple : maille peinte en estran ⇔ dans le contour d'estran du maître qui répond ; terre au-dessus de son trait de côte ⇔ jamais estran.
   - Dis ce qu'elle fait pour la « tuile d'eau » des Owers (terrain.glb de 2,1 Mo) et pour la coupe des matériaux.
   - Dis si c'est la même règle ou une autre.
4. **Quelles tuiles changent ?** Chiffre-le en brouillon sans écrire dans `build\` : liste par niveau et surfaces repeintes. Vérifie au moins ces trois cas :
   - Flandre, 9/259/171 et 9/258/171 ;
   - les Owers, 9/255/172 ;
   - l'Ouse, 11/1024/686 et 1024/687.
   Toute tuile où la PM95 du lieu vaut 3,15 m et dont le contour ne change pas doit rester aux mêmes octets. Dis lesquelles changeraient quand même, et pourquoi.
5. **Coût** : temps de la chaîne et fichiers touchés (`monde.py` seul ? grilles ? recette ?), et le contrôle de recette ou de preuve à ajouter (une assertion, pas plus).

## Rapport
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_q59_contour_estran.md` :
- 30 lignes au plus ;
- chemins `fichier:ligne` ;
- une proposition unique, puis les variantes écartées en une ligne chacune ;
- références à la fin.

Réponse finale en quatre lignes.

Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (commit 7673266). Lis le compte rendu `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_controles_complets.md` ; les scripts sont dans le dossier du même nom.

## Le défaut
Sous une dalle, `generer.sol` prend la maille libre la plus proche par `STRtree.nearest`. En cas d'égalité de distance, le départage dépend de l'ensemble des points de l'arbre : un changement loin de là change le terrain sous une dalle. Avec l'édition 4, 10 ouvrages ont vu la cote de leur pied changer de 0,005 à 2,3 m sans aucune cause à moins de 45 m (digue Est de Port 2000 : de −7,08 à −4,77 m), et 36 bâtiments leur cote. Image : `D:\CLAUDE_CODE\_SIMU\captures\monde_controles\defauts_possibles.png`.

## But
Le plus petit changement de `generer.sol` pour que le choix ne dépende que du voisinage : un départage stable à égalité de distance, par une clé fixe de la maille (ses coordonnées, par exemple), et le même résultat quel que soit le reste de l'arbre. Mesure ensuite ce que ce changement fait au monde actuel : nombre de mailles, écart maximal, ouvrages dont le pied bouge, et l'effet sur les grilles du moteur s'il en a un.

Ajoute un contrôle ou une assertion qui prouve la localité : retirer ou ajouter un point loin d'une dalle ne change pas le terrain sous elle.

Ne lance pas la production du monde entier : sers-toi de `monde --tuile` sur les tuiles des 10 ouvrages. **Fichiers** : `outils/monde_3d/generer.py` seulement. Un autre agent travaille dans `outils/monde_3d/` sur le bâti : ne touche à aucun autre fichier. Aucun commit. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_sol_departage.md`, 10 lignes au plus. Réponse finale : quatre lignes.

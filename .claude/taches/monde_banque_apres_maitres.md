Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`. Lis dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` les comptes rendus `monde_maitres_integration_1.md` et `monde_teintes_facades.md`.

## But
1. **`brique_apparente`** : le maître porte maintenant ce mot de style, pour 3 bâtiments venus d'OSM. Aujourd'hui, `banque_bati` s'arrête dessus. Donne-lui l'image de la brique, celle d'avant la tâche des teintes : `git show HEAD:banque/bati/brique.png`, en fichier neuf, sans toucher `brique.png`, qui est maintenant l'enduit. Fais aussi que tout mot de style inconnu arrête l'outil avec un message clair, plutôt qu'une erreur obscure.
2. **Amers de la Hève** : le phare, la tour radar et les deux pylônes sont maintenant au maître du Havre, avec `x3d_modele` venu de la bibliothèque d'ETDEL. Remets-les à la charte avec `banque_remarquables --zone le_havre`, comme les autres modèles de Sainte-Adresse. Les entrées existantes ne changent pas. Le second pylône n'a pas de modèle propre : dis ce que l'outil en fait.
3. Refais `banque_bati --zone le_havre` et `--zone port_2000` : planche de la palette, et toits remesurés sur le maître du jour. Ce point était reporté par la tâche des teintes. Donne ce qui change.

**Contrôles** : ceux des deux outils, deux passes aux mêmes octets, puis `monde --tuile` sur 15/16391/11183 (Sainte-Adresse) et une tuile qui porte un `brique_apparente`, sortie dans ton scratchpad.

**Fichiers** : `outils/monde_3d/banque_bati.py`, `banque_remarquables.py`, `banque/bati/`, `banque/remarquables/` et `banque/catalogue.json`. Un agent `monde_s57` travaille en même temps sur les maîtres et `outils/monde_s57/` : n'y touche pas, et ne les lis qu'après sa fin de chaîne s'il le faut. Ne lance pas la production complète. Aucun commit. N'arrête que tes propres processus. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_banque_apres_maitres.md`, 10 lignes au plus. Réponse finale : quatre lignes.

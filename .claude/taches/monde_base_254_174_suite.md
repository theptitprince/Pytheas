Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`), dans la **voie sud**. Tu reprends une tâche que l'agent précédent n'a pas pu finir, faute de place.

Lis d'abord, dans cet ordre :
1. la tâche : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_base_254_174.md` (règles, commit, compte rendu) ;
2. les règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` ;
3. l'état exact laissé par l'agent précédent : `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_254_174.md`.

Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_sud`, branche `chantier/manche_sud`. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts de mesure : sous-dossier `sud\` de ton scratchpad.

## Déjà fait, ne pas refaire
- Les fenêtres `base_val_de_saire` (rang 15, XX3VSAIR éd. 1) et `base_large_cosqueville` (rang 16, XX3LCOSQ éd. 1) : maîtres, MNT et cellules, aux mêmes octets en deux passes, quatre coutures passées.
- Le classement des ports dans `base_bessin.toml` : tout en décor, Barfleur compris, barrières en WGS84.
- Les sept tuiles de 11, mesurées.

Contrôle seulement que les fichiers sont là. Les fiches et maîtres sont non suivis ou modifiés dans la copie (`git status`).

## À faire, dans l'ordre
1. **Preuve de départ** : `preuve --monde` a été lancée à 22:18 par `C:\Users\Etienne\AppData\Local\Temp\claude\fbde629bfa256e7d\587598b7-da53-4337-8831-51227bc84e4a\scratchpad\sud\chaine.py preuve0`, journal `scratchpad\sud\preuve0.log` dans ce même dossier.
   - Si elle tourne encore, attends sa fin sans l'arrêter. Repère-la par la ligne de commande contenant `chaine.py preuve0`. Les autres processus Python du poste sont à d'autres sessions : n'y touche pas.
   - Lis ensuite son verdict. Si elle a échoué ou disparu sans verdict, relance-la toi-même, une fois, avant d'aller plus loin.
2. Recopie `scratchpad\sud\monde_neuf.toml` (même dossier) sur `config/monde.toml`. Vérifie par `git diff` que seules les lignes de ta voie changent : rangs 15 et 16, deux fenêtres en fin de liste `base`, sept tuiles de 11, la tuile 9/254/174, commentaires datés.
3. `grilles --controle` une première fois : arrêt attendu sur « fonds_25 change ». Puis lance en arrière-plan la chaîne qui s'arrête à la première erreur :
   1. `grilles --controle` ;
   2. `monde --tuile 9/254/174 --tuile 11/1016/697 --tuile 11/1017/697 --tuile 11/1016/698 --tuile 11/1017/698 --tuile 11/1016/699 --tuile 11/1017/699 --tuile 11/1018/699 --controle` ;
   3. `donnees_moteur --monde --controle` ;
   4. `paquet --monde --controle` ;
   5. `recette --monde` ;
   6. `preuve --monde` ;
   7. `monde --controle` ;
   8. `paquet --monde --controle`, à la même version.

   Attendu : deux passes aux mêmes octets, mailles sans source à zéro, recette CONFORME, preuve passée, disque = manifeste.
4. Les vues (`scratchpad\sud\vues.py tuile` et `jointure`, et la cellule XX3VSAIR ou XX3LCOSQ relue) dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_254_174\`, trois au plus.
5. Le journal `monde_base_254_174.md`, réécrit en entier au format de la tâche (20 lignes au plus, références à la fin), puis le commit selon la tâche.

Si tu manques de place, arrête-toi entre deux étapes et écris l'état exact dans le journal.

N'écris que dans ta copie, ton scratchpad et le dossier des vues. N'arrête que tes propres processus. Ne touche ni à `outils/`, ni à `docs/`, ni au suivi. Réponse finale : cinq lignes.

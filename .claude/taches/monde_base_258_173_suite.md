Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`), dans la **voie nord**. Tu reprends une tâche que l'agent précédent n'a pas pu finir, faute de place.

Lis d'abord, dans cet ordre :
1. la tâche : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_base_258_173.md` (règles, commits, compte rendu) ;
2. les règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md`, en particulier celle des outils communs ;
3. l'état exact laissé par l'agent précédent : `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_258_173.md`.

Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_nord`, branche `chantier/manche_nord`. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts : sous-dossier `nord\` du scratchpad où l'agent précédent les a laissés, `C:\Users\Etienne\AppData\Local\Temp\claude\fbde629bfa256e7d\587598b7-da53-4337-8831-51227bc84e4a\scratchpad\nord\` (`depart2.log`, `cellule2.log`, `monde_voie.toml`).

## Déjà fait, à contrôler sans le refaire
- La barrière du T3 dans `base_seine_aval.toml` (PK ≈ 323,4, 373 m), non commitée.
- La fenêtre `base_baie_somme` (rang 23, XX3BSOMM éd. 1) sur toute la tuile. Le MNT redonne les mêmes octets en deux passes ; coutures égales au bit avec `base_mers` et `base_large_dieppe`.
- Le classement : tout en décor.
- Les tuiles de 11 : 1032/692, 1033/692, 1032/693, 1033/693.

## À faire, dans l'ordre
1. **Processus en cours** : des chaînes de l'agent précédent tournent peut-être encore (`depart2.log` : preuve de départ, `donnees_moteur`, `paquet` ; `cellule2.log` : seconde passe des dérivés et de la cellule). Repère-les par leur ligne de commande (`scratchpad\nord\`). Attends leur fin sans les arrêter, puis lis leurs verdicts. Les autres processus Python du poste sont à d'autres sessions : n'y touche pas.
2. **Outil commun `outils/monde_socle/base_fonds.py`** (ajout `fonds_mer_carte`) : la règle des voies exige que toutes les fenêtres existantes restent aux mêmes octets.
   - Montre d'abord, par la lecture du code et le `git diff`, si le nouveau chemin ne s'active que par une clé que seule la fiche `base_baie_somme` porte.
   - Si c'est le cas, dis-le avec la clé et les lignes.
   - Sinon, rejoue `base_fonds` sur chaque fenêtre de base existante et compare son MNT à celui de la copie (empreinte). Une seule différence : arrête-toi et dis-le, sans commit.
3. **Le Crotoy** : deux mailles creusées de 7,6 m. Dis d'où vient cette cote, et si c'est la carte ou un défaut de l'ajout. Ne corrige que si c'est un défaut de l'ajout et que la correction reste dans la règle du point 2.
4. **Commit de la barrière seule** : vérifie d'abord que le monde reste aux mêmes octets, puis fais le commit prévu par la tâche (§ 1).
5. Remets `scratchpad\nord\monde_voie.toml` sur `config/monde.toml`. Vérifie par `git diff` que seules les lignes de ta voie changent : rang 23, fenêtre en fin de `base`, quatre tuiles de 11, la tuile 9/258/173, commentaires datés.
6. La chaîne, en arrière-plan, arrêt à la première erreur :
   1. `grilles --controle`, deux fois si la première s'arrête sur « fonds_25 change » ;
   2. `monde --tuile 9/258/173 --tuile 11/1032/692 --tuile 11/1033/692 --tuile 11/1032/693 --tuile 11/1033/693 --controle` ;
   3. `donnees_moteur --monde --controle` ;
   4. `paquet --monde --controle` ;
   5. `recette --monde` ;
   6. `preuve --monde` ;
   7. `monde --controle` ;
   8. `paquet --monde --controle`, à la même version.

   Attendu : deux passes aux mêmes octets, aucune maille sans source, recette CONFORME, preuve passée, disque = manifeste. Les grilles de 9/257/173, 11/1031/693 et 11/1031/694 changent à leur dernier rang : chiffre-le.
7. Les vues de la tâche (trois au plus) dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_258_173\`.
8. Le journal `monde_base_258_173.md`, réécrit en entier au format de la tâche (20 lignes au plus, références à la fin). Dis-y, fichier par fichier, les outils communs changés et la preuve qu'ils laissent les autres fenêtres aux mêmes octets. Puis le commit de la tuile.

Si tu manques de place, arrête-toi entre deux étapes et écris l'état exact dans le journal.

N'écris que dans ta copie, ce scratchpad et le dossier des vues. N'arrête que tes propres processus. Ne touche ni à `docs/`, ni au suivi, ni à `outils/monde_socle/maree_*.py`. Réponse finale : cinq lignes.

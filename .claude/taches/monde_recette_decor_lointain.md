Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_recette` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_recette.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`. Lis `docs/30_monde.md` § 7.5.3 (anneaux ; la ligne `toujours` vient d'être complétée) et le compte rendu `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_ponts_seine_pose.md`.

## Le constat
La recette du monde (`python -m outils.monde_recette.recette --monde`, rapport `build/recette/manche`) échoue sur deux contrôles à cause des ponts de la Seine, posés depuis ce matin par `[decor_lointain]` de `config/zones/seine_estuaire.toml` :
- « Monde livré » : `portique_pont_de_normandie` et `portique_pont_de_tancarville` sont rejetés, « placement hors contrat, ou anneau toujours pour moyen » ;
- « Rien ne se crée deux fois » : les mêmes, « identifiant d'aucun maître de la fiche du monde ni de l'habillage ».

## But
Le plus petit changement de la recette pour qu'elle connaisse `[decor_lointain]` comme une part de l'habillage d'une fiche de zone : ses identifiants, et l'anneau `toujours` admis pour lui (contrat du § 7.5.3). Elle doit continuer de rejeter un `toujours` posé sur autre chose qu'un amer, une tour de feu ou une entrée de `[decor_lointain]`. Garde la même rigueur que pour les portiques : position, cap et cote du placement égaux à la fiche. Vérifie aussi pourquoi l'identifiant porte le préfixe `portique_` : si c'est le générateur qui le nomme ainsi, dis-le sans le changer.

**Contrôles** : `recette --monde` sur le monde déjà produit (`build/monde/`, sans le régénérer) : ces deux contrôles passent. `preuve --monde` reste à 12 défauts détectés sur 12 ; ajoute un défaut à la preuve, un `toujours` sur un placement qui n'est pas du décor lointain, s'il n'y en a pas déjà un.

**Fichiers** : `outils/monde_recette/` seulement. Aucun commit, aucune autre production. Un agent `monde_s57` travaille en même temps sur `maitres/port_2000/` et `config/zones/port_2000.toml` : n'y touche pas. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. Ne rends la main qu'une fois conclu, sans rien laisser tourner en arrière-plan.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_recette_decor_lointain.md`, 12 lignes au plus. Réponse finale : quatre lignes au plus.

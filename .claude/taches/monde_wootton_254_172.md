<!-- ETDEL © 2026 — tâche monde_wootton_254_172 (voie ouest de la côte anglaise, 30/11/2026) -->
**Règles de travail (ETDEL, 24/11/2026)** : le plus petit changement complet ; rien d'ajouté qui n'est pas demandé. Quand une règle ou une décision d'ETDEL couvre le cas, applique-la telle qu'elle est écrite ; l'écart au réel se dit au compte rendu comme écart connu et accepté. Le compte rendu finit par ce qui n'a pas été fait ou vérifié.

Tu tournes sans personne pour te répondre : ne pose aucune question et note tes choix.

Tu es l'agent `monde_socle` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`) de la **voie ouest de la côte anglaise**. Règles : `monde_voies_regles.md`. Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_ouest_171`, branche `chantier/manche_angl_ouest_171` (c3c8407). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts : scratchpad, sous-dossier `angl_wootton\`.

**Aucune chaîne lourde** : ETDEL essaie peut-être le simulateur aujourd'hui. Seuls les MNT des fenêtres, leurs dérivés, les coutures et des mesures par script. Pas de `grilles`, `monde`, `donnees_moteur`, `paquet`, `recette` ni preuve. N'écris rien dans un `build\` partagé (`fusion_seine`, `balisage_base`) : lis-y seulement.

À lire : les journaux `monde_base_254_172`, `monde_raccord_254_172`, `monde_base_254_171`, `monde_complements_254_171` et `monde_chaine_254_171`, puis l'en-tête de `outils/monde_socle/base_fonds.py` (`[[fonds.chenaux]]`).

## Règle d'ETDEL, telle quelle
Un chenal balisé reçoit la profondeur publiée le long de son axe et à ses postes. « Si c'est plus profond dans notre simu, ça me va. » Aucune profondeur inventée.

## 1. Départ
`git merge a20a518` (tête de chantier/3D, qui porte Wight, le Solent, Brighton et Douvres). Résous les conflits en gardant chantier/3D. `essai_chenaux` passe.

## 2. Wootton Creek (Fishbourne)
- **Le défaut** : la bouée `BWIG-BOYLAT-0020` (OSM node/9156195000 ; Lambert x = 508212.4, y = 609617.2) a son fond à 1,75 m NM, soit à la PM95 du lieu. Le MNT ne creuse pas le chenal d'approche des car-ferries jusqu'à elle. Le chenal de Fishbourne existant (3,0 m, eOceanic, axe à 6 points) ne va pas jusque-là.
- **La source** : cherche la profondeur publiée du chenal d'approche de Wootton Creek, balisé jusqu'au terminal de Fishbourne : Pub 191, Wightlink, Wootton Creek / IoW Council, eOceanic. Cite la source et son zéro tels qu'ils sont dits.
- **Le chenal** : prolonge ou complète le `[[fonds.chenaux]]` de Fishbourne jusqu'au large, le long des bouées latérales OSM. Axe et largeur sont `# ESTIME`, avec leur méthode.
  - Le chenal franchit le bord Wight/Solent (y ≈ 609 720) : il va dans `base_wight` et dans `base_solent`, aux mêmes valeurs et à la même source, chaque fiche portant la part de son axe qui est dans sa fenêtre.
  - Sans cote publiée, n'écris rien et remonte-le avec ce que tu as lu.

## 3. MNT, dérivés, coutures
- MNT de `base_wight` et de `base_solent`, chacun en deux passes aux mêmes octets. Dis combien de mailles changent, où, et de combien.
- `derives` des deux zones : groupe 1 ok, et « carte jamais plus profonde que le MNT » ok.
- Coutures par `base_couture` : `base_wight base_solent`, `base_wight base_poole` si `base_poole` est dans la tête, `base_brighton base_solent`. La mer doit être égale au bit. Un écart de comblé de mer d'au plus 0,10 m entre en classe I (§ 7.10.5). Tout autre écart hors classe arrête : tu le remontes sans retouche.
- Fishbourne et la Medina restent reliés à la mer à la BM, la Medina à la PM95 jusqu'à Newport.

## 4. Revue des bouées de Wight et du Solent (mesure par script)
- Lis les positions dans `D:\CLAUDE_CODE\_SIMU\chantiers\balisage_base\build\monde\balisage.json` (bouées `BWIG-` et toutes celles qui tombent dans la fenêtre de `base_solent`). Lis la règle dans `chantiers\balisage_base\outils\monde_recette\recette.py`, fonction `bouees()` (branche chantier/balisage_base, 55e4953), sans rien y écrire.
- Sur tes nouveaux MNT, donne pour chaque bouée :
  - son fond, le ZH et la PM95 du lieu (`maree.evaluation.surface`, comme `bouees()`) ;
  - son verdict selon cette règle : en eau ; tolérée sur estran sous la PM95 ; en échec au-dessus.
- Regarde en particulier Yarmouth, Cowes et la Medina, Bembridge, et les 25 tolérées sur estran du rapport (`chantiers\balisage_base\build\recette\manche\rapport.md`, ligne « Bouées en eau »).
- Pour chaque échec sur un chenal balisé : la profondeur publiée et un `[[fonds.chenaux]]` comme au § 2. Sinon, la bouée reste en échec, remontée. Une bouée d'un chenal de décor sans source publiée reste un écart connu, listé.

## Commit
« Monde, travail en cours vers 0.29.0 — tuiles 9/254/172 et 9/254/171 : chenal de Wootton Creek au fond publié, revue des bouées ». Identité theptitprince par la commande (`GIT_AUTHOR_*` et `GIT_COMMITTER_*`), aucune mention de l'outil, aucune ligne Co-Authored-By, jamais de `mnt_maitre.tif` ni de donnée tierce. Ne touche ni à `base.toml`, ni à `base_hastings.toml`, ni à `docs/`, ni aux outils communs. N'arrête que tes propres processus. Pas de push.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_wootton_254_172.md`, 18 lignes au plus :
1. départ ;
2. source de Wootton et chenal ;
3. MNT (mailles changées) ;
4. dérivés et coutures ;
5. liaisons de Fishbourne et de la Medina ;
6. bouées : compte par verdict et par lieu, chenaux ajoutés, écarts restants ;
7. commit et empreintes des deux MNT ;
8. ce qu'il faudra à la chaîne (tuiles touchées) ;
9. ce qui n'a pas été fait ou vérifié.

Références à la fin. Réponse finale : cinq lignes.

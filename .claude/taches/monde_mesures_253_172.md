<!-- ETDEL © 2026 — tâche monde_mesures_253_172 (voie ouest de la côte anglaise, 27/11/2026) -->
**Règles de travail (ETDEL, 24/11/2026)** : le plus petit changement complet ; rien d'ajouté qui n'est pas demandé. Le compte rendu finit par ce qui n'a pas été fait ou vérifié.

Tu tournes sans personne pour te répondre : ne pose aucune question et note tes choix.

Tu es un agent `monde_socle` de la voie ouest de la côte anglaise. Ta tâche est **une mesure, sans correction** :
- aucun outil commun modifié ;
- aucun commit ;
- aucune chaîne du monde ;
- rien d'écrit dans la copie hors de fichiers temporaires que tu effaces ensuite.

Copie : `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_ouest_253` (branche `chantier/manche_angl_ouest_253`, 91dfe2e). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts et sorties : scratchpad, sous-dossier `angl_poole\`. Pour lancer un outil d'une autre version, fais une copie de travail jetable dans ton scratchpad (`git archive` ne suffit pas : `outils/chemins.py` cherche `Monde\sources` dans les parents). Ou bien mets un module dans le scratchpad et appelle-le avec le `PYTHONPATH` de la copie, sans rien changer dans la copie.

À lire : le journal `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_253_172.md` (§ 4 et 11), le journal `monde_raccord_254_172.md` (§ 3, risque des bords), puis `outils/monde_s57/derives.py` (`sans_doublons`) et `outils/monde_socle/base_fonds.py` (secours EMODnet et son seuil).

## 1. Les deux trous des dérivés de `base_poole`
Les trous font 0,0087 m² à 50,66308° N 1,56031° O et 0,0058 m² à 50,71212° N 1,57084° O : la tranche 2–5 m finit à 3–4 mm du sommet de côte qu'emploie la tranche 0–2 m.
- Refais `derives --zone base_poole` avec le `derives.py` de **0ce33c9**, c'est-à-dire sans la correction de `sans_doublons` du commit a73a362. Les trous disparaissent-ils ?
- **S'ils disparaissent**, la correction en est la cause. Montre comment : deux anneaux qui partagent un sommet décident-ils différemment ?
- **S'ils restent**, c'est un défaut indépendant. Situe-le dans `derives.py` : le seuil de 2 mm et le dédoublonnage à 5 mm laissent passer un écart de 3 à 4 mm.
- Dans les deux cas, donne le remède le plus petit, sans l'appliquer, et dis quels dérivés existants il changerait.
- Dis si un gpkg de dérivés invalide de `base_poole` est resté dans `build\` et où. Ne l'efface pas.

## 2. Les 37 mailles de la couture MNT `base_wight` / `base_poole`
- Classe-les par cause : (a) l'extrait EMODnet de Wight s'arrête à 1,4104° O ; (b) le seuil qui écarte les pixels hauts dépend de la fenêtre (3,41 m pour Poole, 5,50 m pour Wight).
- Classe-les aussi par propriétaire : dans la fenêtre de Wight, dans celle de Poole, ou dans la marge seulement.
- Essai sans toucher au code : fusionne dans le scratchpad les deux extraits du disque (`emodnet_wight.tif` et `emodnet_poole.tif`). Vérifie d'abord que les pixels communs sont égaux au bit. Recalcule ensuite le fond des deux fenêtres sur la bande du bord avec ce secours unique. Ce qui diffère encore relève du seuil seul.
- Mesure, sans rien changer : si le seuil devenait indépendant de la fenêtre (la même valeur partout, par exemple le maximum de PM95 − ZH de toute la côte anglaise), quelles fenêtres déjà faites changeraient de MNT, et de combien de mailles ? Regarde au moins `base_wight`, `base_beachy_head`, `base_hastings`, `base_large_*` et les fenêtres françaises qui emploient EMODnet.
- Fais la même mesure au bord Nord de Wight. `emodnet_wight` s'arrête à 50,75° N : quelles mailles de la frange du Solent seraient exposées pour 9/254/171 ?

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_mesures_253_172.md`, 20 lignes au plus :
1. trous des dérivés : cause, remède proposé, dérivés touchés, gpkg invalide ;
2. couture : répartition des 37 mailles, essai du secours fusionné, résidu dû au seuil, fenêtres qu'un seuil unique changerait ;
3. bord Nord de Wight ;
4. ce qui n'a pas été fait ou vérifié.

Références à la fin. Réponse finale : cinq lignes.

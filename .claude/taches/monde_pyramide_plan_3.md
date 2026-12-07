Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Suite des tâches `monde_pyramide_plan.md` et `monde_pyramide_plan_2.md` (agent `monde_recette`, mêmes données, même périmètre d'écriture : les PNG de `D:\CLAUDE_CODE\_SIMU\captures\monde_pyramide\`, ton dossier `scratchpad\plan_tuiles\`, ton compte rendu ; aucun dépôt touché, aucun téléchargement, aucun commit, aucune fenêtre).

## Où on en est
ETDEL a validé le découpage étendu (128 tuiles de 15, 46 de 13, 11 de 11, 3 de 9 ; ta liste, copiée dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_zone_embouchure.json`). Sur la carte du SHOM, il a ensuite vu des quais le long de la Seine (Radicatel, Port-Jérôme) et demandé de vérifier s'il faut y être plus détaillé. Un inventaire est rendu : `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_seine_quais_inventaire.md` (20 sites, d'aval en amont), avec `journal\monde_seine_quais.json` (sites : position, longueur, nature, classement) et `journal\monde_seine_quais_tuiles_15.json` (tuiles de niveau 15 demandées par chacun des 11 sites classés « niveau 15 » : 29 tuiles distinctes, toutes nouvelles, contrôlées par l'orchestrateur). ETDEL doit maintenant juger, sur un plan, quels sites passent au niveau 15.

## À faire
1. **Un quatrième plan**, `plan_tuiles_seine_quais.png` : la Seine de Honfleur à l'amont du pont de Brotonne (deux cadres si un seul n'est pas lisible : aval jusqu'à Tancarville, amont de Tancarville à Brotonne ; et un agrandi de Tancarville – Radicatel – Port-Jérôme). Dessus :
   - les tuiles de 13 de la zone validée, nommées ; les tuiles de 15 déjà validées (Honfleur) ;
   - les 29 tuiles de 15 **proposées** pour les quais, en hachures, avec leurs `x` et `y` sur l'agrandi ;
   - chaque site de l'inventaire à sa position, numéroté S01 à S20, avec trois signes distincts (forme et légende, pas la couleur seule) : « niveau 15 proposé » (11 sites), « niveau 13 suffit » (5 sites), « à trancher par ETDEL » (S08, S18, S19, S20) ;
   - les ouvrages eux-mêmes (appontements et quais OSM, ducs-d'Albe du SHOM) visibles sur l'agrandi ; les bornes kilométriques (PK) le long du fleuve si l'inventaire les donne ; la zone d'évitage de Port-Jérôme ;
   - un tableau des sites (numéro, nom, PK, classement, nombre de tuiles) dans l'image ou sous elle.
   Le fond à l'est de 0°30' E : OSM (rives, plans d'eau, axe du fleuve), comme tu l'as fait pour l'estuaire ; dis ce qui manque.
2. **Les anneaux** : si un îlot de tuiles de 15 proposées touche le bord d'une tuile de 13 dont la voisine n'est pas dans la zone, dis quelles tuiles de 13 il faudrait ajouter (règle de `zone_fine`), et contrôle la règle 2 sur « zone validée + 29 tuiles ». Écris cette variante dans `scratchpad\plan_tuiles\zone_embouchure_quais.json` (même forme que `zone_embouchure.json`, avec `"ajoutees"`), **sans toucher** à `zone_embouchure.json`.
3. **Le plan d'ensemble** (`plan_tuiles_embouchure.png`) retracé avec les 29 tuiles proposées en hachures et la mention « proposées, non validées ». Les deux autres plans ne changent pas.
4. Regarde chaque PNG rendu avant de finir : rien ne se chevauche, rien ne sort du cadre, les numéros des sites se lisent.

## Compte rendu
À la suite de `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_plan.md`, une section « Quais de Seine (17/11/2026) », 25 lignes au plus : ce que montre le nouveau plan, les nombres (zone validée, puis avec les 29 tuiles), les tuiles de 13 à ajouter s'il y en a, ce qui manque ou reste douteux. Ta réponse finale : six lignes au plus.

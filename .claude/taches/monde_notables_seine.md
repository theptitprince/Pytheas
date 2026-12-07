Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, règles 9 et 10). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D` en lecture seule, et `chantiers\seine` en lecture seule pour le maître `seine_estuaire`. Lis la tâche sœur `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_batiments_notables.md`, en cours sur Le Havre et Sainte-Adresse : même méthode, mêmes sources. Lis aussi, dans `docs/30_monde.md`, le « Découpage de l'embouchure » de l'« À faire » 0.29.0 et le point « Port d'une ville » du § 7.5.2. Le relevé des quais est dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_seine_quais_inventaire.md`.

## Demande d'ETDEL (19/11/2026)
Les bords de Seine prévus en détail fin reçoivent, comme Le Havre, l'urbanisme visible du navire, les amers remarquables et les bâtiments notables.

## But
1. Dans la zone fine de l'estuaire (tuiles de `config/monde.toml`, zone `embouchure_seine`, hors du Havre et de Port 2000), dresse la liste des bâtiments et ouvrages notables vus de l'eau navigable de la Seine, d'après des listes ouvertes :
   - Mérimée et POP, label Architecture contemporaine remarquable, inventaire de Normandie ;
   - Wikidata ;
   - balises OSM `heritage`, `historic`, `man_made`, `building` et `wikidata` ;
   - amers du SHOM déjà au maître ou à la carte.

   Couvre Honfleur (port et vieux bassin vus de la Seine), la rive Sud de Honfleur à Tancarville, la rive Nord, le pont de Normandie et Tancarville. Chaque source est inscrite à `sources/registre.csv` de `chantiers\3D`, avec sa licence. Aucun export de plus de 50 Mo.
2. Pour chacun, donne :
   - sa position WGS84, son id dans la BD TOPO et, s'il y est, son id dans un maître ;
   - s'il est vu de l'eau navigable, et à quelle distance, par une méthode simple et dite, puisque `visibilite.py` ne tourne pas encore sur l'estuaire ;
   - s'il a déjà un modèle (banque, bibliothèque d'ETDEL, décor lointain) ;
   - ce qui le rend reconnaissable depuis la Seine, en une ligne.
3. Classe ceux qui n'ont pas de modèle par ordre de priorité pour un marin, avec un coût estimé (`# ESTIME`). Pour Honfleur, propose aussi l'emprise de l'urbanisme visible, selon la règle « Port d'une ville » : communes, continuité du bâti, nombre de bâtiments. Ne l'écris pas dans une fiche.

Ne modélise rien et ne touche ni aux maîtres ni aux fiches. Le tableau va dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_notables_seine.csv` ; les extraits des sources, dans ton scratchpad. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`, avec `-I` pour tout ce qui lit des données téléchargées. Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_notables_seine.md`, 15 lignes au plus, avec ses références (règle 12). Réponse finale : cinq lignes au plus.

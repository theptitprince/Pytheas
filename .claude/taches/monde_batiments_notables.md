Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, règles 9 et 10). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, en lecture seule (sauf `sources/registre.csv`). Lis le compte rendu `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_passe_google_earth_sainte_adresse.md`.

## Demande d'ETDEL (19/11/2026)
« Pour les bâtiments notables, on doit pouvoir trouver des listes sur internet. » Exemple : à Sainte-Adresse, l'ancien siège du gouvernement belge, l'immeuble Dufayel, siège du gouvernement belge en exil de 1914 à 1918.

## But
1. Dresser, d'après des listes ouvertes, la liste des bâtiments notables du Havre et de Sainte-Adresse : monuments historiques (base Mérimée, plateforme POP, open data du ministère de la Culture), label Architecture contemporaine remarquable, inventaire du patrimoine de Normandie, Wikidata (CC0), et balises OSM `heritage`, `historic`, `building` et `wikidata`. Données lues par leurs API publiques ou leurs exports ouverts, sans compte. Chaque source utilisée est inscrite à `sources/registre.csv`, avec sa licence. Un export de plus de 50 Mo ne se télécharge pas : liste-le à part.
2. Rattacher chaque bâtiment notable à son bâtiment du maître (id, par position et emprise), et dire :
   - s'il est vu de l'eau navigable, et à quelle distance (`outils/monde_3d/visibilite.py`, ou sa sortie de la dernière production) ;
   - s'il a déjà un modèle (banque, catalogue, `x3d_modele` des maîtres) ;
   - ce qui le rend reconnaissable depuis l'eau, en une ligne.
3. Classer ceux qui sont vus de l'eau à moins de 1 km et n'ont pas de modèle propre, par ordre de priorité pour un marin : silhouette, taille, premier plan. Donner un coût estimé (`# ESTIME`, d'après les modèles déjà faits).

Ne modélise rien et ne touche ni aux maîtres ni aux fiches. Le tableau va dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_batiments_notables.csv` ; les extraits des sources, dans ton scratchpad, jamais dans le dépôt. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`, avec `-I` pour tout ce qui lit des données téléchargées. Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_batiments_notables.md`, 15 lignes au plus, avec ses références (règle 12). Réponse finale : cinq lignes au plus.

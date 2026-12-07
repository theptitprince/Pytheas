Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_recette` du simulateur d'ETDEL (préparation des contrôles visuels d'ETDEL) : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_recette.md`, puis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, dans `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` le § 7.5 en entier, et les points 1 et « Questions pour ETDEL » de l'étude `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_pas.md`. Tu travailles pour l'orchestrateur du monde.

## But : le plan des tuiles de l'embouchure de la Seine, pour ETDEL
ETDEL, officier de la marine marchande, a demandé « un plan avec les tuiles que je vois ». Il doit y reconnaître les lieux d'un coup d'œil et juger le découpage, surtout où le bord entre les niveaux 15 et 13 traverse des bassins (point 5 de l'étude) et où le bord de la zone coupe le canal de Tancarville (point 6). Trois images PNG dans `D:\CLAUDE_CODE\_SIMU\captures\monde_pyramide\` (deux brouillons ratés y sont : remplace-les) :
1. `plan_tuiles_embouchure.png` : toute la zone, niveaux 9, 11, 13 et 15 ; chaque tuile de 11 et de 13 porte son nom (`11/x/y`, `13/x/y`) ; les trois tuiles de niveau 9 sont dites.
2. `plan_tuiles_ports.png` : Le Havre et Port 2000 ; chaque tuile de 15 porte ses `x` et `y` ; les tuiles de 13 autour ; les bassins nommés ; les bassins que traverse le bord 15/13 mis en évidence, avec la longueur traversée que donne l'étude.
3. `plan_tuiles_honfleur_estuaire.png` : Honfleur (niveau 15) et l'estuaire (niveau 13), digues et canal de Tancarville visibles, les trois points où le bord de la zone coupe le canal marqués.

## Données, en lecture seule
- **Tuiles** : listes de l'étude, `C:\Users\Etienne\AppData\Local\Temp\claude\5c1cbbfa39c7d54f\80d9780f-0290-4dc7-af6b-9d7d2d21d1f9\scratchpad\pyramide_pas\tuiles.json`, clé `listes` / `A_estuaire13` (niveaux 15, 13, 11), **plus les cinq tuiles de niveau 15 qu'elle oublie** (contrôle de l'orchestrateur) : `15/16388/11183` à `15/16392/11183`. Soit 89 tuiles de 15 (80 pour les deux ports, 9 pour Honfleur), 36 de 13, 11 de 11, et les tuiles de 9 porteuses `9/255/174`, `9/256/174`, `9/256/175`. Les mêmes résultats du carroyage se retrouvent par `outils/monde_3d/pyramide.py` de `chantiers\3D` (fonctions `bornes`, `contour`), que tu peux importer sans le modifier. Dis dans ton compte rendu si tes nombres diffèrent.
- **Constats de l'étude** (bassins traversés, canal, positions en mètres Lambert Manche) : même `tuiles.json`, clé `regle1`, et le texte de l'étude.
- **Fond** : terres et ouvrages des maîtres de `D:\CLAUDE_CODE\_SIMU\chantiers\3D\maitres\` (`base`, `le_havre`, `port_2000`, `seine_estuaire` : couches `LNDARE_A`, `SLCONS_A`, `SLCONS_L`, `COALNE_L`), lus par `pyogrio.raw.read` et `shapely.from_wkb` (`geopandas` n'est pas installé) ; contours des maîtres dans les fiches `chantiers\3D\config\zones\<zone>.toml` (`[emprise].contour`). Hors des maîtres (bassins intérieurs, canal de Tancarville, Seine amont, Honfleur) et pour les **noms** (bassins, quais, villes) : OSM, l'extrait déjà téléchargé dans `D:\CLAUDE_CODE\_SIMU\Monde\sources\` (cherche-le par le registre `sources/registre.csv`) ou l'extrait déjà préparé par l'étude (`...\scratchpad\pyramide_pas\osm.pkl`, `osm.py` dit ce qu'il contient). La base s'arrête à 0°30' E : à l'est, le fond vient d'OSM, ou reste vide en le disant.
- Brouillon de l'orchestrateur, à reprendre ou à jeter : `...\scratchpad\controle\plan_tuiles.py` (mise en page ratée, palette déjà choisie).
- Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` (matplotlib, pyogrio, shapely, pyproj présents).

## Exigences
- Rien d'inventé : chaque nom et chaque position vient d'une source citée (maître, OSM, étude). Un nom que tu ne trouves pas n'est pas écrit.
- Lisible à l'écran sans zoom excessif : environ 3 000 pixels de large au plus, textes qui ne se chevauchent pas, aucune étiquette hors du cadre, légende qui ne cache rien d'utile.
- Couleurs (déjà validées pour le daltonisme) : niveau 15 `#2a78d6`, niveau 13 `#eb6834`, niveau 11 `#1baf7a`, niveau 9 en tirets gris ; textes en encre sombre (`#0b0b0b`, `#52514e`), jamais dans la couleur d'un niveau ; mer `#e9f0f5`, terre `#f1ede2`.
- Graticule en WGS84, degrés et minutes décimales (tous les 5' sur l'ensemble, 1' sur les ports) ; échelle graphique en mètres ou en milles ; le Nord vrai est en haut à la convergence près (dis-la) ; titre, date, « plan de travail », sources du fond.
- **Regarde chaque image rendue** (ouvre le PNG) et corrige ce qui se chevauche ou déborde avant de rendre.

## Périmètre d'écriture
Les trois PNG dans `captures\monde_pyramide\` ; ton script et tes essais dans `C:\Users\Etienne\AppData\Local\Temp\claude\5c1cbbfa39c7d54f\80d9780f-0290-4dc7-af6b-9d7d2d21d1f9\scratchpad\plan_tuiles\` ; ton compte rendu. Rien d'autre : aucun dépôt touché, aucun téléchargement, aucun accès au réseau, aucun commit, aucune fenêtre ouverte à l'écran.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_plan.md`, 40 lignes au plus : les trois images et ce que chacune montre, les sources du fond et des noms, les nombres de tuiles, ce qui manque ou reste douteux, puis les références (documents utilisés, documents utiles). Ta réponse finale : six lignes au plus.

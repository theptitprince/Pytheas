Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`, puis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, dans `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` les § 7.4.1, 7.4.2 (publications de contrôle : consultation) et 7.5.2 (zone fine, « on décide par bassin »), le journal `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_seine.md` en entier (tronçons, PK, sources déjà réunies) et le point 3 de l'étude `journal\monde_pyramide_pas.md` (aucune maille de niveau 13 au pied d'un ouvrage d'accostage). Tu travailles pour l'orchestrateur du monde.

## But : inventaire des quais et postes de commerce le long de la Seine, pour décider où mettre du niveau 15
Le découpage en tuiles de l'embouchure tient aujourd'hui la Seine au niveau 13 (mailles de 10 m), Honfleur seul au niveau 15 (mailles de 5 m). ETDEL, sur la carte du SHOM, voit des quais à Tancarville – Radicatel (« Quai de Radicatel », feux, profondeur entretenue 6,3 m) et à Port-Jérôme (appontements, « Zone d'évitage », km 330) et demande de vérifier s'il faut y être plus détaillé. La règle : un ouvrage d'accostage de commerce accessible à un navire de 50 m se tient au niveau 15, avec le plan d'eau où l'on manœuvre devant lui.

**Lecture seule** : aucun dépôt touché, aucun téléchargement, aucun accès au réseau, aucun commit, aucune fenêtre. Tu n'écris que dans `C:\Users\Etienne\AppData\Local\Temp\claude\5c1cbbfa39c7d54f\80d9780f-0290-4dc7-af6b-9d7d2d21d1f9\scratchpad\seine_quais\` et ton compte rendu.

## Sources, déjà sur le disque
- OSM : extrait de `D:\CLAUDE_CODE\_SIMU\Monde\sources\` (registre `sources/registre.csv` ; l'étude en a déjà tiré `...\scratchpad\pyramide_pas\osm.pkl`, voir `osm.py`) : `man_made=pier|quay`, `waterway=dock`, `landuse=port|harbour|industrial`, `seamark:type=berth|harbour|mooring|…`, lignes de bac.
- SHOM, données ouvertes déjà téléchargées dans `Monde\sources\telechargements\` (Balisage maritime, Informations portuaires si présent, Épaves et obstructions).
- Cartes marines du SHOM d'ETDEL (`Monde\sources\etdel\cartes_shom`, MBTiles) : consultation seulement, pour confirmer la présence et le nom d'un quai, d'une zone d'évitage, d'une profondeur entretenue ; ce qui en est lu est marqué « lu sur la carte » et reste dans ce compte rendu.
- Ce que le journal `monde_seine.md` cite déjà (HAROPA, PK).
- Carroyage : `D:\CLAUDE_CODE\_SIMU\chantiers\3D\outils\monde_3d\pyramide.py` (à importer, à ne pas modifier ; Python `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, lancé depuis `chantiers\3D`).

## À rendre
1. **L'inventaire**, d'aval en amont, de la tête des digues (x = 603 300 Lambert Manche) à l'amont du pont de Brotonne (emprise décidée par ETDEL, journal `monde_seine.md`) : chaque quai, appontement, poste sur ducs-d'Albe, cale de bac, entrée d'écluse (Tancarville) et zone d'évitage. Pour chacun : nom, rive, PK s'il est connu, position (WGS84 en degrés et minutes décimales, et mètres Lambert Manche), longueur, nature (commerce accessible à un navire de 50 m ; bac ; plaisance ; service ; inconnu), profondeur entretenue si une source la donne, et **la source de chaque valeur** (identifiant OSM, jeu du SHOM, « lu sur la carte » avec le nom de la carte). Rien d'inventé : ce qu'aucune source sur le disque ne donne est dit « non trouvé ».
2. **Le classement** : pour chaque site, « niveau 15 » (accostage de commerce), « niveau 13 suffit » (bac, plaisance, rien) ou « à trancher par ETDEL », avec le motif en une ligne.
3. **Les tuiles de niveau 15** que demande chaque site classé « niveau 15 » : celles qui touchent l'ouvrage et le plan d'eau devant lui (toute la largeur du fleuve au droit du quai, la zone d'évitage quand elle existe, 300 m en amont et en aval), par `tuiles_du_contour` ; nombre par site et total, et combien sont nouvelles face aux 89 tuiles de niveau 15 déjà prévues (deux ports et Honfleur ; liste dans `...\scratchpad\pyramide_pas\tuiles.json`, clé `listes`/`A_estuaire13`, plus `15/16388/11183` à `15/16392/11183`).
4. **Fichiers** : `seine_quais\quais.json` (l'inventaire) et `seine_quais\tuiles_15.json` (`{"<site>": [[x, y], …]}`).

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_seine_quais_inventaire.md`, 80 lignes au plus : le tableau des sites (aval vers amont), le classement, les tuiles par site et le total, ce qui est douteux ou non trouvé, les questions pour ETDEL (chacune avec ton défaut), puis les références (documents utilisés, documents utiles). Ta réponse finale : dix lignes au plus.

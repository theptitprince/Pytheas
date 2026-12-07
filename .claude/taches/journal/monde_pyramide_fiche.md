<!-- ETDEL © 2026 — compte rendu de la tâche monde_pyramide_fiche (agent monde_3d) -->
# Fiche du monde `config/monde.toml` et sa lecture dans `pyramide.py` (17/11/2026)

Écrits dans `chantiers\3D` (non committés) : `config/monde.toml` (nouveau, 112 lignes) et `outils/monde_3d/pyramide.py` (+94 −3 : `lire_monde`, `niveaux_zone`, `--monde`, `_controle_monde` appelé par `--controle`, `VALIDEE` ; rien d'existant renommé). Fiche écrite par un script du scratchpad `pyramide_fiche\gen.py` (qui relit les JSON du journal et `osm.pkl`), non versionné. Aucun téléchargement, aucun outil de la chaîne.

## Nombres (avant = liste validée du 17/11/2026 ; après = fiche)
| Niveau | 15 | 13 | 11 | 9 |
| --- | --- | --- | --- | --- |
| avant | 128 | 46 | 11 | 3 |
| après | **164** | **50** | **11** | **3** |

- Quais de Seine : +29 au 15 (aucune déjà dans la liste). S08 : +3 au 15 (ses 4 tuiles du JSON, relues par `tuiles_du_contour` sur le polygone de `res.pkl` : identiques ; `16432/11187` est déjà à S10). Honfleur `15/16406/11193` : +1. Sas : +3 au 15. Total +36.
- Chenal ouest variante A : +4 au 13 (`4093/2794`, `4093/2795`, `4094/2795`, `4095/2795`). Anneaux : 0 de plus (le fleuve est déjà tenu au 13 jusqu'à Port-Jérôme, le chenal n'appelle rien au 11). Comblement : 0 (la règle donne la liste validée comme point fixe ; seule `13/4107/2797` reste, déjà validée).
- Règle 2 (`controle_ecart`) : vide ; aucune tuile de la liste validée n'a disparu.

## Sas de Tancarville
- Les deux sas OSM (`Écluse de Tancarville` 629 762-629 997 / 470 915-470 952 ; `Nouvelle Écluse` 629 394-629 598 / 470 729-470 759) sont entièrement dans `15/16425/11187`, déjà listée : ce n'est pas eux que le bord coupait, mais le canal (OSM « Canal du Havre à Tancarville ») : bras sud (vers la nouvelle écluse, 140 m au bord ouest x ≈ 629 254) et bras principal (vers l'écluse, 428 m le long du bord nord de la tuile, y ≈ 470 990). Le bras principal court de 628 450 à 629 757 sur y 470 912-471 039, à cheval sur le bord nord.
- Ajout : `16424/11186`, `16425/11186`, `16424/11187` (sas et canal local, x 628 500 à 630 200). Le bord 15/13 ne touche plus aucun sas (0 m) ni le bras sud (entièrement dans `16424/11187` et `16425/11187`).
- Il recoupe désormais le canal en un seul endroit à Tancarville : le bord ouest de `15/16424/11187`, x ≈ 628 452, **98 m**, en travers du canal sur toute sa largeur (y 470 912 à 471 009). Pas un étranglement : le canal garde sa largeur (97 à 98 m) de part et d'autre ; seul le pas de grille passe de 5 m (est) à 10 m (ouest), sans ouvrage à ce bord (le seul ouvrage OSM voisin, un ponton de 44 m, est à x 628 908, dedans). L'autre recoupe du canal, 92 m à x ≈ 610 892 (Le Havre), est celle de la liste validée, inchangée.

## Sortie réelle
```
$ python -m outils.monde_3d.pyramide --controle      (rc 0 ; les 9 assertions d'avant inchangées, puis)
controle monde.toml : liste validee (128 / 46 / 11 / 3, condenses ok) contenue ; chaque tuile une fois ; porteurs presents ; regle 2 tenue ; embouchure_seine (164, 50, 11, 3)
$ python -m outils.monde_3d.pyramide --monde
zone embouchure_seine : ... tuiles par niveau {15: 164, 13: 50, 11: 11, 9: 3}
niveau 15 : y11183: 16388-16392, 16401 / y11184: 16388-16396, 16399-16401 / y11185: 16388-16401, 16427-16430 / y11186: 16388-16403, 16424-16432 /
  y11187: 16388-16408, 16424-16427, 16431-16433 / y11188: 16392-16401, 16405-16413, 16425, 16432-16434 / y11189: 16392-16401, 16411-16413, 16433-16434 /
  y11190: 16392-16400, 16434 / y11191: 16392-16400 / y11192: 16409-16410, 16412-16413 / y11193: 16404-16406, 16409-16410, 16412-16413 / y11194: 16404-16407 / y11195: 16405-16407
niveau 13 : y2794: 4093 / y2795: 4093-4101 / y2796: 4096-4108 / y2797: 4096-4109 / y2798: 4097-4104, 4108-4110 / y2799: 4101-4102
niveau 11 : y698: 1023-1027 / y699: 1023-1027 / y700: 1025 ;  niveau 9 : y174: 255-256 / y175: 256
```
Deux lancements de suite de chaque commande : sorties identiques octet pour octet (`cmp`). La sortie complète d'`--monde` est dans le scratchpad `pyramide_fiche\m1.txt`.

## Douteux
- `lire_monde` renvoie la fiche en `dict` avec les listes en tuples de tuples ; la clé `monde = "manche"` (nom du monde) est ajoutée au contrat (point 1 : « un seul monde, `manche` »).
- Comblement : « une tuile de 11 entourée de 13 sur trois côtés » est entendu comme : les 4 cellules de 13 qui longent chacun de ses côtés sont toutes listées ; non exercé par ces ajouts (0 cas), l'ancien script du chenal ouest comptait par 2 × 2 enfants, ce qui est faux entre 11 et 13 (4 × 4).
- Groupes de la liste validée en commentaire : « secteur de Honfleur, liste A_estuaire13 » (9 tuiles du 15) et « estuaire tenu au 13 » (12 du 13) sont des étiquettes d'après l'étude des pas, non d'une source primaire. Les commentaires de groupe ne sont pas contrôlés par `--controle`.
- `base = ["base"]` : seule fenêtre de la base qui touche l'embouchure ; son bord est (x = 634 000) laisse S08 et Port-Jérôme sans source de base (question S2 du contrat, défaut b).
- Les fichiers de `chantiers\3D` ont été vus modifiés sur disque par un autre processus pendant la tâche (avertissement de l'outil d'édition) ; le diff de `pyramide.py` ne contient que mes changements.

## Références
### Documents utilisés
- `.claude/agents/monde_3d.md`, `CLAUDE.md`, `docs/30_monde.md` § 7.5.
- `.claude/taches/monde_pyramide_fiche.md`, journal `monde_pyramide_contrat.md` (points 1, 6, 7), `monde_pyramide_zone_embouchure.json`, `monde_seine_quais_tuiles_15.json`, `monde_seine_quais.json`, `monde_seine_quais_inventaire.md`, `monde_chenal_ouest_tuiles.json`.
- Scratchpad : `pyramide_pas\osm.pkl` et `osm.py`, `seine_quais\res.pkl`, `construire.py`, `chenal_ouest\calcul.py`.
- Monde (`chantiers\3D`) : `outils/monde_3d/pyramide.py`, `outils/chemins.py`, `config/zones/*.toml`.
### Documents utiles
- `monde_pyramide_plan.md`, `monde_pyramide_pas.md`, `monde_chenal_ouest.md`.
- OSM Wiki, « Slippy map tilenames ».

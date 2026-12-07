Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md`, puis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, dans `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` le § 7.5 en entier, et le contrat `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_contrat.md` (points 1, 6 première ligne et 7 tâche 2 ; retenu par l'orchestrateur, défauts acceptés par ETDEL le 17/11/2026). Tu travailles pour l'orchestrateur du monde dans `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (dépôt Monde, branche `chantier/3D`, 42f9b6f, copie propre).

## But : la fiche du monde, `config/monde.toml`, et sa lecture dans `pyramide.py` (tâche 2 du contrat)
**Tu n'écris que deux fichiers** dans `chantiers\3D` : `config/monde.toml` (nouveau, en-tête ETDEL) et `outils/monde_3d/pyramide.py` (lecture de la fiche, ligne de commande, autocontrôle ; rien de ce qui existe ne change de nom ni de signature), plus ton compte rendu. Aucun autre fichier, aucun commit, aucun téléchargement, aucun accès au réseau, aucun outil de la chaîne lancé. Tes essais vont dans `C:\Users\Etienne\AppData\Local\Temp\claude\5c1cbbfa39c7d54f\80d9780f-0290-4dc7-af6b-9d7d2d21d1f9\scratchpad\pyramide_fiche\`.

## 1. La liste des tuiles de la zone `embouchure_seine`, arrêtée par ETDEL le 17/11/2026
Pars de la liste validée `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_zone_embouchure.json` (128 tuiles de 15, 46 de 13, 11 de 11, 3 de 9) et ajoute, dans cet ordre :
- **Quais de Seine** : les 29 tuiles de niveau 15 de `journal\monde_seine_quais_tuiles_15.json` (sites S02, S03, S05, S06, S07, S10 à S15 de l'inventaire `journal\monde_seine_quais_inventaire.md`).
- **S08** (appontement en amont de Quillebeuf, `journal\monde_seine_quais.json`) : ses tuiles de 15 par la même règle que les autres sites (ouvrage plus 25 m, toute la largeur du fleuve, 300 m en amont et en aval ; les scripts de l'inventaire sont dans `...\scratchpad\seine_quais\`, à réemployer en lecture).
- **Sas de Tancarville en entier au niveau 15** : le bord de l'îlot de S05 coupait le canal et ses sas sur 568 m (140 m en 629 254 / 470 751, 428 m en 629 399 / 470 986). Ajoute les tuiles de 15 qui portent les sas d'un bout à l'autre (plans d'eau et ouvrages OSM de l'écluse de Tancarville ; l'extrait OSM déjà préparé est dans `...\scratchpad\pyramide_pas\osm.pkl`, `osm.py` dit ce qu'il contient), pour que le bord 15/13 ne passe plus dans un sas. Dis où il recoupe alors le canal, sur quelle longueur, et si c'est un étranglement.
- **Honfleur** : la tuile `15/16406/11193` (deux « Quai en Seine », 347 m).
- **Chenal d'accès du Havre à l'ouest, variante A** : les 4 tuiles de niveau 13 de `journal\monde_chenal_ouest_tuiles.json`, clé `A_chenal_dragage_jusqu_aux_LH3_LH4` (`13/4093/2794`, `13/4093/2795`, `13/4094/2795`, `13/4095/2795`).
Puis les anneaux par la règle de `zone_fine` (la tuile de 13 qui porte chaque voisine d'une tuile de 15, la tuile de 11 qui porte chaque voisine d'une tuile de 13, les tuiles de 9 porteuses), le comblement (une tuile de 11 qu'entourent des tuiles de 13 sur trois côtés au moins passe au 13), et la règle 2 par `controle_ecart`. Aucune tuile de la liste validée ne disparaît.

## 2. `config/monde.toml`
D'après le point 1 du contrat : un seul monde, `manche` ; `[maitres]` : `base = 1`, `le_havre = 2`, `port_2000 = 3`, `seine_estuaire = 4` (rang jamais réattribué ; `antifer` et les fenêtres de la base étendue entreront plus tard) ; `[[zones]]` : `nom = "embouchure_seine"`, `maitres` dans l'ordre de priorité, `base`, et les listes explicites `tuiles_15`, `tuiles_13`, `tuiles_11`, `tuiles_9` (`[x, y]`, triées par y puis x). En commentaire, groupe par groupe, d'où vient chaque ajout (contours des maîtres, bassins, canal, comblement, quais de Seine avec leur site, sas, Honfleur, chenal ouest) et « décision d'ETDEL du 17/11/2026 ». Le fichier reste lisible : une ligne par rangée `y`.

## 3. `pyramide.py`
- `lire_monde() -> dict` : la fiche lue par `tomllib` (chemin par `outils.chemins.CONFIG`, comme les fiches de zone), listes en tuples triés.
- Ligne de commande : `--monde` écrit, pour chaque zone du monde, les nombres par niveau et les rangées (`y: x_min-x_max`, trous dits) ; les options existantes ne changent pas.
- Autocontrôle (`--controle`), ajouté aux contrôles existants : chaque tuile une fois ; le parent de niveau 13 de chaque tuile de 15, de niveau 11 de chaque tuile de 13, de niveau 9 de chaque tuile de 11, est dans la liste ; `controle_ecart` vide ; la liste contient toute la liste validée du 17/11/2026 (128 / 46 / 11 / 3, écrite en dur par ses nombres et un condensé SHA-256 des listes triées, pas par un chemin hors du dépôt) ; les nombres finaux, que tu donnes dans ton compte rendu.
- Deux lancements de suite : même sortie, octet pour octet.

Lance toi-même `--controle` et `--monde` (Python `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis `chantiers\3D`) et donne leur sortie réelle.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_fiche.md`, 50 lignes au plus : nombres avant et après par niveau, tuiles ajoutées groupe par groupe (S08, sas, Honfleur, chenal, anneaux, comblements), où le bord 15/13 recoupe le canal à Tancarville, la sortie des contrôles, ce qui est douteux, puis les références (documents utilisés, documents utiles). Ta réponse finale : huit lignes au plus.

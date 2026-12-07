Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`, puis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, dans `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` les § 7.3.5, 7.3.7, 7.5.2 (« Cartes S-57 »), 7.8.3, 7.10.1, 7.11.3 et 7.12.1 (pas le document entier), et le contrat `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_contrat.md` (points 4 et 6, question 33). Tu travailles pour l'orchestrateur du monde dans `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (dépôt Monde, branche `chantier/3D`, f80ffa8). Déjà faits : la fiche du monde `config/monde.toml` (monde `manche`, table `[maitres]` : `base = 1`, `le_havre = 2`, `port_2000 = 3`, `seine_estuaire = 4` ; lue par `outils/monde_3d/pyramide.lire_monde`).

## But : les cellules du monde dans un seul `ENC_ROOT`, identifiants par rang de maître (première moitié de la tâche 7 du contrat)
Décidé (§ 7.3.7) : dans un monde à plusieurs maîtres, le FIDN d'un objet d'une cellule est **rang du maître × 10⁷ + FIDN de sa table `ids`** ; la table `ids` ne change pas. Sans cela deux quais de deux maîtres au même FIDN se confondent dans le moteur, qui ne garde qu'un objet par LNAM. Applique le même décalage aux objets dérivés et aux méta-objets (FIDS 2, numérotés par cellule), pour qu'aucun LNAM ne soit commun à deux maîtres.

**Fichiers** : `outils/monde_s57/exporteur.py` et `outils/monde_s57/paquet.py` (le moins possible). Rien d'autre ne change (ni fiches, ni maîtres, ni dérivés) ; aucun commit ; aucun téléchargement. Sorties sous `build/monde/ecdis/ENC_ROOT/` seulement : **`build/enc/` ne se touche pas** (ses cellules du Havre et de Port 2000 sont aux octets de l'édition 3 validée) et l'ancien chemin (`exporter(zone)`, `paquet --zone`) garde ses FIDN et ses octets : prouve-le en exportant `le_havre` par l'ancien code vers un dossier temporaire (ou en comparant les octets que rend `ecrire`) et en comparant les SHA-256 à ceux de `D:\CLAUDE_CODE\_SIMU\Pytheas\monde\le_havre\ecdis\ENC_ROOT\` (lus en place sans rien y écrire).

Nouvelle commande `python -m outils.monde_s57.paquet --monde [--controle]`, le plus petit ajout qui :
1. exporte, pour chaque maître de la fiche du monde (base comprise) qui a une table `[s57]` et ses dérivés présents, chacune de ses cellules avec le rang du maître dans les FIDN, à l'édition et à la date de sa fiche, dans `build/monde/ecdis/ENC_ROOT/` ; un maître dont la cellule ne peut pas être produite aujourd'hui (pas de dérivés, maître non mené jusqu'à l'étape de la cellule) est listé avec son motif, sans arrêt ; ne lance aucun outil de dérivés long ni rien qui écrive hors de `build/monde/` : si les dérivés de la base ne sont pas dans cette copie, dis où ils sont et ce qu'il faudrait lancer ;
2. écrit le `CATALOG.031` de ces cellules ;
3. finit par `generer.sceller(build/monde)` (de `outils/monde_3d/generer.py`) si `build/monde/monde.json` existe (un autre agent l'écrit en ce moment ; sinon dis-le et n'échoue pas).
`mentions.md` et `paquet.json` au format 2 ne sont pas dans cette tâche.

## Contrôles (`--controle`, par `assert`)
- Chaque cellule du monde relue par le lecteur du dépôt et par GDAL ; les contrôles d'aujourd'hui de l'exporteur (`controler`) passent avec le rang.
- Chaque cellule du monde égale à celle de `build/enc/ENC_ROOT/` objet pour objet (classe, géométrie, attributs, nombre d'objets et de vecteurs), au FIDN près ; FIDN du monde = rang × 10⁷ + FIDN d'avant.
- LNAM uniques entre maîtres (un même objet du maître dans deux bandes de ce maître est admis) ; liste des LNAM communs à deux cellules d'un même maître hors de ce cas (collisions des dérivés entre bandes : laissées, listées).
- Raccords entre cellules (`raccords`) sur le dossier du monde : dis ce qu'il donne avec les cellules de plusieurs maîtres dans le même dossier (recouvrements entre maîtres d'une même bande), sans rien corriger.
- Deux passes : mêmes octets.

Écris, éprouve toi-même. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis `chantiers\3D`. D'autres agents travaillent en même temps dans cette copie (`outils/monde_3d/`) et écrivent sous `build/monde/` (tuiles, `remarquables/`, `balisage.json`, `monde.json`, `manifeste.json`) : ne touche ni à leurs fichiers ni à leurs sorties.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_cellules.md`, 50 lignes au plus : les lignes changées (fonctions, une ligne chacune), la preuve des mêmes octets pour l'ancien chemin, la sortie réelle des contrôles, les cellules écrites (nom, maître, rang, bande, édition, objets, octets) et celles qui manquent avec leur motif, ce qui est douteux ou non vérifié (cellules de même bande de deux maîtres dans un même dossier pour OpenCPN et pour le rendu du poste instructeur, numéro d'édition d'une cellule dont seuls les FIDN changent), puis les références (documents utilisés, documents utiles). Ta réponse finale : dix lignes au plus.

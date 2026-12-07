<!-- ETDEL © 2026 — journal de la tâche radar_depart_file (agent capteurs, 25/11/2026) -->
# Radar : départ sans image périmée (voie A de radar_depart_etude) — copie `chantiers\radar_latence` sur 20418bf, aucun commit
## Diff : `pytheas/serveur/capteurs/radar/processus.py` seul, +14 −2
- `boucle_radar`, au vidage (l.899 et l.909-917) : `pris` compte les instantanés pris.
- S'il en prend TAILLE_FILE ou plus, la file était pleine : le serveur a jeté les plus récents. Alors aucun lot, l'instantané compte comme sauté, `exercice.dernier = None`, `continue`. Le lot suivant, frais, part du gisement courant sans tour rattrapé.
- En-tête du module (l.26-28) et commentaire de TAILLE_FILE (l.91) : ce sont « les plus récents » qui sont jetés, pas les plus vieux.
## Essai et suite rapide
- `tests\capteurs\test_radar_file_pleine.py` (hors git), 2 essais sur la vraie `boucle_radar` : 50 périmés puis un frais, et des rafales de 3 et de 49 (file non pleine, inchangée).
- Le premier essai échoue sur le code d'avant et passe sur le nouveau.
- La copie n'avait pas de `tests\` : je l'ai recopié de `chantiers\pyramide\tests`, hors git.
- `pytest -m "not lent" -q -p no:cacheprovider` : avant, 2440 passés, 76 sautés, 179 désélectionnés, 3 xfail. Après : **2442 passés** (les 2 nouveaux), le reste inchangé.
## Preuve 1 : identité au bit (`scratchpad\radar_latence\harnais_depart\empreintes.py`, `avant.txt`, `apres.txt`)
- Méthode : la vraie `boucle_radar` dans un fil, avec des `queue.Queue` et une prise remplacée par une liste (aucun port). Instantanés du vrai monde pas à pas ; mesure après la mise en service des fenêtres.
- Suite : 257 lots ; un instantané à la fois, et une rafale de 3 tous les 7 (56 sautés ordinaires). 20 972 rayons, 22,5 Mo.
- `le_havre` à 1,5 et 6 M, `manche` en marée fixe et en marée du monde à 1,5 et 6 M : **6 empreintes sha256 identiques avant/après**. `le_havre` rejoué deux fois avant : même empreinte.
## Preuve 2 : départ à 6 M (harnais copié, ports 47340-47343, 60 s, avant = extrait de 20418bf)
- PC chargé : 12 à 16 % au début ; un à trois python étrangers à 80-99 % d'un cœur ; les 8 passages sont marqués « pollués ».
- Colonnes : sautés ; retard de l'image médiane / max ; lot max ; grille grossière ; jetés par le serveur.

| Passage | Sautés | Retard médiane / max | Lot max | Grossière | Jetés |
|---|---|---|---|---|---|
| C avant p1 | 64 | 43 ms / 6,21 s | 429 ms | 10,3 s | 61 |
| C après p1 | **0** | 46 / **92 ms** | 80 | 14,8 s | 108 |
| C avant p2 | 81 | 43 ms / 7,77 s | 507 | 11,9 s | 76 |
| C après p2 | **0** | 40 / **88 ms** | 62 | 9,9 s | 57 |
| Cm avant p1 | 140 | 105 ms / 12,8 s | 979 | 16,5 s | 126 |
| Cm après p1 | 12 en 9 lots | 105 / **341 ms** | 298 | 15,6 s | 117 |
| Cm avant p2 | 82 | 83 ms / 7,50 s | 773 | 11,4 s | 73 |
| Cm après p2 | **0** | 80 / **125 ms** | 111 | 11,7 s | 78 |

- **Moins de 0,2 s dans 3 passages sur 4.** Cm après p1 n'y est pas (0,34 s) : ses 12 sautés sont tombés pendant la construction des fenêtres. Ils sont dus au PC chargé, comme sa grille (15,6 s au lieu de 11) ; ce ne sont pas des instantanés périmés.
- Les « jetés » du serveur restent au bilan : ils sont jetés avant la première image.
## Faits (rien n'est changé)
- **Écran de Phileas Radar pendant les 10 s de la grille** (lu dans `video_radar.gd` et `ecran_radar.gd` de `phileas_1923334`, pas regardé à l'écran) :
  - premier radar de la session : PPI vide en émission, l'image est créée vide et aucun rayon n'est reçu ;
  - après un nouvel « exercice » : l'image d'avant reste figée (un rayon non reçu garde sa ligne) ; elle n'est vidée qu'en veille, à un changement d'échelle, d'émetteur ou de présentation.
- **La grille grossière est reconstruite à chaque message « exercice », même monde compris** (`preparer_exercice`, sans cache). `Salle` l'envoie à chaque `preparer` (chaque modification de la préparation par l'instructeur), `lancer`, `arreter` et `suivre_dossiers` (`salle.py:680, 704, 798, 824`). Les messages sont traités à la suite : environ 10 s chacun sur `manche`.
## Non vérifié
- Seulement 2 passages par cas, à 6 M, sur un PC chargé ; 1,5 M, deux radars et changement d'exercice en cours de session ne sont pas joués.
- Décrochage de plus de 5 s en route : couvert par le code, pas provoqué. Écran de Phileas non regardé. Banc non lancé. Le rejeu de la physique n'est pas touché (rien côté serveur).
- À retirer ensuite : `scratchpad\radar_latence\avant_20418bf`, `harnais_depart\` (avec sa copie d'`appdata`), `tests\` de la copie si on ne le garde pas.
## Références
Utilisés : tâche `radar_depart_file.md` ; journaux `radar_depart_etude.md`, `radar_latence_mesure.md`, `radar_fenetre_fine.md` ; `CLAUDE.md` ; `radar/processus.py` ; `serveur/salle.py` ; Phileas `poste/radar/video_radar.gd`, `ecran_radar.gd` ; harnais `harnais.py` et `rl_serveur.py`. Utiles : `docs/20_instruments.md` § 6.3, question 22.

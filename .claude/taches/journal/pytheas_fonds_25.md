<!-- ETDEL © 2026 — compte rendu de la tâche pytheas_fonds_25 -->
# Le moteur lit `fonds_25.*` comme un niveau de pas 25 (18/11/2026)
Chantier `chantiers\pyramide` (`chantier/pyramide`, 047ffa3), monde `monde\manche` 2dfed40bc54f ; aucun commit ; rien écrit dans `chantiers\3D` ni `Pytheas\` (zones de référence lues sur une copie au scratchpad).
## Lignes changées (`pytheas/commun/bathymetrie.py` seul, +22 −15 ; `zone.py` et `protocole.py` intacts)
- `_Mosaique` : champ `carte: bool = True` (391). `depuis_tuiles` (443-471) : lit `altitude.json` puis `fonds_25.json`, une mosaïque par (fichier, z) ; `fonds_25` → `carte=False` ; messages d'erreur avec le fichier. Tri par pas inchangé : 5, 10, **25**, 50, 200.
- `_cotes(…, carte=False)` (501-510) : `cotes_carte` (carte, message « zone ») saute le niveau de 25 m ; `cotes` et `present` le lisent. Docstrings mises à jour.
- Essai ajouté : `tests\noyau\test_bathymetrie_niveaux.py::test_fonds_25_pour_le_moteur_seulement` (`ecrire_tuile` prend un nom de fichier).
## Choix
- `zone.py` non touché : `fonds_25.*` sont déjà dans les `secondaires` (l'index les liste), donc dans l'empreinte, jamais publiés ; les mettre dans `grilles` aurait seulement redoublé l'empreinte.
- `present` (emprise) lit aussi le 25 m : le monde gagne la bande où les nœuds de 25 m existent sans ceux de 200 m (6 263 → 6 306 points présents sur 20 000 tirés dans l'emprise).
## Contrôles (sortie réelle, avant → après)
- Carte XX3SEINE (cellule du monde copié) hors contours, lecture moteur : avant 5 622 mailles {15: 7, 13: 198, 11: 409, 9: 5 008}, iso 923 ; après **205 {15: 7, 13: 198}**, iso 62 {13: 62}, sondes 0. À la maille : 5 294 → **169 {15: 8, 13: 161}**, iso 59. Dérivés : mêmes mailles, iso 49 / 46. = E de l'étude.
- Identiques au bit : message « zone » allégé (22 071 o) et complet (1 066 779 o), sha256 ; partie bathymétrie ; `cotes_carte` sur 200 000 points ; `pas_grille_message` 2 560 ; emprise ; isobathes () ; empreinte ; cote hors du monde 41,3667 m (niveau le plus grossier : 9, pas 200).
- Contours : le_havre écart max 1,08e-12 m (5 471 au bit), port_2000 1,73e-12 m (5 483) ; « à terre » 0 différent ; faces de quai 32, obstacles de contact 249, égaux. `fonds_25` : 6 fichiers secondaires, 0 publié.
- Moteur : 55 218 cotes sur 200 000 changent (hors des 13/15), médiane 0,10 m, max 42,4 m.
- Serveur 10 s, `manche_eflexer_maquette.toml`, ports 0, sans journaux ni NMEA : code 0 ; avant 500 pas, calcul moyen 790 µs (max 1 230) ; après 501 pas, 812 µs (max 1 176) : écart de bruit, le navire est dans une tuile de 15 et ne lit jamais le 25 m. `cote()` en un point où le 25 m répond (avant : le 50) : 111 → 96 µs (un niveau de moins parcouru).
- Essais : `tests\noyau` 8 passés, 5 sautés ; `Pytheas\tests -m "not lent"` + `tests\noyau` : 2 451 passés, 11 échecs, tous « zone introuvable » `le_havre`/`port_2000` (absentes de `chantiers\pyramide\monde`, sans le greffon `zones_principales`), avant mon code.
## Mémoire et chargement
- Niveau de 25 m : mosaïque 4 118 × 4 156 sur sa boîte, **68,5 Mo** (5,46 M mailles finies, 32 %) ; total des niveaux 72,7 → 141,2 Mo. Pic de `depuis_tuiles` (tracemalloc) 106 → 251 Mo (tuiles lues gardées jusqu'à la pose) ; durée 0,07 → 0,13 s. `charger_zone` : 11,4 → 11,6 s, pic 135 → 251 Mo.
## Douteux
- Contrôle E lancé avec `commun.py` de l'étude (Python de Monde, `-B`) : grilles de référence et masques lus dans `chantiers\3D` pendant que l'autre agent y travaille (lecture seule).
- La mosaïque de 25 m est vide aux deux tiers : à découper en blocs si la mémoire compte (shortcut déjà noté).
## Références
### Documents utilisés
- `CLAUDE.md` ; `.claude/taches/pytheas_fonds_25.md` ; journaux `pytheas_monde_pyramide.md`, `monde_pyramide_fonds_base_etude.md` et `fonds_base_etude\` (`commun.py`, `etude.py`, `etude.log`, `finales.py`) ; `docs/30_monde.md` § 7.12.1 ; `docs/00_cadre.md` § 4.5-4.8.
- Pytheas (chantier) : `bathymetrie.py`, `zone.py`, `contact.py`, `protocole.py` (lecture) ; scripts `C:\Users\Etienne\AppData\Local\Temp\claude\fc22ab40b5abb9b8\2019d350-6900-4e98-bde0-12f06637eeaa\scratchpad\fonds_25\controle.py` (Python de Pytheas, argument avant|apres) et `controle_e.py` (Python de Monde, `-B`), journaux `*_avant.*` et `*_apres.*` à côté.
### Documents utiles
- `docs/30_monde.md` § 7.12.5 (hors du monde) ; OHI S-57 éd. 3.1 App. B.1 (DEPARE, DRVAL1).

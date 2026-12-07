<!-- ETDEL © 2026 — compte rendu de la tâche monde_pyramide_fonds_25 (agent monde_3d) -->
# Fonds de la base à 25 m dans les tuiles de niveau 9
`chantiers\3D`, `outils/monde_3d/grilles.py` seul (+48 −11) ; sortie sous `build/monde/tuiles/` seulement ; aucun commit.
- Code : `rectangle(z, x, y, pas=None)` (pas imposé) ; `fonds_25(S, x, y)` = MNT de la base (`S["base"]`) sur les mailles de 25 m dont le centre est dans le contour de la tuile de 9 ; `_ecrire(dossier, nom, ...)` factorise l'écriture de l'en-tête (altitude.* : mêmes octets) ; `produire` écrit `fonds_25.*` au 9 et les efface avec `altitude.*` si la tuile n'est pas écrite ; `_empreintes` couvre `fonds_25.*` au 9 ; contrôle 5 dans `controler`.
- Fichiers par tuile de 9 (rectangle des mailles, NaN hors des possédées) : 255/174 : 16 916 744 o (2059 × 2054) ; 256/174 : 17 230 752 o ; 256/175 : 17 556 064 o ; chaque `.json` 295 o. Total 51,7 Mo (la rectangle des tuiles de 9 est plus vaste que les 19 Mo de mailles utiles de l'étude).
## Contrôles réels (`--controle`, 18 s)
- `deux passes de suite, memes SHA-256 sur 162 tuiles` (altitude.* + fonds_25.*).
- `controle : fonds_25, 5463572 mailles de la base chacune dans une seule tuile de 9, aucune manquante dans l'union des contours, egales au MNT au bit pres ; 754028 mailles de la base hors de toute tuile de 9`.
- Tous les contrôles d'avant passent inchangés (niveaux 15, 13, 11, 9, tirages au bit près, fonds dragués).
- `altitude.*` : SHA-256 des 324 fichiers (162 tuiles écrites ; 228 tuiles listées à la fiche, 66 non écrites faute de source) relevés avant modification, comparés après : identiques (`True`).
## Écart à la tâche, décidé sans demander
Le MNT de la base (2320 × 2680 mailles, 567000–634000 × 444000–502000) déborde de l'union des 3 tuiles de 9 : 754 028 mailles (12 %, coin Sud-Ouest : colonnes 0–1202, lignes 0–638) n'ont aucune tuile. « Aucune manquante » est donc contrôlé dans l'union des contours, comme aux autres niveaux ; ces mailles ne sont pas dans `fonds_25.*` (le moteur n'a pas de fonds de 25 m là, seulement ce qu'il a ailleurs). À trancher par l'orchestrateur : ajouter une tuile de 9 au Sud-Ouest ou admettre le trou.
## Ce qui casse ailleurs (non modifié)
- `outils/monde_recette/recette.py` l. 80 (`FICHIERS_TUILE`) et l. 1399 : `not set(f) <= set(FICHIERS_TUILE)` → anomalie « fichiers » sur les 3 tuiles de 9 une fois l'index refait ; `fonds_25.bin/json` à ajouter à `FICHIERS_TUILE`.
- `outils/monde_3d/monde.py` l. 545–547 : l'index prend « fichiers du dossier » : il listera `fonds_25.*` (index et manifeste changent, voulu) ; `donnees_moteur.py` l. 508 et 564 ne lisent que `altitude.json` : rien de cassé. Ni `monde`, ni `donnees_moteur`, ni `paquet` lancés.
## Références
Documents utilisés : `docs/30_monde.md` § 7.12.1 (« Fonds de la base pour le moteur, à 25 m »), `.claude/taches/monde_pyramide_fonds_25.md`, `journal/monde_pyramide_fonds_base_etude.md` (variante E), `CLAUDE.md`, `.claude/agents/monde_3d.md`. Documents utiles : `docs/30_monde.md` § 7.5.1, `recette.py`, `monde.py`.

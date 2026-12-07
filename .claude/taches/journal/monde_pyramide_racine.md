<!-- ETDEL © 2026 — compte rendu de la tâche monde_pyramide_racine (agent monde_3d) -->
# Racine du monde en pyramide : `donnees_moteur.py --monde` (17/11/2026)

Seul fichier modifié : `outils/monde_3d/donnees_moteur.py` (dépôt Monde, `chantiers\3D`). Aucun commit, aucun téléchargement, rien écrit dans `build/godot/` ni dans `Pytheas\monde\`.

## Ajouté et changé
- `calculer(zone)` : le calcul de l'ancien `produire`, sans écriture ; rend balisage, obstacles, modèles, MNT, calage et les trois listes de remarques. `produire` l'appelle puis écrit comme avant (texte inchangé).
- `maitres_du_monde()` : maîtres des zones de `config/monde.toml` avec leur rang. `unir(maitres)` : union, doublons (SORIND `CLE` ou `DOUBLON`, de monde.py, import tardif), maître dont le contour contient l'objet sinon le plus ancien ; identifiant en double entre maîtres = arrêt ; maître sans tables ou sans objets : dit, sans arrêt.
- `monde()` : écrit `balisage.json`, `obstacles.json`, `banque/` (+ `catalogue.json`), `monde.json` (format 1, zone `manche`, boîte des grilles, sans `contour`, `niveaux` égaux entre maîtres sinon arrêt, `tuiles` {index}), puis `generer.sceller`. `controler_monde()` : les contrôles de la tâche par `assert`.
- `main` : `--monde [--controle]` ou `--zone` (un des deux). Petits aides : `_lire`, `_fiche`, `_boite`, `_nombre`.

## Preuve des mêmes octets (ancien chemin)
`texte(...)` du résultat de `calculer`, comparé aux fichiers livrés lus en place : `le_havre` balisage, obstacles et `banque/catalogue.json` identiques aux octets (63 / 9 / 20 modèles) ; `port_2000` idem (111 / 2 / 12). `--zone` lui-même non lancé.

## Sortie réelle de `--monde --controle` (passe réussie)
168 objets de balisage, 11 obstacles, 21 modèles. Maîtres : le_havre 63 + 9, port_2000 111 + 2, seine_estuaire 0 (aucun balisage ni obstacle au maître, dit sans arrêt). Doublons ôtés : 6, tous du Havre, gardés ceux de Port 2000 dans son contour : LHV-BCNSPP-0002 / PDM-BCNSPP-0021, LHV-LIGHTS-0027 à 0031 / PDM-LIGHTS-0048 à 0050, 0058, 0059.
10 `ok` : balisage et obstacles du Havre (moins 6) et de Port 2000 champ pour champ ; aucune entrée de plus (185 objets des maîtres moins 6) ; banque (21 modèles, octets de la banque, eux seuls) ; `monde.json` boîte des 162 grilles `x 545200-649400, y 408800-511800`, sans contour ; niveaux égaux ; manifeste exact (550 fichiers, version 320976a7331d) ; deuxième passe mêmes octets.

## Douteux ou non vérifié
- Le manifeste est périmé en un instant : les autres agents écrivent sous `tuiles/`, `ecdis/` ; deux premières passes de `--controle` ont échoué sur le manifeste (fichiers `ecdis/` arrivés pendant les 15 s du contrôle), la troisième a passé. À relancer à la fin par l'orchestrateur.
- La clé `SORIND` (`CLE`) n'a joué que pour ces maîtres : les 6 doublons ont-ils été trouvés par clé ou par position, non distingué dans la sortie. Raison « contour » notée quand le gardé est chez lui et l'autre non, « rang » sinon.
- `seine_estuaire` n'a aucun balisage dans la fiche d'aujourd'hui : à confirmer par `monde_s57` si c'est voulu.
- Le contour d'un objet à la frontière : `covers` (bord compris). Doublon entre trois maîtres ou plus : traité maître par maître dans l'ordre des rangs, non éprouvé.
- Le contrôle d'union de Port 2000 et du Havre est comparé aux fichiers livrés, pas à une régénération indépendante.

## Références
### Documents utilisés
- `.claude/taches/monde_pyramide_racine.md`, `.claude/taches/journal/monde_pyramide_contrat.md` (points 1, 4, 6), `.claude/agents/monde_3d.md`, `CLAUDE.md`.
- `docs/30_monde.md` : § 7.5.2, 7.8.1 (étape 8), 7.8.5, 7.10.1, 7.12.1.
- `outils/monde_3d/generer.py` (`texte`, `sceller`, `controler_manifeste`, `REGION`), `monde.py` (`CLE`, `DOUBLON`), `pyramide.py` (`lire_monde`), `config/monde.toml`, `Pytheas\monde\le_havre\monde.json`.
### Documents utiles
- `docs/30_monde.md` § 7.5.3, 7.12.5 ; question 33 (FIDN).

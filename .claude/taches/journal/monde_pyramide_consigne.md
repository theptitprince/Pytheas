<!-- ETDEL © 2026 — compte rendu de la tâche monde_pyramide_consigne -->
# Contrat du monde en pyramide porté à `docs/30_monde.md` (17/11/2026)

Seul fichier modifié : `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` (899 lignes avant, 971 après). Copie d'avant : `C:\Users\Etienne\AppData\Local\Temp\claude\5c1cbbfa39c7d54f\80d9780f-0290-4dc7-af6b-9d7d2d21d1f9\scratchpad\consigne\30_monde_avant.md`. Aucun numéro de § changé, aucun § nouveau, aucun autre document, dépôt ni commit.

## § touchés
- § 7.5 : la fiche du monde (`config/monde.toml`) liste maîtres et tuiles.
- § 7.5.1 : grilles dans les tuiles seulement, une copie.
- § 7.5.2 : base arrêtée à 0°30' E ; zone fine = liste explicite ; chenal dragué entier dans la zone ; premier monde au bord de la base ; règle 4 (ouvrage d'accostage de commerce au 15 avec son plan d'eau) ; règle 5 (tuile de 15 sans maître listée, non construite, le 13 répond ; maille sans source arrête l'outil) ; maîtres : rang, recette automatique = base ; index sans `version` ; FIDN ; régénération par `--zone` ou `--tuile`.
- § 7.5.3 : chargement Phileas d'après `coins`, masque, `altitude.*` jamais demandés, placements par `anneau`.
- § 7.3.7 : FIDN = rang × 10⁷ + FIDN local (question 33 réglée).
- § 7.8.1 : étape 1 (fiche du monde, `[emprise]` ne borne plus la production), étape 8 (outil, sortie `build/monde/`, qui fournit quoi, doublons, entre contours et bord), étape 12 (paquet du monde).
- § 7.10.1 : contrôles de la pyramide (fiche, pied des ouvrages, index, grilles, terrain, objets, racine, Pytheas et Phileas).
- § 7.11.1 : `monde.toml`, `build/monde/` à côté de `build/godot/`, livrables vers `monde\manche\`.
- § 7.12.1 : chemins et formats (format 2 de l'index et de `paquet.json`), table (`bathy/` remplacée par `ecdis/ENC_ROOT/` et `paquet.json`), index, grilles (en-tête, valeurs, lecture), racine du monde.
- § 7.12.5 : bord du monde (eau profonde, alerte au poste instructeur seul).
- § 7.15 : lignes « Fiche du monde », « Patch » et « Zone fine » corrigées.
- § 7.16 : monde en pyramide, rangement `manche`, moteur (`BathymetrieNiveaux`, `zone.py`, `bibliotheque.py`, `contact.py`), service, protocole.
- À faire 0.29.0 : les douze tâches (T2 à T12) remplacent les étapes 2 et 4 de la pyramide ; découpage de l'embouchure sans nombres de tuiles (renvoi à la fiche) avec Honfleur, quais de Seine, chenal ouest, tuiles sans maître, Seine à l'est de 0°30' E ; bloc « douteux » avec défauts ; ligne du protocole réseau ; bord du monde.
- Questions : 33 et 34 retirées ; 27 gardée, défaut = priorité stricte, marches listées.
- Références : décisions du 17/11/2026 et quatre journaux ajoutés.

## Retiré ou corrigé
`bathy/` (table et phrase « index des grilles de fonds »), « un paquet par zone » (gardé entre parenthèses pour l'ancien découpage), `[emprise]` comme limite de production, tuiles de la fiche de zone, `version` de l'index, `build/godot/` comme sortie unique, nombres 128 / 46 / 11 / 3 et « 22 tuiles », étapes 2 et 4 de la pyramide, questions 33 et 34, « comportement au bord du monde » de la liste des données non livrées.

## Non placé ou douteux
- La consigne interdit la mention des modèles mais demande de garder « le modèle » de chaque tâche : j'ai gardé Sonnet ou Opus dans les lignes T2 à T12 (consigne plus précise). À retirer si ce n'était pas voulu.
- Étape 4 de la pyramide supprimée (couverte par T10 et T11) : la numérotation de la liste saute de 3 à 5, comme elle sautait déjà l'étape 1.
- Valeur de l'eau profonde du bord du monde : non donnée, défaut écrit « cote la plus profonde du niveau 9, `# ESTIME` » (à confirmer).
- Texte de l'alerte et § 11.8 du document 50 : renvoyés en « À faire », document 50 non touché.
- S08 (0°31,8' E) est à l'est du bord de la base, alors que la décision le retient au 15 : noté douteux, défaut construit avec la base étendue.
- Fonds du chenal d'approche du Havre : sans `DRGARE_A` d'ici le maître, base à 1,3 m près de 15,0 m (le relevé le dit, la décision parle de fonds « pas dans le monde ») : noté douteux.

## Références
### Documents utilisés
- `CLAUDE.md` ; `docs/90_organisation.md` (§ 14.2) ; `docs/30_monde.md` en entier.
- `.claude/taches/monde_pyramide_consigne.md` ; journaux `monde_pyramide_contrat.md`, `monde_pyramide_pas.md`, `monde_seine_quais_inventaire.md`, `monde_chenal_ouest.md`.
### Documents utiles
- `docs/50_postes.md` (§ 11.8, bord du monde) ; `.claude/agents/monde_3d.md`.

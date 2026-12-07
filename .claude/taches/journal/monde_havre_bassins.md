<!-- ETDEL © 2026 — compte rendu de la tâche monde_havre_bassins (agent monde_s57) -->
# Bassins à flot du Havre : maître havre_bassins, cellule, gel 1 et monde (24/11/2026)
- **Attend ETDEL** : (1) OpenCPN, au gel 1 (`havre_bassins-gel-1` = a6b9852) : `chantiers\havre_bassins\build\enc\ENC_ROOT\XX5LHBAF.000` et `XX4HBAPP.000`, avec `XX5P2000` et `XX5LEHAV` à côté. (2) Classement des bassins : commerce = darse de l'Océan, grand canal, Henry Deschênes et canal de Bossière, Lancement, Despujols, Garage de Graville et anse Jupiter, Vétillart ; décor = bassin aux Pétroles. (3) À juger : l'Est du canal, à 12,2 m `# ESTIME`, à plat sur 296,0 ha (sonde la plus proche et la plus profonde, § 7.4.2). (4) Marches d'isobathe entre la cellule et la carte, au-dessus du critère du § 7.8.1, étape 4 (médiane sous 2 m) : 0 m, médiane 7,4 m ; 5 m, 11,0 m ; 10 m, 6,8 m, et jusqu'à 512 m de la carte vers la cellule (l'isobathe 10 m de la carte n'a pas d'équivalent face aux étendues). Le gel 2 reste à poser après sa relecture.
- **Zone** : `havre_bassins`, code HBF, rang 101. Cellules : XX5LHBAF (1:12 000) et **XX4HBAPP (1:45 000, ajoutée)**. La chaîne l'exige : les raccords de l'exporteur veulent toute cellule de port couverte par la bande 4, et ni XX4LHAPP ni XX4P2APP ne couvrent les bassins (749,3 ha hors de la bande 4 sans elle). Le nom suit la règle du pilote (choix `# ESTIME`).
- **Contour et limite commune** : inchangés, 721 sommets. Avec port_2000, la limite commune relue sur les cellules mesure 196,1 m, avec 0,0 m² de recouvrement aux bandes 5 et 4. Avec le_havre : aucun contact, 0,0 m².
- **Fonds** : mêmes 17 étendues qu'en e4e5875. Le nota 2 n'a pas été lu (il est dans la marge du plan) : la lecture au zéro du port est retenue, et la fiche le dit. Le point de l'Est du canal est noté dans la fiche comme à faire juger.
- **Zone à données trouée** : elle venait des côtés d'étendue posés le long d'un quai, en corde à quelques millimètres du quai, qui sautaient un sommet du maître. Le générateur de la fiche (`ecrire_fonds.py`, scratchpad) reporte maintenant ces côtés à 1 m dans la terre ; 75 côtés sont concernés. Chaque limite suit ainsi le quai du maître, à tous ses sommets. Il ne reste aucun filet : `derives.couverture` passe, et `releve_carte` n'est pas touché.
- **Quais** : inchangés depuis 40908f8. 10 sont sous la PM95 ; aucun n'est à la cote de l'eau.
- **Plans d'eau et portes** : inchangés. 0 m² d'eau hors plan ni dans deux plans. La couche de port_2000 n'est pas touchée (décision 6).
- **Cellule** : `fonds`, `derives`, `exporteur`, `apercu` et `releve_carte --cellule` passent. La carte n'est jamais plus profonde que le MNT (241 651 points). L'écart de position maître ↔ cellule est de 6,5 mm au plus. Aucun estran de la cellule hors de celui du plan.
- **Deux passes, gel** : la fiche, le MNT, les deux cellules et `CATALOG.031` sont aux mêmes octets d'une passe à l'autre. `maitre.gpkg` ne l'est pas : il porte les dates d'écriture de GDAL (`gpkg_contents.last_change`). Je n'ai pas comparé ses tables entre les deux passes ; les sorties identiques le laissent seulement supposer. Le repère provisoire a été retiré, et `havre_bassins-gel-1` est posé sur a6b9852 (squelette de 40908f8 plus les sommets alignés posés par le relevé). Il est à faire valider par ETDEL.
- **Outils communs** : aucun changement pendant cette reprise. Le_havre et port_2000 sont inchangés, maîtres et fiches compris.
- **Monde** : `havre_bassins` est dans les `maitres` d'`embouchure_seine`. Toute la chaîne passe : `pyramide`, `grilles` (du premier coup), `monde`, `donnees_moteur`, `paquet`, recette, preuve, puis `paquet` à la même version.
  - `paquet` s'est arrêté une fois : `[sources].fonds` et `.large` (Litto3D, MNT de façade) n'étaient pas expliqués aux mentions. Ils y sont ajoutés, comme à port_2000.
  - Niveau 15 : 35 tuiles neuves, 129 écrites sur 168 ; aucune tuile ajoutée à la liste.
  - **Recette CONFORME** (0 échec sur 346), **preuve 27 sur 27**.
  - Monde 6e0cdbcf500b (1 046 fichiers, disque = manifeste). Face au départ (ad968053e043, 891 fichiers) : 156 fichiers neufs, 1 ôté (`remarquables/bati_13_4100_2796.glb`), 63 changés (tuiles de 13 et 11 voisines, bâti remarquable, catalogue, mentions).
- **Marches au contour** (question 34) : je les ai mesurées sur les MNT à 3 m de part et d'autre du contour, pas sur les grilles du monde. Face à port_2000 : médiane 1,47 m, et 2,5 m à la tête de l'écluse François Ier (−19,4 m NM dedans, −16,9 m dehors). Face à la base : 59 points (environ 120 m de contour) où l'eau du maître touche une base sèche à la PM95 (+3,16 m), marche médiane 11 m, en particulier vers la jonction du canal de Tancarville. Ces marches restent, selon le défaut des questions 27 et 34 (base à terre face à l'eau du maître).
- **Commits** sur `chantier/havre_bassins` :
  - a6b9852 : maître, cellules, gel 1 ;
  - f7a699e : monde, mentions.

  Les scripts du scratchpad `bassins\` : `ecrire_fonds.py` (report des côtés), `chaine_fonds.sh`, `chaine_cellule.sh`, `chaine_monde.sh`, `chaine_monde2.sh`, `raccords.py`, `marches.py`, `trouee.py`.
- **Pas fait ni vérifié** :
  - aucune relecture OpenCPN ni des aperçus ;
  - les tables du maître non comparées entre les deux passes ;
  - les 39 tuiles de 15 non écrites de la zone non examinées (elles n'ont pas de source) ;
  - les marches mesurées sur les MNT seulement ;
  - les isobathes cellule ↔ carte au-dessus du critère, non corrigées ;
  - rien n'est poussé, rien n'est mis au dossier d'essai.
## Références
Utilisés :
- tâches `monde_havre_bassins.md`, `monde_havre_bassins_suite.md` et `monde_havre_bassins_fin.md` ;
- `docs/30_monde.md`, § 7.4.2, 7.5.2, 7.6.4, 7.8.1, questions 27, 34 et 65 ;
- fiches de port_2000 et de le_havre ;
- SHOM RasterMarine, niveaux 10 et 9 ; IGN LiDAR HD.

Utiles : le nota 2 du plan du SHOM (marge) ; la S-57, App. B.1, § 2.2 (raccords).

<!-- ETDEL © 2026 — agent monde_s57 : état du maître seine_estuaire après l'arrêt du 15/11/2026 (lecture seule) -->
# État du maître `seine_estuaire` (copie `chantiers\seine`, HEAD 49aa222, constat du 17/11/2026)

## Verdict : reprendre tel quel
Le maître n'est pas à moitié écrit : intégrité SQLite saine, squelette octet pour octet celui du gel 1, relevé de la carte entier au maître, MNT entier. Voie recommandée : sauvegarder `maitre.gpkg` et `mnt_maitre.tif`, rejouer `releve_carte seine_estuaire` puis `fonds seine_estuaire` (le relevé ne remplace que ses quatre tables, le MNT est refait), lire les contrôles, enchaîner `derives`, `exporteur`, `apercu`, `releve_carte --cellule`.
- Gardé par cette voie : fiche (4 139 lignes, 397 retouches, 456 sondes lues), relevé, squelette gelé. Perdu : rien d'utile ; seul le MNT est refait (il l'aurait été de toute façon, voir doute 1).
- Repartir du gel 1 en gardant la fiche ne gagnerait rien : le maître courant = maître du gel 1 + quatre tables `carte_*`, qui se refont seules. Tout refaire : sans objet.
- Correction à la consigne : `fonds` a bien été lancé avant l'arrêt (point 4). Le `releve_carte` tué n'a rien écrit : maître inchangé depuis 19:49:28.

## Doutes (non levés)
1. La fiche a été modifiée à 19:51:33, après le MNT (19:51:11) et le maître (19:49:28). Ce qu'elle a changé en dernier est inconnu. Les dernières retouches du fichier sont bien dans le relevé du maître (point 3) : l'écart touche autre chose, ou rien. Non vérifié.
2. Aucun journal de ce `fonds` : on ne sait pas si `controler` (sondes témoins, paliers, pontons, PM95, squelette face au gel 1) est allé au bout ni s'il a passé. Les cinq `fonds_*.png` sont écrits avant `controler` (fonds.py:main) et existent : le MNT et les aperçus sont complets, le reste est inconnu.
3. Sondes témoins (92, rang multiple de 5) : écart absolu médian 0,55 m, 90 % sous 2,10 m, maximum 4,92 m (Le Havre : 2,15 m, § 7.6.4). À relire avec les contrôles du rejeu. Le zéro de la carte `zh_carte` = −4,96 reste une hypothèse (cartouche non lu, fiche l. 880).
4. Tranche « plus de 10 m » : 0,7 ha (283 mailles), toutes à 9,84 m sous le ZH de la carte (MNT plafonné à la borne moins la marche) : conforme à la règle du recul, à voir à l'écran. Cote max du MNT dans le contour : 152,9 m (terre, non examinée).
5. Registre : tailles et nombres de vues concordent, empreintes SHA-256 non recalculées.

## 1. Intégrité du maître (copie `scratchpad\seine_etat\maitre.gpkg`)
- Original : dossier `maitres\seine_estuaire` = `maitre.gpkg` + `mnt_maitre.tif` seulement, aucun `-journal`, `-wal` ni `-shm` (`ls -la`) ; `journal_mode` = delete.
- `PRAGMA integrity_check` = ok, `PRAGMA quick_check` = ok (copie et copie du gel 1) ; `foreign_key_check` vide ; `freelist_count` 0 ; 484 pages.
- 40 couches (gel 1 : 36), toutes relues en entier par `pyogrio.raw.read` sans erreur ; géométries : 0 invalide, 0 vide, dans chaque couche ; les 40 `rtree_*` ont le même compte que leur table.
- Schéma face à `gabarit.SCHEMA` + `gabarit.RELEVE` : aucune table manquante, aucune hors gabarit, champs identiques dans l'ordre (maître courant et gel 1, ce dernier sans les quatre tables du relevé).

## 2. Face au gel 1 (`git show seine_estuaire-gel-1:maitres/seine_estuaire/maitre.gpkg`)
- Couches non vides : COALNE_L 43, LNDARE_A 33, SLCONS_A 1, SLCONS_L 67 (= 144 objets, `ids` 144). Les 31 autres classes et `plans_eau` : vides au gel 1 comme aujourd'hui (DRGARE_A 0).
- Par `id_monde`, champ par champ, géométrie comparée par octets puis par Hausdorff ≤ 1 cm (`fonds.meme_trace`) : 0 objet ajouté, 0 retiré, 0 modifié, 0 « sommet aligné ». Squelette gelé intact, y compris les octets.
- `ids` : 144 lignes, 144 `id_monde` et 144 FIDN uniques ; aucun objet sans identifiant, aucun identifiant sans objet ; aucun FIDN changé face au gel 1.
- Relevé (absent du gel 1) : `carte_tranches` 196, `carte_isobathes` 81, `carte_chenaux` 0, `carte_sondes` 456 ; SORIND « SHOM, carte marine, service RasterMarine d'Esri France, vues du 15/11/2026 », SORDAT 20261115 partout.
- Eau du maître (emprise − LNDARE_A − cales) 1 985,3 ha. Tranches : estran 406,9 ha (20 polygones) ; 0 à 2 m 433,0 (102) ; 2 à 5 m 725,0 (29) ; 5 à 10 m 419,7 (9) ; plus de 10 m 0,7 (36) ; somme 1 985,26 ha = union (recouvrement 0), eau sans tranche 0,00 ha (601 éclats, aucun > 100 m²), tranche hors eau 0,00 ha. Emprise des tranches 603 300–618 200 × 465 205–467 343 = celle de l'eau (603 300–618 200 × 465 205–467 349).
- Isobathes : 0 m 27 (31,93 km), 2 m 35 (48,72 km), 5 m 16 (36,11 km), 10 m 3 (1,16 km).

## 3. Le relevé est-il complet ? Oui
- Fiche `[fonds.carte]` : 456 sondes (13 `hors_position` non employées), 23 cercles de danger, 67 `traits_vus`, 5 vues, 5 secteurs, `chenaux = []` (aucune étendue draguée cotée, fiche l. 1100), 397 retouches, `fermetures = []`.
- Maître : 456 sondes, identiques une à une à celles de la fiche (position et valeur, 0 écart), toutes dans l'eau ; `carte_chenaux` 0 comme la fiche ; les quatre tables écrites (ordre de `releve_carte.relever` : tranches, isobathes, chenaux, sondes ; la dernière est pleine).
- Par secteur de la fiche, eau sans tranche : s1 431,3 ha / 0,00 ; s2 432,1 / 0,00 ; s3 396,3 / 0,00 ; s4 325,0 / 0,00 ; s5 400,6 / 0,00.
- Retouches : sur 397, les 117 dernières (indices 280 à 396, dont la dernière, 7,9 m) sont à ≥ 90 % dans la tranche que leur profondeur annonce : le relevé du maître est postérieur à elles. Les trois paquets plus faibles (indices 40 à 120 et 160 à 200) sont des bandes de pied de digue et de symbole d'enrochement, où le relevé les reprend à sa façon : pas un signe d'arrêt.
- Aucun signe d'écriture interrompue : table vide alors que la fiche l'annonce, secteur sans tranche, eau sans tranche : aucun.

## 4. Le MNT (copie `scratchpad\seine_etat\mnt_maitre.tif`)
- Lu en entier (800 blocs) : 3 200 × 800 mailles, 5,0 m, float32, deflate, emprise 603 000–619 000 × 464 000–468 000 = `[emprise]` et `[mnt].pas_m` de la fiche ; CRS Lambert Manche ; étiquette `reference` posée par `fonds.main`.
- 2 560 000 mailles finies, 0 nan, 0 « sans valeur », aucune ligne ni colonne constante. Cotes : −14,80 à +152,94 m NM (−14,80 à +152,94 dans le contour). Eau du maître (réduite de 3 m) : aucune maille au-dessus de la PM95 (+3,15 ; max +3,15).
- Fond, par tranche du relevé, profondeur sous le ZH de la carte (−4,96) : 0 à 2 m médiane 1,44 ; 2 à 5 m 2,80 ; 5 à 10 m 5,01 ; plus de 10 m 9,84.
- Dates : MNT 19:51:11, maître 19:49:28 (MNT postérieur de 1 min 43 s : il est tiré du maître courant), aperçus `fonds_*.png` 19:51:13 à 19:51:16, fiche 19:51:33. Il vient donc d'un `fonds` lancé après le dernier relevé écrit et avant l'arrêt ; les aperçus `releve_*.png` (18:01) sont d'un relevé plus ancien.

## 5. La fiche
- `tomllib` la lit sans erreur. Ajout : un seul bloc, insertion à la ligne 858 (4 139 lignes ajoutées, 0 retirée) ; aucune table du gel 1 modifiée (comparaison des deux fichiers lus). Nouvelles tables : `[fonds]`, `[fonds.carte]` (+ `.vues`, `.secteurs`, 397 `[[fonds.carte.retouches]]`), `[derives]` (`sans_voisines_hors_patch = true`), `[profils]` (5 profils, ESTIME).
- Sources : 517 mentions « lu sur la carte », 40 « ESTIME », 461 lignes de commentaire. Chaque ligne de `sondes`, `hors_position`, `cercles`, `traits_vus` (92, 5, 23, 66 lignes) porte son commentaire ; les 397 retouches portent leur source à la fermeture du contour ; aucune valeur nue relevée. Seules lignes sans commentaire : `source`, `secours`, `date`, `traits_colores`, `profondeur`/`contour` (couverts par le commentaire du bloc ou de la fermeture), `fermetures = []`, `chenaux = []` (commentés avant).
- `source` = `../../chantiers/seine/build/carte_shom/seine_estuaire` : `carte.tif` (19 316 309 octets, 15:13) existe, mais sous `build/` (ignoré par git) de ce chantier : ne pas nettoyer `build/`.
- Registre (`sources/registre.csv`, 2 lignes de plus, 15:58) : `shom_raster_marine_seine_estuaire_1m` (55 vues, 2 750 396 octets) et `_5m` (2 vues, 167 516 octets). Dans `Monde\sources\telechargements\` : dossiers présents avec `carte.tif`, `source.toml`, `controle`, `vues` ; 55 et 2 jpg, octets cumulés identiques à ceux du registre ; `shom_raster_marine_port_2000_1m` (84 vues) présent aussi.

## 6. Ce que chaque voie garde et perd
- Reprendre : garde tout ; coût = deux outils à rejouer et le MNT refait ; perd rien. À faire avant : copie du maître et du MNT.
- Repartir du gel 1 avec la fiche : refait `releve_carte` (le relevé est la seule différence au maître) ; même résultat attendu ; aucun gain d'intégrité.
- Tout refaire : perd la lecture de la carte (397 retouches, 456 sondes) si la fiche saute ; non recommandé.

## Méthode (lecture seule)
Copies dans `C:\Users\Etienne\AppData\Local\Temp\claude\5c1cbbfa39c7d54f\80d9780f-0290-4dc7-af6b-9d7d2d21d1f9\scratchpad\seine_etat\` ; scripts dans `...\scratchpad\scripts_etat\` (`analyse.py`, `releve.py`, `retouches.py`, `mnt.py`, `mnt2.py`, `fiche.py`) ; Python `Monde\.venv`. Un premier lancement a posé deux `.pyc` ignorés dans `chantiers\seine\outils\` : retirés, `git status` identique à l'arrivée. `git` en `--no-optional-locks`. Aucun outil de la chaîne lancé.

## Références
### Documents utilisés
- `.claude/taches/monde_seine_etat_maitre.md`, `.claude/agents/monde_s57.md`, `CLAUDE.md`.
- `docs/30_monde.md` : § 7.6.1, 7.6.4, 7.8.1 (étape 4, gels), « À faire » 0.29.0 (estuaire de la Seine).
- `.claude/taches/journal/monde_seine.md` (arrêt du 15/11/2026).
- `chantiers/seine/outils/monde_s57/` : `gabarit.py`, `fonds.py` (`meme_trace`, `ecarts_au_gel`, `main`, `controler`), `releve_carte.py` (`relever`, `ecrire`, `poser_sommets`) ; `config/zones/seine_estuaire.toml`, `sources/registre.csv`.
### Documents utiles
- `.claude/taches/journal/monde_seine_estuaire_plan_shom.md`, `monde_seine_estuaire_digues.md`.
- Carte du SHOM 7419 et 6683 (relecture de la carte à part).

<!-- ETDEL © 2026 — compte rendu de la tâche monde_antifer_fonds_outil (agent monde_s57) -->
# Antifer, étape 4 : outil `fonds` et relief du rectangle (agent monde_s57, 15/11/2026)
Aucun commit. Modifiés : `fonds.py` (+28 −8), `antifer.toml` (+15 −6), `registre.csv` (+1). `maitres/` intact. Travail dans `scratchpad\antifer_fonds_outil\` (clone local `depot\`, jonction `Monde\sources` → les vraies sources, à retirer par `rmdir` et non par une suppression récursive).

**1. `fonds.py`.**
- Sans Litto3D (l. 216–226) : sans clé `sources.fonds` ou sans dalle, `litto` est une grille de nan.
- Tranche ouverte (l. 379–386), sous la clé `[fonds] mesure_tranche_ouverte` (Antifer seule ; sinon Le Havre et Port 2000 changeraient). Règle : dans la tranche la plus profonde (`rang == len(bornes)`), fond = (1 − p)·triangulation + p·max(fond mesuré, borne + 0,01), avec p = clip((d − 300)/100, 0, 1) et d la distance à la sonde la plus proche (témoins compris). Fond mesuré : z avant calage, c'est-à-dire HOMONIM + `pbma_nm`. En deçà de 300 m d'une sonde, le fond reste triangulé ; au-delà de 400 m, c'est le fond mesuré borné. Après la règle s'appliquent comme avant les épaves, le recul et les fonds dragués à leur cote.
- Constantes : `MESURE_LOIN` 300 m (`# ESTIME`, moitié de l'espacement des 12 sondes de plus de 20 m : plus proche voisine en médiane 583 m) et `MESURE_FONDU` 100 m (`# ESTIME`, une maille HOMONIM).
- Aperçus : les bornes 25 et 30 ne s'ajoutent que si l'eau est plus profonde (l. 470) ; l'échelle des profils va de min(−25, fond) à max(10, sommet) (l. 507, 515).
- Bornes des tranches : prises seulement dans `carte_isobathes` (l. 341, `bornes.index`) ; `ISOBATHES` en dur ne sert qu'aux aperçus. Une tranche dont la borne manque à la table arrête l'outil (`ValueError`).

**2. Non-régression.** Ancien puis nouvel outil sur le clone (HEAD 2d970b0), sans `--ecraser`. Pour `le_havre` et `port_2000`, les 7 empreintes SHA-256 sont identiques avant et après (`mnt_maitre.tif`, `maitre.gpkg`, 5 aperçus), et les journaux sont identiques ligne à ligne. Elles sont aussi identiques aux fichiers du dépôt : MNT F7429601… et 74E01947…, maîtres 69C0E8B4… et 1CD8C048…. `git status` du chantier ne montre aucune modification de `maitres/`.

**3. LiDAR HD.**
- Téléchargement : `telecharger_lidar` tel quel, sur une fiche temporaire dans le clone (même nom `antifer`). Dossier `ign_lidar_hd_antifer_rectangle` : `mnt/antifer.bil` et `mns/antifer.bil`, 4 367 × 5 000 pixels, 2 × 87,3 Mo, `source.toml`.
- Fiche : `relief_large` pointe sur ce dossier, avec son commentaire.
- Registre : une ligne de plus, nombre de fichiers, octets et empreinte calculés par `outils.monde_socle.registre` (5eaac887…). Le fichier est écrit avant le contrôle final de l'outil, qui échoue sur 4 dossiers d'autres chantiers non inscrits (`ign_lidar_hd_seine_estuaire`, `ign_rge_alti`, `shom_raster_marine_seine_estuaire_1m/5m`) : défaut antérieur, laissé tel quel.
- Contrôles :
  - `mosaique` lit le dossier : 37,9 % du rectangle a une valeur, la mer étant sans donnée ;
  - terres du rectangle (730 ha) couvertes à 100 % ; aucune maille de terre sans relief ; hors du patch, minimum −3,0 m NM, aucune maille sous −15 m ;
  - passages Nord et Sud : de −0,7 à 112,0 m et de 0,8 à 112,6 m ;
  - écart au LiDAR du gel 1 sur sa boîte, MNT à 1 m : médiane 0,6 mm, 99 % sous 5 cm. 0,03 % des mailles dépassent 0,5 m, au plus 17 m, dans les fronts de falaise (deux rééchantillonnages du service) ;
  - quelques pixels à −999,9 dans les deux extraits : filtrés pour `relief_large` (l. 237), pas pour `relief`.
- Squelette (`squelette antifer` sans `--ecraser`, sur le clone, maître de même SHA-256 que le chantier : C4B40D9A…) : tous les contrôles `ok`. Empreintes identiques au compte rendu `monde_antifer_cale.md` : COALNE_L 408d447d…, SLCONS_L 85a97c4d…, SLCONS_A 8cdcf612…, LNDARE_A 4bfe068e…, ids acfb6c25…, maître feca2d7c…. Le lancer sur le maître du chantier m'a été refusé, d'où le clone.

**4. Essai sur Antifer** (clone). Il s'arrête d'abord sur `KeyError 'fermetures'` (`[fonds]` sans `fermetures`). Avec `fermetures = []` dans la copie, `sources` et `composer` passent sans Litto3D (« toute maille a une valeur »), puis il s'arrête à `chenaux` : couche `carte_chenaux` absente. Il attend le relevé au maître (`carte_tranches`, `carte_isobathes`, `carte_chenaux`, `carte_sondes`), puis `fermetures` et `[profils]` dans la fiche. Rien n'a été écrit.
- Règle essayée avec un relevé fictif (toute l'eau en tranche « plus de 20 », les 12 sondes) : à plus de 400 m des sondes, écart nul au fond mesuré borné ; à moins de 300 m, écart nul à la triangulation ; fond aux sondes inchangé ; minimum 20,01. Fond loin des sondes : médiane 21,4 m et maximum 32,4 m, contre 20,01 m triangulé.

**Douteux, non vérifié** :
- marche possible au pied de l'isobathe 20, là où HOMONIM y est plus profond que 20 m ;
- 6 745 mailles d'eau sans mesure (interpolées) dans le patch ;
- aperçus d'Antifer non regardés ;
- `relief` (gel 1) garde ses −999,9 non filtrés.

**Pour `docs/30_monde.md` § 7.6.4** : clé `[fonds] mesure_tranche_ouverte` et sa règle ; Litto3D facultatif ; relief hors du patch par un LiDAR HD des terres du rectangle (`relief_large`) quand le RGE ALTI est faux.

## Références
Documents utilisés : `.claude/taches/monde_antifer_fonds_outil.md` ; `.claude/agents/monde_s57.md` ; `journal/monde_antifer_fonds_preparation.md`, `monde_antifer_cale.md` ; `docs/30_monde.md` § 7.4.2, 7.6.4, 7.8.1 (étape 4, Gels) ; `outils/monde_s57/fonds.py`, `telecharger_lidar.py`, `squelette.py`, `outils/monde_socle/registre.py` ; `config/zones/antifer.toml`.
Documents utiles : `config/zones/port_2000.toml` (`[fonds]`) ; journaux `monde_port_2000_fonds.md`, `monde_antifer_fiche_sources.md` ; IGN, LiDAR HD (Géoplateforme, Licence Ouverte 2.0) ; SHOM HOMONIM 2015.

## Relecture de l'agent principal (15/11/2026)
- **Diff de `fonds.py` lu** (+28 / −8) : Litto3D facultatif, fond mesuré de la tranche ouverte sous la clé `[fonds].mesure_tranche_ouverte` (Antifer seule), échelle des aperçus. Fiche : `relief_large` sur le LiDAR HD du rectangle, table `[fonds]` avec la clé. Registre : une ligne.
- **Rejoué par moi** : `squelette antifer` sans `--ecraser` sur le maître du chantier : tous les contrôles `ok`, 50 identifiants, 1 cale, aucun ouvrage sous la PM du coefficient 95 (l'agent s'était vu refuser ce lancement et l'avait fait sur son clone). `maitres/` intact pour git. Dossier `ign_lidar_hd_antifer_rectangle` présent.
- **Jonction retirée** : l'agent avait posé dans son dossier de travail une jonction `...\antifer_fonds_outil\Monde\sources` vers les vraies sources ; une suppression récursive du dossier de travail aurait pu les vider. Retirée par `rmdir` seul (le lien, pas la cible) ; `Monde\sources` vérifié intact (5 entrées avant et après). **Consigne pour les tâches suivantes : aucune jonction ni lien vers `Monde\sources`.**
- **Non revérifié par moi** : les sept empreintes de la non-régression de `fonds` sur `le_havre` et `port_2000`, l'écart entre les deux LiDAR, l'essai de la règle sur un relevé fictif.
- **À surveiller à la chaîne complète** : marche possible au pied de l'isobathe 20 là où HOMONIM est plus profond ; 6 745 mailles d'eau sans fond mesuré ; pixels à −999,9 du LiDAR du gel 1.

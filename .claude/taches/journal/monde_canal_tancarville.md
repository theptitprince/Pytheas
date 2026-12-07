<!-- ETDEL © 2026 — compte rendu de la tâche monde_canal_tancarville (agent monde_socle) -->
# Canal de Tancarville en eau dans la base (question 69), 24/11/2026

**En bref.** Le canal est en eau dans `base` : 217,90 ha d'un seul tenant, avec un fond `# ESTIME` à −7,89 m NM. L'écluse Sud est au plan d'eau, avec la porte HBF-PORTE-0006. XX3SEINE passe en édition 10. Tout le reste garde ses octets. Commit **f24bfc6** sur `chantier/3D`, non poussé. La chaîne du monde n'est pas lancée, et `build\monde` n'est pas touché.

## Ce qui est fait
- **Eau du canal (base).** Le canal est un bief de `base.toml`, `biefs."relation/1742700"`, sur le même mécanisme que le canal de Caen à la mer. Il est hors de `[seine]` et hors de la marée du fleuve.
  - La surface OSM entière est gardée : 217,90 ha sur 217,92, en un morceau. L'ouverture de 50 m n'en coupe rien.
  - Les berges sont en côte (COALNE).
  - Choix : une clé `plan = "HBF-PLANS-0001"` sur le bief. Avec elle, `maree_cours_eau.py` et son contrôle ne créent pas de plan `bief-…`, sinon le canal aurait été dans deux plans (2 lignes chacun).
  - `base_terre.controler` admet désormais une eau isolée si elle est un bief. Le canal est séparé de la Seine par ses écluses, qui restent à terre.
  - `region_manche.toml` : le commentaire de `[seine]` renvoie au bief. La liste `eau` n'est pas changée.
- **Niveau.** 3,235 m IGN69 : c'est la PM95 de François Ier (3,15 m NM) moins 0,50, plus le NM du Havre en IGN69 (0,585 m). Ce niveau ne sert qu'au fond et à la sonde ; le plan suit la PM du jour.
- **Fond retenu et sa source : −7,89 à −7,87 m NM (3 492 mailles), `# ESTIME`.**
  - Aucun mouillage publié n'a été trouvé, nulle part :
    - le Guide du port du Havre 2016 ne donne que la longueur et la largeur des écluses (p. 24) ;
    - la carte 04-LeHavre-Caen ne couvre pas le canal ;
    - la Pub 191 n'est pas sur le disque ;
    - aucun site ouvert ne le donne.
  - Le plan du port du SHOM (RasterMarine) teint le canal dans la tranche de 0 à 5 m, sans mention, de la même teinte (199, 221, 242) que le bassin de Lancement, où la mention est « 3,0 m ».
  - Méthode : le fond du MNT maître de `havre_bassins` à la jonction (−7,89 m NM) est prolongé à plat. Le mouillage vaut donc 10,54 m, et il n'y a pas de marche avec le bassin.
  - Au zéro du Havre (−4,375 m IGN69), la sonde vaut 2,93 m ; la carte dit 3,0 m.
  - C'est la question 70 de `docs/30_monde.md`.
- **Écluse Sud.** Sa chambre (way/82884771, 4 917 m²) est à 6,12 m du bout du bras du canal.
  - Elle est jointe au `prolongement` de HBF-PLANS-0001 par sa porte amont (way/764608413), avec la moitié Ouest de sa porte aval. Le prolongement passe à 219,79 ha, 641 sommets, un anneau.
  - Porte **HBF-PORTE-0006**, `entre = ["HBF-PLANS-0001", "mer"]`. Son segment est l'axe de la porte aval way/82884775 (24,06 m), construit comme celui de 0005.
  - Son milieu est dans le couloir de la Seine (436 m de l'axe pour une demi-largeur de 518 m), à 3,0 m de l'eau OSM du fleuve.
  - Le Guide nomme la Sud « nouvelle écluse » (190 × 23 m) et la Nord « ancienne » ; c'est noté sur 0005.

## Cellules et tuiles changées
- **XX3SEINE** (base) : édition 9 → **10**. SHA-256 6d975d55… → 3a9e5d36…
- **CATALOG.031** : 03473f82… → 47a4caa2…
- **Maître et MNT de `base`** :
  - maître.gpkg 82277cca… → ddad4d24… ;
  - MNT 2fd2952d… → **72d74185…**, empreinte reportée dans la fiche.
- **Fenêtres sans changement** : `base_seine_aval` a été refaite (terre et MNT) : mêmes octets, maître 5d6f7902…, MNT d3452c26…. Son rectangle commence à x = 631 000, le canal finit vers 630 000. Toutes les autres fenêtres ont les mêmes octets avant et après (maîtres, MNT et cellules : 101 fichiers comparés, seules les 4 lignes ci-dessus diffèrent).
- **Tuiles** : aucune n'est refaite ici. Celles qui doivent changer à la chaîne sont les tuiles de 13 et 11 du canal (13/4100 à 4106 et leurs parentes) et 9/256/174.
- **Deux passes** :
  - `base_terre` puis `base_fonds` : mêmes octets (maître et MNT) ;
  - `derives` puis `exporteur`, deux fois : mêmes octets dans tout `ENC_ROOT`.

## Contrôles
- Grille de 25 m :
  - les 3 492 mailles dont le centre est dans la surface OSM sont toutes en eau ;
  - leur fond est de −7,891 à −7,870 m NM, sous le plan (+2,65 m NM) ;
  - aucune n'est à la PM95 (+3,16 à +3,18).
- Plans d'eau :
  - 10 portes, et chaque id cité dans `entre` existe ;
  - les 6 plans « ecluse » atteignent une porte « mer » (0001, 0005, 0006, PDM-0001, PDM-0003) ;
  - aucun recouvrement entre les 7 surfaces (zones et prolongement) ;
  - les segments de 0005 et 0006 sont sur le bord du prolongement.
- Dérivés : le canal est un plan plat, sonde 2,93 m. Tous les contrôles de `derives` et de l'exporteur passent.

## Pas vérifié
- **Recette par zone** : `recette --zone base` s'arrête (KeyError `niveaux`). Elle ne lit que l'ancien découpage, et la base n'y est que par `recette --monde`, donc par la chaîne de l'orchestrateur.
- **Le mouillage est estimé, sans doute du côté non sûr** : 10,5 m d'eau pour un canal CEMT Va.
- **Le RGE ALTI porte la surface du canal à −2,76 m IGN69**, 6 m sous la cote de la règle. L'écart n'est pas expliqué.
- **Les chambres des deux écluses restent à terre dans la base**, plus étroites que la maille. Les portes 0005 et 0006 sont donc à terre dans la grille physique.
- **Le changement de `maree_cours_eau.py` n'a pas été lancé** (il faut le monde). Les mâts de 0006 n'ont pas été relevés. Ni la 3D ni la cellule n'ont été vues à l'ECDIS.
- Scripts du scratchpad : `ecluse_sud.py`, `rge_canal.py`, `controle.py`, `carte.py`.

## Suite : question 70 (25/11/2026, commit 9429883, depuis a3a4969)
- **Lecture la plus proche** (règle du § 7.3, « plan d'eau sans lecture ») : c'est la mention « 3,0m » du bassin de Lancement, dont le chiffre est vers 610 356 / 472 748, à 453 m de la surface OSM du canal. Viennent ensuite « 4,0m » du canal de Bossière, à 1 296 m, et les sondes de l'estran de François Ier, à 2 625 m. Aucune lecture sur le canal jusqu'au cadre du plan (carte.tif de RasterMarine). Le fond ne change donc pas : −7,89 m NM, sonde à 2,93 m.
- **Chambres des écluses en eau.** `base_terre.ecluses_de` prend le `prolongement` de HBF-PLANS-0001 hors de la surface OSM du canal et de son île : 5 138 et 6 643 m². Un bief qui porte `plan` est pris entier, sans l'ouverture de 50 m, qui coupait l'écluse Nord du canal de 11,8 m.
  - Résultat : 219,10 ha d'un seul tenant, 3 510 mailles (18 de plus), fond −7,89 à −7,87 m NM, toutes en plan plat dans `derives`.
  - Maille de HBF-PORTE-0005 : en eau, à −7,87 m. Maille de HBF-PORTE-0006 : dans la Seine, à +2,08 m NM, sous la PM95.
- **Octets** :
  - maître de `base` ddad4d24 → 5053f499 ;
  - MNT 72d74185 → **52276560**, empreinte reportée dans la fiche ;
  - XX3SEINE 3a9e5d36 → 14930f0d, gardée en édition 10, jamais sortie du chantier ;
  - CATALOG.031 47a4caa2 → 5186e5cb.
  - Tout le reste a les mêmes octets, `maree/fleuves.json` et `plans_eau.json` compris, après `maree_cours_eau` (relancé, non modifié).
  - Deux passes aux mêmes octets (maître, MNT, `ENC_ROOT`).
- **`docs/30_monde.md`** : la question 70 est réécrite, fermée. La question 69 est mise à jour : les portes sont dans l'eau.

## Références
Documents utilisés :
- tâche `.claude/taches/monde_canal_tancarville.md` ; journal `monde_plans_eau_havre.md` ;
- `docs/30_monde.md` : § 7.6.4, § 7.6.6, questions 48, 65, 68, 69 ;
- fiches `base.toml`, `base_caen.toml`, `base_seine_aval.toml`, `havre_bassins.toml`, `region_manche.toml` ;
- OSM, extrait Geofabrik de Haute-Normandie du 02/11/2026 : relation 1742700, way 82884771, 82884775, 764608413 ;
- HAROPA, Guide du port du Havre, juin 2016 (p. 6, 24, 39) ;
- plan du port du Havre du SHOM (RasterMarine, vues du 24/11/2026, non diffusé) ;
- SHOM, RAM 2025 ; IGN, RGE ALTI ; `maree/fleuves.json`.

Documents utiles :
- règlement particulier de police du canal de Tancarville ; avis aux navigateurs de HAROPA ; NGA Pub 191 (mouillage publié du canal) ; HAROPA ou VNF pour le niveau tenu des bassins à niveau constant.

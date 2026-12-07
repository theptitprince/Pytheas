# Tâche : balisage flottant de la base (Monde, puis interface Pytheas et Phileas)

Étude et critères : `.claude\taches\journal\monde_balisage_base_etude.md` (§ 1 à 7, Compléments C1 à C3). Décisions de l'orchestrateur général du 25/11/2026, ci-dessous. Départ au feu de « monde » seulement.

## Copies et branches
- Monde : `chantiers\balisage_base`, branche `chantier/balisage_base`, coupée de la tête de `chantier/3D` au feu de « monde ». Si les tuiles anglaises (9/253/173, 9/256/171, puis 9/257/171) entrent après la coupe : `git merge chantier/3D` avant la remise, puis derives et exporteur de base rejoués en deux passes (Q66).
- Interface : Pytheas depuis 176a7cc, Phileas depuis `main` 3f30e98, chacune dans une copie neuve ; ce diff se soumet à part à l'orchestrateur général avant la fusion.

## Décisions
- Une étape propre `monde_s57/base_balisage.py`, appelée en fin de `base_terre`, pour toute fenêtre de base présente ou future, sans geste par tuile.
- Flottants : BOYLAT, BOYCAR, BOYISD, BOYSAW, BOYSPP, LITFLT, LITVES.
- Hors des ports :
  - hors de la terre (`LNDARE`) de la base ;
  - hors de la terre et des jetées et digues d'OSM fermées à 200 m (`# ESTIME`, contrôlé sur planches) ;
  - HRBARE n'est pas employé.
- `unir()` : la base perd toujours un doublon face à un maître fin, quel que soit le rang ; la base garde les bouées des contours fins sans maître (`seine_estuaire`, `havre_bassins`).
- OSM (`osm_overpass_manche`, et `osm_overpass_etendue/zeebrugge_overpass.json` pour 2,6–2,81° E) : un flottant OSM n'est pris que s'il n'y a aucune bouée du SHOM à moins de 2 M. Pas de téléchargement.
- LITFLT et LITVES (Greenwich, Sandettie ; Varne avec sa tuile) :
  - genre `bateau_feu` côté Pytheas (`zone._genre_balise`, `GENRES_BALISES`, `bibliotheque`) ;
  - classes au gabarit et à l'exporteur ;
  - symbole ECDIS ;
  - modèle neuf simple à la banque.
  
  Sandettie d'après la Pub 114 (portée 15 M, MMSI), l'écart avec OSM listé. Coque et hauteur du foyer `# ESTIME` (Trinity House ne les donne pas) ; σ radar `# ESTIME`, méthode dite. Attributs obligatoires S-57 vérifiés avant d'écrire l'exporteur. Une vue du modèle va dans `captures\balisage_base\` : l'aspect reste à ETDEL.
- Modèles manquants : le modèle le plus proche, listé au compte rendu.
- Feux en Mo(lettre), règle générale à période donnée :
  - point 0,5 s, intervalle 0,5 s, trait 1,5 s, lus dans R0110 éd. 5.0, p. 14 (`Monde\sources\telechargements\aism_r0110\R0110.pdf`) ;
  - éclipse finale = le reste de la période ;
  - `# ESTIME` sur le seul choix du trait au minimum (3 l) ;
  - LHA rentre ; ATSO rentre si le SHOM la donne en Mo, sinon elle est écartée et listée.
- BOYSPP sans CATSPM : la catégorie OSM si la bouée est appariée, sinon valeur inconnue.
- RACON : au maître et à la cellule seulement ; `balisage.json` attend le contrat du § 7.12.1.
- Cellules : édition des 13 XX3 touchées selon le § 7.11 (SEINE, FECAM, DIEPP, SAVAL, BESIN, LBARF, VSAIR, BSOMM, FLAND, OPALE, OPSUD, HAGUE, LBERK, plus LSUSX et BEACH avec OSM). Les autres cellules et les zones gelées gardent leurs octets.

## Chaîne complète (orchestrateur général, 26/11/2026)
- Accord de principe, mais pas avant le « libre » de « monde » après la fusion de Hastings.
- Ensuite, dans cet ordre :
  1. recouper sur `chantier/3D` ;
  2. ajouter `base_hastings` aux fenêtres (16 en tout) ;
  3. prévenir « monde » et la voie Angleterre Ouest (chaîne de Wight) ;
  4. lancer.
- Franc-bord du bateau-feu : on attend l'avis d'ETDEL, rien n'est retouché à l'œil.
- Source LV 21 (National Historic Ships) citée dans le modèle et dans `radar/processus.py`.

## Vérifications avant remise
- Recette et preuve de la chaîne ; cellules relues ; comptes par classe égaux à la source, objets écartés listés.
- SHA avant et après de toutes les cellules : les zones gelées sont inchangées ; liste des cellules changées avec leur édition (pour « monde »).
- Une planche par secteur dans `captures\balisage_base\`, envoyée aussi à l'orchestrateur général ; le rayon de 200 m y est contrôlé.
- Coût avant et après avec environ 1 350 objets :
  - pas moyen du serveur ;
  - lot du radar ;
  - images/s de la vue 3D, sur une tuile de base et au Havre.
  
  En cas de gêne, proposer un filtre par distance, sans le coder.
- Lancement réel du serveur sur le monde produit.
- Compte des flottants anglais après les règles, dès que leurs tuiles sont dans `chantier/3D`.
- Interface bateau_feu accordée (Pytheas a2aafe5, Phileas 533daa1, branches `chantier/bateau_feu`). Ces branches ne se touchent plus sans le dire à l'orchestrateur général, qui les fusionne lui-même avec la distribution du monde.
  - Contrat : `"classe": "LITVES"/"LITFLT"`, `flottant` et `cible_radar` vrais, feu LIGHTS avec `support` = id ; modèle de banque avec un nœud « feu » au foyer.
  - Radar : chercher d'abord les dimensions publiées par Trinity House ; sinon les 40 × 8 × 3,2 m restent `# ESTIME`. Dimensions par classe (LITFLT bien plus petit), ou au moins le nombre de LITFLT de la base, s'il y en a.
- Dès qu'un `balisage.json` réel existe (essai sur une ou deux fenêtres) :
  - le serveur lancé sur ce monde ;
  - `rendu_s57` de bout en bout ;
  - des captures de la carte du poste instructeur et de l'ECDIS avec le symbole, dans `captures\balisage_base\` et dans la discussion ;
  - un écho radar du bateau-feu à une portée dite.

## Contraintes
Règles 9 et 10 ; aucune retouche de sortie ; données tierces ni versionnées ni publiées ; mentions de source dans « À propos ». Un téléchargement sans compte, rangé dans `sources\telechargements\<jeu>\` avec son `source.toml`, se fait sans attendre, puis se signale (nom, source, taille, licence). Calculs longs : demander à l'orchestrateur général avant de lancer une chaîne. Commits sur la branche, identité `theptitprince <36377563+theptitprince@users.noreply.github.com>` par variables d'environnement, message « Monde, travail en cours vers 0.29.0 — … », sans mention de l'outil ni Co-Authored-By ; aucun push. La branche est remise à « monde ».

## Références
- Utilisés : `.claude\taches\orchestrateur_balisage_base.md` ; `.claude\taches\journal\monde_balisage_base_etude.md` ; `docs/30_monde.md` § 7.4 à 7.12 ; IALA R0110 éd. 5.0 (2021) ; NGA Pub 114 (2026) ; pages Greenwich et Sandettie lightvessel de trinityhouse.co.uk.
- Utiles : `docs/20_instruments.md` § 6.3 ; `.claude\taches\monde_voies_regles.md`.

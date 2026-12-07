<!-- ETDEL © 2026 — compte rendu : défenses activables sur les quais accostables, étude avant de coder (lecture seule) -->
# Défenses activables sur les quais accostables — étude (17/11/2026)

Lecture seule de `main` (Pytheas `ebd9f9d`, Phileas `24b2da3`) et de `Pytheas\monde\`. Rien de codé, rien de commité.

## 1. Ce qui existe

**Physique** (`pytheas/serveur/physique/contact.py`, agent `hydro`) :
- une défense est un segment (axe) de demi-épaisseur saillie/2. Ressort linéaire équivalent en énergie, k = 2·E_nom/δ_nom², ζ = 0,15, μ = 0,2. Valeurs par défaut sans fiche : 400 kJ et δ_nom = 0,7 × saillie, toutes ESTIME (l. 72-91, 360-378) ;
- raideur bornée à m·(2π/2 s)² (l. 255-264) ;
- normale de la défense : il faut une terre, un ouvrage fermé ou la ligne exacte d'un quai derrière elle, sinon `ValueError` et la zone ne se charge pas (l. 344-354, 373-375) ;
- quai nu : contact de pénalité (l. 404-426).

**Figeage** (`pytheas/serveur/contacts.py`) :
- quai nu au-delà de 0,4 m/s (l. 55-58) ; défense au-delà de E_nom (l. 141-149) ;
- appuis suivis par le **nom** de la défense (l. 233-246) : deux défenses générées doivent avoir des noms distincts ;
- la note `j6a_contacts_accostage.md` § 3 dit encore 0,05 m/s : périmée (agent principal).

**Zone d'essai** (`monde\essai\zone.toml`, l. 819 et suivantes) :
- 37 défenses de 3 m le long du quai, saillie 1 m, 400 kJ / 0,7 m (150 kJ au Poste 2) ;
- produites par `pytheas/outils/zone_essai.py` (l. 313-327, 561-578) ; fiche lue par `bibliotheque.py` (l. 150, 317-319, 1333-1349) et `zone.py` (`_ouvrage`, l. 882-891).

**Zones du monde** (`le_havre`, `port_2000`) :
- `zone.py` `_quais_monde` (l. 798-824) prend les traits SLCONS de CATSLC 6, 15 et 16 en quais **nus**, sans saillie ni défense, absents du message « zone » (l. 349-354, 795) ;
- relevé fait ici (longueurs approchées) : Le Havre, 6 quais (≈ 1,6 km, tous sans OBJNAM) ; Port 2000, 26 quais (≈ 13,5 km) ;
- `obstacles.json` : épaves et obstructions seulement ;
- les cellules portent des postes **BERTHS** (points) : 5 au Havre, 56 à Port 2000. 3 et 41 d'entre eux sont à 19 m environ d'une face de quai CATSLC 6. Les autres sont près d'ouvrages qui ne sont pas des contacts ;
- les postes sont dessinés sur la carte de l'instructeur (`rendu_s57.py` l. 82, 147), mais **aucun n'est lu par la physique** ;
- aucun SLCONS CATSLC 14 (« fender », S-57) n'est livré ;
- **décor 3D** : défenses collées par tuile à moins de 20 m d'un poste (doc 30 § 7.8.1, étape 10). On trouve le matériau `mobilier_defense` dans les 14 `remarquables/mobilier_*.glb` de Port 2000 et dans 1 sur 3 au Havre. Ce sont des maillages fusionnés, sans position lisible, qui ne sont **pas** dans la physique.

**Couche de séance** : rien de codé (aucune occurrence `seance/` dans Pytheas ni dans Phileas) ; doc 50 § 10.2 et doc 30 § 7.12.4 seulement.

**Vue 3D** :
- zone d'essai : `decor_zone.gd` l. 485-497 dessine les défenses du décor en boîtes noires. Une défense de la physique s'y voit donc ;
- zones du monde : les quais viennent de `ouvrages.glb`, les défenses du décor de `mobilier_*.glb`. La physique et la vue n'y sont pas liées.

**Trafic** : l'état « à quai » n'est pas codé. Je n'ai pas vérifié dans le code si les navires de trafic sont soumis aux contacts avec les ouvrages.

## 2. Valeurs publiées

Ce que je n'ai pas pu lire est écrit « non trouvé ». Les catalogues des défenses classiques sont en PDF, et l'outil de lecture ne les rend pas en texte : un seul PDF Trelleborg a été récupéré, illisible, puis effacé.

| Type | Écrasement nominal | Énergie / réaction publiées | Source |
|---|---|---|---|
| Cône (Trelleborg SCN) | 72 % (75 % max.) | SCN 900 : 393 kNm, 845 kN ; table complète non trouvée | catalogue Fentek, copie Scribd (extrait de recherche, source secondaire) |
| Cône (Shibata SPC) | 70 % (74 % max.) | table non trouvée | fiche produit SPC de ShibataFenderTeam (extrait de recherche) |
| Cellule (Shibata CSS) | 52,5 % (55 % max.) | table non trouvée | fiche produit CSS de ShibataFenderTeam (extrait de recherche) |
| Cylindrique, arc | non trouvé | non trouvé | — |
| Défense à flambement (cône, cylindre) | réaction au maximum à 35 % puis à 70 % ; 30 % de l'énergie au premier palier ; tolérances −10 % sur E, +10 % sur R | — | CROW-CUR Richtlijn 7:2024, « Fender systems », fig. 3-29 (page HTML) |
| Pneumatique Yokohama, 50 kPa | GEA à 60 % ± 5 % (extrait de recherche, ISO 17357-1 non lue) | 1000×1500 : 32 kJ / 182 kN ; 1500×3000 : 153 / 579 ; 2000×3500 : 308 / 875 ; 2500×4000 : 663 / 1381 ; 3300×6500 : 1814 / 3015 ; 4500×9000 : 4752 / 5747 | page « Floating Fenders » de Yokohama (tableau 50 kPa) |
| Pneumatique Yokohama, 80 kPa | idem | 1000×1500 : 45 / 239 ; 2000×3500 : 430 / 1150 ; 3300×6500 : 2532 / 3961 ; 4500×9000 : 6633 / 7551 | idem (tableau 80 kPa) |
| Pression sur la coque (pneumatique) | — | 122 à 146 kPa (50 kPa) ; 160 à 192 kPa (80 kPa) | idem |
| Règles de choix | — | PIANC 2002 : vitesses de Brolsma, C_M, C_E, facteur anormal 2 pour les rouliers et ferries, μ de 0,1 à 0,2, déjà cités dans la note J6a, non relus ici. PIANC WG211 (2024) remplace WG33, avec coefficients partiels, vitesses plus fortes et contacts multiples (Trelleborg, TU Delft), valeurs non lues. ROM 2.0-11 et BS 6349-4 non lus. Règle d'espacement : non trouvée | — |

**Ce que rend le modèle actuel** (ESTIME : rapports calculés ici à partir des valeurs ci-dessus, en prenant δ_nom = écrasement nominal × hauteur ou diamètre) :
- **Énergie et critère de figeage** : justes pour tous les types, puisque le ressort est calé sur E_nom.
- **Cône SCN 900** : E/(R·δ) = 393 / (845 × 0,648) = 0,72. Le ressort linéaire donne R = 2E/δ = 1 213 kN au lieu de 845 kN, soit **+44 %** en fin d'écrasement (la note J6a disait « un peu plus forte »). En début d'écrasement il est trop mou, alors que la défense réelle plafonne dès 35 % environ.
- **Pneumatique** : E/(R·δ) vaut 0,29 à 0,32 sur toutes les tailles (3300×6500 à 50 kPa : 0,30). La réaction linéaire est **−39 %** à 60 % d'écrasement et trop raide au début, car la défense réelle durcit progressivement. Une défense pneumatique ne casse pas à la GEA (bague métallique sûre près de 80 %, page Yokohama).
- **Défense flottante** : le modèle est plan et ignore le flottement, ce qui suffit pour les efforts dans le plan. La saillie vaut le diamètre (1 à 4,5 m), ce qui compte pour l'état « à quai ».
- **Point à montrer à ETDEL** : à énergie égale, une défense **fige plus tôt qu'un quai nu**. Pour l'E-Flexer (22 160 t) en approche normale pure, sans masse ajoutée ni excentricité (ESTIME) : ½·m·v² = 400 kJ donne v ≈ 0,19 m/s ; 663 kJ donne v ≈ 0,24 m/s. Le quai nu, lui, est toléré jusqu'à 0,4 m/s.

## 3. Variantes (de la plus simple à la plus fidèle)

**A. Défense continue sur une face choisie.** Chaque segment de la face devient une défense : même saillie, même E_nom, même δ_nom.
- Code : environ 20 lignes dans `contact.py`. La normale est reprise de la face, sans nouveau test d'adossement (l. 373 ferait échouer une zone du monde).
- Défaut physique : E_nom est compté par segment S-57, de longueur arbitraire, au lieu d'être compté par défense.

**B. Défenses espacées le long d'une face choisie** (recommandée). L'instructeur choisit la face, le type (donc saillie, E_nom, δ_nom, longueur du panneau) et l'espacement. Le serveur génère, au chargement, des défenses nommées « <quai>, défense k », au même modèle que la zone d'essai.
- Fichiers et propriétaires :
  - table des types, avec leurs sources : principal ;
  - génération en `contact.py` : `hydro` ;
  - index des obstacles (zone + défenses) en `champs.py` l. 413 et `uniforme.py` l. 121-123 : `environnement` ;
  - table `[[defenses]]` du scénario : `scenarios` ;
  - message de préparation dans `protocole.py` et `PROTOCOLE_RESEAU.md` : principal ; `reseau/protocole.gd` : `interface` ;
  - choix d'une face sur la carte : `instructeur`. La liste des faces (nom ou LNAM, points) doit être publiée au poste, car elle est absente du message allégé ;
  - dessin en cabine (boîtes ; cylindre posé sur l'eau pour une pneumatique) : `rendu3d`.
- Rien chez Monde.

**C. Défenses posées une à une, livrées par le monde.** Elles sont relevées comme les ducs-d'Albe (BD ORTHO, fiche) et livrées en SLCONS CATSLC 14 dans la cellule et dans un livrable du moteur (§ 7.12.1, encore à définir). L'instructeur ne fait que les activer par poste ou par quai.
- Monde (orchestrateur du monde, rien n'est décidé ici) : `monde_s57` (maître, relevé), `monde_3d` (livrable, modèle placé à la position physique, ce qui remplace les défenses du décor), `monde_recette` ;
- Pytheas : `zone.py` (principal), comme dans B.
- Option de fidélité, valable pour B comme pour C : courbe publiée R(δ) par type au lieu du ressort linéaire (`hydro`, puis `validation`). Elle ne change le calcul qu'au contact.

**Effets communs** :
- protocole : un message de préparation et une liste dans le message « zone » ou « exercice » pour les postes ;
- rejeu au bit près : gardé, car les défenses vont dans la copie du scénario et sont posées au Charger, comme la couche de séance figée pendant le chargement (§ 10.2). Sans contact, le module rend −0,0 et les empreintes ne changent pas ;
- cabine (règle 4) : une défense qui existe en physique doit se voir depuis l'aileron, et aucune ne doit se voir sans exister. À Port 2000, les défenses du décor collées par Monde ne correspondent à aucune défense physique : incohérence à trancher ;
- trafic « à quai » : collé à la face + saillie, saillie lue dans la même liste (`scenarios`).

## 4. Quai « accostable »

Aujourd'hui, rien ne le dit. Une face de contact est un SLCONS CATSLC 6, 15 ou 16 ; un poste BERTHS (point à environ 19 m de la face) n'est rattaché à aucune face, et la fiche de Monde (`[navigation].postes`) n'en livre pas le lien.

Pour le dire :
- au plus simple, côté Pytheas : une face de contact à moins de 20 m d'un BERTHS, la même règle que l'habillage de Monde. ESTIME : à Port 2000, la plupart des postes sont à 19 m, seuil d'ETDEL ou de Monde à confirmer ;
- au plus juste : Monde livre le lien poste → face (`id_support`, comme pour les marques fixes, § 7.6.3).

## 5. Choix pour ETDEL (défaut entre parenthèses)

1. Variante (B, défenses espacées sur une face choisie en préparation, rangées dans le scénario).
2. Types offerts (deux : « classique » et « Yokohama », aux tailles de la page Yokohama à 50 kPa). Pour les défenses classiques, les tables sont en PDF non lus : ETDEL fournit-il une table ou autorise-t-il la lecture d'un catalogue ? Défaut provisoire : la fiche J6a, 400 kJ / 0,7 m / saillie 1 m, ESTIME.
3. Seuil de figeage sur défense (énergie nominale, critère actuel) : la défense fige ainsi plus tôt que le quai nu toléré à 0,4 m/s.
4. Courbe (linéaire en énergie gardée, avec les écarts de réaction consignés : +44 % pour un cône, −39 % pour une pneumatique).
5. Espacement (20 à 25 m, valeurs ESTIME de la zone d'essai ; aucune règle publiée lue).
6. Quai accostable (toute face CATSLC 6, 15 ou 16 est proposable ; les postes BERTHS servent seulement à la nommer).
7. Défenses vues en cabine (oui, toujours ; les défenses du décor de Monde restent telles quelles, l'écart est signalé à l'orchestrateur du monde).
8. Activation (en préparation seulement ; pas d'activation à chaud).

**Étapes après ses choix** (une par agent, dans cet ordre) :
1. principal : table des types avec sources, format `[[defenses]]`, message de préparation, correction de la note J6a ;
2. `hydro` : génération le long d'une face, avec un essai (noms distincts, normale de la face, −0,0 sans contact) ;
3. `environnement` : index des obstacles avec les défenses du scénario ;
4. `scenarios` : lecture et enregistrement du scénario ; saillie pour le trafic « à quai » ;
5. `interface`, puis `instructeur` : protocole et choix de la face ;
6. `rendu3d` : dessin des défenses ;
7. `validation` : accostage de l'E-Flexer sur une face de Port 2000, figeage en énergie chiffré.

## Références

### Documents utilisés
- Cahier des charges : `docs/00_cadre.md` (§ 2, § 4.5), `docs/10_physique.md` (§ 5.10, question 6), `docs/30_monde.md` (§ 7.6.5, § 7.8.1, § 7.12, § 7.16), `docs/50_postes.md` (§ 10.2, À faire 0.31.0), `docs/90_organisation.md` (§ 14.1) ; note `docs/recherches/j6a_contacts_accostage.md`.
- Code de `main` cité au § 1 ; cellules et tuiles de `Pytheas\monde\le_havre` et `port_2000`.
- Yokohama Rubber, *Floating Fenders* : https://www.y-yokohama.com/global/product/mb/fenders/floating/
- CROW-CUR Richtlijn 7:2024 *Flexible Dolphins*, « Fender systems » : https://kennisbank.crow.nl/public/gastgebruiker/AFMEER/CROW-CUR_Richtlijn_7_2024_Flexible_Dolphins/Fender_systems/121002
- Teledyne CARIS, S-57 CATSLC : https://docs.teledynecaris.com/s-57/attribut/catslc.htm
- Extraits de recherche, documents non lus en entier : catalogue Fentek (copie Scribd, https://www.scribd.com/doc/305687056/Fentek-Catalogue) ; ShibataFenderTeam, fiches SPC, CSS et pneumatiques (https://www.shibata-fender.team/files/content/products/SPC-Cone-Fenders/Product_Information_SPC_Fenders.pdf, …/CSS_Fenders/Product_Information_CSS_Fenders.pdf, …/Pneumatic_Fenders/Product_Information_Pneumatic_Fenders.pdf).
- Trelleborg, *WG33 to PIANC Fender Guidelines 2024* : https://www.trelleborg.com/en/marine-and-infrastructure/media/knowledge-hub/wg33-to-pianc-fender-guidelines-2024-a-seismic-shift-in-safety-standards

### Documents utiles
- PIANC (2002), *Guidelines for the Design of Fender Systems*, WG33 ; PIANC (2024), *Fender Guidelines*, WG211.
- ISO 17357-1:2014 et ISO 17357-2:2014 (défenses pneumatiques flottantes).
- BSI, BS 6349-4:2014 *Maritime works — Code of practice for design of fendering and mooring systems* ; Puertos del Estado, ROM 2.0-11.
- Trelleborg, *Fender Systems* (PDF) : https://www.trelleborg.com/marine-and-infrastructure/-/media/marine-systems/resources/brochures/downloads/fender-systems.pdf ; ShibataFenderTeam, *Design Manual*.
- TU Delft, *Fender System Selection in PIANC WG211* : https://repository.tudelft.nl/record/uuid:7eedfaa9-08b2-4b20-b2bf-8a6dd612d05d

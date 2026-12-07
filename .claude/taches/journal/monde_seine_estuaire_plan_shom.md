<!-- ETDEL © 2026 — journal de l'agent principal : vues de la carte du SHOM sur le tronçon seine_estuaire (étape 2 de la recette) -->
# Seine, estuaire : carte du SHOM recalée (agent principal, 15/11/2026)

Vues prises dans le navigateur de l'application sur accord d'ETDEL du 15/11/2026 (« Oui, prends les vues »), par la session principale comme le veut le § 7.4.2. Rien de ce qui en vient ne sort de `Monde\sources` ; rien n'est versionné.

## Fait
- **55 vues au niveau 10** (1 m par pixel), sur la grille de Port 2000 (mêmes cases, vue de 776 × 657 pixels), plus **13 vues reprises de Port 2000** par référence à son dossier : `Monde\sources\telechargements\shom_raster_marine_seine_estuaire_1m\` (`vues\vue_01.jpg` à `vue_55.jpg`, `source.toml`, `carte.tif` : 12 200 × 2 800 pixels de 1 m, boîte Lambert Manche 603 200 à 615 400, 464 700 à 467 500, 80,2 % de la boîte).
- **2 vues au niveau 8** (5 m par pixel) pour l'Est : `shom_raster_marine_seine_estuaire_5m\` (`carte.tif` : 1 360 × 680 pixels de 5 m, boîte 611 900 à 618 700, 464 300 à 467 700, 88,9 % de la boîte).
- Assemblage par `python -m outils.monde_s57.carte_shom telechargements/<dossier>`, outil non modifié.
- Chaque vue contrôlée à la prise par la page : niveau, carte de 776 × 657 à (12, 48), fenêtre de 800 × 730, toutes les dalles chargées, puis 3 s d'attente ; les 57 sont conformes. Emprises données par la page (Lambert-93, wkid 102110).
- **Couverture du contour** : 99,2 % de la part du contour qui tombe dans la boîte à 1 m (1 696 ha sur 2 137) ; 100 % de la part qui tombe dans la boîte à 5 m (909 ha) ; les deux boîtes se recouvrent de 611 900 à 615 400.
- **Recalage** (`controle\recalage.png` de chaque dossier) : à 1 m, 36 vignettes sur les bouées No9 à No20, la balise A, Saint-Siméon et les feux de Honfleur ; la croix du balisage vectoriel du SHOM tombe sur le rond de position du symbole, à 2 m près à l'œil. À 5 m, 5 aides, à la précision du pixel. Une vignette de feu à Honfleur tombe sur un texte, non élucidée.

## Ce que le service sert (à savoir pour l'étape 4)
- Au niveau 10 : un plan net pour l'entrée du chenal de Rouen (texte gros : carte au 1:15 000 environ) et un plan plus fin encore de Honfleur et de ses abords (texte petit, isobathes 0, 2, 5, 7).
- **À l'Est de 500 700 (Lambert-93), et au Nord de la digue basse du Nord à l'Est de 497 700, le niveau 10 n'est que la carte au 1:60 000 agrandie** (traits flous, sondes énormes) : ces parties de la carte à 1 m sont un secours, pas un plan. Le dossier à 5 m les montre à une échelle honnête.
- Limites de cartes visibles dans l'assemblage (traits magenta, changement de style) : normales, ce sont celles du service.

## Lu sur la carte, à reprendre aux étapes 4, 6 et 7 (jamais diffusé)
- **Pont de Normandie : hauteur libre 52** (symbole de hauteur libre sur le tablier) ; « PYLÔNE (209) (Lts) » de chaque côté. La référence de ces hauteurs est au cartouche, non lu.
- Digue du Ratier : « Seuil / Sill (3,2) » découvrant ; balises B, C, D, D1, F2, G le long de la digue ; « Îlot reposoir, réserve naturelle ».
- Chenal : « Chenal d'accès », sondes de 5 à 9 m devant Honfleur, « Mouillage, pêche et stationnement interdits » ; à l'Est du pont, une étendue blanche à mention « Profondeur… » (non lue).
- Digue basse du Nord : dessinée en enrochement continu jusqu'à la limite du plan ; balises H, I, I1, Ru.
- Honfleur : digues Ouest et Est, Vigie (43), ancien phare (34), « km 355 ».

## Reste
- Lignes du registre (`sources/registre.csv`) pour les deux dossiers : l'outil du registre s'arrête sur une erreur ancienne (`ign_rge_alti`) ; à inscrire avec la tâche de l'étape 4.
- Lire le cartouche (zéro, référence des hauteurs) et le nota des profondeurs.
- La fiche attend ses tables `[fonds]` et `[fonds.carte]` (étape 4) ; l'outil ne connaît qu'une image par fiche : la carte à 5 m entre comme `secours`.

## Références
### Documents utilisés
- `docs/30_monde.md`, § 7.4.2 et 7.4.3 ; `outils/monde_s57/carte_shom.py`.
- `.claude/taches/journal/monde_port_2000_plan_shom.md` (méthode, grille) ; `Monde/sources/telechargements/shom_raster_marine_port_2000_1m/source.toml`.
- `config/zones/seine_estuaire.toml` (contour) ; SHOM Balisage maritime (positions de contrôle).
- Scripts : `scratchpad\seine_estuaire_vues\` (`grille.py`, `poser.py`, `recalage.py`).
### Documents utiles
- SHOM, cartes 6683, 7420 et 7419 (édition papier) pour les cartouches et les notas.
- HAROPA Port : hauteur libre du pont de Normandie et sa référence.

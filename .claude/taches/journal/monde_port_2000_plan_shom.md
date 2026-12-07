<!-- ETDEL © 2026 — journal de l'agent principal : vues du plan du SHOM à 1 m sur Port 2000 (étape 2 de la recette) -->
# Port 2000 : plan du SHOM à 1 m par pixel (agent principal, 13/11/2026)

## Fait
- 62 vues de la page de consultation du service RasterMarine d'Esri France, niveau 10 (1 m par pixel, 1:3 780), prises dans le navigateur le 13/11/2026 sur le contour C (décision d'ETDEL du 13/11/2026), au pas du pilote (vue de 776 × 657 m, recouvrement de 76 m en x et 67 m en y). Emprises données par la page (Lambert-93).
- Rangées dans `Monde\sources\telechargements\shom_raster_marine_port_2000_1m\` : `vues\vue_01.jpg` à `vue_62.jpg`, `source.toml` (boîte Lambert Manche 603 200 à 610 100, 466 600 à 471 000), `carte.tif` assemblée par `python -m outils.monde_s57.carte_shom telechargements/shom_raster_marine_port_2000_1m` : 6 900 × 4 400 pixels de 1 m, 79,8 % de la boîte couverte, **100,00 % du contour C** ; md5 `e21d7b19f54ca8b9b10cd8a16129411b`.
- Le niveau 10 couvre tout Port 2000 et l'estuaire jusqu'à la digue basse du Nord : c'est un plan, pas un agrandissement (question laissée ouverte par la préparation). Une vue prise trop tôt sort voilée (dalles en cours de chargement) : attendre que toutes les images soient chargées, plus 3 s.
- **Recalage contrôlé** sur dix aides du balisage vectoriel du SHOM (LH19, LH20, LH21, LH23, LH25, feux de la tête de digue et de la jetée de la CIM, feu de l'angle Ouest du quai, feu directionnel, feu à secteurs du renflement) : chacune tombe sur son symbole à 2 m près (`controle\recalage.png`) ; aucune couture visible sur la vue d'ensemble (`controle\ensemble.png`). Ces deux images restent dans `sources/`.
- L'ordre d'écriture des captures sur le disque n'est pas celui des prises : la correspondance vue ↔ capture a été notée lot par lot d'après la sortie du navigateur (`scratchpad\port_2000_vues\blobs.txt`).

## Ce que le plan montre, à reprendre aux étapes 4 et 6 (lu sur la carte, jamais diffusé)
- Fonds dragués : « Profondeur entretenue 15,0 m (voir nota 1) » dans le chenal et la darse, axe à 102,1° dans la darse ; zone d'évitage 15,0 m (cercle tireté) ; souilles le long du quai du Havre à 17,2 m, 16,0 m et 15,5 m ; 6,0 m au fond Est ; postes numérotés 1 à 12.
- Estran : bande au pied intérieur de la digue François Le Chevalier, large estran au Sud de la digue et dans l'estuaire (sondes soulignées), enrochement dessiné sur les deux flancs de la digue.
- Aides : LH19 Fl(4)G.15s, LH20 Fl(4)R.15s, LH21 Q.3M (cardinale Nord), LH23 Fl(2)G.6s, LH25 Fl(3)G.12s « (temp) », Oc.G.4s6M (tête de digue), Oc.R.4s6M (jetée de la CIM), Fl.R.4s3M à l'angle Ouest du quai, « Dir WRG » et « Tr radar » sur la digue, Q.WRG.14m à secteurs au renflement.
- **À établir à l'étape 6** : à l'Est, sur la rive Sud, deux feux « Oc.4s » reliés par un tireté ; la préparation n'avait trouvé aucun alignement à deux feux dans le balisage vectoriel.

## Reste
- Ligne du registre (`sources/registre.csv`) : à inscrire une fois close la tâche `monde_port_2000_fiche_sources`, qui écrit au registre en ce moment.

## Extension au bassin Nord (13/11/2026, soir) : vues non prises
- ETDEL ajoute au patch le bassin au Nord de Port 2000, jusqu'à l'écluse François Ier (Théophile Ducrocq, René Coty, bassin du Pacifique). Il y faut **17 vues de plus** au niveau 10, sur la même grille que les 62 premières (cases neuves : `scratchpad\port_2000_vues\grille_nord.json`, calculées par `grille_nord.py` sur l'eau des trois bassins élargie de 250 m).
- **Essai manqué** : le volet du navigateur de l'application était masqué. Les captures y sortent réduites (page de 800 × 730 rendue dans 800 × 600, échelle 0,78) ou rognées, et la taille de la page change d'un appel à l'autre : le mètre par pixel n'est plus garanti. Aucune de ces captures n'est gardée ; `source.toml` et `carte.tif` sont inchangés (62 vues, md5 `e21d7b19…`).
- **À reprendre volet affiché** (au moins 800 × 730), en contrôlant sur chaque capture « Screenshot size: 800x730 » et une carte de 776 × 657. La première vue après le chargement de la page sort voilée : la reprendre. Puis étendre la boîte de `source.toml` au Nord (y jusqu'à 471 700 environ), rejouer `carte_shom`, contrôler le recalage sur les feux du bassin Nord et la continuité avec les vues voisines.
- Vu au passage sur ces vues (lu sur la carte) : dans le bassin Théophile Ducrocq, zone d'évitage, profondeurs entretenues de 10,0 m, 11,0 m, 11,5 m et 14,0 m au quai des Amériques, souille de 9,0 m devant la forme 7, bouées MCN (Q.G) et MCO (Fl.R.4s), feu directionnel « Dir F.78m » sur le quai Joannes Couvert ; le sas Quinette de Rochemont et le bassin Bellot sont au Nord du môle, hors de l'extension.

## Bassin Nord : 17 vues prises, plan réassemblé (13/11/2026, soir)
- Volet du navigateur affiché par ETDEL : 17 vues au niveau 10, toutes à 800 × 730 (carte de 776 × 657), nettes ; la première vue après le chargement, voilée, a été reprise en fin de série. Rangées en `vuesue_63.jpg` à `vue_79.jpg`, emprises données par la page.
- `source.toml` : 79 vues, boîte Lambert Manche étendue à 603 200 – 610 400, 466 600 – 471 800 ; `carte.tif` réassemblée : 7 200 × 5 200 pixels de 1 m, 84,8 % de la boîte couverte, md5 `f84e587ebdbcc1617719f4c77d1f3775` (remplace `e21d7b19…`).
- **Recalage contrôlé au Nord** sur quinze positions du balisage vectoriel du SHOM (feux, bouée MCS, réservoirs, ducs-d'Albe, feu de l'écluse) : chacune sur son symbole à 3 m près (`controle
ecalage_nord.png`) ; vue d'ensemble sans couture (`controle\ensemble.png`) ; les trois bassins et l'écluse François Ier sont couverts en entier.
- Lu sur le plan, pour les étapes 4 et 6 : bassin Théophile Ducrocq, « Profondeur entretenue 14,5 m (voir nota 1) », zone d'évitage, 11,5 m, 10,0 m, 9,0 m devant la forme 7, 12,5 m au quai de l'Atlantique, 15,8 m, 13,4 m, souilles des appontements pétroliers (8,5 m, 10,0 m, 11,0 m, 12,0 m) ; bassin René Coty (« port rapide »), zone d'évitage, 13,0 m, 14,0 m au quai des Amériques ; écluse François Ier 14,5 m ; bassin du Pacifique, bouées PA2 et PA4 (Fl(2)R.6s) ; bouées MCN (Q.G), MCO (Fl.R.4s), MCS (Q.R), AW (Fl.G.2,5s) ; feux F.Vi des appontements, 2F.G et 2F.R, « Dir Oc.WRG.4s8m », « Dir F.78m24M » ; à l'Est, deux feux « Oc.G.4s » alignés (ceux notés « Oc.4s » plus haut).
- Reste : mettre à jour la ligne du registre (79 vues, boîte étendue) quand l'agent de l'extension aura fini d'y écrire.

## Vue 80 (14/11/2026)
- Une vue de plus au quai Est du bassin Bellot (sas Vétillart, bassin Vétillart), prise volet affiché à 800 × 730 : `vues\vue_80.jpg`. `carte.tif` réassemblée : 80 vues, 85,9 % de la boîte, md5 `8ba8219173b82bb59249d4a70e2ade06` ; **99,96 % du contour étendu** et 100 % du bassin Bellot élargi de 30 m. Registre à jour (80 vues), `registre` passe.

## Bassin de l'Eure : vues 81 à 84 (14/11/2026)
- ETDEL fait entrer le bassin de l'Eure en entier (14/11/2026). Quatre vues de plus au niveau 10, sur la même grille (cases (2, −2), (3, −2), (4, −2), (3, −3) : `scratchpad\port_2000_vues\grille_eure.json`), rangées en `vues\vue_81.jpg` à `vue_84.jpg`, emprises données par la page.
- **Le volet du navigateur était masqué** : la taille demandée (800 × 730) se perd d'une capture à l'autre (captures à 800 × 600, rejetées). **Parade : redemander la taille avant chaque vue** (`resize_window` 800 × 730, pose, capture) ; les quatre vues gardées sont à 800 × 730, carte de 776 × 657, nettes.
- `source.toml` : 84 vues, boîte Lambert Manche portée à y = 472 300 ; `carte.tif` réassemblée : 7 200 × 5 700 pixels de 1 m, 81,9 % de la boîte, md5 `6d82ce0bbf2e7614653379ba22e44418` (remplace `8ba82191…`) ; **100 % du bassin de l'Eure élargi de 100 m**.
- Recalage contrôlé sur les rives d'OSM (`controle\recalage_eure.png`) : quais de l'Eure, formes 4 à 6, pertuis et ponts sur le plan à 2 ou 3 m, aucune couture.
- Lu sur le plan, pour les étapes 4 et 6 : bassin de l'Eure, chenal en tireté à 4,0 m, 3,0 m au raccord avec Bellot, 2,0 m au Nord ; quais du Cameroun, de la Guinée, de New-York, de Marseille, Renaud, de Seine ; formes 4, 6 et 5 ; le « bassin fluvial » d'OSM y est nommé « Garage » (quai de l'Escault), ouvert sur l'Eure sans pont ; ponts au Nord (bassin Vauban, pontons de plaisance, quais Colbert et Frissard) et à l'Est (bassin Paul Vatine, 2,0 m) ; quai du Brésil au Nord de Bellot, postes 1 et 2.
- Reste : ligne du registre (84 vues) à mettre à jour quand l'agent de l'extension aura fini d'y écrire.

## Références
### Documents utilisés
- `docs/30_monde.md`, § 7.4.2 et 7.4.3 ; `outils/monde_s57/carte_shom.py`.
- `sources/telechargements/shom_raster_marine_le_havre_1m/source.toml` (méthode du pilote) ; `sources/telechargements/shom_balisage` (positions de contrôle).
- `.claude/taches/journal/monde_port_2000_preparation.md` (contour C).
### Documents utiles
- SHOM, carte marine du port du Havre (édition papier) pour le nota 1 des profondeurs entretenues.
- NGA, Pub 114 (feux de Port 2000).

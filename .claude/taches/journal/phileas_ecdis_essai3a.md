<!-- ETDEL © 2026 — journal : Phileas ECDIS, corrections après le troisième essai d'ETDEL, lot A -->
# Phileas ECDIS, troisième essai d'ETDEL, lot A (rapport de l'agent interface)

Chantier `chantiers/ecdis_phileas` (base 2268f34), aucun commit, aucun téléchargement. Fichiers touchés (`poste/ecdis/`) : `ecran_ecdis.gd`, `routes_ecdis.gd`, `route_ecdis.gd`, `veille_ecdis.gd`, `hud_ecdis.gd`, `capteurs_ecdis.gd`.
Serveur d'essai : chantier Pytheas `ecdis`, `essai_eflexer_petits_fonds.toml`, port libre (jamais 47300), Godot hors de l'écran, navire `propre`. Captures : `D:\CLAUDE_CODE\_SIMU\captures\ecdis\essai3\`.
Le fichier de réglages d'ETDEL (`user://ecdis.cfg`) est intact (même somme MD5 avant et après) : les essais de réglage gardé écrivent dans un fichier à part (nouvelle clé d'essai `reglages=<fichier>`).

## 4. Prédicteur au petit zoom
- **Cause** : sous le seuil, chaque silhouette du prédicteur était dessinée en double cercle.
- **Notice** : UG 5-39 dessine les silhouettes à l'échelle « regardless of range scale », donc à toute échelle.
- **Correction** : sous le seuil, plus de silhouette ; le vecteur et le vecteur courbe restent. C'est un écart voulu par ETDEL, pas la notice.
  Au passage, le seuil suit la notice (UG 3-3) : contour quand la **largeur** du navire dépasse 3 mm à l'écran, et non plus quand la longueur dépasse 6 mm.
- **Vérification** : `4_13_navire_echelles.png` (1:200 000, 1:20 000, 1:5 000).

## 5. Profondeur (côté ECDIS)
- **Cause** : l'historique lisait la sonde de l'état brut, et non celle des sources de l'ECDIS.
- **Correction** :
  - historique et valeur lus sur la même source, `_mesure` ;
  - sans sondeur en service, plus de sonde du tout.
- **Vérification** : perte du sondeur simulée à 40 s. La valeur passe en tirets rouges et l'historique s'arrête (`5_profondeur.png`).

## 6 et 16. CID en blocs
**Blocs.** 18 blocs, chacun écrit une fois : Heading, STW, Position, COG, SOG, COG and ROT, Rate of Turn, Docking, Propulsion, Relative Wind, True Wind, Wind (Both), Set and Drift, Depth, Pitch and Roll, Route Data, Leg and Turn, Date and Time.
- Les pages sont des listes de blocs.
- Contenu par défaut : celui des figures du ch. 12 ; Docking et Route selon les remarques 8 et 19.

**Échelle.** Chaque page est dessinée à l'échelle k = largeur / 250, ramenée à ce que permet la hauteur (0,8 à 2) :
- textes tracés à k × taille, nets ;
- la place qui reste va d'abord aux parties souples (règles, graphe, silhouette) ;
- puis les blocs de lignes s'étirent en hauteur, jusqu'à 1,6 (cadrans et silhouettes gardent leurs proportions) ;
- le surplus seul va aux intervalles ;
- la bande d'onglets suit la largeur.

**Flèches et source.**
- Flèches de STW et SOG : juste devant leur valeur, centrées sur la ligne.
- « Log » de SOG sur la ligne du titre, comme les autres groupes. Le libellé gris « Source » est retiré.

**CID Page Settings** (fin de la liste du bouton CID) :
- page ;
- ses blocs dans l'ordre, un bouton chacun ;
- Up, Down, Remove ;
- liste des blocs absents et Add ;
- Reset.

Les changements s'appliquent aussitôt et se gardent dans `ecdis.cfg` (clé `cid_pages`). À la lecture, les blocs inconnus et les doublons sont écartés.
Notice (UG 12-1) : les pages s'y composent au CID Designer de l'outil de configuration. Ici, c'est l'opérateur qui les compose : écart voulu par ETDEL.

**Vérification.**
- Les cinq pages à 336 px (`pages_336.png`), à 250 px (`pages_etroit.png`) et sur un grand écran (`pages_grand.png`).
- Menu rejoué par événements :
  - retrait de STW, Heading descendu deux fois, Propulsion ajoutée ;
  - relance : réglage gardé (`blocs=position,cog,hdg,sog,date_time,propulsion`) ;
  - Reset ;
  - captures `16_*`.

## 7. Fenêtre Docking
- Silhouette et trois cases de vitesse avec leurs flèches, rien d'autre : ni HDG, ni COG, ni ROT, ni libellés, ni SOG Source.
- **Vérification** : `fenetre_docking_hud_rudder.png`.

## 8. Page Docking
- HDG, COG/ROT, silhouette sans libellés, Propulsion, POS, date.
- **Propulsion**, une colonne par ligne d'arbre (Port, Stbd) :
  - Pitch (pas variable), RPM, Power ;
  - Rudder, l'angle de chaque safran ;
  - une jauge P/S en % par propulseur latéral (Bow Thr 1 à 3 sur l'E-Flexer).
- Sources :
  - safrans : la mesure RSA, comme le HUD Rudder ;
  - pas, régime, puissance et propulseurs : l'état publié (`regimes`, `pas`, `puissances`, `propulseurs[].reel`), comme le conning, faute de phrases RPM et TRD.

  Tirets s'il manque une valeur.
- **Vérification** : `pages_336.png` (2e page).

## 9. Case de route de l'Upper Toolbar
- Un clic, gauche ou droit, avec ou sans route chargée, ouvre le menu Monitor Route, Route ETA, Select Route, Edit Route.
- Select Route ouvre la liste des routes valides, avec Unload.
- **Vérification** : `9_menu_route`, `9_select_route`, `9_monitor_route`.

## 10. Fenêtres bloquées en hauteur
- **Cause** : la borne haute valait le bas de l'Upper Toolbar sur toute la largeur. Or la barre est compacte, calée à droite, et la carte monte jusqu'en haut à sa gauche (bande large sur un grand écran). Une fenêtre ou un HUD posé là s'arrêtait 36 px sous le haut, sous rien.
- **Correction** (`_borner`) : la borne est le bas de la barre au droit de celle-ci, le haut de l'écran ailleurs.
- **Vérification** :
  - Docking tirée vers le haut sous la barre : y = 36, barre de titre au ras de la barre (`10_docking_bas_toolbar`) ;
  - tirée à gauche puis en haut : y = 0 (`10_docking_hors_toolbar`) ;
  - HUD True Wind : y = 36 (`10_hud_en_haut`).
- **Limite** : sous la barre, le bornage était déjà au ras dans mes essais. Si ETDEL voit encore un écart sous la barre, il faudra sa capture.

## 11. HUD Rudder
- Un seul HUD Rudder : un indicateur par safran, Port à gauche et Stbd à droite sur l'E-Flexer, d'après les angles RSA.
- Port Rudder et Starboard Rudder sont retirés de la liste ; une clé ancienne est ignorée sans erreur.
- **Vérification** : `fenetre_docking_hud_rudder.png` ; tous les HUD ouverts ensemble, 0 erreur.

## 12. Mode des vecteurs bloqué à T
- **Cause** : « T Vector » n'était qu'un texte dessiné, sans zone de clic. Rien à voir avec `_vecteur_force`.
- **Correction** (UG 3-17, 3-18) : c'est maintenant un bouton :
  - clic gauche : T ⇄ R ;
  - clic droit : liste True / Relative ;
  - en R, le navire propre n'a plus de vecteur, et les cibles AIS activées ont leur vecteur relatif (leur vitesse fond moins celle du navire) ;
  - réglage gardé.
- **Vérification** : clic (`vecteurs=R`), liste puis True (`vecteurs=T`) ; captures `12_r_vector`, `12_liste_vecteurs`.

## 13 et 17. Rectangle rose bordé jaune et rouge, forme en gélule
**Ce que c'était.** La région de sécurité du Look-Ahead (Chart Dangers), avec ses deux surlignages par défaut, comme le veut la notice (UG 4-76) :
- fond rouge transparent et trait rouge : Highlight Safety Contour ;
- trait jaune : Highlight NAV Hazards.

**Ce qui restait derrière le navire.**
1. La région n'était redessinée qu'à chaque recherche, toutes les 30 s, comme le dit la notice (« redrawn every 30 seconds »).
2. Chaque objet listé était encadré en permanence, en rouge ou en jaune. Ce cadre, la partie de l'objet prise dans la région de la dernière recherche, restait en place jusqu'à 120 s.

**Corrections.**
- La région est dessinée sur le navire à chaque image ; la recherche garde sa période.
- Seul l'objet choisi dans la liste est encadré (UG 4-73 : « highlighted » à la sélection).

**Gélule.** C'était le contour à l'échelle d'un navire large de moins de 3 mm à l'écran. La notice met alors le double cercle (UG 3-3), avec la ligne de travers (minimised symbol), qui manquait et est ajoutée.

**Ligne noire.** C'est la ligne de foi, noire en Day Bright (UG 3-4).

**Tirets orange.** Non reproduits. Probablement le vecteur courbe du prédicteur, ou un EBL (orange tireté), décalé de la ligne de foi par la dérive.

**Réglage pour ne pas l'afficher (17).** Il existe déjà, là où la notice le range : Main Menu → Charts → Chart Dangers → Local Display. Décocher Show Safety Region, Highlight Safety Contour et Highlight NAV Hazards. C'est un réglage d'affichage seul : la recherche et les alarmes continuent. Rien d'ajouté.

**Vérification** : `13_lookahead_suit.png` (8, 33 et 53 s : la région suit le navire, plus de cadre laissé).

## 19. Page Route : grandeurs de route et cap au prochain point
- **Bloc Leg and Turn** : les grandeurs de l'onglet Leg & Turn de Monitor Route que Route Data n'affiche pas déjà :
  - Turn Radius, Plan ROT, Planned SPD, Present SPD, Required ROT ;
  - ETA, Time Zone, Next Leg BRG, Next Leg DIST.

  Les valeurs sont celles du suivi (`valeurs_branche()`, commune au panneau et au CID). Tirets sans route surveillée.
- **Cap au prochain point** : BTW (« bearing to next waypoint », UG 12-8) était déjà sur la page.
- **Distance** : ajout de « To WPT DIST », distance loxodromique depuis la position de l'ECDIS (sources choisies, estime comprise), calculée par le suivi (`dist_directe`). XTD (Cross Track Distance) y était déjà.
- Le panneau Route Info n'a ni BTW ni distance dans la notice (UG 8-31) : rien d'ajouté.
- **Vérification** : `pages_336.png` (4e page), `cid_fenetres.png`. Valeurs avec route surveillée non rejouées : même code que le panneau Monitor Route.

## Vérifications d'ensemble
- Import Godot : 0 erreur.
- Environ 30 lancements en rôle `ecdis` : 0 « SCRIPT ERROR ».
- Toutes les fonctions du Main Menu, tous les HUD, les fenêtres du CID et tous les gestes ci-dessus rejoués par événements d'entrée simulés.
- Godot jamais à l'écran ; seuls mes serveurs d'essai ont été arrêtés.

## Questions (avec leur défaut)
1. **Échelle des blocs** : référence 250 px, k de 0,8 à 2, étirement des lignes jusqu'à 1,6 (ESTIME). Défaut : ainsi.
2. **Leg and Turn sans les doublons de Route Data** (Leg Bearing, DWOL, TWOL). Défaut : sans doublon.
3. **Libellé « To WPT DIST »**, faute de libellé dans la notice. Défaut : ainsi.
4. **Région du Look-Ahead dessinée à chaque image**, au lieu de toutes les 30 s. Défaut : à chaque image (demande d'ETDEL).
5. **Cadre des dangers** : seulement l'objet choisi (notice), plus de cadre permanent. Défaut : ainsi.
6. **Ligne de travers** : 10 mm, la longueur par défaut et minimale de la notice (UG 3-2) ; le réglage qui l'allonge (Display Settings) n'est pas fait. Défaut : ainsi.
7. **Propulsion** : pas, régime, puissance et propulseurs lus sur l'état publié, faute de phrases RPM et TRD ; safrans sur la phrase RSA. Défaut : ainsi jusqu'à ces phrases.
10. **Page trop chargée** : derniers blocs masqués, avec une ligne « ▼ n more (CID Page Settings) », plutôt qu'un défilement. Défaut : ainsi.
8. **Vector Mode** : pas de mode Trails sur cet ECDIS sans radar, donc pas de texte orange ni de retour à 30 s (UG 3-18). Défaut : ainsi.
9. **Remarque 10** : si un écart reste sous la barre elle-même, il faut une capture d'ETDEL. Défaut : correction de la bande sans barre seulement.

## Pour l'agent principal
- `docs/20_instruments.md`, question 55 :
  - case de route : un clic ouvre Monitor Route, Route ETA, Select Route, Edit Route (remarque 9) ;
  - Select Route : liste et Unload.
- Question 56 :
  - Rudder unique, un indicateur par safran ;
  - Docking sans libellés ni SOG Source ;
  - page Docking avec Propulsion ;
  - pages composées par l'opérateur (CID Page Settings, écart au CID Designer) ;
  - Leg and Turn et To WPT DIST sur la page Route.
- Questions 1 à 9 ci-dessus à reporter.
- `souris_essai_ecdis.gd` reste un outil d'essai. La clé `reglages=` n'est lue qu'avec `--ecdis-essai`.

## Corrections après relecture
Même chantier, aucun commit. Serveur d'essai sur un port libre, Godot hors de l'écran. Fichier de réglages d'ETDEL intact (même MD5).

1. **Prédicteur** : code inchangé. Le rapport dit maintenant que le retrait des silhouettes est un écart voulu par ETDEL : la notice (UG 5-39) les dessine à toute échelle.
2. **Safrans du bloc Propulsion**
   - Cause : ils lisaient l'état publié, alors que la phrase RSA existe et que le HUD Rudder la lit.
   - Correction : une seule fonction, `_barres_rsa()`, sert au HUD et au bloc (règle 4). Pas, régime, puissance et propulseurs restent sur l'état publié, faute de RPM et TRD.
   - Vérification : `r2_r4_docking_travers.png`.
3. **Page trop chargée**
   - Cause : à k = 0,8, une page chargée sortait sous le panneau.
   - Correction : les derniers blocs qui ne tiennent pas sont masqués, et une ligne « ▼ n more (CID Page Settings) » le dit en bas. C'est le plus simple et le plus propre : pas d'état de défilement ni de geste à gérer sur une toile dessinée, et la page se recompose là où on la règle.
   - Vérification : écran de 1366 × 768, page Route. Propulsion ajoutée par le menu : elle est masquée et la ligne s'affiche (`r3_route_768.png`).
4. **Ligne de travers** : 10 mm, la longueur par défaut et minimale de la notice (UG 3-2). L'ESTIME est retiré (`r2_r4_docking_travers.png`).
5. **Fenêtres de routes à la réouverture**
   - Cause : `_garder_dans_ecran` gardait l'ancienne borne (`H_HAUT`, x au-delà du panneau).
   - Correction : elle passe par `_borner`, le bornage commun des fenêtres.
   - Vérification : Monitor Route tirée à x = 0, fermée par X, rouverte par la case de route : toujours à x = 0 (avant : repoussée au panneau).
6. **`_rect_haut`**
   - Cause : la valeur n'était mise à jour qu'au dessin des barres.
   - Correction : `_rect_barre_haute()` la calcule à la demande, depuis `LARGEURS_HAUT`, pour le bornage comme pour le dessin.
7. **Marque « jamais ouverte »**
   - Cause : la marque était la position (0, 0), désormais atteignable.
   - Correction : une méta `placee` la remplace (CID Page Settings, fenêtres de routes, liste des routes).
   - Vérification : CID Page Settings tirée au coin (0, 0), fermée, rouverte : toujours à (0, 0).
8. **Textes trop longs à l'échelle k ≠ 1**
   - Correction : un texte plus large que son rectangle (au jeu d'arrondi près) est coupé à sa place, comme à l'échelle 1 ; les autres sont placés à la main, pour que l'arrondi ne coupe pas le dernier caractère. La case de vitesse de Docking reçoit un peu de jeu.
   - Vérification : pages recapturées (`pages_336.png`). Nom de route long non rejoué : il faudrait enregistrer une route dans les routes d'ETDEL.

**Vérifications** : import Godot, 0 erreur ; lancements en rôle `ecdis`, 0 « SCRIPT ERROR » (toutes les fonctions du Main Menu, pages, gestes 3, 5 et 7).

## Références
### Documents utilisés
- Tâches `.claude/taches/phileas_ecdis_essai3a.md` et `phileas_ecdis_essai3.md` ; messages de l'agent principal (remarque 19 et réponses d'ETDEL sur les remarques 10 et 13) ; rapports `phileas_ecdis_essai1.md` et `phileas_ecdis_essai2.md`.
- Sperry Marine, *VisionMaster FT ECDIS-E User Guide* 65934012 rév. B :
  - UG 3-2 à 3-5, 3-17 et 3-18 ;
  - UG 4-72 à 4-76 ;
  - UG 5-38 et 5-39 ;
  - UG 8-31 ;
  - UG 12-1 à 12-9 et leurs figures.
- `docs/20_instruments.md` § 6.4, 6.7 et questions 53 à 56 ; `docs/recherches/ecdis_visionmaster_ft.md`.

### Documents utiles
- CEI 62288 ; CEI 61174 ; CEI 61162-1 (phrases RPM, RSA, TRD).

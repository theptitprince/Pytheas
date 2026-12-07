<!-- ETDEL © 2026 — journal : Phileas ECDIS, passe de style (VisionMaster FT simplifié) -->
# Phileas ECDIS, passe de style (rapport de l'agent interface)

Chantier `chantiers/ecdis_phileas`, branche `chantier/ecdis`, base a22a024. Aucun commit, aucun téléchargement. Godot
toujours lancé hors de l'écran (`--position 20000,20000`).

## Fichiers (tous dans `poste/ecdis/`)
- `theme_ecdis.gd` (nouveau) : le thème unique de l'écran. Il contient :
  - couleurs et tailles ;
  - toutes les boîtes des contrôles, construites une fois par palette (`construire(theme, k, …)`) ;
  - les aides de dessin des barres et du CID : `creux`, `bouton`, `case`, `onglet`, `filet`.
- `ecran_ecdis.gd` :
  - couleurs remplacées par des alias du thème ;
  - `_boite` et `_remplir_theme` supprimés ;
  - menu et fenêtres sans réglage par contrôle ;
  - Upper Toolbar, Lower Toolbar et CID redessinés ;
  - finitions de la carte.
- `routes_ecdis.gd` : page CID Route, fenêtre Steering Mode & Route Info, onglets et listes passés au thème.
- `alertes_ecdis.gd`, `veille_ecdis.gd`, `capteurs_ecdis.gd` : réglages par contrôle retirés.
- `historique_ecdis.gd` : bouton MOB au thème ; Event Marks et marque MOB antialiasées.
- `lignes_ecdis.gd` : deux traits antialiasés.
- `socle/carte_s57/` : non touché. Le rendu partagé avec l'instructeur est inchangé.

## Choix
### Thème
- Un seul thème pour tout l'écran. Des variations pour :
  - `Titre` : blanc gras ;
  - `Valeur` : verte, sans creux ;
  - `Zone` : texte de plusieurs lignes en creux ;
  - `TitreFenetre`, `BoutonTitre`, `PanneauMenu`.
- Restent dans le code, volontairement :
  - les couleurs d'état : valeur orange, cible dangereuse, bouton Errors jaune, cellule choisie ;
  - trois réglages de mise en page : barre de titre collée au corps, deux colonnes de la fiche de cible, tableau
    d'Edit Route serré.
- Dusk et Night : comme avant. Contrôles atténués par leur modulate ; listes et dialogues par le thème construit au
  facteur de la palette.

### Moins de cadres
- Plus de groupe encadré dans le CID : un filet sépare les groupes.
- Une valeur n'est en creux que si elle se saisit : champs, listes, durée du T Vector, valeurs des ERBL.
- Partout ailleurs, valeur verte posée sur le fond : CID, barres, fiche de cible, Cursor, Monitor Route, Distance Line.
- Textes de description (Alerts, Chart Dangers, Dngrs, Chart Query) : une seule zone en creux, sans bord.
- Les fenêtres ont un seul cadre : corps sombre, filet clair, barre de titre grise.
- Les onglets des fenêtres n'ont plus de cadre : onglet choisi plus clair, un filet sous la bande.

### Couleurs
Mêmes couleurs VisionMaster qu'avant (relevés de l'étape 1), avec trois changements :
- **Fond unique** : Upper Toolbar, Lower Toolbar et Main Menu prennent le fond du CID (`#382C44`). Avant :
  `#523D64`, `#382C44` et `#241926`.
- **Un seul bouton** pour tout l'écran : gris-mauve `#584E62`, arrondi de 2 px.
  - Couleur ESTIME : case gris-mauve relevée (`#706778`) assombrie, pour que le texte blanc garde 7,7:1. C'est le
    contraste des rubriques du menu d'avant.
  - Survol : `#6A6072`, texte jaune.
  - Enclenché : violet `#6E5191`, celui de la ligne du vecteur en vigueur (6,5:1). Il remplace le mauve clair du menu
    (3,4:1).
- **Vert des valeurs** : (5, 239, 3), vert relevé sur la photo Sperry à l'étape 1. Il remplace la moyenne (12, 202, 15).
  - Posé sur le fond : 8,3:1. Dans une fenêtre : 9,0:1.
  - L'ancien vert dans son creux : 7,1:1.
  - Il compense le retrait des creux.
- Aucun dégradé, relief ni ombre. Les filets clair et sombre des boutons d'avant sont retirés.

### Tailles
- Trois tailles de texte :
  - 11 : unités, sources, graduations, barres ;
  - 13 : libellés, valeurs, boutons des fenêtres ;
  - 18 : cap et COG du CID.
- Une seule exception : la mention « Positive is Starboard Up » en 10, sinon coupée dans une demi-largeur de
  panneau.
- Une hauteur de ligne de 22 px (28 pour la grande valeur), une marge de 8 px, un espace de 4 px.
- Cibles tactiles : hauteurs inchangées.
  - Barres : 36 et 40 px.
  - Rubriques du Main Menu : 21 px avant, 22 px aujourd'hui.

### CID
- Groupes de hauteur fixe, posés du haut au bas du panneau :
  - la hauteur libre va d'abord aux règles de cap (24 px au plus) et au graphe de profondeur (120 px au plus) ;
  - le reste se partage également entre les intervalles, chacun marqué d'un filet en son milieu ;
  - date et heure touchent le bas.
- Rien n'est étiré à vide, mais à 900 px de haut les intervalles du Default font environ 80 px (question 2).
- Colonnes alignées partout : libellé, valeur alignée à droite, source.
- Flèches de sens juste devant leur valeur.
- Règles de cap :
  - graduations de 1 px antialiasées, minutes en gris clair ;
  - index vert à deux pointes, qui ne barre plus les chiffres ;
  - plus de chiffre coupé au bord.
- Échelle ROT, barre XTD, silhouettes et flèches antialiasées.

### Carte
- Contour du navire propre à 1,2 px (ESTIME), au lieu de 1,5 px.
- Cercles à 48 segments.
- Antialiasage ajouté là où il manquait :
  - VRM en tirets ;
  - points de la Distance Line ;
  - pastilles et tracés de région des routes ;
  - extrémités des lignes PI ;
  - Event Marks, marque MOB.
- Barre d'échelle calée sur les pixels, donc nette.
- Le reste était déjà antialiasé : vecteurs, ligne de foi, cibles, ERBL, route, Clearing Lines.
- Symbologie S-57 inchangée.

### Day Black
- Pas ajoutée. La palette n'est pas dans le contenu validé (§ 6.7 : Day Bright, Dusk, Night).
- Aucune table S-52 DAY_BLACKBACK n'est disponible sans téléchargement.
- Le thème se construit pour les trois palettes existantes. Les captures ont donc trois palettes, pas quatre
  (question 1).

## Vérifications
- `godot --headless --import` : 0 erreur.
- Une erreur d'analyse trouvée puis corrigée : `trait` est un mot réservé de Godot 4.7, variable renommée.
- Rôle `ecdis` sur serveur réel (chantier Pytheas `ecdis`, scénario des cibles) : plus de 40 lancements du chantier,
  0 « SCRIPT ERROR ». Une fois, l'erreur de segmentation à la sortie déjà notée à l'étape 5.
- Images par seconde (RTX 3050, Compatibility, vsync coupée) :
  - méthode : a22a024 (instantané `git archive`) et le chantier, lancés en alternance sur le même serveur ;
  - limite : le PC a varié pendant l'heure d'essais (a22a024 seul est passé de 476 à 310 sur Monitor Route). La série
    des captures varie trop (±30 %) pour comparer ; seules les séries alternées comptent.

  | Vue | a22a024 | chantier |
  |---|---|---|
  | vue d'ensemble, 7 tours de 20 à 35 s | moyenne 698 | moyenne 708 |
  | Monitor Route, boîtes antialiasées, 7 tours | moyenne 413 | moyenne 369 |
  | Monitor Route, version finale, 4 tours de 35 s | moyenne 394 | moyenne 376 |

  - Vue d'ensemble : au moins autant qu'avant.
  - Monitor Route ouverte, version finale : 5 % de moins en moyenne, dans le bruit des tours (±15 %). Ce n'est pas
    démontré.
  - Pour l'alléger, l'antialiasage des boîtes est coupé : rayon de 2 px, coins nets sans frange. Les captures
    `apres_*` sont prises avec l'antialiasage, sauf `apres_ensemble_day` et `apres_fiche_cible`, refaites à la fin.

- Night : pixel le plus clair du panneau et des barres, 115 avant comme après ; Dusk, 179 avant comme après. Aucun
  blanc vif.
- Captures dans `D:\CLAUDE_CODE\_SIMU\captures\ecdis\style\`, `avant_*` (a22a024) et `apres_*`, 1 600 × 900 :
  - `ensemble_day`, `ensemble_dusk`, `ensemble_night` ;
  - `monitor_route`, `main_menu`, `chart_settings`, `fiche_cible`, `alertes` ;
  - en plus, après seulement : `page_docking`, `page_environment`, `page_route`, `page_sea`, `fenetres_cid` (Docking,
    Steering Mode & Route Info, Cursor) et `chart_query`.
- Corrigé après lecture des captures :
  - chiffres des règles coupés au bord ;
  - index qui barrait les chiffres ;
  - sources `GYR1` et `GPS1` coupées dans l'Upper Toolbar ;
  - libellés « COG (CCRP) » et « Cross Track Distance » coupés ;
  - filet et retrait inutiles des listes (Alerts) ;
  - flèches loin de leur valeur.
- Route d'essai `style_essai.json` effacée de `user://routes` après les essais.

## Écarts et limites
- Place de la fenêtre Monitor Route : comme avant, elle recouvre le haut du sous-menu Routes quand elle est plus haute
  que la place libre (UG 2-11). Non traité ici.
- HUD widgets (`hud_ecdis.gd`) : non retouchés. Ils sont semi-transparents, comme le dit la notice (UG 12-4).
- Position Details (Ownship History) : fond noir à 55 %, inchangé (fenêtre transparente de la notice).
- Écran étroit (panneau de 250 px) : non capturé. Les onglets resserrent leur jeu ; les positions en 13 tiennent de
  justesse.

## Questions (avec leur défaut)
1. **Day Black** : palette absente du contenu validé et sans table S-52 sur place. Défaut : trois palettes.
2. **Vides du CID** : la hauteur libre se partage en intervalles égaux, rien n'est étiré. Défaut : ainsi. Autre voie :
   des lignes plus hautes et des valeurs plus grandes quand le panneau est haut.
3. **Fond unique** des barres et du menu (l'Upper Toolbar n'a plus son violet plus clair). Défaut : fond unique.
4. **Vert des valeurs** (5, 239, 3), plus vif que l'ancienne moyenne. Défaut : ce vert, pour garder le contraste sans
   creux.
5. **Enclenché en violet**, rubrique choisie du Main Menu comprise (avant : mauve clair). Défaut : violet partout.

## Ce qu'ETDEL doit regarder
Rôle `ecdis` :
- les quatre pages du CID (Default, Docking, Environment, Route ; Sea aussi) à la hauteur de son écran : intervalles,
  alignements ;
- survol et appui des boutons : barres, Main Menu, fenêtres ;
- Night à la passerelle : lisibilité des valeurs vertes et des boutons ;
- les fenêtres Selected Target, Monitor Route, Chart Settings, Alerts, comparées à `avant_*` ;
- navire propre au trait fin, aux échelles 1:5 000 et 1:20 000.


## Corrections après relecture
Même chantier, sans commit, aucune fenêtre visible. Fichiers : `poste/ecdis/` seulement (`hud_ecdis.gd` en plus).

1. **Champs non saisissables** : un LineEdit en lecture seule n'a plus de creux et s'écrit en gris de libellé. Cela
   vaut pour les cellules calculées d'Edit Route, les SpinBox désactivées et Mute Length « unlimited ».
2. **Dialogues** : marge de 8 px dans le corps (capture `apres_dialogue_night`, « Select Night mode? »).
3. **Tirets d'absence et d'invalidité** : ROUGE (255, 80, 80) et `ORANGE_TEXTE` (250, 150, 70), ESTIME : teintes
   d'avant éclaircies. Rapports de contraste WCAG 2.1 :

   | | rouge sur FOND | orange sur FOND |
   |---|---|---|
   | voulu (contraste d'avant, dans le creux) | 3,4:1 | 5,7:1 |
   | obtenu | 4,0:1 | 5,9:1 |
   | Night, avant | 1,5:1 | 2,0:1 |
   | Night, après | 1,8:1 | 2,2:1 |

   - `ORANGE_TEXTE` sert aussi à la position DR invalide et aux valeurs invalides de la fiche de cible.
   - ORANGE (CURSR) reste celui de la carte.
   - Pixel le plus clair en Night toujours 115 (`apres_ensemble_night`, `apres_night_display`, `apres_night_chart`).
4. **Texte des boutons** : gris clair au repos, blanc enclenché.
   - Couleur : (215, 214, 222), ESTIME : gris des rubriques du menu relevé sur la figure UG 2-7, éclairci d'un ton.
   - Contraste sur le bouton : 5,4:1 (Lower Toolbar d'avant : 5,0:1).
   - Vaut pour les boutons dessinés des barres et pour ceux des fenêtres.
5. **Listes des OptionButton** atténuées en Dusk et Night : thème des listes posé à la création, sur les 8 sites, et
   menu d'opacité des HUD.
6. **^ et X** : marge verticale de 3 px rendue, survol compris ; texte blanc.
7. **`_theme_popups`** reconstruit seulement quand l'intensité de la palette change.
8. **Code mort retiré** : alias CHAMP, `guide_color` du Tree.

**Ajout** : clé d'essai `nuit_demandee` (ouvre le dialogue Night) pour la capture.

**Vérifications** :
- Import Godot : 0 erreur. 10 lancements en rôle `ecdis` : 0 « SCRIPT ERROR ».
- Captures `apres_*` refaites :
  - `ensemble_day`, `ensemble_night`, `dialogue_night`, `night_display`, `night_chart` ;
  - `edit_route` (cellules en lecture seule), `fenetres_cid`, `fiche_cible`.
- Panneau de 250 px (`etroit_cid_250_default`, `etroit_cid_250_route`, à 1 200 × 800) :
  - onglets du CID entiers ;
  - aucun recouvrement des valeurs longues de la page Route (« 21 Jun 2026 10:07 ») ni de Steering Mode & Route Info.

  Rien à corriger.
- Pas vérifié en image : une liste d'OptionButton ouverte en Night (il faut un clic). Le thème y est posé par le code.

## Références
### Documents utilisés
- Tâche `.claude/taches/phileas_ecdis_style.md` ; rapports `phileas_ecdis_aspect.md`, `phileas_ecdis_capteurs.md`.
- `docs/recherches/ecdis_visionmaster_ft.md` ; Sperry Marine, *VisionMaster FT ECDIS-E User Guide* 65934012 rév. B,
  UG 2-7, 2-11, 12-6 et 12-7 (contenu de la page Default).
- `docs/20_instruments.md` § 6.7 ; `docs/00_cadre.md` § 4.7.
- W3C, WCAG 2.1, § 1.4.3 et définition du rapport de contraste (calcul des contrastes ci-dessus).
### Documents utiles
- OHI S-52 (tables de couleurs, dont DAY_BLACKBACK) ; CEI 62288 (présentation des informations de navigation).

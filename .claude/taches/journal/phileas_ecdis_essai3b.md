<!-- ETDEL © 2026 — journal : Phileas ECDIS, corrections après le troisième essai d'ETDEL, lot B -->
# Phileas ECDIS, troisième essai d'ETDEL, lot B (rapport de l'agent interface)

Chantier `chantiers/ecdis_phileas` (branche `chantier/ecdis`, après c74fbdc). Aucun commit, aucun téléchargement, `poste/radar/` intact.

**Fichiers**
- Modifiés : `poste/ecdis/ecran_ecdis.gd`, `historique_ecdis.gd`, `route_ecdis.gd`.
- Nouveaux : `poste/ecdis/goto_ecdis.gd`, `recherche_ecdis.gd` et leurs `.uid`.

**Conditions d'essai**
- Serveur : celui du chantier Pytheas `ecdis`, `essai_eflexer_petits_fonds.toml`, ports 61840/61841, navire `propre`. Je l'ai arrêté à la fin.
- Godot tourne hors de l'écran (`--position 20000,20000`). Captures dans `D:\CLAUDE_CODE\_SIMU\captures\ecdis\essai3\` (`2_*`, `3_*`, `14_*`, `18_*`).
- Les données d'ETDEL ne sont pas touchées : `ecdis.cfg` a la même MD5 avant et après, `user://routes` est inchangé.
  - Nouvelle clé d'essai `routes=<dossier>` : `Route.dossier` devient une variable statique, ce qui envoie les routes des essais (schémas SAR compris) dans un dossier à part.

## 2 et 3. Mouvement de la carte (TM, Off-centre, Pan, Goto, Centre, MAX, glisser)
**Cause**
- Le bouton Motion Mode n'était qu'un libellé.
- La boîte TM était fixe, centrée, à 90 %.
- Pan passait par un mode de glisser.
- Off-centre attendait un second clic.
- Goto et MAX n'existaient pas.

**Correction (notice UG 3-16, 3-30 à 3-36)**
- **Boîte TM limits** : 90 % de la fenêtre et centrée par défaut, cachée.
  - Quand O touche un bord, le navire est replacé au bord opposé, la route du moment passant par le centre de la boîte.
- **Bouton Motion Mode**
  - Il affiche « TM », ou « TM Limits Off » en Pan, Goto, Zoom Here ou glisser.
  - Clic gauche : TM rétabli, navire au centre de la boîte (UG 3-35).
  - Clic droit : RM (grisé), TM, Show TM Limits (3 s), Reset TM Limits, Set TM Limits, Close Menu (figure UG 3-35).
    - Set TM Limits : un carré minimal suit le curseur. Un clic gauche fixe le centre, la boîte se règle ensuite au curseur, un second clic gauche la pose et met le navire en son centre.
- **Menu de la carte** : Off-centre Own Ship, Pan, Goto.., Zoom Here, Centre, Query Chart, Close Menu.
  - Off-centre agit aussitôt et se borne à la boîte TM.
  - Pan porte le point cliqué au centre et coupe les TM limits.
- **Lower Toolbar** : Centre (navire au centre de la boîte TM), MAX (navire au bord, la route passant par le centre), Goto.
- **Goto** (`goto_ecdis.gd`, figures UG 3-32 et 3-33)
  - LAT, LON, Go.
  - Locations : triées, `<New Location>` en tête.
  - Update, Delete, Create.., Rename.
  - Nom : saisi, ou `{ Auto-Generate Name }` (date et heure).
  - La fenêtre s'ouvre au-dessus du bouton Goto. Go coupe les TM limits. Les lieux sont gardés dans `ecdis.cfg` (clé `goto_lieux`).
- **Glisser** (écart demandé par ETDEL)
  - Un appui gauche sur un vide de la carte, au-delà de 4 px, fait glisser la carte comme un Pan (TM Limits Off).
  - Ces clics restent prioritaires : cible, ERBL, route, Event Mark, MOB, Select On Chart, Query, Distance Line.

**Vérification**
- Glisser puis Centre : `2_glisse`.
- Pan : `2_menu_carte`, `2_pan`.
- Goto
  - création, Go : `2_goto_fenetre`, `2_goto_cree`, `2_goto_go` ;
  - Create, nom saisi, auto, Rename, Delete : `2_goto_lieux` ;
  - lieu relu après relance.
- MAX : `2_max`.
- Off-centre, dans la boîte et borné : `2_off_centre`, `2_off_centre_borne`.
- Liste TM : `3_liste_tm`.
- Show TM Limits, puis plus rien après 4 s : `3_show_tm_fin`.
- Set TM Limits : `3_set_centre`, `3_set_taille`, `3_tm_regle`.
- Navire qui atteint le bord de la boîte réglée puis est replacé (« TM : navire replacé » dans la sortie) : `3_tm_replace`, `3_tm_replace_boite`.
- Reset, puis clic sur TM : retour au centre.

## 14. Zoom Here
**Cause** : Zoom Here centrait la carte et descendait d'une échelle prédéfinie.

**Correction**
- Un cadre en pointillés, centré sur le point cliqué et aux proportions de la fenêtre de carte, suit le curseur. Il grandit et rétrécit, et peut dépasser la fenêtre pour dézoomer.
- Clic gauche : la carte montre exactement le cadre, à l'échelle qui en découle, non arrondie. L'échelle affichée la donne telle quelle (« 1:536 »).
  - L'échelle passe en manuel ; ◄ ► reviennent ensuite aux échelles prédéfinies.
- Clic droit : annulation.
- Notice gardée (UG 3-42) :
  - le point cliqué est le centre du cadre ;
  - le cadre disparaît après 5 s sans mouvement du curseur ;
  - TM Limits Off après le zoom.

**Vérification** : `14_cadre_petit`, `14_cadre_grand`, `14_annule`, `14_cadre`, `14_zoom_applique` (1:3 000 → 1:536, cadre de 17,85 % de la fenêtre), `14_expire`.

## 18. Schémas de recherche IAMSAR
**Cause** : rien n'existait (option Supplementary Features 65900014, notice non disponible).

**Correction** (`recherche_ecdis.gd`) : bouton « Search Pattern » dans la fenêtre Man Overboard, qui ouvre la fenêtre Search Pattern.
- Expanding Square (SS), Sector Search (VS), Parallel Track (PS).
- Commence Search Point : le point MOB du moment, dérive comprise, ou à défaut le navire. Boutons « MOB Position » et « Select On Chart ».
- Réglages : First Course ; Turns (Starboard ou Port) ; Track Spacing (S) pour SS et PS ; Radius pour VS ; Legs pour SS ; Area Width et Area Length pour PS. En bas, nombre de branches et longueur totale.
- Le schéma est tracé sur la carte en tirets de route en préparation, avec la zone PS en pointillés.
- **Monitor Route** enregistre le schéma comme route (nom « SAR SS 21 Jun 101306 », description IAMSAR et réglages) et le charge dans Monitor Route.
  - Il se retrouve ensuite dans Select Route et Edit Route. Aucune physique.
- **Géométrie** : IAMSAR vol. III, section 3, citée de mémoire dans l'en-tête du fichier.
  - SS : branches S, S, 2S, 2S, 3S, 3S…, virages de 90°.
  - VS : neuf branches égales au rayon, virages de 120°, trois triangles, passage par le datum.
  - PS : départ à S/2 dans le coin, traces parallèles espacées de S, longueur de trace égale à la longueur de zone moins S.
  - Contrôlée par assertions (`RechercheEcdis.controler()`, version de débogage).

**Vérification** (MOB puis chaque schéma) : `18_ss` et `18_ss_route`, `18_vs` et `18_vs_route`, `18_ps`, `18_ps_point` (Select On Chart), `18_ps_route`.

## Vérifications d'ensemble
- Import Godot : 0 erreur.
- 13 lancements en rôle `ecdis` : 0 « SCRIPT ERROR », 0 « ERROR ».
- **Point ouvert** : un lancement s'est terminé par un « Segmentation fault » à la fermeture, après la ligne de bilan.
  - C'était le parcours MOB et trois schémas.
  - Je ne l'ai pas reproduit sur quatre relances qui couvrent ce parcours (dont le même parcours rallongé). Cause non trouvée.

## Questions (avec leur défaut)
1. **SS** : la tâche écrit « S, 2S, 2S, 3S » ; IAMSAR donne S, S, 2S, 2S, 3S, 3S. Défaut : IAMSAR.
2. **Routes des schémas**
   - Virage au point (rayon nul, ESTIME : IAMSAR ne le donne pas).
   - Vitesse 10 kn et XTD 100 m, les défauts des routes, modifiables par Edit Route.

   Défaut : ainsi.
3. **Point de départ figé à la création** : la dérive du MOB n'est pas suivie ensuite. Défaut : ainsi.
4. **Défauts de la fenêtre Search Pattern**, tous ESTIME : S 0,5 NM et rayon VS 2 NM sont donnés de mémoire d'après IAMSAR ; les autres sont choisis.
   - S 0,5 NM ; rayon VS 2 NM ;
   - 12 branches en SS ; zone PS de 2 × 4 NM ;
   - première route 000°, virages sur tribord.

   Défaut : ainsi.
5. **VS** : une seule recherche de trois triangles ; la seconde, tournée de 30°, se fait avec la première route + 30°. Défaut : ainsi.
6. **Accès aux schémas** : depuis la fenêtre MOB seulement, rien dans NAV Tools. Défaut : ainsi.
7. **Set TM Limits**
   - Carré minimal de 25 % de la hauteur de la carte (ESTIME, d'après la figure UG 3-36).
   - Clic droit pour annuler (ESTIME).
   - Boîte non gardée d'une séance à l'autre (notice : défaut à l'ouverture de la fenêtre).
   - Replacement à 95 % du bord (ESTIME).

   Défaut : ainsi.
8. **Bouton Goto** : il montre le centre de la carte (ESTIME, la notice ne le dit pas). Défaut : ainsi.
9. **Glisser** : seuil de 4 px (ESTIME). Inactif quand un outil est armé (Distance Line ouverte, Query On, Select On Chart). Défaut : ainsi.
10. **Menu de la carte** : « Centre » gardé, bien qu'absent de la figure UG 3-30. « Close Menu » ajouté (texte UG 3-30). Défaut : ainsi.
11. **Lower Toolbar** : MAX sous Centre, Goto au-dessus de STD (ordre ESTIME). Défaut : ainsi.
12. **Zoom Here** : cadre de 2 % de la fenêtre au moins (ESTIME). Un cadre plus grand que la fenêtre dézoome. Défaut : ainsi.

## Pour l'agent principal
- `docs/20_instruments.md` § 6.7 : « Search and Rescue » figure dans ce qui est laissé de côté. Les schémas IAMSAR (SS, VS, PS) sont faits depuis la fenêtre MOB : à reformuler.
- Questions 1 à 12 ci-dessus à reporter (question 55 ou 56, ou une nouvelle question sur le mouvement de la carte et les schémas SAR).
- Mouvement de la carte : remarques 2, 3 et 14, glisser et Zoom Here, écarts voulus par ETDEL.
- Clé d'essai `routes=` (lue seulement avec `--ecdis-essai`).

## Corrections après relecture
Même chantier, aucun commit, serveur d'essai sur le port 61850, Godot hors de l'écran. Point 4 (schémas enregistrés comme route) laissé tel qu'au lot B sur l'arrêt partiel (ETDEL : « les patterns SAR ne sont pas des routes ») ; le reste fait.

1. **AUTO et TM Limits Off** (UG 3-20 : « AUTO scale cannot be applied if True Motion limits are off » ; UG 3-21 : Pan passe l'échelle en manuel) : une seule fonction, `couper_tm()`, pour Pan, Goto, Zoom Here, glisser et point de route centré : TM Limits Off et échelle en manuel. Le clic sur l'échelle ne rallume pas AUTO tant que les limites sont coupées ; une fois TM rétabli, AUTO se rechoisit au clic (il n'est pas rétabli seul : la notice dit « switched from AUTO to Manual »). Vérifié : glisser → `auto=false`, clic sur l'échelle → reste `false`, clic sur TM puis sur l'échelle → `auto=true`.
2. **Show TM Limits sans position** : minuterie de 3 s qui demande le redessin.
3. **Reset TM Limits après un Pan** : limites réactivées (UG 3-31, 3-35), navire laissé où il est (UG 3-36), centré s'il est hors de la boîte (UG 3-31, `_reprendre_tm()`) ; commentaire corrigé.
4. Non fait (arrêt partiel).
5. **PS dégénéré** : Area Length bornée à 2 S au moins et Area Width à S au moins (champs remis à la borne) ; Width > Length : avertissement « Width > Length: tracks not along the long side » sous les réglages ; zone dessinée = zone balayée (largeur = traces × S). Capture `r5_ps_zone.png`.
6. **Essai sans `routes=`** : routes dans `user://essais_routes_ecdis`, jamais dans `user://routes`. Vérifié (route SAR écrite dans le dossier d'essai, `user://routes` inchangé ; dossier d'essai supprimé ensuite).
7. **Glisser** : `_glisse_actif` remis à faux à la perte de focus (fenêtre ou application) et au premier mouvement sans bouton gauche.
- **Source IAMSAR** : en-tête et chaque schéma portent « IAMSAR Manual vol. III, section 3, search patterns », ESTIME (cité de mémoire, édition et paragraphes non vérifiés).
- **Segmentation fault** : non revenu : 10 fermetures sur le parcours MOB + trois schémas, 5 fermetures pendant le démarrage (2 à 6 s, chargement de la carte S-57), toutes sans erreur, bilan écrit. Préparation de tuiles non rejouable dans ce chantier : la zone `essai` n'a pas de `carte/tuiles` (rôle `carte_tuiles`), et `le_havre` n'existe que dans `Pytheas\monde`. Aucune trace à noter ; pistes non vérifiées : threads de `poste/carte_tuiles.gd` (WorkerThreadPool) ou de `poste/radar/video_radar.gd` à la fermeture.
- Import Godot : 0 erreur ; tous les lancements : 0 « SCRIPT ERROR ».
- Un parcours glisser a une fois laissé TM (appui pris 7 s après le lancement) ; rejoué deux fois, glisser actif. Non expliqué, à surveiller.

## SAR selon la notice
Décision d'ETDEL (15/11/2026) : les schémas SAR suivent la notice. Ils remplacent les schémas IAMSAR de la remarque 18 (SS, VS, PS) ; le point 5 de la relecture (PS) et les captures `18_*` et `r5_ps_zone` sont retirés avec eux. Même chantier, aucun commit, serveur d'essai sur le port 61850 (arrêté), Godot hors de l'écran ; `ecdis.cfg` et `user://routes` d'ETDEL intacts.

Source : Sperry Marine, *VisionMaster FT ECDIS User Guide* 65900012 rév. A, ch. 8, « Search and Rescue », 8-52 à 8-56, lue en ligne page par page (texte seul, figures non vues, rien d'enregistré).

**Accès**
- Routes > Search and Rescue ouvre la fenêtre Search and Rescue.
- Le bouton Search Pattern est retiré de la fenêtre Man Overboard.

**Schémas**
- Le bouton SAR porte le nom du schéma : un clic passe au suivant, un clic droit ouvre la liste.
- Quatre schémas : Parallel Line, Creeping Line, Expanding Box, Sector Search.
- Tracé : `recherche_ecdis.gd`, `points()`, contrôlé par assertions. La notice n'en donne qu'une phrase par schéma ; le tracé exact est ESTIME :
  - Parallel Line : branches de longueur L dans l'axe du cap, aller-retour, décalées de S vers le côté choisi, sur W ;
  - Creeping Line : branches de longueur W en travers du cap, avançant de S sur L ;
  - Expanding Box : carrés centrés sur le départ, pistes espacées de S, aucun au-delà de W (refait après relecture, ci-dessous) ;
  - Sector Search : trois triangles équilatéraux de côté Sector Width, sommet commun au départ, virages de 120°.

**Valeurs**
- À chaque ouverture : Heading = cap du navire, Speed 10 kn, ETD = heure UTC du GPS, Start Position = O.
- Schéma et paramètres sont gardés d'une ouverture à l'autre (8-56).
- Champs réglés à la boule.
- Défauts du tableau 8-55 : Length 5 NM, Width 2 NM, Separation 1 NM, Sector Width 5 NM. Le tableau est lu en texte seul, l'appariement est ESTIME.

**Start Position**
- LAT et LON au clavier (Entrée).
- Query : Chart Query au point cliqué. Le départ suit l'objet choisi dans la liste, cercle rouge ombré ; le bouton devient OK, qui fixe la position.
- Ownship.
- From Chart.
- Offset : fenêtre Range et Bearing depuis O.

**Autres réglages et état**
- Port / Starboard, Rhumb Line / Great Circle (grisé).
- Reset : défauts et valeurs d'ouverture.
- Clear : schéma retiré de la carte. Il reparaît à la réouverture ou au changement de schéma (8-56).
- Total (distance et durée).
- No Errors / Errors (jaune) : validation de la route du schéma comme Edit Route ; un clic liste les erreurs.

**Save**
- Nom demandé, OK ou Cancel.
- Rien n'est écrit si :
  - le nom est refusé ;
  - la route a des erreurs (vérifié : Errors « No start position », Save refusé) ;
  - l'opérateur annule ;
  - le remplacement d'une route du même nom n'est pas accepté (vérifié : fichier inchangé).
- Un Save écrit un fichier, au nom saisi, sans chargement automatique.
- La route s'ouvre ensuite comme les autres :
  - Select Route ou Monitor Route (vérifié : « Route MON: SAR TEST PL ») ;
  - Edit Route.
- En essai sans `routes=`, rien n'est écrit dans `user://routes`.

**Vérification**
- Import Godot : 0 erreur ; lancements `ecdis` : 0 « SCRIPT ERROR ».
- Captures : `sar_pl`, `sar_cl`, `sar_eb`, `sar_ss`, `sar_liste`, `sar_from_chart`, `sar_query`, `sar_offset`, `sar_clavier`, `sar_clear`, `sar_ecraser`, `sar_select`, `sar_monitor`.

### Corrections SAR après relecture
Même chantier, aucun commit, serveur d'essai sur le port 61850 (arrêté), Godot hors de l'écran ; `ecdis.cfg` et `user://routes` d'ETDEL intacts.
1. **Query puis Chart Query fermé sans OK**
   - Une position non finie (Chart Query fermé ou vide) désarme le mode et garde le départ d'avant ; plus de `_maj` à chaque image.
   - Une interrogation sans résultat ne passe pas en choix.
   - Vérifié : `query_choix` puis X, mode vide et départ gardé (`sar_query_ferme`).
2. **Expanding Box refait** (« concentric squares centred on the starting point ; the size of the square increases every four legs »)
   - Demi-côtés S/2, 3S/2, 5S/2… : pistes espacées de S, aucun carré au-delà de W.
   - Première branche au Heading, du départ au côté avant du premier carré ; quatre branches par carré, sans transit en diagonale.
   - Passage au carré suivant par l'allongement de la quatrième branche ; dernier carré fermé.
   - ESTIME : espacement, premier côté et passage.
   - Assertions de `controler()` refaites, plus le cas W < S (rien).
   - Vérifié : W 5 NM, trois carrés, 14 points (`sar_eb`).
3. **LAT/LON** : Entrée rend le focus, les deux champs sont relus et réécrits. Vérifié : 46°02.500'N (`sar_clavier`).
4. **Save sur une route surveillée ou ouverte dans Edit Route** : refusé (« Route … is loaded for monitoring / open in Edit Route: choose another name. »). Ni écrasement silencieux, ni copie en mémoire périmée. Vérifié (`sar_surveillee_refus`, fichier inchangé).
5. **`fermee()`** ferme aussi la fenêtre Offset.
6. **Positions**
   - `_latitude` / `_longitude` arrondissent au millième de minute avant de séparer degrés et minutes : jamais « 60.000' ».
   - Une saisie de départ illisible affiche « Invalid position. ».
7. **Validation de la route du schéma** (géométrie et contrôle) : différée et regroupée, au plus toutes les 0,25 s (ESTIME). Save la refait toujours. Le tracé ne change pas.
- Import Godot : 0 erreur ; lancements `ecdis` : 0 « SCRIPT ERROR ».

### Questions SAR (avec leur défaut)
1. **Tracé des quatre schémas** (lecture des phrases de 8-52) : tel que ci-dessus. Défaut : ainsi.
2. **Appariement du tableau 8-55** (Length 5, Width 2, Separation 1, Sector Width 5 NM) : lu dans l'ordre du texte. Défaut : ainsi.
3. **Virages** : au point (rayon nul) ; limites XTD : défauts des routes. Défaut : ainsi.
4. **ETD**
   - Montré, non réglable : ni calendrier ni fenêtre d'édition.
   - Il n'entre pas dans la route enregistrée (les routes de cet ECDIS n'ont pas d'ETD gardé).

   Défaut : ainsi.
5. **Great Circle** : grisé, les routes de cet ECDIS étant en loxodromies. Défaut : ainsi.
6. **Fenêtre ouverte avant la première position** : départ vide et Errors, jusqu'à Ownship. Défaut : ainsi.
7. **Offset** : relèvement vrai depuis O ; fenêtre à gauche de la fenêtre SAR (ESTIME). Défaut : ainsi.
8. **Couleur et bouton Errors** : schéma en tirets de route en préparation ; bouton teinté en jaune (ESTIME, figures non vues). Défaut : ainsi.

## Références
### Documents utilisés
- Tâches `.claude/taches/phileas_ecdis_essai3b.md` et `phileas_ecdis_essai3.md` ; rapport `journal/phileas_ecdis_essai3a.md`.
- Sperry Marine, *VisionMaster FT ECDIS-E User Guide* 65934012 rév. B :
  - UG 3-16 ;
  - UG 3-30 à 3-36 et leurs figures ;
  - UG 3-42 ;
  - UG 5-41 à 5-44.
- OMI/OACI, *IAMSAR Manual*, vol. III (*Mobile Facilities*), section 3, schémas de recherche. Cité de mémoire, sans source téléchargée ; numérotation et valeurs par défaut marquées ESTIME.
- `docs/00_cadre.md` ; `docs/20_instruments.md` § 6.7 et questions 53 à 56 ; `docs/recherches/ecdis_visionmaster_ft.md`.

- Sperry Marine, *VisionMaster FT ECDIS User Guide* 65900012 rév. A, 8-52 à 8-56 (ManualsLib, manuel 1576199, pages 386 à 390, lues en ligne).

### Documents utiles
- Sperry Marine, *Supplementary Features User Guide* 65900014.
- OMI, résolution MSC.232(82) ; CEI 61174 ; CEI 62288.

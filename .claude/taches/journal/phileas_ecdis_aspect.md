<!-- ETDEL © 2026 — journal : Phileas ECDIS, aspect corrigé d'après l'écran réel du VisionMaster FT -->
# Phileas ECDIS, aspect VisionMaster FT — rapport de l'agent interface

Chantier `chantiers/ecdis_phileas`, branche `chantier/ecdis`. Aucun commit.

## Fichier
- `poste/ecdis/ecran_ecdis.gd` seul (le rendu S-57, le poste et le reste de Phileas inchangés par cette tâche).

## Choix
D'après la notice ECDIS-E 65934012 rév. B (figures vues : page 31 = UG 2-7, écran complet ; UG 12-2 à 12-4), puis la
photo Sperry pour les couleurs.
- **Panneau CID à gauche**, toute la hauteur, 20 % de la largeur (250 à 340 px) ; bouton `CID` de la Lower Toolbar
  pour le masquer (carte large). Onglets `Default`, `Docking`, `Environment`. Route et Sea & PSP : absents.
  - `Default` (figure UG 2-7) : HDG + source + règle graduée défilante à index vert ; STW longitudinale (flèche
    avant/arrière) et transversale (flèche bâbord/tribord) du loch ; POS lat, lon, source, qualité ; COG + règle ;
    SOG `Bow P/S`, `CCRP P/S`, `CCRP F/A`, `Stern P/S` avec flèches.
  - `Docking` (UG 12-2) : HDG + règle ; `COG (CCRP)` ; ROT en °/min, `Steady`/`Port`/`Stbd` (sous 0,5 °/min : Steady,
    ESTIME) et échelle 30-0-30 ; SOG Data ; POS.
  - `Environment` : vent vrai et relatif de l'anémomètre ; `Depth` (transducteur avant) et source `ECHO` ; historique
    sur 10 min, de 0 à 50 m, avec la ligne `Safety Contour` (isobathe de sécurité en vigueur) ; `Pitch` et `Roll` du
    clinomètre au signe de la photo (« Positive is Bow Down », « Positive is Starboard Up »), avec des silhouettes ; POS.
  - En bas, toujours : date, heure UTC, `+0`.
  - Pas de Set/Drift, pas de caméra. Valeurs vertes dans des champs en creux ; instrument absent : tirets rouges ;
    instrument en service sans mesure : tirets orange.
- **Upper Toolbar** au-dessus de la carte seulement, en deux lignes. Clics inchangés (ligne 1 = vecteur sur l'eau,
  ligne 2 = sur le fond).
  - `HDG`/`COG` et `STW`/`SOG` : valeur verte en creux, `°T` ou `kn`, source `GYR`/`Log`/`GPS`. La ligne du vecteur en
    vigueur est violette, comme la ligne HDG/STW de la photo.
  - `T Vector` et sa durée (clic, puis molette).
  - `S-57 - Metres`.
  - `N UP`/`C UP` et `TM`.
  - `◄ 1:12,000 A ►` : ► = échelle plus petite, clic sur l'échelle = A.
  - Affichage de la carte (`Standard`/`All`/`Base Chart Display`).
  - Pas de logo. Cases des alertes, des routes et des outils absentes.
- **Lower Toolbar** : position verte en creux, `GPS` et qualité ; `Curs` et date-heure UTC ; `Display Base` /
  `Display Chart` (à maintien) ; `Centre` ; `STD` (clic droit : Chart Settings) ; `CID` ; `Show Menu`. Posn, Rings,
  ERBL, Max, Profiles, Query, Help : absents.
- **Main Menu** en bas à droite, au survol de Show Menu : grille de deux colonnes (Charts, NAV Tools, Brilliance) ; le
  sous-menu survolé ou choisi s'affiche en liste au-dessus, avec son titre.
- **Fenêtres flottantes** (Cursor, Chart Settings, Display Settings, Day Night Modes) : barre de titre sombre au titre
  blanc, `^` (replier) et `X` ; déplacées en tirant la barre.
  - `Cursor` (bouton Curs) : lat, lon, distance, relèvement vrai et son inverse, TTG à la SOG ; tirets hors de la carte.
- **Carte** : mention `Overscale (x2.4)` avec le rapport ; libellé de la barre d'échelle en blanc.
- **Dusk et Night** : l'interface est atténuée (0,7 et 0,45, comme à l'étape 1) en plus des palettes S-52 de la carte.

## Couleurs (`# ESTIME`)
Mesurées à l'écran sur la photo officielle Sperry (moyennes de 2 × 2 à 3 × 3 pixels, sans enregistrer l'image) :

| Élément | RVB |
|---|---|
| fond aubergine | 55, 39, 65 |
| bloc du panneau | 64, 44, 75 |
| ligne du vecteur en vigueur | 138, 96, 165 |
| autre ligne | 86, 76, 98 |
| onglets | 114, 107, 125 |
| graphe | 21, 11, 72 |
| barre de titre | 25, 18, 30 |
| libellés | 160, 164, 173 |
| valeurs vertes (moyenne de 19, 166, 27 et 5, 239, 3) | 12, 202, 15 |

Estimées à l'œil sur la photo et les figures : creux 36, 25, 44 ; filet clair 112, 98, 126 ; bouton mauve 84, 64, 100 ;
tirets rouges 220, 50, 50. Orange : CURSR de la S-52. Survol jaune : UG 2-14.

## Vérifications
- `godot --headless --import` : 0 erreur.
- Serveur réel (commande de la tâche, arrêté par son PID), rôle `ecdis` : 0 « SCRIPT ERROR » sur les 8 lancements de
  la dernière série, `erreurs=0` au bilan. Images par seconde (vsync coupée, RTX 3050, Compatibility) : 650 à 795 en
  moyenne, 634 au minimum. Elles étaient de 1 100 à 1 370 : panneau et bandeaux redessinés à chaque image.
- Poste instructeur sur le même serveur : 0 « SCRIPT ERROR » ; `socle/carte_s57` non touché par cette tâche.
- Captures `D:\CLAUDE_CODE\_SIMU\captures\ecdis\` (1 600 × 900 ; les anciennes sont à la Corbeille) :
  `vue_ensemble_day_bright`, `cid_docking`, `cid_environment`, `fenetre_cursor`, `chart_settings`, `dusk`, `night`,
  `main_menu`, `instructeur`.
- Corrigé après comparaison avec la notice et la photo :
  - valeurs du bandeau mises en creux (vert sur violet illisible) ;
  - Main Menu replacé en bas à droite (sortait de l'écran) ;
  - fenêtre Cursor resserrée, tirets hors de la carte ;
  - « −0.0° » ;
  - longitude coupée dans POS ;
  - libellé `COG (CCRP)` coupé.

## Écarts restants
- Formes et proportions dessinées d'après des figures petites : polices, épaisseurs et icônes ne sont pas celles de
  Sperry. Pas d'icônes d'outils ni de cases d'alerte.
- Les vitesses « CCRP » sont prises au milieu du navire (O) : le CCRP n'est pas simulé.
- La règle de cap couvre ± 20° (ESTIME).
- L'historique de la profondeur repart à zéro à chaque lancement de la fenêtre.
- Le sous-menu s'ouvre au survol de son entrée de la grille ; la notice ne dit pas si c'est au survol ou au clic.
- Les fenêtres ne gardent pas leur place d'un lancement à l'autre.
- Le panneau et les bandeaux sont redessinés à chaque image, d'où la baisse des images par seconde (toujours au-dessus
  de 600).

## Ce qu'ETDEL doit essayer
Rôle `ecdis` sur un serveur :
- onglets Default, Docking, Environment ;
- clic sur la ligne HDG/STW puis sur la ligne COG/SOG (vecteur eau/fond), `6.0 min` puis molette, N UP/C UP, ◄ ►,
  clic sur l'échelle (A) ;
- bas de l'écran : Curs (fenêtre Cursor à déplacer, `^`, `X`), CID, STD (clic gauche et clic droit), Display Base et
  Display Chart tenus ;
- Show Menu → Charts → Settings, NAV Tools, Brilliance (Night confirmé).

## Références
### Documents utilisés
- Sperry Marine, *VisionMaster FT ECDIS-E User Guide* 65934012 rév. B (`docs/recherches/ecdis_visionmaster_ft_e_ug_65934012.pdf`),
  UG 2-7, 2-9, 2-10, 12-2 à 12-4.
- Photo Sperry de l'écran ECDIS large : https://www.sperrymarine.com/media/cp1bvscx/ibs2.png (regardée seulement).
- Tâches `.claude/taches/phileas_ecdis_carte.md` et `phileas_ecdis_aspect.md` ; `docs/recherches/ecdis_visionmaster_ft.md`.
### Documents utiles
- Sperry Marine, *VisionMaster FT ECDIS User Guide* 65900012 rév. A ; OHI S-52 ; CEI 62288.

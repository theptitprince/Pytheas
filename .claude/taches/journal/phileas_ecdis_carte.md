<!-- ETDEL © 2026 — journal : Phileas ECDIS, étape 1 (carte, navire propre, configuration de l'affichage) -->
# Phileas ECDIS, étape 1 — rapport de l'agent interface

Copie de travail `chantiers/ecdis_phileas`, branche `chantier/ecdis`. Aucun commit.

## Fichiers
- `socle/carte_s57/carte_s57.gd` (+ `.uid`) : `git mv` de `instructeur/carte_marine/carte_marine.gd`. Ajouts, défauts = rendu
  du poste instructeur inchangé : palettes `DAY_BRIGHT`, `DUSK`, `NIGHT` (+ jetons SHIPS, PSTRK, SCLBR, CURSR, UIBCK) ;
  `palette`, `quatre_teintes`, `profondeur_sondes`, `categorie_max` (Base/Standard/All), `scamin_actif`, `echelle_texte`,
  `canevas`, `garder_reglages`, `avant_mentions` ; vue tournée permise (C UP : boîte de la vue par ses 4 coins, couche
  image calée dans le repère de l'écran, secteurs des feux tournés) ; `cellules_rendu_dessinees()`, `echelle_au_point()`.
- `poste/ecdis/ecran_ecdis.gd` (+ `.uid`) : nouvel écran ECDIS (≈ 1 500 lignes).
- `poste/poste.gd` : rôle `ecdis` = écran ECDIS sur la carte (carte 2D non dessinée, `regler_dessin`), badge
  « ECDIS provisoire », panneau M et anémomètre retirés de ce rôle ; aide F1 réduite (souris) ; message d'écran de cabine
  nomme la bonne application.
- `poste/applications.gd` : application `ecdis` (Phileas ECDIS, fonction d'export `ecdis`, seul rôle `ecdis`, sans 3D).
- `poste/arguments.gd` : `--application ecdis`, `--ecdis-essai SPEC` (captures).
- `poste/accueil.gd`, `instructeur/configurateur/modele_cabine.gd` : libellés « ECDIS (Phileas ECDIS) », « ECDIS ».
- `reseau/client_pytheas.gd` : `vouloir_cartes_s57()` (rôle choisi après la connexion : cartes S-57 demandées aussitôt).
- `instructeur/instructeur.gd` : chemin du préchargement et deux commentaires.

## Choix et sources
- Disposition, libellés, comportements : note `docs/recherches/ecdis_visionmaster_ft.md` (UG 2-10 à 2-15, 3-5 à 3-48,
  4-5 à 4-7, 4-75 à 4-83, 5-25 à 5-41, 6-5, 12-2). Ordre des champs des bandeaux à mon choix (figures non vues).
- Couleurs de la carte : tables S-52 DAY_BRIGHT, DUSK, NIGHT de `chartsymbols.xml` d'OpenCPN 5.14.2 (lues). Navire
  SHIPS, trace PSTRK, prédicteur et cap invalide CURSR (orange), barre d'échelle SCLBR.
- Catégories Base/Standard/Other : la plus visible des entrées des tables Plain/Paper/Simplified/Lines du même fichier,
  par classe ; absente : Standard ; isobathe de sécurité Base ; sondes et autres isobathes Other.
- Interface : vert, orange, jaune mesurés sur l'image du PCBME d'ETDEL (comme le radar) ; fonds, bords, intensités Dusk
  0,7 / Night 0,45 : ESTIME.
- Profondeurs : défauts de la note (Safety depth et Safety contour 30 m — lecture de « Safety depth, Safety contour,
  Safety height 30 m » —, Shallow 2 m, Deep 30 m) ; bornes 0 à 99,9 m : ESTIME ; Shallow ≤ Safety ≤ Deep (S-52).
- Échelles Up/Down et molette : suite 1-2-5 de 1:500 à 1:20 000 000 (bornes UG 3-26 ; suite ESTIME) ; ▲ = dénominateur
  plus grand, molette vers le haut = échelle plus grande. A : échelle de compilation de la cellule d'usage le plus grand
  sous le navire. Clic sur « Scale » : A ou manuel.
- TM : limite 90 % (UG 3-20), navire replacé à 95 % de la limite à l'opposé de sa route (COG, à défaut cap) ; Pan et
  Zoom Here suspendent le replacement jusqu'à Centre ou Off-centre Own Ship. C UP : cap gyro du moment, figé, refusé
  sans gyro, N UP après 30 s de cap invalide.
- Navire : contour `Carte2D.FORME_COQUE` à Lpp × B ; sous 6 mm, cercles de 6 et 3 mm (pixel 0,28 mm du rendu commun) ;
  ligne de foi ; vecteur depuis O, 6 min par défaut (1 à 60 min), graduations à la minute, 6e doublée, flèche double fond,
  simple eau (eau : cap gyro + dérive du loch) ; prédicteur `predicteur_ecdis.gd`, réglages de `manoeuvre.gd` repris
  (intervalles, 30 s à 6 min, vecteur courbe) ; trace un point / 10 s, 6 min à 24 h, défaut 1 h (ESTIME).
- Sources affichées : GYRO, LOG, GPS ; instrument hors service : tirets ; en service sans mesure : tirets orange ; COG en
  tirets sous 0,5 nd. Qualité GPS : 2 → Differential, sinon Normal. Date et heure : `utc` du GPS (ZDA/RMC).
- Overscale : mention orange dès que l'échelle dépasse celle de la cellule la plus fine dessinée ; trame de pointillés
  verticaux (12 px, ESTIME, d'après OVERSC01) sur une cellule à plus du double, sous la mention de la carte.
- Barre d'échelle : 0,1 / 1 / 10 / 100 milles, la plus longue tenant dans 40 % de la hauteur, 10 segments (ESTIME).
- Pas de canevas (rien dans la note). « Ne pas utiliser pour la navigation » gardé (règle 10), en CHRED hors du jour.
- Réglages gardés dans `user://ecdis.cfg` (section `ecdis`), C UP non gardé.

## Vérifications
- `godot --headless --path chantiers/ecdis_phileas --import` : 0 erreur.
- Serveur réel (commande de la tâche, arrêté par son PID) ; Phileas `--role ecdis --navire propre` : 0 « SCRIPT ERROR »
  sur 17 lancements ; images par seconde (vsync coupée, RTX 3050, Compatibility) : 1 100 à 1 370 en moyenne à 1:12 000
  et 1:50 000, 410 à 600 à 1:5 000 (trame d'Overscale) ; bilan `erreurs=0`.
- Poste instructeur sur le même serveur, chantier et main (instantané `git archive e30b656`) : 0 « SCRIPT ERROR »,
  captures identiques (`instructeur_chantier.png`, `instructeur_main.png`).
- Réglages gardés puis relus : lancement sans `--capture` avec `palette=dusk,couches=all,securite=10,quatre=0,garder`,
  fichier écrit, relancement : Dusk, All, isobathe de 10 m renforcée, deux teintes (`reglages_relus_...png`) ; fichier
  d'essai supprimé ensuite.
- Captures `D:\CLAUDE_CODE\_SIMU\captures\ecdis\` : `jour_auto` (A, 1:12 000, navire à l'échelle), `ensemble_double_cercle`
  (1:50 000), `zoom_overscale` (1:5 000), `dusk`, `night`, `cup`, `lower_toolbar`, `chart_settings`, `display_settings`,
  `brilliance`, `menu_liste`, `all_securite10_deux_teintes`, `display_base`.
- Corrigé après lecture des captures : trame d'Overscale passée sous la mention de la carte ; étiquette « Safety contour
  shown » tenue à jour (lisait « none » avant l'arrivée de la carte) ; libellés des fenêtres en blanc, cases sans fond
  vert (`chart_settings.png` et `display_settings.png` sont d'avant cette retouche) ; vecteur eau/fond (rotation γ).
- Non vérifié en direct : replacement TM (navire hors des 90 %), Pan, Off-centre, Zoom Here, réglage de la durée du
  vecteur à la molette, confirmation de Night (dialogue), maintien de Display Chart. Une fois, au tout premier lancement,
  HDG/COG/SOG sont restés en tirets (aucune mesure GPS ni gyro reçue en 15 s) ; non reproduit sur 16 lancements suivants.

## Écarts avec la notice
- Vecteur et prédicteur depuis O (milieu de Lpp), pas le CCRP (déjà au § 6.4).
- Menu : les trois entrées et leur sous-entrée affichées ensemble, pas en sous-menus déroulants.
- Curseur : croix du système, pas la croix orange.
- Display Chart (à maintien) : la carte seule, sans navire, vecteurs ni trace (sens non lu dans la notice).
- Important Text : case gardée, sans effet (le rendu n'a aucun texte de ce groupe).
- Sous 1 100 px de large, les commandes de la Lower Toolbar recouvrent les champs de gauche.
- Sondes et isobathes (autres que celle de sécurité) seulement en Layers All (catégorie Other de la S-52).

## Questions (avec leur défaut)
1. DRGARE est Standard dans la table d'OpenCPN : en Display Base, le chenal dragué devient une bande grise sans données
   (`display_base.png`). Défaut : table suivie telle quelle ; à revoir si la PresLib S-52 le met en Base.
2. Display Chart : défaut « carte seule tant que tenu ».
3. Safety depth par défaut 30 m (comme Safety contour) : défaut gardé.
4. Mention « Ne pas utiliser pour la navigation » en français sur un écran de bord en anglais : défaut, règle 10 telle
   quelle.
5. Up (▲) = dénominateur plus grand (échelle plus petite) : défaut gardé.
6. Échelle A par défaut au premier lancement : défaut A.

## Pour l'agent principal
- Préréglage d'export `ecdis` (Phileas-ECDIS.exe) ; l'écran de cabine et le lanceur doivent ouvrir Phileas ECDIS pour le
  rôle `ecdis` (Phileas Instruments ne le prend plus).
- Références au chemin `instructeur/carte_marine/` : `Pytheas/pytheas/outils/rendu_s57.py` (commentaire) et documents.
- Docs : § 6.7 et § 11.3 décrivent encore l'ECDIS provisoire (panneau M, anémomètre).
- Fusion avec le chantier `radar_phileas` : mêmes zones touchées dans `applications.gd`, `arguments.gd`, `poste.gd`,
  `accueil.gd`, `modele_cabine.gd` (même schéma, à réunir à la main).
- `IndicateurEnvironnement.regler_mesure_anemometre` n'est plus appelé.

## Ce qu'ETDEL doit essayer
`godot --path ..\Phileas -- --serveur 127.0.0.1 --port-tcp 47300 --role ecdis --navire <navire>` (projet de la branche) :
clic sur HDG/STW et COG/SOG (vecteur eau/fond), clic sur « 6 min » puis molette, N UP/C UP, ▲▼ et molette, clic sur
« Scale » (A), clic droit sur la carte (Pan, Off-centre, Zoom Here, Centre), bas de l'écran (Lower Toolbar, STND, clic
droit STND, Display Base/Chart tenus), Show Menu → Settings, Display Settings, Day Night Modes (Night confirmé), réglages
relus au lancement suivant ; navire laissé filer pour voir le replacement TM.

## Références
### Documents utilisés
- `docs/recherches/ecdis_visionmaster_ft.md` (Sperry Marine, VisionMaster FT ECDIS User Guide 65900012 rév. A).
- OpenCPN 5.14.2, `s57data/chartsymbols.xml` (tables de couleurs et de présentation S-52).
- `docs/20_instruments.md` § 6.4, § 6.7 ; `docs/50_postes.md` § 11.3 ; tâche `.claude/taches/phileas_ecdis_carte.md`.
- Chantier `radar_phileas` (`poste/radar/ecran_radar.gd`, `poste/applications.gd`) comme modèle.
### Documents utiles
- OHI S-52 (PresLib), OMI MSC.232(82), CEI 61174, CEI 62288.

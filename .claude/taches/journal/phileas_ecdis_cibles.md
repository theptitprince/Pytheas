<!-- ETDEL © 2026 — journal : Phileas ECDIS, étape 2 (cibles AIS, CPA/TCPA, ERBL, Distance Line, Chart Query), aspect, CID, corrections -->
# Phileas ECDIS, étape 2 — rapport de l'agent interface

Chantier `chantiers/ecdis_phileas`, branche `chantier/ecdis` (vérifiée). Aucun commit, aucun téléchargement.

## Fichiers
- `socle/cibles_ais.gd` (nouveau) : perte des cibles (délais du FA-170), plan local, `rapprochement()` (CPA, TCPA, BCR,
  BCT, fonction pure) et `controler()` (assertions : routes opposées, parallèles, cible qui s'éloigne, passage devant l'étrave).
- `poste/appareils/appareil_fa170.gd` : `vecteur_nm`, `delai_perte`, constantes de perte pris dans `socle/cibles_ais.gd`
  (comportement inchangé).
- `poste/ecdis/ecran_ecdis.gd` : réécrit (cibles, outils, aspect, CID, corrections).
- `poste/ecdis/calculs_ecdis.gd` (nouveau) : `set_derive()` (Set and Drift, fonction pure) et `controler()`.
- `poste/ecdis/requete_s57.gd` (nouveau) : Chart Query (recherche dans le rendu, bord des surfaces), noms longs S-57.
- `poste/ecdis/hud_ecdis.gd` (nouveau) : HUD widgets True Wind, Relative Wind, Rudder.
- `socle/carte_s57/carte_s57.gd` : gardes d'égalité des setters, jetons ARPAT et DNGHL, DRGARE et UNSARE en Display
  Base, `mention_discrete`, `rendus_zone()`.
- `poste/poste.gd` : bandeau masqué en rôle `ecdis`, `nouvelle_session()` de l'ECDIS au changement de navire, `client`
  retiré.

## Choix et sources
**Cibles AIS** (UG 9-2 à 9-12) : messages reçus (`_mesure.cibles_ais`, vide sans AIS en service), position estimée par
COG/SOG sur l'âge du message ; dessinées seulement avec position et cap propres valides (UG 9-2). Sleeping petit
triangle ; Activated grand triangle, ligne de cap, vecteur COG/SOG en tirets depuis le centre, durée `T Vector`, vrai
(le navire propre n'a que T) ; contour à l'échelle (A, B, C, D du message 5) si la longueur dépasse le triangle et le
cap est connu ; Selected : carré vert tireté ; Dangerous : rouge (DNGHL) fixe ; Lost : croix rouge sur une cible activée
(UG 9-6), estime poursuivie, effacée à 7 min. Clic : dormante → activée, activée → choisie et fiche (UG 9-5) ; clic droit
sur une activée : Set to Sleeping. Activation d'office à l'infraction (Activate on CPA/TCPA/BCR, défaut coché).
Couleurs ARPAT et DNGHL des tables S-52 d'OpenCPN 5.14.2 ; tailles des symboles `# ESTIME`.
**CPA/TCPA** : plan de la zone, vitesses ramenées au Nord grille par la convergence au navire propre ; propre = GPS
(position, COG, SOG) ; BCR/BCT depuis l'étrave (Lpp/2 en avant de O, cap gyro), affichés seulement s'ils sont positifs
(UG 9-12). Dangereuse : CPA ≤ limite, 0 < TCPA ≤ limite, cible non perdue (UG 9-7, 9-10). Limites 2 NM / 12 min (tâche),
bornes 0,1-20 NM, 1-99 min (UG 9-38).
**Fenêtres** : Selected Target (Target Data et AIS Info côte à côte, orange si perdue ou SOG propre absente, UG 9-12),
Multiple Targets (8 activées, tri CPA/TCPA en TCPA positif seulement, ou Range ; clic : sélection, UG 9-17), AIS Display
(Enable Input, Activate on CPA/TCPA/BCR, Sleeping Targets, Set All to Sleeping, UG 9-23 ; bouton `AIS` de l'Upper
Toolbar, barré quand l'entrée est coupée, UG 3-26), Limits and Settings.
**ERBL** (UG 10-1 à 10-7) : boutons ERBL 1 et 2 de la Lower Toolbar, valeurs à côté (°T, ou °R en C UP ; NM ; « Off »),
clic sur une valeur puis souris ou molette, clic valide, clic droit annule ; EBL tiretée orange, VRM en tirets longs,
trait au croisement, motifs différents ; défauts 2,5/4,5 NM, ±5° du cap. Menu contextuel « Adjust EBL/VRM1 ».
**Distance Line** (UG 5-33) : fenêtre NAV Tools ; points au clic gauche (ou « Place Distance Line Start/End » au clic
droit), tirets orange et points ; relèvement et distance par segment, total, Clear ; fermer la fenêtre l'efface (UG 5-34).
**Chart Query** (UG 4-67 à 4-71) : bouton `Query` (Query On, curseur « ? », 15 s), menu contextuel « Query Chart » ;
objets des cellules dessinées à 10 px (points, lignes, surfaces) ; Results, flèches, Description (classe, position,
cellule, attributs en noms longs et valeurs courtes) ; point encadré blanc, surface éclaircie à bord blanc, ligne blanche ;
effacé au changement d'échelle. Noms longs : OHI S-57 éd. 3.1, appendice A, lus dans `s57objectclasses.csv` et
`s57attributes.csv` d'OpenCPN 5.14.2 (81 classes nommées par le rendu, 37 attributs gardés).
**Aspect, deuxième passe** : bandeau Phileas masqué en `ecdis` (F1, F2 actifs) ; Upper Toolbar compacte calée à droite,
sans case vide (chart sous elle à gauche, comme UG 2-7) ; onglets minces + ◄ ► ; groupes du CID cerclés d'un filet clair,
libellés blancs, HDG plus grand ; Lower Toolbar en boutons plats sur toute la largeur (relief : filet clair en haut, sombre
en bas), date-heure sous Curs/Query ; Main Menu sombre, titres gras, rubriques plates, choisie mauve clair ; mention
« Ne pas utiliser pour la navigation » petite, sans fond, en bas au milieu. Couleurs : relevés de l'agent principal et
pixels de la figure UG 2-7 (PDF p. 31 à ×6), `# ESTIME` avec la méthode dans le code.
**CID** : bouton `CID` → liste Side Panel (gardé), Docking, HUD True Wind / Relative Wind / Rudder ; pages Default,
Docking, Environment (+ Set and Drift), Sea (cadrans du vent relatif et vrai, Set and Drift, Depth, Pitch/Roll, POS,
date) ; fenêtre Docking (Ship P/S, Ship F/A, UG 12-2) ; HUD semi-transparents, titre au survol, X, opacité 20-80 % au clic
droit (60 %), carte cliquable dessous. Tirets rouges sans capteur (UG 12-6). **Set and Drift** = vecteur fond GPS −
vecteur eau du loch tourné par le cap gyro (`calculs_ecdis.gd`) : calcul d'affichage sur mesures, **exception de la
règle 2 à faire valider**.

## Corrections de l'étape 1
1. Menus du clic droit : `get_screen_transform() * position` (aussi HUD). Fait.
2. Setters de `carte_s57.gd` gardés (sans changement : rien n'est refait) ; `_appliquer_carte()` seulement au
   changement de réglage (relâchement : seulement si Display Base était tenu). Fait.
3. Sans cap mesuré : ni ligne de foi ni prédicteur, contour orange orienté au COG, à défaut cercles ; HDG en tirets ;
   dans l'ECDIS seul (`etat_carte_mesure` inchangé). Fait.
4. `nouvelle_session()` appelée par `_lier_navire()` ; trace et historique vidés au changement d'exercice. Fait.
5. Graphe de profondeur calé sur l'heure de l'état reçu, tracé borné au cadre. Fait.
6. « Important Text » retiré (aucun texte de ce groupe dans le rendu). Fait.
7. Display Base : DRGARE (groupe de vue 13030) et UNSARE (11050) en Display Base — S-52 : groupes 1xxxx = Display Base,
   alors que la table d'OpenCPN les dit Standard (capture `display_base.png` : chenal et bassins teintés). Fait.
8. Connexion perdue : navire gardé à sa dernière place, orange, sans vecteur. Fait.
9. Overscale comparé à la cellule sous le navire (centre sans navire). Fait.
10. `_barres` redessinée seulement à l'état reçu, au survol, aux clics ; trace parcourue par dichotomie depuis le début de
    la durée affichée. `_dessus` suit la pose interpolée à chaque image (nécessaire au mouvement fluide). Fait.
11. Day Night Modes en ButtonGroup, Annuler remet la fenêtre ; listes et dialogue avec un thème atténué en Dusk/Night. Fait.
12. `client`, `_ecrire`, `_nombre` retirés ; Zoom Here par `_echelle_suivante`. Fait.

## Vérifications
- `godot --headless --import` : 0 erreur. Assertions de `cibles_ais.gd` et `calculs_ecdis.gd` passées à chaque lancement.
- Serveur réel (ports 0, sans journaux, arrêté par son PID), deux scénarios : `essai_eflexer_petits_fonds.toml` et un
  scénario temporaire hors du projet (scratchpad, `essai_cibles_ecdis.toml` : propre 090/12 nd ; A au 270/10 nd, CPA
  0,22 NM ; B parallèle à 1,5 NM ; C au 180/8 nd qui disparaît en fin de route). 24 lancements en rôle `ecdis`,
  0 « SCRIPT ERROR » ; poste instructeur 0 ; FA-170 (chantier et main) 0.
- Images par seconde (vsync coupée, RTX 3050, Compatibility) : 880 à 1 400 de moyenne (minimum 760) ; ERBL allumés
  à 1:50 000 : 635 (minimum 571). Étape précédente : 650 à 795.
- CPA/TCPA comparés à un calcul fait à la main (Python, plan local sur les rayons WGS84, sur les positions reçues du
  journal `--ecdis-essai journal`) : cible A, TCPA à 0,05 s près, CPA à 6,4 m près (convergence du navire propre
  appliquée à toutes les cibles : écart Δλ·sin φ, noté `shortcut` dans le code) ; B et C : 0,3 m et 1,6 s. A passe
  Dangerous à TCPA 11,99 min (h = 76 s) ; C passe Lost à 54,6 s sans message (délai 50 s sous 14 nd).
- FA-170 inchangé : 100 000 tirages, anciennes et nouvelles `vecteur_nm`/`delai_perte` identiques (script headless) ;
  ses captures en direct sont noires (afficheur éteint au départ, aucune option pour l'allumer), donc retirées.
- Captures `D:\CLAUDE_CODE\_SIMU\captures\ecdis\` (anciennes à la Corbeille) : `cibles_etats` (Sleeping B, Lost C,
  Selected + Dangerous A, fiche), `liste_cibles`, `erbl`, `distance_line`, `chart_query`, `vue_ensemble_day_bright`,
  `main_menu`, `cid_docking`, `cid_environment`, `cid_sea_hud`, `fenetre_docking_sans_cid`, `fenetre_cursor`,
  `chart_settings`, `dusk`, `night`, `display_base`, `instructeur`.
- Corrigé après lecture des captures : fiche en deux colonnes placée en haut à gauche (elle masquait les cibles) ;
  HUD Rudder (texte sur l'échelle) ; ERBL plus légère (images par seconde de 350 à 635) ; Multiple Targets ouvert par
  `--ecdis-essai menu=liste`.

## Écarts avec la notice
- Fiche : Target Data et AIS Info côte à côte, sans onglets Dynamic/Voyage/Static ; Class toujours A ; pas de Source,
  RAIM, Haz. Cargo, EPFS, position de l'antenne.
- ERBL : valeurs dans la Lower Toolbar, pas de fenêtres ERBL ; ni Offset/Drop Origin ; Adjust EBL/VRM1 fait passer
  l'ERBL 1 par le point (la notice y pose une ERBL « dropped »). Depuis O, pas le CCRP.
- Distance Line : plusieurs segments (tâche) ; la notice trace une seule loxodromie, avec champs de saisie et orthodromie
  au-delà de 75 NM (non faits).
- Chart Query : rayon unique (pas de Small/Medium/Large ni filtre par géométrie) ; pas de Show File.
- Pas de bouton Target Display, ni de numéros/noms près des cibles (Identification), ni de points passés, ni d'Auto Drop,
  ni de zones d'activation, ni de « Not used in collision avoidance » en pointillés.
- BCR/BCT calculés et affichés mais pas pris dans le critère de danger.
- HUD : pas de Bow Thrusters (aucune mesure à la fenêtre ECDIS) ni d'Azipod. Sea : pas de silhouettes de profil
  distinctes de la page Environment.
- `nmea.gd` ne lit que les messages 1, 2, 3, 5 : ni AtoN, ni SART, ni stations de base.

## Questions (avec leur défaut)
1. Limites par défaut : la notice ECDIS-E donne 0,2 NM et 10 min (UG 9-38), la note et la tâche 2 NM et 12 min.
   Défaut : 2 NM, 12 min.
2. Danger sur BCR/BCT (UG 9-10) ? Défaut : CPA/TCPA seuls.
3. Contour à l'échelle : la notice parle d'une largeur de 7,5 mm au moins (UG 9-4) ; défaut : longueur plus grande que
   le triangle.
4. Bow Thrusters : faut-il publier une mesure des propulseurs vers la fenêtre ECDIS (phrase NMEA) ? Défaut : absent.
5. Set and Drift calculé par l'ECDIS sur ses mesures : exception de la règle 2 à valider. Défaut : gardé.
6. Display Base selon le groupe de vue (DRGARE, UNSARE) plutôt que la table d'OpenCPN. Défaut : groupe de vue.
7. Attributs utiles absents du rendu pour Chart Query (à ajouter dans `rendu_s57.py`, non touché) : VERCLR, VERCCL,
   ELEVAT, NATSUR, QUASOU, EXPSOU, TECSOU, LITVIS, EXCLIT, DATSTA/DATEND, SORDAT ; qualité CATZOC (M_QUAL, aujourd'hui
   écarté comme méta). Défaut : liste à valider par l'agent principal.
8. Cible perdue dormante : pas de croix (UG 9-6), effacée à 7 min. Défaut gardé.

## Pour l'agent principal
- Docs : § 6.7 (étape 2 faite), § 6.10 (Set and Drift), question 7 ci-dessus pour `rendu_s57.py`.
- Les captures FA-170 en direct demandent un moyen d'allumer l'afficheur en essai (option d'essai ou clic simulé).

## Ce qu'ETDEL doit essayer
Sur le scénario de trafic de son choix, rôle `ecdis` : clic sur une cible (activée) puis encore (fiche) ; clic droit sur
elle (Set to Sleeping) ; Show Menu → Targets (Multiple Targets et tri, AIS Display, Limits) ; bouton `AIS` ; ERBL 1/2
puis clic sur leurs valeurs et molette ; clic droit carte → Adjust EBL/VRM1, Query Chart ; Query ; NAV Tools → Distance
Line (clics) ; bouton CID (Side Panel, Docking, HUD, déplacer un HUD par son titre, clic droit opacité) ; page Sea ;
Display Base tenu sur le chenal.

## Corrections de la relecture
1. Set and Drift : navire arrêté sur le fond (SOG < 0,01 m/s, pas de COG) = vecteur fond nul (`calculs_ecdis.gd`) ;
   assertion ajoutée : mouillé cap au Nord dans 2 nd de courant portant au Sud → set 180°, drift 2 nd.
2. Tirets découpés au rectangle visible (marge 20 px) : `_tirets` (EBL, vecteurs des cibles, Distance Line) découpe de
   Liang-Barsky, motif calé sur l'origine ; `_cercle_tirets` (VRM) ne parcourt que l'arc vu, rien si le cercle est hors
   cadre. `_dessiner_requete` : géométrie en coordonnées de carte faite une fois au choix de l'objet, dessinée sous
   `draw_set_transform_matrix(vue)` (bord en trait de 1 px). Images par seconde, ERBL 1 et 2 allumés : 1:500 → 596
   (minimum 567), 1:5 000 → 581 (541), 1:50 000 → 815 (759) ; à 1:500 et 1:5 000 c'est la trame d'Overscale qui coûte
   (déjà 410 à 600 à l'étape 1).
3. Enable Input décoché : `_analyser_cibles` ne garde aucune cible (ni dessin, ni liste, ni fiche, ni activation) ;
   vérifié (`--ecdis-essai ais=0`, option ajoutée).
4. Transversale du loch : NAN si l'avant ou l'arrière manque → tirets orange dans STW et Set and Drift. Vecteur sur
   l'eau : transversale inconnue prise nulle (vecteur sur la ligne de foi), gardé : c'est la seule vitesse sur l'eau
   connue, et la ligne STW du CID montre les tirets.
5. Multiple Targets : lignes refaites seulement si la suite des MMSI change, sinon textes et couleurs mis à jour en place.
6. BCR/BCT : la notice (UG 9-12, PDF p. 342) n'affiche BCR et BCT que si le temps et la distance de passage devant
   l'étrave sont positifs, sinon « --.- » : passage sur l'arrière = tirets. Logique inchangée, affichage « --.- ».
7. `nouvelle_session()` remet la fenêtre Distance Line à jour (et la liste des cibles).

Import Godot sans erreur ; serveur réel, 7 lancements, 0 « SCRIPT ERROR ». Captures refaites : `erbl`, `liste_cibles`,
`chart_query`, `cid_environment`.

## Références
### Documents utilisés
- Sperry Marine, *VisionMaster FT ECDIS-E User Guide* 65934012 rév. B (`docs/recherches/ecdis_visionmaster_ft_e_ug_65934012.pdf`) :
  UG 2-7, 2-12, 2-14, 3-25, 3-26, 4-67 à 4-71, 5-33, 5-34, ch. 9 (9-1 à 9-40), ch. 10, ch. 12.
- `docs/recherches/ecdis_visionmaster_ft.md` ; `docs/20_instruments.md` § 6.1, 6.6, 6.7.
- OpenCPN 5.14.2 : `s57data/chartsymbols.xml` (ARPAT, DNGHL, groupes de vue), `s57objectclasses.csv`,
  `s57attributes.csv` (catalogue OHI S-57 éd. 3.1, appendice A).
- Furuno FA-170, notice OME-44900-G § 1.8.4 (délais de perte).
- Tâche `.claude/taches/phileas_ecdis_cibles.md` ; rapports `phileas_ecdis_carte.md`, `phileas_ecdis_aspect.md`.
### Documents utiles
- OHI S-52 (PresLib éd. 4.0) ; CEI 62288 ; CEI 62388 ; ITU-R M.1371-5 ; OMI MSC.232(82).

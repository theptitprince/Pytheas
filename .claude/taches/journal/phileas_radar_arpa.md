<!-- ETDEL © 2026 — rapport : ARPA de Phileas Radar et ajouts d'ETDEL (molette, fiche multicible, mouvements, décentrage, Max View, index parallèles) (J20, 0.39.0) -->
# ARPA de Phileas Radar et ajouts — rapport

Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas`, branche `chantier/radar`, rien de commité. Serveur lancé depuis
`chantiers\radar` (lecture seule), arrêté par son PID. Scénarios et outils de contrôle hors dépôt (dossier temporaire).

## Fichiers (tous dans `poste/radar/`)
- **Nouveaux** : `arpa.gd` (poursuiteur) ; `trainees_vraies.gdshader` (traînées vraies sur une image du fond).
- **Modifiés** :
  - `video_radar.gd` : dernier rayon de chaque gisement depuis l'avant, son heure, le cap du gyro à sa réception, période du tour ;
  - `ppi.gdshader` : navire décentré, vidéo de portée supérieure à l'échelle, traînées vraies ;
  - `ecran_radar.gd` : ARPA, réglages à la molette, fiche multicible, mouvements, décentrage, Max View, index parallèles, touches PI et CENTRE.
- **Pas de moi** : `poste/applications.gd`, `poste/arguments.gd`, `poste/poste.gd` sont modifiés dans la copie de travail (14/11, 19 h 02, application `radar`) ; je n'y ai pas touché.

## Poursuite : méthode et sources
- **Relevés sur la vidéo brute seule**, à chaque passage de l'antenne sur la fenêtre de la cible (rayons de la fenêtre reçus depuis le tour précédent) :
  - seuil propre au poursuiteur, indépendant du gain, de la mer et de la pluie de l'écran (UG 7.8) : 12 dB au-dessus du bruit, ou médiane de la fenêtre + 13,6 dB dans le fouillis (ESTIME, P_fa ≈ 1,3·10⁻⁷ par case) ;
  - écho = cases contiguës au-dessus du seuil autour de la case la plus proche de la prédiction ; centre pondéré par l'excès ;
  - écho qui déborde la fenêtre : seuil relevé par paliers de 6 dB (un navire dans un fouillis étendu) ; s'il déborde encore, c'est une terre, pas de relevé ;
  - grille de lecture bornée (96 × 64 cases, survol à pas double) pour un coût constant quelle que soit l'échelle.
- **Passage au vrai** : relèvement du rayon + cap du gyro reçu avec ce rayon ; position rapportée à l'estime du navire tirée de la SOG et de la COG du GPS (MSC.192(79) § 5.25.1.1). La position vraie des navires n'est jamais lue.
- **Filtre** : α-β à mémoire croissante (moindres carrés d'une droite : α = 2(2n+1)/((n+2)(n+1)), β = 6/((n+2)(n+1)) ; Brookner, *Tracking and Kalman Filtering Made Easy*, 1998, chap. 1 et 6, non relu ici), plafonné à 40 relevés, ramené à 6 après deux résidus de plus d'une demi-porte (manœuvre). Méthode comparable à l'ARPA de Mayara (Apache-2.0), lue comme méthode, sans recopie.
- **Porte** (ESTIME) : 500 m pendant les 4 premiers relevés ; puis 150 m + 0,5° de gisement + 100 m par tour manqué.
- **Cycle de vie** (UG ch. 7–8) :
  - acquisition au clic gauche sur l'écho, échelles de 0,5 NM et plus, pas à moins de 0,25 NM, gyro exigé ;
  - numéros 1 à 60, trous comblés seulement après 60 ; TRACKS FULL à 60 cibles ;
  - symbole d'acquisition, puis vecteur et données après 16 bons relevés ;
  - clic droit sur une cible : abandon ; toutes abandonnées en veille, et 1 min après la perte du gyro ;
  - estime sous 0,25 NM ; LOST TARGET après 6 tours sans relevé, sans reprise ; abandon après 60 tours sans relevé ou au-delà de 40 NM.
- **CPA, TCPA, BCR, BCT** sur la position et la vitesse relatives filtrées. BCR et BCT : passage sur la ligne de foi prolongée sur l'avant, sinon `--.-`.
- **Alarme CPA/TCPA** : CPA < seuil et 0 < TCPA < seuil, vecteur établi. Seuils par défaut : 1,0 NM (UG 8.11) et 12 min (ESTIME).
- **Alarmes**, locales à la fenêtre :
  - symbole rouge clignotant jusqu'à l'acquittement, puis fixe ;
  - case d'alarme : la plus forte non acquittée en rouge clignotant, ALARMS rouge fixe, NO ALARMS vert ; clic gauche pour acquitter (UG 13.2–13.3) ;
  - ordre (ESTIME) : CPA/TCPA, LOST TARGET, TRACKS FULL, TM RESET.

## Précision face au tableau 3 de MSC.192(79) (§ 5.25.4.7.1)
**Essai** :
- scénario A, navire au 000 à 12 nœuds, échelle 6 NM (impulsion 0,7 µs), 8 min ;
- 7 cibles cinématiques en route droite : collision, croisement, rattrapé, rattrapant, routes opposées, deux navires qui se croisent ;
- acquisition par clics simulés à 20 s (`--radar-essai acquerir=…`) ;
- vérité lue du flux `etat` par un client de contrôle, pour juger seulement ;
- 95ᵉ centile des écarts sur tous les relevés à l'âge donné.

| Âge depuis l'acquisition | Route rel. | Vit. rel. | CPA | TCPA | Route vraie | Vit. vraie |
|---|---|---|---|---|---|---|
| 1 min (60–180 s, 7 cibles) | 0,66° | 0,28 nd | 0,036 NM | 0,29 min | 0,36° | 0,34 nd |
| Tableau 3, 1 min | 11° | 1,5 nd ou 10 % | 1,0 NM | — | — | — |
| 3 min (≥ 180 s, 5 cibles) | 0,88° | 0,23 nd | 0,024 NM | 0,27 min | 0,69° | 0,26 nd |
| Tableau 3, 3 min | 3° | 0,8 nd ou 1 % | 0,3 NM | 0,5 min | 5° | 0,5 nd ou 1 % |

- **Dans la tolérance** :
  - à 1 min : 100 % des relevés ;
  - à 3 min : 100 %, sauf le TCPA (98,4 % ; le rattrapant fait 0,56 min au 95ᵉ centile).
- **Relevés** à environ 50 m de la position vraie : biais du centre d'écho, vers l'extérieur (longueur d'impulsion et coque). Sans effet sur les vitesses.
- **Limites** :
  - un seul essai, centiles sur des relevés successifs corrélés et non sur des essais indépendants ;
  - cibles et navire en route droite, mer calme ;
  - les deux navires qui se croisent sont hors du calcul à 3 min (ci-dessous).

## Pertes et permutations observées
- **Masquage (scénario B)** :
  - chalutier qui passe derrière l'Île du Large, à 7 NM ;
  - dernier relevé à 202,3 s ; LOST TARGET à 217,4 s, soit 6 tours ;
  - symbole rouge à la dernière position, données en tirets (capture `arpa_cible_perdue`).
  - **Non observés** : l'abandon à 60 tours (352 s, au-delà de l'essai de 300 s) et la réapparition (vers 15 min). Une cible perdue n'est plus jamais extraite : elle ne peut pas être reprise seule.
- **Permutation (scénario D)** :
  - deux navires se croisent à 290 m l'un de l'autre, à 2,9 NM ;
  - à leur plus près, les deux pistes du premier ont sauté sur le second et l'ont gardé ;
  - c'est la permutation réaliste que demande la tâche.
- **Scénario A** :
  - les deux navires prévus pour se croiser se sont abordés dans le serveur (contacts) et se sont arrêtés ;
  - leurs deux pistes ont fusionné sur un même écho.
- **Écho de fouillis** :
  - un anneau d'échos entoure le navire vers 1 à 1,5 NM, mer calme, et suit le navire (voir « Pour l'agent principal ») ;
  - la cible prise dedans perdait des relevés ; corrigé par les paliers de seuil.
- **Essais sur le bureau d'ETDEL** : dans un essai, des acquisitions en trop sont apparues. Ce sont sans doute des clics dans la fenêtre d'essai, ouverte sur son bureau pendant qu'il travaillait.

## Coût
- **Poursuiteur, par tour d'antenne** (2,5 s), hors journal :
  - 7 cibles : 1,6 ms ;
  - 10 cibles : 1,0 ms ;
  - 60 cibles : 3,7 ms.
  - Une extraction coûte 0,1 à 0,5 ms.
  - Le poursuiteur ne tourne que tous les 32 rayons reçus, et seulement pour les cibles dont l'antenne a passé la fenêtre.
- **60 cibles** :
  - 15 navires acquis 4 fois chacun : 60 navires dépassent la ligne TCP maximale du protocole et le serveur refuse le scénario ;
  - le coût est le même par piste.
- **Images par seconde** (1 600 × 900, vsync coupé, gl_compatibility) :
  - 0 cible : 249 (233 dans une autre série) ;
  - 10 cibles : 215 ;
  - 60 cibles : 189 (minimum 156 sur une seconde) ;
  - 7 cibles et ajouts, captures : 213 à 241 ;
  - décentré avec la vidéo de l'échelle supérieure : 189 à 197.
- **Corrigés en route** :
  - le journal d'essai (`journal_arpa`) coûte environ 4 ms par ligne écrite : il sert aux essais seulement ;
  - les cercles fixes tracés en segments faisaient tomber les images par seconde à 150 : ils redeviennent un seul arc quand ils sont entiers dans le cercle ;
  - les alarmes ne sont réévaluées qu'avec la poursuite, plus à chaque image.
- **Ce qui coûte avec 60 cibles** : environ 1,3 ms par image, pour le dessin des symboles et des vecteurs (environ 150 tracés), pas pour le poursuiteur (3,7 ms par tour de 2,5 s). L'affichage reste très au-dessus de 60 images par seconde.

## Ajouts d'ETDEL
### Toute valeur chiffrée à la molette
- **Geste** :
  - clic gauche sur la valeur : elle passe en jaune ;
  - molette : pas fin ; Maj + molette : pas gros ;
  - clic gauche, ou 10 s sans action : valeur validée ; clic droit : valeur annulée ;
  - le glissé de la souris et le tracé dans le PPI restent.
- **Pas retenus** (ESTIME) :

| Valeur | Pas fin | Pas gros |
|---|---|---|
| EBL 1, 2 | 0,1° | 1° |
| VRM 1, 2 et distance d'un index parallèle | 0,01 NM jusqu'à 3 NM ; 0,02 à 6 ; 0,05 à 12 ; 0,1 à 24 (≈ échelle/300) | ×10 |
| Relèvement d'un index parallèle | 0,1° | 1° |
| GAIN, RAIN, SEA | 2 % | 10 % |
| Durée des vecteurs (1 à 60 min) | 0,5 min | 5 min |
| CPA LIMIT (0,1 à 6 NM) | 0,1 NM | 0,5 NM |
| TCPA LIMIT (1 à 60 min) | 0,5 min | 5 min |
| TRAILS (OFF, SHORT, LONG) | un cran | un cran |
| RANGE (clic sur la case RANGE) | une échelle | une échelle |

- Contrôle hors serveur (script Godot temporaire, retiré) : 27 vérifications sur 27, avec crans fins et gros, annulation, validation, validation après 10 s, ainsi que les index parallèles, CENTRE, Max View et les refus de mouvement.

### Fiche cible
- **Liste des fiches** : un clic sur l'en-tête TARGET (gauche ou droit) ouvre la liste SINGLE TARGET, MULTI TARGET BY CPA, MULTI TARGET BY RANGE.
- **Fiche multicible** (UG 7.22) : 6 cibles au plus, numéro, CPA et TCPA.
  - Par CPA : TCPA négatifs exclus, vecteur établi ; par distance : toutes les cibles.
  - Valeurs en alarme en rouge.
  - Numéro et carré de fiche sur chaque cible listée.
  - Un clic sur une ligne repasse en fiche simple sur cette cible.
- **Seuils** CPA LIMIT et TCPA LIMIT :
  - clic gauche ou droit sur la ligne CPA ou TCPA : le seuil s'affiche en jaune et se règle à la molette ;
  - alarme quand CPA < seuil et 0 < TCPA < seuil.

### Mouvements RM(R), RM(T), TM (UG 5.4–5.5, 13.6)
- **Sélection** :
  - clic gauche : RM(R) → RM(T), puis RM(T) ↔ TM ; RM(R) par la liste (clic droit) ;
  - RM(T) et TM dès 0,5 NM (en dessous, RM(R) le temps qu'il faut) ;
  - TM en N UP seulement, avec le GPS ; sinon refusé, et en H UP le TM devient RM(T).
- **RM(T)** : traînées vraies, libellé T TRAILS. Les traînées sont tenues sur une image du fond (2 048² texels, 6 rayons de côté), où l'estime du navire (GPS) est retirée.
- **TM** :
  - le navire se déplace sur le PPI d'après la SOG et la COG du GPS, orienté par le gyro ;
  - alarme TM RESET à 60 % du rayon, navire qui s'éloigne du centre (ESTIME) ;
  - recalage aux 2/3 du rayon, à l'opposé de la route.
- **Vecteurs** : la case VECTORS passe en orange quand son mode diffère du mouvement : T en RM(R), R en RM(T) et en TM (l'image du PCBME montre R VECTORS orange en RM(T)).

### Décentrage, CENTRE, Max View (UG 3.20–3.21)
- **Décentrage** : dans tous les mouvements, on glisse le navire, saisi à 8 unités de son origine, jusqu'aux 2/3 du rayon.
- **CENTRE** : clic gauche, recentre.
- **Max View** : clic droit sur CENTRE, puis MAX VIEW. Décentrage de 2/3 du rayon à l'opposé du cap (H UP), ou de la route fond (N UP ; du cap si la COG manque).
- **Restent rapportés au navire** : cercles fixes, EBL, VRM, index parallèles, cible ARPA, lecture du curseur, ligne de foi.
- **Vidéo quand le navire est décentré** : la plus petite échelle du radar qui couvre 1 + décalage, par exemple 12 NM pour un écran à 6 NM.
  - Le PPI rapporte cette vidéo à l'échelle affichée.
  - La résolution est divisée par deux, mais 21,7 m par case à 12 NM restent sous le pixel d'un écran de 6 NM.

### Index parallèles (UG ch. 11)
- **Touche PI** :
  - clic droit : affichage marche/arrêt ;
  - clic gauche : menu à la place de la fiche, avec DISPLAY, ADD LINE, REMOVE LINE, REMOVE ALL LINES (ACCEPT), LINE BEING EDITED, TYPE, RANGE, T BRG ou R BRG avec la réciproque, EXIT INDEX LINES.
- **Lignes** :
  - 5 au plus ; types SOLID, 1:1, 3:5, 1:4 ;
  - ligne en édition en magenta avec son pivot, les autres en bleu clair ;
  - tirées par le pivot (distance) ou tournées autour du pivot, dans le PPI ;
  - distance et relèvement à la molette.
- **Repère** : relèvement vrai en N UP, relatif en H UP ; affichage coupé quand on change de présentation ou qu'on passe en veille ou en émission (UG 11.2).
- **Hors de cette version** : LOAD, SAVE, UNLOAD, et la touche EDIT (l'édition est ouverte tant que le menu l'est).

### Touches du bas à droite
Seules PI (première rangée), CENTRE et BRILL (dernière rangée) sont dessinées, à leur place sur l'image du PCBME. Elles sont visibles sur toutes les captures.

## Captures (`D:\CLAUDE_CODE\_SIMU\captures\radar\phileas\`)
- **ARPA** :
  - `arpa_vecteurs_t_fiche_cpa_regle` : vecteurs T, orange en RM(R), avec vecteur du navire ; fiche ; CPA LIMIT en réglage, en jaune ;
  - `arpa_vecteurs_r_alarme` : vecteurs R, deux alarmes CPA/TCPA, triangles rouges ;
  - `arpa_alarmes_acquittees_multicible` : ALARMS fixe, fiche MULTI TARGET BY CPA, numéros sur les cibles ;
  - `arpa_cible_perdue` : LOST TARGET.
- **Mouvements** :
  - `rmt_trainees_vraies` : RM(T), T TRAILS LONG, N UP ;
  - `tm_avant_recalage` : TM RESET, navire à 60 % du rayon ;
  - `tm_apres_recalage` : navire reparti à l'opposé de sa route ;
  - `maxview_rmr_hup`, `maxview_tm_nup`.
- **Décentrage et index parallèles** :
  - `decentre_rmr_hup` : décentrage posé par l'option d'essai, équivalent du glissé ; avec EBL et VRM rapportés au navire ;
  - `pi_hup`, `pi_nup_edition` : menu ouvert, ligne magenta et pivot, T BRG en réglage ;
  - `pi_hup_cap090`, `pi_nup_cap090` : cap au 090, les mêmes lignes en relatif et en vrai.
- **Molette** : `molette_vrm`, VRM 1 en réglage, en jaune.
- **Comparaison avec `radar_sperry_bridgemaster_e_pcbme.jpg`** :
  - fiche alignée sur celle du PCBME : lignes de 17 unités, valeur alignée à droite, unité en colonne ;
  - case VECTORS à sa place, au-dessus de TRAILS, en orange quand son mode diffère du mouvement ;
  - CPA/TCPA rouge dans la case d'alarme ; carré à coins et numéro en bas à gauche, comme la cible 3 du PCBME.
  - Restent : les filets simples, la police, et l'absence de la zone OWN POSITION.

## Écarts avec la notice
- **Formes des symboles ARPA** : les figures de l'UG ne se lisent pas en texte.
  - Pris de la CEI 62288 et de SN.1/Circ.243/Rev.2 : cercle en segments pendant l'acquisition, cercle de la cible suivie, cercle barré rouge de la cible perdue.
  - Pris de l'image du PCBME : carré à coins de la fiche, triangle rouge d'alarme CPA/TCPA.
- **Lignes de vecteur** vertes ; seule la case VECTORS passe en orange (UG 5.7 et image du PCBME). La tâche disait « vecteur orange ».
- **Fiche et seuils** :
  - en-tête de la fiche : un clic ouvre la liste (demande d'ETDEL) ; l'UG bascule entre fiche simple et dernière multicible ;
  - seuils CPA et TCPA : un clic ouvre le réglage, au lieu de « tenir pour voir » (le seuil s'affiche en jaune pendant le réglage).
- **TRAILS** : clic, puis molette ; l'UG ouvre une liste au clic gauche. PERM et RESET sont absents.
- **Pistes et vidéo** : une piste hors de la vidéo reçue (échelle réduite après l'acquisition) est suivie à l'estime, sans tour compté. Le BME poursuit jusqu'à 40 NM sur sa propre vidéo.
- **Navire décentré** : la vidéo vient de l'échelle supérieure du radar, alors que l'appareil allongerait le balayage.
- **Traînées vraies** : effacées à chaque réancrage de l'image du fond, soit tous les 4/3 de rayon parcourus.
- **Hors de cette version** : touches EDIT, SAVE, LOAD et UNLOAD des index parallèles ; touches AZ, TOOLS, TARGET, SYSTEM, NAV, TRIAL, MAPS ; C UP ; AIS ; zones d'acquisition ; positions passées ; pistes envoyées au serveur et TTM.

## Questions (avec leur défaut)
1. **Alarmes du radar** non transmises au serveur, ni au conning, ni à l'instructeur. Défaut : locales à la fenêtre.
2. **Piste hors de la vidéo reçue** : défaut, à l'estime sans compter de tours. Autre choix : LOST TARGET après 6 tours.
3. **Vidéo d'un PPI décentré** : défaut, l'échelle supérieure. Autre choix : une portée libre dans le message `radar` (1 + 2/3 × échelle), changement de protocole à l'agent principal.
4. **Impulsion quand le navire est décentré** : le serveur la choisit d'après la portée de la vidéo (plus longue). Défaut : tel quel.
5. **Formes des symboles ARPA** et teintes (magenta, bleu clair, orange) : à confirmer par ETDEL. Défaut : celles ci-dessus.
6. **Seuil TCPA par défaut 12 min**, étendues des seuils (0,1 à 6 NM ; 1 à 60 min) et pas de molette. Défaut : valeurs ci-dessus.
7. **Constantes ESTIME du poursuiteur** (porte, seuil, paliers, mémoire de 40 relevés). Défaut : valeurs actuelles.
8. **Permutation à 290 m** : acceptable comme comportement d'ARPA ? Défaut : oui. Une association globale la réduirait.
9. **Première cible acquise** placée dans la fiche vide. Défaut : oui.
10. **TM RESET à 60 % du rayon**, et ordre des alarmes. Défaut : valeurs actuelles.

## Pour l'agent principal
- **Serveur radar, anneau d'échos** : un anneau entoure le navire vers 1 à 1,5 NM.
  - Conditions : mer calme, sans vent, scénario A en zone d'essai.
  - Il suit le navire (visible sur `arpa_vecteurs_r_alarme`) et ressemble aux lobes du trajet réfléchi. À regarder.
- **Protocole, limite de ligne** : un scénario de 60 navires dépasse la ligne TCP maximale (210 Ko pour 65 Ko), et le serveur refuse de s'ouvrir. Cela limite les essais à 60 cibles réelles.
- **Fichiers d'un autre agent** : `poste/applications.gd`, `arguments.gd`, `poste.gd` sont modifiés dans la copie de travail, pas par moi.
- **Documents à mettre à jour** : `docs/20_instruments.md` § 6.3 et `docs/50_postes.md` § 11.4 (ARPA, mouvements, décentrage, Max View, index parallèles, molette) ; questions ci-dessus.
- **Clé `--radar-essai`** étendue pour les essais et captures :
  - `acquerir`, `journal_arpa`, `bilan_arpa`, `acquitter` ;
  - `vecteurs`, `duree_vecteurs`, `cpa`, `tcpa`, `fiche` ;
  - `mouvement`, `decalage`, `maxview` ;
  - `pi`, `pi_menu`, `reglage`.

## Ce qu'ETDEL doit essayer
- **ARPA** : serveur avec `--radar`, Phileas en rôle radar, TRANSMIT, échelle de 6 NM.
  - Clic gauche sur un écho : acquisition ; vecteur au bout d'environ 40 s.
  - Clic gauche sur une cible suivie : elle passe dans la fiche ; clic droit : abandon.
  - En-tête TARGET : fiche multicible.
  - CPA ou TCPA : clic, puis molette.
  - T/R VECTORS ; durée à la molette.
  - Alarme, puis acquittement.
- **Molette sur chaque valeur** : EBL, VRM, RANGE, TRAILS, GAIN, SEA, RAIN ; Maj pour le pas gros ; clic droit pour annuler.
- **Mouvements** : RM(T) et TM en N UP, à 1,5 NM ou 3 NM.
- **Décentrage** : glisser le navire ; CENTRE ; Max View par clic droit sur CENTRE.
- **PI** : clic gauche pour le menu, ADD LINE ; tirer le pivot ; tourner la ligne ; RANGE et BRG à la molette ; clic droit sur PI pour l'affichage.
- **Pertes et permutations** : faire passer une cible derrière une terre ; faire se croiser deux cibles proches.


## Corrections après les essais d'ETDEL (même passe, rien de commité)
- **TRAILS** (UG 5.8–5.9) :
  - modes SHORT, LONG, PERM, plus OFF et RESET ;
  - traînées éteintes : un clic gauche sur la case les rallume à la dernière durée (SHORT au premier usage) ;
  - clic gauche sur la durée, à droite de la case : réglage à la molette, crans SHORT → LONG → PERM (OFF n'est pas un cran) ;
  - clic droit sur la durée : liste SHORT, LONG, PERM, OFF, RESET ; clic droit sur le libellé : OFF, la durée étant gardée ;
  - pendant un réglage, le clic droit annule d'abord le réglage ;
  - RESET garde le mode, efface les traînées et remet le compteur à zéro ;
  - compteur : durée maximale pendant 3 s après un choix (ESTIME), puis temps de montée, puis durée maximale ; PERM affiché au-delà de 99 min.
- **BRILL retiré** : palette DAY seule ; palettes NIGHT et uniforme `intensite` du PPI supprimés.
- **Touches du bas** :
  - TARGET, PI, CENTRE sur une ligne, aux trois dernières places de la rangée du bas de l'image du PCBME ;
  - menu ouvert : sa touche de sortie (EXIT TARGET, EXIT INDEX LINES) remplace toute la rangée ; la ligne EXIT a quitté la liste du menu ;
  - un clic à l'endroit de la touche du menu ouvert tombe sur la touche de sortie et ferme donc le menu. **Écart** : sur l'appareil, la touche de sortie est séparée.
- **Touche TARGET** (UG 8.2–8.11) :
  - clic gauche : menu TARGET (LIMITS & SETTINGS avec CPA LIMIT et TCPA LIMIT, à la molette ou au pavé ; CANCEL TRK TARGETS après ACCEPT) ;
  - clic droit : affichage des cibles marche/arrêt (TARGET DISPLAY).
- **Pavé numérique** (UG 5.7, 6.2–6.7, 7.21, 11.5, 15), au clic droit sur une valeur :
  - valeurs : EBL et VRM, durée des vecteurs, CPA et TCPA (fiche et menu), distance et relèvement d'un index ;
  - touches : chiffres, point, DEL, ENTER, CANCEL ; clavier accepté ;
  - saisie bornée : hors de l'étendue, refusée avec « ENTRY OUT OF RANGE » en jaune dans la case du bas ;
  - clic droit ou clic hors du pavé : fermé sans changement ;
  - bornes : EBL et relèvement d'index 0 à 359,9° ; VRM et distance d'index 0 à 24 NM (ESTIME) ; vecteurs, CPA et TCPA selon leurs étendues.
  - **Manque** : le clic droit sur le libellé EBL 2 ou VRM 2 (OFFCENTRE, CARRY, DROP, UG 6.5) n'est pas fait.
- **Fiche cible** : clic gauche sur l'en-tête, affichage suivant (SINGLE → BY CPA → BY RANGE) ; clic droit, la liste.
  - Lignes CPA et TCPA (UG 7.20–7.21) :
    - clic gauche tenu : la limite s'affiche en jaune, puis la mesure revient au relâchement ; rien ne se règle ;
    - clic droit : pavé pour entrer la limite ;
    - ni molette ni réglage au clic simple ; molette et pavé restent dans TARGET > LIMITS & SETTINGS.
  - BCR et BCT : affichage seul, sans limite ni alarme dans cette version.
- **Navire décentré** :
  - cercles fixes au pas RR jusqu'au bord le plus éloigné du cercle vidéo, coupés au bord ;
  - échelle de relèvement rapportée au navire : chaque graduation est posée où la demi-droite partie du navire coupe le bord (décision d'ETDEL) ; chiffres sautés quand ils sont à moins de 30 unités les uns des autres ;
  - vidéo, traînées, EBL, VRM et index vont jusqu'au bord.
- **LOST TARGET** (décision d'ETDEL, la notice est muette) :
  - avant l'acquittement : symbole rouge clignotant à la position prédite ;
  - acquittement (case d'alarme, une à une, ou général) : cible abandonnée ; son numéro n'est pas repris avant le maximum.
- **Contrôles** :
  - import sans erreur ;
  - images par seconde, navire décentré (cercles et graduations coupés au bord) : environ 140, contre 210 à 240 centré ;
  - contrôles hors serveur (scripts Godot temporaires, retirés) : TRAILS 10/10, puis traînées, menus, touches de sortie, pavé et vecteurs 22/22 ;
  - essais réels (serveur `--radar` du chantier `radar`, ports libres, arrêté par PID), fenêtres posées hors de l'écran (`--position -6000,-6000`), fermées seules.
- **Captures** : `trails_clic`, `trails_perm_compteur`, `touches_target_menu`, `menu_pi_exit`, `pave_ebl`, `decentre_cercles`, `decentre_graduations`, `fiche_defilement`, `fiche_limite_maintenue`, `lost_target_avant`, `lost_target_acquittee`.

## Références
### Documents utilisés
- Sperry Marine, *BridgeMaster E Radar User Guide* 65800010A-6, Rev. A, 2003 (ch. 3, 5, 7, 8, 11, 13), https://www.bmemarine.com/wp-content/uploads/CD65800010A-6_Rev_A_-_User_Manual.pdf
- OMI, résolution MSC.192(79), *Revised performance standards for radar equipment*, 2004, § 5.25, tableau 3, § 5.29 et glossaire, https://law.resource.org/pub/us/cfr/ibr/inc/imo/imo.msc.192.2004.pdf
- OMI SN.1/Circ.243/Rev.2 (symboles radar et ARPA), d'après une recherche, texte non relu en entier ; CEI 62288.
- Brookner E., *Tracking and Kalman Filtering Made Easy*, Wiley, 1998 (filtre g-h à mémoire croissante).
- `docs/recherches/radar_bridgemaster_e.md` ; `docs/recherches/ressources_libres.md` § 9.5 (Mayara, filterpy) ; `docs/20_instruments.md` § 6.3 ; `docs/00_cadre.md` § 2 ; image d'ETDEL `docs/references_visuelles/radar_sperry_bridgemaster_e_pcbme.jpg`.
- `chantiers\radar\pytheas\commun\PROTOCOLE_RESEAU.md` (§ 5 `radar`, § 7 `etat` et vidéo radar) ; `.claude/taches/journal/phileas_radar_ecran.md`.

### Documents utiles
- Mayara, `docs/internals/arpa.md` (Apache-2.0), https://github.com/MarineYachtRadar/mayara-server
- filterpy (MIT), https://github.com/rlabbe/filterpy
- CEI 62388 (essais des radars de navire, scénarios de poursuite).

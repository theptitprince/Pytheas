Rapport — navires 0.26.0 : fardage de l'E-Flexer, yeux des modèles générés, hauteur d'œil, cohérence géométrique (agent navires, 12/11/2026)

**Fichiers modifiés**
- Pytheas `navires/ferry_eflexer/navire.toml` :
  - `[vent]` mesuré sur le modèle généré, exporté (`outils/exporter_navire.gd`, niveau standard) puis projeté comme un modèle reçu (méthode d'`estimer_navire.fardage`, mailles L_OA/2500), méthode et commandes en commentaire :

    | Clé | Avant (moyenne de la catégorie « Pas ») | Après (modèle 3D) |
    |---|---|---|
    | A_F | 859 m² | 851,7 m² |
    | A_L | 5 337 m² | 5 331,4 m² |
    | A_OD | 2 562 m² | 2 376,8 m² |
    | C | −2,15 m | −1,215 m |
    | H_C | 13,73 m | 13,341 m |
    | H_BR | 31,32 m | 26,6 m (toit : yeux 25,5 − 1,70 + 2,80) |

  - `[sources] vent` : tableau 3 et mesure sur le modèle, au lieu des moyennes du tableau 2 ;
  - `[silhouette] chateau_hauteur` 12,5 → 12,6 m (toit 26,6 m, celui de la photographie, `TOIT_REEL_EFLEXER`) ;
  - `[postes_de_vue]` : `z_feu_cote` 26,85 → 26,95 m (toit + 0,35) ; plages 15,8 → 15,7 m (pont 14,0 + 1,70) ; yeux 25,5 m gardés (§ 8.6).
- `navires/kvlcc2/navire.toml` `[postes_de_vue]` : `x` −90,5 → −88,7 m (façade de la timonerie et des ailerons sur celle du château, −87,5 m, 79 m de l'arrière comme le dit la fiche ; le modèle laissait 1,8 m de pont devant la timonerie) ; `hauteur_oeil` 27,8 → 27,7 m (plancher 26,0 m, toit du 6e niveau) ; plages 13,8 → 13,7 m (pont 12,0 m).
- `navires/ferry_hiroshima/navire.toml` : `hauteur_oeil` 14,8 → 14,7 m (plancher 13,0 m, toit 15,8 m = H_BR) ; plages 8,6 → 8,5 m (pont 6,8 m) ; `x` 29,0 m gardé (façade de la timonerie à 30,2 m, en retrait de l'avant arrondi du pont à 32 m, qui ne peut pas la porter plus en avant).
- `navires/peche_chalutier/navire.toml` : `hauteur_oeil` 5,1 → 5,0 m (shelter 3,3 m) ; plages 5,24 → 5,14 m et 3,0 → 2,9 m (ponts 3,44 et 1,2 m). (Note du chalutier retirée de `[fiche]` : changement d'une autre tâche, déjà présent, non touché.)
- `pytheas/outils/importer_modele.py` : `HAUTEUR_YEUX` 1,8 → 1,7, commentaire et en-tête (plancher 1,70 m sous les yeux).
- `pytheas/outils/estimer_navire.py` : H_BR = `hauteur_oeil − HAUTEUR_YEUX + TOIT_TIMONERIE` (constantes d'`importer_modele`) au lieu de `hauteur_oeil + 1,0`. Fichier du périmètre de l'agent, pas nommé par la tâche : sans lui, la règle des 1,70 m ne serait pas appliquée partout.
- Phileas `socle/postes_vue.gd` : `HAUTEUR_YEUX` = 1,7, seule définition de Phileas (ESTIME, décision d'ETDEL du 12/11/2026).
- `navires3d/gabarits.gd` : `HAUTEUR_YEUX := PostesVue.HAUTEUR_YEUX`, plus de 1,8 en dur ; commentaire de la timonerie.
- `navires3d/vitrine.gd` : 1,8 en dur des plans « coherence_ » remplacé par `Navire3D.Gabarits.HAUTEUR_YEUX`. Fichier hors de la liste de la tâche, mais c'était un double de la règle.
- `navires3d/navire_3d.gd` : passerelles de référence (`REFERENCES`, copie des fiches pour les maquettes) mises aux nouvelles valeurs (KVLCC2 x et yeux, E-Flexer `chateau_hauteur`, ferry et chalutier yeux). Fichier hors de la liste de la tâche, déjà modifié par une tâche voisine ; seules ces 4 lignes sont de moi.
- Nouveau, non publié (`tests/` est ignoré par git dans Phileas) : `Phileas/tests/coherence_navires3d.gd`, essai lancé ainsi :
  `godot --headless --path ..\Phileas --script res://tests/coherence_navires3d.gd [-- --navire <nom>]`
  - Il porte sur le registre des pièces d'`atelier.gd`, au dehors et au dedans, pour les quatre modèles générés.
  - Vérifications :
    - pièces isolées, à chaque niveau de détail ;
    - supports portés : pied d'un poteau, haut d'un câble, deux bouts des consoles et des bras de feux ;
    - montants posés sur l'allège et arrêtés au linteau ;
    - lanternes d'une seule pièce, posées sur leur support ;
    - yeux : façade de la timonerie 1,2 m devant, plancher posé sur le pont au-dessous, ailerons et plages à 1,70 m du sol mesuré sous l'œil, points au bordé à 0,3 m du livet.
  - Code de sortie 1 au moindre défaut.

**Vérifications**
- Godot : `godot --headless --path Phileas --import` passe sans erreur.
- Essai de cohérence : 14 719 vérifications, 0 défaut, en 3 s.
  - Il détecte bien les défauts : les anciennes cotes rendent 6 défauts (plancher du KVLCC2 et du chalutier 0,10 m au-dessus de leur pont, plages du ferry et de l'E-Flexer à 1,80 m) ; une pièce isolée, un poteau dans le vide, un montant décollé de l'allège et une lanterne en deux pièces, injectés, sont tous signalés.
  - Les fiches ont été restaurées après l'essai.
- Les 18 fiches se relisent (`lire_navire`, `fiche_navire`, feux). Les quatre scénarios de capture chargent l'E-Flexer, ce qui valide son `[vent]`.
- Vues de la vitrine refaites (`--vues`) pour `kvlcc2`, `ferry_hiroshima`, `peche_chalutier` et `ferry_eflexer`, dans `navires/<id>/` ; profil du KVLCC2 regardé : timonerie au droit de la façade du château.
- Captures dans `D:\CLAUDE_CODE\_SIMU\captures\yeux_0_26_0\`, prises avec le serveur (ports libres, sans journaux ni NMEA) et la vue 3D de Phileas, au champ de 75°, à midi. Toutes regardées, rien d'anormal :
  - `<navire>__timonerie.png` pour les quatre navires ;
  - `<navire>__tribord_150.png` pour les trois grands : aileron tribord, regard à 150°, site −20° ;
  - `peche_chalutier__tribord.png` : vitre latérale ;
  - `ferry_eflexer__plage_avant_tribord.png` et `peche_chalutier__plage_arriere_tribord.png`.
- Banc de l'E-Flexer : voir ci-dessous.

**Banc de l'E-Flexer (règle 1 : changement de physique chiffré et signalé ; aucun coefficient ni calage retouché)**

Commande : `.venv\Scripts\python.exe -m pytheas.banc_essais --navire ferry_eflexer --complet --rapport --sortie %TEMP%\banc_navires_0_26` (15 min 23 s), comparée à la section E-Flexer de `%TEMP%\banc_machine_0_26`.

Synthèse identique : 23 essais, 177 mesures, 111 conformes, 0 écart consigné, 0 non conforme, 66 relevés. Seules ces lignes diffèrent :

| Essai | Avant | Après | Écart |
|---|---|---|---|
| E3-3, vent de 40 nœuds par le travers, navire tenu : gîte | +2,45° (formule +2,48°) | +2,62° (formule +2,65°) | +7 %, conforme |
| E3-3, navire libre après 600 s : gîte | +2,38° | +2,60° | +9 %, conforme |
| E3-3, navire libre après 600 s : dérive | 3,01 nœuds | 3,14 nœuds | +4 % |
| E3-3, navire libre après 600 s : cap | +1° | +7° | +6° |
| Pilote, vent de 30 nœuds du travers (dépassement ; cap tenu) | 0,81° ; 41 s (+30°) · 1,69° ; 97 s (+90°) | 0,78° ; 40 s · 1,67° ; 96 s | ≤ 0,03° et 1 s, conforme |
| E1 (résistance de l'air propre comprise) : V(85 %) / V(90 %) | 22,191 / 22,540 nœuds | 22,194 / 22,543 nœuds | +0,003 nœud ; 22,4 nœuds à 87,9 % au lieu de 88,0 % (calage `delta_C_A` gardé) |
| E2, une ligne en drapeau | 18,296 nœuds | 18,299 nœuds | +0,003 nœud |
| Point d'autopropulsion J1 : pas | 0,941856 | 0,941703 | −0,02 % |

- Giration et zig-zags J1, gîte en giration (E3-2), arrêts, évitage, crabe, spirales, petits fonds : identiques. Le modèle comparé J1 n'a pas de module vent, et le changement de pas n'apparaît pas aux décimales du rapport.
- Effet sur les coefficients de Fujiwara :
  - travers : C_Y +4,6 %, C_K +7 % ;
  - vent de trois quarts arrière (120°) : C_X passe de −0,14 à −0,42, effet de H_BR plus bas sur A_L/(L·H_BR) et A_F/(B·H_BR) ;
  - vent debout : C_X −0,480 → −0,475.

**Laissé, et ce qui doit être fait hors de mon périmètre**
- Serveur, `pytheas/serveur/feux_navire.py` (hors périmètre) :
  - `HAUTEUR_YEUX = 1.8` y reste. Les ponts des plages s'en déduisent : sur le KVLCC2, pont 11,9 m au lieu de 12,0 m, donc feux de poupe et de mouillage 0,1 m plus bas, jusqu'à son passage à 1,7.
  - Les feux de côté des ailerons ouverts sont « 0,4 m sous les yeux » : ils descendent de 0,1 m avec les yeux (KVLCC2 27,3 m, ferry 14,3 m ; ceux du chalutier, au toit − 0,6 m, ne bougent pas). L'essai de cohérence les trouve toujours portés.
- Les 12 navires à modèle reçu ont toujours `hauteur_oeil` = plancher + 1,80. Avec la règle à 1,70, Phileas et l'import placent leur plancher 0,10 m au-dessus de celui du modèle.
  - Correction : retirer 0,10 m à `hauteur_oeil` et aux plages de leurs fiches. Leur H_BR ne change alors pas (nouvelle formule d'`estimer_navire`), ni la boîte de la passerelle, donc pas de réimport.
  - Leurs feux de côté (yeux − 0,4) descendraient alors de 0,1 m par rapport aux bras ajoutés à l'import, sauf si la règle de `feux_navire` passe à « plancher + 1,3 ».
  - Hors de la liste de la tâche, à décider par l'agent principal.
- Phileas `poste/vue3d/timonerie.gd`, ligne 8 : le commentaire dit encore « plancher 1,80 m sous les yeux » (dossier interdit à cette tâche).
- Documents à mettre à jour :
  - doc 40 § 8.6 (relevé `hauteur_oeil` = plancher + 1,70 ; plages : pont + 1,70 ; timonerie : plancher 1,70 m sous les yeux) ;
  - doc 40 § 8.7 (E-Flexer `z_feu_cote` = 26,95 m) ;
  - doc 40, À faire 0.26.0 : 3 points faits ;
  - doc 10, À faire 0.26.0 : fardage de l'E-Flexer fait, écart ci-dessus ;
  - `docs/recherches/ferry_eflexer_estime.md` (fardage), `j8_navires_3d.md` § 3 et `j12a_passerelle_3d.md` § 3–4 (1,80 m) ;
  - CHANGELOG « En cours ».
- Fiches PDF de manœuvre (zone masquée, depuis les yeux) : pas refaites, car la tâche ne le demandait pas.

**Doutes**
- KVLCC2 : la timonerie avance de 1,8 m sur le château pour coller à la position de la fiche (« façade (ailerons) à 79 m de l'arrière »). Le modèle change un peu d'aspect alors qu'ETDEL l'avait jugé bon ; c'est visible sur le profil et sur la capture de la timonerie. Pour revenir en arrière, il suffit de remettre `x` = −90,5 m.
- Ferry de 100 m : x est gardé, car le pont du dessous, arrondi à l'avant, ne peut pas porter une façade à 32 m.
- E-Flexer : A_F/(B·H_BR) = 1,15, contre 0,99 en moyenne pour la catégorie de Fujiwara. Mâts et radar dépassent le toit. Le rapport sort probablement de l'étendue de la régression ; je n'ai pas pu le vérifier, faute d'avoir le tableau 2 sous la main.
- L'essai de cohérence ne construit qu'au niveau standard, pas au niveau compatibilité (seule la finesse change ; les niveaux de détail sont couverts). Le mobilier de `vue3d/timonerie.gd` n'est pas compris.

## Suite (demande de l'agent principal : règle de 1,70 m partout)

**Fichiers modifiés**
- Les 12 navires à modèle reçu (`navires/<id>/navire.toml`, `[postes_de_vue]`) : `hauteur_oeil` et plages abaissés de 0,10 m.
  - Navires : `conteneurs_blandine_delmas`, `conteneurs_cma_cgm_marco_polo`, `conteneurs_elance`, `ferry_barfleur`, `ferry_cote_d_opale`, `ferry_pride_of_kent`, `peche_chalutier_20m`, `peche_chalutier_use`, `petrolier_panamax`, `petrolier_vlcc`, `roulier_coraggio`, `transporteur_voitures_k`.
  - Commentaire de méthode : « plancher (pont) du modèle + 1,70 m ».
  - Exemples : VLCC 23,3 → 23,2 m et plages 8,0 → 7,9 m ; Marco Polo 43,1 → 43,0 m ; transporteur K, plages 26,29 → 26,19 m.
  - Plancher et ponts relevés sur les modèles inchangés, donc H_BR inchangé (yeux + 1,10 = ancien yeux + 1,00), même boîte de passerelle à l'import, pas de réimport.
- `pytheas/serveur/feux_navire.py` :
  - `HAUTEUR_YEUX = 1.7` ; les ponts des plages déduits restent au même niveau.
  - Feux de côté d'un aileron ouvert : plancher + `COTE_SUR_PLANCHER` (1,4 m), au lieu de « yeux − 0,4 ».
  - Le repère de l'annexe I 2 g du feu de mât avant, qui était `max(yeux, feu de côté)`, devient `max(plancher + REPERE_COTE (1,8 m), feu de côté)`. Sans cela, le feu de mât des navires où cette règle commande (pétroliers, Pride of Kent…) serait descendu de 0,13 m.
  - En-tête du module à jour. Les changements d'une autre tâche déjà présents dans ce fichier (statuts du trafic) ne sont pas touchés.
- `Phileas/poste/vue3d/timonerie.gd`, ligne 8 : « plancher 1,70 m sous les yeux ».

**Position publiée des feux des 16 navires joués**
- Comparaison faite par `feux_navire`, sur les fiches lues par `tomllib`, identiques à `fiche_navire` :
  - avant : fiches du dernier commit pour les quatre navires générés, sur disque pour les autres, et `feux_navire.py` avant modification ;
  - après : tout sur disque.
- 14 navires : aucun feu ne bouge.
- E-Flexer : 9 feux bougent, conséquence du toit à 26,6 m (yeux gardés à 25,5 m, plancher 23,8 m), fait à la première étape :

  | Feu | Avant | Après |
  |---|---|---|
  | côté | 26,85 m | 26,95 m |
  | mât avant | 32,13 m | 32,27 m |
  | manœuvre | 34,13 m | 34,27 m |
  | mât arrière | 36,63 m | 36,77 m |
  | colonne (rouge 4 à rouge 1) | 30,5 à 36,5 m | 30,6 à 36,6 m (+0,10) |

- KVLCC2 : 6 feux bougent en x seulement, hauteurs inchangées. Cause : timonerie avancée sur la façade du château, première étape.
  - Feux de côté : −90,5 → −88,7 m.
  - Colonne : −92,5 → −90,7 m.

**Vérifications**
- `pytest tests/navires tests/scenarios/test_feux_trafic.py` : 473 réussis, 3 échecs attendus.
- `pytest tests/serveur` : 162 réussis.
- `pytest tests/scenarios/test_statut_trafic.py` : 24 réussis.
- Aucun fichier de l'agent validation touché.
- `godot --headless --path Phileas --import` passe sans erreur.
- Essai de cohérence : 14 719 vérifications, 0 défaut.

**Reste, doutes**
- Sur les petits navires, `x` (façade à hauteur des yeux) et `y_aileron` (flanc de la timonerie mesuré à hauteur d'œil) ont été relevés 0,10 m plus haut ; je ne les ai pas remesurés. L'écart est au plus de 3 cm sur une vitre inclinée de 15°.
- Docs à mettre à jour : 40 § 8.7, où les feux de côté d'un aileron ouvert sont dits « 0,4 m sous les yeux » ; il faut écrire « 1,4 m au-dessus du plancher de l'aileron », et 2 g compté depuis plancher + 1,8 m.
- Aucun commit.

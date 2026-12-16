<!-- ETDEL © 2026 — note de construction du jalon J8, moitié « navires » : navires 3D réalistes (0.15.0, 0.15.1) -->
# J8 — Navires 3D réalistes (0.15.0, moitié « navires » ; 0.15.1 : E-Flexer refait, sans noms, marques de jour)

Contenu : docs/90 § 15, ligne J8 (« des navires qui ressemblent à de vrais navires », les « parpaings flottants ») ;
demande d'ETDEL du 28/10/2026 (mémoire « vision 3D ») ; règle 10 du cahier (aucun nom, logo ni livrée de compagnie
réelle ; compagnies inventées autorisées par ETDEL). L'eau, le ciel, le relief, les niveaux de rendu, les balises et
la timonerie intérieure sont l'autre moitié du jalon (`phileas/poste/passerelle_3d.gd`, `phileas/poste/vue3d/`,
`phileas/socle/rendu.gd`). Captures : `captures/0.15.0/navires/` (hors dépôt).

## 1. Méthode retenue : génération procédurale, sans modèle tiers

**Choix : tout est généré par le code** (Godot, ArrayMesh) d'après des formes paramétriques réalistes, à l'échelle de
`navire.toml`. Raisons :
- **Licences** : aucun modèle libre convenable n'a été trouvé. Une recherche (29/10/2026) ne donne pour les rouliers à
  passagers et les pétroliers que des modèles payants ou « royalty free » (TurboSquid, CGTrader, 3dcadbrowser), donc
  hors des licences admises (CC0, CC-BY) ; les seuls CC0 trouvés sont des porte-conteneurs de jeu (OpenGameArt,
  Freeciv). Aucun fichier sous licence douteuse n'entre ainsi dans le dépôt.
- **Échelle et cohérence** : un modèle généré tombe exactement sur les dimensions publiées par le serveur (L_OA, Lpp, B,
  d, franc-bord, château, yeux de la timonerie, ailerons, plages, feux) ; un modèle tiers devrait être recalé à la main
  à chaque changement de `navire.toml` (et une maquette de bassin à l'échelle 1/45 aurait besoin d'un autre fichier).
- **Niveaux de détail** : la géométrie est produite par niveau de rendu (segments, détails) et rangée par niveau de
  détail, sans exporter plusieurs fichiers.
- **Poids** : rien à télécharger ni à versionner (≈ 20 000 à 35 000 triangles par navire, construits en 0,1 à 0,2 s).
Textures : aucune image n'est versionnée. Les fenêtres sont dessinées par le shader des murs, la livrée de la coque par
le shader du bordé (bandes ondulées comprises, `vagues_livree.gdshaderinc`). Depuis la 0.15.1, aucun nom, aucun
texte, aucun logo (demande d'ETDEL : « on supprime juste les noms de navire et de compagnie, ça ne rend pas bien »).

## 2. Fichiers (`phileas/navires3d/`)

| Fichier | Rôle |
|---|---|
| `navire_3d.gd` (`class_name Navire3D`) | Interface : construire, regler_feux, regler_marques, animer, signal_sonore, maj ; gabarit et passerelle estimée d'un navire ; matériaux, lanternes, drisse des marques de jour |
| `modele_navire_3d.gd` | Nœud racine d'un navire construit : feux (secteurs, portée, éclat d'Allard), nuit des fenêtres, projecteurs de pont |
| `coque.gd` | Coque paramétrique : demi-largeur hb(x, h), étrave, bulbe, bouchain, épaules, voûte et tableau, tonture, gaillard et dunette ; maillage par lignes d'eau |
| `gabarits.gd` | Pétrolier VLCC, roulier classe E-Flexer, ferry de 100 m : superstructures, timonerie, cheminées, mâts, apparaux |
| `atelier.gd` | Accumulation de la géométrie par matériau et niveau de détail ; primitives (boîte, cylindre, ellipsoïde, prisme, garde-corps) |
| `livree.gd` | Apparence ([apparence] de navire.toml) : couleurs, filets, bandeau, bandes ondulées, salissures ; livrées nommées |
| `coque.gdshader`, `facade.gdshader`, `peinture.gdshader`, `feu_navire.gdshader`, `courbure_navire.gdshaderinc`, `vagues_livree.gdshaderinc` | Bordé (livrée par la hauteur, filets, salissures), murs à fenêtres (jour, nuit ; bandeau, joints, coulures), peinture (couleur des sommets, sRGB → linéaire), feux ; courbure de la Terre (reprise de `poste/vue3d/courbure.gdshaderinc`) ; bandes ondulées de livrée (bordé et flancs) |
| `vitrine.tscn`, `vitrine.gd` | Outil hors jeu : chaque navire sous douze plans, jour, crépuscule et nuit, capturés en images ; plans `coherence_*` de l'audit (`--prefixe`) |

Essais : `phileas/tests/test_navires3d.gd` (13 essais GUT, 640 vérifications environ en 0.15.1) ;
`phileas/tests/test_coherence_navires3d.gd` (audit de cohérence géométrique, § 7 ter).

## 3. Formes (ESTIME, d'après des navires réels)

Toutes les cotes publiées par le serveur sont tenues : L_OA (centrée sur Lpp), B, d, franc-bord au milieu, château
(`chateau_arriere`, `chateau_avant`, `chateau_hauteur`), timonerie (plancher 1,80 m sous les yeux, façade x + 1,2 m,
fond x − 5,0 m, vitres de 15° comme la timonerie intérieure de J12a), ailerons jusqu'aux feux de côté (y_aileron +
0,6 m), ponts des plages de manœuvre à 1,80 m sous leurs yeux. Le reste est ESTIME, écrit en fractions des
dimensions (un gabarit s'adapte à un navire voisin ou à une maquette).

### 3.1 KVLCC2 (VLCC de 320 m)
Disposition générale d'un VLCC de 320 000 tpl (SNU, cours ISOD : LOA 332 m, Lpp 320 m, B 60 m, D 30,5 m, T ≈ 21 m ;
château et machines à l'arrière, citernes au milieu) ; géométrie du KVLCC2 (SIMMAN 2008 : D 30 m, T 20,8 m) :
- coque : bouchain 3,5 m (0,06 B), corps parallèle de −0,25 à +0,17 Lpp, avant plein à lignes d'eau elliptiques, gros
  bulbe (nez à FP + 0,016 Lpp, centre à 0,46 T), voûte au-dessus d'un étambot (une hélice), tableau incliné ; gaillard
  et dunette d'un niveau (2,8 m : ponts des plages de navire.toml) ;
- pont vert : quatre tuyautages de cargaison dans l'axe, ligne de mousse (rouge), passerelle de circulation sur poteaux
  avec garde-corps, manifold au milieu (quatre collecteurs transversaux, bacs d'égouttures, plates-formes), deux grues de
  manutention des flexibles, trous d'homme et soupapes de cinq citernes en long ;
- château de sept niveaux de 2,8 m (44 m de large, niveaux 5 et 6 en retrait), fenêtres de cabines, timonerie au 7e
  niveau, ailerons ouverts au bordé ; tambour des machines, cheminée bleu pétrole à bande blanche et haut noir, trois
  échappements ; mât radar sur la timonerie (deux antennes, vergue, colonne des feux de signalisation) ; embarcation à
  chute libre sur sa rampe à l'arrière, canots de secours sous bossoirs, radeaux, grues de vivres ;
- gaillard : guindeaux, treuils, bittes, pavois, mât avant (feux de mât avant et de manœuvre, plate-forme), ancres dans
  leurs écubiers ; dunette : treuils, bittes, mât de pavillon.

### 3.2 Ferry classe E-Flexer (214,5 m) — refait en 0.15.1

Retour d'ETDEL sur la 0.15.0 : « Le ferry E-Flexer DOIT RESSEMBLER à un E-Flexer. Là, on n'y est pas du tout. » Le
modèle de la 0.15.0 (château court de −10 à +80 m, cheminée haute et ronde au milieu, long pont garage bas à l'arrière,
embarcations en avant) était un ferry générique. La 0.15.1 le refait d'après une recherche de photographies.

#### 3.2.1 Observations (recherche du 29/10/2026)

Photographies regardées (Wikimedia Commons, catégorie « E-Flexer-class ferries » et ses sous-catégories par navire ;
photographie aérienne de la fiche de référence de Deltamarin ; aucune n'est copiée dans le dépôt) :

| Réf. | Navire | Vue | Fichier |
|---|---|---|---|
| P1 | Stena Edda | profil, avant à gauche, à 1 km environ | Commons, « Stena Edda on the Mersey 2021.jpg » (CC BY-SA 4.0) |
| P2 | Stena Edda | profil, au quai de Birkenhead | Commons, « Stena Edda at Birkenhead, 202003.jpg » (CC BY-SA 4.0) |
| P3 | Stena Estrid | trois quarts avant, aérienne, en mer | Deltamarin, fiche de référence « Stena Estrid » (PDF) |
| P4 | Stena Estrid | trois quarts avant, au quai de Holyhead | Commons, « Stena Estrid at berth in Holyhead.jpg » (CC BY-SA 2.0) |
| P5 | Stena Embla | trois quarts arrière, portes arrière ouvertes | Commons, « Stena Embla at Birkenhead 2021-2.jpg » (CC BY-SA 4.0) |
| P6 | Côte d'Opale | trois quarts avant, entrée de Calais | Commons, « Côte d'Opale arriving in Calais new harbour.jpg » (CC BY-SA 2.0 fr) |
| P7 | Galicia | trois quarts avant, de près, Cherbourg | Commons, « Ferry Galicia. Brittany Ferries. IMO 9856189 … -7941.jpg » (CC BY-SA 4.0) |
| P8 | Santoña | profil, en mer | Commons, « Santona 13-08-2025 (4).jpg » (CC BY 4.0) |
| P9 | Saint-Malo (version courte) | trois quarts avant | Commons, « Saint-Malo quitte Portsmouth.jpg » (CC BY-SA 4.0) |

Mesures relevées sur P1 (profil franc, 8,5 px par mètre, de l'étrave au tableau = 214,5 m ; hauteurs au-dessus de la
flottaison, ± 0,5 m ; la prise de vue de loin écrase peu les hauteurs) et lectures des autres vues :

1. **Silhouette générale : un long bloc à flancs plats.** Le bordé et les superstructures sont **dans le même plan**
   (flancs affleurants, aucune marche entre coque et superstructures) depuis la façade jusque près du tableau : vu de
   profil, le navire est une longue « dalle » blanche, haute, sans pont découvert le long du bord (P1, P2, P8). C'est
   le premier trait qui fait reconnaître la classe.
2. **Superstructures sur presque toute la longueur.** La façade est à ≈ 23 m de l'étrave (10–11 % de L_OA) ; le toit
   court à niveau de la timonerie jusqu'à ≈ 172 m de l'étrave (≈ 42 m du tableau), puis le flanc **descend en une
   longue courbe** jusqu'au pont d'amarrage arrière (P1 : toit 26,6 m ; 25,5 m à 172 m de l'étrave ; 20,3 m à 178 m ;
   18,8 m à 187 m ; 15,0 m à 196 m ; 14,2 m à 199 m ; ≈ 13,5 m au tableau). Derrière la courbe, des terrasses en
   gradins et, au-dessous, le pont garage arrière ouvert (P5). Cette courbe arrière est le deuxième trait de la classe.
3. **Étages (P1, P3, P9)** : bordé plein jusqu'à ≈ 16 m (ponts garages et pont 7 ; quelques hublots à l'avant seulement) ;
   deux rangées de **grands hublots ronds** (≈ 1,1 m, au pas de ≈ 2,4 m) à ≈ 18 m et ≈ 21,4 m (ponts 8 et 9) sur la
   partie avant, jusqu'à la niche des embarcations ; une rangée de **fenêtres carrées** de cabines tout du long à
   ≈ 24,7 m (pont 10) ; toit ≈ 26,6 m. En arrière de la niche : fenêtres rectangulaires de cabines aux ponts 9 et 10,
   pont 8 presque aveugle.
4. **Façade avant (P3, P4, P6, P7, P9)** : haute, presque verticale, **plate au milieu avec de grands arrondis aux
   angles** ; quadrillage de fenêtres carrées (≈ 1,5 m) sur deux ponts, hublots ronds dans les arrondis ; en bas, au
   pont 7, grilles d'aération et une grande ouverture au-dessus du pont d'amarrage.
5. **Timonerie** : en tête du pont supérieur (pont 10), sur toute la largeur, au ras de la façade ou un peu en
   surplomb ; bandeau continu de vitres inclinées ; **ailerons fermés** (vitrés), qui débordent un peu du bordé
   (28,43 m hors tout, NIF) ; toit (pont compas) peint, avec visière (P3, P7, P9).
6. **Mâts** : mât radar en treillis sur le pont compas, à quelques mètres en arrière de la façade, deux antennes, colonne
   de feux, vergues (P3 : sommet ≈ 13 m au-dessus du toit, P1 : ≈ 39,8 m) ; mât arrière fin au pied avant de la
   cheminée (P1, P3).
7. **Cheminée : une seule, longue et basse, dans le tiers arrière** (P1, P2, P3, P5, P8) : caisson de ≈ 36 m de long
   (de ≈ 130 à 166 m de l'étrave) et de ≈ 40–45 % de la largeur, ≈ 7 m au-dessus du toit ; avant fortement incliné vers
   l'arrière (≈ 60° sur la verticale), arrière presque vertical, dessus plat à liseré sombre ; deux groupes de tuyaux
   d'échappement inclinés qui dépassent de 1 à 2 m. Les versions au GNL de Brittany Ferries (Salamanca, Santoña, P8)
   ont en plus un évent blanc vertical devant la cheminée (non retenu : le navire de Pytheas est la version Stena).
8. **Embarcations** : une **niche** dans le flanc au pont 8, vers le milieu du navire (≈ 77 à 98 m de l'étrave, P1),
   recouverte par les ponts 9 et 10 ; deux embarcations fermées orange de chaque bord (P1, P2) et un canot de secours
   (P3) ; radeaux et deux systèmes d'évacuation (MES Marin Ark 2 de Survitec, presse spécialisée 2020).
9. **Avant (P3, P7, P9)** : étrave droite assez élancée au-dessus du bulbe ; lignes d'eau fines en bas, **très pleines
   et évasées au livet** (le pont est presque à pleine largeur au droit de la façade, l'avant s'arrondit en V sur les
   20 derniers mètres) ; pont d'amarrage avant découvert, enfermé dans un pavois haut ; écubiers dans des niches.
10. **Arrière (P5)** : tableau plat et large, portes arrière à deux niveaux (ponts garages), pont d'amarrage arrière au
    ras du tableau, flanc qui finit par la courbe du § 2.
11. **Livrées** : superstructures blanches toujours ; coque blanche et liseré bleu et rouge au-dessus de la carène
    (Stena), coque bleu marine jusqu'au pont 5 environ (DFDS), coque blanche à bande bleue (Brittany Ferries). La
    livrée de Pytheas (0.15.1) rappelle celle de Stena sans la copier (§ 3.2.3, § 4).

Écarts avec navire.toml (le modèle suit navire.toml, règle du jalon) : les yeux publiés (`hauteur_oeil` 30,3 m, ESTIME)
sont ≈ 4 à 5 m plus hauts que ceux que donne P1 (vitres de la timonerie à ≈ 25,6 m : yeux vers 26 m) et la façade
(`x` 76 m, soit 30 m de l'étrave) est ≈ 7 m plus en arrière que sur les photographies (≈ 23 m de l'étrave). Le modèle
garde les points de vue de navire.toml ; toutes les hauteurs au-dessus du pont garage sont donc un peu étirées
(× 1,2 environ ; mesuré ensuite par superposition : § 3.2.3). Question posée à ETDEL (question 98).

#### 3.2.2 Modèle (ESTIME, d'après le § 3.2.1 et le § 3.2.3, à l'échelle de navire.toml)

- coque : lignes d'eau en (1 − t^p) depuis une épaule avant à 0,18 Lpp, p de 1,6 à la quille à 7 au livet, variant
  comme le carré de la hauteur (bas fin, haut plein et évasé) ; bulbe, bouchain 1,8 m, tableau large légèrement
  immergé (bi-hélice) ; étrave droite inclinée de ≈ 23° (de la perpendiculaire avant à la flottaison au bout du pont),
  pont avant sans tonture (§ 3.2.3) ;
- superstructures **affleurant le bordé** (contour pris sur le livet) de la façade (x = 77 m) à x = −64 m ; ponts 8 et
  9 de 3,4 m sous le pont 10 (hublots ronds à l'avant de la niche, cabines en arrière), bordé plein entre le pont garage
  (14,0 m) et le pont 8 (21,7 m : 7,7 m, faute de mieux avec les yeux de navire.toml, § 3.2.3), pont 10 de 2,8 m à
  hauteur de la timonerie (fenêtres carrées tout du long) ; façade plate à grands arrondis, quadrillage de fenêtres
  carrées, grilles d'aération ;
- courbe arrière : le flanc suit les points de P1 mis à l'échelle de navire.toml (des 26,6 m du toit réel aux 31,3 m du
  modèle, des 13,5 m du tableau réel aux 15,5 m du pavois arrière ; depuis l'audit de la 0.15.1, § 7 ter, pavois
  arrière plat à 1,2 m jusqu'à 3 m en avant de la plage arrière, d'où part la courbe) ; terrasses en gradins derrière
  la courbe, garage ouvert sur le pont d'amarrage arrière ;
- niche des embarcations de x = 9 à 31 m sur les ponts 8 et 9 (3,6 m de profondeur depuis l'audit, § 7 ter), deux
  embarcations de 9,5 m par bord sous bossoirs ;
  radeaux sur le toit ;
- timonerie de navire.toml sur toute la largeur, prolongée par des ailerons **fermés et couverts** (§ 3.2.3) ; mât
  radar en treillis (tour de 7,3 m, mât de flèche, deux antennes) ; cheminée longue et basse de x = −24 à −60 m (dans
  le tiers arrière), 7 m au-dessus du toit, avant incliné, deux groupes de trois tuyaux, aux couleurs de la livrée ;
  mât arrière au feu de mât arrière publié (−23 m) ; toit : aire d'hélitreuillage, radômes, rouf, radeaux ;
- avant : pont d'amarrage bas et plat (sans tonture) enfermé par le bordé : pavois plat de 1,5 m (1,2 m depuis
  l'audit, § 7 ter) puis montée inclinée
  jusqu'à la façade (§ 3.2.3), guindeaux, treuils, bittes, chaumards, écubiers ; arrière : pont d'amarrage, treuils,
  bittes, portes arrière à deux niveaux.

#### 3.2.3 Retours d'ETDEL pendant la 0.15.1, références visuelles, planches

Retours en cours de chantier (relayés par l'agent principal) et réponses du modèle :

- « Ça fait navire-hôpital » (tout blanc) puis « on rajoute des bandes de couleur ondulées sur l'E-Flexer qui
  rappellent Stena, pour remplacer le texte Stena » et « du vert, du bleu, du rouge, sur une plus grande partie du
  bordé » : coque blanche, bas de coque bleu (2,6 m) sous un filet blanc et un filet rouge, antisalissure rouge ;
  grandes formes ondulées bleues au milieu et vers l'arrière (à peu près la place et la masse du texte réel, de +40 à
  −46 m), longues vagues vertes à l'avant (+74 à +18 m) et à l'arrière (−24 m jusqu'au tableau, en montant vers la
  courbe arrière) ; toit bleu avec aire d'hélitreuillage verte (vue de dessus) ; cheminée rouge et bleue ; salissures
  légères (joints des ponts, coulures sous les fenêtres, traînées, voile au-dessus de la flottaison). Dessin propre
  (`vagues_livree.gdshaderinc` : rubans en fuseau qui montent en ondulant), sans texte ni logo, sans copier le tracé
  réel (règle 10 du cahier).
- « Son étrave ne remonte pas comme ça devant » : tonture avant supprimée (pont d'amarrage plat au franc-bord), étrave
  droite inclinée de ≈ 23° de la perpendiculaire avant à la flottaison jusqu'au bout du pont ; bordé de l'avant :
  pavois plat de 1,5 m sur les 17 premiers mètres (P1), puis montée inclinée (≈ 40°, devant de château incliné de P1 et
  des profils de la classe) jusqu'au plancher de la timonerie contre la façade.
- Références visuelles d'ETDEL (`docs/references_visuelles/eflexer_profils_classe.webp`, `eflexer_trois_quarts_avant.webp`,
  `eflexer_vue_dessus.webp`) : niche des embarcations portée sur deux ponts, coins des ailerons abattus (façade de
  timonerie arrondie, 0,6 m pour garder les yeux de l'aileron dedans), trois tuyaux par groupe d'échappement (deux
  groupes), toit bleu et aire d'hélitreuillage verte au tiers avant.

- « Sur Stena E-Flexer, les ailerons sont couverts » et « il y a un petit vitrage sous les pieds » (vérifié sur la
  référence « trois quarts avant » : bandeau vitré continu, incliné, qui fait le tour des bouts d'aileron, toit commun
  avec la timonerie) : ailerons en prolongement de la timonerie (ses côtés sont omis : une seule pièce), du fond de la
  timonerie à 0,9 m en avant des yeux, jusqu'à 0,35 m au-delà des yeux et du feu de côté ; même coupe que la timonerie
  (allège 1,0 m, vitres de 1,45 m inclinées de 15° vers l'extérieur, bandeau, toit débordant) sur l'avant, l'angle
  abattu et le bout, vitrage droit sur l'arrière ; montants tous les 1,6 m au plus, hors de la ligne des yeux ; fenêtre
  de 1,2 × 0,75 m au plancher, en dehors du bordé, juste en arrière des yeux (vitrage vu de dessous, ouverture vue du
  dedans ; cotes dans `modele.timonerie["fenetres_plancher"]`). Vu du dedans : faces intérieures de l'allège et du
  bandeau, plafond, plancher sombre, montants ; vues vers l'avant, l'arrière le long du bord, le travers et l'eau par
  la fenêtre dégagées (essai GUT par rayons). Points de vue de navire.toml inchangés ; ailerons du ferry de 100 m et du
  KVLCC2 inchangés (ouverts). Captures : `ferry_cote_d_opale_aileron_proche.png`, `_aileron_dessous.png`,
  `_vue_aileron_arriere.png`, `_vue_aileron_bas.png`.

Planches de comparaison (hors dépôt, `captures/0.15.1/navires/planches/`, photographies non copiées dans le dépôt) :
`planche_profil_classe.png` (profils DFDS et Stena de la planche de la classe, retournés, à la même L_OA et flottaisons
alignées, puis superposés aux contours de la capture), `planche_etrave.png` (avant de P1 et de la capture à la même
échelle, superposés), `planche_livree_trois_quarts.png` (Stena Estrid / capture), `planche_aerienne.png` (P3 /
capture), `planche_dessus.png` (vue de dessus / capture).

Ce que montrent les superpositions : longueurs et positions en long concordent (façade à ≈ 4 m près, niche, cheminée
— début, fin et hauteur au-dessus du toit —, début et forme de la courbe arrière, hauteur du pavois avant) ; **les
hauteurs des superstructures sont trop grandes** : les rangées de hublots de la capture sont ≈ 6 m plus haut que sur
P1 (P1 : hublots à 15,5 et 18,6 m, cabines du pont 10 et vitres de la timonerie à ≈ 24 m, yeux vers 25 m ; navire.toml :
yeux à 30,3 m, ESTIME depuis H_BR). Le modèle suit navire.toml ; la règle des étages (ponts 8 et 9 de 3,4 m sous la
timonerie, bordé plein au-dessous) fait disparaître d'elle-même le bordé plein en trop si les yeux sont abaissés.
Question posée à ETDEL (question 98).

### 3.3 Ferry de 100 m (étude de l'université d'Hiroshima)
Plan de formes de la maquette (Okuda et al. 2021, Fig. 2 : avant fin, bi-hélice) ; superstructures de navire.toml (−40 à
+32 m, deux ponts sous la timonerie) ; **deux cheminées côte à côte** et mât arrière entre elles (disposition courante
des ferries japonais de cette taille, question 82) ; une embarcation de chaque bord sous le surplomb, radeaux ; avant à
pavois, guindeau, bittes ; porte arrière au tableau.

### 3.4 Maquettes
`kvlcc2_l7` et `ferry_hiroshima_maquette` n'ont pas de passerelle déclarée : le modèle du navire réel est mis à
l'échelle de leur Lpp (passerelle estimée par `Navire3D.passerelle_de`, longueurs, largeurs et hauteurs à l'échelle) ;
livrée neutre, sans nom ni feux (`[apparence] gabarit` seulement).

## 4. Livrées (`[apparence]` de navire.toml)

0.15.1 : **aucun nom de navire, de port ni de compagnie, aucun logo, aucun texte** sur aucun modèle (demande d'ETDEL ;
les inscriptions Label3D, les logos dessinés, `marque.gdshader` et leurs clés sont retirés). Cheminées : peintes aux
couleurs de la livrée, en bandes, sans dessin (choix retenu : le logo de cheminée de la 0.15.0 était un dessin de
compagnie, il est retiré avec le reste).

| Navire | Livrée |
|---|---|
| ferry_cote_d_opale | rappel de la livrée de la classe sans la copier (§ 3.2.3) : coque blanche, bas de coque bleu, filets blanc et rouge, antisalissure rouge ; bandes ondulées bleues et vertes ; superstructures blanc cassé ; toit bleu ; cheminée rouge et bleue, haut bleu nuit |
| ferry_hiroshima | compagnie inventée de la 0.15.0 sans nom : coque bleu nuit jusqu'à 3,9 m (5,0 m à l'avant), filet blanc, bande turquoise, filet blanc au-dessus de l'antisalissure ; toit bleu ; cheminées turquoise à bandeau bleu nuit |
| kvlcc2 | coque noire, carène rouge, pont et toits verts, château blanc ; cheminée bleu pétrole, bande blanche, haut noir |

Toutes : salissures légères (`salissure` = 0,5).

**Format** (clés lues par `livree.gd`, toutes facultatives ; une clé inconnue est ignorée, celles de la 0.15.0 aussi) :
`gabarit` (petrolier_vlcc, ferry_cote_d_opale, ferry_hiroshima) ; couleurs « #rrggbb » : `couleur_coque`, `couleur_carene`,
`couleur_haut_coque`, `couleur_bande`, `couleur_liseret`, `couleur_superstructure`, `couleur_bandeau`, `couleur_toit`,
`couleur_pont`, `couleur_cheminee`, `couleur_cheminee_bande`, `couleur_cheminee_haut`, `couleur_vague_1` à `3` (groupes
a et b), `couleur_vague_c_1` à `3` (groupe c) ; hauteurs en m au-dessus de la flottaison : `limite_coque_ar`,
`limite_coque_av`, `ligne_carene`, `bande_epaisseur`, `liseret` (filet au-dessus de l'antisalissure), `bandeau_bas`,
`bandeau_haut` (bandeau des superstructures, vitrages compris) ; bandes ondulées : `vagues` (1), pour chaque groupe a,
b, c : `vagues_<g>_debut`, `vagues_<g>_fin` (x en m depuis le milieu de Lpp), `vagues_<g>_bas`, `vagues_<g>_haut`,
`vagues_<g>_epaisseur` ; `salissure` (0 à 1, défaut 0,5). La section est ignorée par la physique.

**Livrées nommées** (préparé en 0.15.1 pour que les navires non joués d'un même modèle ne soient pas tous identiques ;
0.18.0 : cinq livrées par modèle, note `j10_pnj.md` § 5) : les clés de `[apparence]` forment la livrée par défaut ; une table
`[apparence.livrees.<nom>]` ne porte que les clés qui en diffèrent ; `Navire3D.construire(…, {"livree": "<nom>"})`
l'applique par-dessus (`Livree.depuis(apparence, gabarit, nom)`, `Livree.noms_livrees(apparence)`). À faire le jour
où elles serviront : le message navires ne publie aujourd'hui que les chaînes et les nombres de `[apparence]`
(`apparence_navire` écarte les tables imbriquées) ; il faudra y admettre l'objet `livrees` (protocole, agent principal)
et dire à la vue 3D quelle livrée porte chaque navire (scénario, PNJ). Fait en 0.18.0 : `navires[].livree` (livrée
appliquée, résolue par le serveur, choix ou tirage) et `apparence.livrees` (la seule table de la livrée appliquée).

**Fait à l'intégration (protocole)** : publier la section telle quelle dans `navires[].apparence` (objet de
chaînes et de nombres, facultatif, `{}` par défaut ; PROTOCOLE_RESEAU.md § 6, `commandes.description_navire`), la
lire dans `Protocole.DescriptionNavire.apparence: Dictionary` (`_canonique_navires`, `lire_navires`), régénérer les
trames d'exemple. Sans elle, `Navire3D` dessine la livrée neutre du gabarit, déduit de `modele` et de `type_navire`.

## 5. Feux de navigation

Positions, secteurs et portées : `navires[].feux` (J7, `pytheas/serveur/feux_navire.py`), état : `etat.navires[].feux`.
Chaque feu a une lanterne (boîtier noir, globe qui luit quand il est allumé, écran intérieur pour les feux de côté) à
sa position exacte, tenue par un bras depuis un mât à moins de 4 m, sinon par un poteau depuis la surface au-dessous ;
la vue montre un point lumineux de taille constante (même rendu que les feux du décor), allumé selon son bit, vu dans
son secteur (relèvement relatif de l'œil depuis le feu, sens des aiguilles d'une montre) avec l'éclat de la loi
d'Allard (`socle/feux.gd` : portée nominale, visibilité publiée, seuil de jour ou de nuit selon le soleil). Le feu de
manœuvre ne s'allume que pendant les sons du sifflet (`signal_sonore`). Un feu à moins de 3 m de l'œil est masqué
(feu de côté vu de son aileron). « ponts » : point lumineux (portée équivalente 2 milles, ESTIME) et projecteurs
(OmniLight3D) la nuit.
**Feux remontés** (question 79) : le feu de poupe (10,7 m) et le feu de mouillage arrière (11,2 m) du KVLCC2 tombaient
sous sa dunette (12,0 m) ; à l'intégration, `feux_navire.py` les place au-dessus du pont de la plage arrière déclarée
(poupe 13,5 m, mouillage arrière 13,0 m, mouillage avant 17,5 m) et la compensation par le pont (dunette, gaillard)
est retirée de `navire_3d.gd`. Seul l'éclairage des ponts de l'E-Flexer (22,0 m, au milieu) tombe encore dans les
superstructures étagées, que la silhouette publiée ne décrit pas : il est dessiné 1,3 m au-dessus du toit, la
position publiée restant celle du serveur.

## 5 bis. Marques de jour (0.15.1)

Contrat commun de la 0.15.1 : `etat.navires[].marques`, chaîne de 1 à 4 lettres de haut en bas (B boule, L losange,
C cylindre, H cône pointe en haut, V cône pointe en bas ; absent ou "" : aucune).

- Interface : `Navire3D.regler_marques(modele, marques)` à chaque état (sans effet si la chaîne n'a pas changé) ;
  `Navire3D.maj(modele, etat, …)` lit `etat.marques` (lecture défensive par `etat.get("marques")`). **À brancher dans
  `passerelle_3d.gd` à l'intégration**, à côté de `Navire3D.regler_feux(…, navire.feux)` (navire joué et autres) :
  `Navire3D.regler_marques(modele, navire.marques)`.
- Formes (RIPAM, annexe I § 6 a) : noires ; boule de 0,6 m ; cônes de 0,6 m de base et aussi hauts ; cylindre de 0,6 m
  et 1,2 m de haut ; losange de deux cônes base contre base (1,2 m) ; 1,5 m entre deux marques (§ 6 b), sauf les deux
  cônes de la pêche (« VH ») réunis par la pointe (règle 26) ; minimums réglementaires pour un navire de 20 m et plus,
  à l'échelle de la longueur au-dessous (§ 6 a iv : maquettes) ; lettres inconnues ignorées.
- Place : mât le plus en avant du modèle (mâture avant : mât radar de l'E-Flexer et du ferry de 100 m, mât avant du
  KVLCC2), sur une drisse au bout tribord de la vergue (le mât ne les cache ni de l'avant ni de l'arrière ; l'avant du
  mât porte les bras des feux de mât et de manœuvre), première marque 0,4 m sous la vergue (ESTIME) ; drisse dessinée.
- Essais GUT : formes, ordre, ligne verticale, écarts, diamètres, sous la vergue, au-dessus du pont, loin des feux,
  cylindre, pêche, lettres inconnues, effacement, maquette, lecture dans l'état. Captures : `*_marques_BLB.png`,
  `_BB`, `_B`, `_C`, `_BLB_loin` de l'E-Flexer, du KVLCC2 et du ferry de 100 m.

## 6. Niveaux de rendu, niveaux de détail, nuit

- Niveaux de rendu (mêmes noms que `socle/rendu.gd` ; `Navire3D.niveau_rendu(Rendu.niveau)`) : compatibilité (coque
  de 56 points par ligne d'eau tous les 2,4 m, cylindres à moitié des segments, sans petits apparaux, sans ombres des
  détails, sans projecteurs ; 12 000 à 21 000 triangles), standard (110 points, 1,2 m ; 21 000 à 35 000), élevé (160
  points, 0,8 m, segments × 1,5). Les shaders passent sous le moteur Compatibility (OpenGL 3.3), vérifié en capture.
- Niveaux de détail : silhouette toujours (coque, superstructures, cheminée, timonerie), apparaux moyens jusqu'à 4 km
  (mâts, embarcations, grues, tuyautages, treuils, lanternes), petits apparaux jusqu'à 900 m (garde-corps, bittes,
  radeaux, manches, marques de jour : apparaux moyens).
- Nuit (soleil sous +2°, plein à −6°) : une part des fenêtres éclairées (salons 90 %, cabines 35 %, timonerie sombre),
  feux, projecteurs si allumés.

## 7. Branchement dans la vue 3D (`passerelle_3d.gd`, fait à l'intégration)

1. `const Navire3D` est global (`class_name`) ; rien à précharger.
2. Navire joué (`afficher_navires`) : remplacer `construire_navire(_description, true)` par
   `Navire3D.construire(_description, Navire3D.niveau_rendu(Rendu.niveau), _description.apparence, {"interieur": true})`
   (sans `apparence` publiée : `{}`). Le modèle apporte la timonerie vue du dedans (faces intérieures, plafond,
   montants ; vitres ouvertes) et les ailerons : `Timonerie.new(...)` n'y ajoute que le mobilier, à la largeur
   `2.0 * modele.timonerie["demi_largeur"]` (et non plus `B * 0.92`). Option `"sans_timonerie": true` si la vue
   préfère construire tout le volume de la timonerie elle-même (cotes dans `modele.timonerie`).
3. Autres navires (`_poser_autre`) : `Navire3D.construire(description, Navire3D.niveau_rendu(Rendu.niveau),
   description.apparence)` ; la pose reste `Repere.transform_godot(...)`.
4. À chaque état (`recevoir_etat`) : `Navire3D.regler_feux(modele, etat_navire.feux)` pour chaque navire (le navire
   joué compris).
5. À chaque image (`_process`, après la pose) : `Navire3D.animer(modele, _camera.global_position, _soleil_hauteur,
   _visibilite)` pour chaque navire.
6. Sifflet (message `son`, actions `debut`/`fin`, ou chaque son d'un motif) : `Navire3D.signal_sonore(modele, true)`
   au début d'un son, `false` à sa fin.
7. À retirer de `passerelle_3d.gd` : `construire_navire`, `_timonerie`, `_vitre`, `_ailerons`, les constantes
   `COQUE_COULEUR`, `PONT_COULEUR`, `INTERIEUR`, `PLAFOND`, `PUPITRE`, `MONTANT`, `INCLINAISON_VITRES` (si la vue n'en a
   plus l'usage), `LARGEUR_VITRE`, `LARGEUR_MONTANT`. `passerelle_de` peut céder la place à `Navire3D.passerelle_de`
   (même résultat pour un navire qui déclare sa passerelle ; pour une maquette, passerelle à l'échelle du navire
   réel : à prendre aussi pour les postes de vue, sinon les yeux ne tombent pas dans la timonerie dessinée).
8. Le sillage reste à la vue (`_construire_sillage`).

## 7 bis. Intégration (0.15.0)

Fait : branchement des points 1 à 8 ci-dessus (`passerelle_3d.gd` : `Navire3D.construire` pour le navire joué, vu de
l'intérieur, et les autres ; `regler_feux` à chaque état, `animer` à chaque image, `signal_sonore` au début et à la fin
de chaque son du message `son` ; `construire_navire`, `_timonerie`, `_vitre`, `_ailerons`, leurs constantes et
`vue3d/vitre.gdshader` retirés ; `passerelle_de` rend `Navire3D.passerelle_de`) ; `vue3d/timonerie.gd` prend les cotes
de `modele.timonerie` (faces intérieures des murs) ; apparence publiée par le protocole ; feux de poupe et de
mouillage du KVLCC2 corrigés côté serveur ; garde-corps du tableau ajouté aux trois gabarits (plage arrière : le pont
finissait sans rien au bord du tableau). Essais : `phileas/tests/test_integration_j8.gd` (postes de vue sur le
modèle, mobilier dans la timonerie, feux et sifflet, moteur par défaut). Captures : `captures/0.15.0/ensemble/`.

## 7 ter. Audit de cohérence géométrique (0.15.1)

Retour d'ETDEL sur la 0.15.1 : « il y a des incohérences : des morceaux flottent en l'air et ne sont pas raccordés,
des superstructures sont trop courtes (support d'aileron sur le ferry de 100 m), ou flottent comme dans la vue
passerelle de l'E-Flexer (les montants des sabords sont dans le vide) » ; « il y a plusieurs endroits pareils ». Sa
capture (timonerie de l'E-Flexer vers l'avant, `captures/0.15.1/ensemble/defaut_signale_par_etdel_timonerie.png`)
montre les montants des vitres sans appui sous eux, une « allège » en blocs décalés et la « pomme » du mât d'étrave qui
flotte au-dessus de son mât.

### Méthode

- **Registre des pièces** (`atelier.gd`, éteint en service : une condition par appel de premier niveau ; option
  « registre » de `Navire3D.construire`, `modele.pieces`) : chaque appel de premier niveau d'une primitive (boîte,
  cylindre, barre, tube, ellipsoïde, prisme, plancher, garde-corps) et chaque quad ou tri brut devient une pièce
  nommée par une étiquette (`timonerie:allege`, `aileron:console`, `bossoirs`…), avec sa boîte englobante, ses
  triangles et l'axe des barres, cylindres et boîtes ; `debut_piece`/`fin_piece` regroupent une pièce faite de
  plusieurs appels (coque maillée, caisson de cheminée, lanterne, portes arrière).
- **Essai GUT** `phileas/tests/test_coherence_navires3d.gd` (13 essais, ≈ 980 vérifications), pour les trois gabarits
  (`ferry_cote_d_opale`, `kvlcc2`, `ferry_hiroshima`), vus du dehors et du dedans (option « interieur ») avec le mobilier de
  `vue3d/timonerie.gd`, au niveau standard et compatibilité :
  1. aucune pièce isolée : chaque pièce reliée à la coque de proche en proche par des pièces dont les boîtes se
     touchent à 5 cm près (la coque est remplacée par sa forme), à chaque niveau de détail (une pièce ne doit pas tenir
     par un petit apparaux qui disparaît au-delà de 900 m ou au niveau compatibilité) ; aucune exception nécessaire
     (feux et antennes touchent leur mât ou leur poteau ; les marques de jour, atelier à part, sont tenues par la
     drisse, `test_navires3d.gd`) ;
  2. bouts des supports (consoles d'ailerons, montants, piliers, bossoirs et garants, poteaux des feux, de la passerelle
     de circulation, du manifold et de la rampe, treillis, pieds de mâts, de grues, de manches, de radômes, de bittes,
     de radars, de tuyaux d'échappement) : chaque bout porteur à moins de 5 cm + demi-section d'une autre pièce
     (triangles, ou axe d'une barre ou d'un cylindre) ou de la coque ;
  3. montants de la timonerie et des ailerons fermés : pied sur l'appui d'une allège, tête sous un linteau ;
  4. allège continue : appui horizontal relevé tous les 0,2 m sous chaque pan du vitrage publié
     (`modele.timonerie["vitrage"]`), un montant (ou une cloison) à chaque bout de pan, bout de l'allège haute fermé là
     où elle rencontre une allège plus basse ;
  5. cotes communes au modèle et au mobilier : appuis dessinés à l'allège publiée (timonerie, ailerons fermés), mobilier
     construit à cette allège, rien du mobilier au-dessus de l'appui devant les vitres (sauf ce qui pend du plafond),
     pupitre contre l'allège, pas de porte vers les ailerons sans cloison latérale ;
  6. ferry de 100 m : pied de chaque console d'aileron sur le flanc de la superstructure, timonerie posée entière sur le
     pont au-dessous ;
  7. lanternes d'une seule pièce, continues du socle au chapeau, portées par leur mât ou leur poteau ;
  8. embarcations hors des murs contre lesquels elles sont rangées ;
  9. pavois et lisses des plages de manœuvre (navire.toml) entre 0,95 et 1,25 m au-dessus du pont ;
  10. passerelle de circulation du KVLCC2 raccordée à ses deux bouts ; portes vers les ailerons devant aucun montant.
  L'essai a été vérifié en réintroduisant les défauts un à un (consoles, appui, pupitre, joue, corps des lanternes,
  arrondi du ferry) : chacun le fait échouer.
- **Tour visuel** : plans `coherence_*` de la vitrine (16 plans au dehors, de près : étrave, pont avant, passerelle de
  face, aileron, dessous de l'aileron, mât radar, toit, cheminée et mât arrière, embarcations, arrière, tableau, ponts ;
  14 regards de la timonerie meublée et des ailerons ; 2 depuis le bordé des plages) pour les trois navires, et vues de
  Phileas par le serveur (E-Flexer, ferry de 100 m et KVLCC2 joués), dont la vue de la capture d'ETDEL.

### Défauts trouvés et corrections

| Défaut (trouvé par) | Correction |
|---|---|
| Timonerie (les trois navires) : plan de travail du pupitre incliné à l'envers, son bord avant 8 cm au-dessus de l'appui, et dalles des écrans posées dessus jusqu'à 15 cm au-dessus : vus de l'œil, ils cachaient le pied des montants et formaient une « allège » en blocs décalés (capture d'ETDEL ; essai 5) | Pupitre contre l'allège : plan de travail qui part de l'appui et descend de 20° vers l'officier, écrans encastrés ; mobilier aux cotes publiées (`allege`, `epaisseur_murs`, `cloisons_laterales` ; à défaut plancher + 1,0 m) |
| Murs de la timonerie vus du dedans sans appui ni dessous de linteau : fente de 12 cm ouverte sur le dehors en haut de l'allège et en bas du bandeau (œil ; essai 4) | Appuis et dessous de linteau (façade, côtés, fond) ; poteaux d'angle au fond |
| Ailerons fermés de l'E-Flexer : façade 0,3 m en retrait de la timonerie avec un retour vitré de 0,3 m ; haut des vitres (15° depuis la plinthe de 0,2 m) 0,21 m en avant de celui de la timonerie : linteau, bandeau et toit décalés ; allège de 1,0 m de la timonerie finie à nu contre la plinthe ; fentes de 12 cm au plafond et au plancher entre timonerie et ailerons ; garde-corps du toit de la timonerie au travers du toit commun (œil ; essai 4) | Façade de l'aileron dans le plan de celle de la timonerie (bandeau vitré continu, comme sur la référence d'ETDEL), haut des vitres sur la même ligne (vitres des ailerons à ≈ 10°), pilier de 16 cm et joue à chaque jonction, appuis et dessous de linteau, plafond suivant le pourtour, plancher et plafond de la timonerie jusqu'aux ailerons, garde-corps autour du toit des ailerons |
| E-Flexer : fond de la timonerie et arrière des ailerons vitrés, donnant à quelques centimètres sur la façade du pont 10 (fenêtres peintes) (œil, vue arrière) | Fond en cloison pleine (`fond_plein`), arrière des ailerons plein devant le pont 10 et vitré au-delà de son flanc |
| Portes vers les ailerons dessinées dans le vide quand la timonerie n'a pas de cloison latérale (E-Flexer) (essai 5) | Seulement avec des cloisons latérales |
| Lanternes : globe dessiné seulement allumé, chapeau 0,44 m au-dessus du socle, sans rien entre eux (la « pomme » du mât d'étrave, tous les feux de jour) ; écran des feux de côté à 7 cm de la lanterne (capture d'ETDEL ; essai 7) | Corps de verre sombre toujours dessiné (le globe allumé le recouvre), écran contre la lanterne |
| Ferry de 100 m : avant des ponts arrondi à 0,42 B, timonerie en porte-à-faux de ≈ 0,9 m aux angles (ouverte par-dessous), pied des consoles d'aileron 0,6 m dans le vide devant l'avant arrondi (remarque d'ETDEL ; essais 2, 6) | Arrondi réduit juste assez pour porter la timonerie (4,1 m au lieu de 7,6 m), le même pour tous les ponts ; consoles calculées jusqu'au flanc de la superstructure (`demi_superstructure`), seulement sous la partie qui dépasse |
| Poteaux des feux de côté (KVLCC2, ferry de 100 m) partant du haut du pavois de l'aileron, 1,1 m au-dessus de son plancher (essai 1) | Depuis le plancher de l'aileron |
| Portes arrière (E-Flexer, ferry) verticales au bout de la coque, jusqu'à 0,8 m derrière le tableau incliné (essai 1) | Posées sur le tableau, suivant son inclinaison |
| KVLCC2 : supports des tuyautages en petits apparaux (tuyaux en l'air au-delà de 900 m et en compatibilité ; la ligne blanche les dépassait) ; plates-formes du manifold sans poteaux ; grues de vivres 2 m hors du tambour, à 11 m au-dessus du pont ; bossoirs partant du haut du premier niveau, dans le vide ; poteau avant de la rampe de l'embarcation à chute libre 0,4 m sous la rampe (essais 1, 2) | Supports en apparaux moyens, sous les cinq lignes ; poteaux des plates-formes ; grues sur le toit du tambour ; bossoirs depuis le pont ; poteaux jusqu'au dessous de la rampe |
| Bossoirs (trois navires) en petits apparaux : embarcations seules en l'air au-delà de 900 m et en compatibilité ; garants 0,2 m au-dessus de l'embarcation (essais 1, 2) | Apparaux moyens ; garants jusqu'au toit de l'embarcation |
| Embarcations dans le mur : 0,7 m dans le flanc rentré du ferry de 100 m, 0,2 m dans le fond de la niche de l'E-Flexer (œil ; essai 8) | Rentrée de 2,0 m (ferry) et niche de 3,6 m (E-Flexer), embarcations à 0,2 et 0,15 m du mur (ESTIME : largeur d'une embarcation, 0,34 de sa longueur) |
| Timonerie de l'E-Flexer 0,2 m en avant du pont qui la porte, ouverte par-dessous (œil) | Dessous du plancher de la timonerie (les trois navires) |
| KVLCC2 : passerelle de circulation finissant en l'air à 1 m de la façade du château et du gaillard, poteaux en petits apparaux (elle ne tenait plus, au-delà de 900 m, que par le poteau du feu de pont) ; tuyautages en tubes ouverts finissant en l'air (œil ; essai 10) | Passerelle de la façade du château à la cloison du gaillard, poteaux en apparaux moyens ; tuyaux coudés vers le pont aux deux bouts |
| Portes vers les ailerons (KVLCC2, ferry de 100 m) posées devant les vitres du côté et un montant (œil) | Porte publiée par le modèle (`porte_laterale` : première travée du côté, jusqu'au linteau), dessinée là par le mobilier |
| Montants des ailerons fermés blancs, ceux de la timonerie noirs (œil, vue du travers) | Même teinte sombre |
| Pavois des plages : E-Flexer 1,5 m à l'avant (P1) et 2,1 m à la plage arrière (la courbe arrière montait dès le tableau), ferry 1,4 m, KVLCC2 1,3 m (demande d'ETDEL : ≈ 1 à 1,2 m, homme qui se penche ; essai 9) | `PAVOIS_PLAGES` = 1,2 m (ESTIME, hauteur usuelle, au moins 1 m : ILLC 1966 règle 25) ; courbe arrière de l'E-Flexer partant 3 m en avant de la plage arrière ; chaumards de l'E-Flexer sous le haut du pavois (ils le dépassaient de 0,25 m) |

Inchangés : cotes publiées (feux, yeux, passerelle de navire.toml : rien ne change côté serveur), livrées, points de
vue, choix de forme du § 3 (sauf l'arrondi des ponts du ferry de 100 m, la profondeur de la niche de l'E-Flexer,
l'alignement de la façade de ses ailerons et la hauteur des pavois des plages, ci-dessus). Les feux de côté de
l'E-Flexer (navire.toml : y = ±14,2 m, aux yeux de l'aileron) restent dans les ailerons fermés, derrière la vitre du
bout (position publiée ; question 119 : feux de côté sur le toit ou le bout des ailerons, comme sur les navires
réels).

Captures : `captures/0.15.1/ensemble/coherence/` (vues de Phileas par le serveur, dont
`eflexer_timonerie_avant_comme_etdel.png`, même regard que la capture d'ETDEL, et plans `coherence_*` de la vitrine).

## 8. Vérifications

- GUT : `test_navires3d.gd` 10/10 (construction des trois gabarits ; dimensions : L_OA à 1 %, B à 2 %, tirant d'eau à
  5 cm, franc-bord, ailerons au bordé, tirant d'air ; yeux dans la timonerie, ponts des plages à 15 cm ; timonerie vue
  du dedans et sans timonerie ; feux à leur position et commandés par leurs bits, secteurs, portée, feu de manœuvre
  avec le sifflet, masque près de l'œil, projecteurs ; niveaux de rendu ; maquette à l'échelle ; livrée et logos) ;
  0.15.1 : 13 essais (livrée sans nom ni logo et livrées nommées, silhouette de la classe E-Flexer — flancs
  affleurants, toit jusqu'à la courbe arrière, façade, cheminée longue et basse dans le tiers arrière, flanc bas au
  pont d'amarrage arrière —, marques de jour, marques lues dans l'état) ;
  suite complète 108/108, `executer_tests.gd` 987/987.
- Vitrine (Forward+ et Compatibility) : 39 captures dans `captures/0.15.0/navires/`.
- 0.15.1 : GUT `test_navires3d.gd` 14/14 (659 vérifications, dont les ailerons couverts) ; suite GUT complète
  153/153 ; vitrine : 66 captures dans `captures/0.15.1/navires/` (plans
  `photo_*` aux angles des photographies, `marques_*`), planches dans `captures/0.15.1/navires/planches/`.
- Audit de cohérence (0.15.1, § 7 ter) : GUT `test_coherence_navires3d.gd` 13/13 (983 vérifications),
  `test_navires3d.gd` 14/14 (665), `test_integration_j8.gd` 5/5 (794), `test_eau_meteo.gd` 14/14 (128) ;
  `executer_tests.gd` 1000/1000 ; captures dans `captures/0.15.1/ensemble/coherence/` (96 plans de la vitrine, 16 vues
  de Phileas par le serveur).

## 9. Ce qui n'est pas vérifié

- 0.15.1 : modèle de l'E-Flexer, marques de jour et livrées pas encore vus dans la passerelle 3D (branchement de
  `regler_marques` à faire à l'intégration) ; marques de jour vues seulement en vitrine, de jour ; hauteurs des
  superstructures plus grandes que sur les photographies tant que les yeux de navire.toml restent à 30,3 m (§ 3.2.3) ;
  bandes ondulées dessinées par le shader (nettes de près ; de loin, un peu de scintillement possible sur leurs bords
  très fins, non mesuré) ; livrées nommées préparées mais pas transmises par le protocole.

- Ressemblance au navire réel : jugée sur des photographies et des descriptions, sans plan d'ensemble (aucun n'est
  ouvert pour la classe E-Flexer ni pour le KVLCC2) ; à juger par ETDEL.
- Le modèle a été vu dans la passerelle 3D à l'intégration (captures `captures/0.15.0/ensemble/`), pas encore dans la
  brume ; les feux des autres navires dans le brouillard, la courbure (navires au loin) et l'origine flottante n'ont
  été essayés qu'en vitrine (navire à l'origine).
- Performance avec plusieurs navires dans la vue : non mesurée (un navire : 15 à 25 maillages, 20 000 à 35 000
  triangles).
- Gîte : le modèle tourne d'un bloc (pose de la vue) ; aucune animation (radars, vagues d'étrave) ; sillage à la vue.

## Références

### Documents utilisés
- Wikipédia — *E-Flexer-class ferry* (consulté le 29/10/2026). https://en.wikipedia.org/wiki/E-Flexer-class_ferry
- Baird Maritime — *Vessel Review : Côte d'Opale – New 215m Ro-Pax for DFDS' Dover-Calais route*.
  https://www.bairdmaritime.com/work-boat-world/passenger-vessel-world/ro-pax/vessel-review-cote-dopale-new-215m-ro-pax-for-dfds-dover-calais-route/
- NI Ferry Site — *Côte d'Opale Fast Facts*. https://www.niferry.co.uk/introducing-dfdss-cote-dopale-a-look-inside-the-new-dover-ferry/
- Seoul National University (OCW) — *Innovative Ship and Offshore Plant Design*, chap. 9 « General Arrangement Design »
  (VLCC de 320 000 tpl). https://ocw.snu.ac.kr/sites/default/files/NOTE/09-ISOD-General%20Arrangement%20Design%28160213%29.pdf
- SIMMAN 2008 — géométrie du KVLCC2 (D 30,0 m, T 20,8 m) ; navire.toml du KVLCC2.
- Okuda R., Yasukawa H. et al. (2021) — plan de formes du ferry bi-hélice de 100 m (Fig. 2) ; navire.toml du ferry.
- RIPAM (COLREG 1972), règles 21 à 30, 34 et annexe I — feux, écrans des feux de côté.
- OMI MSC/Circ.982 — visibilité depuis la passerelle (hauteur d'œil de référence).
- Recherche de modèles libres (29/10/2026) : OpenGameArt (porte-conteneurs CC0), TurboSquid, CGTrader, 3dcadbrowser.
- CEI 61966-2-1 — espace sRGB (conversion des couleurs des sommets).

- Wikimedia Commons, catégorie *E-Flexer-class ferries* (consultée le 29/10/2026) : photographies P1, P2, P4 à P9 du
  § 3.2.1 (licences CC BY-SA 4.0, CC BY-SA 2.0, CC BY-SA 2.0 fr, CC BY 4.0, CC0 selon les fichiers ; auteurs sur leur page).
  https://commons.wikimedia.org/wiki/Category:E-Flexer-class_ferries
- Deltamarin — fiche de référence *Stena Estrid* (PDF, photographie aérienne P3). https://deltamarin.com
- NI Ferry Site — *Stena E-Flexer overview*. https://www.niferry.co.uk/stena-e-flexer-overview/
- Survitec, presse spécialisée (2020) — systèmes d'évacuation Marin Ark 2 des E-Flexer de Stena.
  https://www.cruiseandferry.net/articles/stena-line-installs-survitec-marin-ark-2-marine-evacuation-system-1
- Références visuelles d'ETDEL (29/10/2026) : `docs/references_visuelles/eflexer_profils_classe.webp`,
  `eflexer_trois_quarts_avant.webp`, `eflexer_vue_dessus.webp`.
- RIPAM (COLREG 1972), annexe I § 6 et règles 24 à 30 — marques de jour.

### Documents utiles
- Godot Engine — *ArrayMesh*, *Label3D*, *visibility ranges (HLOD)*, *Compatibility renderer*. https://docs.godotengine.org
- AISM — recommandation E-200-2 (portée des feux, loi d'Allard) ; `phileas/socle/feux.gd`.
- Watson D. G. M. (1998) — *Practical Ship Design*, Elsevier (proportions des superstructures).

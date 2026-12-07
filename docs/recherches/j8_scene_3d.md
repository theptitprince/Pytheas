<!-- ETDEL © 2026 — note de recherche du jalon J8 (moitié « scène ») : niveaux de rendu, mer, ciel, décor, balisage -->
# J8 — Vue 3D améliorée : la scène (0.15.0, 29/10/2026)

Note de travail de la moitié « scène » du jalon J8 (la moitié « navires réalistes » est dans
`docs/recherches/j8_navires_3d.md`). Demande d'ETDEL : « sans aller dans le réaliste réaliste, faire un peu mieux » ;
références visuelles `docs/references_visuelles/kongsberg_vue_panoramique_port.webp` et
`wartsila_conning_cadrans_ecdis.png` (inspiration seulement). Questions ouvertes : `docs/questions_en_attente.md`
(87 à 97 après intégration), avec le défaut appliqué.

## 1. Ce qui a été fait

| Point | Fichiers | Résumé |
|---|---|---|
| 1. Trois niveaux de rendu | `phileas/socle/rendu.gd`, `poste/poste.gd`, `poste/accueil.gd`, `poste/arguments.gd`, `pytheas/lanceur/__init__.py`, `pytheas/serveur/__main__.py` | `compatibilite` (défaut), `standard`, `eleve` ; option `--rendu` de Phileas, du lanceur et du serveur ; réglage gardé (`user://rendu.cfg`, choix sur l'écran d'accueil) ; relance automatique de Phileas avec le bon moteur de Godot |
| 2. Eau | `poste/vue3d/mer.gdshader`, `ecume.gdshader`, `sillages.gd`, `bruit.gdshaderinc` | vagues, rides et clapot, reflets du ciel (et SSR au niveau élevé), teinte des petits fonds, écume du sillage et des ondes de l'étrave, ressac |
| 3. Ciel | `poste/vue3d/ciel.gdshader`, `socle/ciel.gd` | nuages qui dérivent avec le vent publié, soleil, lune à sa phase, étoiles ponctuelles, lumière de la lune la nuit, horizon de nuit lisible |
| 4. Relief et décor | `poste/vue3d/geometrie.gd`, `decor_zone.gd`, `terrain.gdshader`, `decor.gdshader` | terres en pente, jetées en enrochements, quais équipés, bâtiments détaillés, amers reconnaissables, lampadaires et feux d'obstacle la nuit |
| 5. Balisage | `poste/vue3d/decor_zone.gd` | bouées AISM à leur taille, formes et voyants réglementaires, couleurs franches |
| 6. Jumelles | `poste/vue3d/jumelles.gd`, `passerelle_3d.gd` | icône cliquable et masque des oculaires |
| 7. Mini-carte | `poste/vue3d/cadre_mini_carte.gd`, `poste/carte_2d.gd` | cadre déplaçable et redimensionnable, place gardée, fond glissé au bouton gauche, bouton « Suivre » |
| 8. Timonerie | `poste/vue3d/timonerie.gd` | pupitre de façade incliné à écrans éteints, console, fauteuils, table à cartes, répétiteurs suspendus, éclairage rouge discret la nuit |

Rien n'a été changé dans `bibliotheque/zones/essai/zone.toml` ni `pytheas/outils/zone_essai.py` : tous les détails sont
tirés du genre et des dimensions déjà publiés (format du message `zone` inchangé, empreinte de la zone inchangée).
(Intégration 0.15.0 : les navires sont désormais ceux de `phileas/navires3d/`, `construire_navire` est retiré.) La construction des navires (`construire_navire` de `passerelle_3d.gd`) restait en place jusqu'au branchement des
modèles de `phileas/navires3d/` ; l'intérieur de la timonerie en est séparé (`vue3d/timonerie.gd`, ajouté au modèle du
navire joué) et la passerelle ne dessine plus l'ancien pupitre.

## 2. Niveaux de rendu (point 1)

**Constante partagée** : `Rendu.NIVEAUX = ["compatibilite", "standard", "eleve"]` (`phileas/socle/rendu.gd`,
`class_name Rendu`), `Rendu.COMPATIBILITE`, `Rendu.STANDARD`, `Rendu.ELEVE`, `Rendu.DEFAUT` ; niveau effectif de la
fenêtre : `Rendu.niveau` (fixé au démarrage du poste) ; réglages d'affichage : `Rendu.parametres(niveau)`. Côté
Python : `pytheas.lanceur.NIVEAUX_RENDU`, `RENDU_DEFAUT`, `METHODES_RENDU` (« forward_plus » de J12a accepté, vaut
« standard »).

| Niveau | Moteur de Godot | Anticrénelage | Ombres du soleil | Effets | Mer | Nuages | Carte de rayonnement du ciel |
|---|---|---|---|---|---|---|---|
| `compatibilite` | Compatibility (OpenGL 3.3) | MSAA 2× | 1 cascade, 350 m | — | 6 vagues, 5 rides, 1 octave de clapot | 4 octaves | 64 |
| `standard` | Forward+ | MSAA 4× | 2 cascades, 700 m | lueur (glow) | 8 vagues, 8 rides, 2 octaves | 5 octaves | 128, incrémentale |
| `eleve` | Forward+ | MSAA 4× | 4 cascades, 1 500 m, adoucies | lueur, SSR (reflets à l'écran sur l'eau), SSAO | 12 vagues, 12 rides, 3 octaves | 6 octaves | 256, incrémentale |

Le moteur de Godot ne se choisit qu'au démarrage (`--rendering-method`). Phileas lit le niveau demandé (`--rendu`,
sinon le réglage gardé, sinon `compatibilite`) ; si le moteur en cours ne lui convient pas, il se relance lui-même
(mêmes arguments, `--rendering-method` du niveau, `--relance`) et s'arrête. Pas de relance sans affichage (essais), pour
une capture ou un essai automatique (`--capture`, `--quitter-apres`), ni après une relance : le niveau effectif est
alors celui que permet le moteur (`Rendu.niveau_effectif`). Le lanceur passe toujours un niveau à sa cabine d'essai
(défaut `compatibilite`) : elle ne se relance pas (le lanceur suit son processus). Passer de `standard` à `eleve` sur
l'écran d'accueil s'applique sans relance.

**Remarque pour l'intégration** (réglée à l'intégration, question 87 : `project.godot` est passé au moteur Compatibility) : le projet gardait Forward+ par défaut ; un Phileas.exe
lancé d'un double-clic se relance donc une fois en Compatibility (défaut d'ETDEL). Mettre
`rendering/renderer/rendering_method="gl_compatibility"` dans `project.godot` éviterait cette relance (question 87, réglée à l'intégration : `project.godot` est passé au moteur Compatibility).

## 3. Eau (point 2)

- **Vagues** : somme de trains sinusoïdaux à vecteurs d'onde multiples de 2π/1 000 m (périodiques de 1 000 m,
  position du navire modulo 1 000 m calculée en double précision ; la mer ne glisse pas et ne tremble pas), pulsation
  ω = √(g·k) ; deux familles (vagues de 13 à 110 m, pentes 2 à 3,5 % ; rides de 2 à 9 m, pentes 2 à 3,5 %) et un
  clapot irrégulier (bruit de valeur périodique, cellules de 8, 3,125 et 1,25 m) qui casse la régularité des sinus.
  Technique : Finch (2004), GPU Gems chap. 1. Anticrénelage : chaque train s'efface sous quatre empreintes de pixel
  (`fwidth`). Aucun déplacement des sommets (flottaison juste ; houle physique en J20).
- **Reflets** : modèle d'éclairage de Godot (carte de rayonnement du ciel, Fresnel de Schlick, F0 ≈ 0,02 :
  SPECULAR = 0,25), éclat du soleil (ou de la lune) ; au loin, la normale moyenne s'incline vers l'œil (les facettes
  tournées vers lui masquent les autres) et la rugosité croît : reflet rasant modéré. Niveau élevé : SSR (jetées,
  tourelles et navires se reflètent).
- **Petits fonds** : texture des cotes de la grille publiée par le serveur (bathymétrie, pas de 300 m) ; turquoise sous
  15 m, sable sous 3 m.
- **Sillage** (`vue3d/sillages.gd`) : trace des positions publiées de chaque navire (un point tous les 3 m ou 2 s,
  150 s au plus) ; sillage turbulent derrière le tableau, de demi-largeur 0,5·B·(0,85 + 0,3·√(d/B)), intensité selon
  la vitesse surface publiée au passage (pleine à 3 m/s) et l'âge (constante de 50 s) ; deux bras divergents depuis
  l'étrave à l'angle de Kelvin, 19,47° (Lighthill 1978), qui suivent la route. Affichage seul, rien ne revient au
  serveur. L'écume est rapprochée de l'œil de 0,4 % le long de son rayon de vue (même place à l'écran) : sans cela, au
  niveau compatibilité (tampon de profondeur de 24 bits), elle disparaissait sous la mer au-delà de 500 m.
- **Ressac** : rubans d'écume animés le long des rivages naturels et des jetées (pas le long des quais).
- **Sources libres** : le hachage « Hash without Sine » de David Hoskins (licence MIT, texte de la licence reproduit en
  tête de `phileas/poste/vue3d/bruit.gdshaderinc`, seul code tiers repris) ; le reste (bruit de valeur, sommes
  d'octaves, sinus, écume) est écrit ici d'après les techniques publiées citées. Aucune extension n'a été ajoutée à
  `phileas/addons/` : pas de téléchargement sans l'accord d'ETDEL, et les techniques publiées suffisaient à ce niveau
  « un peu mieux » (question 88 sur une mer plus riche, par exemple FFT de Tessendorf, au J20).

## 4. Ciel (point 3)

- **Nuages** : couche plane à 1 500 m vue en perspective, somme d'octaves de bruit de valeur ; couverture 42 %
  (ESTIME, faute de donnée publiée : question 89) ; dérive avec le vent publié × 1,8 (vent d'altitude, ESTIME), au
  moins 3 m/s ; éclairés du côté du soleil, rosés au crépuscule, gris sombre la nuit ; ils cachent étoiles, lune et
  soleil. Leur déplacement est appliqué toutes les 0,5 s (chaque changement recalcule la carte de rayonnement).
- **Lune** (`socle/ciel.gd`) : formules de faible précision de l'Astronomical Almanac (section D, 0,3° en longitude),
  temps sidéral de Meeus (1991, chap. 12), parallaxe ; date du début de l'exercice (message `salle`, `debut`) plus
  l'heure de simulation. Fraction éclairée (1 − cos ψ)/2 (élongation ψ ; Meeus, chap. 48). Le disque (15,5′ de
  demi-diamètre) est éclairé par la direction vraie du soleil : phase et orientation du croissant en découlent ; mers
  lunaires esquissées. Essais : pleine lune du 25/01/2024 (fraction > 0,99), nouvelle lune du 11/01/2024 (< 0,01),
  premier quartier du 18/01/2024 (0,50 ± 0,02). **Calcul côté poste** : affichage seul (comme la phase des feux) ; à
  reprendre côté serveur avec la marée en J12, qui demande la Lune (question 90).
- **Lumière** : de jour, soleil (énergie de `socle/ciel.gd`) et lumière ambiante du ciel à 55 % (sans quoi terres et
  béton saturent au blanc) ; tonalité ACES. La nuit, la lumière directionnelle devient celle de la lune (bleutée,
  0,22 × fraction^1,5 × hauteur) ; horizon de la nuit un peu plus clair que le zénith (silhouette des terres) ; étoiles
  ponctuelles d'un pixel quel que soit le champ. Ombres selon le niveau.

## 5. Relief et décor (point 4)

- **Terres en pente** (`vue3d/geometrie.gd`, `terre_en_pente`) : anneaux décalés du trait de côte vers l'intérieur
  (`Geometry2D.offset_polygon`), grille au-delà, triangulation de Delaunay gardant les triangles dans le polygone ;
  hauteur h = base + (altitude − base)·(1 − exp(−d/D)), D selon le genre (côte 110 m, île 70 m, colline 170 m posée sur
  la terre qui la porte, roche 14 m très chaotique), profil varié par un bruit déterministe (falaises et plages),
  ondulation douce ; jupe verticale sous le rivage. Teinte : sable au bord de l'eau, herbe et parcelles, roche des
  pentes (`terrain.gdshader`). Les bâtiments et amers ont des fondations de 3 m (plateau ondulé).
- **Port de la Rade** : terre-plein à murs de quai verticaux en béton (bas mouillé sous 1,2 m) ; jetées en
  enrochements (pente de 6 m dans leur emprise : l'obstacle physique reste le polygone publié) ; quais à arête claire,
  bittes d'amarrage tous les 20 m, lampadaires de 12 m tous les 45 m côté terre (orangés la nuit) ; ducs-d'Albe en tête
  de béton sur pieux ; défenses noires.
- **Bâtiments** selon le genre : gare maritime (socle, étage vitré, toit débordant, auvent), capitainerie (étages,
  vigie vitrée, mât), hangars (bardage, toit à deux pans, portes), bourg découpé en maisons à toits de tuiles,
  centrale (halle, annexe, conduites) ; fenêtres sur les murs, 55 % éclairées la nuit.
- **Amers** : château d'eau en champignon, église (nef et toit d'ardoise, clocher à abat-sons, flèche octogonale,
  croix), cheminée rayée rouge et blanc à deux galeries et feux d'obstacle rouges, grues portuaires sur portique.
- **Supports des feux** : phare (tour blanche, galerie, lanterne, dôme rouge, fenêtres), tourelles des musoirs à leur
  couleur, mât et tourelle de l'alignement avec voyant rectangulaire blanc à bande verticale rouge tourné vers le large.
- Tout est fictif et ESTIME (choix de rendu) : aucune donnée réelle, aucune forme copiée d'un lieu réel.

## 6. Balisage (point 5)

Remarque d'ETDEL : « les marques ne sont pas hyper visibles, même proche ». Bouées refaites à une taille réelle
(ESTIME, ordre de grandeur des bouées de 2,4 à 2,6 m de diamètre à foyer de 4 m ; AISM O-139 et G1066) : flotteur
avec liston noir, superstructure de la forme réglementaire (bâbord cylindrique rouge, tribord conique verte ;
cardinales, danger isolé, eaux saines et spéciales en bouées charpentes à bandes), lanterne au foyer publié, voyant
au-dessus (cylindre, cône, deux cônes noirs dans le sens réglementaire, deux sphères noires, sphère rouge, croix de
Saint-André jaune), réflecteur radar. Couleurs franches (rouge, vert, jaune, noir) et légère émission propre (18 % de
la couleur) : nettes de près sous tous les éclairages ; de loin, leur petite taille réelle les rend discrètes, comme en
mer (les jumelles servent à cela). Bandes des cardinales vérifiées par essai (Nord : noir sur jaune ; Sud : jaune sur
noir).

## 7. Jumelles, mini-carte, timonerie (points 6 à 8)

- **Jumelles** : icône (deux oculaires dessinés) à gauche au-dessus du plan des points de vue ; clic : champ de 7°
  (jumelles 7 × 50), second clic : champ d'avant ; masque des deux oculaires dès que le champ est celui des jumelles
  (icône ou molette).
- **Mini-carte** : bandeau « ECDIS — mini-carte (F4) » (glisser : déplacer), poignée en bas à droite (redimensionner,
  220 × 160 px au moins), bouton « Suivre » ; place gardée en fractions de la vue (`user://mini_carte.cfg`) ; molette :
  zoom ; glisser au bouton gauche, droit ou du milieu : déplacement du fond ; la vue 3D ne reçoit rien (essai).
- **Timonerie** : pupitre de façade sous l'allège avec plan de travail incliné de 20° et écrans éteints, console
  centrale derrière l'officier, deux fauteuils, table à cartes et armoire contre la cloison arrière, portes vers les
  ailerons, quatre répétiteurs suspendus devant les vitres, plafonniers en arrière des yeux ; la nuit, plafonniers et
  écrans en rouge sombre, lumière rouge très faible (standard et élevé). Toujours sans essuie-glaces.

## 8. Mesures d'images par seconde (point 9)

PC de développement : NVIDIA GeForce RTX 3050, pilote 610.88, fenêtre de 1 600 × 900, synchronisation verticale
coupée (`--mesure-ips`, sans capture), rôle vue 3D, essais Python arrêtés. « Approche » : scénario `accostage_rade`
(E-Flexer à 1,7 km de l'entrée, timonerie, droit devant, jour) ; « port » : E-Flexer à 400 m de l'entrée, aileron
tribord, regard 30° (jetée, musoir, quais, grues, bourg ; jour) ; « nuit » : même lieu, nuit de pleine lune
(27/10/2026 22 h 30 UTC), timonerie. Moyenne sur 32 s ; minimum sur une seconde en régime établi (à partir de la
7e seconde, chargement de la zone passé).

| Vue | `compatibilite` (moyenne / minimum) | `standard` | `eleve` |
|---|---|---|---|
| Approche, jour | 749 / 722 | 589 / 626 | 364 / 381 |
| Port, jour | 827 / 787 | 576 / 605 | 354 / 373 |
| Nuit, lune | 819 / 787 | 556 / 581 | 351 / 363 |

À l'ouverture de la session, la construction du décor (terres en pente en GDScript surtout) prend environ 0,9 s :
la seconde où elle tombe ne compte qu'une vingtaine d'images (une seule image de 0,14 s, le reste à environ 30 ms
pendant la compilation des shaders) ; aucune image de plus de 50 ms ensuite (mesure par image sur 32 s, 9 essais).
Pour mémoire, J12a : plus de 800 i/s en Forward+. Les trois niveaux restent très au-dessus de 60 i/s sur le PC de
développement ; `compatibilite` est le plus rapide (moteur plus simple), comme attendu. À mesurer sur les PC d'ETDEL.

## 9. Captures (`captures/0.15.0/scene/`)

Trente captures (1 600 × 900, rôle vue 3D de l'E-Flexer ; ferry de 100 m et E-Flexer encore à leurs modèles de
J12a, les modèles réalistes de `phileas/navires3d/` n'étant pas branchés) :
- par niveau (`_compatibilite`, `_standard`, `_eleve`) : `jour_approche` (alignement, 1,7 km de l'entrée),
  `jour_port` (400 m de l'entrée, aileron tribord : jetée Sud en enrochements, musoir, quais, grues, bourg et église,
  Hauteurs de l'Est), `crepuscule`, `nuit_lune` (timonerie, pleine lune, port éclairé), `nuit_port` (même lieu,
  lune basse), `brume` (0,6 mille) ;
- `bouee_tribord_pres` (bouée conique de près), `bouees_passe` (bouée cylindrique bâbord à 640 m, phare de l'Île du
  Large), `cardinale_nord_jumelles` et `cardinale_ouest` (Plateau de la Passe à 1 km) ;
- `sillage_aileron` et `sillage_plage_arriere` (sillage après 70 s à 6 nœuds) ;
- `lune_jumelles` (lune gibbeuse aux jumelles, étoiles), `jumelles_port` (masque des oculaires), icône des jumelles
  sur toutes les vues ;
- `mini_carte_deplacee_agrandie` (place gardée relue : déplacée au centre, agrandie) ;
- `timonerie_jour`, `timonerie_nuit` (pupitre regardé de haut, éclairage rouge), `timonerie_arriere`.

## 10. Limites et suites

- Pas de houle ni d'écume de vent (J20) ; sillage sans vagues ni lames d'étrave sur la coque ; pas de remous des
  hélices ni des propulseurs à l'arrêt (question 91).
- Couverture nuageuse fixe, lune calculée par le poste (questions 89 et 90).
- Le décor reste celui des genres publiés ; un format plus riche (toits, couleurs, hauteurs par bâtiment) passerait
  par `zone.toml` et le protocole (agent principal).
- Fenêtres de la tout-en-un : la mini-carte garde la même place pour toutes les fenêtres du PC (un seul fichier).

## Références

### Documents utilisés
- Finch M. (2004). *Effective Water Simulation from Physical Models*. GPU Gems, chap. 1, Addison-Wesley/NVIDIA.
- Schlick C. (1994). *An Inexpensive BRDF Model for Physically-based Rendering*. Computer Graphics Forum 13(3).
- Hoskins D. (2014). *Hash without Sine*, Shadertoy 4djSRW, licence MIT. https://www.shadertoy.com/view/4djSRW
- Perlin K. (1985). *An Image Synthesizer*. SIGGRAPH 85 ; Ebert D. S. et al. (2003). *Texturing and Modeling: A
  Procedural Approach*, 3e éd., Morgan Kaufmann.
- Lighthill J. (1978). *Waves in Fluids*, Cambridge University Press, § 3.10 (sillage de Kelvin, 19,47°).
- Thomson W. (Lord Kelvin) (1887). *On ship waves*. Proc. Inst. Mech. Eng.
- US Naval Observatory et HM Nautical Almanac Office. *The Astronomical Almanac*, section D (formules de faible
  précision de la Lune) et section C (Soleil).
- Meeus J. (1991). *Astronomical Algorithms*, Willmann-Bell, chap. 12 (temps sidéral), 47 (Lune), 48 (fraction
  éclairée).
- AISM (IALA) — Recommandation O-139, *The IALA Maritime Buoyage System* (formes, couleurs, voyants, région A).
- AISM (IALA) — Guideline G1066, *The Design of Floating Aid to Navigation Structures*.
- OMI — MSC/Circ.982, *Guidelines on ergonomic criteria for bridge equipment and layout* (2000).
- Godot Engine 4.7 — documentation : moteurs de rendu (Forward+, Compatibility), `--rendering-method`, Environment
  (SSR, SSAO, lueur, tonalité), shaders de ciel (`AT_CUBEMAP_PASS`), `Geometry2D.offset_polygon`,
  `triangulate_delaunay`, `ImmediateMesh`.
- `docs/recherches/j12a_passerelle_3d.md` (passerelle de J12a : courbure, feux, brume).

### Documents utiles
- Tessendorf J. (2001). *Simulating Ocean Water*. SIGGRAPH Course Notes (mer par FFT, pour J20).
- Bruneton E., Neyret F. (2008). *Precomputed Atmospheric Scattering* (ciel physique).
- Hosek L., Wilkie A. (2012). *An Analytic Model for Full Spectral Sky-Dome Radiance*.
- IMCCE — éphémérides des phases de la Lune.
- Références visuelles d'ETDEL : `docs/references_visuelles/`.

<!-- ETDEL © 2026 — note de recherche de la 0.15.1, chantier B : eau (mer du vent) et météo visuelle de la vue 3D -->
# 0.15.1 — Eau et météo visuelle de la vue 3D (chantier B, 29/10/2026)

Retour d'ETDEL sur la 0.15.0 : « L'eau… on ne peut pas faire mieux ? Il n'y a pas déjà quelque chose sur Internet,
GitHub ? Elle a le sillage, OK, mais des vagues (s'il y a du vent ?), elle change de couleur si c'est nuageux et
venteux (mauvais temps, presque tempête, avec la pluie ?) ». Références : `docs/references_visuelles/
vue_3d_ciel_ecume_reflets.png`, `kongsberg_vue_panoramique_port.webp`, `mer_spectres_vagues_article.webp` (Kong et
Roh 2024). ETDEL a autorisé la reprise d'une eau libre (MIT, BSD, zlib, CC0). Affichage seul : rien ne revient au
serveur, la houle physique et les mouvements des navires restent pour J13. Questions : 104 à 111 de
`docs/questions_en_attente.md`.

## 1. Eaux libres pour Godot 4 comparées

| Candidat | Licence | Technique | Moteur | Entretien | Verdict |
|---|---|---|---|---|---|
| **GodotOceanWaves**, Ethan Truong (2Retr0), <https://github.com/2Retr0/GodotOceanWaves> | MIT (vérifiée, `LICENSE`) | FFT de Tessendorf sur la carte graphique, spectre JONSWAP/TMA piloté par vent et fetch, étalement de Hasselmann, cascades, écume par le jacobien (accumulée et dissipée), embruns | Forward+ seulement (RenderingDevice, calcul) ; GDScript + GLSL ; écrit pour 4.3 | ≈ 3 300 étoiles, dernier commit 27/09/2024 ; code court (≈ 40 ko) et lisible | **retenu** (niveaux standard et élevé) |
| godot4-oceanfft, tessarakkt, <https://github.com/tessarakkt/godot4-oceanfft> | MIT | FFT (spectre « unifié »), maillage CDLOD, flottabilité, moutons simples, sonde de réflexion | Forward+ seulement, 4.3+ | ≈ 600 étoiles, « early work in progress », dépôt plus gros | écarté : plus lourd à intégrer, mêmes limites de moteur |
| Boujie Water Shader, Chrisknyfe, <https://github.com/Chrisknyfe/boujie_water_shader> | MIT | somme de Gerstner (sommets), écume par textures, réfraction par la texture de l'écran | tous moteurs, 4.1+ | ≈ 190 étoiles, actif (2026) | écarté : rendu de jeu stylisé, vagues réglées à la main (pas de lien avec le vent), coordonnées absolues (pas d'origine flottante) ; idées seulement |
| GoDot Realistic Shoreline & Ocean Waves, reboot16 (itch.io) | non trouvée (page inaccessible) | ondes trochoïdales, moutons par le jacobien | 4.7 | — | écarté : licence inconnue |

Le niveau `compatibilite` (OpenGL 3.3) n'a pas de calcul sur la carte graphique : aucune FFT n'y tourne. Il garde
une somme de vagues de Gerstner tirée **du même spectre** (même hauteur, même période, même direction) : la mer a la
même allure générale à tous les niveaux, le détail et l'irrégularité étant plus riches en FFT.

### Intégration de GodotOceanWaves (`phileas/addons/godot_ocean_waves/`)
Repris du commit a171446 : `render_context.gd`, `wave_generator.gd` et les six shaders de calcul (`shaders/*.glsl`),
avec `LICENSE` (MIT, Ethan Truong 2024) et la source en tête de chaque fichier. Non repris : démonstration, maillage
« clipmap » de 14 Mo, ciel, sons, embruns, ImGui. Modifications (signalées en tête des fichiers) :
- Godot 4.7 : push constants à leur taille exacte (4.7 refuse le bourrage à 16 octets de l'original), un jeu de
  descripteurs par pipeline (4.7 vérifie l'accès en écriture déclaré par chaque shader), `texture_create` avec un
  tableau typé ; plus de `class_name` (chargés par `preload`) ;
- `spectrum_compute.glsl` : bande de nombres d'onde [k_min, k_max[ par cascade, pour que les cascades ne comptent pas
  deux fois la même énergie ;
- `wave_generator.gd` : paramètres en dictionnaires, alpha et pulsation de pic du JONSWAP donnés par Pytheas (calés
  sur la hauteur voulue), profondeur du spectre TMA réglable (100 m : eau profonde), toutes les cascades mises à jour
  dans la même liste de calcul.
Pilote : `phileas/poste/vue3d/mer_fft.gd` (cascades de 500, 100 et 25 m, diviseurs de 1 000 m pour l'origine
flottante ; `standard` : 2 cascades de 256², `eleve` : 3 cascades de 256² ; 3 × 512² essayé : 140 i/s au lieu de
200, sans gain visible depuis la passerelle). Le temps des vagues avance avec l'heure
de simulation (la mer s'arrête quand l'exercice est en pause).

**Étalonnage vérifié** (relecture des cartes sur la carte graphique, `texture_get_data`, force 7) : la variance des
cartes de l'extension vaut 8·α·m₀ (h₀ de variance 4·Ψ·Δk², compté pour k et −k) ; alpha est choisi pour
(Hs/4)² : Hs visé 4,00 m, Hs relu 3,73 m (une seule réalisation aléatoire, écart attendu). Sens de propagation relu
(vent d'Ouest) : la mer avance vers l'Est, d'environ 10 m/s (vitesse de phase du pic : 12,5 m/s).

## 2. État de la mer d'après le vent publié (`vue3d/etat_mer.gd`)

- **Force de Beaufort continue** : v = 0,836·B^1,5 (OMM), vent vrai publié (déjà en rampe de 60 s côté serveur).
- **Hauteur significative** : hauteur probable de la table de Beaufort de l'OMM (haute mer, mer du vent établie) :
  0 ; 0,1 ; 0,2 ; 0,6 ; 1 ; 2 ; 3 ; 4 ; 5,5 ; 7 ; 9 ; 11,5 ; 14 m (forces 0 à 12), interpolée selon B ; mer d'huile
  par calme. Correspond aux états de Douglas (code 3700 de l'OMM).
- **Fetch** : loi de croissance du JONSWAP (Hasselmann et al. 1973 ; Shore Protection Manual 1984) g·Hs/U² =
  1,6·10⁻³·(g·F/U²)^½, bornée par la mer établie ; fetch effectif au navire joué : moyenne des fetchs radiaux de
  −40° à +40° autour du vent pondérés par cos² (méthode du SPM), mesurés dans un masque des terres publiées
  (`vue3d/abri.gd`, image de 1 024 pixels au plus, jetées de 30 m comprises) ; un rayon qui sort de la zone vaut la
  haute mer (500 km). Dans les shaders, **abri local** sur 3 km (trois rayons) : bassin du port et lee des jetées
  calmes.
- **Période de pic** Tp = 4·√Hs (milieu de la plage √(13·Hs) à √(30·Hs) des mers du vent, DNV-RP-C205 § 3.5.5 ;
  ESTIME) ; λp = g·Tp²/2π. Force 3 : 0,6 m, 3,1 s, 15 m ; force 5 : 2 m, 5,7 s, 50 m ; force 7 : 4 m, 8 s,
  100 m ; force 9 : 7 m, 10,6 s, 176 m.
- **Spectre** JONSWAP (γ = 3,3) directionnel (Hasselmann) autour de la direction où va le vent ; le
  Pierson-Moskowitz (γ = 1) est le cas limite de la mer pleinement levée (Kong et Roh 2024 comparent les deux ; ici,
  le fetch règle la hauteur et la période, la forme reste celle du JONSWAP).
- **Montée progressive** : la mer suit le vent publié avec une constante de temps de 30 s (direction : 20 s) ; à la
  connexion, elle est établie d'emblée.
- **Moutons** : fraction de la surface en train de déferler W = 3,84·10⁻⁶·U^3,41 (Monahan et O'Muircheartaigh
  1980) ; écume visible dosée à 0,9·√W (6 % par force 4, 9 % par force 5, 18 % par force 7, 30 % au plus ; ESTIME,
  traîne et vue de biais comprises), placée sur les crêtes raides (jacobien de la surface, Tessendorf ; écume
  accumulée de l'extension en FFT), cellules allongées le long des crêtes qui avancent avec les vagues, bords en
  dentelle. Rien dans un bassin abrité ni contre les coques.
- **Moutons au niveau compatibilité** (intégration, 29/10/2026 ; retour d'ETDEL sur les captures de force 7 et 9 :
  grosses taches d'écume en bandes, peu crédibles) : avec une douzaine de trains de Gerstner, un seuil sur la crête
  donnait des bandes continues. Désormais (`mer.gdshader`, `moutons_gerstner`) un mouton naît où se cumulent le
  sommet d'une vague (hauteur au pixel en écarts types σ = Hs/4, sur la face sous le vent), un groupe de vagues plus
  raide (bruit de 0,5·λp qui avance à la vitesse de groupe) et un bruit de taches de 0,07·λp × 0,035·λp qui coupe les
  crêtes ; le score est seuillé au quantile de la loi normale (Abramowitz et Stegun 26.2.23) de la fraction voulue,
  2·W de Monahan (1,8 % par force 5, 8,6 % par force 7, 20 % au plus), bords translucides et trouées étirées dans le
  lit du vent ; au loin, couverture moyenne (plus de bandes). La hauteur au pixel (`pentes_vagues`, composante w en
  Gerstner) garde les trains que le maillage efface au loin. Traînées plus minces et plus rares en compatibilité
  (`trainees_gerstner`). Niveaux standard et élevé inchangés. Captures avant/après :
  `ecume_compatibilite_{avant,apres}_force{5,7,9}_timonerie.png`, `ecume_compatibilite_{avant,apres}_force7_aileron.png`.
- **Courant** (intégration ; retour d'ETDEL : « l'état de la mer ne colle pas avec le vent ni le courant ») : vagues
  entrant dans un courant uniforme en eau profonde (Longuet-Higgins et Stewart 1961) au pic du spectre, r = U/c0 (U :
  courant dans le sens des vagues, c0 = g·Tp/2π) : c/c0 = ½·(1 + √(1 + 4r)), λ/λ0 = (c/c0)², H/H0 =
  [(c/c0)·(c/c0 + 2r)]^(−1/2), r ≥ −0,2 (pas de blocage) ; vent contre courant : mer plus courte et plus creuse, plus
  de moutons (fraction multipliée par le carré du rapport des cambrures, ESTIME) ; même sens : plus longue et plus
  douce (`etat_mer.gd`, `effet_courant`, suivi avec TAU_MER).
- **Défaut corrigé à l'intégration** : la mer était établie d'emblée avant que la position du navire joué soit
  connue, avec le fetch mesuré depuis l'origine de la zone (41 km sous un vent du Nord), puis ne s'en remettait
  qu'en TAU_MER : par 60 nœuds du 000, Hs 4 m au lieu de 11,9 m au large (8,6 m en approche du Port de la Rade,
  fetch 227 km). La mer attend maintenant la première pose du navire. Captures
  `vent60nd_courant3nd_{large,rade}_aileron_*.png` (vent 60 nœuds du 000, courant 3 nœuds vers 050).
- **Traînées d'écume** dans le lit du vent à partir de la force 7 (« l'écume est soufflée en traînées »), denses à 9
  (descriptions de Beaufort) : bruit étiré le long du vent.
- **Embruns** : non faits (les particules d'embruns de l'extension demandent Forward+ et beaucoup de particules).
- **Mer et coques** : sans mouvements des navires (J13), la mer est aplanie dans la coque de chaque navire (forme
  de gélule L × B) et reprend sur une marge de Hs + 4 m (au plus 20 m) : pas d'eau sur le pont. Hauteur bornée à
  0,55·profondeur sur les petits fonds (déferlement, critère de McCowan ; ESTIME).
- **Détail fin** : rides et clapot (trains courts et bruit), plus une carte de normales de bruit fractal périodique
  (NoiseTexture2D de Godot, deux échelles de 25 et 8 m qui dérivent avec le vent) ; mer d'huile (miroir) par calme.

## 3. Couleur, lumière, ciel et pluie

- Météo visuelle publiée (contrat commun : `nuages` 0 à 1, défaut 0,4 ; `pluie` 0 à 1, défaut 0), lue
  défensivement dans `etat.environnement` (serveur antérieur : défauts). `Ciel.meteo()` (`socle/ciel.gd`) :
  **voile** (ciel couvert uniforme, stratus) dès 55 % de couverture ou sous la pluie ; lumière directe du soleil
  effacée derrière le voile (lumière diffuse), ciel et horizon gris, plus sombres sous la pluie, lumière ambiante
  réduite ; mer grise et sombre. Ciel (`vue3d/ciel.gdshader`) : couverture publiée, voile gris modelé de bandes,
  plafond plus bas sous un ciel couvert (1 500 → 700 m), astres cachés ; pas de liseré sombre sous l'horizon.
- La mer prend la couleur du ciel par ses reflets (carte de rayonnement du ciel, Fresnel) : bleue et brillante par
  beau temps, grise sous un ciel couvert ; rugosité accrue par le vent.
- **Pluie** (`vue3d/pluie.gd`, `pluie.gdshader`) : trois cylindres de traits autour de l'œil (technique des jeux),
  inclinés par le vent apparent (vent vrai moins la vitesse du navire, chute de 7 m/s : Gunn et Kinzer 1949) ;
  depuis la timonerie, la pluie commence au-delà des vitres. **Rien sur les vitres ni sur l'écran** (retour d'ETDEL
  sur les premières captures : « pas de gouttes sur les sabords : ne salis pas les sabords » ; les gouttes posées sur
  les vitres d'un premier essai ont été retirées). La brume de la scène atténue les traits au loin ; la visibilité
  reste celle que règle l'instructeur.
- Option d'essai `--meteo-essai=NUAGES,PLUIE` (captures seulement, lue par la passerelle 3D) : remplace la météo
  publiée.

## 4. Repère du monde et vent apparent (question d'ETDEL : « si on tourne dans le vent, la pluie reste dans le sens
du vent, comme la mer ? »)

Oui. La mer (vagues, moutons, traînées d'écume) est calculée dans le repère du monde : positions sur l'eau fixes
(position du navire en double précision, modulo 1 000 m), direction tirée du vent vrai publié (direction grille =
direction vraie moins la convergence) ; elle ne tourne pas avec le navire. La pluie est accrochée à la scène (pas au
navire) ; seule l'inclinaison de ses traits suit le **vent apparent** = vent vrai moins la vitesse fond du navire
(u, v publiés, `Passerelle3D.vent_apparent()`) : elle change quand le navire vient au vent, fuit ou prend de l'erre.
Essai GUT `test_mer_et_pluie_dans_le_repere_du_monde` : même vent (du 240, 15 m/s), cap 000 puis 090 navire stoppé :
direction des vagues, trains de vagues et inclinaison de la pluie identiques ; avec 6 m/s d'erre, vent apparent
conforme au calcul vectoriel aux deux caps et inclinaison de la pluie différente, la mer restant la même. Captures
`vent_meme_cap000_regard_est_eleve.png` et `vent_meme_cap090_regard_est_eleve.png` (même vent, même regard vrai vers
l'Est, deux caps).

## 5. Sillage

Celui de la 0.15.0 est gardé (ETDEL : OK) : écume blanche du sillage turbulent et des bras de Kelvin. Les rubans
suivent maintenant les vagues (même déplacement que la mer dans `ecume.gdshader`) et le sillage turbulent est
découpé en quatre colonnes dès que Hs ≥ 0,4 m. **Remous des hélices** (`vue3d/sillages.gd`) : d'après les régimes
publiés (régime rapporté au régime maximal, fois la fraction de pas pour une hélice à pas variable) ; en avant,
bouillonnement derrière le tableau, plus long et plus blanc que le navire est lent ; en arrière, remous le long des
deux hanches (réponse à la question 91).

## 6. Images par seconde (RTX 3050, pilote 610.88, 1 600 × 900, synchronisation coupée, rôle vue 3D)

Mesures `--mesure-ips` sur 32 s, avant (0.15.0) et après (0.15.1), mêmes scénarios : « approche » (rade, force 5,
timonerie), « port » (force 5, aileron tribord, regard 30°), « nuit » (force 5, pleine lune), « force 9 » (après :
couvert et pluie 0,8, visibilité 2,5 milles). Moyenne / minimum sur une seconde (le minimum compte parfois la seconde
du chargement du décor). Trois autres agents travaillaient en même temps sur le PC (charge du processeur variable).

| Vue | `compatibilite` avant → après | `standard` avant → après | `eleve` avant → après |
|---|---|---|---|
| Approche, force 5 | 713 → 600 (min. 540) | 565 → 351 | 345 → 204 |
| Port, force 5 | 781 → 698 (min. 563) | 546 → 333 (min. 271) | 338 → 181 |
| Nuit, force 5 | 708 → 594 (min. 501) | 538 → 327 | 339 → 206 (min. 156) |
| Force 9 (après : pluie) | 711 → 537 (min. 346) | 553 → 315 | 350 → 177 (min. 112) |

Coût de l'eau : maillage de la mer plus fin (sommets déplacés), océan FFT (calcul à chaque image en Forward+),
écume ; la pluie coûte peu (−10 % par force 9 en compatibilité). Les trois niveaux restent très au-dessus de 60 i/s
sur la RTX 3050 ; `compatibilite` reste le plus rapide. Les minimums « avant » et ceux de 6 à 15 i/s « après » en
Forward+ sont la seconde du chargement du décor et de la compilation des shaders, pas le régime établi. À mesurer
sur les PC d'ETDEL (cartes graphiques intégrées en particulier).

## 7. Captures (`captures/0.15.1/eau/`)

Trente et une captures de 1 600 × 900 (dont deux « avant »), rôle vue 3D de l'E-Flexer, scénario `accostage_rade` avec un vent du 240
(force 0 : calme ; 3 : 8,5 nœuds ; 5 : 19 ; 7 : 30 ; 9 : 44), jour du 21/06 à midi sauf la nuit (27/10, 22 h 30, pleine
lune) ; force 9 : `nuages = 0,95`, `pluie = 0,8` et visibilité de 2,5 milles **publiés par le serveur** (clés de
scénario du chantier C : la chaîne complète est vérifiée, sans l'option d'essai) ; « timonerie » : droit devant, site
−6° ; « aileron » : aileron tribord, regard 140° (vers l'arrière, au vent).
- `calme_timonerie_{compatibilite,standard,eleve}` : mer d'huile, reflets des nuages ;
- `force3_timonerie_eleve`, `force3_aileron_compatibilite` : petites vagues, quelques moutons ;
- `force5_timonerie_{compatibilite,standard,eleve}`, `force5_aileron_{compatibilite,eleve}` : nombreux moutons ;
- `force7_timonerie_{compatibilite,eleve}`, `force7_aileron_{compatibilite,eleve}` : lames de 4 m, moutons, premières
  traînées ;
- `force9_pluie_timonerie_{compatibilite,standard,eleve}`, `force9_pluie_aileron_{compatibilite,standard,eleve}`,
  `force9_pluie_aileron_bord_eleve` : ciel bas et couvert, mer grise, traînées denses, pluie, brume ;
- `nuit_force5_timonerie_{compatibilite,eleve}`, `nuit_force5_aileron_eleve` ;
- `port_force7_jetee_eleve` : la mer brise sur la jetée Sud, abri derrière ;
- `sillage_force5_aileron_eleve`, `sillage_calme_aileron_compatibilite` (après 40 s à 6 nœuds) ;
- `vent_meme_cap000_aileron_regard_est_eleve`, `vent_meme_cap090_aileron_regard_est_eleve` : même vent (du 240,
  force 7, pluie 0,6), navire stoppé au cap 000 puis 090, regard vrai vers l'Est depuis l'aileron tribord : vagues,
  moutons et traits de pluie orientés de même dans le monde.
- `avant_0150_force7_timonerie_{compatibilite,eleve}` : la 0.15.0 avec le même vent de force 7 (mer identique
  quel que soit le vent), pour comparer.

## 8. Limites et suites

- Pas de mouvements du navire dans les vagues (J13) ni de houle (J13) ; mer aplanie dans les coques ; bouées fixes
  (les vagues peuvent passer sur leur flotteur par gros temps, question 109).
- Pas d'embruns ni de paquets de mer sur l'avant ; vitres toujours propres (choix d'ETDEL).
- Niveau compatibilité : mer de Gerstner plus régulière que la FFT ; moutons épars depuis l'intégration, mais leurs
  bords restent plus nets qu'en FFT.
- Embruns et paquets de mer : non faits (particules en Forward+ seulement).
- Le fetch et l'abri sont tirés des terres publiées (zone fictive) ; un plan d'eau d'une zone réelle demandera la
  même chose (J11).

## Références

### Documents utilisés
- Truong E. (2Retr0) (2024). *GodotOceanWaves*, GitHub, licence MIT, commit a171446. <https://github.com/2Retr0/GodotOceanWaves>
- Tessendorf J. (2001, 2004). *Simulating Ocean Water*. SIGGRAPH Course Notes.
- Horvath C. J. (2015). *Empirical Directional Wave Spectra for Computer Graphics*. DigiPro 2015.
- Hasselmann K. et al. (1973). *Measurements of wind-wave growth and swell decay during the Joint North Sea Wave
  Project (JONSWAP)*. Deutsche Hydrographische Zeitschrift, A8(12).
- Pierson W. J., Moskowitz L. (1964). *A proposed spectral form for fully developed wind seas*. J. Geophys. Res. 69(24).
- US Army Corps of Engineers (1984). *Shore Protection Manual*, vol. I, chap. 3 (fetch effectif, croissance limitée
  par le fetch).
- OMM — *Manual on Marine Meteorological Services* (OMM-n° 558) : échelle de Beaufort, hauteurs probables des vagues,
  code 3700 (état de la mer de Douglas) ; relation v = 0,836·B^(3/2).
- DNV-RP-C205 (2021). *Environmental conditions and environmental loads*, § 3.5.5 (période de pic des mers du vent).
- Monahan E. C., O'Muircheartaigh I. (1980). *Optimal power-law description of oceanic whitecap coverage dependence
  on wind speed*. J. Phys. Oceanogr. 10(12).
- Kong M.-C., Roh M.-I. (2024). *A method for implementing a ship navigation simulator for the generation and
  utilization of virtual data*. International Journal of Naval Architecture and Ocean Engineering (Elsevier),
  PII S2092678224000232 (référence d'ETDEL ; texte intégral inaccessible ici, figure des spectres vue :
  `docs/references_visuelles/mer_spectres_vagues_article.webp`).
- Gerstner F. J. (1802). *Theorie der Wellen* ; Finch M. (2004). *Effective Water Simulation from Physical Models*.
  GPU Gems, chap. 1.
- McCowan J. (1894). *On the highest wave of permanent type*. Phil. Mag. 38.
- Longuet-Higgins M. S., Stewart R. W. (1961). *The changes in amplitude of short gravity waves on steady
  non-uniform currents*. J. Fluid Mech. 10(4).
- Phillips O. M. (1977). *The Dynamics of the Upper Ocean*, 2e éd., Cambridge University Press, § 3.6.
- Abramowitz M., Stegun I. A. (1964). *Handbook of Mathematical Functions*, 26.2.23 (quantile de la loi normale).
- Gunn R., Kinzer G. D. (1949). *The terminal velocity of fall for water droplets in stagnant air*. J. Meteorol. 6.
- Okahisa T. *OTFFT : Stockham DIT* (repris par l'extension, licence MIT).
- Godot Engine 4.7 — documentation : RenderingDevice, Texture2DArrayRD, shaders de calcul, NoiseTexture2D,
  CylinderMesh.
- `docs/recherches/j8_scene_3d.md` (mer, ciel et sillage de la 0.15.0).

### Documents utiles
- Flügge F.-J. (2017). *Realtime GPGPU FFT Ocean Water Simulation*. TUHH.
- Mihelich M. (2019). *Wakes, Explosions and Lighting: Interactive Water Simulation in Atlas*. GDC.
- tessarakkt, *godot4-oceanfft* (MIT) ; Chrisknyfe, *Boujie Water Shader* (MIT).
- Bruneton E., Neyret F., Holzschuch N. (2010). *Real-time Realistic Ocean Lighting using Seamless Transitions from
  Geometry to BRDF*. Computer Graphics Forum 29(2).

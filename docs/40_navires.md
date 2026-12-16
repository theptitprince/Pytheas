<!-- ETDEL © 2026 — bibliothèque de navires : dossier d'un navire, palette, estimation, fiches de manœuvre, modèles 3D, passerelles, feux portés, livrées (document de travail, non publié) -->
# Pytheas — Navires

Lu par tout agent qui ajoute, estime, importe, habille un navire ou produit ses fiches (agent `navires`), et par ceux qui lisent un `navire.toml` (`hydro`, `propulsion`, `validation`, `capteurs`, `rendu3d`, `scenarios`).

## 8. Bibliothèque de navires

- **Une seule bibliothèque, tout navire simulable.** Chaque navire peut être conduit en cabine ou mis au trafic ; le choix se fait à l'exercice (§ 9, § 10), jamais à la création du navire. Chaque navire a donc sa physique complète (estimée au besoin, § 8.2), sa passerelle à sa taille (§ 8.6), ses yeux dans le volume de la timonerie de son modèle 3D, et il passe le banc d'essais (§ 5.13).
- Conduit, un navire suit la physique (§ 5) ; au trafic, il est cinématique (§ 9.1). Le même modèle 3D sert aux deux.
- **Rien n'est inventé** (§ 2) : chaque valeur porte sa source en commentaire ou `# ESTIME` avec sa méthode. Une donnée d'ETDEL (mesure, livret, essai) prime et sert au calage. Une estimation plausible et vérifiable au banc vaut mieux qu'une attente de données : ETDEL n'a aucune donnée de manœuvre du ferry de 215 m.
- **Disposition**, dans le dossier Pytheas du dépôt : `navires\<id>\` (§ 8.1) ; `modeles_tiers\navires_recus\<source>\` (§ 8.5) ; `modeles_tiers\passerelles\<nom>\` (§ 8.6). Phileas, dossier voisin (`..\Phileas`), y cherche les modèles (§ 8.5).
- **Outils**, lancés depuis `Pytheas`, jamais dans le serveur : `estimer_navire` et `holtrop` (§ 8.2, § 5.15) ; `importer_modele`, `modele3d_gltf`, `modele3d_collada`, `modele3d_scene` (§ 8.5) ; fiches par le banc d'essais (§ 8.4).
- Répartition entre agents (fiche, coefficients publiés, banc) : § 14.1.

### 8.1 Contenu d'un navire (`navires/<id>/`)

Un dossier par navire dans `navires\`, à la racine de `Pytheas` (dossier de `Pytheas.exe` une fois construit) ; `bibliotheque\navires\` est lu en repli. Le nom du navire est celui du dossier : minuscules sans accent, chiffres et `_`. Le serveur voit un dossier ajouté, retiré ou fini de copier sans relance ; une mise à jour de Pytheas ne touche pas `navires\`. Notice d'ajout : `installation/NOTICE_ZONES_NAVIRES.md`.

| Fichier | Contenu | Versionné |
|---|---|---|
| `navire.toml` | Fiche du navire, format 1 (`pytheas/commun/bibliotheque.py`) | oui |
| `modele_importe.glb`, `manifeste.json` | Modèle 3D reçu, importé et validé (§ 8.5) | oui (dépôt privé, jamais publié) |
| `vue_profil.png`, `vue_dessus.png`, `vues.json` | Vues du modèle 3D pour la fiche de manœuvre (§ 8.4) | oui (dépôt privé, jamais publiées) |

Sections de `navire.toml` (positions dans le repère O du navire, § 4.7 ; angles en degrés, suffixe `_deg`) :

| Section | Rôle | Référence |
|---|---|---|
| `[identite]` | `nom`, `type`, `format = 1` ; `peche = "chalut"` pour un navire de pêche (feux de la règle 26) | § 8.7 |
| `[estimation]` | Grandeurs d'entrée de l'estimation | § 8.2 |
| `[sources]` | Publications et données utilisées, une clé par source | § 8 |
| `[dimensions]` | `Lpp`, `B`, `d`, `C_b`, `deplacement_volume` | § 5 |
| `[masse]`, `[coque]`, `[coque.resistance]`, `[coque.basse_vitesse]`, `[coque.gite]`, `[machine]`, `[machine.dynamique]`, `[machine.dynamique.air_lancement]`, `[transmetteur]`, `[[helices]]`, `[helices.quatre_quadrants]`, `[[safrans]]`, `[safran_equivalent]`, `[[propulseurs]]`, `[vent]`, `[roulis]`, `[essais]` | Physique | § 5 |
| `[sondeur]`, `[loch]`, `[compas]`, `[ais]` | Capteurs : positions, déviation, type AIS | § 6.2, § 6.6 |
| `[postes_de_vue]`, `[silhouette]` | Yeux de l'officier, plages de manœuvre, forme simple (feux, fiche, secours de la vue) | § 8.6 |
| `[fiche]` | Ce que la fiche de manœuvre ne calcule pas | § 8.4 |
| `[contact]` | Facultative : `demi_largeur_tableau` (m), contour de contact | § 5.10 |
| `[apparence]` | Livrée et gabarit de secours | § 8.8 |
| `[modele_3d]` | Recette d'import du modèle reçu | § 8.5 |
| `[pilote]` | `gain`, `contre_barre` du pilote automatique, écrits par la recherche du banc | § 6.9 |

- **Navire joué** : sections `[machine.dynamique]`, `[transmetteur]`, `[[helices]]`, `[[safrans]]`, `[postes_de_vue]` et `[silhouette]`. Il a une cabine, des feux décrits et une fiche de manœuvre. Les maquettes du banc (`kvlcc2_l7`, `ferry_hiroshima_maquette`) n'ont ni fiche, ni feux, ni cabine ; leur modèle 3D est celui du navire réel mis à l'échelle de leur Lpp.
- **`[contact]`** (facultative) : `demi_largeur_tableau` (m), demi-largeur du contour de coque au tableau pour le contact (§ 5.10). Absente : contour générique, au bit près. Posée pour les rouliers à tableau plat et large : `ferry_215` (12,93 m) et `roulier_199` (12,37 m), à 0,93·B/2, `# ESTIME` (rapport tiré de notre coque de la classe E-Flexer dessinée d'après photos, 12,93 m sur 13,90 m ; aucun plan publié, recherche `journal/recherches_r3.md`) ; `ferry_158` et `ferry_180` de même, sur leurs largeurs publiées ; `porte_voitures_200` : pas de valeur. Décision de l'orchestrateur général, par délégation d'ETDEL, 30/11/2026.
- Sections à ajouter avec leur module : apparaux de mouillage (ancres, chaînes, longueur du maillon, guindeaux, écubiers ; § 5.11) ; positions des antennes des capteurs (GNSS…) dans le repère O (§ 6.2) ; antennes radar et signature radar du navire (§ 6.3).
- Une ressource à usage non commercial se marque `# LICENCE NC : <source>` dans le `navire.toml` qui l'utilise.

### 8.2 Assistant de création

Cycle réutilisable pour tout navire : dimensions et caractéristiques → estimation des coefficients → essais automatiques → rapport → ajustement.

1. **Fiche à la main** : `[identite]`, `[estimation]`, `[dimensions]`, `[ais]`, `[postes_de_vue]`, `[silhouette]`, `[apparence]`, `[modele_3d]`. Yeux et plages relevés sur le modèle 3D (§ 8.6). Lpp publiée, sinon ESTIME à 93 à 96 % de L_OA ; diamètre d'hélice non publié : ESTIME (ferries bi-hélices : D/T = 0,72) ; chaque valeur porte sa source dans `[estimation] source_navire`.
2. **Import du modèle reçu** (§ 8.5), avant l'estimation : les surfaces de fardage se mesurent sur `modele_importe.glb` quand il est dans le dossier du navire, sinon sur `[silhouette]`.
3. **Estimation** : `python -m pytheas.outils.estimer_navire [noms]` (sans nom : tous les navires à `[estimation]`) réécrit les sections de physique et les `[sources]` des méthodes, garde les sections du point 1 et relit la fiche obtenue. Entrées, méthodes et familles : § 5.15.
4. **Banc** : `python -m pytheas.banc_essais --navire <id> --rapport` (dossier du rapport : § 5.13) ; critères de l'OMI : § 5.13 ; règle de calage : § 5.15.
5. **Pilote automatique** : en fin d'estimation, `estimer_navire` cherche le gain et la contre-barre du pilote et les écrit dans `[pilote]` (§ 6.9) ; seuls : `python -m pytheas.banc_essais --regler-pilote <id>`.
6. **Fiche de manœuvre et vues** (§ 8.4).

`[estimation]` :

| Clé | Rôle |
|---|---|
| `famille` | `mono`, `bi` ou `peche` (propulsion et navire de référence : § 5.15) |
| `vitesse_noeuds`, `puissance_kW`, `regime_tr_min` | Vitesse, puissance et régime de service publiés |
| `D_P`, `Z`, `P_D` | Hélice |
| `GM`, `k_xx` | Roulis |
| `propulseurs` | Puissance de chaque propulseur latéral (kW) |
| `barre_max_deg`, `vitesse_barre_deg_s`, `vitesse_lancement_air`, `vitesse_chalutage_noeuds`, `k_N_r`, `bulbe`, `tableau`, `L_wl_sur_Lpp` | Réglages facultatifs selon la famille (défauts dans `estimer_navire.py`) ; `k_N_r` : calage nommé de l'amortissement de lacet des chalutiers (§ 5.15) |
| `source_navire` | Navire réel ou type dont viennent les données publiques ; ce qui manque est ESTIME, valeur courante du type |

### 8.3 Palette

Seize dossiers : quatorze navires joués et deux maquettes du banc. Navire de validation : KVLCC2 ; second navire de validation, bi-hélice : ferry de 100 m d'Hiroshima ; premier navire joué : `ferry_215`.

**Noms des navires** (ETDEL, 16/12/2026) : « On devrait nommer les navires par leur type et taille […] Mais du coup aucun nom de navire. »

- Nom affiché (`[identite] nom` ; listes, fiches PDF, AIS) : type en français et longueur hors tout arrondie au mètre, rien d'autre (« Ferry 215 m »). Identifiant (dossier, `modele` des scénarios) : le même en minuscules sans accents (`ferry_215`). Deux navires de même type et de même longueur se distinguent par un trait objectif, jamais par un nom.
- Exceptions : `kvlcc2` s'affiche « VLCC 320 m », sa Lpp publiée (sa L_OA de 333 m est ESTIME) ; `kvlcc2`, `kvlcc2_l7` et `ferry_hiroshima_maquette` gardent leur identifiant, celui du banc de validation et de ses références ; les maquettes se nomment par leur Lpp.
- Un navire réel se cite comme source, dans les commentaires et `[sources]` de la fiche et dans les tableaux ci-dessous, jamais dans un nom ni un titre. Les dossiers de `modeles_tiers/navires_recus` gardent le nom du modèle reçu : c'est sa source.
- Anciens identifiants : `bibliotheque.NAVIRES_REMPLACES`. Un scénario ou une session enregistrés qui en portent un se chargent avec le nouveau, message au journal ; un ancien dossier resté sur le disque n'est plus proposé.
- Un seul navire par type et par source : `ferry_215` porte la physique et les sources de la classe E-Flexer, `kvlcc2` est le seul VLCC. Aucun navire n'est caché.

**Navires à modèle 3D généré** (§ 8.5) :

| Dossier | Navire | Caractéristiques | Propulsion | Sources |
|---|---|---|---|---|
| `kvlcc2` | VLCC 320 m (KVLCC2, navire de validation du MMG) | Lpp 320 m, B 58 m, d 20,8 m ; L_OA 333 m (ESTIME) ; annexe A | 1 hélice à pas fixe, deux-temps lent, 1 safran | Yasukawa et Yoshimura (2015) ; SIMMAN 2008 |
| `ferry_108` | Ferry 108 m (bi-hélice, étude de l'université d'Hiroshima) | Lpp 100 m, B 18 m, d 4,85 m ; L_OA 108 m (ESTIME) | 2 hélices à pas fixe, 2 safrans (safran équivalent), 1 propulseur d'étrave de 100 kN (choix d'ETDEL) | Okuda et al. (2019, 2021) ; `docs/recherches/navire_bihelice.md` |
| `chalutier_16` | Chalutier 16 m (coquillier de la Manche) | 15,95 × 7,20 m hors tout, B 7,0 m (flottaison), lège 102 t, 330 kW, 9,5 nœuds ; tout le reste ESTIME | 1 hélice à pas fixe en voûte, inverseur-réducteur, 1 safran | Baird Maritime (*Mère du Christ II*, *Télémaque*, *Yaka II*), Piriou ; Kim et Lee (2021) ; `docs/recherches/j10_pnj.md` § 10 |
| `kvlcc2_l7`, `ferry_hiroshima_maquette` | Maquette de VLCC 7 m (L7), maquette de ferry 3 m (1/33,333) | — | — | Mêmes sources |


**Navires à modèle 3D reçu**, physique écrite par `estimer_navire` (§ 8.2), sauf celle du ferry de 215 m, tenue à la main, conformes aux critères de l'OMI au banc (§ 5.13). Navire réel d'où viennent les données : dernière colonne, en italique.

| Dossier | Navire | L_OA × B | Famille, propulsion | Service | Modèle reçu (auteur, site, licence) ; navire source des données |
|---|---|---|---|---|---|
| `ferry_158` | Ferry 158 m | 157,65 × 23,3 m (largeur publiée, Deltamarin ; modèle 22,63 m) | `bi`, 2 propulseurs | 19,5 nœuds | `barfleur` (@SeaArchitecture, 3D Warehouse) ; *Barfleur* |
| `ferry_215` | Ferry 215 m | 214,5 × 27,8 m (largeur publiée, DFDS et Deltamarin ; modèle Knossos 25,55 m) | fiche à la main, propulsion `bi`, 3 propulseurs | 22,4 nœuds aux essais, 22 en service | `knossos_palace` (phaxmodels, 3D Warehouse), repeint ; classe E-Flexer, *Stena Estrid* et *Côte d'Opale* |
| `ferry_180` | Ferry 180 m | 179,7 × 28,3 m (largeur publiée, Wikipédia ; modèle 28,88 m) | `bi`, 2 propulseurs | 21 nœuds | `pride_of_kent` (iPierre, Sketchfab, CC-BY 4.0) ; *Pride of Kent* |
| `roulier_199` | Roulier 199 m | 199 × 26,6 m | `bi`, 2 propulseurs | 24 nœuds | `coraggio` (PM3D, 3D Warehouse) ; *Coraggio* |
| `porte_voitures_200` | Porte-voitures 200 m | 200 × 37,9 m (largeur du modèle) | `mono`, 1 propulseur | 19 nœuds | `k_line` (source inconnue) |
| `conteneurs_176` | Porte-conteneurs 176 m | 176,29 × 30 m | `mono`, sans propulseur | 13,5 nœuds | `blandine_delmas` (PM3D, 3D Warehouse) ; *Blandine Delmas* |
| `conteneurs_396` | Porte-conteneurs 396 m | 396 × 54,84 m (largeur du modèle ; navire réel 53,6 m) | `mono`, 2 propulseurs | 25,1 nœuds | `cma_cgm_marco_polo` (@SeaArchitecture, 3D Warehouse) ; *CMA CGM Marco Polo* |
| `conteneurs_294` | Porte-conteneurs 294 m | 294 × 26,9 m (largeur du modèle ; Panamax réel 32,2 m) | `mono`, 1 propulseur | 24,5 nœuds | `container_ship` (RBI, 3D Warehouse) |
| `petrolier_260` | Pétrolier 260 m | 260 × 32,3 m | `mono` | 15 nœuds | `tanker_suezmax` (Art Blender, Sketchfab, CC-BY 4.0) |
| `chalutier_20` | Chalutier 20 m | 20 × 6,6 m, 447 kW | `peche` | 10 nœuds | `peche_smal_fishing_trawler` (gogiart, Sketchfab, CC-BY 4.0) |
| `chalutier_24` | Chalutier 24 m | 24 × 5,73 m (largeur du modèle), 492 kW | `peche` | 10,5 nœuds | `peche_salt_beaten` (Moon Moon, Sketchfab, CC-BY 4.0) |

**Ferry 215 m** (premier navire joué ; source : classe E-Flexer) : version de 214,5 m au tirant d'eau de conception, à trois propulseurs d'étrave comme le *Côte d'Opale*.

- Dimensions : L_OA 214,5 m ; Lpp 202,5 m ; B 27,8 m (28,43 m hors tout) ; d 6,4 m (conception) ; 41 671 UMS (*Stena Estrid*) ou 40 331 UMS (*Côte d'Opale*, Wikipédia) ; 9 777 tpl ; *Côte d'Opale* selon DFDS : 215,9 m, d 6,6 m (probablement le tirant d'eau d'été, ESTIME).
- Vitesse : 22,4 nœuds aux essais au tirant d'eau de conception, 22 en service ; sur une ligne d'arbres, l'autre en drapeau : 18 nœuds en exploitation, 18,5 nœuds atteints aux essais.
- Propulsion : 2 × MaK 12M43C de 12 600 kW, réducteurs ; 2 hélices à pas variable à mise en drapeau ; 2 safrans à volet ; 3 propulseurs d'étrave de 2 400 kW (le troisième supposé identique, ESTIME) ; stabilisateurs.
- Sources : Wikipédia (classe E-Flexer), NI Ferry Site (*Stena Estrid*), Ship Technology et DFDS (*Côte d'Opale*), Deltamarin, Cruise Ship Industry (*Stena Estrid*) ; `docs/recherches/ferry_215_estime.md`.
- Il est estimé dans son ensemble : formes, C_b, G et inerties, hélices, safrans, fardage et hauteur d'œil sont ESTIME ; sa fiche de manœuvre est marquée ESTIME en entier. Fardage, postes de vue et silhouette viennent du modèle 3D reçu. C'est aussi la fiche de référence de la famille `bi` (§ 5.15).

Données publiques de chaque navire (machine, vitesse, hélice) : `[estimation] source_navire` et `[sources]` de sa fiche. `conteneurs_176` et `roulier_199` sont aux dimensions réelles de leur navire source ; quand l'échelle uniforme du modèle donne une largeur différente de la largeur réelle, `[dimensions] B` est celle du modèle (ESTIME).

### 8.4 Fiches des navires

Une fiche PDF de manœuvre par navire joué (pas les maquettes du banc), **calculée par le simulateur à chaque génération**, jamais tenue à la main. Aucun nom de navire dans le code : le calcul suit le type de propulsion lu dans `navire.toml` (pas variable à levier, ou pas fixe à transmetteur, avec son type de machine et ses crans ou son levier de régime).

- **Commande** : `python -m pytheas.banc_essais --fiches [--navire <id>... | tous] [--sortie DOSSIER] [--apercus DOSSIER]` (aussi `Pytheas.exe banc_essais --fiches`) ; fichiers `fiche_<id>.pdf`, dans `enregistrements\fiches\` par défaut ; `--apercus` écrit aussi chaque page en PNG. Fiches à la demande : la construction du livrable ne les produit pas. Modules `pytheas/banc_essais/fiches.py` (calcul, fonctions du banc) et `fiches_pdf.py` (mise en page, matplotlib seul, extra « banc »).
- **Forme** : A4 portrait, quatre pages, en français ; page 1 en résumé façon affiche de timonerie, pages 2 à 4 en livret de manœuvre. Esprit de la Rés. A.601(15) de l'OMI (fiche du pilote, affiche de timonerie, livret de manœuvre) et définitions de MSC.137(76), sans en copier la mise en page. Nœuds, mètres et milles, sans encablures.
- **Contenu** : identité et dimensions ; profil et vue de dessus du modèle 3D, à la même échelle (à défaut, silhouette simple tirée de `[silhouette]` et `[postes_de_vue]`) ; zone masquée sur l'avant (droite de l'œil qui rase l'étrave, comparée à SOLAS V/22 ; œil à la place de la fiche, `[postes_de_vue]`, pas au point de vue « timonerie » reculé derrière le pupitre, ETDEL, 16/12/2026) ; machine, hélices, vitesses par position du transmetteur (pas fixe à crans), du levier de régime ou du levier de pas (pas variable, modes manœuvre et combiné), temps de réponse et d'inversion, air de lancement ; safrans et propulseurs (évitage sur place) ; girations barre toute à la vitesse de service (campagne J1 du banc) et de manœuvre ; arrêt d'urgence (essais E4-5, E4-7, E4-15) et arrêt en erre ; zig-zags 10°/10° et 20°/20° ; petits fonds (régime de manœuvre gardé, h/T = 2 ; 1,5 ; 1,2) ; squat de Barrass du simulateur selon la vitesse et h/T ; conditions, notes (écarts consignés dont dépend une valeur), références.
- **Vent de travers limite** : non calculé ; la fiche le dit.
- **Marques** : chaque page porte la version, la date et « Valeurs du simulateur Pytheas (navire simulé, zone fictive) : ne pas utiliser pour la navigation » ; valeurs ESTIME marquées ; fiche d'un navire estimé (`[estimation]`, ou `[fiche] estime = true`) marquée ESTIME en entier, avec les notes de sa famille.
- **`[fiche]`** (sans effet sur la physique) : `estime` (navire estimé dans son ensemble), `estimees` (clés marquées ESTIME en plus, ex. `["L_OA"]`), `mat_avant` (mât avant sur la silhouette), `precision_helice` (texte, ex. « en voûte »), `notes` (textes imprimés).
- **Vues du modèle** : depuis Pytheas, `godot --path ..\Phileas res://navires3d/vitrine.tscn -- --vues [--navire <id>]` (une fenêtre s'ouvre) écrit `vue_profil.png` (vu de tribord, l'avant à droite), `vue_dessus.png` (l'avant à droite, bâbord en haut) et `vues.json` dans le dossier du navire : projection orthogonale, fond transparent. À refaire pour un navire nouveau ou dont le modèle change.

### 8.5 Modèles 3D des navires

Phileas dessine chaque navire avec son **modèle reçu** s'il est installé sur le poste et que le réglage le permet (« Modèles 3D téléchargés » du menu Réglages, option `--modeles-tiers oui|non`, oui par défaut), sinon avec **notre modèle généré** du gabarit `[apparence] gabarit` (secours). Le même modèle sert au navire conduit (sa timonerie vue du dedans, § 8.6) et aux autres (vus du dehors). Aucune physique dans les modèles (§ 2).

Fenêtres, sabords et vitres sont opaques sur tous les navires (vitre sombre, ESTIME) ; seules les vitres de notre timonerie et de nos ailerons, sur le navire conduit, sont ouvertes (§ 8.6).

**Modèles générés** (Phileas `navires3d/`, classe `Navire3D`) :
- Coque paramétrique et superstructures construites par le code à l'échelle de la fiche : L_OA centrée sur Lpp, B, d, franc-bord, château, timonerie, ailerons, plages et feux publiés par le serveur sont tenus ; le reste est ESTIME, en fractions des dimensions, d'après des navires réels (`docs/recherches/j8_navires_3d.md` § 3).
- Gabarits (`gabarits.gd`) : `petrolier` (KVLCC2 ; secours des navires de charge reçus), `ferry_215` (timonerie et ailerons fermés du ferry de 215 m conduit, posés sur son modèle reçu ; navire entier si ce modèle manque ; silhouette de la classe E-Flexer : flancs affleurants, toit jusqu'à la courbe arrière, cheminée longue et basse dans le tiers arrière, ailerons fermés et couverts), `ferry_108`, `chalutier_16`.
- Aucune image : fenêtres et livrées dessinées par les shaders. Niveaux de rendu (§ 11.2) : compatibilité (12 000 à 21 000 triangles), standard, élevé. Niveaux de détail : silhouette toujours, apparaux moyens jusqu'à 4 km, petits apparaux jusqu'à 900 m.
- Nuit : une part des fenêtres éclairées (salons 90 %, cabines 35 %), timonerie sombre.
- Géométrie cohérente : aucune pièce isolée, supports portés, montants sur l'allège, lanternes d'une pièce.
- Export d'un navire généré en `.glb` (essai de la chaîne d'import) et paquet `modele.pck` d'un modèle reçu importé (`--empaqueter`) : Phileas `outils/exporter_navire.gd`.

**Modèles reçus** :
- **Sources** : modèles téléchargés par ETDEL (3D Warehouse, Sketchfab), admis selon leur licence pour l'usage privé d'ETDEL et de son cercle proche (§ 3). Rangés dans `modeles_tiers\navires_recus\<source>\` : fichier reçu tel que téléchargé et `source.toml` (`titre`, `auteur`, `lien`, `licence`, `date`, `fichier`, `notes`). Versionnés dans le dépôt privé, jamais publiés. Crédits CC-BY dans l'écran « À propos » (§ 11.8).
- Un fichier `.blend` reçu se convertit en `.glb` avec Blender (`_SIMU\outils\blender`), rangé à côté du fichier reçu ; la chaîne d'import n'utilise ni Blender ni bibliothèque d'images (§ 3).
- **Recette** : section `[modele_3d]` de la fiche du navire. **Import** : `python -m pytheas.outils.importer_modele --fiches [noms]` (sans nom : tous les navires à `[modele_3d]`) écrit `modele_importe.glb` et `manifeste.json` dans `navires\<id>\`, gardés quand ETDEL a validé le modèle. Import isolé : `python -m pytheas.outils.importer_modele <navire> [<fichier>] [options]` (`--aide`). Le B du manifeste est la largeur mesurée du modèle ; Phileas étire le modèle en largeur du rapport B de la fiche / B du manifeste (ETDEL, 01/12/2026 : l'étirement est gardé ; le ferry de 215 m, à ×1,088, reste à juger à l'essai). Les feux de côté se posent sur le livet. Tout réimport se contrôle par `tests\outils\comparer_glb.py` contre le modèle en place : le bloc binaire doit rester identique, seuls les nœuds `feu_cote_*` et le B du manifeste peuvent changer ; tout autre écart arrête le réimport (réimport contrôlé des 12 navires le 02/12/2026, journal `.claude\taches\journal\reimport_controle.md`).
- **Chaîne** (`pytheas/outils/importer_modele.py`, `modele3d_gltf.py`, `modele3d_collada.py`, `modele3d_scene.py` ; numpy et bibliothèque standard) :
  1. lecture glTF 2.0 (`.glb`, `.gltf`) ou Collada (`.dae`, `.kmz`, `.zip` ; archive Sketchfab en glTF) ; Collada ramené en mètres, Y en haut ;
  2. nettoyage des objets parasites par leur nom (eau, socle, plan, sol, ciel…) et leur forme (plan d'eau, socle, objet éloigné) ; `garder`, `retirer`, `seulement` ; `repeindre_boites` (§ 8.8) ;
  3. orientation : axe long par composantes principales, sens de l'étrave donné par la recette (`etrave_plus`, vu en images), `lacet` en correction ;
  4. échelle uniforme sur L_OA (proportions du modèle gardées), centrage sur le milieu de Lpp et sur le plan diamétral du bordage ;
  5. flottaison sur le trait de peinture du modèle (`flottaison`, m au-dessus de son point le plus bas) ;
  6. faces que SketchUp n'écrit que d'un côté dessinées des deux, normales remises du côté de la face (`faces_retournees`) ; corrections d'aspect `repeindre_zones` et `conteneurs` (§ 8.8) ;
  7. matériaux : `recolorer` (§ 8.8), vitres opaques, rambardes et grillages à canal alpha ajourés, unis opaques fusionnés (couleur cuite dans les sommets), textures d'origine gardées telles quelles et montrées en mipmaps ;
  8. petits détails retirés (`details = "simplifier"`) : antennes, haubans, montants fins, très petites pièces et petites pièces très denses ; mains courantes et tuyaux ramenés à un prisme ; le mât qui porte un feu reste ;
  9. niveaux de détail : LOD0 = modèle d'origine, coque entière ; LOD réduits au loin seulement (30 000, 6 000 et 1 500 triangles, passage à 15, 40 et 100 L_OA, ESTIME) ;
  10. points des feux et drisse des marques (§ 8.7) ;
  11. passerelle du modèle mise à part dans le LOD0 (`PasserelleModele`, § 8.6) ;
  12. écriture du `.glb` (nœuds LOD, `PasserelleModele`, Points) et du manifeste (source, transformations, nettoyage, passerelle, LOD, points, statistiques, alertes).
- **Clés de `[modele_3d]`** : `source` (dossier de `modeles_tiers\navires_recus\`), `fichier`, `flottaison`, `mats` (têtes de mât `[x, z]` du modèle, de l'avant vers l'arrière), `etrave_plus`, `lacet`, `haut`, `etrave`, `echelle` (`uniforme` par défaut), `garder`, `retirer`, `seulement`, `recolorer`, `repeindre_zones`, `repeindre_boites` et `repeindre_matiere`, `conteneurs`, `passerelle` (`separer` par défaut), `haut_passerelle`, `details` (`simplifier` par défaut), `triangles`, `lod`, `distances_lod`, `faces_retournees` (vrai par défaut), `sans_carene`, `decalage_vertical`, `retirer_pieces` et `retirer_pieces_matiere` (0.28.0, chantier : pièces soudées entièrement dans une boîte `[x0, x1, y0, y1, z0, z1]` du repère navire, z au-dessus de la flottaison, et toutes de cette matière, quand `retirer` ne les sépare pas d'un objet qui en porte d'autres ; premier emploi : batayole du gaillard du chalutier de 20 m). L'import écrit ses sorties par fichier temporaire et remplacement : un lien dur d'une autre copie garde l'ancien contenu.
- **Installation** : Phileas cherche `navires/<id>/` (et `modeles_tiers/<id>/`, paquet `modele.pck` compris) dans `PYTHEAS_MODELES_TIERS`, puis, exporté, à côté de l'exécutable, un et deux niveaux au-dessus et dans `..\Pytheas` ; lancé depuis son projet, dans `..\Pytheas`. Modèles reçus et consoles sont, comme le monde, sur le serveur seul : un PC à vue 3D d'un autre PC les demande au serveur et ne les garde qu'en mémoire (même règle que le monde, § 11.6 ; le code lit encore les fichiers du PC : À faire 0.30.0). Un modèle est remis à l'échelle si les dimensions de la fiche ont changé depuis l'import.
- **Essai de cohérence des modèles générés** (outil d'essai, non publié) : `godot --headless --path ..\Phileas --script res://tests/coherence_navires3d.gd [-- --navire <nom>]` : sur le registre des pièces d'`atelier.gd`, à chaque niveau de détail, dehors et dedans : aucune pièce isolée, supports portés, montants de l'allège au linteau, lanternes d'une pièce sur leur support, yeux et plages à 1,70 m du sol, plancher sur le pont, points au bordé à 0,3 m du livet. Mobilier de la timonerie non couvert.

### 8.6 Passerelles

**Postes de vue** (`[postes_de_vue]`, `[silhouette]`) : timonerie, ailerons bâbord et tribord, arrière de la passerelle, plages avant et arrière, et points au bordé des plages (bâbord, tribord). Commandes de la vue : § 11.2.
- Yeux dans le volume de la timonerie du modèle 3D. Sur un modèle reçu (ESTIME, relevés sur le modèle) : `x` = façade de la timonerie à hauteur des yeux − 1,20 m ; `hauteur_oeil` = plancher de la timonerie + 1,70 m ; `y_aileron` = bout de l'aileron, ou, sur un petit navire sans aileron, poste de côté contre la vitre latérale, 0,4 m en dedans du flanc de la timonerie mesuré à hauteur d'œil ; plages : ci-dessous. Corrigés sur mesure ETDEL ou sur sa décision.
- **Plages de manœuvre aux coins extrêmes** (ESTIME, choix d'ETDEL du 19/11/2026 : au plus loin que permet le navire, pour juger les distances devant et derrière) : points au bordé (`x_borde_plage_*`, `y_borde_plage_*`) ; arrière : coin du tableau et du bordé sur le pont de la plage arrière, homme contre le pavois ou la lisse, 0,3 m en dedans du tableau et 0,3 m en dedans du bord du pont (y = demi-largeur du pont à cet x − 0,3 m), au début de l'arrondi d'un coin arrondi ou abattu ; avant : point le plus en avant du pavois de son bord sur le pont de la plage avant où un homme tient encore debout contre lui : demi-largeur du pont ≥ 1,0 m, y = demi-largeur − 0,3 m ; apparaux (chaumard, bitte, guindeau) sur le point : le plus près possible en dedans. Conditions de mesure ajoutées (ESTIME, question 9) : pont presque horizontal sous l'homme (tonture comprise, pas la face inclinée d'un pavois), aucun apparaux sous lui, rien à moins de 0,25 m de l'œil (plan proche de la caméra : 0,2 m), yeux au-dessus du pont et non du pavois. `hauteur_plage_*` = pont à cet endroit + 1,70 m (les points au bordé prennent cette hauteur, `postes_vue.gd`) ; `x_plage_*` à la même abscisse, sauf sur un modèle généré dont la forme en dépend (début de la tonture du ferry de 100 m, pavois arrière du gabarit `ferry_215` : `gabarits.gd`) ; la hauteur du shelter du chalutier et du gaillard et de la dunette du pétrolier se déduit de `hauteur_plage_*`, qui reste celle du pont. Un seul point pour les deux bords : sur un modèle dissymétrique, le bord le plus étroit, ou un point valable des deux bords. Mesure : lancers verticaux sur `modele_importe.glb` (LOD0) d'un modèle reçu ; `coque.gd` et les pièces du modèle généré, sans fenêtre, sinon.
- **Point de vue « timonerie » : officier debout derrière le pupitre** (ETDEL, 16/12/2026). Le seul point de vue recule ; `x` de `[postes_de_vue]` ne bouge pas (façade, pupitre, feux de côté et fiche de manœuvre en dépendent). Recul calculé par Phileas au chargement du navire, jamais saisi : bord arrière du pupitre posé, cherché à 0,25 m de l'axe au plus, plus 0,3 m (demi-épaisseur du corps 0,15 m et autant de jeu, ESTIME), sans sortir de la timonerie (`poste/vue3d/timonerie.gd`, `recul_debout`). Valeurs : 1,15 m avec la grande console (porte-conteneurs de 396 m, ferries de 215 m et de 180 m, VLCC, pétrolier de 260 m, roulier, porte-voitures), 0,91 m avec les pupitres (porte-conteneurs de 176 m et de 294 m, ferries de 158 m et de 108 m), 0,02 à 0,08 m sur les chalutiers. Contrôle : Phileas `outils/verifier_point_timonerie.gd`.
- Ferry 215 m, relevé sur le modèle reçu (ESTIME) : yeux à 23,9 m au-dessus de la flottaison (plancher de sa timonerie + 1,70 m), à x = +83,1 m (façade à 84,3 m) ; ailerons à y = 15,0 m. Sur une photographie de profil de la classe à la même longueur, les vitres de la timonerie sont à ≈ 24 m et la façade à 23 m de l'étrave.
- `[postes_de_vue]` facultatives : `z_feu_cote` (feux de côté sur le toit d'un aileron fermé), `x_feu_cote` (feux de côté pas en avant du feu de mât avant, annexe I 3 b).

**Timonerie du navire conduit** : la nôtre, aux cotes communes au modèle généré et à la chaîne d'import (`gabarits.gd`, `timonerie`) : plancher 1,70 m sous les yeux (`HAUTEUR_YEUX` de `socle/postes_vue.gd`, seule définition de Phileas, reprise par `importer_modele.py` et `estimer_navire.py` : H_BR = yeux − 1,70 + 2,80), toit 2,80 m au-dessus du plancher, façade 1,2 m devant les yeux, fond 5,0 m derrière, ailerons jusqu'aux feux de côté ; allège 1,0 m, vitres de façade inclinées de 15° vers l'extérieur, montants tous les 1,6 m au plus, hors de la ligne des yeux ; sans essuie-glaces. Ailerons ouverts (KVLCC2, ferry de 100 m) ou fermés et couverts (Ferry 215 m : bandeau vitré continu, vitrage presque jusqu'au plancher sur une plinthe de 0,2 m (ESTIME), fenêtre de 1,2 × 0,75 m au plancher en arrière des yeux). Sur nos modèles générés, pavois et lisses des plages à 1,2 m au-dessus du pont (ESTIME, au moins 1 m : ILLC 1966, règle 25).

**Passerelle d'un modèle reçu** : ses triangles dans le volume de notre timonerie et de nos ailerons (élargi de 0,5 m), coupés à ses faces, vont à part (`PasserelleModele`) : montrés au trafic, retirés sur le navire conduit, où Phileas pose la nôtre. Sur le navire conduit, rien du modèle ne dépasse à hauteur des vitres devant les yeux ; une lanterne dont le mât a été retiré n'est pas dessinée ; sur un petit navire, le pont avant reste, vu par les vitres.

**Timonerie à la taille du navire, un seul pupitre** :
- Une timonerie garde la taille du navire ; elle n'est jamais agrandie pour y loger un pupitre : sur un petit navire, c'est le pupitre qui est coupé.
- Un seul pupitre, en façade, contre l'allège ; ni sièges, ni mobilier à l'arrière, ni répétiteurs suspendus ; portes vers les ailerons quand la timonerie a des cloisons latérales ; plafonniers.
- Console choisie selon la largeur entre cloisons (Phileas `poste/vue3d/timonerie.gd`) : 20 m et plus, grande console `ships_driving_systems_2` réduite à 79 % pour ne pas cacher l'étrave (dessus des écrans sous 1,30 m ; façade à 1,1 m des yeux) ; 8,2 m et plus, pupitres `integrated_navigation_system` ; 3,6 m et plus, `integrated_navigation_system_court` (ses deux parties droites, 3,4 m) ; en dessous, ou si la console n'est pas installée, notre pupitre généré (plan de travail qui part de l'appui de l'allège, incliné de 20° vers l'officier, écrans éteints encastrés ; aucune pièce ne dépasse l'appui, les montants des vitres restent vus posés dessus).
- Écrans des consoles : images fixes du modèle reçu, jamais nos instruments (instruments et appareils : § 6, § 11). Peinture d'origine des consoles gardée, sauf la matière blanche par défaut de SketchUp, passée au sombre du pupitre.
- Consoles reçues : `modeles_tiers\passerelles\<nom>\`, fichier reçu et `source.toml` ; `python -m pytheas.outils.importer_modele --consoles` y écrit `console.glb` (recettes `CONSOLES` de `importer_modele.py` : sol, bornes, objets retirés, couleurs, `troncons_z` pour un pupitre coupé ; `integrated_navigation_system_court` est tiré de `integrated_navigation_system`). Les consoles sont du décor : elles se modifient librement, sans attendre de réponse d'ETDEL.
- Nuit : plafonniers et rétroéclairage des écrans en rouge sombre ; faible lumière rouge aux niveaux de rendu standard et élevé.

### 8.7 Feux et marques portés par les modèles

- **Positions** : le serveur (`pytheas/serveur/feux_navire.py`) applique les règles de position de l'annexe I du RIPAM à la silhouette de la fiche (ESTIME) ; liste d'un navire de 50 m et plus, ou d'un navire de moins de 50 m (navire de pêche) ; feux de pêche de la règle 26 avec `[identite] peche`. Feux de côté sortis des ailerons : aileron ouvert, sur le pavois de son bout (y = y_aileron + 0,5 m, 1,4 m au-dessus du plancher de l'aileron) ; aileron fermé, sur son toit (`z_feu_cote`) ; toujours sous les trois quarts de la hauteur du feu de mât avant au-dessus de la coque (annexe I 2 g, comptée depuis le plus haut du feu de côté et du plancher + 1,8 m). Allumage : tableau des feux du conning pour le navire conduit, règle du serveur selon le statut pour le trafic (§ 9.3, § 11.9).
- **Modèle généré** : lanterne à sa position exacte, tenue par un bras depuis un mât à moins de 4 m, sinon par un poteau depuis la surface au-dessous ; point lumineux de taille constante, vu dans son secteur, éclat d'Allard (§ 11.2) ; feu à moins de 3 m de l'œil masqué (feu de côté vu de son aileron) ; projecteurs de pont la nuit.
- **Modèle reçu** (placement par la chaîne d'import, dessin par Phileas aux points repérés) :
  - feux de mât conformes à l'annexe I du RIPAM : sur les têtes de mât du modèle (`mats`) quand elles le sont, sinon sur un mât ajouté ou prolongé par la chaîne d'import. Règles tenues : feu avant à 6 m au moins au-dessus de la coque, ou à la largeur sans devoir passer 12 m (2 a i) ; feu arrière 4,5 m au moins plus haut (2 a ii) ; feu le plus bas de la colonne à 4 m au moins au-dessus de la coque (2 i ii) ; feu avant à un quart de la longueur de l'étrave au plus, feux distants de la moitié de la longueur, 100 m au plus exigés (3 a). Le feu avant qui doit monter ou avancer passe sur le toit de la timonerie, à l'aplomb des yeux ; le feu arrière recule du reste ;
  - colonne de signalisation et feux de pêche descendant du mât qui porte le feu de mât arrière (le mât unique sous 50 m), de part et d'autre, à 2 m d'écart (1 m sous 50 m, ESTIME : le mât de ces modèles n'a pas la place des 2 m de l'annexe I 2 i ii) ;
  - feux de côté au bordé ou près de lui (annexe I 3 b ; 1 m au plus en dedans de la demi-largeur du modèle à leur abscisse, ESTIME), à l'abscisse des yeux, ou à `x_feu_cote` quand la timonerie est en avant du feu de mât avant : contre le flanc du modèle s'il est au bordé, sinon au bordé sur un bras ajouté depuis ce que le modèle offre à leur hauteur (0,1 B au plus, ESTIME), à défaut au livet du pont, plus bas alors que sur le navire réel (`conteneurs_396`, `conteneurs_294`, `ferry_158`, `ferry_180` : rien au bordé à hauteur de passerelle, ou hauteur interdite par l'annexe I 2 g) ;
  - mâts et bras ajoutés : dans le LOD0 du modèle, blancs, à l'échelle du navire (mât de section carrée, côté = hauteur / 30, de 0,15 à 0,6 m ; bras de 0,2 m ; ESTIME) ; rien n'est ajouté dans le champ des vitres depuis les yeux de la fiche : un support posé sur la passerelle du modèle part avec elle sur le navire conduit (§ 8.6) ; un mât ajouté se pose sur un pont dégagé, son feu au-dessus et dégagé de toute obstruction (annexe I 2 f i ; marges ESTIME de `importer_modele.py`) ; l'annexe I prime sur la vue depuis la passerelle : sur le transporteur de voitures `porte_voitures_200`, le mât arrière ajouté et la colonne se voient par les vitres arrière et le feu de mouillage avant dépasse l'horizon droit devant, rien d'autre n'est ajouté sur l'avant ni sur les côtés ;
  - feux de poupe et de mouillage sur un vrai pont (au moins la moitié du franc-bord), au besoin plus vers le milieu ; feu de mouillage avant à 6 m au moins au-dessus de la coque sur un navire de 50 m et plus (annexe I 2 k), sur un poteau depuis le pont ; mouillage arrière au moins 4,5 m plus bas que l'avant (annexe I 2 k), au moins 1 m au-dessus du pont arrière ; autres poteaux 1,5 m au plus sur un modèle à mâts ;
  - feu pris dans une superstructure remonté 1,3 m au-dessus de son toit ;
  - lanternes à la taille du navire (pleine taille à partir de 50 m, 40 % à 20 m, ESTIME) ; lentille cachée hors du secteur du feu ; vert et rouge restent colorés vus de près.
- **Marques de jour** (`etat.navires[].marques`, de haut en bas : B boule, L losange, C cylindre, H cône pointe en haut, V cône pointe en bas) : noires, aux dimensions de l'annexe I § 6 (boule 0,6 m ; cônes 0,6 m de base et de haut ; cylindre 0,6 × 1,2 m ; losange de deux cônes base contre base ; 1,5 m entre deux marques, cônes de la pêche réunis par la pointe), à l'échelle de la longueur sous 20 m. Modèle généré : drisse au bout tribord de la vergue du mât le plus en avant, première marque 0,4 m sous la vergue (ESTIME). Modèle reçu : drisse 1 m sur tribord du feu de mât avant, sur le mât qui a la place, assez haute pour quatre marques.
- **Fenêtres éclairées la nuit** : modèles générés (§ 8.5) ; modèles reçus : matériaux dont le nom désigne une vitre (window, glass, vitr, fenetre, sabord, hublot), lueur ESTIME.

### 8.8 Livrées et aspect

- **Livrées, logos et noms peints des modèles reçus** : laissés tels quels (usage privé, § 3 ; question 10) ; le nom du navire, lui, suit le § 8.3. Une recette peut repeindre un modèle (`ferry_215` : peinture du *Côte d'Opale* sur le Knossos Palace, inscriptions de la livrée Minoan retirées, lettres de coque passées au blanc).
- **Nos modèles générés** portent des livrées inventées, sans nom, texte ni logo, sans salissure peinte ; cheminées en bandes aux couleurs de la livrée.
- **`[apparence]`** (lue par Phileas `navires3d/livree.gd`, ignorée par la physique, publiée telle quelle dans `navires[].apparence`) : `gabarit` ; couleurs « #rrggbb » (`couleur_coque`, `couleur_carene`, `couleur_haut_coque`, `couleur_bande`, `couleur_liseret`, `couleur_superstructure`, `couleur_bandeau`, `couleur_toit`, `couleur_pont`, `couleur_cheminee`, `couleur_cheminee_bande`, `couleur_cheminee_haut`, `couleur_vague_*`) ; hauteurs au-dessus de la flottaison (`limite_coque_ar`, `limite_coque_av`, `ligne_carene`, `bande_epaisseur`, `liseret`, `bandeau_bas`, `bandeau_haut`) ; bandes ondulées (`vagues`, `vagues_<a|b|c>_debut|fin|bas|haut|epaisseur`) ; `salissure` (0). Clé inconnue ignorée. Sur un navire à modèle reçu, `[apparence]` ne porte que le `gabarit` de secours.
- **Livrées nommées** : `[apparence.livrees.<nom>]` ne porte que les clés qui diffèrent de `[apparence]` ; cinq par modèle généré, inventées. Choix, tirage et publication à l'exercice : § 9.4. Un modèle reçu n'a que sa livrée.
- **Corrections d'aspect des modèles reçus** (recette `[modele_3d]`) : `recolorer` (motif du nom d'un matériau → couleur), `repeindre_zones` (triangles d'un matériau dans une zone `x`, `z`, `cote`, `horizontal` passés à un autre matériau ; `jumelles_de` : moitié d'un modèle SketchUp retournée, repeinte comme l'autre bord : `conteneurs_176`, `roulier_199`), `repeindre_boites` et `repeindre_matiere` (petites inscriptions encastrées passées à une matière), `conteneurs` (un conteneur, une couleur unie, teintes patinées variées, tirées de sa place sur la grille relevée : `conteneurs_396`).
- **Jugement de l'aspect** : au niveau de rendu par défaut, Compatibilité sans ombres portées (§ 11.2). Un artefact en bandes sur un modèle à double face se teste d'abord sans ombres ; sous Compatibility, des ombres portées passeraient le soleil en passe additive et surexposeraient les couleurs (Phileas `socle/rendu.gd`, `"ombres": 0`).

## À faire

### 0.30.0 — Fonctionnement
- Relevé à l'essai d'ETDEL du 18/11/2026, chalutier de 20 m depuis `chantiers\pyramide_phileas` (journal `navires_chalutier_franc_bord.md`) : (1) `modele_tiers.gd` ne trouve pas le Pytheas d'un chantier voisin (il cherche `chantiers\Pytheas`), la cabine retombe sur le gabarit et les consoles manquent : **corrigé et dans `main`** (Phileas e408d9e : `..\<nom>` d'un chantier `<nom>_phileas`, puis `_SIMU\Pytheas`, fusion du 22/11/2026 ; consoles posées au dossier d'essai par la construction, Pytheas `chantier/consoles` 5ce68c6, fusion du 22/11/2026) ; (2) le gabarit `peche` pose la timonerie et la plage arrière sous son shelter et son pavois (œil à 3,50 m, pavois à 3,6–4,2 m) : de la passerelle on ne voit rien : **corrigé et dans `main`** (Phileas 9c08955 : timonerie sur le shelter, pavois abaissés, œil ≥ 0,5 m au-dessus du pavois de l'étrave, fusion du 22/11/2026) ; (3) fiche `chalutier_20` mise d'accord avec le modèle reçu (« fais au mieux », ETDEL 18/11/2026), Pytheas `chantier/chalutier` (4010416), reporté dans `main` par `pyramide` (22/11/2026) : d 2,8 → 2,11 m (quille plate mesurée ; les 2,18 m venaient du talon), franc-bord 1,5 → 1,1 m, `chateau_arriere` −9 → 2,1 m, `chateau_hauteur` 3,1 → 3,5 m (feux gardés) ; banc : 10,0 nœuds gardés, diamètre tactique 2,98/3,33 → 2,59/2,86 Lpp, arrêt 5,20 → 4,20 L ; `tests\banc\empreintes_reference.json` régénéré au report. Hélice, safran et `k_N_r` calés sur le modèle (décision d'ETDEL du 18/11/2026, même branche, commit suivant) : D_P 2,3 → 0,99 m (Z 5), régime maximal d'arbre 213 → 831 tr/min, H_R 2,42 → 1,60 m, `k_N_r` 1,9 → 2,7 (K′ égal à celui de `chalutier_16`, 0,98 aujourd'hui, et non 0,8 noté le 07/11) ; banc : D′_T 2,84/3,00 Lpp, arrêt 6,46 L. `chalutier_24`, même travail, même branche : d 3,0 → 1,94 m, franc-bord 1,8 → 0,85 m, `chateau_arriere` −10,8 → −4,5 m, `chateau_hauteur` 3,2 → 4,15 m ; 10,5 nœuds gardés, diamètre tactique 3,52/4,04 → 2,93/3,32 Lpp, arrêt 4,39 → 3,20 L ; puis calé sur le modèle : D_P 2,5 → 1,25 m (Z 3), régime maximal 192 → 603 tr/min, H_R 2,62 → 1,47 m (surface 1,14 m² contre ≈ 0,9 m² sur le modèle), `k_N_r` 1,8 → 2,5 ; banc : D′_T 3,40/3,71 Lpp, arrêt 4,82 L. **Les deux modèles ont été ré-importés au report** (22/11/2026 ; `importer_modele --fiches chalutier_20 chalutier_24`, dans `main` : les `.glb` et manifestes sont des liens durs) : sans cela les feux posés sur le modèle descendent de 0,4 m (20 m) et 0,95 m (usé), sous le pavois.
- Modèles reçus et consoles demandés au serveur et gardés en mémoire seulement sur les PC à vue 3D d'un autre PC, avec le monde (§ 8.5, § 11.6 ; document 50, À faire 0.30.0).

### 0.42.0 — J23 Bibliothèques et éditeurs
- Assistant navires : client Godot du cycle du § 8.2, qui lit et modifie la fiche par le protocole, le serveur validant et écrivant le TOML (éditeurs : § 10.4).
- KCS (SIMMAN : Lpp 230 m, B 32,2 m, d 10,8 m, C_b 0,651 ; 1 hélice à pas fixe, 1 safran).
- Vraquier Supramax générique (données publiques, ESTIME ; 1 hélice à pas fixe, 1 safran).
- Petites unités (pilotine).
- Autres modèles physiques.
- Cas de chargement par navire.

### 0.45.0 et + — J26+ Options
- Remorqueur ASD (conduit ou au trafic), avec la propulsion azimutale (document 10) ; manette à part.
- Antennes radar animées sur les modèles 3D, si on le veut, sans priorité.

## Questions ouvertes

1. **Porte-voitures `porte_voitures_200`** : navire à identifier sur `captures/navires_3d/k_line_trois_quarts.png` ; source et licence du modèle inconnues. Défaut : modèle gardé pour l'usage privé.
3. **Feux de mouillage du ferry de 215 m** : pont arrière plus haut que la plage avant, le feu arrière (16,7 m) reste au-dessus de l'avant (15,5 m, à 6 m au-dessus de la coque, poteau de 6,9 m), contraire à l'annexe I 2 k ; ses autres feux sont conformes. Défaut : ainsi, le modèle reçu prime (ne se voit que sur ce navire échoué).
4. **Zone masquée des porte-conteneurs** sur la fiche : calculée par la droite qui rase l'étrave, alors que la pile de conteneurs masque davantage. Défaut : droite qui rase l'étrave seule.
5. **Vues du modèle 3D sur la fiche de manœuvre** (profil et dessus, page 1) : avis d'ETDEL sur le résultat. Défaut : vues du modèle 3D, silhouette simple quand les images manquent.
6. **Plage avant du porte-voitures `porte_voitures_200`** : le pont supérieur du modèle est bordé d'un rebord arrondi d'environ 2,5 m ; au coin avant, l'œil (1,70 m) ne voit pas par-dessus (le poste d'amarrage réel d'un PCTC est dans la coque, non modélisé). Défaut : point au coin selon la règle, tel quel.
7. **Points au bordé d'un modèle dissymétrique** (`porte_voitures_200` arrière : pont échancré à tribord par la rampe de quartier) : un seul point publié pour les deux bords (protocole). Défaut : point valable des deux bords (au tableau près de l'axe) ; un point par bord demanderait un changement du protocole.
8. **Homme penché aux plages** : décision d'ETDEL (22/11/2026) : borner le penché. Fait côté Phileas (§ 11.2 du document 50) : le penché est borné à 0,25 m du modèle affiché (ESTIME), ce qui le réduit sur `conteneurs_396` arrière, `porte_voitures_200` avant et arrière, `ferry_180` arrière et `petrolier_260` arrière, et le laisse libre sur `chalutier_20` avant. Reste : `roulier_199` avant, dont les yeux debout sont à 0,247 m du modèle, sous 0,25 m (règle de la question 9) : penché nul, fiche à reprendre (agent `navires`). Défaut : ainsi.
9. **Conditions ajoutées à la règle des plages** (§ 8.6 : pont presque horizontal, rien à moins de 0,25 m de l'œil, yeux au-dessus du pont) : elles arrêtent l'avant de `conteneurs_294` (pavois de ≈ 2 m), `roulier_199` et `porte_voitures_200` avant la demi-largeur de 1,0 m. Défaut : ainsi.
10. **Noms, logos et livrées réels encore visibles sur les modèles 3D reçus** (ETDEL, 16/12/2026 : aucun nom de navire), relevés sur les vues de profil : `ferry_180` (« P&O », « Pride of Kent », pavillon de la compagnie), `roulier_199` (« Grandi Navi Veloci », « Coraggio, Palermo », logo de cheminée), `conteneurs_176` (« Delmas », « Blandine Delmas », logo de cheminée), `porte_voitures_200` (« K », coque et cheminée), `ferry_215` (reste de « www.minoan » à l'arrière) ; l'autre bord, le tableau et l'avant sont à relever de même. Aucune inscription de navire lisible sur la vue de `ferry_158`, `conteneurs_294`, `conteneurs_396`, `petrolier_260` ni des chalutiers. Défaut : livrées, logos et noms peints laissés tels quels ; les retirer est un travail sur les recettes `[modele_3d]`.

## Références

### Documents utilisés
- `navires/*/navire.toml` (16 fiches) ; `pytheas/commun/bibliotheque.py` (format `navire.toml`), `pytheas/commun/chemins.py`.
- `pytheas/outils/estimer_navire.py`, `holtrop.py`, `importer_modele.py`, `modele3d_gltf.py`, `modele3d_collada.py`, `modele3d_scene.py`.
- `pytheas/banc_essais/fiches.py`, `fiches_pdf.py`, `__main__.py`.
- `pytheas/serveur/feux_navire.py`.
- Phileas : `navires3d/` (`navire_3d.gd`, `atelier.gd`, `gabarits.gd`, `livree.gd`, `modele_tiers.gd`, `vitrine.gd`), `poste/vue3d/timonerie.gd`, `socle/rendu.gd`, `socle/postes_vue.gd`, `outils/exporter_navire.gd`.
- `installation/NOTICE_ZONES_NAVIRES.md` ; `modeles_tiers/LISEZMOI.md` ; `source.toml` de `modeles_tiers/navires_recus/` et `modeles_tiers/passerelles/`.
- `CHANGELOG.md`.
- `docs/recherches/j8_navires_3d.md` (modèles générés, livrées, marques de jour, timonerie) ; `docs/recherches/j10_pnj.md` (livrées nommées, chaîne d'import, chalutier de 16 m) ; `docs/recherches/ferry_215_estime.md` (données et estimation du ferry de 215 m) ; `docs/recherches/navire_bihelice.md` (ferry de 100 m) ; `docs/recherches/ressources_libres.md` § 3, 5, 12 et 13 (modèles reçus, consoles, chaîne d'import, livrées réelles) ; `docs/recherches/j12a_passerelle_3d.md` § 3 et 4 (yeux de l'officier, timonerie fixe et sommaire, cotes).
- Références visuelles : `docs/references_visuelles/eflexer_profils_classe.webp`, `eflexer_trois_quarts_avant.webp`, `eflexer_vue_dessus.webp`.
- Wikipédia — *E-Flexer-class ferry*. https://en.wikipedia.org/wiki/E-Flexer-class_ferry
- NI Ferry Site — *Stena Estrid Fast Facts*. https://www.niferry.co.uk/stena-estrid-stena-line/
- Ship Technology — *Côte d'Opale Ferry*. https://www.ship-technology.com/projects/cote-dopale-ferry-denmark/
- DFDS (2021) — *Côte d'Opale delivered to DFDS*. https://www.dfds.com/en/about/media/news/cotedopale-delivered-to-dfds
- Cruise Ship Industry (2020) — *Stena Estrid's propulsion package unveiled*. https://www.cruise-ship-industry.com/stena-estrids-propulsion-package-unveiled/
- Yasukawa H., Yoshimura Y. (2015). Introduction of MMG standard method for ship maneuvering predictions. *J Mar Sci Technol* 20:37–52.
- SIMMAN 2008 — données KVLCC2 et KCS (géométries, essais libres).
- Okuda R., Yasukawa H. et al. (2019). *Conf. Proc. JASNAOE* 29:477–482 et 28:511–516 (ferry bi-hélice de 100 m).
- Okuda R., Yasukawa H. et al. (2021). Shallow water maneuvering simulation of a twin-screw ship by the MMG-based equivalent single rudder model. *Conf. Proc. JASNAOE* 32:479–484.
- Baird Maritime, Vessel Reviews (*Mère du Christ II*, *Télémaque*, *Yaka II*) ; Piriou (2019), chalutier coquillier de 16 m *Télémaque*.
- Kim S.-H., Lee C.-K. (2021). Estimation of maneuverability of trawl fishing vessel using an analytical method. *J. Mar. Sci. Eng.* 9:854.
- Taimuri G. et al. (2020). A 6-DoF maneuvering model for the rapid estimation of hydrodynamic actions in deep and shallow waters. *Ocean Eng.* 218:108103.
- Fujiwara T., Ueno M., Ikeda Y. (2005). *J. Japan Soc. Naval Archit. Ocean Eng.* 2:243–255 (efforts du vent).
- OMI — Résolution A.601(15) (renseignements sur la manœuvrabilité) ; Résolution MSC.137(76) (normes de manœuvrabilité) ; SOLAS, chapitre V, règle 22 (visibilité depuis la passerelle) ; MSC/Circ.982 (passerelle, hauteur d'œil de référence).
- OMI — RIPAM/COLREG 1972, règles 21 à 30 et 34, annexe I (positions des feux, marques de jour).
- Convention internationale sur les lignes de charge (ILLC 1966), règle 25 (pavois).
- Khronos Group — *glTF 2.0 Specification* ; ISO/PAS 17506:2012 (COLLADA 1.5).

### Documents utiles
- 3D Warehouse (Trimble), licence générale des modèles ; Sketchfab, licences Creative Commons des modèles.
- Garland M., Heckbert P. (1997). *Surface simplification using quadric error metrics* (niveaux de détail).
- Godot Engine — documentation : GLTFDocument, ProjectSettings.load_resource_pack, visibility ranges, moteur Compatibility.
- STCW, règle I/12 (utilisation des simulateurs) ; DNV-ST-0033 (*Maritime simulator systems*).
- Kongsberg — *K-Sim Navigation* (référence de niveau du simulateur).

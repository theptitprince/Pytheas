**Contrat (pour Monde) :** dans `balisage.json`, un bateau-feu est une entrée de `"classe": "LITVES"` (bateau-feu) ou `"classe": "LITFLT"` (feu flottant), avec les champs ordinaires (`x`, `y`, `lat`, `lon`, `attributs`, `modele`), `"flottant": true` et `"cible_radar": true` ; son feu est une entrée LIGHTS de `"support": "<id du LITVES/LITFLT>"`, `"flottant": true`. Pour que le feu soit à sa hauteur dans la vue 3D, le modèle « bateau_feu » de la banque doit porter un nœud « feu » au foyer. Aucun champ neuf.

# Interface : genre de balise « bateau_feu » (Pytheas et Phileas)

Tâche : `.claude\taches\monde_balisage_base.md` (LITFLT et LITVES, côté Pytheas et Phileas) ; étude : `journal\monde_balisage_base_etude.md`, C2. C'est un changement d'interface, à soumettre à l'orchestrateur général avant toute fusion. Rien n'est fusionné ni poussé.

## Copies et commits
- **Pytheas** : `chantiers\bateau_feu`, branche `chantier/bateau_feu`. `chantier.py nouveau` part de la tête du dépôt, qui était déjà 176a7cc : aucun `reset` n'a été nécessaire. Commit **a2aafe5**.
- **Phileas** : `chantiers\bateau_feu_phileas`, branche `chantier/bateau_feu`, depuis 3f30e98, import fait. Commit **533daa1**.

## Comment le contrat a été établi
- Pytheas lit `objet["classe"]` (`zone._genre_balise`), et rien d'autre.
- Phileas (`decor_balisage.gd`) pose un feu selon deux cas :
  - au nœud « feu » du modèle de son support, si ce support a un `modele` ;
  - sinon à Y = 0 si `flottant` est vrai, ou à `cote_foyer` s'il est faux.
- Monde écrit déjà la classe S-57 dans `classe`. Le seul ajout côté Monde est celui que décrit l'étude (C2) :
  - les classes LITVES et LITFLT sortent dans `balisage.json` ;
  - elles reçoivent `flottant` et `cible_radar` ;
  - le modèle de la banque est à faire.

## Diff par fichier
**Pytheas (a2aafe5)**
- `pytheas/commun/protocole.py` : « bateau_feu » est ajouté à `GENRES_BALISES`. `bibliotheque.py` l'accepte donc sans autre changement.
- `pytheas/commun/zone.py`, `_genre_balise` : LITFLT et LITVES donnent « bateau_feu » ; le test est placé avant le filtre BOY/BCN.
- `pytheas/serveur/capteurs/radar/processus.py` :
  - nouvelles constantes `DEPLACEMENT_BATEAU_FEU` et `SOMMET_BATEAU_FEU` ;
  - dans `cibles()`, un bateau-feu est un point diffuseur, σ = `sigma_navire(0,52 kt, f)`, réparti de 0 à 12 m.
  - Raccourci noté dans le code : pas de coque qui masque, pas d'étalement en gisement.
- `pytheas/outils/rendu_s57.py` : `symbole()` rend « bateau_feu » pour LITFLT et LITVES. Pour LITVES, le texte devient « LtV <OBJNAM> », comme l'instruction S-52. `empreinte_code()` change avec le module, donc les rendus en cache se refont d'eux-mêmes.
- `pytheas/commun/PROTOCOLE_RESEAU.md` : le genre est ajouté au tableau GENRES_BALISES.

**Phileas (533daa1)**
- `reseau/protocole.gd` : le genre est ajouté au miroir `GENRES_BALISES`.
- `socle/carte_s57/carte_s57.gd` :
  - `est_balisage` est vrai pour « bateau_feu » (case « Balisage ») ;
  - nouveau cadre de 24 × 12 px ;
  - `_dessiner_bateau_feu` dessine les symboles simplifiés de la S-52 : **LITVES02** (coque pleine et mât) pour LITVES, **LITFLT02** (coque pleine et rouf) pour LITFLT, en encre CHBLK selon la palette.
- `poste/carte_2d.gd` (carte de l'instructeur) : branche « bateau_feu », coque rouge et mât (Pub 114 : « Red hull, light tower amidships »). Avant, le genre donnait un cercle neutre. Cet ajout n'était pas demandé expressément, mais C2 le comptait dans le plus petit diff.
- **Vue 3D : aucun changement.** Dans un monde, `decor_zone` ne dessine pas les balises (`zone.du_monde()`), il n'y a donc pas de doublon. Le placement du feu, d'après la lecture du code :
  - si le bateau-feu a un modèle, le feu est au nœud « feu » de ce modèle, donc à la bonne hauteur ;
  - **sans modèle, le feu est à la flottaison (Y = 0)**. C'est l'état attendu tant que la banque n'a pas le modèle.

## Symbole S-52
Il n'y a pas de bibliothèque S-52 dans `_SIMU`. Celle d'OpenCPN est sur le PC : `C:\Program Files (x86)\OpenCPN\s57data\chartsymbols.xml`.
- **Table « simplified » (ECDIS)** :
  - LITFLT : symbole LITFLT02 ;
  - LITVES : symbole LITVES02, avec le texte « LtV %s ».
- **Table « paper chart »** : LITFLT01 et LITVES01, plus les variantes selon la couleur (LITFLT10 et LITFLT61, LITVES60 et LITVES61).
- **Le tracé reprend le HPGL** des symboles simplifiés : unités de 0,01 mm autour du pivot, rendues à 0,32 mm par px.

## Valeurs ESTIME et méthodes
| Valeur | Valeur retenue | Méthode |
|---|---|---|
| Déplacement d'un bateau-feu | ≈ 0,54 kt | 40,57 × 8,08 × 3,2 m × Cb 0,5 × 1,025 t/m³ (ffac566). Longueur et largeur : LV 21, 40,57 × 8,08 m, creux 3,81 m, sans tirant (National Historic Ships UK, n° 2330, https://www.nationalhistoricships.org.uk/register/2330/light-vessel-21). ESTIME : tirant 3,2 m, Cb 0,5. |
| σ en bande X (9 410 MHz) | ≈ 1 990 m² | `sigma_navire` (Skolnik, 52·f^½·D^{3/2}) sur ce déplacement. La formule est extrapolée sous son domaine, qui va de quelques kilotonnes à plus. MSC.192(79), tableau 2, ne donne pas de bateau-feu. |
| σ en bande S (3 050 MHz) | ≈ 1 130 m² | Même formule. |
| Sommet (haut des diffuseurs) | 12 m | Hauteur du feu de Greenwich (OSM `seamark:light:height` = 12, nœud 1445191917), en haut de la tour. C'est la plus basse des deux : Sandettie est à 15 m. Les diffuseurs vont de l'eau à ce sommet, comme pour un navire. |

## Tests et résultats
- **Code testé** : `PYTHONPATH=.` depuis la copie. Le test vérifie que `pytheas.__file__` est sous `chantiers\bateau_feu`.
- **Essai neuf** (scratchpad, non versionné : `test_bateau_feu.py`), **3 réussis** :
  - monde synthétique (fixture `monde_synthetique` des tests) avec un LITVES, un LITFLT, un LIGHTS porté et un BOYLAT, chargé par `charger_zone` (le chargeur du serveur) sans erreur ;
  - genres attendus, dont 2 « bateau_feu » dans le message de zone ;
  - σ et hauteurs du radar justes dans les deux bandes ; bouée inchangée (5 m², 3,5 m) ;
  - `symbole()` juste pour les deux classes.
- **Tests existants** (`test_monde_pyramide`, `test_monde_carte_radar`, `test_radar_fenetres`, `test_radar_file_pleine`, `test_radar_grille_cache`, `test_lambert_seul`, hors `lent`) : 16 réussis, 5 sautés, 3 en échec.
  - Les 3 échecs (`test_monde_carte_radar` sur `manche`) viennent de l'environnement : la copie n'a pas `monde\manche\zone.toml`.
  - Ils échouent de même sans le changement (vérifié par `git stash`).
- **Serveur réel sur la zone `essai`**, 3 s : sans erreur (150 pas, 879 µs en moyenne).
- **Phileas** :
  - import headless rc 0 ;
  - `--check-only` de `carte_s57.gd`, `carte_2d.gd` et `protocole.gd` : rc 0, aucune erreur ;
  - ouverture headless (`--quit-after 200`) : rc 0, aucun SCRIPT ERROR ni Parse Error.
  - Une première tentative d'import avait planté (rc 139). Elle a été refaite proprement, et son fichier temporaire est retiré.

## Ce qui n'a pas été fait ou vérifié
- **Serveur réel non lancé sur un monde qui porte un LITFLT** : le chargement a été vérifié par `charger_zone`, pas par `python -m pytheas.serveur`.
- **Rendu S-57 de bout en bout** non vérifié : aucune cellule ne porte encore de LITFLT ou de LITVES, puisque Monde doit d'abord les ajouter au gabarit et à l'exporteur.
- **Aucun contrôle visuel** du symbole ECDIS ni de la carte de l'instructeur : pas de capture.
- **Radar** : le bateau-feu n'a pas de coque qui masque ni d'écho étalé en gisement (raccourci noté dans le code).
- **Docs** : `_SIMU\docs` n'est pas touché. Texte proposé pour `docs/20_instruments.md` § 6.3, puce « Cibles » : « bateau-feu (LITVES, LITFLT) : σ d'un navire de 0,52 kt (Skolnik, ESTIME), de l'eau à 12 m ».
- **Aucun numéro de version ni CHANGELOG** : ils reviennent à l'orchestrateur à la fusion.

## Références
**Documents utilisés**
- `_SIMU\CLAUDE.md`
- `.claude\taches\monde_balisage_base.md`
- `.claude\taches\journal\monde_balisage_base_etude.md` (C2)
- `docs/20_instruments.md` § 6.3
- `Monde` (`chantiers\3D`) : `outils/monde_3d/donnees_moteur.py`, en-tête du format de `balisage.json`
- OHI S-52, bibliothèque de présentation, telle que l'embarque OpenCPN (`s57data\chartsymbols.xml`) : lookups LITFLT et LITVES, symboles LITFLT02 et LITVES02
- Skolnik M. I. (1974), *An empirical formula for the radar cross section of ships at grazing incidence*, IEEE Trans. AES-10 (2), via `sigma_navire`
- OMI MSC.192(79), tableau 2, d'après le code existant
- NGA Pub 114 (2026) et OSM, d'après l'étude C2

**Documents utiles**
- `pytheas/commun/PROTOCOLE_RESEAU.md`
- `docs/30_monde.md` § 7.12.1
- Pages Trinity House des bateaux-feux de Greenwich et de Sandettie (non lues), pour sourcer la coque

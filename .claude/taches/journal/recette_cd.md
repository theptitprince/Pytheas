<!-- ETDEL © 2026 — compte rendu : recette C (textes de consignes proposés) et D (liste du ménage des chantiers), constat seulement -->
# Recette C et D (28/11/2026) : textes proposés et ménage des chantiers

Lecture seule partout, sauf ce journal. Aucun `retirer` appelé. Constats du 28/11/2026 : Pytheas `main` = 87cb12a, Monde `main` = b19908a. Scripts de relevé au scratchpad, hors dépôt.

## C. Textes proposés

### C1. `docs\10_physique.md` § 5.8 : fond au pied des faces de quai (choix B)
**État actuel** : ni § 5.8 ni les Questions ouvertes ne disent rien du pied des faces de quai. Le correctif est dans `main` (Pytheas 11bd8e1, « Fusion de chantier/quai_fond », 27/11/2026). Rien à retirer.

**Où** : § 5.8, liste « Fond, livré par le monde », **juste après** la puce « **faces de quai (zone du monde)** » (l. 278, qui finit par « … ne sont pas des ouvrages de contact ; »), avant « niveaux : NM, zéro du monde… ». Le rapport disait « après pied des ouvrages » (l. 277) ; je place après les faces parce que la règle les cite (écart de placement seul).

**Texte exact (puce de niveau 2) :**

```
  - **pied des faces de quai (zone du monde ; ETDEL, 27/11/2026, choix B ; `environnement/champs.py`)** :
    - un point de carène lu à terre (cote sous `cote_terre`), à moins d'un pas de la grille d'une face de quai (le pas du niveau le plus fin qui répond au point, la bande étant bornée à la profondeur de la face), au droit du segment et d'un côté ou de l'autre, prend la hauteur d'eau lue à un pas devant la face, côté eau ;
    - la règle ne joue pas si ce point-là est lui-même à terre (angle rentrant) ; le fond n'est jamais rendu moins profond (on garde la plus profonde de la valeur brute et de la valeur corrigée) ;
    - près d'une face de quai, le mur que lit le fond est donc la face, et non l'isoligne PM95 qui en déborde de quelques décimètres ;
    - « à terre », la carte, la pose à quai (`controler_position`), le profil de berge et les autres ouvrages (portes d'écluse comprises) ne changent pas ; aucune double correction si la grille est déjà en eau au pied de la face (choix C, à venir chez Monde) ;
    - même règle pour le trafic et le navire joué ; sans zone du monde (zone d'essai) : tableau identique au bit près ;
```

**Question ouverte** : nouvel **item 11** de « Questions ouvertes » (après le 10, avant « ## Références »), qui prolonge l'item 6 :

```
11. **Bande d'un pas derrière une face de quai** (`.claude/taches/journal/quai_fond_face.md`) : un navire de trafic, avec ou sans `quai`, qui approche une face à moins de 0,4 m/s (contact lent admis) peut y entrer jusqu'à un pas de la grille (5 m) sans être figé : le contact « ouvrage » ne fige pas sous 0,4 m/s et le fond au pied des faces (§ 5.8) efface l'échouage dans cette bande. Le trou existait déjà dans `main` sur 3 à 4 m (jusqu'à l'isoligne PM95) ; il passe à 5 m. Défaut : inchangé, à voir à l'essai.
```

### C2. `docs\10_physique.md` § 5.13 : phrase E4-10
- **Elle est déjà écrite** : ligne 470, dans la puce d'E4-18 (« … ; E4-10 : décharge minimale de 30 s (MaK VM 43 C 08.2012 § 2.4 …), palier du combinateur … 260 s pour l'E-Flexer. C'est un essai mis en accord avec la loi sourcée ; … Borne de régime ≥ 99 % inchangée ; »). Aucun autre document de `docs\` ne cite E4-10 (grep). Rien à ajouter en double.
- **Ce qui manque** : (a) E4-10 n'a pas de puce propre ; (b) l'intitulé (l. 463) dit « E4-1 à E4-17 » alors qu'E4-18 y est décrit.
- **Deux retouches proposées, sans texte de fond nouveau** :
  1. l. 463 : `(E4-1 à E4-17)` devient `(E4-1 à E4-18)` ;
  2. l. 470 : couper la puce au « ; » avant « E4-10 : » ; la puce E4-18 finit par « … bande à confirmer par ETDEL). » et une puce propre `  - E4-10 (E-Flexer, navire libre, groupes `modes` et `lignes` de `banc_essais/essais_j4.py`) : décharge minimale de 30 s …` reprend le reste du texte actuel, mot pour mot.
- Constat du journal `banc_complet_main.md` point 4 (le banc ne juge pas le temps à 50 % de puissance après l'ordre : 33–36 s relevés contre ≈ 49 s MaK) : couvert par « ordre au Stop → point 2 … 50 s ± 10 % » (l. 470) et par la question 9 (fermée le 27/11). Rien à ajouter sans décision d'ETDEL.

### C3. `docs\50_postes.md` § 10.2 : clic, glissé, reprise d'écran
**(a) Clic et glissé** (journal `clic_glisse_navires.md`, essais réels du 17/11/2026 ; fusionné dans `main` le 27/11, Phileas 71529f3). Dans « **Navires.** » (l. 129), remplacer « placement d'un clic sur la carte, » par (reste de la phrase inchangé) :

```
placement d'un clic sur la carte (« Placer sur la carte » armé) ; sur un navire de la préparation, **clic : choisi** (page « Général » s'il est joué, « Trafic et routes » sinon), **glissé : déplacé, cap et vitesse gardés** (silhouette fantôme sous le pointeur, ordre, choix et changement de page au relâchement seul, mêmes validations du serveur ; un dépôt refusé, par exemple « contact au départ », remet le navire à sa place d'avant avec son motif en notification) ; un clic dans l'eau ne déplace rien ; exercice lancé : le navire choisi va au point du clic, comme avant ;
```

**(b) Reprise d'écran.** Deux endroits :
1. **§ 11.11** (l. 503-508 : l'écran d'une cabine n'est pas décrit au § 10.2), après « relancée, elle prend ceux de l'écran où elle s'ouvre. » :

```
Une fenêtre qui se reconnecte (même processus) annonce son dernier écran (`ecran.reprise`) et le retrouve, avec son numéro et sa place, si l'ancienne session est muette depuis plus de 1,5 s (`DELAI_REPRISE`) ; Phileas attend 2 s avant de se reconnecter (`DELAI_RECONNEXION`), donc une coupure vue passe. **Limite** : un processus relancé n'a pas de dernier écran à annoncer ; relancé moins de 5 s après le gel ou la coupure, c'est-à-dire avant l'expiration de l'abonnement de l'ancienne session (`DUREE_ABONNEMENT` = 5 s), il devient l'écran « /2 », sans place, et le reste après l'expiration de l'ancienne ; relancé après les 5 s, il prend l'écran de base et sa place. Deux fenêtres vivantes sur un même écran : la seconde reste « /2 ».
```

2. **« À faire »** l. 698-700, puce « Fenêtre de cabine qui se reconnecte avant que le serveur ait vu morte son ancienne session … non reproduit. » : **remplacer** par

```
- Fenêtre de cabine : la reconnexion du même processus reprend son écran (fait, 27/11/2026). Reste : un processus relancé moins de 5 s après le gel devient « /2 » (cause : pas de dernier écran dans un processus neuf, ancienne session non expirée). Défaut : accepté, à reprendre si ETDEL le demande (identifier l'appareil et l'écran plutôt que la session).
```

Chiffres (`reprise_arret.md`, `reprise_arret_essai.md` cas 1c ; code) : `PERIODE_ABONNEMENT` 1 s et `DUREE_ABONNEMENT` 5 s (`commun/protocole.py` l. 63-64), `DELAI_REPRISE` 1,5 s (`serveur/reseau.py` l. 250), `DELAI_RECONNEXION` 2 s (`client_pytheas.gd` l. 110). Essai 1c : B lancé 4,1 s après le gel de A : « /2 », A expire 7 s plus tard, B reste « /2 » ; B lancé 7 s après le gel : écran de base avec sa place. Aussi : un nom de poste que `_texte_sur` modifie (trop long) empêche la reprise (côté sûr).

### C4. `docs\40_navires.md` l. 199 : branches du chalutier
État au 28/11/2026 (`git merge-base --is-ancestor`) :

| Élément cité | Dépôt | État |
|---|---|---|
| e408d9e (modèles reçus depuis un chantier) | Phileas | **dans `main`** (fusion ef7b880, 22/11/2026) |
| 9c08955 (gabarit pêche, œil au-dessus du pavois) | Phileas | **dans `main`** (même fusion) |
| `chantier/consoles` 5ce68c6 | Pytheas | **dans `main`** (fusion d2746ec, 22/11/2026) |
| Fiches 20 m et usé (4010416, 99c77b1, 7e137a3) | Pytheas `chantier/chalutier` | **non fusionnée** : 5 commits devant `main`, tête b882c87 (les trois plus bb9230a : import par fichier temporaire et `retirer_pieces` ; b882c87 : batayole du gaillard retirée, vent réestimé) |
| `chantier/chalutier` | Phileas | 1 commit devant `main` : 5f06303 (pas des étiquettes de la jauge de régime du conning, sans rapport avec le chalutier) |

**Texte exact proposé** (remplacements dans la l. 199, reste inchangé) :
- (1) « **corrigé** sur Phileas `chantier/chalutier` (e408d9e : `..\<nom>` d'un chantier `<nom>_phileas`, puis `_SIMU\Pytheas`), non fusionné ; consoles posées au dossier d'essai par la construction, Pytheas `chantier/consoles` (5ce68c6), non fusionné ; » devient « **corrigé et dans `main`** (Phileas e408d9e : `..\<nom>` d'un chantier `<nom>_phileas`, puis `_SIMU\Pytheas`, fusion du 22/11/2026 ; consoles posées au dossier d'essai par la construction, Pytheas `chantier/consoles` 5ce68c6, fusion du 22/11/2026) ; »
- (2) « **corrigé** sur Phileas `chantier/chalutier` (9c08955 : …), non fusionné ; » devient « **corrigé et dans `main`** (Phileas 9c08955 : …, fusion du 22/11/2026) ; »
- (3) « Pytheas `chantier/chalutier` (4010416), non fusionné : » devient « Pytheas `chantier/chalutier` (4010416 ; 5 commits au 28/11/2026, tête b882c87), **non fusionné dans `main`** : » ; le reste (à la fusion : régénérer `tests\banc\empreintes_reference.json`, ré-importer les deux modèles) reste vrai.
- `chantier/plages` (Pytheas 3083055, 1 commit : points de vue au bordé, 16 fiches) n'est pas cité l. 199 ; non fusionné, hors chalutier : à noter ailleurs si ETDEL le veut.

### C5. `CLAUDE.md`, `--navire eflexer` : constat
- **Sur `main` actuel, `propre` est le seul nom qui marche avec les scénarios livrés** : les 11 `.toml` de `pytheas\banc_essais\scenarios\` nomment le navire joué `nom = "propre"` ; `eflexer` n'est que le début du nom du modèle `ferry_eflexer`.
- Mécanisme (`Phileas\poste\poste.gd` l. 1686-1691, `navire_automatique`) : `--navire X` n'est demandé au serveur que si X est le nom d'un navire **attribué à une cabine** de la salle ; sinon la fonction rend « » et la fenêtre attend, sans message (confirmé par `essai_exe_manche.md` : « navire joué » vide, radar muet). `arguments.gd` ne refuse que le nom vide.
- Autres noms possibles : celui que donne l'instructeur ou un scénario enregistré (ex. « Blandine Delmas »). Sans `--navire`, la fenêtre prend le premier navire attribué.
- La commande de `CLAUDE.md` (`… --role conning --navire eflexer`) est donc fausse pour les scénarios livrés. Correction possible : `--navire propre`, ou retirer l'option. Le silence sur un nom inconnu est déjà noté comme défaut non corrigé (`docs\50_postes.md` l. 693-694).

## D. Ménage des chantiers
64 dossiers dans `chantiers\` : 42 de Pytheas ou Phileas (26 Pytheas, 16 Phileas), 22 de Monde. Branches `chantier/*` de Monde : 26, dont 4 sans dossier (`derives_anneau`, `fonds_chenaux`, `maree_plans_eau`, `seuil_maille`).

### Ce que ferait `chantier.py retirer` (lu dans le code)
- Refuse si `git status --short` n'est pas vide (modifiés **ou** non suivis), puis refuse s'il reste des fichiers ignorés qui ne sont ni lien (jonction, lien physique) ni cache (`__pycache__`, `.pytest_cache`, `build`, `dist`, `.godot`) : **il s'arrête et ne détruit rien en silence**. Ensuite : retire les jonctions, puis `git worktree remove --force`. La branche reste.
- Dans Pytheas, `tests\` est ignoré par `.gitignore` (l. 16), 0 fichier suivi : le `tests\` d'un chantier n'existe que dans ce dossier. Même cas pour les copies `monde\<zone>\` (301 à 898 Mo, anciennes copies), `essais_*\` et `*.log`. Ce sont eux que `retirer` signale : à déplacer ou supprimer à la main avant.
- **Monde** : `chantier.py` appelle git depuis `Pytheas` (`DEPOT`) ; `git worktree remove` y échouerait pour un chantier du dépôt Monde, après avoir retiré le lien `.claude` (déduit du code, non essayé).

### Tableau par chantier (Pytheas et Phileas)
« Ignorés » = ce qui fait refuser `retirer`. « d. main » = fichiers de `tests\` d'un contenu différent de `Pytheas\tests` (à la version des copies plus anciennes, sauf mention), « abs. » = absents de `main`.

| Chantier | Dépôt | Branche | Fusionnée dans main | M / ? | Ignorés |
|---|---|---|---|---|---|
| abri_mer | Pytheas | abri_mer | oui | 0/0 | `monde\manche\`, `tests\` (95 f, 4 d. main) |
| bateau_feu | Pytheas | bateau_feu | oui | 0/0 | `monde\manche\`, `monde\manche_avant\`, `tests\` (1 f : `test_bateau_feu.py`, abs.) |
| bateau_feu_phileas | Phileas | bateau_feu | oui | 0/0 | aucun |
| chalutier | Pytheas | chalutier | **non (+5)** | 0/0 | 2 fichiers d'import du modèle |
| chalutier_phileas | Phileas | chalutier | **non (+1)** | 0/0 | `tests\` (5 f abs. : `essai_gabarit_peche`, `essai_modele_tiers`, `essai_pas_regime`) |
| configurateur_phileas | Phileas | configurateur | oui | 0/0 | aucun |
| conning | Pytheas | conning | oui | 0/0 | `tests\` (1 f, identique) |
| conning_phileas | Phileas | conning | oui | 0/0 | `tests\` (2 f : `essai_fleche.gd` abs.) |
| consoles | Pytheas | consoles | oui | 0/0 | aucun |
| consoles_faces | Pytheas | consoles_faces | oui | 0/0 | aucun |
| defauts_instructeur | Pytheas | defauts_instructeur | oui | 0/0 | `monde\{le_havre,manche,port_2000}\`, `tests\` (176 f, 3 d. main) |
| defauts_instructeur_phileas | Phileas | defauts_instructeur | oui | 0/0 | aucun |
| defauts_phileas | Phileas | defauts_phileas | oui | 0/0 | aucun |
| deux_temps | Pytheas | deux_temps | oui | 0/0 | `tests\` (4 f : `releve_deux_temps.py` abs.) |
| docs_fusion | Pytheas | docs_fusion | oui | 0/0 | aucun |
| feux_jour | Pytheas | feux_jour | oui | 0/0 | `tests\` (164 f, 8 d. main) |
| feux_jour_phileas | Phileas | feux_jour | oui | 0/0 | aucun |
| geo_monde | Pytheas | geo_monde | oui | **3 / 1** | `monde\{antifer,essai_monde,le_havre,port_2000}\`, `pytheas.egg-info\` |
| instructeur | Pytheas | instructeur | oui | 0/0 | `tests\` (164 f, 9 d. main) |
| instructeur_phileas | Phileas | instructeur | oui | 0/0 | aucun |
| maree_j12 | Pytheas | maree_j12 | oui | 0 / **1** | `essais_j12\` (28 f), `monde\manche\`, `tests\` (168 f, 6 d. main) |
| maree_monde | Pytheas | maree_monde | oui | 0/0 | `essais_maree\` (130 f), `monde\{le_havre,manche,port_2000}\` |
| maree_reglage | Pytheas | maree_reglage | oui | 0/0 | `essais_maree\` (115 f), `monde\manche\` |
| maree_reglage_phileas | Phileas | maree_reglage | oui | 0/0 | aucun |
| monde_phileas | Phileas | monde | oui | **6 / 0** | aucun |
| palier | Pytheas | palier | oui | 0/0 | `tests\` (101 f, 2 d. main) |
| penche_phileas | Phileas | penche | oui | 0/0 | `tests\` (2 f : `essai_penche.gd` abs.) |
| plages | Pytheas | plages | **non (+1)** | 0/0 | aucun |
| portes | Pytheas | portes | oui | 0/0 | `tests\` (178 f, 3 d. main) |
| portes_banc | Pytheas | portes_banc | oui | 0/0 | aucun |
| portes_phileas | Phileas | portes | oui | 0/0 | aucun |
| pyramide | Pytheas | pyramide | oui | 0 / **1** | `banc_pyr.log`, `pytest_pyr.log`, `monde\manche\`, `tests\` (96 f, 4 d. main), 1 fichier d'import |
| pyramide_phileas | Phileas | pyramide | oui | 0/0 | aucun |
| quai_fond | Pytheas | quai_fond | oui | 0/0 | `monde\{le_havre,manche,port_2000}\`, `tests\` (183 f, 1 d. main : `hydro\conftest.py`) |
| quai_manche | Pytheas | quai_manche | oui | 0/0 | `tests\` (3 f, 1 d. main) |
| quatre_temps | Pytheas | quatre_temps | oui | 0/0 | `tests\` (3 f abs. : `releve_quatre_temps.py`, `sortie_p1.md`, `sortie_p2.md`) |
| quatre_temps_mak | Pytheas | quatre_temps_mak | oui | 0/0 | `tests\` (168 f, 7 d. main) |
| recette | Pytheas | recette | oui | 0/0 | `monde\…`, `navires\…` (en service) |
| recette_phileas | Phileas | recette | oui | 0/0 | aucun (en service) |
| reprise_arret | Pytheas | reprise_arret | oui | 0/0 | `tests\` (176 f, 5 d. main ; `test_reprise_ecran.py` et `test_route_arret.py` sont ici à la version de la tâche : à comparer à `main` avant) |
| reprise_arret_phileas | Phileas | reprise_arret | oui | 0/0 | aucun |
| trafic_fluide_phileas | Phileas | trafic_fluide | oui | 0/0 | aucun |

### Chantiers Monde (22 dossiers ; dépôt `Monde`, `main` = b19908a)
**Aucune des branches n'est dans `main` de Monde** (avances de 40 à 246 commits ; les branches forment des chaînes). Ignorés : `maitres\*\mnt_maitre.tif` (17 à 32 rasters de ~21 Mo par chantier ; `amers_3d` et `maree_angleterre` : aucun), `build\`, `maitres\essai\`.

| Chantier | Avance | Branche contenue dans | M / ? |
|---|---|---|---|
| amers_3d, base, seine, maree_seine | +40, +43, +48, +95 | `3D` et presque toutes les autres | 0/0 |
| manche_large, manche_sud, manche_nord, manche_ext_nord, manche_ext_sud, maree_angleterre, havre_bassins, antifer | +121 à +153 | `3D` et ses descendants (`antifer` aussi dans `3D`) | 0/0 |
| 3D | +223 | balisage_base, fusion_seine, manche_angl_*, reservoirs, seine_aval | 0/0 |
| fusion_seine | +237 | reservoirs | 0/0 |
| reservoirs | +237 | fusion_seine | **3 / 0** (`maitres\le_havre\maitre.gpkg`, `bati.py`) |
| manche_angl_est | +241 | manche_angl_est_255 | 0/0 |
| manche_angl_est_255, manche_angl_ouest_253, balisage_base | +246, +231, +244 | aucune (têtes) | 0/0 |
| manche_angl_ouest | +233 | fusion_seine, _171, reservoirs | 0/0 |
| manche_angl_ouest_171 | +234 | aucune (tête) | **3 / 0** (`base_solent.toml`, `telecharger.py`, `registre.csv`) |
| seine_aval | +242 | aucune (tête) | **4 / 0** (`seine_aval.toml`, `maitre.gpkg`, `terre.py`, `registre.csv`) |

### Détail des fichiers non commités demandés
- **geo_monde (Pytheas, 3 M + 1 ?)** :
  - M ×3 : `le_havre_eflexer_maquette.toml`, `port_2000_eflexer_eure.toml`, `port_2000_eflexer_maquette.toml`, chacun +4 lignes (« demande d'ETDEL du 15/11/2026 : ciel dégagé et visibilité maximale » : `visibilite_milles = 50.0`, `nuages = 0.0`, `pluie = 0.0`). **Déjà dans `main`** : les trois scénarios y portent ces trois clés. Perte : aucune.
  - ? ×1 : `pytheas\banc_essais\scenarios\antifer_eflexer_maquette.toml` (zone `antifer`, E-Flexer à 8 nd sur le chenal d'Antifer, maquette grise). **Absent de `main` et des 35 branches `chantier/*` de Pytheas** : seule copie dans ce dossier. **Risque réel de perte.**
  - Ignorés : anciennes copies de zones (10 au 15/11) et `pytheas.egg-info` : sans valeur.
- **maree_j12 (Pytheas, 1 ?)** : `essais_j12\` (28 f, 128 Ko) : rapports du banc avant/après (`banc_avant`, `banc_apres`, `rapport_j1_kvlcc2.md`…) et six `serveur.log` du 23/11. Sorties d'essai, absentes de `main`. Risque : perdre la comparaison avant/après du retrait du code J12 ; je n'ai pas cherché si un journal la reprend. Branche fusionnée.
- **pyramide (Pytheas, 1 ?)** : `pytheas\banc_essais\scenarios\manche_chalutier_maquette.toml` (chalutier de 20 m à 7 nd dans le chenal du Havre, zone `manche`). **Absent de `main` et de toute branche Pytheas** ; cité comme existant par `chalutier_fiche.md` et `pytheas_scenarios_manche.md`. **Risque réel de perte.** Aussi `banc_pyr.log`, `pytest_pyr.log` (sorties) et `monde\manche\` (511 Mo, copie).
- **monde_phileas (Phileas, 6 M)** : six `addons\godot_ocean_waves\shaders\*.glsl.import` modifiés ; différence = fins de ligne seulement (LF/CRLF ; `git diff -w` vide, contenu égal à `main` sans les CR), réécriture par Godot. **Perte : aucune.**

## Résultat : à retirer sur l'ordre d'ETDEL / à garder

**À retirer sur l'ordre d'ETDEL**
- **Immédiatement retirables** (fusionnés, rien de non commité, aucun ignoré réel ; 15) : `bateau_feu_phileas`, `configurateur_phileas`, `consoles`, `consoles_faces`, `defauts_instructeur_phileas`, `defauts_phileas`, `docs_fusion`, `feux_jour_phileas`, `instructeur_phileas`, `maree_reglage_phileas`, `portes_banc`, `portes_phileas`, `pyramide_phileas`, `reprise_arret_phileas`, `trafic_fluide_phileas`.
- **Retirables après avoir vidé des ignorés sans valeur** (copies de zones ou sorties) : `maree_monde`, `maree_reglage`, `abri_mer` (hors `tests\`, voir ci-dessous), `defauts_instructeur`, `quai_fond` (copies `monde\` ; leurs `tests\` sont plus anciens que `main`).
- **Retirables après avoir sauvé un fichier unique** (copier avant, dans `main` ou `_SIMU\captures`/un dossier à lui) : `geo_monde` (`antifer_eflexer_maquette.toml`) ; `pyramide` (`manche_chalutier_maquette.toml`) ; `maree_j12` (`essais_j12\`) ; `quatre_temps` (`releve_quatre_temps.py`, sorties) ; `deux_temps` (`releve_deux_temps.py`) ; `bateau_feu` (`test_bateau_feu.py`) ; `conning_phileas` (`essai_fleche.gd`) ; `penche_phileas` (`essai_penche.gd`) ; `reprise_arret` (comparer deux tests à `main`).
- **Retirables, `tests\` seul, sans fichier absent de `main`** : `conning`, `feux_jour`, `instructeur`, `palier`, `portes`, `quai_manche`, `quatre_temps_mak` (les « différents » sont des versions plus anciennes que `main`, à vérifier d'un coup d'œil si on veut).
- `monde_phileas` : retirable après `git checkout` des six `.import` (bruit de fins de ligne) à l'ordre d'ETDEL.

**À garder (pourquoi)**
- `recette`, `recette_phileas` : en service.
- `chalutier`, `chalutier_phileas` : branches **non fusionnées** (Pytheas +5, Phileas +1 ; `tests\` du second : 3 scripts d'essai uniques). `plages` : +1 non fusionné.
- Les 22 chantiers **Monde** : aucune branche dans `main` de Monde (travail du monde en pyramide), des têtes uniques (`balisage_base`, `manche_angl_est_255`, `_171`, `_253`, `seine_aval`), des fichiers modifiés (`reservoirs`, `manche_angl_ouest_171`, `seine_aval`), et `chantier.py retirer` ne sait pas les retirer (git appelé depuis Pytheas). `geo_monde` (Pytheas) : en plus, lu par les outils de Monde (consigne de `CLAUDE.md` : ne pas déplacer avant de repointer leur Python).

## Non vérifié
- `chantier.py liste` et `retirer` non lancés (lecture seule) ; le comportement sur Monde est déduit du code.
- « Différents de main » : comparaison d'octets avec `Pytheas\tests`, sans dire lequel est le plus récent (les copies semblent plus anciennes, sauf `reprise_arret`).
- Tailles de `monde\<zone>\` par `du`, sans savoir si des liens physiques en réduisent le coût réel.
- Aucun test, banc ni lancement de Phileas.

## Références
**Documents utilisés** : `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` ; `.claude\taches\recette_cd.md` ; `docs\10_physique.md` (§ 5.8, § 5.13, Questions ouvertes) ; `docs\40_navires.md` (l. 199) ; `docs\50_postes.md` (§ 10.2, § 11.11, À faire) ; `journal\quai_fond_face.md`, `banc_complet_main.md`, `quatre_temps_palier_c.md` et `_d.md`, `clic_glisse_navires.md`, `reprise_arret.md`, `reprise_arret_essai.md`, `essai_exe_manche.md` ; `chantier.py` ; `Phileas\poste\arguments.gd` et `poste.gd` ; `Pytheas\pytheas\serveur\reseau.py`, `commun\protocole.py` ; scénarios de `pytheas\banc_essais\scenarios\` ; historique git de Pytheas, Phileas et Monde.
**Documents utiles** : `docs\00_cadre.md` ; `docs\90_organisation.md` ; `docs\30_monde.md` (§ 7.12.1) ; `LISEZMOI.md`.

## Correction de l'orchestrateur recette (28/11/2026)
`chantier/chalutier` (Pytheas, Phileas) et `chantier/plages` ne sont pas ancêtres de `main`, mais leur contenu y est par report : `git cherry main chantier/chalutier` donne « - » pour les 5 commits Pytheas (reportés en c134771, d54144b, 2f65dc5, 45a7d8f, 7408301 par `pyramide`, d2c64b6 ; `main` est même plus loin, e4c3dfd, 4ba6f6a) ; Phileas 5f06303 = 04b9e0e de `main` ; plages 3083055 reporté en a3ec2a5 (adapté au conflit `peche_chalutier_use`). Les trois sont donc à retirer sur l'ordre d'ETDEL, rien à reporter, et le texte de `docs\40_navires.md` l. 199 doit dire « reporté dans `main` par `pyramide` (22/11/2026) ».

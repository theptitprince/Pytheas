<!-- ETDEL © 2026 — journal : portes d'écluse en maquette grise dans la vue 3D de Phileas (28/11/2026) -->
# Portes d'écluse en maquette grise (Phileas, `chantier/portes_pave`, 41cd33b)

## Deux points de la tâche faux, à trancher par l'agent principal
**Les deux points sont réglés depuis : voir la section « Raccord » plus bas.**

1. **`plans_eau.json` n'arrive jamais à un poste.** La vue 3D ne le lisait nulle part, et le serveur ne le publie pas : `pytheas/commun/zone.py` l. 806-807 le range dans `employes` (fichiers du serveur, dans l'empreinte), pas dans `publies` ni dans `secondaires` (`PREFIXES_SECONDAIRES`, l. 112). Aucun rôle de fichier ne le porte (`reseau/protocole.gd` l. 286-303). Une cabine réseau ne peut donc pas connaître la géométrie des portes sans changement de protocole ou de contrat. **Question :** comment le poste reçoit-il les portes ? Défaut proposé : `plans_eau.json` publié avec un rôle « plans_eau » (comme `balisage.json`), lu par `recevoir_index_paquet` de la passerelle en une ligne.
2. **`portes_fermees` n'atteint pas la vue.** `reseau/protocole.gd` l. 3768 le lit dans le dictionnaire canonique, mais `lire_monde` (l. 4189-4217) ne le copie pas dans `Protocole.Etat`, seul objet que reçoit la passerelle (`recevoir_etat`). Il faut un champ `Etat.portes_fermees` et un appel à `regler_portes_fermees` (périmètre `reseau/` et `poste.gd`, hors du mien).

**Mon choix :** je n'ai codé que ce qui est dans mon périmètre et sans protocole. Le dessin et l'API de la vue sont faits. Aujourd'hui les portes ne se chargent que quand le monde est lu sur ce PC (`--monde=DOSSIER`, option d'essai qui existait déjà). La vue a une entrée publique `regler_portes_fermees(ids)` qu'il reste à brancher. Je n'ai inventé aucun rôle et je n'ai pas touché `reseau/`.

## Ce qui est fait
- `poste/vue3d/decor_portes.gd` (nouveau, 85 lignes) : il lit la clé `portes` de `plans_eau.json` et ne dessine que les portes à `cabine = true`. Sans `epaisseur` ou `dessus`, la porte n'est pas dessinée et le chargement l'écrit une fois au journal (« PHILEAS vue 3D : porte … non dessinée »). Le pavé est un `BoxMesh` : longueur du segment × `PIED_SOUS_DESSUS` (15 m, `# ESTIME` d'après la tâche, car la vue n'a aucune cote du fond en un point) × `epaisseur`. Il est posé au milieu du segment (segment lu [x = e, y = n], comme `maree_monde.py` l. 285-287), à la cote `dessus − 7,5 − (marée + zh)`, comme le balisage. Matériau : `decor.gdshader`, avec son gris par défaut. Positions et axes passent par `Repere.position_godot` et `Repere.vecteur_godot`. Visible seulement si son id est dans la liste reçue.
- `poste/passerelle_3d.gd` : préchargement l. 96, variable l. 192, vidage au changement de zone l. 438-439, chargement dans `charger_monde_local` l. 714-717, `charger_portes` l. 733-740, `regler_portes_fermees` l. 743-746, pose à chaque image l. 1451-1452, marée l. 1868-1869.

## Preuve
- `godot --headless --quit` : sortie 0, sans erreur de script. `--check-only` passe sur les deux scripts.
- Serveur réel : `pytheas.serveur` de Pytheas `main` 902e31c sur `manche`, ports 48370/48371. Scénario d'essai hors dépôt : E-Flexer arrêté à 450 m de HBF-PORTE-0001, cap sur elle. Poste réel `--role vue3d`, fenêtre hors écran, monde d'essai lu par `--monde=` : jonctions vers `tuiles`, `banque` et `remarquables` de `manche`, `monde.json` et `balisage.json` copiés, et le `plans_eau.json` de « monde » tel quel (`chantiers\portes_cles\maree\plans_eau.json`, 8916513). Journal du poste : « 10 porte(s) d'écluse visible(s) en cabine ». Pavé de HBF-PORTE-0001 : 67,05 × 15 × 5 m, Y = −6,11 m (marée 7,95 m au-dessus du ZH).
- **L'état fermé ou ouvert a été donné à la vue par un pilote `--script` hors dépôt** (`regler_portes_fermees(["HBF-PORTE-0001"])` puis `[]`), pas par le serveur, pour la raison 2 ci-dessus. Aucun forçage au poste instructeur : il n'aurait pas atteint la vue.
- Captures dans `D:\CLAUDE_CODE\_SIMU\captures\portes_pave\` : `porte_fermee_champ_10.png` (pavé gris d'un bajoyer à l'autre), `porte_ouverte_champ_10.png` (eau libre), `porte_fermee_champ_normal.png` et `porte_ouverte_champ_normal.png` (champ normal de la timonerie).

## Non vérifié
- Chaîne complète serveur → `monde.portes_fermees` → vue : impossible sans les deux changements ci-dessus.
- Basse mer : le pied est à 15 m sous `dessus`. Je n'ai pas vérifié s'il laisse voir du jour sous la porte à la BM du coefficient 120, ni de nuit.
- Le pied n'a pas été comparé au fond du sas des tuiles.
- Les 9 autres portes ne sont pas regardées.
- `--import` de la copie de travail plante (code −1073741819) sur les shaders `.glsl` de `addons/godot_ocean_waves`. La copie neuve n'a donc pas l'océan FFT (« vagues de Gerstner »), ce qui n'est pas lié à cette tâche.
- Aucune mesure de fluidité (PC chargé).

Processus : serveurs 12256 (sorti seul, port pris), 2912 et 25572 arrêtés par `taskkill /T /F`, postes Godot sortis d'eux-mêmes, relance 26000 déjà sortie ; port 48370 libre. Aucune boîte du pare-feu. Rien poussé ni fusionné.

## Raccord (28/11/2026 après-midi) : Pytheas `chantier/portes_raccord` 66389f7, Phileas `chantier/portes_pave` 01bec37

### A. Enquête
1. **Le poste instructeur reçoit les portes par le message `champs`** (`PROTOCOLE_RESEAU.md`, ligne `portes` : `{id, nom, ouverte, forcee, segment}`). `serveur/reseau.py` l. 1182-1211 (`_envoyer_champs`) ne l'envoie qu'au poste instructeur, et aux cabines en mode labo seulement. C'est la vérité (`ouverte`, `forcee`), et `monde.portes_fermees` l'exclut de la cabine (l. 1734 du document). La voie « étendre ce message » est donc écartée.
2. **Voie retenue : `plans_eau.json` publié avec un rôle de fichier `plans_eau`.**
   - (a) Le rôle se décide dans `zone.py` seul. Le manifeste du monde ne donne que la taille et le SHA-256 (`_fichier_monde`, l. 664-678), et `plans_eau.json` y est déjà, comme fichier employé. **Rien n'est à demander à Monde.**
   - (b) Le rôle est une chaîne libre. `_FICHIER_PAQUET` (`protocole.py` l. 1228) la valide en `_chaine` sans liste fermée, donc aucun changement de version (0.29.0 a ajouté `banque` et `mer` de la même façon). Un poste qui ne connaît pas le rôle l'ignore sans erreur : `client_pytheas.gd` `_preparer_paquet` ne demande que les rôles qu'il veut. Le serveur sert tout chemin de `paquet.fichiers` (`reseau.py` l. 1698-1708).
   - (c) Listes de rôles : `PROTOCOLE_RESEAU.md` (ligne 0.29.0 et table des constantes), mis à jour. `zone.py` `ROLES_PUBLIES` ne sert qu'aux paquets de l'ancien format, il n'est pas touché. Aucun test ne liste les rôles. `docs/30_monde.md` l. 858 et l. 42-43 de `zone.py` énumèrent les fichiers publiés sans `plans_eau.json` : c'est à l'agent principal de compléter `docs/`.

### B. Changements
- **Pytheas, 66389f7** (copie `chantiers\portes_raccord`, partie de `main` 0472028) :
  - `pytheas/commun/protocole.py` l. 264-266 : `ROLE_FICHIER_PLANS_EAU = "plans_eau"`.
  - `pytheas/commun/zone.py` l. 80 (import) et l. 822-824 : l'entrée de `plans_eau.json` est ajoutée à `publies` avec le rôle, **après** le calcul de l'empreinte. Le fichier y est déjà compté parmi les employés, donc l'empreinte reste celle des sessions journalisées (pas d'avertissement au rejeu). Rien n'est publié quand le monde ne livre pas le fichier.
  - `pytheas/commun/PROTOCOLE_RESEAU.md` : ligne 0.29.0 complétée (ajout compatible, PROTOCOLE reste 1) et constante `ROLE_FICHIER_PLANS_EAU` ajoutée à la table.
- **Phileas, 01bec37** (sur 41cd33b) :
  - `reseau/protocole.gd` l. 304-305 (`ROLE_FICHIER_PLANS_EAU`), l. 1158-1159 (`Etat.portes_fermees: Array`), l. 4221 (`lire_monde` le copie).
  - `reseau/client_pytheas.gd` l. 1140 (rôle voulu avec le décor 3D) et l. 1265 (reçu comme index JSON, signal `index_paquet_recu`).
  - `poste/passerelle_3d.gd` l. 528 et l. 542-547 : quand `monde` et `plans_eau` sont tous deux reçus, `charger_portes` est appelé. Ce fichier est hors du périmètre de l'agent interface ; je l'ai touché parce que la tâche le demande, et seulement sur ces 5 lignes.
  - `poste/poste.gd` l. 1130-1131 : `regler_portes_fermees(etat.portes_fermees)`, pour le flux `monde` seulement. Un état `etat` (vérité) n'a pas ce champ et ne doit pas cacher les portes.
  - `--monde=DOSSIER` est gardé pour l'essai ; le réseau suffit sans lui.
- **Ce que reçoit la cabine.** La cabine reçoit `plans_eau.json` en entier : plans, régimes, masques, mâts et portes. La vue n'y lit que `portes`. Publier le fichier entier est un choix que l'agent principal tranche.
- **Marée** : le code était déjà juste, rien n'est corrigé. Le pavé est posé à `dessus − (marée + zh)`, le même décalage que la racine des tuiles (`decor_tuiles.gd` l. 306). Il est donc fixe par rapport au bajoyer et se déplace par rapport à l'eau, comme un ouvrage. Mesuré ci-dessous.

### Test à recopier dans `Pytheas\tests`
`tests
oyau\test_monde_pyramide.py` (import de `ROLE_FICHIER_PLANS_EAU` et `encoder_ligne`, nouvel essai `test_plans_eau_publie`) : sans `plans_eau.json`, aucune entrée ; avec lui, une seule entrée au rôle `plans_eau`, portée par le message « zone » qui s'encode. Suite `.venv\Scripts\python.exe -m pytest -m "not lent" -q` dans la copie : **2542 passés, 89 sautés, 3 xfail** (`pytheas.__file__` vérifié dans la copie). Les essais du monde réel avaient été sautés à ce premier passage. Ils ont été rejoués une fois la copie du monde en place (`test_monde_carte_radar.py`, `test_monde_pyramide.py`, `test_trafic_a_quai.py`, `test_boite_zone.py`) : 42 passés, 9 sautés pour des zones absentes (`essai_monde`, `le_havre`, `port_2000`). Suite complète rejouée avec le monde réel en place : **2554 passés, 77 sautés, 3 xfail**. **Empreinte vérifiée** sur le même monde d'essai : `main` 0472028 et la copie donnent toutes deux 5d2b4901…4d311ec7.

### C. Preuve de bout en bout
- **Montage.**
  - Serveur réel `-m pytheas.serveur` de la copie, ports 48370/48371, sur 127.0.0.1.
  - Monde d'essai : **copie complète** (sans jonction) de `Pytheas\monde\manche` dans `chantiers\portes_raccord\monde\manche` (ignorée par git, 877 Mo, à effacer avant le retrait du chantier). Son `plans_eau.json` est remplacé par celui de `chantiers\portes_cles\maree` (non modifié), et l'entrée correspondante du manifeste est recalculée dans la copie.
  - Cabine Godot réelle `--role vue3d`, fenêtre hors écran, APPDATA neuf dans le scratchpad : tout est reçu par le réseau, sans `--monde`.
  - Le pilote `--script` ne fait que lire l'état et capturer sur demande ; il n'appelle jamais la vue.
  - **Forçage par la commande du protocole** (`environnement.portes_forcees`), envoyée par un client instructeur Python. Le poste instructeur Godot n'était pas lancé : le serveur n'admet qu'un poste instructeur.
  - Journal du poste : « index plans_eau lu (plans_eau.json) », « 10 porte(s) d'écluse visible(s) en cabine ».
- **Scénarios hors dépôt.** E-Flexer arrêté à 450 m en aval de HBF-PORTE-0001 (François Ier) et à 400 m à l'Ouest de PDM-PORTE-0001 (Quinette, porte roulante). Coefficient 95. PM du Havre au début, ou BM : PM 5,16 h après le début, d'après les extrêmes du message `marees`.

| Essai | Marée (m/ZH) | `champs` libre → forcé → levé (ouverte) | Vue : pavés 0001/0002 | dessus − racine des tuiles |
|---|---|---|---|---|
| François Ier, PM | 7,95 | vrai → faux → vrai | caché → VISIBLE → caché | 4,550 (= `dessus` 4,55) |
| François Ier, BM | 0,91 | faux → faux → faux | VISIBLE aux trois | 4,550 |
| Quinette, PM | 7,94 | vrai → faux → vrai | caché → VISIBLE → caché | 4,450 (= `dessus` 4,45) |
| Quinette, BM | 0,96 | faux → faux → faux | VISIBLE aux trois | 4,450 |

- **Résultats.**
  - Le dessus du pavé reste au niveau du bajoyer aux deux marées : Y = 1,39 m à la PM et 8,43 m à la BM pour François Ier, soit 7,04 m d'écart pour 7,04 m de marée. Il ne suit pas l'eau.
  - À la BM, le serveur donne les portes fermées par la marée seule (`ouverte` faux sans forçage). « Ouverte, absente » ne se voit donc qu'à la PM, ce qui est conforme.
  - Aucun jour sous le pavé à la BM : son pied est à `dessus − 15 m`, 6,6 m sous l'eau, et le pavé va du plan d'eau au couronnement des bajoyers.
- **Captures** dans `D:\CLAUDE_CODE\_SIMU\captures\portes_pave\` :
  - `fr1_pm_{libre,forcee,levee}.png`, `fr1_bm_{libre,forcee,levee}.png`, `quin_pm_{libre,forcee,levee}.png`, `quin_bm_{libre,forcee,levee}.png` ;
  - agrandissements `fr1_pm_forcee_zoom.png`, `fr1_pm_levee_zoom.png`, `fr1_bm_forcee_zoom.png`, `quin_pm_forcee_zoom.png`, `quin_pm_levee_zoom.png`, `quin_bm_forcee_zoom.png`.
- **Godot** : `godot --headless --path chantiers\portes_pave_phileas --quit` sort à 0, et `--check-only` passe sur les 4 scripts touchés, sans erreur.

### Non vérifié (raccord)
- Le forçage n'a pas été fait au poste instructeur Godot (clic sur la case) : c'est la commande du protocole qui l'a fait. Le chemin poste instructeur → serveur a été vu à la recette A2.
- **Limite, levée depuis (voir « Raccord, suite ») : la fenêtre `tout_en_un` et le mode labo ne voyaient aucune porte.** `reseau.py` l. 2075-2084 (`flux_session`) ne leur envoie que le flux `etat` (`FENETRES_VERITE`), et `portes_fermees` n'est publié que dans `monde`. Seules `vue3d` et `vue_conning` affichent donc les portes. **Question à l'agent principal ; défaut proposé :** publier aussi `portes_fermees` dans l'état `etat`. C'est un ajout compatible, un champ absent valant `[]`. Côté Phileas, il suffit alors d'ôter la condition `flux == MONDE` dans `poste.gd`. Non codé : c'est un changement du protocole.
- La version du dossier d'essai (`construire`) n'a pas été essayée. Un poste ancien face à ce serveur n'a pas été essayé, mais il ignore le rôle par construction.
- Ni la nuit, ni HBF-PORTE-0003 à 0006 et PDM-PORTE-0003/0004 de près (leur cote est seulement lue au journal du pilote), ni le fond du sas sous le pied.
- Le monde livré (`Pytheas\monde\manche`, sans clé `cabine`) publie le fichier, mais aucune porte n'y est dessinée tant que Monde ne livre pas les trois clés.
- Aucune mesure de fluidité.

Processus : 4 serveurs et 4 postes, arrêtés par `taskkill /T /F` ou sortis d'eux-mêmes ; port 48370 libre ; aucune boîte du pare-feu. Rien n'est poussé ni fusionné.

## Raccord, suite : portes dans le flux `etat` (Pytheas c33405f, Phileas f464cb7)
La limite « `tout_en_un` et mode labo ne voient aucune porte », signalée plus haut, est levée par ces deux commits, sur l'ordre de l'agent principal.

**Pytheas, c33405f** (sur 66389f7) :
- `pytheas/serveur/publication.py`, fin de `message_etat` : `portes_fermees` est pris de `portes_fermees_cabine`, la même fonction que pour `monde`. Le champ est absent quand la liste est vide.
- `pytheas/commun/protocole.py`, schéma `ETAT` : `"portes_fermees": (_tableau(_chaine), [])`.
- `pytheas/commun/exemples_protocole/` :
  - les 27 trames `etat*` ont gagné le défaut `portes_fermees: []` dans leur forme lue ;
  - nouvelles trames `etat_portes_fermees.json` (valide) et `invalides/etat_portes_fermees_objet.json` (refusée).
- `PROTOCOLE_RESEAU.md` : ligne `portes_fermees` dans la table d'`etat`, ligne 0.29.0 et liste des trames d'exemple complétées. Ajout compatible : PROTOCOLE reste 1.
- `pytheas/commun/zone.py` l. 42-44 : `plans_eau.json` (rôle `plans_eau`) ajouté à la liste des fichiers publiés de l'en-tête.

**Phileas, f464cb7** (sur 01bec37) :
- `reseau/protocole.gd` : `_canonique_etat` lit `portes_fermees` (absent : `[]`), et `lire_etat` le copie dans `Etat`.
- `poste/poste.gd` l. 1130 : la condition `flux == MONDE` est retirée.
- `outils/verifier_protocole.gd` sur les trames de la copie Pytheas : 208 valides relues à l'identique, 247 invalides refusées, 0 faute. `godot --headless --quit` sort à 0.

**Tests à recopier dans `Pytheas\tests`** :
- `tests\serveur\test_portes_fermees_flux.py` (nouveau). Il vérifie que `etat` et `monde` portent la même liste, venue de la même fonction (remplacée par une liste fixe pour l'essai), et que la trame est relue ; et que le champ est absent des deux flux dans la zone `essai`, qui n'a aucune porte.
- `tests\noyau\test_monde_pyramide.py` (déjà signalé).

`pytest -m "not lent"` dans la copie, monde réel en place : **2558 passés, 77 sautés, 3 xfail**.

**Rejeu au bit près** de la session de l'essai ci-dessous, faite sur `manche` avec quatre réglages de forçage (pose et levée) : `IDENTIQUE au bit près : 317 ligne(s) de trace comparée(s), écart nul (empreintes des états comprises)`. Le champ n'entre ni dans l'état physique ni dans la trace.

**Mode labo** : il reçoit le flux `etat`, qui porte maintenant `portes_fermees`. La vue y montre donc la porte, par construction ; ce n'est pas lancé.

**Preuve.**
- Fenêtre `--role tout_en_un --passerelle` réelle, copie `portes_pave_phileas`, serveur de la copie, François Ier, PM de vive-eau.
- HBF-PORTE-0001 est forcée par la commande du protocole, puis levée : le journal du pilote donne « cachée », puis « VISIBLE », puis « cachée ».
- Captures `D:\CLAUDE_CODE\_SIMU\captures\portes_pave\te_pm_libre.png`, `te_pm_forcee.png` et `te_pm_levee.png`.

**Poste Phileas de `main`** (32153b2, `D:\CLAUDE_CODE\_SIMU\Phileas`, `tout_en_un --passerelle`) face à ce serveur, porte forcée puis levée pendant qu'il tourne :
- session établie et états publiés ;
- `plans_eau` ignoré ;
- aucune ligne d'erreur ni « illisible » au journal ;
- poste encore vivant au bout de 2 min, arrêté par moi.

**Défaut existant, hors de cette tâche : la marée n'atteint pas la vue 3D de la `tout_en_un`.**
- Journal du poste : « marée au navire 0.00 m au-dessus du ZH » à la PM (7,95 m).
- La vue ne prend la marée que de `monde.navires[].maree` (`passerelle_3d.gd` l. 69 et 922). Le flux `etat` ne la porte pas, donc la vue garde `zone.maree` (0).
- Toute la `tout_en_un` est ainsi dessinée à la cote du ZH, quelle que soit la marée : décor, quais et pavés compris, alors que la physique est à la PM.
- C'est la même cause que les portes. Défaut proposé : publier aussi `maree` dans `etat.navires[]`, ou la lire depuis un autre champ de `etat` s'il existe. À trancher par l'agent principal.

**Phrase pour `docs/30_monde.md` l. 859**, à mettre à la place de l'actuelle :
« Le serveur publie, comme aujourd'hui, `monde.json`, `balisage.json`, `tuiles/index.json` (placements compris), `banque/catalogue.json` et, quand le monde le livre, `plans_eau.json` (rôle `plans_eau` : géométrie des portes d'écluse pour la vue 3D, leur état venant de `portes_fermees` des flux `etat` et `monde`), en secondaires les fichiers sous `tuiles/`, `banque/` et `remarquables/` ; il rend les cellules de `ecdis/ENC_ROOT`. »

## Références
Documents utilisés : `CLAUDE.md` ; `.claude/taches/phileas_portes_pave.md` ; `journal/recette_a2.md` ; `journal/phileas_maree_portes_l5.md` ; `docs/10_physique.md` § 5.8 ; `docs/30_monde.md` § 7.12.1 ; `pytheas/commun/PROTOCOLE_RESEAU.md` (`monde.portes_fermees`, `champs.portes`) ; `pytheas/commun/zone.py` ; `pytheas/serveur/environnement/maree_monde.py` ; `pytheas/serveur/reseau.py` (`_envoyer_champs`, `_fichier`) ; `pytheas/serveur/publication.py` (`portes_fermees_cabine`) ; `pytheas/commun/protocole.py` ; `reseau/client_pytheas.gd` ; `poste/vue3d/decor_tuiles.gd` ; `journal/recette_a2.md`.
Documents utiles : `LISEZMOI.md` ; `docs/00_cadre.md` ; `docs/90_organisation.md`.

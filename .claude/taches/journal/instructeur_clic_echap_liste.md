<!-- ETDEL © 2026 — rapport : instructeur, clic en cours, Échap avec focus, liste du trafic -->
# Instructeur : clic en cours, Échap, liste du trafic

**Causes** (relevé trafic_controle.md, points 2, 4, 5)
1. `carte.clic_carte.connect(placer_navire)` : en exercice, tout clic carte appelait `deplacer_navire` avec cap/vitesse du panneau « Déplacer ».
2. `panneau_pnj.gd` traitait Échap en `_unhandled_key_input` : le LineEdit de la SpinBox au focus consomme la touche.
3. Liste du trafic reconstruite sans défilement vers la ligne choisie.

**Correctifs** (copie `chantiers\defauts_instructeur_phileas`, rien commité)
- `instructeur/instructeur.gd` : connexion `clic_carte` et `placer_navire` supprimées ; la prise sur la carte (PriseNavire, chemin de la préparation) sert aussi en exercice : `_prise_active` (préparation ou exercice, sans mode armé), `_navires_prenables` (dernier état publié en exercice), `_deposer_navire` (en exercice : choisit puis `deplacer_navire`, au glissé seulement). Un clic choisit, ne déplace jamais ; « Appliquer sur place » inchangé.
- `instructeur/pnj/panneau_pnj.gd` : Échap en `_input` (passe avant le focus) ; `_liste.ensure_current_is_visible()` après `select`.

**Preuve** : chargement headless de `instructeur.tscn` sans SCRIPT ERROR ni erreur de parse.

**Non vérifié** : pas de pilote avant/après (serveur + clics injectés) ; comportement du glissé en exercice, Échap sous focus et défilement à 13 navires à confirmer à l'essai. `docs/50_postes.md` § 10.2 (« un clic déplace le navire choisi ») est à corriger par l'agent principal.

## Références
Utilisés : CLAUDE.md, trafic_controle.md, docs/50_postes.md § 10.2. Utiles : `instructeur/prise_navire.gd`.

## Retouche et essai réel (27/11/2026)
**Retouche** : `_deposer_navire` (instructeur.gd), en exercice : le navire glissé est choisi puis envoyé par `client.deplacer(nom, n, e, etat.cap_vrai, etat.u)` (cap et vitesse du dernier état publié) ; le panneau « Déplacer » n'est pas lu ni modifié. `deplacer_navire` et « Appliquer sur place » inchangés.

**Essai réel** : pilote `--script` (méthode de `trafic_controle.md`), serveur de `chantiers\defauts_instructeur` (`.venv\Scripts\python.exe -m pytheas.serveur --preparation --zone essai`, ports 47972/47973), poste hors écran, 13 porte-conteneurs à 8 nd ajoutés en préparation (le 14e refusé : fond), exercice lancé et déclenché. Un seul Godot ; serveur et poste arrêtés par PID. Aucun SCRIPT ERROR ni erreur de parse dans les journaux du poste.
- (a) Clic simple, pages Trafic puis Général : `_4` puis `_9` deviennent le navire choisi, aucun message de déplacement, route et vitesse inchangées (cap 90,0°, 8,0 nd ; position qui avance de ≈ 4 m/s seulement). Captures `a_clic_trafic`, `a_clic_general`.
- (b) Glissé de `_7`, champ « vitesse de déplacement » du panneau mis à 0 : `INSTRUCTEUR … glissé en n=95273.8 e=146600.5 (cap et vitesse gardés)` ; serveur : « déplacé … cap 090.0°, 8.0 nœuds » ; ensuite il continue à 8,0 nd (u = 4,116 m/s) cap 90,0°. Panneau resté à 0. Capture `b_glisse`.
- (c) « 5 » tapé dans « Vitesse » (focus dans le champ), « Placer » armé, un seul Échap : `placement=false`, vitesse gardée à 5 ; clic carte ensuite : 13 navires avant et après. Capture `c_echap`.
- (d) 13 navires, `_13` choisi par un clic carte : sélection [12], défilement 16 = maximum (ligne visible). Capture `d_liste_13`.
Avant correction : non rejoué, les défauts sont ceux du relevé (`poste_a.log`, `journal\trafic_controle.md`).
Captures : `D:\CLAUDE_CODE\_SIMU\captures\trafic\correctifs_27_11\` (+ `k3_exercice`).
Non vérifié : glissé en préparation inchangé (non rejoué) ; page Général d'un navire de cabine.

## Essai en préparation (code ad99e9c)
Même méthode et ports, zone `essai`, avant Lancer : un porte-conteneurs à 8 nd cap 090 (n=93018,0 e=146413,0). (a) Clic simple : choisi, position serveur inchangée. (b) Glissé : préparation renvoyée par le serveur n=93785,2 e=146643,2, cap 90,0°, 8,00 nd, motif vide (position prise ; l'écart en e vient du point de dépôt, la carte s'étant recentrée au choix). Capture `captures\trafic\correctifs_27_11\e_glisse_preparation.png`. Serveur et poste arrêtés par PID (port 47972 libéré) ; code non modifié.

<!-- ETDEL © 2026 — journal de recette A2 : portes d'écluse et poste instructeur sur main (28/11/2026) -->
# Recette A2 : portes d'écluse et poste instructeur (copies figées de `main`, aucun fichier suivi modifié, rien commité)

Pytheas `chantiers\recette` (87cb12a), Phileas `chantiers\recette_phileas` (32153b2). Ports 47960/47961. Poste : Godot 4.7.2 console, fenêtre hors écran, pilote `--script` hors dépôt avec de vrais événements souris et clavier (`root.push_input`) ; ils atteignent bien l'interface (contrairement au constat de L6). Serveur : `-m pytheas.serveur` (`pytheas.__file__` vérifié dans la copie). Scratchpad : `...\scratchpad\a2` (scripts `cl.py`, `t*.py`, `pilote.gd`, `e_*.gd`, journaux `log\`). Captures : `captures\recette_main\a2_*.png`.

Montage particulier : `monde\manche` ne porte aucune clé `cabine` sur ses 10 portes. Pour essayer contact et feux, j'ai fabriqué `monde\manche_c` (jonctions et liens durs vers `manche`, `plans_eau.json` avec `"cabine": true` sur HBF-PORTE-0001 et 0002, manifeste recalculé), retiré ensuite ; `manche` intact (877 Mo, 36 rendus S-57). Effet de bord : le premier lancement sur `manche_c` a réécrit `monde\manche\carte\rendu_s57\*.json` (dossier dérivé, jonction `carte`).

## Tableau
| Point | Verdict |
|---|---|
| 2a. Forçage au poste (case, clic souris réel) | passé : `ouverte=false forcee=true`, accusé « Portes forcées réglées sur le serveur. », levée au second clic (`a2_01` à `a2_04`) |
| 2b. Tracé de la porte forcée | passé : trait rouge à âme blanche, nom « Écluse François Ier, porte aval (forcée) » au survol (`a2_03_porte_survol_zoom.png`) |
| 2c. Contact contre porte fermée, monde livré `manche` | **défaut** (voir 1) : forcée fermée au poste, mais aucun contact : navire à 0,5 m/s passe de d(O) = −113,8 à −96,5 m sans figeage |
| 2d. Contact, porte `cabine: true` | passé : 0,3 m/s : repoussé (u −0,116 m/s), pas de figeage ; 0,5 m/s : figé au pas 2416, `fige {cause: ouvrage, objet: porte aval}`, u = 0, vitesse normale 0,457 m/s ; événement dans `anomalies.jsonl` (`genre contact`, `figeage`) ; poste : coque rouge « FIGÉ : ouvrage », `navires_figes` renseigné, « Libérer » (clic réel) : serveur « libéré », liste vide (`a2_50` à `a2_52`) ; journal `portes` écrit (pas 1534 et 2530) |
| 2e. Feux de l'écluse | **défaut** (voir 1 et 2) : état publié seulement pour les portes `cabine` (`monde.portes_fermees = ["HBF-PORTE-0001"]` avec la variante, 0003 forcée non `cabine` absente) ; sur `manche` livré : jamais publié ; Phileas ne l'affiche nulle part |
| 3a. Clic choisit | passé : propre → page Général ; trafic → page Trafic et routes ; en exercice aucun déplacement (chalutier avance de 5,7 m en 2,2 s = 2,57 m/s) |
| 3b. Glissé déplace, cap et vitesse gardés | passé : préparation +500,0 m E, cap et vitesse inchangés, un message ; exercice : chalutier 131660 → 131960 m E, cap 0°, 2,57 m/s ; propre +250 m N, cap 0°, 6,17 m/s ; panneau « Déplacer » (0 nd, 123°) ignoré |
| 3c. Trafic : route | passé : route tracée à la souris (Tracer, 3 clics, Fin « Stopper », Appliquer réel) : serveur phase `route`, 10 nd ; « Sans route » la retire |
| 3d. Trafic : vitesse | passé : `deplacer` sur place à 2 m/s : u 2,57 → 2,00, cap gardé |
| 3e. Trafic : arrêt | passé : fin « stopper », 350 m, décélération linéaire, u = 0 au point (154 s), phase `fin` ; dernier point à 0 nd : phase `arret`, u = 0,000 |
| 3f. Trafic : état « à quai » | passé : Quai Joannes Couvert (manche), `a_quai` collé à la face (470697,8 / 606047,2, cap 280,8°) ; appareillage par route : statut `route`, u 0,21 → 1,70 m/s en 82 s, aucun échouage (le défaut du 17/11 n'y est plus). Hors quai : refus avec motif « aucune face de quai à moins d'une largeur (18 m) » |
| 3g. Navire joué en attente de cabine | passé : « Cabine 1 : aucun écran de conduite présent » (rouge), Lancer puis Déclencher sans blocage, propre navigue à 6,17 m/s |
| 3h. Poste sans clé | passé : bonjour sans clé accepté, aucune option de clé |
| 3i. Reprise, poste instructeur | passé : arrêt brutal puis relance : admis 1,6 s après lancement (le démarrage de Godot) ; poste gelé : à gel + 2 s refusé (« un poste instructeur est déjà connecté… ») puis admis à lancement + 3,7 s (abonnement expiré à 5 s, essai toutes les 2 s) ; à gel + 8 s admis aussitôt ; poste relancé sur exercice en cours : état, heure, navires, cabines repris (`a2_30`) |
| 3j. Reprise, écran de cabine (émulation protocole, fenêtre gelée) | passé selon la limite documentée : relance à gel + 2 s : « PC-A2#1@1920x1080/2 » ; à gel + 8 s : écran de base (sans « /2 ») |
| 3k. Échap | passé : un Échap, champ numérique au focus, placement désarmé |
| 3l. Liste du trafic | passé : 13 navires, `_11` choisi par clic carte : ligne sélectionnée visible (`a2_14`) |

## Défauts avec cause
1. **Aucune porte de `manche` n'est « visible en cabine »** : `plans_eau.json` n'a aucune clé `cabine` (0 sur 10). Cause : `maree_monde.py` l. 288 (`bool(q.get("cabine", False))`) ; `publication.py` l. 815-826 (`visibles = [... if q.cabine]`) ; la règle écrite est dans `docs/10_physique.md` § 5.8 (« une porte non visible n'a ni contact ni place dans `monde.portes_fermees` »). Chiffre : forçage de HBF-PORTE-0001, navire à 0,5 m/s depuis d(O) = −115 m : 40 s plus tard d(O) = −96,5 m, u = 0,395 m/s, `fige` nul, alors que la décision d'ETDEL du 14/11 dit « fermée, c'est un contact qui arrête le navire ». Conforme au texte (modèles 3D à livrer par Monde), mais l'instructeur peut aujourd'hui fermer une porte qui ne s'oppose à rien.
2. **Phileas ne montre aucun feu de mât** : `portes_fermees` est lu à `reseau/protocole.gd` l. 3768 et plus utilisé nulle part (aucun autre `.gd` ne le cite) ; « le rendu vient avec les modèles » (`docs/10_physique.md`). À voir par ETDEL : rien à regarder tant que ce rendu n'existe pas.
3. (annexe) **`essai_radar_trafic.toml` : les routes sortent de l'emprise de la zone `essai`** : ferry point n° 1 lat 45,9719738 / lon −6,8030204 (n = 95153, e = 75617 m), chalutier lat 46,5002761 / lon −6,0859338 (n = 150071, e = 134896 m) ; en préparation les deux navires portent le motif « point tournant n° 1 hors de l'emprise de la zone » et tout glissé est annulé (« Déplacement annulé : … », retour à la position d'avant, comportement attendu). Je n'ai pas lancé l'exercice avec ce scénario. Pour mes essais : copie sans routes dans le scratchpad.
4. (constat, pas défaut) La levée du forçage ne libère pas un navire figé (règle du quai : libération par l'instructeur, bouton « Libérer » ou `deplacer`) ; `deplacer` d'un navire figé le libère.

## Non vérifié
- Rendu 3D de la porte ouverte/fermée et des feux des mâts (inexistants) ; nuit, scintillement.
- Reprise d'une vraie fenêtre de cabine Godot (même processus ou processus relancé) : émulée en Python (même poste, même appareil, `ecran` sans `reprise`) ; la reconnexion du même processus n'est pas rejouée.
- Glissé en préparation jusqu'à un contact (recouvrement) : non rejoué ici (cas couvert par `clic_glisse_navires.md`) ; terre non atteinte.
- Éditeur de route : fin « Garder cap et vitesse », vitesse au dernier point, attente, statut au passage : non essayés au poste (seuls Tracer, Stopper, Appliquer, Sans route).
- Statut « À quai » choisi dans le menu du poste (ajout depuis la page Trafic) : fait au protocole, pas par le menu.
- Version affichée : le poste imprime « 0.27.0 » (bandeau serveur « Pytheas 0.27.0 »), alors que `CLAUDE.md` parle du jalon 0.28.0 : non investigué.

## Processus lancés et arrêtés
Serveurs Python (tous arrêtés par `taskkill /PID <pid> /T /F`, ports 47960/47961 libres, aucun processus restant) : 23700, 25036, 8860 (avec lanceurs 25384, 18784, 25068), 24136/24148, 14508, 10932, 20004 ; postes Godot de `t9.py` (admission et gel) et des pilotes : sortis d'eux-mêmes (`quit()`) ou arrêtés par PID (26320 et ses enfants, p1 et p2 de `t9.py`). Aucune boîte du pare-feu acceptée, aucun autre programme fermé.

## Références
Documents utilisés : `recette_a2.md`, `recette_commun.md`, `docs/50_postes.md` § 9 et § 10.2, `docs/10_physique.md` § 5.8 (portes), `pytheas/commun/PROTOCOLE_RESEAU.md` (`environnement`, `champs`, `monde`, `deplacer`, `route`, `pnj`, `ecran`), journaux `portes_ecluse_forcage_l5.md`, `portes_ecluse_forcage_l6.md`, `essai_maree_portes.md`, `clic_glisse_navires.md`, `instructeur_clic_echap_liste.md`, `reprise_arret_essai.md`, `reprise_poste_fin_continuer.md`, `trafic_controle.md`, `exercice_sans_cabine_phileas.md`.
Documents utiles : `trafic_a_quai_3.md`, `instructeur_sans_cle_phileas.md`.

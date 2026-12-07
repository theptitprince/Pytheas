<!-- ETDEL © 2026 — tâche de recette : essai d'ensemble sur le monde final distribué, avant la reconstruction du dossier d'essai (29/11/2026) -->
Tu tournes sans personne pour te répondre. Lis d'abord `.claude\taches\recette_commun.md` (règles : écriture limitée au journal, aux captures `captures\recette_main\` et au scratchpad ; Python `-m` depuis la copie, `pytheas.__file__` vérifié ; vraies fenêtres hors écran `--position -6000,-6000`, pilote `--script` hors dépôt ; serveurs et Godot arrêtés par leur PID ; aucune boîte du pare-feu). **Rien n'est codé ni commité** ; tout défaut : cause (fichier:ligne) et chiffre.

Copies (préparées par l'orchestrateur au signal) : Pytheas `chantiers\recette` = `main` 38d4631 ; Phileas `chantiers\recette_phileas` = `main` 87a1b39 (feux sans portée, carte 2D), importée ; `chantiers\recette\monde\manche` = monde final de la chaîne D, copié par « monde » hors de son build dès sa recette CONFORME (chemin et version donnés par l'orchestrateur général ; l'ancien gardé en `monde\manche_ancien`, à ne pas charger). **G1 à G3 tournent pendant que le PC est chargé (preuve de « monde ») : aucune mesure de cadence ni de temps réel n'y vaut** ; G4 attend la fin de D, PC au repos. Note au journal la version du paquet (`monde\manche\paquet.json`).
## Reprise du 02/12/2026 (fait foi sur ce qui précède)

**Copies**
- Pytheas `chantiers\recette` = `main` 30db0fe.
- Phileas `chantiers\recette_phileas` = `main` ba394f4, importée.
- `chantiers\recette\monde\manche` = monde E, version **0fc43c5735c4** (recette du monde CONFORME 0/540). Le monde précédent est gardé en `manche_f31e`, à ne pas charger.
- Les modèles réimportés du 01/12 sont copiés.

**Interdits** : rien n'est écrit dans `D:\CLAUDE_CODE\_SIMU\Pytheas` ; la preuve de « monde » en importe le code jusque vers 21 h 20.

**Délais** : fin au plus tard à 21 h 15. Un défaut est rendu **tout de suite** à l'orchestrateur recette, sans attendre la fin.

**Charge du PC** : la preuve de « monde » tourne pendant toute la recette. En G4, les mesures de cadence et de temps réel sont donc notées « PC chargé, non valables ». Le rejeu au bit près et le point 9 restent valables.

**Points ajoutés** (orchestrateur général, 02/12)
- **G3 :**
  - le coffre de Port 2000 : il flotte (posé sur l'eau, monte et descend avec la marée) ;
  - le feu flottant de Calshot Spit : il est posé (sur l'eau, à sa position S-57) ;
  - captures en `vue3d` et sur la carte de l'instructeur.
- **G2 :**
  - une porte d'écluse à mâts cotés : les mâts sont à leur hauteur cotée, comparée à la cote du maître ou de la carte ;
  - le chenal de l'avant-port de Tancarville : en eau dans la vue 3D et sur la carte S-57, sonde du sondeur cohérente avec la carte ;
  - captures.

Méthodes et scripts réutilisables : `journal\recette_f1.md`, `recette_f2.md`, `recette_f3.md`, `recette_a2.md`, `recette_portes.md`, `maree_etat_preuve.md`, `recette_x1_quai41.md` (scripts au scratchpad de la session, dossiers `f1`, `f2`, `f3`, `a2`, `portes`, `maree_preuve`, `x1q41` : `C:\Users\Etienne\AppData\Local\Temp\claude\3ace44b05365e095\69f6e167-4ea8-4c8e-a90f-da233cf78496\scratchpad\` et `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\69f6e167-4ea8-4c8e-a90f-da233cf78496\scratchpad\`).

Trois parties en parallèle (G1, G2, G3 ; ports propres à chacune), puis G4 seule. Ta partie est dans ton ordre de mission. Journal `journal\recette_monde_final_<g1|g2|g3|g4>.md`, captures préfixe `mf_<g>_`.

## G1 — Monde, scénarios, quais (ports 47950/47951)
1. Le monde se charge : manifeste accepté, version annoncée par le serveur (journal) égale à `paquet.json` ; les 11 scénarios de `pytheas\banc_essais\scenarios\` en préparation sans cabine : tous navires valides (motif sinon).
2. Quais (le quai C de Monde a pu changer les fonds devant les faces) : appareillage du navire joué (E-Flexer, ordres de cabine : propulseur, machines, marche arrière 100 m puis en avant, vent nul) et d'un trafic « à quai » (message `route`), à Joannes Couvert et au quai 41 : aucun figeage le long de la face ; sondeur publié au repos contre la hauteur d'eau du serveur.

## G2 — Portes, marée et brume, carte de l'instructeur (ports 47960/47961)
3. Portes : François Ier et Quinette (ids dans `monde\manche\plans_eau.json`) forcées fermées au poste instructeur puis levées : contact (navire repoussé à 0,3 m/s, figé « ouvrage » à 0,5 m/s) et pavé gris visible, ensemble, en `tout_en_un` et en `vue3d` (captures) ; Tancarville Sud (HBF-PORTE-0006) : aucun contact (clé `cabine` retirée).
4. Marée et brume : `tout_en_un` (passerelle) égale à `vue3d`, à PM et à BM de vive-eau au Havre, valeur comparée au serveur ; une zone de brume de l'instructeur vue pareil dans les deux.
7. Carte de l'instructeur : aucun « triangulation failed » au journal Godot, navire joué hors champ de la carte (zoom et déplacement) ; capture où le vecteur vitesse et la coque du navire sont visibles.

## G3 — Balisage et tuiles neuves (ports 47970/47971)
5. Balisage : le bateau-feu Greenwich sur la carte de l'instructeur, l'ECDIS, le radar (écho) et la vue 3D de nuit ; AP3 de Dunkerque allumée de nuit (3D) ; tri (g) de Monde (orchestrateur général, 29/11/2026 ; rapport `captures\balisage_base\essai_reel\LISEZMOI.md`, planches `captures\balisage_base\planches\`) : **gardées** AP3 (avant-port Ouest de Dunkerque) et la bouée de Trouville ; **écartées** les bouées de Mardyck et la No3 du Grand Canal du Havre : vérifiées présentes / absentes sur la carte, l'ECDIS et la 3D.
6. Tuiles neuves : un navire posé devant Douvres, Brighton, Southampton et Cowes (positions en eau navigable, à choisir sur la carte S-57) : monde chargé en 3D (tuiles affichées), carte S-57 de l'instructeur et ECDIS, sondeur publié cohérent avec la sonde de la carte au même point, radar (côte visible).

## G4 — Temps réel et rejeu (ports 47980/47981), seule, après G1 à G3
Reporté au 30/11/2026, au signal de l'orchestrateur général, PC au repos : copies avancées sur `main` Pytheas 8dad577 et Phileas 2578e83 (version 0.29.0), monde distribué (`Pytheas\monde\manche`) recopié dans `chantiers\recette\monde\manche` (le monde D gardé à côté, renommé).
8. ×1 tenu 300 s au quai 41 avec `vue3d` ouverte, rien d'autre ne tournant (vérifie la charge : `Get-Process`) : temps simulé contre temps réel, durée du pas (moyenne, maximum), épisodes de retard d'`anomalies.jsonl`, chargement du décor ; serveur **sans `--enregistrements`**, puis `python -m pytheas.outils.rejouer derniere` : vérifie que c'est ta séance, empreintes au bit près. Rien supprimé dans `Pytheas\enregistrements`.
9. **Retard abandonné** (02/12/2026, décision « A » d'ETDEL, `main` Pytheas 30db0fe, Phileas ba394f4).
   - Serveur et poste instructeur réels, ports de G4.
   - Pour créer un retard, prends une pause alors que le serveur est en retard, par exemple sous une accélération que le PC ne tient pas (×20 ou plus). Note `retard` du flux `etat` juste avant la pause.
   - Reprends. Attendu : le retard retombe sous un pas. L'étiquette « retard abandonné X s » apparaît au poste instructeur, à côté de « tenue × », avec X proche du retard noté (capture). Rien de nouveau en cabine.
   - Change ensuite d'exercice : relance de scénario depuis l'instructeur, puis nouvelle préparation. Attendu : `etat.retard_abandonne` absent (cumul 0) et l'étiquette cachée.
   - Si le cumul survit au changement d'exercice, c'est un défaut : rends-le avec sa cause dans `boucle.py` et `salle.py`, sans corriger.

## Rendu
Table point × verdict (passé / défaut / à voir par ETDEL) × preuve ; défauts avec cause et chiffre ; non vérifié ; PID. Compte rendu court au retour.

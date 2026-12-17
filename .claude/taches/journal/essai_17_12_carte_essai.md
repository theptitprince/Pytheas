<!-- ETDEL © 2026 — rapport : carte de la zone d'essai au poste instructeur (essai du 17/12/2026) -->
# Carte de la zone d'essai au poste instructeur

Chantier `carte_essai`, branche `chantier/carte_essai`, depuis `main` 7c7582b. Tâche : `.claude/taches/essai_17_12_carte_essai.md`.

## État pour une reprise
Fini, tout est commité sur `chantier/carte_essai`, sans push ni fusion. Reste à l'orchestrateur : relire, fusionner dans `main`, jouer la suite complète. La suite y comptera un essai de plus : `tests/noyau/test_cartes_s57_livrees.py`, un cas par zone livrée (`essai`, `manche`). Après la fusion, le dossier d'essai reçoit le nouveau rendu à la prochaine reconstruction. Aucun processus laissé ouvert.

## Ce qui est fait
1. **Rendu refait par son outil**, sans retouche : `python -m pytheas.outils.rendu_s57 --zone essai` (« Rendu S-57 : carte/rendu_s57/XX5ESSAI.json (234 objets) »).
   - Avant : emprise autour de n −150 … −600, e 9 500 … 10 650 (ancien plan local du 11/11/2026).
   - Après : emprise du rendu n 81 314 à 106 809, e 125 280 à 150 775 (Lambert Manche) ; zone `essai` : n 82 062 à 106 062, e 126 029 à 150 029. Sondes comprises entre n 81 782 et 106 490, e 125 599 et 148 640.
   - `paquet/empreinte.toml` mis à jour par le même outil : taille et SHA-256 du rendu, empreinte globale (`f3a555cf…`, que le serveur annonce au chargement : « Monde « essai » : version f3a555cf… »), `version_pytheas` 0.25.0 → 0.29.0.
2. **Nouvel essai** `Pytheas/tests/noyau/test_cartes_s57_livrees.py` : pour chaque zone livrée sous `monde\` (`zone.toml` ou `monde.json`), chaque carte `carte_s57` publiée porte le SHA-256 de son fichier, et son emprise recoupe celle de la zone.
   - **Pourquoi aucun essai ne l'avait vu :** `test_monde_carte_radar.py` contrôle le rendu de la zone `manche` seulement, ou un rendu fait dans un dossier temporaire. Aucun essai ne lisait le rendu livré de la zone `essai`. Ce rendu ne se refait qu'à la main (`rendre_paquet`) : ni le chargement de la zone ni `construire.bat` ne le lancent. Le passage au Lambert Manche (15/11/2026) l'a donc laissé dans l'ancien plan.
3. **Autres lecteurs du fichier :**
   - **ECDIS de cabine (Phileas ECDIS) : touché.** Il reçoit le même fichier `carte_s57` par le paquet de la zone (`Phileas/reseau/client_pytheas.gd` l. 1173 et 1188, `Phileas/poste/poste.gd` l. 1988, `ajouter_rendu`). Le même rendu refait le corrige ; rien d'autre à changer. Le poste compare le SHA-256 avant de reprendre une copie locale, il redemande donc le nouveau fichier.
   - **Radar : pas touché.** `pytheas/serveur/capteurs/radar/grille.py` (`monde_radar`) lit les terres, ouvrages, bâtiments et balises de `zone.toml`, convertis en Lambert Manche au chargement, et jamais le rendu S-57.
   - **ECDIS OpenCPN (`ecdis/opencpn_cabine1.ini`) : pas touché.** Il lit la cellule `XX5ESSAI.000` en WGS84.

## Ce qui est prouvé (rejoué)
- **L'essai attrape le défaut :** il échoue sur l'ancien rendu (« carte/rendu_s57/XX5ESSAI.json : hors de l'emprise de la zone essai ») et passe sur le nouveau, pour `essai` comme pour `manche`.
- **Essais ciblés :** 29 passés, 1 sauté, sans ouvrir de port réseau.
  - Joués : `tests/noyau/test_cartes_s57_livrees.py`, `test_monde_carte_radar.py`, `test_monde_pyramide.py`, `test_depot.py` (en-têtes, mentions interdites), `tests/serveur/test_journaux_monde.py`.
  - Sauté : `test_monde_carte_radar.py:54` (« zone essai_monde absente »), le même saut que sur `main`.
- **Contrôle réel (17/12/2026, 20 h) :**
  - Serveur : `python -m pytheas serveur --scenario pytheas/banc_essais/scenarios/essai_ferry_215_petits_fonds.toml --port-tcp 47410 --port-udp 47411 --ecoute 127.0.0.1 --sans-journaux --duree 150`.
  - Poste instructeur Godot 4.7.2 depuis `Phileas` du chantier, avec `--capture … --capture-apres 25 --quitter-apres 35`.
  - Journal du poste : « PHILEAS carte S-57 carte/rendu_s57/XX5ESSAI.json lue », puis bilan `connecte=true etats=349 zone=true navires=true erreurs=0`.
  - Capture : `D:\CLAUDE_CODE\_SIMU\captures\essai_17_12\carte_essai_instructeur.png` (hors dépôt). On y voit la carte entière : sondes, isobathes, plateaux, balisage, feux, noms, côte Est, et le Ferry 215 m « propre » à son point de départ, cap 090°.

## Ce qui est rapporté sans être rejoué
- L'ECDIS de cabine sur la zone `essai` : déduit de la lecture du code (même fichier, même `carte_s57.gd`), pas lancé à l'écran.
- Les journaux de sessions sur `essai` portent l'empreinte du paquet (`pytheas/serveur/journaux.py` l. 246) ; elle change avec ce rendu. Les sessions sur `essai` enregistrées avant ne se rejouent déjà plus au bit près depuis le 16/12/2026 (consigne du jalon).

## Ce qui n'est pas vérifié
- La suite complète : elle reste à jouer sur `main` par l'orchestrateur.
- La version compilée (`_SIMU_ESSAI`), non touchée : elle aura le nouveau rendu à la prochaine reconstruction depuis `main`.

## Proposition (hors périmètre, non codée)
- **Garde côté Phileas :** `a_une_carte()` (`Phileas/socle/carte_s57/carte_s57.gd` l. 403) vraie seulement si une cellule recoupe l'emprise de la zone. Un rendu périmé laisserait alors le fond 2D au lieu d'un écran vide.
- **Contrôle plus strict, côté Pytheas :** un essai qui refait le rendu de la zone `essai` dans un dossier temporaire et le compare au rendu livré. Il attraperait aussi un rendu périmé par un changement du code de `rendu_s57`. À décider : chaque changement du rendu demanderait alors de relancer l'outil.

## Références
Documents utilisés : `.claude/taches/essai_17_12_carte_essai.md` ; `CLAUDE.md` ; `docs/00_cadre.md` § 4.7 ; `docs/30_monde.md` § 7.12, § 7.16 ; `docs/50_postes.md` § 11.2 ; `Pytheas/pytheas/outils/rendu_s57.py` ; `Pytheas/pytheas/commun/zone.py` ; `Pytheas/pytheas/commun/bibliotheque.py` ; `Pytheas/pytheas/serveur/capteurs/radar/grille.py` ; `Pytheas/pytheas/serveur/journaux.py` ; `Phileas/reseau/client_pytheas.gd` ; `Phileas/poste/poste.gd` ; `Phileas/socle/carte_s57/carte_s57.gd` ; `Phileas/instructeur/instructeur.gd` ; `Phileas/poste/arguments.gd`.
Documents utiles : `docs/90_organisation.md` § 14 ; `Pytheas/tests/noyau/test_monde_carte_radar.py` ; `Pytheas/CHANGELOG.md`, section « En cours ».

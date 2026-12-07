# Compte rendu — monde_carte_radar (E1 et E3, 15/11/2026)

Sur Le Havre et Port 2000, la carte S-57 du poste instructeur s'affiche et le radar voit le relief, les digues, les quais, le bâti et les amers. La physique et les contacts ne changent pas. Tout est commité dans `chantier/socle` (Pytheas). Phileas n'a eu besoin d'aucun changement. Aucun push ; `main` (Pytheas 7735535, Phileas f1c5693), `Monde\`, `_SIMU_ESSAI`, `docs\`, `chantiers\3D` et `chantiers\geo_monde` n'ont pas été touchés.

## Commits (Pytheas `chantier/socle`, identité theptitprince, sans mention d'outil)
- `3d16d4d` : scénarios d'essai du monde, ciel dégagé et visibilité 50 M. C'est le diff non commité de `geo_monde`, reporté tel quel ; les trois fichiers sont maintenant identiques octet pour octet à ceux de `geo_monde`.
- `c2e88a1` : carte S-57 et radar sur une zone du monde. Touche `zone.py`, `rendu_s57.py`, `radar/grille.py`, `radar/processus.py` et `CHANGELOG.md` (section « En cours »).

## Données copiées (aucun lien), disposition finale
Dans `monde\<zone>\` : le contenu de `paquet\<zone>\monde\`, plus `ecdis\ENC_ROOT\`, `paquet.json` et `mentions.md`, repris de `chantiers\3D\build\paquet`. Contrôle contre `paquet.json` : 114 fichiers pour `le_havre` et 282 pour `port_2000`, aucun écart. Seuls `recette\*` ne sont pas copiés, ce qui est voulu.
- `le_havre` : édition 3 du 14/11/2026, monde `91f41cb82c35`. Zone de référence.
- `port_2000` : édition 1 du 15/11/2026, monde `1bc936ba39f5`. Ce n'est pas une édition validée (gel 4 rouvert) : elle sert seulement de donnée d'essai, et je ne tire aucune conclusion de son bâti.

## Fichiers et choix
- **`rendu_s57.py`** : `ATTRIBUTS_UTILES` et `FORMAT_RENDU` ne sont pas touchés. Le reste tient en un bloc ajouté à part, avant `main` :
  - `rendre_monde(dossier, plan, nom_zone, emprise)` rend chaque cellule de `ecdis/ENC_ROOT` dans le plan de la zone (Lambert Manche), vers `carte/rendu_s57/<cellule>.json`. L'écriture passe par un `.tmp` puis `os.replace`.
  - Un rendu est refait quand il manque, quand le SHA-256 de sa cellule change ou quand `empreinte_code()` change (SHA-256 de `rendu_s57.py`, `lecteur_s57.py` et `catalogue_s57.py`). Les clés sont notées dans `carte/cles_rendu_s57.json`, qui n'est pas publié.
  - Le rendu d'une cellule retirée est effacé.
  - `--zone <monde>` ne fait que charger la zone.
  - Aucun fichier livré par Monde n'est touché : `carte\` est un dérivé de Pytheas.
- **`zone.py`, `_charger_monde`** : quand `ecdis/ENC_ROOT` existe, les rendus sont publiés au rôle `carte_s57`, avec taille, SHA-256, titre et échelle, et entrent dans l'empreinte. Une zone sans `ecdis/` se charge comme avant (vérifié sur `essai_monde`).
- **`_decor_monde`** remplit `decor` depuis les cellules les plus fines (plus petite CSCL), pour éviter les doublons avec l'approche :
  - bâtiments : BUISGL et SILTNK surfaciques, anneaux extérieurs ;
  - amers : LNDMRK, et BUISGL ou SILTNK ponctuels ;
  - un objet sans HEIGHT est ignoré : rien n'est estimé.
  - Comptes : Le Havre 838 bâtiments et 13 amers ; Port 2000 473 bâtiments et 10 amers (2 LNDMRK sans HEIGHT ignorés).
- **Convention de HEIGHT**, lue chez Monde et confirmée par la session principale : HEIGHT est la cote du sommet au-dessus de la PM du coefficient 95. Ce n'est pas une hauteur au-dessus du sol. Sources : `exporteur.py`, qui recopie l'attribut du maître avec VDAT de DSPM ; `bati.py` et `generer.py`, où faîtage = HEIGHT + pm95.
  - Sommet au-dessus du ZH = HEIGHT + pm95 − zh, avec pm95 = 3,15 m et zh = −4,79 m.
  - Écrit `base 0` et `hauteur` = sommet au-dessus du ZH.
  - Le radar garde, case par case, le plus haut du sol de la grille et du sommet (`np.maximum` dans `construire_grille`).
- **Message `zone`** : `allege = True` pour une zone du monde, donc le bâti reste au serveur. Les amers restent dans le message, ce qui est petit.
  - Taille : Le Havre 19 875 octets (18 229 avant), Port 2000 17 658 octets (16 289 avant).
  - Sur un monde, la vue 3D ne construit pas `decor_zone` (`passerelle_3d.gd:442`) : pas de doublon d'amers. La carte 2D des cabines dessine les amers (point et nom).
- **`Zone.terres` et `Zone.ouvrages` restent vides** : `a_terre`, les contacts et la physique ne changent pas, et les SLCONS ne deviennent pas des obstacles.
- **`radar/grille.py`** :
  - `monde_radar` porte `relief` = `zone.bathymetrie` pour une zone du monde (`cote_terre` non nul), `None` ailleurs : la zone `essai` est inchangée.
  - `construire_grille` pose le relief par blocs de 256 lignes, sans boucle par case : hauteur = max(−cote − marée, 0), classe terre si > 0. Le bâti et les amers viennent par-dessus.
  - Grille de 5 m, centres alignés sur les nœuds de la grille des fonds : Le Havre 600 × 1200 en 0,10 s, Port 2000 1400 × 1400 en 0,11 s.
- **`radar/processus.py`** : une zone qui n'a que du relief n'est plus tenue pour vide.
- **Pourquoi l'étape 1 n'avait sur Port 2000 ni latitudes ni longitudes ni barre Teintes, Sondes, Balisage** : tout tenait à la carte absente.
  - `instructeur.gd`, `_actualiser_carte_marine`, cache `carte_marine` et ses réglages tant que `a_une_carte()` est faux.
  - Le canevas en latitude et longitude est dessiné par `carte_marine`.
  - Avec la carte, tout apparaît, mais les latitudes et longitudes sont fausses (53° N, 9° E au Havre) : `carte_marine.gd`, lignes 1208 et 1470 à 1495, emploie la transverse de Mercator centrée. C'est l'étape E2, non entreprise.

## Vérifications (sortie réelle)
- **Code testé** : `pytheas teste : D:\CLAUDE_CODE\_SIMU\chantiers\socle\pytheas\__init__.py` (`PYTHONPATH` sur le chantier : le `.venv` pointe sur le dépôt principal).
- **Suite rapide** : `2 failed, 2425 passed, 166 deselected, 4 xfailed in 201.09s`. Les deux échecs sont ceux admis de `test_machine.py`.
- **Essais nouveaux** (`tests\noyau\test_monde_carte_radar.py`, copie hors git du chantier, à reporter dans `Pytheas\tests`) : `8 passed`.
  - Cartes `carte_s57` publiées, au SHA-256 des fichiers :
    - `le_havre` : `XX4LHAPP.json` 3c68aeb2b1a726c833ab36548299295b8bf30464b78f6ce527905e8c2075c753 et `XX5LEHAV.json` 805adb7b9c664dfbad1d4188672cea4dd3d6fb8a975062ff0cf817561329e9f7 ;
    - `port_2000` : `XX4P2APP.json` 39e4b1a1c95d12fa22918d6b0f660a9210a4276f86f3ec6da3b815b24579b1d1 et `XX5P2000.json` 300e3816930590c959b1bb1bcee957f666fd1946f58e11b56fa10019b8605cc3.
  - Part des cases terre du radar (marée 4,79 m) égale à la part des cases où −cote − marée > 0, case pour case : 0,30894 au Havre, 0,43314 à Port 2000.
  - Bâti : surface des cases BUISGL du radar sur surface des emprises : 0,988 au Havre (835 BUISGL), 0,999 à Port 2000 (356).
  - Rendus refaits seulement quand ils sont périmés ; une zone sans cellules n'a pas de carte.
- **Superposition radar et carte** (contrôle numérique sur les rendus XX5) :
  - la terre de la carte (LNDARE, SLCONS) est terre au radar à 99,98 % au Havre et à 99,999 % à Port 2000 ; décalée de 20 m, on tombe à 95,8–98,5 % ;
  - dans la couverture de la cellule, la terre radar = terre de la carte + estran découvrant, avec 0 case en trop au Havre et 7 à Port 2000 ;
  - hors couverture, le radar voit le relief de la grille au-delà de la cellule, ce qui est voulu.
- **Banc KVLCC2**, chantier contre `main` (7735535) : code 0 des deux côtés. Rapports J1 identiques sauf la ligne du coût du pas (161,0 contre 192,9 µs). Rapport des petits fonds identique sauf les durées de calcul ; **E5-4 inchangé** : « écart à l'axe maximal 0,1 m … conforme ».
- **Rejeu**, sessions neuves, exercice en marche : « IDENTIQUE au bit près », écart nul, sur `essai_eflexer_petits_fonds` (65 lignes), `port_2000_eflexer_maquette` (63 lignes) et `le_havre_eflexer_maquette` (64 lignes). Seul avertissement : « session sans fin » (serveur arrêté par PID). Empreintes des zones : `port_2000` e8182c4d…, `le_havre` 4c3c5a92… ; elles changent, ce qui est admis.
- **Godot** :
  - Import : code 0, 0 erreur.
  - `verifier_protocole` : `197 trames valides relues à l'identique, 235 trames invalides refusées, 0 fautes ; conforme`.
  - `verifier_monde_reseau`, serveur lancé de nuit (`--debut 2026-11-15T23:00:00+00:00`) :
    - `essai_monde` : conforme.
    - `le_havre` : ECHEC, mais écart de position nul, 10/10 tuiles, balisage 63/63 et remarquables 32/32. L'échec vient de 6 feux jamais vus allumés (LHV-LIGHTS-0008, -0016, -0019, -0027, -0028, -0029). **Même ECHEC sur le code du chantier sans ma tâche** (export de HEAD avant mon commit, lancé sur la même zone) : défaut antérieur, côté données ou feux de Phileas.
    - `port_2000` : ECHEC, comme aux étapes 1 et 2, sur 62 feux à 0 échantillon. Tuiles 48/48, remarquables 88/88, écart de position nul.
- **Lancements réels hors écran** : `--position -6000,-6000 --resolution 1600x900`, `--quitter-apres 60`, `APPDATA` redirigé, exercice en marche, ports 47860, 47870 et 47880. Cinq fenêtres à chaque fois : poste instructeur, conning, vue 3D, et deux radars (`--application radar --radar-essai emission=1,portee=6`, puis `portee=1.5`). Les serveurs sont arrêtés par `taskkill /PID` (9208, 26804, 28836).
  - Toutes les fenêtres : **0 SCRIPT ERROR**, bilans `connecte=true … erreurs=0`, poste instructeur `salle=true`, « carte S-57 … lue » deux fois par zone du monde, une fois sur `essai`.
  - Radar : environ 48 600 rayons reçus, 0 écartés ; « grille 600×1200 » (Le Havre), « 1400×1400 » (Port 2000), « 4800×4800 » (essai, comme avant).
  - La vue 3D de Port 2000 affiche 14 lignes `ERROR` « leaked at exit », déjà connues.

## Captures (`D:\CLAUDE_CODE\_SIMU\captures\socle\`)
- Fichiers :
  - `instructeur_le_havre.png`, `instructeur_port_2000.png`, `instructeur_essai.png` ;
  - `radar_le_havre_6nm.png`, `radar_le_havre_1nm5.png`, `radar_port_2000_6nm.png`, `radar_port_2000_1nm5.png`, `radar_essai_6nm.png`, `radar_essai_1nm5.png` ;
  - `conning_*.png`.
- **Regardé** :
  - La carte s'affiche sur les deux zones, avec le navire dans le chenal, les réglages Teintes, Sondes, Isobathes, Balisage, Feux, Noms et le canevas.
  - Au radar, la côte, les digues, les quais et le bâti tombent dans les directions de la carte (Le Havre au 105 : digues sur l'avant tribord, ville sur l'avant bâbord) ; le contrôle numérique ci-dessus le chiffre.
  - `essai` : carte et radar comme avant.
- **Ce qui ne va pas** :
  1. Latitudes et longitudes fausses sur la carte d'un monde (E2).
  2. Le radar ne voit que l'emprise de la zone : bords droits à 6 NM sur Port 2000, à peine 1,6 NM vers le Nord au Havre. Cela relève du monde composé (E4).
  3. Les deux rendus d'une zone portent le même titre, « NOT FOR NAVIGATION - simulation » : c'est le commentaire DSID de Monde, que `rendre_paquet` emploie aussi.
  4. Le bâti de Port 2000 n'est pas jugé (sommet à 246 m, sans doute la tour signalée fausse).

## Non vérifié, reste à faire
- Non vérifié :
  - la cabine ECDIS / OpenCPN ;
  - le jeu de cases du poste ;
  - la marée variable : le radar prend la marée fixe de la zone à l'installation de l'exercice, comme avant.
- Le cache des zones relit une fois la zone après le premier rendu : la date du dossier `carte\` change. C'est sans effet.
- Reste :
  - E2 (Lambert seul : canevas de l'instructeur, curseur radar) ;
  - E4 (monde composé : le radar et la carte sur toutes les zones, au-delà de l'emprise) ;
  - le § 7.16 de `docs/30_monde.md` à compléter par la session principale (cellules dans `ecdis\ENC_ROOT`, rendus dans `carte\rendu_s57`, bâti du radar) ;
  - le report de `test_monde_carte_radar.py` dans `Pytheas\tests`.

## Références
- Documents utilisés : `.claude/taches/monde_carte_radar.md` ; `CLAUDE.md` ; `docs/00_cadre.md` § 4.7, § 4.8 ; `docs/30_monde.md` § 7.12, § 7.16 ; `docs/20_instruments.md` § 6.3 ; `.claude/taches/monde_compose_plan.md`, `carte_monde.md` ; `.claude/taches/journal/socle_fusion.md`, `socle_renumerotation.md` ; Monde : `outils/monde_s57/exporteur.py`, `outils/monde_3d/bati.py`, `generer.py`, `donnees_moteur.py` (lecture seule).
- Documents utiles : OHI S-57 éd. 3.1 (DSPM VDAT, HEIGHT) ; `pytheas/commun/PROTOCOLE_RESEAU.md` ; `docs/50_postes.md` § 11.3.

<!-- ETDEL © 2026 — journal de la tâche instructeur_remarques_14_11 (agent instructeur) -->
# Remarques d'ETDEL du 14/11/2026 sur le poste instructeur : rapport

Aucun commit. Tout est dans `Phileas/instructeur/`. `configurateur/configurateur.gd` et `poste/` n'ont pas été touchés.

## Fichiers modifiés
- `Phileas/instructeur/instructeur.gd` : bascule « Carte S-57 » retirée, teintes bornées, champ du titre retiré, liste « Général » limitée aux navires joués, cap du trafic, options de capture.
- `Phileas/instructeur/carte_marine/carte_marine.gd` : couleurs de jour seulement (table DAY_BRIGHT). Les tables DUSK et NIGHT, la propriété `palette` et les éclaircissements de crépuscule et de nuit sont retirés.
- `Phileas/instructeur/pnj/panneau_pnj.gd` : cap vrai initial du navire choisi (signal `cap_change`), à côté de la livrée et du statut.
- `Phileas/instructeur/pnj/editeur_route.gd` : « Attente (min) » sur sa propre ligne (le texte était coupé, « ttente 0.0 min », sur la capture).
- `Phileas/instructeur/environnement/couche_champs.gd` : particules retirées ; aucune couche affichée au départ.
- `Phileas/instructeur/environnement/legende_champs.gd` : case « Particules » retirée ; aucune couche au départ.
- `Phileas/instructeur/environnement/panneau_environnement.gd` : branchement des particules retiré.
- `Phileas/instructeur/environnement/grille_champs.gd` : commentaire seulement.

## Choix faits
1. **Carte S-57, couleurs de jour, sans bascule.** Dès que la zone a un rendu S-57, la carte du poste instructeur est la carte S-57 en DAY_BRIGHT. Le réglage « Teintes (m) » est gardé, car il règle la S-57 (précision de l'agent principal).
   - Les palettes crépuscule et nuit sont retirées de `carte_marine.gd` : elles ne servaient qu'à la S-57 et ne servent plus.
   - Les autres navires sont foncés (`26303a`) sur la S-57 de jour. C'est la valeur que donnait l'ancien choix de palette jour.
   - **Zone sans rendu S-57** : la carte de situation (carte 2D, avec ses tuiles) reste telle qu'elle est. La mention « Ne pas utiliser pour la navigation » s'affiche en bas à droite et le réglage des teintes est masqué. C'est le moins de code possible, et aucune carte n'est inventée.
   - Cette carte de situation **reste aux couleurs du poste (nuit)**. Elle est dessinée par `poste/carte_2d.gd` avec `poste/habillage.gd`, hors de mon périmètre. Si ETDEL la veut de jour, il faut une demande à l'agent interface.
   - Rien n'a été retiré du fond dessiné d'après la grille des fonds : il vit dans `poste/` (`carte_2d.gd`, `bathymetrie_carte.gd`, `carte_tuiles.gd`) et sert aussi aux cabines et au repli.
   - **Couche des champs éteinte au départ.** La première capture montrait la carte de jour entièrement bleue : la teinte du courant, opaque à 55 %, la recouvrait même sous un courant nul. Les boutons Courant, Vent et Marée l'allument comme avant.
2. **Particules retirées** : la case de la légende, l'animation et le dessin sont retirés. Courant et vent gardent leurs teintes et leurs flèches.
3. **Titre des scénarios** : le champ « Titre du scénario » est retiré et le poste envoie un titre vide. Essai : un scénario enregistré sous `test` apparaît sous le seul nom `test`.
4. **« Général » ne montre que les navires joués.** Le trafic n'est que dans « Trafic et routes ».
   - Quand un navire de trafic est choisi (sur la carte ou dans sa page), les réglages de « Général » (cap, vitesse, cabine, instruments, Retirer) le montrent grisé, avec ses vraies valeurs.
   - Un navire joué passé à « Aucune (non joué) » quitte la liste de « Général » et entre dans celle du trafic, avec une notification.
   - Si « Ajouter » ne trouve plus de cabine libre, le navire va au trafic, avec une notification.
   - **Aucun chemin n'est prévu pour qu'un navire de trafic devienne joué** : pour un navire joué, on l'ajoute depuis « Général ». La question est notée plus bas.
5. **Cap initial du trafic** : un champ cap vrai (°) se trouve sous la liste, à côté de la livrée et du statut. Il se modifie en préparation et met à jour la préparation (message `preparation`). En cours d'exercice, il montre le cap vrai publié, grisé. La vitesse au départ reste dans l'éditeur de route.
6. **Teintes strictement croissantes** : chaque champ est borné par ses voisins, au pas du champ (0,5 m) : minimum = le précédent + 0,5, maximum = le suivant − 0,5, de 0 à 50 m aux bouts. Une saisie au-delà est ramenée à la borne, sans message. Exemple : 17 dans le premier champ avec 10 au milieu donne 9,5.
7. **Options de capture** : `--onglet trafic|environnement` ouvre la page voulue du panneau de droite, `--navire NOM` choisit le navire au départ. Elles s'ajoutent à `--onglet cabines`.

## Vérifications
- `"$GODOT_PYTHEAS" --headless --path Phileas --import` passe sans erreur. `--check-only` passe sur chaque script modifié.
- **Serveur réel** lancé par la commande de la tâche (`essai_eflexer_petits_fonds.toml`, ports 0, `--sans-journaux --sans-nmea`). Le poste instructeur sans écran a tourné 12 s contre lui sur les pages Général, Trafic et Environnement : 0 « SCRIPT ERROR », session établie, 0 erreur.
- **Serveur réel en préparation** (`--preparation`), avec un scénario temporaire d'un navire joué et d'un chalutier de trafic, et des enregistrements dans un dossier temporaire. Un script de vérification sans écran a fait 17 contrôles, 17 bons, 0 « SCRIPT ERROR » :
  - S-57 active ;
  - teintes bornées ;
  - « Général » limité au navire joué ;
  - trafic grisé dans « Général » ;
  - cap du chalutier à 45° puis passé à 120° côté serveur ;
  - navire joué passé au trafic ;
  - scénario `test` listé sous son nom seul.
- Chaque serveur a été arrêté par son PID seulement (`taskkill /PID … /T`).
- Captures dans `D:\CLAUDE_CODE\_SIMU\captures\instructeur\` :
  - `remarques_14_11_carte_s57_general.png` : S-57 de jour, navire joué et chalutier sur la carte, « Général » avec le seul navire joué ;
  - `remarques_14_11_trafic_cap.png` : « Trafic et routes », chalutier choisi, livrée, « En pêche » et 45° à côté.

## Défauts vus sur les captures et non corrigés
- Deux navires proches ont leurs noms superposés sur la carte, coupés au bord. Le dessin est dans `poste/carte_2d.gd`, hors de mon périmètre.
- La page « Trafic et routes » est plus large (342 px au minimum, à cause de l'éditeur de route) que « Général » (330 px) : la carte y perd environ 25 px. La livrée y est tronquée en « Livrée du modèl » ; le texte entier est dans l'infobulle.
- Dans « Général », un navire chargé d'un scénario porte son identifiant de modèle comme titre (« propre — ferry_eflexer »), alors que la carte montre « Ferry classe E-Flexer (estimé) ». Le titre de la préparation vient du serveur.

## Pour l'agent principal (documents)
- `docs/50_postes.md` § 10.2 :
  - champs : aucune couche affichée au départ ;
  - Carte : teintes strictement croissantes ;
  - carte de situation de repli aux couleurs du poste, ou de jour si ETDEL le veut (demande à l'agent interface).
- `docs/20_instruments.md`, question 6 : le défaut cite les tables DAY_BRIGHT, DUSK et NIGHT de `carte_marine.gd`, qui n'a plus que DAY_BRIGHT. Les valeurs de DUSK et NIGHT se relisent dans `s57data/chartsymbols.xml` d'OpenCPN si une fenêtre ECDIS en a besoin.
- Question ouverte proposée : **un navire de trafic peut-il devenir joué depuis le poste ?** Défaut : non, on ajoute un navire joué depuis « Général ».

## À essayer par ETDEL
- Ouvrir un exercice : carte S-57 de jour, sans bascule ; régler les teintes dans le désordre et vérifier qu'elles restent croissantes.
- Courant, Vent, Marée : teintes et flèches, sans particules.
- Enregistrer un scénario et vérifier qu'il apparaît sous son seul nom.
- Mettre un navire joué en « Aucune (non joué) » et le retrouver dans « Trafic et routes ».
- Changer le cap initial d'un chalutier en préparation, puis Lancer.

## Références
### Documents utilisés
- `D:\CLAUDE_CODE\_SIMU\.claude\taches\instructeur_remarques_14_11.md` et les deux précisions de l'agent principal (teintes de la S-57, repli sur la carte de situation ; point 6 sur les teintes).
- `docs/00_cadre.md` (§ 2 à § 4) ; `docs/50_postes.md` (§ 9.3, § 10.2, À faire 0.31.0, questions ouvertes) ; `docs/20_instruments.md` (question 6).
- Code : `Phileas/instructeur/` ; en lecture seule `Phileas/poste/carte_2d.gd`, `poste/habillage.gd`, `poste/arguments.gd`, `reseau/client_pytheas.gd`, `reseau/protocole.gd`, `Pytheas/pytheas/serveur/salle.py` (`enregistrer`), `Pytheas/pytheas/commun/bibliotheque.py` (clés des navires du scénario).
### Documents utiles
- OHI, S-52, *Specifications for Chart Content and Display Aspects of ECDIS* : tables de couleurs DAY_BRIGHT, DUSK et NIGHT.
- OpenCPN 5.14.2, `data/s57data/chartsymbols.xml` : valeurs RVB des tables S-52.
- Godot Engine 4.7, documentation de `Range` et `SpinBox` (`min_value`, `max_value`, `set_value_no_signal`).

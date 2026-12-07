<!-- ETDEL © 2026 — rapport de l'étape 2 bis (poste instructeur) de la tâche « deux GPS et deux gyros » -->
# Deux GPS et deux gyros — étape 2 bis, poste instructeur (agent instructeur)

Dépôt `D:\CLAUDE_CODE\_SIMU\Phileas`, `instructeur/` seulement. Aucun commit. Ni `reseau/`, ni `poste/`, ni
`carte_marine/`, ni `chantiers\` touchés. Contrat commun suivi (points 1, 4, 7).

## Fichiers

- `instructeur/instructeur.gd` (2 retouches groupées, loin du preload du chantier ECDIS) :
  `LIBELLES_INSTRUMENTS` aux nouveaux noms (« GPS 1 », « GPS 2 », « Gyro 1 », « Gyro 2 », puis les autres comme
  avant) ; `instruments_ordonnes` lit d'abord la liste par `Protocole.lire_noms_instruments`. Toutes les listes du
  poste passent par cette fonction : préparation reçue (`preparation_depuis_salle`), instruments appliqués depuis le
  configurateur (`appliquer_instruments_cabine`), navire ajouté. La liste envoyée (`preparation`) ne contient donc
  que les nouveaux noms, dans l'ordre de `INSTRUMENTS`. `LIBELLES_FENETRES` reste inchangé : `gps` et `gyro` y sont
  des rôles de fenêtre (point 2).
- `instructeur/configurateur/modele_cabine.gd` (le chantier ECDIS ne change que la ligne 45, `LIBELLES_CHOIX`) :
  - `LIBELLES_INSTRUMENTS` aux nouveaux noms ;
  - `ROLES_CAPTEURS` et `montre_capteurs(roles)` : les places qui montrent un GPS ou un cap ;
  - `disposition_de` lit `instruments` par `lire_noms_instruments` (message `cabines`, donc aussi les
    configurations enregistrées une fois chargées) ;
  - `pour_envoi` envoie maintenant `gps`, `gyro` (en flottant, défaut 1.0), mais aussi `son`, `portrait` et
    `ecrans` (voir le choix 2) ;
  - commentaire d'en-tête : forme d'une place complétée.
- `instructeur/configurateur/configurateur.gd` : deux choix « GPS » (GPS 1, GPS 2) et « Gyro » (Gyro 1, Gyro 2)
  sous « Son », dans la grille de la place (`_choix_capteur`, noms de nœuds `Choix_gps`, `Choix_gyro`). Ils sont
  montrés seulement si `Modele.montre_capteurs(roles)` est vrai, et inactifs quand la disposition est figée.
  `regler_place("gps"|"gyro", n)` accepte un numéro de `Protocole.NUMEROS_CAPTEUR`, le garde en flottant et envoie
  la disposition (`disposer`). Les cases « Instruments en service » sont aux nouveaux noms : elles viennent de
  `Protocole.INSTRUMENTS` et de la table des libellés.

## Choix

1. **Places qui montrent un GPS ou un cap** (`ROLES_CAPTEURS`, relevé dans `poste/` et non deviné) :
   - avec le choix : conning (vue et conning compris), ECDIS, radar ; onglets conduite (cap vrai), pilote, GPS,
     gyro, NAVIPILOT, RD-50, FE-700 (il lit la position, la route, la vitesse et l'heure du GPS), GP-170,
     indicateurs (giration du gyro) ;
   - sans le choix : vue 3D, sondeur, loch, clino, feux, signaux, vue, mouillage, amarrage, DS-80, FA-170 et RD-33
     (l'AIS et l'anémomètre prennent le premier GPS et le premier gyro en service, point 6), automate de signaux,
     mosaïque.

   Les deux choix s'affichent ensemble dès que la place montre l'un ou l'autre. Un choix GPS sur une place qui ne
   montre qu'un cap est sans effet. Si le rôle change, la valeur reste gardée, seulement cachée. À noter par l'agent
   principal dans `docs/50_postes.md` (configurateur) ; à revoir si l'agent interface fait lire le GPS ou le gyro de
   la place par d'autres afficheurs.
2. **Défaut trouvé, corrigé dans la foulée** : `pour_envoi` n'envoyait ni `son`, ni `portrait`, ni `ecrans`. Le
   serveur (`cabines.normaliser`) les remettait donc à leur défaut à chaque geste du configurateur : la case « sortie
   son » se décochait, le sens repassait en paysage et les écrans joints se perdaient. Ils sont envoyés maintenant,
   avec `gps` et `gyro`. Les écrans joints ne partent que pour une place qui a son écran : sans cela, « Retirer
   l'écran » serait refusé par le serveur (« écrans joints seulement à une place qui a son écran »).
3. Aucune lecture locale de liste d'instruments dans `instructeur/` : les configurations enregistrées, l'export et
   l'import se font tous côté serveur et reviennent par `cabines`. La seule lecture concernée est donc
   `disposition_de`.

## Vérifications (sorties réelles)

1. `"$GODOT_PYTHEAS" --headless --path D:\CLAUDE_CODE\_SIMU\Phileas --import` : aucune erreur.
2. Contrôle sans écran des fonctions touchées (script hors dépôt, `verif_instructeur.gd` du bloc-notes) :
   ```
   ok   anciens noms (PackedStringArray) : ["gps1", "gps2", "gyro1", "gyro2", "loch", "ais"]
   ok   anciens noms (Array) : ["gps2", "gyro1", "gyro2"]
   ok   hors service : ["GPS 1", "Gyro 2"]
   ok   disposition : anciens noms : ["gps1", "gps2", "loch"]
   ok   envoi : capteurs, son, écrans (place sans écran) : [2.0, 1.0, true, false, []]
   ok   envoi : instruments : ["gps1", "gps2", "loch"]
   ok   rôles : { "conning": true, "vue_conning": true, "vue3d": false, "ecdis": true, "radar": true, "sondeur,loch": false, "loch,gp170": true, "indicateurs": true, "fa170,rd33": false, "feux,signaux": false }
   ok   choix montré : [true, 1, 0]
   ok   gyro 2 réglé : [2.0, 1]
   ok   vue 3D : choix cachés : false
   VERIF OK
   ```
3. Lancement réel :
   - Serveur : `.venv/Scripts/python.exe -m pytheas.serveur --preparation
     pytheas/banc_essais/scenarios/essai_eflexer_petits_fonds.toml --port-tcp 0 --port-udp 0 --sans-journaux
     --sans-nmea --cle-fichier <temporaire>`. J'ai pris `--preparation` plutôt que `--scenario` : avec `--scenario`
     l'exercice est lancé, la préparation et la disposition sont figées.
   - Réponse du serveur : `PRET tcp=61797 udp=52023`.
   - Poste instructeur réel (`instructeur.tscn`), mené par un script de conduite hors dépôt. Sa fenêtre est posée hors
     des écrans d'ETDEL, sans focus.
   - Arrêt du serveur par son PID seulement (26796).

   Sortie :
   ```
   INSTRUCTEUR instruments de propre : gps2, gyro1, gyro2, magnetique, loch, sondeur, anemometre, clinometre, ais
   INSTRUCTEUR instruments de propre : gps2, gyro1, magnetique, loch, sondeur, anemometre, clinometre, ais
   PILOTE salle : instruments de propre = ["gps2", "gyro1", "magnetique", "loch", "sondeur", "anemometre", "clinometre", "ais"]
   PILOTE place reçue du serveur : roles=conning gps=2.0 gyro=2.0 ; choix montrés GPS 2, Gyro 2
   PILOTE vue 3D : choix GPS montré = false ; place gps gardé = 2.0
   PILOTE liste des navires : propre — Ferry classe E-Flexer (estimé)  [Cabine 1]  ·  090°  12,0 nd  ·  sans GPS 1, Gyro 2
   PILOTE instruments de la cabine reçus : ["gps1", "gps2", "gyro1", "magnetique", "loch", "sondeur", "anemometre", "clinometre", "ais"]
   SCRIPT ERROR: 0
   ```
   L'aller-retour par le serveur fonctionne (préparation, `disposer` avec `gps`/`gyro`, message `cabines`).
4. Captures dans `D:\CLAUDE_CODE\_SIMU\captures\capteurs_doubles\`, regardées :
   - `instructeur_liste_instruments.png` : « Général », cases GPS 1, GPS 2, Gyro 1, Gyro 2, Compas, Loch, Sondeur,
     Anémo, Clino, AIS ; GPS 1 et Gyro 2 décochés. La ligne du navire est coupée à droite (« … · … »), comme avant ;
     le texte entier (« sans GPS 1, Gyro 2 ») est dans l'infobulle.
   - `configurateur_place_gps2_gyro2.png` : place « conning complet », lignes « GPS : GPS 2 » et « Gyro : Gyro 2 »
     sous « Son ».
   - `configurateur_place_vue3d_sans_choix.png` : même place passée en Vue 3D, sans les deux choix.
   - `configurateur_instruments_cabine.png` : cases « Instruments en service » de la cabine (Gyro 2 décoché, reçu
     du serveur).

   Incident : pendant un essai, la fenêtre du poste s'est trouvée réduite (par ETDEL ou par Windows) et les
   captures étaient figées. Depuis, le script pose la fenêtre à droite de tous les écrans et n'écrit pas de capture
   si la fenêtre est réduite. Les captures ci-dessus viennent toutes d'un rendu qui avance (images 403 à 1176).

## État laissé

Le serveur garde l'état des cabines dans `Pytheas\enregistrements\cabines\etat.json`, même avec `--sans-journaux`.
Mes essais y ont écrit. Je l'ai remis comme je l'ai trouvé au premier essai, par le configurateur lui-même :
« Cabine 1 » sans place, les dix instruments en service, aucun écran connu. Le contenu exact d'avant n'a pas été
sauvegardé ; il a été déduit du premier essai (aucune place dans « Cabine 1 », aucun écran). C'est un état de
développement ; celui d'ETDEL est dans `_SIMU_ESSAI`, non touché.

## Pour les autres agents

- Agent interface : `reseau/client_pytheas.gd` `envoyer_afficheur` refuse encore tout code qui n'est pas dans
  `Protocole.INSTRUMENTS`. Depuis 0.31.0, les codes `gps` et `gyro` (`AFFICHEURS`) y sont donc refusés : il faut
  `Protocole.AFFICHEURS`. Le poste instructeur n'envoie pas `afficheur`.
- Agent principal : le choix 1 et le défaut du choix 2 sont à consigner dans `docs/50_postes.md`, plus la ligne du
  `CHANGELOG.md` (configurateur : GPS et gyro par place ; son, sens et écrans joints désormais gardés).

## Reste à essayer par ETDEL

Au poste instructeur, en préparation :
- décocher GPS 1 ou Gyro 2 d'un navire, puis lancer ;
- au configurateur, mettre une place conning sur GPS 2 et Gyro 2 et vérifier que la fenêtre de cette place suit
  (cela dépend de l'étape 2, agent interface) ;
- vérifier que « sortie son », « Portrait » et « Écrans joints » restent cochés ou remplis après un autre geste.

## Références

### Documents utilisés
- `.claude/taches/deux_gps_deux_gyros.md` (contrat commun, points 1, 4, 7) ;
  `.claude/taches/journal/deux_gps_deux_gyros_serveur.md`.
- `docs/00_cadre.md` § 4.5, § 4.7 ; `docs/50_postes.md` § 10, § 11.8 ; `docs/20_instruments.md` § 6.5.
- `Phileas/reseau/protocole.gd` (`INSTRUMENTS`, `lire_noms_instruments`, `NUMEROS_CAPTEUR`, `_PLACE`) ;
  `Pytheas/pytheas/serveur/cabines.py` (`normaliser`, `_ecrans_joints`).

### Documents utiles
- `Pytheas/pytheas/commun/PROTOCOLE_RESEAU.md` (0.31.0 : `configurateur`, `cabines`, `preparation`).
- `docs/90_organisation.md` § 14, § 15.

<!-- ETDEL © 2026 — rapport de la tâche « échelle du texte du poste instructeur » (agent instructeur) -->
# Échelle du texte du poste instructeur (agent instructeur)

Dépôt `D:\CLAUDE_CODE\_SIMU\Phileas`, `instructeur/instructeur.gd` seulement. Aucun commit. Ni `socle/`, ni `poste/`
(dont `poste.gd`), ni `reseau/`, ni `instructeur/configurateur/`, ni Pytheas, ni `docs/` touchés.

## Fichier

`instructeur/instructeur.gd` (+42 −1) :
- `const TableTouches := preload("res://entrees/touches.gd")` et `var touches := TableTouches.new()` : la table des
  touches de la cabine, dont seules `texte_plus`, `texte_moins`, `texte_ecran` servent ici ;
- `_unhandled_key_input` : appui (ni relâché, ni répété) → `touches.action()` → `EchelleTexte.changer(1)`,
  `changer(-1)` ou `par_defaut()`, puis `appliquer_echelle(true)` ; rien si un `LineEdit` a le focus ;
- `appliquer_echelle(annoncer := false)` : `EchelleTexte.appliquer(get_window())` et, sur une touche, notification
  comme en cabine (« Échelle du texte : 80 % », « (celle de l'écran) », « …, 86 % dans cette fenêtre trop petite ») ;
- `_ready` : `appliquer_echelle()` au lieu de `echelle_texte.appliquer(...)`, et `get_window().size_changed` branché
  sur `appliquer_echelle` (comme `poste.gd`) ;
- en-tête : paragraphe « Échelle du texte » (touches, crans, réglage gardé, champs de saisie).

`TAILLE_TEXTE`, `TAILLE_LEGENDE` et les tailles posées à la main (adresse des cabines 17 px, heure 20 px) inchangés.

## Choix

1. **Table des touches de la cabine plutôt qu'une copie de sa recherche** : mêmes touches exactement (« − » de la
   touche 6 de l'AZERTY, « = » pour le +, + et − du pavé, Ctrl 0 par la position de la rangée du haut ou du pavé), sans
   nouvelle classe. Le poste instructeur exporté a son propre dossier `user://` (`Pytheas Instructeur`), sans
   `touches.cfg` : touches par défaut. Lancé depuis l'éditeur, il lit le `touches.cfg` de la cabine (même dossier) : un
   changement de ces trois touches en cabine y vaut aussi. Il n'écrit jamais ce fichier.
2. **Champs de saisie** : rien tant qu'un `LineEdit` a le focus (nom du scénario, début, éclairage, champs numériques
   des `SpinBox`, nom de place, écrans joints du configurateur…). Le poste instructeur n'a pas de `TextEdit`.
3. **Raccourcis existants vérifiés** : le poste instructeur ne prend qu'Échap (placement d'un PNJ, tracé de route,
   dessin de zone), Suppr (point de route) et Entrée (fermer une zone) ; aucun avec Ctrl ; la carte zoome à la molette.
   Aucun conflit.
4. **Taille de la fenêtre suivie** (comme en cabine) : l'échelle n'était calculée qu'au démarrage ; elle suit
   maintenant la fenêtre (réduite sous 1280 × 720 px logiques, rendue en l'agrandissant).
5. **Aide** : le poste instructeur n'a ni aide à l'écran ni liste de raccourcis ; rien à y ajouter. Les touches sont
   dans l'en-tête de `instructeur.gd`. `docs/50_postes.md` (§ 10.2, ou § 12 qui les donne pour la cabine) est hors de
   mon périmètre : à compléter par l'agent principal s'il le veut.
6. `appliquer_echelle` reprend les huit lignes de la notification de `poste.gd` ; les mettre en commun irait dans
   `EchelleTexte` (`socle/`, hors périmètre).

## Vérifications (sorties réelles)

1. `"$GODOT_PYTHEAS" --headless --path D:\CLAUDE_CODE\_SIMU\Phileas --import` : code 0, aucune ligne « error ».
2. Serveur réel, depuis `Pytheas` : `.venv/Scripts/python.exe -m pytheas.serveur --scenario
   pytheas/banc_essais/scenarios/essai_eflexer_petits_fonds.toml --port-tcp 0 --port-udp 0 --sans-journaux --sans-nmea
   --cle-fichier <bloc-notes>\echelle\cle.txt` → `PRET tcp=62578 udp=49850` ; arrêté par son PID seulement
   (`Stop-Process -Id 35836`) ; ensuite plus de processus 35836 ni d'écoute sur 62578.
3. Poste instructeur réel (`instructeur.tscn`) contre lui, mené par un pilote hors dépôt
   (`<bloc-notes>\echelle\pilote_echelle.gd`, `-s`) avec `--serveur 127.0.0.1 --port-tcp 62578 --cle-fichier …
   --quitter-apres 90`. Réglages d'ETDEL protégés : `APPDATA` redirigé dans le bloc-notes pour ce lancement (`user://`
   vérifié par le pilote avant tout, arrêt sinon) et fichiers d'essai pour l'échelle et les touches. Fenêtre sans focus,
   posée à droite de tous les écrans, fermée seule. Appuis simulés (`push_input`).
   ```
   PILOTE écran 0 : (1920, 1080) ppp=96
   PILOTE écran 1 : (1920, 1080) ppp=96
   INSTRUCTEUR 0.27.0 — serveur 127.0.0.1, port TCP 62578
   PHILEAS session établie avec 127.0.0.1:62578 : scénario essai_eflexer_petits_fonds, navire joué
   PHILEAS carte S-57 carte/rendu_s57/XX5ESSAI.json lue
   PILOTE fenêtre (1600, 900), échelle au départ 1.00, fichier absent
   PILOTE OK    départ : échelle de l'écran
   INSTRUCTEUR capture écrite : D:/CLAUDE_CODE/_SIMU/captures/instructeur/echelle_100_exercice.png (1600 × 900)
   INSTRUCTEUR capture écrite : D:/CLAUDE_CODE/_SIMU/captures/instructeur/echelle_100_cabines.png (1600 × 900)
   PILOTE OK    Ctrl − (AZERTY) : 90 % fichier 0.9
   PILOTE OK    90 % gardé
   PILOTE OK    Ctrl pavé − : 80 % fichier 0.8
   PILOTE OK    notification   Échelle du texte : 80 %
   INSTRUCTEUR capture écrite : D:/CLAUDE_CODE/_SIMU/captures/instructeur/echelle_80_cabines.png (1600 × 900)
   INSTRUCTEUR capture écrite : D:/CLAUDE_CODE/_SIMU/captures/instructeur/echelle_80_exercice.png (1600 × 900)
   PILOTE OK    Ctrl − pendant la saisie (nom du scénario) : sans effet focus @LineEdit@491
   PILOTE OK    Ctrl pavé + dans un champ numérique : sans effet
   PILOTE OK    « − » seul : sans effet
   PILOTE OK    Ctrl + (touche =) : 90 %
   PILOTE OK    Ctrl pavé + : 100 % fichier 1.0
   PILOTE OK    butée 75 %   Échelle du texte : 75 %
   PILOTE OK    Ctrl 0 : échelle de l'écran fichier sans clé
   PILOTE OK    Ctrl 0 : clé retirée   Échelle du texte : 100 % (celle de l'écran)
   PILOTE OK    Ctrl pavé 0 : échelle de l'écran
   PILOTE OK    fenêtre 1100 × 620 : échelle réduite 0.859
   PILOTE OK    fenêtre 1600 × 900 : échelle rendue 1.000
   PILOTE OK    réglage relu par un nouveau poste 0.90
   PILOTE échecs : 0
   INSTRUCTEUR bilan connecte=true etats=75 zone=true navires=true dernier_pas=1190 erreurs=0 salle=true
   SCRIPT ERROR: 0
   ```
4. Réglages d'ETDEL intacts : `%APPDATA%\Godot\app_userdata\Phileas\affichage.cfg` daté du 27/10/2026 ;
   `…\Pytheas Instructeur\affichage.cfg` toujours absent. `Pytheas\enregistrements\cabines\etat.json` : même somme MD5
   avant et après (261dbf456953cbb32d1bf52c5f08069c).

## Captures regardées (`D:\CLAUDE_CODE\_SIMU\captures\instructeur\`)

`echelle_100_exercice.png`, `echelle_100_cabines.png`, `echelle_80_exercice.png`, `echelle_80_cabines.png`
(1600 × 900, exercice lancé).

- **Rien ne déborde ni ne se coupe du fait de l'échelle.** À 80 % : bandeau sur une ligne avec de la marge, colonne
  d'environnement et panneau de droite entiers (« Navires figés » visible sans défiler), barre du configurateur passée
  de deux lignes à une, carte plus étendue. Rien à corriger.
- **Rendu à 80 %** : texte lisible (12 px × 0,8 = 9,6 px ; titres 11 px × 0,8 = 8,8 px), avec par endroits un
  espacement irrégulier des lettres (« ENVIRO NNEMENT ») : rendu du moteur à une échelle fractionnaire, le même qu'en
  cabine de 75 à 90 %. Un essai du hinting et du positionnement sous-pixel de la police par défaut, changés à
  l'exécution, n'a rien changé à l'image ; non poursuivi (réglage du projet, hors périmètre).
- **Déjà là à 100 % comme à 80 %, sans lien avec l'échelle, non corrigé** :
  - la légende des champs (`instructeur/environnement/legende_champs.gd`, posée à 44 px du bas) cache les premières
    cotes de longitude du canevas S-57 (`carte_marine.gd`, à 52 px du bas) et la cote de latitude du bord gauche
    juste au-dessus de l'échelle graphique ;
  - le cartouche du Nord (`poste/carte_2d.gd`) cache la cote de latitude la plus haute ;
  - la liste des modèles coupe un nom long (« Blandine Delmas (conteneurs_blandine… »), comme toute liste déroulante.
  Corriger les deux premiers est un choix de mise en page (légende plus haute, qui cache de la carte, ou cotes
  sautées sous les incrustations) : à décider, hors de cette tâche.

## Reste à essayer par ETDEL

Sur le poste instructeur exporté (après reconstruction du dossier d'essai), avec son clavier : Ctrl − deux fois
(80 %), fermer et rouvrir le poste (80 % gardé), Ctrl 0 (retour à 100 %) ; lisibilité à 80 % et 75 % sur ses écrans.
Les appuis de l'essai sont simulés, pas tapés sur un vrai clavier.

## Références

### Documents utilisés
- `.claude/taches/instructeur_echelle_texte.md` (tâche).
- `Phileas/socle/echelle_texte.gd`, `Phileas/socle/reglages_locaux.gd`, `Phileas/entrees/touches.gd`,
  `Phileas/poste/poste.gd` (`appliquer_echelle`, actions `texte_*`), `Phileas/instructeur/instructeur.gd`.
- `.claude/taches/journal/plein_ecran_place_instructeur.md` (méthode de l'essai réel).

### Documents utiles
- `docs/50_postes.md` § 10.2 (station instructeur), § 12 (clavier, échelle du texte en cabine).
- `docs/00_cadre.md` § 4.7 (conventions).

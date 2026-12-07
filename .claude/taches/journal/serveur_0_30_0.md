# Rapport — serveur et protocole 0.30.0 (Instructeur et cabines), raccord Phileas

Reprise après l'arrêt de 11 h 56. Inventaire fait sur `git diff` des deux dépôts : les points 1 à 11 étaient faits
par la première exécution (serveur, protocole, trames, Phileas, tests `tests/serveur/test_instructeur_cabines.py`),
sans rapport ni vérification complète. Restait le point 12 (orientation des écrans), relu et vérifié ici avec le
reste. Aucun commit. Rien touché dans `physique/`, `tests/physique/`, `tests/propulsion/`, `poste/vue3d/`,
`socle/geo.gd`.

## Point par point

| # | Exigence | État | Où |
|---|---|---|---|
| 1 | Regard des vues au poste instructeur | Fait (1re exécution) : `vue` relayé aussi aux sessions instructeur, complet (champs null repris), dernier regard de chaque navire envoyé au poste qui arrive ; Phileas : `regards_vues.gd` branché sur `vue_recue` | `reseau.py` (`_vue`, `_regards`) |
| 2 | Suppression d'un scénario enregistré | Fait (1re) : `scenario` action `supprimer`, refus pour la bibliothèque ; bouton « Supprimer » avec confirmation au poste | `protocole.py`, `salle.py` (`Salle.supprimer`), `reseau.py`, `protocole.gd`, `instructeur.gd` |
| 3 | Renommer, supprimer une cabine | Fait (1re) : actions `renommer_cabine`, `supprimer_cabine` (figées monde chargé), la préparation suit ; boutons au configurateur. Ajout de cette reprise : un poste ouvert sur un serveur sans « Cabine 1 » (renommée ou supprimée) choisit la première cabine existante au lieu d'un plan vide | `cabines.py`, `reseau.py`, `configurateur.gd` |
| 4 | Plusieurs écrans en une fenêtre | Fait (1re) : `places[].ecrans` (écrans de Windows du même PC, refus d'un écran couvert deux fois), `affectation.ecrans` ; Phileas étend sa fenêtre sans bordure au rectangle des écrans (`_couvrir_ecrans`) et réannonce sa taille ; champ « Écrans joints » au configurateur (numéros affichés à partir de 1) | `cabines.py`, `poste.gd`, `configurateur.gd`, `modele_cabine.gd` |
| 5 | Taille de la fenêtre ; taille physique à la main | Fait (1re) : `ecran.fenetre_largeur/hauteur`, repris dans `cabines.ecrans[]` et affiché (« fenêtre 3840×1080 »). Taille physique : Windows ne la donne pas de façon sûre (Godot ne lit que les ppp logiques) ; la saisie à la main est la taille de l'image de la place (largeur, hauteur en m) | `cabines.py`, `ecran_configuration.gd`, `modele_cabine.gd` |
| 6 | Une sortie son par cabine | Fait (1re) : `places[].son` (une seule par cabine, sinon refus), `affectation.son` (défaut : première vue 3D, vue + conning, conning, signaux) ; Phileas coupe le bus des autres fenêtres | `cabines.py` (`rang_son`), `poste.gd` |
| 7 | Interrupteur par appareil, onglet et copie | Fait (1re) : `afficheur.copie` (« appareil@fenêtre »), tenu par navire et par copie, journalisé et rejoué ; publié `instruments.navire.afficheurs_allumes` | `monde.py`, `publication.py`, `flux.py`, `appareil.gd`, `instrument_openbridge.gd`, `conning_onglets.gd` |
| 8 | Éteints à la création, rien gardé | Fait (1re) : toutes les copies éteintes au départ de chaque exercice (rien n'est gardé côté serveur d'un exercice à l'autre) | idem 7 |
| 9 | Navire invalide ne bloque pas la préparation | Fait (1re) : navire gardé avec `motif`, non construit, reste accepté ; motif affiché au poste ; un point de trafic refusé n'ajoute rien | `salle.py`, `reseau.py`, `instructeur.gd` |
| 10 | Efforts plus souvent en labo | Fait (1re) : message `efforts` toutes les `PERIODE_EFFORTS` = 0,5 s d'horloge (cadence de publication, pas de simulation), en labo seulement, aux destinataires des champs ; courbes branchées | `publication_champs.py`, `reseau.py`, `panneau_environnement.gd` |
| 11 | Numéro d'écran aligné | Fait (1re) : configurateur et écran de configuration comptent à partir de 1 ; le protocole et `--ecran` gardent le rang Godot (0 : le premier) | `modele_cabine.gd` |
| 12 | Orientation de chaque écran | **Fait ici.** `places[].portrait` et `affectation.portrait` (booléens, défaut faux). Configurateur : « Sens » Paysage/Portrait ; changer de sens permute largeur et hauteur de l'image (écran tourné d'un quart de tour) ; si Windows annonce l'autre sens, la place le dit (« Windows le donne en paysage : le régler de même »). Phileas sous Windows : l'image est tournée par Windows, la fenêtre signale un écart dans son journal. Android : sens automatique, celui qui montre l'appareil ou l'onglet le plus grand (`Android.orienter`, appelé au choix de l'onglet ; FE-700 560 × 400 → paysage), capteur pour une mosaïque | `protocole.py`, `cabines.py` (et TOML des configurations), `PROTOCOLE_RESEAU.md`, `affectation_ecrans_joints.json` (+5 trames : `lu` complétés), `protocole.gd`, `configurateur.gd`, `modele_cabine.gd`, `poste.gd`, `socle/android.gd`, `conning_onglets.gd` |

## Choix faits sans ETDEL
- Point 12 sur PC : Phileas ne tourne pas l'écran (Godot ne sait pas le faire sous Windows ; changer le réglage
  d'affichage de Windows depuis Phileas serait intrusif) : c'est Windows qui le fait, comme sur un PC de passerelle ; le
  configurateur et le journal de la fenêtre signalent l'écart. Sur Android, le choix du configurateur est ignoré
  (automatique, décision du 11/11). Sens choisi au choix de l'onglet seulement (pas à chaque redisposition : pas de
  bascule en boucle).
- Configurations enregistrées « tout navire » (sans type) proposées aussi à une cabine dont le navire a un type ; elles
  n'apparaissaient qu'avec « tous les navires » coché (vu sur la capture).
- Commentaires périmés corrigés en passant : « pilote:source … ou afficheur éteint » (contraire au § 6.5 et à
  `pilote.py`) dans `protocole.py` et `protocole.gd` ; lecture des afficheurs dans `protocole.gd`.

## Protocole
`PROTOCOLE` reste 1. Ajouts compatibles, sauf un, signalé dans `PROTOCOLE_RESEAU.md` (ligne 0.30.0) :
**`instruments.navire.afficheurs_eteints` est remplacé par `afficheurs_allumes`** (un poste antérieur lirait tout
allumé). `portrait` ajouté à la ligne 0.30.0, aux tables des places et de `affectation`.

## Vérifications
- `pytest tests -q` (lents compris) : 2 292 réussis, 4 xfail, **16 échecs, tous dans `tests/propulsion/`**
  (`test_drapeau_reembrayage.py`, `test_helices_pas_variable.py`, `test_machine.py`) : travail en cours de l'agent
  propulsion, non touché. `tests/serveur` et `tests/noyau` (dont la lecture des trames par GDScript) : tout passe.
  Tests ajoutés : `portrait` relayé dans l'affectation ; écrans joints, son et sens gardés par le TOML d'une
  configuration.
- Serveur réel sur ports libres (scénario `essai_eflexer_petits_fonds`, enregistrements dans le dossier temporaire),
  afficheurs par copie et regard envoyés : session enregistrée, `pytheas.outils.rejouer` : « IDENTIQUE au bit près »
  (113 lignes, pas 0 à 5 591).
- `godot --headless --path Phileas --import` : 0 erreur (avant et après mes changements).
- Phileas sans écran contre ce serveur : poste instructeur, `conning`, `fe700`, `rd50`, `vue3d`, `fe700,conning`,
  écran en configuration ; puis `--labo` : instructeur et conning ; tous 0 « SCRIPT ERROR », bilans connectés.
- Script GDScript temporaire : `ecart_sens`, `sens_pour`, permutation largeur/hauteur au passage en portrait, choix de
  la première cabine quand « Cabine 1 » n'existe pas : bons.
- Captures (fenêtre qui se ferme seule), regardées : `captures/instructeur_0_30_0/serveur_exercice.png` (bouton
  Supprimer du scénario, cabine renommée suivie par le navire) et `serveur_cabines.png` (cabine « Passerelle A » choisie,
  fenêtre 3840 × 1080, écrans numérotés à partir de 1, configurations « tout navire » proposées).
- Non vu en capture : le panneau d'une place choisie (le « Sens » n'apparaît qu'au clic) ; vérifié par le script.

## Reste à essayer par ETDEL
- Fenêtre sur deux écrans physiques (« Écrans joints »), plein écran sans bordure, son d'une seule fenêtre.
- Écran tourné en portrait sous Windows : régler Windows, choisir « Portrait » au configurateur.
- Android sur un vrai appareil : bascule automatique (FE-700 en paysage sur téléphone) ; APK à refaire (JDK et SDK).
- Interrupteurs par copie : éteindre le FE-700 d'une fenêtre, l'onglet sondeur d'une autre reste allumé.
- Courbes d'efforts en labo à 2 Hz ; regard des vues 3D sur la carte de l'instructeur.

## Doutes
- `PERIODE_EFFORTS` se compte en s d'horloge : c'est une cadence de publication (réseau), pas une grandeur simulée.
- `--ecran N` (ligne de commande, `ecran_cabine.bat`) reste compté à partir de 0, l'affichage à partir de 1.

## Références
### Documents utilisés
- `docs/00_cadre.md`, `docs/50_postes.md` (§ 10.2, § 11.8, § 11.11, À faire 0.30.0, question 6),
  `docs/20_instruments.md` (§ 6.5) ; `.claude/taches/brief_corrections.md`, `.claude/taches/serveur_0_30_0.md`,
  `.claude/taches/journal/instructeur_0_30_0.md`.
- `pytheas/commun/PROTOCOLE_RESEAU.md`, `pytheas/commun/protocole.py`, `pytheas/serveur/cabines.py`, `reseau.py`,
  `Phileas/reseau/protocole.gd`, `Phileas/socle/android.gd`.
### Documents utiles
- Godot Engine — `DisplayServer.screen_set_orientation` (Android et iOS seulement), `Window`.
  https://docs.godotengine.org

<!-- ETDEL © 2026 — journal : défauts de l'ECDIS sur le monde manche, reproduction et diagnostic (27/11/2026) -->
# ECDIS sur `manche` : plantage, bips au départ, navire propre qui disparaît

Copie `chantiers\defauts_phileas` (branche `chantier/defauts_phileas`, 3f30e98), serveur Pytheas `main` (scénario `manche_eflexer_maquette.toml`), ports 47360/47361, hors écran. Sondes posées puis retirées (`git checkout` des deux fichiers sondés ; `git status` vide à la fin). Aucun correctif codé. Processus arrêtés après chaque passe (serveurs 24136, 24936, 26884, 5080, 25804, 27384, 2404, 24684, 28252, 23440, 5548, 27704, 23532, 23628).

Sorties brutes : `C:\Users\Etienne\AppData\Local\Temp\claude\c11eb42b794eada2\29825be8-c224-4d83-b02f-ac235f286e11\scratchpad\ecdis\` (`<passe>_{srv,ecdis}.{out,err}`, script `passe.ps1`).

## 1. Plantage (signal 11) — reproduit, cause trouvée

**Passes** (ECDIS seul ; la configuration vue3d + radar n'a pas été nécessaire) :

| Passe | Variante | Sortie |
|---|---|---|
| s1, s2, s3 | code tel quel, `manche` | 3 plantages : s2 en cours de séance (pile ci-dessous), s1 et s3 à la sortie (code 0xC0000005, stderr vide : gestionnaire de plantage déjà retiré) |
| h1, s4 | tel quel + sondes UDP qui interrogent la socket | 0/2 (sondes qui changent la lecture de la file) |
| a1, a2, a3, b1 | **sans cartes S-57**, arrêt artificiel de 7 s après l'établissement de la séance | 3/4 plantages, même pile que s2 |
| n1 à n4, d1 | idem (d1 : `manche` avec cartes, 120 s) + nouvelle `PacketPeerUDP` à chaque ouverture | 0/5 |

**Preuve** (`s2_ecdis.err`, `a1_ecdis.err`, `a3_ecdis.err`, mêmes adresses natives `main+3a4f384`, `main+3a4f414`) :
```
CrashHandlerException: Program crashed with signal 11
GDScript backtrace (most recent call first):
    [0] _lire_udp (res://reseau/client_pytheas.gd:1310)      # var paquet := _udp.get_packet()
    [1] _suivre_session (res://reseau/client_pytheas.gd:978)
    [2] _process (res://reseau/client_pytheas.gd:876)
```
Suite d'événements, identique à chaque plantage (`b1_ecdis.err`) :
```
SONDE attente 7 s
SONDE udp t=9.88 plafond de 256 datagrammes atteint     # _lire_udp s'arrête à DATAGRAMMES_MAX, il en reste en file
SONDE udp t=9.89 fermeture, lies=true                    # _perte -> _fermer -> _udp.close() sur la file non vidée
SONDE udp t=9.92 ouverture                               # _ouvrir_udp : close() puis bind() du MÊME objet
(plantage dans get_packet 3 à 4 s plus tard ; serveur : « connexion perdue (ConnectionResetError) »)
```
**Déclencheur** : l'arrêt de la boucle d'images de plus de 5 s. Sur `manche`, la lecture des 36 cellules S-57 (63 Mo de JSON) se fait en une fois dans le fil principal : `_preparer_paquet` lit tous les fichiers (`FileAccess.get_file_as_bytes`, `reseau/client_pytheas.gd` 1138-1140) et les 36 `_livrer_fichier` différés font `JSON.parse_string` et `carte_s57_recue` dans la même image (1239-1247). Mesuré : 7 à 15 s sans image (s1 : t = 3,7 → 18,3 s). Le serveur, sans abonnement UDP pendant 5 s, coupe la séance (`abonnement UDP expiré … session coupée`, toutes les passes). À la reprise, ~70 datagrammes/s × 7-15 s attendent : la lecture plafonne à 256, puis la séance TCP est vue fermée.

**Cause à la racine** : `reseau/client_pytheas.gd` réutilise le même `PacketPeerUDP` (`var _udp`, ligne 215) : `_fermer` (1394) puis `_ouvrir_udp` (1284) font `close()` et `bind()` alors que sa file interne contient encore des datagrammes lus du système et non pris. La corruption est détectée plus tard dans `get_packet()` (en séance) ou à la destruction (sortie). Le mécanisme exact dans le moteur (file circulaire de `PacketPeerUDP` non remise à zéro par `close()`) n'est **pas vérifié sur la source de Godot** ; il est établi par l'expérience : même scénario, objet neuf à chaque ouverture, 0 plantage sur 5 (contre 6 sur 7 sans).

**Plus petit correctif proposé** (deux parties, la première suffit au plantage) :
1. `reseau/client_pytheas.gd`, `_ouvrir_udp` (1284) et `_fermer` (1394) : après `_udp.close()`, `_udp = PacketPeerUDP.new()` (jamais de `bind` sur un objet fermé). Vérifié en sonde (n1-n4, d1).
2. Arrêt de 7 à 15 s au chargement des cartes de `manche` (coupe la séance, fait sonner et disparaître le navire, voir 2 et 3) : livrer les cartes S-57 une par image (file de `_livrer_fichier` vidée d'un fichier par `_process`) au lieu de 36 `call_deferred` dans la même image, et lire le fichier au moment de la livraison, pas dans `_preparer_paquet`. Non essayé.

## 2. « ECDIS buzzer : 3 bips (Alarm) » au départ — reproduit, déclenchement réel

**Alarme** : `crossing_safety_contour` (« Crossing Safety Contour », Alarm), détail `Dredged area, XX5LEHAV`, levée par `poste/ecdis/veille_ecdis.gd` 146-160 (coque Lpp × B sur la position GPS dans une zone plus faible que le Safety Contour) et 220-221.
**Valeurs** (sonde, toutes les passes) : Safety Contour réglé 30,0 m (`DEFAUTS_PROFONDEURS`, `poste/ecdis/ecran_ecdis.gd` 106 ; `ecdis.cfg` de l'utilisateur : `profondeur_securite=30.0`) ; navire dans le chenal d'accès, DRGARE « Chenal d'accès et chenal de Port 2000 » DRVAL1 = 15,1 m (`Pytheas\monde\manche\carte\rendu_s57\XX5LEHAV.json`). 15,1 < 30 : alarme vraie.
**Cadence** : ce ne sont pas trois alarmes, c'est une seule Alarm non acquittée qui sonne trois bips toutes les 8,5 s (`alertes_ecdis.gd` 34, 370-388) : 7 motifs en 60 s (s1). L'alarme est levée dès la fin du chargement des cartes, disparaît à la coupure de séance (`nouvelle_session` → `oublier_entrees`), puis revient : un motif de plus.
**Réalisme** : c'est ce que ferait un ECDIS réel resté au Safety Contour par défaut de 30 m dans un chenal dragué à 15 m. Le cas est déjà la question ouverte 41 de `docs/20_instruments.md` (défaut : 30 m, réglé à bord). Pas un faux déclenchement. Si l'on veut un départ silencieux, cela relève du scénario ou de la préparation de la cabine (Safety Contour réglé au tirant d'eau), pas du code de l'alarme.
**Constat annexe** : `user://ecdis.cfg` (`%APPDATA%\Godot\app_userdata\Phileas\ecdis.cfg`, daté du 15/11/2026) garde `dangers_nm=0.0` : Look-Ahead nul, donc « Minimal Safety Region » (Caution) permanente et **Chart Dangers jamais cherché** (`veille_ecdis.gd` 101-102, 205). Réglage probablement écrit par un essai lancé sans `--sans-reglages` ; rien à corriger dans le code, fichier à remettre en état par ETDEL ou à ignorer dans les essais.

## 3. Navire propre qui disparaît — reproduit à la reconnexion seulement

Sonde à chaque image sur `_pose`, `_propre`, `_hors_ligne`, `_carte_tenue`, `_libre`, `auto`, échelle, navire dans la zone de carte (passe d1, 120 s, `manche`, extrait de `d1_ecdis.out`) :
```
t=15.88 pose=true  propre=true  hors_ligne=true   a_l_ecran=true    # séance coupée : orange, dernière place (normal)
t=15.98 pose=false propre=false hors_ligne=false  a_l_ecran=false   # nouvelle séance : navire effacé
t=16.71 pose=true  propre=true  hors_ligne=false  a_l_ecran=true    # premier GPS reçu
```
Aucune autre disparition en 120 s (échelle 1:50 000 fixe : `auto=false` gardé dans `ecdis.cfg`, pas de recentrage ni de changement de cellule exercé ; zoom, glissé et AUTO non essayés hors écran).
**Cause** : `poste/ecdis/ecran_ecdis.gd` `nouvelle_session()` (723-748) met `_pose` et `_propre` à `null`, et `_dessiner_dessus` (2708) ne dessine le navire que si les deux sont connus ; il reste absent jusqu'à la première position de la nouvelle séance (0,7 s ici, plus si la reconnexion tarde : `DELAI_RECONNEXION` 2 s + présentation). Sur `manche`, cette reconnexion arrive à chaque lancement à cause de l'arrêt du point 1.2.
**Correctif proposé** : supprimer la coupure (point 1.2). En plus, dans `nouvelle_session()`, garder `_pose` (dessiné orange comme hors ligne, `_hors_ligne = true`) jusqu'au premier état de la séance au lieu de l'effacer. Autres causes possibles non exercées : `_propre` remis à `null` quand un état arrive sans position (`recevoir_etat`, 646-654) et TM limits coupées par Pan (`_libre`, navire hors écran voulu).

## Références
Documents utilisés :
- `.claude\taches\defauts_ecdis_manche.md` (mandat) ; `.claude\taches\journal\phileas_trafic_fluide.md` l. 93-120 ; `.claude\taches\journal\essai_exe_manche.md` (essai 4b).
- `docs\20_instruments.md` (l. 175, questions 37, 41, 53).
- Code : `reseau\client_pytheas.gd`, `poste\ecdis\ecran_ecdis.gd`, `alertes_ecdis.gd`, `veille_ecdis.gd`, `capteurs_ecdis.gd`, `poste\poste.gd`.
- Rendu `Pytheas\monde\manche\carte\rendu_s57\XX5LEHAV.json` ; `%APPDATA%\Godot\app_userdata\Phileas\ecdis.cfg`.
Documents utiles :
- Documentation de Godot 4.7, `PacketPeerUDP` (close, bind, get_packet) ; source `core/io/packet_peer_udp.cpp` pour confirmer le mécanisme moteur.
- Notice VisionMaster FT ECDIS-E 65934012 rév. B, ch. 7 (alertes, buzzer) ; `docs\recherches\ecdis_visionmaster_ft.md`.

## Correctif (27/11/2026) : partiel, arrêté sur une limite du mandat
Fichier changé : `reseau/client_pytheas.gd` (client partagé par tous les rôles), `git diff --stat` : 1 fichier, +27 −11, non commité.
1. Objet `PacketPeerUDP.new()` après `close()` dans `_ouvrir_udp` et `_fermer`.
2. File `_file_livraison` vidée d'un fichier par `_process` : `_preparer_paquet` n'empile plus que (zone, empreinte, fichier) ; nouvelle `_obtenir_fichier` (empreinte, lecture locale ou demande au serveur, livraison).
**Mesures** (ECDIS seul, `manche`, `--sans-reglages`) : passes c1-c4, e1-e3 (trois de 120 s) : aucun « signal 11 » en séance, mais e1 s'est terminée sur un code 0xC0000005 (sortie, stderr vide) ; e2 et e3 : code 0. Coupures de séance : 11 à 12 par passe de 120 s, **inchangées**. Plus longue image : 2,5 s au 1er fichier jusqu'à 5 s ensuite (avant : 7 à 15 s d'un bloc). Mesure par fichier : lecture et analyse JSON de 10 à 110 ms (jusqu'à 13,5 Mo), `ajouter_rendu` de 26 à 317 ms ; le reste de chaque image (1 à 5 s, croissant avec le nombre de cellules) n'est pas dans le client : probablement le tracé ou l'indexation de la carte S-57 de l'ECDIS après chaque cellule (`socle/carte_s57`, `ecran_ecdis.gd`), non localisé. Temps lancement → dernière cellule : non obtenu (les cellules sont relues à chaque séance coupée, 27 lectures en 120 s).
**Non fait** : 5 passes complètes, passes vue3d + radar, reconnexion forcée (vue3d). Sondes retirées.

### Correctif, suite (27/11/2026) : coût par cellule localisé et corrigé
**Cause des 1 à 5 s par image** (sondes, retirées) : `veille_ecdis.index()` refaisait `Dangers.index` sur toutes les cellules reçues à chaque nouvelle cellule (une cellule : jusqu'à ~1 s en tout 36 cellules : 7,9 s d'un bloc), appelé à chaque état par `routes_ecdis.maj_etat` → `controler_dangers` ; en plus `carte_s57._draw` refaisait les aplats de toutes les cellules à chaque réception (~260 ms à 9 cellules, croissant).
**Changements** : `socle/carte_s57/carte_s57.gd` (aplats construits seulement pour les cellules qui n'en ont pas, `_preparer` ne force plus la refonte) ; `poste/ecdis/dangers_ecdis.gd` (`index` = `index_neuf` + `index_pas`, une cellule par appel, résultat identique) ; `poste/ecdis/veille_ecdis.gd` (index bâti une cellule par image, après 1 s sans nouvelle cellule, l'ancien servi entre-temps).
**Mesures** : cartes toutes lues 36/36 ; lancement → dernière cellule 7,7 à 11 s (passes h1-h3, h1 4,2→10,9 s) ; plus longue image après le démarrage 0,74 à 0,8 s (h1, h2), mais 2,2 à 5 s dans h3-h5 et t2 alors que d'autres Godot et Python tournaient sur la machine (h4 : première cellule à 23 s) ; une image isolée de 1,6 s sur XX3LBERK.json (13,5 Mo : lecture 0,11 s, `ajouter_rendu` 0,32 s, `_preparer` 0,34 s, reste non ventilé). Coupures de séance : 0 sur h1-h4 et t1, 1 sur h5, 2 sur t2 (3 rôles) ; avant 11 à 12 par passe.
**Passes** : 5 ECDIS de 120 s (h1-h5), 2 ECDIS + vue3d + radar (t1, t2) : aucun « signal 11 » en séance. Plantage de sortie 0xC0000005 : e1 et h5 (2 sur 12 passes ECDIS), sans pile (stderr vide malgré `--verbose`), non corrigé. Reconnexion forcée (serveur arrêté 30 s puis relancé 8 s plus tard) : ECDIS et vue3d, sortie code 0, aucun plantage.
**Non réglé** : charge machine (autres sessions) fait varier la plus longue image ; XX3LBERK.json à 1,6 s ; plantage de sortie.

## Plantage de sortie (0xC0000005) — diagnostic (27/11/2026, rien corrigé)
Copie `chantiers\defauts_phileas` (937226f), `--sans-reglages`, `--quitter-apres 30`, console Godot 4.7.2 headless, serveur ports 47360/47361 ; sondes retirées, `git status` vide.

**1. Même chemin que la fermeture de la fenêtre** : oui. `--quitter-apres` → `poste.gd` `_quitter(true)` (l. 600) ; fermeture → `_notification(NOTIFICATION_WM_CLOSE_REQUEST)` → `_quitter(false)` (l. 818-820) ; ensuite le même `get_tree().quit(0)` et le même démontage de l'arbre. Le défaut touche donc ETDEL à chaque fermeture de l'ECDIS sur `manche` (silencieux : rien sur stderr). Les `_exit_tree` (réglages des appareils) passent avant le plantage : rien de perdu.

**2. Taux** (passes de 30 s)
| Configuration | Plantages |
|---|---|
| ECDIS, `manche` (Safety Contour Alarm active, buzzer qui sonne) | 3/7 (m) + 1/6 (s, `--verbose`) = 4/13 |
| ECDIS, `manche`, buzzer de l'ECDIS rendu muet (sonde `alertes_ecdis.gd` 137 `_sons.actif = false`) | 0/16 (q, r) |
| ECDIS, zone `essai` (aucune alarme, aucun bip) | 0/6 |
| ECDIS sans serveur (connexion qui échoue) | 0/6 |
| vue3d, `manche` | 0/6 |
| conning, `manche` (buzzer du conning en marche à la sortie) | 0/6 |
Nécessaire au plantage : le buzzer de l'ECDIS (`BuzzerEcdis`, `sons.gd`) en train de jouer quand on quitte. Ni la zone, ni les 36 cellules S-57, ni le réseau.

**3. Jusqu'où va la sortie** (sondes `print` dans `_quitter`, `_notification` du poste, `sons._exit_tree`, PREDELETE du client) : `_quitter` complet → `_exit_tree` de `Sons` puis de `BuzzerEcdis` (qui ne s'arrête qu'ici) → EXIT_TREE puis PREDELETE du poste → plantage pendant la libération des enfants du poste (Godot les libère du dernier au premier), avant celle du `Client` (premier enfant, s2). En passes saines : client libéré, puis fin XR du moteur. Une sonde qui libérait chaque nœud à la main avec un `print` (1 720 nœuds, démontage ralenti) a supprimé le plantage (0/8) : course avec un autre fil, pas un nœud défaillant.
**Cause probable** : `poste/ecdis/alertes_ecdis.gd` 135-138 crée un `Sons` (AudioStreamPlayer + AudioStreamGenerator) qui n'est arrêté que dans `sons.gd` `_exit_tree` (l. 62, `stop()`), puis libéré dans la même passe de démontage, alors que le fil de mixage de l'AudioServer finit encore la lecture (fondu de fin) de ce générateur : lecture d'un générateur libéré. Le buzzer du conning ne plante pas parce que `_quitter` l'arrête une image plus tôt (`_sons.arreter()`, l. 1647). Mécanisme moteur (lecture du générateur depuis sa lecture en cours après libération) non vérifié dans le source de Godot (pas de téléchargement) ; corrélation forte (4/13 contre 0/16 sur le même cas, p ≈ 0,003 à taux égal).
Exclus : `WorkerThreadPool` de `carte_tuiles.gd` (aucune carte en tuiles sur `manche`), `Thread` de `video_radar.gd` (pas de radar), réseau UDP/TCP (sans serveur : 0/6 ; client libéré après le point de plantage), `call_deferred` en attente (aucune image après `quit`).

**4. Correctif proposé** (non codé) : arrêter tous les sons avant le démontage et laisser au mixeur le temps de lâcher les lectures.
- `poste/conning/sons.gd` `_ready` : `add_to_group("sons")`.
- `poste/poste.gd` `_quitter` (l. 1645-1648) : remplacer `_sons.arreter()` par `get_tree().call_group("sons", "arreter")`, puis attendre avant `get_tree().quit(0)` quelques tampons audio (`await get_tree().create_timer(0.1).timeout`, ESTIME : deux tampons de mixage) ; `_quitte` empêche déjà une double sortie. Vérification : 16 passes ECDIS `manche` sans plantage, buzzer actif.

### Correctif du plantage de sortie, essai (27/11/2026) : insuffisant, non commité
Changements (accord de l'agent principal, sans attente) : `poste/conning/sons.gd` `_ready` : `add_to_group("sons")` ; `poste/poste.gd` `_quitter` : `get_tree().call_group("sons", "arreter")` à la place de `_sons.arreter()` (`arreter()` existe, sans argument). `git diff --stat` : 2 fichiers, +4 −1.
Mesures (`manche`, 30 s, buzzer de l'ECDIS actif : 1 à 3 motifs « 3 bips (Alarm) » par passe) : ECDIS **1/16 en 0xC0000005** (passe f4, stderr vide) ; conning 0/3 (buzzer en marche à la sortie).
Lecture : le taux baisse (4/13 avant, 1/16 après ; 0/16 buzzer muet) mais arrêter le lecteur dans l'image du `quit` ne suffit pas : la lecture en fondu de fin du générateur peut encore courir quand le démontage libère le lecteur. Arrêté là, sans ajouter d'attente, sur consigne : décision à l'agent principal (attente de quelques tampons avant `quit`, ou lecteur et générateur gardés jusqu'à la fin du moteur).

### Correctif du plantage de sortie, attente du mixeur (27/11/2026) : 0 plantage, non commité
Ajout dans `poste/poste.gd` `_quitter`, après `call_group("sons", "arreter")` et avant `quit(0)` : `get_tree().paused = true` (sans quoi `_process` du poste remet `_sons.bip` et l'ECDIS rejoue ses bips pendant l'attente) puis `await get_tree().create_timer(AudioServer.get_time_to_next_mix() + AudioServer.get_output_latency(), true, false, true).timeout`. `_quitter` devient une coroutine : appelants `_process` (l. 600, `--quitter-apres`) et `_notification(NOTIFICATION_WM_CLOSE_REQUEST)` (l. 819) n'attendent aucun retour ; `_quitte` garde du double appel ; `auto_accept_quit = false` (l. 402) : la fermeture de la fenêtre passe bien par là.
Mesures (`manche`, 30 s, buzzer de l'ECDIS actif, 2 à 3 motifs par passe) : ECDIS **0/16**, conning 0/3, bilan écrit. Taux : 4/13 (sans correctif), 1/16 (groupe seul), 0/16 (groupe + attente).

## Relecture (27/11/2026)
- `carte_s57.gd` : marqueur `aplats_faits` (posé par `_construire_aplats`) remplace le test `aplats == null` dans `_draw` ; une cellule sans aplat n'est plus reconstruite ni ne force `_a_refaire`. +4/-1 lignes.
- `decor_tuiles.gd` (`_recolter`) : racine nulle, l'entrée `_en_lecture[chemin]` du remarquable est retirée. +2 lignes.
- Mesure (sonde retirée), ECDIS 60 s sur `manche`, fenêtre ouverte : aucune des 36 cellules n'est sans aplat (la seule vue sans aplat à chaque échantillon est la dernière reçue, pas encore construite). Rendus complets de la couche : avant 34 sur 37 dessins, après 35 sur 38, tous pendant la charge (cellules nouvelles), puis 0 par seconde dans les deux cas : la correction est sans effet mesurable sur `manche` (défaut latent).
- Vue3d `--passerelle` 60 s : aucune erreur de script, erreurs=0 au bilan. Rien commité.

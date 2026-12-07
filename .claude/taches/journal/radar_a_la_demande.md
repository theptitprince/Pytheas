<!-- ETDEL © 2026 — rapport : radar du serveur démarré à la demande d'une fenêtre radar, étape 1 (capteurs) (J20, 0.39.0) -->
# Radar à la demande, étape 1 : rapport

Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar` (branche `chantier/radar`, sur 8f1ef1f). Rien n'est commité. Contrôles avec Phileas du chantier `radar_phileas` (fb37891, non modifié).

## Ce qui est fait
- **Un radar par fenêtre radar** (`reseau.py`) :
  - le `ServeurRadar` de la fenêtre est créé au premier message `radar` qui laisse les réglages en émission ; il est rattaché à la session (`_Session.radar`) : navire de la cabine, adresse de la session TCP (`peername`), `port_video` ;
  - il est arrêté à la fermeture de la session, au changement de navire par le message `cabine` et au changement de navire par `diffuser_salle` (`_arreter_radar`) ;
  - en STBY, rien n'est calculé (déjà le cas) et le processus reste ouvert.
- **Réglages gardés en veille** : `_Session.reglages_radar` cumule les réglages reçus (départ `Reglages(emission=False)`) ; ils sont validés sur les émetteurs du navire (`antennes_du_navire` de sa fiche) et donnés au radar à sa création. Le refus « n'a pas de radar en service » a disparu. Au changement de navire, ils sont oubliés : la fenêtre renvoie les siens.
- **Sans blocage** :
  - `ServeurRadar` crée ses files dès sa construction ; `installer` et `commander` servent donc avant que le processus ne tourne ;
  - `demarrer` tourne dans un thread `radar-demarrage`, `arreter` dans un thread `radar-arret` ; un verrou et un drapeau évitent un démarrage après l'arrêt ;
  - `rappels_apres_pas` et `installations` sont modifiées par **copie à l'écriture** (nouvelle liste affectée, jamais modifiée en place) : le thread physique parcourt sans verrou la liste qu'il a lue. C'est noté dans `salle.py`.
  - À l'arrêt du serveur, `ServeurReseau.arreter` attend les threads d'arrêt des radars (`asyncio.to_thread`), pour que leurs bilans précèdent celui du serveur.
- **Port vidéo** : champ facultatif `port_video` (entier de 1 à 65535, `_port`) dans `protocole.py` ; absent : 47302 (`PORT_VIDEO_DEFAUT`). Il est décrit dans `PROTOCOLE_RESEAU.md`, avec un exemple valide (`exemples_protocole/radar.json`) et un invalide (`invalides/radar_port_video_zero.json`).
- **Options supprimées** : `--radar`, `--radar-video`, `--radar-reglages`, `_demarrer_radar`, `lire_reglages`, le fichier de réglages de `boucle_radar` et `salle.radar`. Aucun essai n'en dépendait dans le dépôt.
- **Journal** :
  - au démarrage, la ligne « radar de « propre » : TX A (…) …, TX B (…) … ; vidéo vers 127.0.0.1:47302 » (par `installer`) ;
  - à l'arrêt, une ligne par radar : « Radar de « propre » vers 127.0.0.1:47302 : … ».
- **Notice** `installation/NOTICE_RADAR.md` réécrite. Elle couvre :
  - Phileas Radar : on ouvre la fenêtre comme les autres, la vidéo démarre en TRANSMIT ;
  - les réglages par le réseau ;
  - le port UDP entrant à ouvrir dans le pare-feu du PC de la fenêtre ;
  - le coût par radar en émission (§ 6, chiffres ci-dessous) ;
  - les limites.
- **En-têtes de module** mis à jour : `capteurs/__init__.py`, `capteurs/radar/__init__.py`, `processus.py`, `__main__.py`.

## Résultats chiffrés
**Conditions** :
- serveur du chantier, `essai_radar_trafic.toml`, ports TCP 47320 et UDP 47321, `--sans-journaux --sans-nmea` ;
- fenêtres Phileas à `--position -6000,-6000`, fermées par `--quitter-apres` ;
- processus arrêtés seuls, aucun PID touché hors des miens.
- Le PC était chargé par d'autres travaux (processus Monde) pendant toutes les mesures.

| Contrôle | Résultat |
|---|---|
| Fenêtre en STBY, 12 s puis fermée | 0 processus radar, 0 rayon reçu |
| Passage en TX (fenêtre lancée avec `emission=1`) | processus créé ; première vidéo 0,26 s après le message (28,14 → 28,40 s) |
| Retour en STBY à 50,08 s (clic simulé sur la case) | 17 858 rayons envoyés par le processus = 17 858 reçus par la fenêtre (≈ 21,7 s × 820) : aucun rayon après la veille ; processus gardé (temps processeur 2,44 → 3,47 s, l'essentiel en émission) |
| Fermeture de la fenêtre | processus arrêté (absent 8 s après), bilan « Radar de « propre » vers 127.0.0.1:47302 » écrit |
| Réglages reçus en veille (session d'essai : STBY, TX B, 12 NM), puis émission seule | 0 rayon en veille ; puis 13 135 rayons, tous TX B, 12 NM, 1,2 µs |
| Deux radars sur le même navire : Phileas TX A 6 NM (47302) et session d'essai TX B 12 NM (47303), 120 s | deux vidéos distinctes : 106 086 rayons TX A 6 NM reçus par Phileas (= envoyés), 106 320 rayons TX B 12 NM reçus sur 47303, aucun mélange |
| Calcul moyen par lot (deux radars, 2 passages) | TX A 6 NM : 13,0 et 13,0 ms (71,6 et 64,7 au plus) ; TX B 12 NM : 15,6 et 15,3 ms (70,9 et 89,4 au plus) |
| Charge du processeur (deux radars, 82 à 83 s, 2 passages) | TX B : 15,4 et 15,8 % d'un cœur ; TX A : 13,2 et 13,5 % |
| Coût dans le thread physique | 2,8 à 6,2 µs par dépôt, tous les 5 pas |
| Retard max du thread physique (140 s, 2 passages) | sans radar 5,5 et 6,3 ms ; deux radars en émission 11,5 et 19,2 ms ; pas moyen 1,11 à 1,35 ms dans tous les cas |
| Retard max avec un radar (340 s) | 16,1 ms avant (`--radar`), 15,8 ms après |
| Arrêt du serveur, fenêtre en TX (25 s) | bilan du radar écrit 0,06 s après l'arrêt, avant celui du serveur ; plus aucun processus radar |
| ARPA, ligne droite, 6 NM, mêmes acquisitions (20 s), 330 s : avant (`--radar`, 8f1ef1f) / après | ferry 9,982 / 9,982 nd, route 270,50° ; chalutier 5,002 / 5,002 nd, route 359,98° ; écart nul sur les 53 relevés communs après 200 s |

- **ARPA** : rapport `phileas_radar_affichage_ccrp` : 10,04 et 4,99 nd, sans l'instant du relevé.
  - Ici, le ferry passe de 10,03 nd à 260 s à 9,98 nd à 330 s, et le chalutier reste entre 4,98 et 5,02 nd après 140 s.
  - Avant et après, dans les mêmes conditions, l'écart est de 0,000 nd. Le radar à la demande ne change donc rien à la vidéo.

## Non vérifié
- **Deuxième fenêtre Phileas sur le même PC** : pas encore possible, parce que la fenêtre n'envoie pas `port_video` (étape 2). Le deuxième radar a été tenu par une session TCP d'essai qui envoie le message `radar` et compte les rayons sur 47303. **À refaire après l'étape 2** avec deux fenêtres Phileas (47302, 47303).
- **Changement de navire de la cabine** (message `cabine`, ou attribution changée par l'instructeur) : le scénario n'a qu'un navire en cabine, donc l'arrêt du radar n'est vérifié que par lecture du code.
- **Fenêtre sur un autre PC et pare-feu** : non essayé (un seul PC).
- **Mesures** : deux passages pour les deux radars et le serveur sans radar, un seul pour les autres, sur un PC chargé par d'autres travaux ; le retard max varie beaucoup d'un passage à l'autre (11,5 puis 19,2 ms).
- **`verifier_protocole.gd`** : non relancé. `radar.json` a un `port_video` que Phileas ne lit pas avant l'étape 2.

## Choix faits
- **Validation des réglages en veille** : sur les émetteurs de la fiche du navire. Si la fiche est illisible, ce sont les émetteurs par défaut (TX A et TX B).
- **`port_video` seul** : un message sans aucun des six réglages reste refusé (`_au_moins_un` inchangé).
- **Port vidéo et adresse** : lus à la création du radar. Un `port_video` différent reçu ensuite est ignoré tant que le radar tourne.
- **Instantanés en STBY** : le thread physique continue de déposer un instantané tous les 5 pas (5 µs), et le processus les jette sans calcul. C'est le comportement d'avant.
- **Thread d'arrêt non démon** : la fin de l'interpréteur attend l'arrêt propre du processus, 15 s au plus.

## Pour l'agent principal
- **Scénarios d'essai** : `essai_radar_trafic.toml`, `essai_radar_manoeuvre_porteur.toml`, `essai_radar_manoeuvre_deux.toml` et `essai_radar_manoeuvre_cibles.toml` disent encore « Lancer le serveur avec --radar ferry_eflexer » dans leur description. Ces fichiers sont hors de mon périmètre.
- **Consignes** : `docs/20_instruments.md` § 6.3 à mettre à jour (radar par fenêtre, plus d'option `--radar`).
- **CLAUDE.md** : la liste des commandes ne cite pas `--radar`, rien à changer.

## Questions (avec leur défaut)
1. **Changement de `port_video` pendant que le radar tourne** : défaut, ignoré. L'autre choix est de redémarrer le radar vers le nouveau port.
2. **Dépôt d'instantanés en STBY** : défaut, gardé (5 µs tous les 5 pas). On pourrait le couper en veille, mais il faudrait alors tenir l'état d'émission côté serveur.
3. **Nombre de radars par serveur** : défaut, aucune limite (un par fenêtre radar). Une limite protégerait le thread physique d'un excès de fenêtres.
4. **Retard max avec des radars** : 16 ms avec un radar, avant comme après, et jusqu'à 19,2 ms avec deux radars, contre 6 ms sans radar. Le pas moyen ne bouge pas.
   - La cause probable est le partage du verrou global de Python dans le processus du serveur : thread d'envoi des instantanés et sérialisation des files `multiprocessing`. Ce n'est pas mesuré.
   - Défaut : laissé tel quel, car c'est sous le pas de 20 ms. À regarder (envoi groupé, ou instantanés passés par mémoire partagée) si un troisième radar ou l'accéléré le font dépasser.

## Étape 2 (interface)
Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas` (branche `chantier/radar`, sur fb37891). Rien n'est commité.

### Ce qui est fait
- `reseau/protocole.gd` :
  - `Protocole.radar` prend `port_video` (null par défaut) et l'écrit toujours dans le message ;
  - nouvelle lecture canonique du message `radar` (`forme_canonique`), qui n'existait pas côté Phileas. Elle suit Python : six réglages facultatifs (null par défaut), `accord` de 0 à 1, `port_video` entier de 1 à 65535 ou null, au moins un des six réglages (`port_video` seul est refusé) ;
  - en-tête et commentaire de `REGLAGES_RADAR` complétés.
- `poste/radar/ecran_radar.gd` : `_envoyer` passe `port_video` (le `--port-radar` de la fenêtre) dans chaque message `radar` ; une ligne ajoutée à l'en-tête.
- **Écart au périmètre** : `reseau/client_pytheas.gd` est aussi modifié (4 lignes). `envoyer_radar` y construit le message ; sans ce paramètre, la fenêtre ne pouvait passer son port qu'en appelant les membres privés du client. Il reçoit donc `port_video` (null par défaut) et le transmet à `Protocole.radar`. Le fichier est dans le périmètre de l'agent interface et le chantier ne sert qu'à cette tâche.

### Résultats
- Import Godot (`--headless --import`) : aucune erreur.
- `verifier_protocole.gd` (copie de `socle_phileas/outils`, exécutée depuis le dossier temporaire sur les exemples du chantier `radar`) : 196 trames valides relues à l'identique, dont `radar.json` ; 234 invalides refusées, dont `radar_port_video_zero.json` ; 0 faute.
- Lancement réel :
  - serveur du chantier `radar` sans option radar (TCP 47320, UDP 47321, `--sans-journaux --duree 150`) ;
  - deux fenêtres Phileas Radar (47302 en TX A à 6 NM, 47303 en TX B à 12 NM, `--radar-essai`) et une fenêtre conning, toutes à `--position -6000,-6000`, fermées par `--quitter-apres 120`.

| Contrôle | Fenêtre 47302, TX A 6 NM | Fenêtre 47303, TX B 12 NM |
|---|---|---|
| Démarrage du radar (journal du serveur) | « vidéo vers 127.0.0.1:47302 » à 13,56 s | « vidéo vers 127.0.0.1:47303 » à 13,78 s |
| Vidéo reçue par la fenêtre | 6,0 NM, 0,7 µs, TX A | 12,0 NM, 1,2 µs, TX B |
| Rayons envoyés / reçus | 97 813 / 97 813, 0 datagramme écarté | 105 963 / 105 963, 0 datagramme écarté |
| Calcul moyen par lot (au plus) | 14,0 ms (78,3) | 18,1 ms (88,2) |
| Bilan à la fermeture | écrit 0,12 s après la fermeture de la session | écrit 0,08 s après la fermeture de la session |

- Serveur, 150 s avec deux radars en émission pendant 120 s : retard max 6,5 ms, pas moyen 1 231 µs.
- Fenêtre conning : session ouverte, aucune erreur.
- Aucune erreur dans les trois journaux Phileas. Les processus (serveur, deux radars, trois fenêtres) étaient tous arrêtés à la fin.

### Non vérifié
- Une fenêtre radar sur un autre PC.
- Le changement de navire de la cabine.
- La charge du processeur par radar : pas mesurée dans ce passage.
- Le retard max : un seul passage (6,5 ms). Il est sous les 11,5 et 19,2 ms de l'étape 1 et varie beaucoup d'un passage à l'autre.
- `outils/verifier_protocole.gd` n'est pas dans ce chantier (outils non versionnés). La copie de `socle_phileas` a été employée telle quelle.

### Questions (avec leur défaut)
5. **`client_pytheas.gd` hors de la liste des fichiers** : défaut, modification gardée (paramètre transmis). L'autre choix serait d'appeler `_envoyer_avec_id` depuis l'écran radar.

## Références
### Documents utilisés
- Tâche `.claude/taches/radar_a_la_demande.md` ; `docs/00_cadre.md` ; `CLAUDE.md`.
- Étape 2 : `chantiers/radar/pytheas/commun/PROTOCOLE_RESEAU.md`, `protocole.py`, `exemples_protocole/radar.json` et `invalides/radar_port_video_zero.json` ; `chantiers/socle_phileas/outils/verifier_protocole.gd`.
- Rapports `journal/phileas_radar_affichage_ccrp.md`, `journal/phileas_radar_ccrp.md`, `journal/phileas_radar_arpa.md`.
- `pytheas/serveur/capteurs/radar/processus.py`, `pytheas/serveur/reseau.py`, `pytheas/serveur/salle.py`, `pytheas/commun/PROTOCOLE_RESEAU.md` ; `radar_phileas/poste/radar/ecran_radar.gd`, `arpa.gd`.

### Documents utiles
- `installation/NOTICE_RADAR.md` (chantier `radar`).
- Python, documentation de `multiprocessing` (contexte « spawn », `Queue`).

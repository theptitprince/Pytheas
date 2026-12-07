<!-- ETDEL © 2026 — tâche : radar du serveur démarré à la demande d'une fenêtre radar (J20, 0.39.0) -->
Tâche (agent capteurs, puis agent interface) : le serveur calcule le radar d'un navire dès qu'une fenêtre Phileas Radar connectée sur ce navire quitte la veille (STBY → TX), et envoie la vidéo à cette fenêtre. Plus d'option `--radar` au démarrage : la fenêtre radar s'ouvre et se configure comme Vue et Instruments (ETDEL, 15/11/2026). Tu tournes sans personne pour te répondre : ne pose aucune question, décide, note tes choix et toute question nouvelle avec son défaut dans le rapport.

## À lire d'abord
- `D:\CLAUDE_CODE\_SIMU\Pytheas\pytheas\serveur\capteurs\radar\processus.py` (`ServeurRadar` : `demarrer`, `installer`, `rappel`, `commander`, `arreter`), `pytheas/serveur/__main__.py` (`_demarrer_radar`), `pytheas/serveur/reseau.py` (`_radar`, fermeture des sessions), `pytheas/serveur/salle.py` (`radar`, `installations`, `rappels_apres_pas`), `installation/NOTICE_RADAR.md`, `pytheas/commun/PROTOCOLE_RESEAU.md` (message `radar`).
- Côté Phileas : `poste/radar/ecran_radar.gd` (`_envoyer`), `reseau/protocole.gd`, `poste/arguments.gd` (`--port-radar`).

## Ce qui est voulu
1. **Un radar par fenêtre radar** : chaque fenêtre a son émetteur (TX A ou TX B), son échelle et sa destination, comme deux radars réels sur une passerelle. Le `ServeurRadar` de la fenêtre est créé au premier message `radar` avec `emission = true`. Il est rattaché à la session : navire de la cabine, adresse IP de la session TCP, port vidéo annoncé par la fenêtre. Il est arrêté à la fermeture de la session et au changement de navire de la cabine. En STBY, aucun calcul (déjà le cas dans `calculer_lot`) ; le processus reste ouvert, pour un retour en TX immédiat.
2. **Port vidéo** : champ facultatif `port_video` du message `radar` (entier, 1 à 65535), envoyé par la fenêtre (`--port-radar`, défaut 47302). Absent : 47302. Il est décrit au protocole des deux côtés, avec un exemple valide et un invalide.
3. **Sans blocage** : ni la boucle asyncio ni le thread physique n'attendent le démarrage ou l'arrêt d'un processus radar (arrêt dans un thread à part). Les listes `rappels_apres_pas` et `installations` sont modifiées sans risque pendant que le thread physique les parcourt (copie à l'écriture ou verrou ; à noter).
4. **Options supprimées** : `--radar`, `--radar-video` et `--radar-reglages` disparaissent, avec `_demarrer_radar` et `lire_reglages` s'ils ne servent plus. Si un essai en dépend vraiment, garde-le et note pourquoi. `salle.radar` devient le radar de chaque session.
5. **Message `radar` d'une fenêtre sans radar en service** : les réglages reçus en STBY sont gardés et appliqués au démarrage. Il n'y a plus de refus « n'a pas de radar en service ».
6. **Bilan** : une ligne « Radar … » par radar à son arrêt, et la ligne de journal « radar de « nom » : … ; vidéo vers adresse:port » à son démarrage.
7. **Notice** : `installation/NOTICE_RADAR.md` remise à jour. Elle doit dire que Phileas Radar existe : on ouvre la fenêtre radar comme les autres et la vidéo démarre en TX. Elle traite des réglages par le réseau, de l'UDP entrant à ouvrir dans le pare-feu du PC de la fenêtre radar en réseau, et du coût par radar en émission.

## Étape 2 (agent interface, après l'étape 1)
La fenêtre radar envoie `port_video` (son `--port-radar`) dans chaque message `radar`. Lecture canonique dans `reseau/protocole.gd`. Rien d'autre ne change côté Phileas.

## Contrôles (chiffrés dans le rapport)
- Serveur lancé sans option radar (`python -m pytheas.serveur --scenario pytheas\banc_essais\scenarios\essai_radar_trafic.toml`, ports libres, pas 47300 et 47301 qu'occupe la session ECDIS). Fenêtre radar : aucun processus radar tant qu'elle est en STBY. En TX, vidéo reçue (rayons comptés côté fenêtre). Retour en STBY : plus de rayons, processus gardé. Fermeture : processus arrêté et bilan écrit.
- Deux fenêtres radar sur le même navire, sur le même PC (ports 47302 et 47303), en TX A à 6 milles et TX B à 12 milles : deux vidéos distinctes. Mesure le calcul moyen par lot et la charge du processeur de chacun.
- Retard maximal du thread physique (« retard max » du bilan du serveur) avec deux radars en émission, comparé à un serveur sans radar.
- Non-régression des chiffres de l'ARPA du rapport `journal/phileas_radar_affichage_ccrp.md` (ligne droite) à 0,05 nœud près, avec une fenêtre radar.
- Fenêtres hors de l'écran d'ETDEL (`--position -6000,-6000`) ; processus arrêtés par leur PID seulement ; ne jamais toucher aux serveurs de la session ECDIS.

## Périmètre d'écriture
- Étape 1, capteurs : chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar` (branche `chantier/radar`, égale à `main` 8f1ef1f) ; tu y écris `pytheas/serveur/capteurs/radar/`, `pytheas/serveur/__main__.py`, `reseau.py` et `salle.py` (parties radar seulement, autorisé par l'agent principal), `pytheas/commun/protocole.py` (champ `port_video`), `PROTOCOLE_RESEAU.md`, `exemples_protocole/` et `installation/NOTICE_RADAR.md`.
- Étape 2, interface : chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar_phileas` (branche `chantier/radar`, égale à `main` fb37891) ; `reseau/protocole.gd`, `poste/radar/ecran_radar.gd`.
- Ni `docs/`, ni d'autres fichiers.

## Règles
En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; valeurs sourcées ou `# ESTIME` ; `if __name__ == "__main__":` et `freeze_support()` gardés (Pytheas.exe figé) ; aucune mention de l'outil de développement ; aucun commit ; aucun téléchargement.

## Rapport
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\radar_a_la_demande.md`, rendu aussi en réponse, court : ce qui est fait ; résultats chiffrés ; ce qui n'est pas vérifié ; questions avec leur défaut.

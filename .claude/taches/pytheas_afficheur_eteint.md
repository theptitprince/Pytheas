<!-- ETDEL © 2026 — tâche : Pytheas, instrument éteint à son afficheur principal : plus de trame NMEA -->
Tâche (agent capteurs). Chantier Pytheas `D:\CLAUDE_CODE\_SIMU\chantiers\ecdis` (branche `chantier/ecdis`). Tu tournes sans personne pour te répondre : ne pose aucune question, décide, note tes choix.

**Essai d'ETDEL (15/11/2026)** : « l'ECDIS arrive à afficher les fonds avec le sondeur éteint ? » Oui : Pytheas envoie les trames du sondeur tant que l'instrument `sondeur` est « en service » (préparation, instructeur, pannes) ; l'interrupteur de l'afficheur (message `afficheur`, `reglages_cabines[navire]["afficheurs_allumes"]`, `monde.py` vers la l. 880, publié dans `instruments.navire.afficheurs_allumes`) n'éteint que l'écran. Sur un vrai navire, l'écho-sondeur éteint n'émet plus DPT/DBT : l'ECDIS met des tirets.

## Ce qui est voulu
1. Lis comment sont nommés les afficheurs (« instrument/copie », appareils FE-700, FA-170, GP-170…, copies sur d'autres écrans) et comment la publication NMEA choisit ce qu'elle émet (`publication.py`, flux, capteurs).
2. Règle (défaut retenu, à valider par ETDEL) : un instrument dont l'**unité principale** est éteinte n'émet plus aucune trame ; une copie ou un répétiteur éteint (afficheur secondaire) ne change rien. Définis ce qu'est l'unité principale de chaque instrument avec un afficheur (sondeur, GPS, AIS, anémomètre, loch, gyro, pilote…) d'après le code existant ; un instrument sans afficheur dans la cabine reste émis comme aujourd'hui. Si l'état « allumé » par défaut d'un afficheur jamais touché est déjà défini, garde-le.
3. Déterminisme (§ 4.8) : l'interrupteur est déjà journalisé au pas ; le rejeu doit redonner les mêmes trames.
4. N'éteins pas la vérité : la physique, le poste instructeur, le mode labo et la tout-en-un (vérité) ne changent pas.

## Vérification
Tests de `pytheas` existants qui touchent la publication et les capteurs (où qu'ils soient dans le chantier) réussis ; essai en serveur seul **sur un autre port que 47300** (ETDEL a un serveur lancé dessus ; n'arrête aucun processus que tu n'as pas lancé) : FE-700 éteint → plus de DPT/DBT reçu par une fenêtre `ecdis` ; rallumé → reçu de nouveau ; copie éteinte → reçu.

## Règles
En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; source citée ou `# ESTIME` ; aucune mention de l'outil de développement ; aucun commit ; aucun téléchargement. Ne touche pas `pytheas/serveur/reseau.py` (modifié par l'agent principal dans ce chantier) ni la physique ; un changement de protocole (`PROTOCOLE_RESEAU.md`, `protocole.py`) : propose-le dans le rapport, l'agent principal l'écrit.

## Rapport
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\pytheas_afficheur_eteint.md`, rendu aussi en réponse, court : fichiers, règle retenue instrument par instrument, vérifications, questions avec leur défaut.

<!-- ETDEL © 2026 — tâche : ECDIS, navire lissé entre deux positions et zoom continu à la molette (essai du 17/12/2026) -->
# ECDIS : navire lissé, zoom continu à la molette

Chantier `ecdis_lisse`, branche `chantier/ecdis_lisse`. Rapport : `.claude/taches/journal/essai_17_12_ecdis.md`.

## Retours et décisions d'ETDEL (17/12/2026)
- « Le radar et l'ECDIS font des sauts, ce n'est pas fluide. » Précisé : sur l'ECDIS, le navire seul saute, une fois par seconde. Décision : « lissé oui, comme sur un vrai ECDIS ».
- Radar : le saut peut venir du balayage, donc normal à petite échelle. Rien à coder au radar ; dire seulement au rapport ce que le journal et le code montrent.
- « Sur l'ECDIS, à la molette, le zoom n'est pas obligé de suivre les échelles. » Décision : zoom continu à la molette ; les boutons d'échelle gardent leurs paliers ; le radar reste par paliers. Écart voulu à l'appareil de référence.

## Faits connus
- La position GPS arrive à 1 Hz ; `docs/50_postes.md`, « À faire » 0.31.0 : « ECDIS : position GPS à 1 Hz lissée », jamais traité.
- Séance du 17/12 (`_SIMU_ESSAI\Pytheas\enregistrements\sessions\2026-12-17_185805_preparation`, à lire sans rien y écrire) : aucune anomalie au serveur, 29 images radar sautées sur 10 787.

## À faire
1. Navire propre de l'ECDIS lissé entre deux positions reçues. Règle 2 et règle 4 : l'ECDIS calcule lui-même, sur ce qu'il reçoit (position, route et vitesse fond, cap gyro, vitesse de giration), jamais sur la vérité ni avec un modèle physique. Estime depuis la dernière position reçue, recalée sans saut visible à la suivante ; le cap suit le gyro à sa cadence. Regarder d'abord ce que dit la notice de l'appareil de référence et le § 6.4 de `docs/20_instruments.md` (prédicteur) ; réemployer le calcul du prédicteur s'il convient. Dire au rapport la règle retenue et sa source.
2. Vecteur, prédicteur, trace passée et alarmes restent calculés sur les positions reçues : le lissage ne touche que le dessin du navire.
3. Molette : zoom continu ; l'échelle affichée est l'échelle réelle ; les boutons d'échelle ramènent aux paliers.
4. Mise à jour de `docs/20_instruments.md` (zoom à la molette : écart voulu, ETDEL, 17/12/2026 ; lissage) et retrait de l'entrée « position GPS à 1 Hz lissée » de l'« À faire » de `docs/50_postes.md`.

## Vérifications
- Essai automatique du lissage : positions à 1 Hz en route droite et en giration, dessin sans saut au recalage (écart borné, à chiffrer), navire immobile qui reste immobile.
- Contrôle réel sur `manche_ferry_215_maquette`, capture ou courte suite d'images dans `captures\essai_17_12\` (hors dépôt).
- Contrôles GDScript existants de l'ECDIS ; pas de suite complète.

## Hors périmètre
Le radar ; la carte du poste instructeur ; les autres défauts de l'ECDIS (`essai_exe_manche.md`).

## Règles
- Fichiers de l'ECDIS de Phileas seulement ; ni le protocole, ni le serveur. Fichiers d'autres chantiers en cours : `instructeur.gd`, `configurateur.gd`, `modele_cabine.gd`, `poste.gd`, `accueil.gd`.
- Commits sur la branche du chantier, identité `theptitprince` par variables d'environnement, sans mention de l'outil ; ni push ni fusion.
- Avant tout essai qui ouvre des ports réseau (lancement réel), demander le signal à l'orchestrateur.
- L'ordinateur s'éteint à 23 h le 17/12 : tout commité avant 22 h 45, avec un « État pour une reprise » en tête du rapport.

## Références
Documents utilisés : `docs/20_instruments.md` § 6.4 et § 6.7 ; `docs/50_postes.md`, « À faire » 0.31.0 ; `docs/00_cadre.md` § 2 (principes 2 et 4) ; fichiers de l'ECDIS dans `Phileas/` ; `.claude/taches/journal/essai_exe_manche.md`.
Documents utiles : `docs/90_organisation.md` § 14 ; `Pytheas/CHANGELOG.md`, section « En cours ».

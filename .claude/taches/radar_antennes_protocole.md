<!-- ETDEL © 2026 — tâche : position des antennes radar de chaque navire publiée aux clients (message navires) (J20, 0.39.0) -->
Tâche (agent capteurs) : publier aux clients, dans le message `navires`, la position des antennes radar (TX A, TX B) de chaque navire, pour que l'ARPA de Phileas Radar rapporte ses mesures au point de référence commun (CCRP, MSC.192(79) § 5.9), comme le réglage d'installation d'un vrai radar. Tu tournes sans personne pour te répondre : ne pose aucune question, décide, note tes choix et toute question nouvelle avec son défaut dans le rapport.

## Constat (rapport `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_radar_arpa_manoeuvres.md`)
Antenne de l'E-Flexer à 76 m sur l'avant de O, GPS en O (`capteurs/mesures.py` : antenne GNSS au point de référence). En giration, l'ARPA prend la vitesse du GPS pour celle de l'antenne : fausse vitesse des cibles d'environ r × 76 m (1,8 nœud sur une cible stoppée à la barre 35°).

## À lire d'abord
- `pytheas/serveur/capteurs/radar/antenne.py` (`antennes_du_navire` : `[[radars]]` ou positions ESTIME) ; `pytheas/serveur/commandes.py` (description des navires, vers la ligne 500) ; `pytheas/commun/protocole.py` (schéma du message `navires`, vers les lignes 1500–1560) ; `pytheas/commun/PROTOCOLE_RESEAU.md` (message `navires`) ; `pytheas/commun/exemples_protocole/navires*.json`.

## Ce qui est voulu
1. Champ `radars` de chaque navire du message `navires` : tableau, dans l'ordre TX A, TX B, de `{"bande": "X"|"S", "x": m, "y": m, "hauteur": m}` (repère navire depuis O, x avant, y tribord ; hauteur au-dessus de la flottaison au repos), tiré d'`antennes_du_navire` (même résultat que le processus radar, pour tout navire, avec ou sans `[[radars]]`). Facultatif dans le schéma (clients et serveurs anciens) ; un navire dont la fiche est illisible pour le radar : champ absent, signalé dans la console, jamais d'arrêt.
2. `protocole.py` (schéma), `PROTOCOLE_RESEAU.md` (message `navires`, champ décrit, renvoi à MSC.192(79) § 5.9) et au moins un exemple `exemples_protocole/navires*.json` mis à jour ; numéro de version du protocole inchangé si le champ est facultatif (sinon le noter).
3. Rien d'autre ne change : ni la vidéo, ni le calcul radar, ni la position GPS (toujours en O ; noter que l'antenne GNSS a sa propre position sur un vrai navire, question avec défaut).

## Contrôles (résultats dans le rapport)
- Message `navires` lu par un client de contrôle sur `essai_radar_trafic.toml` : `radars` du ferry E-Flexer (positions ESTIME) et des navires de trafic ; valeurs identiques à celles du processus radar.
- Essais du protocole : message valide avec et sans `radars` ; champ mal formé refusé.
- Le banc et les essais du protocole existants passent (lancer ceux qui portent sur `protocole.py` et `commandes.py`).

## Périmètre d'écriture
Chantier `D:\CLAUDE_CODE\_SIMU\chantiers\radar` (branche `chantier/radar`) : `pytheas/serveur/commandes.py` (description des navires seulement), `pytheas/serveur/capteurs/radar/` si besoin, et, pour le seul champ `radars` du message `navires`, `pytheas/commun/protocole.py`, `pytheas/commun/PROTOCOLE_RESEAU.md`, `pytheas/commun/exemples_protocole/`. Autorisation de l'agent principal pour cette tâche seulement. Ni Phileas, ni fiches navire, ni `docs/`.

## Règles
En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; valeurs sourcées ou `# ESTIME` ; aucune mention de l'outil de développement ; serveurs d'essai sur ports libres, arrêtés par leur PID seulement ; aucun commit ; aucun téléchargement.

## Rapport
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\radar_antennes_protocole.md`, rendu aussi en réponse, court : fichiers ; forme exacte du champ (pour l'agent interface) ; résultats des contrôles ; questions avec leur défaut.

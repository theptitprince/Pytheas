# Monde : amers et bâtiments remarquables en 3D, préparés d'avance

Tâche d'une session principale à part, à ouvrir dans `D:\CLAUDE_CODE\_SIMU\chantiers\amers_3d` (demande d'ETDEL du 15/11/2026 : une session parallèle qui prépare les amers 3D pour faire gagner du temps aux zones ; « c'est vraiment juste les amers et les bâtiments »).

## Contexte
Simulateur de manœuvre de navires d'ETDEL. Le projet Monde (Python, Blender) produit le monde S-57 et 3D ; consigne : `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` (ici surtout § 7.9.1 à 7.9.4 : remarquables, charte des modèles, banque, catalogue ; § 7.8.4 ; questions ouvertes 13, 14, 16, 32), avec `docs\00_cadre.md`, `docs\90_organisation.md` et le `CLAUDE.md` de `D:\CLAUDE_CODE\_SIMU`.

Les zones en cours (Port 2000 dans `chantiers\3D`, Antifer dans `chantiers\antifer`, la Seine dans `chantiers\seine`) posent leurs amers au maître à l'étape 7 de la recette ; le modèle 3D de chacun vient de la bibliothèque d'ETDEL (`D:\CLAUDE_CODE\_SIMU\Monde\sources\bibliotheque_3d_ancienne`, lecture seule, jamais diffusée), remis à la charte dans la banque par `outils/monde_3d/banque_remarquables.py` (et `banque_remarquables_blender.py`, `inventaire_bibliotheque.py`). Le pilote du Havre l'a fait pour ses amers : tâches `.claude\taches\monde_le_havre_amers_3d.md`, `monde_le_havre_amers_choix_3d.md` et leurs journaux.

Chaque zone a écrit ce qu'il lui faut dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\amers_3d\` : `port_2000.md` (une douzaine d'objets, trois modèles de la bibliothèque à mettre à la charte), `antifer.md`, `seine.md` (140 objets, 24 déjà en bibliothèque, 116 sans modèle). Ces listes sont des relevés d'agents, relues en survol : à contrôler avant de s'y fier.

Copie de travail : `D:\CLAUDE_CODE\_SIMU\chantiers\amers_3d`, branche `chantier/amers_3d` du dépôt local Monde, coupée du commit `6d2ed72` (repère `port_2000-gel-3`). Le `main` de Monde est très en retard : ne pas y travailler. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie de travail, `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8` ; Blender : `D:\CLAUDE_CODE\_SIMU\outils\blender\` (`--background`).

Procédé (règle d'ETDEL du 15/11/2026, `docs\90_organisation.md` § 14.6) : tout le travail passe par des agents en Opus 5.5 à effort élevé ; la session, en Fable 5.2, écrit les tâches (`.claude\taches\<nom>.md`, rapports dans `.claude\taches\journal\`), conduit, relit et rejoue un contrôle quand c'est nécessaire. ETDEL suit en Remote Control : lui envoyer les vues par fichier.

## À faire
1. Lire les trois listes, la charte et l'état de la banque et du catalogue dans la copie de travail ; présenter à ETDEL un plan court avant de produire :
   - les modèles de la bibliothèque déjà là à mettre à la charte, zone par zone (ceux que le pilote a déjà faits ne sont pas à refaire) ;
   - les objets sans modèle : ce que les génériques de sa liste couvrent (tour radar, mât de signaux…), et un ordre de priorité des autres (vus du chenal, hauteur, rôle d'amer), sans rien modéliser avant sa réponse : 116 modèles de zéro ne se lancent pas sans son tri.
2. Sur son accord : mise à la charte des modèles existants dans la banque, avec les contrôles du pilote et une planche de vues par lot, qu'ETDEL regarde.
3. Puis, sur son ordre seulement, les modélisations qu'il aura retenues.

## Terminé, pour ce premier tour
Le plan est validé par ETDEL ; les modèles de la bibliothèque demandés par les trois listes sont à la charte dans la banque de la copie de travail, contrôlés, planches envoyées ; un fichier `.claude\taches\amers_3d\banque.md` dit aux zones quel modèle est prêt (nom, variante, sommet, origine) et sur quelle branche.

## Règles
- Périmètre : `banque/` (remarquables et leur catalogue), `outils/monde_3d/banque_remarquables.py`, `banque_remarquables_blender.py`, `inventaire_bibliotheque.py`, le `build/` de la copie de travail. Ne pas modifier `outils/monde_3d/generer.py`, `donnees_moteur.py`, `outils/monde_s57/`, les fiches de zone ni les maîtres : les autres sessions y travaillent. Ne rien poser dans une zone : la pose est le travail de chaque zone.
- Seulement les amers et les bâtiments remarquables : ni bâti générique, ni mobilier, ni portiques, ni balisage.
- Bibliothèque d'ETDEL en lecture seule, jamais diffusée ni versionnée hors du dépôt Monde. Modèle tiers admis selon sa licence, source et licence notées au catalogue. Rien n'est photoplaqué ; Google Earth sert à regarder, jamais à capturer, décalquer ni texturer.
- Ne pas écrire dans `D:\CLAUDE_CODE\_SIMU\docs\` : noter dans le journal `.claude\taches\journal\monde_amers_3d.md` ce qui devrait entrer dans la consigne.
- Aucun téléchargement sans l'accord d'ETDEL (sauf le LiDAR HD de l'IGN) ; aucun compte, aucune connexion, aucune clé.
- Rien n'est inventé : chaque cote a sa source ou est marquée `# ESTIME` avec sa méthode.
- Commits seulement sur ordre d'ETDEL, sur `chantier/amers_3d`, par chemins explicites, message « Monde, travail en cours vers 0.28.0 — … », sans mention de l'outil de développement ni co-auteur ; jamais de push ni de fusion.
- Prévenir ETDEL avant d'ouvrir une fenêtre sur son écran. Ses validations ne se donnent jamais à sa place.
- Tout document produit finit par une liste de références.

## Références
Documents utilisés : `docs/30_monde.md` § 7.9.1 à 7.9.4, § 7.8.4 ; `docs/90_organisation.md` § 14.6 ; `.claude/taches/amers_3d/port_2000.md`, `antifer.md`, `seine.md`.
Documents utiles : `.claude/taches/monde_le_havre_amers_3d.md`, `monde_le_havre_amers_choix_3d.md` et leurs journaux ; `.claude/taches/journal/monde_port_2000_terre.md`.

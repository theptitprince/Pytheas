# Monde : port d'Antifer

Tâche d'une session principale à part, à ouvrir dans `D:\CLAUDE_CODE\_SIMU\chantiers\antifer` (demande d'ETDEL du 15/11/2026 : « une autre session pour le port d'Antifer »).

## Contexte
Simulateur de manœuvre de navires d'ETDEL. Le projet Monde (Python) produit le monde S-57 et 3D ; sa consigne est `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md`, à lire avec `docs\00_cadre.md`, `docs\90_organisation.md` et le `CLAUDE.md` de `D:\CLAUDE_CODE\_SIMU`. Une zone se produit par la recette en douze étapes du § 7.8.1, avec un gel validé par ETDEL à chaque étage.

État au 15/11/2026 : patch pilote du Havre clos (édition 3) ; patch de Port 2000 à l'étape 6 dans une autre session (`D:\CLAUDE_CODE\_SIMU\chantiers\3D`, branche `chantier/3D`), dont les outils changent encore ; base de la fenêtre de la baie de Seine en cours dans une autre session (`chantiers\base`) ; la Seine se prépare dans une quatrième (`chantiers\seine`). Les journaux de Port 2000 (`.claude\taches\journal\monde_port_2000_*.md`) disent ce que la recette a coûté sur un port.

Copie de travail : `D:\CLAUDE_CODE\_SIMU\chantiers\antifer`, branche `chantier/antifer` du dépôt local Monde, coupée du commit `7149c69` (repère `port_2000-gel-2`). Le `main` de Monde est très en retard : ne pas y travailler. Les sources non versionnées sont lues dans `D:\CLAUDE_CODE\_SIMU\Monde\sources` par `outils/chemins.py`. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, lancé depuis la copie de travail avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.

Procédé voulu par ETDEL, le même que pour Port 2000 : la session est l'agent principal de ce chantier, en Fable 5.2 ; elle écrit chaque tâche dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\<nom>.md`, la confie à un sous-agent du domaine (définitions dans `D:\CLAUDE_CODE\_SIMU\.claude\agents\`) lancé en Opus 5.5 à effort élevé, dont le rapport va dans `.claude\taches\journal\<nom>.md` ; elle relit, rejoue et mesure elle-même avant de montrer quoi que ce soit. ETDEL suit en Remote Control : lui envoyer les vues par fichier.

## À faire
1. **Préparer, sans rien produire**, sur le modèle de Port 2000 (`.claude\taches\monde_port_2000_preparation.md` et son journal) : ce qu'est le port d'après les sources déjà sur le disque ; deux ou trois contours possibles du patch avec surface, ce que chacun prend et laisse ; sources présentes et manquantes, thème par thème (§ 7.4.1), avec taille et licence ; inventaire de ce que le patch portera ; ce qu'Antifer apporte de nouveau par rapport au pilote et à Port 2000 ; plan des douze étapes. Présenter cela à ETDEL avec une vue d'ensemble et attendre sa réponse avant de télécharger ou de produire.
2. **Puis la recette**, étape par étape (§ 7.8.1), chaque gel proposé à ETDEL avec ses vues : fiche de zone et contour (validé par lui), sources, squelette terre/mer (gel 1), et la suite sur son ordre.

## Terminé, pour ce premier tour
La préparation est présentée à ETDEL et il a tranché le contour et les téléchargements ; puis le squelette est proposé au gel 1 avec ses contrôles et ses vues.

## Règles
- Ne pas modifier `outils/monde_s57/`, `outils/monde_3d/`, `outils/monde_recette/`, `outils/monde_socle/`, ni les fiches et maîtres du Havre, de Port 2000 et de la base : d'autres sessions y travaillent. Ces outils peuvent être appelés ; s'il leur faut un changement, écrire quoi et où dans le journal et le dire à ETDEL. Fichiers nouveaux : `config/zones/<zone>.toml`, `maitres/<zone>/`, le `build/` de la copie de travail.
- Ne pas écrire dans `D:\CLAUDE_CODE\_SIMU\docs\` : noter dans le journal `.claude\taches\journal\monde_antifer.md` ce qui devrait entrer dans la consigne. Ne toucher ni aux autres chantiers, ni aux processus Python des autres sessions.
- Tout téléchargement demande l'accord d'ETDEL, sauf le LiDAR HD de l'IGN (accord permanent). Aucun compte créé, aucune connexion faite par l'agent ; aucune clé affichée ni écrite.
- Cartes du SHOM : sous l'eau et sur l'estran le SHOM prime ; ses vues ne se prennent que par le navigateur, par l'agent principal, et rien de ce qui en vient ne sort du dépôt Monde et de `sources/`. Google Earth : regarder, jamais capturer ni décalquer.
- Rien n'est inventé, aucun port reconstitué de mémoire : chaque valeur a sa source ou est marquée `# ESTIME` avec sa méthode.
- Commits seulement sur ordre d'ETDEL, sur `chantier/antifer`, par chemins explicites, message « Monde, travail en cours vers 0.28.0 — … », sans mention de l'outil de développement ni co-auteur ; jamais de push ni de fusion.
- Prévenir ETDEL avant d'ouvrir une fenêtre sur son écran. Ses validations ne se donnent jamais à sa place.
- Tout document produit finit par une liste de références.

## Références
Documents utilisés : `docs/30_monde.md` § 7.4.1, § 7.5.1, § 7.8.1, § 7.13.2, feuille de route 0.32.0 ; `.claude/taches/monde_port_2000_preparation.md`.
Documents utiles : `.claude/taches/journal/monde_port_2000_preparation.md`, `monde_port_2000_squelette.md`, `monde_port_2000_fonds.md`, `monde_port_2000_navigation.md`.

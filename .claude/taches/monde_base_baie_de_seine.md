# Monde : base de la fenêtre de la baie de Seine

Tâche d'une session principale à part, à ouvrir dans `D:\CLAUDE_CODE\_SIMU\chantiers\base` (demande d'ETDEL du 15/11/2026).

## Contexte
Simulateur de manœuvre de navires d'ETDEL. Le projet Monde (Python) produit le monde S-57 et 3D ; sa consigne est `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md`, à lire avec `docs\00_cadre.md`, `docs\90_organisation.md` et le `CLAUDE.md` de `D:\CLAUDE_CODE\_SIMU`.

État : le patch pilote du Havre est clos (édition 3) ; le patch de Port 2000 est en cours dans une autre session, dans la copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (branche `chantier/3D`), au gel 2 (fonds) validé le 15/11/2026. La base, elle, n'existe pas : hors du contour d'un patch on ne voit que le relief brut des sources, sans bande de raccord, et le point 8 de la phase 0 (§ 7.13.1 : base de la fenêtre de la baie de Seine, relief, bathymétrie, côte, cellule U3 lisible dans OpenCPN) n'est pas fait.

Demande d'ETDEL : créer la base, « basique », en commençant par la fenêtre de la baie de Seine (0°24' O à 0°30' E, 49°15' N à 49°45' N, § 7.5.1) ; l'extension au reste de la côte vient ensuite, en élargissant la fenêtre avec les mêmes outils. Le plan établi ne change pas : l'assemblage de plusieurs zones dans les mêmes tuiles reste pour plus tard.

Copie de travail : `D:\CLAUDE_CODE\_SIMU\chantiers\base`, branche `chantier/base` du dépôt local Monde, coupée du commit `7149c69` (repère `port_2000-gel-2`). Le `main` de Monde est très en retard : ne pas y travailler. Les sources non versionnées sont lues dans `D:\CLAUDE_CODE\_SIMU\Monde\sources` par `outils/chemins.py`. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, lancé depuis la copie de travail avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.

Procédé voulu par ETDEL, le même que pour Port 2000 : la session est l'agent principal de ce chantier, en Fable 5.2 ; elle écrit chaque tâche dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\<nom>.md`, la confie à un sous-agent du domaine (définitions dans `D:\CLAUDE_CODE\_SIMU\.claude\agents\`, ici surtout `monde_socle`) lancé en Opus 5.5 à effort élevé, dont le rapport va dans `.claude\taches\journal\<nom>.md` ; elle relit, rejoue et mesure elle-même avant de montrer quoi que ce soit, et peut reprendre une tâche elle-même si les allers-retours de relecture s'accumulent. ETDEL suit en Remote Control : lui envoyer les vues par fichier.

## À faire
1. Lire la consigne (`docs\30_monde.md` : § 7.2, § 7.3, § 7.4, § 7.5, § 7.8, § 7.12, § 7.13.1, feuille de route 0.28.0 et 0.32.0) et faire l'état de ce qui existe déjà pour la base : `config/region_manche.toml`, `maitres/base/`, `outils/monde_socle/`, `sources/registre.csv`, et ce qui est déjà téléchargé dans `D:\CLAUDE_CODE\_SIMU\Monde\sources`.
2. Présenter à ETDEL, avant d'agir, un plan court : ce que contient la base « basique » de la fenêtre, les étapes, les fichiers touchés, les téléchargements nécessaires (source, taille, licence) et les contrôles. Cadrage de départ, à lui faire confirmer : relief terre, bathymétrie, trait de côte naturel d'OSM (la base ignore les ports, § 7.5.1), maître de base, MNT de base, cellule U3 de la fenêtre, tuiles 3D de base sur la grille fixe de 1 km (§ 7.5.2) ; dans un premier temps ni bâti, ni arbres, ni balisage. Attendre sa réponse avant de télécharger ou de produire.
3. Produire la base, étape par étape, chacune montrée à ETDEL.

## Terminé quand
La base de la fenêtre se régénère par script depuis les sources ; deux passes donnent les mêmes octets ; la cellule U3 est relue par GDAL et prête à ouvrir dans OpenCPN ; les contrôles et des vues de relecture sont montrés à ETDEL, et il a validé. L'extension de la fenêtre au reste de la côte ne se fait que sur son ordre.

## Règles
- Périmètre : `outils/monde_socle/`, `config/region_manche.toml`, `maitres/base/`, le `build/` de la copie de travail, et des fichiers nouveaux. Ne pas modifier `outils/monde_s57/`, `outils/monde_3d/`, `outils/monde_recette/`, `config/zones/`, `maitres/le_havre/`, `maitres/port_2000/` : l'autre session y travaille. Ces outils peuvent être appelés ; s'il leur faut un changement, écrire quoi et où dans le journal et le dire à ETDEL.
- Ne pas écrire dans `D:\CLAUDE_CODE\_SIMU\docs\` (fichiers partagés avec l'autre session) : noter dans le journal `.claude\taches\journal\monde_base_baie_de_seine.md` ce qui devrait entrer dans la consigne. Ne toucher ni à `chantiers\3D`, ni à `chantiers\geo_monde`, ni aux processus Python des autres sessions.
- Tout téléchargement demande l'accord d'ETDEL, sauf le LiDAR HD de l'IGN (accord permanent). Aucun compte créé, aucune connexion faite par l'agent ; aucune clé affichée ni écrite.
- Rien n'est inventé : chaque valeur a sa source en commentaire ou est marquée `# ESTIME` avec sa méthode. On ne retouche jamais une sortie : on corrige le maître ou le script, puis on régénère.
- Données tierces jamais versionnées ni publiées. Cartes du SHOM : rien de ce qui en vient ne sort du dépôt Monde et de `sources/`.
- En-tête « ETDEL © 2026 — <rôle du fichier> », identifiants en français sans accents, le moins de code possible.
- Commits seulement sur ordre d'ETDEL, sur `chantier/base`, par chemins explicites, message « Monde, travail en cours vers 0.28.0 — … », sans mention de l'outil de développement ni co-auteur ; jamais de push ni de fusion.
- Prévenir ETDEL avant d'ouvrir une fenêtre sur son écran. Ses validations ne se donnent jamais à sa place.
- Tout document produit finit par une liste de références.

## Références
Documents utilisés : `docs/30_monde.md` § 7.5.1, § 7.5.2, § 7.13.1, § 7.13.3, feuille de route 0.28.0 et 0.32.0 ; `docs/90_organisation.md` § 14.6 et § 15.
Documents utiles : `.claude/taches/journal/monde_port_2000_fonds.md`, `.claude/taches/journal/monde_port_2000_maquette.md`.

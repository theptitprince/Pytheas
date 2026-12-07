# Monde : la Seine, de l'estuaire à la première boucle après Port-Jérôme

Tâche d'une session principale à part, à ouvrir dans `D:\CLAUDE_CODE\_SIMU\chantiers\seine` (demande d'ETDEL du 15/11/2026 : « une autre session pour la Seine jusqu'à la première boucle après Port-Jérôme »).

## Contexte
Simulateur de manœuvre de navires d'ETDEL. Le projet Monde (Python) produit le monde S-57 et 3D ; sa consigne est `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md`, à lire avec `docs\00_cadre.md`, `docs\90_organisation.md` et le `CLAUDE.md` de `D:\CLAUDE_CODE\_SIMU`. Une zone se produit par la recette en douze étapes du § 7.8.1, avec un gel validé par ETDEL à chaque étage.

État au 15/11/2026 : patch pilote du Havre clos (édition 3) ; patch de Port 2000 à l'étape 6 dans une autre session (`D:\CLAUDE_CODE\_SIMU\chantiers\3D`, branche `chantier/3D`), dont les outils changent encore ; base de la fenêtre de la baie de Seine en cours dans une troisième session (`chantiers\base`, branche `chantier/base`). Le journal de Port 2000 (`.claude\taches\journal\monde_port_2000_*.md`) dit ce que la recette a coûté sur un port.

Copie de travail : `D:\CLAUDE_CODE\_SIMU\chantiers\seine`, branche `chantier/seine` du dépôt local Monde, coupée du commit `7149c69` (repère `port_2000-gel-2`). Le `main` de Monde est très en retard : ne pas y travailler. Les sources non versionnées sont lues dans `D:\CLAUDE_CODE\_SIMU\Monde\sources` par `outils/chemins.py`. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, lancé depuis la copie de travail avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.

Procédé voulu par ETDEL, le même que pour Port 2000 : la session est l'agent principal de ce chantier, en Fable 5.2 ; elle écrit chaque tâche dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\<nom>.md`, la confie à un sous-agent du domaine (définitions dans `D:\CLAUDE_CODE\_SIMU\.claude\agents\`) lancé en Opus 5.5 à effort élevé, dont le rapport va dans `.claude\taches\journal\<nom>.md` ; elle relit, rejoue et mesure elle-même avant de montrer quoi que ce soit. ETDEL suit en Remote Control : lui envoyer les vues par fichier.

## Ce qui est à faire d'abord : préparer, sans rien produire
La recette n'a tourné que sur des ports ; un fleuve de plusieurs dizaines de kilomètres est un cas nouveau. Avant toute production, présenter à ETDEL une préparation courte, sur le modèle de celle de Port 2000 (`.claude\taches\monde_port_2000_preparation.md` et son journal) :
1. **Emprise** : où commence la zone (raccord avec Port 2000 et avec l'estuaire) et où elle finit ; faire dire à ETDEL quelle boucle il entend par « la première boucle après Port-Jérôme » plutôt que de le deviner ; deux ou trois contours possibles avec surface et longueur de chenal.
2. **Une zone ou plusieurs** : un seul maître pour tout le fleuve, ou des tronçons ; ce que chaque voie demande aux outils.
3. **Sources**, thème par thème (§ 7.4.1) : ce qui couvre déjà la Seine dans `Monde\sources`, ce qui manque, avec taille et licence. À vérifier : la fenêtre de la base s'arrête à 0°30' E et la grille de marée et de courants couvre-t-elle le fleuve.
4. **Ce que le fleuve apporte de nouveau** : digues submersibles, chenal dragué étroit, balisage en file, ponts (Normandie, Tancarville) et leur hauteur libre, marée et courant fluviaux, berges ; pour chacun, la règle de la consigne qui s'applique ou la question à poser à ETDEL.
5. **Plan des douze étapes** avec l'effort de chacune, et ce qui peut se faire sans toucher aux outils que les autres sessions modifient.
Attendre la réponse d'ETDEL avant de télécharger ou de produire.

## Terminé, pour ce premier tour
La préparation est présentée à ETDEL avec une vue d'ensemble, et il a tranché l'emprise, le découpage et les téléchargements. La suite (étapes 1 à 3 de la recette, puis les autres) se décide avec lui.

## Règles
- Ne pas modifier `outils/monde_s57/`, `outils/monde_3d/`, `outils/monde_recette/`, `outils/monde_socle/`, ni les fiches et maîtres du Havre, de Port 2000 et de la base : d'autres sessions y travaillent. Ces outils peuvent être appelés ; s'il leur faut un changement, écrire quoi et où dans le journal et le dire à ETDEL. Fichiers nouveaux : `config/zones/<zone>.toml`, `maitres/<zone>/`, le `build/` de la copie de travail.
- Ne pas écrire dans `D:\CLAUDE_CODE\_SIMU\docs\` : noter dans le journal `.claude\taches\journal\monde_seine.md` ce qui devrait entrer dans la consigne. Ne toucher ni aux autres chantiers, ni aux processus Python des autres sessions.
- Tout téléchargement demande l'accord d'ETDEL, sauf le LiDAR HD de l'IGN (accord permanent). Aucun compte créé, aucune connexion faite par l'agent ; aucune clé affichée ni écrite.
- Cartes du SHOM : sous l'eau et sur l'estran le SHOM prime ; ses vues ne se prennent que par le navigateur, par l'agent principal, et rien de ce qui en vient ne sort du dépôt Monde et de `sources/`. Google Earth : regarder, jamais capturer ni décalquer.
- Rien n'est inventé, aucun lieu reconstitué de mémoire : chaque valeur a sa source ou est marquée `# ESTIME` avec sa méthode.
- Commits seulement sur ordre d'ETDEL, sur `chantier/seine`, par chemins explicites, message « Monde, travail en cours vers 0.28.0 — … », sans mention de l'outil de développement ni co-auteur ; jamais de push ni de fusion.
- Prévenir ETDEL avant d'ouvrir une fenêtre sur son écran. Ses validations ne se donnent jamais à sa place.
- Tout document produit finit par une liste de références.

## Références
Documents utilisés : `docs/30_monde.md` § 7.4.1, § 7.5.1, § 7.8.1, § 7.13.2, feuille de route 0.32.0 ; `.claude/taches/monde_port_2000_preparation.md`.
Documents utiles : `.claude/taches/journal/monde_port_2000_preparation.md`, `monde_port_2000_fonds.md`, `monde_port_2000_navigation.md` ; `.claude/taches/monde_base_baie_de_seine.md`.

<!-- ETDEL © 2026 — tâche : liste et reportage photo des amers des ports de commerce (17/12/2026) -->
# Amers des ports de commerce : liste et vues de référence

Une sous-session par port. Rien n'est écrit dans le dépôt : tout va dans le dossier des sources, hors dépôt. Le rapport du port est `D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU\sources_monde\releves_amers\<port>\RAPPORT.md` ; l'orchestrateur en tire le journal commun.

## Demande d'ETDEL (17/12/2026)
« La liste des amers et le reportage photo de ces amers pour les reconstituer », pour les ports de commerce validés le même soir, de Dunkerque à Nantes. « Il faut que ça avance le plus vite possible dans les travaux préparatoires. »

## Ce qui existe déjà (à lire d'abord, à réemployer)
Dans `D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU\sources_monde` :
- `releves_amers\amers_etendue\LISTE_AMERS_ETENDUE.md` et ses `mesures_*.json` ; `releves_amers\amers_zones\LISTE_AMERS_ZONES.md` ; les dossiers déjà faits (`releves_amers\calais`, `dunkerque`, `le_havre`…) : reprendre leur forme et ne pas refaire ce qui y est.
- `telechargements\msi_nga` : instructions nautiques (Pub 191 pour la Manche, Pub 143 au Sud du raz de Sein, Pub 131) et listes de feux (Pub 113 et 114).
- Les vues assemblées de la carte du SHOM prises le 17/12/2026 par les sessions de collecte (dossiers de sources cités dans `chantiers\collecte_<secteur>\.claude\taches\journal\collecte_ports_<secteur>.md`), et le Balisage maritime du SHOM au registre (`Pytheas\monde_production\sources\registre.csv`).
- Règles : `CLAUDE.md` (règles 9 et 10), `docs\30_monde.md` § 7.4 (sources) et § 7.8.1 étape 7 (terre, amers d'abord).

## À faire pour le port
1. **Liste des amers** : tout ce que la carte du SHOM porte comme amer ou point remarquable visible de la mer (phares, feux, clochers, châteaux d'eau, cheminées, silos, pylônes, portiques, tours, grands bâtiments), recoupé avec les listes de feux et les instructions nautiques. Pour chacun : nom, nature, position lue (WGS84) et sa source, hauteur si elle est donnée, s'il existe déjà dans les listes ci-dessus. Rien de mémoire : ce qui n'a pas de source n'est pas dans la liste.
2. **Vues de référence** de chaque amer, pour le modéliser de zéro : plusieurs angles, une vue depuis la mer si elle existe, de quoi lire les proportions, les matériaux et les couleurs. D'abord les photos sous licence ouverte (Wikimedia Commons : fichier téléchargé, auteur, licence et adresse notés). À défaut, des vues consultées ailleurs, prises en capture dans le navigateur intégré et notées « vue de référence de tiers ». Jamais de photoplacage ni de décalque : ces vues servent à regarder.
3. **Rangement** : `releves_amers\<port>\<amer>\` (noms en minuscules sans accents), avec un `sources.md` par dossier (pour chaque fichier : adresse, auteur, licence, date de consultation). `RAPPORT.md` du port : la liste des amers en tableau, et pour chacun le nombre de vues, ce qui manque, les doutes ; en tête un « État pour une reprise » ; à la fin les lignes proposées pour le registre et les références.

## Règles
- Aucun compte, aucune connexion, aucun formulaire. Navigateur intégré seulement ; aucune prise de contrôle de l'écran, de la souris ni du clavier d'ETDEL (pas d'outil computer-use, aucune demande d'accès à ses applications). Si le navigateur demande d'autoriser un site, le dire en une ligne à l'orchestrateur et passer à une autre source en attendant.
- Aucun fichier du dépôt `D:\CLAUDE_CODE\_SIMU` n'est créé ni modifié ; pas de git. Rien n'est publié.
- Seuls les fichiers téléchargés depuis une source ouverte citée sont enregistrés ; rien d'exécuté.
- Aucun travail entre 23 h et 9 h : tour fini à 22 h 45 au plus tard, `RAPPORT.md` à jour (regarder `date` entre deux amers).
- Les amers les plus visibles de la mer d'abord ; un amer se finit avant d'ouvrir le suivant.

## Références
Documents utilisés : `CLAUDE.md` ; `docs/30_monde.md` § 7.4 et § 7.8.1 ; `sources_monde\releves_amers\` (listes et dossiers existants) ; `sources_monde\telechargements\msi_nga`.
Documents utiles : `.claude/taches/collecte_ports.md` ; `docs/90_organisation.md` § 15 (décisions du 17/12/2026) ; Wikimedia Commons, https://commons.wikimedia.org

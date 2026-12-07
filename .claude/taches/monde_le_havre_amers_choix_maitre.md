Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`, et les documents qu'elle cite (dans `docs/30_monde.md`, surtout § 7.6.2, § 7.6.5, § 7.8.1 étape 7, § 7.8.4 « Remarquables », § 7.9.3 « Bâti ressemblant »). Lis ensuite les journaux `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_le_havre_amers_maitre.md` et `monde_le_havre_amers_3d.md`. Tu travailles pour l'agent principal, dans la copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (branche `chantier/3D` ; rien n'y est commité depuis le gel 3 : ne remets rien à l'état du dépôt). Aucun commit, aucun push.

## But
Écrire au maître du Havre les choix qu'ETDEL a faits le 12/11/2026 sur la planche des amers. La 3D suit dans une autre tâche (`monde_le_havre_amers_choix_3d`) : tu ne touches pas à `outils/monde_3d/`.

## Décisions d'ETDEL (12/11/2026)
1. **Musoirs** : ses modèles `feu_digue_nord` et `feu_digue_sud` remplacent les tourelles de la banque de balisage.
2. **Fronts Perret** : gardés et posés. Règle générale : ce qui est très caractéristique d'une ville ou d'un port modélisé est gardé ; le reste de la ville sera meublé par le bâti collé (tâche suivante).
3. **Mât de 19 m** : variante à l'échelle du modèle de 35 m. Rien à changer au maître : la 3D la fabrique d'après le `HEIGHT`.
4. **Pied** : jupe gardée. Rien à changer au maître.
5. **Saint-Joseph** : le modèle reste 4 m trop haut ; le `HEIGHT` du maître reste la mesure.

## Interface décidée par l'agent principal
- **L'objet qui est à l'origine d'un modèle le nomme** (`x3d_modele`, `x3d_cap`). `feu_digue_nord` : la tour du feu, `LHV-BCNLAT-0011` (fiche du modèle : « axe de la tour ») ; `feu_digue_sud` : `LHV-BCNLAT-0013`. Ce sont des objets de l'étape 6, gelés au gel 3 : `terre.py` n'y écrit que le modèle et le cap, comme il le fait déjà pour les deux pylônes de l'alignement ; le contrôle au gel 3 n'admet que ces champs-là.
- **Champ nouveau `x3d_dans`** (texte, vide le plus souvent) : `id_monde` de l'objet dont le modèle représente déjà celui-ci ; rien n'est construit en 3D pour lui. Le mât du musoir Nord, `LHV-LNDMRK-0010`, est dans le modèle `feu_digue_nord` : `x3d_dans = "LHV-BCNLAT-0011"`, `x3d_modele` vide. Contrôles : l'objet désigné existe et nomme un modèle ; l'objet contenu est à moins de la demi-diagonale du modèle (dimensions de sa fiche) de l'origine. Champ à ajouter au gabarit et partout où `x3d_cap` l'a été à la tâche précédente.
- **Fronts Perret** : quatre `[[terre.ajouts]]` de table `BUISGL_P`, comme la résidence de France (`perret_front_sud`, `perret_front_ouest`, `perret_avenue_foch`, `perret_porte_oceane`) : nom de la fiche du modèle, point de la fiche (« centre du groupe »), `CONVIS` 2, marqués `ecart` avec le motif « décision d'ETDEL du 12/11/2026 : front caractéristique du Havre ». Cap : la fiche dit « u : est », comme la résidence. Hors du patch : admis par la fiche, à la manière des amers visibles de la zone. Hauteur : mesurée au MNS LiDAR HD si la fenêtre existe ou se télécharge (accord permanent d'ETDEL pour le LiDAR HD de l'IGN, rien d'autre) ; sinon sans `HEIGHT`, et dis-le. Ne recale pas ces groupes sur OSM : un groupe de quinze à vingt-neuf immeubles n'a pas une emprise unique.
- `[terre.non_repris]` : les six entrées en sortent ; le commentaire de `[terre.amers."FR100002610900001"]` ne dit plus « sans modèle à lui ».

## À faire
1. Fiche `config/zones/le_havre.toml` (`[terre]` seulement), `outils/monde_s57/terre.py`, gabarit et lecteurs du maître : ce qu'il faut pour l'interface ci-dessus, pas plus. Si le maître d'essai ou l'export s'arrêtent sur le champ nouveau, corrige-les.
2. Rejoue la chaîne de l'étape 7 (`python -m outils.monde_s57.terre le_havre --ecraser`), puis l'export et l'aperçu de la cellule. Le MNT maître ne doit pas changer (md5 `a4d1be09…`).
3. **Contrôles**, sortie réelle dans le compte rendu : aucun écart au gel 3 hors modèle, cap et `x3d_dans` ; les amers déjà au maître inchangés, champ par champ (prends une copie du maître avant d'écrire) ; les quatre fronts à leur point ; aucun modèle positionné de la bibliothèque oublié dans le rectangle de la zone ; cellule : nombre d'objets et de classes avant et après, étendue de la couverture avant et après (les fronts hors du patch l'étendent-ils ?).
4. Rapport `build/rapports/le_havre_amers.md` et aperçus `build/apercus/le_havre/terre*.png` refaits ; regarde l'aperçu des musoirs et celui des fronts, dis ce que tu vois.

## Règles
Python de Monde : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis `chantiers\3D`, `PYTHONIOENCODING=utf-8`. Tu ne touches qu'à `outils/monde_s57/`, à `[terre]` et `[sources]` de la fiche et au maître ; ni `outils/monde_3d/`, ni `banque/`, ni `docs/`. Rien n'est inventé : chaque valeur avec sa source ou `# ESTIME` et sa méthode. En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; aucune mention de l'outil de développement. Le moins de code possible.

## Compte rendu, 30 lignes au plus
Ce qui a changé au maître, objet par objet ; la sortie réelle des contrôles ; la cellule avant et après ; ce que la tâche 3D doit savoir (champs, identifiants, caps) ; ce qui est douteux ou non vérifié ; ce qui doit entrer dans `docs/30_monde.md`. Écris-le aussi dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_le_havre_amers_choix_maitre.md`, terminé par ses références (documents utilisés, puis documents utiles).

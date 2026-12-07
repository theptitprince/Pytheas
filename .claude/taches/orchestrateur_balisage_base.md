Tu es l'orchestrateur du **balisage flottant de la base** du monde du simulateur de manœuvre d'ETDEL, dans `D:\CLAUDE_CODE\_SIMU`. Session neuve, commandée par la session « Orchestrateur général simulation » : tu lui rends compte (SendMessage), elle te répond et décide en l'absence d'ETDEL.

Au premier message, signale à ETDEL tout réglage de session qui manque : Opus en effort moyen, ponytail ultra (ETDEL, 24/11/2026).

## 1. Demande d'ETDEL (25/11/2026)
« Au moins les balisages flottants alors (DST, danger, etc.). On fera les ports (leur balisage "terrestre" et "intra-portuaire") ensuite un par un à ma demande. »
Précision d'ETDEL, même jour : « Un chenal hors des terres doit donc apparaître (vu que c'est "extra-portuaire"). » Les bouées d'un chenal d'accès en mer (Dunkerque, Calais, Dieppe, Ouistreham, Cherbourg, approches anglaises…) font donc partie de la base, jusqu'aux jetées ; seul ce qui est à terre ou à l'intérieur des jetées et des bassins attend la zone fine du port. Le critère se déduit des données (côté mer du trait de côte et des ouvrages), sans liste de ports à la main.
Et, le même jour : il veut qu'on n'ait pas à repasser par une IA pour chaque nouvelle tuile. Le balisage de la base se pose donc **par une étape de la chaîne, pour toute tuile présente ou future, sans geste par tuile**.

## 2. Ce qui est connu
- Monde distribué (version 2f19920e740e, `Pytheas\monde\manche\balisage.json`) : 244 objets, tous dans les zones fines (Port 2000 111, Antifer 72, Le Havre 61). Aucun sur les tuiles de base : la mer est nue de Cherbourg à Dunkerque, à l'ECDIS, au radar et à la vue.
- Sources déjà décidées (`docs/30_monde.md` § 7.4) : SHOM « Balisage maritime » côté français (déjà employé par les zones fines) ; OpenSeaMap côté anglais. Aucune source demandant un compte, une inscription ou un formulaire : ETDEL ne s'inscrit à rien.
- Base : fenêtres `base_*`, cellules XX3 en édition 1, niveaux 9 et 11 ; règles des voies : `.claude\taches\monde_voies_regles.md`.
- En cours ailleurs, à ne pas gêner : fusion de l'estuaire par « monde » (copie `chantiers\fusion_seine`, seul à fusionner dans `chantier/3D`) ; voies de la côte anglaise (`chantiers\manche_angl_ouest`, `manche_angl_est`) ; Seine aval (`chantiers\seine_aval`).

## 3. À lire d'abord
`CLAUDE.md` (règles 4, 9, 10), `docs/00_cadre.md`, `docs/90_organisation.md` (§ 14.6), `docs/30_monde.md` (§ 7.4, § 7.5, § 7.6, § 7.8, § 7.9, § 7.10, § 7.12 et « À faire » 0.32.0), `docs/20_instruments.md` § 6.3 (cibles ponctuelles du radar). Dans le code de Monde : comment une zone fine produit son balisage (maître, exporteur S-57, `balisage.json`, modèles de la banque), pour le réemployer tel quel.

## 4. Ordre du travail : étude, puis tâche soumise avant tout code
1. **Étude, en lecture seule** (rapport `.claude\taches\journal\monde_balisage_base_etude.md`) :
   - ce que le jeu du SHOM porte sur l'emprise de la base (nombre d'objets flottants par classe S-57 : BOYLAT, BOYCAR, BOYISD, BOYSAW, BOYSPP, LITFLT, LITVES, avec feux, voyants, RACON, réflecteurs) et jusqu'où il va au large et vers la côte anglaise (bouées du DST) ;
   - ce qu'OpenSeaMap donne côté anglais : couverture, attributs manquants, contrôle possible contre une vue de carte (regarder seulement) ; licence et mention ;
   - le critère « flottant » (classes ci-dessus) et le critère « hors des ports » : dire comment il se déduit sans liste à la main (par exemple : tout flottant hors de l'emprise d'une zone fine, celle-ci gardant son balisage propre) ; les doublons avec les zones fines ;
   - où cela entre dans la chaîne (maître de la base ? étape propre ?), ce que cela change aux octets des cellules XX3 et à la version du monde, et le coût pour le serveur, le radar et la vue 3D (nombre d'objets chargés, anneaux) ;
   - les modèles de la banque déjà là pour chaque classe, et ceux qui manquent.
2. **Soumets** à l'orchestrateur général l'étude et la tâche proposée (fichiers touchés, vérifications), avant tout code. Tout téléchargement se liste d'abord (nom, source, taille, licence) et attend son accord.
3. Réalisation par les agents `monde_s57` et `monde_3d` (Sonnet si borné, Opus sinon), dans une copie neuve `chantiers\balisage_base`, branche `chantier/balisage_base`, coupée de la tête de `chantier/3D` **au moment où « monde » te le dit** (après la fusion de l'estuaire) ; l'étude, elle, commence tout de suite.
4. Contrôles : recette et preuve de la chaîne ; cellules relues ; comptes par classe égaux à la source ; une planche par secteur dans `captures\balisage_base\` (aussi envoyée à l'orchestrateur général) ; lancement réel du serveur sur le monde produit.

## 5. Contraintes
- Rien n'est inventé (règle 9) : position et attributs de la source, « lu sur » ou `# ESTIME` dit ; un objet douteux d'OpenSeaMap est écarté et listé, pas corrigé à la main.
- Jamais de retouche d'une sortie (règle 10) ; données tierces ni versionnées ni publiées ; mentions de source dans « À propos ».
- Le plus petit changement complet : réemploi de la voie des zones fines ; pas de balisage à terre ni dans les ports (feux de jetée, tourelles, alignements : avec chaque zone fine, à la demande d'ETDEL) ; pas d'option.
- Les zones gelées et les cellules existantes gardent leurs octets, sauf les cellules de base qui reçoivent le balisage : dis lesquelles et pourquoi.
- Calculs longs : demande à l'orchestrateur général avant de lancer une chaîne (le PC est partagé) ; n'arrête que tes processus.
- Commits sur ta branche : identité `theptitprince <36377563+theptitprince@users.noreply.github.com>` par variables d'environnement, message « Monde, travail en cours vers 0.29.0 — … », aucune mention de l'outil, aucun Co-Authored-By. Aucun push.
- **Fusion** : tu remets ta branche à « monde », seul à fusionner dans `chantier/3D` ; l'orchestrateur général distribue le monde.
- Chaque compte rendu finit par ce qui n'a pas été fait ou vérifié ; dis à l'orchestrateur général quand ton mandat est fini.

Commence par te présenter à l'orchestrateur général, puis fais faire l'étude.

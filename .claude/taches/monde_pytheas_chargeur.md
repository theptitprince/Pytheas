Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu travailles pour l'agent principal du simulateur de manœuvre de navires d'ETDEL (projets Pytheas, Phileas, Monde dans `D:\CLAUDE_CODE\_SIMU`). Tu interviens sur **Pytheas**, dans sa copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\geo_monde` (branche `chantier/geo_monde`) : tu n'écris que là. Python : `D:\CLAUDE_CODE\_SIMU\chantiers\geo_monde\.venv\Scripts\python.exe`.

## À lire d'abord
`D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, `D:\CLAUDE_CODE\_SIMU\docs\00_cadre.md` en entier (§ 4.5, § 4.7, § 4.8), puis dans `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` les § 7.3, § 7.12 et § 7.16.

## But
Que Pytheas **charge une zone livrée par le projet Monde** (contrat du § 7.12.1), calcule le navire dans le plan du monde (Lambert Manche) et décrive la zone aux postes, **à côté** du format actuel. `geo.PlanMonde` existe déjà dans `pytheas/commun/geo.py` (même interface que `PlanCalcul`, (n, e) = (y, x) du Lambert Manche), contrôlé contre PROJ : ne change pas ses résultats. La zone d'essai `monde\essai` garde son format et son plan local : le banc d'essais ne doit pas changer d'un bit.

## Plan déjà étudié (environ 180 lignes), à suivre sauf raison de faire plus court
- `commun/geo.py` : `lat0` et `lon0` portés par `PlanMonde` (centre de la zone), pour les cinq endroits qui lisent `plan.lat0`/`plan.lon0` (`zone.py` champ `centre`, `publication.py` soleil et lune, `exercice.py` nuit).
- `serveur/environnement/uniforme.py` : branche `PlanMonde` dans `convergence_navire`, qui lit aujourd'hui les coefficients privés de `PlanCalcul`.
- `commun/bibliotheque.py` : `chemin_zone` et `lister_zones` voient aussi `monde\<zone>\monde.json` ; validation qui cite le fichier et la clé fautive, et refuse une chaîne PROJ différente de celle du module.
- `commun/zone.py` : aiguillage dans `charger_zone` ; chargement d'une zone au contrat : plan, emprise (n = y, e = x), grille de fonds, niveaux, balisage → balises (correspondance classe et attributs S-57 → `protocole.GENRES_BALISES`, au plus court), obstacles gardés, test « à terre » par la grille (cote au-dessus de la PM du coefficient 95), fichiers publiés aux postes par rôle, message `zone`.
- `commun/bathymetrie.py` : la grille existante reprise ; le monde donne des cotes au-dessus du niveau moyen, positives vers le haut.
- Protocole (`commun/protocole.py`, `PROTOCOLE_RESEAU.md`, trames d'exemple) : champ facultatif `plan` du message `zone`, rôles et préfixes des fichiers du monde, en ajout compatible (version 1 gardée).
- `serveur/salle.py`, `serveur/journaux.py` : titre lu dans `monde.json` ; empreinte de la zone au journal.

## Décisions
- Marée fixe pour l'instant : celle du scénario, comptée depuis le zéro hydrographique lu dans `monde.json` (`niveaux.zh`).
- Pas de manifeste dans le contrat pour l'instant : le serveur calcule lui-même tailles et SHA-256 des fichiers qu'il publie et emploie, avec un commentaire `shortcut:`.
- Faces de quais et défenses pas encore livrées : ouvrages de contact vides, échouage par la grille seulement. Le test des obstacles contre la coque n'est pas à toi.
- Lecture binaire en `<f4` explicite ; fichiers lus dans l'ordre des noms, jamais dans celui d'un listage.

## Formats
À lire sur un monde réel, `D:\CLAUDE_CODE\_SIMU\chantiers\3D\build\godot\` (lecture seule), décrits en tête de `D:\CLAUDE_CODE\_SIMU\chantiers\3D\outils\monde_3d\generer.py` et `donnees_moteur.py`. Tous les JSON portent `"format": 1` ; x, y en mètres Lambert Manche ; cotes en mètres au-dessus du niveau moyen.
- `monde.json` : `zone`, `nom`, `version`, `projection` {`nom`, `proj`}, `emprise` {`x_min`, `x_max`, `y_min`, `y_max`}, `niveaux` {`reference`, `zh`, `pm95`}, `tuiles` {`index`, `niveaux_m`}.
- `bathy/<nom>.json` + `.bin` : {`fichier`, `type`, `boutisme`, `colonnes`, `lignes`, `pas_m`, `origine` {x, y} = coin sud-ouest, `calage` centre_de_maille, `ordre_lignes` sud_vers_nord, `unite`, `reference`} ; la maille (ligne, colonne) est en x = origine.x + (colonne + 0,5)·pas, y = origine.y + (ligne + 0,5)·pas. Une seule grille par zone aujourd'hui (`shortcut:` noté).
- `balisage.json` : {`objets`: {id_monde: {`classe`, `x`, `y`, `lat`, `lon`, `flottant`, `cote`, `support`, `cible_radar`, `hauteur`, `attributs`, et pour un feu `feu` {`couleur`, `caractere`, `groupe`, `periode`, `portee`, `cote_foyer`, `secteur_vrai`, `secteur_grille`, `sequence`}}}}.
- `obstacles.json` : {`objets`: {id_monde: {`classe`, `x`, `y`, `lat`, `lon`, `rayon`, `cote`, `decouvrant`, `attributs`}}}.
- `tuiles/index.json` : {`niveaux`: {"1000": [{`i`, `j`, `dossier`, `source`, `fichiers`, `version`}]}}.

## Essais à faire, avec leur sortie réelle
1. Copie ce monde dans `monde\essai_monde\` du chantier (livrable hors git : ajoute à `.gitignore` ce qu'il faut), puis lance le serveur dessus avec l'E-Flexer dans le bassin (scénario d'essai à côté de ceux du banc) : hauteurs d'eau lues dans la grille, test à terre, balises chargées, message `zone` avec son plan, fichiers publiés, deux exécutions de même empreinte d'état. Ajoute `--port-tcp 0 --port-udp 0 --enregistrements <dossier temporaire>` : `enregistrements` du chantier est un lien vers celui de Pytheas.
2. Garde de la physique : `python -m pytheas.serveur --scenario pytheas\banc_essais\scenarios\essai_eflexer_petits_fonds.toml --zone essai --duree 10` donne une trace identique octet pour octet avant et après ; `python -m pytheas.banc_essais --navire kvlcc2 --rapport --sortie <dossier temporaire>` inchangé (il sort déjà en code 1 pour la giration tribord : écart connu, n'y touche pas).

## Règles
Python calcule, Godot affiche ; serveur sans écran ; cœur commun en numpy pur. Rien n'est inventé : source en commentaire ou `# ESTIME` avec sa méthode ; aucun coefficient physique touché. En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; aucune mention de l'outil de développement, nulle part. Le moins de code possible, dans les structures déjà là. **Aucun commit, aucune poussée.** Ne touche pas à `docs/` ni à `CLAUDE.md`. N'ouvre aucune fenêtre (ni poste instructeur, ni Godot).

## Compte rendu, 40 lignes au plus
Ce qui est fait, fichier par fichier ; les ajouts exacts au protocole (un autre agent écrira le miroir côté Phileas) ; la sortie réelle des essais ; ce que tu n'as pas vérifié.

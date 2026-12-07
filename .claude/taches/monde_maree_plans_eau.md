Règle ponytail ultra : fais le plus petit changement complet ; réutilise d'abord ce qui existe ; n'ajoute rien qui n'est pas demandé ; conteste toute partie injustifiée avant de la faire ; ton compte rendu finit par ce qui n'a pas été fait ou pas vérifié.
Règles et décisions appliquées à la lettre, partout, sans cas particulier. Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle et note tes choix.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`). Copie Monde `D:\CLAUDE_CODE\_SIMU\chantiers\maree_plans_eau`, branche `chantier/maree_plans_eau` (depuis `chantier/3D` fa36d9d). Git : `git -C D:\CLAUDE_CODE\_SIMU\chantiers\maree_plans_eau`. Python : `D:\CLAUDE_CODE\_SIMU\Pytheas\.venv\Scripts\python.exe` (pyogrio et shapely y sont ; sinon celui de `chantiers\maree_seine`, voir `.claude\taches\journal\monde_maree_seine.md`), `PYTHONPATH` sur la copie.

## But
`outils/monde_socle/maree_cours_eau.py`, fonction `plans_eau()`, écrit les plans d'eau de `maree/plans_eau.json` (format 1, lu par Pytheas `pytheas/serveur/environnement/maree_monde.py`, **qui ne change pas**) depuis la couche `plans_eau` du `maitre.gpkg` et devine la porte d'une écluse (`porte()` : point du bord le plus proche de la mer de base). Il doit désormais les lire dans les fiches des maîtres (`config/zones/<maître>.toml`) :
- `[[plans_eau]]` : `id`, `regime` (`maree`, `niveau_fixe` avec `niveau`, `ecluse`), `zone` (polygone Lambert), `prolongement` facultatif (polygone Lambert, uni à `zone`) ;
- `[[portes]]` : `id`, `segment` [[x1,y1],[x2,y2]] Lambert, `entre` [id, id ou "mer"], `mats` facultatif (non lu ici).

## Règle de la cote d'un plan « ecluse » (docs/10_physique.md, § 5.8, décision du 24/11/2026)
« Un plan tenu prend sa cote (PM − 0,50 m) à la porte mer sur la mer atteinte en franchissant le moins de portes par le graphe des "entre" ; à égalité, la porte au plus petit identifiant ; une porte mer sur un fleuve ne sert que si aucune porte sur la mer n'est atteignable. »
- Graphe : nœuds = plans de toutes les fiches du monde, arêtes = portes entre deux plans ; une porte dont `entre` contient « mer » est une porte mer de son plan. Distance d'une porte mer = nombre de portes franchies depuis le plan (sa propre porte mer : 1).
- Porte mer « sur un fleuve » : son milieu est dans le couloir d'un cours d'eau de `fleuves.json` (même couloir que celui que l'outil emploie déjà, `couloirs`) ; sinon elle est « sur la mer ».
- Le point `porte` écrit dans plans_eau.json = milieu du segment de la porte retenue, (x, y) Lambert, arrondi comme `anneau()`. Le moteur fait le reste (niveau = max(marée en ce point, PM du cycle en ce point − 0,50 m)).
- Plan « ecluse » sans aucune porte mer atteignable : ErreurMaree ou arrêt avec motif, pas de repli deviné.
- Résultats attendus sur fa36d9d : HBF-PLANS-0001 et 0002 → HBF-PORTE-0001 ; HBF-PLANS-0003 → HBF-PORTE-0001 (3 portes) à égalité ou non avec Quinette (vérifie et dis) ; PDM-PLANS-0001 → PDM-PORTE-0001 (égalité avec PDM-PORTE-0003, plus petit id) ; PDM-PLANS-0002 → PDM-PORTE-0001 ; PDM-PLANS-0003 → PDM-PORTE-0003. Si ce n'est pas ce que donne la règle, dis pourquoi, ne force rien.
- En commentaire près du départage : `# ESTIME` : les portes à égalité sont dans le même port, PM égales à quelques cm et secondes près.

Garde le reste de `plans_eau()` tel quel (plans des biefs `[eau].biefs`, masques, notes) ; retire ce qui devient mort (`porte()`, `mer_de_base()` si plus employés, lecture gpkg des plans). Un plan multipartie n'existe plus (un polygone par fiche) : si `zone ∪ prolongement` n'est pas d'un seul tenant, garde les parties en `<id>-<k>` comme aujourd'hui, avec la même porte.

## Essai
Un essai court (dans la forme des essais de Monde s'il en existe pour cet outil, sinon assert-based dans un fichier d'essai neuf à côté, en-tête ETDEL) de la seule règle, sur un petit graphe fabriqué : plus court chemin, égalité au plus petit id, repli sur le fleuve, aucun chemin → refus.

## Contrôle
Produis `maree/plans_eau.json` de la copie (commande de l'outil, voir son `argparse`) ; donne, par plan : id, régime, surface (ha), porte retenue (id, distance, mer ou fleuve), point écrit. Compare au plans_eau.json de fa36d9d s'il est versionné ou présent : ce qui change et pourquoi. Ne touche à aucune fiche, aucun maître, aucune base.

## Limites
Fichiers accordés : `outils/monde_socle/maree_cours_eau.py`, `maree/plans_eau.json` (s'il est versionné), l'essai neuf. Ni `docs/`, ni Pytheas, ni cabine, ni `chantier/3D`. N'arrête que tes propres processus.

## Commit
Sur `chantier/maree_plans_eau` : identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message « Monde, travail en cours vers 0.29.0 — marée : plans_eau.json depuis les fiches ([[plans_eau]], [[portes]]), cote à la porte mer la plus proche par le graphe des portes » ; aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; aucune donnée téléchargée dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_maree_plans_eau.md`, 20 lignes au plus, avec le tableau par plan, terminé par les références. Réponse finale : trois lignes, avec le commit.

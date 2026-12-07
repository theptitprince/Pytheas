<!-- ETDEL © 2026 — tâche : essai E4 du banc qui atteint le limiteur de charge à grand J (baisse d'allure puis Stop, mode combiné) -->
Tu tournes sans personne pour te répondre. Tu es l'agent `validation` : tu écris l'essai, tu ne touches pas la physique. Périmètre d'écriture : copie `D:\CLAUDE_CODE\_SIMU\chantiers\essai_limiteur` (branche `chantier/essai_limiteur`, partie de `main` après la fusion de `chantier/limiteur_pas`), fichiers de `pytheas\banc_essais\` seulement (essai, groupe, critères, empreinte si le banc en tient une pour les E4) et des tests dans `tests\` de la copie (non suivi : chemins listés au journal) ; ton journal `.claude\taches\journal\essai_limiteur.md` ; un dossier à toi dans le scratchpad. Python : `.venv` de la copie, `-m` depuis sa racine, `pytheas.__file__` vérifié ; jamais `python` nu ; pas de `git stash`.

Lis : `docs\10_physique.md` § 5.4 et § 5.13 (forme des essais E4 existants, E4-10, E4-18), `journal\recette_a1.md` (défaut 5-a), `journal\limiteur_pas.md`, `journal\limiteur_pas_validation.md`, `pytheas\banc_essais\quatre_temps.py` et le registre des essais.

## L'essai (numéro suivant libre, ex. E4-19)
E-Flexer, mode combiné, navire libre en eau profonde (zone `essai`) : montée à En avant toute jusqu'au régime établi, baisse d'allure (Demi) à grande vitesse, puis Stop, en reprenant la séquence qui a révélé le défaut (séance p5 de la recette : `C:\Users\Etienne\AppData\Local\Temp\claude\3ace44b05365e095\69f6e167-4ea8-4c8e-a90f-da233cf78496\scratchpad\a1\`). **Critères tirés de la loi du § 5.4, pas du résultat** :
1. tant qu'un pas est admis (K_Q(p) ≤ K_Q,max pour un p de [0, pas visé]), le pas limite n'est jamais nul ;
2. au Stop, quand aucun pas n'est admis, le pas limite égale le pas réel (pas de moindre couple) ;
3. aucun à-coup de régime : variation de régime d'un pas de calcul au pas suivant bornée (tire la borne de la dynamique de l'arbre du § 5.4 ou du régulateur, avec sa source ; sinon `# ESTIME` et sa méthode).
Les grandeurs nécessaires (pas limite, K_Q,max, pas visé) sont relevées sans modifier la physique (lecture par le banc, comme les E4 existants ; si ce n'est pas possible sans toucher `pytheas\serveur\`, arrête-toi et rends compte).

## Preuve
L'essai **échoue sur `main` 0472028** (copie détachée dans ton scratchpad par `git worktree add --detach`, retirée ensuite par `git worktree remove` puis `prune`) et **passe après** (ta copie). Lance seulement cet essai et les E4 de l'E-Flexer, pas le banc complet ; tests ciblés du banc.

Commit sur `chantier/essai_limiteur` : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, mêmes valeurs pour `GIT_COMMITTER_*`, message en français, aucune mention de l'outil, aucune ligne Co-Authored-By, en-têtes ETDEL.

## Textes de consignes (dans le journal, tu ne touches pas `docs\`)
- `docs\10_physique.md` § 5.4 : texte exact (endroit d'ancrage) de la règle du limiteur de charge : plus grand pas admis sous le pas visé ; aucun pas admis : pas de moindre couple ; cause (à grand J, K_Q décroît du pas nul jusque vers P/D 0,6 ; défaut 5-a de la recette du 28/11/2026, atteignable depuis le palier 67f8303) ; puis les réserves en une ligne chacune : rognage résiduel ≤ 0,0045 du pas sur le palier (enveloppe sans marge) ; pas effectif instantané (saut possible si le moindre couple tombe à l'intérieur de [0, haut], non observé) ; forme de K_Q à grand J (K_Q_pas_nul constant, ESTIME) non jugée ; grille de 64 points qui peut manquer un intervalle admis plus étroit que haut/64.
- `docs\10_physique.md` § 5.13 : la ligne du nouvel essai, dans la forme des lignes E4 voisines.

Compte rendu court : numéro de l'essai, critères et leurs sources, échec avant (chiffres) / succès après, SHA, textes proposés.

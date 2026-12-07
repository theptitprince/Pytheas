Règle ponytail ultra : fais le plus petit changement complet ; réutilise d'abord ce qui existe ; n'ajoute rien qui n'est pas demandé ; conteste toute partie injustifiée avant de la faire ; ton compte rendu finit par ce qui n'a pas été fait ou pas vérifié.
Règles et décisions appliquées à la lettre, sans cas particulier. Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle et note tes choix.

Tu es l'agent `monde_socle` (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`). Copie Monde `D:\CLAUDE_CODE\_SIMU\chantiers\maree_plans_eau`, branche `chantier/maree_plans_eau`. Commence par y fusionner `chantier/3D` à la tête 65c2297 (fiche port_2000 corrigée par monde_s57) : `git -C D:\CLAUDE_CODE\_SIMU\chantiers\maree_plans_eau merge 65c2297`. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, lancé depuis la copie (`python -m outils.monde_socle.…`). Si `build\` manque, relie-le le temps du lancement comme la fois d'avant (`.claude\taches\journal\monde_maree_plans_eau.md`) et ôte le lien ensuite.

## But
Dans `outils/monde_socle/maree_cours_eau.py`, `plans_eau()` : refuser, avec un motif (id du plan, maître, surface hors emprise en m²), toute `zone` d'un `[[plans_eau]]` qui sort de l'emprise de sa fiche (`fiche(nom)["emprise"]["contour"]`) au-delà d'une tolérance d'arrondi (1 m², à dire en commentaire). Le `prolongement` seul peut sortir de l'emprise ; il n'est pas contrôlé. Même forme de refus que l'assertion existante sur les « entre ».

## Essai
Ajoute à `outils/monde_socle/maree_plans_eau_essai.py` un cas de la fonction de contrôle (zone dans l'emprise : accepté ; zone qui dépasse : refus ; prolongement qui dépasse : accepté), en extrayant le contrôle dans une petite fonction pure si c'est le plus court.

## Contrôle
Régénère `maree/plans_eau.json` ; donne par plan l'id et la surface (ha), avant et après la fusion de la fiche corrigée ; nombre et surface des masques (attendu : masque-001 de 1,24 ha rejoint masque-002, 425,88 ha) ; `maree/fleuves.json` aux mêmes octets (`git diff --stat`). Ne touche à aucune fiche, aucun maître.

## Limites
Fichiers accordés : `maree_cours_eau.py`, `maree_plans_eau_essai.py`, `maree/plans_eau.json`. Rien d'autre. N'arrête que tes propres processus.

## Commit
Identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message « Monde, travail en cours vers 0.29.0 — marée : zone d'un plan d'eau hors de l'emprise de sa fiche refusée (prolongement seul admis) ; plans_eau.json sur la fiche port_2000 corrigée » ; aucune mention de l'outil de développement, aucune ligne Co-Authored-By.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_maree_plans_eau_controle.md`, 15 lignes au plus, terminé par les références. Réponse finale : trois lignes, avec le commit.

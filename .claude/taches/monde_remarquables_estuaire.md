<!-- ETDEL © 2026 — tâche monde_remarquables_estuaire (agent monde_3d) -->
# Remarquables de l'estuaire dans la banque de `chantiers\fusion_seine`

Tu tournes sans personne pour te répondre : ne pose aucune question. Choisis le défaut le plus fidèle et note tes choix. Ponytail ultra.

## Cadre
- **Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine`, branche `chantier/fusion_seine`, tête 2c34f00. Elle porte la fusion de l'estuaire, de la voie ouest et des portes de la marée.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **Lecture seule** : `chantiers\seine` et `chantiers\3D`.
- **PC partagé** : n'arrête que tes processus.

## Constat
La chaîne du monde (`outils.monde_3d.monde --controle`) échoue ainsi :
« SES-LNDMRK-0002 : modèle tour_telecom_honfleur absent des remarquables de la banque (python -m outils.monde_3d.banque_remarquables d'abord) ».

La fiche `seine_estuaire.toml` (vers la ligne 5492) nomme ce modèle. La banque de la copie ne l'a pas, et la branche de la seine ne l'a pas commité.

## À faire
1. Relève les SHA-256 de `banque/remarquables/`, de `banque/catalogue.json` et de toute autre sortie de `banque_remarquables`.
2. Lance `python -m outils.monde_3d.banque_remarquables --zone seine_estuaire`.
   - Si la fiche a un `[decor_lointain]` qui l'exige, ajoute `--lointain`.
   - Si l'outil a aussi besoin de `banque_remarquables_neufs` pour l'estuaire, lance-le comme le prévoit son en-tête.
3. Vérifie que tous les modèles nommés par les fiches de toutes les zones sont dans la banque : aucun autre « absent ».
4. **Octets.** Les modèles et les entrées du catalogue déjà présents gardent leurs octets. Seuls les remarquables de l'estuaire s'ajoutent. Lance deux passes aux mêmes octets. Si une entrée existante change, arrête-toi avant le commit et donne la cause.
5. **Aucun modèle reconstitué de mémoire** : uniquement ce que l'outil tire de la bibliothèque d'ETDEL ou des modèles neufs déjà sourcés.
6. **Ne lance pas la chaîne du monde** : l'orchestrateur la relance.
7. **Commit.** Commite sur `chantier/fusion_seine` ce qui est versionné.
   - Identité : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, la même pour le committer.
   - Message commençant par « Monde, travail en cours vers 0.29.0 — ».
   - Aucune mention d'outil, aucun Co-Authored-By, pas de push.

## Compte rendu
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_remarquables_estuaire.md`, terminé par les références. Il donne :
- les modèles ajoutés ;
- les octets avant et après ;
- le commit ;
- ce qui n'est pas vérifié.

Réponse finale en quatre lignes.

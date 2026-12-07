Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\maree_seine`, branche `chantier/maree_seine`. Commandes git en `git -C D:\CLAUDE_CODE\_SIMU\chantiers\maree_seine`.

## Contexte
`outils/monde_socle/maree_cours_eau.py` (l. 87-90) cite le débit moyen journalier de la Seine à Vernon (Hub'Eau Hydrométrie, QmnJ, H3200001) des 26/10/2026 (190,5 m³/s) et 03/11/2026 (139,498 m³/s), mais la source n'est ni dans `telecharger.py` ni dans `sources/registre.csv`. ETDEL a donné son accord en chat le 22/11/2026 pour ce téléchargement (Hub'Eau, Licence Ouverte 2.0, sans compte).

## À faire
1. Ajoute à `outils/monde_socle/telecharger.py`, à côté de `hubeau_maregraphes_haropa` et dans sa forme, une entrée `hubeau_debit_vernon` : `https://hubeau.eaufrance.fr/api/v2/hydrometrie/obs_elab?code_entite=H3200001&grandeur_hydro_elab=QmnJ` bornée sur la période des marégraphes (21/10 au 20/11/2026), un seul fichier JSON.
2. Télécharge-la par `telecharger.py` (cette entrée seule) dans `Monde\sources` comme les autres. Rien d'autre.
3. Ajoute la ligne du registre (`sources/registre.csv`), dans la forme des lignes Hub'Eau existantes : licence Licence Ouverte 2.0, date, usage (débit du fleuve de `maree_cours_eau.py`).
4. Vérifie que le fichier redonne 190,5 et 139,498 m³/s aux deux journées ; si un écart, dis-le sans toucher au code ni aux valeurs. Mets à jour le commentaire de `maree_cours_eau.py` (l. 87-90) pour citer le nom de la source du registre, sans changer aucune valeur.
5. La chaîne ne doit produire aucun octet de différence : `maree_cours_eau.py` relancé doit redonner `maree/fleuves.json` identique.

## Limites
Fichiers accordés : `telecharger.py`, `sources/registre.csv`, le commentaire de `maree_cours_eau.py`. Ni `docs/`, ni autre téléchargement, ni cabine. N'arrête que tes propres processus.

## Commit
Sur `chantier/maree_seine` : identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message « Monde, travail en cours vers 0.29.0 — marée de la Seine et plans d'eau : débit de Vernon au registre » ; aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; aucune donnée téléchargée dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_maree_vernon.md`, 10 lignes au plus, terminé par les références. Réponse finale : trois lignes.

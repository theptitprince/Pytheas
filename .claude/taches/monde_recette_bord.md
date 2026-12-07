Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_recette` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_recette.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, branche `chantier/3D` (l'orchestrateur te donne le commit et la version du monde au lancement ; le monde y est construit). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Les deux voies travaillent dans `chantiers\manche_nord` et `chantiers\manche_sud` : n'y écris pas, n'arrête pas leurs processus.

À lire : `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_raccord_256_173.md` (le défaut, chiffré) et `monde_base_256_173.md` (l'échec qu'il a causé avec la fiche pilote `base_large_somme`) ; `docs/30_monde.md` § 7.11 et 7.12.1.

## Le défaut
`outils/monde_recette/recette.py` : `mosaiques` (l. 1426 environ) donne une maille à la tuile qui contient son centre, `valeurs_niveau` (l. 1451) lit la maille qui contient le point ; `altitude_monde` (l. 1471) répond donc jusqu'à 100 m au-delà du bord du monde, sur une moyenne de 200 m, là où `fonds_25` n'existe plus. Une carte qui dépasse les tuiles du monde y est jugée contre un fond qui n'est pas le sien (5 mailles en échec de 7 cm avec `base_large_somme`).

## À faire
- La plus petite correction : dans `fond_niveau()` (l. 484-487 environ) ou au plus près, un point hors de l'union des tuiles de 9 écrites est hors du monde (NaN, non jugé, compté et dit au rapport comme tel). Vérifie tous les lecteurs de `fond()` / `altitude_monde` (zones de profondeur, sondes, points d'isobathe, autres) et chiffre pour chacun ce qui passe en « hors du monde ».
- La preuve doit toujours détecter ses 27 défauts : si un défaut semé tombait hors du monde, dis-le et garde-le détectable.
- Contrôle : `recette --monde` CONFORME (verdict et nombre de contrôles), preuve 27/27, puis `paquet --monde --controle` (le verdict de la recette entre dans `paquet.json`, la version du monde ne doit pas changer). Puis, hors dépôt : produis la fiche pilote `base_large_somme` dans une copie jetable ou montre par un essai équivalent que les 5 mailles qui échouaient passent en « hors du monde ».
- Rien d'autre : ni `monde.py`, ni `derives.py`, ni les fiches, ni les maîtres, ni `docs/`.

**Commit** sur `chantier/3D` : identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message en français commençant par « Monde, travail en cours vers 0.29.0 — recette au bord du monde : » ; aucune mention de l'outil de développement, aucune ligne Co-Authored-By.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_recette_bord.md`, 12 lignes au plus : cause, correction (fichier, lignes), lecteurs touchés et chiffres, recette, preuve, commit. Termine par les références. Réponse finale : cinq lignes.

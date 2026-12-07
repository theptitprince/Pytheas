Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Ponytail ultra : fais le plus petit changement complet. Réemploie l'existant avant d'écrire du code neuf. N'ajoute rien qui n'est pas demandé. Conteste, avant de la faire, toute part de la demande que le besoin ne justifie pas. Ton compte rendu finit par ce qui n'a pas été fait ou vérifié. Applique à la lettre les règles et les décisions d'ETDEL.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`), dans la **voie de l'extrême sud**. Lis les règles des voies, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md`.

## Le défaut
Le code de zone de `base_large_hague` (`config/zones/base_large_hague.toml`, ligne `code = "BLHA"`) est aussi celui de `base_large_havre` (rang 50). Or les identifiants `<code>-<classe>-<numéro>` (§ 7.3.7) doivent être propres à chaque maître. Donne à `base_large_hague` le code **`BLHG`**, libre dans `config/zones/` (vérifie-le).

## Copie
`D:\CLAUDE_CODE\_SIMU\chantiers\manche_ext_sud`, branche `chantier/manche_ext_sud`, au même commit que `chantier/3D` (494a3ca). Son `build\monde` est celui de `chantiers\3D` (ad968053e043). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scratchpad : `C:\Users\Etienne\AppData\Local\Temp\claude\774262282d8ed1b3\2dd73feb-da64-470f-bd02-cd13e8412e45\scratchpad\ext_sud\`.

## À faire
1. Change le code dans la fiche. Refais le maître de `base_large_hague`, ses dérivés et sa cellule XX3LHAGU, avec les outils et dans l'ordre que donne `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_253_174.md`.
   - La cellule reste en **édition 1** : elle n'est livrée nulle part.
   - Dis ce qui change dans le maître et dans la cellule, et ce qui reste aux mêmes octets : géométries et MNT doivent être inchangés. Si la géométrie ou le MNT changent, arrête-toi et dis-le.
   - Les autres cellules restent aux mêmes octets.
2. Monde :
   - `grilles --controle`, relancé s'il s'arrête sur « fonds_25 change » ;
   - `monde --tuile 9/253/174 --controle` ;
   - `donnees_moteur --monde --controle`, puis `paquet --monde --controle` ;
   - `recette --monde`, puis `preuve --monde` ;
   - `paquet --monde --controle` une seconde fois, qui doit garder la même version.

   Attendu : recette CONFORME, preuve passée. Le contrôle des doublons d'identifiants entre maîtres doit passer. Ce qui dure plus de 10 min passe en arrière-plan, par un script à garde `if __name__ == "__main__":`.
3. **Commit** sur `chantier/manche_ext_sud` :
   - identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*` ;
   - message en français, commençant par « Monde, travail en cours vers 0.29.0 — code de zone de base_large_hague : » ;
   - aucune mention de l'outil de développement, aucune ligne Co-Authored-By ;
   - aucun MNT de base dans git.

N'écris que dans ta copie et ton scratchpad. N'arrête que tes propres processus : d'autres sessions font tourner des chaînes Monde. Ne touche ni à `docs/`, ni à `outils/monde_socle/maree_*.py`, ni aux autres fiches.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_code_base_large_hague.md`, 10 lignes au plus :
- le changement ;
- ce qui a changé et ce qui est resté aux mêmes octets ;
- monde, recette, preuve ;
- le commit ;
- ce qui n'a pas été fait ou vérifié.

Termine par les références. Réponse finale : trois lignes.

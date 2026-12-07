<!-- ETDEL © 2026 — tâche monde_chaine_254_171 (voie ouest de la côte anglaise, 28/11/2026) -->
**Règles de travail (ETDEL, 24/11/2026)** : le plus petit changement complet ; rien d'ajouté qui n'est pas demandé. Quand une règle ou une décision d'ETDEL couvre le cas, applique-la telle qu'elle est écrite ; l'écart au réel se dit au compte rendu comme écart connu et accepté. Le compte rendu finit par ce qui n'a pas été fait ou vérifié.

Tu tournes sans personne pour te répondre : ne pose aucune question et note tes choix.

Tu es l'agent `monde_socle` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`) de la **voie ouest de la côte anglaise**. Règles : `monde_voies_regles.md`. Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_ouest_171`, branche `chantier/manche_angl_ouest_171` : `base_solent` préparé, compléments du 28/11 commités. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts : scratchpad, sous-dossier `angl_solent\`.

À lire : la tâche `monde_base_254_171.md` (la phase 2 en est le cœur) et les journaux `monde_base_254_171`, `monde_complements_254_171`, `monde_chaine_254_172`.

**Échéance** : livré conforme le 29/11 à 13 h 30, pour la chaîne D de « monde ». **Nuit accordée par ETDEL** : pas d'heure limite. Tu vas au bout cette nuit, mais tu ne lances rien de lourd le 29 au matin pendant la chaîne C de « monde » sans son accord. Si la chaîne n'est pas finie au départ de la chaîne C, arrête-toi à la fin de l'étape en cours, commite le travail en cours et note l'étape où reprendre.

## 1. Départ sur la tête de chantier/3D
- `git merge 9896e34` (tête de chantier/3D, monde 3b7a7c50344c). Résous les conflits en gardant chantier/3D, plus les seuls ajouts du Solent : `base_solent`, son rang (63 après `base_wight = 61`, ou après `base_poole = 62` si la tête le porte), ses lignes Hampshire et EMODnet commun, et ses tuiles.
- Ne touche ni à `base.toml`, ni à `base_hastings.toml`, ni aux éditions.
- `build\` : recopie-le, par robocopy /MIR, du dossier `build\` que « monde » nomme avec la tête. Recopie aussi les `mnt_maitre.tif` qui ne sont pas dans git.
- `paquet --monde --controle` : disque = manifeste, à la version que « monde » donne.
- MNT de `base_solent` en deux passes aux mêmes octets. S'il change face à celui des compléments, dis pourquoi.
- `derives --zone base_solent` : groupe 1 ok.
- Coutures `base_wight base_solent` et `base_brighton base_solent` : mer égale au bit. `base_brighton` seulement s'il est dans la tête.

## 2. Phase 2 de `monde_base_254_171.md`, telle qu'elle est écrite
- Chaîne en deux passes, recette CONFORME, preuve 27/27.
- Cellules qui changent et pourquoi ; coutures avec BWIG et BBRI ; vues (trois au plus, préfixe `9_254_171_`).
- Table des octets face au monde 3b7a7c50344c, dans `.claude\taches\journal\monde_chaine_254_171_octets.txt`. Mets à part ce qui ne vient pas du Solent.
- Lance en arrière-plan, par un script à garde `if __name__ == "__main__":`, ce qui dure plus de 10 min.

## Commit
« Monde, travail en cours vers 0.29.0 — tuile 9/254/171 : chaîne sur chantier/3D 9896e34 ». Identité theptitprince par la commande (`GIT_AUTHOR_*` et `GIT_COMMITTER_*`), aucune mention de l'outil, aucune ligne Co-Authored-By, aucun MNT ni donnée tierce dans git. N'arrête que tes propres processus. Pas de push.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_chaine_254_171.md`, 15 lignes au plus :
1. départ et conflits ;
2. MNT, dérivés, coutures ;
3. chaîne, monde, recette, preuve ;
4. cellules et table des octets ;
5. vues ;
6. commit ;
7. pour Fable ;
8. ce qui n'a pas été fait ou vérifié.

Références à la fin. Réponse finale : cinq lignes.

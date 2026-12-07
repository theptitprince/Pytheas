Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` de la **voie de la côte anglaise est**. Lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` (Ponytail ultra compris), puis les journaux `journal\monde_base_257_171.md` et `journal\monde_base_255_171.md` (tes deux tuiles). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_est`, branche `chantier/manche_angl_est` : l'orchestrateur y a fusionné la tête de `chantier/3D` donnée par « monde » puis `chantier/manche_angl_est_255` (Brighton) ; le commit de départ est dans le message de lancement. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scratchpad : `angl_est\chaine\`.

**La chaîne va au bout, même la nuit** (PC allumé, ETDEL, 28/11/2026) ; remise attendue le 29/11 à 8 h 30. Tout ce qui dure plus de 10 min en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus : le balisage et la voie ouest (Poole) tournent en même temps sur la machine.

## 0. Point de départ
- Arbre propre ; `build\` et les `maitres\base*\mnt_maitre.tif` de `chantiers\3D` (ou de la copie que « monde » désigne avec sa tête) recopiés dans la copie, sauf `base_douvres`, `base_opale` et `base_brighton`, qui sont les nôtres ; vérifie l'empreinte de chaque MNT face à sa fiche (la fiche de la tête fait foi pour les autres fenêtres, `base_hastings` compris : ff3d9693).
- Conflits de fusion éventuels déjà résolus par l'orchestrateur (version de « monde » pour `base_hastings` et `[[fonds.chenaux]]`).

## 1. `config/monde.toml`
- `[maitres]` : `base_douvres = 91`, `base_brighton = 92` ; les deux en fin de la liste `base`, commentés comme `base_hastings` (voie de la côte anglaise est, date, tuile, cellule).
- `tuiles_9` : `[257, 171]`, `[255, 171]`.
- `tuiles_11` : 9/257/171 → `[1030, 684]`, `[1031, 684]`, `[1029, 685]`, `[1030, 685]`, `[1028, 686]`, `[1029, 686]` ; 9/255/171 → `[1022, 686]`, `[1020, 687]`, `[1021, 687]`, `[1022, 687]`, `[1023, 687]`.

## 2. Dérivés, cellules, couture
- `derives` sur `base_douvres`, `base_opale`, `base_brighton` ; exports XX3DOVER (éd. 1), XX3OPALE (éd. 2), XX3BRIGH (éd. 1), deux exports aux mêmes octets chacun.
- `base_couture` tel qu'il est : douvres/opale, douvres/hastings, douvres/large voisines (9/257/172), brighton/hastings, brighton/large_sussex, brighton/wight (si `base_wight` est dans la tête ; sinon dis-le). Écart connu accepté : Peacehaven (journal 255, section du 28/11). Si la couture douvres/opale ne passe pas, retire `base_opale` des changements (fiche et MNT de la tête) et dis-le : la remise se fait sans Opale.
- `python -m outils.monde_s57.base_balisage --zone base_brighton --compter` (et `base_douvres`) ; s'il trouve des objets, "shom_balisage" et "osm_overpass_manche" au `[mentions].registre` de la fiche, avant l'export.

## 3. Chaîne du monde
`grilles --controle` (deux fois si « fonds_25 change »), `monde --tuile 9/257/171 --tuile 9/255/171` et leurs onze tuiles de 11 `--controle`, `donnees_moteur --monde --controle`, `paquet --monde --controle`, `recette --monde`, `preuve --monde`, `monde --controle`, puis `paquet --monde --controle` à la même version. Attendu : recette CONFORME, preuve complète, disque = manifeste. Relevé des octets (`outils/monde_recette/octets.py` s'il existe) : seules nos trois fenêtres, leurs cellules et les tuiles touchées changent ; liste toute autre différence.

Vues dans `D:\CLAUDE_CODE\_SIMU\captures\monde_tuiles\9_257_171\` et `9_255_171\` : deux au plus par tuile (la tuile vue de haut ; une jointure).

N'écris que dans ta copie, ton scratchpad et les dossiers des vues. Ne touche ni à `docs/`, ni au suivi, ni à `chantiers\3D`, ni à `outils/monde_socle/maree_*.py`, ni aux fiches des autres voies. Outils communs : aucun changement ; si l'un est nécessaire, arrête-toi et dis-le.

**Commit** sur `chantier/manche_angl_est` : identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message « Monde, travail en cours vers 0.29.0 — tuiles 9/257/171 et 9/255/171 : … » ; aucune mention de l'outil, aucune ligne Co-Authored-By ; ni MNT ni donnée tierce.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_chaine_257_255.md`, 15 lignes au plus : départ ; monde.toml ; dérivés et cellules (empreintes) ; coutures ; balisage ; chaîne (monde, recette, preuve, octets) ; commit ; ce qui n'a pas été fait ou vérifié ; références. Réponse finale : cinq lignes, avec la table des octets attendue par « monde » (fenêtres, cellules, version du monde).

<!-- ETDEL © 2026 — tâche : consoles de la timonerie posées dans le dossier d'essai par la construction -->
# Consoles de la timonerie dans le dossier d'essai

Tu es l'agent `interface` ou `navires` selon le cas : ici, la construction de Pytheas (`installation\construire.ps1`). Lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` (règles 10 et 11, « Dossier d'essai »). Personne pour te répondre : décide et note tes choix.

**Constat d'ETDEL (18/11/2026)** : les consoles de la timonerie (modèles 3D Warehouse convertis, `Pytheas\modeles_tiers\passerelles\<nom>\console.glb`, avec `source.toml`) ne se voient plus à ses essais. Deux causes :
1. Depuis un chantier Phileas, la recherche (`ModeleTiers.dossiers()`) ne trouvait pas le dépôt Pytheas : corrigé à part (Phileas `chantier/chalutier` e408d9e), rien à faire ici.
2. **Dossier d'essai** : `D:\CLAUDE_CODE\_SIMU_ESSAI\Pytheas` n'a pas de `modeles_tiers\` ; `construire.ps1` ne le pose pas, et `NOTICE_ZONES_NAVIRES.md` n'en parle pas. Les exe de Phileas cherchent, à côté d'eux : `<exe>`, `<exe>\..`, `<exe>\..\Pytheas`, `<exe>\..\..` (`Phileas\navires3d\modele_tiers.gd`, `dossiers()`), puis `navires\` et `modeles_tiers\` de chacune.

**But** : `construire.ps1` pose les consoles dans `<sortie>\Pytheas\modeles_tiers\passerelles\<nom>\` : `console.glb` et `source.toml` seulement (pas les `.zip` reçus, ni `navires_recus\`). Plus petit changement, dans le style du script (voir comment il traite `monde\` et `navires\`, l. 144-161 et 358), sans jamais supprimer ni écraser un fichier qu'ETDEL a posé (une console déjà présente et identique est laissée ; différente : remplacée, c'est un produit de la chaîne, dis-le au résumé). Résumé de fin de construction : nombre de consoles posées. Une ligne dans `NOTICE_ZONES_NAVIRES.md` (consoles posées par la construction, licence dans `source.toml`, jamais diffusées hors du cercle d'ETDEL).

**Copie de travail, la seule où tu écris** : `D:\CLAUDE_CODE\_SIMU\chantiers\consoles` (Pytheas, branche `chantier/consoles`, depuis `main`). **Ne lance pas la construction vers `_SIMU_ESSAI`** et n'y écris rien. Contrôle : exécute seulement la fonction ou le bloc qui pose les consoles vers un dossier de sortie jetable du dossier de travail (`C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\cd99ee28-162d-408d-916e-f029112a265f\scratchpad\essai_consoles`), deux fois (la seconde ne doit rien recopier), et liste ce qui est posé. Aucun commit, pas de `git stash`, aucun téléchargement. Fichiers `.ps1` : en-tête ETDEL gardé.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\consoles_dossier_essai.md`, 12 lignes au plus : lignes changées, sortie du contrôle, ce qui n'a pas été vérifié, références. Réponse finale : quatre lignes au plus.

## Références
Utilisés : `Pytheas\installation\construire.ps1`, `NOTICE_ZONES_NAVIRES.md` ; `Phileas\navires3d\modele_tiers.gd`. Utiles : `docs/90_organisation.md` (dossier d'essai) ; `docs/40_navires.md` (consoles).

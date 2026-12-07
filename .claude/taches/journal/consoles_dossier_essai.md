# Compte rendu : consoles dans le dossier d'essai
Chantier `chantiers\consoles` (chantier/consoles), rien commité.
- `installation\construire.ps1` (+27 -2) : fonction `PoserConsoles` (console.glb et source.toml de `modeles_tiers\passerelles\<nom>` vers `<sortie>\Pytheas\modeles_tiers\passerelles\<nom>`, identique laissé, différent remplacé = produit de la chaîne) ; appelée par `CopierBibliotheque`, nombre posé dans le résumé ; `modeles_tiers` ajouté aux dossiers mis de côté puis remis autour de PyInstaller (sinon `--clean` l'efface, et un fichier posé par ETDEL serait perdu).
- `installation\NOTICE_ZONES_NAVIRES.md` (+3) : section « Consoles de la timonerie ».
- Contrôle (fonction seule, sortie jetable du scratchpad `essai_consoles`) : 1re passe 5 fichiers posés, 2de passe 0 ; posés : integrated_navigation_system (glb, toml), integrated_navigation_system_court (glb seul, pas de source.toml dans le dépôt), ships_driving_systems_2 (glb, toml).
- Non vérifié : construction complète, remise des gardes `modeles_tiers`, rien écrit dans `_SIMU_ESSAI`. À noter : `integrated_navigation_system_court` n'a pas de source.toml (licence non notée).
## Références
Utilisés : construire.ps1, NOTICE_ZONES_NAVIRES.md, modele_tiers.gd (non relu, décrit par la fiche). Utiles : docs/90_organisation.md, docs/40_navires.md.

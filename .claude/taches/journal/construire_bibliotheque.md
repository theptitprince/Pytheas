# construire_bibliotheque : les scénarios posés dans la sortie survivent à la reconstruction

## Défaut
`construire.ps1` annonçait que `bibliotheque\scenarios` de la sortie gardait ce que l'utilisateur y avait posé ; or PyInstaller recrée tout `Pytheas\` et seuls `config_locale.toml`, `enregistrements`, `monde`, `navires`, `modeles_tiers` étaient mis de côté.

## Correction (Pytheas\installation\construire.ps1)
- `bibliotheque\scenarios` ajouté à la liste des dossiers gardés (même mécanisme, remis même si PyInstaller échoue) ; nom du dossier de garde aplati (`bibliotheque_scenarios.garde`) ; le dossier parent de la remise est recréé.
- `CopierBibliotheque` recopie ensuite les scénarios livrés par-dessus, inchangée ; `cabines` reste refait.
- Commentaires d'en-tête et voisins mis à jour.

## Preuve (construction depuis le chantier, sortie dans `dist\` du chantier, `-SansAndroid`)
- 1re construction : code 0, 10 scénarios livrés dans `bibliotheque\scenarios`.
- Posés : `temoin_utilisateur.toml`, `enregistrements\temoin.txt`. 2e construction : code 0, « bibliotheque\scenarios\ ... garde » ; 11 fichiers dont le témoin, les 10 livrés présents, `temoin.txt` présent, `monde` + `navires` : 2342 fichiers avant et après.

## Non vérifié
Reprise après échec de PyInstaller (chemin du `finally` non exercé) ; construction avec Android ; `construire.bat`.

## Références
- `Pytheas\installation\construire.ps1`, `construire.bat`
- `CLAUDE.md` (Dossier d'essai, règle du 01/12/2026)


## 01/12/2026 : scénarios livrés (décision d'ETDEL : « copie les scénarios »)

Commit 804c038 sur `chantier/construire_livraison` : seul le commentaire de `CopierBibliotheque` change (le code copiait déjà `pytheas\banc_essais\scenarios\*.toml` dans `bibliotheque\scenarios\`). Syntaxe vérifiée (Parser::ParseFile, 0 erreur). Construction non lancée.

### Texte proposé (a) : `CLAUDE.md`, section « Dossiers et travail à plusieurs », règle « Dossier d'essai »
Ajouter à la fin de la règle : « Chaque reconstruction y livre aussi les scénarios livrés (`bibliotheque\scenarios`) et les rendus de carte du monde (`monde\manche\carte`), sans effacer ce qu'ETDEL y a mis (ETDEL, 01/12/2026). »

### Texte proposé (b) : docs
1. `docs/90_organisation.md` § 14.4 (ligne « Dossier d'essai », fin de la phrase « Jamais de copie en miroir… ») : ajouter « Chaque reconstruction livre le monde `manche` (rendus de carte compris), les navires validés et les scénarios livrés (`bibliotheque\scenarios`), sans rien effacer de ce qu'ETDEL y a posé. »
2. `docs/90_organisation.md`, point 2 de la liste « Monde et navires dans le dossier d'essai » (ancrage : « `construire.bat` ne livre ni `monde\` ni `navires\`. Défaut : … ») : remplacer par « `construire.bat` livre `monde\manche` (depuis le 15/11/2026), les navires (depuis le 22/11/2026) et les scénarios livrés dans `bibliotheque\scenarios` (depuis le 01/12/2026), copiés depuis Pytheas, sans miroir. »
3. `docs/50_postes.md` l. 82-83 (ancrage : « Pytheas n'en livre aucun. Enregistrés dans … `bibliotheque/scenarios` (vide) ») : remplacer « Pytheas n'en livre aucun » par « Pytheas livre ses scénarios d'essai dans `bibliotheque/scenarios` » et « (vide) » par « (scénarios livrés) ».
4. `docs/00_cadre.md` l. 27 (ancrage : « Zones et navires se posent à côté du programme, livré vide. Les scénarios sont créés par l'instructeur ; ») : remplacer « livré vide » par « livré sans zone ni navire dans le dépôt (le dossier d'essai les reçoit à la construction) » et compléter « Les scénarios sont créés par l'instructeur » par « ; les scénarios d'essai sont livrés dans `bibliotheque\scenarios` ».

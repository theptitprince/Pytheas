<!-- ETDEL © 2026 — étude : navires absents d'une construction lancée depuis un chantier -->
# Navires absents de `dist\Pytheas\navires\` (construction depuis `chantiers\construire_livraison`)

## 1. Cause exacte
`Pytheas\installation\construire.ps1` ne copie jamais de navire. `CopierBibliotheque` (l. 165-193) fait seulement `New-Item -Force` de `monde\` et `navires\` dans la sortie (l. 184-186), puis **compte** les sous-dossiers (l. 189-190) : le bilan « N navire(s), M zone(s) installes » (l. 192) est un décompte de l'existant, pas une copie. Seul `monde\manche` est copié (robocopy, l. 429-441, bilan « monde\manche copie »).
Les l. 388-417 (mise de côté puis remise de `enregistrements`, `monde`, `navires`, `modeles_tiers` autour de PyInstaller) **préservent** un `navires\` déjà posé dans la sortie. Dans `_SIMU_ESSAI\Pytheas` il existe donc il survit ; dans `chantiers\construire_livraison\dist\Pytheas` (dossier neuf) il n'y a rien à préserver : « 0 navire(s) ».
Le chantier contient pourtant les fiches : `chantiers\construire_livraison\navires\<id>\navire.toml` (fichiers suivis par git) ; les `manifeste.json` et `modele_importe.glb` sont ignorés par git (`.gitignore` l. 7-10) et propres au dépôt principal (ex. `conteneurs_elance` les a dans `_SIMU_ESSAI`). Les `vue_*.png` et `vues.json` sont des liens physiques (nombre de liens 41), non en cause : le script ne les lit pas.

## 2. Voulu ou défaut ?
Défaut (code en retard sur la consigne), pas un choix.
- `docs/90_organisation.md` § 14.4 l. 81 : « Chaque reconstruction livre le monde `manche`, les navires validés et les scénarios livrés » ; l. 172 : « `construire.bat` livre `monde\manche` (depuis le 15/11/2026), les navires (depuis le 22/11/2026)… copiés depuis Pytheas, sans miroir ».
- Le code ne livre que `monde\manche` (0.29.0, en-tête l. 16) et, depuis 804c038 (01/12), les scénarios (en fait copiés depuis 0.24.0). La livraison des navires « depuis le 22/11 » n'existe dans aucun commit : `git log -S navires -- installation/construire.ps1` ne montre que 0.24.0 (création des dossiers vides) ; le journal `construire_livraison.md` propose des textes de doc qui affirment cette livraison sans l'avoir codée.
- « Depuis un chantier : `dist\` du chantier » (§ 14.4, CLAUDE.md) dit où va la sortie, pas qu'elle est vide de navires ; l'en-tête l. 15 annonce « navires\ ... à poser ».

## 3. Origine des navires de `_SIMU_ESSAI`
Pas du script. `_SIMU_ESSAI\Pytheas\navires\` date du 11/11/2026 (création des dossiers 00:16-00:17), contenu figé du 12/11 (`navire.toml` de `ferry_eflexer` : 56 669 octets, 12/11 ; la fiche actuelle du dépôt en fait 58 419, 01/12). Ils y ont été posés à la main lors de la livraison 0.24.0 puis conservés par le mécanisme de mise de côté (l. 388-417). Aucune trace d'une copie récente dans `.claude\taches\journal\` (`essai_exe_manche.md` constate seulement « 18 navires » déjà présents). Corollaire : les fiches du dossier d'essai sont **périmées** par rapport à `Pytheas\navires`.

## 4. Plus petite correction (non codée)
Dans `CopierBibliotheque`, avant le décompte (l. 189), une copie sans miroir, sur le modèle du monde, avec les mêmes exclusions que le dépôt :
`robocopy "$racine\navires" "$sortie\navires" /E /A-:R /NFL /NDL /NJH /NP` (code >= 8 : `throw`), sans `/MIR` ni `/PURGE` pour ne rien effacer de ce qu'ETDEL y a posé. Écrase les fiches par celles du dépôt (voulu : « navires validés »).
Point à trancher avant : robocopy copie aussi, depuis un chantier, les liens physiques `vue_*` comme fichiers ordinaires (sans problème) ; mais `manifeste.json` et `modele_importe.glb` n'existent pas dans un chantier (non suivis par git) : une construction depuis un chantier livrera des navires sans modèle 3D importé, sauf à ajouter la source `Pytheas\navires` du dépôt principal (ou lien) pour ces fichiers. À décider par l'orchestrateur ; aussi, corriger ensuite les docs si la livraison reste à la charge de l'orchestrateur.

## Références
Documents utilisés : `Pytheas\installation\construire.ps1` (l. 15-16, 165-193, 380-441) ; `docs\90_organisation.md` § 14.4 (l. 81, 172) ; `CLAUDE.md` (règle « Dossier d'essai ») ; `.claude\taches\journal\construire_livraison.md`, `essai_exe_manche.md` ; `.gitignore` du chantier ; journal de construction `scratchpad\construire.log`.
Documents utiles : `Pytheas\installation\NOTICE_ZONES_NAVIRES.md`.

## Correctif (01/12/2026)
`CopierBibliotheque` (installation\construire.ps1) copie maintenant `navires\` du dépôt de construction vers la sortie : `robocopy /E /A-:R`, sans `/MIR` (rien d'effacé), échec si code >= 8. Depuis un chantier, second passage depuis `Pytheas\navires` du dossier principal avec `/XC /XN /XO` (seuls les fichiers absents du chantier : `manifeste.json`, `modele_importe.glb`...). Le bilan dit le nombre de navires copiés, combien de fichiers viennent du dossier principal et la date du plus ancien `navire.toml` ; plus de « installes » ni de décompte de zones (il était calculé avant la copie de `monde\manche` : « 0 zone »).
Preuve : construction depuis `chantiers\construire_navires` vers son `dist\` (code 0). Bilan : « 18 navire(s) copie(s) (18 present(s), dont 0 fichier(s) absents du chantier pris dans ...\Pytheas\navires, navire.toml le plus ancien du 01/12/2026) ». SHA-256 `dist\Pytheas\navires` (90 fichiers) contre `Pytheas\navires` : 87 identiques, 3 différents (`navire.toml` de ferry_pride_of_kent, ferry_barfleur, ferry_cote_d_opale) parce que `main` a avancé (dd55d96, contour_trois) pendant la construction : le chantier est à 5a52993. Aucun fichier en lecture seule. `Pytheas.exe serveur --scenario manche_eflexer_maquette --duree 3` : code 0.

### Ce que la construction ne met pas à jour (préservé sans rafraîchissement depuis la source)
Préservation : l. 388-399 (mise de côté avant PyInstaller) et 413-417 (remise) de `enregistrements`, `monde`, `navires`, `modeles_tiers`.
- `monde\` hors `manche` (l. 429-441 : seul `monde\manche` est copié, `/MIR`) : `essai`, `le_havre`, `port_2000` ne sont jamais copiés ; dans un dossier neuf (chantier) ils manquent, dans `_SIMU_ESSAI` ils restent à leur version d'origine, périmés.
- `monde\manche\carte` (l. 435-439) : copié sans purge ; un rendu retiré de la source reste dans la cible (voulu, clé de rendu).
- `modeles_tiers\navires_recus` : jamais copié (préservé seulement) ; les modèles 3D sources reçus ne sont pas livrés, seul `navires\<id>\modele_importe.glb` l'est.
- `modeles_tiers\passerelles` (`PoserConsoles`, l. 143-163) : seuls `console.glb` et `source.toml` sont posés ; tout autre fichier du dossier est ignoré ; un fichier retiré de la source reste dans la cible. Depuis un chantier, le dossier est une jonction vers le principal (non vide ici, 5 fichiers posés).
- `modeles_tiers\LISEZMOI.md` : jamais copié.
- `enregistrements` : voulu (rapports de l'utilisateur).
- `bibliotheque\scenarios` (l. 171-178) : copié sans rien effacer ; un scénario retiré de la source reste.
- `config_locale.toml` : gardé, jamais remplacé (voulu ; seul le modèle `.exemple` est copié).
- `navires\` (nouveau) : un navire ou un fichier retiré de la source reste dans la cible (sans `/MIR`, voulu).
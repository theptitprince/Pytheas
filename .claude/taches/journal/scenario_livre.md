<!-- ETDEL © 2026 — compte rendu : un seul scénario livré, l'entrée du port du Havre (17/12/2026) -->
# Un seul scénario livré : entrée du port du Havre — compte rendu

Chantier `chantiers\scenario_livre`, branche `chantier/scenario_livre`. Tâche : `.claude/taches/scenario_livre.md`.

## État pour une reprise (17/12/2026, 21 h)
- Commités sur la branche : `abce51a` (construction : un seul scénario livré, les dix anciens retirés par leur nom), `e583ace` (scénario et son essai), plus ce compte rendu. Rien en cours, aucun fichier non commité, aucun processus laissé.
- Reste dû : **la construction d'essai réelle**, une seule, de jour : depuis `chantiers\scenario_livre\Pytheas`, `installation\construire.bat sans_pause` (en arrière-plan). Sortie vérifiée à la lecture du script (l. 86-94) : le `.git` du chantier est un fichier, donc `$dist` = `chantiers\scenario_livre\Pytheas\dist`, jamais `_SIMU_ESSAI`. Avant de lancer, garnir `chantiers\scenario_livre\Pytheas\dist\Pytheas\bibliotheque\scenarios\` des dix anciens noms, d'un faux `scenario_etdel.toml` et du piège `manche_ferry_215_maquette_etdel.toml` ; attendu : il reste `entree_du_havre_ferry_215.toml`, `scenario_etdel.toml` et le piège, et le résumé dit « 10 ancien(s) scenario(s) retire(s), 1 scenario(s) livre(s) ». À lancer sur l'ordre de l'orchestrateur.
- Puis : lignes de `CLAUDE.md` et de `docs/` à poser par l'orchestrateur (plus bas) ; fusion à la demande d'ETDEL.

## Ce qui est fait
1. **Scénario** `Pytheas/bibliotheque/scenarios/entree_du_havre_ferry_215.toml` (agent `scenarios`), « Entrée du port du Havre — Ferry 215 m », zone `manche`, environnement repris de `manche_ferry_215_maquette.toml`. Le dossier `Pytheas/bibliotheque/scenarios` est neuf : c'est la source des scénarios livrés, à côté de `cabines` ; en développement il est aussi celui que lit `bibliotheque.dossiers_scenarios_livres()`, le scénario y est donc proposé comme dans le compilé.
2. **Construction** `Pytheas/installation/construire.ps1`, `CopierBibliotheque` : ne copie plus `pytheas\banc_essais\scenarios\*.toml` mais les `.toml` de `bibliotheque\scenarios` du dépôt ; avant la copie, retire de `<sortie>\bibliotheque\scenarios` les dix anciens scénarios livrés par leur nom exact (liste dans le script, sans joker) ; tout autre fichier est gardé ; le résumé dit combien ont été retirés et livrés. L'`--add-data` des scénarios du banc dans l'exe est gardé : le banc de `Pytheas.exe` les lit (`pytheas/banc_essais/essais_j5.py` l. 238, chemin relatif à son module). Les dix noms de la liste sont exactement ceux présents dans `_SIMU_ESSAI\Pytheas\bibliotheque\scenarios` (lu en lecture seule), aucun reste plus ancien.
3. **Citations** : aucun README, notice, outil ni test ne lisait `bibliotheque\scenarios\<ancien nom>` dans le compilé ; les tests, `REPRISE.md` l. 99 et `CLAUDE.md` l. 50 pointent vers les chemins du dépôt et restent. `CHANGELOG.md`, « En cours » : une ligne ajoutée.
4. **Essai** `Pytheas/tests/scenarios/test_scenario_livre.py`, hors réseau.

## Ce qui est prouvé (rejoué par l'orchestrateur)
- `.venv\Scripts\python.exe -m pytest tests/scenarios/test_scenario_livre.py -q -p no:cacheprovider` : **4 passed in 225,37 s**, 0 sauté. Le scénario se lit et se vérifie ; l'exercice se crée et avance 30 000 pas (10 min) sans ordre ; aucun figeage ni événement `figeage`, `bouee` ou `defense` (contact) ; les trois navires à quai gardent position et cap au bit près, arrêtés, `a_quai` ; le ferry garde son erre ; le porte-conteneurs est passé à l'Ouest de plus de 500 m, distance minimale au ferry supérieure à 100 m.
- Les genres d'événement de l'essai couvrent tous les contacts de `pytheas/serveur/contacts.py` : échouage, abordage et ouvrage heurté figent le navire (événement « figeage », `discrets["fige"]`), défense surchargée (« defense »), bouée touchée (« bouee »).
- Citations des dix anciens noms (grep des dix, `Pytheas/pytheas`, `Pytheas/installation`, `Phileas`, `.py .gd .ps1 .bat .toml .cfg .tscn`) : seulement le banc (`essais_j5.py`, chemin de son module), un commentaire de `publication.py`, la liste de retrait de `construire.ps1` et `Phileas/outils/verifier_tuiles_monde.gd` (coordonnées du départ, pas le fichier) ; aucun lanceur ni accueil ne résout un scénario par défaut par son nom.
- `construire.ps1` : analyse syntaxique PowerShell, 0 erreur ; logique de retrait jouée sur faux dossiers (fonction `CopierBibliotheque` extraite du fichier par l'AST, `Executer` et `PoserConsoles` bouchonnés ; script `preuve.ps1` du brouillon de session) : sortie « 10 ancien(s) scenario(s) retire(s), 1 scenario(s) livre(s) … », restent `entree_du_havre_ferry_215.toml`, `manche_ferry_215_maquette_etdel.toml`, `scenario_etdel.toml`.

## Ce qui est rapporté sans être rejoué
- Lancement réel par l'agent (ports TCP 47450, UDP 47451, `--duree 620`, `--sans-nmea`, enregistrements dans un brouillon) : « PRET tcp=47450 udp=47451 », 30 999 pas, heure de simulation 00:10:19.98, calcul moyen 4 050 µs, max 23 054 µs, retard max 56,7 ms, code 0 ; `anomalies.jsonl` : seulement deux événements de route du porte-conteneurs (points 0 et 1, aux mêmes pas que hors réseau) ; ni figeage, ni perte, ni alerte ; position finale du ferry identique au calcul hors réseau.
- Croisement : à 7 min 01 s, 126 m de centre à centre (environ 85 m de flanc à flanc), bâbord sur bâbord, chacun sur son côté tribord.

## Ce qui n'est pas vérifié
- La construction réelle (reportée au jour, voir la reprise).
- Le trafic au-delà de 10 min : aucun chalutier n'atteint son premier point (environ 36 min au Nord, 25 min au Sud), le porte-conteneurs n'atteint pas son dernier point ; les virages des triangles de pêche (environ 160°) ne sont pas exercés. Une passe d'environ 75 min simulées fermerait ce point.
- Autres marées : la tenue sans barreur ne vaut qu'à la pleine mer livrée ; à PM+3 h le courant s'inverse et porterait le ferry vers LH13.
- Zones réglementées (pêche, mouillage) non consultées pour les chalutiers.
- Aucune vue en cabine : rien n'a été regardé dans Phileas.
- Liste des scénarios en développement : `Pytheas/bibliotheque/scenarios` existe maintenant dans le dépôt, la salle propose donc ce scénario aussi hors compilé ; aucun essai hors réseau n'attend une liste vide (grep de `tests/`) ; les essais qui ouvrent des ports n'ont pas été joués.

## Choix nautiques, à juger par ETDEL
Méthode : positions en Lambert Manche lues sur les maîtres, passées en WGS84 par `PlanMonde.vers_wgs84` ; cap vrai = cap grille + γ (`PlanMonde.convergence`) ; fonds de la grille du monde ; axe de référence : route recommandée LHV-RECTRC-0001 du maître du Havre (cap grille 105,707°). Mer plate, sans vent, visibilité 50 milles, coefficient 95, pleine mer du Havre au début (comme la maquette) ; date par défaut de l'exercice (21/06/2026, 10 h UTC), de jour.

| Navire | Modèle | Départ et route | Vitesse | Source |
|---|---|---|---|---|
| propre (joué) | `ferry_215` | entre LH10 et LH11/LH12, 1 300 m avant l'origine de l'axe RECTRC, 200 m au Sud de l'axe, 1,9 km de LH14 ; cap vrai 106,747° ; barre 0, sans route | 8 nœuds | axe RECTRC ; vitesse de la maquette |
| porte_conteneurs_sortant | `conteneurs_396` | 300 m en dedans de la porte LH15–LH2000 sur l'axe du chenal de Port 2000, puis entre LH13 et LH14, puis vers le large entre LH7/8 et LH5/6, 90 m au Nord de l'axe ; fin « continuer » | 11 nœuds `# ESTIME` | LH15 BASE-BOYLAT-0027, LH2000 LHV-BOYCAR-0001 ; seul modèle qui demande Port 2000 (tirant d'eau 14,5 m, dragué à 15,1 m PDM-DRGARE-0001) |
| a_quai_port_2000_poste_4 | `conteneurs_294` | quai du Havre, poste PDM-BERTHS-0004, collé à sa face | 0 | souille 16,1 m PDM-DRGARE-0003 |
| a_quai_port_2000_poste_9 | `conteneurs_176` | poste PDM-BERTHS-0009 | 0 | souille 15,6 m PDM-DRGARE-0004 |
| a_quai_roger_meunier | `roulier_199` | quai Roger Meunier, poste RMN 2 LHV-BERTHS-0002 | 0 | souille 9,3 m LHV-DRGARE-0004 ; type de navire `# ESTIME` |
| chalutier_nord | `chalutier_20` | triangle hors chenal, à 2 km et plus du bord Nord, fonds 15,5 à 16 m ; statut `peche`, fin « boucler » | 3 nœuds `# ESTIME` | chalut de fond, 3 à 4 nœuds |
| chalutier_sud | `chalutier_24` | triangle à 1,1 à 2,3 km du bord Sud, fonds 12,5 à 14,7 m ; `peche`, « boucler » | 3 nœuds `# ESTIME` | idem |

Remarques :
- Le ferry part hors du fond dragué : LHV-DRGARE-0001 s'arrête à x = 600 000 m (bord du maître du Havre) et aucun fond dragué n'est porté plus à l'Ouest ; il part dans le chenal balisé par 18,2 m de fond (15 m au moins sur sa route) et entre dans le dragué vers 5 min 30 s. Il est placé au Sud de l'axe parce que le courant de pleine mer du monde porte au Nord en travers du chenal (0,55 m/s au départ) : sans barreur, il dérive d'environ 180 m et finit à 20 m au Sud de l'axe par le travers de LH13.
- Aucune clé de scénario ne met le pilote en service au départ (`mode` est le mode de la machine) ; d'où le départ choisi pour que la ligne droite reste sûre.
- Bord à quai des navires à quai : `# ESTIME` (au choix).
- Questions ouvertes proposées pour `docs/50_postes.md` (défaut entre parenthèses) : vitesse de sortie du porte-conteneurs (11 nœuds) et de chalutage (3 nœuds) ; navire au quai Roger Meunier (roulier de 199 m) ; écart du croisement dans le chenal (126 m de centre à centre).

## Lignes proposées pour `CLAUDE.md` et `docs/` (à poser par l'orchestrateur)
- `CLAUDE.md` l. 71, fin : « Chaque reconstruction y livre aussi les scénarios livrés (`bibliotheque\scenarios`) et les rendus de carte… » → « Chaque reconstruction y livre aussi le seul scénario livré, « Entrée du port du Havre — Ferry 215 m » (`bibliotheque\scenarios\entree_du_havre_ferry_215.toml` ; les scénarios du banc ne sont plus copiés, les dix livrés jusqu'au 17/12/2026 y sont retirés par leur nom ; ETDEL, 17/12/2026), et les rendus de carte du monde (`monde\manche\carte`), sans effacer ce qu'ETDEL y a mis (ETDEL, 01/12/2026). »
- `docs/00_cadre.md` l. 27 : « les scénarios d'essai sont livrés dans `bibliotheque\scenarios` » → « un seul scénario est livré dans `bibliotheque\scenarios`, l'entrée du port du Havre avec le ferry de 215 m (ETDEL, 17/12/2026) ; les scénarios d'essai restent au banc ».
- `docs/50_postes.md` l. 82 : « Pytheas livre ses scénarios d'essai dans `bibliotheque/scenarios` » → « Pytheas livre un seul scénario dans `bibliotheque/scenarios`, l'entrée du port du Havre (Ferry 215 m) ; les scénarios du banc restent dans le dépôt » ; et les trois questions ouvertes ci-dessus.
- `docs/90_organisation.md` l. 162 : « …et les scénarios livrés dans `bibliotheque\scenarios` (depuis le 01/12/2026) » → « …et le seul scénario livré, `entree_du_havre_ferry_215`, dans `bibliotheque\scenarios` (depuis le 17/12/2026) ». La l. 81 parle de « scénarios livrés » : → « le scénario livré ».

## Vu ailleurs, non corrigé
- `Pytheas/pytheas/commun/bibliotheque.py` l. 524 (fichier d'un autre chantier) : docstring « bibliotheque/scenarios (vide : rien n'est livré) », devenue fausse.
- Les maîtres ne portent aucun fond dragué à l'Ouest de x = 600 000 m (chenal LH5–LH12) : à confirmer côté monde.
- Les événements de route du trafic sont rangés dans `anomalies.jsonl` du journal de session : nom trompeur pour un événement normal.
- L'essai ajoute environ 3 min 45 s à la suite complète.
- Avec le chantier `scenarios` (scénarios livrés supprimables) : supprimer ce scénario depuis un serveur de développement effacerait un fichier versionné du dépôt.
- Commentaires réécrits de `CopierBibliotheque` sans accents (depot, copies, modele, cree, resume) : à reprendre à la prochaine retouche du fichier.

## Références
**Documents utilisés** : `CLAUDE.md` (règles 9 et 10, dossier d'essai) ; `docs/00_cadre.md` § 2 ; `docs/50_postes.md` § 9.3, § 10.1 ; `.claude/taches/scenario_livre.md` ; `Pytheas/installation/construire.ps1` ; `Pytheas/pytheas/banc_essais/scenarios/manche_ferry_215_maquette.toml` ; `Pytheas/pytheas/commun/bibliotheque.py` ; `Pytheas/pytheas/serveur/scenario/exercice.py` (`accoster`) ; `Pytheas/tests/scenarios/test_trafic_a_quai.py` ; maîtres du monde `manche` (LHV-RECTRC-0001, LHV-DRGARE-0001/0004, LHV-BOYLAT-0003/0005, LHV-BOYCAR-0001, BASE-BOYLAT-0027, PDM-DRGARE-0001/0003/0004, PDM-BERTHS-0004/0009, LHV-BERTHS-0002).
**Documents utiles** : `docs/30_monde.md` § 7.12 ; `docs/90_organisation.md` § 14 ; `.claude/taches/journal/pytheas_scenarios_manche.md`, `quai_manche.md`, `trafic_a_quai_*.md` ; `Pytheas/CHANGELOG.md`, « En cours ».

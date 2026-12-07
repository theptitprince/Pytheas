Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`. Lis dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` les comptes rendus `monde_hauteurs_mns_maitre.md`, `monde_teintes_facades.md` (point « À écrire par monde_s57 »), `monde_modeles_notables.md`, `monde_horizon_au_maitre.md` (la méthode d'entrée des modèles aux maîtres), et `monde_passe_google_earth_bassins_port_2000.md` (cuves de la CIM).

Tu es seul à écrire dans `outils/monde_s57/`, dans les fiches et dans les maîtres du Havre et de Port 2000. Fais les quatre points dans l'ordre, puis une seule chaîne à la fin.

## 1. Source des hauteurs reprises
Pour chaque bâtiment dont la hauteur est reprise au LiDAR HD (registre de la tâche des hauteurs), le `SORIND` doit le dire : la BD TOPO pour l'emprise, et le LiDAR HD de l'IGN, avec son millésime, pour la hauteur (règle 9).

## 2. Styles des murs (`bati.styles`)
Applique la correction décrite dans `monde_teintes_facades.md` :
- « brique » garde son sens de gros murs ;
- un mot neuf, `brique_apparente`, vient de `[terre.bati].parements` de la fiche (cleabs, mot, source) ou d'OSM `building:material=brick` (ODbL) ;
- un bâtiment dont `usage_1` n'est pas « Résidentiel » n'hérite pas des logements voisins et n'entre pas dans `frequents` ; son défaut est bardage s'il est industriel, sinon béton (`# ESTIME`).

Donne la répartition des styles avant et après. N'écris aucun parement au jugé : la table `parements` reste vide tant qu'aucune source ne nomme un bâtiment.

## 3. Modèles notables aux maîtres
Les 24 modèles neufs et les 4 reprises sont dans `build/banque_neufs/` : Cloche des Dockers, CMA CGM, Siemens Gamesa, terminal croisières. Fais pour eux ce qui a été fait pour les huit de l'horizon :
- fiche versionnée dans `banque/remarquables/`, entrée au catalogue, cote d'origine au seul `charte.origine_ign69_m` ;
- `[[terre.ajouts]]` au maître de leur patch (`BUISGL_P`, `CONVIS = 2`, ou `hors_patch` s'il le faut) ;
- bâti recouvert exclu dans les deux maîtres, avec le motif « déjà dans le modèle <nom> ».

Pour les 4 reprises, remplace leurs copies dans `banque/remarquables/`.

Pose aussi le phare, la tour radar et le pylône de la Hève, d'après la bibliothèque d'ETDEL (`x3d_modele`), comme les autres amers de Sainte-Adresse. Le compte rendu des modèles note que la tâche croise les noms de la tour radar et du pylône : vérifie lequel est lequel, par la hauteur et la position. Les modèles des bords de Seine (`build/banque_neufs_seine/`) n'entrent pas : ils attendent le maître de l'estuaire.

## 4. Sol sous les cuves de Port 2000
Sous 33 des 58 cuves de la CIM, le MNT maître garde le volume des cuves : jusqu'à 25,7 m. Le sol du monde y est faux, et les grilles du moteur aussi. Dans l'outil qui fait le MNT maître, remplace le MNT sous l'emprise de chaque réservoir (`SILTNK` ou bâti réservoir) par le sol de son pourtour : une mesure robuste sur un anneau autour de l'emprise, `# ESTIME` avec sa raison, comme on le ferait pour une dalle. Vérifie que rien ne change ailleurs, maille par maille, et que le MNT dans le contour d'eau ne change pas.

## Chaîne et contrôles
Sauvegarde les maîtres et les MNT avant d'écrire. Lance la chaîne des deux maîtres jusqu'aux cellules, en **édition 4**, avec deux passes aux mêmes octets. Fais la comparaison table par table avec l'état d'avant (`C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\2019d350-6900-4e98-bde0-12f06637eeaa\scratchpad\cmp.py`) : seuls les changements des points 1 à 4 doivent apparaître. Les six estrans connus du Havre restent les seuls rouges à `releve_carte --cellule`.

**Fichiers** : `outils/monde_s57/`, fiches et maîtres du Havre et de Port 2000, `banque/remarquables/`, `banque/catalogue.json`, `sources/registre.csv`, sorties de ces maîtres sous `build/`. Ne touche pas `outils/monde_3d/` ni `outils/monde_recette/`. Ne lance ni `grilles`, ni `monde`, ni `paquet`, ni la recette. Aucun commit, aucun téléchargement. N'arrête que tes propres processus, par leur PID. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_maitres_integration_1.md`, 20 lignes au plus. Réponse finale : six lignes au plus, avec les md5 des cellules.

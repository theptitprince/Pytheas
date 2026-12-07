ETDEL © 2026 — tâche : radar, départ sans image périmée (voie A de radar_depart_etude, 25/11/2026)

Tu tournes sans personne pour te répondre : en cas de doute, applique le défaut écrit ici et note-le au rapport.

**Règle (ponytail ultra, ETDEL)** : le plus petit changement complet ; réemploi de l'existant ; rien d'ajouté qui ne soit demandé ; le compte rendu finit par ce qui n'a pas été fait ou vérifié.

## Décision (orchestrateur général, 25/11/2026)
Voie A de `journal\radar_depart_etude.md`. Quand le vidage de la file d'entrée du processus radar la trouve pleine (instantanés jetés pendant la préparation de la grille grossière, ou décrochage de plus de 5 s), aucun lot ne se calcule sur l'instantané périmé. Le radar attend l'instantané suivant, frais, et reprend au gisement courant de l'antenne, sans tour de rattrapage. Quand la file n'est pas pleine, rien ne change. Voies B, C et D écartées.

## Copie et périmètre
- `D:\CLAUDE_CODE\_SIMU\chantiers\radar_latence`, branche `chantier/radar_latence` (20418bf).
- Un seul fichier de code : `pytheas/serveur/capteurs/radar/processus.py`. Plus un essai dans `tests/capteurs/` (hors git, suite rapide, non marqué `lent`).
- Python : `D:\CLAUDE_CODE\_SIMU\Pytheas\.venv\Scripts\python.exe`, `PYTHONPATH` sur la copie, `pytheas.__file__` vérifié.
- Ports 47340 à 47343 seulement : un autre agent mesure sur 47330 à 47333. N'arrête que tes propres processus.
- Le harnais du scratchpad (`...\scratchpad\radar_latence\harnais\`) est réemployable. Fais-en une copie si tu le modifies : l'autre agent s'en sert.
- Aucun commit : l'orchestrateur commite.

## Essai (suite rapide)
- File pleine au vidage : aucun lot sur l'instantané périmé ; à l'instantané frais suivant, le lot part du gisement courant et ne rattrape pas de tour.
- File non pleine, sauts ordinaires compris : rayons identiques à l'avant (même suite de lots, mêmes octets).

## Preuves
1. **Identité au bit en régime**, avant/après, sur `le_havre` et `manche` (1,5 et 6 M). Par empreinte de la vidéo sur une suite d'instantanés sans file pleine : réemploie le contrôle par empreintes de `radar_fenetre_fine.md`.
2. **Départ avant/après** sur C et Cm à 6 M, deux passages chacun, avec le harnais : sautés, retard de l'image au plus et en médiane, lots au plus. Effet attendu : un retard au départ qui passe de 5,6 à 6,8 s à moins de 0,2 s. Le PC est chargé : note la charge, et c'est admis.
3. **Faits à dire**, sans rien changer :
   - ce que l'écran de Phileas Radar montre pendant les 10 s de la grille grossière (rien, l'image précédente, autre) ;
   - si la grille grossière est reconstruite à chaque message « exercice » sur le même monde.
4. Suite rapide : `pytest -m "not lent" -q -p no:cacheprovider` dans la copie, résultat en chiffres.

## Rapport
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\radar_depart_file.md`, 30 lignes au plus : diff (lignes), essai, preuves chiffrées, les deux faits, non vérifié ; références en fin. Réponds en 10 lignes.

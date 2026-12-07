ETDEL © 2026 — tâche : scénarios du Havre et de Port 2000 sur le monde manche (23/11/2026)

## But
ETDEL ne garde que le monde `manche` (22/11/2026) : les scénarios des anciennes zones `le_havre` et `port_2000` passent sur `manche`. Les écarts entre les anciennes zones (édition 3) et `manche` (édition 4) sont expliqués et vérifiés (bassins entrés dans les maîtres ; relief à terre de l'ancienne zone faux) : `manche` fait foi.

## Copie
`D:\CLAUDE_CODE\_SIMU\chantiers\pyramide`, branche `chantier/pyramide` (8f15b46). Monde `chantiers\pyramide\monde\manche\` (1c1ef0a3d43e). N'écris jamais dans `Pytheas\` ni `_SIMU_ESSAI`. Ports 47310/47311. Ne touche pas au radar (`pytheas/serveur/capteurs/radar/`), ni à `zone.py`, `bathymetrie.py`, `protocole.py`.

## À faire
1. Dans `pytheas/banc_essais/scenarios/` : `le_havre_eflexer_maquette.toml`, `port_2000_eflexer_maquette.toml`, `port_2000_eflexer_eure.toml` : `zone = "manche"`, positions WGS84 inchangées. Dans leur section `[environnement]`, comme dans `manche_eflexer_maquette.toml` (commit 55fa1cc) : retirer `maree_m = 4.79` et les deux lignes de commentaire au-dessus, mettre à la place exactement :
```
# Marée du monde (maree/ du monde manche : scénarios VE et ME, Seine, plans d'eau) ; maree_monde.py.
# Choix d'exercice, à régler par l'instructeur : vives-eaux (coefficient 95, scénario VE de Monde), PM du Havre au début de l'exercice.
maree_coefficient = 95.0
maree_port = "Le Havre"
maree_pm_h = 0.0
```
2. **Position de départ** de chaque navire de ces scénarios : en eau dans `manche`, à distance des faces de quai et des obstacles de contact de l'édition 4 (un poste réglé contre un quai de l'édition 3 peut maintenant toucher). Donne pour chacun la distance au plus proche obstacle et le fond sous la quille ; si un départ touche, dis-le sans le déplacer.
3. Chaque scénario se charge et tourne 30 s sans contact ; surélévation au départ au Havre ≈ 7,9 m au-dessus du ZH.
4. Essais hors git qui comparent `manche` aux anciennes zones (`tests/noyau/test_monde_pyramide.py` : `test_fonds_egaux_aux_zones`, `test_memes_quais` ; `tests/hydro/test_quai_monde.py`, `tests/noyau/test_monde_carte_radar.py` qui lisent `le_havre`/`port_2000`) : repointe sur `manche` ce qui a un sens, retire les comparaisons aux anciennes zones devenues sans objet ; dis lesquels.
5. Cherche toute autre référence à `le_havre` ou `port_2000` dans le code et les scénarios suivis (`git grep`) et liste-la ; ne change que les scénarios ci-dessus et les essais.
6. Commit : identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message « Pytheas, travail en cours vers 0.29.0 — scénarios du Havre et de Port 2000 sur le monde manche : … » ; aucune mention de l'outil de développement, aucune ligne Co-Authored-By. Pas de push, pas de fusion. Le fichier non suivi `manche_chalutier_maquette.toml` n'est pas à toi : ne le commite pas.

## Rapport
`.claude\taches\journal\pytheas_scenarios_manche.md`, 25 lignes au plus, références à la fin.

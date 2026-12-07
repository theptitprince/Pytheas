Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu travailles pour l'orchestrateur du monde du simulateur d'ETDEL, sur le moteur (Pytheas), dans la copie `D:\CLAUDE_CODE\_SIMU\chantiers\pyramide` (branche `chantier/pyramide`, 047ffa3). Lis d'abord `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, `docs/00_cadre.md` § 4.5 à 4.8, dans `docs/30_monde.md` le § 7.12.1, « Grilles du relief et des fonds » (le dernier point, « Fonds de la base pour le moteur, à 25 m », est la décision à appliquer), puis les comptes rendus `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\pytheas_monde_pyramide.md` (le chargement du monde aujourd'hui) et `monde_pyramide_fonds_base_etude.md` (variante E ; scripts de l'étude dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\fonds_base_etude\`, `finales.py` pour E).

## But
Le monde `chantiers\pyramide\monde\manche` porte dans chaque tuile de niveau 9 `fonds_25.json` et `fonds_25.bin` : le MNT de la base à 25 m, au même format que `altitude.*`. `BathymetrieNiveaux` (`pytheas/commun/bathymetrie.py`, `depuis_tuiles`) doit les lire comme **un niveau de plus, de pas 25**, entre le 13 et le 11 : la règle reste « le niveau le plus fin dont les quatre nœuds existent répond ». Le plus petit changement qui fait cela.

Doit rester **inchangé**, contrôlé avant et après :
- le message « zone » envoyé aux postes, à l'octet (le protocole et la carte appartiennent à l'autre orchestrateur) : `pas_grille_message`, emprise, isobathes ;
- la cote hors du monde (41,37 m au ZH : la plus profonde du niveau 9 de `altitude.*`, pas de `fonds_25`) ;
- les fonds dans les contours de `le_havre` et `port_2000` : égaux à ceux d'aujourd'hui (et des zones livrées) à 2e-12 m près, faces de quai (32) et obstacles de contact (249) inchangés ;
- `fonds_25.*` jamais poussé aux postes (fichier secondaire seulement, comme `altitude.*`).

**Fichiers** : `pytheas/commun/bathymetrie.py` ; `pytheas/commun/zone.py` seulement si le nouveau fichier doit entrer dans la liste `grilles` (vers la ligne 749). Rien d'autre ; `protocole.py` jamais. Aucun commit. Essais : `tests\noyau\` du chantier (hors git), comme ceux d'aujourd'hui.

## Contrôles (à lancer toi-même)
- Hors des contours, lu comme le moteur sur les mailles de 25 m de la base : la carte `XX3SEINE` n'est plus jamais plus profonde que le fond aux niveaux 11 et 9 ; il ne reste que les écarts des niveaux 13 et 15, ceux que l'étude donne pour E (205 mailles en lecture moteur ; à la maille 169 : 15 : 8, 13 : 161). Un autre nombre veut dire que ce n'est pas E : compare aux scripts de l'étude, ne règle rien à la main.
- Serveur lancé 10 s sur `pytheas\banc_essais\scenarios\manche_eflexer_maquette.toml` (`--port-tcp 0 --port-udp 0 --sans-journaux --sans-nmea`) : code 0, temps de calcul par pas.
- Mémoire et durée de chargement du monde, avant et après (une mosaïque par niveau sur sa boîte : dis combien pèse le niveau de 25 m).

Python : `D:\CLAUDE_CODE\_SIMU\Pytheas\.venv\Scripts\python.exe`, depuis `chantiers\pyramide` (pose `PYTHONPATH` sur le chantier si tu lances hors de lui).

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\pytheas_fonds_25.md`, 30 lignes au plus : lignes changées, sortie réelle des contrôles, mémoire et chargement, ce qui est douteux, puis les références. Ta réponse finale : six lignes au plus.

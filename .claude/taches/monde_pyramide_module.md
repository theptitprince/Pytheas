Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md`, puis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, dans `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` les § 7.3.1 et 7.5 en entier, et dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_pas.md` les points 1 et 4 (étude du 17/11/2026 : forme des tuiles en Lambert, maillage A) et la tâche 2 de son découpage. Tu travailles pour l'orchestrateur du monde dans la copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (dépôt Monde, branche `chantier/3D`, après le raccord des branches du 17/11/2026).

## But : le module des tuiles de la pyramide, un seul fichier neuf
`outils/monde_3d/pyramide.py` (en-tête ETDEL, identifiants en français sans accents), sans dépendance nouvelle, le module géo pris comme le prennent les autres outils de `outils/monde_3d/` (regarde `generer.py` ; `chantiers\geo_monde` ne se déplace pas). **Tu n'écris que ce fichier** (et ton compte rendu) : ni `generer.py`, ni fiche, ni maître, ni `build/`, ni `docs/` ; aucun commit, aucun téléchargement. Le plus petit module qui fait ce qui suit, rien de plus :

1. `tuile(lat, lon, z) -> (x, y)` et `bornes(z, x, y) -> (lon_ouest, lat_sud, lon_est, lat_nord)` : carroyage `z/x/y` de Mercator sphérique du § 7.5.1.
2. `parent(z, x, y, niveau)` et `enfants(z, x, y, niveau)`.
3. `contour(z, x, y) -> ndarray (n, 2)` en mètres Lambert Manche : les quatre côtés densifiés (méridiens et parallèles) à des fractions fixes, de sorte que deux tuiles voisines du même niveau aient sur leur côté commun **exactement les mêmes sommets, au bit près**, et que le côté d'une tuile porte tous les sommets des côtés de ses enfants. Dis en commentaire la densification choisie et la flèche qui reste (l'étude : 15 mm au niveau 15, 60 m au niveau 9 sans densifier).
4. `coin_sud_ouest(z, x, y) -> (x_m, y_m)` Lambert, arrondi au millimètre (origine du repère local de la tuile, § 7.3.3).
5. `tuiles_du_contour(polygone_lambert, z) -> liste triée` : les tuiles du niveau `z` qui touchent un polygone donné en Lambert Manche (aucune tuile oubliée le long du bord : contrôle par intersection de géométries, pas par échantillonnage seul).
6. `zone_fine(contours_15, contours_13=()) -> dict niveau -> liste triée` : niveau 15 sur les contours donnés, niveau 13 sur les autres contours et en anneau (8 voisins) autour du 15, niveau 11 en anneau autour du 13, tuiles de niveau 9 porteuses ; chaque tuile une fois à son niveau, et les tuiles d'un niveau grossier que recouvrent entièrement des tuiles plus fines restent listées (elles servent de loin).
7. `controle_ecart(zone) -> liste` : règle 2 du § 7.5.2 (jamais plus d'un niveau de détail d'écart entre voisines), les manquements listés.
8. En ligne de commande : `python -m outils.monde_3d.pyramide --zone le_havre --zone port_2000` lit le `contour` de l'`[emprise]` de chaque fiche (`config/zones/<zone>.toml`), écrit sur la sortie standard la liste par niveau et par rangée (`y: x_min-x_max`, avec les trous dits) et les nombres ; `--controle` lance l'autocontrôle ci-dessous. Aucun fichier écrit.

## Autocontrôle (`--controle`, par `assert`, court)
Valeurs de référence calculées à part par l'orchestrateur (pyproj, contours de `Pytheas\monde\<zone>\monde.json`, égaux à ceux des fiches) :
- `tuile(49.485, 0.076, 12) == (2048, 1398)` ; `tuile(49.4944, 0.1077, 12) == (2049, 1398)`.
- Niveau 15 : `le_havre` 31 tuiles, `port_2000` 54, 5 en commun, 80 en tout ; rangées de l'union : y11183 : 16388-16392 ; y11184 : 16388-16393 ; y11185 : 16388-16395 ; y11186 : 16388-16399 ; y11187 : 16388-16400 ; y11188 à y11191 : 16392-16400. Niveau 13 : `le_havre` 4 tuiles (x 4097-4098, y 2795-2796), `port_2000` 6 (x 4098-4100, y 2796-2797). Si ton calcul par intersection trouve une tuile de plus qu'ici (un coin effleuré), dis laquelle et pourquoi, sans tordre le module.
- Tuile `15/16388/11183` : côté nord 795,7 m, côté ouest 793,5 m, à 0,1 m près ; méridiens tournés de 1,06° à 0,02° près par rapport à l'axe y du Lambert Manche (dis le sens).
- Voisines : pour dix couples de tuiles voisines des niveaux 15, 13, 11 et 9, les sommets du côté commun égaux au bit près ; parent et enfants : sommets des enfants présents sur le côté du parent.
- Règle 2 tenue sur la zone des deux ports.
- Deux lancements de suite : même sortie, octet pour octet.

Lance toi-même `--controle` et la commande du point 8, et donne leur sortie réelle. Tout ce qui ne passe pas est dit tel quel.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_module.md`, 50 lignes au plus : ce que fait chaque fonction (une ligne), la densification choisie, la sortie des contrôles, ce qui est douteux ou non vérifié, puis les références (documents utilisés, documents utiles). Ta réponse finale : huit lignes au plus.

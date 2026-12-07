Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (branche `chantier/3D`). Lis `docs/30_monde.md` § 7.6.4 (MNT maître) et § 7.9.2 (ponts), le compte rendu `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_ponts_seine_pose.md`, et les journaux de l'estuaire (`monde_seine.md`, `monde_seine_etat_maitre.md`).

## Le défaut
Le MNT du maître `seine_estuaire` (`maitres/seine_estuaire/mnt_maitre.tif`, tiré du LiDAR HD) porte des pointes de 109 à 153 m aux pylônes du pont de Normandie : le LiDAR y a classé pylônes et haubans en sol. Dans la vue 3D, ce sont des cônes de terrain qui doublent le modèle du pont, posé depuis ce matin. Même défaut possible à d'autres ouvrages hauts (pont de Tancarville, pylônes, cheminées) dans les MNT des trois maîtres.

## But : le plus petit changement à la source qui ôte ces pointes
Le MNT maître se tire par l'outil de la procédure (`fonds`, relief) : corrige l'outil ou la fiche (une emprise d'ouvrage à exclure du relief, comme les autres ouvrages que le relief ignore déjà), jamais le `.tif` à la main. Sous l'emprise du pylône ou de l'appui : le sol voisin (ou le fond), par la règle que l'outil applique déjà ailleurs ; rien d'inventé. Recherche ensuite, dans les MNT des trois maîtres (`le_havre`, `port_2000`, `seine_estuaire`), toute maille dont l'altitude dépasse de plus de 30 m la médiane de ses voisines à 25 m, et liste ce que c'est (BD TOPO, OSM) ; ne corrige que les ouvrages (pont, pylône, cheminée), pas un bâtiment ni une falaise.

**Fichiers** : l'outil du relief et les fiches de ces maîtres (sections du relief seulement) ; le MNT régénéré par l'outil. Un autre agent travaille en même temps sur les maîtres et fiches `le_havre` et `port_2000` (contours des bassins) : pour ces deux-là, ne régénère rien et liste seulement ce que tu trouves ; ne travaille que sur `seine_estuaire` (maître non validé). Ne lance ni `grilles`, ni `monde`, ni la recette ; aucun commit, aucun téléchargement. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_seine_pylones_mnt.md`, 20 lignes au plus : cause, correction, mailles changées, pointes trouvées dans les trois MNT, contrôles de l'outil, douteux, références. Réponse finale : six lignes au plus.

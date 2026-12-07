<!-- ETDEL © 2026 — compte rendu : chalutier de 20 m, francs-bords vus de la timonerie -->
# navires_chalutier_franc_bord — compte rendu (agent navires, 18/11/2026)

- **Modèle lu par la cabine** : celle du chantier `pyramide_phileas`, lancée depuis son projet, cherche les modèles dans `PYTHEAS_MODELES_TIERS` (vide pour l'utilisateur et la machine) puis dans `res://../Pytheas` = `chantiers\Pytheas`, qui n'existe pas (`navires3d/modele_tiers.gd`, `dossiers()`). Elle ne trouve donc pas le modèle reçu et dessine le gabarit généré `peche_chalutier`, construit d'après la fiche que lui envoie le serveur, `chantiers\pyramide\navires\peche_chalutier_20m\navire.toml`. L'environnement du processus de la cabine n'a pas été lu (pas de psutil, aucun téléchargement).
- **Gabarit généré (ce que voit ETDEL)**, cotes au-dessus de la flottaison, calculées par les formules de `gabarits.gd` et `coque.gd` avec les valeurs de la fiche. Le pont du shelter commence à `chateau_arriere` = −9 m, donc couvre presque toute la longueur. Sa hauteur est fixée par `max(plage_avant − 1,70 − franc_bord − tonture, 1,0)` = 1,0 m (minimum imposé par le code), au-dessus d'un franc-bord de 1,5 m. Cela donne :
  - pont : 2,50 m, puis tonture de 0,6 m à l'avant de x = 6,7 m, soit 2,59 m à x = 8 et 3,10 m à l'étrave ;
  - haut du pavois (pavois de 1,1 m fixé dans le code) : 3,60 m au milieu et à l'arrière, 3,69 m à x = 8, 4,20 m à l'étrave ;
  - plancher de la timonerie : 1,80 m (`hauteur_oeil` − 1,70), donc 0,7 m sous le pont du shelter ; œil : 3,50 m, sous le pavois de l'avant ;
  - plage arrière : œil à 3,18 m pour un pavois à 3,60 m ; plage avant : œil à 3,86 m pour 3,69 m.
  Ces cotes expliquent ce qu'ETDEL a constaté.
- **Modèle reçu tel que posé** (`modele_importe.glb`, mesuré par lancer vertical, LOD0 sans `PasserelleModele`) :
  - échelle uniforme × 1,4016 sur L_OA = 20 m ; flottaison sur le trait de peinture à 2,18 m au-dessus du point le plus bas (`[modele_3d] flottaison`, choix d'ETDEL) ; 3DDL, donc pilonnement nul et aucun enfoncement au repos ;
  - pont : 1,10 à 1,15 m de x = 0 à −4 m, 1,48 m à −8, 1,83 m à 5,5, 2,16 m à 8, 2,6 m à l'étrave ;
  - haut du pavois : environ 1,8 m au milieu, 2,3 à 2,4 m à l'arrière, 2,55 m à x = 7, 2,72 m à l'étrave (0,4 à 0,8 m au-dessus du pont) ;
  - plancher de la timonerie du modèle : 1,77 à 1,83 m. Les yeux de la fiche (3,50 m) et les plages (3,86 m et 3,18 m) suivent bien ce modèle : la vue y est dégagée, environ 0,8 m au-dessus du pavois devant comme derrière.
- **Correction : aucune donnée changée.** Le modèle reçu est déjà dans la cible (pavois d'environ 1 m au plus, œil nettement au-dessus). Aucune valeur honnête de la fiche ne corrige le gabarit généré : il faudrait un franc-bord d'environ 0,3 m. Ré-importer le modèle ne changerait pas non plus ce qu'affiche la cabine, et `modele_importe.glb` et `manifeste.json` sont des liens durs (8 liens, `fsutil`) partagés avec `Pytheas\navires` et sept chantiers : une réécriture en place toucherait `main`.
- **Pour que la cabine lise le modèle reçu** : la relancer avec `PYTHEAS_MODELES_TIERS=D:\CLAUDE_CODE\_SIMU\chantiers\pyramide`.
- **Défauts durables (Phileas, à confier quand `pyramide_phileas` sera libre)** :
  - `modele_tiers.gd` ne trouve jamais le chantier Pytheas voisin d'un chantier `<nom>_phileas` ;
  - gabarit `peche` : le shelter a au moins 1,0 m, la timonerie a son plancher sous le pont du shelter, et la plage arrière est sous le pavois quand `chateau_arriere` est en arrière d'elle.
- **Contrôles** :
  - serveur : le serveur en marche (PID 17928, sur ce scénario) a déjà chargé cette fiche ; aucun second serveur lancé, puisque la fiche n'a pas changé ;
  - vues et capture : non faites, `vitrine --vues` et `--capture` ont besoin d'une fenêtre ;
  - captures d'ETDEL : introuvables sur le disque.
- **Douteux** :
  - `[silhouette] franc_bord` = 1,5 m contre 1,1 m mesuré sur le modèle posé ; `chateau_arriere` = −9 m alors que la timonerie du modèle commence à −0,3 m ;
  - `d` = 2,8 m alors que le modèle ne cale que 2,18 m sous son trait de peinture ;
  - `haut_flanc_milieu` = 2,72 m dans le manifeste, alors que le pavois mesuré au milieu est à environ 1,8 m ;
  - la cote de 3,43 m relevée à x = 8 m est une petite pièce (x 8,0 à 8,5 m, |y| 2,1 à 2,4 m), pas le pavois.
- **Fichiers** : seulement ce compte rendu ; mesures faites par des scripts jetables du dossier de travail.

<!-- ETDEL © 2026 — compte rendu de la tâche monde_seine_aval_pylone (agent monde_s57) -->
# Seine aval : pylône de Radicatel entré en amer, sans son feu (agent monde_s57, 28/11/2026)
Copie `chantiers\seine_aval` (cfd88ce), rien commité ni repéré. Modifiés : fiche, maître, `terre.py` (+6 −5), `registre.csv` (+1 ligne). Journaux : `build/journaux/seine_aval/p*`.
**Téléchargement** : `Monde\sources\telechargements\ign_lidar_hd_seine_aval_pylone\`, LiDAR HD MNT et MNS à 0,5 m sur une fenêtre de 200 m (631 673–631 873 / 472 283–472 483). Deux fichiers, 1,28 Mo, `source.toml`, registre 6ad40360. Script de téléchargement : scratchpad seulement (requête de `telecharger_lidar.py`). L'outil du registre retrie le fichier et s'arrête sur 9 dossiers d'autres sessions qui ne sont pas inscrits : seule la ligne neuve est gardée.
**Hauteur** : le LiDAR ne voit pas le treillis (7,87 m NM au plus à moins de 5 m, sol à 4,75 m). **Sommet ESTIME par l'ombre** sur la BD ORTHO 20 cm. Date : 30/06/2025, d'après le graphe de mosaïquage IGN (WFS). L'heure n'est pas publiée (`pva:image` ne donne que la date) : elle est déduite de l'azimut de l'ombre. Ombre du centre des quatre pieds (23,6 m de côté) à la pointe : 71,4 m, azimut vrai 331,4°. Le soleil est à 151,4° à 11 h 04 UTC, hauteur 61,30° (NOAA, d'après Meeus) : 130,5 m, **130 m retenus**. Plage de lecture : 124 à 133 m ; 142 m au plus si l'ombre se prolonge dans la haie où tombe sa pointe. Rien au-delà sur l'accotement ni sur la route. Le hangar voisin n'a pas pu servir de recoupement : son ombre fait moins de 1,5 m.
**Amer** RPJ-LNDMRK-0003 (FIDN 4959), au point du SHOM : CATLMK 7 « mast », CONVIS 2 du SHOM (« not visual conspicuous »), HEIGHT 131,50 (sommet 134,66 m NM = pied 4,66 + 130), `ecart` avec le motif imposé. Le centre des pieds est à 15,1 m au Sud de ce point.
**Feu FR000010179200003 non posé.** Au SHOM, il n'a que CATLIT 6 et LITVIS 2. Il bute sur deux points :
- `exporteur.py`, `manquants` (l. 242–244), exige COLOUR et LITCHR de tout LIGHTS, contrairement à sa docstring ; l'export s'arrête l. 766–771. Il faudrait environ 2 lignes.
- Dans `terre.py`, environ 10 lignes : écrire `LIGHTS_P` (table de navigation) sans que l'amer devienne « porteur » au passage suivant (`porteurs()`).
Le feu est noté dans `[terre].autres`. Il revient à « monde ».
**Outil** : dans `terre.py`, `NOMMES = {"pylons": "LNDMRK_P"}` fait entrer, sans le filtre `lights`, le seul objet que `[terre.amers]` nomme ; l'inventaire le lit aussi. **Preuve** sur des clones jetables (HEAD et nouveau ; un `git checkout` dans le clone ancien pour rejouer le_havre à l'identique) : `terre --ecraser`, `derives`, `exporteur`.
- Antifer, le_havre, port_2000 et seine_estuaire : même contenu des maîtres.
- Mêmes octets : MNT 260b224d, 0fd543e9, 4f19a9d3, 1b167def ; dérivés ; ENC_ROOT entier (9 fichiers), dont XX4ANAPP f01fdd5e, XX5ANTIF 3481dc3a, XX4LHAPP ddfe60b5, XX5LEHAV a031c3a2, XX4P2APP 2ed9ac4b, XX5P2000 ff306d38, XX4SEAPP f84716c5, XX5SESTU b487e34f.
- Le Havre s'arrête des deux côtés avant le bâti (dérivés de la base absents), les autres zones aux aperçus, une fois le maître écrit. Inventaires non comparés. Copies supprimées.
**Contrôles** :
- Amer à 0,00 m de sa source ; sommet ESTIME dit ; aucun feu porté.
- Face au repère seine_aval-gel-3, le maître n'a que +1 LNDMRK_P et +1 `ids` : gels 1 à 3 inchangés hors cet ajout. `navigation` et `releve_carte --cellule` passent.
- Maître d8890e04 et MNT bdc77e5c, écrits une fois. En deux passes, mêmes octets : dérivés 4c4a5304 / 2b3fe056 (inchangés), XX5RADPJ 11289bc1, XX4RPAPP 664286a2, CATALOG 555cf5ca.
- Planche regardée : `D:\CLAUDE_CODE\_SIMU\captures\seine_aval\gels\gel4_pylone_radicatel.png`.
**Pas fait** : le feu ; « nan / nan » pour le LiDAR du pylône à l'inventaire (fenêtres des amers lues, pas `relief`) ; 3D (sans modèle) ; OpenCPN ; `[gels].repere_3` reste 9e334a9. À porter au § 7.8.1 : la couche `pylons` par `[terre.amers]` et la méthode de l'ombre.
## Références
Utilisés : la tâche ; `docs/30_monde.md` § 7.8.1 ; journaux `monde_seine_aval_pieux_pylone.md`, `monde_seine_aval_terre.md` ; SHOM Balisage maritime (20260617) ; IGN LiDAR HD, BD ORTHO 20 cm, graphe de mosaïquage et PVA (WFS Géoplateforme) ; OHI S-57 éd. 3.1 (tables GDAL) ; NOAA Solar Calculator (Meeus). Utiles : UOC 4.4.0 § 12.8 ; OHI S-57 App. B.1.

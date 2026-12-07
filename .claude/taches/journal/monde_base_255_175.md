<!-- ETDEL © 2026 — journal de la tâche monde_base_255_175 (agent monde_socle, 21/11/2026) -->
# Fonds des rivières de la base, puis tuile 9/255/175 (Ouistreham, l'Orne, le canal de Caen, Cabourg et la Dives), en base
- **Fonds des rivières (point 1)**, recette du maître sur consigne d'ETDEL : le relevé de la carte du SHOM de la collection d'ETDEL (`04-LeHavre-Caen`, MBTiles lus sans copie).
  - Méthode : tranches aux teintes (estran, 0 à 5, 5 à 10 m et au-delà ; isobathe de 2 m non lue) ; sondes lues à l'œil (`# lu sur la carte`), ramenées au ZH du lieu (−NM des RAM) ; triangulation par tranche, une sonde témoin sur cinq.
  - La mesure seulement là où la carte ne dit rien ; une rivière sans sonde y prend la mesure ramenée à sa tranche.
  - Écarts à `fonds.caler`, dus à la maille de 25 m : le trait de côte reste hors de la triangulation (il portait le lit à la PM95, avec des témoins à 6,2 m) ; pas de recul.
- **Levés ouverts du SHOM** sur ces rivières (WFS LEVES_BATHY) : le lidar S201700400 (2016-2018, mis en grille dans le Litto3D, la mesure employée, 5 blocs téléchargés et au registre) ; S198705400 (1985, sous la carte, Dives et avant-port de Deauville) ; des levés au plomb de 1834 à 1913. Le message de `d6181ca` (« seule sonde ouverte après 1970 ») est faux sur ce point.
- **Touques** : 14 hauteurs découvrantes, témoins à 1,15 m en médiane. **Avant-port de Deauville** : 5 sondes, un témoin à 1,82 m. Face au Litto3D : médiane −0,47 m ; 5 sondes à plus d'un mètre, gardées (la carte prime), non relues.
- **Risle : aucun plan au disque** (une seule dalle au niveau 12, à petite échelle) : Litto3D sur 291 mailles sur 292, médiane −1,60 m NM. Le comblement depuis la Seine (jusqu'à −8 m) a disparu.
- **Les 31 mailles** : des « comblé mer » sans MNT de façade, dont les sources de comblement avaient changé avec les mailles neuves des rivières.
  - 5 dans la Seine au droit de la Risle (49,440° N, 0,374 à 0,377° E), 26 sur la plage de Deauville (49,365 à 49,377° N).
  - La mer se comble désormais depuis la seule mer : elles reprennent au bit leur valeur d'avant le raccord, comme toute l'eau hors des rivières.
- **Fenêtres** : `base` porte Ouistreham, l'Orne, Cabourg et la Dives ; `base_bessin` porte Courseulles et Arromanches.
  - Il manquait le sud de 49°15' N : **`base_caen`** (BCAE, rang 11, pavage C2, transformateur exact, `[mentions]`). Elle porte l'Orne et le canal, d'où **XX3PCAEN en édition 1** (mêmes octets aux deux passes) ; `derives.py` l. 324 n'est pas atteint.
  - **`base_bessin`** entre au rang 10 avec `[mentions]`, MNT `ae04792a` inchangé. **XX3BESIN refaite a les octets du pilote du 15/11** : non rééditée.
  - Restent : le transformateur approché de `base_bessin`, et l'avant-port de Courseulles (Seulles, 2,2 ha à plus de 50 m) non mis en eau.
- **L'Orne et la Dives**, en eau dans `base` et `base_caen` (ports écartés) :
  - estuaire de l'Orne : 21 sondes, un témoin à 5,4 m ;
  - Dives : 9 sondes au niveau 17, témoins à 1,9 m en médiane ; en amont de 49,291° N, Litto3D (la carte de secours y teintait la rivière en bleu) ;
  - Orne maritime, en estran sans sonde : Litto3D ramené à l'estran. Sans Litto3D au sud de 6 910 km Lambert-93, la borne du ZH (ESTIME), d'où une marche d'environ 3 m ;
  - avant-port de Ouistreham : « Avant-port 3,2 m », ramené au ZH du monde (7 cm, la cote reste 3,2 m) et posé à plat hors de l'estran.
- **Canal, bief à niveau tenu** : 3,40 m IGN69, plan d'eau du RGE ALTI (Wikipédia : 7,74 m, soit 3,66 m si c'est une cote marine). Mouillage de 9,8 m lu sur la carte ; fond à −7,1 m NM.
- **Contrôles du § 7.6.4 non faits** : la part de chaque tranche à sa borne, et `releve_carte --cellule` (il faut un patch).
- **Code** :
  - `base_terre` : biefs, chaîne d'une rivière jusqu'à la côte, sommet de coupe à moins de deux unités S-57 du côté (le maître de BSAV reste au bit) ;
  - `base_fonds` : Litto3D, carte, comblement local (de 25 à 6 minutes) ;
  - `base_couture` : les rivières à part, sans seuil (5 mm) ; toutes les coutures passent.
- **Monde** : `monde.toml` reçoit 9/255/175, les tuiles de 11 1020 à 1023/700 et 1022/701, et les rangs 10 et 11.
  - Monde 6d9973cf01cf (`20812af`) : chaîne complète (grilles, `monde --tuile` sur 27 tuiles, `donnees_moteur`, `paquet`), deux passes aux mêmes octets. **Recette CONFORME, 0 échec sur 136** (4 non contrôlés : `base_auge`, `base_risle`, sans cellule). **Preuve 27/27.** `monde --controle` : 345 fichiers aux mêmes octets.
  - Puis la Dives et la mention (`441c31f`) : **monde 66d2ec3b53cf**, MNT de base cc2388d6, XX3SEINE en édition 7 (c0f5a4c6) ; **recette CONFORME, 0 échec sur 136 ; preuve 27/27 ; `monde --controle` passé**.
- **Pour Fable** : le bord 255/175–256/175 à 0° ; le bord 255/174, où `base_bessin` entre (4 673 mailles sans source au nord de 49°45' N) ; la marche de l'Orne ; les témoins à 25 m ; la Seulles.
- **Pour l'agent principal** : le canal est sondé sous le ZH de la mer, car moteur et cellule ne connaissent que la marée (§ 7.6.6) ; le registre s'arrête sur `ign_lidar_hd_seine_estuaire_bati`, non inscrit avant cette tâche.
- **Vues** (`captures\monde_base_255_175\`) : `01_tuile_9_255_175_vue_de_haut.png`, `02_fonds_rivieres_avant_apres.png`, `03_cellule_XX3PCAEN_relue.png`.
- **Commits** sur `chantier/3D` : `d6181ca` (Litto3D, 31 mailles), `15c7319` (point 1 d'après la carte), `20812af` (tuile), `441c31f` (Dives, mention, levés). Aucun MNT.
## Références
Utilisés : tâches `monde_base_255_175`, `monde_manche_tuiles` ; journaux `monde_base_256_175`, `monde_raccord_256_175`, `monde_seine_eau_maree`, `monde_outils_tuile` ; `docs/30_monde.md` § 7.4.2, 7.5.2, 7.6.4, 7.12 ; `fonds.py`, `releve_carte.py`, `carte_mbtiles.py`, `derives.py`, `exporteur.py`, `grilles.py`, `monde.py`, `recette.py`, `preuve.py` ; carte SHOM de la collection d'ETDEL (04-LeHavre-Caen), Litto3D NHDF 2016-2018, WFS LEVES_BATHY du SHOM, RGE ALTI, RAM 2025, OSM Normandie, Wikipédia « Canal de Caen à la mer ». Utiles : `docs/90_organisation.md` § 14.6 ; § 7.6.6.

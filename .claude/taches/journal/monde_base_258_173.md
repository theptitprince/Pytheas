<!-- ETDEL © 2026 — journal de la tâche monde_base_258_173 (agent monde_socle, voie nord, 22-23/11/2026) -->
# Tuile 9/258/173 (baie de Somme), en base : faite, monde eeb885e51fce
- **Point de départ** : arbre propre à edb5bce, `build/monde` à 1c1ef0a3d43e, MNT de base présents ; recette CONFORME 0/220, preuve 27/27, `donnees_moteur` et `paquet --monde --controle` à la même version.
- **Barrière du T3** : `base_seine_aval.toml`, `classement.seine` simulé jusqu'à la barrière `[[49.43280, 0.62608], [49.43540, 0.62284]]` (abscisse 33 km de l'axe OSM, PK ≈ 323,4, sortie de la première courbe, en amont d'Aizier ; 373 m de rive à rive). Monde 1c1ef0a3d43e inchangé ; commit 4dfb655. 13/4110/2798 (`embouchure_seine`) la dépasse de 35 ha ; aucune tuile de 15.
- **Fenêtre et cellule** : `base_baie_somme` (BBSO, rang 23, XX3BSOMM éd. 1) sur toute la tuile, sans coupe à 50°15' N (au nord, aucun site des RAM à moins de 20 km) ; rang 24 non employé. Site des RAM : Le Tréport. MNT 4e8b1f49 et XX3BSOMM (e4c5e29b, 151 398 octets) aux mêmes octets en deux passes. Coutures avec `base_mers` et `base_large_dieppe` : mer et terre égales au bit ; côte à 50,081332° N et 10 bouts d'isobathe (0, 2, 5, 10 m) avec leur pendant (vue 03). XX3MERSB, XX3LDIEP, XX3DIEPP inchangées.
- **Baie de Somme** : la tranche de chaque maille vient de la carte du SHOM 01 (vert : estran ; bleu : 0 à 10 m ; blanc : plus de 10 m) ; le relief dans la tranche vient du MNT de façade, ramené dedans s'il la contredit. 187 091 mailles teintes, 30 004 sans teinte laissées à la mesure, 6 699 ramenées (médiane 0,69 m, 3,79 m au plus ; 608 relevées de plus de 2 m, plage de Cayeux au Hourdel). Ailleurs : RGE ALTI à terre ; terre relevée à la PM95 sur 137,7 km².
  - Le Crotoy : les 2 mailles creusées de 7,6 m étaient un défaut de l'ajout, non la carte. Le bleu est celui du bassin de chasse, qui déborde la surface OSM de 45 m (carte au niveau 14) ; la mesure y donne ZH + 7,59 m. Marge d'exclusion portée de 1 à 2 mailles : ces 2 mailles reviennent à la mesure, 21 autres bougent de moins de 1 µm.
- **Cours d'eau et ports**, tous en décor, chacun avec sa barrière WGS84 :
  - Saint-Valery-sur-Somme : la Pub 191 de 2022 admet 50 m, mais la commune, en 2026, ne décrit qu'un port de plaisance ; la source d'aujourd'hui prime.
  - Canal d'Abbeville (45 m au plus) ; Le Crotoy ; le Hourdel ; bassin de chasse ; la Maye à terre.
  - Aucun `[[plans_eau]]`.
- **Tuiles de 11** : 1032/692, 1033/692, 1032/693, 1033/693, les quatre qui portent la côte ; les douze autres sont à terre (1032/694 à 1,9 km de la côte).
- **Mailles sans source** : 0 aux niveaux 15, 13, 11 et 9.
- **Outils communs, fichier par fichier** :
  - `outils/monde_socle/base_fonds.py` : `fonds_mer_carte` n'agit que par la clé `[eau.carte."mer/<nom>"]` (l. 421-423), que porte seule `base_baie_somme.toml` ; pour toute autre fiche, l'appel de la l. 652 rend `z` et le code tels quels. `ORIGINES` et la palette ne servent qu'aux aperçus et à l'impression, pas au MNT.
  - `outils/monde_3d/grilles.py` (`_bases`) : une maille à moins de `JOINT` du bord de sa fenêtre, où la règle terre/PM95 casserait, prend la terre ou l'eau que dit son MNT. Cas unique : `base_baie_somme`, une maille à 0,4 mm du bord Ouest (contour au cm, terre au méridien exact). Ailleurs, la branche ne s'atteint pas.
  - Preuve par les manifestes : de 1c1ef0a3d43e au monde neuf, seuls changent les fichiers de la tuile, des quatre tuiles de 11 et de XX3BSOMM, plus CATALOG.031, `mentions.md`, `monde.json`, `index.json` et les grilles et terrains de 9/257/173, 11/1031/693 et 11/1031/694.
- **Grilles voisines, aux dernières colonnes Est** (altitude) :
  - 9/257/173 : 62 mailles, 0,018 m au plus ; et 1 maille de `fonds_25`, 0,025 m (la maille du bord) ;
  - 11/1031/693 : 15 mailles, 0,001 m au plus ;
  - 11/1031/694 : 58 mailles, 0,010 m au plus.
- **Monde, recette, preuve** : la chaîne entière est passée.
  - `grilles --controle` deux fois : la première s'arrête sur « fonds_25 change », la seconde passe aux mêmes octets.
  - `monde --tuile` (9/258/173 et quatre tuiles de 11) `--controle`, puis `donnees_moteur` et `paquet --monde --controle`.
  - Recette CONFORME, 0 échec sur 234 ; preuve 27/27.
  - `monde --controle` : deux passes aux mêmes octets.
  - `paquet` relancé : même version eeb885e51fce, disque = manifeste (816 fichiers, 15 cellules).
- **Pour Fable** :
  - la fenêtre unique et le rang 24 non employé ;
  - le contour du relevé de la carte, coupé au pied des falaises d'Ault ;
  - la marge de 2 mailles du bassin de chasse ;
  - Saint-Valery-sur-Somme en décor ;
  - les barrières fermées du Crotoy et du Hourdel ;
  - 13/4110/2798, en amont de la barrière du T3 ;
  - la maille du bord dans `grilles._bases`.
- **Commits** sur `chantier/manche_nord` : 4dfb655 (barrière), 0336a0b (tuile) ; arbre propre. Dans `config/monde.toml`, la fermeture de la liste `base` passe de la ligne de la voie sud à la mienne. Vues : `captures\monde_base_258_173\` (01 tuile vue de haut, 02 cellule relue, 03 jointure au bord Ouest).
## Références
Utilisés : tâches `monde_base_258_173`, `monde_base_258_173_suite`, `monde_voies_regles`, `monde_manche_tuiles` ; journaux `monde_base_257_173`, `monde_raccord_257_173`, `monde_seine`, `monde_cours_eau_classement`, `monde_raccord_254_175`, `monde_base_extension_preparation`, `monde_outils_tuile` ; `docs/30_monde.md` § 7.4.2, 7.5.2, 7.6.4, 7.12 ; NGA Pub 191, 20e éd., 2022, § 6.11-6.12 ; carte du SHOM 01-LeTreport-Belgique (collection d'ETDEL, non diffusée) ; OSM Picardie et haute Normandie ; RGE ALTI ; HOMONIM ; RAM 2025 ; commune de Saint-Valery-sur-Somme, tarifs 2026. Utiles : Département de la Somme, guide fluvial.

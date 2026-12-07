<!-- ETDEL © 2026 — compte rendu de la tâche monde_modeles_seine (agent monde_3d) -->
**Lots Seine A et B, onze modèles faits de zéro (agent monde_3d, 19/11/2026, chantier 3D).** Les modèles sont produits par l'outil neuf `outils/monde_3d/banque_remarquables_seine.py` et écrits dans `build/banque_neufs_seine/` : un `.glb` et une fiche `.json` par modèle, plus `catalogue_ajouts.json`. Rien n'entre dans `banque/`, les maîtres ni les fiches ; aucun commit, aucun téléchargement.

**Outil et sources**
- Je n'ai pas modifié `banque_remarquables_neufs*.py`. J'importe leurs fonctions de géométrie et leur script de planche Blender. J'ai **copié et adapté** `construire`, `produire`, `controler` et `main`. Mes façades s'ajoutent à `neufs.FACADES` au lancement seulement.
- Hauteurs et sol : MNS IGN et RGE ALTI au pas de 2 m (`ign_decor_baie_de_seine`, comme les groupes Perret). Le LiDAR HD de zone ne couvre aucun lieu du lot. `ign_lidar_hd_amers` ne fait qu'effleurer l'arrière du quai, par sa fenêtre de Sainte-Catherine ; je ne l'ai pas employé.
- Emprises et natures : BD TOPO. Contours des sites : OSM Geofabrik. Teintes des toits : BD ORTHO. Façades : ESTIME, d'après Google Earth.

**Lot A**

| Modèle | Ce qu'il contient | Taille |
| --- | --- | --- |
| totalenergies_oudalle | 13 cuves, 6 unités, 7 colonnes ; sommet 41,72 m NM | 913 tri |
| sibanye_sandouville | 19 halls, dont des masses MNS absentes de la BD TOPO ; sommet 33,86 m | 668 tri |
| biosynergy_gonfreville | 6 unités, 1 cuve, 6 colonnes ; sommet 40,01 m | 414 tri |
| renault_sandouville | 8 halls de 5 000 m² et plus ; sommet 31,73 m | 1 199 tri |
| honfleur_quai_sainte_catherine | 33 maisons, toits ajustés au MNS, façades en cycle ESTIME ; sommet 29,03 m | 912 tri |
| hotel_de_ville_honfleur | comble à croupes ; sommet 21,32 m | 22 tri |

Les `.glb` du lot A sont identiques au bit après le lot B, car les règles nouvelles ne s'appliquent qu'à la raffinerie. Les fiches des quatre sites gagnent seulement un champ vide.

**Lot B, raffinerie**
- Ce qui est modélisé (way/31356020 et la pétrochimie way/126059296) : 72 cuves, 89 unités (dont des blocs d'unités du MNS : mailles à 15 m et plus sur le sol réunies à 12 m), 63 colonnes, et la torchère de 139,9 m, que seule la BD TOPO donne. Sommet 143,62 m. 3 954 triangles, 228 ko, sous la borne de 4 000.
- Ce qui a changé depuis le lot A (12 cuves, 22 unités) :
  - **Pas de jupe sur la raffinerie** : les murs de chaque objet commencent 8 m sous son sol (fiche : `jupe_m` 0, `enfoncement` 8). Les jupes prenaient deux triangles sur cinq.
  - Cuves à six pans ou plus, à 1,5 m du cercle au plus.
  - Unités ramenées à leur rectangle orienté quand il tient dans le contrôle d'emprise.
  - Cuves et unités sont choisies par silhouette par triangle.
- « Vu de l'eau » veut dire : depuis l'un des 16 points les plus proches de l'eau navigable BD TOPO (Estuaire, Canal, Retenue-bassin portuaire). Cela comprend le Grand Canal, qui longe le site. Les points sont pris tous les 200 m à 5 km au plus, l'œil à 20 m NM, et la visée doit passer au-dessus du MNS.
- Le test de vue ne cache que 28 candidats sur 283. C'est la borne qui limite : il en reste 94 hors borne. Mettre toutes les cuves et unités vues demanderait 7 136 triangles. Relever la borne est votre décision.
- Il n'y a pas de SILTNK du SHOM sur la raffinerie (couche `siltnk` vide dans la boîte).
- Planche avant et après : `D:\CLAUDE_CODE\_SIMU\captures\monde_modeles_seine\avant_apres_raffinerie_normandie.png`. Les planches du lot A sont dans `avant_lot_b\`.

**Lot B, borne relevée (décision du coordinateur, 19/11/2026)** — La borne de la raffinerie passe à 8 000 triangles et 600 ko (`BORNES`). Toutes les cuves et unités vues de l'eau sont maintenant dans le modèle : 125 cuves, 130 unités, 63 colonnes et la torchère, pour 7 152 triangles et 402 ko. Je n'ai pas remis la jupe : avec elle, le modèle ferait 12 320 triangles, au-delà de la borne. Les murs de chaque objet restent donc à 8 m sous son sol. La planche avant et après est refaite (même fichier). Les dix autres `.glb` sont identiques au bit. Deux passes et deux lancements donnent les mêmes SHA-256 (`raffinerie_normandie.glb` af9fc4f6d2e1, `catalogue_ajouts.json` 06e26433c424). Hausdorff au pire : 1,75 m.
**Lot B, Honfleur** — Bâtiments à toit ajusté au MNS, pointe à 8 pans là où le MNS dépasse le faîtage.

| Modèle | Contenu | Sommet | Triangles |
| --- | --- | --- | --- |
| saint_etienne_honfleur (Mérimée PA00111391, musée de la Marine) | nef et flèche | 19,40 m | 207 |
| lieutenance_honfleur (PA00111389) | corps et tourelle | 20,88 m | 98 |
| chapelle_augustines_honfleur (Wikidata Q60343529, sur le coteau) | dôme vu au MNS | 37,47 m | 311 |
| ancien_phare_avant_port_honfleur (OSM way/136774955) | tour blanche à lanterne rouge, aucun feu du SHOM ; haut pris à une maille du point, la maison voisine monte à 8,9 m | 8,61 m | 54 |

- Les flèches et dômes n'existent que par le MNS à 2 m.
- Non retenus, car bas et masqués depuis la Seine : musée Eugène-Boudin (hors chapelle), manoir Vigneron, greniers à sel. Saint-Léonard est en priorité 43.

**Contrôles (code 0)** — Tous ont passé :
- Hausdorff à la BD TOPO au pire 1,6 m.
- Écarts au MNS à Honfleur de −0,68 à +0,92 m.
- Élancés à moins de 2 m en médiane du maximum du MNS.
- Sommet à 1 m.
- Rien de plus haut que le seuil d'élancé hors modèle ; c'est ce contrôle qui a trouvé trois cheminées de 80 à 89 m perdues dans des unités.
- Relecture des `.glb`.
- Deux passes et deux lancements aux mêmes SHA-256 (`catalogue_ajouts.json` 06e26433c424, après la borne relevée).

**Choix faits seul** :
- pétrochimie comprise dans la raffinerie ;
- cap 180° des sites ;
- borne de 4 000 triangles ;
- raffinerie sans jupe ;
- tolérance du sommet de 1 m ;
- cycle des façades de Honfleur ;
- façade de Saint-Étienne vers le Vieux Bassin.

**Planches et vues** — `D:\CLAUDE_CODE\_SIMU\captures\monde_modeles_seine\`, avec `<nom>_vue_eau_*_oeil20m_75deg.png` pour la vue depuis l'eau. Les 11 vues Google Earth sont dans `google_earth\`. J'ai déplacé les images du navigateur et effacé le reste, puis refermé l'onglet.

**Douteux** :
- Les jumelles de la raffinerie sont vides : le script de planche fixe l'œil à 1 000 m, à l'intérieur du site.
- Le MNS passe la BD TOPO de plus de 6 m sur un dixième des objets de la raffinerie, et de 12 m sur le plus haut hall de Renault.
- Torchère, flèches et lanterne sont ESTIME.
- Aucune vue ne masque ce qui est derrière le relief entre l'eau et Honfleur.
- Une seule boîte de collision par modèle.
- Rien n'est vu dans Godot.

**Références** — Utilisés : la tâche et le message du lot B ; journaux `monde_modeles_horizon`, `monde_notables_seine` (et son CSV), `monde_muma_ensm_modeles` ; `docs/30_monde.md` § 7.4.1 et § 7.9.3 ; IGN BD TOPO, MNS, RGE ALTI, BD ORTHO, Mérimée (Licence Ouverte 2.0) ; OSM (ODbL) ; SHOM balisage ; Google Earth, regardé seulement. Utiles : Khronos, glTF 2.0 ; OHI S-57 éd. 3.1.

<!-- ETDEL © 2026 — compte rendu de la tâche banque_amers (agent monde_3d) -->
# Banque : pylône de Radicatel, clocher de Quillebeuf, bouée-tonneau (agent monde_3d, 30/11/2026), commit c008f6d
- **Changement** : `outils/monde_3d/banque_amers_seine_aval.py` (nouveau) écrit `banque/remarquables/{pylone_radicatel,clocher_quillebeuf}.{glb,json}` et leurs entrées au catalogue. Les fichiers `banque_balisage.py:84-88,208-211,320-321,348-350` ajoutent `bouee_tonneau` (MORFAC, BOYSHP 6, CATMOR 7, sans COLOUR, faute de COLOUR au SHOM). Avec `banque_remarquables_seine.py:213-220`, le treillis prend la teinte donnée par la clé `acier`. Le contrôle du maître d'essai ne garde que les classes de balisage (`banque_choisir.py:65,70`).
- **Pylône** (40 triangles, 23,6 × 23,6 × 130 m, 5 images) :
  - origine au point du SHOM FR000010179300003, treillis au centre des pieds (journal `_pylone`, 15,2 m au Sud) ;
  - faces à 67,4° grille, mesurées sur les pieds SO et SE (BD ORTHO 20 cm) ; fût tronconique ;
  - blanc sous 78 m, rouge au-dessus (ESTIME) ; ni consoles ni isolateurs, bien que la BD ORTHO montre une grande console.
- **Clocher** (12 triangles, 9 × 9 × 26,8 m) : tour carrée et pyramide, mesurées au LiDAR HD à 1 m. Sol 7,71 m, égout 24,10 m, pointe 34,53 m IGN69 (33,94 m NM avec nm_ign69 0,59 : concorde). Pente ajustée sur 49 mailles, résidu 1,49 m. Demi-côté 4,5 m ESTIME. Murs `honfleur_pierre` ESTIME : ils montrent des fenêtres de maison.
- **Bouée-tonneau** (144 triangles, Ø 2,6 m, franc-bord 0,78 m, tirant 0,69 m) : ESTIME sur l'ATLANTIC-2600, en tonneau debout. Le coffre n'est pas visible sur la BD ORTHO dans un rayon de 100 m. **Question ouverte**, défaut jaune : couleur et forme réelles (l'axe est peut-être couché).
- **Clés de fiche (seine_aval)** :
  - `[terre.amers."FR000010179300003"] modele = "pylone_radicatel"`, `cap = 68.8` ;
  - `[[terre.ajouts]] modele = "clocher_quillebeuf"`, `cap = 1.9`, position donnée par la fiche du modèle ;
  - coffre RPJ-MORFAC-0029 : `x3d_modele = bouee_tonneau` par `navigation --ecraser`. Le coffre de port_2000 (PDM-MORFAC-0012) n'a pas de BOYSHP et n'est pas pris. La pose flottante reste un outil commun à faire (question 79).
- **Essai et preuve** :
  - deux passes : mêmes SHA-256 pour les modèles neufs et pour les 39 `.glb` de balisage et le catalogue ;
  - les 38 anciens `.glb` de balisage sont aux mêmes octets que HEAD, et le catalogue n'a que 3 entrées ajoutées ;
  - `dessiner` est aux mêmes octets que l'ancien pour les 7 façades de la Seine ;
  - le maître d'essai passe (8 objets) ; `choisir` rend `bouee_tonneau` pour BOYSHP 6 / CATMOR 7 et lève LookupError pour CATMOR 1.
- **Ce qui change dans le monde** : rien tant que la fiche seine_aval n'a pas ces clés et que `navigation`, `terre` et la 3D ne sont pas rejoués.
- **Planches** : `captures\monde_tuiles\banque_pylone_radicatel.png` et `banque_clocher_quillebeuf.png`. Celle de la bouée-tonneau n'est pas faite, en attente du « créneau libre » : la planche du balisage la classe parmi les voyants (elle n'a pas de voyant), hors du cadre. La description est prête : `build\planche_tonneau\planche.json`, pour `banque_remarquables_neufs_blender.py`.
- **Pas vérifié** : pose dans un monde (seine_aval hors de la copie) ; rendu Godot ; place du modèle dans la vue `terre_*`.
**Reprises du 01/12/2026 (commit 57a20ae)** :
- Clocher : maçonnerie pleine, avec deux baies d'abat-son cintrées par face, d'après Mondes normands (université de Caen : tour carrée à deux niveaux, baies géminées en haut). Tailles et teintes ESTIME ; tourelle d'escalier omise. Google Earth n'a pas été regardé.
- Pylône : grande console de 42 m à 78 m, ESTIME (`banque_amers_seine_aval.py`, constante CONSOLE). La longueur est lue sur la BD ORTHO 20 cm. La hauteur vient de l'ombre, plage de 61 à 78 m. Le LiDAR HD à 0,5 m ne la voit pas. Le modèle passe à 48 triangles.
- Planches refaites, dont celle du tonneau (vues de banque_remarquables_neufs_blender, `build/planche_tonneau`). La planche du tonneau ne montre que la partie hors de l'eau.
## Références
Utilisés : la tâche et le cadre du 30/11 ; `docs/30_monde.md` question 79 ; journaux `monde_seine_aval_chiffrage_defauts`, `_pylone`, `_pieux_pylone` ; SHOM Balisage maritime (20260617) ; IGN BD ORTHO 20 cm (2025) et 1 m, BD TOPO, LiDAR HD `seine_aval_bati` ; Mérimée PA00099527 ; Sealite ATLANTIC-2600 (2012) ; Mondes normands, université de Caen, Roumois, Quillebeuf (lu le 01/12/2026). Utiles : OHI S-57 App. A (BOYSHP) ; AISM G1094.

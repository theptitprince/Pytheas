<!-- ETDEL © 2026 — journal de la tâche monde_base_256_175 (agent monde_socle, 21/11/2026) -->
# Tuile 9/256/175, baie de Seine Est, en base
- **Fenêtres** : `base` couvre déjà la côte de la tuile (Villers-sur-Mer à Trouville, 11/1024/700 ; Cabourg et la Dives sont dans 9/255/175) et la terre au nord de 49°15' N. Il manquait 78 % de la tuile, tout à terre. Deux fenêtres neuves la complètent, bornées sur la tuile (lot = tuile de 9) : **`base_auge`** (BAUG, 0° à 0°30' E, de 48,9224992° N, borne Sud portée sur la grille de 1e-7°, à 49°15' N) et **`base_risle`** (BRIS, 0°30' à 0,703125° E, de 48,9224992° N au bord Sud de BSAV). Aucune côte OSM à 1,5 km, d'où `toute_terre`. Transformateur exact, `[mentions]`.
- **Rangs** 8 et 9, dans l'ordre d'entrée : Antifer prendra le 10, et non le 8 annoncé au journal `monde_cellules_bases`.
- **Données** : aucun téléchargement. MNT en deux passes, mêmes octets, 100 % RGE ALTI. Niveau moyen tiré de Honfleur et Ouistreham pour `base_auge`, de Honfleur seul pour `base_risle` (`# ESTIME`).
- **Masque du RGE ALTI à 25 m** : sur les 23 dalles, aucune valeur −99999 ni sous −20 m, donc aucun trou. `base_fonds` lit désormais toute dalle en pixels de 5 m (`res=5`) ; BSAV et `base_bessin` gardent leur empreinte. À la jointure 5/25 m, aucune falaise : marche médiane 0,54 / 0,27 m, maximum 11 / 19 m, contre 0,52 / 0,26 m et 12 / 27 m sur le terrain voisin.
- **Couture** : `base_couture` ne s'arrête plus sur une fenêtre sans sonde ni sans `[s57]` (preuve faite sur base/BSAV) ; `base_terre` ne s'arrête plus sur une fenêtre sans côte. Les coutures base/auge, base/risle, BSAV/risle et auge/risle passent : terre des deux côtés, MNT à 2,9 à 9,3 cm près (sites des RAM différents).
- **`base_bessin`**, rejoué au scratchpad : empreinte inchangée (`ae04792a…`).
- **Cellules : pas d'édition 1.** `monde_s57/derives.py` s'arrête sur une fenêtre sans eau : l. 324, `profondeur[en_eau].min()` sur un tableau vide. Ce fichier est hors de mon périmètre et je ne l'ai pas touché.
  - Les fiches entrent sans `[s57]`, comme BSAV avant XX3SAVAL. XX3PAUGE et XX3RISLE sont nommées en commentaire.
  - `derives` et `exporteur` n'ont jamais tourné au-delà de cet arrêt sur une fenêtre toute à terre : non éprouvé.
  - Les 8 cellules existantes, `build/enc` et `ENC_ROOT` gardent leurs octets.
- **Monde a145e8d649aa** (avant : 36c2d18cc422).
  - Chaîne : `grilles --controle` deux fois, puis `monde --tuile 9/256/175 --tuile 9/256/174 --tuile 11/1026/699 --tuile 11/1027/699 --controle` (deux passes, 143 fichiers aux mêmes SHA-256, 209 bords de `terrain.glb` identiques, contrôles au bout), puis `donnees_moteur` et `paquet`, deux passes chacun.
  - **Recette CONFORME : 0 échec sur 108, dont 4 non contrôlés** (concordance de la cellule et règle carte ≤ fond des deux fenêtres sans cellule). **Preuve 27/27.**
  - Ce qui change : 9/256/175 n'a plus aucune maille sans source. Au bord Sud de 174, 35 mailles de 9/256/174, 10 de 11/1026/699 et 68 de 11/1027/699 bougent, de 3,9 cm au plus. Aucune tuile de 11 ajoutée : 1024/700, la seule côtière, y était déjà.
- **Pour Fable** : le bord 174/175 à l'est de 0°30' E ; les marches de terre de 9 cm entre base et `base_auge` ; la Risle, à terre (le trait de côte OSM s'arrête à la Seine) ; XX3PAUGE et XX3RISLE, à faire par `monde_s57`.
- **Vues** (`captures\monde_base_256_175\`) : relief des fenêtres de la tuile, grille livrée du niveau 9. Pas de cellule à relire.
- **Commit** `31cb3aa` sur `chantier/3D` : 2 fiches, 2 maîtres, 3 outils, `monde.toml`. Aucun MNT.
## Références
Utilisés : tâches `monde_base_256_175` et `monde_manche_tuiles` ; journaux `monde_base_256_174`, `monde_plusieurs_bases`, `monde_raccord_256_174`, `monde_seine_eau_maree`, `monde_cellules_bases`, `monde_outils_tuile`, `monde_manche_inventaire`, `monde_base_extension_preparation`, `monde_base_par_lot_plan` ; `docs/30_monde.md` § 7.5, 7.12 ; outils `base_terre`, `base_fonds`, `base_couture`, `grilles`, `monde`, `derives`, `paquet` ; RGE ALTI, RAM 2025, OSM Normandie. Utiles : `docs/90_organisation.md` § 14.6.

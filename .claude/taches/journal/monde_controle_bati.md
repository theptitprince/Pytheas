<!-- ETDEL © 2026 — journal monde_controle_bati (agent monde_3d) -->
# Compte rendu : contrôle « maillages du bâti valides »

## Fait
- Seul `controler_bati` (`outils/monde_3d/generer.py`) change, commit sur `chantier/3D`.
- Le contrôle de nœud ignore la clé `extras` du nœud « corps ».
- Il lit `extras.abaisse` et `extras.pose_sol` des .glb, comme la recette (`recette.ecart_faite`, `erreurs_pose`).
- Le faîtage voulu vaut HEIGHT + PM95, ou base + hauteur pour un bâtiment inscrit à `pose_sol`, moins `abaisse.m`.
- `recette` n'est pas importée (elle importe `generer` : import circulaire), la règle y est réécrite en deux lignes.
- Le bâti produit n'est pas touché.

## Vérification
- `port_2000` : `generer --zone port_2000` sort en code 0. Maillages valides, faîtage écart max 5,00 mm avec 1506 bâtiments à `abaisse`.
- Défaut injecté (nœud « corps » renommé, `lire_gltf` patché) : AssertionError sur « maillages du bâti valides », code 1.
- Octets : l'empreinte SHA-256 de `build/godot` et `build/monde_3d/port_2000` est identique entre la passe du défaut injecté et la passe propre.
  Le contrôle ne produit rien. Une comparaison avec l'état d'avant la tâche est impossible, car d'autres tâches écrivent dans `build/` et `maitres/` de la même copie.
- `antifer` : non vérifié jusqu'au bout. Le premier passage s'arrêtait au contrôle des maillages, comme annoncé. Depuis, une autre tâche a ajouté 4 SILTNK_P au maître : « objets du maître, chacun construit… » échoue (sort None) avant le bâti. Hors de mon périmètre (`monde_s57`).
- `le_havre` : s'arrête sur « bâti collé : 28 fichiers… », contrôle qui précède le mien. Il compare les `remarquables/bati_*.glb` aux placements des `mobilier.json` : 28 fichiers pour 9 placements trouvés dans `build/godot/tuiles/1000`, un arbre en cours de réécriture par d'autres tâches. Il est à relancer quand le maître et `build/` seront stables.
- Pas de pose_sol dans les trois registres : ce chemin suit le contrat de `bati.py` mais n'a pas été exercé.

## Références
Documents utilisés : `docs/30_monde.md` § 7 ; en-tête de `outils/monde_3d/bati.py` (contrats `abaisse`, `pose_sol`, `cuves`) ; `outils/monde_recette/recette.py` (`ecart_faite`, `erreurs_pose`).
Documents utiles : `.claude/taches/monde_controle_bati.md`.

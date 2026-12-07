<!-- ETDEL © 2026 — compte rendu de la tâche phileas_bati_niveaux (agent rendu3d) -->
# Niveaux de détail du bâti et chronomètre (copie `chantiers\pyramide_phileas`, `poste/vue3d/decor_tuiles.gd` seul)
- **Distances lues** dans `monde.json`, `bati.noeuds` (nom du nœud → m, null : jamais) ; sans la clé, `_remarquable` ne change rien (vérificateur des tuiles sur `build/monde` : code 0, 10,7 s, comme avant).
- **Mesure de Godot** : `visibility_range` est jugé depuis le centre de la boîte du nœud (de mémoire ; non vérifiable ici : le rendu factice de `--headless` ne cull pas, aucune fenêtre ouverte). Un nœud `detail` couvre toute la tuile : mal jugé.
- **Choix** : chaque nœud à distance est découpé au chargement (`_niveaux_bati`) en cases de 50 m (`CASE_BATI`, ESTIME), une instance par case posée à son centre (origine = centre de boîte : même résultat quelle que soit la lecture de Godot), `visibility_range_end` = la distance, marge 10 m (`HYSTERESIS_BATI`, ESTIME), sans fondu. Écart à la distance d'un triangle : une demi-diagonale (≈ 40 m à 600 m, un pixel).
- **Contrôle** (scratchpad `essai.gd`, `--headless`, tuile 15/16393/11186 du monde `build/monde`, qui n'a pas encore de nœud `detail` ni la clé `bati` : le nœud `corps` y a servi, même code) : 1 245 triangles gardés, 53 cases ; caméra à 500 m du sommet le plus proche : 5 cases visibles ; à 700 m : 0. Calcul sur centre de case contre `visibility_range_end`, pas rendu à l'écran.
- **Chronomètre** : `_debut_chargement = -1` à l'ouverture du monde, posé au premier `mettre_a_jour` (la vue cachée ne l'appelle pas).
- Non fait : essai en fenêtre (à faire par ETDEL : cases affichées à 500 m, cachées à 700 m), monde reconstruit avec `detail`.
## Références
Utilisés : `journal/monde_bati_niveaux.md`, `journal/rendu3d_chargement_lent.md`, en-tête de `outils/monde_3d/bati.py`. Utiles : Godot 4.7, `GeometryInstance3D.visibility_range_*`.

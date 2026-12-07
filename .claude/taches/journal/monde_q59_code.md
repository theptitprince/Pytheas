<!-- ETDEL © 2026 — journal monde_q59_code (agent monde_3d) -->
# Q59 codée : contour de l'estran d'après la carte (monde.py seul)
- **Code** (`outils/monde_3d/monde.py`) : `contour_carte` (:178) est appelée en fin de `preparer`. Estran : DEPARE_A à DRVAL1 < 0 des dérivés (`derives.gpkg`, `derives_u3.gpkg` pour une base). Terre : LNDARE_A, plus SLCONS_A pour un maître fin, lue dans `maitre.gpkg`, car les dérivés n'ont pas de LNDARE_A. C'est la terre de `derives.py` et de `grilles._bases`. Raccords : chaque maître fin dans son contour par rang, puis la fenêtre de base ; rien dans le liseré ; les bases sans [s57] n'ont que la terre. Le commentaire `# ESTIME` de la côte anglaise est à :211.
- `dans_carte` (:221) donne les masques terre et estran aux nœuds.
- `image_sol` (:409) corrige les nœuds à :419 : terre à `max(N, f32 pm95)`, estran à `min(N, nextafter(f32 pm95, −∞))` ; un nœud déjà sous le seuil ne bouge pas. L'assertion est à :451 : aucun estran ni estran bas sur un pixel dont les quatre nœuds sont dans la terre de la carte. Les pixels extrapolés au bord du cadre (u ou v hors de [0, 1]) en sont exclus : à 9/256/173, 3 pixels extrapolés sous le seuil avaient fait tomber la première version.
- `construire` (:474) : pour la tuile d'eau, un nœud ≥ ZH du monde ne compte que dans la terre ou l'estran de la carte. Coupe des matériaux, `construire_blender.py`, `sol.py` et `grilles.py` : non touchés.
- **Vérification**, `monde --tuile 9/255/172 --tuile 15/16393/11186 --tuile 11/1024/687 --sortie <dossier temporaire>`, 19 tuiles avec les dépendantes, sans erreur. La préparation passe à 250-345 s, la recette n'est pas lancée. Rien n'est écrit dans `build\` : `find build -newer` est vide.
  - 9/255/172 : grille seule, plus de terrain.glb (il faisait 2,1 Mo dans `build\`).
  - Tuiles à 3,15 m : terrain.glb aux mêmes octets que `build\` pour 15/16393/11186, 16392/11185, 16392/11186, 16393/11185, 16393/11187, 16394/11186 et 16394/11187. Ces tuiles sont presque toutes en maîtres habillés (97,9 % des pixels du niveau 15).
  - 11/1024/687 (l'Ouse) : changée.
  - Changées aussi : 11/1025/687-688, 9/256/171-173, 13/4098/2796 (citée par l'étude) et 15/16394/11185 (bord de Port 2000, dans le « etc. » de l'étude).
  - Tuiles d'eau inchangées : 9/254/173, 9/255/173, 15/16392/11187.
- **Commit** `c49d322` sur `chantier/fusion_seine`, `monde.py` seul, non poussé.
- **Ce qui reste** : la chaîne complète demain (`monde --controle`, `donnees_moteur`, `paquet --monde --controle`, recette), sans contrôle à l'œil des PNG. `pyramide.py`, modifié et non commité par l'autre agent, était dans la copie pendant la vérification.

Références : `.claude/taches/monde_q59_code.md` ; `.claude/taches/journal/monde_q59_contour_estran.md` ; `docs/30_monde.md` (Q59, § 7.5.1, § 7.12.1) ; `outils/monde_3d/monde.py`, `grilles.py`, `sol.py` ; `outils/monde_s57/derives.py`.

<!-- ETDEL © 2026 — journal portes_epaisseur (agent monde_socle) -->
# Portes : épaisseurs et mâts (portes_epaisseur, 01/12/2026)
| porte | epaisseur avant → après | source / méthode |
|---|---|---|
| HBF-PORTE-0001, 0002 (François Ier) | 5,0 → 10,0 | Mer et Marine 18/09/2006 (70 × 10 × 25 m) ; niches du contour OSM : 10,7 et 11,8 m |
| PDM-PORTE-0001, 0002 (Quinette) | 5,0 → 3,0 | ESTIME : vantail lu au MNS LiDAR HD (crête de 3 px, porte Ouest) ; segment = corde OSM, flèche du V 12,3 et 13,9 m notée en commentaire |
| HBF-PORTE-0003, 0004 (Vétillart) | 5,0 → 5,0 | ESTIME : pas de niche dans le contour OSM ; médiane gardée |
Mâts [x, y, z] (z : sommet, m NM) : PDM-0001 36,58 (sol LiDAR 4,58 + VERLEN 32 ; SHOM 42 m au ZH donnerait 37,21, PMVE/PHMA écartées) ; HBF-0002 30,41 (pic MNS 1 m, position vérifiée : station SHOM, pic LiDAR à 0,6 m) ; HBF-0001 et 0003 : position SHOM (SISTAT), sans hauteur sourcée : gardés en [x, y] ; HBF-0004/0005/0006, PDM-0002/0003/0004 : aucun mât relevé. `mats_espacement` : aucune source. Feux de sortie de sas (avis GPM 2018/015) notés, non posés ; Tancarville : RPP Rouen 2015, aucun mât.
Changement : `maree_cours_eau.py:55,571-576` (mats [x, y, z], mats_espacement). Deux passes : mêmes octets ; face à a20a518 seuls `epaisseur` et `mats` changent.
Non vérifié : référence verticale du SHOM (cellule absente) ; ortho non regardée ; défaut du modèle du poste central (32,37 m NM > pic du mât) à reprendre côté maître.
Références : docs/30_monde.md § 7 (amers) ; Guide du port HAROPA 2016 § 8.13 ; Mer et Marine 18/09/2006 ; SHOM BALISAGE 2026 ; IGN LiDAR HD.

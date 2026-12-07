<!-- ETDEL © 2026 — journal monde_portes_cles (agent monde_socle) -->
# Portes d'écluse : cabine, epaisseur, dessus
Table (10 portes, toutes des portes d'écluses navigables : retenues ; aucune porte de bassin ni vanne dans les fiches) ; dessus = bajoyer le plus bas aux bouts du segment, x3d_hauteur du maître.
| id | epaisseur m | dessus m NM | source |
|---|---|---|---|
| HBF-PORTE-0001, 0002 | 5,0 ESTIME | 4,55 | médiane des 4 épaisseurs OSM ; bajoyer HBF-SLCONS-0036 |
| HBF-PORTE-0003 | 5,0 ESTIME | 4,20 | bajoyers HBF-SLCONS-0004/0005 |
| HBF-PORTE-0004 | 5,0 ESTIME | 3,50 | bajoyers HBF-SLCONS-0003/0008 |
| HBF-PORTE-0005 / 0006 (Tancarville) | 5,0 / 6,0 (OSM, fiche) | 4,55 ESTIME | pas de maître : cote de François Ier |
| PDM-PORTE-0001, 0002 | 5,0 ESTIME | 4,45 | bajoyers PDM-SLCONS-0068/0069 |
| PDM-PORTE-0003 / 0004 | 4,3 / 4,7 (mesure OSM way/1300045595, /1300045593) | 4,40 | bajoyers PDM-SLCONS-0109/0110 |
Changement : `outils/monde_socle/maree_cours_eau.py:569-574` (`portes_livrees`) et docstring l. 55 ; clés dans `havre_bassins.toml` (6 portes) et `port_2000.toml` (4).
Deux passes : mêmes octets. Contre 9896e34 : seules les clés ajoutées changent, sauf `masques[0].contour` (même surface, 0 m² de différence, sommets ordonnés autrement) ; le code de 9896e34 relancé sur le build de fusion_seine donne la même dérive : elle vient du build, pas de ce changement.
Commit : voir `git log` de `chantier/portes_cles`.
Non vérifié : épaisseurs des portes roulantes (Quinette, François Ier, Vétillart) estimées ; dessus de Tancarville estimé ; lecture par le moteur non essayée ; polygones OSM de François Ier non mesurés (lignes ouvertes). Jonction `build` -> fusion_seine\build créée dans la copie (ignorée de git).
Références : docs/30_monde.md ; docs/00_cadre.md ; fiches des zones ; OSM Geofabrik haute-normandie 02/11/2026.

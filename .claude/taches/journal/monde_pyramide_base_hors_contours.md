<!-- ETDEL © 2026 — compte rendu de la tâche monde_pyramide_base_hors_contours (agent monde_3d) -->
# Hors du contour d'un maître, la base fait foi : R1 + W dans `grilles.py` (18/11/2026)
`chantiers\3D` (547fd58), seul `outils/monde_3d/grilles.py` changé (+70 −39), `build/monde/tuiles/` réécrit ; aucun commit, aucun téléchargement ; `monde`, `donnees_moteur`, `paquet` non lancés. Grilles d'avant et scripts de mesure : scratchpad `hors_contours\` (`avant\`, `mesurer.py`, `controle.log`, `mesures.log`).
## Lignes changées
- **R1** : `preparer`, la passe « premier MNT qui couvre » retirée ; F5 = MNT d'un maître dans son contour seulement, par rang. `_attendue` : règle « couvre » retirée.
- **W** : `_base`, pas ≤ 10, après le bilinéaire d'aujourd'hui (gardé tel quel pour les nœuds à terre) : nœud dont la maille de 25 m est en eau (≤ PM95, même test que `_agreger`) → somme des coins en eau / leurs poids. Seconde écriture scalaire `_base_point`, appelée par `_attendue` au 13 et par le contrôle du 15. Bornage du bord de la base gardé (pas la marge de 12,5 m de l'étude).
- Contrôles ajoutés : au 15, mailles hors de tous les contours = `_base` au bit, plus 20 par tuile tirées et recalculées par `_base_point` ; `fonds_25.*` hachés avant la production et comparés après (pas d'empreinte écrite en dur). En-tête et docstrings mis à jour.
## Sortie réelle de `python -m outils.monde_3d.grilles --controle`
- 15 : 90 tuiles écrites, 74 non (106 → 90 : 16 ne portent plus de maille de maître dans un contour, ex. 16394–16400/11184–11186, 16404–16407/11194–11195, 16412/11192) ; 13 : 44 (inchangé), 11 : 9, 9 : 3.
- deux passes, mêmes SHA-256 sur 146 tuiles ; fonds_25 de 3 tuiles de 9 aux mêmes SHA-256 qu'avant (et `sha256sum -c` face à la copie : 6 OK) ; 146 en-têtes relus.
- 15, contours = MNT maître au bit : le_havre 496 165, port_2000 1 035 160, seine_estuaire 237 083 ; 507 799 mailles hors des contours égales à la base, aucune tirée d'un MNT de maître.
- propriété des mailles (15, 13, 11, 9) : ok ; tirages de 2 000 au 13, 11 et 9 égaux au bit ; 78 478 mailles de 13 dans un fond dragué à sa cote ; fonds_25 = MNT de la base au bit (5 463 572 mailles, 754 028 hors des tuiles de 9).
- `_base` face à ma transcription de `_base_eau` de l'étude (`sainte_adresse.py`, bornage ajouté ; `mesurer.py`), 2 M points tirés au pas 5 et au pas 10, hors de la bande de 12,5 m au bord de la base : 0 différent.
## Mesures
- **Marche au contour au 15, en eau des deux côtés** : 3 223 côtés (16,1 km), médiane 0,79 m, p95 2,91 m, max 12,46 m, 1 229 > 1 m (aujourd'hui, au même contour : 3 275 côtés, médiane 0,74 m, p95 3,17 m, max 17,29 m, 1 239 > 1 m). Conforme à R1 de l'étude (16,1 km, 0,76, 12,49, 1 217), W en plus. Aucun côté de contour n'a un 15 dedans et pas de 15 dehors.
- **Fond changé de plus de 1 m face aux grilles d'avant** (ha, dont en eau, PM95 avant ou après ; max) : 15 : 305,9 (187,4 ; 27,23 m), les 1 011,5 ha des 16 tuiles plus écrites y étant comparés au 13 neuf qui y répond ; 13 : 548,7 (304,2 ; 24,07 m) ; 11 : 525,0 (307,2) ; 9 : 620,0 (396,0). 15 : 726 079 mailles changées ; 13 : 487 363.
## Douteux ou non vérifié
- Les 16 tuiles de 15 non écrites gardent leur `terrain.glb` et restent dans `tuiles/index.json` : `monde` est à relancer (non fait, consigne). La recette et le moteur n'ont pas été relancés.
- Pré-existant, inchangé : 617 782 mailles du contour de `seine_estuaire` (vers 616–618 km x) sont hors de toute tuile de 15 ; le 13 y répond.
- Aucune maille sourcée avant n'est sans source après, à aucun niveau (15 lu au 13 neuf là où il n'est plus écrit).
- Lu dans le code, non mesuré à part : au 13, 11 et 9, une maille à cheval sur un contour a un bloc de F5 incomplet et prend la base entière (règle du § 7.12.1) ; la base entre donc jusqu'à une maille dans le contour (200 m au 9), part des 525 et 620 ha.
- « En eau » et l'intérieur des contours sont jugés au centre de la maille de 5 m ; mesures en lecture directe des grilles, pas au moteur.
## Références
### Documents utilisés
- `.claude/taches/monde_pyramide_base_hors_contours.md` ; `.claude/agents/monde_3d.md` ; `CLAUDE.md` ; `docs/30_monde.md` § 7.5.2 et § 7.12.1 ; journaux `monde_pyramide_fonds_base_etude.md` (§ 3, R1) et `monde_pyramide_raccord_etude.md` (W), `raccord_etude\sainte_adresse.py`.
- Monde (`chantiers\3D`, 547fd58) : `outils/monde_3d/grilles.py`, `pyramide.py`, `config/monde.toml`, fiches et MNT des maîtres et de la base.
### Documents utiles
- rasterio (`features.rasterize`), shapely (`contains_xy`), numpy.

## monde.py
`chantiers\3D`, seul `outils/monde_3d/monde.py` changé (+7 −10), aucun commit ; `grilles.py` inchangé.
- `preparer` : la boucle `for dans_contour in (True, False)` (« contour, puis premier MNT qui couvre ») remplacée par une seule passe par rang, maille libre et centre dans le contour du maître : mêmes `qui` et `sol5` que `F5` de `grilles.preparer`. L'assert `qui < 0 == isnan(f5)` (ligne 139) passe tel quel.
- Rien d'autre à changer : `abaisse`, `bits` (15, 13, 11, 9), `dessous`, `source`, `emprise`, `entites` ne lisent que `qui`, `sol5`, `ecrite()` (altitude.json des 90 tuiles de 15) ; l'index liste les 146 tuiles dont la grille existe.
- Éprouvé : `monde --tuile 15/16393/11186 --tuile 15/16405/11194 --tuile 13/4101/2797 --tuile 13/4103/2797 --controle` (zone embouchure_seine, 2 min 43 s), tous contrôles passés : « deux passes, mêmes SHA-256 sur 85 fichiers » ; « index : 146 tuiles » ; terrain des 4 tuiles (écart max 0,002 mm, aucune face hors masque) ; 27 id_monde en 15/13 sans doublon, 39 pièces coupées à 0 près ; 27 ouvrages = ancien découpage au mm ; 115 placements, 14 505 bâtiments ; sol dessiné 4 tuiles (0 écart loin d'un bord de classe).
- Orphelins : « hors des tuiles de 15 et de 13 écrites, non construits en tout ou partie : 0 [] » sur les 634 pièces de la zone, avec les 90 tuiles de 15 écrites (les 16 ôtées y comptent comme non écrites) ; ouvrages et quais de contact : rien d'orphelin.
- Douteux : les 4 tuiles testées seulement ; `terrain.glb` des 16 tuiles de 15 ôtées (à vérifier sur disque, `grille()` les écarte, l'index ne les liste pas) ; le lancement a réécrit `build/monde/remarquables/` et les `.glb` des 4 tuiles ; `monde_recette/` (modifié, non lu) peut recopier l'ancienne règle.

<!-- ETDEL © 2026 — compte rendu de la tâche monde_pyramide_module (agent monde_3d) -->
# Module des tuiles de la pyramide : `outils/monde_3d/pyramide.py` (17/11/2026)

Un fichier neuf dans `chantiers\3D` (dépôt Monde, `chantier/3D`) ; rien d'autre modifié, aucun commit, aucun téléchargement, `build/` et la chaîne non touchés. Module géo pris comme `generer.py` (`from pytheas.commun import geo`), chemins par `outils.chemins`. Dépendances : numpy, shapely, tomllib (déjà là).

## Fonctions
- `tuile(lat, lon, z)`, `bornes(z, x, y)` : carroyage de Mercator sphérique du § 7.5.1 (tout z).
- `parent(z, x, y, niveau)`, `enfants(z, x, y, niveau)` : tuile ancêtre ; descendantes rangée par rangée (niveau z+1 : NO, NE, SO, SE).
- `contour(z, x, y)` : ndarray (n, 2) en mètres Lambert Manche, anneau ouvert, sens trigonométrique depuis le SO (`_cotes` donne les quatre côtés, utilisé par les contrôles).
- `coin_sud_ouest(z, x, y)` : Lambert, arrondi au mm.
- `tuiles_du_contour(polygone, z)` : tuiles du niveau z dont le contour densifié a une intersection (`intersects`, bord compris) avec le polygone ; candidates = étendue du bord segmenté à 100 m + 1 tuile de marge.
- `zone_fine(contours_15, contours_13=())` : 15 sur les contours ; 13 = contours_13 + parents des 15 + anneau de 8 voisins ; 11 = parents des 13 + anneau ; 9 = parents des 11. Les tuiles recouvertes restent listées. Tri par rangée (y) puis colonne (x).
- `controle_ecart(zone)` : règle 2, sur une grille du niveau le plus fin (propriétaire de chaque cellule, la plus fine l'emporte), voisinage par côté et par coin ; écart d'indice dans (9, 11, 13, 15, 16) ≥ 2 listé.
- CLI : `--zone` (répétable, contour de `[emprise]`), `--controle`.

## Densification choisie
Chaque côté est coupé à chaque ligne du carroyage du niveau 16 : 2^(16 − z) segments (2 au niveau 15, 128 au niveau 9). Un sommet est une fonction de ses seuls indices sur le réseau du niveau 16 (dénominateur 2^16, exact en flottant) : les voisines partagent donc leurs sommets au bit près et un côté porte tous ceux de ses descendants jusqu'au 16. Seuls les parallèles sont courbes en Lambert (les méridiens y sont droits). Flèche mesurée à Le Havre : brute 15 mm au niveau 15 et 60 m au niveau 9 (comme l'étude) ; après densification 3,6 mm à tous les niveaux (segment de 397 m).

## Sortie réelle de `--controle` (et même sortie octet pour octet sur deux lancements, `cmp`)
```
controle : tuile(...) ok ; 15 : 31 + 54 - 5 = 80 ; 13 : 4 et 6 ; tuile 15/16388/11183 : nord 795.7 m, ouest 793.5 m, meridien tourne de -1.051 deg ; fleche brute 15 mm (15) et 60 m (9), residuelle 3.6 mm ; 10 couples de voisines identiques au bit pres ; 176 cotes d'enfants portes par leur parent ; regle 2 tenue ({15: 80, 13: 27, 11: 16, 9: 4})
```
- Toutes les valeurs de référence de la tâche tombent, sans tuile en plus (aucun coin effleuré) : tuiles de 12, 31 / 54 / 5 / 80, les neuf rangées du 15, les 4 et 6 tuiles du 13, côtés et rotation.
- Rotation : −1,051° = atan2(dx, dy) du côté ouest du SO au NO ; le méridien monte vers l'ouest de l'axe y du Lambert (Nord vrai à l'ouest du Nord grille, γ > 0).
- Un manquement fabriqué (15 contre 11 contre 9) est bien vu par `controle_ecart`.

## Sortie de `--zone le_havre --zone port_2000` (niveau 13 : 27 tuiles, 11 : 16, 9 : 4, règle 2 : 0 manquement)
```
niveau 13 : y2794: 4096-4099 · y2795-y2797: 4096-4101 · y2798: 4097-4101
niveau 11 : y697 à y700: 1023-1026 ; niveau 9 : y174 et y175: 255-256
```
Le niveau 15 est celui des rangées ci-dessus (y11183 à y11191).

## Douteux ou non vérifié
- Le sens de « anneau (8 voisins) autour du 15 » est pris sur la grille du 13 (voisines des parents des 15), et de même pour le 11 autour du 13 ; pas de référence chiffrée pour les niveaux 13 (27), 11 (16) et 9 (4) de cette zone.
- Niveau 16 non géré par `zone_fine` (non demandé) ; `contour` refuse z > 16 (le réseau de sommets s'arrête au 16).
- Contours lus d'après les fiches, non comparés à `monde.json` (les valeurs de référence l'ont été par l'orchestrateur).
- `intersects` compte une tuile qui touche seulement par un bord ou un coin ; sans cas ici.
- Aucune comparaison à pyproj (hors consigne, module géo seul).

## Anneau au plus juste (17/11/2026)
Seul `outils/monde_3d/pyramide.py` change (`bornes` et `contour` intacts).
- `zone_fine(contours_15, contours_13=())` : 13 = tuiles des `contours_13` + tuile de 13 qui porte chacune des huit voisines de 15 de chaque tuile de 15 (et elle-même, par `_portees`, qui remplace `_anneau`) ; 11 = même règle depuis les 13 ; 9 = parents des 11, sans anneau.
- CLI : option répétable `--zone-13 <zone>` (contour de la fiche pris au 13) ; docstring du module : sens de l'anneau.
- `--controle` garde tous les contrôles et ajoute les références : deux ports 80 / 17 / 6 / 2 (rangées du 13 et du 11 comparées, `9/255/174` et `9/256/174`), avec `seine_estuaire` au 13 : 20 / 6 / 2 ; l'estuaire seul : y2797 : 4098-4100, 4102 ; y2798 : 4098-4102 ; règle 2 sans manquement dans les deux cas.
Sortie réelle de `--controle` (fin) : `regle 2 tenue ({15: 80, 13: 17, 11: 6, 9: 2} ; avec l'estuaire au 13 : 20 de 13)`.
`--zone le_havre --zone port_2000 --zone-13 seine_estuaire` : 15 : 80 ; 13 : 20 (y2795 : 4096-4098 ; y2796 : 4096-4100 ; y2797 : 4096-4100, 4102 ; y2798 : 4097-4102) ; 11 : 6 (y698-y699 : 1023-1025) ; 9 : 2 (y174 : 255-256) ; `regle 2 : 0 manquement(s)`.
Deux lancements de suite : même sortie, `cmp` identique (les deux commandes).
Douteux : aucune tuile en plus par intersection ; l'estuaire seul compte 9 tuiles de 13 au niveau de sa fiche (y2797 : 4098-4100, 4102 ; y2798 : 4098-4102), conforme à la référence ; la tuile elle-même est ajoutée à ses voisines (cas d'une tuile de 15 isolée), sans effet ici.

## Références
### Documents utilisés
- `docs/30_monde.md` § 7.3.1, § 7.3.3, § 7.5.1, § 7.5.2 ; `.claude/taches/monde_pyramide_module.md`
- `.claude/taches/journal/monde_pyramide_pas.md` (points 1 et 4, tâche 2) ; `.claude/agents/monde_3d.md`, `CLAUDE.md`
- `outils/monde_3d/generer.py`, `outils/chemins.py`, `chantiers/geo_monde/pytheas/commun/geo.py`, fiches `config/zones/le_havre.toml` et `port_2000.toml`
### Documents utiles
- `docs/90_organisation.md` § 15 ; `docs/00_cadre.md` § 4.8 (déterminisme)

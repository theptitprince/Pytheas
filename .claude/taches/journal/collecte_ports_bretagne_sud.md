<!-- ETDEL © 2026 — journal : collecte d'informations et cartes du SHOM des ports de commerce, secteur bretagne_sud (17/12/2026) -->
# Collecte des ports de commerce, secteur bretagne_sud (raz de Sein à l'estuaire de la Loire)

## État pour une reprise
(à tenir à jour)

## Hors du monde livré et de l'emprise de la projection
Tous les ports de ce secteur sont **hors du monde `manche` livré** (il s'arrête vers 2,1° O et 48,9° N, Cherbourg) et **au Sud de l'emprise de la région** (`docs/30_monde.md` § 7.3.1 et `config/region_manche.toml` : 6°30' O à 2°36' E, **48°18' N** à 51°18' N). Le plus au Nord, Audierne (RAM : 48,0216 N), est à 15 km au Sud de cette limite ; Saint-Nazaire (47,2669 N) à 115 km.

### Ce que l'extension demandera au socle (chiffré par `Pytheas/pytheas/commun/geo.py`)
Lambert Manche (parallèles 48°50' et 50°40' N, méridien 1°20' O) ; facteur d'échelle k = ρ·n / (a·m(φ)) (Snyder éq. 15-4) calculé avec les constantes du module (`_LM_AF`, `_LM_N`, `_lm_t`, `_lm_m`), convergence par `geo.convergence(x, y)` ; recoupé par `pyproj.Proj(geo.PROJ_LAMBERT_MANCHE).get_factors` à 10⁻⁹ près. Positions : sites RAM 2025 (`shom_ram`, RAM.csv, ligne citée).

| Point | x, y Lambert Manche (m) | k | Allongement | Convergence γ |
|---|---|---|---|---|
| Saint-Nazaire (RAM l. 144 : 47,266944 N, −2,201667) | 434 237, 224 214 | 1,000796 | +796 ppm, +0,80 m/km | −0,663° |
| Lorient, port de commerce (RAM l. 121 : 47,7375 N, −3,3545) | 348 352, 278 225 | 1,000481 | +481 ppm, +0,48 m/km | −1,543° |
| Concarneau (RAM l. 103) | 307 455, 294 593 | 1,000402 | +402 ppm | −1,964° |
| Audierne (RAM l. 105) | 260 977, 312 881 | 1,000322 | +322 ppm | −2,446° |
| 47°00' N, 2°12' O (limite Sud provisoire) | 434 020, 194 511 | 1,001003 | +1 003 ppm, +1,00 m/km | −0,662° |
| Rappel : 48°18' N sur le méridien central (limite actuelle) | 500 000, 338 749 | 1,000190 | +190 ppm | 0 |

- Déformation : à Saint-Nazaire une longueur du plan est 0,08 % plus longue que sur le terrain (80 cm par km), cinq fois l'écart actuel au bord Sud de l'emprise (0,19 m/km) ; elle atteint 1 m/km à 47°00' N. La conique reste conforme (angles justes) : effet sur les distances, les surfaces (×k², +0,16 % à Saint-Nazaire) et l'échelle des vues 3D, à corriger là où le moteur prend une distance du plan pour une distance vraie, ou à accepter et dire.
- Convergence : −0,66° à Saint-Nazaire, −1,54° à Lorient (−2,45° à Audierne) ; dans les bornes déjà vécues à l'Ouest de la Manche (Ouessant, 5°05' O, est plus à l'Ouest). Aucune limite nouvelle.
- Coordonnées : y descend à 194 500 m à 47°00' N, x à 261 000 à Audierne : toujours positives (convention du module : « positives sur toute la région »), sans changement de formule ; seule l'emprise déclarée (`region_manche.toml`, § 7.3.1) est à étendre.
- **Marée** : `copernicus_maree` (NWSHELF AMM-FOAM, VE du 16/06/2026 et ME du 24/06/2026) a été extrait sur l'emprise de la région, Sud à 48,3° N (`outils/monde_socle/maree_telecharger.py`, `config/region_manche.toml`) ; les grilles dérivées `monde_production/maree/VE.json` commencent à y0 = 337 500 m (≈ 48°18' N). **Aucun port du secteur n'est couvert** : Saint-Nazaire est à 113 km au Sud de la grille, Lorient à 59 km. Le produit Copernicus couvre la façade (il est européen) : une nouvelle extraction vers le Sud (jusqu'à 47°00' N, au-delà pour l'estuaire et ses approches) serait nécessaire, avec ses deux journées VE et ME.
- **Sites RAM du monde** (`monde_production/maree/ports.json`, 107 sites) : le plus au Sud est Tinduff (48,3358 N, rade de Brest) ; **aucun site du secteur**. Le RAM 2025 du SHOM (jeu `shom_ram`) porte bien les sites du secteur (Audierne, Le Guilvinec, Concarneau, Port-Tudy, Lorient, Le Palais, Port-Navalo, Vannes, Le Croisic, Saint-Nazaire…), à ajouter.
- Atlas de courants 2D du SHOM : seuls baie de Seine et Pas-de-Calais au registre ; aucun pour le secteur.

## Liste des ports du secteur (avant toute capture)
Source : la Pub 191 (`msi_nga_pub191`) **ne couvre pas ce secteur** (« English Channel » : aucune mention de Lorient, Concarneau ni Saint-Nazaire dans son texte). La côte du raz de Sein à la Loire est décrite par la **NGA Pub. 143, Sailing Directions (Enroute) West Coast of Europe and Northwest Africa**, secteur 1 « Ile d'Ouessant to Pointe du Croisic » (§ 1.14 Pointe du Raz à § 1.41) et secteur 2 « La Loire to Pointe de la Coubre » (§ 2.6 à 2.9 : La Loire, Saint Nazaire, Montoir, Donges). Téléchargée ce soir (copie Wayback du 10/10/2025, 15 556 762 octets, fin `%%EOF`, sha256 90e57d36…0056e8f) et rangée avec les autres publications NGA (`msi_nga\Pub143bk.pdf`), ligne au registre. Feux : NGA Pub. 113 List of Lights (`msi_nga`).

(classement en cours d'établissement, voir ci-dessous)

## Références
### Documents utilisés
- `docs/30_monde.md` § 7.1, 7.3.1, 7.4, 7.5.2, 7.8.1 ; `.claude/taches/collecte_ports.md` ; journaux `monde_seine_aval_carte.md`, `monde_seine_estuaire_plan_shom.md` et `collecte_ports_bretagne.md` (méthode des vues).
- `Pytheas/pytheas/commun/geo.py` ; `Pytheas/monde_production/config/region_manche.toml` ; `monde_production/maree/VE.json`, `ports.json` ; `outils/monde_socle/maree_telecharger.py`.
- NGA Pub. 143 et Pub. 113 ; SHOM RAM 2025.
### Documents utiles
- Snyder J. P. (1987), Map Projections — A Working Manual, USGS PP 1395, chap. 15.
- Service RasterMarine d'Esri France (SHOM).

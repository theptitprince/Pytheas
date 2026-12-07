# Monde, base de la baie de Seine — retour au rang 1 : rapport

Agent `monde_s57`, chantier `base`, 15/11/2026.

## Fait
- `outils/monde_s57/derives.py` et `config/zones/base.toml` remis à leur état de `4a5ec57` (`git restore --source=4a5ec57`). `git diff --stat 4a5ec57` : vide. `git status --short` : ces deux fichiers seuls (` M`).
- Dérivés, exporteur et aperçus de la zone `base` relancés : sortie 0 pour les trois, tous les contrôles « ok » (géométries, couverture sans trou, carte jamais plus profonde que le MNT en 3 059 036 mailles, GDAL et lecteur de Pytheas sans avertissement, M_COVR, FOID, raccords des cinq cellules).

## Cellules (SHA-256)
| Cellule | Empreinte | Octets |
|---|---|---|
| XX3SEINE.000 | 317adab842701cb21afbc39a6d2ddd54396981d5e1c216143b8593ed00331389 (attendue, identique) | 939 241 |
| XX4LHAPP.000 | 7aa9d7363bfa9f7a26ef84a4cbc050ad139a113fb38bde109d23502ef1e6a241 | 334 029 |
| XX4P2APP.000 | 14ce9742cc41c629770319308b7a88d16e3d8894351f6d60e72df7a15e19ea00 | 542 066 |
| XX5LEHAV.000 | bb14287062f292deb8c3d56cdcfcdb7f68d6a63676030085edaf7ed91c7c21c8 | 842 454 |
| XX5P2000.000 | f5fa01a12f6b0138785d29478b0441dc5899985807c849bc64c632380bee2bc9 | 543 995 |

Objets de XX3SEINE : COALNE 79, DEPARE 243, DEPCNT 243, LNDARE 5, SOUNDG 1, M_COVR, M_NSYS, M_QUAL.

## Estran (dérivés, `DEPARE_A`, DRVAL1 < 0)
243 zones, dont 25 d'estran ; 79,97 km².

## Aperçus (`build/apercus/base/cellule_u3*.png`)
- **Ouistreham** : chenal d'accès ouvert, eau continue de la mer à l'avant-port, entre deux estrans.
- **Antifer** : digue en trait de terre, frange d'estran étroite à son enracinement seulement, pas de large estran autour.
- **Seine amont du pont de Normandie** : lit en eau jusqu'à la fermeture à 0°21,8' E, sans blocs rectangulaires ; il reste quelques petits estrans allongés le long de la rive Sud, qui suivent le MNT.

## Références
Documents utilisés : `.claude/taches/monde_base_rang_1.md` ; `.claude/taches/journal/monde_base_estran.md` ; sorties de `outils.monde_s57.derives`, `exporteur`, `apercu` (zone `base`).
Documents utiles : `docs/30_monde.md` ; `config/zones/base.toml` ; `outils/monde_s57/derives.py`.

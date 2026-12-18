<!-- ETDEL © 2026 — journal : atelier de production du monde du chantier fusion_monde ramené dans le dépôt principal (18/12/2026) -->
# Atelier du chantier fusion_monde ramené dans le dépôt principal (18/12/2026)

## État pour une reprise
- Les 7 888 fichiers ignorés par git du chantier `chantiers\fusion_monde` (4,785 Go) sont dans le dépôt principal `_SIMU`, au même chemin relatif, contrôlés un par un (taille et SHA-256) par un second passage : aucun écart.
- 100 fichiers du dépôt principal qui différaient sont gardés sous `Pytheas\monde_production\build\_avant_fusion_monde\<chemin relatif>` (section 3).
- Pendant la copie, rien n'a été modifié ni supprimé dans le chantier ; rien n'a été supprimé dans le dépôt principal ; `git status --short` du dépôt principal est vide avant et après.
- **Le chantier est retiré** (18/12/2026, après ce rapport) : l'orchestrateur a refait un contrôle indépendant (7 888 fichiers, taille et SHA-256, aucun manquant, aucun différent), supprimé du chantier ces seuls fichiers, puis retiré le chantier par `chantier.py retirer fusion_monde` et supprimé sa branche fusionnée. Il n'existe plus aucun chantier ni aucune branche de chantier.
- Non vérifié : la cohérence du monde de `build\monde` après le remplacement des 100 fichiers (aucune production ni recette relancée) ; le monde livré dans `Pytheas\monde\manche` n'a pas été touché.

## 1. Ce qui a été fait
1. Espace libre sur D: avant copie : 1,43 To (besoin de l'ordre de 5 Go).
2. Périmètre : `git status --porcelain --ignored` du chantier, chaque dossier parcouru sans traverser de lien. Aucun fichier non suivi ; seulement des fichiers ignorés.
3. Inventaire : chaque fichier classé selon la règle (1 absent du dépôt principal, 2 identique, 3 différent, 4 seulement dans le dépôt principal) ; SHA-256 calculé pour les fichiers présents des deux côtés. Chaque destination vérifiée ignorée par git dans le dépôt principal (`git check-ignore --no-index`) : toutes le sont, aucune copie refusée.
4. Exécution : cas 1 copiés ; cas 3 : version du dépôt principal déplacée sous `build\_avant_fusion_monde\`, puis version du chantier copiée à sa place (dates conservées).
5. Contrôle par un second passage indépendant : périmètre relu sur disque (identique à l'inventaire), SHA-256 recalculé des deux côtés pour les 7 888 fichiers, présence et taille de chaque fichier mis de côté, `git status --short` du dépôt principal.

## 2. Nombres et tailles par cas
| Cas | Fichiers | Taille |
|---|---:|---:|
| 1 — seulement dans le chantier, copié | 3 875 | 2 384,1 Mo |
| 2 — identique, rien fait | 3 913 | 2 274,6 Mo |
| 3 — différent, ancien mis de côté puis copié | 100 | 126,6 Mo |
| 4 — seulement dans le dépôt principal (fichiers ignorés de `monde_production`), laissé | 0 | 0 |
| **Total du périmètre** | **7 888** | **4 785 Mo** |

Cas 1 par sous-dossier : `build\sauvegardes` 3 586 (2 209,7 Mo) ; `build\monde` 151 (72,7 Mo) ; `build\apercus` 107 (60,8 Mo) ; `build\journaux` 19 (0,3 Mo) ; `build\derives` 4 (9,3 Mo) ; `build\enc` 4 (2,2 Mo) ; `build\rapports` 1 ; `build\base_poole_pret.txt` ; `maitres` 2 (29,2 Mo : `base_poole\mnt_maitre.tif`, `base_southampton\mnt_maitre.tif`).

Cas 2 par sous-dossier : `build\monde` 1 554 (839,0 Mo) ; `build\apercus` 685 (694,9 Mo) ; `build\ancien_decoupage` 549 (115,2 Mo) ; `build\paquet` 398 (75,2 Mo) ; `build\monde_3d` 253 ; `build\godot` 109 ; `build\releve_seine` 80 ; `build\planche_bati` 77 ; `build\banque_neufs` 70 ; `build\banque_neufs_seine` 24 ; `build\derives` 22 ; `build\enc` 17 ; `build\recette` 12 ; `build\rapports` 9 ; `build\planche_remarquables` 9 ; `build\ecarts_balisage` 4 ; `build\carte_shom` 2 ; `build\sauvegardes` 1 ; deux fichiers à la racine de `build` ; `maitres` 36 (372,5 Mo : 34 `mnt_maitre.tif` et `maitres\essai\` en entier).

Cas 3 par sous-dossier : `build\monde` 54 (45,1 Mo) ; `build\enc` 25 (16,2 Mo) ; `build\derives` 19 (64,2 Mo) ; `build\recette` 2 (1,2 Mo).

## 3. Fichiers mis de côté (cas 3)
Tous sous `Pytheas\monde_production\build\_avant_fusion_monde\Pytheas\monde_production\build\` :
- `derives\` (19) : `antifer\derives.gpkg`, `antifer\derives_u4.gpkg`, `base\derives_u3.gpkg`, `base_bessin\…`, `base_brighton\…`, `base_douvres\…`, `base_flandre\…`, `base_hague\…`, `base_opale\…`, `base_opale_sud\…`, `base_seine_aval\…`, `base_solent\…`, `base_wight\…` (tous `derives_u3.gpkg`), `le_havre\derives.gpkg` et `derives_u4.gpkg`, `port_2000\derives.gpkg` et `derives_u4.gpkg`, `seine_estuaire\derives.gpkg` et `derives_u4.gpkg`.
- `enc\ENC_ROOT\` (25) : `CATALOG.031` et les 24 cellules `XX3BESIN`, `XX3BRIGH`, `XX3DIEPP`, `XX3DOVER`, `XX3FLAND`, `XX3HAGUE`, `XX3LDIEP`, `XX3MERSB`, `XX3OPALE`, `XX3OPSUD`, `XX3PCAEN`, `XX3SAVAL`, `XX3SEINE`, `XX3SOLNT`, `XX3VSAIR`, `XX3WIGHT`, `XX4ANAPP`, `XX4LHAPP`, `XX4P2APP`, `XX4SEAPP`, `XX5ANTIF`, `XX5LEHAV`, `XX5P2000`, `XX5SESTU` (`.000`).
- `monde\` (54) : `balisage.json`, `manifeste.json`, `mentions.md`, `monde.json`, `obstacles.json`, `paquet.json`, `plans_eau.json`, `tuiles\index.json` ; `ecdis\ENC_ROOT\` mêmes 25 fichiers que `enc\ENC_ROOT\` ; tuiles `11\1016\686`, `687`, `688`, `689` (`terrain.glb`), `11\1026\699`, `11\1027\699`, `13\4106\2796`, `13\4107\2796`, `13\4108\2796`, `13\4108\2797`, `9\254\172`, `9\256\174` (`altitude.bin` et `terrain.glb`), `9\254\171` (`terrain.glb`).
- `recette\manche\` (2) : `journal_ecarts.csv`, `rapport.md`.

Les versions du chantier sont en général plus grandes (index des tuiles, manifeste, balisage, journal des écarts) : le chantier portait l'édition la plus récente de l'atelier. Le dossier `build\monde` du dépôt principal est désormais celui du chantier (aucun fichier propre au dépôt principal n'y restait, cas 4 nul).

## 4. Liens et dossiers écartés
- Jonctions du chantier vers le dépôt principal, listées et non traversées : `Pytheas\.venv`, `Pytheas\enregistrements`, `Pytheas\monde_production\.venv`. Les enregistrements du chantier sont donc déjà ceux du dépôt principal : rien à ramener.
- Aucune autre jonction ni lien symbolique dans `build\` ni `maitres\essai\` ; aucun lien physique (`config_locale.toml` absent du chantier).
- Caches (`__pycache__`, `.pytest_cache`, `.godot`, `.import`) : aucun dans le périmètre, rien écarté.
- Hors périmètre au décompte du cas 4 : six `mnt_maitre.tif` du dépôt principal (`antifer`, `havre_bassins`, `le_havre`, `port_2000`, `seine_aval`, `seine_estuaire`) qui ne sont pas ignorés par git là ; non touchés.

## 5. Ce qui n'a pas été vérifié
- Le contenu des fichiers (cohérence du monde de `build\monde` après remplacement, lisibilité des `.gpkg` et des cellules) : aucune production, aucun test, aucune construction.
- Le retrait du chantier lui-même : laissé à l'orchestrateur.

## Références
Documents utilisés :
- `CLAUDE.md` (règles du projet, dossiers et chantiers).
- `chantier.py` (liens d'un chantier, contrôle avant retrait).
- `.claude\taches\journal\amers_ports.md` (forme des journaux).

Documents utiles :
- `docs\00_cadre.md` et `docs\90_organisation.md` (cadre, chantiers et fusions).
- `docs\30_monde.md` (procédure du monde, contenu de `monde_production\build`).

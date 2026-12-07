<!-- ETDEL © 2026 — journal de la tâche comblage (agent monde_socle, 30/11 au 01/12/2026) -->
# base_fonds : comblé de mer sur les pixels de l'extrait, comblé de terre borné à la fenêtre (commit d2a5f4e, `chantier/comblage`)
- **Changement** :
  - `base_fonds.py:263` `combler_pixels`, `:86` `RAYON_SECOURS` (32 pixels, ESTIME), `:806-819` : les trous de `large_secours` sont comblés sur les pixels de l'extrait, avant la mise à la grille. Le résultat ne sert qu'aux mailles restées sans fond ; le reste garde le comblage à la maille, compté et affiché.
  - `:836-840` : la terre de la fenêtre se comble depuis la seule terre de la fenêtre, puis le liseré depuis toute la terre. Avant, à Calais, fillnodata allait jusqu'à la terre anglaise de la marge, à 18 km et plus.
- **Essai** `outils/monde_socle/test_base_fonds.py` (passe) : trois extraits d'un même fond comblent au bit de même, à plus d'un rayon du bord. `emodnet_angleterre` et `angleterre_est` comblés sont égaux au bit sur leur recouvrement (715 988 pixels).
- **Fenêtres touchées**, deux passes chacune aux mêmes octets ; mailles changées en fenêtre / marge, écart maximal (fenêtre ; marge) :

  | Fenêtre | Empreinte avant → après | Mailles changées | Écart max |
  |---|---|---|---|
  | `base_opale` | fce3c850 → 3ac767ac | 8 de terre (Calais) / 80 de mer | 0,096 ; 1,66 m |
  | `base_brighton` | ef55bb9c → fb8d8d28 | 325 / 39 | 1,09 ; 2,32 m |
  | `base_hastings` | ff3d9693 → ad76b43c | 805 / 77 | 4,08 ; 2,09 m |
  | `base_douvres` | 287f8523 → b8788ec1 | 883 / 0 | 7,54 m |
  | `base_wight` | 02246197 → 6f25d334 | 1 531 / 299 | 4,60 ; 1,53 m |
  | `base_solent` | a4e30c8e → 6344c397 | 3 880 / 244 | 8,59 ; 2,63 m |
  | `base_flandre` | 3cceaeda → 66375b63 | 18 / 4 | 1,23 ; 0,72 m |
  | `base_beachy_head` | f39be0b4 → a232838f | 49 / 136 | 2,09 ; 2,59 m |

  Sauf à Opale, toutes les mailles changées sont de mer.
- **Fenêtres inchangées** : les 26 autres, une passe chacune, sont aux octets de leur empreinte de fiche. Aucune terre de fenêtre ne voyait le liseré ailleurs qu'à Opale.
- **Coutures** (dérivés anciens copiés de `fusion_seine\build`) :
  - **Brighton/Hastings** : passe ; mer égale au bit sur 1 863 mailles à 100 m. Sur tout le recouvrement, Peacehaven est réglée : 0 écart en mer à y 616 km, contre 64 avant. Restent 526 mailles de 1 à 9 mm, à y 659,8 km et plus : terre du liseré hors des maîtres, marche du niveau moyen (classe D).
  - **Wight/Solent** : passe ; mer égale au bit sur 11 443 mailles à 100 m. Hors des 100 m, 45 mailles diffèrent (124 avant), jusqu'à 4,33 m, comme avant, à l'embouchure de la Medina (Cowes). Ce n'est pas du comblé : c'est une différence de fiche (fond de Cowes chez Solent seul).
- **Non vérifié** :
  - Wight/Poole : `base_poole` absent de la copie ;
  - fenêtres sans `large_secours` : leur comblé de HOMONIM dépend encore du rectangle (Opale 1 138 et Flandre 1 252 mailles de fenêtre) ;
  - dérivés et cellules non refaits ; aucune vue ;
  - empreintes non reportées dans les fiches.
## Références
Utilisés : tâches `comblage`, `monde_cadre_30_11` ; journaux `monde_diag_253_172`, `monde_base_255_171`, `monde_base_257_171` ; `base_fonds.py`, `base_couture.py`, `fonds.py` ; fiches de base ; MNT de `fusion_seine\maitres` ; EMODnet DTM. Utiles : GDAL `GDALFillNodata` ; `docs/30_monde.md` § 7.10.5.

<!-- ETDEL © 2026 — compte rendu de la tâche monde_antifer_releve_outil (agent monde_s57) -->
# Antifer : relevé de la carte donné par la fiche, outil (agent monde_s57, 15/11/2026)
Seul fichier modifié : `outils/monde_s57/releve_carte.py`. Aucun commit ; maîtres, fiches et autres outils du dépôt intacts. `fonds.py`, `antifer.toml` et `registre.csv`, modifiés par l'autre agent, n'ont pas été touchés. Travail : `scratchpad\antifer_releve_outil\`.

**Diff** : `git diff -w` donne +83 / −14 lignes (+170 / −101 brut : le bloc des teintes est indenté sous un `else`).
- Clé `bornes` : lue dans `relever` et `poser` (défaut `BORNES`), et 6 couleurs dans les aperçus de `--cellule`.
- Avec `isobathes`, `tranches_donnees` remplace la lecture des teintes et des traits ; le reste ne change pas (tirets, surfaces, chenaux `tranche`, tables, contrôles finaux).
  - Bout d'une ligne à moins de `PEND` = 2 m (ESTIME) du bord ou d'une autre ligne : posé dessus.
  - Faces : `polygonize_full` du bord du domaine et des lignes, au cm près.
  - Contrôles bloquants : une ligne qui pend dans l'eau ; une face sans tranche ou à plusieurs (étiquettes et sondes ; une valeur égale à une borne ne compte pas) ; deux faces voisines hors des deux tranches de leur isobathe.
- `teintes` : par face, la part des pixels dont la teinte ne recoupe pas la tranche. Au-delà de `CONTREDIT` = 5 % (ESTIME), la face est listée, sans arrêt.
- `sorind` : la source écrite, défaut inchangé. En-tête de l'outil : 4 lignes.

**Non-régression** : `nonreg.py`, copie du maître dans `ancien\<zone>` et `nouveau\<zone>`.
- Ancien outil (`git show HEAD:…`) contre le nouveau, même fiche du dépôt.
- Empreintes SHA-256 des 4 tables `carte_*` et des terres et ouvrages (où `poser_sommets` peut écrire), et de la sortie, chemin masqué.
- `le_havre` et `port_2000` : **identiques**, tables et sorties.
  - Le Havre : tranches `ac40bb8a…`, isobathes `a79943e6…`, chenaux `1c5fe2e4…`, sondes `f7f95206…`, sortie `f19833f5…`.
  - Port 2000 : `a862457a…`, `ac115ae1…`, `dae39085…`, `a1d08cb1…`, sortie `9a74eb8a…`.
- `git status` : rien dans `maitres/`. Les changements de `fonds.py` de l'autre agent (relancés pendant l'essai) ne touchent ni `Grille`, ni `Milieux`, ni `lire`.

**Essai sur Antifer** (copie du maître, fiche du dépôt complétée par `antifer\fonds_essai.toml`) : 5 lignes grossières, dont un anneau fermé, et 8 étiquettes.
- L'outil va au bout : 8 faces, puis 8 tranches de 2 à 5 m jusqu'à plus de 20 m, couvrant 1 679,0 ha sans trou ; tables écrites.
- Contrôle de teinte : 8 faces sur 8 listées, normal sur des lignes grossières ; l'anneau « 19 m » est sur du blanc à 100 %.
- Essais fautifs :
  - « pend » (ligne arrêtée en pleine eau) : arrêt « isobathes qui pendent vers (607100, 490700) » ;
  - « sans » (étiquette ôtée) : arrêt « faces sans tranche… (607230, 489606) [] » ;
  - « contre » (face de 10–15 m étiquetée 8) : arrêt sur les isobathes 15 et 10 ;
  - « court » (bout à 1,5 m de la digue) : posé dessus, l'outil va au bout.
  - Premier essai : quatre lignes traversaient la digue et ressortaient au Nord ; elles ont été prises pour des lignes qui pendent, à juste titre.

**Format de fiche** (dans `[fonds.carte]`, en plus de `source`, `secours`, `date`, `sondes`, `cercles`, `chenaux` ; sans `retouches` ni `traits_vus`) :
```toml
sorind = "SHOM, carte marine de la collection d'ETDEL (03-LaHeve-StValery, niveau 14), recalee"   # ISO 8859-1, sans « œ »
bornes = [0.0, 2.0, 5.0, 10.0, 15.0, 20.0]
teintes = [[198, 221, 191, -100.0, 0.0], [199, 222, 241, 0.0, 10.0], [240, 246, 252, 10.0, 20.0], [255, 255, 255, 20.0, 1000.0]]   # r, v, b, de, à
etiquettes = [[606650, 490500, 12.0]]   # x, y, profondeur sous le ZH de la carte : une par face sans sonde
[[fonds.carte.isobathes]]
valeur = 20.0
ligne = [[604600, 489000], [604600, 490000]]   # sur l'axe du trait ; bouts à terre, hors du contour, ou à 2 m du bord ou d'une ligne
```
Plus `[fonds] fermetures = []` (lu par `Milieux`).

**Douteux, non vérifié**
- Sans `isobathes`, des `bornes` autres que celles par défaut ne marchent pas (le rang des retouches est lié aux 4 bornes, l. 370) : il faut la clé `isobathes`.
- `retouches` et `traits_vus` sont ignorés avec `isobathes`.
- Le titre des aperçus de `--cellule` dit encore « 1 m par pixel ».
- Le contrôle de teinte lira forcément quelques pixels contraires au bord des faces étroites (4 à 5 m de position).
- `PEND` et `CONTREDIT` sont ESTIME.
- `--cellule` n'a pas tourné, faute de cellule ; une `étendue tranche` n'est pas éprouvée avec les nouvelles bornes.
- Le doublon de lancement (deux processus par zone) vient du lanceur de la venv, pas de deux relevés.

**Pour `docs/30_monde.md`**
- § 7.4.2, relevé : « relevé donné par la fiche » (clés `bornes`, `isobathes`, `etiquettes`, `teintes`, `sorind`), pour une carte trop grossière pour ses teintes (Antifer, 6,2 m par pixel), avec ses contrôles bloquants.
- § 7.8.1, étape 4 : objectif d'Antifer, médiane sous 5 m et 95 % sous 13 m entre le relevé et la carte.

## Références
**Documents utilisés** : `.claude/taches/monde_antifer_releve_outil.md` ; journal `monde_antifer_fonds_preparation.md` et son complément ; `docs/30_monde.md` § 7.4.2, 7.8.1 ; `outils/monde_s57/releve_carte.py`, `fonds.py` (lecture) ; `config/zones/le_havre.toml`, `port_2000.toml`, `antifer.toml` (lecture) ; carte du SHOM d'ETDEL recalée (`etdel/carte_shom_antifer`).
**Documents utiles** : `config/zones/port_2000.toml` (`[fonds.carte]`) ; documentation de Shapely 2 (`polygonize_full`, `union_all` avec `grid_size`).

## Relecture de l'agent principal (15/11/2026)
- **Diff de `releve_carte.py` lu sans les espaces** : +83 / −14 (le diff brut, +170 / −101, vient du bloc de lecture des teintes indenté sous un `else`) : fonction `tranches_donnees` (découpage en faces, trois contrôles bloquants, contrôle de teinte listé), bornes et source lues dans la fiche avec les valeurs d'aujourd'hui par défaut. C'est le double des 40 lignes estimées, pour les contrôles demandés par la tâche.
- Les deux outils modifiés se chargent ; `maitres/` intact pour git ; aucun lien vers les sources dans son dossier de travail.
- **Non revérifié par moi** : les empreintes de non-régression sur `le_havre` et `port_2000`, l'essai à blanc et les essais fautifs.
- Limites dites par l'agent, à garder en tête : sans `isobathes`, d'autres bornes que celles par défaut ne marchent pas ; avec `isobathes`, `retouches` et `traits_vus` sont ignorés ; `--cellule` n'a pas encore tourné sur Antifer.

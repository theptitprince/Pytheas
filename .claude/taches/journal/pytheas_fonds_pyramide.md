<!-- ETDEL © 2026 — compte rendu de la tâche pytheas_fonds_pyramide -->
# Fonds du moteur lus dans les tuiles de la pyramide : `BathymetrieNiveaux` (17/11/2026)
Chantier `chantiers\pyramide` (branche `chantier/pyramide`, ebd9f9d), rien de committé. Fichiers touchés : `pytheas/commun/bathymetrie.py` (ajout après `BathymetrieGrille`, inchangée ; imports `json`, `Path`, `NamedTuple`) et `tests/noyau/test_bathymetrie_niveaux.py` (nouveau). Aucun autre fichier ; rien sous `monde\`, `chantiers\3D`, `_SIMU_ESSAI`.

## La classe (`pytheas/commun/bathymetrie.py`)
- `BathymetrieNiveaux.depuis_tuiles(dossier, zh, cote_hors_monde, **reste)` : parcourt `<z>/<x>/<y>/altitude.json` (sans index), une mosaïque float32 par niveau sur la boîte de ses tuiles, NaN ailleurs ; cote = float32(zh) − altitude, comme `depuis_monde` ; `reste` = emprise, `pas_grille_message`, `isobathes`, `cote_terre`. Refuse : en-tête autre que float32/petit/centre de maille/sud vers nord/niveau moyen, taille fausse, pas différents ou origine hors réseau dans un niveau, maille donnée par deux tuiles.
- `cotes(n, e)` : niveau le plus fin dont les quatre nœuds de `_bilineaire` (mêmes indices) sont finis, puis `_bilineaire_eau` (pied des ouvrages, `cote_terre`) ; aucun : `cote_hors_monde`. Formes diffusées (radar : colonne × ligne).
- `cotes_carte(n, e)` : idem en `_bilineaire` simple (comme `BathymetrieGrille.cotes_carte`). `cote(n, e)`, `message(pas=None)`, `_axes` : ceux de `BathymetrieGrille`, repris tels quels.
- `pas` = 5 m (le plus fin) ; `fond`, `cote_min` : max et min des grilles (hors du monde non compris) ; `chenaux = plateaux = ()` ; `isobathes`, `cote_terre`, `n_min…e_max`, `pas_grille_message` : champs.
- `present(n, e)` : vrai si un niveau répond. `cote_hors_monde` : champ obligatoire, sans défaut.
- `# shortcut: mosaïque par niveau, à découper en blocs quand le monde couvrira toute la Manche` dans `depuis_tuiles`.
- **Aujourd'hui, `BathymetrieGrille` hors de sa grille** : `_bilineaire` borne les indices (`np.clip`) : la valeur du bord est tenue à l'infini (fond du dernier rang de mailles).

## Appelants (dans `pytheas/`) et ce qu'il faudra changer pour brancher (non fait)
- `commun/zone.py` : 66 import ; 245 champ ; 286-288 `dans_emprise` → `present` pour un monde en pyramide ; 293 `a_terre` (`cote`) ; 306-309 `hauteurs_eau` (`cotes`) ; 391, 407 `message()` ; 662-684 `_bathymetrie_monde` (`depuis_monde`) → `BathymetrieNiveaux.depuis_tuiles(dossier / "tuiles", zh, <cote hors monde>, **emprise, pas_grille_message=…, isobathes=(), cote_terre=zh − pm95)` si l'index est au format 2 ; 703-708 glob de `bathy/` et 741-742 `employes` : plus de `bathy` (les `altitude.*` des tuiles comme fichiers employés) ; 858-879 `_bathymetrie_grille` (`.npz`) : rien.
- `serveur/environnement/champs.py` 479-480 (`cotes` + marée) ; `serveur/physique/contact.py` 323, 413 (`pas`) ; `serveur/capteurs/radar/grille.py` 51, 132 (`relief.cotes` en colonne × ligne) ; `outils/carte_tuiles.py` 251-258 (`cotes_carte`), 311 (`isobathes`), 369-370 (`message(pas)`) ; `banc_essais/essais_j5.py` 275 (`chenaux[0]`, zone d'essai seule) : rien à changer.
- Indirects (`Zone.hauteurs_eau`, `a_terre`, `dans_emprise`) : sondeur et fond publiés `serveur/publication.py` 329, 450, 542, 693-695 ; `serveur/salle.py` 364, 424, 1002 (`dans_emprise` : placement des navires, à passer par `present`) ; `serveur/physique/petits_fonds.py` 263, `serveur/contacts.py` 250. Hors du monde : eau profonde, donc jamais « à terre » ; la carte (`message`, `carte_tuiles`) y montrera `cote_hors_monde` comme une sonde : à décider (NaN ou tranche « hors carte »).

## Essais (sortie réelle)
1. Dépôt, monde synthétique (niveau 13 à 10 m, tuile de 15 à 5 m dedans, NaN au bord ; valeurs à la main) : `5 passed in 0.14s` : fin, grossier, hors du monde, `present`, formes diffusées, relecture aux mêmes octets, deux appels et deux chargements au bit, `_bilineaire_eau` au bit de `BathymetrieGrille` à même origine, maille double refusée.
2. Monde réel (`scratchpad\fonds_pyramide\monde_reel.py`, `monde_reel.log` ; 162 tuiles de `chantiers\3D\build\monde\tuiles`, zh −4,79, PM95 +3,15, hors du monde = 100 m pour l'essai) :
   - chargement 0,06 s ; mosaïques 15 : 2028 × 4013, 32,6 Mo (33 % rempli) ; 13 : 1865 × 4800, 35,8 Mo ; 11 : 3,2 Mo ; 9 : 1,1 Mo ; **72,6 Mo** (contrat : 66,6 ; le 13 est plus grand qu'estimé).
   - le_havre, 10 000 points à plus de 10 m du contour : niveau 15 partout ; **5 535 égaux au bit** (carte 5 524), écart max 8,3e-13 m (carte 1,9e-12) ; aux nœuds (centres de maille) 10 000/10 000 au bit. port_2000 : 5 548 au bit (5 542), écart max 2,3e-12 m (2,6e-12) ; nœuds 10 000/10 000.
   - chenal : **aucun `DRGARE_A` à l'ouest de x = 600 000** dans les maîtres le_havre, port_2000, seine_estuaire (29 objets, x min 600 000) : à n = 471 500, de 590 000 à 596 000 le 11 répond, de 597 000 à 599 000 le 13 (base, 13,51 / 13,12 / 10,41 m, pas un plat). Fait à la place : 1 000 points dans les fonds dragués des trois maîtres (intérieur à 20 m) : le 15 y répond partout ; le 13 lu seul : 1 000/1 000 = float32(zh) − float32(zh − DRVAL1) au bit, |cote − DRVAL1| ≤ 1,5e-6 m (DRVAL1 de 2,1 à 17,3 m).
   - 1 000 points hors de toute tuile : 1 000 à la cote hors du monde, 0 présent. Boîte du monde (100 000 points) : 68 % hors du monde (le 9 n'a que 3 tuiles, rien à l'est de 634 000), 18 % au 9, 9 % au 11, 3,5 % au 13, 0,7 % au 15.
   - **5 points, médiane** : `BathymetrieGrille` 45 µs ; `BathymetrieNiveaux` 64 µs (15), 81 (13), 96 (11), 111 (9), 64 (hors du monde). Message : 42 × 42 cotes au pas de 2 560 m.
3. Essais existants qui touchent `bathymetrie.py`, code du chantier, zones de `Pytheas\monde` (greffon `zones_principales.py` du scratchpad : le chantier n'a ni `le_havre` ni `port_2000`, sans lui 11 échecs « zone introuvable ») : `hydro/test_quai_monde.py`, `noyau/test_lambert_seul.py`, `noyau/test_monde_carte_radar.py`, `scenarios/` + le nouveau : `199 passed, 1 skipped` (« zone essai_monde absente », absente aussi de `Pytheas\monde`). En plus `hydro/` et `environnement/` entiers (`-m "not lent"`) : `542 passed, 1 deselected, 1 xfailed`.

## Choix
- Fichier d'essais : le dépôt versionné n'en a pas (`tests/` dans `.gitignore`) ; ils sont dans `Pytheas\tests\` (copie principale), ceux de `pytheas/commun` sous `noyau\`. Mis dans `chantiers\pyramide\tests\noyau\` (même place dans le chantier) : **à recopier dans `Pytheas\tests\noyau\` à la fusion**, git ne le portera pas.
- `message`, `cote`, `_axes` empruntés à `BathymetrieGrille` (même code, même sens) ; `fond` et `cote_min` sans la cote hors du monde ; erreurs en `ValueError` (comme `BathymetrieGrille` ; `zone.py` les enveloppe) ; un niveau sans réponse ne lance pas l'interpolation (gain de 40 µs par niveau traversé).

## Douteux ou non vérifié
- **Bit à bit avec `BathymetrieGrille` : tenu aux nœuds, pas entre eux (55 % des points).** `_bilineaire` calcule `(n − n0) / pas` : l'arrondi de ce quotient dépend de l'origine de la grille (ordre de grandeur de l'indice) ; la mosaïque n'a pas l'origine de `bathy/` (600 000 / 470 000, 603 000 / 466 000). Écart ≤ 3e-12 m. Inévitable sans toucher `BathymetrieGrille` ; le déterminisme de la nouvelle classe, lui, est au bit (deux appels, deux chargements). À trancher : tolérance de 1e-11 m pour le contrôle du point 6 du contrat.
- Le chenal « dragué au 13 à l'ouest de x = 600 000 » n'existe pas dans les grilles livrées (aucun maître n'y porte de `DRGARE_A`) : question pour Monde.
- Coût par appel 1,4 à 2,5 fois `BathymetrieGrille` ; non mesuré dans le pas physique complet ni avec plusieurs navires. `present` évalue point par point.
- Consignes lues en partie : § 4.7-4.8 du cadre, 7.3.4, 7.5.1, 7.5.2, 7.12.1, 7.16, 5.8 et 5.10 ; § 2-4.6 du cadre et § 5.9 survolés seulement.

## Références
### Documents utilisés
- `CLAUDE.md` ; `.claude/taches/pytheas_fonds_pyramide.md` ; `.claude/taches/journal/monde_pyramide_contrat.md` (point 3).
- `docs/00_cadre.md` § 4.7, 4.8 ; `docs/30_monde.md` § 7.3.4, 7.5.1, 7.5.2, 7.12.1, 7.16 ; `docs/10_physique.md` § 5.8, 5.10.
- Pytheas (ebd9f9d) : `pytheas/commun/bathymetrie.py`, `zone.py`, `chemins.py` ; appelants listés ci-dessus ; `Pytheas\tests\` (conftest, `test_quai_monde.py`).
- Monde : `chantiers\3D\outils\monde_3d\grilles.py`, `config\monde.toml`, `maitres\{le_havre,port_2000,seine_estuaire}\maitre.gpkg` (lecture) ; `Pytheas\monde\{le_havre,port_2000}\monde.json` et `bathy\`.
### Documents utiles
- `docs/50_postes.md` (bord du monde) ; question S5 du contrat (hors du monde : eau profonde, alerte au poste instructeur).
- OGC GeoPackage 1.3, § 2.1.3 (en-tête des géométries, lu par le script d'essai).

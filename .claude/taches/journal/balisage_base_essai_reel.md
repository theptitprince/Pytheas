<!-- ETDEL © 2026 — journal de l'essai réel du balisage flottant de la base (base_large_sussex), 26/11/2026 -->
# Balisage de la base : essai réel sur base_large_sussex (Greenwich), 26/11/2026

Aucun code des trois branches n'a été modifié et rien n'a été commité. Les copies employées sont les suivantes :
- Monde : `chantiers\balisage_base`, 36dce28 ;
- Pytheas : `chantiers\bateau_feu`, ffac566 ;
- Phileas : `chantiers\bateau_feu_phileas`, 533daa1.

Le code servi est vérifié : `pytheas.__file__` est sous `chantiers\bateau_feu`, et `donnees_moteur.__file__` et `generer.__file__` sous `chantiers\balisage_base`.

Le PC est partagé : sa charge, notée avant chaque passage, allait de 0 à 12 %.

**Attention** : un script lancé hors du dossier du chantier importe `Pytheas\pytheas`, parce que l'installation éditable du `.venv` pointe là. Il faut donc lancer `-m` depuis `chantiers\bateau_feu`, ou poser `PYTHONPATH=.`.

## 1. Monde d'essai (chemin le plus court)

J'ai pris le monde livré, je l'ai copié, puis j'ai remplacé quatre fichiers et j'ai rescellé la copie. Je n'ai ni lancé la chaîne, ni appelé `monde()` (qui écrit dans `build/monde` et y attend les tuiles), ni fait de lien vers `Pytheas\monde` : charger un monde y écrit `carte/`.

1. **Copies**, faites par `robocopy D:\CLAUDE_CODE\_SIMU\Pytheas\monde\manche <dest> /E /XD carte /MT:8` (702 Mo, 1 479 fichiers) :
   - `chantiers\bateau_feu\monde\manche` reçoit le balisage LSUSX ;
   - `chantiers\bateau_feu\monde\manche_avant` reste la copie telle quelle et sert de témoin.

   Les deux dossiers sont ignorés par git (`git check-ignore` : `.gitignore:42 monde/*/*`) et `git status` reste vide.
2. **`balisage.json` et catalogue**, refaits par `unir()` et `texte()` de `donnees_moteur` :
   - script `<scratchpad>\union_lsusx.py`, lancé depuis `chantiers\balisage_base` par `PYTHONPATH=. D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe <scratchpad>\union_lsusx.py <scratchpad>\union` (16 s) ;
   - union des maîtres fins de `config/monde.toml` et des fenêtres de la base.
3. **Remplacés dans `monde\manche`** :
   - `balisage.json` ;
   - `banque/catalogue.json` ;
   - 4 `.glb` ajoutés depuis `chantiers\balisage_base\banque` : `bateau_feu`, `bouee_cardinale_est`, `bouee_cardinale_nord` et `voyant_cardinal_est`. Les 25 autres sont aux mêmes octets que la banque.
   - `ecdis/ENC_ROOT/XX3LSUSX.000`, pris dans `chantiers\balisage_base\build\enc\ENC_ROOT` : édition 3, sha256 013c01fd…0684, contre e1dfb72d… pour l'édition livrée.
   - `CATALOG.031` est laissé tel quel : il décrit encore l'ancienne LSUSX.
4. **Scellement** : `generer.sceller(<monde\manche>)` est passé avec `carte/` mis de côté pendant l'opération. Sans cela, `carte/` entrerait au manifeste et le rendu suivant de LSUSX ferait refuser le monde. La version passe de a63594a5cd0b à 2344802a18ca.

### Preuve
- `balisage.json` : 363 objets livrés et 382 dans le monde d'essai.
  - Les 363 objets livrés sont **égaux champ pour champ**, et aucun n'est absent.
  - 19 objets sont ajoutés, tous en `BLSU-` : BOYCAR 4, BOYSPP 3, LITVES 1, LIGHTS 7, TOPMAR 4.
  - 37 obstacles, autant que dans le `obstacles.json` livré : il est gardé tel quel et seul le nombre a été comparé.
- 6 doublons ôtés.
  - Seule remarque : `havre_bassins` n'a ni balisage ni obstacle.
- **Greenwich, `BLSU-LITVES-0001`** : `"classe": "LITVES"`, `flottant` vrai, `cible_radar` vrai, `modele` `bateau_feu`, OBJNAM « Greenwich Lightvessel ».
  - Position : x 594 656,75, y 574 129,82, soit 50,408973° N et 0,001595° W.
  - Feux de `support` = BLSU-LITVES-0001 : BLSU-LIGHTS-0006 (LITCHR 2, SIGPER 5 s, `flottant` vrai) et BLSU-LIGHTS-0007 (LITCHR 1, feu de mouillage, `flottant` vrai).
- Catalogue : 4 entrées ajoutées, les entrées communes sont inchangées. `bateau_feu` a le nœud `feu` à 12,0 m.
- `charger_zone` (le chargeur du serveur) :
  - `manche_avant` : **152 balises** ;
  - `manche` : **160 balises**, dont 1 `bateau_feu`, cardinales N 4, E 1, S 3, O 3 et spéciales 73.
  - L'écart est de +8, soit 4 BOYCAR, 3 BOYSPP et 1 LITVES.

## 2. Serveur réel

Scénarios temporaires, rangés dans `<scratchpad>\scen\` :
- `greenwich_3M.toml` : E-Flexer à l'arrêt, cap 180, à 3,0 M au Nord de Greenwich (50,4589726° N, 0,0015950° W), zone `manche` ;
- `greenwich_025M.toml` : le même, à 0,25 M.

Chaque passage est lancé par `<scratchpad>\essai.sh`, qui démarre le serveur de durée bornée puis, s'il y a lieu, une fenêtre Phileas hors écran. La commande du serveur :
```
cd D:\CLAUDE_CODE\_SIMU\chantiers\bateau_feu
.venv\Scripts\python.exe -m pytheas.serveur --scenario <scratchpad>\scen\greenwich_3M.toml --duree 40 [--zone manche_avant] --ecoute 127.0.0.1 --port-tcp 47340 --port-udp 47341 --sans-nmea --enregistrements <scratchpad>\enreg
```

Résultats :
- **Sans erreur** : 19 passages du serveur, tous en rc 0 et sans Traceback.
- 13 fenêtres Godot : toutes en rc 0, sans SCRIPT ERROR ni Parse Error.
- Au premier lancement, chargement et rendu des 35 cellules ont pris environ 70 s, sur 1 min 50 s en tout, les 40 s de simulation comprises. Ils sont refaits parce que `empreinte_code` change avec `rendu_s57.py` sur cette branche.
- Avec LSUSX : `Rendu S-57 : XX3LSUSX.000 → carte/rendu_s57/XX3LSUSX.json (524 objets)`, contre 499 sans.
- Le serveur n'écrit pas de compte des balises : les comptes du § 1 viennent de `charger_zone`, sur le même code et le même monde.

## 3. Radar : écho du bateau-feu à 3 M

Fenêtre lancée par :
```
godot --path chantiers\bateau_feu_phileas --position -6000,-6000 --resolution 1600x900 --audio-driver Dummy -- --serveur 127.0.0.1 --port-tcp 47340 --fenetre --application radar --navire propre --port-radar 47342 --radar-essai emission=1,portee=6,vrm1=3,ebl1=180 --capture <png> --capture-apres 70 --quitter-apres 80 --mesure-ips
```
Godot est celui de `GODOT_PYTHEAS` (4.7.2), avec `APPDATA` redirigé vers le scratchpad.

- **Avec LSUSX** : un écho net droit devant (cap 180, tête en haut), sur la VRM de 3,00 M. 20 px jaunes saturés, contre 0 px au même endroit sans LSUSX.
  - Côté Phileas : 54 188 rayons reçus, 0 écarté, 0 SCRIPT ERROR, bilan `erreurs=0`.
  - Sans LSUSX, rien sur la même image : la mer est vide dans les 6 M.
- **σ, hauteur et S/N**, calculés par les fonctions du radar (`processus.sigma_navire`, constantes de `cibles()`, `echos.snr_rayons` sans grille ni météo), avec le script `<scratchpad>\echo_greenwich.py`.
  - Bateau-feu à 5 556 m, impulsion 0,70 µs, de 0 à 12 m :

    | Émetteur | Bande | Antenne | σ | S/N max par impulsion |
    |---|---|---|---|---|
    | TX A | X | 31,6 m | 1 988 m² | **40,6 dB** |
    | TX B | S | 28,6 m | 1 132 m² | **46,8 dB** |

  - Une bouée au même point, pour comparer : 4,4 dB en X (5 m², 3,5 m), 16,2 dB en S (0,5 m²).
- Pas de trace RACON : RTPBCN n'est pas dans `balisage.json` (contrat du § 7.12.1), comme prévu.

## 4. `rendu_s57`

```
cd chantiers\bateau_feu
.venv\Scripts\python.exe -m pytheas.outils.rendu_s57 --zone manche
```
Le rendu de LSUSX avait été retiré avant ce passage.

- rc 0 en 9,7 s : `Rendu S-57 : XX3LSUSX.000 → … (524 objets)`, édition 3 du 20261126, sans avertissement.
- Greenwich est rendu de bout en bout : `"c": "LITVES", "k": "bateau_feu", "x": "LtV Greenwich Lightvessel"`, COLOUR 3, INFORM AIS (MMSI 992351032), SCAMIN 699999.
- Points rendus de la cellule :
  - LIGHTS 7, TOPMAR 4, FOGSIG 4, RTPBCN 2 ;
  - BOYCAR 4 : 2 S, 1 N, 1 E ;
  - BOYSPP 3 : charpente, sphérique, espar ;
  - LITVES 1.

## 5. Carte du poste instructeur et ECDIS

J'ai repris la méthode du projet : `--capture`, `--capture-apres`, `--quitter-apres` et `--ecdis-essai` des postes, fenêtre hors écran, comme dans `monde_carte_radar.md` et `configurateur_radar_ecdis.md`.

Le poste instructeur n'a pas d'option de zoom. J'ai donc employé un pilote temporaire, `<scratchpad>\pilote_instructeur.gd`, passé en `--script`, comme dans `carte_s57_infos.md`. À 20 s, il centre la carte sur Greenwich à 0,25 px/m, et la capture reste celle du poste. Aucun lanceur n'est livré.

- **ECDIS** : `--application ecdis --navire propre --ecdis-essai echelle=10000,couches=all`, avec le scénario à 0,25 M.
  - La vue est centrée sur le navire propre, pas sur Greenwich ; je ne l'ai pas décentrée. Greenwich est à 0,25 M au Sud, dans l'image.
  - Le symbole LITVES02 (coque et mât) est présent, avec le feu `Fl.W.5s15M`, le feu de mouillage `F.W` et l'éclat.
  - Overscale ×18, normal pour une cellule XX3. 0 SCRIPT ERROR, bilan `erreurs=0`.
- **Poste instructeur** : `res://instructeur/instructeur.tscn`, `--navire propre`.
  - La carte S-57 est centrée sur Greenwich avec le même symbole et les deux feux.
  - Bilan `connecte=true … erreurs=0 salle=true`.
  - Le dessin « coque rouge et mât » de `carte_2d.gd` ne se voit pas, puisque la carte S-57 est au-dessus.

**Défaut relevé** (corrigé ensuite, § 7). Le nom « LtV Greenwich Lightvessel » ne s'écrit ni sur l'ECDIS ni au poste instructeur, alors que la case Noms est cochée.
- Cause, d'après la lecture de `socle/carte_s57/carte_s57.gd` (Phileas 533daa1) :
  - `cadre_symbole("bateau_feu")` réserve 24 × 12 px, soit ±12 px autour du point (l. 1253) ;
  - les quatre places d'un nom qui n'est pas un feu sont à ±9 px (l. 1299) ;
  - `_occupe` trouve donc toujours le cadre du symbole lui-même, et le texte n'a jamais de place.
  - Une bouée (±7 px) n'a pas ce problème.
- Le correctif, à décider par l'orchestrateur et l'agent interface, consiste à décaler les places de ±13 px au moins pour ce symbole, ou à les tirer de la largeur du cadre.

## 6. Coût : valeurs brutes, point de départ

« Sans » est `manche_avant` (152 balises). Exception : le passage 1 « sans » du serveur, le passage 1 du radar et la capture témoin ont tourné sur `monde\manche` avant le remplacement des fichiers, aux mêmes octets que le monde livré.

« Avec » est `manche` (160 balises, LSUSX). Le code, le scénario et la position sont les mêmes ; les passages sont alternés, avec la charge du PC notée en %.

**Pas moyen du serveur**, serveur seul, scénario à 3 M :

| Passage | Sans | Avec |
|---|---|---|
| 1 (40 s) | 1 514 µs (max 7 274) | 1 385 µs (max 6 901) |
| 2 (60 s) | 1 347 µs (charge 6) | 1 356 µs (charge 0) |
| 3 (60 s) | 1 380 µs (charge 1) | 1 330 µs (charge 1) |

Avec une fenêtre radar : 1 566 et 1 503 µs sans, 1 547 et 1 465 µs avec.

**Lot du radar** (6 M, TX A, 80 s de fenêtre) :

| Passage | Sans | Avec |
|---|---|---|
| 1 | 646 lots, 17,3 ms (92,4 au plus) | 662 lots, 16,8 ms (66,6 au plus) |
| 2 | 676 lots, 16,5 ms (67,9 au plus), charge 2 | 676 lots, 17,2 ms (66,2 au plus), charge 12 |

- Grille 4 222 × 5 685 au pas de 61,39 m, en 11,4 à 14,0 s.
- 2 fenêtres fines (4,2 s au plus) et 50 instantanés sautés au départ, partout.

**Images/s de la vue 3D** (`--application vue --mesure-ips --quitter-apres 70`, hors écran, gl_compatibility, passerelle 3D). La vue se lance sur les deux lieux :

| Lieu | Sans | Avec |
|---|---|---|
| Greenwich, 0,25 M (tuile de base) | 495,6 (charge 1) | 529,8 (charge 3) |
| Le Havre, `manche_eflexer_maquette`, passage 1 | 142,3 (charge 7) | 106,1 (charge 9) |
| Le Havre, passage 2 | 97,5 (charge 3) | 100,9 (charge 8) |

- **Lecture** : aucune différence mesurable. Les écarts changent de signe d'un passage à l'autre et restent dans le bruit du PC partagé. Au Havre, sans LSUSX, on passe de 142 à 97 i/s d'un passage au suivant.
- La mesure à environ 1 350 objets viendra après la chaîne complète.

## Captures (`D:\CLAUDE_CODE\_SIMU\captures\balisage_base\`)
- `radar_greenwich_3M_avec_lsusx.png` et `radar_greenwich_3M_avec_lsusx_zoom.png` : écho sur la VRM de 3 M, EBL 180.
- `radar_greenwich_3M_sans_lsusx.png` : témoin, sans écho.
- `ecdis_greenwich_10000.png` et `ecdis_greenwich_10000_zoom.png` : symbole LITVES02 et feux.
- `instructeur_greenwich.png` : carte centrée sur Greenwich, 0,25 px/m.
- `instructeur_manche_ensemble.png` : vue de départ, sans zoom.
- `vue3d_greenwich_025M.png` : le bateau-feu vu de la timonerie à 0,25 M, petit et de bout. L'aspect reste à ETDEL.

## Processus
- Lancés : serveurs (PID MSYS 501192 à 503046), chacun borné par `--duree` et sorti en rc 0.
- Fenêtres Godot : chacune fermée par `--quitter-apres`, rc 0.
- Contrôle final : aucun port 47340 à 47342 ouvert et aucun processus à moi restant. Rien d'autre n'a été arrêté.

## Restes sur le disque
- `chantiers\bateau_feu\monde\manche` et `monde\manche_avant` (environ 850 Mo chacun avec `carte/`) sont ignorés par git et gardés pour rejouer.
  - Ils sont à retirer à la main quand l'orchestrateur le dira.
  - Effet sur les tests `test_monde_carte_radar` du chantier sur `manche` : non vérifié. Ils échouaient faute de `monde\manche\zone.toml`, que ces copies n'ont pas non plus.
- Sessions, journaux et scripts sont dans le scratchpad : `C:\Users\Etienne\AppData\Local\Temp\claude\efbde2ad1d5d927e\b4c846f6-c139-4786-82f2-2ecc11142e6e\scratchpad`.

## 7. Correctif du nom du bateau-feu (accordé par l'orchestrateur, Phileas `chantier/bateau_feu`)

- **Commit 9c337a3** (parent 533daa1), identité theptitprince, sans push. Seul fichier : `socle/carte_s57/carte_s57.gd`, 4 lignes ajoutées et 1 retirée.
- **Changement** : les places du nom d'un objet ponctuel qui n'est pas un feu se tirent du cadre de son symbole :
  ```
  var d := maxf(9.0, cadre_symbole(p["k"], Vector2.ZERO).end.x + 2.0)
  places = [Vector2(d, -6.0), Vector2(d, 14.0), Vector2(-d - largeur, -6.0), Vector2(-d - largeur, 14.0)]
  ```
  - Le cadre est symétrique ; la marge est de 2 px et le minimum de 9 px.
  - Bouées (±7) : 9 px, comme avant. Petits symboles (±6) et noms sans cadre : 9 px, comme avant.
  - Bateau-feu (±12) : 14 px.
- **Contrôles** :
  - `--headless --check-only --script res://socle/carte_s57/carte_s57.gd` : rc 0 ;
  - ouverture `--headless --quit-after 200` : rc 0, 0 SCRIPT ERROR ni Parse Error.
- **Captures avant et après sur Le Havre**, même méthode (§ 5), monde `manche`. Scénario `<scratchpad>\scen\havre_arret.toml` : `manche_eflexer_maquette` à 0 nœud.
  - L'ECDIS est à 1:10 000.
  - L'instructeur passe par le pilote `<scratchpad>\pilote_point.gd`, centre fixe sur n 471 802,59 et e 602 157,03, 0,25 px/m.
- **Comparaison au pixel** :
  - **Instructeur** : 536 px diffèrent, tous dans la boîte (443, 449)–(708, 513), qui couvre le navire propre et son étiquette (dérive au courant). Aucun nom ne bouge : LH13 à LH20, SRH, MIANTONOMAH, ARTOIS, digues, feux.
  - **ECDIS** : 27 309 px diffèrent à l'état brut, sur tous les contours (`noms_ecdis_havre_diff_brut.png`). La carte suit le navire, qui a dérivé d'une fraction de pixel. En admettant un décalage d'un pixel et un écart de 60/255, il reste **0 px** différent.
- **Greenwich après** : « LtV Greenwich Lightvessel » est écrit à droite du symbole LITVES02, entre F.W et Fl.W.5s15M, sur l'ECDIS (1:10 000) comme au poste instructeur (0,25 px/m).
- **Captures** (`capturesalisage_base\`) :
  - `noms_ecdis_havre_avant.png` et `noms_ecdis_havre_apres.png` ;
  - `noms_instructeur_havre_avant.png` et `noms_instructeur_havre_apres.png` ;
  - `noms_ecdis_havre_diff_brut.png` ;
  - `noms_ecdis_greenwich_apres.png` et `noms_ecdis_greenwich_apres_zoom.png` ;
  - `noms_instructeur_greenwich_apres.png` et `noms_instructeur_greenwich_apres_zoom.png`.
- **Non fait** :
  - aucune comparaison au pixel exact de l'ECDIS : elle demanderait un navire immobile ou un centre fixe ;
  - les zones à symboles larges autres que le bateau-feu (aucun cadre plus large que ±12) ne sont pas regardées ;
  - aucun LITFLT dans le monde, donc aucun essai sur lui.

## Non fait ou non vérifié
- Le nom LtV : corrigé ensuite (§ 7, Phileas 9c337a3).
- `CATALOG.031` n'est pas refait pour LSUSX édition 3. L'ECDIS de Phileas a lu la cellule sans s'en plaindre.
- Pas de compte des balises dans la sortie du serveur elle-même : il vient de `charger_zone`.
- Le niveau reçu au radar est calculé sans grille ni masque ; l'image, elle, vient du vrai processus.
- Vue 3D : l'aspect du modèle et la hauteur du feu ne sont pas jugés (franc-bord en attente d'ETDEL).
- Coûts mesurés sur des passages courts, sur un PC partagé. Pas de mesure à environ 1 350 objets.
- Ni Sandettie ni les autres fenêtres de la base, qui ne sont pas écrites.

## Références

### Documents utilisés
- `_SIMU\CLAUDE.md` (commandes, règles 2, 4 et 10) ; `.claude\taches\monde_balisage_base.md` (Vérifications).
- `.claude\taches\journal\monde_balisage_base.md`, `interface_bateau_feu.md`, `monde_carte_radar.md`, `configurateur_radar_ecdis.md`, `carte_s57_infos.md`, `radar_latence_mesure.md`, `phileas_maree_captures_instructeur.md`.
- Code : `pytheas/commun/zone.py` (`_charger_monde`, `_manifeste_monde`), `pytheas/outils/rendu_s57.py`, `pytheas/serveur/capteurs/radar/processus.py` et `echos.py` ; `outils/monde_3d/donnees_moteur.py` (`unir`, `texte`) et `generer.py` (`sceller`) ; Phileas `poste/arguments.gd`, `poste/radar/ecran_radar.gd`, `poste/ecdis/ecran_ecdis.gd`, `poste/carte_2d.gd`, `socle/carte_s57/carte_s57.gd`.

### Documents utiles
- `docs/30_monde.md` § 7.12.1 et 7.12.5 ; `docs/20_instruments.md` § 6.3 ; `docs/50_postes.md`.

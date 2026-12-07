<!-- ETDEL © 2026 — compte rendu de la tâche pytheas_monde_tuiles -->
# Le serveur lit le monde en tuiles depuis `monde\manche\` (22/11/2026)
`chantiers\pyramide`, `chantier/pyramide` : 5b62681 → **55fa1cc** (pas de push, pas de fusion). Monde 1c1ef0a3d43e. Ports 47310/47311 (vidéo radar vers un port éphémère du client de mesure). Scripts au scratchpad `pytheas_tuiles\`.
**À trancher** : point 5 non conforme, donc les trois scénarios du Havre et de Port 2000 ne sont **pas** repointés (6 bis fait sur `manche_eflexer_maquette` seul) ; pas de la grille radar sur `manche` : **36,27 m**, contre 5 m sur `le_havre`.
## 1-2. Copie et mesures avant retouche (5b62681)
- Contrôle de la copie : les 798 fichiers du manifeste sont présents, à leur taille ; hors manifeste : `paquet.json` seul. Même résultat pour la recopie `manche_174`.
- Conditions de mesure : marée VE du monde (scénario en copie), cabine radar en émission, 40 s ; `PYTHEAS_MAREE_ESSAI` absente partout.
- Premier lancement après une livraison : PRET en 27,1 s (14 rendus S-57 en 18 s), pic du serveur 1 437 Mo. Lancements suivants : PRET en 5,5 s ; serveur pic 1 106 Mo, fin 797 ; radar pic 695 Mo, fin 467 ; première vidéo 10,5 s après la demande, 54 instantanés jetés ; calcul moyen 1 357 µs.
- Sans radar, marée fixe : serveur pic 534 Mo, fin 446. `charger_zone` : 3,0 s, pic 528 Mo, 422 Mo ensuite. Mosaïques : 297 Mo (dont `fonds_25` 192 Mo, remplie à 57 %). `rejouer` : IDENTIQUE au bit près.
## 3. Preuve « tuile neuve prise sans rien toucher » (faite avant et après retouche, même résultat)
- Méthode : dossiers renommés (`manche` → `manche_187`, `manche_174` → `manche`), puis remis. Même code, même scénario suivi, aucun code ni config touché.
- Contenu lu : 174 tuiles et 10 cellules (5fd0733d1a04), puis 187 tuiles et 14 cellules. Point x 652 000, y 517 000 (tuiles neuves 9/257/173 et 11/1028/695) : hors du monde avec 174 tuiles (cote hors monde 46,38 m) ; avec 187 tuiles, niveau 25 m, cote 7,380 m au ZH.
- Au navire : 15,100 m dans les deux. La cote hors du monde (ESTIME : la plus profonde du niveau 9) suit le monde : 46,38 puis 57,08 m.
## 4. Corrigé (55fa1cc)
- **Fonds d'après l'index** (`zone.py` 707 et 759-764, `bathymetrie.py` `depuis_tuiles` 475-526) : `altitude.*` et `fonds_25.*` de l'index seulement, tous dans les fichiers employés de l'empreinte ; une tuile hors de l'index n'est pas lue, une grille listée et absente refuse la zone. `depuis_tuiles` prend désormais une liste d'en-têtes ; aucun appelant hors de Pytheas, mais d'autres chantiers ont leur copie de `zone.py`, à fusionner.
- **Manifeste** (`zone.py` 640-668) : lu une fois par chargement, sans `lru_cache` (il restait périmé si le monde changeait sous un serveur lancé). Présence et taille de chaque fichier contrôlées, refus « à relivrer » sinon.
- **Mosaïques par blocs** de 128 × 128 mailles (`_Blocs`, 391-418) : environ 165 Mo au lieu de 297, une tuile lue à la fois.
- **Interpolation commune réécrite** : coins lus une fois par niveau (`_coins`/`_interpoler` 114-157, `_repond`/`_cotes` 544-575). `_bilineaire` et `_bilineaire_eau` gardent la même formule, désormais partagée avec `BathymetrieGrille` et la zone `essai`. Code physique commun : **le banc n'a pas tourné dessus**.
- **Contrôles au bit** :
  - ancien module (5b62681) contre code commité, en float32 et float64, terre et eau mêlées, points hors grille : 24 comparaisons sur 100 000 points, 0 écart ;
  - `manche`, 380 000 points (bords de niveaux, NaN et hors monde compris), plus un appel en forme de grille radar : `cotes`, `cotes_carte`, `present`, `fond`, `cote_min`, cote hors monde, message « zone » (hors empreinte) et empreinte de la grille radar identiques ;
  - la session d'avant (215939) se rejoue IDENTIQUE au bit près avec le nouveau code, malgré l'avertissement d'empreinte. L'empreinte change parce que `fonds_25` est passé dans les fichiers employés.
- **Après retouche** :
  - `charger_zone` 2,9 s, pic 359 Mo, 296 ensuite ; serveur sans radar, marée fixe : pic 366 Mo, fin 310 (contre 534 et 445) ; marée VE et radar : serveur pic 686 Mo, fin 350 ; radar pic 591 Mo, fin 337 (contre 1 106 et 695) ;
  - **construction de la grille radar plus lente** (appel en grille 1,8 fois plus long) : première vidéo 11 à 14,6 s après la demande au lieu de 10,5 s, 87 à 95 instantanés jetés au lieu de 54 ;
  - calcul moyen en alternance (marée fixe, sans radar) : 941 et 1 062 µs avant, 1 025 et 1 095 µs après ; 5 points au niveau 15 : 62 µs contre 55 en mosaïque pleine.
- **Format 1 gardé** : la zone `essai` est au format `zone.toml` ; seules `le_havre` et `port_2000` sont au format 1.
## 5. Le Havre et Port 2000 contre `manche` : NON CONFORME (copies des zones lues, `Pytheas\monde` non touché)
- **Fonds**, 10 000 points par contour :
  - `le_havre` : 9 959 points à 1e-11 m près (5 455 au bit), 41 au-delà, au plus 0,94 m ;
  - `port_2000` : 9 846 points à 1e-11 m près ; parmi les autres, 138 à terre des deux côtés (relief, jusqu'à 19,4 m) et 16 en eau (jusqu'à 11,2 m, x 605 621, y 471 933) ; « à terre » identique.
- **Faces de quai** : 32 de chaque côté, 23 communes. Le Havre : 4 faces aux mêmes extrémités et longueurs, sommets différents. Port 2000 : 5 faces déplacées de 3,6 à 10 m (x 605 420 à 605 655). **Obstacles de contact** : 248 contre 249, 216 communs ; l'écart vient des nombres de sommets, aucun objet ne manque.
- **Cause, vérifiée** (EDTN lu dans les cellules) : anciennes zones en édition 3, `manche` en édition 4 des deux maîtres. Monde et ETDEL doivent dire si l'édition 4 est l'état voulu.
- En attendant, `test_fonds_egaux_aux_zones` (×2) et `test_memes_quais` échouent sur ces données (sautés faute de zones dans le chantier une fois les copies retirées).
## 6. Non fait (point 5) ; 6 bis sur `manche_eflexer_maquette.toml` seul
- `maree_m` et son commentaire remplacés par les cinq lignes demandées ; description du scénario mise d'accord. Le scénario se charge. Message `champs` au pas 0 : coefficient 95, surélévation au navire **7,93 m au-dessus du ZH**.
## 7. Dossier d'essai (`installation\construire.ps1` : 2 lignes d'en-tête, 398-405)
- Miroir de `<racine>\monde\manche` vers `<sortie>\monde\manche` par robocopy /MIR, `carte\` exclu (ni copié ni effacé), rien si la source manque. Les autres dossiers de `monde\` ne sont pas touchés.
- Essayé sur une sortie au scratchpad : fichier étranger effacé, `carte\` et `monde\autre\` gardés, 798 fichiers aux bonnes tailles. Pas de `zone.toml` : `monde.json` suffit.
- Les rendus sont refaits par cellule d'après son SHA-256 et le code (dans l'exe : taille et date de l'exe), donc toute reconstruction refait les 14 rendus au premier lancement (environ 18 s).
## 8. Essais
- Essais courts (code du chantier vérifié) : 1 511 passés, 20 échecs, les mêmes sur l'ancien code : 17 essais de `main` en avance sur la branche (`test_protocole`, `test_statut_trafic`) et les 3 du point 5. Banc complet non lancé (contre-ordre).
## Non vérifié
- Aucune cabine Phileas branchée sur le nouveau code ; `construire.ps1` non lancé en entier. Le pic du serveur avec radar vient surtout des fonds envoyés au processus radar (pickle).
- Une zone en mémoire n'est relue que si `monde.json` change ; un nouveau processus relit tout. Copies `manche_174`, `le_havre`, `port_2000` retirées du chantier ; rendus `carte\` écrits dans `chantiers\pyramide\monde\manche`.
- À la fusion : recopier `tests\noyau\test_bathymetrie_niveaux.py` et `test_monde_pyramide.py` (hors git).
## Références
**Documents utilisés** : `CLAUDE.md` ; tâche `pytheas_monde_tuiles.md` ; journaux `pytheas_monde_pyramide.md`, `pytheas_fonds_pyramide.md`, `monde_pyramide_lecture_moteur.md` ; `docs/00_cadre.md` § 4.8 ; `docs/30_monde.md` § 7.12 ; `zone.py`, `bathymetrie.py`, `rendu_s57.py`, `maree_monde.py`, `champs.py`, `radar/grille.py`, `radar/processus.py`, `reseau.py`, `publication_champs.py`, `construire.ps1`.
**Documents utiles** : `docs/50_postes.md` § 11.8 ; OHI S-57 éd. 3.1 (DSID, EDTN) ; documentation de robocopy (/MIR, /XD).

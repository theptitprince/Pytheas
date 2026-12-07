Rapport — fond au pied des quais et faces de quai sur une zone du monde (chantier `quai`, 15/11/2026). Tâche réduite en cours de route (consigne du coordinateur : quotas). Les deux étapes étaient déjà écrites et vérifiées, elles sont committées.

## Commits (`chantier/quai`, rien dans main, aucun push, identité theptitprince, arbre propre)
- `de569a6` Étape 1, fond : `pytheas/commun/bathymetrie.py` (`_bilineaire_eau`, champ `cote_terre` de `BathymetrieGrille`, appliqué à `cotes` seulement) ; `zone.py` (`_bathymetrie_monde` reçoit `pm95` et passe `cote_terre = zh − pm95`) ; CHANGELOG.
- `85c6436` Étape 2, faces : `zone.py` (`_quais_monde`, appelée dans `_charger_monde`, plus l'en-tête) ; `physique/contact.py` (repli du côté terre `_votes_polyligne`, profondeur de la face, faces écartées listées) ; `capteurs/radar/grille.py` (ouvrage sans hauteur ignoré) ; CHANGELOG.

## Choix
1. **Fond.** Fait comme l'étude le décrit : on garde le plus profond de la valeur brute et de l'interpolation sur les seules mailles en eau ; c'est vectorisé et accepte la diffusion. `cotes_carte`, le message et la carte ne changent pas, et `a_terre` reste identique par construction. La comparaison se fait en float64, comme dans `a_terre`.
2. **Faces.** Ce sont les SLCONS de type ligne avec CATSLC 6, 15 ou 16. On parcourt les cellules de la plus grande échelle à la plus petite et on écarte les doublons par l'identifiant LNAM. C'est exact, sans seuil de distance : les deux cellules portent les mêmes objets, avec les mêmes identifiants et la même géométrie. Chaque face est un `Ouvrage(nom = OBJNAM, sinon « quai <FIDN> », genre « quai », largeur 0, base 0, hauteur 0)`. Une face de quai surfacique n'est pas prise ; il n'y en a aucune dans les données.
3. **Côté terre** (écart à l'étude, à valider) :
   - le test à ±0,25 m d'abord, inchangé (la zone `essai` reste identique au bit près) ;
   - sinon, sur une zone du monde, le test du segment lui-même à ± le pas de la grille ;
   - s'il reste indécis, le vote de toute la polyligne ;
   - si le vote est nul, la face est écartée et listée (`journal`, par défaut `print`), jamais devinée.

   Le vote de la polyligne seul, comme dans l'étude, se trompait sur un segment de 4,3 m du « Quai de Marseille » qui revient en arrière (défaut de tracé) : sa normale pointait vers la terre.
4. **Profondeur de la face sur une zone du monde : le pas de la grille (5 m), au lieu des 50 m de terre-plein de la zone d'essai** (écart, à valider). Avec 50 m, on trouvait de l'eau navigable (6,4 m ou plus) derrière la bande de terre de 12 faces au Havre et de 33 à Port 2000 (quais étroits, angles aigus). Un navire de l'autre côté aurait reçu un effort énorme et pu être figé à tort. Avec 5 m, il n'en reste qu'à moins de 4,3 m des bouts de segment, dans les angles. À 0,05 m/s, l'écrasement est d'environ 3 cm.
5. **Valeurs de contact** : celles du quai nu (période 4 s, ζ 0,3, μ 0,3, `V_SEUIL_OUVRAGE` 0,05 m/s). Aucun coefficient nouveau.
6. **Radar** : un ouvrage dont le sommet n'est pas au-dessus du zéro n'est plus posé dans la grille. Sinon il devenait une case « bâti » de hauteur nulle, donc un faux écho possible. Le relief de la grille porte déjà le quai. Les ouvrages de la zone d'essai ont tous une hauteur : rien ne change pour elle.
7. **Message « zone » et carte des postes** : `Zone.ouvrages` n'entre pas dans le message, qui ne lit que `decor`. Le message est identique à l'octet près avant et après : `le_havre` 19 874 o, `port_2000` 17 657 o, `essai` 55 096 o, mêmes SHA-256. Rien n'est dessiné en double.

## SLCONS par CATSLC et par cellule (nombre, longueur)
| Cellule | 6 quai | 1 brise-lames | 4 appontement, jetée | 8 enrochement | 12 rampe | sans CATSLC |
|---|---|---|---|---|---|---|
| XX5LEHAV (1:12 000) | 6, 1 639 m | 6, 4 794 m | 7, 608 m | 3, 792 m | 5, 469 m | 18, 2 349 m |
| XX4LHAPP (1:45 000) | 6, 1 639 m (doublons) | 6, 4 794 m | 6, 560 m | 3, 792 m | — | 18, 2 349 m |
| XX5P2000 (1:12 000) | 26, 13 480 m | 4, 12 149 m | — | 29, 8 805 m | — | 42, 4 928 m |
| XX4P2APP (1:45 000) | 26, 13 480 m (doublons) | 3, 12 118 m | — | 29, 8 805 m | — | 42, 4 928 m |

- Aucun CATSLC 15 ni 16 dans les données.
- Faces retenues : Le Havre, 6 quais, 1 639 m, 111 segments ; Port 2000, 26 quais, 13 480 m, 138 segments ; aucune écartée.
- Comment le côté terre a été décidé :
  - Le Havre : 12 segments à ±0,25 m, 76 au pas, 23 par la polyligne ;
  - Port 2000 : 4 à ±0,25 m, 129 au pas, 5 par la polyligne.
- Restent à la décision d'ETDEL, non convertis en contacts : les catégories 1, 4, 8, 12 et les SLCONS sans CATSLC (longueurs ci-dessus).

## Vérifications (sortie réelle)
- **Essais écrits** (`tests/hydro/test_quai_monde.py`, hors git ; 26 essais) : `27 passed, 1 skipped`, avec `tests/noyau/test_monde_carte_radar.py` mis à jour (les ouvrages d'un monde sont maintenant ses faces de quai ; le saut concerne `essai_monde`, absente). Ce qui est vérifié :
  - quai vertical synthétique (+5,05 contre −19,89 m) : à 0,5, 1 et 2,1 m, 19,89 m d'eau sous le flanc, pas d'échouage ; à 0,2 m derrière l'isoligne, figé, « fond de 0.0 m » ;
  - plage à 1:50 et 1:5 : hauteurs identiques au bit près à mi-marée, lieu d'échouage identique à mi-marée et à la PM95 ;
  - transect au coin d'un quai : continu en eau (moins de 1 mm sur 1 cm), le saut est à la seule limite de la terre ;
  - sur 100 000 points (grille rugueuse et zones réelles) : fond jamais moins profond, `a_terre` identique ;
  - pas 76 933 d'ETDEL : hauteur sous quille de **13,49 m** (hauteurs 20,89 / 19,89 / 19,89 / 19,89 / 19,89 m, contre 6,40 au flanc avant la correction) ;
  - faces : côté terre trouvé par la polyligne, normale vers l'eau ; poussée à 0,02 m/s non figée, arrivée à 0,10 m/s figée pour « ouvrage » ; la face n'est pas traversée (écrasement de moins de 5 cm, navire repoussé) ;
  - `le_havre` et `port_2000` chargées avec leurs faces : nombre et longueur, aucune écartée, côté terre vérifié au pas de la grille.
- **Suite rapide** (code du chantier, `pytheas.__file__` vérifié) :
  - `2397 passed, 1 skipped, 215 deselected, 4 xfailed` ;
  - `tests/propulsion/test_machine.py` : `2 failed, 47 passed` (les deux échecs admis : `test_urgence_sur_levier_glisse_en_quelques_secondes`, `test_mode_manoeuvre_sans_programme_de_charge`).
- **`tests/banc/test_empreintes.py`**, essais lents compris : `20 passed`.
- **Banc KVLCC2** (`--navire kvlcc2 --rapport`), chantier contre `D:\CLAUDE_CODE\_SIMU\Pytheas` (e50c5fb) : code 0 des deux côtés, rapports identiques sauf la ligne du coût du pas (162,8 contre 191,8 µs).
- **Petits fonds KVLCC2** (`--essais petits_fonds`) : rapports identiques sauf les durées et le nom du dossier de sortie. **E5-4** : « écart à l'axe maximal 0,1 m … conforme ».
- **Rejeu au bit près** de sessions neuves de 30 s : « IDENTIQUE au bit près » sur `essai_eflexer_petits_fonds`, `le_havre_eflexer_maquette`, et un navire posé le long du quai 41 du Havre.
- **Faits avant la consigne de réduction, donnés pour information :**
  - **Accostage, état posé**, E-Flexer flanc tribord à 1 m du trait, mi-marée :

    | Cas | Avant | Après |
    |---|---|---|
    | Port 2000, Quai du Havre, 0,03 m/s | h/T 2,741, hsq 0,76 m, figé « échouage (fond de 6.4 m) » à 0,84 m du trait | h/T 3,139 (attendu de l'étude), hsq 13,49 m, contact à 0,029 m/s, écrasement de 1,2 cm, repoussé, non figé en 90 s |
    | Port 2000, Quai du Havre, 0,10 m/s | figé « échouage » | figé « ouvrage (Quai du Havre) », 0,098 m/s |
    | Le Havre, quai 41, 0,03 m/s | passe 1,32 m derrière le trait, puis figé « échouage » | h/T 2,202 (14,1 m d'eau), hsq 7,69 m, non figé |
    | Le Havre, quai 41, 0,10 m/s | figé « échouage » | figé « ouvrage », 0,093 m/s |

  - **Rejeu de la session d'ETDEL** : elle ne se rejoue au bit près ni avec l'ancien code ni avec le nouveau. Elle diverge dès le pas 0 (enregistrée en 0.24.0 ; régime 172.75000000000003, édition de la zone changée).
    - Ancien code : navire figé vers le pas 77 835, au même endroit.
    - Nouveau code : il quitte l'ancien au pas 6 625 (entrée de la darse : berge et petits fonds lisent le fond corrigé). La hauteur sous quille reste à 13,49 m le long du quai. Le navire touche la face du Quai du Havre et il est **figé « ouvrage » au pas 75 135**, vitesse normale de 0,075 m/s au point de contact, à l'arrière. La vitesse latérale était de 0,125 m/s.
  - **Lancement réel hors écran** (le_havre, navire le long du quai 41, ports 47960 et 47961, 60 s, APPDATA redirigé ; le serveur s'est arrêté seul par `--duree`) :
    - poste instructeur, conning, vue 3D et radar en émission : 0 SCRIPT ERROR, 0 ERROR, `connecte=true … erreurs=0`, poste instructeur `salle=true` ;
    - radar : 48 497 rayons, grille 600×1200 ;
    - captures : `D:\CLAUDE_CODE\_SIMU\captures\quai\instructeur_le_havre.png`, `radar_le_havre_0nm75.png`, `conning_le_havre.png`, `vue3d_le_havre.png`, regardées seulement de loin.

## Non fait ou non vérifié
- **Non fait :** banc complet (`--complet`, arrêté à 25/250 sur consigne).
- **Non vérifié :** Port 2000 édition 2 (vérifié sur l'édition 1 copiée dans le chantier) ; le radar près des quais n'a pas été jugé en détail.
- **Propriété de la méthode, mesurée :** près d'un nœud de terre, au coin d'une maille, la renormalisation donne une pente forte mais continue. Elle atteint 0,29 m par cm sur 0,3 m environ, et la valeur reste entre les profondeurs des mailles en eau voisines. Le critère « 1 mm sur 1 cm » est tenu sur le quai synthétique de l'étude, mais pas partout sur les données réelles. Il ne l'est pas non plus sur la grille brute (talus).
- **Fichier hors de mon chantier :** `Pytheas\enregistrements\cabines\etat.json` a été réécrit à 19:44, sans doute pendant ma suite ou un banc (`enregistrements` du chantier est une jonction vers le dépôt principal). Il est possible aussi qu'un autre agent l'ait réécrit.
- **Tests hors git** : à reporter dans `Pytheas\tests` à la fusion : `tests/hydro/test_quai_monde.py`, `tests/noyau/test_monde_carte_radar.py`, et les deux `conftest` repointés.

## Texte proposé pour le § 5.8 de docs/10_physique.md (puce « Fond »), à ajouter
  - **pied des ouvrages (zone du monde ; ETDEL, 15/11/2026)** :
    - dans un carré de la grille qui mêle des mailles au-dessus de la PM95 (la terre, critère de « à terre ») et des mailles en eau, un point du côté de l'eau est interpolé sur les seules mailles en eau (poids bilinéaires renormalisés), et l'on garde le plus profond de cette valeur et de la valeur brute ;
    - un quai, une digue ou un enrochement est donc un mur vertical à l'isoligne PM95, sans talus ;
    - le fond n'est jamais rendu moins profond ; « à terre », la carte et la zone d'essai ne changent pas.
  - **faces de quai (zone du monde)** :
    - les traits SLCONS de quai des cellules S-57 de la zone (CATSLC 6, 15, 16 ; un objet porté par plusieurs cellules est pris dans la plus grande échelle) sont des ouvrages de contact nus (§ 5.10) ;
    - côté terre décidé sur la grille : ±0,25 m, puis ± le pas de la grille, puis vote de la polyligne ; une face indécise est écartée et signalée ;
    - la terre est prise sur le pas de la grille derrière la face ;
    - môles, appontements, brise-lames, enrochements et rampes ne sont pas des ouvrages de contact.

  Au § 5.10, « Géométrie », la mention « faces et défenses : à définir avec le premier monde » devient « faces : traits de quai des cellules (§ 5.8) ; défenses : à définir avec le premier monde ».

## Références
- **Documents utilisés :**
  - `.claude/taches/quai_fond_et_faces.md` et `.claude/taches/echouage_quai.md` ;
  - `CLAUDE.md` ; `docs/00_cadre.md` § 4.5, § 4.8 ; `docs/10_physique.md` § 5.8 à 5.10 ; `docs/30_monde.md` § 7.12, § 7.16 ;
  - OHI S-57 éd. 3.1, catalogue des objets (SLCONS, CATSLC) ;
  - code : `pytheas/commun/bathymetrie.py`, `zone.py`, `serveur/physique/contact.py`, `serveur/contacts.py`, `serveur/capteurs/radar/grille.py` ;
  - session `Pytheas\enregistrements\sessions\2026-11-15_180755_port_2000_eflexer_maquette`.
- **Documents utiles :** `docs/recherches/j6a_contacts_accostage.md` ; `.claude/taches/journal/monde_carte_radar.md`.

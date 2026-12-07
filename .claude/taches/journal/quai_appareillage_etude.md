# Navire de trafic à quai échoué à l'appareillage : étude (27/11/2026)

**Réponse** : la sonde du flanc côté quai (point `tribord`/`babord` de `points_carene`, à B/2) est posée **exactement sur la face du quai** (écart 0,000 m). Or le mur que lit le fond n'est pas la face : c'est l'isoligne PM95 de la grille de 5 m. Le long d'une face oblique à la grille, cette isoligne fait des dents qui passent jusqu'à 0,3 m (Port 2000) et 0,4 m (Le Havre) devant la face, avec une période pas/tan(angle). Le point de pose est validé seul. En glissant le long du quai, la sonde du flanc entre dans la première dent : « à terre », 0,0 m, `_echouage`, figé. La vitesse n'y est pour rien : au repos, au même endroit, le navire est figé aussi. Un navire joué au même endroit a le même défaut.

## 1. Reproduction (serveur seul, sans Godot)
Commande, depuis la copie `D:\CLAUDE_CODE\_SIMU\chantiers\defauts_instructeur` :
`.venv\Scripts\python.exe -m pytest -s -q C:\Users\Etienne\AppData\Local\Temp\claude\f518d944071b6866\0fb77df3-e693-4f60-8259-b8b54d5d0754\scratchpad\test_quai_appareillage.py -p no:cacheprovider`
Résultat : **7 passed**, avec `SEULEMENT_TERRE=0` comme avec `SEULEMENT_TERRE=1`. Le premier test vérifie que `pytheas.__file__` est dans la copie.

Conditions :
- mêmes poses que le relevé `trafic_controle.md` § D ; marée de la zone : 0 ;
- route : deux points à 400 et 1 000 m droit devant, parallèles à la face, depuis la pose collée ;
- script de balayage, pour la trace seulement : `C:\Users\Etienne\AppData\Local\Temp\claude\f518d944071b6866\0fb77df3-e693-4f60-8259-b8b54d5d0754\scratchpad\repro_quai.py`, lancé avec `PYTHONPATH=.`.

**Points de sonde** (`POINTS_CARENE`, `environnement/uniforme.py` l. 54-66) :
- avant et arrière à ±Lpp/2 sur l'axe, plus le milieu ;
- bâbord et tribord à ±B/2 au milieu : à écart 0, le flanc côté quai tombe donc sur la face ;
- sonde fautive : port_2000 en (n 470717,18, e 606022,84) ; le_havre en (n 471232,57, e 604557,17).

| | port_2000, Blandine Delmas (d 9,9 m) | le_havre, E-Flexer (d 6,4 m) |
|---|---|---|
| Pose obtenue | Quai Joannes Couvert, écart −0,000 m, flanc tribord | quai 41, écart +0,000 m, flanc tribord |
| Hauteurs au repos (avant, milieu, arrière, bd, td) | 10,1 ×5 | 9,3 ×5 |
| Angle face/grille ; période des dents (5 m / tan) | 9,64° ; 29,4 m | 6,81° ; 41,9 m |
| Dents relevées au repos, écart 0 (début, m d'avance) | 27,5 ; 57,0 ; 87,0 (jusqu'à 0,30 m devant la face) | 6,5 ; 92,5 (jusqu'à 0,40 m) |
| Appareillage simulé, 4 nd, route parallèle | figé au pas 2557 après 27,1 m, u = 1,06 m/s | figé au pas 1130 après 6,4 m, u = 0,56 m/s |
| Hauteurs au figeage | 10,1 / 10,1 / 10,1 / 10,1 / **0,0** | 9,3 / 9,3 / 9,3 / 9,3 / **0,0** |

On retrouve les « 6 à 27 m » du relevé.

**Pourquoi 0,0 m** (port_2000, s = 27,5 m) :
- la sonde du flanc est à −0,000 m de la face ;
- les coins de la maille valent 10,1 / 10,1 / −9,44 / −9,44 m ;
- la bilinéaire brute donne −8,20, sous `cote_terre` −7,94 : le point est « à terre », et `_interpoler` (`commun/bathymetrie.py` l. 126-147) rend la valeur brute, donc une hauteur `max(cote, 0)` = 0.

Au Havre (s = 6,5 m) : coins 9,3 / −9,84 / 9,3 / 9,3, brute −8,33.

La règle du « pied des ouvrages » (fond vertical, § 5.8) ne joue que du côté eau de l'isoligne. Elle ne déplace pas le mur sur la face.

**Pourquoi « seulement en mouvement »** : c'est une question de position, pas de vitesse.
- `ControleurContacts.releves` sur un état glissé le long du quai, à u = v = 0, relève `echouage` (« fond de 0.0 m », vitesse 0, énergie 0). Vu dans les deux zones.
- À la pose, `accoster` (`serveur/scenario/exercice.py` l. 1189-1206) n'a contrôlé que ce point-là, par `controler_position`.
- Le squat ne décide pas : à 4 nd, la hauteur sous quille vaut encore 0,06 m pour le porte-conteneurs (10,1 m d'eau) et 1,9 m pour l'E-Flexer (9,3 m d'eau).

**Navire joué** :
- le même état sans `discrets["quai"]` est figé « echouage » par `examiner` ;
- `_echouage` vaut pour tout navire, et les hauteurs viennent des mêmes `points_carene` (`environnement/champs.py` l. 346) ;
- un navire joué flanc contre ce quai (contact lent admis, sous 0,4 m/s) serait donc figé « échouage » en glissant le long du quai ;
- montré d'abord par l'examen d'un état, puis confirmé en RK4 (§ 4).

**À part, indépendant du défaut** : le Blandine Delmas a 10,1 m d'eau sous lui à la marée de la zone (0 = ZH). À 6 nd, sa hauteur sous quille vaut −0,12 m (squat de Barrass). Même corrigé, il se figera donc « fond de 10.1 m » au-delà d'environ 5 nd. Ce seuil est interpolé entre 4 et 6 nd, non simulé. C'est conforme à la règle.

## 2. Cause racine
- **Ce n'est pas la règle d'échouage** : `contacts.py` l. 252-274 fait ce qu'on lui demande.
- **Ce n'est pas l'exemption des l. 195-196** : elle ne concerne que la cause « ouvrage ».
- **C'est la lecture du fond près d'un ouvrage** : deux représentations du même mur, qui ne coïncident pas.
  - La face de contact : trait S-57, `commun/zone.py` l. 870-890 (`_quais_monde`), puis `obstacles_zone`.
  - Le mur du fond : isoligne PM95 bilinéaire de la grille de 5 m, `bathymetrie.py` l. 126-147.
- **Le placement révèle le défaut** : `accoster` colle le flanc sur la face (écart 0) et ne valide que le point de pose, comme le prévoit le § 9.3 (« écarté de 5 m au plus » là où la grille déborde). Le journal `trafic_a_quai_2.md` (l. 7 et 115) avait déjà noté deux choses : la grille déborde du trait (jusqu'à 1,45 m au quai 164), et la recherche ne contrôle que la pose.
- Le refus au départ « flanc à terre » de `controler_position` est le même phénomène, vu à l'arrêt.
- Le départ oblique du test `test_a_quai_appareillage_a_60_s` (monde `manche`) passe probablement pour une raison de géométrie : 20 m vers le large pour 150 m d'avance, soit 0,87 m de la face à 6,5 m d'avance, donc hors des dents (0,4 m au plus). Calcul, non simulé.

## 3. Correctifs, à choisir par ETDEL
Critères :
- couvrir tout débord : 0,3, 0,4 et 1,45 m ;
- couvrir aussi le navire joué ;
- ne jamais rendre le fond moins profond, et ne pas changer « à terre » (§ 5.8) ;
- aucune branche sur `quai`.

### B. Lecture au pied de la face (recommandé ; plus petit correctif complet)
- **Où** : `EnvironnementZone._calculer` (`pytheas/serveur/environnement/champs.py`, agent **environnement**).
- **Règle** : un point de carène **lu à terre (0 m)**, à moins d'une distance D d'une face `OUVRAGE` proche, d'un côté ou de l'autre, prend la hauteur lue au pied de la face, à D devant elle côté eau. Seuls les points lus à terre sont corrigés : une eau réellement moins profonde près d'un quai n'est jamais remplacée.
- **D** = pas de la grille du monde (5 m), déjà retenu comme profondeur de face (`quai_fond_et_faces.md`, point 4).
  - Tous les débords mesurés tiennent dans 5 m : 0,3 et 0,4 m ici, 1,45 m au quai 164, et à Antifer un mur jusqu'à 1,1 m devant la face (1,9 m à la jetée Sud ; `monde_antifer_echouage_quai.md`, l. 16).
  - Ne pas prendre `o.profondeur`, qui vaut 50 m en zone d'essai (zone non vérifiée).
- **Décision amendée** : B modifie la décision d'ETDEL du 15/11/2026 (§ 5.8 : « mur vertical à l'isoligne PM95 ») ; près d'une face de contact, le mur devient la face. Le document 10 est à mettre à jour (principal).
- **Effet** : toucher un quai relève du contact « ouvrage » (0,4 m/s), plus de l'échouage, pour le trafic comme pour le navire joué.
- **Prototype monkeypatché** (`test_prototype_lecture_au_pied_de_la_face`), avec et sans la restriction aux points lus à terre :
  - dans les deux zones, appareillage parallèle à 3 nd, **aucun figeage sur 115 m**, toutes les dents franchies ;
  - témoin : flanc 6 m derrière la face (au-delà de D), au repos, toujours « echouage ».
- **Rejeu** : une hauteur de 0 m donne toujours une hauteur sous quille négative, donc un figeage. Restreinte aux points lus à terre, la correction ne change que des états qui auraient été figés « échouage ».
  - Toute trajectoire non figée reste identique au bit près, `EMPREINTE_TRANSIT` comprise. C'est un raisonnement : le test est à repasser.
  - Seuls les journaux qui contiennent un tel figeage ne se rejouent plus à l'identique.
- **Limites** :
  - le prototype ne corrige qu'au droit d'un segment (`0 ≤ f ≤ 1`) : bouts de face et jonctions (Quai des Amériques, ligne brisée) non éprouvés ;
  - un navire de trafic qui porte `quai` n'a plus aucune règle dans la bande D avant son premier point : l'ouvrage est déjà exempté, et la lecture efface l'échouage ;
  - un navire joué y reste soumis à la règle « ouvrage ».
- **Reste à décider** : `controler_position` (flanc à terre) et `accoster` gardent leur écart actuel (au plus 1,45 m) tant qu'on ne leur applique pas la même lecture.

### A. Écart minimal au placement (`exercice.accoster`, agent scenarios)
- Écarter le navire jusqu'à ce que `controler_position` passe sur toute la longueur de face qu'il longera.
- Partiel :
  - le navire joué n'est pas couvert ;
  - une route qui serre le quai échoue encore ;
  - le navire reste visiblement décollé, jusqu'à 1,5 m (dans la limite de 5 m).

### C. Dans les données (Monde, agent monde_3d, `bathy/`)
- Une grille qui n'est jamais « terre » devant une face de contact.
- Lourd : il faut régénérer les zones.
- Impossible exactement avec une bilinéaire de 5 m sans reculer la terre d'une maille, ce qui change « à terre », la carte et la 3D.

### D. Étendre l'exemption de la l. 195 à l'échouage : rejeté
- Il y faut une branche sur `quai`.
- Le navire joué n'est pas couvert.
- Un navire de trafic traverserait de vrais hauts-fonds jusqu'à son premier point.

### Essai qui prouvera B
Dans `tests/scenarios/test_trafic_a_quai.py`, sur les poses Joannes Couvert (port_2000) et quai 41 (le_havre) :
- appareillage parallèle à 3 nd : non figé sur 115 m ;
- au repos, navire glissé de 27,5 m (resp. 6,5 m), flanc à 0 m : aucune cause `echouage` dans `releves` ;
- même état sans `quai` (navire joué) : non figé ;
- témoin : flanc 6 m derrière la face, au-delà de D : toujours « echouage » ;
- non-régression : `EMPREINTE_TRANSIT` et le reste de `test_trafic_a_quai.py`.

Puis l'essai réel d'ETDEL au Havre et à Port 2000.

## 4. Compléments (contrôles demandés ensuite)
Test : `C:\Users\Etienne\AppData\Local\Temp\claude\f518d944071b6866\0fb77df3-e693-4f60-8259-b8b54d5d0754\scratchpad\test_quai_complements.py`, lancé par la même commande pytest depuis la copie. Résultat : 5 passed.

**Monde `manche`**
- Grille `BathymetrieNiveaux`, pas des niveaux 5, 10, 25, 50 et 200 m ; au flanc des trois quais essayés, c'est le niveau de 5 m qui répond.
- Les dents existent aussi sur ce monde (sonde du flanc à écart 0, sous le tirant d'eau) :

| Quai | Dents (m d'avance depuis la pose) | Débord max devant la face |
|---|---|---|
| Joannes Couvert | 27,2 ; 57,2 ; 87,2 | 0,30 m |
| quai 20000041 (quai 41) | −33,2 ; 6,8 | 0,35 m |
| Quai de l'Atlantique, la face « sûre » des tests | 35,3 ; 60,3 ; 85,3 | 0,25 m |

- Le test existant `test_a_quai_appareillage_a_60_s` passe donc par sa route oblique, pas parce que la face serait sans défaut.
- Pour B, D se prend dans la grille, jamais en littéral : c'est le pas du niveau le plus fin présent au point, `m.pas` du premier niveau de `BathymetrieNiveaux.niveaux` qui répond (c'est le niveau que `cotes` interpole) ; pour une `BathymetrieGrille`, c'est `pas`.

**Navire joué, simulation RK4 réelle** : E-Flexer, Le Havre, quai 41.
- Posé 0,01 m au large de la pose du trafic : à 0,00 m, il est refusé (« contact au départ (ouvrage : quai 41) »).
- Lancé le long du quai en autopropulsion, sans barre :
  - à 2 nd, figé au pas 311 après 6,4 m, « fond de 0.0 m », écart mini −0,001 m ;
  - à 4 nd, figé au pas 156 après 6,4 m, même cause, écart mini −0,004 m.
- Il se fige sur la même dent que le trafic. Aucune correction plus petite n'existe déjà dans le code.
- Branches :
  - `chantier/quai_manche` = 3b6f943, une fusion de documentation, dans `main` (`merge-base --is-ancestor` vrai). Elle n'a aucun commit propre : son travail était un fichier de test hors git (`quai_manche.md`). Rien n'a changé au pied des quais ;
  - le fond vertical et les faces (`chantier/quai`, 85c6436, `quai_fond_et_faces.md`) sont dans `main`, donc actifs dans toutes ces reproductions. Ils ne règlent que le côté eau de l'isoligne.

**Marée du relevé, Port 2000**
- Les scénarios du relevé (`<tmp>\enreg\sessions\2026-11-27_094719_preparation\preparation.toml` et `…_095203_ctrl_quai\ctrl_quai.toml`) n'ont pas de `maree_m`.
- `monde\port_2000\monde.json` (format 1) n'a pas de section `maree`. Le serveur prend donc `Zone.maree` = 0,0 : niveau figé, sans modèle, sans coefficient ni heure (`zone.py` l. 260 et 282, `maree_variable` faux ; `exercice.py` l. 434 n'applique que `maree_m`).
- L'eau est donc au ZH : hauteur de marée 0 m.
- Niveaux du monde (`niveaux`) : ZH −4,79 m du NM, PBMA −4,66 m, PM95 +3,15 m. Le ZH est 0,13 m sous la PBMA, soit la BM du coefficient 120.
- Les 10,1 m lus sont donc la sonde au ZH, plus une marée nulle. Ils vaudraient 14,89 m au niveau moyen et 17,94 m à la PM95.
- Dans le relevé, le porte-conteneurs s'est figé au pas 78448 en (n 470702,33, e 606020,72), « fond de 0.0 m » (`anomalies.jsonl` de la séance `…_094719_preparation`), à la même dent qu'ici (27 m).
- La même séance à mi-marée ne changerait rien à la dent : le point est à terre, donc à 0 m. Le squat, lui, ne ferait plus échouer à 6 nd.

## Non vérifié, incidents
- **Non vérifié** :
  - départ oblique simulé ;
  - zone d'essai ;
  - `EMPREINTE_TRANSIT` sous B ;
  - bouts et jonctions de faces sous B.
- Aucun fichier suivi modifié (`git status` propre).
- **Incidents** :
  - une première exécution du script a importé `_SIMU\Pytheas` (le paquet installé). Je l'ai corrigé avec `PYTHONPATH`, puis en lançant pytest depuis la copie ; ses chiffres ne sont pas cités ;
  - un `python3` nu lancé par mégarde, sur un heredoc vide, sans effet.

## Références
**Documents utilisés** : `CLAUDE.md` ; `docs/50_postes.md` § 9.3 ; `docs/10_physique.md` § 5.8 (pied des ouvrages, faces de quai) et § 5.10 (contacts) ; `docs/90_organisation.md` § 14.1 ; `.claude/taches/journal/trafic_controle.md` (défaut 1, § D) ; `trafic_a_quai_etude.md`, `trafic_a_quai_1.md` à `_4.md`, `quai_fond_et_faces.md`, `monde_antifer_echouage_quai.md` ; `pytheas/serveur/contacts.py`, `serveur/scenario/exercice.py` (`accoster`, `controler_position`), `serveur/environnement/champs.py`, `serveur/environnement/uniforme.py`, `commun/bathymetrie.py`, `commun/zone.py`, `serveur/physique/petits_fonds.py`, `serveur/physique/contact.py` ; `tests/scenarios/test_trafic_a_quai.py`.

**Documents utiles** : `docs/00_cadre.md` (non relu ici) ; `docs/30_monde.md` § 7.10.1 (quais de contact) ; `.claude/taches/journal/defenses_quais_etude.md` (jalon Amarrage).

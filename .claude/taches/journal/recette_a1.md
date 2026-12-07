<!-- ETDEL © 2026 — journal de la recette A1 de main : quais, quatre-temps, rejeu (agent validation, 28/11/2026) -->
# Recette A1 : quais, quatre-temps, rejeu (copie `chantiers\recette`, 87cb12a)

`pytheas.__file__` = `D:\CLAUDE_CODE\_SIMU\chantiers\recette\pytheas\__init__.py` (0.27.0). Serveur réel `python -m pytheas.serveur --scenario … --port-tcp 47950 --port-udp 47951 --enregistrements <scratchpad>\enreg --pause`, piloté par le protocole : client Python à moi (instructeur pour l'état vérité et les routes, cabine `tout_en_un` pour les ordres). Rien de corrigé, rien de commité. Scripts, scénarios, sorties et sessions : `scratchpad\a1\` (`gen.py`, `client.py`, `lancer.ps1`, `analyse_p5.py`, `trace_quai.py`, `scen\`, `sorties\`, `enreg\sessions\`).

## Points
| Point | Verdict | Constat |
|---|---|---|
| 1. Appareillage du quai, plus de figeage « echouage » le long de la face | **passé** (aucun échouage le long d'une face ; témoin figé « echouage ») | voir ci-dessous |
| 5. Quatre-temps, montée en allure et palier (E-Flexer, mode combiné) | **passé** sur la loi ; **défaut** : pas effectif rabattu par le limiteur après une baisse | voir ci-dessous |
| 6. Rejeu au bit près | **passé** (deux séances) ; « derniere » ne désigne pas ma session | voir ci-dessous |

### 1. Quais (poses de `test_trafic_a_quai.py`, chantier `quai_fond` : Joannes Couvert, Blandine Delmas, 470695,8 / 606047,1 / 280° ; quai 41, E-Flexer, 471248,7 / 604548,7 / 84°)
Joué posé 1 cm au large de la pose accostée par le serveur, lancé à 3 nd sans barre ; à 30 m, appareillage à la machine (E-Flexer : pas 0,381, mode manœuvre par défaut ; Blandine : 83,83 tr/min) et 5° de barre côté eau ; accélération ×2, 200 s. Trafic « à quai » appareillé par un message `route` de l'instructeur à 3 nd.

| Séance | Joué | Trafic |
|---|---|---|
| r1b `manche` | E-Flexer, quai 41 : 118,8 m le long de la face, **aucun échouage** ; figé « ouvrage » à 2,89 m/s contre le retour du quai 41 à e ≈ 604 772 (le trait tourne de 26 m vers le large au fond de la darse) | Blandine, Joannes Couvert, route alignée (400 m, 1000 m) : 248 m, jamais figé |
| r2t `manche` | Blandine, Joannes Couvert : 205 m sans échouage ; figé « ouvrage » à 2,02 m/s sur le redan de 6,4 m vers le large en bout de face (470 755,7 / 605 757,9, jonction avec `quai 30000150`) | **témoin** : E-Flexer du quai 41, route d'un point 30 m derrière la face : **figé « echouage », fond de 0,0 m**, à 63 s, 46 m parcourus |
| r3 `port_2000` | Blandine, Joannes Couvert : même résultat que r2t (redan, « ouvrage » à 1,89 m/s), aucun échouage | Blandine 200 m derrière, route (100 m le long, puis 300 m / 80 m au large) : 246 m, jamais figé |
| r4 `le_havre` | E-Flexer, quai 41 : 117,2 m, aucun échouage, même retour de darse (« ouvrage » à 2,79 m/s) | E-Flexer posé 250 m derrière (pose inventée, la coque déborde le coin sud-ouest du quai 41) : figé « ouvrage » à 0,400 m/s au bout de 4,8 m, sur ce coin, cap 83,02 → 82,49° : artefact de ma pose, pas retenu |
| r5 `manche` et `le_havre`, trafic seul à la pose de référence du quai 41 | — | route alignée (400 m, 1000 m) : dent franchie (alerte `a_terre` de 24,8 à 30,4 s, sans figeage), puis la face suivie ; figé « echouage » à 116 s, 127 m, l'avant (Lpp 202,5 m) 5 m au-delà du retour de darse : entrée de face dans le mur du fond, comme le témoin. Route tournante (100 m le long, puis 300 m / 80 m au large) : `quai` retiré dès 2,1 s (début du virage du point 0), **aucun figeage « ouvrage »** sur 130 m (`manche`) ; `le_havre` figé « echouage » à 127 s, l'avant dans le même fond de darse (route mal tracée, la mienne) |

- Alertes `a_terre` brèves (0,2 à 1,4 s) sur le joué et le trafic qui longent la face : B ne touche pas « à terre » (§ 5.8), c'est conforme ; pas de figeage.
- Les figeages « ouvrage » du joué sont des chocs de face contre un ouvrage réel du tracé (retour de darse, redan), à vitesse de route : pas un défaut. Ils viennent de ma manœuvre (5° de barre ne décolle pas le navire du quai : cap resté à 279,641°, celui de la face, pendant 100 s à Joannes Couvert ; contact en un point par face, écart connu jusqu'à J15).

- Témoin r2t : milieu du trafic figé à 10,4 m de la face côté eau, soit le flanc 3,5 m derrière la face au milieu, l'avant plus loin (il entrait en biais).
- Aucun joué n'a quitté le quai dans ces essais (5° de barre, sans propulseur) : l'appareillage proprement dit n'est pas éprouvé, seulement la course le long de la face.

**Remarque (pas un défaut établi)** : `discrets["quai"]` tombe au premier événement « point », qui part dès le début du virage du point (`cinematique.py:528-529`, puis `775-776`). Une route dont le premier point est proche et tourne retire donc la protection de `contacts.py:195` au premier pas (journal : `"point": 0` à 2,1 s). Depuis la pose de référence, ce retrait n'a figé aucun trafic (r5 tournante, `manche`). Je n'ai pas vu de cas où il fige à tort.

### 5. Quatre-temps, E-Flexer (zone `essai`, 45,95 N / 6,10 W, fond 100 m ; scénario `p5_essai.toml`, vitesse 0, ×4)
Ordres : mode combiné et levier 0 à 1 s ; En avant toute (levier 0,942, cran du transmetteur) à 40,28 s ; baisse à Demi (0,381) à 400,3 s ; Stop à 520,3 s. Puissance = somme des deux lignes / (2 × 12 600 kW).

| Grandeur | Mesuré | Loi consignée (§ 5.4) | Écart |
|---|---|---|---|
| charge au Stop | 0,0854 | 0,06 à 0,085 | +0,0004 |
| ordre → 50 % de puissance | 51,6 s (états à 0,4 s d'intervalle) | 52 à 55 s | −0,4 s, un intervalle d'échantillonnage |
| pente du premier palier (15 → 45 %) | 0,00807 /s | 0,008 /s | +0,9 % |
| pente du second (55 → 85 %) | 0,002777 /s | 0,50 en 180 s = 0,00278 /s | −0,1 % |
| 50 → 95 % | 162,0 s | 0,45 / 0,00278 = 162 s | 0 |
| régime 99 % | 217,6 s | — | relevé |
| puissance maximale, navire libre | 0,979 à 298 s, 0,933 à 22,40 nd | enveloppe 1,0 | le pas atteint 0,958 et l'hélice se décharge avec la vitesse ; normal |
| pas, montée | sans recul (max = final 0,958) | — | Q10 (recul navire tenu) non concernée, navire libre |
| baisse 0,958 → 0,715 (cible du combinateur à 0,381 : pas 0,710, régime 74 %) | 0,0325 /s, 7,2 s | décharge 30 s pour la course entière : 0,0333 /s | −2 % |
| Stop, pas 0,698 → 0 (actionneur, trace fine du rejeu) | 20,9 s | 0,698 × 30 = 20,9 s | 0 |

**Défaut 5-a, pas effectif rabattu à 0 par le limiteur de charge à grande vitesse et faible charge** :
- après la baisse (17 à 18 nd, régime 128 tr/min, pas visé par le combinateur 0,7104) : le pas publié tombe à **0,0** sur 4 états de 280 (454,7 ; 459,5 ; 463,5 ; 463,9 s), avec une puissance de **1 267 kW** contre 930 à 1 060 kW juste avant et après ; au Stop, le pas publié passe de 0,17 à 0 d'un coup vers 537 s, 4,4 s avant l'actionneur (courbe `a1_05`) ;
- dans l'état rejoué (trace fine pas à pas, `--chaque-pas`) : de 409 à 520 s, l'actionneur de pas redescend à la vitesse de décharge (0,000667 par pas) sur **1 040 pas sur 5 549 (19 %)**, jusqu'à 0,6935, alors que la cible du combinateur reste 0,7104 : il est tiré vers une limite plus basse que la cible ;
- cause probable (lecture du code, mécanisme non isolé) : `machine.py:174-175`, `pas_limite_charge` rend 0 quand K_Q(pas 0) > K_Q,max, en supposant {pas : K_Q ≤ K_Q,max} issu de 0 ; à grand J, K_Q au pas nul (hélice qui freine) peut dépasser K_Q au pas 0,7. `helices.py:879-880` prend alors `pas = min(pas_reel, 0)`. Ce qui fixe K_Q,max (la `puissance_max` du ctx) n'est pas établi : `charge_admise_0` de la trace (0,055) ne colle pas simplement aux à-coups ;
- le rejeu identique prouve le déterminisme, pas que le pas publié est celui de la physique ; la preuve physique est la descente de l'actionneur ci-dessus.

### 6. Rejeu
- `python -m pytheas.outils.rejouer derniere` (lancé depuis la copie) a pris `D:\CLAUDE_CODE\_SIMU\Pytheas\enregistrements\sessions\2026-11-26_072753_essai_eflexer_petits_fonds` (config locale de `Pytheas`, pas mon dossier `--enregistrements`) ; « derniere » ne désigne donc pas ma session. Ce rejeu a écrit `trace_fine.csv` dans ce dossier de session (créé à 12 h 46 min 52 s) ; je l'ai supprimé aussitôt, le dossier est revenu à son état d'avant.
- Rejeu par chemin :
  - r1b (`2026-11-28_122836_r1_manche`, point 1, `manche`, trafic, route, figeage) : **IDENTIQUE au bit près**, 410 lignes, pas 0 à 10 200, 17,6 s ;
  - p5 (`2026-11-28_124228_p5_essai`, point 5, `--chaque-pas`) : **IDENTIQUE au bit près**, 611 lignes, pas 0 à 30 500.
- Les deux signalent « session sans fin » : serveur arrêté par `taskkill /F`, comme le veut la règle commune.
- Mondes chargés (session.json) : `chantiers\recette\monde\manche\monde.json` (manifeste du paquet 4bf48600e5cc), `port_2000`, `le_havre`, `essai` de la copie. `git status --porcelain` de la copie : vide. Plus rien n'écoute sur 47950/47951.

## Non vérifié
- Aucune cabine Godot (aucune vue de conning) : tout est passé par le protocole.
- Joué : appareillage à la machine et 5° de barre seulement (ni propulseurs, ni marche arrière) ; une seule marée par zone (manche : VE, PM du Havre au début ; port_2000 et le_havre : marée fixe de la zone).
- Le témoin « 6 m derrière la face » des tests n'est pas reproductible par le protocole (`deplacer` refuse une position à terre) : remplacé par un trafic dont la route rentre dans le quai.
- Défaut 5-a : mécanisme lu dans le code ; non éprouvé en isolant `pas_limite_charge`. Effet sur la trajectoire non chiffré. Navire tenu (Q10) non essayé. Mode manœuvre non essayé.
- Séance perdue : la première r2t (client lancé sur le serveur r4 resté ouvert, parce que l'arrêt de `lancer.ps1` avait été coupé par `Select-Object -First`) a envoyé une route et un ordre à la séance r4 après 365 s ; les mesures r4 ne portent que sur 0 à 200 s.
- Les poses et les zones `port_2000` et `le_havre` ont réécrit leur cache `carte\rendu_s57\*.json` dans `chantiers\recette\monde\` au chargement (données hors git).

## PID
Serveurs lancés et arrêtés (`taskkill /PID … /T /F`) : 24360 (r1), 7456 (r1b), 24124 (r2), 26516 (r3), 26436 (r4, arrêté en retard, voir plus haut), 9864 (r2t, port pris, sorti seul), 22448 (r2t), 2556 (p5), 6208, 22096, 10044, 11632 (r5). Aucun Godot.

## Captures
`D:\CLAUDE_CODE\_SIMU\captures\recette_main\a1_01_quais.png` (routes, faces, points de figeage) ; `a1_05_quatre_temps.png` (puissance, régime, pas, vitesse, loi du § 5.4).

## Références
**Documents utilisés** : `CLAUDE.md` ; `.claude\taches\recette_a1.md`, `recette_commun.md` ; `docs\10_physique.md` § 5.4, § 5.8, questions 9 et 10 ; journaux `quai_fond_face.md`, `quai_maree_vent.md`, `quatre_temps_releve.md`, `quatre_temps_palier_d.md`, `quatre_temps_validation.md`, `mak_courbe_charge.md` ; `pytheas\commun\PROTOCOLE_RESEAU.md` ; `chantiers\quai_fond\tests\scenarios\test_trafic_a_quai.py` (poses) ; code lu : `serveur\contacts.py`, `trafic\cinematique.py`, `monde.py`, `physique\machine.py`, `physique\helices.py`, `outils\rejouer.py`, `navires\ferry_eflexer\navire.toml`, `navires\conteneurs_blandine_delmas\navire.toml`.

**Documents utiles** : `docs\00_cadre.md` § 4.5, § 4.8 ; `docs\50_postes.md` § 9.3 ; Caterpillar/MaK, *VM 43 C Project Guide – Propulsion*, 08.2012, § 2.4.

## Note de l'orchestrateur recette (28/11/2026)
Remarque sur la protection `quai` qui tombe au début du virage vers le premier point (`cinematique.py:528`, `775`) : notée, rien à faire (orchestrateur général, 28/11/2026).

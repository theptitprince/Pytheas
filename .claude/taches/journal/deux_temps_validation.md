<!-- ETDEL © 2026 — compte rendu : deux-temps en manœuvre, étape 3 (validation indépendante et banc d'essais) -->
# Deux-temps en manœuvre : validation indépendante (agent `validation`, 17/11/2026)

Copie de travail `chantiers\deux_temps` (branche `chantier/deux_temps`, commit a6f9acf de l'agent `propulsion`), rien de committé. Essais écrits d'après la note `docs/recherches/rtflex_manoeuvre.md` (tableau 5-2 de WinGD) et la question ouverte 8 de `docs/10_physique.md`, avant toute lecture de `machine.py` et du compte rendu de `propulsion` ; ni l'un ni l'autre n'a été lu ensuite (aucun écart à comprendre). Contrôle de résolution : `pytheas.__file__` relevé dans chaque campagne (chantier → `chantiers\deux_temps\pytheas`, avant → `Pytheas\pytheas`).

## 1. Essai écrit : E4-17 (sept deux-temps)
- Fichiers : `pytheas/banc_essais/deux_temps.py` (nouveau), bloc E4-17 de `references.py`, et `essais_j4.definitions` (3 lignes) qui l'ajoute au groupe `machine` de tout navire dont `[machine.dynamique] type = "deux_temps_reversible"`. Rangé là où le banc range ses essais de machine (E4-8 est dans `essais_j4`, groupe `machine`) ; `tests\` du chantier est ignoré par git et ne contient que les tests de `propulsion` : rien n'y est écrit.
- Navire du jeu (`essais_j4.modele` : `[machine.dynamique]`, tous modules, comme l'exercice), libre. Consigne lue par l'actionneur `consigne_0` (identique à `ctx["machine"]["lignes"][0]["regime_consigne"]` lu par les postes, vérifié), régime réel `n_P`. Pourcentages du régime MCR spécifié (défaut de la question 8).
- Trois manœuvres : Stop → 100 % MCR, navire stoppé (34 min) ; route établie à la vitesse d'essai → cran le plus lent (3 min) ; Stop → En arrière toute tenu 5 min → cran arrière le plus lent (3 min).
- Temps d'une plage : du dernier instant sous le bas de la plage au premier instant au-dessus du haut (montée), l'inverse en descente ; lancement, stabilisation de 7 s et maintien au régime minimal sont hors plage et relevés à part.

| Critère | Valeur attendue | Tolérance | Source |
|---|---|---|---|
| 25 → 45 % (Dead slow, Slow), montée ; 45 → 35 %, descente | 0 | ≤ 3 s | tableau 5-2 : 0 ; temps donnés à 0,1 min près, « 0 » = moins de 0,05 min |
| 45 → 55 % (Half) | 6 s ; 3 s en descente | ±10 % | tableau 5-2 ; « baisse en moitié moins de temps » (§ 5.4.2) |
| 55 → 60 % | 15 s ; 7,5 s | ±10 % | hors tableau : pente de Full (défaut de la question 8) |
| 60 → 70 % (Full de manœuvre) | 30 s ; 15 s | ±10 % | tableau 5-2 |
| 70 → 99,5 % en montée avant (programme) | 30 min (70 → 100 %) | ±10 % | décision d'ETDEL (70 %) et défaut de la question 8 (30 min) |
| mêmes plages en arrière, montée et descente | idem | idem | figure 5-5 (mêmes crans en arrière) |

±10 % : convention existante du banc pour les durées de la machine (`E4_8_TOLERANCE`), reprise telle quelle, non réglée sur le résultat. Sans critère (aucune valeur du constructeur) : délai de l'ordre à 45 %, descente au-dessus de 70 %, arrière de 70 à 90 %, haut du programme (92 → 99,5 %, comparé à WinGD et MAN), et tout le suivi du régime réel (retard à 55 et 70 %, écart maximal de 45 à 70 %, régime en fin) : la note dit que le manuel ne donne ni l'inertie ni les limiteurs.

## 2. Résultats d'E4-17 (chantier)
**Tous les critères sont conformes sur les sept navires** (17 critères par navire), avec les mêmes valeurs partout pour la consigne : 0,5 s ; 6,1 s ; 15,0 s ; 30,2 s ; 29,5 min en montée avant ; 0,3 ; 3,0 ; 7,5 ; 15,0 s en descente ; 0,5 ; 6,1 ; 15,0 ; 30,0 s en arrière ; 0,3 ; 3,0 ; 7,5 ; 15,0 s en descente arrière.

| Relevé | KVLCC2 | Blandine Delmas | Marco Polo | Elance | Panamax | VLCC | Transp. voitures K |
|---|---|---|---|---|---|---|---|
| ordre → consigne 45 %, avant (lancement + 7 s) | 10,8 s | 9,4 | 9,8 | 8,7 | 9,7 | 10,8 | 9,0 |
| retard du réel à 55 % / 70 %, montée avant | 1,4 / 5,6 s | 0,3 / 0,5 | 0,4 / **152** | 1,2 / **62** | 0,2 / 0,3 | 0,9 / 0,1 | 0,7 / **108** |
| écart maximal consigne − réel, 45 à 70 %, montée avant | 18,9 % | 17,2 | 17,3 | 13,1 | 17,7 | 18,8 | 16,2 |
| consigne / réel en fin de montée (34 min) | 100 / 92,0 % | 100 / 96,8 | 100 / 98,0 | 100 / 98,5 | 100 / 96,8 | 100 / 93,2 | 100 / 97,6 |
| consigne 92 → 99,5 % | 7,5 min (tous) | | | | | | |
| descente : départ, puis ordre → 70 % | 97,5 %, 41,3 s | 97,6, 41,4 | 97,5, 41,3 | 96,8, 40,2 | 97,2, 40,7 | 97,3, 40,9 | 97,5, 41,3 |
| descente avant : réel en fin (moulinet) | 41,2 % | 34,1 | 44,8 | 41,0 | 34,1 | 36,5 | 40,7 |
| arrière : 70 → 89,5 % | 58,6 s | 58,5 | 58,5 | 58,5 | 58,5 | 58,5 | 58,5 |
| arrière : réel à 5 min ; ordre → 70 % en descente | 90,0 %, 30,1 s | 90,0, 30,0 | idem | idem | idem | idem | idem |

Le régime réel suit-il ? **Oui dans la plage de manœuvre** : retard de 0 à 1,4 s au haut de Half, quelques dixièmes de tr/min derrière la consigne sur Full de manœuvre, en avant comme en arrière, en montée comme en descente. Deux réserves, relevées sans critère :
- l'écart maximal de 13 à 19 % du MCR est celui du saut sans attente du régime minimal (23,6 %) à 45 % : la consigne y est instantanée, l'arbre met quelques secondes (inertie, limiteur de couple) ;
- au début du programme, l'arbre de Marco Polo, Elance et du transporteur K reste 1 à 2,5 points sous la consigne (navire parti du repos, hélice lourde, limiteur de couple) ; la consigne ne montant que de 1 % par minute, il passe 70 % 1 à 2,5 min après elle. En fin de montée (34 min, navire encore en accélération), le réel est 1,5 à 8 points sous 100 % (KVLCC2 92 %).

## 3. Banc : avant (`main`, Pytheas ebd9f9d) et après (chantier), critère par critère
Commande, la même des deux côtés, depuis la racine du dépôt et son `.venv` : `python -m pytheas.banc_essais --complet --navire <navire> --essais arret marche_arriere machine --rapport --sortie <dossier temporaire>`. Les autres groupes des deux-temps (J1, spirale, roulis, petits fonds, pilote) tournent à régime imposé (`regime_impose`) : non concernés. Lignes de fiche : `fiches.calculer(navire, ("vitesses", "machine", "arrets"))`, même appel des deux côtés (PDF non produits). Seules les lignes qui changent sont données.

### KVLCC2 (E4-5, E4-8, E4-11)
| Essai | Grandeur | Avant | Après | Référence | Verdict avant → après |
|---|---|---|---|---|---|
| E4-5 | course d'arrêt | 18,42 L | 18,19 L | ≤ 15 L ; consigné 18,4 L ±0,05 | écart consigné → **NON CONFORME** |
| E4-5 | course, grand déplacement | 18,42 L | 18,19 L | ≤ 20 L | conforme → conforme |
| E4-5 | x_s/L ; y_s/L ; t_s ; délai poussée arrière 90 % | 18,15 ; +1,09 ; 20,5 min ; 712 s | 17,93 ; +1,08 ; 20,3 min ; 697 s | — | relevés |
| E4-5 | Δψ | +87,9° | +88,0° | > 0 | conforme → conforme |
| E4-8 | au repos, En arrière toute établi | −67,9 tr/min | −68,7 tr/min | −68,7 à −53,4 | conforme → conforme |
| E4-8 | lancements possibles de 30 à 10 bar | 5,1 (3,94 bar) | 5,0 (4,03 bar) | ≥ 12 ; consigné 5,1 ±0,05 | écart consigné → **NON CONFORME** |
| E4-8 | alarme de basse pression | min 7,3 bar | min 7,2 bar | | conforme → conforme |
| E4-11 | u̇ final ; Δψ | −6,5e−8 ; +829,3° | −5,9e−8 ; +833,9° | | inchangés en verdict |

Inchangés : départ établi 74,18 tr/min, moulinet 13,7 s et 35,0 tr/min (écart consigné), 5/12 lancements (écart consigné), recharge 29,9 min, refus à 9 bar, E4-8 montée « non atteint en 45 min (72,1 tr/min) » (écart consigné), E4-11 vitesse −4,86 nœuds et régime −68,7 tr/min.

### Six navires estimés (E4-15, E4-16)
| Navire | E4-15 course avant → après (critère) | t_s | Verdicts |
|---|---|---|---|
| Blandine Delmas | 12,89 → 12,60 L (≤ 15) | 8,9 → 8,6 min | conforme → conforme |
| Marco Polo | 15,73 → 15,49 L (≤ 20) | 13,1 → 12,8 min | conforme → conforme |
| Elance | 11,40 → 11,14 L (≤ 15) | 7,6 → 7,4 min | conforme → conforme |
| Panamax | 11,02 → 10,79 L (≤ 15) | 10,3 → 10,1 min | conforme → conforme |
| VLCC | 19,09 → 18,86 L (≤ 20) | 20,3 → 20,1 min | conforme → conforme |
| Transp. voitures K | 14,57 → 14,24 L (≤ 15) | 8,2 → 7,9 min | conforme → conforme |

E4-16 (marche arrière établie) : identique au chiffre affiché près sur les six. Après : 0 NON CONFORME sur les six (E4-17 compris).

### Lignes de fiche (sept navires)
| Navire | Stop → Demi, 90 % du régime | En avant toute → En arrière toute, poussée arrière 90 % | Lancements alternés (réussis ; possibles) | Arrêt d'urgence, course |
|---|---|---|---|---|
| KVLCC2 | 1 min 48 s → 36 s | 11 min 52 s → 11 min 37 s | 5/12 ; 5,1 → 5,0 | 5894 → 5821 m |
| Blandine Delmas | 1 min 48 s → 35 s | 6 min 07 s → 5 min 51 s | 10/12 ; 8,4 → 8,5 | 2166 → 2117 m |
| Marco Polo | 1 min 48 s → 35 s | 9 min 43 s → 9 min 28 s | 8/12 ; 6,9 → 6,5 | 5951 → 5861 m |
| Elance | 1 min 49 s → 35 s | 5 min 55 s → 5 min 39 s | 12/12 ; 12,9 → 11,8 | 3226 → 3152 m |
| Panamax | 1 min 48 s → 35 s | 6 min 41 s → 6 min 25 s | 9/12 ; 7,4 → 7,4 | 2751 → 2694 m |
| VLCC | 1 min 48 s → 36 s | 12 min 31 s → 12 min 15 s | 7/12 ; 5,5 → 5,6 | 5864 → 5794 m |
| Transp. voitures K | 1 min 48 s → 35 s | 5 min 53 s → 5 min 37 s | 12/12 ; 10,6 → 9,7 | 2798 → 2735 m |

Vitesses par cran : identiques au bit près sur les sept. Arrêt en erre (Stop) : courses changées de 0,1 mm sur 3 à 10 km (Marco Polo, Elance, Panamax, transporteur K), le reste identique.

## 4. Critères qui tombent ou changent
1. **E4-5, course d'arrêt du KVLCC2 : 18,19 L, hors de la bande de l'écart consigné (18,4 L ±0,05, § 5.13)** → NON CONFORME. Source du critère : MSC.137(76) § 5.2, ≤ 15 L (≤ 20 L pour un grand déplacement, toujours conforme). Nouvelle loi : la consigne descend sans programme et sans attente (97,5 → 70 % en 41 s, puis demi-temps du tableau), la poussée arrière s'établit 15 s plus tôt (697 s), la course raccourcit de 0,23 L. L'écart à 15 L reste celui de l'air de freinage admis sous 30 %. Rien n'est corrigé : la valeur consignée du § 5.13 et `ECARTS_CONSIGNES["E4-5 course"]` sont à reporter (18,2 L) par l'agent principal s'il retient la loi.
2. **E4-8, lancements possibles de 30 à 10 bar du KVLCC2 : 5,0 (4,03 bar par inversion) au lieu de 5,1 consigné** → NON CONFORME. Source : IACS UR M61 (≥ 12) ; question ouverte 5 (défaut : critère compté depuis l'arrêt, inversions en marche relevées). Nouvelle loi : au cran le plus lent (34 %, sans attente), l'arbre est plus vite à son régime à chaque inversion, l'air de freinage en consomme plus. Même cause sur les fiches : Marco Polo 6,9 → 6,5, Elance 12,9 → 11,8 (12/12 réussis), transporteur K 10,6 → 9,7. Valeur consignée à reporter (5,0) si la loi est retenue.
3. **E4-8, montée en charge de 90 à 100 % : verdict inchangé mais masqué.** Le critère (MAN S80MC-C8.2, fig. 16.01.08a, environ 30 min de 90 à 100 %, LU) reste « écart consigné, plafonné à 72,1 tr/min » parce que l'arbre, à vitesse tenue, est arrêté par le limiteur de couple. La consigne, elle, va maintenant de 90 à 100 % en 10 min et de 92 à 99,5 % en 7,5 min, contre 30 min chez MAN et 32 min (RT-flex58T-E) ou 24 min (RT-flex50DF) chez WinGD de 92 à 100 %. Le défaut de la question 8 (30 min en ligne droite de 70 à 100 %) contredit donc les deux sources sur le haut du programme ; le tableau lu à la lettre donne 15 min de 70 à 92 %, puis 32 ou 24 min jusqu'à 100 %. Référence d'E4-8 non modifiée : elle vient de MAN, pas de l'ancienne loi. À trancher par ETDEL avec la question 8.
4. Changements sans critère : Stop → Demi en 35 à 36 s au lieu de 108 s (sept navires) ; poussée arrière établie environ 15 s plus tôt ; arrêts d'urgence de 0,2 à 0,3 L plus courts, verdicts inchangés ; En arrière toute au repos établi à −68,7 tr/min au lieu de −67,9.

Aucune référence du banc n'a été modifiée : aucune ne recopiait l'ancienne loi (filtre de 50 s, programme à 90 %) ; les deux valeurs consignées qui tombent recopient le § 5.13, que je ne tiens pas.

## 5. Essais à régime imposé : inchangés au bit près
KVLCC2, `campagne.executer("kvlcc2", ("autopropulsion", "giration", "zigzag"))` sur `main` et sur le chantier : `empreintes.empreinte_condensee` identique rubrique par rubrique (point d'autopropulsion, girations ±35°, zig-zag 10/10 et 20/20 dans les deux sens, tableau, contrôles de N_P : séries t, η, ν, barre et actionneurs comprises), et lignes du tableau identiques en `float.hex`. Empreinte : point 98be65c6c6499c52, giration+1 6b4c3d894cfa1ca5, giration−1 4562c92490ff6fe7, zigzag10+1 9915bae5bc3cdc69, zigzag20+1 6ce4ae694764647d, lignes 809fbd16fd9781a2.

## 6. Banc complet (pour l'orchestrateur)
Depuis `D:\CLAUDE_CODE\_SIMU\chantiers\deux_temps`, `PYTHONPATH` sur ce dossier :
```
D:\CLAUDE_CODE\_SIMU\chantiers\deux_temps\.venv\Scripts\python.exe -m pytheas.banc_essais --complet --rapport --tracer --sortie enregistrements\rapports\banc
```
À y regarder : `pytheas.__file__` du chantier ; KVLCC2 E4-5 (18,19 L) et E4-8 « lancements possibles » (5,0) attendus NON CONFORMES, code de sortie 1 pour cette seule raison ; E4-17 conforme sur les sept deux-temps (17 critères chacun) ; E4-2 (non-régression J1) identique ; E4-15 et E4-16 conformes ; aucun changement attendu pour les navires à pas variable, à loi d'inversion et les maquettes (vérifier qu'aucune de leurs lignes ne bouge) ; durée : environ 2 min de plus par deux-temps (E4-17).

## 7. Non vérifié
- Le banc complet de tous les navires (non à moi) ; les groupes à régime imposé des deux-temps ne sont jugés non concernés que sur le code du banc (`regime_impose`), sans relance.
- Fiches PDF complètes non produites ; parties « évitage », girations, petits fonds et squat des fiches non relancées (machine sur Stop ou régime imposé).
- Aucun lancement réel du serveur ni de Phileas : affichage de la consigne au conning non vu.
- Les rapports « après » du banc ont été produits avec la première version d'E4-17 (sans le relevé 92 → 99,5 %, ajouté ensuite) ; E4-17 a été repassé seul, version finale, sur les sept navires (résultats du § 2).
- Pas de critère sur le suivi par l'arbre (aucune source) ; pas d'essai de la zone de régime interdite (aucune n'est modélisée, § 5.4).

## À reporter dans les consignes (agent principal)
- `docs/10_physique.md` § 5.4 décrit encore l'ancienne loi (filtre de 50 s, programme au-dessus de 90 %) ; § 5.13 : ajouter E4-17 et les deux valeurs consignées si la loi est retenue (E4-5 18,2 L ; E4-8 5,0 lancements).
- Question ouverte 8 : le haut du programme (point 3 du § 4) ; la descente au-dessus de 70 % en 41 s et l'arrière de 70 à 90 % en 58,5 s (pente de Full continuée) sont conformes aux défauts écrits.

## Seconde passe, 17/11/2026 au soir : programme du RT-flex58T-E et baisse au-dessus de 70 %
Décisions d'ETDEL relues dans la question ouverte 8 : programme de charge du RT-flex58T-E (70 → 92 % en 15 min, puis 92 → 100 % en 32 min) ; au-dessus de 70 %, une baisse d'allure suit ce programme à l'envers en moitié moins de temps (Stop et ordre de sens opposé hors de cette règle). Loi codée par `propulsion` dans la même copie de travail (`machine.py` et sept `navire.toml`, non lus). `pytheas.__file__` contrôlé : chantier pour « v1 » et « jour », `Pytheas` pour « main ».

### E4-17, critères remplacés
- Retiré : « 70 → 99,5 % en 30 min » (défaut de la question 8, abandonné).
- Montée avant : 70 → 92 % en 15 min ; 92 → 99,5 % en 30 min, soit 32 min au prorata de la part atteignable (100 % « atteint » à 0,5 % près, convention d'E4-8 ; programme supposé linéaire en régime dans un cran, ESTIME du banc). Source : tableau 5-2, RT-flex58T-E (note), décision d'ETDEL.
- Baisse avant au-dessus de 70 % (route établie → cran le plus lent) : 96 → 92 % en 8 min (16 min × 4/8) ; 92 → 70 % en 7,5 min. Source : même tableau, « baisse en moitié moins de temps » (§ 5.4.2), décision d'ETDEL. 96 % : sous le départ des sept navires (96,8 à 97,6 %).
- Tolérance inchangée : ±10 % (convention E4-8). Durées des manœuvres portées à 50 min (montée) et 22 min (descentes).
- Arrière au-dessus de 70 % : relevé sans critère. La décision ne dit pas si la règle de baisse joue en arrière ; le programme ne joue pas en montée arrière (défaut de la question 8 conservé). Défaut pris : rien à juger.
- Fichiers : `pytheas/banc_essais/deux_temps.py` (`_programme`), bloc E4-17 de `references.py` (`E4_17_PROGRAMME`, `E4_17_PROGRAMME_MESURE`).

### E4-17, résultats (sept navires) : 20 critères conformes sur 20 pour chacun
Consigne identique d'un navire à l'autre : 70 → 92 % en 15,00 min, 92 → 99,5 % en 30,00 min ; en baisse, 96 → 92 % en 8,00 min et 92 → 70 % en 7,50 min ; plages de manœuvre inchangées (6,1 s ; 15,0 s ; 30,2 s ; demi-temps en baisse ; arrière idem).

| Relevé | KVLCC2 | Blandine Delmas | Marco Polo | Elance | Panamax | VLCC | Transp. voitures K |
|---|---|---|---|---|---|---|---|
| route établie → consigne 70 % | 18,5 min | 18,6 | 18,6 | 17,1 | 17,8 | 18,0 | 18,5 |
| réel en fin de montée (50 min, consigne 100 %) | 95,4 % | 97,1 | 98,5 | 98,6 | 97,1 | 96,0 | 97,8 |
| retard du réel à 70 %, montée avant | 5,6 s | 0,5 | 152,4 | 61,9 | 0,4 | 0,2 | 108,2 |
| arrière : 70 → 89,5 % ; 90 → 70 % en baisse | 58,6 s ; 30,1 s | 58,5 ; 30,0 | idem | idem | idem | idem | idem |

Suivi de l'arbre inchangé : quelques dixièmes de seconde dans la plage de manœuvre ; 1 à 2,5 min de retard à 70 % sur Marco Polo, Elance et le transporteur K partis du repos (limiteur de couple, navire immobile), déjà relevé en v1.

### Banc : main → v1 (première loi) → jour (loi RT-flex58T-E)
Même commande qu'au § 3, mêmes appels de fiche. Seules les lignes qui changent.

| Navire | Grandeur | main | v1 | jour | Verdict main → v1 → jour |
|---|---|---|---|---|---|
| KVLCC2 E4-5 | course d'arrêt (≤ 15 L) | 18,42 L | 18,19 L | 18,19 L | écart consigné → NON CONFORME → écart consigné (valeur reportée, ci-dessous) |
| KVLCC2 E4-5 | x_s/L ; t_s ; poussée arrière 90 % | 18,15 ; 20,5 min ; 712 s | 17,93 ; 20,3 ; 697 | 17,93 ; 20,3 ; 697 | relevés |
| KVLCC2 E4-8 | En arrière toute au repos | −67,9 | −68,7 | −68,7 tr/min | conforme |
| KVLCC2 E4-8 | lancements possibles 30 → 10 bar (≥ 12) | 5,1 (3,94 bar) | 5,0 (4,03) | 5,0 (4,03) | écart consigné → NON CONFORME → écart consigné |
| KVLCC2 E4-8 | montée 90 → 100 % (MAN ≈ 30 min) | 72,1 tr/min max | 72,1 | 72,1 | écart consigné (masqué, voir ci-dessous) |
| KVLCC2 E4-11 | u̇ final ; Δψ | −6,5e−8 ; +829,3° | −5,9e−8 ; +833,9° | idem v1 | conforme |
| Blandine Delmas E4-15 | course (≤ 15 L) ; t_s | 12,89 L ; 8,9 min | 12,60 ; 8,6 | 12,60 ; 8,6 | conforme |
| Marco Polo E4-15 | course (≤ 20 L) ; t_s | 15,73 ; 13,1 | 15,49 ; 12,8 | 15,49 ; 12,8 | conforme |
| Elance E4-15 | course (≤ 15 L) ; t_s | 11,40 ; 7,6 | 11,14 ; 7,4 | 11,14 ; 7,4 | conforme |
| Panamax E4-15 | course (≤ 15 L) ; t_s | 11,02 ; 10,3 | 10,79 ; 10,1 | 10,79 ; 10,1 | conforme |
| VLCC E4-15 | course (≤ 20 L) ; t_s | 19,09 ; 20,3 | 18,86 ; 20,1 | 18,86 ; 20,1 | conforme |
| Transp. voitures K E4-15 | course (≤ 15 L) ; t_s | 14,57 ; 8,2 | 14,24 ; 7,9 | 14,24 ; 7,9 | conforme |
| six navires estimés | E4-16 | | identique | identique | conforme |

| Ligne de fiche | main | v1 | jour |
|---|---|---|---|
| Stop → Demi, 90 % du régime (sept navires) | 108 à 109 s | 34,7 à 36,2 s | identique à v1 |
| En avant toute → En arrière toute, poussée arrière 90 % | KVLCC2 11 min 52 s ; Delmas 6:07 ; Marco Polo 9:43 ; Elance 5:55 ; Panamax 6:41 ; VLCC 12:31 ; K 5:53 | 15 à 16 s de moins | identique à v1 |
| Lancements possibles | 5,1 ; 8,4 ; 6,9 ; 12,9 ; 7,4 ; 5,5 ; 10,6 | 5,0 ; 8,5 ; 6,5 ; 11,8 ; 7,4 ; 5,6 ; 9,7 | identique à v1 |
| Arrêt d'urgence, course (m) | 5894 ; 2166 ; 5951 ; 3226 ; 2751 ; 5864 ; 2798 | 5821 ; 2117 ; 5861 ; 3152 ; 2694 ; 5794 ; 2735 | identique à v1 (voir ci-dessous) |
| Vitesses par cran | | identiques au bit près | identiques au bit près |

**Arrêt d'urgence et Stop, v1 → jour.** Identiques au bit près sur le KVLCC2, Blandine Delmas et le VLCC (toutes les valeurs des fiches, et E4-5 au chiffre affiché). Sur Marco Polo, Elance, Panamax et le transporteur K, l'arrêt d'urgence et l'arrêt en erre diffèrent de 0,01 à 0,12 mm sur des courses de 2,7 à 10,6 km (t_s de 2 ms au plus) : écart de l'ordre de 1e-8 en relatif, sans effet sur aucun verdict ni chiffre affiché. Les mêmes quatre navires montraient déjà un écart de cet ordre sur l'arrêt en erre entre `main` et v1. Cause non établie (code non lu) ; hypothèse : l'état de départ à 45 min de cinématique, régime d'autopropulsion au-dessus de 70 %, garde une trace infime de la consigne.

**« Montée de 90 à 100 % » d'E4-8.** Verdict inchangé, toujours masqué : l'arbre, à vitesse tenue (cinématique), plafonne à 72,1 tr/min, limiteur de couple. Sur la consigne, la loi du jour met environ 31 min de 90 à 99,5 % (1,4 min de 90 à 92 %, puis 30 min) : dans la bande de MAN (30 min ±10 %), alors que la v1 y mettait 10 min. Le point 3 du § 4 est donc réglé par la décision d'ETDEL ; le critère d'E4-8 reste jugé sur l'arbre, donc écart consigné.

### Écarts consignés du KVLCC2 mis à jour (`references.ECARTS_CONSIGNES`, autorisation de l'orchestrateur)
| Clé | Avant | Après | Bande (inchangée) | Mesuré avec la loi du jour | Critère de la source (inchangé) |
|---|---|---|---|---|---|
| `"E4-5 course"` | 18,4 L, « § 5.13 : 18,4 L » | **18,2 L**, « § 5.13 : 18,2 L » | ±0,05 | 18,19 L (5821,12 m pour Lpp 320 m) | ≤ 15 L, MSC.137(76) § 5.2 |
| `"E4-8 possibles"` | 5,1, « § 5.13 : 5,1 lancements possibles de 30 à 10 bar » | **5,0**, « § 5.13 : 5,0 lancements possibles de 30 à 10 bar » | ±0,05 | 4,96 (4,03 bar par inversion) | ≥ 12, IACS UR M61 Rev.3 |

Valeurs écrites à la précision du § 5.13 (un chiffre après la virgule), comme les précédentes. Relance du KVLCC2 (`--essais arret marche_arriere machine`) avec ces valeurs : 0 NON CONFORME, 5 écarts consignés (E4-5 course, E4-8 moulinet, lancements 5/12, possibles 5,0, montée 72,1), code de sortie 0. À reporter au § 5.13 : « E4-5, arrêt d'urgence du KVLCC2 : 18,2 L » et « E4-8 : […] 5,0 possibles de 30 à 10 bar ». Rien d'autre n'a changé dans les références.

### Essais à régime imposé du KVLCC2
Empreinte complète (`empreintes.empreinte_condensee` : point d'autopropulsion, girations ±35°, zig-zag 10/10 et 20/20, tableau, contrôles de N_P, séries et actionneurs compris) et lignes du tableau en `float.hex` : identiques à `main` avec la loi du jour.

### Banc complet (orchestrateur)
Depuis `D:\CLAUDE_CODE\_SIMU\chantiers\deux_temps` :
```
D:\CLAUDE_CODE\_SIMU\chantiers\deux_temps\.venv\Scripts\python.exe -m pytheas.banc_essais --complet --rapport --tracer --sortie enregistrements\rapports\banc
```
À regarder : `pytheas.__file__` du chantier ; aucune NON CONFORME attendue des deux-temps (KVLCC2 : 5 écarts consignés aux valeurs ci-dessus) ; E4-17 à 20 critères conformes sur les sept ; E4-2 identique ; autres navires inchangés. Durée : environ 3 min de plus par deux-temps (E4-17 : 143 s sur le KVLCC2).

### Non vérifié (seconde passe)
- Banc complet ; fiches PDF complètes ; parties de fiche autres que vitesses, machine et arrêts.
- Règle de baisse en arrière au-dessus de 70 % : non jugée (décision muette) ; relevé 90 → 70 % en 30 s.
- Cause de l'écart de 1e-8 sur quatre navires (arrêts), non recherchée faute de lire le code.
- Aucun lancement réel du serveur ni de Phileas.

## Références
### Documents utilisés
- Winterthur Gas & Diesel Ltd. *Marine Installation Manual RT-flex58T-E*, 2020-06, et *RT-flex50DF*, 2020-07, § 5.4.2, tableaux 5-2 et 5-3, figure 5-5, lus par la note `docs/recherches/rtflex_manoeuvre.md`.
- `docs/10_physique.md` § 5.4, § 5.13, questions ouvertes 5 et 8 ; `docs/00_cadre.md` ; `docs/90_organisation.md`.
- MAN Diesel & Turbo (2014). *S80MC-C8.2-TII Project Guide*, fig. 16.01.08a (référence E4-8, reprise de `references.py`).
- IACS UR M61 Rev.3 ; IMO MSC.137(76) § 5.2 ; MSC/Circ.1053.
- `.claude/taches/deux_temps_validation.md`.
### Documents utiles
- Winterthur Gas & Diesel Ltd. *Operation Manual RT-flex50DF*.
- Mizythras P., Boulougouris E., Theotokatos G. (2017). Numerical study of propulsion system performance during ship acceleration. *Ocean Engineering*.

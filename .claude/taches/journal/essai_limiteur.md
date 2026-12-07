<!-- ETDEL © 2026 — journal : essai E4-19 du banc, limiteur de charge à grand J (agent validation) -->
# Essai E4-19, limiteur de charge à grand J : compte rendu (agent validation)

Copie `chantiers\essai_limiteur`, branche `chantier/essai_limiteur`, commit **0917d98** (parent 85ac885). `pytheas.__file__` vérifié dans chaque copie (attention : un script lancé par son chemin prend le `Pytheas` de l'installation éditable ; lancé avec `PYTHONPATH` sur la copie).

## L'essai
E4-19, E-Flexer seul (`banc_essais\quatre_temps.py`, groupe `machine`). Mode combiné, navire libre, environnement d'essai de la fiche. Séquence de la recette A1, point 5 : Stop établi (300 s), En avant toute (cran 0,942 du `[transmetteur]`) à t = 0, Demi en avant (0,381) à 360 s, Stop à 480 s, fin à 560 s. Sonde à chaque pas de calcul (28 000 pas, deux lignes).

Lecture sans toucher `serveur\` :
- le pas limite, la consigne de pas, le pas réel, la puissance admise et le régime viennent du contexte ;
- pour dire si un pas p est admis, le module `helices` est réévalué sur une copie du contexte : pas réel et consigne posés à p, puissance admise levée. Le pas est admis si la puissance publiée ne dépasse pas la puissance admise de la ligne ;
- grille du banc : 201 points sur [0, pas visé], indépendante de la grille de 64 points du code ;
- la forme de K_Q(J, pas) sert d'oracle, elle n'est pas jugée ;
- ajout dans `arriere.simuler` d'un paramètre `sonde`, avec son rendu dans `Serie.sondes`.

Critères :
1. Un pas p > 0 est admis : le pas limite n'est jamais nul. Il faut aussi atteindre le cas du défaut : pas visé et pas nul refusés, un pas admis entre les deux (au moins un échantillon). Source : § 5.4, règle du limiteur.
2. Aucun pas admis : |pas limite − pas réel| ≤ 1e-9 (ESTIME du banc : arrondi). Source : § 5.4, pas de moindre couple, qui est le pas réel au Stop.
3. |Δn| d'un pas de calcul au suivant ≤ dt·(Q_nominal·(1 + frottement) + max|Q_hélice|)/(2π·I). Source : équation d'arbre du § 5.4 et fiche de l'E-Flexer (limiteur de couple ≤ Q_nominal, frottement 0,02, I = 55 000 kg·m²), soit 0,0806 tr/s.

Ce critère ne mord pas sur l'à-coup ancien, qui est environ 50 fois plus petit. L'échec d'avant repose donc sur les critères 1 et 2 ; |Δ²n| est relevé sans critère.

## Preuve
| Mesure | main 0472028 (worktree détaché, fichiers du banc posés) | après (0917d98) |
|---|---|---|
| 1. échantillons à pas limite nul alors qu'un pas est admis | **150** (410,1 à 423,7 s), **non conforme** | 0, conforme |
| cas du défaut atteint (échantillons) | 150 | 3 214 |
| plus grand pas admis − pas limite, dans ce cas | 0,7069 | −0,0000 |
| 2. aucun pas admis : \|pas limite − pas réel\| max | **0,159** (6 352 échantillons, 496,5 à 560 s), **non conforme** | 0,000000 (6 396 échantillons), conforme |
| 3. \|Δn\| max | 0,00147 tr/s ≤ 0,0806, conforme | 0,00147 tr/s, conforme |
| \|Δ²n\| max (relevé) | 0,001320 tr/s | 0,000041 tr/s |
| vitesse à la baisse, au Stop, à la fin | 22,4 / 15,3 / 8,9 nd | 22,4 / 15,5 / 9,0 nd |

Le banc ne comporte aucune différence entre 0472028 et 85ac885 (`git diff --stat 0472028 HEAD -- pytheas/banc_essais navires` vide). Le worktree a été retiré (`git worktree remove`, puis `prune`).

Relevé aux deux versions : sur environ 3 960 des échantillons « aucun pas admis », le moindre couple de la grille ne tombe pas au pas réel. L'écart K_Q(pas réel) − K_Q minimal y vaut 0,000000 de K_Q,max : courbe plate près du pas nul en fin de Stop, sans effet.

E4 de l'E-Flexer après la correction (`--essais machine modes arret marche_arriere non_regression --rapport`) : 6 essais, 69 mesures, 38 conformes, 0 non conforme, 0 écart consigné. Avant l'ajout de l'essai : 61 mesures et 34 conformes ; les 8 mesures et 4 critères en plus sont ceux de l'E4-19. Rapport : `scratchpad\essai_lim\rapport_apres\rapport_complet_ferry_eflexer.md`.

Tests (non suivis) : `chantiers\essai_limiteur\tests\banc\test_e4_19.py` (E4-19 réservé à l'E-Flexer ; E4-19 conforme, marqué `lent`). `test_e4_19` et `test_e4_10` : 5 réussis.

## Textes proposés pour les consignes (à porter par l'agent principal)

**`docs\10_physique.md` § 5.4**, sous-section « Hélices à pas variable », à la suite de la puce « Limiteur de charge » (après « … E-Flexer : 1,0). ») :

> Le pas limite est le plus grand pas admis sous le pas visé (le plus grand du pas réel et de la consigne) ; si aucun pas de [0, pas visé] n'est admis, c'est le pas de moindre couple, le pas réel au Stop : réduire le pas là où K_Q croît quand il baisse chargerait davantage, le reste de la surcharge revient au limiteur de couple du régulateur. Cause : à grand J, K_Q décroît du pas nul jusque vers P/D 0,6, les pas admis ne partent plus de 0 (défaut 5-a de la recette du 28/11/2026, atteignable depuis le palier 67f8303 ; essai E4-19). Réserves :
> - rognage résiduel du pas ≤ 0,0045 sur le palier (enveloppe sans marge sans demande du levier) ;
> - pas effectif instantané : saut possible si le moindre couple tombe à l'intérieur de [0, haut], non observé ;
> - forme de K_Q à grand J (K_Q_pas_nul constant en J, ESTIME) non jugée ;
> - grille de 64 points : un intervalle admis plus étroit que haut/64 peut échapper.

**`docs\10_physique.md` § 5.13**, intitulé « Essais à basse vitesse et machine (E4-1 à E4-18) » → « (E4-1 à E4-19) », et après la puce E4-18 :

> - E4-19, limiteur de charge à grand J de l'E-Flexer (`banc_essais/quatre_temps.py`, groupe `machine`) : mode combiné, navire libre, En avant toute, Demi en avant à 360 s, Stop à 480 s (séquence de la recette A1, défaut 5-a). Trois critères tirés du § 5.4, admission lue par le module hélices sur une grille de 201 points :
>   - un pas admis : pas limite jamais nul, cas « pas visé et pas nul refusés » atteint ;
>   - aucun pas admis : pas limite = pas réel à 1e-9 près ;
>   - |Δn| d'un pas de calcul au suivant borné par l'équation d'arbre (0,081 tr/s).

## Non vérifié
- E-Flexer seul ; ni les quatre navires estimés à pas variable, ni le mode manœuvre, ni le navire tenu.
- Le critère 3 ne garde pas un à-coup de l'ampleur de l'ancien (borne d'arbre large) ; seul le relevé |Δ²n| le montre.
- Ni banc complet ni suite complète des tests.

## Références
**Documents utilisés** : `.claude\taches\essai_limiteur.md` ; `docs\10_physique.md` § 5.4 et § 5.13 ; journaux `recette_a1.md`, `limiteur_pas.md` et `limiteur_pas_validation.md` ; `navires\ferry_eflexer\navire.toml` (`[machine.dynamique]`, `[transmetteur]`) ; scripts de la recette (`scratchpad\a1\client.py`, séance p5) ; code du banc (`quatre_temps.py`, `arriere.py`, `essais_j4.py`, `pas_variable.py`) ; interface publiée par `helices.py` et `machine.py` (clés du contexte).

**Documents utiles** : Caterpillar/MaK, *VM 43 C Project Guide – Propulsion*, 08.2012, § 2.4 ; Hawdon, Carlton et Leathard 1976.

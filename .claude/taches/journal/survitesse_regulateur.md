Rapport — survitesse de la machine, régulateur du moteur seul (agent propulsion, 11/11/2026)

1. **Régulateur de survitesse sur le pas retiré** : `machine.py` est revenu au code de HEAD pour ce point (SURVITESSE_SEUIL, SURVITESSE_BANDE, loi de `MachinePasVariableDynamique.derivees` et § de l'en-tête supprimés) ; `test_survitesse_regime_tenu_en_reduisant_le_pas_en_route` supprimé. Empreinte de HEAD.
2. **Ce qui était faux, d'après la source** : la courbe de couple à pas nul en route. Le modèle gardait la pente en J de la série B à P/D 0,6, soit K_Q(0,8 ; 0) = −0,016 (−0,40 K_Q nominal) : l'eau entraînait l'hélice. Hawdon, Carlton & Leathard (1976), fig. 4 et 12, hélice à pas variable n° 120 (4 pales, A_E/A_0 0,665), lecture des figures à ±0,002 près :
   - aux calages qui encadrent le pas nul (P/D ≈ +0,22 et −0,19), K_Q ≈ 0,008 à J = 0, puis −0,005 et +0,020 à J = 0,8 ; au pas nul, l'interpolation donne ≈ +0,008 ;
   - « la traînée constitue la majeure partie de la force tangentielle » (p. 165) : le couple est faible, positif et à peu près constant en J ;
   - leur poussée encadre celle du modèle (K_T ≈ −0,3 à J = 0,8), qui reste telle quelle ;
   - K_Q0 du point fixe (10 % de K_Q,B(0 ; 1,2), Smogeli) vaut 0,0097, cohérent avec les 0,008 de Hawdon.
3. **Correction** (`helices.py`, `CourbesCPP.K_Q` et en-tête) : K_Q(J, 0) = K_Q0 pour tout J, interpolation linéaire en pas jusqu'à la série B à 0,6. K_Q n'est plus croissant en pas en route (au-delà de J ≈ 0,5), comme chez Hawdon. Le limiteur de charge reste juste, puisque {pas : K_Q ≤ max} reste un intervalle issu de 0 (docstring de `machine.pas_limite_charge` corrigée). Aucun coefficient publié, aucune fiche touchés. `wageningen_b.py` inchangé.
4. **Ce qui freine l'arbre combustible coupé**, non modifié parce que le régime est tenu sans y toucher :
   - le frottement propre du moteur entraîné n'est pas compté (les 2 % de la fiche ne couvrent que le réducteur et la ligne) ;
   - Geertsma et al. (2017) prennent un rendement mécanique de 0,90 pour un moteur semi-rapide, soit environ 11 % du couple nominal, mais c'est leur estimation, sans mesure ;
   - aucune mesure ouverte pour le MaK M43C, ni pour la charge des alternateurs attelés (2 × 2 600 kW).
5. **Régime maximal, avant (HEAD) → après** :
   - banc E4-10 à 24 nœuds tenus : 179,9 → 103,3 % ; régime minimal 89,3 → 97,7 % (l'écart consigné est résorbé) ;
   - E4-7 : 152,3 → 103,0 %, course d'arrêt 3,14 → 3,16 L ;
   - exercice navire libre, levier ramené : 6 nœuds 0,3 → −0,3 : 100,9 → 100,6 % ; 10 nœuds 0,5 → −0,3 : 100,9 → 100,3 % ; 15 nœuds 0,7 → −0,5 : 109,1 → 102,3 % ; 15 nœuds 0,7 → 0 : 122,6 → 102,2 % ; 20 nœuds 0,9 → 0,2 : 116,5 → 102,9 % ; 20 nœuds 0,9 → 0 : 159,6 → 102,9 % ; 24 nœuds 1 → −1 : 162,8 → 103,2 %.
   - **Le régime est tenu (≤ 110 %) par le seul régulateur du moteur.**
6. **Ce qui bouge aussi au banc E-Flexer** (rapports comparés ligne à ligne) :
   - E4-10 à 24 nœuds imposés : vitesse du pas de 10 à 90 % de la course, 0,0726 → 0,0535 P/D/s, **NON CONFORME** ; pas final −0,437 → −0,378. Le pas nul est toujours atteint en 14,3 s.
   - Cause : au-delà du zéro, le pas inversé a désormais un couple conforme à Hawdon (K_Q 0,022 à P/D −0,19 et J = 0,8, pour 0,020 mesuré ; l'ancien était plus faible), et à vitesse imposée le limiteur de charge et l'enveloppe d'urgence le bornent plus tôt. C'est le défaut déjà connu d'un essai à 24 nœuds imposés.
   - « butée à butée » reste non conforme. Rien d'autre ne change. KVLCC2 : identique avant et après.
7. **Tests** :
   - `tests/propulsion/test_machine.py` : `test_survitesse_le_pas_suit_son_automate_seul` (20 nœuds, levier 0,9 → 0 : le pas descend à la vitesse de décharge à chaque pas de calcul, nul en 14,5 s, alors que le régime dépasse le nominal) et `test_survitesse_regime_tenu_par_le_regulateur_du_moteur` (24 nœuds, 1 → −1 : ≤ 110 %).
   - `tests/propulsion/test_helices_pas_variable.py` : `test_pas_nul_en_route_couple_faible_et_positif`.
   - `pytest tests/propulsion tests/noyau -m "not lent"` : 862 passés, plus les 5 nouveaux passés à part.
8. **Vérification** : bancs complets E-Flexer et KVLCC2, avant et après, en parallèle. L'E-Flexer sort avec le code 1 (2 non-conformités, avant comme après), le KVLCC2 avec le code 0. Exercice et E4-7 tracés en mémoire (`essais_j4.arret_eflexer`). Le dernier changement, de mise en forme d'un commentaire seulement, est intervenu après les bancs.
9. **Ce qui reste** :
   - Hawdon mesure un couple de turbine aux pas intermédiaires (K_Q ≈ −0,005 à J = 0,8, P/D 0,22) que l'interpolation linéaire ne rend pas.
   - Essai de sensibilité en mémoire, non retenu, avec cette bosse transposée à l'hélice du ferry : 128 % à E4-10 (24 nœuds tenus), 102,9 % navire libre depuis 20 nœuds. En route libre, le régime resterait tenu ; à 24 nœuds maintenus, non.
   - Pour savoir : une mesure ETDEL du régime et du pas pendant une réduction de pas à 20 à 24 nœuds, ou les essais quatre quadrants d'une hélice à pas variable de ce type (Hampton 1980, DTNSRDC, non accessible).
10. **Hors de mon périmètre** :
    - (a) `docs/10_physique.md` § 5.4 : remplacer « Le code laisse monter le régime jusqu'à 180 % … » par « régime tenu (≤ 103 %) : couple à pas nul en route d'après Hawdon et al. 1976 », et retirer la ligne Survitesse de « À faire 0.26.0 » ; la méthode des petits pas de `docs/recherches/j4_arriere_basse_vitesse.md` § 2.8 est à mettre à jour (agent principal).
    - (b) § 5.13 et `references.py` : retirer l'écart consigné « régime minimal 89,3 % » ; E4-10 « vitesse du pas » à 24 nœuds imposés à mesurer jusqu'au pas nul ou en navire libre (agent validation).
    - (c) Questions ouvertes du § 5.4 : frein moteur (rendement mécanique MaK) et charge des alternateurs attelés, défaut « non modélisés ».
11. **Doutes** :
    - une seule maquette publique, lue sur des figures de 1976 (tunnel, flux uniforme, Re de maquette) ;
    - la poussée à pas nul garde son ESTIME.

Références — documents utilisés :
- Hawdon L., Carlton J.S., Leathard F.I., « The Analysis of Controllable Pitch Propeller Characteristics at Off-Design Conditions », Trans. I.Mar.E. 88, 1976, p. 159-182, fig. 4 et 12 (https://library.imarest.org/record/2097/files/2124.pdf) ;
- Geertsma R.D. et al., « Pitch control for ships with diesel mechanical and hybrid propulsion », Applied Energy 206, 2017 (https://pure.tudelft.nl/ws/files/32473737/1_s2.0_S0306261917313855_main.pdf) ;
- Smogeli Ø., thèse NTNU, 2006, § 8.1.2 (cité par `helices.py`) ;
- `docs/10_physique.md` § 5.4 et § 5.13 ;
- journaux `eflexer_pas_regime.md` et `survitesse.md`.

Documents utiles :
- Gutsche & Schroeder, Schiffbauforschung 2, 1963 ;
- Strom-Tejsen & Porter, NSRDC, 1972 ;
- Hampton, DTNSRDC 1980, DTIC ADA082843 ;
- Godjevac et al., Proc. IMechE M 230(4), 2016 ;
- Livanos & Kyrtatos, SAE 2006-01-0888.

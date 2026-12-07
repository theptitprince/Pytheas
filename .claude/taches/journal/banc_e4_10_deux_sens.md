Rapport — E4-10 dans les deux sens, pas borné par le limiteur de charge (agent validation, 11/11/2026)

1. **Fichiers** (`D:\CLAUDE_CODE\_SIMU\Pytheas\`)
   - `pytheas/banc_essais/essais_j4.py` :
     - `essai_E4_10_avant_arriere` réécrit : navire libre, mode manœuvre, depuis le point d'autopropulsion à 22,4 nœuds. Levier +100 % tenu 15 min, puis −100 % tenu 15 min, puis +100 % tenu 15 min.
     - `_sens_E4_10` (nouveau) : mesures d'un sens.
     - `vitesses_pas_libres` (nouveau) : vitesse du pas hors des instants bornés par le limiteur.
     - Critère « butée à butée en 28,5 s » retiré.
     - E4-11 de l'E-Flexer : ajout du critère « pas en marche arrière établie ≤ −0,995 ».
     - Titre et source de l'essai mis à jour.
   - `references.py` :
     - retirés : `E4_10_BUTEE_A_BUTEE_S` (28,5 s) et sa référence, `E4_10_DUREE_S` ;
     - ajoutés : `EFLEXER_VITESSE_PAS_P_D_S` 0,08 (§ 5.4), `E4_10_MARGE_BORNE` 0,05 (ESTIME du banc), `E4_10_SYMETRIE` ±10 % (justifiée en commentaire) ;
     - `E4_10_ETABLISSEMENT_S` 900 s vaut maintenant pour chacune des trois marches.
   - `arriere.py` : `Serie.limiteur` (nouveau champ, avec défaut). À chaque échantillon, il relève `pas_limite`, `pas_limite_arriere` et `limite_charge` de chaque hélice (`SONDES_LIMITEUR`). En-tête : interface ajoutée à la liste.
   - `tests/banc/test_e4_10.py` (nouveau, 3 tests) : vitesse du pas lue sur des courses construites à la main (pas borné, approche de l'ordre, borne moins restrictive que l'ordre).
   - Le travail du groupe `pilote` (`essais_pilote.py`, `__main__.py`, `rapport_complet.py`) n'est pas touché.
2. **Critères et sources**
   - Vitesse du pas hors limiteur : 0,08 P/D/s ±10 %. Source : § 5.4 et § 5.13 ; tolérance d'E4-10.
   - Pas jamais au-delà de la borne du limiteur : relevé du dépassement maximal du pas réel.
   - Régime de 90 à 110 % du nominal dans chaque sens. Source : § 5.13 (« régime tenu »), avec IACS UR M3 comme cible, valeur déjà au banc.
   - Pas établi ≥ +0,995 en avant toute et ≤ −0,995 en arrière toute, dans E4-10 et E4-11. Source : § 5.13 et § 5.4 (pas arrière −1,0 : mesure ETDEL).
   - Symétrie ±10 %, mesurée sur le sens arrière → avant rapporté au sens avant → arrière, pour trois grandeurs : pas nul, pas ≥ 0,995 en valeur absolue, pas extrême.
     - Justification : le limiteur borne le pas selon le coefficient d'avance, donc selon la vitesse du navire. Celle-ci n'évolue pas de même en avant et en arrière : la résistance de coque en arrière diffère (Questions ouvertes 5) et aucune mesure ne la fixe.
     - Si un seul sens atteint 0,995, le verdict est NON CONFORME ; si aucun ne l'atteint, c'est un relevé.
3. **Choix faits sans pouvoir demander**
   - **`limite_charge` pris seul ne laisse aucun instant mesurable.**
     - Le drapeau publié est vrai dès qu'une borne du limiteur est en deçà de sa butée, l'ordre étant rogné, et donc pendant toute la course : la borne arrière vaut déjà −0,40 quand le pas part de +0,986.
     - J'ai donc défini « borné » ainsi : `limite_charge` vrai, borne plus restrictive que l'ordre, et pas réel à moins de 0,05 de cette borne. J'écarte aussi l'approche de l'ordre (même marge, fin de rampe du servomoteur).
     - Contrôle sur la série : hors de cette marge, la vitesse est constante (sens 1 : 0,0800 P/D/s de +0,986 à −0,17 ; le ralentissement commence à 0,05 de la borne).
   - La marche arrière établie d'E4-10 porte aussi le critère « pas ≤ −0,995 ». La tâche ne le demandait qu'à E4-11 ; je l'ai ajouté au nom des « mêmes règles dans les deux sens ».
   - Le critère « point fixe : pas réduit par la régulation de charge » (essai des modes) est cohérent avec la décision du 11/11 : il est gardé tel quel.
4. **Relevés E-Flexer** (`%TEMP%\banc_e4_10\ferry_eflexer`)

   | Sens | Vitesse du pas hors limiteur | Pas nul | Pas ≥ 0,995 en valeur absolue | Pas extrême (instant) | Régime | Dépassement de la borne | Vitesse à 900 s |
   |---|---|---|---|---|---|---|---|
   | avant → arrière | 0,0792 à 0,0800 P/D/s (17,0 s) | 14,1 s | 339,4 s | −1,000 (369 s) | 98,2 à 103,2 % | 0,0017 | −21,53 nœuds |
   | arrière → avant | **0,0712 à 0,0768 P/D/s** (16,9 s) | 15,0 s | non atteint | +0,986 (900 s) | 98,3 à 103,1 % | 0,0010 | +23,06 nœuds |

   - Marche établie :
     - avant toute : 23,06 nœuds, pas **+0,986** ;
     - arrière toute : −21,53 nœuds, pas −1,000 dans E4-10, et −1,000 dans E4-11 depuis l'arrêt (conforme).
   - Symétrie :
     - pas nul : 15,0 s contre 14,1 s, conforme ;
     - pas extrême en valeur absolue : 0,986 contre 1,000, conforme ;
     - pas ≥ 0,995 en valeur absolue : atteint en 339,4 s dans un sens, jamais dans l'autre, NON CONFORME.
5. **Non-conformités** (rien touché, à trancher par ETDEL)
   - **Pas en avant toute établi +0,986 < 0,995**, à 23,06 nœuds : le limiteur de charge borne le pas avant en route libre.
     - P_D_max (ESTIME) est calculé pour absorber 100 % de la puissance vers 23,4 nœuds. La ligne n'en rend que 98 % une fois le frottement compté ; ce chiffre vient du commentaire des références, relevé du 28/10.
     - Le § 5.4 (« atteint ±P_D_max dès que la charge le permet ») et le § 5.13 (« ±P_D_max atteint en marche établie ») ne tiennent donc pas ensemble en avant avec les valeurs actuelles.
     - Conséquence : la symétrie « pas ≥ 0,995 » échoue elle aussi.
   - **Vitesse du pas, sens arrière → avant : 0,0760 P/D/s de −1 à 0, puis 0,0712 de 0 jusqu'à la borne avant**, soit −5 % puis −11 %.
     - Dans le sens avant → arrière, elle est de 0,0800 sur toute la course libre.
     - La vitesse est constante, loin de la borne (0,15 à 1,3 de P_D_max) : ce n'est pas un effet de la marge ni de l'échantillonnage.
     - Cause non établie : le code testé n'a pas été lu, par indépendance. À voir par l'agent propulsion.
   - Bancs complets, comparés à `%TEMP%\banc_apres` :
     - E-Flexer : 1 NON CONFORME avant (butée à butée) → 3 maintenant (les trois ci-dessus) ;
     - KVLCC2 : 0 NON CONFORME, 6 écarts consignés, inchangé ;
     - hors E4-10, E4-11 et le groupe pilote ajouté par la tâche voisine, aucune ligne des deux rapports ne change, durées exceptées.
6. **Vérification** (depuis `D:\CLAUDE_CODE\_SIMU\Pytheas`)
   - `.venv\Scripts\python.exe -m pytest tests/banc -q` : 17 réussis (spirale, pilote, E4-10).
   - Bancs complets lancés en parallèle (`--complet --rapport --navire <nom> --sortie %TEMP%\banc_e4_10\<nom>`) :
     - E-Flexer : code 1 (3 NON CONFORMES), 23 essais, 177 mesures ;
     - KVLCC2 : code 0, 27 essais, 175 mesures, 6 écarts consignés.
   - Les intitulés « |pas| » cassaient le tableau Markdown du rapport ; ils sont remplacés par « en valeur absolue ». Vérifié par un nouveau passage `--essais modes marche_arriere` de l'E-Flexer (`%TEMP%\banc_e4_10\eflexer_modes`), valeurs identiques.
   - Après ce passage, la case « — » de la symétrie non atteinte est devenue « non atteint ». Ce changement de texte seul est vérifié par import du module, sans nouveau passage du banc.
   - Rapports laissés dans `%TEMP%\banc_e4_10\` pour relecture.
7. **Hors de mon périmètre**
   - **Agent principal** :
     - § 5.13 : la marge « borné » de 0,05 et la lecture de `limite_charge` sont à écrire si elles sont retenues ;
     - § 5.4 / § 5.13 : contradiction du pas avant établi (+0,986) à trancher par ETDEL (P_D_max ESTIME, ou critère sur l'avant) ;
     - À faire 0.26.0 : la ligne « E4-10 au banc selon le § 5.13 » est faite côté banc.
   - **Agent propulsion** : vitesse du pas plus lente dans le sens arrière → avant (0,076 puis 0,071 P/D/s contre 0,080).
   - `tests/` reste ignoré par git, comme avant.
8. **Doutes**
   - La marge de 0,05 est un ESTIME du banc ; avec 0,1, les vitesses lues seraient les mêmes (vitesse constante loin des bornes), sur une durée plus courte.
   - Le relevé « dépassement de la borne » porte sur le pas réel. Le pas effectif est borné par construction, d'après l'en-tête du module hélices.
   - Aucun commit.

Références — documents utilisés :
- `docs/10_physique.md` § 5.4 (pas variable, limiteur de charge, E-Flexer en mode manœuvre), § 5.13 (E4-10, E4-11), Questions ouvertes 5 ;
- `.claude/taches/banc_e4_10_deux_sens.md`, `.claude/taches/brief_corrections.md` ;
- journaux `banc_e4_10_spirale.md` et `pas_sans_limiteur.md`.

Documents utiles :
- `docs/recherches/eflexer_pas_symetrique.md` ;
- `docs/recherches/j4_arriere_basse_vitesse.md` § 5.1 (régulation de charge) ;
- IACS UR M3 (régulation de régime).

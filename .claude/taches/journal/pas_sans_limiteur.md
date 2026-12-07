Rapport — pas sans limiteur, puissance bornée par le régulateur de charge du moteur (agent propulsion, 11/11/2026)

1. **Fichiers**
   - `pytheas/serveur/physique/machine.py` :
     - `pas_limite_charge`, `ITERATIONS_LIMITEUR` et `couple_disponible` supprimés ; la consigne de pas n'est plus bornée que par les butées [pas_arriere_max, 1].
     - `couple_admis(n, charge_admise, fraction)` : la sortie du régulateur PI est bornée à min(limiteur de couple existant, f·L_a·P_max/(2π·n)). f = `fraction_puissance_arriere` quand le pas réel est < 0, sinon 1. L_a est l'enveloppe du programme de charge, qui passe ainsi du pas au combustible.
     - `limite_charge` (u > Q_admis) est publié dans `ctx["machine"]["lignes"][i]`.
     - `ctx["puissance_max"]` est retiré. `LignePasVariable` perd `puissance_max` et lit `fraction_puissance_arriere` (constante `FRACTION_PUISSANCE_ARRIERE` 0,70 déplacée ici, même source MAN 48/60CR, ESTIME).
     - Machine J1 à pas variable : régime imposé, aucune borne de puissance (elle n'a pas de moteur). En-tête réécrit.
   - `pytheas/serveur/physique/helices.py` :
     - le pas réel entre tel quel dans K_T et K_Q : limiteur avant et arrière supprimés, ainsi que `K_Q_pas_avant_a_J` et `fraction_puissance_arriere` ;
     - `pas_limite` et `pas_limite_arriere` ne sont plus publiés ; `limite_charge` est repris de la machine (faux sans machine dynamique) ;
     - arbre arrêté (n³ ≤ 0) : le pas publié est le pas réel, inversé compris (il valait 0 auparavant) ;
     - en-tête réécrit.
   - `navires/ferry_eflexer/navire.toml` : commentaires de `fraction_puissance_arriere` seulement (mention « question 58 » retirée).
   - `tests/propulsion/` (il n'existe pas de `tests/physique`) :
     - 3 tests de l'ancien limiteur remplacés par : pas jamais rogné (J1, ±1, u de −3 à 10 m/s) ; levier ±100 % = pas ±1 au point fixe ;
     - la montée en charge devient « pas plein au point fixe, régime qui chute jusqu'à l'équilibre, couple ≤ Q_admis » ;
     - ajout : en arrière, puissance = 0,70 × puissance admise par défaut.
2. **Choix**
   - Défaut de la question ouverte 7 : régime libre de chuter.
   - Programmes de pas inchangés : ce sont des vitesses de l'automate.
   - Aucun coefficient ni ESTIME existant n'est retouché (limiteur [0,2 ; 0,8], P_D_max 1,1399).
   - `limite_charge` est publié par la machine plutôt que par une nouvelle clé de ctx.
3. **Vérification**
   - `pytest tests/propulsion -m "not lent"` : 304 réussis.
   - Reste de `tests/` : 1 976 réussis, 4 échecs attendus.
   - Déterminisme et pureté : test existant réussi.
   - Bancs complets `%TEMP%\banc_pas` contre `%TEMP%\banc_apres` : E-Flexer code 1, KVLCC2 code 0.
   - `--essais arret marche_arriere vitesse` sur Barfleur, Pride of Kent, Côte d'Opale et Coraggio. L'avant a été lancé sur une copie de l'arbre avec les anciens modules (`%TEMP%\banc_pas_avant`), l'après dans `%TEMP%\banc_pas`.
4. **Relevés avant → après (E-Flexer)**
   - **E4-10** (navire libre) :
     - avant toute établi : 23,06 → 22,79 nœuds, pas 0,986 → 1,000 ;
     - butée avant → butée arrière : non atteinte (−0,707 au plus à 59,6 s) → **29,5 s, conforme** ; pas −1,000 atteint à 49,8 s ;
     - pas nul : 14,1 → 14,3 s ;
     - **régime minimal : 98,2 % → −0,2 % (arbre calé)** ; régime maximal 103,2 → 103,3 % ;
     - vitesse à 120 s : −1,44 → +11,2 nœuds.
   - **Point fixe, levier ±100 %** :
     - pas 0,656 → 1,000 ;
     - **régime 100 % → 51,1 %** ;
     - poussée par ligne +1 247 / −1 242 → +517 / −518 kN ;
     - puissance hélice ≈ 12 300 → 3 790 kW (moteur à son limiteur de couple : 0,2 + 0,8·0,511) ;
     - arrière identique à l'avant (f = 1).
   - **Arrêt E4-7** : 3,16 → 6,83 L, t_s 1,8 → 4,4 min. Navires estimés (E4-15) :
     - Barfleur 3,20 → 5,68 L ;
     - Pride of Kent 3,29 → 5,84 L ;
     - Côte d'Opale 3,16 → 6,84 L ;
     - Coraggio 3,34 → 6,93 L.
   - **Marche arrière établie** : inchangée (−21,53 nœuds E-Flexer ; estimés identiques).
   - **Crabe ±100 %** : |u| 0,13 → 0,14 nœud, toujours conforme, r 27,9 → 19,5 °/min.
   - **Giration à 22,4 nœuds** : régime minimal 99,6 → 67,0 %.
   - **J1 E-Flexer** (régime imposé) :
     - A′_D 2,78 → 2,74 et D′_T 2,49 → 2,39 ;
     - E2 18,30 → 19,54 nœuds à 15 894 kW (plus aucune borne sans moteur).
   - **KVLCC2** : identique ligne à ligne.
5. **Critères qui sortent (E-Flexer, 1 → 12 NON CONFORMES, aucun critère touché)**
   - E2 ×2 (puissance > 12 600 kW à régime imposé) ;
   - E4-10 régime minimal ≥ 90 % ;
   - point fixe : régime 100 % et « pas réduit » ×2 modes (ce dernier critère contredit la décision) ;
   - combinateur ≥ 70 %, ≥ 69 % et ≥ 99 % ;
   - écart de régime ≤ 10 % (UR M3) ;
   - giration à 22,4 nœuds : régime ≥ 98 %.
6. **À trancher par ETDEL (physique d'abord)**
   - Avec P_D_max ESTIME (pas qui absorbe 100 % en route libre) et le limiteur de couple ESTIME, le pas plein au point fixe demande ≈ 2,25 fois le couple nominal : le moteur cale à 51 %.
   - En E4-10 et à l'arrêt d'urgence, l'arbre tombe à 0 pendant environ 90 s, jusqu'à ce que le navire passe sous 11 nœuds environ. Le modèle CPP n'a ni poussée ni couple à n ≤ 0 (limite connue, écrite dans l'en-tête) : cette phase n'est pas physique.
   - Le contrôle du § 5.4 (limiteur ≥ 1,1 × couple d'hélice au point fixe sous 60 % du régime) ne tient plus au pas plein : 0,84.
   - Sur le vrai navire, une telle chute ferait décrocher les alternateurs attelés.
   - Pistes, sans rien retoucher : mesure ETDEL du régime et de la charge au pas 100 % à quai ; sens de « 100 % » sur l'indicateur de pas ; décrochage du moteur à modéliser.
7. **Hors de mon périmètre**
   - **Agent principal** :
     - `pytheas/serveur/physique/__init__.py` (registre) : retirer `ctx["puissance_max"]` et `pas_limite`, « P_D après le limiteur » devient pas réel, `limite_charge` vient de `ctx["machine"]` ;
     - § 5.4 : contrôle du limiteur et « régulation de charge par le couple disponible » ;
     - § 5.13 : E4-10 « régime tenu » et critères de point fixe.
   - **Agent validation** :
     - critères « pas réduit par la régulation de charge » à revoir ;
     - E2 (`pas_variable.py`, « limiteur de charge ») à faire sur la machine du jeu ou à revoir.
   - **Agent principal et navires** :
     - `[machine] puissance_max_kW` de la machine J1 n'est plus lue par la physique, mais `bibliotheque.py` l'exige encore et `estimer_navire.py` l'écrit ;
     - commentaires de P_D_max de la fiche E-Flexer (« le limiteur de charge rognerait le pas ») devenus faux.
8. **Doutes**
   - L'équilibre au point fixe dépend entièrement de la forme ESTIME du limiteur de couple.
   - L'arbre calé n'est pas modélisé.
   - Rien de commité.

Références — documents utilisés : `docs/10_physique.md` § 5.4, § 5.13 et Questions ouvertes 7 ; `.claude/taches/brief_corrections.md` ; journaux `banc_e4_10_spirale.md`, `survitesse_regulateur.md`, `retour_pas_manoeuvre.md`. Documents utiles : `docs/recherches/j4_arriere_basse_vitesse.md` § 5.1 (régulation de charge Berg, W46F, MAN 48/60CR) ; `docs/recherches/eflexer_pas_symetrique.md`.

## Retour en arrière (décision d'ETDEL, 11/11/2026 : faute de relevé de bord, pas rogné par le limiteur de charge comme avant)

1. **Fichiers** : mes modifications de cette tâche sont défaites, et elles seules.
   - `pytheas/serveur/physique/machine.py` et `helices.py` :
     - `git diff --stat` redonne exactement l'état d'avant la tâche (machine 3 lignes, helices 29 lignes, 20+/12−) ;
     - les changements non commités des autres tâches restent : docstring de `pas_limite_charge` (survitesse), K_Q à pas nul d'après Hawdon ;
     - `machine.py` est remis en fins de ligne CRLF, comme avant.
   - `navires/ferry_eflexer/navire.toml` : les deux commentaires de `fraction_puissance_arriere` sont rétablis ; plus aucun écart avec HEAD, comme avant la tâche.
   - `tests/propulsion/test_helices_pas_variable.py` et `test_machine.py` : les tests d'origine sont rétablis (limiteur borne la puissance ; 70 % en arrière ; poussée au levier 100 % ; montée en charge, régime tenu). Mes 4 tests sont retirés, ainsi que l'en-tête et l'import modifiés.
   - Les originaux ont été reconstitués à partir du texte lu avant la tâche : mes copies de sauvegarde avaient été effacées au nettoyage.
2. **Vérifications**
   - `pytest tests/propulsion -q -m "not lent"` : 304 réussis.
   - `pytest tests -q -m "not lent"` : 2 280 réussis, 4 échecs attendus.
   - Banc E-Flexer `--essais modes` (E4-10 en navire libre, puis modes et point fixe, `%TEMP%\banc_retour`) : valeurs identiques à `%TEMP%\banc_apres`.
     - E4-10 : pas −0,707 au plus à 59,6 s, pas nul en 14,1 s, régime de 98,2 à 103,2 %, avant toute 23,06 nœuds ;
     - point fixe : pas 0,656 dans les deux modes, régime 100,0 % ;
     - combinateur : 70,00 / 69,15 / 99,98 % ;
     - giration à 22,4 nœuds : 99,6 %.
   - Le seul NON CONFORME est celui d'avant la tâche : E4-10 butée à butée non atteinte (pas final −0,668).
3. Rien de commité. Les relevés « sans limiteur » restent dans `%TEMP%\banc_pas` et `%TEMP%\banc_pas_avant` pour le jour où un relevé de bord permettra de trancher (sections 4 à 6 ci-dessus).

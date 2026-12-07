Rapport — pas en mode manœuvre à la vitesse hydraulique seule (agent propulsion, 12/11/2026)

1. **Fichiers** (`D:\CLAUDE_CODE\_SIMU\Pytheas\`)
   - `pytheas/serveur/physique/machine.py` :
     - `MachinePasVariableDynamique.derivees` : `if urgence or v["mode"] == MODE_MANOEUVRE:` donne montée = descente = vitesse hydraulique. Le programme normal et la décharge restent réservés au mode combiné, hors urgence.
     - Le limiteur de charge borne la consigne comme avant, borne de position inchangée.
     - En-tête du module et commentaire de la branche mis à jour (règle par mode, changement de mode).
   - `navires/ferry_eflexer/navire.toml` : commentaire du programme de pas. Il précise « mode combiné » et ajoute « Mode manœuvre : vitesse hydraulique seule dans les deux sens (décision ETDEL, § 5.4) ».
     - Aucune valeur touchée.
     - Les quatre fiches estimées « bi » n'ont pas de commentaire propre sur ce programme (elles renvoient aux tables de l'E-Flexer) : inchangées.
   - `tests/propulsion/test_machine.py` :
     - nouveaux tests :
       - `test_mode_manoeuvre_vitesse_hydraulique_dans_les_deux_sens` : levier +100 → −100 → +100 %, au point fixe ;
       - `test_mode_combine_programme_de_pas_inchange` : urgence à la vitesse hydraulique, puis retour par décharge en arrière et programme 50 %/8 s en avant ;
       - `test_changement_de_mode_pendant_la_course_sans_a_coup` ;
     - aide `vitesse_hydraulique()` ajoutée ;
     - `test_decharge_en_15_s_au_moins` et `test_urgence_a_la_vitesse_hydraulique` passés en mode combiné : ils utilisaient sans le dire le mode par défaut, qui est le mode manœuvre ;
     - `test_survitesse_le_pas_suit_son_automate_seul` attend maintenant la pente hydraulique, puisqu'il tourne en mode manœuvre.
   - Le travail des autres tâches (pilote, banc E4-10, serveur, `rejouer.py`, `[pilote]` des fiches) n'est pas touché.

2. **Choix faits sans pouvoir demander**
   - **Changement de mode pendant une course.** La vitesse du pas est choisie dans `derivees` d'après le mode lu dans les ordres du pas.
     - Le nouvel ordre de mode s'applique au début d'un pas de calcul (§ 4.8). La règle du nouveau mode vaut donc dès ce pas, pour les quatre évaluations RK4.
     - Le pas est un actionneur intégré : il reste continu. Seule sa pente change.
     - Aucun état discret n'est ajouté, et rien ne fait le lien entre les deux modes.
   - **L'urgence reste détectée en mode manœuvre.** Elle ne change plus rien au pas (déjà à la vitesse hydraulique), mais garde la pente d'urgence du programme de charge (`pente_charge`), comme avant. Le programme de charge (enveloppe de puissance) n'est pas un programme de pas : la tâche ne le vise pas, il est inchangé.
   - **Rejeu au bit près des sessions antérieures : pas utile, rien ajouté.**
     - Les sessions E-Flexer sur disque (`enregistrements\sessions`) sont toutes de la 0.24.0. Elles sont déjà déclarées non rejouables au bit près par la 0.25.0 (coque à basse vitesse refaite, CHANGELOG), et leurs zones (Calais, Le Havre maquette) sont retirées de `monde\`.
     - Depuis la 0.25.0, la physique de l'E-Flexer a déjà changé dans l'arbre sans loi ancienne gardée : limiteur de charge borné à tout instant, survitesse, `helices.py`.
     - La version reste 0.25.0 : `version_avant` ne peut pas séparer une session d'avant cette tâche d'une session d'après.
     - `rejouer.py` est hors de mon périmètre.

3. **Vérification** (depuis `D:\CLAUDE_CODE\_SIMU\Pytheas`)
   - Tests :
     - `.venv\Scripts\python.exe -m pytest tests/propulsion -q` : 311 réussis ;
     - `pytest tests/hydro tests/noyau tests/banc tests/serveur/test_sessions.py tests/navires -q` : 1433 réussis, 4 en échec attendu (marqués xfail). Ces dossiers couvrent la physique, le banc, le déterminisme et le rejeu (sessions).
   - Essai en mémoire, E-Flexer, point fixe, levier ±100 % :
     - mode manœuvre : pente du pas de 0,0702 /s (0,08 P/D/s) dans les deux sens ;
     - mode combiné : 0,0702 en urgence vers l'arrière, 1/15 /s de −1 à 0, puis 0,0625 /s (programme 50 % en 8 s) au-dessus de 0.
     - Les deux pentes du mode combiné, rapportées à P_D_max = 1,1399, donnent 0,076 et 0,071 P/D/s : ce sont les deux vitesses relevées par E4-10 au § 4 du journal `banc_e4_10_deux_sens`. La cause est donc établie : en mode manœuvre, le retour vers l'avant suivait la décharge puis le programme normal.
   - Banc complet de tous les navires d'un coup :
     - commande : `.venv\Scripts\python.exe -m pytheas.banc_essais --complet --rapport --sortie %TEMP%\banc_pas_manoeuvre` ;
     - résultat : code 1, 250 essais, 1584 mesures, 842 conformes, 10 écarts consignés, 5 NON CONFORMES, en 1 h 51 min.
   - **Comparaison ligne à ligne.**
     - Les références de la tâche (`%TEMP%\banc_e4_10`, `%TEMP%\banc_apres`) précèdent les changements des tâches voisines (seuil 0,98, pilote). Les autres navires n'y figurent que par la spirale.
     - J'ai donc lancé en même temps, en guise de référence stricte, le même banc complet sur une copie de l'arbre actuel où seule ma ligne était retirée (`%TEMP%\banc_pas_manoeuvre_base`) : 841 conformes, 6 NON CONFORMES.
     - Différences, durées de calcul et coût du pas exceptés : seulement les lignes E4-10 de l'E-Flexer ci-dessous.
     - Aucune autre ligne ne bouge sur aucun navire : KVLCC2, arrêts d'urgence E4-15 de tous les navires, navires à pas variable estimés « bi » (Barfleur, Côte d'Opale, Pride of Kent, Coraggio).

   | E-Flexer, E4-10 | Avant (base) | Après |
   |---|---|---|
   | vitesse du pas hors limiteur, avant → arrière | 0,0792 à 0,0800 P/D/s | 0,0800 à 0,0800 P/D/s |
   | vitesse du pas hors limiteur, arrière → avant | 0,0712 à 0,0768 P/D/s, NON CONFORME | 0,0800 à 0,0800 P/D/s, conforme |
   | pas nul, avant → arrière / arrière → avant | 14,1 s / 15,0 s | 14,1 s / 14,3 s |
   | pas ≥ 0,980 en valeur absolue, arrière → avant | 517,1 s | 516,0 s |
   | régime de ligne arrière → avant, min / max | 98,3 / 103,1 % | 98,1 / 103,2 % |
   | mode manœuvre, pas 0 → 1 : écart de régime maximal | 0,8 % | 0,9 % |
   | « décharge normale », butée avant → pas nul | 15,9 s | 15,2 s (voir 4) |

   - Rapports laissés pour relecture : `%TEMP%\banc_pas_manoeuvre\rapport_complet.md` et `%TEMP%\banc_pas_manoeuvre_base\rapport_complet.md`. Copie de travail de la base effacée.

4. **Critères qui sortent ou à revoir** (rien touché ; banc : agent validation)
   - **E-Flexer, E4-10, « symétrie : pas ≥ 0,980 en valeur absolue » : NON CONFORME** (516,0 s contre 312,0 s, ±10 %). C'était déjà le cas avant ma tâche (517,1 s).
     - Ce n'est pas la vitesse du pas, désormais identique dans les deux sens. C'est le limiteur de charge : il ne laisse le pas avant atteindre 0,98 qu'une fois le navire assez lancé, et la vitesse ne s'établit pas de même en avant et en arrière.
     - Constat déjà fait au § 5 du journal `banc_e4_10_deux_sens`.
   - **E-Flexer, E4-10 modes, « décharge normale » :**
     - l'essai (`eflexer_avant_toute`) ne donne pas d'ordre de mode : il tourne donc dans le mode par défaut, le mode manœuvre ;
     - il mesure maintenant la vitesse hydraulique (15,2 s), et non la décharge de 15 s ;
     - il reste conforme grâce à la tolérance de −10 % (≥ 13,5 s), mais il ne mesure plus ce que dit son intitulé ;
     - à passer en mode combiné (`mode` = 0) par l'agent validation.
   - Les 4 autres NON CONFORMES (ferry d'Hiroshima maquette) sont inchangés et sans lien avec cette tâche.

5. **Hors de mon périmètre**
   - Agent validation : ordre de mode combiné dans l'essai de décharge normale (point 4).
   - Agent principal : § 5.4 déjà conforme au code (« En mode manœuvre, vitesse hydraulique seule dans les deux sens ») ; la ligne « Pas en mode manœuvre » des À faire 0.26.0 est faite côté propulsion. La règle du changement de mode (point 2) est à écrire au § 5.4 si elle est retenue.

6. **Doutes**
   - La base de comparaison est l'arbre de ce jour, figé au lancement. Une tâche voisine qui aurait modifié un fichier pendant les 1 h 51 min du banc aurait touché le seul banc « après ». Les différences observées se limitent pourtant aux lignes attendues.
   - `tests/` reste ignoré par git, comme avant. Aucun commit.

Références — documents utilisés :
- `docs/10_physique.md` § 5.4 (pas variable, limiteur de charge, `pas_variable_dynamique`) et § 5.13 (E4-10) ; `docs/00_cadre.md` § 4.5 et § 4.8 ;
- `.claude/taches/pas_manoeuvre_hydraulique.md`, `.claude/taches/brief_corrections.md`, `.claude/taches/journal/banc_e4_10_deux_sens.md` (§ 4 et 5) ;
- `CHANGELOG.md` (0.25.0, sessions non rejouables au bit près).

Documents utiles :
- `docs/recherches/j4_arriere_basse_vitesse.md` (programmes de pas, urgence W46F) ;
- `docs/recherches/eflexer_pas_symetrique.md`.

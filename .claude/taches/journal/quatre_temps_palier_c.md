<!-- ETDEL © 2026 — compte rendu : quatre-temps, premier palier, vérifications (partie c, agent validation) -->
# Quatre-temps, premier palier : vérifications (partie c)

Copie `chantiers\palier`, `chantier/palier`, tête 3b25004 (correction de la machine) sur dde2523 (critère E4-18) ; `pytheas.__file__` vérifié dans la copie. Aucun fichier de code ni de fiche modifié. Banc complet et pytest non lancés (consigne). Rapport et tracés : `chantiers\palier\enregistrements\rapports\palier_c\` (`--essais machine modes --rapport --tracer`, cinq navires, 10 min 07 s). E4-10 n'existe que pour le ferry_eflexer (essais « modes » et « lignes » de `essais_j4.py`) ; les quatre autres n'ont que E4-18.

## 1. Critères E4-18 et E4-10 (palier_c) contre main du 27/11 et palier_b

Colonnes : valeur (borne) verdict. Toutes les valeurs de main et de palier_b sont conformes sauf indication ; « — » : critère absent de main (ajouté par dde2523).

E4-18, montée de l'enveloppe, points 1 → 2 (35 → 48 %, 15,5 s ±10 %) : barfleur 16,4 s ; cote_d_opale 16,4 s ; eflexer 16,4 s ; pride_of_kent 16,3 s ; coraggio 16,3 s. Tous conformes ; main 16,3–16,4 s.
E4-18, points 2 → 5 (60 → 90 %, 112,5 s ±10 %) : 108,1 s pour les cinq, conformes ; main 108,1 s.
**E4-18, ordre au Stop → puissance ≥ 50 % (50,0 s ±10 %, soit 45–55 s)** : barfleur 54,3 s ; cote_d_opale 52,3 s ; eflexer 52,3 s ; pride_of_kent 54,9 s ; coraggio 53,2 s. Tous conformes ; palier_b : 35,1 / 33,1 / 33,1 / 35,6 / 33,6 s, tous NON CONFORMES ; main : critère absent.
E4-18, recul du pas, navire libre (≤ 0,01) : 0,0019 / 0,0011 / 0,0011 / 0,0020 / 0,0018 ; conformes (main 0,0030–0,0035).
E4-18, descente normale, pas 0,90 → 0,10 (24,0 s ±10 %) : 24,0 s pour les cinq ; conformes (identique à main).
E4-18, urgence, enveloppe 1 → 5 (borne propre à chaque navire) : barfleur 7,0 s (6,9) ; cote_d_opale 12,6 s (12,6) ; eflexer 12,6 s (12,6) ; pride_of_kent 7,2 s (7,1) ; coraggio 11,7 s (11,6) ; tous conformes, identiques à main.
Relevés sans critère qui bougent (effet attendu du départ de l'enveloppe à la charge réelle) : enveloppe au Stop 0,069 / 0,085 / 0,085 / 0,064 / 0,078 (main 0,249 / 0,265 / 0,265 / 0,244 / 0,258) ; pas du navire libre à 5 s de 0,312 à 0,125–0,140 ; vitesse du navire libre à 60 s, 4,6–5,8 nœuds (main 5,8–7,3) ; 95 % de la poussée navire tenu, 201–205 s (main 182–186 s).

E4-10 (ferry_eflexer seul), seule différence de verdict :
- **« combinateur, En avant toute : régime en fin de palier » : 98,11 % (≥ 99 %, sans source, borne du banc) NON CONFORME** ; main : 100,00 % conforme. Seul critère de tout le lot dont le verdict change dans le sens défavorable ; synthèse du rapport : 27 conformes, 1 NON CONFORME, 0 écart consigné.
- « combinateur : régime minimal transitoire » : 69,78 % (≥ 69 %) conforme ; main 69,16 %.
- Les autres critères d'E4-10 (point fixe, régime en fin de palier minimal 70,00 %, mode manœuvre, décharge 30,4 s ≥ 30 s −10 %, giration 35° à 22,4 nœuds 99,6 % ≥ 98 %, avant ⇄ arrière) ont le verdict de main.

Changements de verdict, au total : 5 NON CONFORMES (palier_b) → conformes (« ordre au Stop → ≥ 50 % », un par navire) ; 1 conforme → NON CONFORME (E4-10 combinateur, En avant toute, eflexer). Aucun autre.

Cause relevée pour le NON CONFORME (script scratchpad, même séquence que le banc : paliers de levier de 90 s à l'arrêt, navire tenu) : l'enveloppe part de 0,085 au lieu de 0,265, pente MaK inchangée ; au levier 1,0 (palier 4, 180–270 s), régime 82,7 % au début, 98,11 % à la fin du palier (0,948 d'enveloppe, 100,00 % avant : enveloppe de 0,996 à la fin du palier). Le palier de 90 s (ESTIME du banc) est trop court pour la montée complète depuis la charge réelle ; le critère de 99 % ne suit pas. Rien n'a été réglé.

## 2. Effet de bord : giration 35° avec levier fixe, 3b25004 contre 176a7cc (worktree temporaire, retiré)

Ferry_eflexer, mode combiné, établi, puis barre 35° à t = 100 s, 500 s de simulation, modèle dynamique (séquence de l'E4-10 « giration »). Mesures : régime de ligne minimal, chute avant la giration, temps `limite_charge` vrai après l'ordre.
- Banc : levier 0,942, 22,4 nœuds, 300 s : chute 0,36 point (régime min 99,64 %), temps sous limite 364,4 s dans les deux versions ; pas min 0,7648 ; enveloppe min 0,871.
- Levier 1,0, 0,85 et 0,942 établis 1500 s : régime min 99,98 % / 99,92 % / 99,98 %, temps sous limite 400,2 / 360,4 / 400,2 s dans les deux versions.
- Levier 0,6 et 0,75 établis : régime min 99,88 % et 99,79 % ; temps sous limite 0,0 s ; identiques.
- Levier abaissé de 1,0 à 0,6 ou 0,75 puis giration à 60 s ou 150 s (enveloppe retombée de 0,71 à 0,52 sans demande) : régime min 99,92 / 99,85 / 99,87 / 99,73 % ; temps sous limite 0,0 s ; pas min = levier ; charge max 0,607 / 0,594 / 0,943 / 0,939.
Les sorties imprimées (quatre décimales) sont **identiques** entre 3b25004 et 176a7cc dans tous les cas : aucun écart notable. Le levier tenu maintient la demande, la loi d'avant s'applique, l'enveloppe ne descend pas sous la charge. Limite : les cas où le poids de demande est strictement nul pendant la giration (levier exactement au pas réel et régime visé atteint) ne sont pas distingués ici ; leur résultat est identique aux chiffres ci-dessus.

## 3. Rejeu au bit près
Sessions de `Pytheas\enregistrements\sessions`, copiées dans le scratchpad (aucune écriture dans le dossier d'origine).
- `2026-11-26_072753_essai_eflexer_petits_fonds` (176a7cc-dirty, ferry_eflexer, 3 s de session, pas à 0,40 établi, aucun Stop ni montée de charge) : **IDENTIQUE au bit près**, 4 lignes (code 0). Rejeu peu probant pour la machine.
- Aucune autre session de main avec un navire à quatre-temps en montée de charge ; les sessions du 18 et du 21/11 sont d'un autre code (45a7d8f, a9fc7b7-dirty). Deux sessions courtes jouées par le vrai réseau avec 176a7cc (worktree temporaire, serveur à accélération 10, ordres par client « tout_en_un » : Stop combiné 30 s, +1 40 s, barre 35° 30 s, barre 0 et levier −0,5 20 s ; ferry_hiroshima : régime 0, 2, 0,61 de barre, −1 tr/s) puis rejouées sur la copie (3b25004) :
  - ferry_hiroshima (sans quatre-temps) : **IDENTIQUE au bit près**, 130 lignes, 128,16 s, code 0.
  - ferry_eflexer (quatre-temps, combiné) : **ÉCART** (code 1), 126 lignes sur 131. Premier écart enregistré à la ligne du pas 250 (5,00 s), la dernière identique étant celle du pas 200 ; seule l'empreinte diffère à cette ligne. Trace fine pas à pas (rejeu 176a7cc contre rejeu 3b25004 de la même session ; celui de 176a7cc est identique à l'enregistrement) : `charge_admise_0` et `charge_admise_1` diffèrent dès le pas 205 (Stop : l'enveloppe retombe à la charge réelle, écart relatif maximal 0,61 au pas 1749, 0,284 contre 0,112) ; les grandeurs visibles ne diffèrent qu'à partir du pas 2443 (48,9 s, montée de charge après l'ordre +1) : régime, consigne, charge, pas, `u` (écart relatif maximal 2,8 %, régime 4,4 %, charge 21 %), puis position et cap (pas 2444–2447, cap 0,7 %), puis, à partir du pas 3804 (giration), roulis, `v`, `p`, `r`. Écart attendu et limité aux quatre-temps en mode combiné.
  L'outil signale en outre que l'empreinte des sources diffère (ATTENTION), comme attendu.

## Ce que je n'ai pas pu vérifier
- Banc complet (non demandé), pytest (non demandé).
- Une session réelle d'ETDEL à quatre-temps en montée de charge enregistrée avec le code de main : il n'y en a pas ; les sessions jouées l'ont été par un client scripté, accélérées dix fois (le déterminisme du pas est indépendant de l'accélération).
- La bande 50 s ±10 % de E4-18 reste « à confirmer par ETDEL » : le passage au vert (45–55 s) repose sur des points 1 et 2 ESTIMES lus sur la figure, et sur 50 supposé en secondes.
- Le critère E4-10 « 99 % » n'a pas de source : sa chute à 98,11 % tient à la durée de palier du banc (90 s), non au régime constructeur.

## Références
Documents utilisés : `.claude\taches\quatre_temps_palier.md` ; `.claude\taches\journal\quatre_temps_palier_a.md` et `_b.md` ; `Pytheas\enregistrements\rapports\banc_main_20261127\rapport_complet.md` ; `chantiers\palier\enregistrements\rapports\palier_b` et `palier_c` ; `pytheas\outils\rejouer.py` (en-tête). Documents utiles : `docs\00_cadre.md` (§ 4.5, § 4.8) ; `docs\10_physique.md` (E4-10, E4-18) ; `docs\90_organisation.md`.

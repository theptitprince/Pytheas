<!-- ETDEL © 2026 — rapport : comparaison du banc complet de main 38d4631 au banc du 27/11/2026 -->
# Banc complet main 38d4631 (29/11) contre banc du 27/11 — comparaison

Lecture seule, aucun banc relancé, aucun coefficient touché. Comparaison ligne à ligne des tableaux des deux `rapport_complet.md` (script `scratchpad\banc_cmp\cmp.py`). Même commande (18 navires, mêmes essais) ; le banc du 27/11 a tourné de ~9 h 20 à 12 h 17, donc avant les fusions du 27/11 après-midi.

## 1. Synthèse par navire (avant → après)
Identique pour 13 navires. Changent seulement : ferry_barfleur, ferry_cote_d_opale, ferry_pride_of_kent, roulier_coraggio : 94 → 95 mesures, 47 → 48 conformes ; ferry_eflexer : 24 → 25 essais, 191 → 200 mesures, 116 → 121 conformes, 75 → 79 relevés. Total 262 → 263 essais, 1941 → 1954 mesures, 1006 → 1015 conformes, 15 → 15 écarts consignés (mêmes lignes : Hiroshima maquette 6, KVLCC2 7, L7 2), 0 NON CONFORME, 920 → 924 relevés.

## 2. Mesures dont la valeur ou le verdict change (tous verdicts inchangés)
E4-18 (quatre-temps, mode combiné), valeurs avant → après :
- Stop établi, enveloppe de charge à l'ordre : Barfleur 0,249 → 0,069 ; Côte d'Opale 0,265 → 0,085 ; E-Flexer 0,265 → 0,085 ; Pride of Kent 0,244 → 0,064 ; Coraggio 0,258 → 0,078.
- Montée normale enveloppe 35 → 48 % : 16,3 → 16,4 s (Barfleur, Côte d'Opale, E-Flexer) ; Coraggio 16,4 → 16,3 s ; réf. 15,5 s ±10 %, conforme.
- Coup de fouet, recul du pas : Barfleur 0,0033 → 0,0019 ; Côte d'Opale et E-Flexer 0,0035 → 0,0011 ; Pride 0,0030 → 0,0020 ; Coraggio 0,0033 → 0,0018 (≤ 0,01, conforme).
- Pas à 5, 10, 15, 30 s : 0,312 ; 0,575 ; ~0,67-0,69 ; ~0,72-0,74 → ~0,14 ; 0,30 ; 0,47 ; 0,66-0,68 (Coraggio 0,125 ; 0,272 ; 0,424 ; 0,660) ; pas final inchangé à 0,001 près.
- Vitesse à 60 / 120 / 300 s : ex. E-Flexer 5,8 / 12,0 / 22,0 → 4,6 / 10,9 / 21,7 nœuds ; Barfleur 6,1 / 12,2 / 19,6 → 4,9 / 11,1 / 19,5 ; Pride 5,9 / 12,1 / 20,8 → 4,7 / 10,9 / 20,6 ; Coraggio 7,3 / 14,6 / 23,9 → 5,8 / 13,2 / 23,7.
- Navire tenu, instant du pas maximal : +19 à +20 s (Barfleur 114 → 134 s ; Côte d'Opale et E-Flexer 88 → 107 ; Pride 124 → 143 ; Coraggio 94 → 114) ; valeurs du pas max, final et recul identiques. 95 % de la poussée finale : ~183 → ~203 s (Barfleur 185,1 → 204,3 ; Côte d'Opale et E-Flexer 182,0 → 201,3 ; Pride 186,0 → 205,2 ; Coraggio 183,2 → 202,9).
- Charge réelle 60 → 90 % : 108,1 → 108,2 s (Côte d'Opale, E-Flexer).
E4-10 E-Flexer : combinateur, régime minimal transitoire 69,16 → 69,78 % (≥ 69 %, conforme).
Aucune autre mesure ne change (giration, zig-zag, spirale, pilote, E4-15 à E4-17, E5, empreintes, etc. : égalité exacte des chaînes). Seules les durées et le coût du pas (micro-benchmark) varient.

## 3. Origine des changements
- **+1 mesure Barfleur, Côte d'Opale, Pride of Kent, Coraggio (et E-Flexer)** : « ordre au Stop → puissance ≥ 50 % (point 2, 50 s ; bande à confirmer par ETDEL) » : 54,3 / 52,3 / 52,3 / 54,9 / 53,2 s (Barfleur / Côte d'Opale / E-Flexer / Pride / Coraggio), réf. 50 s ±10 %, conforme. Critère ajouté par la fusion 67f8303 (palier, 27/11) : « critère Stop → point 2 ». La bande reste à confirmer par ETDEL.
- **Valeurs E4-18 et E4-10 modifiées** : fusion 67f8303 (b0d561b, 3b25004, dde2523) du 27/11 : en quatre-temps combiné, l'enveloppe de charge part de la charge réelle à l'ordre (enveloppe à l'ordre ~0,26 → ~0,08, démarrage plus lent, pas 5-30 s plus bas, +19 s sur le pas maximal et les 95 %), palier d'E4-10 tiré du programme MaK. Le limiteur à grand J (0ea5270/85ac885) peut y contribuer à la marge (0,0035 → 0,0011, journal limiteur_pas : le limiteur rognait ≤ 0,0045) ; non séparable sans rejouer. Rien d'inexpliqué par ces deux fusions.
- **E-Flexer 191 → 200** : +1 (Stop → point 2) +8 (E4-19 neuf) ; 24 → 25 essais. E4-19 (0917d98, fusion bed89d5) : 4 conformes (échantillons à pas limite nul 0 sur 49 590 ; cas atteint 3 214 > 0 ; aucun pas admis, pas limite − pas réel 0,000000 sur 6 396 ; Δn max 0,00147 tr/s ≤ 0,0806) et 4 relevés (plus grand pas admis − pas limite −0,0000 ; moindre couple 3 958 ; Δ²n 0,000041 ; fin pas réel et limite 0,000, vitesses 22,4 / 15,5 / 9,0 nœuds). Cohérent avec la correction 0ea5270 (0 appel rendant 0).
- Aucun effet visible de maree_etat, alerte d'échouage, scénarios, bateau-feu, quai_fond, portes (publication ou hors banc : navires hors fond de quai).

## 4. Empreintes J1
Les trois sections « Non-régression J1 au bit près » (Hiroshima maquette cal1 et cal2, KVLCC2, L7) : « identique », « au bit près », conforme, avant et après. Le rapport n'imprime pas l'empreinte ; en plus, toutes les sections J1 (autopropulsion, girations, zig-zag, tableau) sont identiques ligne à ligne à celles du 27/11 : J1 inchangé au bit près.

## 5. Verdict
Aucun NON CONFORME (0 dans les deux rapports) ; 15 écarts consignés identiques (mêmes valeurs). Aucun changement inexpliqué : tout écart de valeur est dans E4-18 / E4-10 des navires à pas variable en mode combiné (palier 67f8303, limiteur 0ea5270 possible) ou est l'ajout de E4-19 et du critère Stop → point 2. Réserves : le banc du 27/11 précède les autres fusions du 27/11 (portes, quai_fond, defauts_instructeur), toutes sans effet visible sur les mesures ; la part du limiteur seul dans E4-18 n'est pas isolée (nécessiterait un banc avec 85ac885 retiré).

## Références
Utilisés : `enregistrements\rapports\banc_main_38d4631\rapport_complet.md`, `enregistrements\rapports\banc_main_20261127\rapport_complet.md`, `.claude\taches\journal\limiteur_pas.md`, `git log` de Pytheas (67f8303, 0ea5270, 85ac885, 0917d98, bed89d5).
Utiles : `docs/10_physique.md` § 5.4 et § 5.13, `docs/90_organisation.md` § 15.

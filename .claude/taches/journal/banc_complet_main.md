<!-- ETDEL © 2026 — compte rendu : banc complet sur main 176a7cc, points 3 à 5 (agent validation) -->
# Banc complet sur `main` (176a7cc), 27/11/2026 : écarts, changements, premier palier du quatre-temps

## Point 5 : lancement
- Copie `chantiers\portes_banc`, `main` 176a7cc, aucun changement de code. Durée **2 h 57 min 47 s** (10 667 s), code de sortie 0. Les bancs du 23/11 et du 17/11 avaient pris 2 h 19 et 2 h 26 : durées plus longues sur presque tous les navires, cause non cherchée.
- Rapport : `chantiers\portes_banc\enregistrements\rapports\banc_main_20261127\rapport_complet.md` (= `Pytheas\enregistrements\rapports\banc_main_20261127\`). Log : `chantiers\portes_banc_banc.log`. Le dossier ne contient que le rapport et des PNG (aucun JSON ni CSV).
- **262 essais, 1 941 mesures, 1 006 conformes, 15 écarts consignés, 0 non-conformité, 920 relevés.**

## Point 3 : écarts consignés (15 ; les mêmes, aux mêmes valeurs et mêmes bandes, qu'aux bancs du 17/11 et du 23/11)
| Navire | Essai | Mesuré | Référence | Bande consignée / source |
|---|---|---|---|---|
| hiroshima_maquette | E4-4 t_s (loi imposée, machine : 2 lignes) | 21,5 s | 18,7 s ±10 % | t_s +15 %, § 5.13 |
| hiroshima_maquette | E4-4 y_s/L (loi imposée, machine : 2 lignes) | 0,00 | −0,07 ±10 % | modèle symétrique à barre 0, § 5.13 |
| hiroshima_maquette | E5-5 h/d 1,5 ; 1,2 (autopropulsion 9,9 tr/s) | 0,608 ; 0,537 m/s | 0,683 ; 0,633 ±3 % | § 5.13, non chiffré |
| kvlcc2 | publiée : avance A′_D 35° tribord | 3,51 Lpp | 3,62 ±3 % (−3,1 %) | annexe A |
| kvlcc2 | publiée : D′_T 35° tribord | 3,54 Lpp | 3,71 ±3 % (−4,5 %) | annexe A |
| kvlcc2 | E4-5 course d'arrêt | 18,19 L | ≤ 15 L (MSC.137(76) § 5.2) | § 5.13 |
| kvlcc2 | E4-8 90 % de la chute 74,2 → 35,0 tr/min | 13,7 s | 6 s ±10 % | § 5.13 |
| kvlcc2 | E4-8 lancements alternés depuis 30 bar | 5/12 | 12/12 (IACS UR M61 Rev.3) | § 5.13 |
| kvlcc2 | E4-8 lancements possibles 30 → 10 bar | 5,0 | ≥ 12 (IACS UR M61 Rev.3) | § 5.13 |
| kvlcc2 | E4-8 90 → 100 % MCR | non atteint en 45 min (72,1 tr/min) | 30 min ±10 % | § 5.13 |
| kvlcc2_l7 | E4-6 avance X/L ; déviation Y/L | 4,67 ; +0,99 | 4,05 ; +0,70 (±15 %) | § 5.13 |

Aucune non-conformité, aucun écart nouveau ni disparu.

## Point 3 : ce qui a changé
**Contre le banc du 23/11** (quatre-temps MaK, `Pytheas\enregistrements\rapports\banc_quatre_temps`, chantier 101c4d0) : **rien**. Les 1 941 lignes (valeur, référence, tolérance, verdict) sont identiques ; seuls la date et les durées diffèrent. Mêmes 262 essais.

**Contre le banc du 17/11** (`banc_deux_temps`, 257 essais, 1 871 mesures ; comparaison ligne à ligne par navire, essai et grandeur) :
- **Apparu : E4-18** « Quatre-temps à pas variable : programme de charge du mode combiné, recul du pas », sur 5 navires (barfleur, cote_d_opale, eflexer, pride_of_kent, roulier_coraggio), 14 mesures chacun, tous conformes. Cinq critères à ±10 % : 35 → 48 % en 16,3 s (15,5) ; 60 → 90 % en 108,1 s (112,5) ; descente du pas 0,90 → 0,10 en 24,0 s (24,0) ; urgence 70 → 82 % en 7,0 s (6,9) sur Barfleur, 12,6 s (12,6) sur Côte d'Opale et E-Flexer ; recul du pas ≤ 0,01 (ESTIME du banc) mesuré 0,0030 à 0,0035. Source : MaK VM 43 C Project Guide – Propulsion 08.2012 § 2.4, décision d'ETDEL du 17/11/2026. Aucun navire ni essai disparu.
- **E4-10 (ferry_eflexer), 3 lignes** : décharge minimale 15,9 s → 30,4 s (borne ≥ 15 s → ≥ 30 s, MaK VM 43 C 08.2012 § 2.4 appliqué à la course du pas, ESTIME) ; combinateur en fin d'En avant toute 99,98 → 100,00 % (≥ 99 %) ; régime minimal transitoire 69,15 → 69,16 % (≥ 69 %). Conforme avant et après.
- **peche_chalutier_20m et peche_chalutier_use** (J1, E4-15, E4-16, spirales, pilote ; verdicts inchangés) : fiches réestimées des 18 et 22/11 (cause reprise du journal `quatre_temps_validation.md`, non revérifiée). 20 m : D′_T tribord 2,98 → 2,84 Lpp ; E4-15 5,20 → 6,46 L (≤ 15 L) ; marche arrière −7,33 → −7,81 nœuds. USE : D′_T 3,52 → 3,40 Lpp ; E4-15 4,39 → 4,82 L ; marche arrière −7,48 → −8,20 nœuds ; pilote : mêmes verdicts (< 2°, < 120 s), valeurs un peu autres (USE, +90° avec vent : 1,88° et 72 s). La plupart des lignes J1 sont des relevés sans borne.
- **Tous les autres navires** (hors E-Flexer pour E4-10, et hors les cinq d'E4-18 pour cet essai) : lignes identiques au 17/11, y compris kvlcc2, kvlcc2_l7, hiroshima, conteneurs, pétroliers, transporteur K, peche_chalutier.
- Totaux : essais 257 → 262, mesures 1 871 → 1 941, conformes 981 → 1 006, relevés 875 → 920, écarts 15 → 15.

## Point 4 : premier palier du quatre-temps (temps à 50 % de puissance après l'ordre, depuis le Stop, mode combiné)
**Le banc ne le mesure pas.** E4-18 juge les pentes intérieures (35 → 48 %, 60 → 90 %), non le temps depuis l'ordre ; E4-10 ne regarde que régime et pas. Le rapport ne donne que l'enveloppe de charge à l'ordre (« Stop établi ») ; ni la puissance réelle ni l'enveloppe ne sont tracées (PNG `*_charge_libre`, `_tenu`, `_urgence` : régime et pas seulement), et le dossier ne contient aucune donnée brute.

Calcul sur l'enveloppe, d'après le rapport (pente du premier palier 0,008/s, lue sur 35 → 48 % en 16,3 s ; palier à 0,50) : t(50 %) ≈ (0,50 − départ)/0,008.
| Navire | Enveloppe à l'ordre | Enveloppe à 50 % (calcul) |
|---|---|---|
| ferry_barfleur | 0,249 | ≈ 31 s |
| ferry_cote_d_opale | 0,265 | ≈ 29 s |
| ferry_eflexer | 0,265 | ≈ 29 s |
| ferry_pride_of_kent | 0,244 | ≈ 32 s |
| roulier_coraggio | 0,258 | ≈ 30 s |

La puissance réelle suit avec un léger retard. Le relevé direct (`ctx.helices.puissance`, journal `quatre_temps_validation.md` du 23/11, même code puisque les 1 941 mesures sont identiques) est de **33 à 36 s** pour les cinq navires, contre **≈ 49 s** au tableau MaK (1 → 2 en 50 s, de 10 à 52 %) : premier palier **un tiers trop court** (−27 à −33 %). Cause : l'enveloppe part à 0,24–0,27, soit 0,18 au-dessus de la charge réelle (0,06–0,085), cause non établie (question ouverte 9 de `docs/10_physique.md`). Aucun essai ne le juge, donc aucune borne ; E4-18 est conforme malgré cet écart. Ce relevé n'a pas été rejoué ici.
D'où le tirer : tracer `puissance` et `charge_admise_0` dans `pytheas/banc_essais/quatre_temps.py` (sondes déjà relevées par `arriere.SONDES_LIMITEUR`) ; critère possible : ordre → 50 % de puissance ≈ 49 s ±10 %, à décider par ETDEL.
Les chiffres suggèrent que l'enveloppe devrait partir de la charge réelle (≈ 0,06–0,10) et non de 0,25 : le premier palier serait alors ≈ 49–50 s.
Question ouverte 10 (navire tenu) : le tracé de l'E-Flexer montre le pas montant à ≈ 0,75 vers 88 s puis redescendant à 0,656 ; relevé sans critère, inchangé.

## Non vérifié
- Le temps à 50 % de puissance : non mesuré par le banc ni rejoué ; 33–36 s tirés du journal du 23/11, 29–32 s calculés sur l'enveloppe (pente supposée constante, palier à 0,50, départ lu dans le rapport).
- La cause des changements des deux chalutiers (fiches des 18 et 22/11) et celle de l'allongement des durées : non revérifiées.
- Tableau MaK non relu à la source (PDF absent) ; ≈ 49 s repris des documents du projet.
- Aucun lancement réel du simulateur ; seuls les PNG de l'E-Flexer (libre, tenu) ont été regardés.

Références — utilisés : `chantiers\portes_banc\enregistrements\rapports\banc_main_20261127\rapport_complet.md` ; `Pytheas\enregistrements\rapports\banc_deux_temps\rapport_complet.md` (17/11) et `banc_quatre_temps\rapport_complet.md` (23/11) ; journaux `quatre_temps_validation.md`, `mak_courbe_charge.md` ; `docs/10_physique.md` § 5.13 et questions ouvertes 9 et 10 ; Caterpillar/MaK, VM 43 C Project Guide – Propulsion, 08.2012, § 2.4 (par les journaux). Utiles : `docs/00_cadre.md` ; `docs/90_organisation.md` ; `.claude\taches\banc_complet_main.md`.

<!-- ETDEL © 2026 — journal de la tâche monde_maree_angleterre (agent monde_socle, 23/11/2026) -->
# Marée du monde contre six marégraphes anglais de la Manche (`chantier/maree_angleterre`, 38f51ab puis 06f902b)
- **Source** : API Environment Agency (OGL v3, sans compte), Plymouth, Weymouth, Bournemouth, Portsmouth, Newhaven, Dover ; 26-27/10 et 03-04/11/2026 : 24 fichiers dans `sources\telechargements\ea_maregraphes_manche\`, entrée de `telecharger.py`, ligne du registre. Séries mAOD (ODN), pas de 15 min, un trou de 30 min (Bournemouth 03/11).
- **Outil** `outils/monde_socle/maree_angleterre_controle.py`. Coefficients SHOM : VE 96,5, ME 47,5. Part lente ôtée, niveaux moyens ôtés (écart moyen = zéro). Écarts = modèle − mesure, + : modèle en retard.
- **Calage par moindres carrés** (courbe entière de 24 h 50 du Havre embouchure HAROPA, ±90 min, pas de 1 min) : VE 0 min sur le calage de la Seine (PM de Brest 3 h 35 UTC, gain 1,000, rms 10,9 cm), **SHOM +12 min** (3 h 47) ; ME −4 min (11 h 17, gain 1,08 : amplitude 8 % trop forte au Havre, rms 13 cm ; PM SHOM du 03/11 non lue).
- **Zéro** : ME −0,03 à −0,16 m ; VE −0,5 à −0,6 m partout (surcote probable, météo non vérifiée).

| Station | Rég. | PM (min) | Décalage LS (min) | Gain (modèle/mesure) | Marnage (cm / %) | PM / BM (cm) | rms (cm) |
|---|---|---|---|---|---|---|---|
| Plymouth | VE/ME | −21 / −19 | +6 / +6 | 1,003 / 1,045 | −11 (−2) / +14 (+6) | −6 +1 / +7 −7 | 6 / 8 |
| Weymouth | VE/ME | +1 / +2 | +8 / +8 | 0,962 / 0,991 | +2 (+1) / +9 (+11) | −4 −7 / −1 −10 | 11 / 9 |
| Bournemouth | VE/ME | −18 / +11 | +1 / −12 | 0,899 / 0,810 | −6 (−4) / −14 (−19) | −2 +10 / −6 +7 | 10 / 6 |
| Portsmouth | VE/ME | +33 / +22 | −5 / −6 | 1,019 / 1,089 | −18 (−4) / +18 (+8) | −5 +6 / +11 −7 | 13 / 9 |
| Newhaven | VE/ME | +10 / +5 | −6 / −4 | 1,010 / 1,048 | +3 (0) / +28 (+8) | +1 −2 / +11 −11 | 7 / 10 |
| Dover | VE/ME | +14 / +2 | −8 / −4 | 1,099 / 1,095 | +58 (+10) / +52 (+15) | +29 −29 / +24 −17 | 22 / 18 |
- **Après phase par moindres carrés** : aucun décalage au-delà de 15 min (12 min au plus, Bournemouth ME). Les écarts de PM de 18 à 33 min (Plymouth, Portsmouth, Bournemouth) viennent de la forme du plein (sommet plat, PM double), pas de la phase. Au-delà de 10 % d'amplitude : Bournemouth ME (−19 %) et VE (−10 %), Dover (+10 % en gain, +10 à +15 % en marnage de PM à BM, rms 18 à 22 cm : le modèle est trop haut à la PM et trop bas à la BM) ; Portsmouth ME (+9 %, marnage +8 %) à la limite.
- **Causes proposées, non corrigées** : maille de 1 500 m et ports en rade ou estuaire (Plymouth, Portsmouth, Bournemouth) ; produit Copernicus trop ample au détroit (Dover) ; marnage de Bournemouth de 0,7 à 1,2 m, où 14 cm pèsent 19 %.
- **Images** (`captures\maree_angleterre\`) : `00_planche.png`, `01_plymouth.png` à `06_dover.png` (décalage et gain au titre).

## Références
Utilisés : la tâche ; `CLAUDE.md` ; `etude_references_maree` ; journal `monde_maree_seine` ; `maree_cours_eau.py` ; `maree/evaluation.py` ; API https://environment.data.gov.uk/flood-monitoring/doc/tidegauge ; Hub'Eau (Le Havre embouchure) ; maree.info.
Utiles : BODC UK National Tide Gauge Network (séries longues, inscription).

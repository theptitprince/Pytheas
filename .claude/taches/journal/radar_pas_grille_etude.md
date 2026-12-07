<!-- ETDEL © 2026 — étude : pas de la grille grossière du radar et cellule de résolution (agent capteurs, 23/11/2026) -->
# Radar : pas de la grille grossière contre cellule de résolution
Lecture seule. Chiffres du code (`antenne.py`, `grille.py`, `processus.py`) et du journal `radar_fenetre_fine.md`.

## Emprise finale (méthode)
`docs/30_monde.md` § 3 : région 6°30' O à 2°36' E, 48°18' N à 51°18' N. Largeur = 9,1° × 111,32 km × cos 49,8° (0,645) = 653 km ; hauteur 3° × 111,2 = 334 km ; 218 000 km² ; pas = √(S / 24 M) ≈ **95 m** (la boîte en Lambert est un peu plus grande : 95 à 100 m). Variante « Dunkerque et côte anglaise » seulement (5° O à 2°36' E, 49° à 51°18' N : 400 × 255 km, 102 000 km²) : **65 m**. Aujourd'hui 253 × 158 km : 40,8 m. Estimation, non mesurée : la boîte finale n'est pas arrêtée.

## 1. Cellule de résolution (XN24AF θ_H 0,95° ; SN36AF 1,8°)
Distance : c·τ/2 : 0,07 µs 10,5 m ; 0,15 µs 22,5 ; 0,3 µs 45 ; 0,7 µs 105 ; 1,2 µs 180. Impulsion automatique (`IMPULSION_AUTO`, ESTIME) : 3 M 0,3 µs ; 6 M 0,7 µs ; 12 et 24 M 1,2 µs. Azimut : R·θ_H.
| Échelle | Impulsion, distance | Azimut X, bord / mi-échelle | Azimut S, bord / mi-échelle |
|---|---|---|---|
| 3 M | 45 m | 92 / 46 m | 175 / 87 m |
| 6 M | 105 m | 184 / 92 m | 349 / 175 m |
| 12 M | 180 m | 369 / 184 m | 698 / 349 m |
| 24 M | 180 m | 737 / 369 m | 1 396 / 698 m |
MSC.192(79) § 5.3.2 exige seulement 40 m de discrimination en distance (à 0,75 M ou moins) et 2,5° en azimut ; le code fait mieux (0,07 µs : 10,5 m ; 0,95° : 1,65 m par 100 m). Pixel d'affichage (1 024 cases par rayon) : 5,4 m à 3 M, 43 m à 24 M, toujours sous la cellule.

## 2. Pas de 40 m et de 60 m contre la cellule
- 40 m : plus fin que la cellule dès 6 M et partout au-delà ; à 3 M, 45 m en distance : équivalent. En azimut X, 40 m = 2,4 km de distance : sous 1,3 M c'est la fenêtre fine qui sert.
- 60 m : plus fin que la cellule en distance dès 6 M (105 m) et en azimut X dès 3,6 km ; la dégradation est invisible à 6, 12 et 24 M. Au pas de 95 m : marginal entre 3 et 4 M en bande X (azimut 92 à 123 m, distance 45 m de la fenêtre à 3 M puis 105 m à 6 M), correct au-delà.
- Entre 3 M (bord de la fenêtre) et 6 M : cellule 92 à 184 m en azimut, 105 m en distance à l'échelle 6 M ; le pas de 60 à 95 m y tient. À l'échelle 3 M, le pas 60-95 m ne sert que si l'antenne est décentrée (PPI décentré) ou à plus de 3 M après la bascule.
- Ce qui se voit : un trait de côte qui bouge de 30 à 50 m d'une case à l'autre (arrondi à la case, pas de lissage), des digues et jetées de 10 à 30 m élargies à la case (`max(largeur/2, pas/2)`), qui se perdent ou se soudent entre elles (passes de 50 à 100 m), des îlots plus petits que la case. À 95 m ces défauts sont de l'ordre de la cellule X à 3 M. Limite : impulsion courte imposée à la main (0,07 µs à 6 ou 12 M) : la cellule tombe à 10,5 m et la grille est alors plus grossière en distance, visible sur les côtes.

## 3. Voies (3 octets par case : float16 + uint8 ; coût mesuré : grossière 28 s pour 24 M de cases, ~1,2 µs/case, objets et chargement compris ; fenêtre 12,7 M de cases en 4,3-4,9 s grille seule, 8-9 s avec repères)
| Voie | Cases | Mémoire en plus | Démarrage | Coût par lot |
|---|---|---|---|---|
| (a) rien : pas 65 à 95 m | 24 M | 0 (72 Mo) | 28 s (inchangé) | inchangé |
| (b) fenêtre 20 m, 6 M (côté 35,6 km, mailles du réseau) | 3,2 M | +10 Mo (+ repères ≤ 11 Mo) | +2 s, thread à part | +quelques ms (test de case) |
| (b') fenêtre 20 m, 12 M (côté 71 km) | 12,7 M | +38 Mo (+ repères) ≈ pic 700 Mo | +8 à 9 s, deuxième thread ; deux reconstructions concurrentes ralentissent les lots (~+10 ms vu à deux fenêtres) | +5 à 10 ms |
| (c) grille par tuile de niveau 9 chargée selon la portée | 9 à 12 tuiles de ~50 km à 50 m : ~1 M par tuile, ~10 M au total | 30 Mo | 10 à 15 s en tâche de fond, tuile par tuile | inchangé ; contenu fonction de la position seule (bon pour le rejeu) ; nécessite de lire les tuiles dans le processus radar |
| (d) `CASES_MAX` à 48 M (pas 46 m sur 102 000 km² ; 67 m sur 218 000) | 48 M | +72 Mo (pic ~670 Mo) | 56 s (vidéo grossière différée) | inchangé |
(d) pour garder 40 m sur toute la région : 136 M de cases, 408 Mo, ~160 s : à écarter.
`Superposee` ne gère aujourd'hui qu'une fenêtre : (b) demande de la généraliser à deux (code radar, périmètre capteurs, sans changement d'interface).

## 4. Recommandation
Accepter (a) : la grille de 65 à 95 m reste sous la cellule radar de 6 à 24 M, et la fenêtre de 5 m tient le 3 M ; à 6 M seulement si l'essai d'ETDEL montre le trait de côte flou, ajouter la fenêtre de 20 m sur 6 M (b, 3,2 M de cases, ~2 s, +10 Mo).
Écarter (d) et (b') : coût en démarrage et en mémoire pour un gain non visible ; (c) à réserver à une refonte du radar sur la pyramide (déterminisme meilleur, mais lecture des tuiles dans le processus).

## Références
Utilisés : `CLAUDE.md` ; `docs/20_instruments.md` § 6.3 ; `docs/30_monde.md` (emprise, § 3 ; pyramide, § 7.5) ; `pytheas/serveur/capteurs/radar/antenne.py` (XN24AF, SN36AF, `IMPULSIONS`, `IMPULSION_AUTO`, `impulsion_choisie`), `grille.py` (`CASES_MAX`, `PAS_MIN`), `processus.py` (fenêtre fine) ; `.claude\taches\journal\radar_fenetre_fine.md` ; Furuno FAR-2117/2127/2137S, « Specifications » ; OMI MSC.192(79), § 5.3.2 (discrimination en distance 40 m, azimut 2,5°) et § 5.10.1 ; Skolnik, *Introduction to Radar Systems*, 3e éd., 2001 (résolution en distance c·τ/2). Utiles : `docs/00_cadre.md` § 4.8.

<!-- ETDEL © 2026 — journal : temps réel ×1 au quai 41 avec vue3d ouverte, PC au repos (28/11/2026) -->
# Recette ×1 au quai 41, vue3d ouverte (Pytheas 38d4631, Phileas 21049af)

Mesure seule, rien codé. Scénario `q41_v0.toml` (F2) copié en `scratchpad\x1q41\q41.toml` ; serveur `python -m pytheas.serveur --scenario … --acceleration 1 --pause` (ports 47970/47971, enregistrements au scratchpad), puis `vue3d --passerelle --champ 75` hors écran ouverte pendant la pause, puis client Python (conning + instructeur, comme `f3\client.py`) : déclenchement du temps, `mode 1 propulseurs 7` à 5 s, `pas 0,08` à 150 s, arrêt par `arret_serveur` à 300 s.

## Avant
CPU total 6 % ; un `python` « monde » résiduel (PID 616, ~1 cœur à 100 %, 28 cœurs logiques, ~21 Go libres) ; un `blender` ~1 cœur au début de la mesure ; ce n'est pas une chaîne lourde de 9 h. Mesuré sans attendre, comme demandé. Pendant la séance un autre `python` (PID 25216, démarré 23:27) a pris ~1 cœur à la place de 616.

## Résultats
| Point | Constat | Verdict |
|---|---|---|
| Temps simulé / réel | client : 300,02 s simulées en 300,3 s d'horloge ; serveur : 300,92 s pour 355,02 s d'horloge dont ~55 s de pause (chargement du décor), 15 046 pas | passé |
| Pas | calcul moyen 1 726 µs, max 3 994 µs ; retard max 7,1 ms | passé |
| Construction et codage des états | 1 048 µs en moyenne, 3 566 µs au plus (contre 675 µs / 2,8 ms sans fenêtre en F3) | passé |
| `anomalies.jsonl` | 0 octet : aucun épisode de retard | passé |
| Chargement du décor | « chargés en 6,9 s » (tuiles par niveau 9:4, 11:20, 13:21, 15:36 ; 194 placements), en pause ; 66,7 s en F3, 3,8 s au journal retard | passé |
| Charge CPU pendant (200 échantillons de 2,4 s, `cpu.txt`) | total 13 % en moyenne, 41 % au plus (1 cœur monde/blender à ~100 % + Godot 35-50 % d'un cœur) | passé |
| Navire | e 604 549 → 604 641 (~92 m le long de la face), vitesse fond 0,10 → 1,14 m/s ; aucun figeage, aucune alerte | passé |
| Journaux | stderr serveur vide ; aucune ligne ERROR dans la sortie Godot | passé |

**Verdict : ×1 TENU au quai 41 avec vue3d ouverte**, PC presque au repos. Le retard de F3 ne se reproduit pas (cohérent avec `recette_retard_chargement.md`).

## Non vérifié
Rendu réel et scintillement ; chargement à froid ; fenêtre `tout_en_un` (le serveur refuse un client d'ordres à côté d'elle) ; PC sous chaîne lourde du monde.

## PID
Serveur 14060/6076 (fin par `arret_serveur`, absents) ; Godot 18356 + enfants 9500 et 3204 (tués `taskkill /T /F`) ; échantillonneur 15096 (tué) ; client 7812 (fin seul). Ports 47970/47971 : plus d'écoute (TIME_WAIT seulement). Les `python` 25216/26156 ne sont pas à moi.

## Références
Utilisés : `recette_x1_quai41.md`, `recette_commun.md`, `journal\recette_f3.md`, `journal\recette_retard_chargement.md`, scratchpad `f3\client.py`, `retard\cpu.ps1`. Utiles : `docs/00_cadre.md` § 4.8.

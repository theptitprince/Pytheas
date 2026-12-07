<!-- ETDEL © 2026 — rapport : recette monde final, G4 du 02/12/2026 (retard abandonné, temps réel, rejeu) -->
# Recette G4 du 02/12/2026 : points 8 et 9 (Pytheas 30db0fe, 0.29.0 ; Phileas ba394f4 ; monde E 0fc43c5735c4)

Rien codé ni commité. **PC chargé (preuve de « monde » en parallèle) : les mesures de cadence sont non valables** ; le rejeu au bit près et le point 9 valent.
Dérogation accordée par l'orchestrateur : la jonction `chantiers\recette\enregistrements` pointe vers `Pytheas\enregistrements` ; serveur lancé avec `--enregistrements <scratchpad>\g4b\enreg` (rien écrit dans `Pytheas\enregistrements`, dernière séance qui y est : 2026-11-30_082112_q41) ; rejeu par le chemin de la séance. `pytheas.__file__` dans `chantiers\recette`. Serveur `python -m pytheas.serveur --preparation q41.toml --port-tcp 47980 --port-udp 47981`, scénario q41 (E-Flexer quai 41, zone manche) ; poste instructeur réel = Godot `instructeur.tscn` hors écran (`--capture`), pilotage par un client Python « instructeur » (un seul instructeur à la fois : le poste Godot est lancé quand le client s'est déconnecté).

| Point | Verdict | Preuve |
|---|---|---|
| 9. Retard abandonné : valeur | passé | ×20 demandé, tenu ×6,7 (PC chargé) : retard noté avant pause 159,68 s (`c1.log`, AVANT_PAUSE 159,88 puis 159,68 en pause). Pause 6 s, reprise (accélération remise à ×1) : `retard` 0,013 s dès le flux suivant, `retard_abandonne` = 159,68 s, ×1 tenu ensuite (0,998 à 1,004), retard 0,01 à 0,02 s |
| 9. Étiquette au poste | passé | `captures\recette_main\mf_g4_0212_01_retard_abandonne.png` : « tenue ×1,0 » puis « retard abandonné 159,7 s » dans le bandeau haut |
| 9. Rien en cabine | passé (code) | `retard_abandonne` n'est lu que par `reseau/protocole.gd` (décodage) et `instructeur/instructeur.gd` (l. 1101-1102) |
| 9. Changement d'exercice | passé | `exercice arreter` : `etat.retard_abandonne` absent (retard 0), puis `lancer` et `declencher` : absent encore, 4 s de séance ; capture `mf_g4_0212_02_exercice_change.png` : étiquette cachée. Cause : `arreter` rebâtit `BoucleArretee` (`salle.py:851`, `retard_abandonne()` rend 0 l. 131) et `lancer` crée une `BouclePhysique` neuve (`salle.py:825`, cumul init. `boucle.py:77`) |
| 8. ×1 tenu 300 s, vue3d ouverte | passé, **PC chargé, non valable pour la cadence** | séance 195224 : 355,38 s simulées (dont 54 s avant le client), 17 769 pas ; flux : acceleration_effective 1,000 à 1,0015, retard 0,015 s à 299 s ; serveur : « 17769 pas, calcul moyen 1826 µs, max 5284 µs ; retard max 16,8 ms » pour 473 s d'horloge (pauses de lancement comprises) ; `anomalies.jsonl` 0 octet ; décor « chargé en 9,6 s » (tuiles 9:4, 11:20, 13:21, 15:36 ; 194 placements) |
| 8. Rejeu au bit près | passé | `rejouer <chemin>` : séance 195224 (ma séance, q41, 17 769 pas) IDENTIQUE, 357 lignes de trace, empreintes comprises ; séance 195045 (×20, pause, reprise, 7 371 pas) IDENTIQUE, 149 lignes |

Épisode de retard de la séance 195045 (`anomalies.jsonl`) : début pas 307 (retard 0,79 s, ×20), fin pas 4292 (à la pause), retard max 161,0 s, durée 18,0 s d'horloge ; normal, c'est la provocation du point 9.

## Défauts
Aucun. Remarque mineure : en pause le flux garde le dernier `retard` (158,97 puis 159,68 s, figé jusqu'à la reprise) ; aucune conséquence (étiquette « retard abandonné » seulement après la reprise).

## Non vérifié
Cadence et charge CPU/mémoire (PC chargé ; `cpu.ps1` ne s'est pas lancé : pas de `cpu.txt`) ; rendu 3D réel ; cabine `tout_en_un` ; chargement à froid ; avertissement Godot `balisage ANT-BCNSPP-0006 sans cote ni support à modèle` (déjà vu le 30/11) ; fuites de RID à la sortie de Godot (bruit d'arrêt).

## PID
Serveur 4240 (+ 9512) du premier montage, tués `taskkill /T /F` (poste instructeur refusé : un seul à la fois) ; client 25604 (+ 25832, 26188), tué ; second montage : serveur arrêté par `arret_serveur` (absent, ports 47980/47981 sans écoute), Godot instructeur ×3 et vue3d ×1 sortis seuls par `--quitter-apres`. Les `python` 3028, 23776 et les Godot 8788/25772 ne sont pas à moi.
Fichiers de travail : `scratchpad\g4b\` (`client.py`, `c1.log`, `c2.log`, `c3.log`, `s2.out`, `enreg\sessions\`).

## Références
Utilisés : `.claude\taches\recette_monde_final.md` (reprise du 02/12), `recette_commun.md`, `journal\boucle_abandon.md`, `journal\recette_x1_quai41.md`, `journal\clic_glisse_navires.md`, `pytheas\serveur\boucle.py`, `salle.py`, `instructeur\instructeur.gd`.
Utiles : `docs/00_cadre.md` § 4.8, `docs/50_postes.md` § 10.

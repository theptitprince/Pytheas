<!-- ETDEL © 2026 — journal de la recette G1 du monde E : monde, scénarios, quais (02/12/2026) -->
# Recette G1 : monde E, scénarios, quais (Pytheas `chantiers\recette` 30db0fe, 0.29.0)

Paquet `monde\manche\paquet.json` version **0fc43c5735c4** (identique dans `manifeste.json`). Remarque : le champ `recette` de `paquet.json` dit « NON CONFORME », alors que l'ordre de mission donne CONFORME 0/540 (à confirmer par « monde »). `pytheas.__file__` dans la copie ; `git status` de la copie vide. Ports 47950/47951 ; tous les serveurs avec `--enregistrements <scratchpad>\g1\enreg` : aucune séance dans `Pytheas\enregistrements`. PC chargé : aucune cadence mesurée. Scripts et sorties : scratchpad `g1\` (`prep.ps1`, `gen.py`, `lancer.ps1`, `client.py`, `analyse.py`, `sorties\`).

| Point | Verdict | Preuve |
|---|---|---|
| 1a Monde chargé, manifeste accepté | passé | les 13 serveurs chargent `manche` sans erreur |
| 1b Version annoncée = `paquet.json` | passé | sortie serveur : « Monde « manche » : version 0fc43c5735c4 » (`__main__.py:386-394`, `journaux.py:268-273`). Le défaut 1 du 29/11 est corrigé |
| 1c 11 scénarios en préparation | passé | 11/11, tous navires valides (`motif` vide), zones `essai` ×6, `manche` ×5. Le contrôle de lieu est fait au chargement (`salle.py:269`) |
| 2a E-Flexer joué, Joannes Couvert | passé | décollé à 48,0 s, 100 m arrière à 111,8 s, 250 m avant à 268,8 s (5,24 m/s) ; figé : jamais, aucune alerte du joué ; écrasement contre la face au plus 2,2 cm |
| 2b E-Flexer joué, quai 41 | passé | décollé à 44,4 s, 100 m arrière à 107,8 s, 120 m avant à 237,6 s ; aucun figeage le long de la face (dégagement 0,86 m après 10 s). Figé « echouage » à 262,5 s, 3,8 m/s, fond de 0 m : après ma dernière commande, le client s'étant déconnecté (même résultat que le 29/11, ma route) |
| 2c Trafic « à quai » à Joannes Couvert (appareille de quai 41) | passé | `a_quai` → `route`, 310,5 m, phase `fin`, jamais figé, aucune alerte |
| 2d Trafic « à quai » au quai 41 | passé (remarque) | `a_quai` → `route`, 110 m, phase `fin`, jamais figé ; alertes `a_terre` brèves : 22,6-28,4 s, 64,7-64,8 s, 91,0-92,7 s (même profil qu'au 29/11) |
| 2e Sondeur publié au repos | passé | publié = attendu au cm : 11,64 / 11,64 m (Joannes Couvert), 10,84 / 10,84 m (quai 41). En route : de −0,07 à 0 m ; `hsq` ≤ min(sondes) partout |

Captures : `captures\recette_main\mf_g1_jc.png`, `mf_g1_q41.png` (coque du joué et trafic).

## Défauts
Aucun nouveau. Rappel : alertes `a_terre` du trafic qui longe la face du quai 41 (hsq 10,8 m, sans figeage), dents du fond déjà notées en A1 et F2 ; l'épisode de 0,1 s à 64,7 s est absent de `anomalies.jsonl` (`journaux.py:164`).

## Non vérifié
Aucune fenêtre Godot (ordres et états par le protocole). Sondeur : `etat.sondes`, pas la sortie NMEA. Une seule marée (coefficient 95), vent nul. Scénarios seulement en préparation, sans exercice. Cadence : PC chargé.

## PID
Serveurs : 26404, 1408, 26548, 8008, 11088, 2444, 16628, 15356, 11880, 18196, 15224 (préparation) ; 25272 (jc), 24160 (q41) : tous arrêtés par `taskkill /T /F`. Ports 47950/47951 libres. Les Godot 24132 et 5532 en cours ne sont pas à moi.

## Références
Utilisés : `recette_monde_final.md`, `recette_commun.md`, journaux `recette_f1.md`, `recette_x1_quai41.md`, ancien G1. Utiles : `docs\10_physique.md` § 5.8, `docs\30_monde.md` § 7.

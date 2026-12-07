# Phileas : trafic fluide (vue 3D)

## Mesure de cadence (25/11/2026)

Versions : Pytheas 20418bf, Phileas 1923334 + sonde `_dbg_*` non commitée (`poste/passerelle_3d.gd`, copie `chantiers\trafic_fluide_phileas`). Machine de développement, Godot 4.7.2 `--headless`, rendu compatibilité.

Commandes (ports 47340/47341, exercice `essai_radar_trafic`, accélération 1, `--duree 110`, `--sans-journaux` aux passes 2 et 3) :
- Serveur : `.venv\Scripts\python.exe -m pytheas.serveur --scenario pytheas\banc_essais\scenarios\essai_radar_trafic.toml --zone essai --port-tcp 47340 --port-udp 47341 --duree 110`
- Cabine : `godot --headless --path ...\trafic_fluide_phileas -- --serveur 127.0.0.1 --port-tcp 47340 --port-udp 47341 --role <tout_en_un|vue3d> --navire propre --passerelle --mesure-ips --quitter-apres 80`
- Sans `--passerelle`, la passerelle n'est pas créée (rôle tout_en_un) : aucune ligne DBG (premier passage à blanc). Avec, `_process` tourne hors écran (`is_visible_in_tree` vrai).
- Cadence d'image : `--mesure-ips` coupe la vsync ; `Engine.max_fps=0` ; hors écran la cabine tourne à ~141 images/s (moyenne, min 100-103 sur une seconde, 11 200 images en 79,6 s), pas 60 Hz. Image dt moyen 7,2 ms, max 1,74 à 1,92 s (chargement initial dans la fenêtre).
- Fenêtre : 60 s à partir du premier message, un seul rapport par passage. Navire joué « propre » exclu de la sonde.

## Lignes DBG brutes (tout_en_un)
```
DBG fenetre=60.0s max_fps=0 vsync=1 IMAGE dt: n=8680 moy=0.00716 min=0.00018 max=1.91797
DBG ferry RX dt(s): n=600 moy=0.09990 min=0.00145 max=0.17372
DBG ferry RX dheure(s): n=600 moy=0.10000 min=0.08000 max=0.12000
DBG ferry RX dpas: n=600 moy=5.00000 min=4.00000 max=6.00000
DBG ferry RX dpos(m): n=600 moy=0.51447 min=0.40693 max=0.62676 ; dpos/(v*dheure): n=600 moy=1.00004 min=0.97382 max=1.01526 ; msgs_sans_changement=0/600 ; plus_long_intervalle_changement_recu=0.1737 s
DBG ferry AFF depl_image(m): n=8669 moy=0.03549 min=0.00000 max=0.62676 ; images_sans_deplacement=8071/8669 ; plus_long_intervalle_changement_affiche=0.1123 s
DBG chalutier RX dt(s): n=600 moy=0.09964 min=0.00144 max=0.11189
DBG chalutier RX dheure(s): n=600 moy=0.10000 min=0.08000 max=0.12000
DBG chalutier RX dpas: n=600 moy=5.00000 min=4.00000 max=6.00000
DBG chalutier RX dpos(m): n=600 moy=0.25723 min=0.21152 max=0.30509 ; dpos/(v*dheure): n=600 moy=1.00006 min=0.97382 max=1.02788 ; msgs_sans_changement=0/600 ; plus_long_intervalle_changement_recu=0.1119 s
DBG chalutier AFF depl_image(m): n=8669 moy=0.01774 min=0.00000 max=0.30509 ; images_sans_deplacement=8071/8669 ; plus_long_intervalle_changement_affiche=0.1123 s
```
vue3d : mêmes valeurs (voir tableau). Bilans cabine : etats=824 (passe à blanc, 85 s) et 776 (80 s), erreurs=0, aucun SCRIPT ERROR.

## Tableau (fenêtre 60 s, 600 messages par navire)

| Mesure | ferry (10 nd) tout_en_un / vue3d | chalutier (5 nd) tout_en_un / vue3d |
|---|---|---|
| Δt réception moy / min / max (s) | 0,0999 / 0,0015 / 0,1737 ; 0,0999 / 0,0006 / 0,1763 | 0,0996 / 0,0014 / 0,1119 ; 0,0996 / 0,0006 / 0,1109 |
| Δheure moy / min / max (s) | 0,1 / 0,08 / 0,12 (idem) | idem |
| Δpas moy / min / max | 5 / 4 / 6 (idem) | idem |
| Δposition moy / max (m) | 0,514 / 0,627 ; 0,514 / 0,627 | 0,257 / 0,305 ; 0,257 / 0,314 |
| Δpos / (v·Δheure) | 1,000 (0,974 à 1,015 ; 0,973 à 1,037) | 1,000 (0,974 à 1,028 ; 0,952 à 1,040) |
| Messages sans changement de position | 0 / 600 (idem) | 0 / 600 (idem) |
| Plus long intervalle sans changement reçu (s) | 0,174 ; 0,176 | 0,112 ; 0,111 |
| Déplacement affiché par image : max (m) | 0,627 ; 0,627 | 0,305 ; 0,314 |
| Images sans déplacement affiché | 8071 / 8669 (93 %) ; idem | idem |
| Plus long intervalle sans changement affiché (s) | 0,112 ; 0,111 | 0,112 ; 0,111 |
| Image : Δt moy / max (s) | 0,0072 / 1,92 ; 0,0071 / 1,74 | idem |

## Constat (chiffres seulement)
- Le contenu change à chaque message : 10 Hz (Δheure 0,1 s, Δpas 5), aucune répétition de position, déplacement conforme à la vitesse (rapport 1,00).
- La position affichée change au rythme des messages (≈ 10 Hz) : pas de déplacement à chaque image, 93 % des images identiques à la précédente à 141 images/s ; saut maximal par message 0,63 m (ferry) et 0,31 m (chalutier). L'application brute de `_poser_autre` (l. 2069-2075, `noeud.transform = Repere.transform_godot(...)`, sans interpolation) en est la cause directe de ce pas de 10 Hz.
- Aucun intervalle approchant 1 s dans la réception ni dans l'affichage (max 0,18 s). « Une fois par seconde » n'est pas reproduit ici : la cadence réelle est 10 Hz.

## Mesure sur la construction du 15/11/2026 (ebd9f9d / 24b2da3)

Copies détachées (`git worktree add --detach`), Pytheas ebd9f9d lancé depuis sa copie (`pytheas.__file__` vérifié dans la copie, zone `essai` et scénario `essai_radar_trafic.toml` présents), Phileas 24b2da3 réimporté, sonde `sonde_v2.patch` appliquée sans décalage (`git apply --ignore-whitespace`, 81 lignes, les seuls ajouts `_dbg_*`). Mêmes commandes, ports 47340/47341, accélération 1, `--sans-journaux`, mêmes options de cabine (toutes présentes en 24b2da3). Trois passages : tout_en_un (601 messages par navire), vue3d lancé après le premier alors que le serveur finissait (fenêtre tronquée à 366 messages, donnée gardée pour mémoire), vue3d refait seul (600 messages).

| Mesure | ferry tout_en_un / vue3d | chalutier tout_en_un / vue3d |
|---|---|---|
| Δt réception moy / min / max (s) | 0,0998 / 0,0096 / 0,1172 ; 0,0999 / 0,0376 / 0,1116 | 0,0997 / 0,0096 / 0,1171 ; 0,0998 / 0,0304 / 0,1117 |
| Δheure moy / min / max (s) | 0,1 / 0,08 / 0,12 (idem) | idem |
| Δpas moy / min / max | 5 / 4 / 6 (idem) | idem |
| Δposition moy / max (m) | 0,514 / 0,626 ; 0,514 / 0,627 | 0,257 / 0,314 ; 0,257 / 0,314 |
| Δpos / (v·Δheure) | 1,000 (0,974 à 1,014 ; 0,973 à 1,037) | 1,000 (0,974 à 1,017 ; 0,949 à 1,040) |
| Messages sans changement de position | 0 / 601 ; 0 / 600 | 0 / 601 ; 0 / 600 |
| Plus long intervalle sans changement reçu (s) | 0,117 ; 0,112 | 0,117 ; 0,112 |
| Déplacement affiché par image : max (m) | 0,626 ; 0,627 | 0,314 ; 0,314 |
| Images sans déplacement affiché | 8085 / 8685 (93 %) ; 8075 / 8674 (93 %) | idem |
| Plus long intervalle sans changement affiché (s) | 0,117 ; 0,112 | 0,117 ; 0,112 |
| Image : Δt moy / max (s) | 0,0072 / 1,97 ; 0,0072 / 2,24 | idem |

Constat : mêmes chiffres que sur main (20418bf / 1923334) : 10 Hz en messages et en contenu, aucun message répété, aucun intervalle voisin de 1 s (max 0,12 s en réception et en affichage), saut affiché 0,63 m (ferry) et 0,31 m (chalutier) par message. « Une fois par seconde » n'est pas reproduit sur la construction du 15/11/2026 dans ces conditions (hors écran, ~140 images/s, exercice `essai`). Bilans cabine : erreurs=0 aux trois passages, aucun SCRIPT ERROR. Les diffs de code entre les deux versions n'ont pas été cherchés, le défaut n'apparaissant pas.

## Correction vue 3D (25/11/2026)

Changement : `poste/passerelle_3d.gd` (un `Interpolateur` par navire de trafic, gardé en méta du nœud avec le dernier état : il meurt avec le nœud, aucun endroit de retrait à traiter ; pose interpolée appliquée à chaque image par `_poser_trafic`, avant la sortie anticipée de `_process` seulement si visible ; pose recalée par l'horloge, donc correcte au retour à la visibilité ; sillages du trafic sur la pose et l'heure affichées) et une ligne de `poste/poste.gd` (période des états transmise à la passerelle, même valeur que le navire joué). `interpolateur.gd` inchangé. Mêmes conditions que la mesure précédente, ports 47342 et 47343, un serveur neuf par passe, sonde retirée avant commit.

| Mesure (60 s) | Avant ferry 10 nd | Après ferry (tout_en_un / vue3d) | Avant chalutier 5 nd | Après chalutier |
|---|---|---|---|---|
| Déplacement affiché max entre deux images (m) | 0,627 | 0,125 / 0,110 | 0,305 | 0,0625 / 0,047 |
| Déplacement affiché moyen par image (m) | 0,0355 | 0,0357 / 0,0357 | 0,0177 | 0,0181 / 0,0182 |
| Images sans déplacement | 93 % (8071/8669) | 0,05 % (4/8665 ; 5/8660) | 93 % | 0,05 % (4/8665 ; 5/8660) |
| Plus long intervalle sans changement affiché (s) | 0,112 | 0,024 / 0,021 | 0,112 | 0,024 / 0,021 |
| Écart affiché/reçu (m) moy / max | | 0,538 / 0,846 ; 0,534 / 0,986 | | 0,269 / 0,423 ; 0,267 / 0,487 |
| Écart affiché/reçu en s (écart ÷ v) moy / min / max | | 0,105 / 0,037 / 0,164 ; 0,104 / 0,037 / 0,192 | | 0,105 / 0,039 / 0,164 ; 0,104 / 0,039 / 0,189 |

- Réception inchangée : 10 Hz (Δheure 0,1 s). Images à ~141/s (Δt moyen 7,2 ms).
- Écart affiché/reçu : mesuré entre la position affichée et le dernier état reçu (donc retard d'interpolation 0,15 s moins l'âge du dernier message, 0 à 0,1 s) ; il oscille entre 0,04 et 0,19 s de route, moyenne 0,105 s, sans croissance sur 60 s.
- Les sauts maxima (0,125 m au ferry) viennent des rares images longues (jusqu'à 24 ms), pas de l'interpolation ; la moyenne (0,0357 m) est v ÷ ips.
- Contrôle final : cabine hors écran sans « SCRIPT ERROR », erreurs=0 (177 états en 20 s).

## Mesure sous charge, monde manche (25/11/2026)

Versions : Phileas 1923334 (copie détachée dans le scratchpad `charge\phileas_main`, retirée) + sonde `sonde_v2.patch` ; Pytheas 20418bf, monde `Pytheas\monde\manche` (lecture seule). Hors écran (`--headless`, compatibilité), accélération 1, `--sans-journaux`, ports 47344 (TCP), 47345 (UDP), 47346 (vidéo radar).
Scénario temporaire : `scratchpad\charge\charge_manche_trafic.toml` (zone `manche`, navire joué : position, cap et marée de `manche_eflexer_maquette.toml` ; quatre navires de trafic en route à 6-12 nd au NO du Havre, lat 49,50-49,62, lon -0,15 à 0,04 : `ferry`, `chalutier`, `porteur`, `roulier`). Positions de trafic ESTIME (eau libre à l'Ouest de la Hève, aucune sonde vérifiée dans le monde).
Commandes (script `charge\passe.ps1`, `-Ecdis 0|1 -Radar 0|1`) :
- Serveur : `.venv\Scripts\python.exe -m pytheas.serveur --scenario <scénario> --port-tcp 47344 --port-udp 47345 --duree 120 --sans-journaux`
- vue3d : `godot --headless --path <copie> -- --serveur 127.0.0.1 --port-tcp 47344 --port-udp 47345 --navire propre --role vue3d --passerelle --mesure-ips --quitter-apres 80`
- ECDIS : même ligne avec `--application ecdis --role ecdis --quitter-apres 85`
- Radar : même ligne avec `--application radar --role radar --port-radar 47346 --radar-essai emission=1 --quitter-apres 85` (le serveur lance son processus radar à la demande de la fenêtre).

| Mesure (fenêtre 60 s, vue3d) | A : vue3d seule | B : vue3d + ECDIS + radar |
|---|---|---|
| Messages par navire | 605 | 602 |
| Δt réception moy / max (s) | 0,0988-0,0991 / 2,081 | 0,0994-0,0996 / 1,038 |
| Intervalles Δt > 0,5 s (par navire) | non relevé (le max, 2,08 s, est commun aux 4 navires) | idem (max 1,04 s commun) |
| Δheure moy / max (s) | 0,1001 / 0,14 | 0,1003 / 0,18 |
| Δpas moy / max | 5,005 / 7 | 5,017 / 9 |
| Messages sans changement de position | 0 | 0 |
| Plus long intervalle sans changement reçu (s) | 2,081 | 1,038 |
| Plus long intervalle sans changement affiché (s) | 2,095 | 1,053 |
| Image : Δt moy / max (s) | 0,0081 / 2,095 | 0,0074 / 1,053 |
| Images/s (bilan cabine, 79,5 s) | 117,0 (t=50 s : 116, t=60 s : 95, t=70 s : 88) | 136,1 (126 à 145) |
| Serveur : états publiés / sautés | 1200 / 0 | 1202 / 0 |
| Serveur : pas, calcul moy / max, retard max | 5999 ; 4,81 ms / 38,3 ms ; 20,0 ms | 5999 ; 4,52 ms / 21,0 ms ; 20,0 ms |
| Serveur : état construit et codé moy / max | 4,24 ms / 43,2 ms | 4,60 ms / 40,5 ms |
| CPU serveur (processus python, 50 s) | 50,6 % d'un cœur | 50,7 % d'un cœur |

- Le maximum de Δt de réception (2,081 s en A, 1,038 s en B) est identique pour les quatre navires et égal, à 0,014 s près, au Δt d'image maximal de la cabine (2,095 s ; 1,053 s) : les messages arrivés pendant l'arrêt de la boucle d'images de la cabine sont lus d'un coup (Δt min 0,0007 s). Le serveur publie 1200 états en 120 s sans état sauté. Le journal de la cabine A indique « décor : tuiles affichées ... chargés en 10,9 s » dans la même fenêtre ; l'instant de l'arrêt dans la fenêtre n'est pas relevé.
- Hors ces arrêts, Δheure moyen 0,100 s (10 Hz), aucun message répété.
- Radar (serveur, B) : 848 instantanés déposés, 160 jetés (file pleine), 622 lots, calcul moyen 44,6 ms par lot (1040,4 ms au plus), 66 instantanés sautés ; grille 4222x5685 au pas de 61,4 m en 19,71 s ; fenêtre fine : 2 construites (13,7 s au plus), pendant ces constructions 17 instantanés sautés. Cabine radar : 54 230 rayons reçus, 0 datagramme écarté.
- CPU : seul le processus python de calcul du serveur a été relevé de façon exploitable ; les mesures des processus godot sont 0,0 % (PID du lanceur cmd, non du moteur), donc inutilisables.
- ECDIS (B) : le processus a planté (« Program crashed with signal 11 », `B_ecdis.err`), session coupée par « ConnectionResetError » à 16,8 s, avant la fin de la fenêtre ; la passe B a donc tourné avec vue3d et radar, l'ECDIS seulement ses 16 premières secondes. Cause non cherchée.
- Aucun « SCRIPT ERROR » ; bilans cabine erreurs=0 (vue3d : 794 et 793 états).
- Fichiers bruts : `scratchpad\charge\{A,B}_{srv,vue,ecdis,radar}.{out,err}`, `{A,B}_cpu.txt`.

## Coût par image (25/11/2026)

Versions : AVANT = Phileas 1923334 (main), APRÈS = e2fed40 ; copies détachées dans le scratchpad `cout\avant` et `cout\apres` (retirées), importées par `godot --headless --path <copie> --import`. Pytheas 20418bf. Sonde `_dbg_*` identique dans les deux copies, jamais commitée (`poste/passerelle_3d.gd` : `_process` enveloppé par un chronomètre, `_poser_trafic` chronométré en APRÈS, corps de la boucle des autres navires de `recevoir_etat` chronométré dans les deux versions). Fenêtre : 60 s, commençant 15 s après le premier message de trafic. Hors écran, rendu compatibilité, machine de développement, zone `essai`, accélération 1, un serveur neuf par passe.

Commandes (cabine : exécutable `Godot_v4.7.2-stable_win64_console.exe`, PID du moteur lui-même) :
- Serveur : `.venv\Scripts\python.exe -m pytheas.serveur --sans-journaux --zone essai --scenario <scénario> --port-tcp 47344 --port-udp 47345 --duree 120`
- Cabine : `godot --headless --path <copie> -- --serveur 127.0.0.1 --port-tcp 47344 --port-udp 47345 --role vue3d --navire propre --mesure-ips --quitter-apres 90`
- Scénarios : 4 navires, `essai_radar_manoeuvre_cibles.toml` ; 20 navires, `cout\trafic20.toml` (scratchpad, temporaire : joué `propre` ferry_eflexer à 12 nd au 000, 20 navires `ferry_barfleur`, `ferry_cote_d_opale`, `peche_chalutier`, `roulier_coraggio`, `petrolier_panamax` à 5-15 nd, distance 1,0 à 2,9 M au nord du joué sur un demi-cercle, cap tangent, graine du tirage des vitesses 20261125 ; positions ESTIME, un premier tracé tombait hors de l'emprise de la zone et a été refait).

| Passe (60 s) | AVANT 4 | APRÈS 4 | AVANT 20 | APRÈS 20 |
|---|---|---|---|---|
| Images/s (cabine hors écran) | 144,8 | 144,9 | 121,2 | 110,2 |
| `_process` complet, moy / p95 / max (ms) | 2,212 / 4,559 / 7,849 | 2,468 / 4,841 / 7,863 | 6,746 / 12,582 / 24,199 | 7,712 / 14,977 / 22,199 |
| `_poser_trafic` par image, moy / p95 / max (ms) | 0 | 0,076 / 0,116 / 1,470 | 0 | 0,275 / 0,470 / 1,299 |
| Trafic dans `_process` en part de `_process` moyen | 0 | 3,1 % | 0 | 3,6 % |
| Trafic dans `_process`, somme par seconde (ms/s) | 0 | 11,0 | 0 | 30,3 |
| Trafic dans `recevoir_etat` (10 Hz ; AVANT : sillages compris), somme par seconde (ms/s) | 0,538 | 0,518 | 2,401 | 2,392 |
| Trafic total, ms par seconde | 0,54 | 11,5 | 2,40 | 32,7 |
| Surcoût APRÈS − AVANT, ms par seconde | | +11,0 | | +30,3 |

Bilans cabine : erreurs=0 aux quatre passes ; aucun « SCRIPT ERROR » dans les sorties.

- Le coût propre du trafic passe de 0,5 à 11,5 ms/s (4 navires) et de 2,4 à 32,7 ms/s (20 navires), soit 0,076 ms et 0,275 ms par image en APRÈS, environ 3 à 4 % du temps de `_process`.
- Les écarts de `_process` complet entre AVANT et APRÈS (+0,26 ms à 4 navires, +0,97 ms à 20 navires, images/s 121 contre 110 à 20 navires) sont plus grands que le coût mesuré de la part trafic (0,076 et 0,275 ms) : une passe par configuration, variation d'une passe à l'autre non mesurée, écart non attribué.
- Le travail du trafic en APRÈS est à chaque image (`Interpolateur.pose`, transform, `_sillages.suivre`), en AVANT à 10 Hz seulement : le surcoût mesuré est de ce fait.
- Fichiers bruts : scratchpad `cout\{avant4,apres4,avant20,apres20}_{srv,vue}.{out,err}`.

## Conclusion (orchestrateur du trafic, 25/11/2026)
- ETDEL, 25/11/2026 : « Seulement les navires du trafic qui faisaient des bonds (les navires n'avançaient que par bonds) ». Défaut permanent, limité au trafic : seule cause établie, la pose brute du trafic à 10 Hz face au navire joué interpolé ; « toutes les secondes » n'est pas une mesure. Corrigé par e2fed40.
- Défaut à part, non traité : gel de la vue 3D d'une à deux secondes au chargement du décor (monde `manche` : Δt d'image max 2,095 s en A et 1,053 s en B, trou de réception de même durée, messages lus d'un coup à la reprise ; chargement du décor de 10,9 s en A dans la même fenêtre).
- Défaut à part, non traité : ECDIS planté en B (signal 11 à 16,8 s), signalé à l'orchestrateur général.
- Écart laissé (décision de l'orchestrateur général) : carte et mini-carte (`poste/carte_2d.gd`) posent le trafic brut à 10 Hz ; à reprendre si ETDEL y voit un bond.
- Passe C sous charge abandonnée (plus nécessaire).

## Non fait ou non vérifié
- Mesure sur la construction du 15/11/2026 : même limites que ci-dessous (hors écran, mer plate `essai`, machine de développement) ; ce n'est pas l'exécutable compilé de `_SIMU_ESSAI` mais le code source de ces deux commits. Le passage vue3d lancé pendant l'arrêt du serveur n'a que 366 messages (fenêtre tronquée).
- Rendu réel avec écran (cadence ≈ 60 Hz, vsync) : non mesuré ; hors écran 141 images/s.
- Cabine sur autre PC, réseau local, charge CPU de la machine d'ETDEL (une absence de lecture réseau ou une image longue pourrait agrandir les intervalles) : non mesurés. L'image la plus longue de 1,7 à 1,9 s est un chargement au premier affichage, hors régime.
- Exercice « essai » (mer plate), pas Le Havre ni le monde `manche` ni la version compilée du 15/11/2026.
- Un premier passage à blanc sans `--passerelle` (824 états, 0 erreur) et un serveur lancé avec journaux ont écrit une session dans `Pytheas\enregistrements\sessions\2026-11-25_115225_essai_radar_trafic`.
- Le rôle de cabine n'a pas été ouvert en mode labo.
- Mesure sous charge (monde manche) : passe C (radar seul ou ECDIS seul) non faite, arrêtée sur consigne du coordinateur ; l'ECDIS a planté à 16,8 s en B (signal 11) ; CPU des processus godot non relevé ; nombre d'intervalles > 0,5 s par navire non relevé (seul le maximum l'est) ; fenêtre de 60 s comprenant le chargement du décor, non séparé du régime établi ; positions du trafic ESTIMEES ; pas d'écran, pas de réseau local. Commandes prêtes : script `charge\passe.ps1` (ports 47344-47346 à reprendre si pris) : `-Nom C -Tcp .. -Udp .. -PortRadar .. -Ecdis 0 -Radar 1`.
- Coût par image : une seule passe par configuration (pas de répétition, variation d'une passe à l'autre inconnue) ; rendu hors écran, donc `_process` ne contient pas le coût GPU ; machine de développement, mer plate `essai`, monde `manche` non utilisé ; 20 navires de 5 modèles, positions du scénario ESTIME ; le coût des sillages (`sillages.gd`, construction du maillage) n'est mesuré que dans la part `suivre` appelée par le trafic, pas dans `_sillages.construire` ; la fenêtre de 60 s et le chargement initial : le premier message de trafic fixe le début, le chargement du décor n'est pas séparé finement.
- Correction : rendu avec écran non mesuré ; retour à la visibilité de la passerelle (pose recalée par l'horloge) non rejoué ; les sillages du trafic ne sont plus alimentés tant que la passerelle est invisible (comme celui du navire joué) ; changement d'exercice et recul de l'heure non rejoués ; la sonde de cohérence compare à la dernière position reçue, pas à la position reçue à l'heure affichée.

## Références
Mesure sous charge : `Pytheas\pytheas\serveur\__main__.py` (_bilan), `Phileas\poste\arguments.gd`, `poste\radar\ecran_radar.gd` (appliquer_essai), scénario `manche_eflexer_maquette.toml`.
Utilisés : `.claude\taches\phileas_trafic_fluide.md` ; `Pytheas\pytheas\serveur\__main__.py` (en-tête) ; `Phileas\poste\arguments.gd`, `poste\poste.gd`, `poste\passerelle_3d.gd`, `reseau\protocole.gd`. Correction : `poste\interpolateur.gd`, `poste\vue3d\sillages.gd`.
Utiles : `docs\50_postes.md` (§ 11.2) ; `docs\00_cadre.md` (§ 4.8) ; `poste\interpolateur.gd`. Mesure du 15/11 : `poste\arguments.gd` (24b2da3), `pytheas\serveur\__main__.py` (ebd9f9d).

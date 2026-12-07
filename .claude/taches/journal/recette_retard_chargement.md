<!-- ETDEL © 2026 — journal : cause du retard de la boucle physique pendant le chargement de la vue 3D (recette F3, défaut 1) -->
# Recette : retard de la boucle au chargement de la vue 3D (28/11/2026)

Mesure seule, rien codé ni commité. Copies : `chantiers\recette` (HEAD réel 1293f8a, comme dans le `session.json` de F3), `chantiers\recette_phileas` (21049af). Ports 47970/47971.
Sondes non intrusives, posées par un lanceur hors dépôt (`scratchpad\retard\lanceur.py`, monkeypatch puis `runpy` de `pytheas.serveur`) : `Monde.avancer` (durée d'horloge et cycles du thread via `QueryThreadCycleTime`), `Salle._apres_pas`, chaque rappel asyncio (`Handle._run`) de plus de 2 ms, `ServeurReseau._fichier`. Dépouillement : `scratchpad\retard\analyse.py`. Charge CPU et mémoire : `cpu.ps1`.

## Ce que disent déjà les journaux de F3 (avant toute mesure)
- **Aucun fichier servi en F3** : 0 ligne « fichier … envoyé » dans `serveur.log` de la séance, alors que `reseau.py:1721` journalise chaque envoi. Raison : un poste sur le même PC lit le monde directement dans le dossier du serveur (`recette_phileas/reseau/client_pytheas.gd:1219-1225` : pas de SHA-256 dans l'index des tuiles et fichier présent localement, donc lecture locale, sans message `fichier`).
- **Le retard n'a pas eu lieu pendant le chargement.** Vue3d ouverte à 16:11:48 ; `g3.out` (Godot de la séance, terminé par l'arrêt du serveur venu du poste instructeur) : « décor … chargés en 66.7 s », avant « en marche », donc chargement fini vers 16:12:55, pendant la pause. Premier `retard_debut` à 16:13:49,8 (pas 45), juste au déclenchement du temps ; épisodes jusqu'à 16:15:12. En pause, la surveillance ne mesure rien (`journaux.py:1025-1027`). Le point de départ du constat (« pendant le chargement du monde ») ne tient donc pas.

## Cas mesurés (×1 sauf mention ; PC partagé : Monde `preuve --monde` 24764 et un pytest 8428 à 100 % d'un cœur chacun, 28 cœurs logiques, ~21 Go libres sur 31,8, 0 page/s)
| Cas | Conditions | Pas (moy / max) | Intervalle entre pas max | Retard | Fichiers servis | Verdict |
|---|---|---|---|---|---|---|
| r0 | serveur seul, 90 s | 1,08 / 3,3 ms | 30,9 ms | 11 ms ; 90,00 s en 90,02 s | 0 | référence |
| A | client Python, sans Godot : 282 fichiers (42 publiés + 240 tuiles, 650 Mo) demandés en 3,4 s | 1,07 / 4,5 ms | 28,5 ms (dans la fenêtre de service) | 9 ms au plus pendant le service ; 200,00 s en 200,02 s ; 0 anomalie | 282 | (a) sans effet mesurable |
| B (= C) | vue3d hors écran, chargement pendant la marche, 220 s | 1,13 / 3,7 ms | 24,2 ms | 7 ms ; 0 anomalie | 0 | non reproduit |
| B2 | ×2, vue3d + sessions conning et instructeur (UDP) comme en F3, 200 s | 1,23 / 4,5 ms | 15,6 ms | 15 ms ; 399,98 s en 200,01 s ; 0 anomalie | 0 | non reproduit |
| B3 | rejeu de F3 : `--acceleration 2 --pause`, vue3d chargée en pause, puis `f3\client.py` inchangé (déclenchement ×2, ordres à 5, 10, 60, 100 s), 300 s simulées | 1,22 / 7,9 ms | 18,6 ms | 13,6 ms ; 300 s simulées en 150,4 s ; 0 anomalie | 0 | non reproduit |

C : la vue3d ne sollicite pas le service de fichiers (0 appel en B, B2 et B3), donc B est déjà « Godot qui charge contre un serveur dont le service de fichiers n'est pas sollicité ».
Rappels asyncio de plus de 20 ms : 3 par séance, au démarrage seulement (154 ms à t ≈ 9 s, construction du serveur), et en A les envois de grosses tuiles.

## Service de fichiers (hypothèse a), mesuré pour un poste distant
- `reseau.py:1698-1723` (`_fichier`) : `read_bytes` passe par le pool de threads (l. 1711) ; `hashlib.sha256` (l. 1714) et la boucle `base64.b64encode` + `encoder_ligne` de chaque morceau (l. 1716-1721) tournent dans le thread asyncio. Sur la boucle locale, `drain()` (l. 1941) rend la main aussitôt : un fichier part en un seul pas de tâche.
- Mesure A : un appel par tuile de 17 Mo `tuiles/9/…/fonds_25.bin` occupe le thread asyncio de 88 à 99 ms d'un seul tenant (occupation asyncio jusqu'à 101 % sur 1 s). Hors ligne, sur `tuiles/9/257/173/fonds_25.bin` (17,2 Mo) : lecture 5,3 ms, SHA-256 6,7 ms, 383 morceaux base64 + JSON 69,7 ms (0,32 ms au plus par morceau).
- Effet sur la physique : aucun au-delà du bruit. Le GIL change de main toutes les 5 ms (`sys.getswitchinterval()` = 0,005) et chaque morceau est court : pas le plus long de la fenêtre 4,5 ms d'horloge pour 1,7 ms de cycles (environ 3 ms d'attente du GIL), retard 9 ms au plus.

## Conclusion
- (a) **exclue** pour F3 (aucun fichier servi) et **sans effet mesurable** même pour un poste distant (650 Mo servis en 3,4 s, retard ≤ 9 ms à ×1).
- (b) une concurrence CPU venue de Godot seul : **non reproduite** à ×1 ni à ×2, y compris en rejouant la séquence exacte de F3 (B3).
- Cause retenue, **à voir par ETDEL**, pas démontrée : l'état de la machine à 16:13-16:15 pendant F3. Indices : décor chargé en 66,7 s en F3 contre 3,8 à 3,9 s ici ; pas de calcul de 47 ms et construction d'états de 73 ms en F3 contre 8 ms et 5,2 ms au plus ici ; F2 (son serveur et sa fenêtre) et les chaînes du monde tournaient en même temps (journal F3 : python 24764 jusqu'à 13,5 Go, 23200 à 5,8 Go). Charge et mémoire à cette heure-là non relevées en F3 : impossible à confirmer après coup.
- **Aucune correction du serveur** n'est justifiée par ces mesures.
- Correction facultative, non codée, pour plusieurs postes distants chargeant en même temps : dans `_fichier`, faire le SHA-256 et le codage par morceau hors du thread asyncio (`asyncio.to_thread`), ou `await asyncio.sleep(0)` entre les morceaux, `reseau.py:1714-1721`. Elle ne sert pas pour F3.
- Rappel (F1, `boucle.py:120`) : le `retard` publié reste sous un pas. Seule `anomalies.jsonl` montre ces épisodes ; c'est elle qu'il faut regarder pour refaire la mesure dans les conditions de charge de F3.

## Non vérifié
Charge réelle du PC pendant F3 ; chargement à froid (cache disque du système vide : impossible sans droits) ; poste réellement distant (autre PC) ; fenêtre réellement visible à l'écran.

## Remarque
r0 : une anomalie `exception_serveur` (TypeError WindowsPath) vient de mon propre thread de sonde (corrigé dans le lanceur), pas du serveur. Elle montre seulement que `threading.excepthook` du serveur récupère aussi les threads ajoutés.

## PID (tous terminés ; ports 47970/47971 libres en fin de tâche)
r0 : serveur 21676 (fin sur `--duree`), typeperf 22568 (compteur refusé, sorti aussitôt). B : serveur 24296/2592, Godot 2040/25064 (`--quitter-apres`), cpu 26612. B2 : serveur 24936, client 26540, Godot 24048, cpu 12844. A : serveur 16076, client 17528, cpu 8048. B3 : serveur 12204/22692, Godot 17948/25432, client F3 25444, cpu 8048. Aucun `taskkill` nécessaire : tout s'est terminé seul.

## Références
Documents utilisés : `.claude\taches\recette_retard_chargement.md`, `.claude\taches\recette_commun.md`, `journal\recette_f3.md`, `journal\recette_f1.md`, `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` ; `pytheas/serveur/reseau.py` (`_fichier`, `_envoyer`, `_publier`), `pytheas/serveur/boucle.py`, `pytheas/serveur/journaux.py` (`_surveiller`), `pytheas/commun/protocole.py` (`TAILLE_MORCEAU`), `pytheas/commun/zone.py` (fichiers secondaires), `recette_phileas/reseau/client_pytheas.gd` (`demander_fichier_paquet`) ; séance F3 `Pytheas\enregistrements\sessions\2026-11-28_160824_manche_eflexer_maquette\` (`serveur.log`, `anomalies.jsonl`), `scratchpad\f3\sorties\g3.out`.
Documents utiles : `docs/00_cadre.md` § 4.8 (déterminisme et temps réel) ; sorties de mesure `scratchpad\retard\r0`, `rA`, `rB`, `rB2`, `rB3`.

<!-- ETDEL © 2026 — journal de la recette F3 de main : séance longue et tenue du ×1 (28/11/2026) -->
# Recette F3 : séance longue (copie `chantiers\recette`, main a21d6ab ; Phileas 21049af)

Scripts et sorties : `scratchpad\f3\` (`client.py`, `client_q41.py`, `sorties\`). Serveur `python -m pytheas.serveur --scenario manche_eflexer_maquette.toml --acceleration 2` **sans `--enregistrements`**.

## Séance de 30 min simulées (×2, 902,9 s d'horloge)
| Point | Constat | Verdict |
|---|---|---|
| Fenêtre hors écran | `tout_en_un` impossible avec un client d'ordres : le serveur refuse toute autre fenêtre sur un navire suivi par une tout-en-un (« doit rester seule »). Fenêtre ouverte = **`vue3d`** (Godot, rendu compatibilité, `--position -6000,-6000`) ; ordres donnés par un client Python `conning` (prise de commande) + un instructeur (simulation, flux d'état). Écart à la tâche | à voir (écart de méthode) |
| Temps simulé / réel | 1 800,02 s en 902,9 s : ×1,99 tenu (au-delà des 170 premières s, voir défaut 1) | passé |
| Mémoire serveur (python réel, PID 6580) | 609 Mo (travail) au début, 609 à mi-séance, 609 à la fin ; privé 626 Mo constant | passé |
| Mémoire poste (Godot 6528) | travail 468 → 487 → 487 Mo ; privé 1 003 → 1 116 → 1 124 Mo (+121 Mo, presque tout dans les 15 premières minutes : 1 068 Mo à 16:14, 1 110 à 16:18, 1 124 à 16:26) | passé (plateau) |
| Journaux | serveur stderr 0 octet ; poste : 2 avertissements `balisage : ANT-BCNSPP-0006 / 0008 sans cote ni support à modèle, non posé` (`poste/vue3d/decor_balisage.gd:64`) ; aucune erreur | passé, avertissements à voir |
| Ordres | 7 ordres (mode, propulseurs, pas, barre) ; 6 acceptés, 8 « erreurs » = ordres refusés après figeage | passé |
| Rejeu `derniere` | « derniere » = `2026-11-28_160824_manche_eflexer_maquette` (ma séance, 16:08:24, plus récente) ; **IDENTIQUE au bit près**, 1 841 lignes de trace, pas 0 à 91 984, 73 s ; exit 0 | passé |

Dossier d'enregistrements utilisé : `D:\CLAUDE_CODE\_SIMU\Pytheas\enregistrements` (configuration locale réelle, pas celui de la copie). Fichiers écrits : `sessions\2026-11-28_160824_manche_eflexer_maquette\` : `session.json` (2,8 Ko), `manche_eflexer_maquette.toml` (2,2 Ko), `journal_ordres.jsonl` (2,2 Ko), `anomalies.jsonl` (9,9 Ko), `serveur.log` (6,4 Ko), `trace_etats.csv` (576 Ko), puis par le rejeu `trace_fine.csv` (9,4 Mo). Rien supprimé. Remarque : `session.json` note « git 1293f8a », pas a21d6ab.

## Défauts et constats
1. **Retard au démarrage à ×2, avec une fenêtre qui charge le monde** : 23 épisodes `retard_debut/fin` dans `anomalies.jsonl`, tous entre 5 et 167 s de temps simulé (16:13:49 à 16:15:...), 57,6 s d'horloge au total, retard maximal **1,009 s** (pas 6 677, 13,7 s de durée) ; aucun ensuite. Coïncide avec le chargement du paquet monde par la fenêtre `vue3d` (fichiers servis par le serveur). Pourtant les statistiques de fin disent « retard max 20,0 ms » : le champ ne voit que un pas (voir F1, `boucle.py:120`), le vrai retard n'est que dans `anomalies.jsonl`. Pas de cause plus fine cherchée (durée du pas mesurée hors de ces épisodes : voir stats).
2. **Pic de calcul** : « calcul moyen 1 218 µs, max 47 459 µs » (> pas de 20 ms) ; construction et codage des états : 4,7 ms en moyenne, 73 ms au plus (contre 0,23 ms / 3,9 ms sans client en F1). Heure du pic non relevée.
3. **Échouage du navire joué** (conséquence de mes ordres, non gouverné) : figé à 659,2 s (`cause echouage`, `fond de 6.4 m`, vitesse normale 0,83 m/s, n 471 253,7 e 603 305,3), alerte `echouage` à 1 370,8 s ; ordres ensuite refusés « navire figé : ordres ignorés jusqu'à sa libération par l'instructeur » (8 fois, normal). Peut-être à vérifier : figeage à 0,83 m/s sur un fond de 6,4 m.
4. `tout_en_un` et un client d'ordres ne cohabitent pas (point 1 du tableau) : une recette « fenêtre tout_en_un + ordres » doit passer par la fenêtre elle-même.

## Mesure à ×1 : `manche_eflexer_maquette`, 300 s simulées, sans fenêtre (`--duree 300`, enregistrements au scratchpad)
**Verdict : ×1 TENU.** 300,00 s simulées pour **300,02 s d'horloge** ; 15 000 pas ; calcul moyen 1 168 µs, max 3 531 µs ; retard max 10,9 ms ; stderr 0 octet. Charge CPU totale 15 % avant, 37 % pendant. Autour : `python` PID 24764 (monde, ~+1 cœur, 1,5 puis 13,5 Go), `python` 23200 (5,8 Go), `msedgewebview2` 16900, une dizaine de `claude`.

## Mesure à ×1 : E-Flexer au quai 41, `manche` (scénario `scratchpad\f2\scen\q41_v0.toml`, pose F2), 300 s
Arrêt 0-150 s, puis `pas` 0,08 (mode manœuvre) : vitesse fond 0,10 → 1,09 m/s ; déplacement de ~85 m le long de la face. Aucun figeage, aucune alerte, aucune anomalie (`anomalies.jsonl` vide).
**Verdict : ×1 TENU au quai 41.** 300,00 s simulées pour **300,02 s d'horloge** ; calcul moyen 1 549 µs, max 6 279 µs ; retard max 14,3 ms ; construction des états 675 µs en moyenne (2,8 ms max) ; une session cabine tout_en_un. Charge CPU 5 % avant, 1 % relevé en cours (échantillon instantané peu fiable) ; mêmes processus lourds à côté (24764, 16900). Ni F2 ni les 7,7-8,8 ms par pas de F2 n'ont été reproduits : ici 1,5 ms.
Limite : mes mesures tiennent à ×1 sans fenêtre graphique ; l'écart de F2 peut tenir à son serveur et sa fenêtre simultanés.

## Non vérifié
Rendu 3D réel et scintillement ; mesure du pas serveur avec fenêtre `tout_en_un` ; heure et cause du pic de 47 ms ; ×1 avec fenêtre `vue3d` ouverte ; contacts le long du quai 41 à plus de 1,1 m/s.

## PID
Lancés puis arrêtés : serveur ×1 21996 (fin sur durée) ; serveur F3 2924/6580 (arrêt propre par `arret_serveur`) ; Godot 22948, 10024 (essais de rôle, tués), 2160/6528 (séance, tués) ; clients Python 14948 (tué), 17932 et enfant ; échantillonneur 18776 ; serveur q41 10048 (fin sur durée) ; client q41 5448. Plus rien ne tourne ; ports 47970/47971 libres.

## Références
Utilisés : `recette_finale.md`, `recette_commun.md`, `journal\recette_f1.md`, `PROTOCOLE_RESEAU.md` (commande, ordres, arret_serveur), `pytheas\serveur\__main__.py`, `boucle.py`, `pytheas\outils\rejouer.py`.
Utiles : `docs\00_cadre.md` § 4.8, `docs\50_postes.md`, `journal\recette_f2.md`.

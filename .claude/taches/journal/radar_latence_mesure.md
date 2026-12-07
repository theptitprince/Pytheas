<!-- ETDEL © 2026 — journal de la tâche radar_latence_mesure (agent capteurs, 25/11/2026) -->
# Radar : mesure des décrochages, étape 1 (harnais et passages courts ; aucun code dans les dépôts, aucun commit)
**PC partagé (12 à 40 % d'occupation pendant mes passages) : les chiffres courts ne valent pas mesure.**
## Inventaire
- Déjà là : bilan du processus radar (lots, calcul moyen et max, sautés, fenêtres), bilan du serveur (pas moyen, retard max), et à la sortie de Phileas les rayons reçus et écartés. `--mesure-ips` donne les images par seconde ; il marche dans Phileas Radar.
- Manquait : médiane, 99 % et phases, temps processeur, sautés par lot, retard de l'image. Ils viennent maintenant du harnais, sans modifier le code mesuré.
## Harnais (`<scratchpad>` = `C:\Users\Etienne\AppData\Local\Temp\claude\a648d8d80300aa6b\b89423e3-a8c3-4b67-9479-0f5c9f694acb\scratchpad\radar_latence`)
- `harnais\rl_serveur.py` remplace `python -m pytheas.serveur`. Il est réexécuté dans chaque processus radar (spawn) et pose des crochets sur `calculer_lot`, `construire_fenetre` et `ServeurRadar.rappel`. Il écrit `pytheas.__file__` et le HEAD par processus (`preuve.jsonl`). Il lit les zones dans des copies du scratchpad (`zones_ebd9f9d`, `zones_20418bf`) : les rendus S-57 et la mer s'y écrivent, jamais dans `Pytheas\monde`. Rien de récent n'y a été écrit.
- `harnais\harnais.py --cas A|B|C|Cm --echelle E --radars 1|2 --charge 0|25|50|75 --duree S --passage N`. Il fait un passage : contrôle des ports 47330 à 47333, charge synthétique, serveur, une ou deux fenêtres Phileas Radar (`--position -6000,-6000 --fenetre`, TX A sur 47332 et TX B sur 47333), puis l'analyse (`resultat.json`, `resume.txt`). Il n'arrête que ses propres PID (`pids.json`).
- `harnais\series.py` : niveaux, reprise et `tableau.csv`.
- Scénario : E-Flexer à 12 nœuds sortant du chenal au point de `le_havre_eflexer_maquette`, cap 285,1° vrai, avec trois cibles (entrant, pétrolier devant, chalutier). Marée fixe de 4,79 m : zh vaut −4,79 m dans les deux paquets.
- ebd9f9d charge le paquet `le_havre` d'aujourd'hui (édition 91f41cb82c35, inchangée depuis le 15/11).
- Empreintes : `le_havre` d6626bd3d7579ec9, `manche` 75757e25aea280d1 (copies identiques à la source ; chaque passage la note et signale une copie à resynchroniser par `robocopy /MIR`). Copies détachées **gardées pour les séries** : `ref_ebd9f9d`, `ref_phileas_24b2da3`, `phileas_1923334` (Phileas `main`), à retirer ensuite par `git worktree remove`.
## Passages courts (60 s, un radar, charge 0) : lot médiane / 99 % / max en ms ; sautés au départ ; retard de l'image (dépôt → envoi) médiane / 99 % en ms ; i/s Phileas
| Cas | Échelle | Départ | Régime | Sautés | Image (régime) | Physique retard max | i/s |
|---|---|---|---|---|---|---|---|
| A ebd9f9d le_havre | 1,5 | 11,7/51/65 | 11,8/51/67 | 0 | 29/65 | 12,5 ms | 380 |
| B 20418bf le_havre | 1,5 | 12,1/53/61 | 11,9/49/54 | 0 | 28/72 | 7,5 | 387 |
| C 20418bf manche | 1,5 | 25/161/562 | 20,1/55/77 | 96 en 3 lots | 37/78 | 14,9 | 265 |
| A | 6 | 11,5/51/59 | 11,8/48/51 | 0 | 28/68 | 11,7 | 390 |
| B | 6 | 11,5/48/59 | 12,0/51/62 | 0 | 29/67 | 5,7 | 374 |
| C | 6 | 32/195/680 | 31,9/81/99 | 139 en 3 lots | 51/102 | 12,6 | 212 |
- **A égale B.** Le code du radar n'a pas changé le coût sur `le_havre`. Le surcoût est sur la voie `manche` : lots ×1,7 à ×2,7, sautés au départ seulement (grille grossière, puis fenêtres de 5 m en 7,8 à 9,6 s et de 20 m en 1,7 à 2,4 s), aucun en régime.
- Processeur / horloge en régime 0,89 à 1,01 (`thread_time` au grain de 15,6 ms : rapport sur la phase seulement) : le lot calcule, il n'attend pas ; au départ de C, 1,8 pour le processus (thread de la fenêtre). Rayons envoyés = reçus à 82 près (en vol à la fermeture), 0 écarté, 24 à 25 balayages/min.
- Contrôles du harnais (30 s) : deux radars, B 1,5 M, lots 17 à 18 ms, 0 sauté, retard physique 16,7 ms. **Cm** (C avec la marée du monde) : lots de 86 à 102 ms en médiane (1,7 s au plus), 261 sautés au départ et 3 en régime, pas physique moyen 4,4 ms. C'est une piste, pas une mesure.
- Le C de la tâche (marée fixe) **met la marée du monde hors circuit** (`maree_forcee`, `champs.py`). Cm est ajouté pour cette raison.
## Séries longues (lancées par l'orchestrateur ; Python `D:\CLAUDE_CODE\_SIMU\Pytheas\.venv\Scripts\python.exe`, dossier courant `<scratchpad>`)
1. `… harnais\series.py --niveau 1` : A, B et C à 1,5 et 6 M, un radar, charge 0, deux passages de 180 s : 12 passages, environ 45 min. Puis `--niveau 1 --cas Cm` : 4 passages, environ 15 min.
2. `… harnais\series.py --niveau 2` : 0,75 à 12 M, un et deux radars, charge 0 : 48 passages de plus, environ 3 h.
3. `… harnais\series.py --niveau 3` : paliers 25, 50 et 75 % : 180 passages, environ 11 h 15. Cm aux niveaux 2 et 3 (`--cas Cm`) : 76 passages, environ 4 h 45.
- Total : A, B et C, 240 passages, environ 15 h (225 s par passage). Avec Cm, 320 passages, environ 20 h. Le tableau d'ensemble sort à chaque fin (`series\tableau.csv`) ou par `--tableau`.
## Non mesuré, non vérifié
- **Changement de fenêtre : vide par construction.** La fenêtre de 5 m ne se reconstruit qu'au-delà d'une maille (2 225 m en n ou en e), à partir d'un centre pris à c/2 au plus. Au point du scénario, il faut 1 407 m vers l'ouest, soit 235 s à 12 nœuds. Pour le voir : une passe de C ou Cm à `--duree 300`.
- Retard de l'image dans Phileas (`video.heure` contre `Horloge.heure`) : il faudrait un script Godot `--script` qui lise ces deux champs à chaque image. Je ne l'ai pas fait.
- Cadence hors écran contre visible : non établie. Hors écran, Phileas rend à 380 i/s, sans synchronisation verticale ; en C il tombe à 210-265 i/s. Un passage visible se fera sur l'accord d'ETDEL.
- Échelle 1,5 M : la fenêtre demande au serveur une vidéo de 3 M (`portee_milles: 3.0`), comme le fait l'appareil réel.
- Observé sans explication : le pas physique le plus long vaut 76 ms (C 1,5 M), 247 ms (C 6 M) et 410 ms (Cm), alors que le retard max reste de 12 à 20 ms. Un seul passage court par cas, PC partagé.
## Suite (25/11/2026) : pollution, serveur seul, séries S1 et S2
- Le harnais écrit, avant le passage (`avant.json`) puis dans `resultat.json` et `resume.txt` : la charge du PC (5 s) et la mémoire libre ; les processus python, godot et Phileas étrangers (hors descendants du harnais, de la série et de leurs lanceurs du .venv), avec leur PID, leur ligne et leur % d'un cœur pendant le passage.
- Un passage est marqué « pollué » si, à charge 0, le PC dépasse 10 % au début ou à la fin, ou si un processus étranger dépasse 5 % d'un cœur. `tableau.csv` a des colonnes `pollue` et `motifs`.
- Cas `C0` et `Cm0` : le serveur de C ou de Cm seul, sans fenêtre, même scénario et même durée. Ils donnent le pas physique moyen et le retard max.
- Commandes (`series.py`, dossier courant le scratchpad) :
  - `--serie S1` : A, B, C et Cm à 1,5 et 6 M ; C0 et Cm0 ; 180 s × 2 ; environ 1 h 20 sur un PC calme.
  - `--serie S2` : C et Cm à 6 M, 300 s × 2 ; environ 25 min.
  - Sorties dans `series\S1` et `series\S2`.
- Contrôle de 20 s (`controle_20s\`), **marqué pollué dans les deux passages**. Une session Monde tournait : `outils.monde_recette` et `outils.monde_socle`, 80 à 95 % d'un cœur chacun, et 26 processus Python 3.15 de base, 82 à 91 % chacun. Le PC était à 74 puis 100 %.
  - Cm0 : PRET en 87 s ; 30,6 s simulées pour 55 s d'horloge ; pas physique moyen 19,1 ms ; retard max 15,7 s.
  - Cm : PRET en 85 s ; pas physique 6,7 ms ; lots de 49 ms en régime.
  - Aucune de ces valeurs ne vaut mesure.## Résultats S1, S2 et serveur seul (25/11/2026)
- **PC calme (S1, S2 : 0,9 à 2,8 % au début, aucun passage pollué)** : aucun instantané sauté en régime dans aucun cas (A, B, C, Cm, 1,5 et 6 M, 180 et 300 s). Les décrochages en régime relevés par les sessions précédentes venaient du PC chargé.
- **Serveur seul** (`series\S1b`, entrelacé, PC chargé : 12 à 20 %, deux ou trois processus étrangers à 99 % d'un cœur) :
  - C0 : pas moyen 934 et 904 µs, retard max 14,2 et 7,9 ms ;
  - Cm0 : 3 606 et 3 469 µs, retard max 20,0 et 19,8 ms ;
  - rapport Cm0 / C0 de **3,8 à 3,9**. Avec radar, dans S1 : 3,4 ms contre 1,04 ms. Le coût est donc tout entier dans le serveur.
- **Profil du thread physique** (`profil\`, échantillonnage toutes les 2 ms, 60 s chacun) :
  - le pas calcule pendant 7,4 % du temps en C0 et 27,7 % en Cm0 ;
  - Cm0 : 87 % du calcul dans `maree_monde.py:121` `MareeMonde.evaluer`. Elle est appelée par `champs.py:315` `_calculer` (lignes 233 et 358) et par `champs.py:194` `hauteurs_points` (`flux.py:322` `instantane_mesure`, publication), sans repères ;
  - à chaque appel, elle refait le point-dans-zone de chaque masque et de chaque plan d'eau : `champs.py:93` `poids_zone_points` (29 % propre) et son `np.roll` (`champs.py:98`, 29 % propre). Viennent ensuite `maree.py:53` `bilineaire` (19 %) et `Fleuve.reperer` (5 %) ;
  - C0 : 99 % du calcul dans `bathymetrie.py:405` `_Blocs.__getitem__`, appelée par `hauteurs_eau` et `a_terre` (publication).## Références
Utilisés : tâche `radar_latence_mesure.md` ; `CLAUDE.md` ; `docs/00_cadre.md` § 4.8 ; journaux `radar_a_la_demande.md`, `radar_fenetre_fine.md`, `essai_exe_manche.md`, `monde_carte_radar.md` ; `radar/processus.py`, `serveur/__main__.py`, `environnement/champs.py`, `outils/rendu_s57.py` ; Phileas `ecran_radar.gd`, `poste.gd`, `arguments.gd`. Utiles : `radar_pas_grille_etude.md`, `pytheas_maree_radar_cache.md`, `installation/NOTICE_RADAR.md`.

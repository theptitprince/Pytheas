<!-- ETDEL © 2026 — compte rendu de la tâche phileas_monde_reseau (agent interface) -->
# Monde `manche` par le réseau : cabine et poste instructeur (23/11/2026)
Phileas `chantiers\pyramide_phileas` 2af1afd, serveur `chantiers\pyramide` 28cf681 (`pytheas.__file__` vérifié), monde 1c1ef0a3d43e, ports 47330/47331, vidéo radar 47332. **Aucun défaut de Phileas, aucune correction, aucun commit.**
Lancement réel : `pytheas.serveur` seul, puis Godot 4.7.2 sur la copie. Les rôles passent par `--application`, car le lanceur aurait pris `_SIMU\Phileas` ; données utilisateur isolées au scratchpad. Vue 3D en Forward+ (RTX 3050), 1600 × 900. PC chargé : banc d'une autre session, deux Blender, 44 à 73 % de CPU.
- **Série A** (`le_havre_eflexer_maquette`) : vue 3D, ECDIS, radar, sondeur et instructeur ensemble sur ce PC. Fichiers lus dans le dossier du serveur, contrôlés par leur SHA-256 ; aucun transfert.
- **Série B** (`manche_eflexer_maquette`, même position) : chemin du paquet effacé dans le client à la réception de la zone, cache vide. Tout arrive en `fichier_morceau`, comme sur un autre PC : 277 fichiers envoyés, dont 259 à la vue 3D. Le radar n'a pas tourné en B.
- Aucune ligne d'erreur ni d'avertissement : `.err` vides, 0 erreur client. La copie en lecture seule n'a pas changé (`cles_rendu_s57.json` toujours daté du 22/11 21:58).
## Résultats
1. **Vue 3D : conforme.**
   - Départ : 155 placements, tuiles { 9: 4, 11: 20, 13: 16, 15: 16 }. Au repos en 12,7 s en A, en 69,2 s par transfert en B (cache final 178 Mo, 277 fichiers). Godot 1 067 Mo (A), 988 Mo (B).
   - Route de 2 115 m à 8 nœuds, jusqu'au quai, où le navire s'arrête : le scénario ne gouverne pas.
   - **Pas d'à-coup.** En B, aux 17 changements d'anneau, l'image la plus longue dure 17 à 33 ms ; aucune image au-delà de 100 ms après le chargement.
   - En A, la cadence tombe à 13 images/s dès 1 590 m, sans changement de tuiles. B ne le reproduit pas au même point : charge du PC.
   - En B, la cadence passe de 60 à 16 images/s dès que le navire est arrêté contre le quai (un seul essai, cause non cherchée, pour rendu3d).
   - `b_vue3d_depart.png` est pris à 30 s, avant la fin du chargement par transfert.
2. **ECDIS : conforme.**
   - 14 rendus reçus en 2,0 s (A) et en 30,8 s par transfert (B) ; 790 et 857 Mo.
   - Bandes au Havre, les mêmes en A et en B : 1:5 000, XX5LEHAV seule (« Overscale x2.4 ») ; 1:10 000, 1:20 000 et auto (1:12 000), bandes 3, 4 et 5 ; 1:50 000 et 1:100 000, bandes 3 et 4 ; 1:200 000, XX3BESIN, SAVAL et SEINE.
   - Navire à sa place dans le chenal ; Chart Dangers sur les musoirs de la passe, dans l'axe.
   - À 1:200 000, zone blanche au NW (hors des cellules dessinées ?) : non vérifié, pour Monde.
3. **Radar : conforme.**
   - Vidéo à 0,75, 1,5 et 6 M. Aux deux premières portées, digues, musoirs et quais sont en traits fins, comme au pas de 5 m de `captures\radar_monde`. À 6 M, côte Sud de l'estuaire et Hève.
   - Bilan du processus radar : grille grossière en 28,3 s, une fenêtre fine en 16,0 s ; 52,9 ms par lot (1,55 s au plus), 96 instantanés sautés ; 536 Mo. Serveur 362 Mo, client 349 Mo.
   - Le bilan ne date pas la mise en service de la fenêtre ; capture à 0,75 M prise à 65 s.
4. **Sondeur : conforme.** FE-700 éteint à la création (§ 6.8), puis mis en marche. NAV : 16,6 m sous le transducteur, soit 15,10 m (grille du monde ; la carte XX5LEHAV porte un DRVAL1 de 15,1 m) + marée 7,93 m − tirant d'eau 6,40 m. DBS : 23,0 m.
5. **Poste instructeur : conforme.** Carte `manche`, navire placé au Havre, quatre fenêtres de la cabine listées ; 606 Mo. Marée du monde lue : 7,93 m au-dessus du ZH au navire, courbe du Havre (PM 11:00 7,94 m ; BM 0,96 m), coefficient 95.
6. **Captures** : `D:\CLAUDE_CODE\_SIMU\captures\monde_reseau\`, planche `00_planche.png` en tête ; `a_*` en local, `b_*` par transfert.
7. **Balisage, mer, abri, feux de zone** (série C, courte, même PC, `manche_eflexer_maquette`) :
   - Balisage : 172 objets posés, dont 78 avec leur modèle (21 modèles de la banque), et 92 feux. Bouées visibles : `c_balisage_large.png` (cardinale LH2000), `c_balisage_jumelles.png` (latérale verte).
   - Sur `manche`, la teinte, l'abri et les feux de zone viennent du message « zone » du serveur, et non plus de `le_havre`/`port_2000`. Teinte de la mer : grille de 41 × 32 au pas de 5 120 m, sans détail dans le port. Abri : absent (`terres` vide, fetch « haute mer » partout). Feux de zone : aucun (seuls ceux de balisage.json).
## Écart de ma part
Un `python -I` (qui ignore PYTHONPATH) a importé `Pytheas\` et créé `Pytheas\monde\manche\carte\` (14 rendus et leurs clés) à 00:59. Le dossier n'existait pas avant ; je l'ai retiré dans la minute. Rien d'autre n'a été écrit hors des zones permises.
## Non vérifié
- Exécutables exportés : seule la copie a tourné, par `--application`.
- Poste sur un autre PC : transfert forcé sur ce PC.
- Port 2000 et Seine au radar, nuit, rendu compatibilité (défaut d'une installation neuve).
- Cadences et temps mesurés sur un PC chargé.
## Références
**Utilisés** : tâche `phileas_monde_reseau.md` ; `CLAUDE.md` ; journaux `phileas_monde_tuiles.md`, `pytheas_monde_tuiles.md`, `radar_fenetre_fine.md` ; `docs/20_instruments.md` § 6.8 ; `reseau/client_pytheas.gd`, `reseau/paquet_zone.gd`, `poste/arguments.gd`, `poste/applications.gd`, `poste/passerelle_3d.gd`, `poste/vue3d/decor_tuiles.gd`, `poste/ecdis/ecran_ecdis.gd`, `poste/radar/ecran_radar.gd`, `poste/appareils/appareil_fe700.gd` ; `navires/ferry_eflexer/navire.toml` ; scripts du scratchpad `monde_reseau\` (`essai.gd`, `run.ps1`, `cotes.py`, `planche.py`).
**Utiles** : `PROTOCOLE_RESEAU.md` (fichier, fichier_morceau) ; `docs/30_monde.md` § 7.12 ; `docs/50_postes.md` § 11.


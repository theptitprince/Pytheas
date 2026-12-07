<!-- ETDEL © 2026 — compte rendu de la tâche pytheas_scenarios_manche -->
# Scénarios du Havre et de Port 2000 sur le monde `manche` (23/11/2026)
`chantiers\pyramide`, `chantier/pyramide` : 8f15b46 → **16148ac** (pas de push, pas de fusion ; `manche_chalutier_maquette.toml` non suivi, non commité). Monde 1c1ef0a3d43e. Code de la copie vérifié (`pytheas.__file__`). Scripts au scratchpad `scenarios_manche\`.
## 1. Les trois scénarios (commités)
- `le_havre_eflexer_maquette`, `port_2000_eflexer_maquette`, `port_2000_eflexer_eure` : `zone = "manche"`, positions WGS84 inchangées, `maree_m` et son commentaire remplacés par les cinq lignes demandées (coefficient 95, « Le Havre », PM à 0 h). Aussi mis d'accord : en-tête « Zone : », et « niveau à mi-marée » de la description (devenu faux).
## 2. Départs (E-Flexer, d = 6,4 m, marée VE du monde ≈ 7,93 m au-dessus du ZH ; coque échantillonnée tous les 0,25 m, 284 obstacles de contact + 11 obstacles du monde)
- Le Havre : cote 15,10 m, eau sous quille 16,6 m ; plus proche face, défense ou bouée 229,7 m (LHV-BOYCAR-0001) ; obstacle du monde 521,5 m (LHV-WRECKS-0001).
- Port 2000, chenal : cote 15,10 m, sous quille 16,6 m ; 240,9 m (PDM-BOYLAT-0007) ; obstacle du monde 1 284 m.
- Bassin de l'Eure : cote 4,10 m (chenal de 4,0 m), sous quille 5,6 m (2,5 m sous l'ancienne marée de 4,79 m) ; plus proche : **51,6 m, Quai de la Guinée** ; obstacle du monde 1 246 m.
- Aucun ne touche, aucune pénétration, aucun départ à terre. Surélévation calculée au pas 0 : 7,93 m (Havre), 7,94 m (Port 2000, Eure).
## 3. Chargement et 30 s
- Les trois se chargent et tournent 30 s (.venv, ports 47310/47311) : 0 anomalie, aucune alerte de trace, aucun figeage, calcul moyen 1,2 à 1,6 ms, retard max 8,6 ms. Le chenal avance de 8 nœuds, l'Eure reste à 0.
## 4. Essais hors git (dans la copie ; ceux de `Pytheas\tests` n'ont pas été touchés)
- `tests/noyau/test_monde_pyramide.py` : retirés `test_fonds_egaux_aux_zones` (×2) et `test_memes_quais` (sans objet) ; ajouté `test_depart_des_scenarios_en_eau_sans_contact` (×3 : en eau, sans pénétration, sous quille > 0, marée ≈ 7,9 m). `test_format_1_inchange` lit encore `le_havre` : sauté (zone absente), à retirer si le format 1 disparaît de `zone.py`. 8 passés, 1 sauté.
- `tests/hydro/test_quai_monde.py` et `tests/noyau/test_monde_carte_radar.py` (absents de la copie : recopiés de `Pytheas\tests` avec `hydro\__init__.py` et `conftest.py`) repointés sur `manche` : fonds jamais moins profond (boîte du Havre et de Port 2000, n 470 000–473 000, e 600 000–606 000 : sur toute l'emprise de `manche` la carte n'a pas le niveau 25 m, 471 points sur 100 000 diffèrent de 0,11 m au plus), session d'ETDEL du pas 76 933 (≥ 13 m sous quille), faces de quai (32 faces, 15 144,3 m, mesure sur `manche`), une carte S-57 par cellule (14), terre et bâti du radar, rendus refaits. 23 passés, 1 sauté. **À la fusion : recopier ces trois fichiers et `conftest.py` de hydro dans `Pytheas\tests`.**
## 5. Autres références à `le_havre` ou `port_2000` (`git grep`)
- `pytheas/commun/zone.py:743` : commentaire du chemin « format 1 » (ancien découpage) ; code du format 1 toujours là.
- `pytheas/commun/exemples_protocole/scenario_supprimer.json` : « entree_le_havre », nom de scénario sans rapport.
- `manche_eflexer_maquette.toml` : mention de `le_havre_eflexer_maquette` dans son en-tête (historique de copie).
- Hors git, `Pytheas\tests\scenarios\test_trafic_a_quai.py` (non touché, hors tâche) : fixtures `port_2000` et `le_havre`, positions et faces de l'édition 3 : à repointer ou retirer avec les zones.
## Non vérifié
- Banc complet et suite complète non lancés ; aucune cabine branchée ; bassin de l'Eure : plan d'eau propre inexistant, la marée est celle de la mer.
## Références
**Documents utilisés** : `CLAUDE.md` ; tâche `pytheas_scenarios_manche.md` ; journal `pytheas_monde_tuiles.md` ; `zone.py`, `contact.py`, `maree_monde.py`, `bibliotheque.py`, `geo.py`.
**Documents utiles** : `docs/00_cadre.md` § 4.8 ; `docs/30_monde.md` § 7.12 ; `docs/50_postes.md` § 9, § 10.

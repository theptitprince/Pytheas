<!-- ETDEL © 2026 — journal de validation : banc des trois navires à largeur publiée, avant/après -->
# Banc largeurs publiées (1/12/2026)
Avant : Pytheas main (355d04f, au-dessus de fb95429). Après : copie `largeurs_publiees` (b3054aa). `--complet --rapport`, trois navires : 42 essais, 144 critères conformes, 0 non conforme des deux côtés. Rapports : scratchpad `banc_larg\avant` et `apres`.
- Côte d'Opale : inchangée (A_F seul, ±0,01° au pilote). Barfleur : A′ 3,44→3,45, D′ 3,52→3,51, zz 20/20 13,5→13,7°, arrêt 3,12→3,19 L, urgence machine 7,0→7,4 s. Pride : D′ 3,48→3,49, zz 20/20 13,2→13,1°, arrêt 3,22→3,17 L. Tous expliqués par la largeur (masse, Y′, R′, A_E/A_0).
- Roulis Côte d'Opale (calcul, 3DDL au banc) : T = 2π·k_xx·B/√(g·GM), k_xx 0,458, GM 2,32 : 15,4 s → 16,8 s (+8,8 %), I_xx +18,4 %.
- Pilote Barfleur, nouvelle fiche, huit cas du § 6.9 : 2,0/0,71 conforme (dépassement 1,73°, tenue 86 s, course 187°) ; 1,41/1,41 conforme (1,64°, 118 s, 171°) ; 2,0/1,41 conforme (1,15°, 82 s, 191°) ; 1,41/0,71 non conforme (2,40°). Optimum plat : trois réglages conformes ; 1,41/1,41 est le plus calme mais à 2 s du seuil de tenue, 2,0/1,41 a la meilleure marge.
- Empreintes (`tests\banc\empreintes_reference.json`, suivi dans git, copie `largeurs_publiees`) : relevées pour les trois navires seulement ; Barfleur et Pride changées, Côte d'Opale identique.
## Références
Documents utilisés : `journal\largeurs_publiees.md`, `docs\10_physique.md`, `docs\20_instruments.md` § 6.9.

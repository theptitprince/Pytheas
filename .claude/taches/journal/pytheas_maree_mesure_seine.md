<!-- ETDEL © 2026 — journal de la tâche pytheas_maree_mesure_seine (agent capteurs, 22/11/2026) -->
# Mesure de la marée du monde avec les vrais fichiers de la Seine (`chantier/maree_monde`, dedc876, aucun code changé)
Monde `manche`, scénario sans `maree_m` (E-Flexer à 606 000 / 465 800, cap 100°, 8 nd) ; vrais fichiers = `chantiers\maree_seine\maree` (62 nœuds, ~7 300 sommets de contours).
| Mesure | Vrais fichiers | Jeu d'essai | Sans marée du monde |
|---|---|---|---|
| Pas physique, 3 000 pas (budget 20 ms) | moy. 1,44 ms, p99 2,1, max 2,9 | 1,20 ms, max 2,5 | 0,79 ms, max 1,4 |
| Lot radar 6 M, Port 2000 (moy., 7 lots, ~30 ms) | **5 176 ms** (max 6 641) | 21 à 24 ms (max 89) | 12 ms |
| Lot radar 6 M, Seine 625 000 / 469 000 | **3 188 ms** (max 3 829) | 28 à 33 ms (max 126) | 15 ms |
- **Pas : tient** (7 % du budget). Session de 30 s au serveur : 1 223 µs moyen, 2 485 max, retard max 9,5 ms.
- **Radar : ne tient pas**, 100 à 200 fois le budget. Méthode du compte rendu radar (`calculer_lot`, 5 pas de 0,1 s), mesurée en processus unique ; préparation 8 à 10 s comme avant.
- **Profil** (cProfile, 2 lots, 14,0 s) : `champs.py:poids_zone_points` 12,7 s (91 %), appelé 24 fois par `maree_monde.evaluer` (masques et plans d'eau) ; le reste : `_eau_libre` 0,96 s, `maree.reperer` (fleuve) 0,57 s, `bilineaire` 0,29 s. La fonction est dense : matrice points × sommets de tout contour (`np.roll`, `hypot`, `clip`), donc coût ∝ points × sommets ; le jeu d'essai n'a que quelques dizaines de sommets, le vrai en a ~7 300 (un contour de 751, deux masques de 611 et 244).
- **Rejeu** avec la variable posée : IDENTIQUE au bit près (31 lignes de trace, 1 500 pas, 4,5 s). Sans la variable : rejeu refusé avec son motif (échoué au départ), comme le prévoit le compte rendu `pytheas_maree_monde.md`. L'option `--enregistrements` n'existe pas au rejeu ; la session se donne par son chemin.
- **Sessions écrites** : une seule, `essais_maree\enreg\sessions\2026-11-22_022150_seine_maree_monde` (écrite par `--enregistrements`) ; rien dans `Pytheas\enregistrements`. Scénarios et scripts dans `essais_maree\` : `seine_maree_monde.toml`, `seine_sans_maree.toml`, `mesure_pas.py`, `mesure_radar.py`, `profil_radar.py`.
- Non fait (hors tâche) : aucune correction ; pas de profil du pas, sous le budget.

## Références
Utilisés : la tâche ; comptes rendus `pytheas_maree_monde.md` et `pytheas_maree_radar.md` ; `essais_maree\radar_maree.py`, `radar_nonregression.py` ; `environnement/champs.py`, `maree_monde.py`.
Utiles : `docs/20_instruments.md` § 6.3 ; `docs/00_cadre.md` § 4.8.

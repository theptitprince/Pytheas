<!-- ETDEL © 2026 — journal monde_tuiles15_contour_estuaire (agent monde_3d) -->
# Tuiles de 15 sur le contour de l'estuaire (26/11/2026)
- **Ajoutées (38)**, `config/monde.toml`, bloc daté avant Antifer, listées par la règle (`pyramide.tuiles_du_contour` sur seine_estuaire, moins l'existant) : y11191: 16401-16402, 16408-16410 ; y11192: 16392-16408 ; y11193: 16392-16403, 16407-16408 ; y11194: 16408-16409. Zone embouchure_seine : 212 → 250 tuiles de 15.
- **Contrôle** : assertion dans `_controle_monde` (`outils/monde_3d/pyramide.py`, lancé par `pyramide --controle`) : pour chaque maître de la zone ayant une fiche `config/zones/<m>.toml`, contour ⊂ tuiles_15. Avant l'ajout : échoue sur seine_estuaire (38 tuiles non listées) ; après : passe sur les cinq maîtres fins (le_havre, port_2000, seine_estuaire, antifer, havre_bassins) ; règle 2 tenue.
- **Vérifié** : SES-DRGARE-0004 (18 tuiles) et 0005 (7) à 100 % dans des tuiles de 15 listées ; aucune tuile de 13, 11 ou 9 à ajouter (porteurs présents, règle 2 tenue).
- **Mères de 13 des 38** (7) : (4098,2798), (4099,2798), (4100,2797), (4100,2798), (4101,2798), (4102,2797), (4102,2798), toutes déjà listées.
- **Commit** sur `chantier/fusion_seine` (voir `git log -1`), sans push ; `code` dupliqués dans `config/zones` : aucun. Rien écrit dans `build\`.
- Décision du 17/11 « chenal au 13 » en attente de confirmation d'ETDEL ; si maintenue, retirer ces tuiles (donnée seule).

Références : `docs/30_monde.md` § 7.5.2 et § 7.12.1 ; journaux `monde_contrat_grilles_options.md`, `monde_ecarts_estuaire_recette.md`.

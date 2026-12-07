<!-- ETDEL © 2026 — journal de la tâche monde_code_base_large_hague (agent monde_socle, voie de l'extrême sud, 24/11/2026) -->
- **Changement** : `config/zones/base_large_hague.toml`, `code = "BLHG"` (BLHA était aussi celui de `base_large_havre`, rang 50) ; BLHG est libre dans `config/zones/` ; seul le code change.
- **Maître et dérivés** : base_terre, base_fonds, derives et exporteur refaits deux fois. `maitre.gpkg` (identique à git), `mnt_maitre.tif` et `XX3LHAGU.000` (édition 1) gardent les mêmes octets ; géométries et MNT inchangés, les identifiants n'étant pas écrits dans le maître.
- **Bruit hors cellule** : `derives_u3.gpkg` n'est pas reproductible d'une passe à l'autre (déjà avant) ; `mnt_origine.png` et `CATALOG.031` de `build/enc` diffèrent du build copié (CRC périmé de XX3BESIN), mais les 22 cellules restent aux mêmes octets.
- **Coutures** (`base_couture`) : XX3LHAGU avec XX3HAGUE (base_hague) et XX3LCOSQ (base_large_cosqueville), sorties avant et après identiques au octet.
- **Monde** : `grilles --controle`, `monde --tuile 9/253/174 --controle`, `donnees_moteur --monde --controle`, `paquet --monde --controle` passés. Version **ad968053e043 inchangée** (891 fichiers, 22 cellules) : le monde est aux mêmes octets. Recette CONFORME, 0 échec sur 332 ; preuve 27/27 ; `paquet` relancé : même version, disque = manifeste.
- **Doublons d'identifiants entre maîtres** : le maître ne portant pas le code, ils ne changent pas ; pas de contrôle séparé lancé.
- **Commit** sur `chantier/manche_ext_sud` : un seul, fiche seule (sans MNT) ; il porte aussi le changement demandé en ajout (passes et coutures), qui ne touche aucun fichier.
- **Non fait ni vérifié** : `monde --controle` complet, `captures`, effet de BLHG sur les identifiants dans le moteur (rien ne les écrit aujourd'hui), contrôle explicite des doublons.

## Références
- **Utilisés** : tâches `monde_code_base_large_hague`, `monde_voies_regles` ; journal `monde_base_253_174` ; `docs/30_monde.md` § 7.3.7.
- **Utiles** : `docs/90_organisation.md` § 14.6.

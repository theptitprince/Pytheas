<!-- ETDEL © 2026 — journal de la tâche monde_cellules_bases (agent monde_s57, 21/11/2026) -->
# Cellules des fenêtres de base
- **Cause de l'arrêt sur M_COVR** : la latitude du bord Sud (borne de la tuile, 49,38237278700955° N) tombe à 0,87 unité au-dessus d'une ligne de la grille de 1e-7°. Deux écarts s'y ajoutent : les sommets de la fiche sont arrondis au centimètre (± 0,45 unité), et l'exporteur ajoute des points sur les cordes du côté (densification à 200 m, l. 542), jusqu'à 8,4 mm au nord du parallèle (0,76 unité). Le côté tombait donc sur trois latitudes entières (…727 à …729). 49,75° N tombe sur la grille : c'est pourquoi FECAM et DIEPP passent.
- **Correction à la source** : `[fenetre].sud` = 49,3823727, la borne portée sur la grille vers le Sud (8,7 mm : la fenêtre couvre toute la tuile).
  - Contour et `maitre.gpkg` refaits, mêmes octets aux deux passes ; MNT de base inchangé, même empreinte.
  - Coutures avec `base` et `base_dieppe` passées.
  - Tolérance de l'exporteur inchangée : ce n'était pas un arrondi inévitable.
- **XX3SAVAL** : édition 1 du 20/11/2026, 163 852 octets, 267 objets, md5 `758667c392d9c6e2f58b9a78b9418016` aux deux passes (rang 7 dans le monde : `64a57a82…647d`). Elle n'a aucune sonde : aucun carré de 3,6 km n'est en eau. Les autres cellules gardent leurs octets, dans `build/enc` comme dans le monde.
- **ENC_ROOT du monde** : rangs 5, 6 et 7 dans l'ordre de production (`base_fecamp`, `base_dieppe`, `base_seine_aval`) ; Antifer prendra le rang 8.
  - Les trois fiches ont leur `[mentions]`, d'après leur `[sources]` et le registre.
  - Résultat : 8 cellules, toutes identiques à leur édition au FIDN près.
  - Les commentaires « toute à terre » et « seule base a un rang » de `monde.toml` sont corrigés.
- **Monde 36c2d18cc422** :
  - `grilles` : deux passes, 168 tuiles.
  - `monde` en entier, 936 s, lancé en arrière-plan (plus de 10 min) : 339 fichiers, deux passes aux mêmes SHA-256.
  - `controler_ouvrages` échoue toujours sur les 106 écarts anciens ; je l'ai consigné par un enveloppeur sans arrêter les contrôles qui suivent. Placements et habillage passent. Sol de `le_havre` : 466 points à une unité de couleur près, l'écart déjà relevé.
  - `donnees_moteur` et `paquet` : deux passes, mêmes octets. **Recette CONFORME 80/80** (38 avant : les trois fenêtres ont désormais leur recette). **Preuve 27/27.**
- **Pour l'agent principal** :
  - `base_couture` s'arrête sur une fenêtre sans sonde (`base_couture.py` l. 186, hors de mon périmètre). J'ai rejoué sa partie MNT à part : elle passe.
  - Mon premier lancement du monde, sans garde `__main__`, a démultiplié les processus. Je l'ai arrêté (mes processus seuls) ; le second lancement a tout réécrit.
- **Vue** : `captures\monde_base_256_174\cellules\XX3SAVAL_cellule_u3.png`.
- **Commit** `39cd44f` sur `chantier/3D` : 5 fichiers, aucun MNT.

## Références
Utilisés : tâche `monde_cellules_bases.md` ; journaux `monde_seine_eau_maree`, `monde_base_256_174` et `monde_plusieurs_bases` ; `docs/30_monde.md` § 7.3.5, 7.5 et 7.12 ; `exporteur.py`, `base_terre.py`, `base_couture.py`, `paquet.py`, `monde.py` ; `sources/registre.csv`. Utiles : S-57 éd. 3.1, App. B.1 § 2.2 ; `docs/90_organisation.md` § 14.6.

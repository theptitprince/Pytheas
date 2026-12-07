<!-- ETDEL © 2026 — compte rendu de la tâche monde_derives_bord_terre (agent monde_s57) -->
# Bord des terres (R1, issue b) et rabattement de `sans_doublons` : commités sur `chantier/fusion_seine` (27/11/2026)
- **R1, commit 00eae00.** Dans `outils/monde_s57/derives.py`, la fonction `dans` (l. 137-142) vaut `contains_xy(buffer(forme, GRILLE))`. Elle s'applique aux terres du maître et aux cales seules (l. 336-338). Les `terres_voisines` et la boîte de `sans_voisines_hors_patch` restent strictes. À la l. 473, `dedans &= ~terre`.
  - Essai `essai_derives.essai_centre_sur_le_bord` : un centre sur une arête de LNDARE, ou à 2·10⁻¹¹ m d'une arête à 45°, est à terre.
  - Première version, qui s'appliquait aussi à la limite du patch : arrêtée à antifer. Trois morceaux y bougeaient, de 110 à 600 m de toute terre, dont l'estran passé à 0 m. Avec l'issue (b), antifer ne change plus.
- **Effet par zone** : passes en dossier temporaire, comparées objet par objet à `build\derives` (bandes 5 et 4, chiffres égaux) :

| Zone | Estran retiré / ajouté | Écart DRVAL1 max | DEPCNT changées | SOUNDG changées |
|---|---|---|---|---|
| port_2000 | 100 / 0 m² | 8 m (classe d'estran −8 à 0 → 0) | 2 | 0 |
| le_havre | 0 / 0 (une DEPARE de 0 m bouge de 0,8 mm, 0,009 m², au bord d'une terre ou d'une cale, 603 528 / 470 971) | 0 m | 0 | 0 |

- **port_2000** : une face d'estran de 100 m² (DRVAL1 −8, classe d'estran) au pied de la côte naturelle LNDARE PDM-LNDARE-0001 (plage, 609 392 / 468 096) passe en 0-2 m. À côté, 76 m² passent de 0-2 à 2-5 m. Les deux isobathes 0 et 2 m sont retracées.
- **Inchangées, objets égaux** : antifer, havre_bassins, seine_estuaire, essai et les 26 bases.
  - Repassés avec le code final : antifer, le_havre, port_2000, seine_estuaire. Ce sont les seules zones où l'issue (b) diffère de la première version : ce sont celles qui ont la clé `sans_voisines_hors_patch`, et pour le_havre il n'y a aucun centre au bord de ses terres voisines.
  - Les octets diffèrent seulement parce que `build\` est daté d'avant ab3f19c (date fixe).
  - Pour essai, `build\` date du 12/11 : HEAD donne déjà +10 SOUNDG.
- **Rabattement de `sans_doublons`, commit 78fcd81.** `derives.py` l. 156-170 : un sommet libre à moins de 5 mm d'un sommet du maître est ramené sur lui (STRtree, `query_nearest`) avant la décision. L'arbre est construit l. 405.
  - Essai `essai_bout_pres_du_maitre`, qui échoue sans le rabattement.
  - base_poole (91dfe2e, copié dans le scratchpad) passe le contrôle du groupe 1 avec ce seul commit. Le rabattement ne change aucune des 37 sorties de cette copie : aucun sommet libre n'y est à moins de 5 mm d'un sommet du maître.
- **Fusion** : a73a362 (paire de fermeture de l'anneau traitée en cycle) n'est pas un ancêtre de cette copie. Il y aura un conflit dans `anneau`, à résoudre en gardant les deux corrections.
- **Non vérifié** : l'exporteur et les cellules après ces changements. Rien n'a été écrit dans `build\` ni dans `maitres\`.

## Références
**Documents utilisés** : `.claude/taches/monde_derives_bord_terre.md` ; journaux `monde_seine_aval_estrans.md` et `monde_mesures_253_172.md` ; `outils/monde_s57/derives.py` et `essai_derives.py` ; `config/zones/*.toml` ; `build/derives/*` ; `maitres/port_2000/maitre.gpkg`. Chantier `manche_angl_ouest_253` (91dfe2e), lu seulement.
**Documents utiles** : `docs/30_monde.md` § 7.8.2 et § 7.10.1 ; documentation de shapely (`contains_xy`, `buffer`, `STRtree.query_nearest`).

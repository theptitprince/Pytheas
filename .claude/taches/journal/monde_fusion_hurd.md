<!-- ETDEL © 2026 — journal de la tâche monde_fusion_hurd (agent monde_s57, 25/11/2026) -->
# XX3LHURD dans `chantiers\fusion_seine` (tête 2c34f00) : cellule neuve, aucune autre cellule changée, aucun commit

## Fichiers copiés
- `maitres\base_large_hurd\mnt_maitre.tif` depuis `chantiers\manche_angl_ouest` (non versionné, `.gitignore` l. 22) : SHA-256 `c5edb927…4a`, égal à `empreinte` de la fiche.
- `maitre.gpkg` : versionné, SHA-256 `a9642652…`, égal à celui de la voie ouest. Fiche égale à celle de 674e3b3.
- `build\derives\base_large_hurd` : non copié, refait par `derives`.
- Sources téléchargées lues hors de la copie : aucune par `derives` ni `exporteur` (le MNT et le maître suffisent). La fiche nomme, sous `sources\`, l'extrait OSM Geofabrik basse Normandie et le MNT HOMONIM NM/PBMA, absents de la copie ; seules `base_terre` et `base_fonds` les liraient pour refaire le MNT, non lancés.

## Essai de la marée
`outils/monde_socle/maree_plans_eau_essai.py` : « essai porte_mer et controle_zone : ok », « essai portes_livrees : ok ».

## Cellules
`derives` puis `exporteur` sur `base_large_hurd`, `base_large_hague`, `base_large_neville`, `base_large_wight`, deux passes : mêmes octets (SHA-256 de tout `build\enc\ENC_ROOT` comparés). Tous les contrôles de l'exporteur passés (raccord de la bande 3 avec XX3LHURD sans trou, fond jamais plus profond que le MNT sur 792 568 mailles, 44 sondes).

| Cellule | Avant | Après | État |
|---|---|---|---|
| XX3LHURD | (absente) | 08168f2f4c9e | neuve, attendue |
| CATALOG.031 | 88edba7240fa | a1f0f0068f11 | changé, attendu : 35 entrées (34 + XX3LHURD) |
| les 34 autres | table de l'estuaire | identiques | inchangées (dont XX3LHAGU, XX3LNEVI, XX3LWIGH, XX3LBARF) |

- Comparaison à la table de `monde_fusion_seine.md` : le catalogue d'avant, 88edba72, est bien celui de la table ; aucune cellule inattendue.
- **XX3LHURD de la voie ouest** : `chantiers\manche_angl_ouest` n'a plus de cellule de `build\enc` ; seule subsiste celle de `build\monde\ecdis\ENC_ROOT` (SHA-256 `f967abbf…`, même taille, 99 512 octets). Les 429 octets qui diffèrent sont des triplets isolés ; même nature de différence sur XX3LWIGH, que la fusion ne change pas (`7395d4ed…` dans le paquet, `4be753f0…` ici, égale à la table). Cause retenue, non démontrée octet par octet : le paquet du monde renumérote les FIDN par rang (`paquet.py`, l. 22), l'exporteur seul non. L'égalité demandée ne peut donc pas être prouvée avec ces fichiers.
- CRC du catalogue : contrôle de l'exporteur passé (35 entrées lues dans `CATALOG.031`) ; CRC non relus à part.

## Contrôles
- `grep -h '^code' config/zones/*.toml | sort | uniq -d` : vide.
- **Recette par zone de `base_large_hurd` : non exécutable.** `recette --zone` lit l'ancien découpage (`build/godot`, clé `niveaux`) et s'arrête en `KeyError: 'niveaux'` sur toute base (même erreur avec `base_large_wight`) ; `recette --monde` demande la chaîne du monde, que la tâche interdit (`build\monde\ecdis` ne contient pas XX3LHURD).

## Commit
Aucun : `git status` vide (la cellule, les dérivés et le MNT sont dans `build\` ou ignorés, la fiche et le maître étaient déjà dans 188756d).

## Non vérifié
- Égalité octet à octet de XX3LHURD avec celle de la voie ouest avant paquet (voir plus haut) ; à rejouer par la chaîne du monde, où le paquet doit redonner `f967abbf…` si le monde 97b884167e07 est reproduit.
- Recette et preuve de la tuile ; défaut décrit par le raccord 253/173 (éclat d'isobathe XX3LWIGH) non traité.
- Sources téléchargées absentes de la copie ; MNT non refait depuis elles.

## Références
- **Utilisés** : tâche `monde_fusion_hurd` ; journaux `monde_fusion_seine`, `monde_base_253_173`, `monde_raccord_253_173` ; fiches `base_large_hurd`, `base_large_hague`, `base_large_neville`, `base_large_wight` ; `exporteur.py`, `derives.py`, `paquet.py`, `recette.py`, `maree_plans_eau_essai.py`.
- **Utiles** : `docs/30_monde.md` § 7.3.5, 7.8.3, 7.10.1 ; `docs/90_organisation.md` § 14.6.

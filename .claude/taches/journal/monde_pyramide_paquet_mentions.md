<!-- ETDEL © 2026 — compte rendu de la tâche monde_pyramide_paquet_mentions (agent monde_s57) -->
# mentions.md et paquet.json du monde (17/11/2026)
Copie `chantiers\3D`, rien commité. `build/monde/tuiles/` et `remarquables/`, `Pytheas\` : non touchés (Pytheas lu seulement).

## Lignes changées
- `generer.py` : `sceller` et `controler_manifeste` écartent `paquet.json` comme `manifeste.json` (2 lignes).
- `paquet.py` : `_registre` (registre lu une fois, `mentions` inchangée), `_fiches_maitres`, `mentions_monde`, `_dossiers_sans_jeu`, `_ecrire_racine` (mentions, scellement, `paquet.json`), `_produire` (une passe), `_controler_racine` ; `monde` arrête sans `build/monde/monde.json`, passe deux fois sur cellules et fichiers de racine.
- `base.toml` et `seine_estuaire.toml` : table `[mentions]` ajoutée (rien d'autre). `donnees_moteur.py` : inchangé ; il ne lit ni `ecdis/` ni `mentions.md` et son contrôle du manifeste passe par `controler_manifeste` (qui écarte désormais `paquet.json`).

## Tables `[mentions]` (relevé du 17/11/2026, jeux tous au registre)
- `base` (7 jeux) : `osm_geofabrik_basse_normandie` et `_haute_normandie` ([sources].osm ; SORIND « OSM … ») ; `ign_rge_alti_baie_de_seine` (.relief) ; `shom_homonim_atlantique_nm` (.large) et `shom_homonim_atlantique` (.large_pbma, mesure d'écart) ; `shom_ram` (.ram) ; `copernicus_maree` (`maree/PM95.f32` lu par `base_fonds.py`). `autres = []`.
- `seine_estuaire` (8 jeux) : `osm_extrait_baie_de_seine`, `ign_lidar_hd_seine_estuaire`, `ign_bd_ortho_seine_estuaire`, `ign_decor_baie_de_seine` (.ortho, .relief_large), `shom_litto3d_nhdf`, `shom_homonim_atlantique`, `shom_ram` et `copernicus_maree` ([niveaux]) ; SORIND du maître : OSM, BD ORTHO 20 cm, LiDAR HD, Litto3D, carte du SHOM. `autres` : carte raster du SHOM (vues du 15/11/2026, niveaux 10 et 8), comme au Havre.

## Sortie réelle de `paquet --monde --controle` (2 min 11 s, 170 « ok », sortie 0)
- Deux passes : `ok : deux passes, mêmes octets (5 cellules, mentions.md, paquet.json, manifeste.json, monde.json)`.
- `ok : mentions(le_havre)` et `mentions(port_2000)` : mêmes octets que `Pytheas\monde\<zone>\mentions.md`.
- `ok : mentions.md : attribution et licence du registre des 21 jeux des 4 maîtres` ; sources hors registre présentes ; `ok : dossiers de sources/telechargements/ de chaque [sources] : un jeu de [mentions] ou autres les explique`.
- `ok : paquet.json : format 2, monde manche, version 76fad96ee4be = celle de manifeste.json et de monde.json` ; cellules = les 5 `.000` de ENC_ROOT, édition relue ; date 2026-11-15 ; `paquet.json absent du manifeste ; mentions.md et ecdis/ dedans`.
- `ok : manifeste.json complet et exact : les 640 fichiers livrés et eux seuls` (108 170 854 octets), version 76fad96ee4be. Contrôles de la tâche précédente (cellules, FIDN, raccords) toujours passés ; XX3SEINE n'a pas de cellule de référence dans `build/enc`.
- SHA-256 : `mentions.md` 715433b9…, `paquet.json` 147a7b9d…, `manifeste.json` d7c29554…, `monde.json` 44a9f405….

## `paquet.json`
`format` 2, `monde` « manche », `date` 2026-11-15, `version` 76fad96ee4be, `recette` null, `cellules` : XX3SEINE (base, éd. 1), XX4LHAPP et XX5LEHAV (le_havre, éd. 3), XX4P2APP et XX5P2000 (port_2000, éd. 3).

## Douteux ou non vérifié
- Seine estuaire : pas de cellule (dérivés absents), mais ses jeux sont dans `mentions.md` (maître de `[maitres]`) ; à reprendre quand ses cellules existent.
- `recette` null : `shortcut:` en commentaire (rapport `build/recette/manche/` à venir, tâche 9).
- Contrôle des dossiers : règle par préfixe de dossier du registre (`fichiers`), donc large pour `osm_geofabrik` (un jeu du dossier suffit) ; seul `[sources]` est lu (pas `[fonds.carte]`).
- `edition` écrite en entier (lue « 1 »/« 3 » par le lecteur) ; `donnees_moteur --monde` relancé après `paquet` changerait la version de `monde.json` seulement si un fichier change, mais `paquet.json` serait périmé : toujours relancer `paquet --monde` en dernier.
- `generer.py` est en CRLF (inchangé) ; ligne du `sceller` à 125 colonnes.

## Références
### Documents utilisés
- `.claude/agents/monde_s57.md`, `CLAUDE.md`, `.claude/taches/monde_pyramide_paquet_mentions.md`, `journal/monde_pyramide_cellules.md`.
- `docs/30_monde.md` (§ 7.4.3, 7.8.1 étape 12, 7.10.1, 7.12.1 « Racine du monde ») ; `config/monde.toml` ; `sources/registre.csv`.
### Documents utiles
- `outils/monde_socle/base_fonds.py` (sources de la base) ; `Pytheas\monde\le_havre\mentions.md`, `port_2000\mentions.md`.

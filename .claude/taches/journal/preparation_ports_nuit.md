<!-- ETDEL © 2026 — journal : préparation des ports, lot de la nuit du 18 au 19/12/2026 -->
# Préparation des ports, nuit du 18 au 19/12/2026

Tâche : `.claude/taches/preparation_ports_nuit.md`. Chantier `chantiers\preparation_ports`, branche `chantier/preparation_ports`. Mo = 10⁶ octets.

## Lot 1 — jeux communs étendus au Sud (18/12/2026, 17 h 05 à 17 h 50)

### Fait
- **Table de `Pytheas/monde_production/outils/monde_socle/telecharger.py`** : un bloc nouveau à la fin de la table, cinq jeux sous des noms et des dossiers nouveaux. Aucune boîte de jeu existant ni `config/region_manche.toml` changée. Bande commune : 47,0° N (limite Sud provisoire, `docs/30_monde.md` § 7.1) à 48,3° N (Sud de `[emprise]` de `region_manche.toml`) ; Est 1°27′ O, bord Est de la boîte (c) du journal `preparation_ports.md` § 6, qui prend Nantes (le § 7.1 ne chiffre pas cette borne). Ouest du RGE ALTI à 5,0° O, vérifié après coup : les deux colonnes de dalles les plus à l'Ouest (x = 90 000 et 100 000) sont toutes en mer, la terre commence à x = 110 000 ; la colonne Est (x = 370 000) a de la terre dans ses 17 dalles, la boîte coupant la terre à l'Est de Nantes, à dessein.
- **Défaut `noaa_wmm2025` corrigé** : la ligne rangeait sous `noaa_wmm/` ; elle range sous `noaa_wmm2025/`, et la table nomme les quatre fichiers du jeu au registre (motif `noaa_wmm2025/*`) ; adresses prises dans `variation_wmm.md` (références), essayées par requête d'en-tête le 18/12/2026 : quatre réponses 200, tailles égales à celles du disque (l'adresse du rapport s'écrit « WWM_Report_2025.pdf », le fichier rangé « WMM_Report_2025.pdf »). Corriger le dossier seul ne suffisait pas : le contrôle compare les fichiers de la table à ceux du motif du registre (4 contre 1).
- Lecteurs de ce chemin cherchés (`git grep noaa_wmm`, `git grep WMM2025COF`) : aucun code ne lit `noaa_wmm/` ni `noaa_wmm2025/` ; `pytheas/commun/wmm2025.py` porte le WMM.COF copié et ne cite le jeu qu'en commentaire, `tests/capteurs/test_variation_wmm.py` aussi ; le reste est dans des journaux. La ligne du registre (script « curl sans compte ») n'est pas changée.
- **Téléchargés, rangés dans `telechargements\`, inscrits au registre** (`python -m outils.monde_socle.registre`, 17 h 38–17 h 42) :

| Jeu | Contenu | Fichiers | Octets |
|---|---|---|---|
| `osm_overpass_bretagne_sud` | `seamark:type`, 47,0–48,3° N, 6,5–1,45° O, quatre boîtes (colonnes de `osm_overpass_manche`) ; 6 024 objets balisés, base OSM du 18/12/2026 16 h 31–16 h 34 UTC | 4 | 3 273 929 |
| `ign_rge_alti_bretagne_sud_25m` | RGE ALTI à 25 m, dalles de 10 km de la boîte 47,0–48,3° N, 5,0–1,45° O, même grille que `ign_rge_alti_manche_25m` ; 308 avec terre, 185 toutes en mer, 10 déjà dans `ign_rge_alti_manche_25m` (rangée de 48,3° N et Sud de Brest) | 493 | 315 520 000 |
| `copernicus_dem_glo30_bretagne` | GLO-30, dalles N48 W004, W005, W006 et N47 W005, W003, W002 (journal § 6, point 4) ; aucune absente du service | 6 | 139 067 866 |
| `emodnet_bathymetrie_bretagne` | WCS `emodnet__mean`, 47,00–49,00° N, 5,25–1,40° O | 1 | 33 555 072 |
| `shom_atlas_courants_2d_finistere` | atlas du SHOM Finistère 500 m, Iroise 250 m, rade de Brest 100 m, port de Brest 30 m, pas de 5 min ; boîte du XML 5,56–4,22° O, 47,63–48,89° N ; seul le XML est extrait (motif `*.xml`), les quatre `.nc` (1,36 Go décompressés) restent dans l'archive | 1 | 776 319 186 |

Total : 1,27 Go. Atlas : la liste du jeu de données du SHOM sur data.gouv.fr (lue le 18/12/2026) en compte sept : Pas de Calais, Manche, Baie de Seine, Golfe normand-breton, Bretagne Nord, Finistère, Gascogne. Finistère était le seul qui manquait à l'Ouest ; Manche (43,8 Mo, maille non lue) n'est pas pris, la zone ayant des atlas plus fins. L'Iroise et Brest ont désormais un atlas fin. Au Sud de 47,63° N (Lorient, la Loire), seul Gascogne couvre, à 2 km de maille (journal § 6) : aucun atlas fin pour Lorient ni pour la Loire. Gascogne, Bretagne Nord et Golfe normand-breton, téléchargés le 18/12 par les sessions de port, restent hors de la table : les y mettre changerait la colonne `script` de trois des 321 lignes.

### Vérifications
- Essais de l'outil : `telecharger.py` n'a pas d'essai dans `Pytheas/tests` ; ses contrôles sont dans `main()`. Le **contrôle sans argument passe** (« contrôles passés », code 0), ce qu'il ne faisait plus avant le lot (arrêt sur `noaa_wmm2025`). Les jeux « à télécharger » qu'il liste (`shom_natures_de_fond`, `ign_bdtopo`, `copernicus_dem`…) sont des lignes anciennes jamais téléchargées, inchangées.
- `python -m outils.monde_socle.registre` : **fini en code 1**. Le registre est écrit (326 jeux, 28 389 fichiers, 140,18 Go), puis le contrôle final s'arrête sur `osm_overpass_nantes_loire_contour` (voir les écarts).
- Registre, comparé par script au commit `0a7b91d` : les 321 lignes anciennes sont identiques (après restauration d'une ligne, voir les écarts), 5 lignes nouvelles, toutes les lignes à onze colonnes, ordre alphabétique tenu.

### Écarts et défauts trouvés (non corrigés, hors du lot)
- **`shom_raster_marine_fecamp_1m`** : le registre a recalculé son empreinte (21 → 22 fichiers, 1 341 509 → 1 373 079 octets) parce que la session de Fécamp a ajouté une vue au dossier ce soir (17 h 26). L'ancienne ligne est remise telle qu'au commit `0a7b91d` : la nouvelle vue est à inscrire par la session de Fécamp ou par l'orchestrateur (description de la ligne à compléter, puis le registre).
- **`osm_overpass_nantes_loire_contour`** (66,5 Mo, 17 h 24, session de Nantes) n'est pas au registre : le contrôle final de `registre.py` s'arrête dessus (« dossiers ni inscrits ni écartés »), après avoir écrit le registre. Non inscrit ici, faute de connaître sa requête et sa boîte.
- La ligne de Fécamp est donc en retard sur le disque (21 fichiers au registre, 22 sur le disque). Les sessions de port écrivent encore dans `telechargements` cette nuit : tout passage ultérieur du registre bougera de nouveau des lignes de port, à revoir par l'orchestrateur avant de le commiter.
- EMODnet s'arrête à 5°15′ O et Overpass va à 6°30′ O : si la région s'étend avec l'Ouest inchangé, la bande 6,5–6,0° O au Sud de 48,3° N reste sans fonds (HOMONIM s'arrête à 6,0° O, `emodnet_bathymetrie_ouest` à 48,3° N).
- Le fichier de tâche `.claude/taches/preparation_ports_nuit.md` n'a pas d'en-tête ETDEL ; il est à l'orchestrateur, laissé tel quel.
- Le registre a été passé à 17 h 38 et non à 22 h 20 : tous les téléchargements étaient finis à 17 h 37.
- Overpass était saturé à 17 h 20 (502, « at capacity ») ; le premier lancement attendait sans réponse et a été arrêté, puis relancé seul, sans faute à 17 h 32–17 h 36.
- Fichier d'essai par adresse : les quatre services (Overpass, WMS de la Géoplateforme, S3 Copernicus, WCS EMODnet) sont déjà dans la table et servaient en novembre ; le premier fichier de chaque jeu a servi d'essai, l'outil s'arrêtant au premier refus. Pour l'atlas, une requête d'en-tête par nom avant le téléchargement.
- Lecture des 112 archives Litto3D (`7z l`) : confiée par la tâche à un sous-agent de l'orchestrateur, pas à cette session.

### Non fait
- Marée Copernicus au Sud de 48,3° N : compte Copernicus Marine à ouvrir par ETDEL (journal `preparation_ports.md` § 6, point 1).
- LiDAR HD des amers de Loire-Atlantique.
- Extension de `region_manche.toml` : décision d'ETDEL.
- Fonds de la Loire du Pellerin à Nantes (aucune source ouverte lue) ; `.nc` de l'atlas Finistère non extraits.

### Commandes de reprise (depuis `Pytheas\monde_production` du chantier)
```
.venv\Scripts\python.exe -m outils.monde_socle.telecharger                       # état et contrôles, ne télécharge rien
.venv\Scripts\python.exe -m outils.monde_socle.telecharger osm_overpass_bretagne_sud ign_rge_alti_bretagne_sud_25m copernicus_dem_glo30_bretagne emodnet_bathymetrie_bretagne shom_atlas_courants_2d_finistere   # ce qui manque des cinq jeux
.venv\Scripts\python.exe -m outils.monde_socle.registre                          # empreintes, après inscription de osm_overpass_nantes_loire_contour et de la vue de Fécamp
"C:\Program Files\7-Zip\7z.exe" x -o<dossier>\extrait <dossier>\ATLASCOURANTS2D_NETCDF_FINISTERE.7z "*.nc" -r   # .nc de l'atlas, quand la marée de Brest se produira
```

## Références
Documents utilisés : `.claude/taches/preparation_ports_nuit.md` ; `docs/30_monde.md` (§ 7.1, § 7.3.1, § 7.8.1, § 7.13.3) ; `.claude/taches/journal/preparation_ports.md` (§ 6) ; `.claude/taches/journal/variation_wmm.md` (adresses du WMM2025) ; `Pytheas/monde_production/outils/monde_socle/telecharger.py` et `registre.py` ; `Pytheas/monde_production/sources/registre.csv` ; SHOM, « Atlas de courants de marée 2D au format netcdf », data.gouv.fr (https://www.data.gouv.fr/datasets/atlas-de-courants-de-maree-2d-au-format-netcdf), et le XML de l'archive Finistère.
Documents utiles : `docs/90_organisation.md` (§ 14.6, § 15) ; `.claude/taches/journal/amers_ports.md` ; `_SAUVEGARDE_SOURCES_SIMU\LISEZMOI.md`.

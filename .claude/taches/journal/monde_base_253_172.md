<!-- ETDEL © 2026 — journal de la tâche monde_base_253_172 (agent monde_socle, voie ouest de la côte anglaise, 27/11/2026) -->
# Tuile 9/253/172, phase 1 : commit **91dfe2e**. Maître et MNT de `base_poole` faits, chacun en deux passes aux mêmes octets. **Deux échecs non corrigés** : les dérivés (deux trous de quelques mm²) et la couture MNT avec `base_wight` (37 mailles de frange) ; voir 4 et 11.
1. **Départ** : `build\` recopié de `chantiers\manche_angl_ouest` (robocopy /MIR), ainsi que les 31 `mnt_maitre.tif`. `paquet --monde --controle` : **9886dfbc3399**, disque = manifeste, 1 522 fichiers, 37 cellules. Yarmouth s'est d'abord arrêté sur sa recoupe ; l'orchestrateur général a décidé : fonds publiés.
2. **Fenêtre** : `base_poole`, BPOO, XX3POOLE éd. 1, rang 62, transformateur exact. `[mentions]` : OS, EMODnet, OSM.
   - Est : les 2 sommets de `base_wight`. Sud : les 87 sommets de LHURD. Les deux sont égaux à l'identique, vérifié par `base_terre`.
   - Ouest : bord du monde, à 2,109375° O.
   - **Nord**, à 50,7364552° N : **87 sommets**, de [445 215,51 ; 610 001,67] à [494 852,37 ; 609 720,99]. Ce sont les deux bouts et les multiples de 0,5' de 2°06,5' O à 1°24,5' O ; liste complète : les 87 premiers sommets de `[emprise].contour`. Flèche 8,2 mm.
   - Maître 762e83db…, 40 terres (266,53 km²), 145 côtes (271,4 km). MNT **8d3aeed0…** (fiche).
3. **Terre et relief** : trait Overpass `dorset` + `solent_sussex` ; OS Terrain 50, 13 dalles, aucune maille de terre comblée.
   - `nm_odn` : la liste de `base_wight` plus Swanage Pier (+0,27, CCO 2026, position ESTIME OSM way/877685629). Sur la terre, NM de +0,150 à +0,270 m.
   - `base_wight` et `base_beachy_head` refaits : même SHA-256 que leur fiche (088adc7f…, c4bc2b5b…). Leurs fiches ne sont pas touchées et ne portent pas Swanage.
   - **Classe D au bord Est** (`base_couture`) : terre, médiane 0,37 cm, maximum 0,41 cm, sur 2 925 mailles.
4. **Fonds** : HOMONIM NM sur 87,2 % ; EMODnet Poole sur 34 220 mailles d'eau sans façade ; 3 810 mailles de mer comblées (0,10 %) ; 5 888 rabaissées à la PM95 ; 30,86 km² d'estran. Carte : `France1-12` seule, aucun relevé.
   - EMODnet : 3 670 432 octets, SHA-256 d162a73e…b853e. Licence lue sur la fiche Sextant (doi 10.12770/cf51df64…) : CC BY 4.0, « DO NOT USE FOR NAVIGATION ».
   - Attribution : reprise de la ligne de Wight lue en résumé (« Terms of Use » en 403), ce qui suffit d'après l'orchestrateur.
   - L'outil `registre` a retrié le fichier et échoué sur quatre dossiers : `aism_r0110`, `ign_lidar_hd_seine_aval_maitre`, `ign_rge_alti_rouen_25m`, `shom_raster_marine_seine_aval_5m`. Fichier restauré ; seule ma ligne est ajoutée, en fin. Outil non touché.
5. **ZH du lieu** : de −2,06 à −1,07 m NM. Eau au-dessus du ZH du monde : 6 557 ha, dont 3 651 sous le ZH du lieu (au `terrain.glb`). Estran de la fenêtre : 29,06 km² (terre du maître).
6. **Eau**
   - **Poole**, simulé : axe par les portes OSM (Swash, Middle Ship), largeur 100 m ESTIME, 7,5 m sous le ZH du lieu. Source : Ships Monthly et PHC, d'après l'inventaire, non relue aujourd'hui. 1 222 mailles approfondies, de 10,28 m au plus. Le poste de Hamworthy est à −7,5 m et relié au large à la BM.
   - **Yarmouth**, simulé (décision du général) : approche 2,5 m au zéro des cartes, port 2,0 m LAT (eOceanic), les deux pris au ZH du lieu, ESTIME.
   - Axes sur la route du ferry OSM. Le tronçon du port va du poste à une longueur de navire (62,4 m) au-delà de la face du quai, qui est à 45 m. Largeur 40 m. Mailles posées : 11 à 2,5 m et 3 à 2,0 m.
   - Contrôle : chaque maille d'eau de la route, de 50 à 101 m du poste, est à 2,0 m sous le ZH du lieu et reliée au large à la BM.
   - **Écart connu, pour ETDEL** : Wight Light cale 2,30 m ; avec 0,3 m de pied de pilote, il faut 2,6 m. Près des plus basses mers, il manque 0,1 m à l'approche et 0,6 m au poste. Le reste est en décor (`[eau.classement]`) ; pas de `[[plans_eau]]`.
7. **Tuiles de 11 retenues** : 1012/688, 1013/688, 1014/688, 1015/688, 1012/689, celles qui portent la côte. Les autres : 1013/689 à 0,64 km, 1015/689 à 0,75 km, 1014/689 à 3,90 km, 1012/690 à 7,02 km, 1013/690 à 8,84 km, 1015/690 à 9,96 km, 1014/690 à 16,32 km, 1012/691 à 19,47 km, 1015/691 à 20,70 km, 1013/691 à 21,17 km, 1014/691 à 25,47 km.
8. **Outils communs** : aucun changement. Seule une ligne est ajoutée à `TABLE` de `telecharger.py`.
9. **Fichiers du monde** : aucun changé, la chaîne n'a pas tourné. `monde.toml` : `base_poole = 62`, la fenêtre en fin de `base`, [253, 172], les cinq tuiles de 11, commentaires du 27/11/2026.
10. **Monde, recette, preuve** : phase 2, non lancées.
11. **Classes et arrêts**
    - D : 0,41 cm.
    - **Hors classe, dérivés** : `derives --zone base_poole` échoue au contrôle du groupe 1. Deux trous : 0,0087 m² à 50,66308° N 1,56031° O et 0,0058 m² à 50,71212° N 1,57084° O, larges de 2 à 4 mm. À chacun, la tranche 2–5 m finit à 3–4 mm du sommet de côte qu'emploie la tranche 0–2 m. Le gpkg a été écrit avant le contrôle et n'est pas un dérivé valide. Non corrigé : la reprise est dans `derives.py`, outil commun.
    - **Hors classe, couture** : `base_couture base_wight base_poole` échoue sur le MNT en mer : 37 mailles de plus de 1 mm, jusqu'à 2,68 m, soit 106 % de l'admis. Ce sont des mailles de la frange près de l'ouest de Wight, sans HOMONIM.
    - Causes mesurées de la couture : (a) l'extrait EMODnet de Wight s'arrête à 1,4104° O, et ses mailles plus à l'ouest sont comblées ; (b) `base_fonds` écarte les pixels EMODnet au-dessus du maximum de PM95 − ZH de la fenêtre, 3,41 m pour Poole contre 5,50 m pour Wight. Aucun changement fait à `base_fonds.py`.
    - Côtes de la couture : pendants à 10 mm au plus ; 50 isobathes à 0,00 m ; tranches discordantes sur 21 m en 48 tronçons (classe B).
12. **Pour Fable** : les deux arrêts ci-dessus ; les chenaux (zéros non dits, largeurs ESTIME) ; Yarmouth à 2,0 m.
13. **Commit** : 91dfe2e (fiche, `maitre.gpkg`, `monde.toml`, `telecharger.py`, `registre.csv`) ; aucun MNT dans git.
14. **Non fait ou non vérifié** : dérivés valides et couture, en attente d'une décision sur les outils communs ; phase 2 ; aucune vue.
    - Le 7,5 m de Poole n'a pas été relu aujourd'hui ; les pages web ont été lues en résumé.
    - Ni la position PSMSL de Swanage ni la dalle `sz47`, hors liste, n'ont été vérifiées.
## Références
Utilisés : tâche `monde_base_253_172`, `monde_voies_regles` ; journaux `monde_sources_253_172`, `monde_base_254_172`, `monde_base_253_173`, `monde_raccord_253_173` ; `docs/30_monde.md` § 7.4.4, 7.10.5, question 45 et question 59 ; outils `base_terre`, `base_fonds`, `base_couture`, `derives`, `telecharger`. Données : OSM Overpass `dorset` et `solent_sussex`, Geofabrik `isle-of-wight` (ODbL), OS Terrain 50, HOMONIM, EMODnet DTM 2024, `maree/`. Consultés : Sextant, EMODnet Bathymetry, eOceanic Yarmouth, Wikipédia « MV Wight Light », CCO « Tide Predictions 2026 ». Utiles : `docs/90_organisation.md` § 14.6.

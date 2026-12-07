<!-- ETDEL © 2026 — journal de la tâche monde_base_254_171, phase 1 (agent monde_socle, voie ouest de la côte anglaise, 27/11/2026) -->
# Tuile 9/254/171, phase 1 : `base_solent` préparée, commit **c0d7b1b** ; maître e5145cb3 et MNT 09aaaee9 en deux passes aux mêmes octets ; dérivés passés ; couture avec Wight passée. **Un point hors classe remonté : Kendalls Wharf (Langstone) coupé de la mer à la BM, aucune profondeur publiée trouvée.** Phase 2 non lancée.
1. **Départ** : `build\` recopié de `manche_angl_ouest` (robocopy /MIR, 3 862 fichiers), avec les 31 `mnt_maitre.tif`. Le MNT de Wight est à 02246197. `paquet --monde --controle` : **16f2279c6424**, disque = manifeste, 1 521 fichiers, 37 cellules. Téléchargement de `osm_geofabrik_hampshire` : 62 660 315 octets, MD5 0d886097… égal à celui de Geofabrik, ODbL 1.0 lue sur la page, SHA-256 851c81c5…. L'URL de l'inventaire redirige vers `hampshire/hampshire-261126.osm.pbf`. EMODnet commun : SHA-256 dbbb3774… vérifié ; égal au bit à `emodnet_wight` sur ses 307 582 pixels. Lignes `TABLE` et registre ajoutées en fin de fichier (celle d'EMODnet reprise de 14b8cb1) ; `telecharger` : contrôles passés.
2. **Fenêtre** : `base_solent`, BSOL, XX3SOLNT éd. 1, rang 63, transformateur exact, 172 sommets, flèche 8,2 mm, rectangle 494–545 × 609–660 km.
   - Sud : les 86 sommets Nord de Wight, égaux à l'identique (vérifié).
   - Est : [544076.01 ; 659178.45] et [544489.69 ; 609905.24].
   - Nord : bord du monde à 51,1793430° N, sommets aux multiples de 0,5'.
   - **Ouest : [494900.24 ; 658995.91] → [494852.37 ; 609720.99]**, à reprendre par 9/253/171.
   - `[mentions]` : OSM (Overpass et les trois Geofabrik), OS, EMODnet commun, HOMONIM, RAM, marée.
3. **Terre** : trait Overpass `solent_sussex`, 51 terres (2 112,7 km²), 277 côtes (403 km). Relief : OS Terrain 50, 36 dalles, aucune maille de terre comblée.
   - `nm_odn` : la liste de Poole avec Swanage (six sites), soit +0,167 à +0,299 m sur la terre. Recoupement, sans rien ajouter à la liste : Portsmouth +0,15, Southampton +0,17.
   - Octets gardés : `base_wight` refait à 02246197 (sa fiche). `base_poole` n'est pas dans la branche : non prouvé.
   - Classe D : au bord Sud (couture), terre médiane 0,08 cm, maximum 0,29 cm. Au bord Est, contre le MNT ef55bb9c de `base_brighton` lu dans `manche_angl_est_255` : 15 768 mailles à 100 m au plus du bord, égales au bit, terre comprise. Rien de Brighton n'est copié.
4. **Fonds** : HOMONIM NM (MNT de façade, 13,6 % du rectangle) ; EMODnet commun, au seuil à la maille, sur 61 761 mailles d'eau ; 4 221 mailles comblées (0,77 % de la mer de la fenêtre, seuil 1 %) ; 2 210 rabaissées à la PM95. Test, Itchen, Ocean Dock et Medina : fond de mer, ESTIME. Carte du SHOM : rien.
5. **ZH du lieu** : de −2,99 à −2,06 m NM sur l'eau de la fenêtre. Au-dessus du ZH du monde (−4,79) : 13 089 ha d'eau, dont 4 964 ha sous le ZH du lieu. Estran : 81,1 km². `monde.py` non touché.
6. **Eau** (`[eau.classement]` ; `rivieres` : Medina, Test relation/3535360, Itchen relation/3534881 et Ocean Dock relation/3520479, car le trait OSM ferme Southampton Water vers 50,885° N).
   - **Portsmouth**, simulé : le MNT porte au moins 10,9 m sous le ZH, de Spithead à la base navale, donc aucun chenal. Le bout des routes de ferry OSM (Continental Ferry Port) est relié à la BM, mais n'y a que 1,3 m sous le ZH. Contrôle : ferries jusqu'à 6,8 m, Pub 191 7,6–8,6 m le long ; écart connu, non corrigé (le poste n'est pas coupé).
   - **Southampton**, simulé. Cinq chenaux (Pub 191 § 2.28, zéro des cartes pris au ZH, axes par le balisage ou les postes OSM, ESTIME) :

     | Chenal | Profondeur | Largeur |
     |---|---|---|
     | Fairway, de Thorn Knoll et Bourne Gap à la porte Gymp et SG 1 | 12,6 m | 200 m |
     | Itchen | 9,1 m | 150 m |
     | Ocean Dock | 10,2 m | 126 m |
     | Test Quays | 7,1 m | 120 m |

     Les 12,6 m s'arrêtent à 50,8840° N 1,3968° O, 600 m avant le bord. Le fairway approfondit jusqu'à 15,84 m près de Dock Head, dont la terre est à 34 m de l'axe.
     Postes reliés à la BM, eau à 50 m dans l'amas en 4 et en 8 voisines : Fawley 1 à 9, Hamble, Itchen 29 à 36, Test 38 à 41 et 48 à 50, Ocean Cruise Terminal 43 à 47.
     Contrôle : l'eau à 50 m de la face n'a que 2,3 m sous le ZH au poste 35 (publié 9,9 m) et 3,2 m au poste Fawley 1.
     Manque jusqu'à 9/253/171 : Western Docks 101 à 109, le terminal à conteneurs, et la Test au-delà de la porte Gymp et SG 1.
   - **Cowes et la Medina**, simulés. Sans chenal, la Medina était coupée de la mer à la BM vers 50,757° N. Deux chenaux à 2,0 m (Pub 191 § 2.27, « depths of 2 to 5m », Medina Wharf 2 m le long), largeur 40 m : l'un de l'entrée à la face de Medina Wharf, l'autre au poste Red Funnel d'East Cowes, sur la route OSM. Écart connu : Red Funnel cale 2,713 m.
   - **Langstone, HORS CLASSE, remonté** : l'eau à 50 m de Kendalls Wharf (50,82588° N 1,04388° O) est à 4,26 m au-dessus du ZH du lieu au plus bas, hors de la mer reliée à la BM. Pub 191 ne donne rien. Langstone Harbour Board : « more than 4m » au chenal principal seulement, et l'avis 1/2019 « Depths at Kendall's Wharf » non lu. Rien n'est imposé.
   - Le reste est en décor ; aucun `[[plans_eau]]`.
7. **Liaisons** : sur les MNT de Wight et du Solent réunis, chaque maille prise à sa fenêtre :
   - les deux têtes de Fishbourne sont dans la mer reliée à la BM (3,0 m sous le ZH, 7 et 5 mailles à 50 m) ;
   - la Medina est reliée à la BM jusqu'à Medina Wharf et à la PM95 jusqu'à Newport ; au-dessus de Medina Wharf, elle assèche (Folly Inn à ZH + 0,7 m).
8. **Bord Nord de Wight** : `base_couture base_wight base_solent` passé.
   - Côte : 6 bouts de chaque côté, écart 10 mm au plus.
   - Isobathes : 52 bouts, tous à 0,00 m de leur pendant.
   - MNT en mer : 11 443 mailles égales au bit. Les 18 mailles que le seuil à la maille change sont dedans, avec le même seuil des deux côtés.
   - Rivières : 136 mailles, 2 à plus de 1 mm (4,5 mm au plus). Ce sont les mailles comblées de la Medina, qui dépendent du rectangle.
   - Tranches discordantes sur 253 m (54 tronçons), dont **un de 219 m** (424 à 643 m du bout Ouest : 2–5 m contre 5–10 m) : à juger.
9. **Tuiles de 11 retenues** : 1016/686, 1017/686, 1018/686, 1016/687, 1017/687, 1018/687, 1019/687 (de 0,1 à 119,5 km de côte). Les neuf autres, à terre, restent au 9 : 1019/686 à 0,72 km de la côte, 1016/685 à 2,78, 1017/685 à 10,80, 1018/685 à 12,27, 1019/685 à 13,04, 1016/684 à 15,09, 1017/684 à 18,35, 1018/684 à 24,57, 1019/684 à 25,07 km.
10. **Outils communs** : aucun changement ; `telecharger.py` : deux lignes de `TABLE` seulement.
11. **Monde, recette, preuve** : phase 2, non lancées. `monde.toml` : `base_solent = 63` après `base_wight`, la fenêtre en fin de `base`, [254, 171], les sept tuiles de 11 et les commentaires du 27/11.
12. **Classes**
    - B : 54 tronçons, dont celui de 219 m.
    - D : 0,29 cm au Sud, nulle à l'Est.
    - F : chenaux reliés à la BM.
    - G : la carte reste à dériver à la chaîne.
    - Hors classe : Kendalls Wharf.
13. **Pour Fable** :
    - Kendalls Wharf ;
    - les chenaux ajoutés hors de la liste de la tâche (Ocean Dock, Test Quays, Cowes, East Cowes), tous à une profondeur de la Pub 191, mais avec axes et largeurs ESTIME ;
    - Portsmouth à 1,3 m au poste ferry ;
    - le tronçon de 219 m ;
    - les axes de Wight repris entiers, non coupés au bord : la couture le demande, puisque `fonds_chenaux` trame tout le rectangle.
14. **Commit** : c0d7b1b (fiche, `maitre.gpkg`, `monde.toml`, `telecharger.py`, `registre.csv`) ; aucun MNT dans git, pas de push.
15. **Non fait ou non vérifié**
    - Phase 2 entière : grilles, monde, recette, preuve, cellules, coutures livrées, vues.
    - Octets de `base_poole`, absent de la branche.
    - L'avis LHB 1/2019 non lu.
    - Le tableau de Fawley de la Pub 191 mal aligné.
    - La face réelle des quais : seulement les points OSM des postes.
    - Les aperçus `mnt` du Solent non regardés.
    - Le tronçon de 219 m, dont la cause n'est pas cherchée.
    - Scripts : scratchpad `angl_solent\` (`liaisons.py`, `coupes.py`, `tuiles11.py`, `postes_maitre.py`, `medina.py`).
## Références
Utilisés : tâche `monde_base_254_171`, `monde_voies_regles` ; journaux `monde_sources_254_171`, `monde_base_254_172`, `monde_raccord_254_172`, `monde_recoupe_78fcd81`, `monde_mesures_253_172`, `monde_base_253_172` ; outils `base_terre`, `base_fonds`, `base_couture`, `derives`, `telecharger`, `paquet` ; fiches `base_wight`, `base_poole` (91dfe2e), `base_brighton` (copie `manche_angl_est_255`). Données : OSM (Overpass `solent_sussex`, Geofabrik hampshire, isle-of-wight, west-sussex), OS Terrain 50, HOMONIM, EMODnet DTM 2024 (extrait commun), `maree/`, NGA Pub 191 (§ 2.25 à 2.28 et tableaux des postes de Southampton). Consultés : Geofabrik (page Hampshire), langstoneharbour.org.uk (résultat de recherche). Utiles : `docs/30_monde.md` § 7.5.2 et 7.10.5 ; `docs/90_organisation.md` § 14.6.

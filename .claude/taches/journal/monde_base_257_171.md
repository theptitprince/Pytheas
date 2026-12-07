<!-- ETDEL © 2026 — journal de la tâche monde_base_257_171 (agent monde_socle, voie de la côte anglaise est, 26/11/2026) -->
# Tuile 9/257/171 (de Rye à Douvres) : `base_douvres` préparée, arrêtée avant la chaîne  ; Rye en décor ; marge d'Opale à refaire
- **Départ** (`manche_angl_est`, 0ce33c9, arbre propre ; branche avancée par l'orchestrateur à a171241, clé `[[fonds.chenaux]]`, puis 4fc1350, `derives.sans_doublons`) : `build\` (robocopy /MIR) et les 35 `maitres\*\mnt_maitre.tif` repris de `fusion_seine` en lecture seule ; monde **4bf48600e5cc**. Les 30 MNT de base sont à l'empreinte de leur fiche. Les 5 maîtres fins (antifer, havre_bassins, le_havre, port_2000, seine_estuaire) n'ont pas de `[mnt].empreinte` : ils sont suivis par git, arbre propre. **Recette CONFORME (12 h 57) ; preuve 27/27 (14 h 32).**
- **Téléchargements : aucun.** Les deux demandés étaient déjà couverts sur le disque :
  - côte : l'extrait Overpass `tamise_essex` (51,05 à 51,95° N, 0 à 1,60° E, même jeu `osm_overpass_etendue`, même date) porte la côte au nord de 51,05° N ; avec `sussex_kent`, il porte toutes les voies coastline de l'extrait Geofabrik du Kent dans la tuile (34 voies, mesuré) ;
  - Geofabrik `kent-261102` est sur le disque mais ne porte pas la Rother (relation/10703433) : `osm_eau` = `east_sussex` seul. Registre et `TABLE` inchangés.
- **Fenêtre `base_douvres`** (BDOV, rang 91 à porter, XX3DOVER éd. 1) : toute la tuile, `sud` 50,7364552, `nord` 51,1793430 ; 172 sommets ; rectangle x 642 à 694 km, y 611 à 663 km ; transformateur exact.
  - Ouest : les deux sommets Est de BHAS. Sud : les 86 sommets Nord de LBERK. NE = coin NO de OPALE [691562.88 ; 662489.39].
  - **SE = coin NE de LBERK [693360.79 ; 613247.26], 1 cm au nord du coin SO de OPALE (…613247.25)** : les deux ensemble rendraient le contour invalide (raccord de 9/257/172). Couture OPALE : bord commun d'un seul tenant, 2 sommets.
  - Maître fa01da41 (2 terres, 858,7 km², 91,3 km de côte). MNT **2c473bb5** (Rye en décor, sans chenal ; trois passes aux mêmes octets, la dernière le 26/11 au soir sur a5ff254). XX3DOVER **e91a6f89**, dérivés refaits sur le `derives.py` de 4fc1350 et deux exports aux mêmes octets (le `derives_u3.gpkg` change d'empreinte à chaque passe, la cellule non). Avant, avec le chenal de Rye : MNT e41b017b, XX3DOVER 61445229.
- **Terre** : OS Terrain 50, 20 dalles TQ et TR ; la liste `nm_odn` de BHAS telle quelle (+0,173 à +0,206 m sur la terre, `# ESTIME`). Douvres n'y est pas ajouté : un site de plus déplace toute l'interpolation, et la terre ne serait plus égale au bit au bord Ouest. Son niveau publié vaut +0,10 m ODN : MSL 3,77 m CD (Pub 191 § 7.7) et CD = ODN − 3,67 (BODC). Il est noté dans la fiche.
  - Côte à la PM95 du lieu (2,92 à 4,03 m) : 269,4 km² relevés, 1,38 m en moyenne. Comblé à terre 0 %, en mer 0,03 %.
  - Shakespeare Cliff : crête à 108 m NM (51,1084° N, 1,279° E), pour 103 m à la Pub 191 (§ 7.8). Folkestone (Warren, Capel) : crête à 146 m NM à 300 m au plus de la côte (51,102° N, 1,2245° E) ; Abbot's Cliff : 143 m. Aucune hauteur publiée lue pour ces deux falaises.
- **Mer** : HOMONIM NM 64,8 %, EMODnet sur 20 254 mailles (frange, Douvres, Folkestone, Rother). Carte du SHOM : `France1-12` seule (niveaux 9 à 12), sous le niveau 14, aucun relevé.
  - The Varne : 3,0 m sous le ZH du lieu (50,977° N, 1,342° E), pour « about 3m » (Pub 191 § 6.2).
  - **The Ridge (Le Colbart) : 3,5 m, pour 1,5 m publiés, classe G** (base plus profonde, listée).
- **Ports** (`[eau.classement]`) :
  - **Douvres, simulé** : avant-port, Eastern Docks, Western Docks (Pub 191 § 7.7). Relié à la mer à la BM ; entrées 9,3 et 10,8 m.
    - Classe G : Eastern Docks 10,2 m en médiane, pour 8 à 8,5 m aux postes.
    - Classe F : centre de l'avant-port 2,1 m, pour un fairway de 6,4 m et un mouillage de 8 m.
  - **Douvres, décor** : Tidal Harbour, Granville et Wellington Docks (marinas, écluses notées, sans `[[plans_eau]]`).
  - **Folkestone, décor** par choix (question 56) : ferries arrêtés en 2001 (Wikipédia), alors que la Pub 191 dit encore « terminal ».
  - **Rye, décor** (§ 7.5.2 à la lettre, décision de l'orchestrateur général du 26/11/2026). Page lue : Environment Agency, « Rye Harbour: passage, pilot and mooring information for boaters », gov.uk, mise à jour le 23/11/2026, sans compte. Elle dit « a fully operational commercial harbour », un pilotage obligatoire au-dessus de 30 m et un port qui « dries out completely at low tide », mais aucune longueur de navire de commerce. Lus aussi, sans longueur : la collection « managing the harbour of Rye », le plan de sécurité 2023-2026, le tarif 2026-2027 et la Pub 191 § 7.11. La Rother reste en eau ; barrière à l'entrée, à la balise Rye No. 2 ; `[[fonds.chenaux]]` retiré.
  - Hythe, canal militaire royal, gravières de Dungeness et réservoirs : à terre.
- **Rye, l'arrêt tombe** avec le décor. Pour mémoire : la Rother n'est en eau que sur 9 ha, jusqu'à 50,935° N, et le port assèche (barre à +0,2 m au-dessus du zéro, Pub 191).
- **Question 59, état actuel (`monde.py` inchangé, avant la correction de la session « monde »)** ; mesuré sur le MNT, pas encore sur `fonds_25` :
  - ZH du lieu de −4,54 à −3,39 m, PM95 de 2,94 à 3,99 m ;
  - eau entre le ZH du monde et le ZH du lieu : 714 ha (11/1028/686 211, 1029/685 207, 1031/684 117, 1029/686 84, 1030/684 68, 1030/685 27), pour un vrai estran de 2 812 ha ;
  - terre sous 3,15 m, peinte en estran : 1,3 ha seulement (1031/684). Romney Marsh, Walland Marsh et la vallée de la Rother sont relevés à la PM95 du lieu, 3,15 à 3,73 m : non peints. Terre relevée : 262,9 km², dont 98,5 dans 1028/685, 97,5 dans 1029/685, 42,8 dans 1028/686 et 20,5 dans 1029/686 ;
  - à l'inverse, 6,8 ha d'estran entre 3,15 m et la PM95 du lieu sont peints en terre ;
  - à rechiffrer après la fusion de la correction.
- **Tuiles de 11** (côte ou estran au-dessus du ZH du lieu) : six.
  - 1030/684 (Hythe, Folkestone, 13,4 km de côte) ; 1031/684 (Douvres, 31,3 km) ; 1029/685 (Romney, 13,4 km) ; 1030/685 (Dungeness Est, 4,1 km) ; 1028/686 (Rye, Camber, 16,6 km) ; 1029/686 (Dungeness, 12,5 km).
  - Restent au 9 : à terre, 1029/684 (à 1,1 km de la côte), 1028/685 (2,3 km) et 1028/684 (9,6 km) ; en mer, sans estran, 1031/685 (2,6 km), 1030/686 (5,1 km), 1028/687 (5,6 km) et les autres (7 km et plus).
- **Mailles sans source** : 0 dans le MNT (comblé 0,03 %) ; `grilles` non lancé.
- **Coutures** (`base_couture`) :
  - BHAS : côtes, mer (5 745) et terre (10 021) égales au bit, isobathes à 0,00 m, 5 m discordants ;
  - LBERK : mer égale au bit (15 884), recouvrement 0 ; 255 m discordants, plus grand bout 136 m (classe B, sous 200 m). BHAS : recouvrement 0 ; plus grand bout 2 m ;
  - **OPALE, arrêt du contrôle inchangé, levé demain par la marge d'Opale refaite.** Recouvrement des limites 9,0 m² ; plus grand bout discordant 138 m (classe B). 94 mailles diffèrent, de 51,169 à 51,180° N (Kingsdown, côte à 59 m de la borne), toutes à l'Ouest du méridien : dans ma fenêtre, face à la marge du rectangle de OPALE, hors de sa fenêtre. Écart de 6,19 m au plus (terre, 6 mailles) et de 4,67 m en mer (88 mailles, 159 % de l'admis). Ici, terre OS et estran, de −3,0 à +4,3 m NM ; dans la marge de OPALE, une mer comblée de −3,5 à −1,7 m, faute de côte anglaise dans ses sources. Côté OPALE : 7 885 mailles de mer, écart 0,0000 m (mer égale au bit).
- **Outils communs** : aucun en fin de soirée. `base_couture.py` jugé sur les fenêtres (7296992, 57 paires prouvées, 56 verdicts identiques) a été remis à l'état de 3158a49 (475d164), sur décision de l'orchestrateur général : la marge d'un MNT est lue par les dérivés, l'exporteur et la bathy du moteur.
- **Opale, voie (a)** (3e446f2, fiche seule, MNT non refait) : `base_opale.toml` reçoit les sources anglaises de sa marge Ouest. Ce sont celles de `base_douvres` : Overpass `sussex_kent` et `tamise_essex` en `osm`, OS Terrain 50 TR33 et TR34 en `relief_odn`, la même liste `nm_odn`. `[mentions]` reçoit `os_terrain_50` et `osm_overpass_etendue`, ce dernier nécessaire pour `paquet`, qui s'arrête sur un jeu nommé sans mention.
  - **À faire avant le MNT, demain** : `base_fonds.main` ne prend `relief_odn` que pour une terre toute anglaise (shortcut). Lancé tel quel, il remplacerait le RGE ALTI de toute la terre française d'Opale. Il faut le RGE ALTI d'abord, OS Terrain 50 là où il manque (outil commun).
  - L'estran de la marge (EMODnet chez `base_douvres`) ne sera égal au bit que si Opale prend aussi `large_secours`, non demandé.
  - Seule paire dont une marge porte une côte étrangère : `base_douvres` → marge de `base_opale`, 73,9 ha de terre anglaise ; Kingsdown, 94 mailles, jusqu'à 6,19 m. Les cinq autres paires entre fenêtres anglaises et françaises sont à 0 ha.
  - Phrase pour § 7.10.5 (celle de l'orchestrateur) : « la marge d'un MNT de base est lue par les dérivés, l'exporteur et la bathy du moteur ; elle se fait avec les sources de la voisine ».
- **Newhaven** (orchestrateur ; `base_hastings` de a5ff254) :
  - les quatre profondeurs ont été relues mot pour mot au § 7.15 de la Pub 191, page 226 : 6 ; 5,5 ; 4,5 à 5 ; 2,1 m. Elles sont conformes ; citation ajoutée (db2728d) ;
  - puis (26a271a) : largeur d'entrée publiée, 70 m (« a least width of 70m »), au lieu de 100 m `# ESTIME` ; profondeurs « sous le charted datum de la Pub 191, pris égal au ZH du lieu, # ESTIME » ; East Quay 4,5 m, côté sûr ;
  - MNT **9233d710** et XX3HASTI **14c08633**, deux passes aux mêmes octets ;
  - eau sous le ZH du lieu jusqu'au bout de North Quay : 2,1 m au plus, reliée à la mer ;
  - couture XX3BEACH : côtes à 0,0 mm, mer 15 383 et terre 503 mailles égales au bit ; tranches discordantes sur 44 m. Le journal de la tuile disait 43 m, avant a73a362 et l'éd. 2.
- **Reprise du 27/11** (3e446f2) :
  - **`base_fonds.main`** (non commité, à annoncer à « monde ») : `anglaise` ne vaut plus que pour `relief_odn` sans RGE ALTI (`relief` vide). Avec les deux, comme Opale : RGE ALTI moins le niveau moyen, puis OS Terrain 50 sur les mailles de terre sans RGE ALTI. Toutes les fiches de base sauf Opale ont été refaites ; résultat ci-dessous (`refaire_fiches.log`).
  - **Fiche Opale** : il a fallu ajouter `osm_eau` = l'extrait Nord-Pas-de-Calais. `base_terre.surfaces` lisait `osm`, et un extrait Overpass ne répond qu'au trait de côte (KeyError). Le maître reste d70d0027, aux mêmes octets.
  - **MNT d'Opale, premier passage, arrêté** : nouveau MNT 32bf96fb, mis de côté au scratchpad ; l'ancien b2bf8b87 est remis en place.
    - Marge : 3 062 mailles changent, jusqu'à 71 m (terre anglaise) ; la terre de la couture est désormais égale (6 mailles à 0,0000 m).
    - **Fenêtre : 8 mailles changent**, à Calais (50,977 à 50,979° N, 1,845 à 1,848° E, à 18 km du bord), de +0,07 à +0,10 m. Ce sont des mailles de terre sans RGE ALTI, comblées par `combler` (`rasterio.fill.fillnodata`, recherche sur toute la grille). Elles atteignent maintenant la terre anglaise de la marge.
    - **Couture douvres/opale, contrôle inchangé : arrêt sur l'estran de la marge.** 85 mailles de mer, 4,67 m au plus, 159 % de l'admis. C'est l'estran EMODnet de `base_douvres`, face à une mer comblée chez Opale, sans EMODnet.
    - Ni seconde passe, ni XX3OPALE, ni commit d'Opale.
  - **Balisage** : `outils/monde_s57/base_balisage.py` absent de la copie ; `--compter` à lancer après la recoupe.
- **27/11, suite** :
  - **`nm_odn` de la côte**, 6 sites, Swanage Pier compris, dans `base_douvres` et la marge d'Opale. Douvres refait : avec 5 sites, 1d2b7103 (deux passes) ; avec 6 sites et l'ancien seuil, e830ca17 (une passe). Marche au bord Ouest avec `base_hastings` (classe D, sans correction) : 4,5 mm en médiane, 6,2 mm au plus, sur 10 021 mailles (avec 5 sites : 3,6 et 4,7 mm).
  - **Seuil EMODnet au pixel** (`base_fonds.py`, non commité) : seuil = PM95 − ZH au centre du pixel ; hors de la marée, le maximum du rectangle, comme avant. MNT refaits, en mailles changées :
    - `base_beachy_head` : fenêtre 24, jusqu'à 2,29 m ; marge 87, jusqu'à 6,54 m ;
    - `base_hastings` : fenêtre 439, jusqu'à 7,39 m ; marge 24 ;
    - `base_flandre` : fenêtre 72, jusqu'à 2,31 m ; marge 29 ;
    - `base_douvres` : fenêtre 801, jusqu'à 15,43 m ;
    - `base_brighton` : fenêtre 70, jusqu'à 2,68 m ; marge 28 ;
    - `base_wight` : fenêtre 2 668, jusqu'à 7,94 m ; marge 467 ;
    - `base_poole` : fenêtre 8 044, jusqu'à 11,77 m ; marge 555.

    Les trois dernières sont lues dans leurs copies, fiche et maître copiés le temps de l'essai puis retirés. `base_poole` se refait d'abord à son empreinte (8d3aeed0). `base_wight` non : 5af34685 ici, 088adc7f chez elle, outils de la voie ouest ; son effet est mesuré contre la version d'ici.
  - **Cellules** :
    - **XX3BEACH change** (7b92088f → 977af956) : estran et 0–2 m sur 0,23 ha chacun ; 517 m de l'isobathe de 0 m redessinés ;
    - **XX3HASTI change** (14c08633 → ba25713e) : 1,09 ha chacun ; 2 716 m de l'isobathe de 0 m ;
    - XX3FLAND inchangée.

    Au-delà d'un bout d'isobathe sur deux cellules déjà distribuées : **arrêt, rien commité**. Tout est remis en place, sauf le MNT de Douvres (6 sites, nouveau seuil, non reporté dans la fiche). Arbre non propre : `base_fonds.py` (les deux retouches), `base_douvres.toml` et `base_opale.toml` (6 sites ; `osm_eau` d'Opale).
  - **Coutures après le remède** :
    - Poole/Wight passe : 21 mailles, 0,089 m, 3 % de l'admis (37 mailles et 2,68 m avant, chiffres de la voie ouest) ;
    - Brighton/Hastings inchangée, avant comme après : 4 mailles de mer à 12 mm, passe ; à terre, 13 208 mailles de 1 cm, `nm_odn` différents ;
    - Hastings/Douvres passe : mer égale au bit ;
    - douvres/opale arrête toujours : 85 mailles, 4,67 m. Opale n'a pas d'EMODnet ; le seuil n'y change rien.
  - **Fenêtres sans EMODnet** : la boucle de preuve avec les deux retouches rend les 26 fiches de base sans EMODnet aux mêmes octets (`refaire_sans_emod.log`, fini à 11 h 45) ; la première boucle, faite sur la retouche RGE ALTI seule, a rendu les 30 fiches de base aux mêmes octets.
- **27/11 midi** : le patch du seuil au pixel est sauvé dans `angl_est\257\seuil_maille.patch`, hors git. Commits :
  - **a258f1d**, `base_fonds` en RGE ALTI d'abord, préalable sans effet sur les octets (30 fiches) ;
  - **afe3a06**, fiches Douvres (6 sites, MNT **e830ca17** en deux passes) et Opale (6 sites, `osm_eau`).

  Le MNT d'Opale reste b2bf8b87 ; XX3DOVER n'est pas refait. Arbre propre. La boucle de preuve RGE seule rejouée (`refaire_rge2.log`) tournait encore au commit ; elle avait passé Douvres à l'identique.
- **27/11 après-midi** (sur 81e8233, question 59 fusionnée, `build` de d1f88e72cac4 recopié de `manche_angl_est_255`) :
  - **24ca61f**, seuil EMODnet à la maille (`base_fonds.py` seul) : 26 fenêtres sans EMODnet aux mêmes octets ; table dans le message. Repris en fc2b14b sur `chantier/seuil_maille`.
  - **0998469** :
    - Opale prend en entier les sources de Douvres, `large_secours` compris : MNT **fce3c850**, deux passes. Fenêtre : 8 mailles de Calais seulement, jusqu'à +0,10 m ; marge : 3 585 mailles.
    - Couture douvres/opale **égale au bit** : 15 765 mailles de mer et 6 de terre. Flandre/Opale et Opale/Opale sud sont inchangées : mer égale, terre à 5,8 cm (classe D). LBERK ne touche Opale qu'en un coin.
    - XX3OPALE en **éd. 2**, **f7709ff9** : 0,07 ha d'estran et de 0–2 m, 176 m d'isobathe 0, tout à Kingsdown (51,169° N, 1,406° E).
    - Douvres : MNT **287f8523**, XX3DOVER **5cfaf8be**, deux exports.
    - Toutes les autres cellules du `build` sont aux mêmes octets.
  - Empreintes des MNT refaits à l'essai, pour le balisage : `base_beachy_head` f39be0b4a7c90b049180140c5f9755ccad280c60cbc1515533c88cc8d7491f9b ; `base_flandre` 3cceaedacc0ca306dae87196fbb5d4eb37b4f022368ac6ca742f660f00ae0251 ; `base_hastings` ff3d969356a8017946efc3a1e8cf5e049cef06037c65707346749724452bb3fd. Elles ont été faites avant 81e8233 ; les 26 autres fenêtres sont restées aux mêmes octets après lui.- **Monde : non lancé** (arrêt obligatoire, feu vert de l'orchestrateur). Lignes à porter demain dans `config/monde.toml` :
  - `[maitres]` : `base_douvres = 91` ;
  - `base_douvres` en fin de la liste `base` ;
  - `[257, 171]` dans `tuiles_9` ;
  - les six tuiles de 11.
- **Pour le raccord** : la couture OPALE à Kingsdown (jugée sur les fenêtres) ; le coin SE à 1 cm ; Rye en décor, avec sa barrière à l'entrée ; le fond du Western Docks moins profond que le publié ; le Ridge 2 m trop profond (classe G, accordée).
- **Commits** sur `chantier/manche_angl_est`, sans MNT ni donnée tierce :
  - 510c19b et 3158a49 : fiche et maître ;
  - db2728d et 26a271a : Newhaven ;
  - 7296992 : Rye en décor (et la couture par fenêtre, défaite par 475d164) ;
  - 3e446f2 : sources anglaises de `base_opale`.

  Vues dans `captures\monde_tuiles\9_257_171\` :
  - 01 la tuile vue de haut (MNT) ;
  - 02 les fonds de Douvres ;
  - 03 la jointure XX3DOVER / XX3OPALE à Kingsdown.
- **Non fait, non vérifié** :
  - la chaîne du monde, la recette et la preuve de la tuile ; demain, avant elle : `build/derives/base_hastings` de la copie précède a73a362 (XX3HASTI change d'un sommet) ; resynchroniser `build\` ou refaire les dérivés ici, puis rejouer les coutures BHAS et LBERK ;
  - `grilles` ;
  - la question 59 sur `fonds_25` ;
  - les barrières de Douvres (Tidal Harbour) et de Folkestone, non tracées ;
  - l'entrée UK Ports de Rye (90 m, 4,7 m d'après un résumé de recherche), qui demande une connexion : ni lue ni citée ;
  - le niveau moyen de Folkestone, non cherché ;
  - rien vu en 3D.
## Références
Utilisés : tâches `monde_base_257_171`, `monde_voies_regles`, `monde_base_256_171` ; journaux `monde_base_256_171`, `monde_raccord_256_171`, `monde_base_258_171`, `monde_base_257_172`, `monde_raccord_257_172`, `monde_base_258_172`, `monde_cours_eau_classement`, `monde_base_257_173` ; `docs/30_monde.md` § 7.10.5, questions 45, 56, 59, 60, 62 ; outils `base_terre`, `base_fonds` (a171241), `derives`, `exporteur`, `base_couture`, `recette`, `preuve`. Données : OS Terrain 50 ; OSM (Overpass `sussex_kent` et `tamise_essex`, Geofabrik `east-sussex` et `kent`) ; HOMONIM NM et PBMA ; EMODnet DTM ; `maree/`. Consultés : NGA, *Sailing Directions (Enroute) Pub 191, English Channel*, 20e éd., 2022, § 6.2 et 7.7 à 7.11 ; BODC, fiche du marégraphe de Douvres ; Environment Agency, « Rye Harbour: navigation charges 2026 to 2027 », « Rye Harbour: passage, pilot and mooring information for boaters », « managing the harbour of Rye », plan de sécurité 2023-2026 (gov.uk) ; Wikipédia, « Folkestone Harbour ».
Utiles : `docs/90_organisation.md` § 14.6 ; carte UKHO de Douvres et de Rye (non disponible) ; site du port de Douvres (doverport.co.uk).

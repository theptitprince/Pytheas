<!-- ETDEL © 2026 — compte rendu de la tâche monde_pyramide_contrat (agent monde_3d) -->
# Contrat du monde en pyramide de tuiles : proposition (17/11/2026)

Étude en lecture seule : aucun dépôt, fiche ni document de `docs\` modifié, aucun outil de la chaîne lancé. Trois scripts dans `C:\Users\Etienne\AppData\Local\Temp\claude\5c1cbbfa39c7d54f\80d9780f-0290-4dc7-af6b-9d7d2d21d1f9\scratchpad\pyramide_contrat\` (`poids.py`, `couverture.py`, `honfleur.py`, journaux `.log` et `poids.json` à côté), lancés par `Monde\.venv\Scripts\python.exe -I` ; ils importent `pyramide.py` (42f9b6f) et lisent la liste validée `monde_pyramide_zone_embouchure.json` (128 / 46 / 11 / 3), les fiches et les maîtres de `chantiers\3D`.

## 1. Côté Monde : la définition du monde
- **Une fiche, `config/monde.toml`** (lue par `pyramide.py`), un seul monde, nommé `manche` (§ 7.5 : « un seul monde » ; Antifer et la Seine y entreront comme zones fines) :
  - `[maitres]` : `nom = rang`, dans l'ordre d'ancienneté (`base = 1`, `le_havre = 2`, `port_2000 = 3`, `seine_estuaire = 4`) ; le rang ne se réattribue jamais : il ordonne « rien ne se crée deux fois » et préfixe les FIDN (point 4) ;
  - `[[zones]]` : `nom = "embouchure_seine"`, `maitres` (ordre de priorité), `base` (fenêtres de la base employées), `tuiles_15`, `tuiles_13`, `tuiles_11`, `tuiles_9` : listes explicites `[x, y]`. Liste, pas contours : la liste validée n'est pas recalculable des contours seuls (bassins, canal, comblement ajoutés à la main : `ajoutees`, `comblees` du JSON). Le contour de chaque maître reste dans sa fiche (`[emprise].contour`), `[emprise]` rectangle reste le cadre du MNT maître.
- **Qui fournit quoi dans une tuile** (étape 8) :
  - champ d'altitude au pas de 5 m (`F5`) : maille dont le centre est dans le contour d'un maître → MNT de ce maître (§ 7.6.3 : aucun centre de maille sur un côté de contour) ; sinon premier maître (rang) dont le MNT couvre la maille ; sinon rien ;
  - objets (ouvrages, balisage, bâti, amers, placements) : celui du maître dont le contour contient l'objet, sinon du plus ancien ; doublon = même classe et même clé de source (`SORIND` du SHOM, `cleabs` de la BD TOPO), sinon même classe à moins de 5 cm ; listé, jamais construit deux fois ;
  - entre les contours et le bord des tuiles : la recette automatique = relief et fonds de la base (MNT de 25 m), rien d'autre (§ 7.5.2 : ni bâti ni village) ; le fondu reste la question ouverte 27, défaut : priorité stricte, marches listées par le contrôle.
- **Sortie** : `build/monde/` (le monde, mise en page de `Pytheas\monde\manche\`) et `build/paquet/` (le même, plus cellules, mentions, `paquet.json`) ; `build/godot/` et `generer --zone` restent tels quels jusqu'à la bascule.
- **Régénération** : `python -m outils.monde_3d.monde [--zone <zone fine>] [--tuile z/x/y]` ne refait que les tuiles nommées (§ 7.5.2 : « les voisines ne bougent pas »), puis l'index et le manifeste.
- **Une tuile listée dont une maille n'a aucune source arrête l'outil** (rien d'inventé). Mesuré (`poids.log`) : hors de tout MNT, 0 maille au 15, 660 818 au 13 (14 %), 137 054 au 11 (19 %), 108 915 au 9 (56 %) : la Seine à l'est de x = 634 000 (bord de `base`, 0°30′ E) n'a pas de source (question S2).

## 2. `tuiles/index.json` (format 2)
```
{"format": 2,
 "tuiles": [{"z": 15, "x": 16388, "y": 11183,
             "coins": [[599754.745, 472743.333], [SE], [NE], [NO]],
             "fichiers": ["terrain.glb", "altitude.bin", "altitude.json", "ouvrages.glb", "flottants.glb"],
             "source": ["le_havre", "base"]}, …],
 "placements": {"<id>": {"modele", "fichier", "x", "y", "rotation_deg", "cote", "reference_cote",
                         "collision", "radar", "epouse_terrain", "anneau"}, …}}
```
- Chaque tuile une fois, triée par z puis y puis x ; dossier `tuiles/<z>/<x>/<y>/`, tiré de z/x/y.
- `coins` : les quatre coins en m Lambert Manche arrondis au mm (`pyramide.coin_sud_ouest` pour le premier), sud-ouest, sud-est, nord-est, nord-ouest ; `coins[0]` = origine du repère local de tous les fichiers de la tuile (§ 7.3.3), axes Lambert. Godot ne projette rien.
- `fichiers` : ceux du dossier, `terrain.glb` d'abord (Phileas ne lit les images que du premier, `generer.py:633-634`) ; une tuile d'eau n'a que sa grille (Phileas l'écarte déjà, `decor_tuiles.gd:159-160`).
- `source` : maîtres (rang) puis `base`, ceux qui ont fourni quelque chose ; lu par la recette et la régénération.
- `placements` : tous les placements du monde, x, y absolus en m Lambert (aujourd'hui relatifs à la tuile, `generer.py:34`) ; `anneau` = `toujours` (amers et tours de feu, `x3d_modele` du maître), `moyen` (bâti collé, portiques, grues), `proche` (décor, mobilier collé), d'après § 7.5.3.
- **Fichiers d'une tuile** : `terrain.glb` (grille simplifiée, image du sol 1 024 px par tuile à tout niveau, `sol.py:56`), `ouvrages.glb` et `flottants.glb` (morceaux coupés au contour, un nœud par `id_monde`, seulement au niveau le plus fin présent), `altitude.bin` + `altitude.json` (point 3), tous depuis `coins[0]`, X Est, Y haut, −Z Nord. Bâti collé : `remarquables/bati_<z>_<x>_<y>.glb`, un par tuile du niveau le plus fin au centre du bâtiment (`bati.py:226`), posé par un placement à `coins[0]`.
- **Face à l'index d'aujourd'hui** (`generer.py:627-636`, `1318`) : `niveaux{"1000": […]}` → `tuiles[…]` ; `i`, `j` → `z`, `x`, `y` ; `dossier` retiré (tiré de z/x/y) ; `version` retirée (lue par personne : grep de Pytheas, Phileas et `recette.py` ; le manifeste porte le SHA-256 de chaque fichier) ; `coins` et `placements` ajoutés ; `mobilier.json` par tuile retiré ; `source` : liste au lieu de `patch`/`base`. « Niveau de détail » = `z`, pas de champ à part ; pas de contour densifié (lu par personne hors de Monde).
- `monde.json` et `manifeste.json` gardent le format 1 (point 4) : seul l'index change de format, ce qui suffit à aiguiller les lecteurs.

## 3. Fonds pour le moteur
- **Une seule copie** : la grille de chaque tuile, dans son dossier ; plus de `bathy/` ni de `bathy/index.json`. Aujourd'hui elle existe deux fois : `altitude.*` des tuiles n'est lu que par les contrôles de Monde (`generer.py:697-706`, `recette.py:739-740`), `bathy/` par le moteur (`zone.py:705-708`).
- **En-tête** : celui d'aujourd'hui, champ pour champ (`generer.py:620-624`) : `format` 1, `fichier`, `type` float32, `boutisme` petit, `colonnes`, `lignes`, `pas_m` (5, 10, 50, 200 au 15, 13, 11, 9), `origine` {x, y} sur le réseau (multiple du pas : 599 750 / 472 740 pour `15/16388/11183`, coin à 599 754,745 / 472 743,333), `calage` centre_de_maille, `ordre_lignes` sud_vers_nord, `unite` m, `reference` niveau moyen. Rectangle des mailles qui touchent la tuile ; une maille dont le centre n'est pas dans le contour (à la voisine) vaut NaN. Toute la tuile est remplie, sous une tuile plus fine comprise.
- **Valeurs** : 15 = `F5` tel quel (MNT maître aux mêmes octets), base rééchantillonnée (bilinéaire) là où `F5` manque ; 13, 11, 9 = agrégation des mailles de `F5` (2×2, 10×10, 40×40) : centre dans un `DRGARE_A` du maître → la cote du fond dragué (à plat, jamais moyennée) ; sinon la majorité décide terre (altitude > PM95) ou eau, égalité → eau, et la valeur est la moyenne des sous-mailles de ce côté ; maille sans `F5` complet → base rééchantillonnée au pas du niveau (11 et 9 : agrégation 2×2 et 8×8 de la base, origine 567 000 / 444 000 sur le réseau).
- **La plus fine présente l'emporte** : en un point, le moteur prend le niveau le plus fin (15, 13, 11, 9) dont les quatre nœuds bilinéaires (centres de maille) existent, et y applique `_bilineaire_eau` comme aujourd'hui (`bathymetrie.py:122-146`). Entre deux tuiles d'un même niveau : réseau commun, aucun bord. Au bord 15 → 13 : le 13 répond dans une bande d'au plus une maille de 15 (5 m) à l'intérieur de la tuile de 15 (règle 1 : pleine eau ou terrain nu) ; la tuile de 13 est toujours là dessous (`pyramide._portees` inclut la tuile elle-même). Aucun niveau : hors du monde (question S5).
- **Pied des ouvrages** : contrôle de Monde : tout quai de contact (`SLCONS` ligne, CATSLC 6, 15, 16, ceux que lit `_quais_monde`, `zone.py:800-823`) à plus de 10 m du bord des tuiles de 15. Mesuré : Le Havre 1 639 m et Port 2000 13 480 m, tous dedans ; estuaire 347 m dehors, `SES-SLCONS-0019` et `-0020` « Quai en Seine » à Honfleur (614 292 / 465 421, 614 642 / 465 428) : il manque la tuile `15/16406/11193` (règle 2 tenue avec elle ; question S4).
- **Pytheas, interface seulement** :
  - `bathymetrie.py` : nouvelle classe `BathymetrieNiveaux` après la ligne 378, mêmes méthodes que `BathymetrieGrille` (`cotes`, `cote`, `cotes_carte`, `message`, `fond`, `cote_min`, `chenaux` vide, `isobathes`, `cote_terre`), plus `present(n, e)` ; `pas` = pas le plus fin (5 m). `BathymetrieGrille` (253-378) ne change pas ; le refus des NaN (294-295) reste pour elle.
  - `zone.py` : `_charger_monde` (688-764) aiguille sur le format de l'index : format 2 → grilles des tuiles (703-708), chemins `tuiles/z/x/y/…` (717-724), plus de `bathy` dans `employes` (741-742) ; `dans_emprise` (286-288) → `present` pour un monde en pyramide ; `monde.json` sans `contour` ni `niveaux_m` (692-694 ne les lisent pas).
  - `bibliotheque.py` : `lire_json_monde` (670-691) accepte le format 2 pour l'index (paramètre du format, 682) ; rien d'autre (`chemin_zone` 433-436 trouve déjà `monde\manche\monde.json`).
  - `contact.py` : rien. Les lignes 323 et 413 lisent `zone.bathymetrie.pas` : 5 m, qui est le pas local à tout quai de contact tant que le contrôle ci-dessus passe.
- **Mémoire du serveur, embouchure** (`poids.log`, float32) : mailles réelles 3 236 878 au 15, 4 654 477 au 13, 711 730 au 11, 194 285 au 9, soit 33,6 Mo (35,3 Mo sur disque en rectangles à NaN). Mosaïques par niveau sur la boîte des tuiles : 32,6 Mo (15, remplie à 38 %), 29,2 (13), 3,8 (11), 1,0 (9) : **66,6 Mo**, contre 10,7 Mo pour les deux grilles d'aujourd'hui. Grille du message « zone » : pas de 1 280 m sur la boîte du monde (64,2 × 39,0 km, 1 664 cotes, `COTES_MESSAGE_MAX`, `zone.py:105`).

## 4. Le monde à la racine (`build/monde/` = `Pytheas\monde\manche\`)
- `monde.json` (format 1, unique) : `zone` « manche », `nom` « Manche », `version`, `projection`, `emprise` {x_min, x_max, y_min, y_max} = boîte des grilles (sans `contour`), `niveaux` = ceux des maîtres, qui doivent être égaux (aujourd'hui les trois portent le site « Le Havre », ZH −4,79, PM95 +3,15 : contrôle d'égalité, arrêt sinon), `tuiles` {`index`}.
- `manifeste.json` (format 1, unique) : tous les fichiers du monde, `ecdis/` et `mentions.md` compris ; `zone` « manche » ; version calculée comme aujourd'hui (`generer.py:1238-1257`).
- `paquet.json` (unique, écrit par `paquet`) : `format` 2, `monde`, `date`, `version` (celle du manifeste), `recette` (verdict), `cellules` {nom : {maître, édition}} ; plus de liste `fichiers` : celle d'aujourd'hui donne des chemins `monde/…` qui ne sont pas ceux de `Pytheas\monde\le_havre\` (dossier aplati, sans `recette/`).
- `balisage.json`, `obstacles.json` : union des maîtres, clés `id_monde` (préfixe de chaque maître, déjà uniques), doublons ôtés par la règle du point 1 et listés ; contenu de chaque entrée inchangé.
- `remarquables/` : union ; un même nom doit avoir les mêmes octets, sinon arrêt ; `bati_<z>_<x>_<y>.glb`, `mobilier_<z>_<x>_<y>.glb`. `banque/` : union des modèles employés, `catalogue.json` fusionné (entrées identiques ou arrêt).
- `ecdis/ENC_ROOT/` : toutes les cellules de tous les maîtres (base comprise) et un `CATALOG.031` qui les liste. **Question 33** : FIDN de la cellule = rang du maître × 10⁷ + FIDN de sa table `ids` (2³² − 2 laisse 428 maîtres de 10⁷ objets) ; la table `ids` ne change pas. Sans cela, deux quais de maîtres différents au même FIDN se confondent : `_quais_monde` ne garde qu'un objet par LNAM (`zone.py:814-817`).
- `mentions.md` (unique) : union des jeux du registre de tous les maîtres, triés, et de leurs sources hors registre.

## 5. Côté simulateur
- **Rangement (question 34)** : `Pytheas\monde\manche\` ; le scénario nomme `manche` et place ses navires en Lambert (le plan ne change pas : positions des scénarios du Havre gardées) ; `le_havre`, `port_2000` (index format 1) et `essai` (`zone.toml`) restent jouables par leur code d'aujourd'hui, inchangé ; retirés à la bascule (S3).
- **Serveur** : publie comme aujourd'hui `monde.json`, `balisage.json`, `tuiles/index.json` (placements compris), `banque/catalogue.json` ; secondaires sous `tuiles/`, `banque/`, `remarquables/` ; rend les cellules de `ecdis/ENC_ROOT` (`rendre_monde`, `_decor_monde`, `_quais_monde` inchangés). Grilles entières en mémoire au chargement (§ 7.5.3).
- **Phileas** (`decor_tuiles.gd`) : index format 2 → `charger_monde` (144-166) lit z/x/y et `coins` ; une tuile se charge si la distance du navire à son quadrilatère est sous le rayon de son niveau (15 et 16 : 3 km ; 13 : 10 km ; 11 et 9 : 40 km ; hystérésis comme aujourd'hui), les plus proches d'abord ; une tuile grossière reste affichée sous les plus fines et en écarte ses fragments par un masque (le mécanisme du « lointain »), tracé d'après les `coins` ; `_placer` (299-301) pose à `coins[0]` ; `sous_tuile` (215-222) teste les quadrilatères affichés ; placements de l'index chargés selon `anneau` (`toujours`, 10 km, 3 km), indépendants des tuiles ; `altitude.*` jamais demandés. Le shortcut `HORIZON_MONDE` (56-59) disparaît.
- **Protocole** : rien à demander pour `protocole.py` ni `protocole.gd` : aucun rôle ni champ nouveau (placements dans l'index, `zone.emprise` reste un rectangle, grille du message au même schéma, `ZONE` 1934-1982 et rôles 248-257 inchangés). Seulement, si l'agent principal le juge utile, une ligne au journal des versions de `PROTOCOLE_RESEAU.md` : contenu de `tuiles/index.json` au format 2 ; un poste antérieur refuse l'index (`decor_tuiles.gd:146`) et n'affiche pas le décor de ce monde.

## 6. Contrôles automatiques
- `config/monde.toml` : listes = JSON validé (+ S4), `controle_ecart` vide, parent de chaque tuile listé, quais de contact à plus de 10 m du bord du 15.
- `tuiles/index.json` : chaque tuile une fois, dossier = z/x/y, fichiers présents et eux seuls, `coins` recalculés par `pyramide` au mm, `source` non vide.
- Grilles : au 15, chaque maille d'un contour égale au MNT de son maître au bit près, et hors contour au premier MNT qui la couvre ; chaque maille du réseau d'un niveau dans une seule tuile, aucune manquante dans l'union des contours (aucun jour entre tuiles) ; 13, 11, 9 recalculés par une seconde écriture de la règle et comparés au bit ; maille de 13 dans un `DRGARE_A` à sa cote ; moteur (`BathymetrieNiveaux`) sur 10 000 points tirés : valeur du 15 égale à l'ancienne `BathymetrieGrille` du Havre et de Port 2000 dans leurs contours (aucun jour entre niveaux : un point de l'union du 15 a toujours une réponse).
- `terrain.glb` : sommets du bord d'une tuile égaux à ceux de la voisine du même niveau ; tuile de 13 présente sous chaque tuile de 15. `ouvrages.glb`, `flottants.glb`, placements, bâti : chaque `id_monde` à la même position monde, au mm, que dans `build/godot` d'avant (Le Havre, Port 2000 édition 3), longueurs et aires des morceaux sommées par objet égales à 1 cm².
- Racine : `balisage.json` et `obstacles.json` = union des sorties d'aujourd'hui maître par maître, champ pour champ, moins les doublons listés ; `remarquables/` et `banque/` sans conflit d'octets ; cellules relues par GDAL, LNAM uniques entre maîtres (un même objet dans deux bandes d'un maître admis) ; `mentions.md` couvre tous les jeux ; manifeste exact (`controler_manifeste`) ; deux passes, même version.
- Pytheas : monde chargé, banc d'essais inchangé ; Phileas : `verifier_tuiles_monde.gd` sans fenêtre (tuile à ses coins, placement à x, y, rien après retrait).

## 7. Découpage en tâches (une à la fois sauf « parallèle »)
1. **Contrat** — agent principal, `docs/30_monde.md` (§ 7.5.2, 7.12.1, questions 27, 33, 34), `docs/50_postes.md` (bord du monde) ; d'après ce compte rendu et les réponses d'ETDEL. Contrôle : relu par ETDEL.
2. **Fiche du monde** — Monde, `monde_3d`, Sonnet ; `config/monde.toml` (nouveau), lecture dans `pyramide.py`. Contrôle : point 6, première ligne.
3. **Base de la Seine aval** (si S2 = a) — Monde, `monde_s57`, Sonnet ; nouvelle fiche de fenêtre `config/zones/base_seine_aval.toml`, téléchargements à l'accord d'ETDEL. Contrôle : `base_couture` avec `base`. Parallèle à 2 et 4.
4. **Grilles** — Monde, `monde_3d`, Opus ; `outils/monde_3d/grilles.py` (nouveau : `F5`, agrégation, NaN, en-têtes). Contrôle : grilles du point 6. Parallèle à 6 et 7.
5. **Tuiles 3D** — Monde, `monde_3d`, Opus ; `outils/monde_3d/monde.py` (nouveau : découpe au contour, Blender, index), `construire_blender.py` (origine et dossier lus par tuile dans la description, lignes 40, 228-229, 297-301 ; l'ancien chemin les fournit pareil). `generer.py` inchangé (importé). Contrôle : terrain, ouvrages, mêmes octets. Après 4.
6. **Données moteur du monde** — Monde, `monde_3d`, Sonnet ; `donnees_moteur.py` (union, doublons, plus de `bathy/` sur le nouveau chemin). Contrôle : racine du point 6.
7. **Cellules et paquet** — Monde, `monde_s57`, Sonnet ; `exporteur.py` (FIDN, 294-300), `paquet.py` (monde, mise en page de Pytheas, `paquet.json`, mentions). Contrôle : LNAM, GDAL, mentions.
8. **Bâti, décor, sol, placements** — Monde, `monde_3d`, Sonnet ; `bati.py`, `decor.py`, `sol.py`, `monde.py`. Contrôle : positions égales à l'ancien découpage. Après 5.
9. **Recette** — Monde, `monde_recette`, Opus ; `recette.py` sur `build/monde`. Après 4 à 8.
10. **Moteur** — Pytheas, agent principal, Opus ; `bathymetrie.py`, `zone.py`, `bibliotheque.py`. Contrôle : point 6, Pytheas ; banc. Dès que 4 a livré, parallèle à 5 à 9.
11. **Vue 3D** — Phileas, `rendu3d`, Opus ; `decor_tuiles.gd`, `outils/verifier_tuiles_monde.gd`. Après 5 et 8, parallèle à 9 et 10.
12. **Bascule** — orchestrateur : production complète, validation d'ETDEL, `Pytheas\monde\manche\`, scénarios repointés, `le_havre` et `port_2000` retirés, dossier d'essai.

## 8. Questions pour ETDEL
**Stratégiques** (défaut en gras) :
- S1. 28 tuiles de 15 sans aucun MNT de maître (darse de l'Océan, Grand Canal, bassins de Lancement, Henry Deschênes ; `couverture.log`) : (a) les construire au 15 depuis la base (25 m rééchantillonné à 5 m : rien de plus que le 13, 3 Mo de plus) ; **(b) ne les construire qu'avec leur maître ; d'ici là le 13 y répond**, et le bord 15/13 y recoupe ces bassins de décor.
- S2. La Seine à l'est de 0°30′ E (x > 634 000) et les tuiles de 9 n'ont pas de base : (a) étendre la base maintenant (fenêtre « Seine aval », RGE ALTI et MNT de façade à télécharger) ; (b) premier monde arrêté au bord de la base (vers Tancarville), Port-Jérôme ensuite. **Défaut : b pour le premier monde, a en tâche 3 dès ton accord pour les téléchargements.**
- S3. **Un dossier `monde\manche\`, le scénario nomme `manche`** ; `le_havre` et `port_2000` retirés à la bascule, leurs scénarios repointés (positions inchangées). Sinon : un dossier par zone fine.
- S4. **Ajouter la tuile `15/16406/11193` à Honfleur** pour les deux « Quai en Seine » (347 m), ou ne pas en faire des quais de contact.
- S5. Hors de toute grille (bord du monde) : **eau profonde, alerte au poste instructeur seul** ; ou navire arrêté au bord.

**Techniques, pris par moi** :
- Fiche unique `config/monde.toml`, liste de tuiles explicite (la liste validée a des ajouts à la main).
- Grilles seulement dans les tuiles, NaN hors du contour : une copie au lieu de deux, propriété exacte des mailles.
- Index au format 2 seul, `monde.json` et `manifeste.json` au format 1 : un seul aiguillage chez les lecteurs.
- `dossier`, `version`, `i`, `j`, contour densifié, `mobilier.json` retirés : aucun lecteur ; `coins` : Phileas place et masque sans projeter.
- Placements dans l'index avec `anneau` : § 7.5.3 (amers toujours chargés, bâti à 10 km) sans rôle nouveau au protocole.
- Moteur : mosaïque par niveau en mémoire (66,6 Mo), `pas` = 5 m et contact inchangé, gardé par le contrôle des quais.
- Agrégation : dragages à plat, majorité terre/eau, égalité → eau (le chenal n'est jamais rétréci).
- FIDN = rang × 10⁷ + FIDN local (question 33).
- Un seul ZH et une seule PM95 pour le monde, égalité entre maîtres contrôlée. `shortcut:` à remplacer par une PM95 par tuile quand un maître de la Seine amont aura un autre zéro.
- Image du sol : 1 024 px par tuile à tout niveau ; ancien chemin `generer --zone` gardé tel quel jusqu'à la bascule.

## Douteux ou non vérifié
- Mosaïque : 66,6 Mo pour l'embouchure ; pour toute la Manche, les boîtes des niveaux 11 et 9 deviennent trop grandes : le moteur passera à des blocs, sans changer le contrat.
- Coins à quatre sommets : le masque de Phileas s'écarte du bord coupé de la flèche du côté (0,23 m au 13, 3,7 m au 11, 60 m au 9).
- Bâti à 10 km posé sur le terrain du 13 : pieds possiblement en l'air de moins d'un mètre (non mesuré).
- Doublons par `SORIND`/`cleabs` : clé non vérifiée dans les maîtres. Collisions de FIDN des objets dérivés (FIDS 2, numérotés par cellule, `exporteur.py:300`) entre bandes : non traitées (S-58, § 7.10.4).
- Poids du terrain, recousage entre niveaux, cadence : non mesurés. Temps de production : non mesuré.
- Lignes citées relues : celles nommées ici ; `PROTOCOLE_RESEAU.md` lu pour la table des versions et le message `zone` seulement.

## Références
### Documents utilisés
- `.claude/taches/monde_pyramide_contrat.md` ; `.claude/agents/monde_3d.md` ; `CLAUDE.md`.
- `docs/30_monde.md` (§ 7.3, 7.5, 7.6.3, 7.6.4, 7.8, 7.10, 7.11, 7.12, 7.16, À faire 0.29.0, questions 27, 33, 34) ; `docs/50_postes.md` (bord du monde).
- Journaux `monde_pyramide_pas.md`, `monde_pyramide_plan.md`, `monde_pyramide_zone_embouchure.json`.
- Monde (`chantiers\3D`, 42f9b6f) : `pyramide.py`, `generer.py`, `donnees_moteur.py`, `construire_blender.py`, `bati.py`, `sol.py`, `paquet.py`, `exporteur.py`, `recette.py`, fiches `le_havre`, `port_2000`, `seine_estuaire`, `base*`, `region_manche.toml`, maîtres (lecture).
- Pytheas (ebd9f9d) : `zone.py`, `bathymetrie.py`, `bibliotheque.py`, `chemins.py`, `protocole.py`, `PROTOCOLE_RESEAU.md`, `contact.py` ; `monde\le_havre` (`monde.json`, `paquet.json`, `manifeste.json`, index, `bathy`).
- Phileas (24b2da3) : `decor_tuiles.gd`, `decor_zone.gd`, `passerelle_3d.gd`, `paquet_zone.gd`, `verifier_tuiles_monde.gd`.
### Documents utiles
- OSM Wiki, « Slippy map tilenames » ; Cesium, format « quantized-mesh » (recousage entre niveaux).
- OHI S-57 éd. 3.1, partie 3 § 2.1 (FOID et LNAM, unicité par agence) ; S-58 éd. 8.0.0.

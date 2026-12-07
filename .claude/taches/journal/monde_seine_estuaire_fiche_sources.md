<!-- ETDEL © 2026 — compte rendu de la tâche monde_seine_estuaire_fiche_sources (chantier seine, étapes 1 et 2) -->
# Seine, estuaire : fiche et sources (15/11/2026)

**Fiche** `chantiers/seine/config/zones/seine_estuaire.toml` (étape 1 seule, nouveau fichier, non commité). Code **SES** (libre : LHV, PDM, ESS, BASE ailleurs). Rectangle 603 000–619 000 / 464 000–468 000 (64 tuiles ; y_min imposé par la culée Sud du pont à 464 939). Coins WGS84 : 49,41752° N 0,08646° E ; 49,45055° N 0,30815° E. Contour de 41 sommets, chacun avec son motif : 5 sommets Sud de Port 2000 repris (6 709 m communs, aucune surface commune) ; 150 m au Nord de la digue basse du Nord jusqu'au pont ; 100 m à l'Ouest du tablier jusqu'au pré salé ; rive droite +100 m jusqu'à la limite Est (perpendiculaire à l'axe à 5 km, de rive à rive) ; rive gauche +100 m ; pont, 50 m autour du viaduc Sud et de sa culée ; Ratier et Digue Sud de l'Estuaire +150 m ; **îlot du Ratier contourné** (la ligne des 150 m le coupait de 7 m). Surface 2 093 ha : eau 1 672, estran 320, terre 99, digue 1,1 en surface (les digues sont des lignes dans OSM : 10,9 + 6,3 + 1,7 km).
**Fermetures** : avant-port de Honfleur, 113 m de rive à rive, de la « Dique Ouest » (613 447,5 / 465 318,9) à la rive Est (613 560,2 / 465 325,5), **déplacée 45 à 60 m en dedans de la limite OSM** pour garder ses deux feux d'entrée (Q.G. et Q. blanc, sinon 20 et 14 m dehors) ; à l'Ouest jetée, digue, jardin ; à l'Est terre-plein du port, estacade du feu. Canal de Retour fermé à la tête de sa buse (15 m) ; ruisseau sans nom franchi dans le marais ; crique de la rive droite entière dedans.
**Cellules** XX5SESTU / XX4SEAPP, édition 1. **[niveaux]** proposé : site RAM **Balise A** (seul dans le contour) : zh −4,89, pm95 3,16, nm_ign69 0,53, pbma_nm −4,70, zh_carte −4,91. Surfaces dans le contour : ZH −4,991 à −4,837, PM95 +3,145 à +3,181 ; **27 % du contour (x > 614 240) à l'Est de 0,242° E, surfaces remplies, plates** (ZH −4,99, PM95 3,18). Honfleur (PK 355,850, 1,2 km hors du contour) : NM 5,03 contre 4,91 (+12 cm), PBMA +36 cm, ZH en IGN69 identique (−4,379 / −4,38 : même zéro des cartes). Douteux : NM qui monte vers l'amont, marée du monde à plat en amont du pont, marche de 5,5 cm (NM) et 10 cm (ZH du monde) avec Port 2000 sur l'estran ; autre choix possible : site « Le Havre », sans marche, écart aux surfaces 20 cm.

**Téléchargé** : LiDAR HD MNT et MNS à 1 m, boîte [603 820, 464 790, 618 310, 467 460], 3 bandes, 6 fichiers, **309,5 Mo**, `Monde/sources/telechargements/ign_lidar_hd_seine_estuaire/` ; sans donnée sur 5,6 % des terres et digues. **Registre** : ligne `ign_lidar_hd_seine_estuaire` ajoutée par l'outil du registre, lancé sur une copie (seule cette ligne change). L'outil s'arrête ensuite sur une erreur qui existait déjà : `ign_rge_alti` n'est ni inscrit ni écarté.
**BD ORTHO 20 cm** : 135 dalles listées dans la fiche (`ortho_20cm_dalles`), aucune en commun avec le_havre ni port_2000, environ **57 Mo** (0,42 Mo par dalle comme à Port 2000). **Rien n'a été téléchargé** : `outils/monde_socle/telecharger.py` doit d'abord recevoir deux lignes. Après la ligne `PORT_2000 = …` (l. 46) :
`SEINE_ESTUAIRE = [pyproj.Transformer.from_crs(2154, 4326, always_xy=True).transform(x + 200, y + 200) * 2 for x, y in tomllib.loads((CONFIG / "zones" / "seine_estuaire.toml").read_text(encoding="utf-8"))["sources"]["ortho_20cm_dalles"]]`
Dans TABLE, après la ligne `ign_bd_ortho_port_2000` (l. 83) :
`*[("ign_bd_ortho_seine_estuaire", "wms", WMS_IGN, {"couche": "ORTHOIMAGERY.ORTHOPHOTOS", "format": "image/jpeg", "pas": 0.2}, centre, "ign_bd_ortho/seine_estuaire") for centre in SEINE_ESTUAIRE],`
Ensuite, une ligne au registre pour ce jeu (`ign_bd_ortho/seine_estuaire/*.jpg`).

**Couverture du contour** : OSM 100 % (il manque deux tronçons de digue, vus sur la BD ORTHO : 610 937→612 069 et 614 850→616 150) ; BD ORTHO du décor et RGE ALTI 100 % ; LiDAR HD : terres 94 % ; Litto3D 16 dalles, 50 % du contour en dalle, **13,8 % avec donnée** (rien dans le chenal) ; MNT de façade 96,5 % ; carte SHOM d'ETDEL (MBTiles 04) 81 % au zoom 17, plan à 1 m absent ; marée et courant : 27 % extrapolés ; RAM : Balise A dedans. **Recompte** (préparation : à moins de 1,2 km de l'axe) : balisage du SHOM 158 contre **130 dans le contour**. Les 28 qui manquent : 20 dans l'avant-port et les bassins de Honfleur, 7 au feu de la Falaise des Fonds (sur la falaise, à 316 m) et 1 sur la rive de Honfleur. Épaves 3 et obstructions 20 : mêmes nombres. Litto3D sur l'axe, de 1,2 à 5 km (préparation : 1,3 km).
**Feux, Pub 114 face au SHOM** (rien n'entre au maître) : n° 8612 Ratier A, V.Q.W. 10 m 4 M, d'accord ; 8618 Digue de Ratier, V.Q.(9) 10 s 16 m, **portée 6 M contre 6,5 M au SHOM** ; 8620 tête de la Dique Ouest, Q.G. 10 m 6 M, d'accord ; 8616 Falaise des Fonds, Fl.(3)W.R.G. 12 s 15 m, secteurs et portées d'accord, mais **hors du contour** (à admettre hors du patch à l'étape 6). Le SHOM a d'autres feux que la Pub 114 n'a pas : Q. blanc de la pointe Est de Honfleur, feux de bouées et de quais, feux d'obstacle et Fl. du pont.
**Ce qui, dans le code, gênerait un tronçon de fleuve (rien n'a été corrigé)** :
- La fiche et les outils marchent tels quels : fiche lue ; `squelette.dessiner` en mémoire (8 terres, 5 COALNE, 6 SLCONS) ; `fonds.Grille` et `fonds.sources`.
- `squelette` ne donne aucune cote aux digues qui sont des lignes OSM (digue basse du Nord, Ratier : x3d_hauteur vide).
- `telecharger.py` a ses zones écrites en dur.
- Un seul zéro et une seule image de carte par fiche ; `fonds` ne contrôle le zéro qu'au site.
- `bati` prend tout le rectangle, donc une bonne part de Honfleur.
- `navigation` exige un alignement (`nav["alignement"]`, l. 403).
- `telecharger_lidar` ne prend qu'une boîte : 38,7 km² téléchargés pour 7,3 km² de terres.
- `Milieux` prend la plus grande eau pour le large.
- Marée et courant du fleuve absents.
**Non vérifié ou douteux** :
- Hauteur des têtes de digue contre le zéro des cartes 6683, 7420 et 7419 : pas lue (le service du SHOM n'a pas été ouvert).
- Limite Est à 13 m de la pointe de l'îlot de la rive droite.
- Bout Est réel de la digue basse du Nord : seulement sa fin dans OSM.
- Contour à valider par ETDEL.
Vue : `captures/monde_seine/estuaire_contour.png`. Scripts : `scratchpad/seine_estuaire/`.

## Références
### Documents utilisés
- `.claude/taches/monde_seine_estuaire_fiche_sources.md`, `.claude/agents/monde_s57.md`, `.claude/taches/journal/monde_seine.md`.
- `docs/30_monde.md` : § 7.3, 7.4, 7.5.1, 7.5.2, 7.6.3, 7.8.1.
- `config/zones/port_2000.toml`, `le_havre.toml` ; `outils/monde_s57/` (`telecharger_lidar`, `squelette`, `fonds`, `navigation`, `bati`) ; `outils/monde_socle/` (`telecharger`, `registre`) ; `maree/` (ZH, PM95, `evaluation.py`).
- Sources : OSM (02/11/2026), IGN décor baie de Seine et LiDAR HD, SHOM Balisage maritime, Épaves et obstructions, Informations portuaires, RAM 2025, Litto3D, HOMONIM, NGA Pub 114.
### Documents utiles
- Cartes du SHOM 6683, 7420, 7419 (cartouche : zéro) ; NGA Pub 191 ; HAROPA (cotes du chenal, marégraphes) ; GIP Seine-Aval.

## Relecture de l'agent principal (15/11/2026)
- Rejoué par moi : la fiche se charge ; contour de 41 sommets, valide, 2 092,6 ha, dans le rectangle calé sur la grille ; cinq sommets repris de Port 2000, 6 708,8 m de limite commune, aucune surface commune avec Port 2000 ni avec Le Havre ; l'axe coupe la limite Est à 5,0 km ; `fonds.Grille` : 800 × 3 200 mailles. Dépôt : la fiche (nouvelle) et une ligne du registre, rien d'autre ; 296 Mo de LiDAR HD dans `sources/`.
- Vue regardée. À dire à ETDEL avant validation : la vasière de la rive droite à l'Est du pont est dans la zone (la limite Est, à 5 km, passe au-delà du bout de la digue basse du Nord) ; îlot du Ratier contourné ; fermeture de Honfleur 45 à 60 m en dedans de la limite d'OSM pour garder les deux feux d'entrée ; bande de terre de 100 m.
- **Niveaux : je ne suis pas la proposition de l'agent.** Le site « Balise A » change `nm_ign69` (0,53 contre 0,585) : le zéro du monde 3D, qui est le niveau moyen, ferait une marche de 5,5 cm le long des 6,7 km de limite commune avec Port 2000. Ma recommandation : les niveaux du site « Le Havre », comme Port 2000 (décision d'ETDEL du 13/11/2026 : pas de marche entre deux cellules), le zéro des cartes étant le même en IGN69 (−4,375 et −4,38). À trancher par ETDEL.
- Non revérifié par moi : les parts de couverture des sources, le recompte du balisage (130 objets), les feux de la Pub 114, les 5,6 % de terres sans LiDAR HD (à situer à l'étape 3).
- BD ORTHO à 20 cm non téléchargée : deux lignes à ajouter dans `outils/monde_socle/telecharger.py`, hors du périmètre de cette session ; accord à demander.

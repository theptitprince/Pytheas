<!-- ETDEL © 2026 — compte rendu : secteur annoncé au réglage de la vue contre secteur vu dans la fenêtre Vue (séance d'essai du 14/12/2026) -->
# Secteur de la vue : réglage contre fenêtre Vue

Retour d'ETDEL (16/12/2026) : « dans le réglage de la vue, le secteur sélectionné ne colle pas vraiment à ce qui est vu dans la fenêtre vue ».

## Ce qu'ETDEL jouait le 14/12
D'après les journaux du serveur et des ordres (`_SIMU_ESSAI\Pytheas\enregistrements\sessions\2026-12-14_*`) :
- une fenêtre Vue **placée par le configurateur** (« vue centre », PC `DESKTOP-AIDAN7D`) : son champ publié ne dépasse jamais 40°, la borne d'une vue placée (une vue libre monte à 75°) ;
- l'onglet VIEW dans des fenêtres **libres** : conning sur tablette et sur téléphone (« instruments, libre »), plus de 1 300 ordres de regard dans la seule session de 17:18.

`enregistrements\cabines\etat.json` ne garde plus que la disposition d'exemple (« exemple_deux_ecrans », sans écran attribué) : la place exacte de sa « vue centre » n'est pas retrouvée. Les mesures prennent l'écran de l'exemple (59,8 cm de large à 0,70 m de l'œil), de face puis tourné de 23,1° sur bâbord.

## Diagnostic (code de `main` 88677af, avant correction)
Le secteur n'a pas de réglage propre : on règle le regard et le champ. L'arc de l'onglet VIEW et le cône de la carte de l'instructeur le déduisent, chacun avec sa formule ; la caméra en a une troisième.

| N° | Cause | Où |
|---|---|---|
| 1 | Une fenêtre libre ne reçoit pas les écrans de vue de la cabine (aucune affectation) : son arc retombe sur la formule d'une vue libre en 16:9 | `Pytheas/pytheas/serveur/reseau.py:885`, `Phileas/poste/conning/onglet_vue.gd:113` |
| 2 | La carte de l'instructeur ignore toujours les vues placées : ni leur largeur, ni leur décalage d'azimut | `Phileas/instructeur/regards_vues.gd:36` |
| 3 | Une vue placée borne son champ à 40° ; l'onglet, qui commande 75° en quittant les jumelles, ne borne pas le sien : arc 2,1 fois trop large même dans une fenêtre de la cabine | `Phileas/poste/passerelle_3d.gd:1334`, `Phileas/poste/conning/onglet_vue.gd:117` |
| 4 | Vue libre : la caméra tient le champ **vertical**, donc l'ouverture horizontale change avec le format ; l'arc et le cône supposent 16:9 (`format` n'est jamais renseigné) | `Phileas/poste/passerelle_3d.gd:1330`, `Phileas/poste/conning/onglet_vue.gd:64`, `Phileas/instructeur/regards_vues.gd:12` |
| 5 | Un onglet VIEW ouvert après la vue ne reçoit rien avant le prochain geste : il reste à 75° droit devant | `Pytheas/pytheas/serveur/reseau.py:929` (envoi à l'instructeur seulement) |

Le **configurateur de cabine** est juste : il annonce 46,3° et, pour les deux écrans d'essai, des bords à ±23,1° et de −46,3° à 0°, ceux de la caméra.

Pistes écartées : centre du secteur (bien compté depuis le cap, des deux côtés), convergence (le cône part du cap grille), position de l'œil (les musoirs tombent au pixel calculé), arrondi (0,1° au plus).

## Écart mesuré avant
Gisements des bords de l'image relevés à travers la caméra réelle de la passerelle 3D, regard droit devant ; mêmes écarts à 45°, au travers et sur l'arrière.

| Vue | Champ | Annoncé (onglet VIEW d'une fenêtre libre, carte) | Vu |
|---|---|---|---|
| Placée, écran de face | 40° | −32,9° à +32,9° | −23,1° à +23,1° |
| Placée, écran de face | 22,9° (molette, valeur du 14/12) | −19,8° à +19,8° | −12,9° à +12,9° |
| Placée, écran de face | 7° (jumelles) | −6,2° à +6,2° | −3,9° à +3,9° |
| Placée, écran tourné de 23,1° sur bâbord | 40° | −32,9° à +32,9° | −46,3° à 0° |
| Placée, de face, jumelles quittées depuis l'onglet | 75° commandés | −53,8° à +53,8° (onglet d'une fenêtre de la cabine : ±48,8°, calculé) | −23,1° à +23,1° |
| Libre 16:9 | 75° | −53,8° à +53,8° | −53,8° à +53,8° |
| Libre 4:3 | 75° | −53,8° à +53,8° | −45,7° à +45,7° |
| Libre portrait 9:16 | 75° | −53,8° à +53,8° | −23,3° à +23,3° |
| Libre, vue et conning (1600 × 630) | 75° | −53,8° à +53,8° | −62,8° à +62,8° |

Les ouvertures de 60° et 90° (vue libre) montrent la même loi : justes en 16:9, fausses ailleurs. 120° n'est pas réglable : la vue s'arrête à 107,5°.

Vérifié dans la vraie chaîne (serveur, vue, conning libre, poste instructeur ; chenal du Havre) : la perche Olsen (−24,4°) et la bouée LH18 (+31,9°) étaient dans le secteur annoncé et absentes de la fenêtre.

## Correction
- **Un seul calcul du secteur**, `Phileas/socle/panorama.gd` (`secteurs`, `champ_horizontal`), pour la caméra, l'arc de l'onglet VIEW et le cône de la carte ; les copies de la formule sont retirées. Le fichier quitte `poste/vue3d/` pour `socle/` : Phileas Instruments, Android, Radar et ECDIS sont exportés sans `poste/vue3d/`, et l'onglet VIEW en a besoin.
- **Le serveur joint à la vue relayée les écrans de vue placés ouverts** (`vue.panorama`, champ facultatif, PROTOCOLE reste 1) ; il la renvoie quand ils changent et à une fenêtre sans vue 3D qui arrive. Aucune vue ouverte (reconnexion) : dernier secteur gardé.
- **Vue libre : l'ouverture horizontale est tenue** ; `champ` reste le champ vertical en 16:9, donc rien ne change dans une fenêtre 16:9. La mire des jumelles suit.

### Lignes touchées (toute la branche contre `main` 88677af, numéros de la branche)
| Fichier | Lignes |
|---|---|
| `Phileas/entrees/touches.gd` | 38 à 39 ; 176 à 179 |
| `Phileas/poste/vue3d/timonerie.gd` | 25 ; 50 à 53 ; 60 à 62 ; 98 à 100 ; 108 ; 147 à 184 |
| `Phileas/socle/postes_vue.gd` | 63 ; 65 à 66 ; 88 à 91 ; 105 |
| `Phileas/reseau/client_pytheas.gd` | 423 à 424 ; 427 ; 429 |
| `Phileas/tests/coherence_navires3d.gd` | 68 |
| `Phileas/instructeur/configurateur/configurateur.gd` | 88 à 90 ; 220 à 224 ; 350 à 353 ; 792 à 807 ; 1222 ; 1276 à 1279 |
| `Phileas/instructeur/configurateur/modele_cabine.gd` | 167 à 183 ; 438 à 440 |
| `Phileas/instructeur/regards_vues.gd` | 4 à 5 ; 10 à 11 ; retrait après 13 ; 29 à 38 ; retrait après 46 ; 48 à 58 |
| `Phileas/poste/conning/onglet_vue.gd` | 13 à 14 ; 20 ; 25 à 26 ; 36 ; retrait après 39 ; retrait après 42 ; 52 ; 60 à 61 ; retrait après 73 ; 92 ; 99 à 100 ; 102 à 104 ; 145 à 149 ; 153 à 157 ; 160 à 161 ; 164 à 165 ; 168 ; 170 ; 173 à 174 ; 186 à 187 ; 315 à 321 |
| `Phileas/poste/passerelle_3d.gd` | 54 ; 61 à 62 ; 112 ; 302 à 304 ; 395 ; 878 à 879 ; 1055 à 1061 ; 1100 ; 1105 à 1110 ; 1130 à 1131 ; 1140 ; 1233 ; 1237 ; retrait après 1246 ; 1249 ; 1338 ; 1342 à 1343 |
| `Phileas/poste/poste.gd` | 143 ; 201 à 202 ; 341 ; 776 à 777 ; 804 ; 812 ; 816 ; 821 à 822 ; 925 à 926 ; 928 à 931 ; 985 ; 2128 ; 2132 à 2133 ; 2135 à 2142 ; 2146 ; 2157 à 2158 ; 2186 à 2187 ; 2193 à 2195 ; 2430 à 2434 ; 2438 ; retrait après 2464 ; 2494 à 2505 ; 2542 à 2546 ; 2562 |
| `Phileas/reseau/protocole.gd` | 265 à 268 ; 1261 à 1262 ; 1862 à 1863 ; 1873 à 1874 ; 2530 à 2536 ; 2589 à 2590 ; 2765 à 2768 ; 2771 à 2773 ; 4457 à 4458 |
| `Pytheas/pytheas/serveur/cabines.py` | 52 à 53 ; 62 ; 112 à 125 ; 342 à 348 ; 475 ; 489 à 490 ; 686 à 688 ; 700 à 702 ; 720 à 722 |
| `Pytheas/pytheas/serveur/reseau.py` | 196 ; 879 ; 895 ; 899 à 909 ; 949 ; 1274 ; 1505 à 1507 ; 1527 à 1544 |
| `Pytheas/pytheas/commun/protocole.py` | 300 à 303 ; 503 ; 1018 à 1020 ; 1711 à 1724 ; 1726 à 1727 ; 1843 à 1847 ; 1903 à 1905 |
| `Phileas/poste/vue3d/panorama.gd` | déplacé en `Phileas/socle/panorama.gd` ; ajouts : en-tête, `FORMAT_REFERENCE`, `champ_horizontal`, `secteurs`, `image_utile` |
| `docs/50_postes.md` | § Regard, § 11.9, configurateur (§ 11.11), § 11.2 Points de vue, questions ouvertes 25 et 26 |
| `docs/40_navires.md` | § 8.6, une puce |

## Écart mesuré après
- `Phileas/outils/verifier_secteur_vue.gd` (nouveau) : 352 contrôles (3 vues, 3 ou 4 champs, 4 formats, 4 regards, onglet et carte). Code d'avant : 340 échecs. Code corrigé : 0, **écart au plus 0,00°**.
- Captures : chaque repère visible tombe au relèvement calculé ; arc et cône donnent −46,3° à 0° et ±23,1° pour les vues placées.
- `tests/noyau` et `tests/serveur` : 857 passés, 1 sauté (zone `essai_monde` absente, sans rapport), 0 xfail. Nouveau : `test_vue_relayee_porte_les_ecrans_de_vue_places`.
- Paquets exportés « Phileas Instruments » et « Phileas Android » (sans 3D) : l'onglet VIEW s'y charge et donne le bon secteur ; le conning du paquet Instruments, relié au serveur et à une vue placée, montre −46,3° à 0° (`apres\placee_babord_onglet_view_paquet_instruments.png`). Le paquet Android a tourné sous Windows, pas sur un appareil.
- `verifier_protocole.gd` : 211 trames valides, 249 refusées, 0 faute. `verifier_configurateur_roles.gd` et `verifier_cabines_instructeur.gd` : conformes.

Captures (hors dépôt) : `_SIMU\captures\secteur_vue\` : `planche_*.png` (avant au-dessus, après au-dessous), originaux dans `avant\` et `apres\`.

## Diagnostic : angle de vue depuis la timonerie (sans correction)
Retour d'ETDEL (16/12/2026) : « si je prends la vue centrée avant, on ne voit pas les bords des sabords ni les instruments ni l'étrave […] Défaut du navire que j'ai pris ou défaut sur tous les bateaux ? »

**Réponse : sur tous les navires.** Deux causes s'ajoutent :
1. **Le cadre de la vue placée est étroit en hauteur.** Un écran de 27 pouces à 0,70 m montre de +11,0° à −15,9° (27° en tout) et ±23,1° en largeur. Au même point, une vue libre (75°, soit ±37,5°) montre déjà montants et console, et l'étrave quand rien ne la cache.
2. **Les yeux sont trop en avant.** À 1,20 m des vitres, ils se trouvent **au-dessus du pupitre**, là où personne ne se tient : le bord arrière du pupitre est 0,7 m en arrière d'eux sur l'E-Flexer, 0,55 m sur le Barfleur et le porte-conteneurs. Sur le chalutier, ils sont 0,4 m derrière le pupitre.

### Ce qu'on voit droit devant
Angles sous l'horizon, dans l'axe, relevés sur les faces des modèles affichés. « Bas des vitres » : premier obstacle, appui de vitre ou dessus du pupitre.

| Navire | Étrave | Bas des vitres, recul 0 | 0,5 m | 1 m | 2 m | 3 m | 4 m (point arrière) |
|---|---|---|---|---|---|---|---|
| `ferry_eflexer` | −18,6° environ (lu sur l'image) ; mâtereau à −9,4° | −28,7° (écrans du pupitre) | −18,6° | −13,7° | −8,9° | −6,6° | −5,2° |
| `ferry_barfleur` | cachée, sous −30° ; mâtereau à −16,9° | −30,1° (appui) | −22,3° | −17,6° | −12,3° | −9,5° | −7,7° |
| `conteneurs_elance` | cachée par les conteneurs, visibles dès −0,8° | −30,1° | −22,3° | −17,6° | −12,3° | −9,5° | −7,7° |
| `peche_chalutier` | −12,1° | −38,2° (pupitre ; appui à −30°) | −26,7° (appui à −22°) | −20,3° (appui à −18°) | −12,3° | −9,5° | −7,7° |

| Entre dans la vue placée (+11,0° à −15,9°, ±23,1°) | 0 | 0,5 m | 1 m | 2 m | 3 m | 4 m |
|---|---|---|---|---|---|---|
| Montants des vitres | non | au ras des bords | oui | oui | oui | oui |
| Pupitre | non | non | E-Flexer : une bande ; autres : non | oui | oui | oui |
| Haut des vitres | non | non | non | non (+11,7°) | oui (+9,2°) | oui (+7,6°) |
| Étrave de l'E-Flexer | non : mâtereau seul | non : mâtereau seul | non, cachée par le pupitre | non, cachée | non, cachée | non, cachée |
| Étrave du chalutier | oui | oui | oui | oui | oui | oui |

**On ne peut pas tout avoir** : sur l'E-Flexer, l'étrave se voit seulement à moins de 0,5 m de recul et avec une vue qui descend à −19° ; plus en arrière, le pupitre la cache. Sur le Barfleur, l'étrave ne se voit d'aucun de ces points dans l'axe, quel que soit le champ.

**Bande panoramique** : elle ôte de la hauteur, donc du cadre. Sur ce même écran, une bande centrée de 50 % montre de +4,2° à −9,4° : le pupitre n'y entre qu'à partir de 2 m de recul, le haut des vitres d'aucun de ces points. Un écran plus grand ou plus proche compense : c'est l'intérêt du projecteur.

### Remèdes possibles
| Remède | Effet | Ampleur | Ce qu'il déplace d'autre |
|---|---|---|---|
| A. Point « timonerie » mis **derrière le pupitre** : recul du point de vue seul, 1,0 m sur les grands navires, 0 sur le chalutier | montants vus sur tous, un peu de pupitre sur l'E-Flexer | petite : `position_poste` de `Phileas/socle/postes_vue.gd`, plan des points de vue | ni feux de côté, ni pupitre, ni fiche, si `x` de `[postes_de_vue]` ne bouge pas ; le point « arrière » reste à 4 m de `x` |
| B. **Recul réglable au poste**, de 0 (contre la vitre) à 4 m, par vue, gardé | l'officier avance voir son étrave ou recule, comme à bord | moyenne : touches, onglet VIEW, champ facultatif du message `vue` | protocole et onglet VIEW (session des onglets) |
| C. Champ vertical plus grand sur une vue placée | tout entre, mais l'écran n'est plus à l'échelle vraie | petite | raccord entre écrans, distances jugées à l'œil faussées |
| D. Vue inclinée vers le bas (TILT, déjà réglable) | étrave vue au recul 0, horizon remonté | nulle | verticales fuyantes ; écrans voisins mal raccordés |
| E. Écran posé plus bas ou plus grand au configurateur (déjà réglable) | la vue descend plus bas, à l'échelle vraie | nulle | rien |

**Recommandation : A, puis B.** Le défaut derrière le pupitre est la place réelle de l'officier ; à bord, on avance jusqu'à la vitre pour voir son étrave, et B le permet. Ni C ni D par défaut. Pour un projecteur, E suffit.

Captures : `_SIMU\captures\secteur_vue\point_de_vue\`, `planche_<navire>.png` (6 reculs, vue placée à gauche, libre à droite) et profils de visée `<navire>.txt`. Recul simulé par une modification provisoire, retirée.

## Hauteur d'image utile d'une fenêtre Vue (ETDEL, 16/12/2026, pour un vidéoprojecteur)
**Réglage** : au configurateur, place d'une vue (ou vue et conning), « Hauteur utile (%) » de 30 à 100, 100 par défaut, et « Place de l'image » : centrée, en haut, en bas. Le reste de l'écran est noir. Gardé avec la cabine (`image_hauteur`, `image_position`, facultatifs) : une cabine enregistrée avant s'ouvre comme avant.

**Chemin** : place → serveur (`cabines.py`, `zone_image`) → affectation (`image_haut`, `image_bas`) → fenêtre Vue, qui se pose dans la bande ; la caméra se recadre par le calcul déjà en place. Le secteur horizontal, l'arc et le cône ne changent pas.

**Horizon** : il garde sa place vraie sur l'écran, à la hauteur de l'œil réglée. Exemple des captures (image de 3,0 × 1,69 m, bord bas à 0,5 m, œil à 1,2 m) : à 59 % de la hauteur depuis le haut ; dans une bande centrée de 50 %, à 67 % de la bande ; de 30 %, à 78 %. Si la bande demandée ne le contient pas, elle glisse jusqu'à le garder à 10 % de ses bords. Pas de réglage d'inclinaison nécessaire ; TILT reste au poste.

**Ouverture et étirement** (mesurés par la caméra, au bord contre le centre) :

| Ouverture | En largeur | En hauteur | Avis |
|---|---|---|---|
| 90° | 2,0 fois | 1,4 fois | bon |
| 120° | 4,0 fois | 2,0 fois | limite retenue |
| 150° | 14,8 fois | 3,9 fois | refusé au configurateur |

L'étirement se compense exactement pour l'œil placé au configurateur ; il se voit de toute autre place. Borne : 60° de part et d'autre de la normale de l'écran (ESTIME), refusée au geste avec un message, œil déplacé compris ; le serveur ne refuse rien, et un écran déjà trop ouvert ne bloque pas les autres réglages. Au-delà : question ouverte 26 (projection cylindrique), avis : non sur un mur plat.

**Contrôles** : `verifier_secteur_vue.gd` passe à 400 contrôles (3 ouvertures, 4 bandes : bords, hauteur), écart au plus 0,00° ; `tests/noyau` et `tests/serveur` : 866 passés, 1 sauté (zone `essai_monde` absente), 0 xfail, dont 9 nouveaux ; protocole conforme ; `verifier_configurateur_roles.gd` : 27 contrôles, dont 4 sur la limite de 120°. Captures par la vraie chaîne, en fenêtre de 1600 × 900 : `_SIMU\captures\secteur_vue\bande\` (`planche_bande.png`, `configurateur.png`).

**Configurateur** : seuls `configurateur.gd` et `modele_cabine.gd` changent, pour les places de vue ; lignes au tableau « Lignes touchées ».

**Sans changement ailleurs** : vues libres 16:9 et vue et conning identiques aux captures d'avant ce réglage ; la disposition gardée dans `etat.json` d'ETDEL (lue sur une copie) donne une image sur tout l'écran.

**Limites** : rien essayé sur un projecteur, en plein écran, avec `Phileas-Vue.exe` exporté, ni aux jumelles dans une bande ; le bandeau du poste reste en haut de l'écran, hors de la bande ; en vue et conning, la bande se compte sur tout l'écran et s'arrête à la vue 3D.

**À juger par ETDEL devant son projecteur** : la hauteur utile qui lui plaît, la limite de 120°, la place de l'image, le bandeau du haut et le plan des points de vue gardés à l'écran. Largeur, bord bas et distance doivent être mesurés : c'est d'eux que viennent l'échelle et la place de l'horizon.

## Point « timonerie » derrière le pupitre, recul réglable (ETDEL, 16/12/2026 : « A puis B »)
**A. Par défaut, l'officier est debout derrière le pupitre.** Le recul se calcule au chargement du navire : bord arrière du pupitre posé, à 0,25 m de l'axe au plus, plus 0,3 m (ESTIME : demi-épaisseur du corps 0,15 m et autant de jeu). `x` de `[postes_de_vue]` n'a pas bougé.

| Navires | Recul |
|---|---|
| CMA CGM Marco Polo, Côte d'Opale, E-Flexer, Pride of Kent, KVLCC2, pétroliers Panamax et VLCC, Coraggio, transporteur de voitures (grande console) | 1,15 m |
| Blandine Delmas, porte-conteneurs élancé, Barfleur, ferry de 100 m (pupitres) | 0,91 m |
| Chalutiers de 16 m et de 20 m | 0,08 m |
| Chalutier usé | 0,02 m |

Contrôle `Phileas/outils/verifier_point_timonerie.gd`, 16 navires conformes : yeux derrière le pupitre, dans la timonerie, à 1,70 m du plancher.

**B. Recul réglable.** Ctrl + ↑ et Ctrl + ↓ par pas de 0,25 m, ou FWD, STD, AFT à l'onglet VIEW ; F6 de nouveau ou STD : place de l'officier. Bornes : 0,3 m de la façade, et 4 m des yeux de la fiche ou le fond de la timonerie (E-Flexer : de −1,93 à +2,85 m ; chalutier de 20 m : de −0,86 à +2,70 m). Message `vue`, champ facultatif `recul`, relayé à toutes les vues placées de la cabine ; chaque vue le borne et republie la valeur tenue. Non journalisé, sans effet sur la physique. F8 inchangé.

**Contrôles** : `tests/noyau` et `tests/serveur` : 867 passés, 1 sauté (zone `essai_monde` absente), 0 xfail ; protocole conforme ; secteur : 400 contrôles, écart 0,00° ; touches éprouvées par événements clavier (pas, butée, F6, F8) ; onglet chargé dans le paquet Instruments exporté. Vraie chaîne sur quatre navires, une vue placée et une vue libre commandées depuis un conning : un ordre de ±5 m est ramené à la borne et le conning l'affiche.

**Ce que ça change à l'image** (écran de 27 pouces à 0,70 m) : montants dans le cadre par défaut sur les grands navires, pupitre aussi sur l'E-Flexer seulement ; sur le Barfleur et le porte-conteneurs, il faut encore reculer d'environ 1 m. Aux vitres, l'étrave se voit dans une vue libre, pas dans cette vue placée, qui ne descend qu'à −16° (TILT ou écran plus bas).

### Fiche de manœuvre (zone masquée, SOLAS V/22) : non changée (ETDEL, 16/12/2026 : « comme aujourd'hui »)
Elle se calcule depuis `x` de la fiche et la droite qui rase l'étrave. Depuis le point reculé, elle changerait de +0,0 à +1,5 m, et de +10,7 m sur le transporteur de voitures (266,5 → 277,2 m, limite 400 m) ; aucun navire ne passe la limite. Elle reste calculée au point de la fiche (`docs/40_navires.md` § 8.4). Le pupitre, qu'elle ignore, compte parfois plus : derrière celui de l'E-Flexer, la mer se voit à partir de 53 m de l'étrave, contre 38 m à la fiche (limite 429 m).

Captures : `_SIMU\captures\secteur_vue\point_de_vue\planche_recul_<navire>.png` (avant, défaut, recul maximal, vitres), originaux dans `recul_reglable\`.

**Non vérifié** : plusieurs écrans de vue placés côte à côte à l'image (le relais à deux vues l'est par test) ; appareil Android réel. 

## Accord avec la reprise des fenêtres (fusion de `main` ccdc6ac)
Essai réel, deux vues placées en bande de 60 %, un conning libre, le poste instructeur : exercice lancé, arrêté, relancé ; chaque vue reprend seule son secteur et sa bande, et, restée ouverte, son regard et son recul.

**Défaut trouvé et corrigé** : une vue qui s'ouvrait ou se reconnectait publiait son état de départ et l'imposait aux vues liées. Sa première publication, à chaque session et à chaque navire, n'est plus relayée si d'autres vues liées ont déjà publié : le serveur lui répond par leur point de vue, et elle le prend (`reseau.py`, `_vue` ; `poste.gd`, `_lier_navire`). Test : `test_une_vue_qui_arrive_prend_l_etat_des_vues_deja_la`. Vérifié en vrai : vue tuée puis relancée, regard de 20° et recul de 1 m repris, rien d'imposé.

Captures : `_SIMU\captures\secteur_vue\apres_fusion\`.

## Non vérifié, limites
- Sa vraie cabine du 14/12 (plusieurs PC, tablette, téléphone) et plusieurs vues placées en même temps : essayées ni l'une ni l'autre.
- Vue levée ou baissée (TILT) ou navire gîté : le secteur est donné pour un regard à l'horizon ; aux plages de manœuvre (−35°), les bords vus s'en écartent de quelques degrés.
- Une vue libre et une vue placée ouvertes sur le même navire : seul le secteur de la vue placée est dessiné.
- Une place du configurateur suppose la taille d'écran saisie (59,8 × 33,6 cm par défaut) : le secteur annoncé est celui de la fenêtre, mais l'échelle n'est vraie pour l'œil que si taille et distance sont justes.
- Poste et serveur vont ensemble : la tablette et le téléphone n'auront le bon arc qu'après reconstruction et réinstallation de l'application Android.

## À juger par ETDEL
- Question ouverte 25 de `docs/50_postes.md` : vue libre hors 16:9, tenir l'horizontale (fait) ou la verticale. Une « vue et conning » libre montre donc ±53,8° au plus large, au lieu de ±62,8°. En portrait, l'horizontale tenue montre beaucoup de plafond et de pupitre (`planche_libre_portrait.png`).
- Une vue placée ne montre que ±23,1° avec un écran de 27 pouces à 0,70 m : c'est l'angle réel de l'écran. Pour voir plus large : approcher l'écran, l'agrandir ou en ajouter.

## État pour une reprise
Terminé, commité sur `chantier/secteur_vue` : secteur corrigé, hauteur d'image utile faite, point « timonerie » reculé et réglable ; fiche de manœuvre gardée au point de la fiche ; ni poussé, ni fusionné, `_SIMU_ESSAI` non reconstruit. Aucun processus en cours.

## Références
Documents utilisés : consignes du dépôt ; `docs/50_postes.md` § 10.2, § 11.9, § 11.11 ; `docs/40_navires.md` § 8.6 ; `Phileas/poste/vue3d/timonerie.gd` ; `Pytheas/pytheas/commun/PROTOCOLE_RESEAU.md` (message `vue`, `affectation`) ; journaux de la séance du 14/12/2026 ; `Pytheas/monde/manche/balisage.json` (positions des repères).
Documents utiles : `.claude/taches/defauts_vue3d_correctif.md` (borne de 40° des vues placées) ; Godot 4.7, classe `Camera3D` (`keep_aspect`, `fov`, `unproject_position`).

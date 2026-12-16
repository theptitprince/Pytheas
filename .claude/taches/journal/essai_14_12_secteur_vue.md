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

### Lignes touchées dans des fichiers que d'autres sessions peuvent toucher (numéros d'après correction)
| Fichier | Lignes |
|---|---|
| `Phileas/reseau/protocole.gd` | 1257 ; 2748 à 2750 ; 4438 |
| `Phileas/poste/poste.gd` | 2163 et 2164 (`_sur_vue`) |
| `Phileas/poste/conning/onglet_vue.gd` | en-tête ; 36 ; constantes et `format` retirés ; 60 ; 91 ; 98 à 103 ; 147 à 151 |
| `Phileas/poste/passerelle_3d.gd` | 54, 61 et 62 ; 112 ; 392 ; 1088 ; 1093 à 1098 ; 1219 ; 1223 ; 1232 à 1235 ; 1324 ; 1328 et 1329 |
| `Phileas/poste/vue3d/panorama.gd` | déplacé en `Phileas/socle/panorama.gd` ; ajouts : en-tête, `FORMAT_REFERENCE`, `champ_horizontal`, `secteurs` |
| `Pytheas/pytheas/serveur/reseau.py` | 879 ; 895 ; 899 à 909 (`diffuser_salle`) ; 949 ; 1274 ; 1505 et 1506 ; 1526 à 1543 |
| `Pytheas/pytheas/commun/protocole.py` | 1822 à 1824 |
| `docs/50_postes.md` | § Regard, § 11.9, question ouverte 23 (numéro à revoir si une autre session en ajoute une) |

## Écart mesuré après
- `Phileas/outils/verifier_secteur_vue.gd` (nouveau) : 352 contrôles (3 vues, 3 ou 4 champs, 4 formats, 4 regards, onglet et carte). Code d'avant : 340 échecs. Code corrigé : 0, **écart au plus 0,00°**.
- Captures : chaque repère visible tombe au relèvement calculé ; arc et cône donnent −46,3° à 0° et ±23,1° pour les vues placées.
- `tests/noyau` et `tests/serveur` : 857 passés, 1 sauté (zone `essai_monde` absente, sans rapport), 0 xfail. Nouveau : `test_vue_relayee_porte_les_ecrans_de_vue_places`.
- Paquets exportés « Phileas Instruments » et « Phileas Android » (sans 3D) : l'onglet VIEW s'y charge et donne le bon secteur ; le conning du paquet Instruments, relié au serveur et à une vue placée, montre −46,3° à 0° (`apres\placee_babord_onglet_view_paquet_instruments.png`). Le paquet Android a tourné sous Windows, pas sur un appareil.
- `verifier_protocole.gd` : 211 trames valides, 249 refusées, 0 faute. `verifier_configurateur_roles.gd` et `verifier_cabines_instructeur.gd` : conformes.

Captures (hors dépôt) : `_SIMU\captures\secteur_vue\` : `planche_*.png` (avant au-dessus, après au-dessous), originaux dans `avant\` et `apres\`.

## Non vérifié, limites
- Sa vraie cabine du 14/12 (plusieurs PC, tablette, téléphone) et plusieurs vues placées en même temps : essayées ni l'une ni l'autre.
- Vue levée ou baissée (TILT) ou navire gîté : le secteur est donné pour un regard à l'horizon ; aux plages de manœuvre (−35°), les bords vus s'en écartent de quelques degrés.
- Une vue libre et une vue placée ouvertes sur le même navire : seul le secteur de la vue placée est dessiné.
- Une place du configurateur suppose la taille d'écran saisie (59,8 × 33,6 cm par défaut) : le secteur annoncé est celui de la fenêtre, mais l'échelle n'est vraie pour l'œil que si taille et distance sont justes.
- Poste et serveur vont ensemble : la tablette et le téléphone n'auront le bon arc qu'après reconstruction et réinstallation de l'application Android.

## À juger par ETDEL
- Question ouverte 23 de `docs/50_postes.md` : vue libre hors 16:9, tenir l'horizontale (fait) ou la verticale. Une « vue et conning » libre montre donc ±53,8° au plus large, au lieu de ±62,8°. En portrait, l'horizontale tenue montre beaucoup de plafond et de pupitre (`planche_libre_portrait.png`).
- Une vue placée ne montre que ±23,1° avec un écran de 27 pouces à 0,70 m : c'est l'angle réel de l'écran. Pour voir plus large : approcher l'écran, l'agrandir ou en ajouter.

## État pour une reprise
Terminé, commité sur `chantier/secteur_vue` ; ni poussé, ni fusionné, `_SIMU_ESSAI` non reconstruit. Aucun processus en cours.

## Références
Documents utilisés : consignes du dépôt ; `docs/50_postes.md` § 10.2, § 11.9, § 11.11 ; `Pytheas/pytheas/commun/PROTOCOLE_RESEAU.md` (message `vue`, `affectation`) ; journaux de la séance du 14/12/2026 ; `Pytheas/monde/manche/balisage.json` (positions des repères).
Documents utiles : `.claude/taches/defauts_vue3d_correctif.md` (borne de 40° des vues placées) ; Godot 4.7, classe `Camera3D` (`keep_aspect`, `fov`, `unproject_position`).

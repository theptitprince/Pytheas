<!-- ETDEL © 2026 — compte rendu : correction des contacts du monde après la séance d'essai du 14/12/2026 (chantier contacts) -->
# Contacts du monde : correction (chantier `contacts`)

Suite du diagnostic `essai_14_12_contacts.md`. Branche `chantier/contacts`, depuis `main` 88677af. Ni push, ni fusion, ni chaîne du monde : **le monde livré n'a pas à être refait**, les ouvrages sont déjà dans ses cellules S-57.

## État pour une reprise (16/12/2026)
- **Suite du 16/12 au soir** : le chantier est fusionné dans `main` ; coût d'un pas mesuré et réduit, à relire et à fusionner : `essai_14_12_contacts_cout.md`.
- **Fait et prouvé** : tout le mandat (diagnostic, correction, essais, rejeux). Code final : 2843d62 ; les commits suivants ne touchent que les comptes rendus. Preuves plus bas.
- **En cours** : rien. Aucun processus lancé, aucun fichier hors git, aucune mise de côté.
- **Reste à l'orchestrateur général** : relire les fichiers du cœur, fusionner `chantier/contacts` dans `main`, porter le texte proposé dans les consignes, reconstruire le dossier d'essai. Aucune chaîne du monde.
- **Reste à ETDEL** : les cinq questions ouvertes ; essai avec l'exécutable et la vue 3D.
- **Prochaine commande**, après la fusion, depuis `Pytheas` (74 s le 16/12, machine chargée) : `.venv\Scripts\python.exe -m pytest -q tests\hydro\test_ouvrages_monde.py tests\hydro\test_quai_monde.py tests\noyau\test_monde_carte_radar.py`, puis la suite `-m "not lent"` (12 min le 16/12 sur ce chantier).
- **Perdu à l'extinction, sans conséquence** : scripts de contrôle, scénarios d'essai et traces rejouées, au dossier temporaire de la session. Le rejeu se refait par `python -m pytheas.outils.rejouer <session> --sortie <fichier>` ; il écrit dans le monde de la session (voir « Incident à connaître »).

## Ce qui change pour le navire
- Il ne traverse plus un duc-d'Albe, un pieu, un appontement, une passerelle, un ponton ni une digue : contact simulé sous 0,4 m/s, figé « ouvrage » au-delà, comme un quai nu.
- Il ne traverse plus un enrochement, une rive ni un mur sans catégorie : il s'échoue dès que sa coque les touche, où que ce soit sur son contour, et non plus en cinq points seulement. Là où un tel mur n'a de terre d'aucun côté dans la grille, il devient un contact.
- **Il peut encore passer au-dessus des digues basses de Seine** (45 tronçons, 22 km : Digue Basse du Nord, Digue du Ratier) et d'un épi, à pleine mer : la carte les dit couvrants et découvrants (`WATLEV` 4), leur crête est dans la grille (0,9 m sous le zéro en médiane) et la hauteur d'eau décide, comme en vrai.
- L'étrave n'est plus abaissée de l'enfoncement du bouchain quand le navire gîte.
- Baisser l'accélération abandonne le retard : ×1 rend tout de suite ×1.

## Ce qui est corrigé, et où (chemins depuis `Pytheas\`)
| Sujet | Fichier | Détail |
|---|---|---|
| Ouvrages tirés des cellules | `pytheas/commun/zone.py`, `_quais_monde` | `MORFAC` (117), `SLCONS` 4 (34 lignes, 9 surfaces), `SLCONS` 16 (1 surface), digues `SLCONS` 1 (15 surfaces), `PONTON` (49), murs (367 traits, en contact seulement sans terre d'aucun côté), en plus des 41 quais. Digues du Havre de 1,4 à 7,2 m de large : elles passaient entre les mailles de 5 m |
| Géométrie | `pytheas/serveur/physique/contact.py` | `_face_ronde` (rond dont la face est tirée de la coque), `contact_ouvrage` (une face d'un contour fermé ne répond que de ce qui est entré par elle), `_angles_saillants`, `_deux_faces` (déjà employé par les portes d'écluse) |
| Échouage sur tout le contour | `pytheas/serveur/contacts.py`, `_echouage` ; `pytheas/serveur/environnement/champs.py`, `_calculer` et `_laisser_aux_faces` | hauteurs d'eau tous les 5 m au plus autour de la coque ; un point à terre à moins de 5 m d'une face de contact est laissé au contact ; monde livré seulement |
| Gîte | `pytheas/serveur/contacts.py`, `_echouage` | enfoncement y·sin φ point par point |
| Retard | `pytheas/serveur/boucle.py`, `run` | troisième cas d'abandon |
| Coût | `contact.py`, `obstacles_atteints` | ouvrages hors de la boîte de la coque écartés d'emblée |

**Cœur du serveur et interfaces touchés, à relire par l'agent principal** : `commun/types.py` (champ `EnvironnementLocal.hauteurs_contour`, `None` par défaut), `commun/zone.py`, `boucle.py`, `scenario/exercice.py` (contour déclaré à l'environnement ; accostage du trafic qui ignore les ronds). Protocole réseau inchangé.

**Aucun coefficient publié touché.** Dimensions que les cellules ne portent pas, reprises de la 3D du monde (`monde_production/outils/monde_3d/generer.py`) pour que le contact soit là où l'ouvrage se voit, ESTIME comme là-bas : duc-d'Albe 1,5 m de rayon, pieu 0,3 m, coffre 1,3 m, passerelle 2 m de large, ponton 2,5 m. Valeurs nouvelles, ESTIME : épaisseur d'un mur, 1 m (la 3D le dresse sans épaisseur) ; arrondi des angles d'appontement, 0,05 m (émousse un angle droit de 2 cm).

## Preuves
### Rejeu des vraies séances d'ETDEL avec le code corrigé
| Séance | Identique au bit près jusqu'à | Ensuite | Recouvrement maximal, avant → après |
|---|---|---|---|
| 185609, Le Havre | 1206 s, premier pieu touché | s'appuie sur les ducs-d'Albe et l'appontement, repoussé, sans figeage (contacts lents) | appontement 223,6 → 0,1 m² ; ducs-d'Albe 7,1 → 0 m² |
| 192756, Antifer | 3631 s, premier duc-d'Albe touché | figé à 3644 s, 49,66540 N 0,13070 E | plate-forme 870,7 → 0 m² ; ducs-d'Albe 7,1 → 0 m² |
| 171814, entrée du Havre, Barfleur en trafic compris | 5763,8 s, échouage discutable du diagnostic | l'étrave avance encore de 15 m vers les 5 m de fond et le navire s'échoue à 5767,6 s (49,49077 N 0,07470 E) | aucun ouvrage |

Contact lent du Quai du Havre (4576 s) compris dans la partie identique. Trajectoires rejouées 185609 et 192756 croisées aussi avec toute la 3D livrée : aucun ouvrage recouvert de plus de 0,1 m² ; reste le mobilier de l'appontement du Havre (`mobilier_15_16394_11185`, 4,4 m² en plan, cotes de 1,5 à 4,5 m NM), sans contact.

Après le premier contact, les ordres rejoués sont ceux d'une trajectoire qui n'existe plus : seule l'absence de pénétration compte.

### Lancements réels du serveur sur `manche` (E-Flexer, 2 nœuds, digue à 3 nœuds)
| Cas | Avant | Après |
|---|---|---|
| Quai Pierre Callet (Le Havre), de face | figé « ouvrage », pas 1446 | identique, même pas |
| Antifer, droit sur la plate-forme | non joué | figé « ouvrage », appontement, 0,93 m/s |
| Antifer, route déviée au Sud | deux ducs-d'Albe traversés | figé « ouvrage » sur la passerelle, 0,80 m/s (premier état du correctif, non rejoué) |
| Digue Sud du Havre, de face | non joué | figé « échouage » sur son talus, fond de 6,4 m |
| Posé sur les ducs-d'Albe du terminal de Grande-Bretagne | départ accepté | départ refusé, ouvrages nommés |

### Tests
- Suite `not lent`, avant : 2700 passés, 1 sauté, 4 xfail. Après, code final 2843d62 : **2759 passés, 1 sauté, 4 xfail, aucun échec**.
- Essais longs de `tests/noyau`, `scenarios`, `serveur` et `environnement` : 25 passés, sur le même code.
- Le test sauté est celui d'avant : zone `essai_monde` absente.
- Nouveaux : `tests/hydro/test_ouvrages_monde.py` (58 cas) et un essai du ralentissement dans `tests/noyau/test_temps_reel.py`.
- Tests modifiés :
  - `test_quai_monde.py` et `test_monde_carte_radar.py` : le monde porte d'autres ouvrages que des quais ;
  - `test_trafic_a_quai.py` : faces limitées aux quais ; point « transit » déplacé, car il posait le flanc du navire sur une digue, à 10 m au-dessus du zéro hydrographique.
- Banc KVLCC2 et E-Flexer (giration, zig-zag, petits fonds, roulis), `main` contre chantier : rapports identiques, durées de calcul exceptées. Banc joué avant l'ajout des angles, digues et murs, qui ne concernent que le monde livré, pas la zone d'essai.

### Faux échouages à quai
E-Flexer posé le long de tous les quais du monde (tous les 50 m, à −2 cm, 5 cm et 50 cm) : 850 poses libres, 44 échouées. Celles relues sont de vrais manques d'eau à basse mer (6,2 m, 3,2 m, 2,7 m) ou de la vraie terre sous la coque (Quai de l'Europe, quai 30000166). Au terminal de Grande-Bretagne, flanc à 0,5 m des ducs-d'Albe et hors de l'appontement, le ferry est libre à basse mer comme à pleine mer. 810 poses sont écartées du compte : elles mordaient une autre face ou manquaient d'eau aux cinq points.

### Coût par pas (µs, meilleur de 150 ; environnement + examen + module de forces)
| Lieu | Avant | Après |
|---|---|---|
| Large | 1156 + 24 + 1 | 1203 + 39 + 1 |
| Terminal de Grande-Bretagne (145 ouvrages à portée) | 1385 + 87 + 56 | 1516 + 200 + 148 |
| Quai du Havre | 1487 + 52 + 27 | 1585 + 71 + 33 |

L'environnement seul coûte déjà 1,2 ms par pas au large, avant tout contact. C'est une piste pour l'accélération ×5 non tenue ; elle n'est pas traitée ici.

## Questions ouvertes pour ETDEL (défaut appliqué)
1. **Quelles catégories arrêtent le navire** (document 10, question 6). Défaut : toutes ; face de contact pour quais, appontements, passerelles, pontons, ducs-d'Albe et digues ; échouage pour enrochements, perrés et murs sans catégorie ; rien de plus que la hauteur d'eau pour les digues basses couvertes à pleine mer.
2. **Contact lent sur un ouvrage sans défense.** Défaut : 0,4 m/s pour tous, comme le quai nu. Un duc-d'Albe réel a souvent sa défense : à reprendre avec les défenses (jalon Amarrage).
3. **Mur sans catégorie (292 lignes, 56 km, surtout les bassins du Havre).** Défaut : y toucher fige pour échouage, même lentement. Autre choix : en faire des quais nus.
4. **Gîte.** Défaut : seul le bord qui s'enfonce descend, en proportion de sa distance à l'axe (bouchain vif, ESTIME). Rejouée, la séance 171814 ne s'échoue plus à 5763,8 s mais à 5767,6 s, 15 m plus loin, sur un vrai manque d'eau (gîte relue : 1,23°).
5. **Baisse d'accélération.** La décision du 01/12/2026 abandonnait le retard dans deux cas ; celui-ci est un troisième. Défaut : abandonné, cumul publié comme les autres.

## Non fait, non vérifié
- **`obstacles.json`** (28 obstructions, 10 épaves) : toujours pas testé contre la coque (À faire 0.29.0). Hors des trajets du 14/12.
- Coffres (`CATMOR` 7, deux) : traités comme des ducs-d'Albe ; un coffre réel céderait.
- Un navire figé puis libéré peut encore s'enfoncer dans l'ouvrage qu'il touchait : règle de dégagement du § 5.10, inchangée.
- Bande de 5 m derrière un quai à moins de 0,4 m/s (document 10, question 11) : inchangée.
- **Mobilier de quai** (échelles, défenses dessinées) : traversé en 3D de l'ordre du mètre, le contact se faisant sur la face de l'ouvrage.
- **13 ponts** : aucun contact, ni tirant d'air.
- **Balises fixes en eau** : encore traitées comme des bouées (touchées sans effet).
- **Déplacement par l'instructeur** : la pose n'est contrôlée que sur cinq points ; une pose admise peut être figée au pas suivant.
- La règle du fond au pied des quais (§ 5.8) vaut de fait pour toutes les nouvelles faces.
- Version compilée, vue 3D et cabines : non essayées avec ce code.
- Séances antérieures : un rejeu diverge au premier contact d'un nouvel ouvrage ; c'est voulu.

## Incident à connaître
L'outil de rejeu charge le monde de la session, donc celui de `_SIMU_ESSAI`. Au premier rejeu il y a refait les 44 rendus de carte et `cles_rendu_s57.json` (`Pytheas\monde\manche\carte`). Contenu vérifié identique à `main` octet pour octet. Seule conséquence : `Pytheas.exe` refera ces rendus une fois à son prochain lancement. Les sessions d'ETDEL n'ont pas été touchées.

## Texte proposé pour les consignes
- **§ 5.8, « faces de quai »**, à la place de « môles, appontements, brise-lames, enrochements et rampes ne sont pas des ouvrages de contact » : « appontements et digues (`SLCONS` 4 et 1, et 6, 15, 16 en surface), pontons et ducs-d'Albe (`MORFAC`) sont aussi des ouvrages de contact nus, aux dimensions de la 3D du monde ; enrochements, perrés et murs sans catégorie n'ont de face que là où la grille n'a de terre d'aucun côté : ailleurs, les toucher est un échouage ; une digue basse (`SLCONS` 7) ou un ouvrage `WATLEV` 4 se franchit selon la hauteur d'eau ».
- **§ 5.10, cause 4** : « échouage, à toute vitesse : hauteur d'eau moins tirant d'eau, squat et enfoncement y·sin φ négative en un des cinq points de carène ou, dans le monde livré, en un point du contour de la coque (tous les 5 m au plus ; un point à terre à moins de 5 m d'une face de contact est laissé au contact) ».
- **§ 4.8** : « le retard est abandonné à la sortie de pause, après un gel et quand l'accélération baisse ».

## Références
Documents utilisés :
- `essai_14_12_contacts.md` (diagnostic) ; `docs/10_physique.md` § 5.8 à 5.10, questions 6 et 11 ; `docs/00_cadre.md` § 4.5 et 4.8.
- Journaux `quai_fond_et_faces.md`, `quai_fond_face.md`, `monde_antifer_echouage_quai.md`.
- `monde_production/outils/monde_3d/generer.py` et `banque_balisage.py` (dimensions).
- Sessions du 14/12/2026 ; monde `manche` 618882b42f09.

Documents utiles :
- `docs/recherches/j6a_contacts_accostage.md` ; `defenses_quais_etude.md`.
- OHI S-57 édition 3.1, catalogue des objets (`SLCONS`, `MORFAC`, `PONTON`).

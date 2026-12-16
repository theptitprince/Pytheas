<!-- ETDEL © 2026 — compte rendu : coût d'un pas de physique au Havre, avant et après les contacts du monde (chantier contacts) -->
# Coût d'un pas de physique au Havre (chantier `contacts`, 16/12/2026)

Demande de l'orchestrateur général : 3402 µs par pas relevés sur la version compilée de `main` 33a1ba8 (`manche_ferry_215_maquette`), contre 1344 µs dans une séance d'avant.

## Réponse
1. **Les contacts ne sont pas la cause du constat.** Dans ce scénario (chenal, aucun ouvrage à portée), un pas coûte 2299 µs avant eux et 2359 µs sur `main`.
2. **Le 1344 µs n'est pas une base de comparaison.** C'est la séance `2026-11-16_144816`, en version 0.27.0, sur l'ancienne zone `port_2000` sans marée du monde. Le même navire sur `manche`, privé de l'environnement du monde (`environnement_j12=False`), coûte 1204 µs. Le passage à 2,3 ms vient donc de l'environnement du monde (0.29.0), déjà là en 88677af.
3. **À quai et le long des digues, les contacts coûtent cher** : +727 µs par pas au terminal de Grande-Bretagne (145 ouvrages à portée au lieu de 12), +3,4 ms contre la digue François le Chevalier. Un remède sans effet sur les résultats en rend 267 µs et 1,0 ms, soit un tiers environ. Il ne change rien au constat dans le chenal.
4. **Le banc n'est pas ralenti par les contacts** : 431 s avant eux, 429 s après, pour les mêmes essais (KVLCC2 et E-Flexer : giration, zigzag, petits fonds, roulis). La cause du passage de 1 h 40 à 2 h 29 n'est pas trouvée.

## Mesures
`Monde.avancer()` seul, en un processus, sans serveur ni port ni publication ; Ferry 215 m (même fiche, sous son ancien nom en 88677af) ; 50 pas d'échauffement puis 600 pas ; moyenne de deux séries, µs par pas. Une autre session lançait ses tests sur la même machine.

| Lieu | Avant (88677af) | `main` 33a1ba8 | Avec le remède |
|---|---|---|---|
| Chenal, 1 km avant les musoirs, 8 nœuds (scénario du constat) | 2299 | 2359 | 2396 |
| Terminal de Grande-Bretagne, à quai, arrêté | 3176 | 3903 | 3636 |
| Large, 15 nœuds | 2399 | 2442 | 2448 |
| Contre la digue François le Chevalier, arrêté (pire cas) | 2653 | 6071 | 5054 |

Écarts de moins de 60 µs : dans la dispersion des mesures. « À quai à la maquette » n'est pas une position du scénario (il part dans le chenal) : le terminal de Grande-Bretagne en tient lieu.

### D'où vient l'écart à quai (terminal, 400 pas chronométrés par partie)
| Partie | Avant | `main` |
|---|---|---|
| Faces : module de forces, 5 évaluations par pas | 343 | 835 |
| Faces : examen des contacts, échouage non compris | 88 | 191 |
| Faces : recherche des ouvrages proches | 21 | 55 |
| Échouage sur tout le contour : examen | 17 | 31 |
| Échouage sur tout le contour : lecture des fonds | 147 | 160 |

- Les **faces** font environ 630 µs sur 700, l'**échouage sur le contour** une trentaine, à quai comme au large.
- Pire cas, sur 92 poses libres le long des quais et digues du Havre : la digue François le Chevalier (contour de 184 côtés), 353 µs par évaluation du module, 5 fois par pas.
- Contre cette digue, remède compris, il reste 2,4 ms de plus qu'avant : module 1,3 ms, examen 0,3, tri des points du contour laissés aux faces 0,16 ; l'essentiel du reste vient des hélices, calculées dans un autre quadrant parce que l'appui déplace le navire (profileur).
- Pour aller plus loin, sans urgence : ne comparer qu'aux côtés voisins du contour au lieu des 184. Non fait.

### Ce qui coûte, avant comme après
Au profileur, dans le chenal, l'environnement du monde prend environ 40 % du pas, dont la moitié pour l'**état des portes d'écluse** (`maree_monde.portes_ouvertes`) : la marée est relue à chaque écluse et à chaque pas, même quand le navire en est loin. Hors de ce mandat, non touché : c'est la première piste pour l'accélération ×5.

## Remède (`Pytheas/pytheas/serveur/physique/contact.py`)
- `penetration` : une coque tout entière hors de la bande d'une face est écartée sans être découpée (marge de 1 µm, très au-dessus des arrondis).
- `contact_ouvrage` : la recherche d'un côté plus proche s'arrête au premier trouvé, au lieu de parcourir tout le contour.

Aucun coefficient touché. Le module passe de 147 à 105 µs par évaluation au terminal, et de 353 à 204 le long de la digue François le Chevalier. Il coûte 3 µs de plus par évaluation quand le navire s'appuie sur un quai seul.

### Preuves
- `contact_ouvrage`, ancien contre nouveau : 51 664 poses sur les 3 229 faces du monde, dont 37 174 en contact, **0 écart au bit près**.
- Rejeu des séances 185609 et 192756 jusqu'au bout, `main` contre remède : **traces fines identiques à l'octet** (SHA-256 `88eac954…` et `ce53a371…`). Les deux touchent un ouvrage (duc-d'Albe 20000093, digue Maurice Thieullent) et s'y immobilisent.
- Banc KVLCC2 (giration, zigzag, petits fonds, roulis) : identique, durées à part.
- Tests sans port : `tests/hydro`, `test_trafic_a_quai`, `test_monde_pyramide`, `test_monde_carte_radar`, 512 passés, 1 sauté, 1 xfail. Nouveau test : `test_rejet_rapide_sans_effet_sur_la_penetration`.

**À savoir** : sur `main`, ces deux séances ne se rejouent plus comme elles ont été jouées, remède ou non. Le Ferry 215 m qui remplace l'E-Flexer n'a pas le même fardage : 1 m d'écart au bout de 137 à 323 s. Les rejeux ci-dessus comparent donc deux codes entre eux, pas le code à la séance.

## Non vérifié
- **L'écart entre 2,3 ms ici et 3,4 ms dans l'exécutable** : ni serveur ni exécutable lancés, comme demandé. Le partage du temps avec la publication et la charge de la machine ce soir sont possibles, non mesurés.
- **La durée du banc complet** : seuls les essais cités ont été comparés.
- **La suite rapide** n'a pas été lancée avec le remède (ports réseau).

## Références
Documents utilisés : `essai_14_12_contacts_correction.md` ; `docs/10_physique.md` § 5.8 et § 5.10 ; journal `serveur.log` de la séance `2026-11-16_144816` ; `Pytheas/CHANGELOG.md`.
Documents utiles : `docs/00_cadre.md` § 4.8 (déterminisme) ; `Pytheas/pytheas/serveur/environnement/maree_monde.py`.

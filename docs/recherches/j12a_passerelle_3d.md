<!-- ETDEL © 2026 — note de recherche du jalon J12a : passerelle 3D sur la zone d'essai -->
# J12a — Passerelle 3D sur la zone d'essai (0.11.0, 28/10/2026)

Note de travail : choix, sources et estimations de la passerelle 3D de Phileas, de la zone d'essai enrichie (Port de
la Rade) et des ajouts au serveur (visibilité, soleil). Les questions ouvertes sont dans `docs/questions_en_attente.md`
(32 à 40), avec le défaut appliqué.

## 1. Ce qui a été fait

- **Serveur** : visibilité météorologique dans `ReglagesEnvironnement` (m, défaut 10 milles), réglable par le scénario
  (`[environnement] visibilite_milles`) et le message `environnement`, bornée à [50 m, 50 milles], rampe de 60 s sur
  1/V, journalisée et rejouée comme le vent et le courant, sans effet sur la physique (trajectoire identique au bit
  près, essai `test_visibilite_sans_effet_sur_la_physique`) ; position du soleil (`pytheas/commun/soleil.py`, algorithme
  de la NOAA) publiée dans l'état à partir de la date de début (`[simulation] debut`, option `--debut`).
- **Protocole** : ajouts compatibles (version 0 gardée) ; en-tête de l'état porté à 380 octets au plus (366 mesurés au
  pire), le budget de 1 250 octets par navire n'est pas touché.
- **Zone d'essai** : Port de la Rade, feux, amers, bâtiments, ouvrages, alignement, relief ; passe et petits fonds de la
  J5 inchangés ; port à plus de 3,5 km des départs « arrêt » (essais des scénarios inchangés).
- **Phileas** : passerelle 3D (`poste/passerelle_3d.gd`), plan des points de vue (`poste/plan_postes.gd`), logique des
  feux (`socle/feux.gd`) et de l'éclairage (`socle/ciel.gd`), shaders (`poste/vue3d/`), mini-carte, touches.

## 2. Feux

- **Rythmes** (AISM, recommandation E-110, *Rhythmic characters of lights on aids to navigation*) : un rythme par genre
  de marque en région A — latérales : tout rythme sauf le groupe composé (2+1) ; cardinales : Q ou VQ au Nord, Q(3) 10s à
  l'Est, Q(6)+LFl 15s au Sud, Q(9) 15s à l'Ouest ; danger isolé Fl(2) ; eaux saines Iso, Oc, LFl 10s ou Mo(A) ;
  spéciale : feu jaune, rythme autre que ceux des autres marques. Feu rapide (Q) : 50 ou 60 éclats par minute ; éclat
  long : au moins 2 s. Durées des éclats retenues : 0,3 s (rapides), 0,5 s (éclats), 2 s (éclat long) — **ESTIME** (la
  recommandation borne les rythmes, pas chaque durée).
- **Portée** (AISM, recommandation E-200-2, *Marine signal lights — Calculation of luminous intensity and range* ; loi
  d'Allard) : E = I·T^D/D², portée nominale = portée lumineuse par visibilité météorologique de 10 milles
  (T = 0,05^(1/10) ≈ 0,74 par mille) et seuil de nuit E_t = 0,2 µlx ; d'où I = 3,43·10⁶·E_t·D²·T^(−D) (cd, D en milles).
  Par visibilité V : extinction σ = −ln 0,05 / V (Koschmieder, seuil de contraste de 5 % de l'OMM). Seuil de jour pris à
  10⁻³ lx (**ESTIME**, ordre de grandeur ; question 37). Le poste calcule l'éclairement de chaque feu à chaque image et
  ne le montre qu'au-dessus du seuil (taille constante à l'écran, éclat croissant avec le rapport au seuil).
- **Secteurs** : relèvements vrais du feu depuis le large, sens des aiguilles d'une montre (convention du Livre des
  feux) ; l'alignement du port n'est visible que dans ±6° autour de l'axe.

## 3. Hauteurs d'œil et passerelles (ESTIME)

Référence : hauteur d'œil d'un officier debout de 1,80 m au-dessus du plancher de la passerelle (référence des règles
de visibilité, OMI MSC/Circ.982, *Guidelines on ergonomic criteria for bridge equipment and layout* ; à vérifier sur le
texte). KVLCC2 : 7 niveaux de 2,8 m sur un franc-bord de 9,2 m → 27,8 m ; ferry d'Hiroshima : H_BR − 2,8 + 1,8 =
14,8 m ; E-Flexer : 30,3 m (H_BR de la section `[vent]`, estimations de Fujiwara 2005). Positions longitudinales : façade
du château du KVLCC2 à 79 m de l'arrière (carnet « VLCC 2 ») ; ferries : timonerie à l'avant des superstructures
(position de la classe E-Flexer à confirmer par ETDEL). Ailerons jusqu'au bordé.

## 4. Timonerie (demande d'ETDEL du 28/10/2026 : « fixe et sommaire »)

Plancher 1,80 m sous les yeux, allège à 1,0 m, haut des vitres à 2,45 m (au-dessus des 2,0 m de MSC/Circ.982),
plafond à 2,65 m, façade 1,2 m devant les yeux, vitres de façade de 1,6 m inclinées de 15° vers l'avant (pratique
courante contre les reflets), montants de 9 cm (secteurs aveugles réels : 4,3° à 1,2 m), une vitre (pas un montant)
dans l'axe, pupitre sans écran, sans essuie-glaces (choix d'ETDEL), plafond sombre (aucun éclairage intérieur la nuit). Ailerons
ouverts : pavois de 1,1 m et main courante. Avant lisible : pavois de l'avant, gaillard de 2,5 m sur 12 % de L_OA, mât
avant, treuils ; pont de pétrolier (tuyauteries, manifold au milieu, passerelle de circulation) ou de ferry
(brise-lames). Tout est **ESTIME** et fait ici (aucune ressource extérieure).

## 5. Horizon, brume, jour et nuit

- Courbure : abaissement d²/(2·R_e), R_e = R/(1 − k), k = 0,13 (réfraction terrestre usuelle) ; horizon √(2·R_e·h) ≈
  2,07·√h milles (tables : 2,08·√h).
- Soleil : NOAA Global Monitoring Laboratory, *Solar Calculator* (équations de Meeus 1991, chap. 25) ; hauteur
  géométrique ; essai : 67,4° au midi vrai du solstice par 46° N.
- Périodes : jour (soleil ≥ 0°), crépuscule civil (−6°), nautique (−12°), nuit. Couleurs du ciel : choix de rendu.

## 6. Mesures (PC de développement : NVIDIA GeForce RTX 3050, vue de 1600 × 900, sans synchronisation verticale)

| Vue | Forward+ (i/s) | Compatibilité (i/s) |
|---|---|---|
| Approche du port, jour | 1 040 à 1 290 | 1 100 |
| Nuit, feux | 1 230 à 1 410 | 1 110 |
| Timonerie intérieure (E-Flexer, KVLCC2) | 800 à 930 | — |

Brume, crépuscule, ailerons : du même ordre. Un minimum à 140 i/s sur une seconde a été vu une fois (première image
de la brume, compilation des shaders). Avec les essais Python en parallèle, 300 à 370 i/s.

## 7. Captures (`captures/j12a/`)

jour_approche, jour_port, crepuscule, nuit_approche, nuit_port, nuit_port_b, nuit_passe, brume, brume_port, passe_jour
(avec la mini-carte), quai_aileron, timonerie_eflexer, timonerie_kvlcc2, timonerie_nuit, regard_aileron,
aileron_babord_hiroshima, aileron_tribord_eflexer, arriere_passerelle, plan_et_mini_carte, jour_port_compatibilite,
nuit_port_compatibilite.

## Références

### Documents utilisés
- AISM (IALA) — Recommandation E-110, *Rhythmic characters of lights on aids to navigation*.
- AISM (IALA) — Recommandation E-200-2, *Marine signal lights, Part 2 : Calculation, definition and notation of
  luminous range*.
- AISM (IALA) — *Maritime Buoyage System*, région A (formes, couleurs, voyants).
- OMI — MSC/Circ.982, *Guidelines on ergonomic criteria for bridge equipment and layout* (2000).
- OMI — SOLAS, chapitre V, règle 22 (visibilité depuis la passerelle).
- OMM — *Guide des instruments et des méthodes d'observation* (portée optique météorologique, contraste de 5 %).
- NOAA Global Monitoring Laboratory — *Solar Calculator* et ses équations.
- Meeus J. (1991). *Astronomical Algorithms*. Willmann-Bell, chap. 25.
- Fujiwara T., Ueno M., Ikeda Y. (2005). J. Japan Soc. Naval Archit. Ocean Eng. 2:243-255 (hauteurs des superstructures
  estimées des navire.toml).
- Godot Engine 4.7 — documentation (brouillard exponentiel, shaders spatiaux et de ciel, SubViewport).

### Documents utiles
- SHOM — Livre des feux (convention des secteurs et des caractères).
- Bureau des longitudes — définitions des crépuscules.
- Koschmieder H. (1924), théorie de la visibilité horizontale.

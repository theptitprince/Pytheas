<!-- ETDEL © 2026 — journal : vrai ciel étoilé de la vue 3D (chantier ciel_etoiles, 16/12/2026) -->
# Vrai ciel étoilé de la vue 3D

Demande d'ETDEL du 16/12/2026 : « on peut faire le vrai ciel étoilé ». Branche `chantier/ciel_etoiles`, ni poussée ni fusionnée.

## Ce qui est fait
- **Catalogue** : HYG Database v4.4 (David Nash), licence CC BY-SA 4.0. 5 070 étoiles jusqu'à la magnitude 6 : ascension
  droite, déclinaison, magnitude, indice B − V. Le Yale Bright Star Catalogue est écarté : aucune licence n'a été trouvée.
  `Phileas/poste/vue3d/etoiles.json` (157 Ko), produit par `python -m pytheas.outils.catalogue_etoiles <hyg_v44.csv.gz>`.
  Source au dossier `telechargements/hyg_etoiles`, ligne `hyg_etoiles` du registre, empreinte égale à celle que publie le dépôt d'origine.
- **Serveur** : `pytheas/commun/etoiles.py` (temps sidéral local et précession, `math` seul) ; champ `ciel` des navires des
  flux `monde` et `etat` : quaternion du repère équatorial J2000 au repère local du navire, à l'heure de l'exercice. Ajout
  compatible, PROTOCOLE reste 1. Absent pour un PNJ cinématique et pour un exercice sans date.
- **Phileas** : `etoiles.gd` et `etoiles.gdshader`, un maillage de 5 070 points. Il tourne le catalogue selon `ciel` et ne
  calcule aucune astronomie. Sans `ciel` (serveur antérieur), aucune étoile.
- `nuages.gdshaderinc` : la couverture nuageuse, sortie de `ciel.gdshader` pour que le ciel et les étoiles la partagent.

## Choix
- **Au navire, pas au centre de la zone.** Le soleil et la lune sont calculés au centre du plan (49,75° N, 1,33° O) ; au Havre,
  1,4° plus à l'Est, leur place parmi les étoiles est fausse d'autant (environ 6 min de temps), et de 3,2° à Calais. Non corrigé : hors mandat.
- **Maillage plutôt que `ciel.gdshader`** : tout paramètre du ciel changé recalcule sa carte de rayonnement ; l'orientation change à chaque état.
- **Précession comprise** (0,37° en 2026) ; nutation, aberration, mouvements propres et réfraction négligés.
- ESTIME, à juger à l'écran : éclat d'une étoile de magnitude 0, contraste entre brillantes et faibles, teintes, extinction de 0,25 magnitude par masse d'air.

## Preuves
| Étoile (Le Havre, 16/12/2026, 23 h UTC) | Calculé : hauteur, azimut | USNO | Écart |
|---|---|---|---|
| Polaire | 50,051° ; 359,606° | 50,047° ; 359,616° | 0,007° |
| Sirius | 18,353° ; 148,802° | 18,346° ; 148,804° | 0,007° |
| Véga | 1,868° ; 337,964° | 1,868° ; 337,969° | 0,005° |
| Dubhe | 39,666° ; 37,935° | 39,662° ; 37,940° | 0,006° |

- `tests/noyau/test_etoiles.py`, `tests/serveur/test_ciel_flux.py` ; `Phileas/outils/verifier_etoiles.gd` refait la comparaison
  dans le repère de la scène : ciel ni retourné ni décalé.
- `verifier_protocole.gd` : conforme. Même éclat à l'écran en Compatibilité et en Forward+ (écart de 3 sur 255 au plus, cinq étoiles relevées).
- Mention de la source et de la licence dans « À propos » (Réglages de Phileas), les deux README, `etoiles.json` et le registre.
- **Rejeu** : session de 30 s enregistrée avant le changement, rejouée après : identique au bit près (31 lignes de trace, 1 500 pas).
- **Suite Python** : 2 897 essais : 2 883 passés, 1 sauté (zone `essai_monde` absente du dépôt), 13 xfail déjà marqués, aucun échec. Lancée en deux parts : banc d'essais (174) et le reste (2 723).

## Captures
`D:\CLAUDE_CODE\_SIMU\captures\ciel_etoiles\`, champ 75° sauf mention, scénario `manche_eflexer_maquette` :
`nord.png` (Grande Ourse, Polaire), `sud.png` (Orion, Sirius, Aldébaran, Procyon), `grande_ourse_jumelles.png` (champ 30°),
`sud_timonerie.png`, `sud_nuages.png`, `sud_brume.png` (0,3 mille), `sud_crepuscule.png` (17 h UTC), `sud_rendu_standard.png`
(moteur Forward+), `avant_nord.png` (avant le changement : aucune étoile visible).

Les captures ont révélé un défaut, corrigé : en rendu Compatibilité, les étoiles passaient devant le navire.

## Accord avec l'horloge unique (fusion de `main` 5051bb3, 16/12/2026)
- L'orientation du ciel part de la même date que l'UTC des capteurs : début de l'exercice + temps + changement d'heure
  (`eclairage.decalage`, gardé au protocole). `test_ciel_flux.py` le vérifie après un changement à chaud.
- La lune est désormais calée sur la marée réglée, non sur la date : dans la Manche elle n'est pas à sa place parmi les étoiles, par
  choix d'ETDEL. Sa phase et sa hauteur suivent la marée, les étoiles suivent la date. Remplace, pour la lune, l'écart de 1,4° dit plus haut.

## Non vérifié
- Version exportée : non lancée. Un paquet exporté avec le préréglage de Phileas Vue contient bien `etoiles.json`, le script et le shader.
- Android, vue panoramique à plusieurs écrans, niveau de rendu « élevé », images par seconde.
- Clair de lune : la règle d'avant (étoiles affaiblies de 60 % au plus) est gardée, sans capture.
- Changement d'heure en cours d'exercice, à l'écran : les étoiles sautent à leur nouvelle place, comme la lune ; le soleil, lui, passe en fondu.

## À signaler
- Fusion : `PROTOCOLE_RESEAU.md` est aussi modifié dans `chantiers\instructeur_essai` ; conflit possible dans la table des versions.
- Trame : `ciel` ajoute 47 octets par navire, sauf PNJ, aux flux `etat` et `monde` (au-delà d'un datagramme, l'état est déjà découpé).
- CC BY-SA 4.0 : si Phileas est un jour diffusé, `etoiles.json` reste sous cette licence, avec sa mention.

## Reste à ETDEL
- Juger l'aspect de nuit sur ses écrans : éclat général, quantité d'étoiles faibles, taille des plus brillantes.
- Accepter la licence CC BY-SA 4.0 du catalogue.
- Dire s'il veut que le soleil soit calculé lui aussi au navire.

## État pour une reprise
- Fait et prouvé : tout le mandat (catalogue, calcul au serveur, protocole, affichage, essais, captures), commité sur `chantier/ciel_etoiles`.
- En cours : rien. Aucun processus laissé en marche.
- Depuis la fusion de `main` 5051bb3 : 535 essais ciblés passés (protocole, étoiles, horloge et marée, flux), trames et étoiles conformes sous Godot. Restent à jouer, au signal de l'orchestrateur : suite complète, captures de nuit avec un changement d'heure à chaud.
- Suite : fusion dans `main` par l'orchestrateur, puis jugement d'ETDEL. Après la fusion, depuis `Pytheas` :
  `.venv\Scripts\python.exe -m pytest -q tests/noyau/test_protocole.py tests/noyau/test_etoiles.py tests/serveur/test_ciel_flux.py`

## Références
Documents utilisés :
- HYG Database v4.4, https://codeberg.org/astronexus/hyg (CC BY-SA 4.0).
- USNO, *Celestial Navigation Data*, https://aa.usno.navy.mil/api/celnav?date=2026-12-16&time=23:00:00&coords=49.48,0.10, lu le 16/12/2026.
- Meeus J. (1998), *Astronomical Algorithms*, 2e éd. : éq. 12.4 (temps sidéral), 21.3 (précession).
- Kasten F., Young A. T. (1989), « Revised optical air mass tables and approximation formula », *Applied Optics* 28 : masse d'air.
- `docs/50_postes.md` § 11.2 ; `pytheas/commun/PROTOCOLE_RESEAU.md` ; `pytheas/commun/soleil.py`, `lune.py`.

Documents utiles :
- Hoffleit D., Warren W. H. (1991), *Bright Star Catalogue*, 5e éd., CDS V/50.

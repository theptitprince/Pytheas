<!-- ETDEL © 2026 — journal : vrai ciel étoilé de la vue 3D (chantier ciel_etoiles, 16/12/2026) -->
# Vrai ciel étoilé de la vue 3D

Demande d'ETDEL du 16/12/2026 : « on peut faire le vrai ciel étoilé ». Branche `chantier/ciel_etoiles`, ni poussée ni fusionnée.

## Ce qui est fait
- **Catalogue** : HYG Database v4.4 (David Nash), licence CC BY-SA 4.0. 5 070 étoiles jusqu'à la magnitude 6 : ascension
  droite, déclinaison, magnitude, indice B − V. Le Yale Bright Star Catalogue est écarté : aucune licence n'a été trouvée.
  `Phileas/poste/vue3d/etoiles.json` (157 Ko), produit par `python -m pytheas.outils.catalogue_etoiles <hyg_v44.csv.gz>`.
  Source au dossier `telechargements/hyg_etoiles`, ligne `hyg_etoiles` du registre, empreinte égale à celle que publie le dépôt d'origine.
- **Serveur** : `pytheas/commun/etoiles.py` (temps sidéral local et précession, `math` seul) ; champ `ciel` des navires des
  flux `monde` et `etat` : quaternion du repère équatorial J2000 au repère local du navire, à l'heure d'éclairage. Ajout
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
- `verifier_protocole.gd` : conforme.
- **Rejeu** : @REJEU@
- **Suite Python** : @SUITE@

## Captures
`D:\CLAUDE_CODE\_SIMU\captures\ciel_etoiles\`, champ 75° sauf mention, scénario `manche_eflexer_maquette` :
`nord.png` (Grande Ourse, Polaire), `sud.png` (Orion, Sirius, Aldébaran, Procyon), `grande_ourse_jumelles.png` (champ 30°),
`sud_timonerie.png`, `sud_nuages.png`, `sud_brume.png` (0,3 mille), `sud_crepuscule.png` (17 h UTC), `sud_rendu_standard.png`
(moteur Forward+), `avant_nord.png` (avant le changement : aucune étoile visible).

Les captures ont révélé un défaut, corrigé : en rendu Compatibilité, les étoiles passaient devant le navire.

## Non vérifié
- La version exportée (`installation\construire.bat` non lancé) : `etoiles.json` est préchargé par un script, donc pris en principe par `all_resources`.
- Android, vue panoramique à plusieurs écrans, images par seconde.
- Clair de lune : la règle d'avant (étoiles affaiblies de 60 % au plus) est gardée, sans capture.
- Changement de l'heure d'éclairage en cours d'exercice : les étoiles sautent à leur nouvelle place, comme la lune ; le soleil, lui, passe en fondu.

## À signaler
- L'écran « À propos », que citent les consignes et le README, n'existe pas dans Phileas. La mention de HYG est dans
  `etoiles.json`, les deux README et le registre ; elle sera à y porter le jour où il existera.
- CC BY-SA 4.0 : si Phileas est un jour diffusé, `etoiles.json` reste sous cette licence, avec sa mention.

## Reste à ETDEL
Juger l'aspect de nuit sur ses écrans : éclat général, quantité d'étoiles faibles, taille des plus brillantes.

## Références
Documents utilisés :
- HYG Database v4.4, https://codeberg.org/astronexus/hyg (CC BY-SA 4.0).
- USNO, *Celestial Navigation Data*, https://aa.usno.navy.mil/api/celnav?date=2026-12-16&time=23:00:00&coords=49.48,0.10, lu le 16/12/2026.
- Meeus J. (1998), *Astronomical Algorithms*, 2e éd. : éq. 12.4 (temps sidéral), 21.3 (précession).
- Kasten F., Young A. T. (1989), « Revised optical air mass tables and approximation formula », *Applied Optics* 28 : masse d'air.
- `docs/50_postes.md` § 11.2 ; `pytheas/commun/PROTOCOLE_RESEAU.md` ; `pytheas/commun/soleil.py`, `lune.py`.

Documents utiles :
- Hoffleit D., Warren W. H. (1991), *Bright Star Catalogue*, 5e éd., CDS V/50.

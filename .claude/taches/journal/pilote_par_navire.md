# Rapport — pilote réglé navire par navire (tâche `pilote_par_navire`), 11/11/2026

Aucun commit. Tout est vérifié (commandes et résultats plus bas), sauf le passage par `estimer_navire` en vrai (voir « Non vérifié »).

## Fichiers (Pytheas)
- `pytheas/serveur/pilote.py` : `ParametresPilote` porte `gain` et `contre_barre` (défauts `GAIN_DEFAUT`, `CONTRE_BARRE_DEFAUT`) ; nouvelle `parametres_fiche(donnees, barre_max)` qui lit `[pilote]` et borne les valeurs (§ 6.9) ; `pilote_initial` les prend (loi 2 ; la loi 1 garde 1,5/4,5) ; en-tête et commentaire des défauts mis à jour.
- `pytheas/serveur/scenario/exercice.py` : les deux `ParametresPilote(...)` (navires de l'exercice, PNJ ajoutés en direct) deviennent `parametres_fiche(...)`.
- `pytheas/serveur/journaux.py` : `session.json`, chaque navire porte `"pilote": {"gain", "contre_barre"}` de départ (+ docstring).
- `pytheas/outils/rejouer.py` : les paramètres du pilote sont repris de `session.json` ; s'il n'y en a pas (session antérieure) : `GAIN_DEFAUT`/`CONTRE_BARRE_DEFAUT` (+ docstring).
- `pytheas/banc_essais/essais_pilote.py` (nouveau) : banc du pilote (groupe `pilote`), mesures, recherche, écriture de `[pilote]`.
- `pytheas/banc_essais/__main__.py` : groupe `pilote` dans `--essais` et `--complet` ; `--regler-pilote [navires]`.
- `pytheas/banc_essais/rapport_complet.py` : plan, tracé, références du groupe `pilote`.
- `pytheas/outils/estimer_navire.py` : en fin de traitement, `essais_pilote.regler(navires écrits)`.
- `navires/<id>/navire.toml` des 16 navires joués : seule la section `[pilote]` est ajoutée, à la fin du fichier (fins de ligne gardées).
- Tests : `tests/banc/test_essais_pilote.py` (nouveau : coups de barre, mesures, choix, voisins, section de la fiche, sur des cas construits à la main) ; `tests/capteurs/test_pilote.py` (+ `test_reglages_de_depart_lus_dans_la_fiche`).

## Méthode
- Banc : modèle complet tel que joué (vent compris ; régime imposé pour un pas fixe, comme au banc J1). Eau profonde et calme, route au 000, vitesse d'essai de la fiche (`[essais]`), point d'autopropulsion. Gyrocompas, méthode « taux », autres réglages par défaut.
- Cas : ±30° et ±90°, sans vent, puis avec 30 nœuds établis **venant du travers tribord du cap à suivre** (cap à suivre + 90°), comme le banc de la 0.16.0 (`docs/recherches/j9a_pilote.md` § 4).
- Avec vent, pilote engagé 300 s avant l'ordre, pour que le trim s'établisse. Essai prolongé 300 s après la fin du virage de la consigne.
- Mesures : dépassement ; écart résiduel (plus grand |e| sur la dernière minute) ; temps de tenue à ±0,5° après la fin du virage ; mouvements de barre réelle d'au moins 0,5° entre deux inversions ; plus grande barre ; course totale.
- Recherche : grille gain {0,25 ; 0,5 ; 1 ; 2 ; 4 ; 8} × contre-barre {0 ; 0,5 ; 1 ; 2 ; 4 ; 8}, puis affinage. L'affinage essaie les points à mi-chemin des voisins de grille, bornes 0,1/10 comprises (moyenne géométrique, arithmétique depuis 0), arrondis au centième.
- Exécution : chaque réglage sur les 8 cas, essais répartis sur les 28 processeurs (`multiprocessing`, spawn ; ordre des résultats fixé, résultats déterministes).
- **Critère de choix** (écrit et justifié dans le code) :
  - parmi les réglages qui tiennent les critères dans les 8 cas, la plus petite course totale de barre, soit la barre la plus calme (moins d'usure de l'appareil à gouverner, moins de résistance ajoutée) ;
  - à égalité, le plus petit gain, puis la plus petite contre-barre ;
  - sans réglage dans les critères : le moins de cas hors critères, puis la plus petite somme des dépassements de seuil rapportés au seuil, puis la course.
- Fiche : `gain`, `contre_barre` et un commentaire « ESTIME, méthode… » (date, vitesse, mesures, cas hors critères s'il y en a).

## Résultats (`--regler-pilote` : 55 min, 5 632 essais ; puis `--complet --essais pilote --rapport --tracer`)
Pire des 4 changements de cap ; banc : 128 essais, 384 mesures conformes, 0 NON CONFORME, code 0. Rapport : `enregistrements/rapports/pilote/rapport_complet.md`.

| Navire | Gain | Contre-barre | Dépassement sans / avec vent | Écart résiduel sans / avec | Tenue ±0,5° sans / avec | Verdict |
|---|---|---|---|---|---|---|
| conteneurs_blandine_delmas | 5,66 | 0,5 | 1,92° / 1,59° | 0,04° / 0,12° | 56 s / 118 s | conforme |
| conteneurs_cma_cgm_marco_polo | 2 | 8 | 0,33° / 0,44° | 0,05° / 0,43° | 0 s / 0 s | conforme |
| conteneurs_elance | 2 | 4 | 0,29° / 0,41° | 0,09° / 0,28° | 29 s / 8 s | conforme |
| ferry_barfleur | 2 | 0,71 | 0,77° / 1,74° | 0,00° / 0,02° | 25 s / 86 s | conforme |
| ferry_cote_d_opale | 1,41 | 0,71 | 0,75° / 1,61° | 0,01° / 0,04° | 36 s / 105 s | conforme |
| ferry_eflexer | 1,41 | 0,71 | 0,74° / 1,69° | 0,01° / 0,04° | 36 s / 108 s | conforme |
| ferry_hiroshima | 8,94 | 0,5 | 0,30° / 1,33° | 0,00° / 0,16° | 0 s / 114 s | conforme |
| ferry_pride_of_kent | 2 | 0,71 | 0,91° / 1,75° | 0,01° / 0,02° | 30 s / 93 s | conforme |
| kvlcc2 | 8 | 1,41 | 0,92° / 0,75° | 0,16° / 0,22° | 104 s / 104 s | conforme |
| peche_chalutier | 0,5 | 1,41 | 0,00° / 1,44° | 0,00° / 0,00° | 14 s / 37 s | conforme |
| peche_chalutier_20m | 0,5 | 1,41 | 0,03° / 1,58° | 0,00° / 0,00° | 17 s / 47 s | conforme |
| peche_chalutier_use | 0,5 | 1,41 | 0,02° / 1,48° | 0,00° / 0,00° | 24 s / 57 s | conforme |
| petrolier_panamax | 4 | 2 | 0,92° / 0,76° | 0,23° / 0,38° | 98 s / 115 s | conforme |
| petrolier_vlcc | 8 | 2 | 0,57° / 0,55° | 0,13° / 0,15° | 70 s / 64 s | conforme |
| roulier_coraggio | 0,71 | 1,41 | 0,18° / 1,25° | 0,01° / 0,02° | 24 s / 112 s | conforme |
| transporteur_voitures_k | 5,66 | 0,5 | 1,54° / 1,28° | 0,02° / 0,04° | 40 s / 80 s | conforme |

**Navires hors critère : aucun.** Le KVLCC2 tient les critères à gain 8 et contre-barre 1,41. Aux défauts 3/3, il reste hors critère : ±0,5° tenu en 129 à 202 s (relevé ici), comme le dit le § 6.9. Les maquettes `kvlcc2_l7` et `ferry_hiroshima_maquette` ne sont pas jouées et n'ont aucun essai.

## Vérification (depuis `Pytheas`)
- `.venv/Scripts/python.exe -m pytest tests -q -m "not lent"` : 2287 réussis, 28 désélectionnés, 4 xfail, code 0.
- `tests/serveur/test_pilote_source.py` (lent, pilote et rejeu par le vrai réseau) : 4 réussis.
- Session enregistrée **avant** le changement, sur un serveur réel :
  - scénario E-Flexer, pilote engagé, cap +30°, 60 s ; `etat_pilote` 3,0/3,0 ;
  - rejouée **après** (fiche à 1,41/0,71) : IDENTIQUE au bit près, 62 lignes (l'ATTENTION sur la fiche changée est normale) ;
  - réglages de départ pris aux défauts, faute de `pilote` dans `session.json`.
- Session enregistrée **après** le changement, sur un serveur réel :
  - l'accusé du pilote donne 1,41/0,71, et `session.json` porte `"pilote": {"gain": 1.41, "contre_barre": 0.71}` ;
  - `rejouer` : IDENTIQUE au bit près.
- Sessions de `enregistrements/sessions/` (aucune n'engage le pilote) :
  - celles du 10 et du 11/11 ne se rejouent pas : zones `essai_monde` et `le_havre` absentes de `monde/` ;
  - `2026-10-28_094139_essai_libre` (0.11.0) diverge de 2e-10 : ancienne physique, sans pilote. Rien ne vient de ce changement : le gain n'agit que si le pilote est engagé.

## Hors de mon périmètre (à faire par l'agent principal)
- `pytheas/serveur/journaux.py` et `pytheas/outils/rejouer.py` ne sont pas dans la liste du périmètre, mais le point 4 de la tâche (journaliser les réglages de départ) les exige. Les changements y sont minimes et décrits plus haut ; à relire.
- `docs/20_instruments.md` :
  - § 6.9 dit « KVLCC2 hors critère… aucun réglage essayé ne le corrigeant » : c'est faux depuis cette recherche (gain 8, contre-barre 1,41 le tiennent) ;
  - les « Réglages » (gain 3,0 ; contre-barre 3,0) sont désormais les défauts d'un navire sans `[pilote]` ;
  - la ligne « Pilote réglé à la création… » de l'À faire 0.26.0 est faite.
- `docs/40_navires.md` : § 8.1, ajouter la section `[pilote]` au tableau des sections ; § 8.2 point 5, c'est fait.
- `CLAUDE.md`, « Commandes » : ajouter `python -m pytheas.banc_essais --regler-pilote [navires]`.
- `CHANGELOG.md` (« En cours ») : à compléter.
- `PROTOCOLE_RESEAU.md` : sans objet (protocole inchangé).

## Choix faits et doutes
- Le critère « la barre la plus calme » mène, pour certains navires, à un réglage proche du bord des critères : Blandine Delmas (dépassement 1,92°, tenue 118 s avec vent), ferry d'Hiroshima (114 s), Coraggio (112 s).
  - Une petite variation (houle, mesures bruitées en 0.36.0) peut les en faire sortir.
  - Pour garder une marge, on pourrait choisir parmi les réglages qui tiennent avec marge (par exemple 80 % des seuils). Ce n'est pas fait, à décider par ETDEL.
- Gains élevés retenus : 8 à 8,94 pour le KVLCC2, le VLCC et le ferry d'Hiroshima.
  - Ils sont dans les bornes du § 6.9.
  - Pour le ferry d'Hiroshima (essai à 8 nœuds, la vitesse de sa fiche), c'est la valeur la plus calme qui tient le vent de 30 nœuds.
- La vitesse de route est la vitesse d'essai de `[essais]` (service, sauf le ferry d'Hiroshima : 8 nœuds).
- Date de la fiche : date du PC, qui n'entre pas dans la simulation. `estimer_navire` dure maintenant quelques minutes de plus par navire (recherche en parallèle).
- Les PNJ ajoutés en direct prennent aussi les réglages de leur fiche. Sans effet : un PNJ cinématique n'a pas de pilote.

## Non vérifié
- `python -m pytheas.outils.estimer_navire <nom>` n'a pas été lancé en vrai : il aurait réécrit les fiches physiques. Ce qui est vérifié :
  - le code appelé est celui de `--regler-pilote`, qui a tourné en vrai ;
  - `estimer()` garde la section `[pilote]` (test `test_estimation` vert).

## Références
### Documents utilisés
- `CLAUDE.md` ; `docs/00_cadre.md` (§ 4.5, § 4.8) ; `docs/20_instruments.md` § 6.9 et À faire 0.26.0 ; `docs/40_navires.md` § 8.1, § 8.2 ; `.claude/taches/brief_corrections.md`.
- `docs/recherches/j9a_pilote.md` (banc de la 0.16.0, cas et vent).
- Code : `pytheas/serveur/pilote.py`, `monde.py`, `reseau.py`, `journaux.py`, `scenario/exercice.py`, `pytheas/outils/rejouer.py`, `estimer_navire.py`, `pytheas/banc_essais/` (`manoeuvres.py`, `campagne.py`, `spirale.py`, `rapport_complet.py`).
### Documents utiles
- OMI, résolution MSC.64(67), annexe 3 (systèmes de commande du cap).
- Nomoto K. et al. (1957), *On the steering qualities of ships*, International Shipbuilding Progress 4(35).

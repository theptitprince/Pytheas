<!-- ETDEL © 2026 — journal : fusion des branches plages et chalutier (agent navires), 07/12/2026 -->
# fusion_navires : compte rendu

Chantier `chantiers\fusion_navires`, branche `chantier/fusion_navires`, partie de f3079be. Rien poussé.

## Fusions
| Commit | Branche fusionnée | Effet sur l'arbre |
|---|---|---|
| e9c1485 | `pytheas/chantier/plages` (3083055), `-X subtree=Pytheas` | aucun : contenu déjà dans `main` (copie a3ec2a5 du 19/11) |
| bcea587 | `pytheas/chantier/chalutier` (b882c87), `-X subtree=Pytheas` | aucun : ses 5 commits déjà dans `main` (copies 7408301, 45a7d8f, 2f65dc5, d54144b et le report du 22/11) |
| 1634c56 | `phileas/chantier/chalutier` (5f06303), `-X subtree=Phileas` | aucun : déjà dans `main` (copie 04b9e0e) |
| 23c7a30 | correction des plages (ci-dessous) | 7 valeurs `y_borde_plage_*` dans 5 fiches |

Les trois fusions ne font que rattacher l'historique des branches ; `git diff f3079be 1634c56` est vide.

## Conflit : `Pytheas/navires/peche_chalutier_use/navire.toml`
Trois blocs : `[vent]` (A_F, A_L, A_OD, C, H_C), `[postes_de_vue]` (plages) et commentaire de `[pilote]`. Les trois blocs sont plus récents dans `main` :
- le vent a été réestimé d'après le modèle réimporté le 22/11 (e4c3dfd) ;
- les plages viennent de la règle des coins du 19/11 (a3ec2a5) ;
- le pilote a été réglé de nouveau le 22/11 (4ba6f6a).

La branche (18/11) n'apporte ici que des valeurs que `main` a remplacées depuis. Le fichier a donc été résolu sur `main`. Contrôle : `git merge-file --ours` (base ebd9f9d) donne un fichier identique à celui de `main`. Aucune partie de la branche fusionnée sans conflit n'a été perdue.

## Plages après le réimport du 02/12
Les `.glb` n'ont pas changé (bloc binaire identique). Depuis le réimport, Phileas élargit le modèle de B fiche / B manifeste quand l'écart dépasse 0,2 % (`modele_tiers.gd`). Les points au bordé publiés ne sont pas élargis (`postes_vue.gd`).

Méthode de mesure (script hors dépôt) :
- lancers verticaux sur le LOD0 de `modele_importe.glb`, élargi comme l'affiche Phileas ;
- bord = première colonne libre depuis l'extérieur (pont à ±0,15 m du pont publié, rien de +0,10 à +1,85 m), bord le plus étroit des deux ;
- distance des yeux au modèle (`distance_min`).

Sur le `.glb` non élargi, la mesure retrouve les y publiés à 2 cm près partout où le point est au bord − 0,3 m. Les autres points avaient été mis en dedans pour une autre raison (apparaux, coin arrondi, conditions de la question 9) ; pour eux, on garde le même retrait au bord.

Tolérance : les points dont le bord affiché bouge de 5 cm ou plus sont corrigés, en gardant le même retrait au bord qu'au relevé du 19/11. Le pont sous les yeux est vérifié inchangé, et les yeux restent à 0,25 m au moins du modèle.

| Navire (kB) | Point | y avant → après (m) | yeux–modèle (m) |
|---|---|---|---|
| conteneurs_blandine_delmas (1,0102) | arrière | 12,22 → 12,34 | 0,51 |
| ferry_barfleur (1,0298) | arrière | 3,50 → 3,61 | 0,61 |
| ferry_cote_d_opale (1,0881) | avant | 0,96 → 1,08 | 1,20 |
| ferry_cote_d_opale (1,0881) | arrière | 12,31 → 13,42 | 0,28 |
| ferry_pride_of_kent (0,9799) | avant | 1,95 → 1,90 | 1,70 |
| ferry_pride_of_kent (0,9799) | arrière | 6,77 → 6,62 | 0,51 |
| roulier_coraggio (0,9833) | arrière | 13,22 → 12,99 | 0,31 (0,08 avant correction : yeux presque dans le pavois) |

Laissés tels quels (écart sous 5 cm) :

| Navire | Point | Écart |
|---|---|---|
| ferry_barfleur | avant | +3 cm |
| roulier_coraggio | avant | −2 cm, yeux à 0,25 m du modèle |
| conteneurs_blandine_delmas | avant | +1 cm |
| peche_chalutier_20m | avant et arrière | +1 cm |
| autres modèles reçus | — | non élargis (écart sous 0,2 %) |

Les x et les hauteurs ne changent pas (kL = 1, aucun décalage vertical). Aucun feu ni aucun import ne lit `y_borde_plage_*` : rien n'a été réimporté. Les fiches PDF et les vues ne lisent pas ces points : rien n'a été refait.

Modèles générés (E-Flexer, Hiroshima, KVLCC2, chalutier de 16 m) : `coherence_navires3d.gd` donne 14 679 vérifications et 0 défaut. Les points au bordé sont donc à 0,3 m du livet.

## Vérifications
- `tests\navires` et `tests\outils` : 461 passés, 0 échec, 0 sauté, 3 xfail (40 s).
- Suite entière : 2861 passés, 1 échec, 9 sautés, 13 xfail en 2 h 22. Référence de `main` : 2862 / 0 / 9 / 13.
  - Les 9 sautés sont les mêmes que la référence : 8 de `test_depot.py` (le chantier n'est pas un dépôt git) et 1 `essai_monde` absent.
  - L'échec : `tests\serveur\test_trafic_statut.py::test_session_statut_change_a_un_point_de_route_rejouee`, marques `BB` au lieu de `BLB` au moment où le statut a changé.
  - Le fichier repassé seul 3 fois donne 3/3 passés à chaque fois. C'est un test de temps réel (serveur lancé), passé ici sous charge (machine partagée) : il est instable, sans lien avec les fiches.
  - Les 7 `y_borde_plage_*` changés ne sont lus par aucun test du trafic.
- Godot `--headless --path ..\Phileas --import` : code 0, aucune erreur.
- Conning hors écran : fait sur l'E-Flexer, qui a une jauge de régime. Serveur `essai_eflexer_petits_fonds` sur la zone `essai`, Godot `--headless --role conning --quitter-apres 20`. Bilan : `connecte=true etats=188 zone=true navires=true erreurs=0`, code 0. Le rendu des étiquettes de la jauge n'a pas été vu (pas de fenêtre).
- Banc d'essais : non repassé. Aucune valeur physique ne change : `git diff f3079be HEAD` ne touche que des `y_borde_plage_*`. Le vent réestimé du chalutier est celui que `main` a déjà, et son banc a été passé au report du 22/11 (`docs/40_navires.md` § 8.6).

## Non vérifié
- Aucune vue en cabine des plages corrigées, ni aucune capture (`vitrine` demande une fenêtre).
- La règle des coins avant (« demi-largeur ≥ 1,0 m ») n'est pas remesurée en x sur les modèles élargis. Seul le Barfleur avant est concerné (+3 cm de demi-largeur) : son point pourrait avancer de quelques centimètres.

## À juger par ETDEL à l'essai
- Côte d'Opale, élargi ×1,088 : le coin arrière passe de 12,31 à 13,42 m, donc 1,1 m plus au large. Si l'élargissement est un jour abandonné, les 7 points corrigés reprennent leurs valeurs du 19/11.
- Coraggio, plage arrière : yeux ramenés hors du pavois.
- Pride of Kent, plages arrière et avant : 0,15 m et 0,05 m plus en dedans.

## Références
Documents utilisés :
- `.claude\taches\fusion_navires.md` ;
- `docs\40_navires.md` § 8.6 et questions 6 à 9 ;
- `.claude\taches\journal\plages_coins.md`, `reimport_controle.md`, `reimport_largeurs.md` ;
- Phileas : `navires3d\modele_tiers.gd`, `socle\postes_vue.gd`, `tests\coherence_navires3d.gd` ;
- Pytheas : `pytheas\outils\modele3d_scene.py`, `modele3d_gltf.py`, `importer_modele.py`.

Documents utiles :
- `tests\outils\comparer_glb.py` ;
- `docs\50_postes.md` § 11.2.

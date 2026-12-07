<!-- ETDEL © 2026 — journal : réimport contrôlé des modèles reçus (chantier/import_largeur) -->
# Réimport contrôlé (01/12/2026)

- SHA après rebase sur ca74140 : **2748027** (sans conflit). `pytheas.__file__` dans la copie.
- Liens physiques cassés (60 fichiers, 12 navires), `fsutil hardlink list` : 1 chemin chacun. Réimport `--fiches` des 12 navires : code retour 0.
- Témoin `Pytheas\navires` (60 SHA-256, hors navire.toml) : **identique** avant et après. `git status` de la copie propre : aucun fichier suivi changé, aucun commit.

| navire | B fiche | B manifeste avant → après | facteur Phileas | cote_babord/tribord (y, z) avant → après | .glb binaire |
|---|---|---|---|---|---|
| conteneurs_blandine_delmas | 30,0 | 30,0 → 29,698 | 1,0102 | ±14,75 ; 21,6 inchangé | identique |
| conteneurs_cma_cgm_marco_polo | 54,84 | 54,84 → 54,840 | 1,0000 | ±27,42 ; z 25,692 → 25,879 | identique |
| conteneurs_elance | 26,9 | 26,9 → 26,933 | 0,9988 | ±10,45 ; 11,164 inchangé | identique |
| ferry_barfleur | 23,3 | 22,63 → 22,626 | 1,0298 | ±11,315 → ±11,15 ; z 15,63 → 18,348 | identique |
| ferry_cote_d_opale | 27,8 | 25,55 → 25,550 | 1,0881 | ±12,5 ; z 22,269 → 22,302 | identique |
| ferry_pride_of_kent | 28,3 | 28,88 → 28,882 | 0,9799 | −13,94/+14,19 → −13,90/+14,15 ; z 23,929 inchangé | identique |
| peche_chalutier_20m | 6,6 | 6,6 → 6,570 | 1,0046 | ±3,3 ; 4,0 inchangé | identique |
| peche_chalutier_use | 5,73 | 5,73 → 5,732 | 0,9997 | ±2,615 ; z 2,514 → 2,515 | identique |
| petrolier_panamax | 32,3 | 32,3 → 32,285 | 1,0005 | ±15,65 ; 19,7 inchangé | identique |
| petrolier_vlcc | 57,21 | 57,21 → 57,209 | 1,0000 | ±23,605 ; 9,616 inchangé | identique |
| roulier_coraggio | 26,6 | 26,6 → 27,051 | 0,9833 | ±13,5 ; 21,446 inchangé | identique |
| transporteur_voitures_k | 37,9 | 37,9 → 37,904 | 0,9999 | −18,7/+18,45 inchangé ; 28,5 | identique |

Écarts autres que B et feux de côté (rendus, rien corrigé) :
- Seuls les nœuds `feu_cote_*` diffèrent dans les .glb (marco polo, barfleur, côte d'Opale, pride of kent, chalutier_use) ; blocs binaires identiques partout, aucune clé JSON hors nœuds/asset.
- ferry_barfleur : `transformations.flottaison.haut_flanc_milieu` 20,609 → 20,192 (conséquence du nouveau B/livet, à confirmer).
- Texte des étapes « échelle » (barfleur, côte d'Opale, pride of kent) : la comparaison B écrit désormais B fiche (−2,9 %, −8,1 %, +2,1 %) ; étape « flottaison » du barfleur : même 20,2 m. Texte des étapes LOD : durées seulement.
- Alertes inchangées. Alertes d'import : texture .bmp (barfleur), mouillage avant à moins de 4,5 m (côte d'Opale), texture .psd (coraggio).
- Observation : ferry_cote_d_opale facteur 1,0881 (+8,8 %) et pride of kent 0,98 : à juger par ETDEL.

Tests `tests\navires` + `tests\outils` : **406 passés, 0 échec, 57 sautés, 2 xfail**. Sautés : tous « consigne absente : D:\CLAUDE_CODE\_SIMU\chantiers\docs\40_navires.md » (conftest.py:82 cherche docs\ à côté du dossier chantiers ; le vrai est _SIMU\docs). Le contrôle des consignes n'est donc pas fait.

## Références
- `.claude\taches\reimport_controle.md`, `journal\reimport_largeurs.md`, `journal\import_largeur.md`, `docs\40_navires.md`

## Suite entière (orchestrateur recette, 01/12/2026, 15 h 33 – 17 h 25)
Conftest de `tests\navires` remis à celui de main (recherche de `docs\` corrigée) : les 57 sautés de `tests\navires` tournent.
Résultat : 2828 passés, 2 échecs, 42 sautés, 13 xfail (1 h 52).
- Les 2 échecs sont dans `tests\serveur\test_route_a_terre.py` (`test_scenarios_livres_valides`, `test_scenario_livre_sans_motif`). Cause : `monde\manche` est absent de la copie. Le même fichier passe sur main (8 sur 8).
- Les 42 sautés viennent tous de données absentes de la copie :
  - `monde\manche`, `le_havre`, `port_2000`, `essai_monde` ;
  - dossier de marée avec portes ;
  - dépôt Phileas cherché sous `chantiers\Phileas`.
- Aucun de ces 42 ne touche l'import des modèles.
- `tests\navires` et `tests\outils` : aucun saut, aucun échec.

## Suite : cause du haut du flanc du Barfleur et textes des étapes (lecture seule)
- **Cause** : `flotter()` (importer_modele.py l.590-596) prend le plus haut point de la tranche |z| < 0,1 L avec |x| > 0,45 × `fiche["B"]`. Ni le livet (`h_bord`, qui ne sert qu'aux feux de côté) ni le B mesuré n'y entrent : c'est B de la fiche, passé de 22,63 (valeur de l'import du 22/11) à 23,3 (Deltamarin, 30/11), qui a monté le seuil de 10,184 à 10,485 m et écarté une bande de bordé haute. Recalcul sur le LOD0 du .glb (inchangé) : seuil 10,184 → 20,609 095 ; seuil 10,485 → 20,192 413, soit les deux valeurs des manifestes.
- **Lecteurs de `haut_flanc_milieu`** : aucun. Il n'est écrit que par `flotter()` (l.596) puis dans le manifeste ; rien dans Pytheas (contact, feux, scènes), Phileas, tests, `docs`.
- **Textes des étapes** : « échelle » ne change que par la valeur de `B` de la fiche citée (le code du texte est inchangé depuis 56a07f3 : barfleur 22,63 → 23,30, côte d'Opale 25,55 → 27,80, pride of kent 28,88 → 28,30, avec l'écart en % recalculé) ; « flottaison » ne change que par le chiffre 20,6 → 20,2 du barfleur. Aucun test, document ni Phileas ne lit ces textes (`etapes` n'apparaît que dans `importer_modele.py` ; `gabarits.gd` n'a qu'une variable locale `haut_flanc`, sans rapport) ; `docs/40_navires.md` ne fait que décrire les étapes en prose.

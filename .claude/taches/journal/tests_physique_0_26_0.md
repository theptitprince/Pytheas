Rapport — tests de la physique 0.26.0 (agent validation, 12/11/2026)

Tout est écrit d'après `docs/10_physique.md` (§ 5, 5.2, 5.3, 5.9, 5.13, annexe A) et le banc, jamais d'après le code de `physique/`. Aucun module physique touché, aucun commit.

**Tests par exigence**

| Exigence | Test | État |
|---|---|---|
| § 5.1, DDL gelés exactement nuls | `tests/noyau/test_ddl_geles.py` | existait, gardé |
| § 5.2, invariance en courant uniforme (3DDL, 4DDL) | `tests/hydro/test_courant.py` | existait, gardé |
| § 5.2, réduction exacte au MMG de 2015 sans courant | `tests/hydro/test_mmg_2015.py` (18 navires × 5 cas) | **nouveau** |
| § 5, non-régression au bit près (empreintes du banc) | `tests/banc/test_empreintes.py::test_5_campagne_j1_identique_au_bit_pres` (19 campagnes J1) + `empreintes_reference.json` | **nouveau** |
| § 5.3, coque de basse vitesse sans effet dans le domaine du MMG | `tests/hydro/test_coque.py` (efforts) ; essai E4-2 du banc (trajectoires J1, dans test_criteres) | existait / repris |
| § 5.9, eau profonde identique au calcul sans module | `tests/hydro/test_petits_fonds.py` (dérivée) ; `test_empreintes.py::test_5_9_…` (trajectoires J1 et J4, maquette L7) | existait / **nouveau** |
| § 5.13, critères du banc, écarts consignés en xfail strict | `tests/banc/test_criteres.py` (19 campagnes J1 + 103 essais J3, J4, J5, spirales) | **nouveau** |
| Fiche, lancements alternés (Questions ouvertes 5) | `tests/navires/test_fiche_manoeuvre.py::test_lancements_alternes_du_kvlcc2` (lent) | **nouveau** |

- **Réduction MMG 2015** : un module d'essai impose X, Y, N ; la dérivée de l'intégrateur (`evaluer`) doit valoir celle de l'éq. 1 de Yasukawa & Yoshimura (2015), résolue dans le test (m′_x, m′_y, J′_z, k_zz, x_G de chaque fiche, celles du KVLCC2 étant l'annexe A vérifiée par test_coque), à 10⁻¹⁰ près. La cinématique du § 4.7 est vérifiée en plus. Contrôle de non-vacuité : un moment de Munk explicite ferait varier ṙ d'un facteur 19.
- **Empreintes (§ 5)** : `empreintes.empreinte_condensee` de la campagne J1 (coût d'un pas exclu) de chaque navire de la bibliothèque, variantes Cal.(1) et Cal.(2) comprises. Les références ont été relevées le 12/11 sur la physique actuelle (Python 3.15.0, numpy 2.5.4, cette machine ; § 4.8). Après un changement de physique validé, on les relève à nouveau : `python -m banc.test_empreintes` depuis `tests\` (6 min). En cas d'écart, le test nomme les rubriques changées.
- **§ 5.9 sur trajectoires** : maquette L7, point d'autopropulsion, giration 35° jusqu'à 180°, puis arrêt hélice renversée depuis le même point. Avec le module à h/T = ∞ et à h/T = 4, et sans le module, les empreintes sont identiques au bit près. À h/T = 1,5, elles diffèrent : c'est la garde.
- **Critères (§ 5.13)** : mêmes essais et mêmes verdicts que le rapport complet (`references.statut`). Le banc du pilote est exclu (§ 6.9, hors physique).
  - Un essai qui porte un écart consigné du § 5.13 est marqué `xfail(strict=True, raises=EcartConsigne)`. Il échoue « attendu » tant que l'écart reste dans sa bande.
  - Une autre non-conformité dans le même essai, un écart sorti de sa bande ou un essai non obtenu donnent un vrai échec.
  - Un écart résorbé fait passer le test, donc échouer en strict : le § 5.13 est alors à mettre à jour.
  - Écarts marqués (liste du § 5.13) : J1 du KVLCC2 ; E4-4 de la maquette du ferry (2 essais) ; E4-5 ; E4-6 de la L7 ; E4-8 (3 essais) ; E5-5 de la maquette.
- **`lent`** : tout ce qui est plus long que la maquette. Restent rapides : les campagnes J1 des deux maquettes (empreintes et critères partagent un calcul, `tests/banc/conftest.py`), le test du § 5.9 et la réduction MMG.

**Fiche de manœuvre (`pytheas/banc_essais/fiches.py`, `_machine_deux_temps`)**
- Libellé : « Lancements alternés avant/arrière depuis 30 bar, un toutes les 45 s, chacun inversant la machine en marche (le premier depuis l'arrêt), navire stoppé ». Valeur : « 5/12 réussis ; 5,1 possibles sans recharge (3,94 bar chacun) ».
- Calcul : l'air d'un lancement ne compte que pour les périodes tentées (les périodes refusées, sans air consommé, sont écartées). Il est mesuré du début de la période au minimum de pression dans la période. Les 10 s de `essais_j4.lancements` tronquent le lancement quand la pression baisse : sur le KVLCC2, 2,66 bar au lieu de 3,94.
- Résultats :

| Navire | Avant | Après |
|---|---|---|
| KVLCC2 | 15,0 possibles (1,33 bar) | 5,1 (3,94 bar), 5/12 réussis |
| Élancé | — | 12,9 (1,55 bar), 12/12 |
| Panamax | — | 7,4 (2,72 bar), 9/12 avec recharge |

- Fiche PDF du KVLCC2 regénérée : 4 pages, sans débordement, libellé sur 3 lignes.

**Vérifications**
- Suite rapide `pytest tests -q -m "not lent"` : **2 min 11 s** (2 min 03 s avant). 2 361 réussis, 4 xfail, 1 échec (test_vent, ci-dessous).
- Suite complète `pytest tests -q` (lents compris) : **1 h 31 min 38 s**. 2 518 réussis, 10 xfail, 4 échecs.
- Les 19 empreintes repassent au bit près, sur un recalcul complet, une heure après leur relevé. Les tests des feux passent (relancés à la fin : 236 réussis, 1 xfail).

**Échecs (non attendus) et leur cause, rien n'a été corrigé**

1. `test_5_13_essai[ferry_hiroshima_maquette-E4-4-1]` et `[…-E4-4-2]` : y_s/L = +0,00 contre −0,07 ±10 %.
   - La tolérance de ±10 % est celle du § 5.13 : sur −0,07, elle ne laisse que ±0,007.
   - Le banc acceptait autrefois |y_s/L| ≤ 0,3 (rapport banc_j2 du 28/10).
   - L'écart n'est pas consigné au § 5.13.
   - Le t_s consigné de ces deux essais est bien dans sa bande.
2. `test_5_13_essai[ferry_hiroshima_maquette-E5-5-6]` : vitesses 0,608 et 0,537 m/s, contre 0,610 et 0,539 m/s ±0,0005 dans la bande du banc (`references.ECARTS_CONSIGNES`, relevé du 10/11).
   - Cause probable : le changement de `petits_fonds.py` du commit 461412d du 12/11 (facteur de 1 − t_P rapporté à sa valeur en eau profonde, bornes de domaine), documenté au § 5.9.
   - Pas vérifié par un calcul avant/après.
3. `tests/environnement/test_vent.py::test_5_7_gite_sous_40_noeuds_de_travers[ferry_eflexer-2.4]` : 2,65° contre 2,4° ±10 %.
   - Cause : le fardage de l'E-Flexer a été remesuré (tâche navires). Le banc donne maintenant 2,62° (navire tenu) et 2,60° (navire libre), conformes à ses propres critères.
   - Le § 5.2 dit encore 2,4°. Hors de mon périmètre (test de l'agent environnement).

**À faire hors de mon périmètre**
- Agent principal, `docs/10_physique.md` :
  - § 5.13 : consigner l'E4-4 y_s/L de la maquette avec sa cause, ou revoir sa tolérance.
  - Retirer les renvois « (À faire 0.26.0) » des tests aux § 5, § 5.2 et § 5.13, et l'item « Tests de la physique » de l'À faire 0.26.0 (fait).
  - § 5.2, résultats du roulis : gîte de l'E-Flexer sous 40 nœuds, 2,6° au lieu de 2,4°.
- Validation, `pytheas/banc_essais/references.py` : relever la bande E5-5 (0,608 et 0,537 m/s), si le § 5.13 garde l'écart non chiffré.
- Validation, `pytheas/banc_essais/essais_j4.py`, essai E4-8 « lancements possibles de 30 à 10 bar » : 15,0 conforme. C'est le même calcul que l'ancienne fiche, avec les mêmes deux défauts (périodes refusées comptées à 0, fenêtre de 10 s).
  - Corrigé, il vaudrait environ 5,1, donc NON CONFORME, de même cause que le « 5/12 » consigné.
  - À corriger et à consigner ensemble, ou à remplacer par les lancements depuis l'arrêt (Questions ouvertes 5).
  - La docstring de `lancements` dit aussi « deux-temps stoppé ».
- Agent environnement : `test_vent.py`, valeur de l'E-Flexer, une fois le § 5.2 mis à jour.

**Choix faits sans réponse**
- Les références des empreintes sont dans `tests/banc/` (non versionné, comme la docstring d'`empreintes.py` le prévoit : « écrite dans l'essai »). Rien n'est ajouté dans `pytheas/banc_essais/`.
- Empreintes sur tous les navires de la bibliothèque, puisque ETDEL les juge tous bons.
- Liste des écarts attendus prise dans le § 5.13 (la consigne), bandes prises dans le banc.
- Test de la fiche ajouté à `tests/navires/test_fiche_manoeuvre.py` : c'est là que vivent les tests des fiches. Ce n'est pas un fichier de l'agent navires (feux).

**Non vérifié**
- Les PDF des six autres deux-temps : seul le calcul de la ligne est vérifié, sur 3 navires.
- Les empreintes de référence ne valent que sur cette machine, sous Python 3.15.0 et numpy 2.5.4.

**Fichiers**
- Nouveaux :
  - `Pytheas/tests/banc/conftest.py`
  - `Pytheas/tests/banc/test_empreintes.py`
  - `Pytheas/tests/banc/empreintes_reference.json`
  - `Pytheas/tests/banc/test_criteres.py`
  - `Pytheas/tests/hydro/test_mmg_2015.py`
- Modifiés :
  - `Pytheas/tests/navires/test_fiche_manoeuvre.py` (un test)
  - `Pytheas/pytheas/banc_essais/fiches.py` (lancements alternés, constante `PERIODE_LANCEMENTS`)

Références — documents utilisés :
- `docs/00_cadre.md` § 4.5, 4.7, 4.8
- `docs/10_physique.md` § 5, 5.1, 5.2, 5.3, 5.9, 5.13, annexe A, Questions ouvertes 5
- `docs/40_navires.md` § 8.4
- `.claude/taches/brief_corrections.md`
- `.claude/taches/journal/machine_0_26_0.md`
- Yasukawa H., Yoshimura Y. (2015), J Mar Sci Technol 20:37–52, éq. 1
- Rapports du banc `%TEMP%\banc_machine_0_26` et `%TEMP%\banc_navires_0_26`

Documents utiles :
- IACS UR M61 Rev.3, § M61.1.3 à M61.1.5
- `docs/recherches/j5_petits_fonds_squat.md`

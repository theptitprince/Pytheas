Tâche (agent validation, après les tâches machine et navires) : tests de la physique refaits (`docs/10_physique.md`, À faire 0.26.0). Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans le rapport. Tu es indépendant des agents hydro et propulsion : les tests s'écrivent d'après la consigne, jamais d'après le code testé. Lis d'abord `CLAUDE.md`, `.claude/taches/brief_corrections.md`, `docs/00_cadre.md` § 4.5 et § 4.8, `docs/10_physique.md` § 5.1, § 5.2, § 5.3, § 5.9 et § 5.13, et l'inventaire de `tests/` (hydro, propulsion, noyau, banc).

Périmètre : `D:\CLAUDE_CODE\_SIMU\Pytheas\tests\` (non versionné) et, si besoin, les empreintes du banc dans `pytheas/banc_essais/` ; `pytheas/banc_essais/fiches.py` pour le point 4. Aucun module physique touché.

Existent déjà, à garder et citer sans doublon : DDL gelés (`tests/noyau/test_ddl_geles.py`), invariance en courant uniforme (`tests/hydro/test_courant.py`), coque de basse vitesse identique au bit près dans le domaine du MMG (`tests/hydro/test_coque.py`). Ne fais que ce qui manque :
1. Réduction au MMG de 2015 sans courant (§ 5.2), si aucun test ne la couvre.
2. Non-régression au bit près par les empreintes du banc (§ 5, § 5.3, § 5.9).
3. Critères du banc en tests ; écarts consignés en échec attendu strict (`xfail(strict=True)`, § 5.13) ; essais longs marqués `lent`.
4. Fiche de manœuvre (`pytheas/banc_essais/fiches.py`), essai des lancements alternés : le libellé dit « machine stoppée » alors que l'essai inverse une machine qui tourne ; « possibles » surestime (périodes refusées comptées avec une chute nulle). Libellé et calcul à corriger (rapport `.claude/taches/journal/machine_0_26_0.md` ; `docs/10_physique.md`, Questions ouvertes 5).

Vérification : `.venv/Scripts/python.exe -m pytest tests -q` (lents compris) depuis `D:\CLAUDE_CODE\_SIMU\Pytheas` ; durée de la suite rapide notée.

Rapport (tests par exigence, ce qui existait, échecs attendus et leur cause) dans `.claude/taches/journal/tests_physique_0_26_0.md`, rendu aussi en réponse. Aucun commit.

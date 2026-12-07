Réécriture des tests du simulateur Pytheas (ETDEL © 2026). Tous les tests ont été supprimés le 08/11 ; ils sont à refaire, chaque agent écrivant ceux de son périmètre (docs/90_organisation.md § 14.1).

PRINCIPE
- Les consignes de D:\CLAUDE_CODE\_SIMU\docs\ sont la référence : un test se déduit d'une exigence écrite (cite son § dans le nom ou le docstring), jamais du code. Tu ne vérifies pas « ce que fait le code », tu vérifies « ce que la consigne exige ».
- Un bon test par exigence, pas de la couverture : il doit échouer si l'exigence casse. Priorité : signes et conventions, symétrie bâbord/tribord, ordres de grandeur, continuité, cas limites qui ont déjà planté (vitesse nulle, fond sec, ligne arrêtée, navire retiré), déterminisme, droits, formats.
- Tu ne modifies AUCUN code ni aucune consigne. Si un test montre que le code ne suit pas la consigne : garde le test, marque-le `@pytest.mark.xfail(strict=True, reason="§ … : <écart en une ligne>")` et signale-le dans ton rapport. N'affaiblis jamais un test pour le faire passer.

OÙ ET COMMENT
- pytest, dans D:\CLAUDE_CODE\_SIMU\Pytheas\tests\<domaine>\ (dossier ignoré par git, jamais publié). Un fichier par sujet, `test_<sujet>.py`, en-tête « # ETDEL © 2026 — <rôle> », français sans accents dans les identifiants. Pas de fichier partagé entre agents : ce dont ton dossier a besoin (fixtures, scénarios d'essai) vit dans ton dossier (`conftest.py` local).
- Rapides par défaut ; un essai de plus de quelques secondes porte `@pytest.mark.lent`.
- Aucune dépendance nouvelle. Monde en mémoire plutôt que serveur ; si un serveur est indispensable : ports libres (`--port-tcp 0 --port-udp 0 --sans-journaux --sans-nmea`), arrêté dans une fixture. Aucune écriture hors du dossier temporaire de pytest (`tmp_path`).
- Déterminisme : aucun test ne dépend de l'horloge du PC ni d'un tirage non fixé.
- Lance-les : `.venv/Scripts/python.exe -m pytest tests/<domaine> -q` depuis D:\CLAUDE_CODE\_SIMU\Pytheas.

CE QUE TU RENDS (10 lignes au plus)
Fichiers écrits, nombre de tests (passés, xfail avec leur §, lents), durée ; les écarts à la consigne que tes tests ont révélés ; ce que tu n'as pas couvert et pourquoi.

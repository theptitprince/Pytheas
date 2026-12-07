Tâche : mettre l'essai E4-10 du banc au § 5.13 réécrit (décision d'ETDEL du 11/11/2026 : c'est le pas qui cède à la charge, le régime reste ; mêmes règles en avant et en arrière). Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans le rapport. Tu es indépendant des agents hydro et propulsion : tu ne modifies aucun module physique, et tu écris les critères d'après la consigne, jamais d'après le code testé. Lis d'abord `CLAUDE.md`, `.claude/taches/brief_corrections.md`, `docs/10_physique.md` § 5.4 (« Limiteur de charge », « E-Flexer en mode manœuvre ») et § 5.13 (E4-10, E4-11), puis `.claude/taches/journal/banc_e4_10_spirale.md` et `pas_sans_limiteur.md`.

Périmètre : `D:\CLAUDE_CODE\_SIMU\Pytheas\pytheas\banc_essais\` (`essais_j4.py`, `references.py`, rapport) et les tests du banc.

1. E4-10, E-Flexer, navire libre, mode manœuvre : avant toute établi → arrière toute, puis arrière toute établi → avant toute. Critères du § 5.13 :
   - le pas suit l'ordre à la vitesse de la fiche (0,08 P/D/s) tant que le limiteur de charge ne le borne pas : écart entre la vitesse de pas mesurée et 0,08 P/D/s hors des instants où `limite_charge` est vrai ;
   - le pas n'est jamais au-delà de la borne du limiteur (relevé) ;
   - régime tenu, de 90 à 110 % du nominal ;
   - mêmes temps et mêmes bornes dans les deux sens, à la symétrie près de la coque (tolérance écrite et justifiée ; la résistance de coque en arrière diffère, question ouverte 5) ;
   - relevés : pas le plus extrême atteint et son instant, pas nul, temps jusqu'à |pas| ≥ 0,995 (s'il est atteint dans la durée de l'essai), vitesse finale.
   Retire le critère « butée à butée en 28,5 s » et sa référence.
2. Marche établie : le pas atteint ±P_D_max (≥ 0,995 en valeur absolue) en avant toute établi et en arrière toute établi (E4-11, depuis l'arrêt) ; ajoute ce relevé et ce critère à E4-11 et à l'avant toute établi d'E4-10.

Vérification, depuis `D:\CLAUDE_CODE\_SIMU\Pytheas` : tests du banc ; banc complet de l'E-Flexer et du KVLCC2 (`.venv/Scripts/python.exe -m pytheas.banc_essais --complet --rapport --navire <nom> --sortie %TEMP%\banc_e4_10`), comparés au dernier état (`%TEMP%\banc_retour`, `%TEMP%\banc_apres`). Si un navire sort d'un critère, ne touche à rien : rapporte-le.

À la fin, écris ton rapport (fichiers, critères et leurs sources, relevés des deux sens, pas en marche établie avant et arrière, non-conformités) dans `.claude/taches/journal/banc_e4_10_deux_sens.md`, et rends-le aussi en réponse. Aucun commit.

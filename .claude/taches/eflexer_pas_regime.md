Tâche : diagnostiquer et corriger, si c'est un défaut du code, deux non-conformités du banc sur l'E-Flexer. Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans le rapport.

Lis d'abord en entier `.claude/taches/brief_corrections.md` (décisions d'ETDEL : `docs/` est la référence et le code s'y conforme ; règles de travail). Consigne : `docs/10_physique.md` § 5.4 (machine, pas variable, régulation de charge), § 5.13 (essai « pas variable : avant toute → arrière toute en 23 s ±10 %, régime tenu »), annexe A ; `navires/ferry_eflexer/navire.toml`.

Constats du banc (`.venv/Scripts/python.exe -m pytheas.banc_essais --complet --rapport --navire ferry_eflexer --sortie <dossier temporaire>`, essai E4-10, ~10 min) :
1. La butée arrière n'est pas atteinte en 60 s : le pas s'arrête à −0,437 sous la régulation de charge ; course 2,28 P/D à 0,08 P/D/s, soit 28,5 s, contre 23 s ±10 % exigés.
2. Régime maximal 179,9 % du nominal à 24 nœuds pendant la manœuvre, et 152 % pendant l'arrêt E4-7. Le § exige le régime tenu.

Ce que tu fais :
- Trouve la cause de chacun (machine, régulateur, régulation de charge, hélice à pas variable en quatre quadrants), en traçant régime, pas ordonné et réel, couple moteur et couple d'hélice pendant l'essai.
- Si la cause est un défaut du code par rapport au § 5.4 (régulateur qui ne tient pas le régime, couple d'hélice qui s'annule ou change de signe à tort, régulation de charge qui bloque le pas au lieu de le ralentir, etc.), corrige-le, avec le plus petit changement complet.
- Ne retouche jamais un coefficient publié ni une valeur de la fiche pour faire passer l'essai (règle 1 de `CLAUDE.md`). Si la cause est une valeur ESTIME de la fiche (vitesse de pas, course, réglage du régulateur), dis laquelle, sa source, ce qu'il faudrait pour tenir le §, sans la changer.
- D'autres agents travaillent en ce moment sur `propulseurs_lateraux.py` et `tests/propulsion/` : n'y touche pas.

Vérification : banc complet de l'E-Flexer avant et après, et du KVLCC2 (aucune valeur calculée ne doit bouger sur le KVLCC2, sauf si ta correction l'explique) ; empreinte d'un exercice E-Flexer normal (ordres de pas avant et arrière modérés) avant et après, et dis si elle change et pourquoi.

Rends (15 lignes au plus) : la cause de chaque constat, ce que tu as changé, les chiffres avant et après, ce qui reste et ce qu'il faudrait trancher.

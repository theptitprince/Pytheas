Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`, et les documents qu'elle cite (dans `docs/30_monde.md`, surtout le § 7.7). Tu travailles pour l'agent principal, dans la copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (branche `chantier/3D` du dépôt Monde), et tu n'écris que dans `maree/`, dans les fichiers `outils/monde_socle/maree_*.py` et dans `build/rapports/`.

## Décision d'ETDEL (10/11/2026)
Les scénarios de marée passent de **3 à 6 termes** : la fondamentale de 12 h 25 et ses cinq premières harmoniques, au lieu de deux. Raison mesurée sur les données réelles : au Havre en vives-eaux, 3 termes laissent un résidu de 8,7 cm et placent le maximum environ une heure trop tôt ; 6 termes ramènent le résidu à 4,7 cm et suivent la forme du plein.

## État
La chaîne est écrite, commitée et tourne sur les données réelles : `outils/monde_socle/maree_ajuster.py` (ajustement, écriture de `maree/VE`, `ME`, `ZH`, `PM95`), `maree/evaluation.py` (évaluation en numpy pur, destinée à `pytheas/commun/maree.py`), `outils/monde_socle/maree_controle.py` (contrôle sur marée synthétique), `outils/monde_socle/maree_reelle.py` (contrôle contre les sources du SHOM, `maree/ports.json`, figures et tableaux). Données : `D:\CLAUDE_CODE\_SIMU\Monde\sources\telechargements\copernicus_maree\`. Le nombre de termes est écrit en dur à plusieurs endroits (`K = np.array([1, 2, 3])`, formes `(3, 3, …)`, tranches `c[4:7]`, libellés « 3 harmoniques »).

## À faire
1. Faire dépendre toute la chaîne du seul `K` de `maree_ajuster.py`, porté à six termes ; l'en-tête des fichiers (`harmoniques`, `forme`) suit ; `evaluation.py` lit déjà le nombre de termes dans l'en-tête, vérifie-le. Le format du § 7.7.1 ne change pas autrement.
2. Relancer `python -m outils.monde_socle.maree_ajuster`, `maree_controle` (qui doit rester conforme, adapté au nombre de termes) et `maree_reelle`, avec `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis la racine de la copie de travail.
3. Réparer la figure `build/rapports/maree_reelle_le_havre.png` : la courbe médiane du marégraphe du Havre n'y apparaît qu'au bord gauche ; elle doit couvrir le cycle, calée comme les autres courbes.
4. Écrire le rapport `build/rapports/maree_reelle.md` : les tableaux que sort `maree_reelle`, quelques lignes de lecture par tableau, la comparaison avant/après au Havre (PM, BM, minutes à moins de 10 et 20 cm de la PM, instant du maximum, résidu) et dans quelques autres ports, puis une liste de références (documents utilisés, puis documents utiles).
5. Me donner les niveaux du Havre (cote du zéro hydrographique et de la PM du coefficient 95 par rapport au niveau moyen) après ce changement.

## Règles
Aucun téléchargement, aucun compte, aucune connexion. Rien n'est inventé : chaque valeur de comparaison avec sa source, chaque seuil avec sa source ou `# ESTIME` et sa méthode. En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; aucune mention de l'outil de développement. Le moins de code possible. **Aucun commit.** Ne touche pas à `docs/` : dis ce qui devrait y entrer. N'ouvre aucune fenêtre.

## Compte rendu, 30 lignes au plus
Ce qui a changé, fichier par fichier ; la sortie réelle du contrôle synthétique ; le tableau avant/après au Havre ; la taille des fichiers ; les niveaux du Havre ; ce que tu n'as pas vérifié.

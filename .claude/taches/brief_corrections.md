Corrections après la revue du simulateur Pytheas (ETDEL © 2026). Tu es l'un des agents qui corrigent, chacun dans son périmètre, en même temps que d'autres.

DÉCISIONS D'ETDEL (10/11/2026), à suivre à la lettre
- Les consignes de D:\CLAUDE_CODE\_SIMU\docs\ sont la référence : c'est le code qui s'y conforme. Tu ne modifies JAMAIS un fichier de docs\ ni CLAUDE.md. Si une consigne te paraît fausse, contradictoire ou impossible à tenir sans violer une règle absolue (physique d'abord, rien n'est inventé, coefficient publié jamais retouché), tu ne la contournes pas : tu le signales dans ton rapport et tu laisses le code tel quel sur ce point.
- La référence horaire est le serveur, pour tous les PC, cabines et instruments : tout ce qui dépend du temps simulé (durées, distances, âges, cadences, historiques, alarmes temporisées) se compte sur l'heure de simulation publiée par le serveur, jamais sur l'horloge du PC. L'horloge du PC ne reste que pour ce qui est purement de l'interface (clignotement d'un voyant, appui long, répétition d'une touche) et pour le réseau (délais de connexion, relances).
- Ménage permis : supprimer le code mort et corriger les restes de l'ancienne disposition.

LES LIEUX
- D:\CLAUDE_CODE\_SIMU\Pytheas (serveur Python, branche main) ; D:\CLAUDE_CODE\_SIMU\Phileas (poste Godot 4.7.2, dépôt voisin) ; consignes : D:\CLAUDE_CODE\_SIMU\docs\ ; règles : D:\CLAUDE_CODE\_SIMU\CLAUDE.md.
- Une autre session travaille en ce moment : ne touche à rien dans D:\CLAUDE_CODE\_SIMU\chantiers\, D:\CLAUDE_CODE\_SIMU\Monde\, ni à pytheas/commun/geo.py, Phileas/socle/geo.gd, Phileas/poste/vue3d/.

RÈGLES DE TRAVAIL
- Tu ne modifies que les fichiers que ta tâche nomme (ton périmètre). Un changement nécessaire ailleurs : tu le décris dans ton rapport, tu ne le fais pas.
- Le plus petit changement complet : corrige la cause une fois, à l'endroit partagé ; cherche (grep) tous les appelants de ce que tu touches ; supprimer plutôt que neutraliser ; aucune option, abstraction ni code « pour plus tard ». Garde les conventions du fichier (en-tête « ETDEL © 2026 — … », français sans accents dans les identifiants, commentaires en français qui disent le pourquoi en une ligne, sans historique ni numéro de version d'un changement).
- Restes à corriger dans les fichiers que tu touches, en passant : chemins `phileas/…` dans Pytheas (c'est le dépôt voisin `Phileas/…`), `zones/` (c'est `monde/`), renvois à des tests ou à `tests/…` (retirer la mention), à `docs/questions_en_attente.md` (retirer, ou « Questions ouvertes » du document du domaine), à des outils retirés (`construire_zone`, `carte_s57`…), au « prédicteur » du serveur (retiré).
- Aucun commit, aucune commande git qui modifie (pas de stash, checkout, reset). Aucun fichier créé hors de ta tâche ; fichiers temporaires dans le dossier temporaire du système, effacés à la fin.
- Il n'existe plus aucun test. Vérifie ton changement pour de vrai : petit script Python en mémoire avec D:\CLAUDE_CODE\_SIMU\Pytheas\.venv\Scripts\python.exe (lancé depuis D:\CLAUDE_CODE\_SIMU\Pytheas), et pour la physique le banc d'essais sur le navire concerné. Si tu dois lancer un serveur : seulement avec `--port-tcp 0 --port-udp 0 --sans-journaux --sans-nmea` (ports libres), et tu l'arrêtes. Ne lance Godot que si ta tâche le dit.
- Déterminisme (règle 7) : rien de ce que tu changes ne doit faire dépendre l'état simulé de l'horloge du PC, d'un ordre d'itération non fixé ou d'un tirage non reproductible.

CE QUE TU RENDS (français, 15 lignes au plus)
Fichiers modifiés, avec une ligne par changement ; comment tu l'as vérifié (commande et résultat) ; ce que tu as laissé et pourquoi ; ce qui doit être fait hors de ton périmètre ; tes doutes. Dis clairement si quelque chose n'est pas vérifié.

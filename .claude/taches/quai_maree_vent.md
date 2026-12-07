<!-- ETDEL © 2026 — tâche : essais à quai, marée 6 h et vent fort, après le correctif B (relevé, aucune correction) -->
Tu tournes sans personne pour te répondre. Relevé seulement : aucun fichier suivi par git modifié. Écriture permise : `tests\` de la copie (non suivi), ton rapport `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\quai_maree_vent.md`, ton scratchpad. Copie Pytheas : `D:\CLAUDE_CODE\_SIMU\chantiers\quai_fond` (branche `chantier/quai_fond`, cdb3254). Jamais `python` ni `py` nus : `.venv\Scripts\python.exe -m …` depuis la racine de la copie (vérifie `pytheas.__file__`). Pas de Godot. Compte rendu court. Heure limite : rapport écrit à 22 h 50 (heure locale) au plus tard, fini ou non (dis ce qui reste).

Lis `docs\50_postes.md` § 9.3 (« à quai »), `docs\10_physique.md` § 5.8, et le rapport `journal\quai_fond_face.md` (correctif B, tests `tests\scenarios\test_trafic_a_quai.py`, simulation RK4 par `Monde.avancer`).

## Essais (simulation réelle par `Monde.avancer`, comme les tests du rapport ; ou serveur, ports 47982/47983, `--enregistrements` au scratchpad, arrêt par PID noté)
1. **Marée 6 h à quai** sur `manche` (seule zone à marée variable ; `port_2000` et `le_havre` ont une marée fixe : dis-le) : un navire de trafic « à quai » et le navire joué (machine stoppée, ordres nuls) collés à un quai du Havre (quai 41 ou celui des tests), 6 h de temps simulé couvrant PM→BM ou BM→PM. Attendu : ni échouage ni figeage à tort, navire immobile (dérive en position, cap ; chiffres max), hauteur d'eau sous quille relevée toutes les 15 min.
2. **Vent fort à quai** : même quai, un petit navire du catalogue (le plus petit fardage/déplacement disponible) « à quai » et le navire joué, vent 40 nd puis 60 nd, poussant vers le quai puis l'écartant, 30 min chacun. Attendu § 9.3 (ce que dit le doc d'un navire « à quai » : tenu ou non) ; relève dérive, contact, statut, échouage. Ne juge pas le réalisme : relève et cite le §.
Si un cas est un vrai défaut, garde son test de reproduction dans `tests\`, sans correction.

## Rapport
Pour chacun : fait, attendu (§ cité), obtenu (chiffres), preuve ; PID ; non vérifié ; puis Références.

<!-- ETDEL © 2026 — tâche : après le dernier point d'une route qui continue, vitesse courante gardée (régression du chantier) -->
Tu tournes sans personne pour te répondre. Écriture permise : la copie Pytheas `D:\CLAUDE_CODE\_SIMU\chantiers\defauts_instructeur` (branche `chantier/defauts_instructeur`), fichier `pytheas/serveur/trafic/cinematique.py` seulement, et `tests\` de la copie (non suivi) ; ton rapport `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\fin_continuer_vitesse_gardee.md` ; ton scratchpad. Pas de commit. Jamais `python` ni `py` nus : `.venv\Scripts\python.exe -m …` depuis la racine de la copie (vérifie `pytheas.__file__`). Pas de Godot. Compte rendu court.

Lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, `docs\00_cadre.md` § 4.8, `journal\reprise_poste_fin_continuer.md` (essai et script `essai_fin.py` dans `C:\Users\Etienne\AppData\Local\Temp\claude\f518d944071b6866\0fb77df3-e693-4f60-8259-b8b54d5d0754\scratchpad\reprise_poste\`) et `git diff 176a7cc HEAD -- pytheas/serveur/trafic/cinematique.py`.

## Défaut
Le chantier a fait de la phase `fin` d'une route « continuer » une approche vers une consigne (`_sortie_continuer`) : un navire en `fin` que l'instructeur déplace à 0 nd réaccélère vers sa vitesse de dernier segment. Sur `main` il reste arrêté ; il doit le rester.

## Décision (orchestrateur général)
La vitesse du dernier point se prend **avant** le point par la décélération anticipée (`_en_route`, déjà codé, à garder). Une fois en phase `fin` « continuer », le navire garde sa vitesse courante, cap tenu, comme sur `main` (`_sortie_libre`), sans revenir vers une consigne ; déplacé ou réglé à 0 nd, il reste à 0. Garde `nouveau["vitesse"]` posé au passage du point (la publication de `arret` le lit). Supprime ce qui ne sert plus. Le plus petit changement.

Si garder la vitesse courante casse le cas « dernier point à 4 nd, route à 8 nd » (4 nd pas atteint au passage du point), ne choisis rien : donne le chiffre au rapport.

## Preuves
- Test dans `tests\scenarios\test_route_arret.py` : navire en phase `fin` « continuer » mis à u = 0 → reste à 0 sur N pas ; les tests existants verts.
- Essai réel (script `essai_fin.py` repris, zone `essai`, ports 47978/47979, `--enregistrements` au scratchpad) : navire en `fin` déplacé à 0 nd immobile 3 min ; dernier point à 4 nd (route à 8 nd) : vitesse au passage du point et pendant 2 min après (4,0 nd gardés) ; dernier point à 0 : arrêt au point, phase `arret`.
- Sans vitesse au dernier point : trajectoire identique au bit près à `main` (`D:\CLAUDE_CODE\_SIMU\Pytheas`, lecture seule) : compare les positions et vitesses pas à pas, ou les empreintes du banc ou du rejeu concernées.
- `.venv\Scripts\python.exe -m pytest -m "not lent" -q` : résultat.
Arrête chaque processus lancé par son PID, note-les.

## Rapport
Fichiers et lignes, test et emplacement, chiffres, non vérifié ; puis Références.

<!-- ETDEL © 2026 — tâche : suites de la relecture de chantier/defauts_instructeur (Pytheas 8181601) -->
Tu tournes sans personne pour te répondre. Écriture permise : la copie Pytheas `D:\CLAUDE_CODE\_SIMU\chantiers\defauts_instructeur` (branche `chantier/defauts_instructeur`), fichier `pytheas/serveur/reseau.py` seulement, et `tests\` de la copie (non suivi) ; ton rapport `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\reprise_poste_fin_continuer.md` ; ton scratchpad. Pas de commit. Jamais `python` ni `py` nus : `.venv\Scripts\python.exe -m …` depuis la racine de la copie (vérifie `pytheas.__file__`). Pas de Godot (un autre agent l'emploie). Compte rendu court.

Lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, `docs\00_cadre.md` § 4.8, et le rapport `journal\reprise_arret.md`.

## 1. À corriger : comparaison du poste dans la reprise d'écran
`reseau.py` vers l. 1555-1556 : la reprise compare `connu.get("poste") == lu["poste"]` sur le texte brut reçu, alors que `cabines` garde le texte nettoyé et borné par `_texte_sur`. Un nom de poste à espace final ou trop long ne déclenche jamais la reprise. Compare les deux textes nettoyés de la même façon (même fonction, même borne ; vérifie aussi l'appareil, s'il a le même défaut). Test dans `tests/serveur/test_reprise_ecran.py` : poste à espace final et poste plus long que la borne → reprise faite ; garde-fou « /2 » inchangé.

## 2. Essai, sans corriger : navire en fin de route « continuer » déplacé à 0 nœud
Changement relevé (`trafic/cinematique.py` l. 424-430, `_sortie_continuer`) : un navire en phase `fin` d'une route « continuer », déplacé par l'instructeur à 0 nœud (`etat_deplace` garde `discrets["route"]`, `monde.py` l. 232), réaccélère vers sa vitesse de dernier segment ; avant le chantier, il restait arrêté. Joue-le sur un vrai serveur (zone `essai`, ports 47978/47979, `--enregistrements` au scratchpad) piloté par un client TCP en Python (messages du protocole, comme le poste : route de 2 points à 8 nd, fin « continuer », attendre la phase `fin`, puis `deplacer` sur place à 0 nd en exercice) : relève vitesse et phase publiées toutes les 10 s pendant 3 min, puis la même chose sur `main` (`D:\CLAUDE_CODE\_SIMU\Pytheas`, lecture seule, même méthode) pour l'avant. Dis aussi ce que donne un dernier point à 0 nd (doit rester `arret`).

## Contrôles
`.venv\Scripts\python.exe -m pytest -m "not lent" -q` dans la copie : donne le résultat. Arrête chaque processus lancé par son PID, note-les.

## Rapport
Fichiers et lignes, tests et emplacement, chiffres de l'essai (avant/après), non vérifié ; puis Références.

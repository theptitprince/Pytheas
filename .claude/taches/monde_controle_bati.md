<!-- ETDEL © 2026 — tâche monde_controle_bati (agent monde_3d) -->
# Contrôle « maillages du bâti valides » de generer, en retard sur les extras du bâti

Tu tournes sans personne pour te répondre : ne pose aucune question. Décide sur le défaut le plus fidèle et note tes choix dans le compte rendu. Ponytail ultra.

Copie : `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, branche `chantier/3D`, tête 1b30771.
Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, lancé depuis la copie avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.

## Le défaut
Depuis abda105 (19/11), `generer --zone <zone>` échoue au contrôle « maillages du bâti valides » à Antifer, au Havre et à Port 2000.
- `controler_bati` attend un nœud sans `extras`, et ne lit ni `abaisse` ni `pose_sol`.
- Tout est écrit avant ce contrôle, et les références sont justes.

Corrige le contrôle (et lui seul) : il lit les extras comme le fait `recette.ecart_faite`. Le bâti produit ne change pas.

## Vérification
- `generer --zone` sort en code 0 pour `antifer`, `le_havre` et `port_2000`.
- Les sorties gardent leurs octets : compare les SHA-256 avant et après.
- Un défaut injecté (un maillage de bâti invalide) est toujours détecté.

## Règles
- Ne touche qu'à `outils/monde_3d/`. Une autre tâche travaille en même temps sur `outils/monde_s57/` et les maîtres.
- Ne lance pas la chaîne du monde (`grilles`, `monde`, `donnees_moteur`, `paquet --monde`, recette ou preuve du monde).
- Commite sur `chantier/3D`.
  - Identité : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, la même pour le committer.
  - Le message commence par « Monde, travail en cours vers 0.29.0 — ».
  - Aucune mention d'outil ni Co-Authored-By. Pas de push.

## Compte rendu
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_controle_bati.md` en entier, terminé par les références. Réponse finale : trois lignes.

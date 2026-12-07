Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `capteurs` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\capteurs.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\maree_monde`, branche `chantier/maree_monde`. Python : `.venv\Scripts\python.exe` de la copie. Commandes git en `git -C D:\CLAUDE_CODE\_SIMU\chantiers\maree_monde`.

## Contexte
Le serveur évalue désormais la marée VE/ME d'une zone du monde, variable dans le temps et dans l'espace (compte rendu `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\pytheas_maree_monde.md`, à lire d'abord ; `pytheas/serveur/environnement/maree_monde.py`). Le radar lit toujours la marée fixe de la zone (`capteurs/radar/grille.py`, `monde_radar` : `"maree": zone.maree`), figée au chargement : un estran qui découvre à basse mer, une digue submersible ou un banc de la Seine restent tels qu'à l'heure fixe.

## À faire
1. Lis `capteurs/radar/` (grille, balayage, processus) et le § 6.3 de `docs/20_instruments.md`. Règles : radar en processus séparé, sans rétroaction sur la physique, chaque balayage calculé sur l'instantané d'un numéro de pas avec son générateur (§ 4.8) ; échos calculés depuis l'antenne.
2. Fais voir au radar la marée du monde au moment du balayage, au plus petit : par exemple une grille gardée en cotes au NM et le niveau de l'eau au moment du balayage (au navire, ou par case si l'écart sur la portée le justifie : dis-le, chiffres à l'appui sur l'embouchure de la Seine) retranché au balayage. Le niveau vient de l'instantané ou d'un recalcul déterministe dans le processus radar (la marée du monde est une fonction pure du temps, picklable) ; jamais de la vérité envoyée en cabine. Zone d'essai, zones J12 et `maree_m` : inchangées au bit près.
3. Essais dans `essais_maree\` (non versionné) : à Port 2000 ou au Havre, une même scène à PM et à BM VE (`PYTHEAS_MAREE_ESSAI=D:\CLAUDE_CODE\_SIMU\chantiers\3D\maree`, monde `monde\manche`) : l'estran et les bancs découvrants apparaissent à BM, pas à PM ; image avant/après dans `D:\CLAUDE_CODE\_SIMU\captures\maree_radar\`.
4. Non-régression : balayages de la zone d'essai et de `le_havre` identiques au bit près avec `maree_m` ; rejeu au bit près de `essai`, `le_havre`, `port_2000`, `manche`.

## Fichiers et limites
- Fichiers accordés : `pytheas/serveur/capteurs/radar/`. Pour tout autre fichier (protocole, instantané, Phileas), dis-le dans le compte rendu au lieu de le changer.
- Ni `docs/`, ni téléchargement, ni cabine. N'écris que dans ta copie, `captures\maree_radar\` et le scratchpad. N'arrête que tes propres processus.

## Commit
Sur `chantier/maree_monde` : identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message en français, commençant par « Pytheas, travail en cours vers 0.29.0 — marée d'un monde vue par le radar : » ; aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; aucun outil de test ni donnée dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\pytheas_maree_radar.md`, 15 lignes au plus, terminé par les références. Réponse finale : trois lignes.

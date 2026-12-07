Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `capteurs` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\capteurs.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\maree_monde`, branche `chantier/maree_monde`. Python : `.venv\Scripts\python.exe` de la copie. Commandes git en `git -C D:\CLAUDE_CODE\_SIMU\chantiers\maree_monde`.

## Contexte
Lis d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` : `pytheas_maree_radar.md` et `pytheas_maree_mesure_seine.md`. Avec les vrais fichiers de Monde (`PYTHEAS_MAREE_ESSAI=D:\CLAUDE_CODE\_SIMU\chantiers\maree_seine\maree` : la Seine, 62 nœuds ; `plans_eau.json`, environ 7 300 sommets), un lot de balayage radar à 6 M prend 3 à 5 s au lieu de 12 à 33 ms. Le profil met 91 % du temps dans `poids_zone_points` (masques et plans d'eau, coût ∝ points × sommets) et 4 % dans `Fleuve.reperer`. Or ces poids ne dépendent que de la position des cases, pas du temps : ils sont refaits à chaque balayage pour rien. Le pas physique tient (1,44 ms) : n'y touche pas.

## À faire
1. Calcule une seule fois par jeu de cases du radar (au chargement de la grille, ou à la première évaluation, en cache dans le processus radar) ce qui ne dépend que de la position : poids de chaque masque, appartenance à chaque plan d'eau, repérage dans chaque fleuve (`dedans, s, f, w`). Ensuite, à chaque balayage, seul le calcul dépendant du temps est refait.
2. Au plus petit : par exemple une méthode de `MareeMonde` qui rend ces poids pour des points (n, e), et un `evaluer` qui les accepte en option. **Même arithmétique, dans le même ordre** : les hauteurs doivent être identiques au bit près avec ou sans cache. Le serveur (`champs.py`, appel par pas) garde son chemin actuel.
3. Mesure (à la manière de `pytheas_maree_mesure_seine.md`, scénario et `essais_maree\` déjà en place) : un lot à 6 M à Port 2000 et dans la Seine avec les vrais fichiers, le premier lot (cache à remplir) et les suivants. Cible : les suivants dans le budget d'aujourd'hui (≈ 30 ms) ; dis le coût du premier et sa mémoire.
4. Non-régression : balayages identiques au bit près avec et sans cache (vrais fichiers et jeu d'essai) ; balayages de `essai` et `le_havre` avec `maree_m` inchangés ; rejeu au bit près d'`essai`, `le_havre`, `port_2000`, `manche` et de la session Seine de `essais_maree\enreg\` ; `essais_maree\essais.py` à 0 échec.

## Fichiers et limites
- Fichiers accordés : `pytheas/serveur/capteurs/radar/` et `pytheas/serveur/environnement/maree_monde.py` (ajout seulement, sans changer le comportement de l'existant). Pour tout autre fichier, dis-le dans le compte rendu au lieu de le changer.
- Ni `docs/`, ni téléchargement, ni cabine. N'écris que dans ta copie, `captures\` et le scratchpad ; sessions journalisées dans `essais_maree\`, jamais dans `Pytheas\enregistrements`. N'arrête que tes propres processus.

## Commit
Sur `chantier/maree_monde` : identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message en français, commençant par « Pytheas, travail en cours vers 0.29.0 — marée d'un monde vue par le radar : » ; aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; aucun outil de test ni donnée dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\pytheas_maree_radar_cache.md`, 15 lignes au plus, terminé par les références. Réponse finale : trois lignes.

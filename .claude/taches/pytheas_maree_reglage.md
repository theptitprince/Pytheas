Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `environnement` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\environnement.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\maree_reglage`, branche `chantier/maree_reglage` (partie de `main`). Python : `.venv\Scripts\python.exe` de la copie.

## But
Décision d'ETDEL (22/11/2026) : l'instructeur règle la marée du monde **avant et pendant l'exercice**. Les réglages sont le coefficient, le port de référence et l'heure de la PM de ce port. Aujourd'hui, `maree_coefficient`, `maree_port` et `maree_pm_h` ne viennent que de `[environnement]` du scénario.

## Contexte
Lis d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` : `pytheas_maree_monde.md`, `pytheas_maree_publication.md`, `pytheas_maree_radar_cache.md` et `phileas_maree_captures_instructeur.md`. Puis :
- `pytheas/serveur/environnement/maree_monde.py`, `champs.py` et `publication_champs.py` ;
- `pytheas/serveur/monde.py`, `reseau.py` (message `environnement`), `journaux.py` et `pytheas/outils/rejouer.py` ;
- `pytheas/commun/protocole.py`, `PROTOCOLE_RESEAU.md` et `exemples_protocole/`.

## Protocole (accordé par l'orchestrateur des défauts, qui le possède ; texte figé, l'agent de Phileas code dessus en même temps)
Le message `environnement` reçoit un objet facultatif `maree`, **au niveau du message lui-même, pas dans `_REGLAGES`**. `_REGLAGES` sert aussi aux zones et au scénario, et une marée par zone n'a pas de sens.
```
"maree": {"coefficient": 95, "port": "Le Havre", "pm_h": 10.5}
```
- `coefficient` : entier de 20 à 120.
- `port` : chaîne, nom exact d'un port de `maree/ports.json` du monde. Un port absent est refusé par le serveur avec son motif ; la lecture du protocole ne connaît pas la liste.
- `pm_h` : heure UTC de la PM de ce port, en heures décimales de 0 inclus à 24 exclu.
- `maree` absent ou `null` : marée inchangée. Le refus passe par la voie déjà employée pour un `environnement` refusé (accusé ou erreur, à reprendre tel quel).
- Exemples : un valide (`environnement_maree.json`) et deux invalides (`invalides/environnement_maree_coefficient_hors_bornes.json` ; `port` absent ou non chaîne). Un port inconnu est un refus du serveur, pas du protocole : couvre-le par un essai côté serveur. Ajoute une ligne dans `PROTOCOLE_RESEAU.md`.
- Si `marees` ou `champs` changent de forme, même d'un champ facultatif, dis-le. Le plus simple est de ne rien ajouter à la publication.

## Serveur
1. **Une seule forme interne.** Les trois clés du scénario restent la seule représentation interne. L'heure UTC reçue est convertie une fois, par le serveur, en `maree_pm_h` (heures depuis le début de l'exercice). Le jour de la PM est celui de l'occurrence la plus proche de l'instant simulé du pas d'application, car 24 h n'est pas un multiple de 12 h 25. Une heure qui passe minuit doit donner la bonne phase.
2. **Remplacer le modèle, jamais le modifier.** Le nouveau `MareeMonde` se construit hors du fil de la physique, dans la même fabrique qu'au chargement. Il remplace l'ancien au début d'un pas.
   - Rien ne lève d'exception dans le fil de la physique.
   - Les cas suivants sont refusés avec leur motif, et l'ancienne marée est gardée :
     - port inconnu ;
     - exercice à marée fixe (`maree_m` au scénario, ou zone sans `maree/`) ;
     - contrôle des 90° des cours d'eau en échec au nouveau coefficient.
3. **Journal et rejeu.** Le réglage est journalisé avec le numéro de son pas, sur une ligne à part, pas dans `ReglagesEnvironnement`, avec les valeurs converties (coefficient, port, `maree_pm_h`). Le rejeu repasse par la même fabrique et doit être identique au bit près.
4. **Publication.** Après un réglage, `champs.coefficient` et les courbes `marees` sont renvoyés aux instructeurs abonnés. Vérifie que c'est bien le cas : les courbes ont été faites pour un coefficient constant.
5. **Port affiché par défaut.** Trouve pourquoi la courbe s'ouvre sur « PK 364,775 : Balise A » et non sur le port de référence. Cherche d'abord la cause : ordre des ports publiés, plus proche réellement ? Si c'est côté serveur, publie le port de référence (`maree_port`) en premier ; sinon dis-le pour l'agent de Phileas.
6. **Radar : pas dans cette tâche.** Le radar a sa propre copie du modèle (processus séparé). Dis précisément ce que l'agent `capteurs` devra recevoir (forme, voie, numéro de pas), sans toucher à `capteurs/radar/`.

## Contrôles
- Un réglage pendant l'exercice donne, à partir du pas d'application, des hauteurs et des courants identiques au bit près à un exercice lancé avec ces réglages, au même pas (compare l'état du navire et `champs`).
- Une session qui contient un réglage se rejoue au bit près.
- Heure de PM passant minuit : phase juste.
- Saut en BM au coefficient 120, navire dans le chenal : aucune exception, aucun NaN, pas d'application dans le budget temps réel (dis sa durée).
- Port inconnu, marée fixe : refus avec motif, marée inchangée.
- Non-régression : les zones à marée fixe (`essai`, scénarios avec `maree_m`) se rejouent au bit près ; le banc KVLCC2 est identique ; les essais du protocole (exemples valides et invalides) passent.
- Sessions journalisées dans `essais_maree\` de la copie, jamais dans `Pytheas\enregistrements`. Les fichiers de marée du monde sont dans `monde\manche\maree\` (main) ; à défaut, `PYTHEAS_MAREE_ESSAI=D:\CLAUDE_CODE\_SIMU\chantiers\maree_seine\maree`.

## Monde pour les essais
`main` n'a pas encore `monde\manche\` : le monde `manche` est dans `D:\CLAUDE_CODE\_SIMU\chantiers\pyramide\monde\manche` (lecture seule, `maree\` et `plans_eau.json` compris). Copie-le si besoin dans `monde\manche\` de ta copie, sans le commiter ni l'ajouter à git, ou prends le montage des captures précédentes (`essais_maree\` de `chantiers\maree_monde`). Dis lequel.

## Limites
- Fichiers accordés : `protocole.py`, `PROTOCOLE_RESEAU.md`, `exemples_protocole/`, `serveur/environnement/`, `publication_champs.py`, `monde.py`, `reseau.py`, `journaux.py` et `outils/rejouer.py`, au plus juste. Pour tout autre fichier, dis-le au lieu de le changer.
- Ni `docs/`, ni `capteurs/`, ni téléchargement, ni cabine. N'arrête que tes propres processus.
- **Ne commite pas** : l'orchestrateur relit, montre le diff du protocole à l'orchestrateur des défauts, puis commite.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\pytheas_maree_reglage.md`, 20 lignes au plus : fichiers touchés, choix faits, contrôles et leurs chiffres, ce qu'il faut au radar. Terminé par les références. Réponse finale : trois lignes.

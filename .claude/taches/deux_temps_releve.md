<!-- ETDEL © 2026 — tâche : deux-temps en manœuvre, étape 1 : relevé des temps de réponse du modèle actuel (aucun réglage) -->
Tu tournes sans personne pour te répondre : en cas de doute, prends le défaut le plus simple, note-le dans ton compte rendu et continue. Ne commite rien, ne fusionne rien, n'ouvre aucune fenêtre sur l'écran.

Agent : `propulsion` (lis ta définition `_SIMU\.claude\agents\propulsion.md`, `CLAUDE.md`, `docs/00_cadre.md`, `docs/90_organisation.md`, et dans `docs/10_physique.md` le § 5.4 « Machines » et l'« À faire » 0.30.0 « Deux-temps en manœuvre » ; la note `docs/recherches/rtflex_manoeuvre.md` en entier).

## Besoin (ETDEL, 16/11/2026)
« Les moteurs deux temps devraient avoir des courbes de montée en allure plus rapides pour la manœuvre. On ne peut pas fouetter. » Avant de fixer quoi que ce soit, ETDEL veut voir les temps de réponse du modèle tel qu'il est ; ses valeurs primeront ensuite.

## Cette étape : un relevé, rien d'autre
**Tu ne modifies ni `machine.py`, ni aucun `navire.toml`, ni aucun fichier suivi par git.** Règle 1 : rien n'est réglé, rien n'est proposé « à l'œil ».
Copie de travail : `D:\CLAUDE_CODE\_SIMU\chantiers\deux_temps` (branche `chantier/deux_temps`, depuis `main` ebd9f9d). Lance Python par l'environnement du chantier (`.venv`).

Relève, avec le modèle réel du jeu (machine `deux_temps_reversible`, navire assemblé comme le fait le serveur, pas fixe 20 ms, RK4), navire libre en eau profonde, sans vent ni courant :
1. **KVLCC2**, départ arrêté (erre nulle, machine stoppée, air à 30 bar) : de Stop à chaque cran du transmetteur en avant, et aux crans en arrière qui existent ; pour chacun, le temps jusqu'au premier tour sous combustible (durée du lancement), puis jusqu'à 50 %, 63 %, 90 % et 95 % de la variation de régime demandée.
2. **KVLCC2, d'un cran à l'autre**, régime établi au cran de départ (dis la vitesse du navire à ce moment) : montées Dead slow → Slow → Half → Full et descentes inverses, mêmes seuils.
3. **Coup de fouet** : navire arrêté ou à très faible erre, Stop → Half et Stop → Full tenus 10 s, 15 s, 20 s et 30 s puis Stop ; régime atteint à la fin de l'ordre, en tr/min et en % de l'écart demandé, et poussée de l'hélice à cet instant.
4. **Les six autres navires à deux-temps** (`conteneurs_blandine_delmas`, `conteneurs_cma_cgm_marco_polo`, `conteneurs_elance`, `petrolier_panamax`, `petrolier_vlcc`, `transporteur_voitures_k`) : seulement Stop → Half et Stop → Full (temps à 63 % et 95 %), pour voir s'ils se comportent comme le KVLCC2.
5. Dis, en lisant le code, **ce qui borne la montée dans chaque phase** (filtre de consigne de 50 s, régulateur PI, limiteur de couple, inertie de la ligne, programme de charge et son seuil de 90 % du MCR) et lequel domine dans la plage de manœuvre ; sans rien proposer comme valeur.

Mets en regard, dans un seul tableau par relevé, les temps du constructeur de la note (0 pour Dead slow et Slow, 6 s pour Half, 30 s pour Full de manœuvre, programme de charge au-dessus de 60 à 70 % du régime nominal), en rappelant qu'ils sont des temps de consigne par cran et non des temps de montée de la ligne d'arbres.

Outil : réutilise ce que le banc ou les tests font déjà pour dérouler une machine dans le temps ; sinon un script court, **hors des fichiers suivis par git** (dossier ignoré du chantier), dont tu donnes le chemin et la commande dans le compte rendu pour que le relevé se refasse à l'identique après le réglage.

## Compte rendu
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\deux_temps_releve.md` : les tableaux (unités marines : tr/min, s, nœuds), la commande pour les refaire, ce qui borne la montée, les défauts pris, ce qui reste douteux. Aucune recommandation de valeur. Termine par une liste de références (documents utilisés, puis utiles).

<!-- ETDEL © 2026 — tâche : quatre-temps en manœuvre, étape 1 : relevé des temps de réponse du modèle et temps du constructeur (aucun réglage) -->
Tu tournes sans personne pour te répondre : en cas de doute, prends le défaut le plus simple, note-le dans ton compte rendu et continue. Ne commite rien, ne fusionne rien, n'ouvre aucune fenêtre sur l'écran.

Agent : `propulsion` (lis ta définition `_SIMU\.claude\agents\propulsion.md`, `CLAUDE.md`, `docs/00_cadre.md`, `docs/90_organisation.md`, et dans `docs/10_physique.md` le § 5.4 « Hélices à pas variable » et « Machines », l'« À faire » 0.30.0 « Quatre-temps en manœuvre » et les questions ouvertes 7 et 8 ; pour la méthode, la tâche et le rapport des deux-temps : `.claude\taches\deux_temps_releve.md`, `.claude\taches\journal\deux_temps_releve.md`, et la note `docs/recherches/rtflex_manoeuvre.md`).

## Besoin (ETDEL, 17/11/2026)
La montée en allure de manœuvre des moteurs quatre-temps est à corriger « au même titre que les deux-temps ». Avant de fixer quoi que ce soit, ETDEL veut voir les temps de réponse du modèle tel qu'il est, à côté de ceux du constructeur ; ses valeurs primeront ensuite.

## Cette étape : un relevé et une recherche de source, rien d'autre
**Tu ne modifies ni `machine.py`, ni aucun `navire.toml`, ni aucun fichier suivi par git.** Règle 1 : rien n'est réglé, rien n'est proposé « à l'œil ».
Copie de travail : `D:\CLAUDE_CODE\_SIMU\chantiers\quatre_temps` (branche `chantier/quatre_temps`, partie de `chantier/deux_temps` 990f50d pour que la suite ne heurte pas la loi des deux-temps dans `machine.py`). Lance Python par l'environnement du chantier (`.venv\Scripts\python.exe`, jamais `python` ni `py` nus), par `-m` depuis la racine de la copie, et contrôle que `pytheas.__file__` est bien dans la copie (sinon fixe `PYTHONPATH`).

### A. Relevé du modèle (machine du jeu, navire assemblé comme le fait le serveur, pas fixe 20 ms, RK4, eau profonde, sans vent ni courant)
1. **E-Flexer** (`ferry_eflexer`, `pas_variable_dynamique`), dans **chacun des deux modes** (combiné, manœuvre), départ arrêté, lignes embrayées au régime de départ du mode : de Stop à chaque cran du transmetteur en avant et en arrière ; pour chacun, le temps jusqu'à 50 %, 63 %, 90 % et 95 % de la variation demandée, **pour le pas, pour le régime et pour la poussée** (dis lequel traîne).
2. **E-Flexer, d'un cran à l'autre**, régime établi (dis la vitesse du navire) : montées et descentes en avant, et l'inversion avant ↔ arrière, mêmes seuils, dans les deux modes.
3. **Coup de fouet** : navire arrêté ou à très faible erre, Stop → Half et Stop → Full tenus 5 s, 10 s, 15 s et 20 s puis Stop, dans les deux modes : pas, régime et poussée à la fin de l'ordre, en valeur et en % de l'écart demandé.
4. **Les autres navires à pas variable** (ceux dont `[machine.dynamique] type = "pas_variable_dynamique"` ; liste-les) : seulement Stop → Half et Stop → Full (temps à 63 % et 95 % de la poussée), pour voir s'ils se comportent comme l'E-Flexer.
5. **`loi_inversion`** (ferry d'Hiroshima, chalutiers ; liste-les) : Stop → chaque cran et inversion avant ↔ arrière, délai et pente relevés ; rappelle que c'est la loi d'un essai publié (Okuda), donc à ne pas retoucher sans décision d'ETDEL.
6. Dis, en lisant le code, **ce qui borne la montée dans chaque mode** (vitesse hydraulique du pas, programme de pas, décharge de 15 s, enveloppe et programme de charge, pente d'urgence, limiteur de charge, régulateur, inertie) et lequel domine en manœuvre ; sans proposer de valeur.

Outil : réutilise le script du relevé des deux-temps s'il s'y prête (son chemin est dans `journal\deux_temps_releve.md`) ; sinon un script court **hors des fichiers suivis par git** (dossier ignoré du chantier), dont tu donnes le chemin et la commande pour que le relevé se refasse à l'identique après le réglage.

### B. Temps du constructeur
Cherche sur le web, dans les guides de projet publics des quatre-temps semi-rapides (Wärtsilä 31 / 46F / 32, MAN 48/60CR / 32/44CR, MaK ; l'E-Flexer est donné pour des MaK M43C : vérifie dans `docs/recherches/ferry_eflexer_estime.md`), les paragraphes de **prise de charge** (« loading capacity », « load acceptance », « load application ») : prise de charge normale, en manœuvre (moteur chaud, préchauffé) et d'urgence, en hélice à pas variable ; et, s'il existe, ce que disent les systèmes de commande de propulsion (programme de pas, « load control », « fast / crash »). Note pour chaque valeur le document, l'édition, la page ou le paragraphe et l'adresse. Aucun téléchargement gardé dans le projet, aucun compte ni connexion. Ce qui n'est pas trouvé se dit : rien n'est reconstitué de mémoire.

Mets en regard, dans un tableau, les temps du modèle et ceux du constructeur, en disant bien ce que chaque temps mesure (consigne, charge du moteur, pas, poussée).

## Compte rendu
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\quatre_temps_releve.md` : les tableaux (tr/min, %, s, nœuds), la commande pour les refaire, ce qui borne la montée, les temps du constructeur avec leurs sources, **les choix à poser à ETDEL** (questions fermées, chacune avec son défaut), les défauts pris, ce qui reste douteux. Aucune recommandation de valeur réglée à l'œil. Termine par une liste de références (documents utilisés, puis utiles).

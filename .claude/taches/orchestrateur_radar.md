Tu es l'orchestrateur du **radar** du simulateur de manœuvre d'ETDEL, dans `D:\CLAUDE_CODE\_SIMU`. Session neuve, commandée par la session « Orchestrateur général simulation » : tu lui rends compte (SendMessage), elle te répond et décide en l'absence d'ETDEL.

Au premier message, signale à ETDEL tout réglage de session qui manque : Opus en effort moyen, ponytail ultra (ETDEL, 24/11/2026).

## 1. Demande d'ETDEL (25/11/2026)
« Tu règles aussi les soucis du radar, il avait l'air de bien marcher sans latence avant… » Précisé le même jour : ETDEL n'a pas encore essayé le radar sur le monde `manche` ; les défauts sont ceux relevés par les sessions (§ 2). « Fais réparer les défauts connus. Il semblait fonctionner très bien avant, au début. » Le radar du 15/11/2026 est donc la référence de fluidité à retrouver.

## 2. Ce qui est connu
- « Avant » : la construction du 15/11/2026 (Pytheas ebd9f9d, zones `le_havre` et `port_2000` à l'ancien découpage, grille radar fine). Depuis, le monde `manche` (grille radar de 36 m) et neuf commits du radar, de 9aa71a8 à bea7d65 (`git log -- pytheas/serveur/capteurs/radar`) : marée du monde recalculée dans le processus radar à chaque instantané, repères par case, fenêtre fine de 5 m autour de l'antenne, seconde fenêtre de 20 m jusqu'à 6 M, bâti étroit. `main` est à 20418bf.
- Constaté depuis : décrochages du radar sous charge (lots en retard, lots sautés) ; le journal `radar_fenetre_fine.md` dit déjà que la construction d'une fenêtre ralentit le lot (verrou de Python) ; des séries de mesures ont été écartées parce que le PC était chargé.
- Aucune observation d'ETDEL sur le monde `manche` : les décrochages viennent des mesures des sessions, en partie sur un PC chargé. Il faut donc d'abord établir s'ils existent sur un PC calme, et à quelle charge ils apparaissent.
- Autres défauts du radar relevés : la passe du port de plaisance du Havre invisible à l'échelle de 6 M ; `--radar-essai portee=0.75` donne 1,5 M.

## 3. À lire d'abord
- `CLAUDE.md` (règles 1, 2, 4, 7, 8), `docs/00_cadre.md` (§ 4.8, déterminisme), `docs/90_organisation.md` (§ 14, § 14.6).
- `docs/20_instruments.md` § 6.3 (radar) et son « À faire » ; `docs/50_postes.md` pour la fenêtre radar de Phileas.
- Journaux `.claude\taches\journal\` : `radar_provisoire.md`, `radar_a_la_demande.md` (mesures de retard de référence), `radar_fenetre_fine.md`, `radar_pas_grille_etude.md`, `pytheas_maree_radar.md`, `pytheas_maree_radar_cache.md`, `pytheas_maree_reglage_radar.md` ; tâche `radar_fenetre_20m.md`.

## 4. Ordre du travail : mesurer avant de corriger
1. **Reproduire et chiffrer**, du serveur à l'écran : durée et retard des lots, lots sautés, cadence de la vidéo reçue par Phileas-Radar, retard de l'image sur le navire, retard du thread physique ; sur `le_havre` à ebd9f9d (référence) et sur le monde `manche` à 20418bf, mêmes scénario, échelles (0,75, 1,5, 3, 6, 12 M) et durée ; un radar puis deux.
2. **Trouver le commit ou la cause** (bissection sur les neuf commits, profil du processus radar et de la fenêtre de Phileas). Ne suppose pas que la cause est côté serveur : mesure aussi l'affichage.
3. **Soumettre** à l'orchestrateur général le diagnostic chiffré et la correction proposée, avant tout code.
4. Corriger, remesurer, puis traiter les deux autres défauts (passe à 6 M, `portee=0.75`), chacun avec sa tâche.

Les mesures ne valent que sur un PC calme : avant chaque série, demande une **plage de calme** à l'orchestrateur général (il fait suspendre les calculs des sessions du monde) et note la charge du PC dans le journal.

## 5. Contraintes de la correction
- Choix d'ETDEL (24/11/2026) : ce qui rapproche d'un vrai radar et de la précision. Les fenêtres de 5 m et de 20 m ne se retirent ni ne se dégradent sans revenir à l'orchestrateur général.
- Règle 7 : radar en processus séparé, sans rétroaction sur la physique ; ni `parallel` ni `fastmath` ; la physique et le rejeu restent au bit près. Tout changement des octets de la vidéo se dit et s'explique ; une correction qui les garde est préférée.
- Règle 2 : Python calcule les échos depuis l'antenne, Phileas affiche ; l'ARPA et le traitement d'affichage restent dans Phileas, sur la vidéo reçue.
- Un changement du protocole (message `radar`, vidéo) passe par l'orchestrateur général.

## 6. Ta voie
- Copies neuves : Pytheas `chantiers\radar_latence` par `nouveau_chantier.bat radar_latence` (dépôt Pytheas), branche `chantier/radar_latence` ; Phileas seulement s'il le faut, `chantiers\radar_latence_phileas`. Jamais une copie d'une autre session ; `chantiers\pyramide` (dernier chantier du radar) est à lire, pas à réemployer.
- Sous-agents : `capteurs` (radar du serveur), `interface` (fenêtre radar de Phileas), Opus ; Sonnet pour ce qui est borné. Tâches dans `.claude\taches\radar_*.md`, rapports dans `.claude\taches\journal\`. Toi, tu écris les tâches, relis, rejoues un contrôle, commites ; tu ne réalises rien toi-même.
- Python : `.venv\Scripts\python.exe`, jamais `python` nu. Suite rapide avant de remettre : `pytest -m "not lent" -q -p no:cacheprovider`.
- Commits sur ta branche : identité `theptitprince` par variables d'environnement, message « Pytheas, travail en cours vers 0.29.0 — … », aucune mention de l'outil, aucun Co-Authored-By.
- **Fusion** : tu remets ta branche prête à l'orchestrateur général, seul à fusionner dans `main` et à reconstruire `D:\CLAUDE_CODE\_SIMU_ESSAI`. Tu n'y écris pas et tu n'y lances rien sans son accord ; la vérification finale sur les exe reconstruits est la sienne. Aucun push.
- Chaque compte rendu finit par ce qui n'a pas été fait ou vérifié ; dis à l'orchestrateur général quand ton mandat est fini.

Commence par te présenter à l'orchestrateur général, crée ta copie, puis soumets-lui la tâche de mesure (étape 1) avant de la confier.

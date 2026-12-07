<!-- ETDEL © 2026 — tâche : retard de la boucle mesuré après le rattrapage ; accélération effective publiée au poste instructeur (cœur du serveur, accord de l'orchestrateur général requis) -->
Tu tournes sans personne pour te répondre. Travail sur le cœur du serveur et le protocole, à cheval sur deux dépôts. Périmètre d'écriture :
- Pytheas : copie `D:\CLAUDE_CODE\_SIMU\chantiers\boucle_retard` (branche `chantier/boucle_retard`, partie de `main` au moment du lancement) : `pytheas\serveur\boucle.py`, la publication des statistiques au poste instructeur (`pytheas\serveur\publication.py` ou là où `retard`/`retard_max` sont publiés : à trouver), `pytheas\commun\protocole.py` (schéma), `pytheas\commun\exemples_protocole\`, `PROTOCOLE_RESEAU.md`, tests dans `tests\` de la copie.
- Phileas : copie `D:\CLAUDE_CODE\_SIMU\chantiers\boucle_retard_phileas` : `reseau\protocole.gd` et l'affichage du poste instructeur qui montre l'accélération (à trouver : `grep -rn "acceleration" poste`) seulement.
- Journal `.claude\taches\journal\boucle_retard.md`.
Lis : `CLAUDE.md` (règles 3, 7, 8), `docs\00_cadre.md` § 4.8, `journal\recette_f1.md` (observation 1 et note de l'orchestrateur), `journal\recette_f3.md`, `journal\recette_retard_chargement.md`, `pytheas\serveur\boucle.py` (l. 85-130), `pytheas\serveur\journaux.py` (surveillance du temps réel, l. ~1020-1080 : `retard_debut`/`retard_fin`, qui mesure, elle, le vrai retard).

## Défaut
`retard` (`boucle.py:120`) est calculé après la boucle de rattrapage avec le `temps_du` du début du tour : le temps passé à rattraper n'y entre pas ; le retard publié reste sous un pas même quand l'horloge glisse (×4 demandé, ×2,4 tenu sur `manche`, PC chargé, F1). L'instructeur ne voit pas que l'accélération n'est pas tenue. Contraire à la l. 9 du module (« jamais masqué »).

## À faire (plus petite correction ; physique et ordre des pas intacts)
1. `boucle.py` : après le rattrapage, relire `time.perf_counter()` et mesurer le retard contre le temps dû à cet instant (`temps_du` mis à jour du temps écoulé pendant le rattrapage, sans changer le `temps_du` utilisé pour décider des pas suivants, ou de façon équivalente : la décision des pas dus reste la même). `retard` et `retard_max` deviennent vrais.
2. Accélération effective : rapport temps simulé écoulé / temps d'horloge écoulé hors pause, sur une fenêtre glissante fixe (par exemple 5 s d'horloge ; valeur `# ESTIME` justifiée), dans les statistiques de la boucle ; publiée au poste instructeur comme champ facultatif (version du protocole inchangée, comme `u_eau` et `portes_fermees`), avec `retard` vrai.
3. Poste instructeur : afficher l'accélération effective à côté de l'accélération demandée, et la signaler (couleur) quand elle s'en écarte de plus de 5 % (`# ESTIME`), en français (poste instructeur).
4. Le flux des cabines ne change pas (la cabine ne connaît pas l'accélération, règle 4).

## Preuves
Tests : retard mesuré quand le pas est artificiellement lent (monde factice dont `avancer` dure plus que dt), accélération effective juste (×1 tenu → 1,0 ; ralentie → valeur mesurée), champ facultatif lu des deux côtés (`verifier_protocole.gd`), ancien poste face au serveur neuf et inverse. **Rejeu au bit près** : la boucle ne change pas l'ordre ni le nombre des pas : tests de rejeu existants et un rejeu d'une séance enregistrée (par exemple `D:\CLAUDE_CODE\_SIMU\Pytheas\enregistrements\sessions\2026-11-30_082112_q41`, `--sans-trace-fine`, rien écrit dans ce dossier). Aucune mesure de cadence longue sans signal de l'orchestrateur.
Commits sur les deux branches : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, mêmes valeurs pour `GIT_COMMITTER_*`, message en français, aucune mention de l'outil, aucune ligne Co-Authored-By ; en-têtes ETDEL gardés. Compte rendu court : diff résumé, SHA des deux branches, tests à recopier.

## Précisions de l'orchestrateur général (30/11/2026)
1. Aucune grandeur d'horloge n'entre dans l'état, la trace ni les empreintes. Preuves : rejeu au bit près, et un essai montrant que deux séances aux horloges différentes (pas factice lent contre normal) donnent la même trace.
2. Le retard relu après rattrapage alimente aussi les statistiques de fin (`__main__.py` l. ~750 et ~801) et `anomalies.jsonl` (surveillance de `journaux.py` l. ~1020-1080) par le même chemin : une seule mesure. Attention : `journaux.py` est modifié en parallèle dans `chantier/journaux_monde` (`edition_zone` l. 247 et `PERIODE_EXAMEN`/examen des alertes) : ne touche que la surveillance du temps réel, pour que les deux branches se fusionnent sans conflit ; dis-le au journal.
3. Les deux seuils `# ESTIME` (fenêtre de 5 s, écart de 5 %) portent leur méthode en commentaire ; libellé du poste instructeur en français.
4. **La boucle elle-même (sommeil, accumulateur, ordre et nombre des pas) ne change pas d'une ligne** : si tu crois devoir y toucher, arrête-toi et rends compte, sans coder.

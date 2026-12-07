<!-- ETDEL © 2026 — tâche : page « Trafic et routes » du poste instructeur : statut « À quai », vitesse tapée sans Entrée, vitesse d'un navire sans route -->
Tu tournes sans personne pour te répondre : en cas de doute, prends le défaut le plus simple, note-le dans ton compte rendu et continue. Ne commite rien, ne fusionne rien, n'ouvre aucune fenêtre sur l'écran.

Agent : `instructeur`. Lis ta définition, `CLAUDE.md`, `docs/00_cadre.md`, `docs/90_organisation.md`, dans `docs/50_postes.md` les § 9 et 10.2 (page « Trafic et routes ») et l'« À faire » 0.31.0 ; dans `.claude\taches\journal\trafic_verification.md` les constats 1 et 2 en entier (preuves, causes, fichiers et lignes relevés dans `main`) ; `.claude\taches\trafic_a_quai.md` (étape 5) et `.claude\taches\journal\trafic_a_quai_4.md` (lecteurs de `STATUTS_TRAFIC` qui t'attendent).

## Travail, copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\instructeur_phileas` (branche `chantier/instructeur`), dans `instructeur/` seulement
La copie porte des commits du jour (cabines nommées d'office, clé retirée, clic et glissé des navires, miroir du protocole) : ne les défais pas.

1. **Statut « À quai »** (décision d'ETDEL) : libellé « À quai » dans la liste des statuts d'un navire de trafic (`instructeur/pnj/route_pnj.gd`, table des libellés ; `panneau_pnj.gd` le reçoit de `Protocole.STATUTS_TRAFIC`) ; il n'est **pas** proposé à un point de route : `instructeur/pnj/editeur_route.gd` (l. 200, 379, 459) passe à `Protocole.STATUTS_POINT_ROUTE`. Un navire au statut « À quai » se pose près d'un quai : le serveur le colle à la face ou le refuse avec son motif (le poste affiche le motif comme pour tout refus ; rien à calculer ici). La vitesse tapée est sans objet à quai : dis ce que fait le champ, sans rien inventer.
2. **Vitesse tapée sans Entrée ignorée** (défaut 1 de la vérification, le cas relevé par ETDEL : « 0 » tapé, « Placer », clic sur la carte : le navire part à 10 nd) : un nombre tapé dans un champ numérique de la page est pris en compte dès qu'on clique un bouton, la liste ou la carte, sans Entrée. Cherche tous les champs numériques de la page « Trafic et routes » (navire, route, point) et corrige à la racine, une fois, pas champ par champ si un seul endroit suffit ; dis si les pages « Général » et « Environnement » ont le même défaut (signale-le, ne les corrige que si la même ligne les couvre).
3. **Vitesse d'un navire de trafic sans route** (défaut 2) : aujourd'hui « Vitesse au départ » à 0 puis « Appliquer » ne change rien et ne dit rien. Voulu, le plus petit : la vitesse du navire de trafic choisi se règle à côté de son cap, là où se règlent déjà sa livrée, son statut et son cap (même geste, même envoi) ; en préparation et, si le serveur l'admet déjà par un message existant, en cours d'exercice (sinon dis-le : pas de message nouveau). La vitesse s'affiche dans la liste du trafic.
4. **Notification d'un dépôt refusé** (clic et glissé) : elle est coupée à l'écran ; mets « Déplacement annulé » en tête, puis le motif du serveur (« Déplacement annulé : <motif> »).

Le plus petit changement pour chacun ; avant de modifier une fonction, cherche ses appelants. Essai court des fonctions touchées, rangé avec les `outils/verifier_*.gd`, en `godot --headless` (exe de Godot appelé directement) ; import sans erreur de script ; les essais courts existants (`verifier_prise_navire.gd`, `verifier_cabines_instructeur.gd`) repassent.

## Hors de la tâche
Les autres constats de la vérification du trafic (modes armés ensemble, virgule décimale, liste trop courte, état « vers le point N », « Placer » qui se désarme) : ETDEL ne les a pas demandés. L'essai réel hors écran : l'orchestrateur le demandera ensuite.

## Compte rendu
Court : `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\trafic_poste.md` : fichiers et lignes, cause exacte du défaut 1 et l'endroit de la correction, vérifications et résultat exact, défauts pris, ce qui reste douteux ; références à la fin.

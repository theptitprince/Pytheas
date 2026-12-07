# Journal : retard abandonné (boucle_abandon), 02/12/2026
- Pytheas `chantier/boucle_tour` : 4a106eb (sur 1c295d8). Phileas `chantier/boucle_tour` : 9dbf4df (sur e7d2762, worktree `chantiers\boucle_tour_phileas`).
- Seuil `SEUIL_GEL` = 1,0 s (# ESTIME : 10 × DUREE_TOUR ; un tour normal dure au plus 0,1 s plus un pas).
- Sortie de pause : temps dû rabattu sur numero_pas × dt ; écart < 1 pas non compté (reste de quantification).
- Preuves (horloge factice) : gel de 30 s : 49 pas sur 1 s d'horloge après le gel, cumul 30,0 s ; pause à retard 2,07 s puis reprise : cumul 1,98 s, retard 0,03 s à la reprise ; surcharge ordinaire (pas de 30 ms, 500 pas) : cumul 0.
- Tests : test_temps_reel 29 passés (3 nouveaux) ; test_protocole 464 passés, 3 sautés (chemin `chantiers\Phileas\reseau\protocole.gd` absent : remplacés par `verifier_protocole.gd` Godot, 211 trames valides, 249 invalides refusées, 0 faute) ; tests\serveur (maree_etat dont 1 nouveau, portes_fermees_flux, puissance_pas_fixe, u_eau_verite) 8 passés, 1 sauté (monde manche absent de la copie). 0 échec.
- Rejeu q41 (--sans-trace-fine) : IDENTIQUE au bit près, 302 lignes, empreintes comprises ; monde\manche copié (ignoré par git) dans la copie.
- Phileas : --import sans erreur, --check-only de instructeur.gd sans erreur.
- Note : `tests\` est ignoré par git : les 4 tests ajoutés sont dans la copie, non commités.

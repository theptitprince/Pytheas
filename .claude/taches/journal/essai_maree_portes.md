<!-- ETDEL © 2026 — journal de l'essai d'ensemble des portes d'écluse au poste instructeur (agent instructeur, 25/11/2026) -->
# Essai portes d'écluse : serveur réel + poste instructeur (aucun fichier suivi modifié, aucun commit)
- Montage : monde `manche` copié dans `chantiers\maree_portes\monde\manche`, `plans_eau.json` remplacé par celui de `maree_plans_eau` (10 portes) ; le manifeste refusait le fichier (taille) : taille et SHA-256 de son entrée corrigés dans la copie seulement.
- Serveur de `chantiers\maree_portes` (`pytheas.serveur`, scénario `manche_eflexer_maquette` copié hors git, `maree_port` Brest, `maree_pm_h` 0 puis −5,5) ; poste instructeur = Phileas de `maree_portes_phileas`, copie du scratchpad avec minuteur de capture (centrage, échelle, curseur) ; le lanceur `python -m pytheas` n'a pas servi (il cherche `..\Phileas`, absent de `chantiers`).
- Client TCP Python (bonjour instructeur, `champs` vrai, ×20, départ à PM+7,3 h) : `champs.portes` = 10 portes {id, nom, ouverte, segment [n, e]}, toutes ouvertes à 5,6 s puis toutes fermées à 34 s (≈ PM+7,4 h d'exercice).
- Poste : `portes=10`, couche visible ; fermées en rouge (PM de Brest au début), ouvertes en vert (PM −5,5 h) ; nom au survol : « Sas Quinette de Rochemont, porte Est ».
- Captures : `captures\maree_portes\01_portes_rouges.png`, `02_portes_vertes.png`, `03_nom_survol.png` (centrées sur bassins et Port 2000, 0,14 px/m ; survol à 0,6 px/m).
- Constaté : accélération max ×20 ; les 10 portes changent d'état au même instant ; les portes de Tancarville sont hors des vues.
- Nettoyé : processus arrêtés, `monde\manche`, copies de scénario et copie Phileas du scratchpad effacés.
## Références
Utilisés : la tâche ; `pytheas/serveur/environnement/maree_monde.py` ; `pytheas/commun/PROTOCOLE_RESEAU.md` (`bonjour.champs`) ; `phileas_maree_captures_instructeur.md`.
Utiles : `docs/10_physique.md` (§ 5.8), `docs/50_postes.md` (§ 10).

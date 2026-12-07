<!-- ETDEL © 2026 — tâche : portes d'écluse en maquette grise dans la vue 3D de Phileas (28/11/2026) -->
# Portes d'écluse en maquette grise (Phileas, vue 3D)

Lis `CLAUDE.md`, `docs\00_cadre.md`, `docs\90_organisation.md`, `docs\10_physique.md` (§ 5.8, bloc « forçage, contact et feux » des portes), `docs\30_monde.md` § 7.12.1, `LISEZMOI.md`, et les journaux `.claude\taches\journal\phileas_maree_portes_l5.md` et `recette_a2.md`.

## But
Une porte d'écluse que le serveur donne fermée se voit de la passerelle : un pavé gris en travers du sas. Ouverte : rien. Rien de plus (pas de feux, pas de modèle détaillé, pas d'animation : hors tâche).

## Données
- Géométrie : `plans_eau.json` du monde (`Pytheas\monde\manche\plans_eau.json`), liste des portes : `id`, `segment` (deux points), et, à partir de la prochaine édition du monde, `cabine` (bool), `epaisseur` (m), `dessus` (m NM, cote du bajoyer). Le monde distribué aujourd'hui n'a pas ces trois clés : « monde » donnera un `plans_eau.json` d'essai demain matin.
- État : `portes_fermees` du protocole, déjà lu par `reseau/protocole.gd` (vers la l. 3768) et employé nulle part.

## Règles
- Phileas affiche, sans physique : il ne décide pas si une porte est fermée, il lit `portes_fermees`.
- Ne dessine que les portes à `cabine = true` (celles qui font contact au serveur) : jamais de porte visible sans contact ni de contact sans porte visible. Sans `epaisseur` ou `dessus` : la porte n'est pas dessinée et une ligne le dit au journal du poste, une fois.
- Pavé : le segment × l'épaisseur, du fond (assez bas pour ne jamais montrer de jour à basse mer : prends la cote du fond lue par la vue si elle existe, sinon 15 m sous `dessus`, marqué `# ESTIME`) jusqu'à `dessus`. Matériau gris de la maquette déjà employé par le décor. Conversion de repère par `socle/repere.gd` seulement.
- Le plus petit changement, dans le code du décor du monde qui existe (cherche où `plans_eau.json` ou les plans d'eau sont déjà lus par la vue 3D ; s'ils ne le sont pas, dis-le avant de coder un chargeur).
- Aucun changement de protocole. S'il en faut un, arrête et rends la question.

## Méthode
- Copie de travail à toi (voir `LISEZMOI.md` pour un chantier Phileas), branche `chantier/portes_pave`, partie de Phileas `main` 32153b2. Jamais dans le dépôt principal.
- En attendant le `plans_eau.json` de « monde », essaie sur une copie locale où tu ajoutes à la main les trois clés à une porte (HBF-PORTE-0001), dans ta copie seulement.
- Preuve : serveur réel sur `manche`, porte forcée fermée puis ouverte au poste instructeur (ou par la commande du protocole), vue 3D hors écran, deux captures (fermée, ouverte) dans `_SIMU\captures\portes_pave\` ; `godot --headless --quit` sans erreur de script.
- Commit sur ta branche : identité `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com` (et `GIT_COMMITTER_*`), message en français, aucune mention de l'outil, aucune ligne Co-Authored-By, aucun push. Tu ne fusionnes pas.
- Aucune boîte du pare-feu acceptée. Jamais `python` nu : `.venv\Scripts\python.exe`.

## Rendu
Rapport dans `.claude\taches\journal\phileas_portes_pave.md` : ce qui est fait, fichiers et lignes, SHA, captures, ce qui n'a pas été vérifié. Références en fin de rapport.

## Références
Documents utilisés : `CLAUDE.md`, `journal\recette_a2.md`, `docs\10_physique.md`.
Documents utiles : `docs\30_monde.md` § 7.12.1, `PROTOCOLE_RESEAU.md`, `journal\phileas_maree_portes_l5.md`.

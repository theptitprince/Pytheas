<!-- ETDEL © 2026 — rapport : recette monde final, G4 (temps réel et rejeu) -->
# Recette monde final, G4 : temps réel et rejeu (Pytheas 0.29.0, Phileas 0.29.0)

G4 : ×1 TENU au quai 41 avec vue3d ouverte, 300 s. Rien corrigé ni commité.

Contrôle préalable : CPU total 9 %. Aucun python, Godot ni blender ne tournait. `pytheas.__file__` est dans `chantiers\recette` (0.29.0). Monde `manche` : paquet f31e776bc272.

1. **Temps simulé / réel** : le client mesure 300,02 s simulées pour 300,3 s d'horloge. Le serveur annonce 300,86 s pour 369,65 s d'horloge. Ces 369,65 s comprennent la pause du chargement du décor, qui précède le déclenchement du temps. 15 043 pas.
2. **Pas** : calcul moyen 1 899 µs, maximum 4 949 µs, retard maximum 9,5 ms. Construction et codage des états : 1 900 µs en moyenne, 5 803 µs au plus. 0 datagramme sauté.
3. **Retard** : `anomalies.jsonl` fait 0 octet, donc aucun épisode de retard. Navire : vitesse fond 1,14 m/s en fin de séance, aucune alerte, aucun figeage. Je n'ai pas relu les sorties stderr du serveur et de Godot en entier : `s.err` et `c.err` sont vides, `g.out` n'a montré qu'un avertissement `balisage` sur ANT-BCNSPP-0006 et 0008 (« sans cote ni support à modèle, non posé »).
4. **Décor** : « tuiles affichées par niveau { 9: 4, 11: 20, 13: 21, 15: 36 }, 194 placements, chargés en 5,0 s », en pause. La vue 3D annonce 9 portes d'écluse visibles.
5. **Rejeu et version** :
   - `python -m pytheas.outils.rejouer derniere` a rejoué ma séance (`2026-11-30_082112_q41`, scénario q41, zone manche, 15 043 pas) : IDENTIQUE au bit près, 302 lignes de trace, empreintes comprises.
   - Version : le serveur annonce 0.29.0 (sortie, bienvenue et journal de session) et le poste affiche « PHILEAS 0.29.0 » dans le journal Godot.
   - Aucune capture n'a été prise.

## Écarts à signaler
- Le dossier de séance est `D:\CLAUDE_CODE\_SIMU\Pytheas\enregistrements\sessions\2026-11-30_082112_q41`, car la configuration locale pointe là, pas dans la copie. Rien n'a été supprimé.
- Le rejeu y a ajouté `trace_fine.csv`, que l'outil écrit lui-même.
- Le relevé de charge CPU n'a pas été produit : `cpu.ps1` ne s'est pas lancé, donc pas de `cpu.txt`. La charge de la séance est non vérifiée. Seule la mesure de repos de 9 % est connue.
- Le point 8 du fichier de tâche demande « 300 s » : la séance fait 300,02 s côté client.

## Non vérifié
Rendu réel et scintillement, chargement à froid, fenêtre `tout_en_un`.

## PID
Serveur 5080 et son enfant 7728 (arrêtés par `arret_serveur`, absents ensuite). Godot 4212 et son enfant 10856 (tués par `taskkill /T /F`). Client Python terminé de lui-même. Ports 47980/47981 libérés.

Fichiers de travail : `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\69f6e167-4ea8-4c8e-a90f-da233cf78496\scratchpad\g4\` (`q41.log`, `q41.csv`, `s.out`, `g.out`).

## Références
Utilisés : `.claude\taches\recette_monde_final.md` (G4), `.claude\taches\recette_commun.md`, `.claude\taches\journal\recette_x1_quai41.md` (méthode et scripts `client.py`, `q41.toml`, `cpu.ps1`).
Utiles : `docs/00_cadre.md` § 4.8, `.claude\taches\journal\recette_f3.md`, `.claude\taches\journal\recette_retard_chargement.md`.

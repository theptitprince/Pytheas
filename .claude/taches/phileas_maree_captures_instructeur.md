Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `instructeur` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\instructeur.md`). Tâche : **captures seulement, aucun code modifié, aucun commit.**

## But
ETDEL veut voir comment la marée d'un monde (chantier/maree_monde, non fusionné) apparaît au poste instructeur : courbes de marée des ports, coefficient, champ de courant, sur l'embouchure de la Seine.

## Contexte
Lis d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` : `pytheas_maree_monde.md`, `pytheas_maree_publication.md` et `pytheas_maree_mesure_seine.md`.
- Serveur : copie `D:\CLAUDE_CODE\_SIMU\chantiers\maree_monde` (branche `chantier/maree_monde`), son `.venv`. Zone `manche`. Le scénario de mesure de la Seine est déjà dans `essais_maree\` (sans `maree_m`, avec `maree_coefficient`) : reprends-le, ou une copie dans `essais_maree\` seulement. Fichiers de marée : `PYTHEAS_MAREE_ESSAI=D:\CLAUDE_CODE\_SIMU\chantiers\3D\build\monde\maree` s'il existe et contient `fleuves.json` et `plans_eau.json` (sinon `D:\CLAUDE_CODE\_SIMU\chantiers\maree_seine\maree`) ; dis lequel.
- Poste instructeur : Phileas de `D:\CLAUDE_CODE\_SIMU\chantiers\pyramide_phileas` (sinon `D:\CLAUDE_CODE\_SIMU\Phileas`, sans rien y écrire hors du cache `.godot`). Le protocole est inchangé : `champs` (coefficient) et `marees` (courbes des ports) sont remplis par le serveur.
- Pas de cabine. Captures hors écran ou fenêtre du poste instructeur seule, à la manière des captures déjà faites (voir `D:\CLAUDE_CODE\_SIMU\captures\maree_radar*` et leurs journaux).

## À faire
1. Lance serveur + poste instructeur, VE (coefficient 95), PM du Havre réglée par `maree_pm_h` pour voir le flot.
2. Captures dans `D:\CLAUDE_CODE\_SIMU\captures\maree_instructeur\` :
   - panneau d'environnement avec les courbes de marée des ports et le coefficient ;
   - carte de l'embouchure avec le champ de courant, à environ PM−3 h, PM et PM+3 h (temps accéléré si le poste le permet, sinon trois lancements à `maree_pm_h` différents) ;
   - le même en ME (coefficient 45), une vue ;
   - une planche qui regroupe les vues principales.
3. Note, sans rien coder : ce que l'instructeur peut régler lui-même pour la marée (coefficient, heure de PM, port) et ce qui ne vient que du scénario ; ce qui ne s'affiche pas ou s'affiche mal (Seine, bassins, ports affichés).

## Limites
N'écris que dans `captures\maree_instructeur\`, `essais_maree\` de la copie maree_monde et le scratchpad ; sessions journalisées dans `essais_maree\`, jamais dans `Pytheas\enregistrements`. Aucun téléchargement. N'arrête que tes propres processus, et arrête-les tous à la fin.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_maree_captures_instructeur.md`, 15 lignes au plus, avec la liste des captures, terminé par les références. Réponse finale : trois lignes.

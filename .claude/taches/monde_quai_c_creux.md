<!-- ETDEL © 2026 — tâche monde_quai_c_creux (agent monde_3d, mesure seule) -->
# Quai, voie C : mesurer le creux 3D derrière la face, proposer le remède (sans coder)

Tu tournes sans personne pour te répondre : ne pose aucune question. Ponytail ultra.

## Cadre
- **Code à lire** : `D:\CLAUDE_CODE\_SIMU\chantiers\reservoirs` (branche `chantier/reservoirs`, tête 9896e34). Un autre agent y code `outils/monde_3d/bati.py` : n'y touche pas, et ne commite rien.
- **Données à lire, en lecture seule** :
  - `D:\CLAUDE_CODE\_SIMU\Pytheas\monde\manche`, le monde distribué ;
  - `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine\maitres\` (maîtres le_havre et port_2000) et `config\zones\`.
- **N'écris rien** dans `chantiers\fusion_seine` : une chaîne y tourne sur `build\`. Tes essais et tes scripts vont dans un dossier temporaire.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.

## Décision (ETDEL, 27/11/2026)
Dans `fonds` (outils/monde_s57/fonds.py), les nœuds d'une maille de 5 m coupée par une face de quai passent en eau, à la cote du pied de la face. C'est une règle générale, pour toutes les zones, sans cas particulier. Elle vient en plus de la voie B, côté serveur.

Contexte :
- les « dents » du fond au pied des quais (journal `.claude\taches\journal\quai_fond_face.md` et suivants) ;
- `fonds.py` : `PIED`, et le prolongement du pied de quai.

## À faire
1. **Mesurer**, sur Le Havre et Port 2000, ce que la règle ferait dans la 3D : les nœuds côté terre qu'elle abaisse, et leur profondeur sous le dessus du quai (5 à 7 m attendus). Mesure aussi la largeur du creux derrière l'arête, en m, au 15 (pas de 5 m) et dans les niveaux 13 et 11 qui reprennent ce fond.
2. **Dire si le creux se voit de la passerelle** : qu'est-ce qui le couvre dans la 3D, et qu'est-ce qui laisse voir le trou ? Pense au sol dessiné, aux faces de quai, au bâti et au mobilier de quai. Si possible, fais une vue de travail à hauteur de passerelle (environ 30 m), le long d'un quai du Havre, avant et après, en simulant la règle sur une copie du `terrain.glb` ou de la grille, dans le dossier temporaire. La vue va dans `D:\CLAUDE_CODE\_SIMU\captures\monde_tuiles\quai_c_creux_*.png`, sans texte explicatif.
3. **Proposer un remède côté 3D**, s'il faut en un, le plus court. Par exemple : le serveur et le moteur lisent le fond abaissé, la 3D garde le dessus du quai. Pour chaque remède, donne :
   - les fichiers à toucher ;
   - les tuiles qui changeraient ;
   - le contrat du monde : ce que le moteur lit et ce que Phileas affiche.
   Ne code rien.

## Compte rendu
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_quai_c_creux.md`, 20 lignes au plus, références à la fin. Il donne :
- la mesure ;
- si le creux est visible et pourquoi ;
- le remède proposé, avec son coût ;
- ce qui n'a pas été vérifié.

Réponse finale en trois lignes.

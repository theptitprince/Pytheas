Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`, et les documents qu'elle cite (dans `docs/30_monde.md`, surtout § 7.8.2 et § 7.10). Tu travailles pour l'agent principal, dans la copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (branche `chantier/3D` du dépôt Monde). Tu n'écris que dans `outils/monde_s57/derives.py`, `outils/monde_s57/exporteur.py` et `outils/monde_s57/apercu.py` si c'est nécessaire, `build/derives/`, `build/enc/` et `build/apercus/le_havre/`. Une autre tâche tourne peut-être en même temps sur `outils/monde_3d/` et `build/godot/` : n'y touche pas.

## But
ETDEL a regardé la cellule de port provisoire du Havre (`build/enc/ENC_ROOT/XX5LEHAV.000`, commit `df8c8d8`, aperçus `build/apercus/le_havre/cellule*.png`) : les isobathes et la limite de l'estran sont **crénelées**, en marches d'escalier de la maille de 5 m du MNT maître, surtout le long des talus et des digues. Il demande de les lisser.

## À faire
1. Dans `outils/monde_s57/derives.py` (lis son en-tête : fond de la carte, règle de sécurité, isobathes par triangles), lisser les isobathes (`DEPCNT`) et les limites des zones de profondeur (`DEPARE`, estran compris) pour qu'elles se lisent comme des courbes à l'échelle de la cellule (1 : 12 000) et jusqu'au 1 : 2 000, sans marches visibles.
2. **La règle de sécurité ne bouge pas** : la carte n'est jamais plus profonde que le fond. Un lissage ne déplace donc une limite que vers le côté profond (une zone profonde ne gagne jamais sur une zone moins profonde, l'estran ne recule jamais) ; les contrôles « carte jamais plus profonde que le MNT » de `derives` et de l'exporteur restent verts sans être assouplis. Dis de combien les limites se déplacent au plus et en moyenne, et combien de surface chaque tranche perd.
3. Le maître est gelé (gel 2) : ni le maître ni le MNT ne changent. Les limites des objets du maître (terres, ouvrages, fonds dragués) restent où elles sont, au sommet près ; une limite lissée s'y raccorde exactement, le groupe 1 couvre toujours la zone à données sans trou ni chevauchement. Les contours des fonds dragués du maître, eux aussi un peu crénelés, ne sont pas de cette tâche : dis seulement ce qu'il faudrait pour eux.
4. La zone d'essai passe toujours ses contrôles ; dis ce que le lissage y change.
5. Régénère dérivés, cellule et aperçus du Havre (`python -m outils.monde_s57.derives --zone le_havre`, puis `exporteur`, puis `apercu`), tous les contrôles verts, et fais une paire d'aperçus avant / après sur deux lieux où le crénelage se voyait le plus (pied de la digue Augustin-Normand dans l'avant-port, entrée du port de plaisance), au 1 : 2 000 environ. Regarde-les toi-même.

## Règles
Python de Monde : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`. Paquets déjà installés seulement. Chaque paramètre du lissage avec sa source ou `# ESTIME` et sa méthode. En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; aucune mention de l'outil de développement. Le moins de code possible. **Aucun commit.** Ne touche pas à `docs/` : dis ce qui devrait y entrer. N'ouvre aucune fenêtre.

## Compte rendu, 30 lignes au plus
La méthode retenue et pourquoi elle respecte la règle de sécurité ; les déplacements et les surfaces perdues ; la sortie réelle des contrôles (Le Havre et zone d'essai) ; les chemins des aperçus avant / après et ce que tu y vois ; ce qui est douteux ou non vérifié.

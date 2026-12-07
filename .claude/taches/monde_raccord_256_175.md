Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu contrôles le raccord de la tuile 9/256/175 et tu le corriges si nécessaire. ETDEL a étendu ce rôle à Fable le 20/11/2026 (`D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_manche_tuiles.md`). Lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`.

Copie : `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, branche `chantier/3D` (31cb3aa, monde a145e8d649aa). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`.

À lire d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` : `monde_base_256_175.md`, `monde_raccord_256_174.md`, `monde_seine_eau_maree.md` et `monde_outils_tuile.md`. Ensuite `docs/30_monde.md` § 7.5.1, 7.5.2 et 7.12.1.

## À contrôler
Aux bords communs des fenêtres de base de la tuile (`base`, `base_seine_aval`, `base_auge`, `base_risle`), et au bord de la tuile face à 9/256/174 :
- le trait de côte se répond, et aucune terre ne fait face à de l'eau ;
- le relief et les fonds, aux niveaux 11 et 9, et dans `fonds_25` ;
- `terrain.glb` est sans fente ni marche visible ; le contrôle des bords de `monde --controle` passe ;
- les isobathes et l'estran de XX3SEINE et XX3SAVAL aux bords.

Points relevés par l'agent de la tuile, à expliquer et à juger :
- le bord 174/175 à l'est de 0°30' E ;
- les marches de terre de 9 cm entre `base` et `base_auge` ;
- **la Risle restée à terre.** Règle d'ETDEL pour la Seine : un fleuve à marée est de l'eau avec sa marée, comme la mer. Applique-la à la Risle maritime (Pont-Audemer) et à la Touques (Deauville, Trouville) là où les surfaces d'eau OSM sont plus larges que la maille du niveau 11. Sous cette maille, la rivière reste au détail des ports, plus tard. Dis ce que tu as fait et pourquoi.

## Cellules
Les fenêtres toutes à terre n'ont pas de cellule, comme les ENC réelles, qui ne couvrent pas l'intérieur des terres. Ne fais donc pas de cellule pour une fenêtre qui reste sans eau. Si la Risle entre en eau dans `base_risle`, sa cellule bute sur `monde_s57/derives.py` l. 324 (`profondeur[en_eau].min()` sur un tableau vide) : dis-le, sans le corriger. La cellule sera faite ensuite par l'agent `monde_s57`.

## À corriger, si c'est un défaut
- Fais la plus petite correction, à la source : fiche, outil de la base ou `grilles`. Ne retouche jamais une sortie.
- Rejoue la chaîne jusqu'au monde, en lançant `monde --tuile … --controle`, qui refait les voisines.
- Deux passes aux mêmes octets, recette `--monde` CONFORME, preuve passée.
- Ne touche ni aux maîtres du Havre, de Port 2000, d'Antifer et de l'estuaire, ni à leurs cellules, ni à `docs/`.

Vues dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_256_175\raccord\` : trois au plus, avant et après.

N'écris que dans ta copie, le scratchpad et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus.

**Commit** sur `chantier/3D`, s'il y a une correction :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — raccord de la tuile 9/256/175 : » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ;
- en-tête ETDEL sur tout fichier neuf ;
- aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_raccord_256_175.md`, 15 lignes au plus : chaque point (cause, jugement, correction), la Risle et la Touques, monde, recette, commit. Termine par les références. Réponse finale : cinq lignes.

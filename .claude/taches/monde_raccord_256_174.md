Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu contrôles le raccord de la tuile 9/256/174 et tu le corriges si nécessaire. ETDEL a étendu à cela le rôle de Fable le 20/11/2026 (`D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_manche_tuiles.md`). Lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`.

Copie : `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, branche `chantier/3D` (bf42c14, monde 6f6d008eed03). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`.

À lire d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` : `monde_base_256_174.md` et `monde_plusieurs_bases.md`. Ensuite `docs/30_monde.md` § 7.5.1, 7.5.2 et 7.12.1, et ses questions 27, 34, 48 et 49.

## À contrôler
Aux bords communs des fenêtres de base dans la tuile, et au bord de la tuile face aux tuiles déjà au monde (9/256/175, 9/255/174) :
- le trait de côte se répond ;
- aucune terre face à de l'eau ;
- le relief et les fonds, aux niveaux 11 et 9 et dans `fonds_25` ;
- les tuiles 3D (`terrain.glb`) sans fente ni marche visible ;
- les isobathes et l'estran des cellules XX3SEINE, XX3FECAM et XX3DIEPP aux bords.

Marches relevées, à expliquer et à juger :
- `base`/`base_fecamp` : 44,6 m hors pente locale, sur la falaise à 0,345° E, 49,750° N ;
- `base_dieppe`/`base_seine_aval` : médiane 1,01 m ;
- `base`/`base_fecamp` : jusqu'à 0,79 m en mer (question 49).

## À corriger, si c'est un défaut
- Fais la plus petite correction, à la source : fiche, outil de la base ou `grilles`, jamais une sortie retouchée.
- Rejoue la chaîne jusqu'au monde, avec deux passes aux mêmes octets et la recette `--monde` CONFORME, la preuve passée.
- Ne corrige pas ce qu'ETDEL doit trancher : la Seine sèche (question 48), `base` refaite (question 49). Pour ces deux points, chiffre seulement.
- Ne touche ni aux maîtres du Havre, de Port 2000, d'Antifer et de l'estuaire, ni à `docs/`.

Vues dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_256_174\raccord\` : trois au plus, les marches avant et après.

N'écris que dans ta copie, le scratchpad et le dossier des vues. Lance tout en avant-plan. N'arrête que tes propres processus.

**Commit** sur `chantier/3D`, s'il y a une correction :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — raccord de la tuile 9/256/174 : » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ;
- en-tête ETDEL sur tout fichier neuf.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_raccord_256_174.md`, 15 lignes au plus : chaque marche (cause, jugement, correction), monde, recette, commit. Termine par les références. Réponse finale : cinq lignes.

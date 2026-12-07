Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu contrôles le raccord de la tuile 9/255/175 et tu le corriges si nécessaire. ETDEL a étendu ce rôle à Fable le 20/11/2026 (`D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_manche_tuiles.md`). Lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`.

Copie : `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, branche `chantier/3D` (441c31f, monde 66d2ec3b53cf). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`.

À lire d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` : `monde_base_255_175.md`, `monde_raccord_256_175.md`, `monde_outils_tuile.md`. Ensuite `docs/30_monde.md` § 7.5.1, 7.5.2, 7.6.4 et 7.12.1.

## Règle d'ETDEL (21/11/2026)
La côte et les fonds suivent la recette et les règles, rivières comprises : trait de côte à la PM du coefficient 95, fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite. Un fleuve ou une rivière à marée plus large que la maille du niveau 11 est de l'eau avec sa marée.

## À contrôler
Aux bords communs des fenêtres de la tuile (`base`, `base_bessin`, `base_caen`, `base_auge`), au bord 255/175–256/175 (0°) et au bord nord face à 9/255/174, où `base_bessin` entre (4 673 mailles sans source au nord de 49°45' N) :
- le trait de côte se répond, et aucune terre ne fait face à de l'eau ;
- le relief et les fonds, aux niveaux 11 et 9, et dans `fonds_25` ;
- `terrain.glb` sans fente ni marche visible ; le contrôle des bords de `monde --controle` passe ;
- les isobathes et l'estran de XX3SEINE, XX3BESIN et XX3PCAEN aux bords.

Points relevés par l'agent de la tuile, à expliquer et à juger :
- la marche d'environ 3 m sur l'Orne maritime à 49,24° N (Litto3D au nord, borne du ZH `# ESTIME` au sud) ;
- les témoins de la carte à 25 m (écarts de 1 à 5 m) : la recette du § 7.6.4 est-elle tenue ? Fais les deux contrôles qu'il n'a pas faits : la part de chaque tranche à sa borne, et `releve_carte --cellule` si c'est faisable sans réécrire l'outil ;
- l'avant-port de Courseulles (la Seulles), non mis en eau : la règle du § 7.5.2 l'y met-elle ?
- les 5 sondes de la Touques et de l'avant-port de Deauville à plus d'un mètre du Litto3D, non relues : relis-les sur la carte.

## À corriger, si c'est un défaut
- Fais la plus petite correction, à la source : fiche, outil de la base ou `grilles`. Ne retouche jamais une sortie.
- Rejoue la chaîne jusqu'au monde, en lançant `monde --tuile … --controle`, qui refait les voisines.
- Deux passes aux mêmes octets, recette `--monde` CONFORME, preuve passée, `monde --controle` au bout.
- Ne touche ni aux maîtres du Havre, de Port 2000, d'Antifer et de l'estuaire, ni à leurs cellules, ni à `docs/`.

Vues dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_255_175\raccord\` : trois au plus, avant et après.

N'écris que dans ta copie, le scratchpad et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus.

**Commit** sur `chantier/3D`, s'il y a une correction :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — raccord de la tuile 9/255/175 : » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ;
- en-tête ETDEL sur tout fichier neuf ;
- aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_raccord_255_175.md`, 15 lignes au plus : chaque point (cause, jugement, correction), monde, recette, commit. Termine par les références. Réponse finale : cinq lignes.

Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu contrôles le raccord de la tuile 9/255/173 et tu le corriges s'il le faut (rôle étendu à Fable par ETDEL le 20/11/2026, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_manche_tuiles.md`). Lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` et les règles des voies, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` : tu es dans la **voie du large** (tuiles de 9 toutes en mer, rangs 50 à 59).

Copie : `D:\CLAUDE_CODE\_SIMU\chantiers\manche_large`, branche `chantier/manche_large` (3a4cab7, monde b015474d5fd6). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts : sous-dossier `large\` de ton scratchpad.

À lire d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` : `monde_base_255_173.md` (la tuile), `monde_raccord_256_173.md` et `monde_raccord_255_174.md` (raccords précédents en mer, pour la méthode), `monde_outils_tuile.md`. Ensuite `docs/30_monde.md` § 7.5.1, 7.5.2, 7.6.4 et 7.12.1.

## Règle d'ETDEL (21/11/2026)
Les fonds suivent la recette et les règles : fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.

## À contrôler
Fenêtre neuve `base_large_havre` (rang 50, XX3LHAVR éd. 1, bande en mer de 50°15' N à la borne Nord de la tuile, de 0,703125° O à 0°), sur `base_large_barfleur`, `base_fecamp` et `base_large_caux`. Aux bords communs de ces fenêtres, au bord Sud avec 9/255/174, au bord Est avec 9/256/173 et aux bords Ouest (9/254/173) et Nord (9/255/172), pas encore au monde :
- fonds aux niveaux 9 et dans `fonds_25` ; aucune maille sans source ; aucune marche entre fenêtres ;
- `terrain.glb` de 9/256/173 (changé, il lit les nœuds de la tuile neuve à l'Ouest) sans fente ni marche ; le contrôle des bords de `monde --controle` passe ;
- isobathes de XX3LHAVR, XX3LBARF, XX3FECAM et XX3LCAUX jointives aux bords.

Points relevés par l'agent de la tuile, à expliquer et à juger :
- le coin en T de 0,703125° O, posé sur le côté Nord de `base_large_barfleur` : la future fenêtre de 9/254/173 devra s'y raccorder ; dis quels sommets elle devra reprendre ;
- les isobathes de 50 m sans pendant proche : 98 et 166 m vers 9 km du bord LBARF, 124 m (FECAM) et 233 m (LCAUX) au coin de 0°, 50°15' N ;
- XX3LHAVR sans sonde (limite connue de `derives.py`, comme XX3LCAUX) : ne la corrige pas, dis seulement si c'est la même cause ;
- le bord Ouest : `base_large_barfleur` déborde de 9/255/174 vers 9/254/173 et au nord de 49,838° N ; dis ce qui en découle pour la tuile 9/254/173.

## À corriger, si c'est un défaut
- Plus petite correction, à la source : fiche de `base_large_havre`, outil de la base ou `grilles`. Ne retouche jamais une sortie.
- Une correction qui changerait les octets d'une fenêtre existante (`base_large_barfleur`, `base_fecamp`, `base_large_caux`…) ou un outil commun lu par les autres voies ne se fait pas ici : décris-la, chiffre-la, et arrête-toi sur ce point.
- Rejoue la chaîne jusqu'au monde, avec `monde --tuile … --controle`. Deux passes aux mêmes octets, recette `--monde` CONFORME, preuve passée, `monde --controle` au bout, puis `paquet --monde --controle` à la même version.
- Ne touche ni aux maîtres du Havre, de Port 2000, d'Antifer et de l'estuaire, ni à leurs cellules, ni à `docs/`, ni à `outils/monde_socle/maree_*.py`.

Vues dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_255_173\raccord\` : trois au plus.

N'écris que dans ta copie, le scratchpad et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus (d'autres voies travaillent dans `chantiers\manche_nord`, `manche_sud`, `manche_ext_nord`, `manche_ext_sud`).

**Commit** sur `chantier/manche_large`, s'il y a une correction :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — raccord de la tuile 9/255/173 : » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf ; aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_raccord_255_173.md`, 15 lignes au plus : chaque point (cause, jugement, correction), monde, recette, commit. Termine par les références. Réponse finale : cinq lignes.

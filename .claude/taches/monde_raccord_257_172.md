Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu contrôles le raccord de la tuile 9/257/172 et tu le corriges s'il le faut (rôle étendu à Fable par ETDEL le 20/11/2026, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_manche_tuiles.md`). Lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` et les règles des voies, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` : tu es dans la **voie du large** (tuiles de 9 toutes en mer, rangs 50 à 59).

Copie : `D:\CLAUDE_CODE\_SIMU\chantiers\manche_large`, branche `chantier/manche_large`, à 3c67c71 (monde b19c8a46a5c8). Ne fusionne pas `chantier/3D` : l'orchestrateur le fera après toi. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts : sous-dossier `large\` de ton scratchpad.

À lire d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` : `monde_base_257_172.md` (la tuile), `monde_raccord_255_172.md` (raccord précédent, même voie, pour la méthode), `monde_base_257_173.md`, `monde_outils_tuile.md`. Ensuite `docs/30_monde.md` § 7.5.1, 7.5.2, 7.6.4 et 7.12.1.

## Règle d'ETDEL (21/11/2026)
Les fonds suivent la recette et les règles : fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.

## À contrôler
Fenêtre neuve `base_large_berck` (rang 52, XX3LBERK éd. 1, toute la tuile, de 0,703125° E à 1,40625° E et de 50,2893393° à 50,7364552° N), sur `base_large_dieppe` au bord Sud ; bords Ouest (9/256/172, voie nord), Nord (9/257/171) et Est (9/258/172, voie des extrémités) pas encore au monde :
- monde de la copie toujours b19c8a46a5c8 et disque égal au manifeste ; rejoue `monde --controle` complet ;
- fonds au niveau 9 et dans `fonds_25` ; aucune maille sans source ; aucune marche à la couture LDIEP/LBERK ;
- isobathes de XX3LBERK et XX3LDIEP jointives au bord Sud ;
- les `terrain.glb` de 9/256/173 et 9/257/173 ont changé (ils lisent la tuile neuve) : vérifie que c'est la règle des bords et non un défaut (mêmes sommets et faces, seules des normales du bord changent ?) ; 9/256/173 ne touche la tuile que par un coin : dis pourquoi il change.

Points pour les voisines à venir, à écrire au compte rendu :
- bord Est, méridien de 1,40625° E posé en droite à deux sommets : la fenêtre de 9/258/172 (copie `chantiers\manche_ext_nord`) devra reprendre ces deux sommets ; donne-les en mètres Lambert. Son bord Nord sera à 50,7364551° N (celui de `base_opale`) : dis ce que ce 1e-7° fait au coin Nord-Est de `base_large_berck` dans `grilles._bases`, en le mesurant si tu peux sans toucher aux autres copies ;
- bord Ouest : sommets que reprendra la fenêtre de 9/256/172.

## À corriger, si c'est un défaut
- Plus petite correction, à la source : fiche de `base_large_berck`, outil de la base ou `grilles`. Ne retouche jamais une sortie.
- Une correction qui changerait les octets d'une fenêtre existante (`base_large_dieppe`…) ou un outil commun lu par les autres voies ne se fait pas ici : décris-la, chiffre-la, et arrête-toi sur ce point.
- Rejoue la chaîne jusqu'au monde, avec `monde --tuile … --controle`. Deux passes aux mêmes octets, recette `--monde` CONFORME, preuve passée, `monde --controle` au bout, puis `paquet --monde --controle` à la même version.
- Ne touche ni aux maîtres du Havre, de Port 2000, d'Antifer et de l'estuaire, ni à leurs cellules, ni à `docs/`, ni à `outils/monde_socle/maree_*.py`.

Vues dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_257_172\raccord\` : trois au plus.

N'écris que dans ta copie, le scratchpad et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus (d'autres voies travaillent dans `chantiers\manche_nord`, `manche_sud`, `manche_ext_nord`, `manche_ext_sud` et `3D`).

**Commit** sur `chantier/manche_large`, s'il y a une correction :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — raccord de la tuile 9/257/172 : » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf ; aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_raccord_257_172.md`, 15 lignes au plus : chaque point (cause, jugement, correction), monde, recette, commit. Termine par les références. Réponse finale : cinq lignes.

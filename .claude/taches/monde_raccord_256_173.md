Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu contrôles le raccord de la tuile 9/256/173 et tu le corriges s'il le faut (rôle étendu à Fable par ETDEL le 20/11/2026, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_manche_tuiles.md`). Lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` et les règles des voies, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` : tu es dans la **voie nord**.

Copie : `D:\CLAUDE_CODE\_SIMU\chantiers\manche_nord`, branche `chantier/manche_nord` (40677a6, monde 92b05483b3ba). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`.

À lire d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` : `monde_base_256_173.md` (la tuile), `monde_raccord_255_175.md` (un raccord précédent, pour la méthode), `monde_base_256_174.md`, `monde_outils_tuile.md`. Ensuite `docs/30_monde.md` § 7.5.1, 7.5.2, 7.6.4 et 7.12.1.

## Règle d'ETDEL (21/11/2026)
La côte et les fonds suivent la recette et les règles : trait de côte à la PM du coefficient 95, fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.

## À contrôler
Côte du pays de Caux de Fécamp à Saint-Valery-en-Caux et le large ; fenêtre neuve `base_large_caux` (rang 20, bande en mer au nord de 50°15' N) sur `base_fecamp` et `base_dieppe`. Aux bords communs de ces fenêtres, au bord Sud avec 9/256/174, au bord Ouest avec 9/255/173 (pas encore au monde) et à 11/1027/695 :
- relief et fonds aux niveaux 11 et 9 et dans `fonds_25` ; aucune maille sans source ; trait de côte et falaises continus d'une tuile à l'autre ;
- `terrain.glb` sans fente ni marche visible ; le contrôle des bords de `monde --controle` passe ;
- isobathes de XX3LCAUX, XX3FECAM et de la cellule de `base_dieppe` jointives aux bords.

Points relevés par l'agent de la tuile, à expliquer et à juger :
- le bord 173/174 : les `terrain.glb` de 9/256/174, 11/1026/696 et 11/1027/696 changent, parce qu'ils lisent les nœuds de la tuile neuve au Nord ; vérifie que c'est la règle des bords et non un défaut ;
- la jonction en T de `base_large_caux` sur `base_dieppe` à 0,703125° E ;
- 11/1026/695, en mer à 695 m de la côte, laissé au niveau 9 : juge si la règle des tuiles de 11 (côtières seulement) le veut ;
- le **défaut de lecture de la recette au bord du monde** : avec la fiche pilote `base_large_somme`, la recette échouait sur 5 mailles à 50,2894° N, 7 m au-delà du bord Nord de la tuile (carte 7 cm plus profonde que le fond, le fond étant une maille de 200 m qui déborde du bord). Explique-le dans `recette.py` et dis la correction. **Ne la code pas** : `recette.py` est un outil commun que l'autre voie lit aussi ; elle sera faite à part dans `chantier/3D`. Décris-la (fonction, ligne, règle proposée) et chiffre ce qu'elle change.

## À corriger, si c'est un défaut
- Plus petite correction, à la source : fiche de `base_large_caux`, outil de la base ou `grilles`. Ne retouche jamais une sortie.
- Une correction qui changerait les octets d'une fenêtre existante (`base_fecamp`, `base_dieppe`, `base`…) ou un outil commun lu par l'autre voie ne se fait pas ici : décris-la, chiffre-la, et arrête-toi sur ce point.
- Rejoue la chaîne jusqu'au monde, avec `monde --tuile … --controle`, qui refait les voisines. Deux passes aux mêmes octets, recette `--monde` CONFORME, preuve passée, `monde --controle` au bout.
- Ne touche ni aux maîtres du Havre, de Port 2000, d'Antifer et de l'estuaire, ni à leurs cellules, ni à `docs/`.

Vues dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_256_173\raccord\` : trois au plus.

N'écris que dans ta copie, le scratchpad et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus (l'autre voie travaille dans `chantiers\manche_sud`).

**Commit** sur `chantier/manche_nord`, s'il y a une correction :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — raccord de la tuile 9/256/173 : » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf ; aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_raccord_256_173.md`, 15 lignes au plus : chaque point (cause, jugement, correction), monde, recette, commit. Termine par les références. Réponse finale : cinq lignes.

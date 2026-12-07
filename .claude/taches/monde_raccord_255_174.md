Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu contrôles le raccord de la tuile 9/255/174 et tu le corriges s'il le faut (rôle étendu à Fable par ETDEL le 20/11/2026, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_manche_tuiles.md`). Lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` et les règles des voies, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` : tu es dans la **voie sud**.

Copie : `D:\CLAUDE_CODE\_SIMU\chantiers\manche_sud`, branche `chantier/manche_sud` (8fc7557, monde f8b6c5e042c4). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`.

À lire d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` : `monde_base_255_174.md` (la tuile), `monde_raccord_255_175.md` (le raccord précédent, pour la méthode), `monde_base_bessin.md`, `monde_outils_tuile.md`. Ensuite `docs/30_monde.md` § 7.5.1, 7.5.2, 7.6.4 et 7.12.1.

## Règle d'ETDEL (21/11/2026)
La côte et les fonds suivent la recette et les règles : trait de côte à la PM du coefficient 95, fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.

## À contrôler
La tuile est toute en mer. Contrôle aux bords communs de `base_large_barfleur` (neuve, rang 12) avec `base_bessin`, `base_fecamp` et `base`, et au bord de 0° avec 9/256/174 :
- relief et fonds aux niveaux 11 et 9 et dans `fonds_25` ; aucune maille sans source ;
- `terrain.glb` sans fente ni marche visible ; le contrôle des bords de `monde --controle` passe ;
- isobathes de XX3LBARF, XX3BESIN, XX3FECAM et XX3SEINE jointives aux bords.

Points relevés par l'agent de la tuile, à expliquer et à juger :
- la couture XX3LBARF/XX3BESIN à 49°45' N : écart jusqu'à 0,27 m, tranches discordantes sur 288 m, attribués au transformateur approché de `base_bessin` (gardé) ;
- la bande de 49°45' à 49°45,4' N (23 329 mailles de 25 m, 406 de 200 m) qui passe du liseré de `base_bessin` à la fenêtre neuve, à 0,10 m au plus ;
- le coin en T des quatre fenêtres à 0°24' O, 49°45' N : `base_couture base base_large_barfleur` ne sait pas juger un bord d'un seul point ; juge-le autrement (grilles, isobathes, `terrain.glb`).

## À corriger, si c'est un défaut
- Plus petite correction, à la source : fiche de `base_large_barfleur`, outil de la base ou `grilles`. Ne retouche jamais une sortie.
- Une correction qui changerait les octets d'une fenêtre existante (`base_bessin`, `base`, `base_fecamp`… : refaire `base_bessin` au transformateur exact par exemple) ne se fait pas ici : décris-la, chiffre-la, et arrête-toi sur ce point.
- Rejoue la chaîne jusqu'au monde, avec `monde --tuile … --controle`, qui refait les voisines. Deux passes aux mêmes octets, recette `--monde` CONFORME, preuve passée, `monde --controle` au bout.
- Ne touche ni aux maîtres du Havre, de Port 2000, d'Antifer et de l'estuaire, ni à leurs cellules, ni à `docs/`.

Vues dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_255_174\raccord\` : trois au plus.

N'écris que dans ta copie, le scratchpad et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus (l'autre voie travaille dans `chantiers\manche_nord`).

**Commit** sur `chantier/manche_sud`, s'il y a une correction :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — raccord de la tuile 9/255/174 : » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf ; aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_raccord_255_174.md`, 15 lignes au plus : chaque point (cause, jugement, correction), monde, recette, commit. Termine par les références. Réponse finale : cinq lignes.

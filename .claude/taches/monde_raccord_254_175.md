Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu contrôles le raccord de la tuile 9/254/175 et tu le corriges s'il le faut (rôle étendu à Fable par ETDEL le 20/11/2026, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_manche_tuiles.md`). Lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` et les règles des voies, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` : tu es dans la **voie sud**.

Copie : `D:\CLAUDE_CODE\_SIMU\chantiers\manche_sud`, branche `chantier/manche_sud` (daf5f2d, monde c6f5fe6fb5e5). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`.

À lire d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` : `monde_base_254_175.md` (la tuile), `monde_raccord_255_174.md` (le raccord précédent de la voie), `monde_raccord_255_175.md`, `monde_cours_eau_classement.md`, `monde_outils_tuile.md`. Ensuite `docs/30_monde.md` § 7.5.1, 7.5.2, 7.6.4 et 7.12.1.

## Règle d'ETDEL (21/11/2026)
La côte et les fonds suivent la recette et les règles : trait de côte à la PM du coefficient 95, fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.

## À contrôler
Ouest du Bessin, baie des Veys, Saint-Lô. `base_bessin` passée au transformateur exact (éd. 2, 3a5bbf8) puis étendue à la Vire et au canal de Carentan (éd. 3, daf5f2d) ; fenêtres neuves toutes à terre `base_saint_lo` (rang 13) et `base_douve` (rang 14). Aux bords communs de ces fenêtres, au bord Est avec 9/255/175, au bord Nord-Est avec 9/255/174, au bord Nord avec 9/254/174 (pas encore au monde), et aux tuiles de 11 1017 à 1021/700 :
- relief et fonds aux niveaux 11 et 9 et dans `fonds_25` ; aucune maille sans source ; trait de côte et falaises continus d'une tuile à l'autre ;
- `terrain.glb` sans fente ni marche visible ; le contrôle des bords de `monde --controle` passe ;
- isobathes de XX3BESIN, XX3LBARF, XX3SEINE et XX3PCAEN jointives aux bords ; la couture XX3BESIN/XX3LBARF, qui portait 14,7 m d'écart avant l'éd. 2, est-elle bien refermée ?
- coutures à terre de 6 à 12,5 cm entre `base_saint_lo`, `base_douve` et `base_bessin` : dans la tolérance de la règle, ou un défaut ?

Points relevés par l'agent de la tuile, à expliquer et à juger :
- **lit de la Vire simulée** : 110 mailles sur 422 découvrent jusqu'à 7,1 m (85 au bord de la surface OSM, 25 au milieu), prises au Litto3D hors de la teinte de 0 à 5 m de la carte, avec des marches de 7,1 m entre voisines ; même cas au canal de Carentan. La carte prime (§ 7.6.4) : est-ce le relevé réel des berges et des bancs, ou un mélange de sources à reprendre (fiche de `base_bessin`, outil de la base) ? Le chenal reste-t-il parcourable du Grouin à la barrière, par profil, à la PM du coefficient 95 et à mi-marée ?
- les deux rivières sortent surtout en estran dans XX3BESIN, la passe d'Isigny aussi : conforme à la carte 05 ?
- **classement** : Isigny simulé sur la seule Pub 191 (« vessels up to 55m ») ; cherche une seconde source ouverte (carte, instructions nautiques, site du port) et juge. Barfleur, en décor, se reverra avec 9/254/174 : ne le tranche pas ici.
- La voie a fait `monde --tuile` alors que la tuile agrandit l'emprise du monde vers l'Ouest : avec l'ancien `monde.py` de la voie, la palette du sol lointain a pu bouger (corrigé dans `chantier/3D` en 1cdfa23 ; l'orchestrateur refera le monde entier à la fusion). Un écart de couleur du sol entre tuiles n'est donc pas un défaut de la tuile : dis-le seulement s'il se voit.

## À corriger, si c'est un défaut
- Plus petite correction, à la source : fiche de `base_bessin`, `base_saint_lo` ou `base_douve`, outil de la base ou `grilles`. Ne retouche jamais une sortie.
- Une correction qui changerait les octets d'une fenêtre d'une autre tuile déjà faite (`base`, `base_large_barfleur`, `base_caen`…) ou un outil commun lu par l'autre voie ne se fait pas ici : décris-la, chiffre-la, et arrête-toi sur ce point.
- Rejoue la chaîne jusqu'au monde, avec `monde --tuile … --controle`, qui refait les voisines. Deux passes aux mêmes octets, recette `--monde` CONFORME, preuve passée, `monde --controle` au bout, puis `paquet --monde --controle` à la même version.
- Ne touche ni aux maîtres du Havre, de Port 2000, d'Antifer et de l'estuaire, ni à leurs cellules, ni à `docs/`, ni à `outils/monde_socle/maree_*.py`.

Vues dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_254_175\raccord\` : trois au plus (dont un profil du lit de la Vire).

N'écris que dans ta copie, le scratchpad (sous-dossier `sud\`) et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus (la voie nord travaille dans `chantiers\manche_nord`, la recette dans `chantiers\3D`).

**Commit** sur `chantier/manche_sud`, s'il y a une correction :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — raccord de la tuile 9/254/175 : » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf ; aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_raccord_254_175.md`, 15 lignes au plus : chaque point (cause, jugement, correction), monde, recette, commit. Termine par les références. Réponse finale : cinq lignes.

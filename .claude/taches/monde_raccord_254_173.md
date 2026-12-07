**Règles de travail (ETDEL, 24/11/2026, pour tous les agents)** : le plus petit changement complet ; réemploi de l'existant avant tout code neuf ; rien d'ajouté qui n'est pas demandé ; toute part de cette tâche que le besoin ne justifie pas, conteste-la avant de la faire. Quand une règle ou une décision d'ETDEL couvre le cas, applique-la telle qu'elle est écrite, même si une source locale suggère plus fin ; l'écart au réel se dit au compte rendu comme écart connu et accepté, sans exception codée ni question. Seules une contradiction entre deux règles ou une impossibilité physique se signalent. Le compte rendu finit par ce qui n'a pas été fait ou vérifié.

Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu contrôles le raccord de la tuile 9/254/173 et tu le corriges s'il le faut (rôle étendu à Fable par ETDEL le 20/11/2026, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_manche_tuiles.md`). Lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` et les règles des voies, `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` : tu es dans la **voie du large** (tuiles de 9 toutes en mer, rangs 50 à 59).

Copie : `D:\CLAUDE_CODE\_SIMU\chantiers\manche_large`, branche `chantier/manche_large`, à e3524ea (monde 76de95fc4564). Ne fusionne pas `chantier/3D`. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts : sous-dossier `large\` de ton scratchpad.

À lire d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` : `monde_base_254_173.md` (la tuile), `monde_raccord_257_172.md` (raccord précédent, même voie, pour la méthode), `monde_base_255_173.md`, `monde_raccord_254_174.md`, `monde_outils_tuile.md`. Ensuite `docs/30_monde.md` § 7.5.1, 7.5.2, 7.6.4 et 7.12.1.

## Règle d'ETDEL (21/11/2026)
Les fonds suivent la recette et les règles : fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.

## À contrôler
Fenêtres neuves `base_large_neville` (rang 53, XX3LNEVI éd. 1) et `base_large_wight` (rang 54, XX3LWIGH éd. 1), sur `base_large_cosqueville` (Sud), `base_large_barfleur` (Est et Sud) et `base_large_havre` (Est) ; bord Ouest (9/253/173) hors programme :
- monde de la copie toujours 76de95fc4564 et disque égal au manifeste ; rejoue `monde --controle` complet ;
- fonds au niveau 9 et dans `fonds_25` ; aucune maille sans source ; aucune marche aux coutures LCOSQ/LNEVI, LBARF/LNEVI, LBARF/LWIGH, LHAVR/LWIGH, LNEVI/LWIGH ;
- isobathes jointives aux mêmes coutures ; juge les 6 m de tranches discordantes sur 4,4 km relevés à LHAVR/LWIGH ;
- le liseré LNEVI/LBARF de 45,8 km (100 m², moins de 3 mm) : sans effet sous `grilles.JOINT`, ou défaut ?
- LNEVI toute en une seule DEPARE 50–100 m, alors que le MNT descend à 102,9 m sous le ZH : est-ce la règle de la carte (§ 7.6.4) ou un défaut ?
- LWIGH sans sonde : même limite de `derives.py` que LHAVR et LDIEP, juge-la ;
- le `terrain.glb` de 9/254/174 a changé (son bord Nord lit la tuile neuve) : vérifie que c'est la règle des bords (mêmes sommets et faces, seules des normales du bord changent ?).

Point pour les voisines, à écrire au compte rendu : sommets du bord Ouest (méridien de 1,40625° O) des deux fenêtres en mètres Lambert, que reprendra une future fenêtre de 9/253/173.

## À corriger, si c'est un défaut
- Plus petite correction, à la source : fiches de `base_large_neville` ou `base_large_wight`, outil de la base ou `grilles`. Ne retouche jamais une sortie.
- Une correction qui changerait les octets d'une fenêtre existante (`base_large_barfleur`, `base_large_cosqueville`, `base_large_havre`…) ou un outil commun lu par les autres voies ne se fait pas ici : décris-la, chiffre-la, et arrête-toi sur ce point.
- Rejoue la chaîne jusqu'au monde, avec `monde --tuile 9/254/173 --controle`. Deux passes aux mêmes octets, recette `--monde` CONFORME, preuve passée, `monde --controle` au bout, puis `paquet --monde --controle` à la même version.
- Ne touche ni aux maîtres du Havre, de Port 2000, d'Antifer et de l'estuaire, ni à leurs cellules, ni à `docs/`, ni à `outils/monde_socle/maree_*.py`. Le code de zone BLHA en double (`base_large_havre` et `base_large_hague`) est réglé par la session « monde » : n'y touche pas.

Vues dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_254_173\raccord\` : trois au plus.

N'écris que dans ta copie, le scratchpad et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus (d'autres voies travaillent dans `chantiers\manche_nord`, `manche_sud`, `manche_ext_nord`, `manche_ext_sud` et `3D`).

**Commit** sur `chantier/manche_large`, s'il y a une correction :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — raccord de la tuile 9/254/173 : » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf ; aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_raccord_254_173.md`, 15 lignes au plus : chaque point (cause, jugement, correction), monde, recette, commit. Termine par les références. Réponse finale : cinq lignes.

**Règles de travail (ETDEL, 24/11/2026, pour tous les agents)** : le plus petit changement complet ; réemploi de l'existant avant tout code neuf ; rien d'ajouté qui n'est pas demandé ; toute part de cette tâche que le besoin ne justifie pas, conteste-la avant de la faire. Quand une règle ou une décision d'ETDEL couvre le cas, applique-la telle qu'elle est écrite, même si une source locale suggère plus fin ; l'écart au réel se dit au compte rendu comme écart connu et accepté, sans exception codée ni question. Seules une contradiction entre deux règles ou une impossibilité physique se signalent. Le compte rendu finit par ce qui n'a pas été fait ou vérifié.

Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`), dans la **voie du large** (tuiles de 9 toutes en mer ; ETDEL, 22/11/2026). Lis d'abord les règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md`. Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_large`, branche `chantier/manche_large` (8998963). Rangs de ta voie : 50 à 59 ; 50 à 52 sont pris, les tiens sont **53**, puis **54** s'il faut deux fenêtres. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts de mesure : sous-dossier `large\` de ton scratchpad.

À lire ensuite, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` : `monde_base_255_173.md` et `monde_raccord_255_173.md` (le bord Est de ta tuile et les sommets à reprendre), `monde_raccord_257_172.md`, `monde_base_254_174.md` et `monde_raccord_254_174.md` s'ils existent (voie sud, `base_large_cosqueville` au sud de ta tuile), `monde_outils_tuile.md`. Ensuite `docs/30_monde.md` § 7.5.2 et § 7.12.

## Règle d'ETDEL (21/11/2026)
Les fonds suivent la recette et les règles : fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.

## 0. Point de départ : monde à refaire
L'orchestrateur a fusionné `chantier/3D` (498ee8a : voies sud et nord, tuiles 9/254/174 et 9/258/173, outils communs `grilles.py` et `base_fonds.py` changés) dans la copie, et y a recopié les MNT, dérivés, aperçus et cellules de `base_val_de_saire`, `base_large_cosqueville` et `base_baie_somme`. Le `build/monde` de la copie est encore celui d'avant (b19c8a46a5c8). Avant ta tuile, refais le monde entier et vérifie-le :
`grilles --controle` (une seconde fois s'il s'arrête sur « fonds_25 change ») ; `monde --controle` **complet** ; `donnees_moteur --monde --controle` ; `paquet --monde --controle` ; `recette --monde` ; preuve ; `paquet --monde --controle` de nouveau, à la même version. Attendu : recette CONFORME, preuve 27/27, disque = manifeste. Note la version. Si quelque chose casse ici, arrête-toi et dis-le : ce n'est pas ta tuile. Pas de commit pour cette étape (aucun fichier suivi ne change).

## 1. Tuile 9/254/173, en base seule, toute en mer
La tuile va de 1,40625° à 0,703125° O et de 49,8379824° à 50,2893393° N : le large au nord du Cotentin et de Barfleur, sans terre (la pointe de Barfleur est sous 49,70° N, la Hague sous 49,73° N : mesure-le).
- **Couverture** : à l'est de 1°18' O, `base_large_barfleur` couvre déjà la tuile jusqu'à 50°15' N. Il manque, d'après le raccord de 9/255/173 (568 km²) : la bande de 1,40625° O à 1°18' O, du bord Nord de `base_large_cosqueville` (49,8379825° N) à la borne Nord de la tuile ; et la bande de 50°15' N à la borne Nord, de 1°18' O à 0,703125° O.
- **Fenêtres** : une ou deux fenêtres bornées sur la tuile, au plus simple (deux rectangles si une fenêtre doit l'être), rangs 53 puis 54, cellule en édition 1 pour chacune, codes de zone et noms de cellule non encore pris (§ 7.3.7). Une fenêtre qui arrive la seconde sur un bord reprend exactement les sommets de celle qui est déjà posée (accord entre les voies du 23/11/2026) : au Sud, le côté Nord de `base_large_cosqueville` ; à l'Est, le côté Nord de `base_large_barfleur` (72 sommets de 1°18' O à 0°42,5' O) et les 2 sommets Ouest de `base_large_havre` ; bord Nord à 50,2893393° N comme `base_large_havre`. Bord Ouest à 1,40625° O : 9/253/173 n'est pas au monde et reste hors programme ; 9/253/174 (`base_large_hague`, voie des extrémités) ne touche ta tuile qu'au coin Sud-Ouest. Transformateur exact, `[mentions]` complètes.
- **Fonds** : dis quel jeu couvre chaque partie. Aucun téléchargement attendu ; sinon sans compte, licence ouverte, au registre en fin de fichier, sous-dossier propre.
- **ZH unique** : dis si un fond de ta tuile passe au-dessus du ZH unique du monde (−4,79 m) et fait naître un `terrain.glb` (question 59, `monde.py`, outil commun, à ne pas changer).
- **Tuiles de 11** : aucune attendue. Dis-le après mesure.
- **Mailles sans source** : aucune ne doit rester.
- **Cellules** : XX3LBARF, XX3LCOSQ, XX3LHAVR et les autres ne changent que pour une raison dite.
- **Monde** : lignes de ta voie seulement dans `config/monde.toml` (rangs, fenêtres en fin de liste `base`, `[254, 173]` dans `tuiles_9`, commentaires datés « voie du large »). Ensuite `grilles --controle` ; `monde --tuile 9/254/173 --controle` ; `donnees_moteur --monde --controle`, `paquet --monde --controle`, `recette --monde`, preuve, `monde --controle` ; `paquet --monde --controle` de nouveau, à la même version. Attendu : deux passes aux mêmes octets, recette CONFORME, preuve passée.
- **Vues** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_254_173\`, deux au plus : la tuile vue de haut, les cellules neuves relues avec leurs voisines.

N'écris que dans ta copie, ton scratchpad, `Monde\sources\telechargements\` et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus (d'autres voies travaillent dans `chantiers\manche_nord`, `manche_sud`, `manche_ext_nord`, `manche_ext_sud` et `3D`). Ne touche ni à `outils/monde_socle/maree_*.py`, ni à `docs/`, ni au suivi.

**Commit** sur `chantier/manche_large` :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — tuile 9/254/173 » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf ; aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_254_173.md`, 20 lignes au plus, dans cet ordre : monde refait après la fusion (version, recette, preuve) ; fenêtres, bords, fonds par jeu et cellules ; ZH unique ; tuiles de 11 ; mailles sans source ; outils communs, fichier par fichier ; monde, recette, preuve ; ce que Fable devra regarder au raccord ; le commit ; ce qui n'a pas été fait ou vérifié. Termine par les références. Réponse finale : cinq lignes.

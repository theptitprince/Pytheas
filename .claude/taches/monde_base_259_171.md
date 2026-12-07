Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`), dans la **voie de l'extrême nord**. Elle part de Dunkerque et revient vers l'ouest : 9/259/171, puis 9/258/171, puis 9/258/172. Elle s'arrête au bord commun avec 9/258/173 (Somme), qui reste à la voie nord. Lis d'abord les règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md`. Elles valent pour toi, avec trois différences :
- ta copie est `D:\CLAUDE_CODE\_SIMU\chantiers\manche_ext_nord`, branche `chantier/manche_ext_nord` (edb5bce = `chantier/3D`, monde 1c1ef0a3d43e) ;
- tes rangs `[maitres]` vont de **70 à 79** ;
- tes scripts de mesure vont dans le sous-dossier `ext_nord\` de ton scratchpad.

Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`.

Les autres copies travaillent en même temps : voie nord `manche_nord`, voie sud `manche_sud`, large `manche_large`, extrême sud `manche_ext_sud`. N'écris jamais dans l'une d'elles, ni dans `chantiers\3D`.

À lire ensuite, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\` : `monde_manche_tuiles.md`, puis dans `journal\` : `monde_base_257_173.md` et `monde_raccord_257_173.md` (fenêtres bornées sur la tuile), `monde_cours_eau_classement.md`, `monde_base_extension_preparation.md` (pavage des fiches pilotes), `monde_outils_tuile.md`. Ensuite `docs/30_monde.md` § 7.5.2, § 7.12 et la question 57.

## Règle d'ETDEL (21/11/2026)
La côte et les fonds suivent la recette et les règles :
- trait de côte à la PM du coefficient 95 ;
- fonds du relevé de la carte (§ 7.4.2, § 7.6.4) ;
- mesures seulement là où la carte ne dit rien, et à défaut une cote `# ESTIME` dite.

## 0. Point de départ
`build/` et les MNT de base de ta copie ont été recopiés de `chantiers\3D`, où le monde est à 1c1ef0a3d43e. Vérifie la version et la présence des MNT, puis rejoue `recette --monde` et la preuve. Ne rejoue pas `monde --controle` ici.

## 1. Tuile 9/259/171, en base seule
La tuile porte Gravelines, l'Aa, Grand-Fort-Philippe, Dunkerque (port Ouest et port Est), la côte jusqu'à la frontière belge, la côte belge de La Panne à Nieuport, et le large.
- **Bornes** : prends les bornes exactes de la tuile dans le carroyage du monde (outil et `config/monde.toml`), jamais à la main. Repère : de 2,109375° à 2,8125° E, de 50,7365° N environ au bord Nord.
- **Fiches pilotes** : ne prends pas `base_dunkerque` ni `base_calais` telles quelles. `base_calais` (1,4167 à 2,3° E) chevauche les tuiles 258 et 259. `base_dunkerque` va jusqu'à 51,25° N, donc au-delà de la tuile.
- **Fenêtres neuves** : une ou plusieurs fenêtres bornées sur la tuile, comme `base_mers` et `base_large_dieppe`, aux rangs 70, puis 71 et suivants. Aucun recouvrement entre elles. Applique le transformateur exact et les `[mentions]`. Chaque fenêtre avec de l'eau a sa cellule en édition 1.
- **Partie belge** (question 57, défaut d'ETDEL) :
  - la fenêtre va jusqu'au bord Est de la tuile ;
  - la partie belge est en base, de sources ouvertes : Copernicus GLO-30 à terre, EMODnet en mer, trait de côte OSM ;
  - une source belge ouverte qui fait mieux (licence vérifiée, au registre) peut remplacer celles-ci : dis laquelle ;
  - à défaut de mesure, une cote `# ESTIME` dite ;
  - aucun port belge simulé : Nieuport en décor, derrière une barrière.
- **Ports et cours d'eau** (§ 7.5.2) : la base ignore les ports au détail ; classe seulement l'eau.
  - À classer : Dunkerque (port Ouest, port Est, darses, canal de Bourbourg, canal exutoire), Gravelines et l'Aa, Grand-Fort-Philippe, canal de Bergues, l'Yser à Nieuport.
  - Simulé ce que les navires de commerce de 50 m naviguent, source citée (carte, instructions nautiques, Pub 191, site du port) ; le reste en décor, derrière une barrière invisible écrite en WGS84 dans la fiche.
  - Le port Est de Dunkerque est tenu par des écluses : note chaque bassin simulé ainsi tenu pour un `[[plans_eau]]`. Ne touche pas aux outils de marée.
- **Île** : la tuile ne touche aucune tuile déjà faite. Si `grilles`, `monde --tuile`, `recette` ou la preuve la refusent pour cette raison, arrête-toi et dis-le, sans toucher aux outils communs.
- **Tuiles de 11** : les tuiles de 11 côtières de 259/171 entrent dans `config/monde.toml`. Dis lesquelles et pourquoi, avec les mêmes critères que 11/1026/695 et 11/1029/694.
- **Mailles sans source** : aucune ne doit rester ; sinon dis d'où elles viendront.
- **Cellules** : les cellules existantes ne changent pas.
- **Monde** : lignes de ta voie seulement dans `config/monde.toml` (rangs, fenêtres en fin de liste `base`, tuiles de 11 et de 9, commentaires datés). Ensuite :
  1. `grilles --controle` (s'il s'arrête sur « fonds_25 change », relance-le) ;
  2. `monde --tuile 9/259/171 [--tuile 11/…] --controle` ;
  3. `donnees_moteur --monde --controle`, `paquet --monde --controle`, `recette --monde`, preuve, `monde --controle` ;
  4. `paquet --monde --controle` de nouveau, qui doit garder la même version.

  Attendu : deux passes aux mêmes octets, recette CONFORME, preuve passée.
- **Vues** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_259_171\`, trois au plus : la tuile vue de haut, la cellule neuve relue, la côte belge.

N'écris que dans ta copie, ton scratchpad, `Monde\sources\telechargements\` et le dossier des vues. Les téléchargements se font sans compte, au registre, sous licence ouverte, dans un sous-dossier propre au jeu, après avoir vérifié que le jeu n'y est pas déjà. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus. Ne touche ni à `outils/monde_socle/maree_*.py`, ni à `docs/`, ni au suivi.

**Commit** sur `chantier/manche_ext_nord` :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — tuile 9/259/171 » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ;
- en-tête ETDEL sur tout fichier neuf ;
- aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_259_171.md`, 20 lignes au plus, dans cet ordre :
- point de départ ;
- fenêtres, bornes, couverture et cellules ;
- partie belge et ses sources ;
- ports et cours d'eau ;
- tuiles de 11 ;
- mailles sans source ;
- outils communs, fichier par fichier ;
- monde, recette, preuve, et comment l'île est passée ;
- ce que le raccord avec 9/258/171 devra regarder ;
- le commit.

Termine par les références. Réponse finale : cinq lignes.

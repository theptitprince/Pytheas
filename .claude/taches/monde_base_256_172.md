Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`), dans la **voie nord**. Lis d'abord les règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` (cinq voies ; la tienne finit avec cette tuile). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_nord`, branche `chantier/manche_nord`. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts de mesure : sous-dossier `nord\` de ton scratchpad.

À lire ensuite, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` :
- `monde_base_255_172.md` et `monde_raccord_255_172.md` : la tuile voisine à l'Ouest, voie du large, avec sa fenêtre `base_large_sussex`, ses sources de mer et le ZH du lieu aux Owers ;
- `monde_base_258_173.md` et `monde_raccord_258_173.md` : la dernière tuile de ta voie ;
- `monde_base_256_173.md` : `base_large_caux`, au Sud ;
- `monde_cours_eau_classement.md`.

Ensuite `docs/30_monde.md` § 7.3.4, 7.4.1, 7.5.2 et 7.12, et les questions 45 et 59.

## Règles d'ETDEL
- 21/11/2026 : la côte et les fonds suivent la recette et les règles : trait de côte à la PM du coefficient 95, fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.
- Terre anglaise (question 45) : OS Terrain 50 est accordé, le 23/11/2026, pour le relief à terre (délégation d'ETDEL à l'orchestrateur général). Note la licence au registre telle que le paquet l'écrit (OS OpenData licence, renvoi à l'Open Government Licence v3). Ajoute l'attribution « Contains OS data © Crown copyright and database right <année> » dans `[mentions]`. La donnée ne se versionne pas.
- **Tout autre téléchargement** (OSM d'Angleterre, bathymétrie de la mer anglaise, carte…) : n'en lance aucun. Liste chaque jeu (source, URL, licence, taille, usage), vérifie d'abord qu'il n'est pas déjà dans `Monde\sources\telechargements\` et au registre, puis arrête-toi et rends la liste. L'orchestrateur la fait accorder.

## 0. Point de départ
La copie est avancée sur `chantier/3D` après la fusion de la voie du large (9/255/173 et 9/255/172, avec `base_large_sussex`). Vérifie l'arbre propre et le commit.

L'orchestrateur a déjà recopié dans ta copie, depuis `chantiers\3D`, ce qui suit. Vérifie seulement que tout y est, et ne lis plus rien dans `chantiers\3D\build`, qui va être réécrit :
- les MNT de base des fenêtres neuves des autres voies : `maitres\<fenetre>\mnt_maitre.tif` de `base_val_de_saire`, `base_large_cosqueville`, `base_large_havre` et `base_large_sussex` ;
- leurs `build\derives\<fenetre>` et `build\apercus\<fenetre>` ;
- `build\enc\ENC_ROOT\XX3*.000` ;
- `build\monde` entier.

Vérifie que la version de `build/monde` est celle de `chantier/3D`, puis rejoue `recette --monde` et la preuve.

## 1. Tuile 9/256/172, en base seule
La tuile va de 0° à 0,703125° E et de 50,2893393° à 50,7364552° N. Elle est presque toute en mer. Au bord Nord entre la pointe de Beachy Head : 0,150 km² de terre et 1,7 km de côte, le point le plus au sud à 50,73442° N, 0,24086° E.
- **Couverture** : aucune fenêtre. Fais une fenêtre bornée sur la tuile, au rang 24 de ta voie.
  - Côté Ouest : elle reprend les deux sommets de `base_large_sussex`, [594 123,10 ; 610 554,42] et [595 006,44 ; 560 827,40].
  - Côté Sud : les 86 sommets Nord de `base_large_caux`.
  - Bord Nord à 50,7364552° N, arrondi vers le Nord comme les fenêtres de la voie du large.
  - Coutures à écart nul en mer avec `base_large_sussex`, `base_large_caux` et `base_large_dieppe` (au Sud-Est, si elle la touche) ; aucun recouvrement.
  - Transformateur exact, `[mentions]`, cellule en édition 1.
- **Terre anglaise** :
  - Relief : OS Terrain 50, en ODN. Ramène-le au NM par une conversion explicite, depuis le niveau moyen d'un marégraphe proche (Newhaven, Eastbourne), source citée ; à défaut `# ESTIME`, méthode dite.
  - Trait de côte : la PM du coefficient 95 du lieu (`maree/PM95.f32`).
  - Falaise de Beachy Head : dis sa hauteur dans le MNT, face à une source ouverte.
- **Mer** : les sources ouvertes déjà au registre (MNT de façade, EMODnet ou ce qu'a pris `base_large_sussex`) ; la carte du SHOM là où la collection d'ETDEL la couvre. Il ne doit rester aucune maille sans source. Si une source manque, arrête-toi avec la liste (règle ci-dessus).
- **ZH du lieu** : la question 59 relève que `monde.py` juge une « tuile d'eau » au ZH du monde (−4,79 m), alors que le ZH du lieu est plus haut sur la côte anglaise. Ne touche pas à `monde.py`. Chiffre seulement ce que cela fait sur ta tuile : nœuds au-dessus du ZH du monde, poids du `terrain.glb`, estran du sol. Une tâche à part le corrigera.
- **Tuiles de 11** : celles qui portent la terre de Beachy Head entrent si les critères des tuiles côtières le justifient (mêmes critères que 11/1029/694, 11/1031/695 et 11/1026/695) ; dis lesquelles et pourquoi.
- **Classement** : pas de port dans la tuile. Dis-le en une ligne dans `[eau.classement]`.
- **Monde** : lignes de ta voie seulement dans `config/monde.toml`. `[maitres]` reste en ordre croissant des rangs : ton 24 va après 23 et avant 50. Ensuite :
  1. `grilles --controle`, deux fois si la première s'arrête sur « fonds_25 change » ;
  2. `monde --tuile 9/256/172 [--tuile 11/…] --controle` ;
  3. `donnees_moteur --monde --controle` ;
  4. `paquet --monde --controle` ;
  5. `recette --monde` ;
  6. `preuve --monde` ;
  7. `monde --controle` ;
  8. `paquet --monde --controle`, à la même version.

  Attendu : deux passes aux mêmes octets, recette CONFORME, preuve passée.
- **Vues** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_256_172\`, trois au plus : la tuile vue de haut, Beachy Head (relief et côte), la jointure des cellules.

N'écris que dans ta copie, ton scratchpad et le dossier des vues ; aucun téléchargement (voir plus haut). Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus. Ne touche ni à `outils/monde_socle/maree_*.py`, ni à `docs/`, ni au suivi. Si tu manques de place, arrête-toi entre deux étapes et écris l'état exact dans le journal.

**Commit** sur `chantier/manche_nord` :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — tuile 9/256/172 » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf ; aucun MNT ni donnée OS dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_256_172.md`, 20 lignes au plus, dans cet ordre :
- point de départ ;
- fenêtre, couverture et cellule ;
- terre anglaise : relief, conversion ODN vers NM, côte ;
- mer et sources ;
- ZH du lieu, chiffré ;
- tuiles de 11 ;
- mailles sans source ;
- outils communs ;
- monde, recette, preuve ;
- ce que Fable devra regarder au raccord ;
- le commit.

Termine par les références. Réponse finale : cinq lignes.

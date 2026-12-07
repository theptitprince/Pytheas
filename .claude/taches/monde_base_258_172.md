Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`), dans la **voie de l'extrême nord**. 9/259/171 et 9/258/171 sont faites ; voici 9/258/172, la dernière de la voie, qui rencontre au Sud la tuile 9/258/173 de la voie nord. Lis d'abord les règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md`. Elles valent pour toi, avec trois différences :
- ta copie est `D:\CLAUDE_CODE\_SIMU\chantiers\manche_ext_nord`, branche `chantier/manche_ext_nord` (923e0ea). L'orchestrateur y a repris `chantier/3D` à 498ee8a, qui porte les voies du large, sud et nord, dont 9/258/173 et son raccord. Il y a aussi copié les MNT, dérivés, aperçus, cellules et `build\monde` de `chantiers\3D`. Dans `base_fonds.py`, le code d'origine « Copernicus GLO-30 » passe de 10 à 11, car le 10 est pris par « mer, tranche de la carte du SHOM ». Ce changement ne touche que les aperçus et le décompte ;
- tes rangs `[maitres]` vont de 70 à 79 ; prends les suivants libres après ceux de 9/258/171 ;
- tes scripts vont dans le sous-dossier `ext_nord\` de ton scratchpad.

Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. N'écris jamais dans les autres copies ni dans `chantiers\3D`.

À lire ensuite, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` :
- `monde_base_259_171.md` et `monde_base_258_171.md` (tes tuiles précédentes) ;
- `monde_base_258_173.md` et `monde_raccord_258_173.md` (la voisine Sud et ce qu'il faut reprendre à son bord Nord) ;
- `monde_cours_eau_classement.md` et `monde_outils_tuile.md`.

Ensuite `docs/30_monde.md` § 7.5.2 et § 7.12, et les questions 56, 57 et 59.

## Règle d'ETDEL (21/11/2026)
La côte et les fonds suivent la recette et les règles :
- trait de côte à la PM du coefficient 95 ;
- fonds du relevé de la carte (§ 7.4.2, § 7.6.4) ;
- mesures seulement là où la carte ne dit rien ;
- à défaut, une cote `# ESTIME` dite.

## 0. Point de départ
`build\monde` est celui de `chantier/3D` (9d4c347dc26a) : il n'a ni 9/259/171 ni 9/258/171. Avant ta tuile, refais le monde de la copie : `grilles --controle` (une seconde fois s'il s'arrête sur « fonds_25 change »), `monde --controle` **complet** (premier monde après une reprise), `donnees_moteur --monde --controle`, `paquet --monde --controle`, recette et preuve. C'est plus de 15 min : lance-le en arrière-plan. Dis la version. Si quelque chose y échoue sur `base_flandre` ou `base_opale` à cause de la reprise, arrête-toi et dis-le.

## 1. Tuile 9/258/172, en base seule
La tuile va de 1,40625° à 2,109375° E et de 50,2893393° à 50,7364551° N (bornes de `pyramide.bornes`). Elle porte :
- Boulogne-sur-Mer (port de commerce et de pêche, rade, avant-port, Liane, bassins Napoléon et Loubet) ;
- Le Portel, Équihen, Hardelot ;
- la Canche (Étaples, Le Touquet), Berck ;
- l'Authie et Fort-Mahon jusqu'au bord Sud ;
- le large.

À faire :
- **Fenêtres** : une ou plusieurs fenêtres bornées sur la tuile. Ne prends pas `base_boulogne` telle quelle : elle déborde des tuiles. Elles sont jointives, sans recouvrement :
  - avec `base_baie_somme` (rang 23, XX3BSOMM) sur 50,2893393° N ;
  - avec ta ou tes fenêtres de 9/258/171 sur 50,7364551° N.

  Ne fais pas d'arrondi vers le dehors à ces deux bords. Le bord Nord reprend exactement les sommets du bord Sud de la fenêtre de 9/258/171 (`base_opale` : 50,7364551° N). Le bord Sud reprend exactement les sommets du bord Nord de `base_baie_somme`. `grilles._bases` refuse un recouvrement, même de 1e-7°. Le même parallèle est arrondi à 50,7364552° N vers l'Ouest dans `base_large_sussex` (voie du large) : ce n'est pas ton bord, ne t'y règle pas. Applique le transformateur exact et les `[mentions]`. Chaque fenêtre avec de l'eau a sa cellule en édition 1.
- **Bord Sud** : le raccord de 9/258/173 donne la côte à 1,5386658° E sur 50,2893393° N, et les isobathes de 0, 2, 5 et 10 m à 1,5240, 1,5203, 1,4956 et 1,4371° E. `base_baie_somme` y prend la carte 01 au niveau 14 (clé `mer/`) : prolonge la même clé, au même niveau, dans ta fenêtre.
- **Niveau des cartes** : l'outil commun `base_fonds.carte_tranches` compte comme lue une dalle vide (PNG sans alpha) et ne descend pas d'un niveau. Pour chaque carte de ta fiche, vérifie que les dalles du niveau choisi ne sont pas vides sur l'eau, et prends le niveau qui porte la teinte. Ne change pas l'outil.
- **Bord Nord et Boulogne** : le bord Nord coupe l'avant-port de Boulogne. Ta tuile précédente a classé et sondé la partie nord : même classement, mêmes sources, et des fonds continus d'une tuile à l'autre.
- **Ports et cours d'eau** (§ 7.5.2) : la base ignore les ports au détail ; classe seulement l'eau.
  - À classer : Boulogne (rade, avant-port, port de commerce, bassins à flot et leurs écluses, la Liane), Le Portel, Équihen, la Canche jusqu'à Étaples et Montreuil, Berck, l'Authie.
  - Simulé ce que les navires de commerce de 50 m naviguent, source citée (carte, instructions nautiques, Pub 191, site du port) ; le reste en décor, derrière une barrière invisible écrite en WGS84 dans la fiche.
  - Un bassin simulé tenu par une écluse ou des portes : note-le pour un `[[plans_eau]]`, sans toucher aux outils de marée.
  - Un cas comme la question 56 (des « small coasters » dans la Pub 191, de la plaisance et de la pêche ailleurs) va en décor et se dit.
- **Fonds des bassins et des ports** : prends les sondes de la carte du SHOM de la collection d'ETDEL avant de combler depuis la mer voisine. Dis combien de mailles restent comblées `# ESTIME`, et où.
- **Polders et sol** (question 59) : mesure la terre sous la PM95 du lieu (bas-champs de la Canche et de l'Authie) et ce que le sol de `monde.py` en fait. Ne change pas `monde.py`.
- **Tuiles de 11** : les tuiles de 11 côtières entrent dans `config/monde.toml`. Dis lesquelles et pourquoi, avec les mêmes critères que 11/1026/695 et 11/1029/694.
- **Mailles sans source** : aucune ne doit rester.
- **Cellules** : XX3BSOMM et tes cellules précédentes ne changent que pour une raison dite ; les autres ne changent pas.
- **Monde** : lignes de ta voie seulement dans `config/monde.toml`. Ensuite :
  1. `grilles --controle` (relance-le s'il s'arrête sur « fonds_25 change ») ;
  2. `monde --tuile 9/258/172 [--tuile 11/…] --controle` ;
  3. `donnees_moteur --monde --controle`, `paquet --monde --controle`, `recette --monde`, preuve, `monde --controle` ;
  4. `paquet --monde --controle` de nouveau, qui doit garder la même version.

  Attendu : deux passes aux mêmes octets, recette CONFORME, preuve passée.
- **Vues** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_258_172\`, trois au plus : la tuile vue de haut ; la cellule neuve relue ; Boulogne et la jointure des cellules.

N'écris que dans ta copie, ton scratchpad, `Monde\sources\telechargements\` et le dossier des vues. Pour un téléchargement : sans compte, au registre, sous licence ouverte, dans un sous-dossier propre au jeu, après avoir vérifié que le jeu n'y est pas déjà. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus. Ne touche ni à `outils/monde_socle/maree_*.py`, ni à `docs/`, ni au suivi.

**Commit** sur `chantier/manche_ext_nord` :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — tuile 9/258/172 » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ;
- en-tête ETDEL sur tout fichier neuf ; aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_258_172.md`, 22 lignes au plus, dans cet ordre :
- point de départ ;
- fenêtres, bornes et cellules ;
- bords Sud et Nord ;
- niveau des cartes ;
- ports et cours d'eau ;
- fonds des bassins et mailles `# ESTIME` ;
- polders et sol ;
- tuiles de 11 ;
- mailles sans source ;
- outils communs, fichier par fichier ;
- monde, recette, preuve ;
- ce que Fable devra regarder au raccord de la voie ;
- le commit.

Termine par les références. Réponse finale : cinq lignes.

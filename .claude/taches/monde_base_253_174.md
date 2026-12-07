Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`), dans la **voie de l'extrême sud** : la tuile 9/253/174 (Cherbourg), qui joint à l'est 9/254/174, en cours dans la voie sud. Lis d'abord les règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md`. Elles valent pour toi, avec trois différences :
- ta copie est `D:\CLAUDE_CODE\_SIMU\chantiers\manche_ext_sud`, branche `chantier/manche_ext_sud` (edb5bce = `chantier/3D`, monde 1c1ef0a3d43e) ;
- tes rangs `[maitres]` vont de **80 à 89** ;
- tes scripts de mesure vont dans le sous-dossier `ext_sud\` de ton scratchpad.

Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`.

Les autres copies travaillent en même temps : voie nord `manche_nord`, voie sud `manche_sud`, large `manche_large`, extrême nord `manche_ext_nord`. N'écris jamais dans l'une d'elles, ni dans `chantiers\3D`. Tu peux lire `chantiers\manche_sud` pour connaître les fenêtres de 9/254/174, sans t'y fier tant qu'elles ne sont pas commitées.

À lire ensuite, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\` : `monde_manche_tuiles.md`, `monde_base_254_174.md` (la tuile voisine), puis dans `journal\` : `monde_base_254_175.md`, `monde_raccord_254_175.md`, `monde_base_257_173.md` (fenêtres bornées sur la tuile), `monde_cours_eau_classement.md`, `monde_base_bessin.md` (pavage du pilote), `monde_outils_tuile.md`. Ensuite `docs/30_monde.md` § 7.5.2 et § 7.12.

## Règle d'ETDEL (21/11/2026)
La côte et les fonds suivent la recette et les règles :
- trait de côte à la PM du coefficient 95 ;
- fonds du relevé de la carte (§ 7.4.2, § 7.6.4) ;
- mesures seulement là où la carte ne dit rien, et à défaut une cote `# ESTIME` dite.

## 0. Point de départ
`build/` et les MNT de base de ta copie ont été recopiés de `chantiers\3D`, où le monde est à 1c1ef0a3d43e. Vérifie la version et la présence des MNT, puis rejoue `recette --monde` et la preuve. Ne rejoue pas `monde --controle` ici.

## 1. Tuile 9/253/174, en base seule
La tuile va de 2,109375° à 1,40625° O et de 49,3823727° à 49,8379824° N. Elle porte Cherbourg (rade, port militaire, port de commerce et ferries, la Divette), Querqueville, Omonville-la-Rogue, le cap de la Hague, Goury, le raz Blanchard, la côte Ouest du Cotentin de Vauville à Diélette et Flamanville jusqu'au bord Sud, et le large.
- **Bornes** : prends les bornes exactes de la tuile dans le carroyage du monde, jamais à la main.
- **Fiches pilotes** : ne prends pas `base_cherbourg` ni `base_large_cherbourg` telles quelles. `base_cherbourg` va de 2,1 à 1,3° O : elle déborde dans 9/254/174 et descend sur `base_douve`. `grilles._bases` s'arrête sur un chevauchement.
- **Fenêtres neuves** : une ou plusieurs fenêtres bornées sur la tuile, comme `base_mers` et `base_large_dieppe`, aux rangs 80, puis 81 et suivants. Coupe à 49°45' N si le pavage le veut. Les fenêtres partent exactement de 1,40625° O vers l'ouest, car la bande de 1,40625° à 1,3° O est à la voie sud. Elles sont jointives avec les fenêtres de 9/254/174 sur ce méridien, sans recouvrement. Applique le transformateur exact et les `[mentions]`. Chaque fenêtre avec de l'eau a sa cellule en édition 1.
- **Bords sans voisin** : le bord Ouest (îles Anglo-Normandes, 9/252/174) et le bord Sud (côte Ouest du Cotentin, 9/253/175) sont hors du programme. Le bord Nord (9/253/173) n'est encore à personne, et 9/254/173 (large) ne touche la tuile qu'en un coin. Borne la fenêtre sur la tuile et dis ce que la côte fait aux bords Sud et Ouest.
- **Ports et cours d'eau** (§ 7.5.2) : la base ignore les ports au détail ; classe seulement l'eau.
  - À classer : la grande rade et la petite rade de Cherbourg, le port de commerce, le port militaire, le bassin du Commerce et la Divette, Omonville, Goury, Diélette.
  - Simulé ce que les navires de commerce de 50 m naviguent, source citée (carte, instructions nautiques, Pub 191, site du port) ; le reste en décor, derrière une barrière invisible écrite en WGS84 dans la fiche.
  - Le port militaire reste de l'eau simulée s'il est navigable, sans poste au détail.
  - Un bassin simulé tenu par une écluse ou des portes est à noter pour un `[[plans_eau]]`. Ne touche pas aux outils de marée.
- **Île** : la tuile ne touche encore aucune tuile faite dans ta copie (9/254/174 n'y est pas). Si `grilles`, `monde --tuile`, `recette` ou la preuve la refusent pour cette raison, arrête-toi et dis-le, sans toucher aux outils communs.
- **Tuiles de 11** : les tuiles de 11 côtières de 253/174 entrent dans `config/monde.toml`. Dis lesquelles et pourquoi, avec les mêmes critères que 11/1026/695 et 11/1029/694.
- **Mailles sans source** : aucune ne doit rester ; sinon dis d'où elles viendront.
- **Cellules** : les cellules existantes ne changent pas.
- **Monde** : lignes de ta voie seulement dans `config/monde.toml` (rangs, fenêtres en fin de liste `base`, tuiles de 11 et de 9, commentaires datés). Ensuite :
  1. `grilles --controle` (s'il s'arrête sur « fonds_25 change », relance-le) ;
  2. `monde --tuile 9/253/174 [--tuile 11/…] --controle` ;
  3. `donnees_moteur --monde --controle`, `paquet --monde --controle`, `recette --monde`, preuve, `monde --controle` ;
  4. `paquet --monde --controle` de nouveau, qui doit garder la même version.

  Attendu : deux passes aux mêmes octets, recette CONFORME, preuve passée.
- **Vues** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_253_174\`, trois au plus : la tuile vue de haut, la cellule neuve relue, la rade de Cherbourg.

N'écris que dans ta copie, ton scratchpad, `Monde\sources\telechargements\` et le dossier des vues. Les téléchargements se font sans compte, au registre, sous licence ouverte, dans un sous-dossier propre au jeu, après avoir vérifié que le jeu n'y est pas déjà. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus. Ne touche ni à `outils/monde_socle/maree_*.py`, ni à `docs/`, ni au suivi.

**Commit** sur `chantier/manche_ext_sud` :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — tuile 9/253/174 » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ;
- en-tête ETDEL sur tout fichier neuf ;
- aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_253_174.md`, 20 lignes au plus, dans cet ordre :
- point de départ ;
- fenêtres, bornes, couverture et cellules ;
- ports et cours d'eau ;
- tuiles de 11 ;
- mailles sans source ;
- outils communs, fichier par fichier ;
- monde, recette, preuve, et comment l'île est passée ;
- bords Sud et Ouest hors programme ;
- ce que le raccord avec 9/254/174 devra regarder ;
- le commit.

Termine par les références. Réponse finale : cinq lignes.

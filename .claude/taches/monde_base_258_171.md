Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`), dans la **voie de l'extrême nord** : 9/259/171 est faite, voici 9/258/171, puis viendra 9/258/172. Lis d'abord les règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md`. Elles valent pour toi, avec trois différences :
- ta copie est `D:\CLAUDE_CODE\_SIMU\chantiers\manche_ext_nord`, branche `chantier/manche_ext_nord` (a4bb658, monde c0b53778540d) ;
- tes rangs `[maitres]` vont de 70 à 79 (70 est pris par `base_flandre`) ;
- tes scripts vont dans le sous-dossier `ext_nord\` de ton scratchpad.

Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. N'écris jamais dans les autres copies (`manche_nord`, `manche_sud`, `manche_large`, `manche_ext_sud`) ni dans `chantiers\3D`.

À lire ensuite :
- la tâche `monde_base_259_171.md` et son journal `journal\monde_base_259_171.md` (ta tuile précédente : `base_flandre`, `[mnt.relief_secours]`, `[sources].large_secours`, polders) ;
- les journaux `monde_base_257_173.md`, `monde_cours_eau_classement.md` et `monde_outils_tuile.md` ;
- `docs/30_monde.md` § 7.5.2 et § 7.12, ainsi que les questions 45 et 57.

## Règle d'ETDEL (21/11/2026)
La côte et les fonds suivent la recette et les règles :
- trait de côte à la PM du coefficient 95 ;
- fonds du relevé de la carte (§ 7.4.2, § 7.6.4) ;
- mesures seulement là où la carte ne dit rien ;
- à défaut, une cote `# ESTIME` dite.

## 1. Tuile 9/258/171, en base seule
La tuile va de 1,40625° à 2,109375° E et de 50,7364551° à 51,179343° N (bornes de `pyramide.bornes`, comme pour `base_flandre`). Elle porte Calais (port, ferries, port Calais 2015, bassins), Sangatte, le cap Blanc-Nez, Wissant, le cap Gris-Nez, Audresselles, Ambleteuse et la Slack, Wimereux, le nord de l'avant-port de Boulogne, Oye-Plage jusqu'à l'Aa, et le pas de Calais.

- **Fenêtres** : une ou plusieurs fenêtres bornées sur la tuile, aux rangs 71 et suivants. Ne prends pas `base_calais` ni `base_boulogne` telles quelles : elles débordent des tuiles. Pose les fenêtres jointives avec `base_flandre` sur le méridien de 2,109375° E, sans recouvrement. Applique le transformateur exact et les `[mentions]`. Chaque fenêtre avec de l'eau a sa cellule en édition 1.
- **Côte anglaise** : mesure si de la terre anglaise (South Foreland, Kingsdown) entre dans le coin Nord-Ouest, et donne sa surface.
  - Si c'est un liseré, traite-le comme la partie belge : Copernicus GLO-30 déjà téléchargé, et un trait de côte OSM si le jeu est là.
  - S'il te faut un jeu anglais à télécharger (OS Terrain 50 ou autre), ne le télécharge pas. Liste-le au compte rendu, jeu par jeu : source, URL, licence, taille, usage. Arrête-toi avant le monde. L'orchestrateur fait autoriser la liste (délégation d'ETDEL du 22/11/2026, question 45).
- **Bord Sud et Boulogne** : le bord Sud de la tuile (50,7364551° N) coupe l'avant-port de Boulogne et ses digues.
  - Mesure ce qui en passe au nord du bord.
  - La partie nord est classée comme Boulogne le sera dans 9/258/172 : port de commerce et ferries, donc simulé.
  - Les fonds y suivent la carte, sans marche au bord, puisque 9/258/172 s'y raccordera.
- **Bord Est et l'Aa** : l'embouchure de l'Aa est coupée par le méridien de 2,109375° E. La barrière provisoire de `base_flandre` est sur ce bord ; porte-la entre les musoirs (voir le journal de 9/259/171).
  - Gravelines est en décor par choix : la Pub 191 admet des caboteurs de 70 m au bassin Vauban, alors que la carte n'y porte qu'un port de plaisance.
  - Si une source plus récente tranche (site du port, avis aux navigateurs), dis-la. Sinon, garde le choix.
- **Ports et cours d'eau** (§ 7.5.2) : la base ignore les ports au détail ; classe seulement l'eau.
  - À classer : Calais (avant-port, port Calais 2015, bassin Ouest, bassin Carnot et ses écluses, darses, canal de Calais), Wissant, Audresselles, Ambleteuse et la Slack, Wimereux, l'Aa côté Ouest.
  - Simulé ce que les navires de commerce de 50 m naviguent, source citée (carte, instructions nautiques, Pub 191, site du port). Le reste en décor, derrière une barrière invisible écrite en WGS84 dans la fiche.
  - Un bassin simulé tenu par une écluse ou des portes : note-le pour un `[[plans_eau]]`, sans toucher aux outils de marée.
- **Fonds des bassins et des ports** : prends les sondes de la carte du SHOM de la collection d'ETDEL (§ 7.4.2) avant de combler depuis la mer voisine.
  - Dis combien de mailles restent comblées `# ESTIME`, et où.
  - Fais de même, si c'est simple et sans changer d'outil commun, pour les bassins du port Ouest de Dunkerque dans `base_flandre` (479 mailles comblées). Une nouvelle édition de XX3FLAND est alors permise, raison dite.
- **Polders** : relève la surface de terre sous la PM95 du lieu (marais de Guînes, Calaisis), relevée à la PM95 comme dans `base_flandre`.
  - Le seuil fixe du sol de `monde.py` (3,15 m) peindrait ces terres en estran. Mesure-le, ici et dans `base_flandre`, par une vue du sol produit (`sol`).
  - Ne change pas `monde.py` : dis ce qu'il faudrait changer et ce que cela changerait aux autres tuiles.
- **Tuiles de 11** : les tuiles de 11 côtières entrent dans `config/monde.toml`. Dis lesquelles et pourquoi, avec les mêmes critères que 11/1026/695 et 11/1029/694.
- **Mailles sans source** : aucune ne doit rester.
- **Cellules** : XX3FLAND ne change que pour une raison dite ; les autres cellules ne changent pas.
- **Monde** : seulement les lignes de ta voie dans `config/monde.toml`. Ensuite :
  1. `grilles --controle` (s'il s'arrête sur « fonds_25 change », relance-le) ;
  2. `monde --tuile 9/258/171 [--tuile 11/…] --controle` (et `--tuile 9/259/171` si `base_flandre` change) ;
  3. `donnees_moteur --monde --controle`, puis `paquet --monde --controle`, `recette --monde`, preuve et `monde --controle` ;
  4. `paquet --monde --controle` de nouveau, à la même version.

  Attendu : deux passes aux mêmes octets, recette CONFORME, preuve passée.
- **Vues** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_258_171\`, quatre au plus : la tuile vue de haut ; la cellule neuve relue ; la jointure avec XX3FLAND ; le sol des polders.

N'écris que dans ta copie, ton scratchpad, `Monde\sources\telechargements\` et le dossier des vues. Un téléchargement se fait sans compte, après avoir vérifié que le jeu n'est pas déjà là ; il va au registre, sous licence ouverte, dans un sous-dossier propre au jeu. Rien d'anglais n'est téléchargé sans l'autorisation donnée plus haut. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus. Ne touche ni à `outils/monde_socle/maree_*.py`, ni à `docs/`, ni au suivi.

**Commit** sur `chantier/manche_ext_nord`, identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`.
- Message en français, commençant par « Monde, travail en cours vers 0.29.0 — tuile 9/258/171 ».
- Aucune mention de l'outil de développement, aucune ligne Co-Authored-By.
- En-tête ETDEL sur tout fichier neuf ; aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_258_171.md`, 22 lignes au plus, dans cet ordre :
- point de départ ;
- fenêtres, bornes et cellules ;
- côte anglaise (surface, sources, liste à autoriser s'il y en a une) ;
- Boulogne au bord Sud, et l'Aa ;
- ports et cours d'eau ;
- fonds des bassins et mailles `# ESTIME` ;
- polders et sol ;
- tuiles de 11 ;
- mailles sans source ;
- outils communs, fichier par fichier ;
- monde, recette, preuve ;
- ce que Fable devra regarder au raccord des deux tuiles ;
- le commit.

Termine par les références. Réponse finale : cinq lignes.

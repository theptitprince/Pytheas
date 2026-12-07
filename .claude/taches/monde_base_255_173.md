Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`), dans la **voie du large** (tuiles de 9 toutes en mer ; ETDEL, 22/11/2026). Lis d'abord les règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` ; elles valent pour ta voie comme pour les voies nord et sud. Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_large`, branche `chantier/manche_large` (coupée de `chantier/3D` à edb5bce ; monde 1c1ef0a3d43e). Rangs `[maitres]` de ta voie : **50 à 59**. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts de mesure : sous-dossier `large\` de ton scratchpad.

À lire ensuite, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\` : `monde_manche_tuiles.md`, puis dans `journal\` : `monde_base_256_173.md` et `monde_raccord_256_173.md` (fenêtre `base_large_caux`, ton modèle), `monde_base_257_173.md` (`base_large_dieppe`), `monde_base_255_174.md`, `monde_outils_tuile.md`. Ensuite `docs/30_monde.md` § 7.5.2 et § 7.12.

## Règle d'ETDEL (21/11/2026)
Les fonds suivent la recette et les règles : fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.

## 0. Point de départ
`build/` et les MNT de base de ta copie ont été recopiés de `chantiers\3D` (monde 1c1ef0a3d43e). Vérifie la version et la présence des MNT de base, puis rejoue `recette --monde` et la preuve. Ne rejoue pas `monde --controle` ici.

## 1. Tuile 9/255/173, en base seule, toute en mer
La tuile va de 0,703125° O à 0° et de 49,8379824° à 50,2893393° N : le large au nord de la baie de Seine, sans terre.
- **Couverture** : au sud de 50°15' N, la tuile est déjà couverte par `base_large_barfleur` (à l'ouest de 0°24' O) et `base_fecamp` (à l'est). Il ne manque que la bande de 50°15' N au bord Nord de la tuile, de 0,703125° O à 0°. Vérifie-le sur les fiches et mesure que la tuile n'a aucune terre (`base_terre`).
- **Fenêtre neuve** : une fenêtre bornée sur la tuile, comme `base_large_caux` (même bord Nord, 50,2893393° N, sur la grille S-57) : `base_large_havre`, rang **50**, cellule **XX3LHAVR** éd. 1, code de zone à quatre lettres non encore pris (§ 7.3.7). Jointive avec `base_large_barfleur`, `base_fecamp` et `base_large_caux`, sans recouvrement et sans jonction en T inutile (sommets communs). Transformateur exact, `[mentions]` complètes.
- **Tuiles de 11** : aucune attendue (tuile toute en mer, restée au 9 comme 9/255/174). Dis-le après mesure.
- **Mailles sans source** : aucune ne doit rester ; sinon dis d'où elles viendront.
- **Cellules** : XX3LBARF, XX3FECAM, XX3LCAUX et les autres ne changent que pour une raison dite.
- **Monde** : lignes de ta voie seulement dans `config/monde.toml` (rang, fenêtre en fin de liste `base`, `[255, 173]` dans `tuiles_9`, commentaires datés « voie du large »). Ensuite :
  1. `grilles --controle` (le premier lancement s'arrête sur « fonds_25 change » quand une fenêtre entre : relance-le) ;
  2. `monde --tuile 9/255/173 --controle` ;
  3. `donnees_moteur --monde --controle`, `paquet --monde --controle`, `recette --monde`, preuve, `monde --controle` ;
  4. `paquet --monde --controle` de nouveau, à la même version.

  Attendu : deux passes aux mêmes octets, recette CONFORME, preuve passée.
- **Mesure pour la tuile suivante** : sur le trait de côte OSM (et le maître le plus proche s'il y en a un), dis si de la terre anglaise entre dans **9/256/172** (0° à 0,703125° E, 50,2893393° à 50,7365° N ; Beachy Head est tout près de sa borne Nord) et dans **9/255/172** et **9/257/172** : surface de terre et point le plus au sud de la côte dans chaque tuile. Mesure seule, rien n'entre au monde.
- **Vues** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_255_173\`, deux au plus : la tuile vue de haut, la cellule neuve relue avec ses voisines.

N'écris que dans ta copie, ton scratchpad, `Monde\sources\telechargements\` (téléchargements sans compte, au registre, licence ouverte, sous-dossier propre au jeu, après avoir vérifié qu'il n'y est pas déjà) et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus (les voies nord et sud travaillent dans `chantiers\manche_nord` et `chantiers\manche_sud`). Ne touche ni à `outils/monde_socle/maree_*.py`, ni à `docs/`, ni au suivi.

**Commit** sur `chantier/manche_large` :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — tuile 9/255/173 » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf ; aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_255_173.md`, 20 lignes au plus, dans cet ordre :
- point de départ ;
- fenêtre, couverture et cellule ;
- tuiles de 11 ;
- mailles sans source ;
- outils communs, fichier par fichier ;
- monde, recette, preuve ;
- terre dans 9/256/172, 9/255/172 et 9/257/172 ;
- ce que Fable devra regarder au raccord ;
- le commit.

Termine par les références. Réponse finale : cinq lignes.

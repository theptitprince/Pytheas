<!-- ETDEL © 2026 — tâche monde_chaine_253_172 (voie ouest de la côte anglaise, 28/11/2026) -->
**Règles de travail (ETDEL, 24/11/2026)** : le plus petit changement complet ; rien d'ajouté qui n'est pas demandé. Quand une règle ou une décision d'ETDEL couvre le cas, applique-la telle qu'elle est écrite ; l'écart au réel se dit au compte rendu comme écart connu et accepté. Le compte rendu finit par ce qui n'a pas été fait ou vérifié.

Tu tournes sans personne pour te répondre : ne pose aucune question et note tes choix.

Tu es l'agent `monde_socle` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`) de la **voie ouest de la côte anglaise**. Règles : `monde_voies_regles.md`. Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_ouest_253`, branche `chantier/manche_angl_ouest_253` (b47fbb8 : Poole sur 78fcd81 avec dfe30ca, dérivés valides, MNT de phase 1 d'avant le seuil). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts : scratchpad, sous-dossier `angl_poole\`.

À lire : la tâche et le journal `monde_base_253_172` (phase 2 incluse), les journaux `monde_mesures_253_172`, `monde_recoupe_78fcd81` (B) et `monde_chaine_254_172` (Wight, fait la veille sur le même seuil).

**Échéance** : livré conforme le 29/11 à 8 h 30 pour la chaîne C de « monde » si tu finis ce soir ; sinon le 29/11 à 13 h 30, pour sa chaîne D.

**Nuit accordée par ETDEL** : pas d'heure limite, tu vas au bout cette nuit.

## 1. Départ sur la tête de chantier/3D
- `git merge 9896e34` (tête de chantier/3D, monde 3b7a7c50344c, chaîne A conforme). Elle porte Wight, le seuil à la maille fc2b14b et les éditions fixées par « monde ».
- Résous les conflits en gardant chantier/3D, plus les seuls ajouts de Poole : `base_poole`, rang 62, la ligne `emodnet_bathymetrie_poole`, Swanage dans le `nm_odn` de `base_poole`. Ne touche ni à `base.toml` ni à `base_hastings.toml`, ni aux éditions.
- `build\` : recopie-le, par robocopy /MIR, du dossier `build\` que « monde » nomme avec la tête. Recopie aussi les `maitres\base*\mnt_maitre.tif` qui ne sont pas dans git.
- `paquet --monde --controle` : disque = manifeste, à la version que « monde » donne. Sinon arrête-toi et dis-le.
- `essai_chenaux` passe.

## 2. MNT, dérivés, contrôles de la fenêtre
- MNT de `base_poole` en deux passes aux mêmes octets, avec son extrait actuel `emodnet_poole` : la voie est l'a prouvé égal au bit à l'extrait commun, et on ne le change pas. Dis ce que le seuil à la maille change : nombre de mailles, où, et de combien.
- **Poole** : le poste de Hamworthy reste relié au large à la BM, à 7,5 m sous le ZH du lieu.
- **Yarmouth** : chaque maille de la route de 50 à 101 m du poste reste à 2,0 m sous le ZH du lieu, reliée au large à la BM.
- `derives --zone base_poole` : contrôle du groupe 1 ok.
- Coutures, par `base_couture` :
  - `base_wight base_poole` : la mer doit être égale au bit ; c'étaient les 37 mailles de la phase 1. Si elle n'est pas égale, classe chaque maille (A à G) avec son chiffre. Un écart hors classe arrête la chaîne : tu le remontes sans retouche.
  - `base_large_hurd base_poole` : la mer doit être égale au bit.
- Dis aussi ce qui reste comblé dans les marges, comme écart connu.
- `base_wight` et `base_beachy_head` non refaits ; leurs octets sont inchangés.

## 3. Chaîne
1. `grilles --controle`, une seconde fois s'il s'arrête sur « fonds_25 change » ;
2. `monde --tuile 9/253/172` et les cinq tuiles de 11 du journal (1012/688, 1013/688, 1014/688, 1015/688, 1012/689), avec `--controle` ;
3. `donnees_moteur --monde --controle` ;
4. `paquet --monde --controle` ;
5. `recette --monde` ;
6. preuve ;
7. `monde --controle` ;
8. `paquet` de nouveau, à la même version.

Attendu : deux passes aux mêmes octets, recette CONFORME, preuve 27/27. Lance en arrière-plan, par un script à garde `if __name__ == "__main__":`, ce qui dure plus de 10 min.

Si `base_balisage` est présent dans la copie, lance `python -m outils.monde_s57.base_balisage --zone base_poole --compter` avant la chaîne. S'il trouve des objets, ajoute `"shom_balisage"` et `"osm_overpass_manche"` à `[mentions].registre` de la fiche.

## 4. Après la chaîne
- **Table des octets** pour « monde », dans `.claude\taches\journal\monde_chaine_253_172_octets.txt` : chaque fichier du monde qui change face au monde 3b7a7c50344c, avec son SHA-256 avant et après, et pourquoi (XX3POOLE neuve, `terrain.glb` des voisines, catalogue, mentions). Mets à part ce qui ne vient pas de Poole.
- **Vues** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_tuiles\` (préfixe `9_253_172_`), trois au plus :
  - la tuile vue de haut avec ses voisines ;
  - Poole, avec son relief, sa côte et son chenal ;
  - la cellule relue avec XX3LHURD et XX3WIGHT.

## Commit
« Monde, travail en cours vers 0.29.0 — tuile 9/253/172 : seuil à la maille, chaîne sur chantier/3D 9896e34 ». Identité theptitprince par la commande (`GIT_AUTHOR_*` et `GIT_COMMITTER_*`), aucune mention de l'outil, aucune ligne Co-Authored-By, aucun MNT ni donnée tierce dans git. N'arrête que tes propres processus. Pas de push. Plage de calme : si l'orchestrateur te dit de suspendre, arrête-toi à la fin de l'étape en cours.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_chaine_253_172.md`, 18 lignes au plus :
1. départ et conflits ;
2. seuil et MNT ;
3. Poole et Yarmouth ;
4. dérivés et coutures (les 37 mailles) ;
5. marges comblées ;
6. balisage ;
7. chaîne, monde, recette, preuve ;
8. cellules et table des octets (chemin) ;
9. vues ;
10. commit ;
11. pour Fable ;
12. ce qui n'a pas été fait ou vérifié.

Références à la fin. Réponse finale : cinq lignes.

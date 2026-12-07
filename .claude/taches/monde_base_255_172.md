Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`), dans la **voie du large** (tuiles de 9 toutes en mer ; ETDEL, 22/11/2026). Lis d'abord les règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md`. Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_large`, branche `chantier/manche_large` (3a4cab7 : tuile 9/255/173 et son raccord ; monde b015474d5fd6). Rangs `[maitres]` de ta voie : 50 à 59 ; le 50 est pris, le tien est le **51**. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts de mesure : sous-dossier `large\` de ton scratchpad.

À lire ensuite, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` : `monde_base_255_173.md` et `monde_raccord_255_173.md` (ta tuile précédente, au sud de celle-ci, ton modèle), `monde_base_256_173.md`, `monde_outils_tuile.md`. Ensuite `docs/30_monde.md` § 7.5.2 et § 7.12.

## Règle d'ETDEL (21/11/2026)
Les fonds suivent la recette et les règles : fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.

## Ne pas toucher
La session « monde » fusionne 3a4cab7 dans `chantier/3D` pendant ta tâche et copie de ta copie : `maitres\base_large_havre\mnt_maitre.tif`, `build\derives\base_large_havre`, `build\apercus\base_large_havre`, `build\enc\ENC_ROOT\XX3LHAVR.000`. Ne les modifie ni ne les régénère ; s'il faut le faire, arrête-toi et dis-le.

## 0. Point de départ
Vérifie la version de `build/monde` (b015474d5fd6), l'arbre propre et la présence des MNT de base. Pas besoin de rejouer recette ni preuve : le raccord vient de les juger sur les mêmes octets.

## 1. Tuile 9/255/172, en base seule, toute en mer
La tuile va de 0,703125° O à 0° et de 50,2893393° N à sa borne Nord (vers 50,7365° N ; bornes exactes par `outils/monde_3d/pyramide.bornes(9, 255, 172)`) : le large au sud de la côte du Sussex (Selsey Bill à Brighton), sans terre (côte la plus proche à 4,0 km, 50,757° N 0,750° O, mesure de la tâche précédente : confirme-la).
- **Couverture** : aucune fenêtre ne couvre la tuile. Une fenêtre bornée sur la tuile entière : `base_large_sussex`, rang **51**, cellule **XX3LSUSX** éd. 1, code de zone à quatre lettres non encore pris (§ 7.3.7). Son côté Sud reprend les sommets du côté Nord de `base_large_havre` (sommets communs, aucune jonction en T inutile). Transformateur exact, `[mentions]` complètes.
- **Fonds** : eaux anglaises au nord de la tuile. Dis quel jeu couvre chaque partie (HOMONIM, EMODnet ou autre). Si HOMONIM ne couvre pas tout, prends EMODnet (CC-BY 4.0, déjà au registre pour d'autres extraits) : extrait WCS sans compte, nouveau jeu au registre en fin de fichier, sous-dossier propre, après avoir vérifié qu'il n'est pas déjà au disque. Ramène-le au niveau moyen comme le font les extraits existants. Aucune terre anglaise n'entre dans la tuile : si la mesure en trouve, arrête-toi et dis-le (la tuile irait alors à une autre voie).
- **Tuiles de 11** : aucune attendue. Dis-le après mesure (distance à la côte, mêmes critères que 11/1029/694).
- **Mailles sans source** : aucune ne doit rester ; sinon dis d'où elles viendront.
- **Cellules** : XX3LHAVR et les autres ne changent que pour une raison dite.
- **Monde** : lignes de ta voie seulement dans `config/monde.toml` (rang 51, fenêtre en fin de liste `base`, `[255, 172]` dans `tuiles_9`, commentaires datés « voie du large »). Ensuite :
  1. `grilles --controle` (relance-le s'il s'arrête sur « fonds_25 change ») ;
  2. `monde --tuile 9/255/172 --controle` ;
  3. `donnees_moteur --monde --controle`, `paquet --monde --controle`, `recette --monde`, preuve, `monde --controle` ;
  4. `paquet --monde --controle` de nouveau, à la même version.

  Attendu : deux passes aux mêmes octets, recette CONFORME, preuve passée.
- **Vues** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_255_172\`, deux au plus : la tuile vue de haut, la cellule neuve relue avec ses voisines.

N'écris que dans ta copie, ton scratchpad, `Monde\sources\telechargements\` et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus (d'autres voies travaillent dans `chantiers\manche_nord`, `manche_sud`, `manche_ext_nord`, `manche_ext_sud` et `3D`). Ne touche ni à `outils/monde_socle/maree_*.py`, ni à `docs/`, ni au suivi.

**Commit** sur `chantier/manche_large` :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — tuile 9/255/172 » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf ; aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_255_172.md`, 20 lignes au plus, dans cet ordre : point de départ ; fenêtre, couverture, fonds par jeu et cellule ; téléchargements ; tuiles de 11 ; mailles sans source ; outils communs, fichier par fichier ; monde, recette, preuve ; ce que Fable devra regarder au raccord ; le commit. Termine par les références. Réponse finale : cinq lignes.

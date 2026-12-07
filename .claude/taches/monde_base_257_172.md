Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`), dans la **voie du large** (tuiles de 9 toutes en mer ; ETDEL, 22/11/2026). Lis d'abord les règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md`. Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_large`, branche `chantier/manche_large` (5342e6e : tuiles 9/255/173 et 9/255/172 et leurs raccords ; monde 3045ee1eb73d). Rangs de ta voie : 50 à 59 ; 50 et 51 sont pris, le tien est le **52**. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts de mesure : sous-dossier `large\` de ton scratchpad.

À lire ensuite, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` : `monde_base_255_172.md` et `monde_raccord_255_172.md` (ta tuile précédente, même rangée, ton modèle), `monde_base_257_173.md` (`base_large_dieppe`, au sud de ta tuile), `monde_outils_tuile.md`. Ensuite `docs/30_monde.md` § 7.5.2 et § 7.12.

## Règle d'ETDEL (21/11/2026)
Les fonds suivent la recette et les règles : fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.

## Ne pas toucher
La session « monde » fusionne 5342e6e dans `chantier/3D` pendant ta tâche et copie de ta copie : `maitres\base_large_sussex\mnt_maitre.tif`, `build\derives\base_large_sussex`, `build\apercus\base_large_sussex`, `build\enc\ENC_ROOT\XX3LSUSX.000` (et ceux de `base_large_havre`). Ne les modifie ni ne les régénère ; s'il faut le faire, arrête-toi et dis-le.

## 0. Point de départ
Vérifie la version de `build/monde` (3045ee1eb73d), l'arbre propre et la présence des MNT de base. Recette et preuve : déjà jugées sur ces octets, ne les rejoue pas.

## 1. Tuile 9/257/172, en base seule, toute en mer
La tuile va de 0,703125° E à 1,40625° E et de 50,2893393° N à 50,7364552° N : le large entre la baie de Somme et Dungeness, sans terre (côtes à 9,4 km, France, et 15,0 km, Angleterre, mesure de la tâche 9/255/173 : confirme-la).
- **Couverture** : aucune fenêtre ne couvre la tuile. Une fenêtre bornée sur toute la tuile : `base_large_berck`, rang **52**, cellule **XX3LBERK** éd. 1, code de zone à quatre lettres non encore pris (§ 7.3.7). Ne prends pas la fiche pilote `base_large_somme` (jamais produite, elle déborde des tuiles du monde) ; ne réutilise pas son nom.
- **Bords** : Sud = côté Nord de `base_large_dieppe` (50,2893393° N, reprends ses sommets) ; Nord = 50,7364552° N, arrondi vers le Nord sur la grille S-57 comme `base_large_sussex` ; Ouest = 0,703125° E (9/256/172, voie nord, pas encore faite) ; Est = 1,40625° E (9/258/172, voie des extrémités, copie `chantiers\manche_ext_nord`). Avant de poser le côté Est, regarde si une fenêtre de 9/258/172 est commitée sur `chantier/manche_ext_nord` (`git log chantier/manche_ext_nord`) : si oui, reprends ses sommets du méridien de 1,40625° E ; sinon, pose le méridien droit (deux sommets), et dis-le. Transformateur exact, `[mentions]` complètes.
- **Fonds** : dis quel jeu couvre chaque partie (HOMONIM NM, ou EMODnet `emodnet_bathymetrie_pas_de_calais` déjà au disque, ou autre). Un téléchargement n'est permis que sans compte, licence ouverte, au registre en fin de fichier, sous-dossier propre, après avoir vérifié qu'il n'est pas déjà au disque. Aucune terre ne doit entrer dans la tuile : si la mesure en trouve, arrête-toi et dis-le.
- **ZH unique** : le raccord de 9/255/172 a montré qu'un fond au-dessus du ZH unique du monde (−4,79 m) fait naître un `terrain.glb` sur une tuile d'eau (`monde.py` l. 409, outil commun, à ne pas changer). Dis si ta tuile en a et où.
- **Tuiles de 11** : aucune attendue. Dis-le après mesure.
- **Mailles sans source** : aucune ne doit rester ; sinon dis d'où elles viendront.
- **Cellules** : XX3LDIEP et les autres ne changent que pour une raison dite.
- **Monde** : lignes de ta voie seulement dans `config/monde.toml` (rang 52, fenêtre en fin de liste `base`, `[257, 172]` dans `tuiles_9`, commentaires datés « voie du large »). Ensuite :
  1. `grilles --controle` (relance-le s'il s'arrête sur « fonds_25 change ») ;
  2. `monde --tuile 9/257/172 --controle` ;
  3. `donnees_moteur --monde --controle`, `paquet --monde --controle`, `recette --monde`, preuve, `monde --controle` ;
  4. `paquet --monde --controle` de nouveau, à la même version.

  Attendu : deux passes aux mêmes octets, recette CONFORME, preuve passée.
- **Vues** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_base_257_172\`, deux au plus : la tuile vue de haut, la cellule neuve relue avec ses voisines.

N'écris que dans ta copie, ton scratchpad, `Monde\sources\telechargements\` et le dossier des vues. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus (d'autres voies travaillent dans `chantiers\manche_nord`, `manche_sud`, `manche_ext_nord`, `manche_ext_sud` et `3D`). Ne touche ni à `outils/monde_socle/maree_*.py`, ni à `docs/`, ni au suivi.

**Commit** sur `chantier/manche_large` :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — tuile 9/257/172 » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf ; aucun MNT de base dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_257_172.md`, 20 lignes au plus, dans cet ordre : point de départ ; fenêtre, bords, fonds par jeu et cellule ; téléchargements ; ZH unique ; tuiles de 11 ; mailles sans source ; outils communs, fichier par fichier ; monde, recette, preuve ; ce que Fable devra regarder au raccord ; le commit. Termine par les références. Réponse finale : cinq lignes.

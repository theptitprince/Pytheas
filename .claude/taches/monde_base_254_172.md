<!-- ETDEL © 2026 — tâche monde_base_254_172 (voie ouest de la côte anglaise, 26/11/2026) -->
**Règles de travail (ETDEL, 24/11/2026, pour tous les agents)** : le plus petit changement complet ; réemploi de l'existant avant tout code neuf ; rien d'ajouté qui n'est pas demandé ; toute part de cette tâche que le besoin ne justifie pas, conteste-la avant de la faire. Quand une règle ou une décision d'ETDEL couvre le cas, applique-la telle qu'elle est écrite, même si une source locale suggère plus fin ; l'écart au réel se dit au compte rendu comme écart connu et accepté, sans exception codée ni question. Seules une contradiction entre deux règles ou une impossibilité physique se signalent. Le compte rendu finit par ce qui n'a pas été fait ou vérifié.

Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`), dans la **voie ouest de la côte anglaise** (ETDEL, 25/11/2026 : base seule, niveaux 9 et 11, cellules en édition 1, aucune zone fine, aucun port au détail). Lis d'abord les règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` ; elles s'appliquent telles quelles. Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_ouest`, branche `chantier/manche_angl_ouest`, avancée sur `chantier/3D` à **e2965bf** (monde **a63594a5cd0b**) ; `build\` et les MNT de base y sont recopiés. Rang : **61**. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts de mesure : sous-dossier `angl_ouest\` de ton scratchpad.

À lire ensuite, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\` et `journal\` :
- `monde_sources_254_172.md` (journal) : l'inventaire de cette tuile, ses mesures et le classement des ports ; tu t'en sers, tu ne le refais pas ;
- `monde_base_256_172` et `monde_raccord_256_172` (tâches et journaux) : Beachy Head, le **modèle de terre anglaise** à suivre (Overpass par `lire_overpass`, relief OS Terrain 50 par `relief_odn`, ODN vers NM, comblement, ZH du lieu) ;
- `monde_base_254_173` et `monde_raccord_254_173` (`base_large_wight`, au sud) ;
- `monde_base_253_173` et `monde_raccord_253_173` (la tuile précédente de la voie) ;
- `monde_outils_tuile.md` ;
- `docs/30_monde.md` § 7.3.4, § 7.4.1, § 7.4.2, § 7.4.4, § 7.5.2, § 7.6.4, § 7.10.5, § 7.12, questions 45 et 59 ;
- **Écarts (§ 7.10.5)** : chaque écart du compte rendu est rangé dans sa classe (A à F) avec son chiffre. Un écart hors classe, par exemple un côté non sûr ou un port coupé de la mer à la BM, **arrête la chaîne**. Tu le remontes alors dans ton compte rendu, sans retouche ;
- l'historique git de `outils/monde_socle/base_terre.py` et `base_fonds.py` depuis bf59821 : la fusion de l'estuaire a changé des outils communs.

## Règle d'ETDEL (21/11/2026)
Les fonds suivent la recette et les règles : fonds du relevé de la carte (§ 7.4.2, § 7.6.4), mesures seulement là où la carte ne dit rien, à défaut une cote `# ESTIME` dite.

## 0. Point de départ
`paquet --monde --controle` seul (`python -m outils.monde_s57.paquet --monde --controle`) : attendu disque = manifeste, version **a63594a5cd0b**. Sinon arrête-toi et dis-le.

## 1. Tuile 9/254/172, en base seule
Bornes (`pyramide.bornes(9, 254, 172)`) : 1,40625° O à 0,703125° O, 50,2893° N à 50,7364° N. Terre : Wight du sud et de l'est (297 km²), la pointe de Selsey Bill (2,8 km²), coupées par le bord Nord (inventaire).
- **Fenêtre** : une seule, sur toute la tuile, comme `base_beachy_head` : `base_wight`, zone **BWIG**, cellule **XX3WIGHT** en édition 1, rang 61. Ces codes sont accordés avec la voie est ; s'ils sont pris quand tu les écris, prends les secours BWGT et WIGHE et dis-le. Transformateur exact, `[mentions]` complètes (dont « Contains OS data © Crown copyright and database right 2026 » et la mention EMODnet).
- **Bords** (la seconde fenêtre sur un bord reprend exactement les sommets de la première) :
  - Sud : tous les sommets du côté Nord de `base_large_wight` (lis-les dans `[emprise].contour` de sa fiche) ;
  - Est (méridien 0,703125° O) : les sommets du côté Ouest de `base_large_sussex`, tels qu'ils sont dans sa fiche ;
  - Ouest (1,40625° O, face à 9/253/172) et Nord (borne portée sur la grille 1e-7°, arrondie vers le Nord, face à 9/254/171) : tu les fixes ; méridiens à deux sommets, parallèles aux multiples de 0,5' de longitude. Écris-les au compte rendu.
  - Le coin en T de `base_large_hurd` sur le bord Sud-Ouest : dis s'il tombe sur un sommet.
- **Terre** : trait OSM de l'extrait Overpass `solent_sussex` (`lire_overpass`), relevé à la PM95 du lieu. Relief OS Terrain 50, les 9 dalles de l'inventaire (`relief_odn`). ODN vers NM : par la **liste `nm_odn` unique de la côte anglaise** (§ 7.4.4, 26/11/2026), partagée par les voies, sans méthode propre à la tuile. Tu y ajoutes les marégraphes proches de Wight dont le niveau moyen est publié en ODN, avec la source citée et `# ESTIME`. Les fenêtres déjà faites gardent leurs octets : prouve-le sur `base_beachy_head`. Si aucun niveau moyen en ODN n'est publié près de Wight, dis-le et laisse la liste telle quelle. Le calcul de l'inventaire (zéro des cartes NTSLF moins ZH du monde : −0,05 à +0,02 m) ne sert que de recoupement, à dire au compte rendu.
- **Fonds** : MNT de façade HOMONIM NM ; en secours de la frange sans valeur (1 109 pixels), `sources\telechargements\emodnet_bathymetrie_wight\emodnet_wight.tif`, déjà téléchargé (3 670 432 octets, SHA-256 2fbf2edfe6d1be649226cf6229925bc35bc639cb16dca28552c982e270ccab34), selon la règle de a7a68d1 (pixel au-dessus de la PM95 non lu). **Avant d'écrire sa ligne au registre** (fin de fichier) et sa ligne dans `TABLE` de `telecharger.py`, lis la mention de licence et d'attribution du service EMODnet et cite-la. Dis quel jeu couvre chaque partie et ce qui reste comblé. Carte du SHOM : seule `France1-12`, sous `CARTE_NIVEAU_MIN`, aucun relevé.
- **ZH du lieu** (question 59, `monde.py` non touché) : dis ce qui passe au-dessus du ZH unique du monde (−4,79 m NM) et entre au `terrain.glb`, comme au journal de Beachy.
- **Eau, § 7.5.2** : le classement de l'inventaire est accordé. Fishbourne est simulé sans détail de port, puisque la demande est la base seule. Ryde, Bembridge et Ventnor restent en décor. Il n'y a pas de `[[plans_eau]]`. Écris-le dans `[eau.classement]` de la fiche, comme les fiches existantes.
- **Tuiles de 11** : celles qui portent de la côte, et elles seules. Dis la distance à la côte de chacune des seize.
- **Mailles sans source** : aucune ne doit rester.
- **Cellules** : les cellules existantes gardent leurs octets, sauf raison dite. Dis lesquelles changent et pourquoi : `terrain.glb` des voisines par bord ou par coin, catalogue, mentions.
- **Outils communs** : seulement aux conditions des règles des voies, avec toutes les autres fenêtres refaites aux mêmes octets. Dis chaque changement, fichier par fichier.
- **Monde**, dans `config/monde.toml`, les lignes de ta voie seulement :
  - `base_wight = 61` juste après `base_large_hurd = 60` ;
  - la fenêtre en fin de la liste `base` ;
  - `[254, 172]` dans `tuiles_9`, triée par x dans la rangée y172 ;
  - les tuiles de 11 retenues ;
  - les commentaires datés « voie ouest (Angleterre), 26/11/2026 ».
- **Chaîne** :
  1. `grilles --controle`, une seconde fois s'il s'arrête sur « fonds_25 change » ;
  2. `monde --tuile 9/254/172 --tuile 11/…/… --controle` ;
  3. `donnees_moteur --monde --controle` ;
  4. `paquet --monde --controle` ;
  5. `recette --monde` ;
  6. preuve ;
  7. `monde --controle` ;
  8. `paquet --monde --controle` de nouveau, à la même version.
  
  Attendu : deux passes aux mêmes octets, recette CONFORME, preuve 27/27. Lance en arrière-plan ce qui dure plus de 10 min, par un script à garde `if __name__ == "__main__":`.
- **Vues** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_tuiles\` (préfixe `9_254_172_`), trois au plus : la tuile vue de haut avec ses voisines, Wight (relief et côte), la cellule neuve relue avec XX3LWIGH et XX3LSUSX.

**Plage de calme** : si l'orchestrateur te dit de suspendre, arrête-toi à la fin de l'étape en cours, sans rien lancer de neuf. N'écris que dans ta copie, ton scratchpad et le dossier des vues ; ne télécharge rien (tout est sur le disque). N'arrête que tes propres processus. Ne touche ni à `outils/monde_socle/maree_*.py`, ni à `docs/`, ni au suivi.

**Commit** sur `chantier/manche_angl_ouest`, après les contrôles :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — tuile 9/254/172 » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ;
- en-tête ETDEL sur tout fichier neuf ; aucun MNT de base ni donnée tierce dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_254_172.md`, 25 lignes au plus, dans cet ordre :
1. point de départ ;
2. fenêtre, codes, bords (sommets des bords Ouest et Nord) ;
3. terre, relief et ODN ;
4. fonds par jeu, avec la licence EMODnet lue ;
5. ZH du lieu ;
6. eau ;
7. tuiles de 11 ;
8. mailles sans source ;
9. outils communs ;
10. fichiers du monde changés et pourquoi ;
11. monde, recette, preuve ;
12. ce que Fable devra regarder au raccord ;
13. le commit ;
14. ce qui n'a pas été fait ou vérifié.

Termine par les références. Réponse finale : cinq lignes.

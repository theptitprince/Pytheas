<!-- ETDEL © 2026 — tâche fusion_monde (agent monde), 07/12/2026 -->
# fusion_monde : fusionner les branches du monde et rendre le monde conforme

## Contexte
- Dépôt unique `D:\CLAUDE_CODE\_SIMU`. La production du monde est `Pytheas\monde_production` (ancien `chantiers\fusion_seine`, tête 0bd736e, monde E version 0fc43c5735c4, recette CONFORME 0/540, preuve 27/27). Le monde distribué et versionné est `Pytheas\monde\manche`.
- Décision d'ETDEL du 07/12/2026 : **toutes les branches en attente sont fusionnées, et tu fais ce qu'il faut pour que tout soit conforme.** Il ne garde que le monde récent : plus de zones à l'ancien découpage `le_havre` et `port_2000` côté Pytheas (les maîtres `le_havre` et `port_2000` restent, ils composent `manche`).
- Tu travailles dans le chantier `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_monde`, branche `chantier/fusion_monde`, dans `Pytheas\monde_production`. `build\` et les MNT de base y sont copiés. Tu y commites ; l'orchestrateur fusionnera dans `main` et distribuera.
- **Sources** : depuis un chantier, poser `SIMU_SOURCES=D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU\sources_monde` à chaque commande (la racine calculée tombe à côté). Corriger `outils\chemins.py` pour qu'un chantier (`.git` est un fichier) trouve le dossier de sauvegarde sans la variable.
- À lire : `docs\30_monde.md` (procédure, questions ouvertes, dont 64), `.claude\taches\journal\depot_unique_monde.md` (état après le déménagement), `.claude\taches\journal\r64.md`, `.claude\taches\reprise_E_02_12.md`, `.claude\taches\recette_monde_final.md`.

## À faire
1. **Fusions**, une par une, avec `git merge --no-ff -X subtree=Pytheas/monde_production monde/chantier/<nom>` :
   - `quai_c` (côté eau d'une face de quai pris comme le serveur) : sans conflit à blanc.
   - `covr` (remède de M_COVR Douvres/Opale, essai non conclu) : sans conflit ; le conclure ou dire pourquoi il ne passe pas.
   - `seine_aval` (22 commits : maître refait, bâti, église de Quillebeuf) : conflits dans `outils/monde_s57/terre.py` et `sources/registre.csv`. Ses corrections en attente sont à finir. **Le gel du maître reste à ETDEL** : préparer ce qu'il doit regarder, ne pas geler à sa place.
   - `manche_angl_ouest_253` (Poole) : conflits dans `config/monde.toml`, `telecharger.py`, `registre.csv` et **trois MNT de maîtres fins** (`le_havre`, `port_2000`, `seine_estuaire`), plus `havre_bassins` modifié. Le dernier commit de cette branche (« travail en cours non relu, déposé tel quel ») contient ces quatre MNT : **ce sont les versions de `main` qui font foi** pour les maîtres fins ; ne reprendre de ce commit que `config/zones/base_poole.toml`, après l'avoir relu.
   - `manche_angl_ouest_253_171` (Lymington, Southampton, couture de la Test) : sans conflit à blanc.
2. **Poole** : la règle des isobathes de 0beb335 (dans un carré gardé par la seule eau de la carte, un niveau ne passe que si le MNT l'atteint sous un nœud) rouvre 9 mailles du fil (Holes Bay, Christchurch). Trouver le remède qui tient la règle 64 partout, sans cas particulier pour un lieu (règle d'ETDEL : les règles s'appliquent à la lettre partout ; l'écart à la réalité se note). S'il touche les isobathes d'autres cellules, le mesurer et le dire.
3. **Dettes relevées au déménagement** :
   - retirer la comparaison à l'ancien découpage (`donnees_moteur.controler_monde`, `paquet._controler_racine`) : ces zones n'existent plus ;
   - inscrire au registre les 6 dossiers de `telechargements` qui ont leur `source.toml` ; pour `emodnet_bathymetrie_poole` et `ign_rge_alti_rouen_25m`, retrouver l'origine (journaux, fiches, scripts) ou le dire ;
   - porter dans `deriver` le contrôle de la recette sur les points d'isobathe au demi-pas (relevé le 02/12) ;
   - classes de la table des octets pour balisage, banque, `maree/*.json`, ouvrages et flottants ;
   - Tancarville, avant-port Sud (630 150 / 470 795) : sondeur 3,92 m sous le ZH contre carte 0–2 m ; expliquer et corriger.
4. **Chaîne entière** puis **recette du monde** et **preuve** (défauts injectés), jusqu'à CONFORME. Deux calculs lourds au plus en même temps. Chaque chaîne conforme : copie figée de `build\monde` avant la suivante.
5. Dire à la fin : version du monde, cellules qui changent d'édition face à 0fc43c5735c4, table des octets, ce qu'ETDEL doit regarder (OpenCPN, aspect 3D, gels).

## Règles
- Un maître par lieu, tout le reste dérivé par script, jamais de retouche d'une sortie. Rien d'inventé : source citée, mesure d'ETDEL, ou `# ESTIME`. Aucun repli sur échec d'un contrôle : on corrige la cause.
- Tu peux déléguer à des sous-agents (monde_s57, monde_3d, monde_recette, monde_socle) ; deux agents ne travaillent jamais sur les mêmes fichiers.
- Téléchargements autorisés s'ils sont rangés dans `sources_monde\telechargements` et inscrits au registre ; aucune inscription, aucun compte, aucun fichier téléchargé exécuté.
- Commits sous l'identité `theptitprince <36377563+theptitprince@users.noreply.github.com>` (variables `GIT_AUTHOR_*` et `GIT_COMMITTER_*` à chaque commande), **sans aucune mention de l'outil ni co-auteur**. Rien n'est poussé. Pas de `git stash`.
- Ne rien écrire hors du chantier, sauf les sources rangées et les captures (`_SIMU\captures\<sujet>`). Ne pas toucher `D:\CLAUDE_CODE\_SIMU\Pytheas\monde\manche` (l'orchestrateur distribue), ni `docs\`, ni `CLAUDE.md` : proposer le texte au rapport. Jamais `python` nu.
- Si un processus est à tuer et que tes permissions le refusent, le dire, ne pas contourner.

## Rapport
`.claude\taches\journal\fusion_monde.md` (dans le chantier, commité), tenu à jour à chaque étape : fusions et choix, remèdes, résultats chiffrés de la chaîne, de la recette et de la preuve, ce qui n'est pas vérifié, questions pour ETDEL avec leur réponse par défaut. Terminé par une liste de références.

ETDEL © 2026 — tâche : la vue 3D lit la mer d'un monde (abri et teinte), miroir Phileas du format « mer » (24/11/2026)

**Règle (ponytail ultra, ETDEL)** : le plus petit changement complet ; réemploi de l'existant avant tout code neuf ; rien d'ajouté qui ne soit demandé ; toute part de la demande que le besoin ne justifie pas est contestée avant d'être faite ; le compte rendu finit par ce qui n'a pas été fait ou vérifié.
**Règle (ETDEL)** : une règle ou une décision qui couvre le cas s'applique telle qu'elle est écrite, sans cas particulier codé ; un écart au réel se note comme écart connu.

## Contexte
Sur un monde en tuiles (`manche`), le message « zone » n'a pas de terres : la vue 3D dessine la mer du large partout, bassins compris, et la teinte des fonds vient d'une grille au pas de 5 120 m. Décision d'ETDEL : le serveur fournit un masque terre-mer (voie B). Il est fait côté Pytheas sur `chantier/abri_mer` (2eb664c, 51133e5) ; format validé par l'orchestrateur général : lis `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\pytheas_abri_mer.md` (en tête : format exact, et lignes Phileas à toucher) et `chantiers\abri_mer\PROTOCOLE_RESEAU.md`.

## Copie
`D:\CLAUDE_CODE\_SIMU\chantiers\pyramide_phileas`, branche `chantier/pyramide` (= main d91d9c7). Serveur pour l'essai : code de `D:\CLAUDE_CODE\_SIMU\chantiers\abri_mer` en lecture seule (`PYTHONPATH` sur cette copie, sans `-I`, vérifie `pytheas.__file__`), monde `chantiers\abri_mer\monde\manche`. Ports 47340/47341. Essais serveur : `--enregistrements` vers ton scratchpad ; pour un rejeu, nomme la session, jamais `derniere`. N'écris jamais dans `Pytheas\`, `Phileas\`, `chantiers\abri_mer`.

## À faire
1. Miroir du protocole : `reseau/protocole.gd` (rôle `mer`, préfixe `carte/mer/`), `reseau/client_pytheas.gd` (rôle voulu, aiguillage, préfixe), exemples `zone_mer.json`, `fichier_mer.json`, `invalides/zone_mer_sans_sha256.json` lus des deux côtés ; `verifier_protocole` de Phileas vert (les essais Python de comparaison des constantes sont dans la copie Pytheas : fais-les tourner en pointant sur ta copie Phileas si possible, sinon dis-le).
2. Vue 3D : demander seulement les pièces autour du navire (rayon à justifier par ce que `abri.gd` et le shader utilisent : fetch ±40° et abri local sur 3 km) ; en tirer le masque de terre d'`abri.gd` (terre = code 0 ; une maille d'eau dont la cote est au-dessus du niveau de la marée du moment compte comme terre pour le fetch) et la texture des fonds du shader (`vagues.gdshaderinc`), **même loi de teinte qu'aujourd'hui, seulement plus fine**. Actif seulement si le paquet annonce le rôle `mer` : anciennes zones et `essai` inchangés.
3. **Règle 4 (on joue le vrai)** : ces cotes ne servent qu'à dessiner la mer vue par les fenêtres ; aucun instrument, aucune carte, aucun texte de cabine ne les lit ni ne les montre. Écris-le en commentaire là où Phileas les charge.
4. **Règle 2** : aucune physique côté Phileas ; l'abri est un rendu.

## Preuves
- Captures vue 3D au Havre (avant-port, bassin de l'Eure, Port 2000) avec vent de 25 nœuds d'Ouest : avant (mer du large) et après (abri), dans `D:\CLAUDE_CODE\_SIMU\captures\abri_mer\`, planche en tête ; et une au large où rien ne doit changer.
- Chargement de la vue avec et sans les pièces (temps, mémoire) ; transfert des pièces par le réseau (cache vide).
- Anciennes zones / `essai` : aucun changement.

## Commit
Sur `chantier/pyramide` de la copie Phileas : identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message en français ; aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf. Pas de push.

## Rapport
`.claude\taches\journal\phileas_abri_mer.md`, 35 lignes au plus ; références à la fin ; finit par ce qui n'a pas été fait ou vérifié.

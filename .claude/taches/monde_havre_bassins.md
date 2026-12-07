Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

**Ponytail ultra** (consigne d'ETDEL, 18/11/2026, rappelée le 23/11/2026) :
- fais le plus petit changement complet ;
- réemploie l'existant avant tout code neuf ;
- n'ajoute rien qui n'est pas demandé ;
- conteste, avant de le faire, ce que le besoin ne justifie pas dans la demande ;
- finis le compte rendu par ce qui n'a pas été fait ou vérifié.

Tu es l'agent `monde_s57` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`). Tu fais le **maître neuf des bassins à flot du Havre**, jointif à `port_2000`, au rang 101. C'est la décision de la question 65 de `docs/30_monde.md` (orchestrateur général, par délégation d'ETDEL, 24/11/2026). Lis-la d'abord : elle remplace la première version de cette tâche, qui visait le maître `le_havre`.

Copie : `D:\CLAUDE_CODE\_SIMU\chantiers\havre_bassins`, branche `chantier/havre_bassins`.
- Elle est coupée de `chantier/3D` au commit 494a3ca, avec 72576dc, la correction des isobathes de la question 64.
- Les commits ef5e2fa et dcb5357 sont faits : inventaire, classement, plans d'eau et portes, en fiches seulement. Ils sont gardés.
- `build\` et les 27 MNT de maître sont copiés. Ne lis rien dans `chantiers\3D`.

Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts : sous-dossier `bassins\` de ton scratchpad.

## À lire d'abord
- `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`.
- Ton journal précédent : `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_havre_bassins.md`. Tu le réécris à la fin.
- `docs/30_monde.md` :
  - § 7.3, « Règle générale » et « Lecture du plan à l'étape 4 » ;
  - § 7.4.2, § 7.5.2 (règles de zone fine, classement, barrière invisible), § 7.6.4, § 7.6.6, § 7.8.1 (gels) ;
  - questions 34, 52, 53, 56, 64 et 65.
- `docs/10_physique.md` § 5.8 (plans d'eau, écluses, porte à deux poses).
- La recette de `port_2000`, ton modèle d'un maître jointif : sa fiche `config/zones/port_2000.toml`, et les commits d204e60 et 7149c69 dans `git log`. Ensuite les journaux `monde_contours_bassins.md` et `monde_contours_bassins_2.md` de `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\`.

## Ce qui est à faire
1. **Zone neuve** : fiche `config/zones/<nom>.toml` et maître `maitres/<nom>/`.
   - Nom, code et nom de cellule à ton choix, selon la convention en place. Exemples existants : `port_2000`, code PDM, XX5P2000 ; `le_havre`, LHV, XX5LEHAV.
   - Rang 101 dans `[maitres]` de `config/monde.toml`, après 81 ; les lignes des autres ne se touchent pas.
   - Cellule de bande 5 seulement, sauf si la chaîne en exige une autre : dis-le.
   - Les identifiants `LHV-PLANS-*` et `LHV-PORTE-*` passent au code neuf. Les tables `[bassins.*]`, `[[plans_eau]]` et `[[portes]]` de `le_havre.toml` passent dans la fiche neuve, et `le_havre.toml` revient à son état de 494a3ca.
2. **Contour** : un seul anneau, jointif à `port_2000` par une limite commune exacte, aux sommets de `port_2000`. C'est la règle 1 du § 7.5.2 et la méthode de l'édition 4 :
   - bande de terre de 35 m au plus, jamais au-delà de la mi-distance avec un autre bassin ;
   - sommets placés par script, avec leur motif dans la fiche ;
   - aucun recouvrement avec `port_2000`, `le_havre` ni `seine_estuaire` ;
   - la limite commune dite et chiffrée.

   Le canal de Tancarville n'entre pas : son contour reste au niveau 13 de la zone. Le plan d'eau s'y prolonge jusqu'à l'écluse de Tancarville (question 65) : dis comment la fiche le porte, sans maître du canal.
3. **Fonds** (§ 7.3, accordé par la question 65) : prolonge le relevé RasterMarine sur les bassins.
   - Service et visionneuse : `https://services.esrifrance.fr/arcgis/rest/services/SHOM/France_RasterMarine/MapServer`, au niveau 10, 1 m/px, emprise notée. Utilise le navigateur de l'application (outils `mcp__Claude_Browser__*`). Aucun compte ni jeton : si la page en demande un, arrête-toi. Si tu n'as pas ces outils, arrête-toi aussi et rends la liste des vues à prendre (emprises) : l'orchestrateur les fera prendre.
   - Vues rangées dans `D:\CLAUDE_CODE\_SIMU\captures\monde_havre_bassins\rastermarine\`, assemblées par `carte_shom`. Rien n'est versionné hors de Monde, rien n'est diffusé.
   - Lecture selon « Lecture du plan à l'étape 4 » : sondes d'abord, cote draguée entre elles, chenal parcourable contrôlé par profil.
   - Bassin aux Pétroles, en décor : à plat à sa cote de la carte, sinon 2,0 m `# ESTIME`.
4. **Quais et ouvrages** de commerce, au détail du maître (règle 4 du § 7.5.2), comme à `port_2000`. Bassin aux Pétroles : sa barrière invisible, déjà dans la fiche, en WGS84. LiDAR HD de l'IGN pour la cote des quais (accord permanent d'ETDEL), au registre ; aucun autre téléchargement.
5. **Plans d'eau et portes**, au format des fiches faites :
   - clé `zone`, régime, `relie`, portes avec `segment`, `entre` et `mats` ;
   - cote unique PM − 0,50 m pour tous, sans champ propre ;
   - ce qui est dans le maître neuf se refait dans sa couche `plans_eau`.

   Pour `port_2000`, la scission de PDM-PLANS-0001 est faite dans la fiche, mais sa couche `plans_eau`, gelée, diffère :
   - dis si le squelette doit la refaire et ce que cela change à ses cellules et à son gel, chiffré ;
   - ne rouvre aucun de ses gels sans le dire ;
   - si une cellule de `port_2000` change, arrête-toi avant le commit et dis-le.
6. **Chaîne du maître neuf** : squelette, terre, fonds, navigation, dérivés, exporteur, aperçu, `releve_carte --cellule`.
   - Deux passes aux mêmes octets.
   - Carte jamais plus profonde que le MNT.
   - Raccords à 0,0 m² avec `port_2000`.
   - `le_havre` et `port_2000` aux mêmes octets, sauf ce que le point 5 aura dit.
   - Gel 1 posé selon le § 7.8.1, au repère `<zone>-gel-1`, à faire valider par ETDEL.
7. **Monde** : les tuiles de 15 des bassins, déjà listées dans `config/monde.toml`, deviennent écrites. N'ajoute qu'une tuile nécessaire, avec sa raison. Ensuite :
   1. `pyramide --monde --controle` ;
   2. `grilles --controle`, deux fois si la première s'arrête sur « fonds_25 change » ;
   3. `monde --controle` ;
   4. `donnees_moteur --monde --controle` ;
   5. `paquet --monde --controle` ;
   6. `recette --monde` ;
   7. `preuve --monde` ;
   8. `paquet --monde --controle`, à la même version.

   Attendu : recette CONFORME, preuve passée, disque = manifeste. Dis ce que deviennent les marches au contour au niveau 15 (question 34).
8. **Pour ETDEL**, à préparer sans le valider, en tête du compte rendu :
   - la relecture de la cellule neuve dans OpenCPN, au gel 1 ;
   - la liste des bassins avec leur classement.

## Règles
- Règles à la lettre (ETDEL, 23/11/2026) : quand une règle ou une décision couvre le cas, applique-la telle qu'elle est écrite. L'écart au réel se note comme écart connu, sans exception codée. Ne signale que la contradiction entre deux règles ou l'impossibilité physique.
- Rien d'inventé ; toute cote a sa source ou un `# ESTIME` avec sa méthode. Un maître par lieu, tout dérivé par script, jamais de retouche d'une sortie.
- Google Earth : regarder seulement.
- Outils communs (`outils/monde_s57/*`, `grilles.py`, `monde.py`…) : un changement n'est permis que s'il est nécessaire et s'il laisse les autres zones et fenêtres aux mêmes octets. Prouve-le, fichier par fichier. Ne touche jamais à `outils/monde_socle/maree_*.py`.
- Ne touche ni aux fenêtres de base, ni à Antifer, ni à `seine_estuaire`, ni à `docs/`, ni aux gels existants.
- N'écris que dans ta copie, ton scratchpad, `Monde\sources\telechargements\` (LiDAR HD seul) et `D:\CLAUDE_CODE\_SIMU\captures\monde_havre_bassins\`. Hors des vues RasterMarine, quatre vues au plus, dont les fonds de la darse de l'Océan et la limite commune avec `port_2000`.
- Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus.
- Si tu manques de place, arrête-toi entre deux étapes et écris l'état exact dans le journal.

**Commits** sur `chantier/havre_bassins`, un par étape cohérente (zone et contour, fonds, maître et cellule, monde) :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — bassins à flot du Havre : » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf ; aucun MNT ni vue de carte dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_havre_bassins.md`, réécrit, 25 lignes au plus, dans cet ordre :
- ce qui attend ETDEL ;
- zone, nom, code et cellule ;
- contour et limite commune ;
- fonds ;
- quais ;
- plans d'eau et portes, avec la correspondance de PDM-PLANS-0001 et l'état de la couche de `port_2000` ;
- cellule et gel ;
- outils communs ;
- monde, recette, preuve ;
- marches au contour ;
- commits ;
- ce qui n'a pas été fait ou vérifié.

Termine par les références. Réponse finale : cinq lignes.

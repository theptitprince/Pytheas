<!-- ETDEL © 2026 — tâche monde_recoupe_78fcd81 (voie ouest de la côte anglaise, 27/11/2026) -->
**Règles de travail (ETDEL, 24/11/2026)** : le plus petit changement complet ; rien d'ajouté qui n'est pas demandé. Le compte rendu finit par ce qui n'a pas été fait ou vérifié.

Tu tournes sans personne pour te répondre : ne pose aucune question et note tes choix.

Tu es l'agent `monde_socle` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`) de la **voie ouest de la côte anglaise**. Règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md`.

Ta tâche : recouper les deux branches de la voie sur **chantier/3D 78fcd81**. Ce commit porte la question 59, `base_tuile`, `octets.py`, la date fixe des `.gpkg` et le rabattement de `sans_doublons`.
- **Pas de chaîne du monde**, pas de MNT refait : le seuil à la maille de `base_fonds` (voie est) et l'extrait EMODnet commun anglais ne sont pas encore là.
- `build\` est déjà recopié dans les deux copies (monde d1f88e72cac4, celui de 78fcd81, sans Wight ni Poole). N'y relance pas `robocopy`.

Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts : scratchpad, sous-dossier `angl_ouest\`. Travaille dans une copie après l'autre, jamais dans les deux à la fois.

## A. `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_ouest` (branche `chantier/manche_angl_ouest`, 775406c, Wight)
1. `git merge 78fcd81`. Résous les conflits en gardant chantier/3D, plus les seuls ajouts de la voie ouest : `base_wight`, rang 61, `voisinage`, les lignes EMODnet et Geofabrik de Wight. Ne touche ni à `config/zones/base.toml` ni à `base_hastings.toml`. `essai_chenaux` et `essai_derives` doivent passer.
2. **Medina jusqu'à Newport** (décision de l'orchestrateur général du 27/11/2026, règle d'ETDEL du 26/11 appliquée telle quelle) :
   - Lis d'abord `base_fonds.fonds_chenaux` et dis si une `profondeur` négative donne bien z = min(z, ZH du lieu − profondeur), donc ZH + 1,6 pour −1,6. **Si non, n'écris rien et dis-le.**
   - Si oui, ajoute à `config/zones/base_wight.toml` un `[[fonds.chenaux]]` de la Folly Inn au quai de Newport :
     - cote publiée « Newport dries 1.6 m » (IoW Council), `profondeur = -1.6`, source et zéro cités tels qu'ils sont dits ;
     - axe sur l'eau OSM de la Medina (`relation/4091032`), `# ESTIME` ;
     - largeur `# ESTIME`, au plus celle du lit.
   - Ne refais pas le MNT.
3. `python -m outils.monde_s57.paquet --monde --controle` : dis la version et l'état. La version diffère de d1f88e72cac4 par les mentions de `base_wight`, comme la fois précédente : dis exactement ce qui diffère.
4. Commit : « Monde, travail en cours vers 0.29.0 — tuile 9/254/172 : recoupe sur chantier/3D 78fcd81 ; fiche : Medina jusqu'à Newport au fond publié (MNT à refaire) ».

## B. `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_ouest_253` (branche `chantier/manche_angl_ouest_253`, 91dfe2e, Poole)
1. `git merge 78fcd81`, résolu de même. Les ajouts de la voie ouest y comprennent `base_poole`, rang 62, et la ligne `emodnet_bathymetrie_poole`. `essai_chenaux` et `essai_derives` doivent passer.
2. `derives --zone base_poole` : le contrôle du groupe 1 doit passer. Dis ce que deviennent les deux trous (50,66308° N 1,56031° O et 50,71212° N 1,57084° O). Le gpkg invalide qui était dans `build\derives\base_poole\` a disparu avec la recopie : dis-le s'il est toujours là.
3. Commit : « Monde, travail en cours vers 0.29.0 — tuile 9/253/172 : recoupe sur chantier/3D 78fcd81 (rabattement de sans_doublons) ; dérivés de base_poole valides ».

Commits : identité theptitprince par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*`), aucune mention de l'outil, aucune ligne Co-Authored-By. N'arrête que tes propres processus ; n'écris que dans ces deux copies, ton scratchpad et le journal.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_recoupe_78fcd81.md`, 15 lignes au plus :
1. conflits et résolution, copie par copie ;
2. Medina : lecture de `fonds_chenaux` et ce qui est écrit ;
3. état du paquet ;
4. dérivés de Poole ;
5. SHA des deux commits ;
6. ce qui n'a pas été fait ou vérifié.

Références à la fin. Réponse finale : cinq lignes.

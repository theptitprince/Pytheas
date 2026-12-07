Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`, puis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, dans `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` les § 7.6.1, 7.6.4, 7.8.1 (étape 4 et « Gels ») et la ligne « Estuaire de la Seine » de l'« À faire » 0.29.0, et la fin du journal `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_seine.md` (arrêt du 15/11/2026 au soir). Tu travailles pour l'orchestrateur du monde sur la copie `D:\CLAUDE_CODE\_SIMU\chantiers\seine` (dépôt Monde, branche `chantier/seine`, HEAD = 49aa222, repère `seine_estuaire-gel-1`).

## But : dire dans quel état est le maître de l'estuaire, sans rien y changer
L'étape 4 (fonds) de `seine_estuaire` a été arrêtée en plein travail le 15/11/2026 : `releve_carte` tué à 19 h 51, `fonds` jamais lancé. Restent non commités : `config/zones/seine_estuaire.toml` (+4 139 lignes), `maitres/seine_estuaire/maitre.gpkg` (942 080 → 1 982 464 octets, peut-être à moitié écrit), `maitres/seine_estuaire/mnt_maitre.tif` (nouveau, 8 414 137 octets, 19 h 51), deux lignes de `sources/registre.csv`, des aperçus dans `build/apercus/seine_estuaire/`. L'orchestrateur doit savoir si ce travail se reprend ou se refait.

**Tu ne modifies rien** dans `chantiers\seine` ni ailleurs : aucun outil de la chaîne lancé (`releve_carte`, `fonds`, `derives`…), aucun commit, aucun `git checkout`, aucun `git stash`, aucun téléchargement. **N'ouvre jamais le maître en place** : copie d'abord `maitre.gpkg` et `mnt_maitre.tif` dans ton dossier de travail `C:\Users\Etienne\AppData\Local\Temp\claude\5c1cbbfa39c7d54f\80d9780f-0290-4dc7-af6b-9d7d2d21d1f9\scratchpad\seine_etat\` et ne lis que ces copies ; le maître du gel 1 s'obtient par `git show seine_estuaire-gel-1:maitres/seine_estuaire/maitre.gpkg > <ton dossier>\maitre_gel1.gpkg`. Python et lecture des maîtres : comme les outils de `outils/monde_s57/` (lis `gabarit.py` pour le schéma).

## À rendre
1. **Intégrité du maître** (copie) : `PRAGMA integrity_check` et `PRAGMA quick_check` de SQLite, présence d'un journal ou d'un WAL à côté de l'original (liste du dossier), chaque couche relue en entier par `pyogrio`, géométries valides, tables et champs face au gabarit (`outils/monde_s57/gabarit.py`).
2. **Face au gel 1** : couche par couche, objets ajoutés, retirés, modifiés (nombre, et pour le squelette le tracé comparé à 1 cm comme `fonds.meme_trace`) ; le squelette gelé est-il intact ? Les tables du relevé (`carte_tranches`, `carte_isobathes`, `carte_chenaux`, `carte_sondes`) : nombre d'objets, surface par tranche, emprise couverte face au contour du maître ; la table `ids` cohérente avec les objets.
3. **Le relevé est-il complet ?** D'après la fiche (`[fonds.carte]` : vues, secteurs, sondes, étendues draguées), dis ce qui est au maître et ce qui manque ; signes d'une écriture interrompue (table vide alors que la fiche l'annonce, secteur sans tranche, eau du patch sans tranche : surface en hectares).
4. **Le MNT** (copie) : lisible en entier, dimensions, pas, emprise, part de mailles sans valeur, bornes des cotes ; date face à celle du maître ; vient-il d'un `fonds` lancé avant l'arrêt ou d'un essai antérieur (aperçus de 18 h 01 et 19 h 51) ?
5. **La fiche** : résumé des 4 139 lignes ajoutées (tables, nombre de vues, de secteurs, de sondes, de retouches), TOML valide, valeurs sans source ni `# ESTIME` ni `# lu sur la carte` relevées ; les deux lignes du registre et si les dossiers qu'elles nomment existent dans `Monde\sources`.
6. **Verdict** : reprendre tel quel (rejouer `releve_carte` puis `fonds` sur ce maître), ou repartir du gel 1 en gardant la fiche, ou tout refaire ; ce que chaque voie garde et perd.

## Règles
- Chaque constat vient d'une commande citée ou d'un fichier cité avec sa ligne. Ce que tu n'as pas vérifié est dit « non vérifié ».
- Tu ne juges pas la lecture de la carte du SHOM (elle sera relue à part) : seulement l'état des fichiers.

## Compte rendu
Un seul fichier, `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_seine_etat_maitre.md`, 100 lignes au plus : les six points, le verdict en tête, ce qui est douteux, puis les références (documents utilisés, documents utiles). Ta réponse finale : huit lignes au plus.

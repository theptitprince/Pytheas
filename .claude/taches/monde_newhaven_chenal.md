Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` de la **voie de la côte anglaise est**. Lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` et `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` (Ponytail ultra compris). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_est`, branche `chantier/manche_angl_est` (porte la clé `[[fonds.chenaux]]`, commit a171241, et la correction de `derives.sans_doublons` de la voie ouest, fusionnée avant ton lancement : un sommet doublon de moins sur XX3HASTI à 50,8051° N 0,5165° E, attendu). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`.

À lire : journaux `journal\monde_base_256_171.md` et `journal\monde_raccord_256_171.md` (Newhaven fermé à la BM), `docs/30_monde.md` § 7.10.5 (classes F et G), `outils/monde_socle/base_fonds.py` (`fonds_chenaux`) et `essai_chenaux.py`.

## Décision d'ETDEL (26/11/2026)
« impose au fond la profondeur publiée le long du chenal balisé ». En base, un port ou chenal classé simulé que le fond mesuré ferme à la BM reçoit la profondeur publiée le long du chenal balisé jusqu'au poste ; tracé et largeur `# ESTIME` dits ; jamais plus profond que le publié ; ni quai ni ouvrage. Une base plus profonde que la carte est admise (classe G), listée.

## À faire : Newhaven, XX3HASTI édition 2
- Fiche `config/zones/base_hastings.toml` seule : un ou plusieurs `[[fonds.chenaux]]` de l'entrée au bout de North Quay, axe sur le chenal balisé (OSM, bouées et alignements), largeur `# ESTIME` dite, profondeurs de la Pub 191 (2022) § 7.15 citées : chenal d'accès, ferries, East Quay 4,5 à 5 m, North Quay 2,1 m (lis la valeur exacte du chenal ; un tronçon par profondeur).
- MNT et maître de `base_hastings` refaits (deux passes aux mêmes octets) ; cellule XX3HASTI à l'**édition 2** (date du jour), deux exports aux mêmes octets ; « monde » fixe l'édition définitive à la fusion, ne t'y tiens pas.
- Contrôle : le poste relié à la mer à la BM (classe F à zéro écart) ; couture avec XX3BEACH inchangée (mer égale au bit, isobathes à 0,00 m) ; bords Ouest et Est inchangés ; aucune autre fenêtre changée.
- Pas de chaîne du monde : l'orchestrateur la lance avec celle de 9/257/171, après la fusion de la question 59. Arrête-toi après la cellule et le contrôle.

N'écris que dans ta copie et ton scratchpad (sous-dossier `angl_est\newhaven\`). N'arrête que tes propres processus. Ne touche ni à `base_fonds.py`, ni à `docs/`, ni à `outils/monde_socle/maree_*.py`, ni à la fiche `base_douvres`.

**Commit** sur `chantier/manche_angl_est`, contrôle passé : identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message « Monde, travail en cours vers 0.29.0 — Newhaven : chenal balisé à la profondeur publiée (XX3HASTI éd. 2, § 7.10.5) » ; aucune mention de l'outil, aucune ligne Co-Authored-By ; ni MNT ni donnée tierce ; ne commite que tes fichiers (fiche, maître de base_hastings).

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_newhaven_chenal.md`, 10 lignes au plus : tronçons (axe, largeur, profondeur, source), effet (mailles approfondies, poste relié à la BM), couture, cellule, commit, ce qui n'a pas été fait ou vérifié ; puis les références. Réponse finale : cinq lignes.

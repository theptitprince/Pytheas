<!-- ETDEL © 2026 — tâche : consignes, README et journal des versions mis à jour après les fusions du 22/11/2026 -->
# Documents mis à jour après les fusions du 22/11/2026

Tu es un agent de rédaction (lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, surtout règles 9 et 12, « Ce qui ne part jamais sur GitHub » et conventions). Personne pour te répondre : décide et note tes choix. **Écris seulement ce qui est fait et dans `main`** ; rien d'inventé, chaque fait vient d'un journal cité ci-dessous ou du code de `main`.

**Fusionné dans `main` le 22/11/2026** (Pytheas 6952d6d, Phileas ef7b880) : pyramide (monde `manche`, marée d'un monde), instructeur, configurateur, deux_temps, conning, consoles, feux_jour, chalutier (Pytheas et Phileas), plages aux coins (par pyramide). Branche Phileas `chantier/penche` (2582bc6, homme penché borné) prête, fusion en cours chez l'orchestrateur général : à écrire aussi. Ce que fait chacune : `.claude\taches\passation_fusions.md`, `.claude\taches\orchestrateur_defauts.md` § 2, et les journaux `.claude\taches\journal\` : `instructeur_*`, `configurateur_radar_ecdis.md`, `deux_temps_constructeur.md`, `deux_temps_releve.md`, `deux_temps_validation.md`, `feux_jour_*`, `conning_u_eau_verite.md`, `conning_fleche_marche_arriere.md`, `conning_pas_regime.md`, `chalutier_*`, `consoles_dossier_essai.md`, `plages_coins.md`, `penche_degagement.md`.

## 1. Consignes (`D:\CLAUDE_CODE\_SIMU\docs\`, hors git ; copie de sauvegarde déjà faite)
Mets à jour, sans historique (les consignes disent l'état, pas le récit), en gardant le style et la numérotation :
- `docs/10_physique.md` : § 5.4 (loi des deux-temps d'après WinGD), § 5.13 (essai E4-17 ; écarts KVLCC2 18,2 L et 5,0 lancements), question ouverte 8 vidée de ce qui est fait ; « À faire » 0.30.0 : retirer ce qui est fait ; quatre-temps : reste bloqué, lecture de la courbe MaK en cours (journal `mak_courbe_charge.md`).
- `docs/recherches/rtflex_manoeuvre.md` l. 39-40 : d'après le journal `deux_temps_constructeur.md`.
- `docs/50_postes.md` : § 9.3 (statut « à quai » ; feux éteints le jour), § 10.2 (un seul poste instructeur, le second attend ; pas de clé), § 11.2 (homme penché borné à 0,25 m du modèle, ESTIME), § 11.11 (configurateur : radar et ECDIS hors de la liste des contenus), question 19 vidée de ce qui est fait ; « À faire » 0.30.0, 0.31.0 et 0.32.0 : retirer ce qui est fait.
- `docs/40_navires.md` : question 8 (penché) close par la décision d'ETDEL « borner le penché » ; Coraggio avant : yeux debout à 0,247 m du modèle, sous 0,25 m, penché nul, fiche à reprendre (question à garder, défaut : ainsi).
- `docs/00_cadre.md` : « À faire » 0.30.0, retirer ce qui est fait.

## 2. README fr et en, `CHANGELOG.md` (dépôt Pytheas)
Copie de travail, **la seule du dépôt où tu écris** : `D:\CLAUDE_CODE\_SIMU\chantiers\docs_fusion` (branche `chantier/docs_fusion`, depuis `main` 6952d6d). README : retirer la clé du poste instructeur, décrire ce qui est livré (sans annoncer de version : `__version__` reste 0.27.0, travail en cours vers 0.28.0, comme aujourd'hui). `CHANGELOG.md` : entrée « en cours » complétée des fusions ci-dessus, dans le style des entrées existantes. Aucun nom de l'outil de développement ni prénom de l'utilisateur ; en-têtes ETDEL gardés. Aucun commit, pas de `git stash`, aucun téléchargement. N'écris dans aucune autre copie ni dans `Pytheas`, `Phileas`, `_SIMU_ESSAI`.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\docs_apres_fusions.md`, 15 lignes au plus : fichiers et paragraphes touchés, ce que tu n'as pas pu sourcer, références en fin. Réponse finale : quatre lignes au plus.

## Références
Utilisés : `.claude\taches\passation_fusions.md` ; journaux cités. Utiles : `docs/90_organisation.md` § 14.

Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md` ; consigne : `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md`, § 7.3.4, § 7.6.5, § 7.8.1 étapes 6 et 7 et paragraphe « Gels », § 7.11.4 (journal des écarts), question 63). Tu travailles pour l'orchestrateur d'Antifer, dans la copie `D:\CLAUDE_CODE\_SIMU\chantiers\antifer` (dépôt Monde, branche `chantier/antifer`, tête `010b77c`). Lis d'abord ton journal `.claude\taches\journal\monde_antifer_feux_alignement.md` : il donne les valeurs, les sources et la correction préparée. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8` ; jamais `python` ni `py` nus ; scripts dans `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\585efc35-1b0d-4d18-ba87-2923ceaec773\scratchpad\antifer\gel3\`. N'arrête que tes processus. Aucun commit, aucun repère : l'orchestrateur les pose après validation.

## Décision
Le gel 3 est rouvert pour ce seul point (décision de l'orchestrateur général, qui tient les décisions d'ETDEL par sa délégation confirmée, 23/11/2026). Un foyer ne peut pas être au-dessus de sa tour, et le sommet mesuré au LiDAR HD prime sur la valeur publiée. Les trois sources (carte du SHOM, SHOM Balisage maritime, Pub 114) donnent une même valeur, 135 et 113 m, qui ne tient sur la tour dans aucune lecture. Retenu, `# ESTIME` : foyer au centre de la vitre de lampe du modèle de la tour, 0,5 m sous le sommet, soit 128,12 m NM (ANT-LIGHTS-0029, postérieur) et 109,82 m NM (ANT-LIGHTS-0030, antérieur). `HEIGHT` = 124,88 et 106,58 m (foyer − PM95 d'Antifer, 3,24).

## À faire
1. **Fiche** `config/zones/antifer.toml` : `[navigation.propositions."ANT-LIGHTS-0029"]` et `."ANT-LIGHTS-0030"` avec `HEIGHT`, sur le modèle de `LHV-LIGHTS-0032` du Havre. Le motif dit, en une phrase : valeur publiée (SHOM 135 / 113 m, Pub 114 n° 8727.1 et 8727) au-dessus du sommet de la tour mesuré au LiDAR HD ; foyer à mi-lanterne du modèle, `# ESTIME` ; question 63. Corrige aussi la cible de vue `navigation_alignement` et son commentaire (l. 1095-1099). Rien d'autre dans la fiche.
2. **Journal des écarts** (§ 7.11.4) : une entrée par feu (valeur publiée, valeur retenue, mesures, méthode), là où la procédure les range pour Antifer. Cherche où le Havre range les siens.
3. **Rejeu, dans l'ordre** : `navigation --ecraser`, `terre --ecraser`, `fonds`, `derives`, `exporteur` (deux passes aux mêmes octets), `releve_carte antifer --cellule`, `apercu`.
   - Contrôles : gels 1 et 2 inchangés.
   - La navigation inchangée depuis `antifer-gel-3`, hors les deux `HEIGHT` (et leurs champs `ecart`) ; dis comment l'outil le juge, et ce qui lui manque s'il ne sait pas l'admettre.
   - La terre inchangée depuis `antifer-gel-4`, hors ce qui découle des deux feux.
   - Le maître seul change : deux lignes de `LIGHTS_P`.
4. **Recette sur la zone, sans assouplissement** : le contrôle des foyers sous le sommet de leur modèle doit passer sans entrée dans `FOYERS_ADMIS`. Lance le contrôle qui le juge sur la zone (`recette --zone antifer` s'il existe, sinon dis comment tu l'as jugé). Ne refais pas le monde : l'orchestrateur le refait après.
5. **Vue** : une vue des deux tours, avec leur foyer avant et après, sur le profil du LiDAR HD ou dans le style des planches de l'étape 7, dans `D:\CLAUDE_CODE\_SIMU\captures\antifer\gel3\`.

## Compte rendu
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_antifer_gel3_feux.md` :
- diff de la fiche ;
- empreintes du maître et des cellules, avant et après ;
- sorties réelles des contrôles ;
- les écarts consignés ;
- la vue ;
- puis la liste des références (documents utilisés, puis documents utiles).

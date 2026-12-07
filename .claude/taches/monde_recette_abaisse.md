Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_recette` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_recette.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`. Lis le compte rendu `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_toits_pointes.md`, section « Reprise » comprise, puis l'en-tête de `outils/monde_3d/bati.py` : le contrat `abaisse` et `PENTE_MAX`.

## Décision de l'orchestrateur
Le maître porte la mesure du faîtage (`HEIGHT`). La construction 3D borne la pente des toits à 60° ; quand il le faut, elle abaisse le faîtage construit, et l'inscrit bâtiment par bâtiment (`extras.abaisse` du nœud `corps` : `{id_monde: {"m": a, "motif": "pente bornée à 60°"}}`).

## But
1. Dans `outils/monde_recette/recette.py`, le contrôle du faîtage (vers les lignes 685 à 725) admet un bâtiment construit plus bas que son `HEIGHT` + PM95 **seulement** s'il est inscrit dans `abaisse`, avec ce motif, et que l'écart égale `m` à la tolérance près. Tout autre écart reste une anomalie. Ajoute aussi un contrôle : aucun pan de toit au-delà de `PENTE_MAX` (0,1° près), dans les `.glb` de bâti.
2. Dans `outils/monde_recette/preuve.py`, ajoute deux défauts que la recette doit attraper :
   - un faîtage abaissé sans inscription ;
   - une inscription dont le `m` est faux.
3. **Contrôles** : la recette et la preuve passent sur une sortie de `monde --tuile` faite dans ton scratchpad, avec le code d'aujourd'hui, sur 15/16393/11185, 15/16397/11187 et 13/4097/2795 (voir comment l'agent `monde_3d` a fait, `--sortie`). Ne lance pas la production complète, et ne touche pas `build/monde/`.

**Fichiers** : `outils/monde_recette/` seulement. Un agent `monde_s57` modifie en même temps `outils/monde_s57/` et les maîtres : n'y touche pas. Aucun commit. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_recette_abaisse.md`, 8 lignes au plus. Réponse finale : trois lignes.

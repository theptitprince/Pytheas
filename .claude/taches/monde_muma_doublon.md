Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`. Lis les comptes rendus `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_muma_ensm_maitre.md`, `monde_ensm_port_2000.md` et `monde_p2000_bati_10477.md`.

## Constat d'ETDEL (18/11/2026, essai) : « le MuMa semble fusionné avec l'ancien bâtiment »
Cause, vérifiée par l'orchestrateur : le maître de port_2000 porte aussi les quatre bâtiments de la BD TOPO du MuMa : PDM-BUISGL-0163 (BATIMENT0000000239663944), -0169 (…239663953), -2146 (…239668593) et -2147 (…239668594). Tant que le Havre les portait, le monde les écartait comme doublons. Le Havre les exclut maintenant pour le modèle du MuMa, donc ceux de port_2000 sont construits sous le modèle.

## But
Exclus ces quatre bâtiments par `[terre.bati.exclus]` de `config/zones/port_2000.toml`, même motif que le Havre (« déjà dans le modèle muma_le_havre, objet LHV-BUISGL-8591 du maître du Havre »). Puis l'outil du bâti, et la chaîne de port_2000 jusqu'à `XX5P2000` et `XX4P2APP` en édition 4. Fais une seconde passe de `derives` et `exporteur` : les cellules doivent sortir aux mêmes octets. Cherche aussi, entre les deux maîtres, tout autre bâtiment de la BD TOPO qu'un maître exclut pour un modèle et que l'autre maître porte encore. Pour l'ENSM, LHV-BUISGL-8442 et PDM-BUISGL-15518 sont déjà exclus ; vérifie-le. Traite chaque cas trouvé de la même façon.

**Contrôles** : la chaîne en code 0. La comparaison table par table avec l'état d'avant (`C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\2019d350-6900-4e98-bde0-12f06637eeaa\scratchpad\cmp.py`) ne doit montrer que ces bâtiments sortis. Sauvegarde le maître avant d'écrire.

**Fichiers** : la fiche et le maître de port_2000, et ceux du Havre seulement s'il y a un cas inverse ; sorties de ces maîtres sous `build/`. Ne lance ni `grilles`, ni `monde`, ni `paquet`, ni la recette. Aucun commit. Un agent `monde_recette` modifie en même temps `outils/monde_recette/` : n'y touche pas. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_muma_doublon.md`, 10 lignes au plus. Réponse finale : quatre lignes, avec les md5 des cellules.

Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`. Lis `docs/30_monde.md` : § 7.5.3, § 7.8.4 (contrat du monde), la question 36 et le point « Port d'une ville » du § 7.5.2. Lis aussi le compte rendu `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_bati_enrichi_prototype.md` : l'étape `--bati-enrichi` de `bati.py`, `bati_enrichi.py` et `monde.py` est déjà dans l'arbre, non commitée.

## Décisions
ETDEL, 18/11/2026 : « pas besoin de me montrer, tu enchaînes tout le chantier d'urbanisme ». L'orchestrateur a retenu ta proposition de contrat : un seul `.glb` de bâti par tuile, en trois nœuds `corps`, `detail` et `simple`, avec des distances de vue réglées par Phileas ; index et anneaux inchangés. Pour la bande de 300 m à 1 km, ETDEL attend bien moins de détail : la forme du toit tirée du LiDAR, la teinte et le matériau par style, les étages et fenêtres en simples bandes, sans débords, balcons ni rez-de-chaussée dessiné.

## But
1. **Le contrat dans Monde.** Pour chaque tuile, le bâti collé en trois nœuds :
   - `detail` : l'enrichissement d'aujourd'hui, rez-de-chaussée, corniche et débords, pour les bâtiments vus de l'eau à moins de 300 m ;
   - `corps` : le bâti d'aujourd'hui, avec le toit tiré du LiDAR pour tous les bâtiments vus de l'eau jusqu'à 1 km (la bande de 300 m à 1 km comprise) ;
   - `simple` : une version allégée pour le lointain (boîte et toit, sans fenêtres modelées), si cela réduit vraiment le coût. Sinon, dis-le et ne le fais pas.

   Écris dans l'en-tête du fichier et dans `monde.json` ou l'index le nom des nœuds et la distance proposée pour chacun (`# ESTIME`, avec sa raison : taille d'une fenêtre à l'écran). L'enrichissement devient le défaut de la production. Les bâtiments « vus de l'eau » se tirent par script, d'après l'étude de visibilité (`monde_front_de_mer_etude.md`, scripts dans `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\2019d350-6900-4e98-bde0-12f06637eeaa\scratchpad\fdm\`). Porte ce script dans l'outil, sous `outils/monde_3d/`, pour qu'il se refasse à chaque production. Corrige au passage les douteux du prototype : toit-terrasse qui reçoit deux pans, vitrine sur une maison, petits triangles au contour.
2. **Contrôles de `monde.py`** mis à ce contrat : chaque bâtiment une fois dans `corps`, et ses nœuds `detail` et `simple` sur la même emprise. Mets à jour la recette (`outils/monde_recette/`) pour qu'elle lise les trois nœuds, et la preuve si un défaut s'y rapporte.
3. **Contrôles** : `monde --tuile` sur quelques tuiles du Havre et de Port 2000, avec deux passes aux mêmes octets, une sortie de tuile dans ton scratchpad et non dans `build/monde/`. Donne le coût en triangles, octets et temps de lecture pour tout le monde, extrapolé. Fais des planches de trois bâtiments de la bande de 300 m à 1 km dans `D:\CLAUDE_CODE\_SIMU\captures\monde_bati_enrichi\`.

**Fichiers** : `outils/monde_3d/` (sauf `generer.py` et `banque_remarquables_neufs.py`, travaillés par d'autres) et `outils/monde_recette/`. Ne touche pas `outils/monde_s57/` ni les fiches ni les maîtres : un agent y fait entrer l'urbanisme visible du Havre, Sainte-Adresse comprise ; ton bâti devra en tenir compte à la production. Ne lance pas la production complète. Aucun commit. Phileas est changé par un autre agent, d'après ce que tu écris dans l'en-tête : sois précis. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. N'ouvre aucune fenêtre. Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_bati_niveaux.md`, 20 lignes au plus : le contrat exact (nœuds, distances, où c'est écrit), lignes changées, contrôles, coûts, douteux. Réponse finale : six lignes au plus.

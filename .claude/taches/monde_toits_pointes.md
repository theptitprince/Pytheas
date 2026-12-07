Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (commit 8cf437b, monde produit `build/monde/`, version 930221bf845e). Lis les comptes rendus `monde_bati_niveaux.md`, `monde_bati_enrichi_prototype.md` et `monde_lidar_sainte_adresse.md` dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\`.

## Constat d'ETDEL (19/11/2026)
Image de la vue passerelle, au Havre : `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\2019d350-6900-4e98-bde0-12f06637eeaa\images\3.png`, à regarder. Au premier plan, un bâtiment porte deux immenses pointes triangulaires, plus hautes que le bâtiment lui-même. ETDEL : « ça ne correspond pas… Tu as pris des ombres pour des bâtiments ? »

## But
1. **Retrouve ce bâtiment.** L'arrière-plan aide : la côte de Sainte-Adresse en pente, une tour à fenêtres à droite. Donne son id, sa position WGS84, son emprise BD TOPO, son égout, son faîtage, et le MNS et le MNT du LiDAR HD sous son emprise.
2. **Trouve la cause et réponds à ETDEL** : un toit à pans tiré de pics du MNS (arbre, antenne, grue, mât) ? Une emprise étroite ou découpée ? Le retrait de l'emprise ? Une emprise qui ne correspond à rien (ombre, objet disparu) ? Compare l'emprise à la BD ORTHO et au MNS.
3. **Compte tous les toits du même défaut** dans les deux maîtres, par une règle mesurable : pente, hauteur du toit au regard de la largeur de l'emprise, faîtage au-dessus du 95e centile du MNS sous l'emprise… Fais une planche de dix exemples dans `D:\CLAUDE_CODE\_SIMU\captures\monde_toits_pointes\`.
4. **Corrige à la cause**, dans `bati.py` ou `bati_enrichi.py`. Le faîtage est pris sur le MNS robuste (centile, `# ESTIME` avec sa raison). Une pente au-delà d'une borne réaliste passe à un toit plat ou à pans bas. Ne touche pas aux maîtres. Si c'est l'emprise elle-même qui est fausse, dis-le et propose une exclusion par la fiche, sans l'écrire.
5. **Contrôles** : `monde --tuile` sur les tuiles touchées, sortie dans ton scratchpad et non dans `build/monde/`, deux passes aux mêmes octets. Avant et après en planche ; plus aucun cas à la règle du point 3 ; nombre de bâtiments changés.

**Fichiers** : `outils/monde_3d/bati.py` et `bati_enrichi.py` seulement. Ne lance pas la production complète. Aucun commit. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. N'ouvre aucune fenêtre. Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_toits_pointes.md`, 12 lignes au plus. Réponse finale : cinq lignes au plus, la cause d'abord.

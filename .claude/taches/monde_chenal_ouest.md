Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`, puis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, dans `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` les § 7.4.2 (cartes du SHOM : consultation, relevé), 7.5.2 (règles d'une zone fine) et le découpage validé le 17/11/2026 dans l'« À faire » 0.29.0, et le point 1 de l'étude `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_pas.md` (« à l'ouest, non vérifiable »). Tu travailles pour l'orchestrateur du monde.

## But : où finit, à l'ouest, le chenal d'accès dragué du Havre, et la zone l'englobe-t-elle ?
Le fond dragué `LHV-DRGARE-0001` du maître `le_havre` touche le contour du maître à x = 600 000 (Lambert Manche) : le chenal continue à l'ouest, hors du maître. Le bord ouest de la zone fine (tuiles de niveau 13 de la colonne x = 4096, bord vers x = 596 516) le coupe peut-être, ce que la règle 1 du § 7.5.2 interdit (« jamais un chenal dragué »). ETDEL a décidé le 17/11/2026 de relever la fin du chenal pour que la zone l'englobe.

**Lecture seule** : aucun dépôt touché, aucun téléchargement, aucun accès au réseau, aucun commit, aucune fenêtre. Tu n'écris que dans `C:\Users\Etienne\AppData\Local\Temp\claude\5c1cbbfa39c7d54f\80d9780f-0290-4dc7-af6b-9d7d2d21d1f9\scratchpad\chenal_ouest\` et ton compte rendu.

## Sources, déjà sur le disque
- Cartes marines du SHOM d'ETDEL (`D:\CLAUDE_CODE\_SIMU\Monde\sources\etdel\cartes_shom`, MBTiles ; l'outil `outils/monde_s57/carte_mbtiles.py` de `chantiers\3D` sait en tirer une image recalée, à lancer vers ton dossier de travail seulement) et les vues déjà assemblées du Havre (`sources/…/carte.tif` cités par la fiche `config/zones/le_havre.toml`, `[fonds.carte]`). Ce que tu y lis est marqué « lu sur la carte », avec la carte et son échelle.
- SHOM Balisage maritime déjà téléchargé (bouées du chenal : LH…), maître `le_havre` (`DRGARE_A`, bouées), base de la baie de Seine (`maitres/base`), MNT de façade.
- Carroyage : `outils/monde_3d/pyramide.py` de `chantiers\3D` (à importer, à ne pas modifier ; Python `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, lancé depuis `chantiers\3D`). Liste des tuiles validée : `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_zone_embouchure.json`.

## À rendre
1. **La fin du chenal** : ses limites (tirets de la carte), sa mention de profondeur, les bouées qui le bordent, de x = 600 000 vers le large jusqu'à son extrémité ; positions en WGS84 (degrés et minutes décimales) et en mètres Lambert Manche ; chaque valeur avec sa source. Si la carte la plus fine ne suffit pas, dis à quelle échelle tu as lu et la marge d'erreur.
2. **Le bord de la zone** : où le bord ouest (et nord-ouest, sud-ouest) des tuiles de niveau 13 passe par rapport au chenal ; le coupe-t-il, sur quelle longueur, à quelle position ? Même question pour le bord entre les niveaux 15 et 13 (les tuiles de 15 s'arrêtent au contour du maître, x = 600 000).
3. **Les tuiles à ajouter** pour que le chenal dragué soit en entier dans la zone au niveau 13 et que le bord de la zone ne passe qu'en pleine eau au-delà de son extrémité (une tuile de 13 de marge au moins) ; anneaux recalculés (`zone_fine` ou la même règle), règle 2 contrôlée ; nombres avant et après ; liste dans `chenal_ouest\tuiles.json`.
4. **À dire à part** : ce que le bord 15/13 implique pour le chenal entre x = 600 000 et son extrémité (fonds dragués tenus au niveau 13, posés à leur cote, § 7.5.1), et si un maître devra un jour couvrir cette partie.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_chenal_ouest.md`, 50 lignes au plus : les quatre points, ce qui est douteux ou non trouvé, les questions pour ETDEL (chacune avec ton défaut), puis les références (documents utilisés, documents utiles). Ta réponse finale : huit lignes au plus.

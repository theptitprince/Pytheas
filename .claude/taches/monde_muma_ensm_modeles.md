Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md`, puis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, dans `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` les § 7.3.3, 7.3.4, 7.8.4 (l'alinéa « Remarquables »), 7.9.1 à 7.9.4 (pas le document entier), l'en-tête de `outils/monde_3d/banque_remarquables.py` (charte, entrée du catalogue, planche), un outil qui dessine des modèles par script (`banque_balisage_blender.py` ou `banque_portuaire.py`) et le compte rendu `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_le_havre_amers_3d.md`. Tu travailles pour l'orchestrateur du monde dans `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (dépôt Monde, branche `chantier/3D`).

**Un autre agent travaille en ce moment dans cette copie** sur `outils/monde_3d/monde.py`, `sol.py`, `decor.py`, `construire_blender.py` et écrit `build/monde/` : n'y touche pas, ne lis pas `build/monde/`. Tu n'écris que des fichiers neufs.

## But : deux remarquables du Havre modélisés de zéro (demande d'ETDEL du 17/11/2026)
Le **MuMa** (musée d'art moderne André Malraux, à l'entrée du port) et l'**ENSM** (École nationale supérieure maritime, quai Frissard). Aucun modèle n'existe dans sa bibliothèque ni dans la banque. ETDEL a décidé qu'ils seront aussi des amers de la carte : ils entreront au maître `le_havre` avec l'édition 4 (autre tâche, plus tard). **Ici : les deux modèles seulement, à faire valider par ETDEL sur planche avant d'entrer dans la banque.**

- **Modélisés par script, de zéro, sans photoplacage** (§ 7.9.3, règle 10 de `CLAUDE.md`) : un outil neuf, `outils/monde_3d/banque_remarquables_neufs.py` (et son `_blender.py` s'il en faut un), qui dessine chaque modèle d'après des cotes écrites dans l'outil, chacune avec sa source. Réemploie ce qui existe (écriture du `.glb`, matériaux, collision, images dessinées, planche) plutôt que de le récrire.
- **Sources des dimensions** (rien d'inventé) : emprise de la BD TOPO (`sources/telechargements/ign_decor_baie_de_seine/bdtopo/batiment/`), volumes et hauteurs du MNS du LiDAR HD (`ign_lidar_hd_le_havre`, `ign_lidar_hd_amers`), disposition des toitures et couleurs mesurées sur la BD ORTHO (`ign_bd_ortho_le_havre`, `ign_decor_baie_de_seine`). L'image aérienne sert à mesurer et à regarder, jamais de texture. Pour l'aspect des façades (étages, vitrages, bardage, paralume du MuMa, étrave de l'ENSM, sculpture « Le Signal » devant le MuMa si le MNS la montre), tu peux regarder des photos publiques sur le web : regarder seulement, rien d'enregistré, rien de décalqué ; pas de capture de Google Earth. Ce qui est dessiné d'après l'aspect regardé est marqué `# ESTIME` avec sa méthode.
- **Téléchargement** : aucun, sauf une fenêtre du LiDAR HD de l'IGN si un des deux bâtiments est hors des fenêtres présentes (accord permanent d'ETDEL), par l'outil existant (`outils/monde_s57/telecharger_lidar`), inscrite au registre ; dis-le dans le compte rendu.
- **Niveau de détail** : celui de la vigie du port (`banque/remarquables/vigie_le_havre.glb` : 432 triangles, 12 matériaux, 11 images dessinées, 108 ko) : volumes simples, couleurs unies, fenêtres et bandeaux dessinés. Des triangles en plus là où la silhouette le demande (formes courbes de l'ENSM), dans le raisonnable : 2 000 triangles et 300 ko par modèle au plus, images dessinées de 512 px au plus ; justifie tout dépassement.
- **Charte** (§ 7.9.3) : 1 unité = 1 m ; origine au sol, au point qui sera celui du maître (prends le centre de l'emprise de la BD TOPO, et donne-le) ; grand axe sur X, façade principale vers −Z, le cap (`x3d_cap`, relèvement vrai) donné à part ; nœud « corps » et collision en boîte « collision-colonly » ; pied comme les remarquables d'aujourd'hui ; noms ASCII : `muma_le_havre`, `ensm_le_havre`.

## Sorties (rien dans `banque/`, ni `banque/catalogue.json`, ni maîtres, ni fiches, ni `build/monde/`)
- `build/banque_neufs/<nom>.glb` ;
- `build/banque_neufs/<nom>.json` : ce qu'il faudra au maître : point d'origine (Lambert Manche au cm, WGS84), cap, cote du pied et du sommet au-dessus du NM (conversion depuis l'IGN69 comme la fiche `le_havre`, `[niveaux]`), `cleabs` des emprises de la BD TOPO que le modèle remplace (le bâti collé ne devra pas les refaire), sources ;
- `build/banque_neufs/catalogue_ajouts.json` : les deux entrées au format du catalogue (§ 7.9.4 ; modèle : celles de `hotel_de_ville_le_havre` ou de `poste_central_le_havre`), provenance « modélisé de zéro par `outils/monde_3d/banque_remarquables_neufs.py` » et ses sources, classe radar ; non fusionnées au catalogue ;
- planches dans `D:\CLAUDE_CODE\_SIMU\captures\monde_muma_ensm\` : par modèle, une vue depuis l'eau à hauteur de passerelle (œil à 20 m, à 500 m environ, champ 75°), une vue de trois quarts, et une vue de dessus superposée à l'emprise de la BD TOPO ; noms parlants.

## Contrôles (dans l'outil, par `assert`)
- emprise au sol du modèle contre celle de la BD TOPO : écart de Hausdorff de 2 m au plus (volumes simplifiés), valeur donnée ;
- sommet du modèle à 0,5 m du sommet mesuré au MNS ; hauteurs des volumes principaux à 1 m de leur mesure, listées ;
- nœuds « corps » et « collision-colonly » présents, triangles, matériaux, images et octets sous les bornes ;
- deux passes : mêmes SHA-256 des `.glb` et des `.json`.

Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis `chantiers\3D` ; Blender : celui de `generer.BLENDER`. Aucun commit. Fichiers temporaires dans ton scratchpad.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_muma_ensm_modeles.md`, 50 lignes au plus : l'outil (fonctions, une ligne chacune), pour chaque modèle ses volumes avec la source de chaque cote, ce qui est `# ESTIME`, la sortie réelle des contrôles, triangles, images et poids, le point, le cap et les cotes pour le maître, le chemin des planches, ce qui est douteux ou non vérifié, puis les références (documents utilisés, documents utiles). Ta réponse finale : dix lignes au plus.

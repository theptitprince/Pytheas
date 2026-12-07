Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`. Lis `docs/30_monde.md` § 7.9.3 (charte) et le point « MuMa et ENSM au Havre » de l'« À faire » 0.29.0. Lis aussi le compte rendu `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_muma_ensm_modeles.md` : c'est la méthode à suivre, MuMa et ENSM modélisés de zéro par `outils/monde_3d/banque_remarquables_neufs.py`. Enfin, lis l'étude `monde_front_de_mer_etude.md` (« Liste courte »).

## Décision d'ETDEL (18/11/2026)
Le front de mer se fait dans l'ordre proposé, et il a dit : « pas besoin de me montrer, tu enchaînes tout le chantier d'urbanisme ». Le deuxième pas est fait de six à huit modèles de la ligne d'horizon, au niveau de détail du MuMa et de l'ENSM.

## But : huit modèles faits de zéro
Tour Horizon 360° (LHV-BUISGL-8504), Docks Vauban (LHV-BUISGL-8138), siège d'Haropa Port (PDM-BUISGL-10439 et 10429), siège CMA CGM (LHV-BUISGL-0014), cathédrale Notre-Dame du Havre, Cloche des Dockers, terminal croisières (LHV-BUISGL-8215 et PDM-BUISGL-10422), usine Siemens Gamesa (PDM-BUISGL-15639 et 15638).

Vérifie d'abord que chacun n'est pas déjà un modèle de la bibliothèque d'ETDEL ou de la banque, ni une pièce d'un groupe, comme l'ancien MuMa dans `perret_front_sud`. Un modèle qui existe déjà est sauté, et tu dis pourquoi.

Méthode, comme pour le MuMa :
- **Emprise** de la BD TOPO, **hauteurs** et toit du LiDAR HD (MNS déjà sur le disque).
- **Aspect** décrit d'après des sources publiques (OSM, Wikipédia, Structurae, documents de l'architecte ou du port), lues et jamais décalquées ; aucun photoplacage ; Google Earth ni capturé ni décalqué.
- **Niveau de détail** de la vigie ; matériaux de la palette de la charte.

Chaque cote a sa source ou `# ESTIME`. Sorties hors de la banque, dans `build/banque_neufs/`, avec la fiche de chacun. Fais une planche par modèle, vue de l'eau à hauteur de passerelle, dans `D:\CLAUDE_CODE\_SIMU\captures\monde_modeles_horizon\`.

**Contrôles** : ceux de l'outil, dont les deux passes aux mêmes octets ; triangles et octets de chacun ; empreinte au sol comparée à l'emprise de la BD TOPO.

**Fichiers** : `outils/monde_3d/banque_remarquables_neufs.py` (ajoute les huit à sa table, sans changer MuMa ni ENSM : leurs sorties restent identiques au bit), `build/banque_neufs/`. Ne les fais pas entrer dans la banque, les maîtres ni les fiches : un autre agent le fera après le chantier en cours sur le maître du Havre. Ne touche ni `bati.py` ni `bati_enrichi.py` (un autre agent), ni `generer.py`. Aucun commit, aucun téléchargement. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. N'ouvre aucune fenêtre sur l'écran d'ETDEL. Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_modeles_horizon.md`, 25 lignes au plus : pour chaque modèle, sources, cotes, triangles et ce qui est estimé ; modèles sautés ; contrôles ; douteux ; références. Réponse finale : huit lignes au plus.

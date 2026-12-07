Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md` ; consigne : `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md`, § 7.8.5 et § 7.12.1). Tu travailles pour l'agent principal de la copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (dépôt Monde, branche `chantier/3D`, tête `2315bcf`, Port 2000 en édition 2).

## But : un diagnostic, sans rien modifier
La session d'orchestration du simulateur a lancé de nuit l'outil `outils/verifier_monde_reseau.gd` de Phileas sur les mondes : il échoue au Havre sur 6 feux « jamais vus allumés » (défaut ancien) et à Port 2000 (édition 1) sur 62 feux sur 63. Un tel nombre sent une cause unique. Trouve laquelle, pour Port 2000 puis pour les 6 du Havre : dans les données du monde (`balisage.json` : séquence, hauteur, portée, secteurs, support, modèle et son nœud « feu »), dans le moteur, ou dans le vérificateur lui-même (durée d'observation, heure, distance, secteur d'où il regarde).

## Ce que tu peux lire et lancer
- Le monde de Port 2000, édition 2 : `D:\CLAUDE_CODE\_SIMU\chantiers\3D\build\godot\` et sa copie `D:\CLAUDE_CODE\_SIMU\chantiers\geo_monde\monde\port_2000\` (version `bbc7db5733d2`) ; celui du Havre : `chantiers\geo_monde\monde\le_havre\`.
- Le serveur, sans fenêtre, depuis `D:\CLAUDE_CODE\_SIMU\chantiers\geo_monde` : `.venv\Scripts\python.exe -m pytheas.serveur --scenario pytheas\banc_essais\scenarios\port_2000_eflexer_maquette.toml --debut <date et heure de nuit, ISO 8601> --duree <s> --port-tcp 0 --port-udp 0 --sans-nmea --sans-journaux` (ports éphémères : d'autres serveurs tournent sur la machine ; la ligne « PRET tcp=… udp=… » donne les ports).
- Le vérificateur, sans fenêtre, depuis `D:\CLAUDE_CODE\_SIMU\chantiers\monde_phileas` : son en-tête donne la commande (`godot --headless --path . --script res://outils/verifier_monde_reseau.gd -- --serveur 127.0.0.1 --port-tcp N --port-udp M --role tout_en_un --navire propre --passerelle --sans-reglages`) ; Godot : `%GODOT_PYTHEAS%`, sinon `godot` du PATH.
- Le code : `outils/monde_3d/donnees_moteur.py` (séquences), `monde_phileas\outils\verifier_monde_reseau.gd`, `monde_phileas\poste\vue3d\decor_balisage.gd`, `geo_monde\pytheas\commun\zone.py`.

## Règles
**Tu ne modifies rien** : ni dépôt, ni fiche, ni maître, ni monde, ni Pytheas, ni Phileas ; aucun commit ; aucun téléchargement ; aucune fenêtre. Tes scripts et sorties vont dans un dossier à toi hors des dépôts, sous `C:\Users\Etienne\AppData\Local\Temp\claude\3148a620a0928fbc\989c07e0-c1d9-479e-9940-accd38c59b95\scratchpad\p2000_feux\`. N'arrête aucun processus des autres sessions. Python de Monde : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`.

## Compte rendu, 30 lignes au plus
La sortie réelle du vérificateur sur Port 2000 (édition 2) et sur Le Havre ; la liste des feux en échec et ce qu'ils ont en commun ; la cause prouvée (avec l'essai qui la prouve : un feu qui passe, un feu qui échoue, la différence) ; à qui revient la correction (Monde, moteur, Phileas, vérificateur) et la plus petite correction possible ; ce qui est douteux. Écris-le aussi dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_port_2000_feux_diagnostic.md`, terminé par ses références (documents utilisés, puis documents utiles). Ne rends la main qu'une fois tes commandes de fond terminées.

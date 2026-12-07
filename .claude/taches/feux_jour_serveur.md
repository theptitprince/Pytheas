<!-- ETDEL © 2026 — tâche : feux éteints le jour, côté serveur (trafic) : allumage soleil sous −6° -->
Tu tournes sans personne pour te répondre : en cas de doute, prends le défaut le plus simple, note-le dans ton compte rendu et continue. Ne commite rien, ne fusionne rien, n'ouvre aucune fenêtre.

Agent : `scenarios` (lis ta définition `_SIMU\.claude\agents\scenarios.md`, `CLAUDE.md`, `docs/00_cadre.md`, `docs/90_organisation.md`, dans `docs/50_postes.md` le § 9.3 et l'« À faire » 0.32.0 « Feux éteints le jour », et l'étude `.claude\taches\journal\feux_jour_etude.md`).

## Décision d'ETDEL (17/11/2026)
Feux du trafic (navigation et éclairage des ponts) allumés seulement soleil sous **−6°** (au lieu de −0°50′), bascule nette, sans hystérésis ; l'allumage par visibilité de moins de 2 milles est gardé ; les feux du navire joué, réglés à la main, ne sont pas concernés. Écart voulu au RIPAM r. 20 b : le dire en commentaire (« décision ETDEL, 17/11/2026 »).

## À faire
Copie de travail : `D:\CLAUDE_CODE\_SIMU\chantiers\feux_jour` (branche `chantier/feux_jour`, partie de `chantier/instructeur` 4916b0a). Tu n'écris que là. Python : `.venv\Scripts\python.exe` de la copie, par `-m` depuis sa racine ; contrôle que `pytheas.__file__` est dans la copie.
1. `pytheas/serveur/feux_navire.py:323` : `HAUTEUR_COUCHER` passe à −6° (source en commentaire : décision ETDEL ; l'ancienne valeur de Meeus n'est plus la règle). L'agent principal t'autorise cette ligne de son fichier. Renomme seulement si le nom devient faux partout ; sinon garde-le (diff le plus court) et corrige le commentaire.
2. Relève **tous** les emplois de ce seuil (`exercice.py:495-506` et autres) et dis ce que chacun commande : feux du trafic, éclairage des ponts, marques de jour du trafic, autre. Si un emploi ne doit pas suivre le nouveau seuil (par exemple quelque chose qui n'est pas un feu), ne le change pas et signale-le.
3. Marques de jour du trafic : entre 0° et −6° le navire porte ses marques et aucun feu ; dis si c'est bien ce que fait le code après le changement.
4. Essais : `tests\` n'est pas suivi par git ; recopie `D:\CLAUDE_CODE\_SIMU\chantiers\instructeur\tests` dans `tests\` de ta copie, mets à jour ou ajoute les cas dans `tests\scenarios\test_feux_trafic.py` (soleil à −3° : éteints ; à −7° : allumés ; à −3° par visibilité de 1 mille : allumés), lance `-m pytest tests\scenarios tests\serveur -m "not lent" -q` et donne le résultat. La suite entière, c'est l'orchestrateur qui la lance.
5. Documents : ne touche pas à `docs\` ; donne-moi la phrase exacte à corriger au § 9.3.

## Compte rendu
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\feux_jour_serveur.md`, court : emplois relevés (fichier:ligne), ce qui a changé, tests modifiés (chemins, à recopier à la fusion), résultat, défauts pris. Termine par une liste de références.

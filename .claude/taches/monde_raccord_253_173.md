**Règles de travail (ETDEL, 24/11/2026, pour tous les agents)** : le plus petit changement complet ; réemploi de l'existant avant tout code neuf ; rien d'ajouté qui n'est pas demandé ; toute part de cette tâche que le besoin ne justifie pas, conteste-la avant de la faire. Quand une règle ou une décision d'ETDEL couvre le cas, applique-la telle qu'elle est écrite ; l'écart au réel se dit au compte rendu comme écart connu et accepté, sans exception codée ni question. Le compte rendu finit par ce qui n'a pas été fait ou vérifié.

Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent de raccord (type `monde_socle`, définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`) de la **voie ouest de la côte anglaise** (ETDEL, 20/11/2026 : après chaque tuile, Fable contrôle le raccord avec les tuiles voisines déjà faites et corrige à la source s'il le faut). Règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md`. Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_ouest`, branche `chantier/manche_angl_ouest`. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts de mesure : scratchpad, sous-dossier `angl_ouest\`.

À lire : la tâche et le journal `monde_base_253_173` (dans `.claude\taches\` et `journal\`), le journal `monde_raccord_254_173.md` (modèle de raccord d'une tuile toute en mer), `monde_raccord_253_174.md`.

## Contrôle de la tuile 9/253/173
- Départ : `paquet --monde --controle`, disque = manifeste, version du journal de la tuile.
- Coutures avec `base_large_hague` (Sud), `base_large_neville` et `base_large_wight` (Est) : `base_couture`, mer égale au bit ; marches au bord comparées à cinq mailles en dedans ; isobathes jointives dans les cellules livrées (GDAL) ; liserés et recouvrements des `M_COVR`.
- Grilles : `fonds_25` et niveau 9 de la tuile, aucune maille sans source ni au-dessus de −4,79 m NM ; `terrain.glb` de 9/253/174 avant et après (bord Nord) jugé comme au raccord de 9/254/173.
- Bord Nord : sommets écrits au journal, exacts, réutilisables par 9/253/172. Bord Ouest : bord du monde, rien au-delà.
- Cellule neuve : sondes, DEPARE, DEPCNT relus dans la cellule livrée, pas seulement dans les dérivés.
- Bord Est à 2 sommets au lieu de 3 (journal de la tuile) : le coin en T LWIGH/LNEVI [494 799,81 ; 555 610,65] n'est pas un sommet de LHURD. Dis si la couture et les `M_COVR` en souffrent (trou ou recouvrement au-delà du mm) ; s'il n'y a aucun effet mesurable, c'est un écart connu, sans correction (même cas que LBARF).
- `terrain.glb` de 9/254/174, voisine par le coin seulement, a changé (2 287 316 → 2 290 936 octets) : trouve la cause dans `monde.py` et dis si elle est légitime.

Corrige à la source (fiche, maître, outil commun aux conditions des règles des voies) tout défaut trouvé, refais la chaîne (`grilles --controle`, `monde --tuile 9/253/173 --controle`, `donnees_moteur`, `paquet`, `recette --monde`, preuve, `monde --controle`, `paquet` de nouveau à la même version) et commite comme le disent les règles des voies (« Monde, travail en cours vers 0.29.0 — raccord de la tuile 9/253/173 », identité theptitprince par la commande, aucune mention de l'outil ni ligne Co-Authored-By). Sans défaut, aucun commit.

Vues : `D:\CLAUDE_CODE\_SIMU\captures\monde_tuiles\` (préfixe `9_253_173_raccord_`), trois au plus.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_raccord_253_173.md`, 20 lignes au plus : départ ; coutures, une ligne par paire ; grilles ; `terrain.glb` ; bord Nord ; cellule ; corrections et commit ; ce qui n'a pas été fait ou vérifié. Références à la fin. Réponse finale : cinq lignes.

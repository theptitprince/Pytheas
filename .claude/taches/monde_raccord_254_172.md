<!-- ETDEL © 2026 — tâche monde_raccord_254_172 (voie ouest de la côte anglaise, 27/11/2026) -->
**Règles de travail (ETDEL, 24/11/2026, pour tous les agents)** : le plus petit changement complet ; réemploi de l'existant avant tout code neuf ; rien d'ajouté qui n'est pas demandé ; toute part de cette tâche que le besoin ne justifie pas, conteste-la avant de la faire. Quand une règle ou une décision d'ETDEL couvre le cas, applique-la telle qu'elle est écrite ; l'écart au réel se dit au compte rendu comme écart connu et accepté, sans exception codée ni question. Le compte rendu finit par ce qui n'a pas été fait ou vérifié.

Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent de raccord (type `monde_socle`, définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`) de la **voie ouest de la côte anglaise** (ETDEL, 20/11/2026 : après chaque tuile, Fable contrôle le raccord avec les tuiles voisines déjà faites et corrige à la source s'il le faut). Règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md`. Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_ouest`, branche `chantier/manche_angl_ouest` (775406c, recoupée sur chantier/3D 0ce33c9) ; **ne fusionne rien**. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts de mesure : scratchpad, sous-dossier `angl_ouest\`.

À lire : la tâche et le journal `monde_base_254_172` (dans `.claude\taches\` et `journal\`), le journal `monde_sources_254_172`, les journaux `monde_raccord_253_173` et `monde_raccord_256_172` (modèles de raccord), `docs/30_monde.md` § 7.5.2 et § 7.10.5.

## Contrôle de la tuile 9/254/172 (`base_wight`, XX3WIGHT)
- **Départ** : `paquet --monde --controle`, disque = manifeste, version **9886dfbc3399**. Sinon arrête-toi et dis-le.
- **Coutures** avec `base_large_wight` (Sud, 86 sommets) et `base_large_sussex` (Est, 2 sommets) ; coin en T de `base_large_hurd` au Sud-Ouest : `base_couture`, mer égale au bit ; marches au bord comparées à cinq mailles en dedans ; isobathes jointives dans les cellules livrées (GDAL) ; liserés et recouvrements des `M_COVR`.
- **Bords Ouest et Nord** (pas encore de voisines) : sommets du journal exacts et réutilisables tels quels par 9/253/172 et 9/254/171. Dis ce que 9/254/171 devra reprendre au bord Nord, et vérifie-le sur la fiche : `nm_odn` (liste de cinq sites), `rivieres`, `osm_eau`, `voisinage`, le chenal de Fishbourne coupé par le bord (Wootton Creek au nord).
- **Grilles** : `fonds_25` et niveau 9 de la tuile ; aucune maille sans source. La frange comblée (1 348 mailles) : dis où elle est et si les valeurs sont plausibles face aux mailles mesurées voisines.
- **`terrain.glb`** : celui de 9/255/172 a changé (règle des bords, journal) ; trouve la cause dans `monde.py` et dis si elle est légitime. Dis aussi pourquoi celui de 9/254/173 (voisine par le bord Sud) et celui de 9/253/173 (voisine par le coin) n'ont pas changé, ou montre qu'ils ont changé.
- **Cellule neuve** XX3WIGHT relue dans la cellule livrée, pas seulement dans les dérivés : sondes, DEPARE, DEPCNT, `M_COVR`, mentions (OS, EMODnet, OSM).
- **Fishbourne** : 3,0 m sous le ZH du lieu en ESTIME (source eOceanic, zéro non dit ; recoupé par le tirant d'eau de 2,6 m des ferries, tiré de Wikipédia, plus 0,3 m). Vérifie dans le MNT, la grille et la cellule que les deux têtes de passerelle sont reliées à la mer à la BM. Le chenal apparaît en estran dans la cellule (classe G, règle des neuf voisines pour un chenal de 40 m) : dis si c'est bien la règle écrite qui le produit. N'invente pas d'exception.
- **Medina** en eau et asséchante, Island Harbour en décor : dis si l'eau OSM forme un seul bief relié à la mer et si rien n'y reste au-dessus de la PM95.
- **XX3SEINE** (a2b410ae → 0a91dd39) : relis les deux cellules (l'ancienne est dans le monde de `chantiers\fusion_seine\build`) et montre qu'un seul sommet diffère (DEPARE et isobathe de 20 m, 49,5991° N 0,1347° O). La preuve est dans `.claude\taches\journal\monde_base_254_172_preuve_derives.txt`.

Corrige à la source (fiche, maître, outil commun aux conditions des règles des voies) tout défaut trouvé. Ne touche ni à `config/zones/base.toml` ni à `base_hastings.toml` : c'est « monde » qui règle leurs éditions. Refais ensuite la chaîne :
1. `grilles --controle` ;
2. `monde --tuile 9/254/172` avec les tuiles de 11 du journal, `--controle` ;
3. `donnees_moteur` ;
4. `paquet` ;
5. `recette --monde` ;
6. preuve ;
7. `monde --controle` ;
8. `paquet` de nouveau, à la même version.

Commite comme le disent les règles des voies : « Monde, travail en cours vers 0.29.0 — raccord de la tuile 9/254/172 », identité theptitprince par la commande, aucune mention de l'outil, aucune ligne Co-Authored-By. Sans défaut, aucun commit. Lance en arrière-plan ce qui dure plus de 10 min. Le PC est partagé : n'arrête que tes propres processus.

Vues : `D:\CLAUDE_CODE\_SIMU\captures\monde_tuiles\` (préfixe `9_254_172_raccord_`), trois au plus, dont Fishbourne de près (MNT et cellule).

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_raccord_254_172.md`, 22 lignes au plus, dans cet ordre :
1. départ ;
2. coutures, une ligne par paire ;
3. bords Ouest et Nord ;
4. grilles et frange ;
5. `terrain.glb` ;
6. cellule ;
7. Fishbourne ;
8. Medina ;
9. XX3SEINE ;
10. corrections et commit ;
11. ce qui n'a pas été fait ou vérifié.

Références à la fin. Réponse finale : cinq lignes.

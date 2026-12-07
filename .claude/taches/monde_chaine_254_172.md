<!-- ETDEL © 2026 — tâche monde_chaine_254_172 (voie ouest de la côte anglaise, 27/11/2026) -->
**Règles de travail (ETDEL, 24/11/2026)** : le plus petit changement complet ; rien d'ajouté qui n'est pas demandé. Quand une règle ou une décision d'ETDEL couvre le cas, applique-la telle qu'elle est écrite ; l'écart au réel se dit au compte rendu comme écart connu et accepté. Le compte rendu finit par ce qui n'a pas été fait ou vérifié.

Tu tournes sans personne pour te répondre : ne pose aucune question et note tes choix.

Tu es l'agent `monde_socle` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`) de la **voie ouest de la côte anglaise**. Règles : `monde_voies_regles.md`. Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_ouest`, branche `chantier/manche_angl_ouest` (1771970 : Wight recoupée sur chantier/3D 78fcd81, dfe30ca fusionné, Medina jusqu'à Newport dans la fiche, MNT non refait). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts : scratchpad, sous-dossier `angl_ouest\`.

À lire : journaux `monde_base_254_172`, `monde_raccord_254_172`, `monde_recoupe_78fcd81`, `monde_fusion_dfe30ca`, `monde_mesures_253_172` ; la preuve `.claude\taches\journal\monde_base_254_172_preuve_derives.txt`.

## 1. Seuil à la maille
`git merge fc2b14b` (branche `chantier/seuil_maille`) : la branche ne contient que `outils/monde_socle/base_fonds.py` (+7 −1), coupé de 78fcd81. La voie est a vu changer le MNT de `base_beachy_head`, `base_hastings` et `base_flandre` ; dans ta copie, seul `base_wight` est à refaire, les autres ne te regardent pas. Prends-le tel quel. `essai_chenaux` et les essais de `base_fonds` doivent passer. Dis ce que le seuil à la maille change dans le MNT de `base_wight` : nombre de mailles, où, et de combien.

## 2. MNT, dérivés, contrôles de la fenêtre
- MNT de `base_wight` en deux passes aux mêmes octets, avec son extrait actuel `emodnet_wight` (décision du général : le jeu commun anglais viendra plus tard, seulement si les mêmes octets sont prouvés).
- **Medina** : un seul bief de la Folly Inn au quai de Newport, en eau à la PM95, asséchant à la BM. Donne les chiffres.
- **Fishbourne** : les deux têtes de passerelle restent en eau reliée à la mer à la BM, par le nord comme avant.
- `derives --zone base_wight` : groupe 1 ok.
- `base_couture` avec LWIGH et LSUSX : mer égale au bit. Dis aussi ce qui reste comblé dans les marges, comme écart connu.

## 3. Chaîne (sur ordre de l'orchestrateur seulement, annoncée aux autres voies)
1. `grilles --controle`, une seconde fois s'il s'arrête sur « fonds_25 change » ;
2. `monde --tuile 9/254/172` et les cinq tuiles de 11 du journal, avec `--controle` ;
3. `donnees_moteur --monde --controle` ;
4. `paquet --monde --controle` ;
5. `recette --monde` ;
6. preuve ;
7. `monde --controle` ;
8. `paquet` de nouveau, à la même version.

Attendu : deux passes aux mêmes octets, recette CONFORME, preuve 27/27. Lance en arrière-plan, par un script à garde `if __name__ == "__main__":`, ce qui dure plus de 10 min. Si `base_balisage` est présent dans la copie, lance `python -m outils.monde_s57.base_balisage --zone base_wight --compter` avant la chaîne. S'il trouve des objets, ajoute `"shom_balisage"` et `"osm_overpass_manche"` à `[mentions].registre` de la fiche.

## 4. Table des octets et preuve
- **Cellules qui changent** face au monde de 78fcd81 (d1f88e72cac4), et pourquoi : XX3WIGHT neuve, `terrain.glb` des voisines, catalogue, mentions, XX3SEINE.
- **Preuve mise à jour** dans `.claude\taches\journal\monde_base_254_172_preuve_derives.txt`, sur ce monde :
  - les cellules qui changent, avec leurs empreintes avant et après ;
  - les dérivés restés aux mêmes octets ;
  - pour XX3SEINE : le sommet retiré, l'isobathe de 20 m refermée, et pourquoi 24 isobathes changent de LNAM à géométrie égale. Trouve dans `derives.py` ou `exporteur.py` d'où vient le rang qui fait le LNAM, et dis si c'est l'effet attendu de la fermeture.
- **Table des octets** pour « monde » : chaque fichier du monde qui change face à d1f88e72cac4, avec son SHA-256 avant et après.

## Commit
« Monde, travail en cours vers 0.29.0 — tuile 9/254/172 : seuil à la maille, MNT avec la Medina jusqu'à Newport, chaîne sur chantier/3D 78fcd81 ». Identité theptitprince par la commande (`GIT_AUTHOR_*` et `GIT_COMMITTER_*`), aucune mention de l'outil, aucune ligne Co-Authored-By. Ne touche ni à `base.toml` ni à `base_hastings.toml`. N'arrête que tes propres processus.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_chaine_254_172.md`, 18 lignes au plus :
1. seuil ;
2. MNT ;
3. Medina ;
4. Fishbourne ;
5. dérivés et coutures ;
6. marges comblées ;
7. balisage ;
8. chaîne, monde, recette, preuve ;
9. cellules, LNAM, table des octets (chemin) ;
10. commit ;
11. ce qui n'a pas été fait ou vérifié.

Références à la fin. Réponse finale : cinq lignes.

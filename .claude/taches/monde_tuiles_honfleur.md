Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`. Lis le « Découpage de l'embouchure » de l'« À faire » 0.29.0 de `docs/30_monde.md` (règles de l'anneau), `config/monde.toml`, et le point « Emprise de l'urbanisme visible de Honfleur » de `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_notables_seine.md`.

## Décision d'ETDEL (19/11/2026)
L'urbanisme visible de Honfleur entre dans le monde : le bâti continu à 1 km de l'eau, soit 5 269 bâtiments. Pour cela, quatre tuiles de niveau 15 s'ajoutent à la zone `embouchure_seine` : 16404/11195, 16404/11196, 16405/11196, 16406/11196.

## But
1. Ajoute ces quatre tuiles à `config/monde.toml`, avec un commentaire qui cite la décision. Applique les règles de l'anneau : la tuile de 13 qui porte chaque voisine d'une tuile de 15, de même du 13 au 11, et une tuile de 11 entourée de 13 sur trois côtés se comble au 13. Donne la liste des tuiles ajoutées par niveau.
2. Vérifie l'enveloppe annoncée (0,223 à 0,251° E, 49,409 à 49,424° N) : est-elle bien couverte par les huit tuiles de 15 ? S'il en manque une, dis laquelle, sans l'ajouter.
3. **Contrôles** : ceux de la fiche du monde et du carroyage seulement (`pyramide`, et `grilles --controle` sur les seules tuiles neuves s'il le permet ; sinon dis ce qui manque). Les tuiles neuves n'ont pas encore de maître pour le bâti : la règle 5 (tuiles de 15 sans maître : listées, le 13 répond) doit les laisser passer. Ne lance pas la production complète.

**Fichiers** : `config/monde.toml` seulement. D'autres agents travaillent en même temps dans `outils/` et dans les maîtres : n'y touche pas. Aucun commit. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_tuiles_honfleur.md`, 8 lignes au plus. Réponse finale : trois lignes.

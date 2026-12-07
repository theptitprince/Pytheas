Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`. Lis les comptes rendus `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_contours_bassins_2.md` et `monde_muma_ensm_placements.md` (point 4).

## Le constat
Comparé à l'ancien découpage (édition 3), le monde montre six terres changées hors de la surface ajoutée aux contours, sans clé `[gels.admis]` : LHV-LNDARE-0013, 0023 et 0029 ; PDM-LNDARE-0093, 0095 et 0101. Il montre aussi 50 sommets de bâti anciens près de l'ENSM sans correspondant, peut-être PDM-BUISGL-15791, sorti par la règle du bâti.

## But : établir, sans rien changer au maître
Pour chacun : compare la géométrie et les attributs à la sauvegarde d'avant l'édition 4 (`C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\2019d350-6900-4e98-bde0-12f06637eeaa\scratchpad\sauvegarde\`) ; dis ce qui a changé (surface, sommets, cote), où, et par quelle étape de l'édition 4. Un changement voulu par l'édition 4 et seulement oublié au gel : ajoute sa clé à `[gels.admis]` avec le même motif que les autres. Un changement non voulu, par exemple une terre retaillée loin des bassins : ne corrige rien, décris-le. Dis aussi si les 50 sommets sont bien ceux de 15791.

**Fichiers** : `[gels.admis]` de `config/zones/le_havre.toml` et `port_2000.toml` seulement. Ne touche pas les maîtres. Après un ajout au gel, rejoue l'outil qui lit `[gels.admis]` ; il doit finir en code 0. Ne lance ni `grilles`, ni `monde`, ni `paquet`, ni la recette : la production du monde tourne en ce moment sous `build/monde/`, n'y écris rien. Aucun commit. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. Ne rends la main qu'une fois conclu, sans rien laisser tourner en arrière-plan.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_edition_4_ecarts.md`, 15 lignes au plus. Réponse finale : cinq lignes au plus.

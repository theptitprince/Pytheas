Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`. Lis ton compte rendu `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_toits_pointes.md` : tes changements à `bati.py` et `bati_enrichi.py` sont dans l'arbre, non commités.

## Décision de l'orchestrateur
Le maître porte la mesure. Le faîtage pris sur le MNS (ta règle des 3 m au-dessus du 95e centile) **passe dans le maître** : un agent `monde_s57` le fait en ce moment dans `outils/monde_s57/` (tâche `monde_hauteurs_mns_maitre.md`). La pente bornée, elle, reste une règle de construction 3D.

## But
1. **Retire de `bati.py` et `bati_enrichi.py` la règle du faîtage pris sur le MNS.** Garde `PENTE_MAX` = 60°, avec le choix des formes qui écarte travées et cônes trop raides.
2. Un bâtiment dont la pente bornée abaisse le faîtage est inscrit au registre du bâti : clé `abaisse` et motif « pente bornée à 60° ». La recette doit pouvoir le lire bâtiment par bâtiment. Écris dans l'en-tête de `bati.py` le contrat exact que la recette doit appliquer. Un agent `monde_recette` l'adaptera ensuite ; toi, ne touche pas `outils/monde_recette/`.
3. **Contrôles** : `monde --tuile` sur 15/16393/11185, 15/16397/11187 et 13/4097/2795, sortie dans ton scratchpad, deux passes aux mêmes octets, toujours plus aucun toit au-delà de 60°. Donne le nombre de bâtiments abaissés par la pente seule, sur les maîtres d'aujourd'hui. Il baissera quand les hauteurs du maître seront corrigées.

**Fichiers** : `outils/monde_3d/bati.py` et `bati_enrichi.py` seulement. Ne lance pas la production complète. Aucun commit. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. N'ouvre aucune fenêtre. Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
Ajoute à `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_toits_pointes.md` une section « Reprise », de 6 lignes au plus. Réponse finale : quatre lignes au plus.

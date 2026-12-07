<!-- ETDEL © 2026 — tâche monde_havre_bassins_fin (agent monde_s57) -->
# Maître havre_bassins : des dérivés au monde

Tu tournes sans personne pour te répondre : ne pose aucune question. Décide sur le défaut le plus fidèle et note tes choix dans le compte rendu. Ponytail ultra.

Tu reprends le maître `havre_bassins` (HBF, rang 101, cellule XX5LHBAF) après les fonds. Lis dans l'ordre :
1. `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_havre_bassins.md` (tâche de référence : règles, commits, compte rendu) ;
2. `monde_havre_bassins_suite.md` (décisions de l'orchestrateur, toujours en vigueur) ;
3. le journal `journal\monde_havre_bassins.md` (état).

Copie `D:\CLAUDE_CODE\_SIMU\chantiers\havre_bassins`, branche `chantier/havre_bassins`, commit e4e5875 ou suivant.

## Décisions de l'orchestrateur sur l'arrêt
1. **« Zone à données trouée »** (4 filets d'eau de 1 à 2 mm au bout de limites d'étendue sur un quai) : fais passer ces limites par un sommet du maître. C'est une correction du maître seul, sans toucher à `releve_carte`. Vérifie qu'aucun autre filet ne reste.
2. **Nota 2** : la lecture au zéro du port est retenue. Dis dans la fiche que le nota n'a pas été lu (il est dans la marge du plan).
3. **Est du canal à 12,2 m `# ESTIME`** : retenu. Écris la surface et la méthode dans la fiche ; c'est un point à faire juger par ETDEL.
4. Repose le repère provisoire si `fonds` en a besoin pour se rejouer. Le vrai gel 1 se pose au bout des étapes du § 7.8.1.

## À faire, dans l'ordre
1. Dérivés, exporteur, aperçu, `releve_carte --cellule`.
2. Deux passes aux mêmes octets.
3. Raccords à 0,0 m² avec `port_2000`.
4. Gel 1.
5. `havre_bassins` dans les `maitres` d'`embouchure_seine`, puis `pyramide --monde --controle`.
6. Points 7 et 8 de la tâche de référence (monde de la copie, recette, preuve).

Si tu manques de place, arrête-toi entre deux étapes, commite ce qui est cohérent et écris l'état exact dans le journal.
Le journal se réécrit en entier, sans historique. Réponse finale : cinq lignes.

<!-- ETDEL © 2026 — tâche monde_bati_reservoirs (agent monde_3d) -->
# Bâti : règle du faîtage au MNS appliquée aux réservoirs (question 73)

Tu tournes sans personne pour te répondre : ne pose aucune question. Ponytail ultra.

## Cadre
- **Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\reservoirs`, branche `chantier/reservoirs` (tête 9896e34). Elle n'a pas de `build\`.
- **Lecture seule** : `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine\build\`. Une chaîne y tourne : n'y écris rien et n'y lance aucun outil. Si `bati` a besoin d'entrées de `build\`, copie-les dans le `build\` de ta copie.
- Un autre agent lit cette copie, en lecture seule. `git add` de tes fichiers seuls.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.

## Décision (ETDEL, 27/11/2026 ; question 73 de `docs/30_monde.md`)
Les réservoirs (`SILTNK_A`) suivent dans `outils/monde_3d/bati.py` la règle du faîtage des bâtiments :
- quand le faîtage dépasse de plus de 3 m le centile 95 du MNS sur l'emprise, il est repris au MNS ;
- l'exception « le MNS ne voit rien » est gardée.

Les écarts aux gels 4 du Havre et de Port 2000 sont admis (ETDEL : oui). Ne touche ni aux maîtres ni aux fiches.

## À faire
1. Trouve où la règle s'applique aux bâtiments et pourquoi les réservoirs en sont exclus. Étends-la aux `SILTNK_A` en réemployant la même fonction, sans la recopier. Le réservoir reste un cylindre uni à toit plat.
2. **Mesure, par l'outil et non par un script qui recopie la règle**. La question 73, comptée par un script, attend :
   - 1 réservoir au Havre : LHV-SILTNK-0079 ;
   - 3 à Port 2000 : PDM-SILTNK-0137, 0178 et 0019 ;
   - aucun à antifer ni à seine_estuaire.
   Donne, pour chacun, le faîtage avant, le faîtage après et le centile 95 du MNS. Dis si l'outil trouve autre chose que ces comptes, et pourquoi.
3. **Effet sur les sorties** : les `.glb` de bâti qui changent, avec leurs tuiles. Tout le reste doit garder ses octets : deux passes, et une comparaison à `fusion_seine\build\` pour les tuiles non touchées.
4. Un petit essai : un réservoir trop haut face au MNS est abaissé ; un réservoir sans MNS reste tel quel.
5. **Commit** sur `chantier/reservoirs` :
   - identité `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, la même pour le committer ;
   - message commençant par « Monde, travail en cours vers 0.29.0 — » ;
   - aucune mention d'outil, aucun Co-Authored-By, pas de push.

## Compte rendu
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_bati_reservoirs.md`, 15 lignes au plus, références à la fin. Il donne :
- le changement, avec `fichier:ligne` ;
- la table par réservoir ;
- les tuiles changées ;
- le commit ;
- ce qui n'a pas été vérifié.

Réponse finale en trois lignes.

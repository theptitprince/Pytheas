Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`, puis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` et, dans `D:\CLAUDE_CODE\_SIMU\docs\90_organisation.md`, le § 14.3. Tu travailles pour l'orchestrateur du monde sur le dépôt Monde (`D:\CLAUDE_CODE\_SIMU\Monde`, copies de travail dans `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, `base`, `antifer`, `seine`, `amers_3d`).

## But : inventaire du raccord des branches de Monde, sans rien fusionner
Tout repart de `chantier/3D` (adfc4a3). Les branches `chantier/base` (7e75986), `chantier/antifer` (aceb8f2) et `chantier/seine` (49aa222) en sont séparées depuis 7149c69 ; `chantier/amers_3d` (6d2ed72) n'a aucun commit propre. Des outils communs ont été modifiés sur plusieurs branches. L'orchestrateur veut savoir ce que coûtera le raccord dans `chantier/3D` avant de le faire faire.

**Tu ne modifies rien** : aucun fichier d'aucune copie de travail, aucun index, aucune branche, aucun repère, aucun commit, aucune fusion réelle, aucun `git stash`, aucun `git checkout`. Seule écriture admise dans le dépôt : les objets sans référence que crée `git merge-tree --write-tree` (fusion à blanc). Tes sorties vont dans `C:\Users\Etienne\AppData\Local\Temp\claude\5c1cbbfa39c7d54f\80d9780f-0290-4dc7-af6b-9d7d2d21d1f9\scratchpad\raccord\`. Une autre tâche lit `chantiers\3D` en même temps : lecture seule pour toi aussi.

## À rendre
1. **Par branche** (`base`, `antifer`, `seine`), fusion à blanc dans `chantier/3D` par `git merge-tree --write-tree chantier/3D chantier/<branche>` : fichiers en conflit, fichiers fusionnés sans conflit, fichiers binaires touchés des deux côtés (`maitre.gpkg`, `registre.csv`…). Commande et sortie citées.
2. **Par fichier d'outil touché sur deux branches ou plus** (`outils/monde_s57/exporteur.py`, `squelette.py`, `fonds.py`, `releve_carte.py`, `derives.py`, `outils/monde_socle/telecharger.py`, et tout autre que tu trouves) : pour chaque branche, ce que le changement fait (une ligne, d'après le diff et le message du commit), les lignes en conflit, et la résolution que tu proposes (garder les deux, garder l'une, à réécrire), avec le risque pour les zones déjà validées (les cellules du Havre et de Port 2000 doivent rester aux mêmes octets).
3. **Les trois branches ensemble** : l'ordre de fusion que tu proposes et les conflits qui restent entre `base`, `antifer` et `seine` une fois la première fusionnée (fusions à blanc deux à deux).
4. **Le travail non commité**, lu par `git -C <copie> diff` sans rien toucher : `chantiers\antifer` (`config/zones/antifer.toml`, `maitres/antifer/maitre.gpkg`, `outils/monde_s57/navigation.py`, alors que `navigation.py` a aussi changé sur `chantier/3D` : dis si les deux se recouvrent, lignes à l'appui) et `chantiers\seine` (fiche, maître, registre) ; ce qu'il faudra commiter ou mettre de côté avant le raccord. Le correctif de trois lignes de l'`exporteur` du commit 6d2ed72, attendu par Antifer : est-il déjà dans `chantier/3D` ?
5. **Fiches et maîtres** : fichiers de `config/zones/` et de `maitres/` présents sur une branche et pas sur `chantier/3D`, et ceux modifiés des deux côtés.

## Règles
- Chaque constat vient d'une commande citée ou d'un fichier cité avec sa ligne. Ce que tu n'as pas vérifié est dit « non vérifié ».
- Tu ne juges pas le fond des outils : tu dis ce qui se recouvre et ce que tu proposes.

## Compte rendu
Un seul fichier, `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_raccord_inventaire.md`, 100 lignes au plus : les cinq points, un tableau « fichier | branches | conflit | résolution proposée », ce qui est douteux, puis les références (documents utilisés, documents utiles). Ta réponse finale : huit lignes au plus.

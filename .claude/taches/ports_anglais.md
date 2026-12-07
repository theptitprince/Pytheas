<!-- ETDEL © 2026 — tâche ports_anglais (agent monde_socle) -->
# Ports de marée anglais dans maree/ports.json

Lis d'abord le cadre : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_cadre_30_11.md`. Ta copie : `chantiers\ports_anglais`, branche `chantier/ports_anglais`.

## Constat
`maree/ports.json` est écrit par `outils/monde_socle/maree_reelle.py` (l. 389-399). Il ne prend ses ports que dans les RAM du SHOM, donc seulement des ports français. Entre 50,6 et 50,9° N, côté anglais, il n'y a aucun port, et le poste instructeur n'a pas de courbe de marée pour Douvres, Newhaven, Brighton, Portsmouth, Southampton et Cowes.

## Décision (orchestrateur général, 30/11/2026)
- Les ports anglais entrent dans `ports.json`, chacun avec une position citée (SHOM, UKHO ou l'autorité portuaire, source ouverte).
- Leurs niveaux sont lus sur le modèle de marée déjà là (`maree/VE`, `ME`, `ZH`, `PM95`), au point de mer le plus proche, comme pour les ports français.
- Ils sont marqués comme tels, sans comparaison aux RAM : dis-le dans `ports.json` (un champ par port, par exemple `source_niveaux = "modèle"`) et dans les mentions.
- Le niveau moyen en ODN des marégraphes `nm_odn` des fiches anglaises (`config/zones/base_*.toml`, `[sources].nm_odn`) se note à part, sans se mêler au NM du modèle.
- Les marégraphes `nm_odn` peuvent eux-mêmes être des ports de la liste.

## À faire
1. La liste des ports anglais de l'emprise du monde, avec la source de chaque position : Douvres, Folkestone, Rye, Newhaven, Brighton Marina, Shoreham, Littlehampton, Portsmouth, Southampton, Cowes, Lymington, Poole si elle est dans l'emprise, et les sites `nm_odn`.
2. Le code dans `maree_reelle.py`, en réemployant le calcul des ports français, sans le recopier. Applique aussi `DISTANCE_MAX` : un port hors de la mer du modèle n'entre pas, et il est listé.
3. Lance `maree_reelle` une fois. Calcul moyen : un seul à la fois. Seul `ports.json` doit changer dans `maree\`, plus les rapports. Vérifie que les ports français gardent leurs valeurs à l'octet près, à l'ordre près si l'ordre change.
4. Phileas et le serveur lisent `ports.json`. Si le nouveau champ peut gêner un lecteur, ou si un lecteur prend les ports dans un ordre attendu, dis-le. Lis `pytheas\...` en lecture seule, dans `D:\CLAUDE_CODE\_SIMU\Pytheas`.
